# C6 新題：楊氏雙縫實驗（g6c）
import math

TOPICS = {'ds': {'zh': '楊氏雙縫實驗', 'en': "Young's double-slit experiment"}}
T = 'ds'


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
    """科學記數：$a\\times10^{b}$（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


# ---------------- 圖 ----------------
LAB = {
    'zh': {'laser': '激光', 'ds': '雙縫', 'screen': '屏幕', 'bright': '灰色部分\\\\為亮紋', 'water': '水',
           'strip': '屏幕上的干涉條紋（灰色部分為亮紋）', 'white': '白光源', 'liquid': '液體',
           'T': '發射器 T', 'plate': '金屬板', 'R': '接收器 R'},
    'en': {'laser': 'laser', 'ds': 'double slit', 'screen': 'screen', 'bright': 'grey regions\\\\are bright', 'water': 'water',
           'strip': 'interference fringes on the screen (grey: bright fringes)', 'white': 'white light',
           'liquid': 'liquid', 'T': 'transmitter T', 'plate': 'metal plate', 'R': 'receiver R'},
}
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)


def setup(L, lam=None, a=None, D=None, dy=None, src='laser', medium=None, P=None, S12=False, O=False):
    """雙縫裝置（側視，不按比例）。P=(標籤, y) 畫 S1P、S2P。medium='water'/'liquid' 時整個裝置浸在液體中。"""
    t = LAB[L]
    b = PIC
    if medium:
        b += r'\fill[gray!12] (-0.3,-1.95) rectangle (9.0,2.5); \draw (-0.3,-1.95) rectangle (9.0,2.5);'
        b += r'\node[above right] at (-0.3,-1.95) {%s};' % t[medium]
    b += r'\draw[thick,fill=white] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % t[src]
    b += ray(1.4, 0, 2.7, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (2.12,0) {%s};' % lam
    b += r'\draw[line width=1.3pt] (2.9,-1.5)--(2.9,-0.34) (2.9,-0.16)--(2.9,0.16) (2.9,0.34)--(2.9,1.5);'
    b += r'\node[above] at (2.9,1.5) {%s};' % t['ds']
    if S12:
        b += r'\node[left,inner sep=2pt] at (2.85,0.55) {S$_1$}; \node[left,inner sep=2pt] at (2.85,-0.55) {S$_2$};'
    if a:
        b += r'\draw[gray] (2.9,0.25) -- (3.55,0.25) (2.9,-0.25) -- (3.55,-0.25);'
        b += dimv(3.45, -0.25, 0.25) + r'\node[right,inner sep=2pt] at (3.55,0) {%s};' % a
    b += r'\draw[line width=1.6pt] (8.6,-1.7)--(8.6,1.7); \node[above] at (8.6,1.7) {%s};' % t['screen']
    if O:
        b += r'\draw[dashed] (2.9,0) -- (8.6,0); \fill (8.6,0) circle (1.6pt); \node[right,inner sep=3pt] at (8.6,0) {O};'
    if P:
        lab, py = P
        b += r'\draw (2.9,0.25) -- (8.6,%.3f) (2.9,-0.25) -- (8.6,%.3f);' % (py, py)
        b += r'\fill (8.6,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (8.6,%.3f) {%s};' % (py, py, lab)
    if D:
        b += dimh(2.9, 8.6, -2.35 if medium else -2.15, D)
    if dy:
        b += r'\fill[gray!60] (8.75,0.42) rectangle (8.95,0.78) (8.75,-0.18) rectangle (8.95,0.18) (8.75,-0.78) rectangle (8.95,-0.42);'
        b += r'\draw[gray] (8.95,0.6) -- (9.45,0.6) (8.95,0) -- (9.45,0);'
        b += dimv(9.35, 0, 0.6) + r'\node[right,inner sep=2pt] at (9.45,0.3) {%s};' % dy
        b += r'\node[right,align=left,font=\footnotesize] at (9.0,-0.65) {%s};' % t['bright']
    return b + END


def strip(L, n, sep=1.2, dim=None, labels=None, dark=None, cap=True):
    """屏幕正面看的條紋：n 條亮紋。dim=(i,j,文字)；labels={i:'P'}；dark=[(位置(可為 x.5), 標籤)]。"""
    w, x0 = 0.34, 0.75
    W = 2 * x0 + (n - 1) * sep
    X = lambda i: x0 + i * sep
    b = PIC + r'\draw (0,0) rectangle (%.2f,1.0);' % W
    for i in range(n):
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (X(i) - w / 2, X(i) + w / 2)
    if dim:
        i, j, lab = dim
        b += r'\draw[gray] (%.3f,0.92) -- (%.3f,1.5) (%.3f,0.92) -- (%.3f,1.5);' % (X(i), X(i), X(j), X(j))
        b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,1.38) -- (%.3f,1.38) node[midway,above,inner sep=2pt] {%s};'
              % (X(i), X(j), lab))
    low = 0.0
    for i, lab in (labels or {}).items():
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-0.55) -- (%.3f,-0.04); \node[below,inner sep=1pt] at (%.3f,-0.55) {%s};' % (X(i), X(i), X(i), lab)
        low = -1.0
    for p, lab in (dark or []):
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-0.55) -- (%.3f,-0.04); \node[below,inner sep=1pt] at (%.3f,-0.55) {%s};' % (X(p), X(p), X(p), lab)
        low = -1.0
    if cap:
        b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (W / 2, low - 0.05, LAB[L]['strip'])
    return b + END


def microwave(L, a, D, dy=None, lab2=('P', 'Q')):
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,-0.4) rectangle (1.0,0.4); \draw[thick] (1.0,0.4) -- (1.5,0.6) (1.0,-0.4) -- (1.5,-0.6);'
    b += r'\node[below] at (0.6,-0.75) {%s};' % t['T']
    b += ray(1.5, 0, 2.8, 0)
    b += r'\draw[line width=1.6pt] (3.0,-1.6)--(3.0,-0.85) (3.0,-0.35)--(3.0,0.35) (3.0,0.85)--(3.0,1.6); \node[above] at (3.0,1.6) {%s};' % t['plate']
    b += r'\draw[gray] (3.0,0.6) -- (3.75,0.6) (3.0,-0.6) -- (3.75,-0.6);' + dimv(3.65, -0.6, 0.6) + r'\node[right,inner sep=2pt] at (3.75,0) {%s};' % a
    b += r'\draw[dashed] (8.4,-1.8) -- (8.4,1.8); \node[above] at (8.4,1.8) {X}; \node[below] at (8.4,-1.8) {Y};'
    b += r'\draw[thick] (8.15,-1.25) rectangle (8.65,-0.85); \node[right] at (8.7,-1.05) {%s};' % t['R']
    if dy:
        b += r'\fill (8.4,0) circle (1.6pt) node[left,inner sep=3pt] {%s}; \fill (8.4,1.0) circle (1.6pt) node[left,inner sep=3pt] {%s};' % lab2
        b += r'\draw[gray] (8.4,0) -- (9.0,0) (8.4,1.0) -- (9.0,1.0);' + dimv(8.9, 0, 1.0) + r'\node[right,inner sep=2pt] at (9.0,0.5) {%s};' % dy
    b += dimh(3.0, 8.4, -2.3, D)
    return b + END


def table(L, rows):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
    cw, hw, rh = 1.5, 2.2, 0.62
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- MC helper ----------------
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
    """判斷題選項 (中, 英)。"""
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


DY = r'$\Delta y=\dfrac{\lambda D}{a}$'
Q = []

# =====================================================================
# MC
# =====================================================================
# MC1 易：由裝置圖計 Δy
lam, a, D = 650e-9, 0.25e-3, 2.0
dy = lam * D / a
Q.append(mc(1,
    r'下圖顯示一個楊氏雙縫實驗的裝置（不按比例）。圖中標示了激光的波長、雙縫間距及雙縫與屏幕的距離。屏幕上的條紋間距是多少？',
    r"The figure shows the set-up of a Young's double-slit experiment (not to scale). The wavelength of the laser light, the slit separation and the distance between the double slit and the screen are marked. What is the fringe separation on the screen?",
    sf(dy * 1e3, 2) + ' mm', [sf(dy * 1e2, 2) + ' mm', sf(dy * 1e4, 2) + ' mm', r'$%s$ mm' % sci(dy, 2)], 'C',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(650\times10^{-9})(2.0)}{0.25\times10^{-3}}=%s$ m $=%s$ mm。A、B：把 0.25 mm 錯誤換算成 $2.5\times10^{-3}$ m 或 $2.5\times10^{-5}$ m；D：答案以 m 計卻寫成 mm。' % (sci(dy, 2), sf(dy * 1e3, 2)),
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(650\times10^{-9})(2.0)}{0.25\times10^{-3}}=%s$ m $=%s$ mm. A, B: 0.25 mm wrongly converted to $2.5\times10^{-3}$ m or $2.5\times10^{-5}$ m; D: the value in m is written with the unit mm.' % (sci(dy, 2), sf(dy * 1e3, 2)),
    **figs(setup, lam='650 nm', a='0.25 mm', D='2.0 m')))
assert abs(dy - 5.2e-3) < 1e-9

# MC2 易：條紋圖 6 條亮紋
tot, n = 12.5, 6
Q.append(mc(1,
    r'單色光通過雙縫後在屏幕上形成干涉條紋，如下圖所示。圖中標示了第一條至最後一條亮紋中心的距離。條紋間距是多少？',
    r'Monochromatic light passes through a double slit and forms the interference fringes shown on a screen. The distance between the centres of the first and the last bright fringes is marked. What is the fringe separation?',
    sf(tot / (n - 1), 2) + ' mm', [sf(tot / n, 2) + ' mm', sf(tot / (n - 2), 2) + ' mm', sf(tot / (n + 1), 2) + ' mm'], 'B',
    r'圖中有 %d 條亮紋，即有 %d 個間距：$\Delta y=\dfrac{%s}{%d}=%s$ mm。A：除以亮紋數目 %d；C：除以 %d；D：除以 %d。' % (n, n - 1, sf(tot, 3), n - 1, sf(tot / (n - 1), 2), n, n - 2, n + 1),
    r'There are %d bright fringes, i.e. %d spacings: $\Delta y=\dfrac{%s}{%d}=%s$ mm. A: divided by the number of fringes %d; C: divided by %d; D: divided by %d.' % (n, n - 1, sf(tot, 3), n - 1, sf(tot / (n - 1), 2), n, n - 2, n + 1),
    **figs(strip, n, 1.3, dim=(0, n - 1, '12.5 mm'))))

# MC3 易：判斷哪些改變令 Δy 增大
Q.append(mc(1,
    r'在楊氏雙縫實驗中，下列哪些改變會令條紋間距增大？\\(1) 改用波長較長的單色光\\(2) 把屏幕移近雙縫\\(3) 改用縫距較小的雙縫',
    r"In a Young's double-slit experiment, which of the following changes would increase the fringe separation?\\(1) using monochromatic light of a longer wavelength\\(2) moving the screen closer to the double slit\\(3) using a double slit of smaller slit separation",
    st('13'), [st('1'), st('3'), st('123')], 'C',
    r'$\Delta y=\dfrac{\lambda D}{a}$：$\lambda$ 增大或 $a$ 減小都令 $\Delta y$ 增大；屏幕移近即 $D$ 減小，$\Delta y$ 減小，所以 (2) 錯。',
    r'$\Delta y=\dfrac{\lambda D}{a}$: a larger $\lambda$ or a smaller $a$ increases $\Delta y$. Moving the screen closer decreases $D$ and hence $\Delta y$, so (2) is wrong.'))

# MC4 易：白光條紋
Q.append(mc(1,
    r'在楊氏雙縫實驗中，以白光代替單色光。下列哪一項最能描述屏幕上的圖樣？',
    r"In a Young's double-slit experiment, the monochromatic light is replaced by white light. Which of the following best describes the pattern on the screen?",
    ('中央亮紋是白色；兩旁是彩色條紋，每條彩色條紋的紅色一邊離中央較遠', 'The central fringe is white; coloured fringes appear on both sides, with red on the side farther from the centre'),
    [('中央亮紋是白色；兩旁是彩色條紋，每條彩色條紋的紫色一邊離中央較遠', 'The central fringe is white; coloured fringes appear on both sides, with violet on the side farther from the centre'),
     ('中央亮紋是紅色；兩旁是彩色條紋', 'The central fringe is red; coloured fringes appear on both sides'),
     ('所有亮紋都是白色，但條紋間距比單色光的大', 'All bright fringes are white, but the fringe separation is larger than that with monochromatic light')], 'A',
    r'中央位置程差為零，所有顏色都在該處發生相長干涉，合成白色。$\Delta y\propto\lambda$，紅光波長最長，條紋間距最大，所以每組彩色條紋中紅色在外、紫色在內。',
    r'At the centre the path difference is zero for all colours, so all colours interfere constructively and give white. Since $\Delta y\propto\lambda$, red (longest wavelength) has the largest fringe separation, so red is on the outer side and violet on the inner side.'))

# MC5 易：遮住一條縫
Q.append(mc(1,
    r'在楊氏雙縫實驗中，屏幕上出現清晰的干涉條紋。若用一張黑紙遮住其中一條縫，屏幕上會看到甚麼？',
    r"In a Young's double-slit experiment, clear interference fringes are seen on the screen. If one of the slits is covered with a piece of black paper, what would be seen on the screen?",
    ('干涉條紋消失，只見一片光亮區域（中央最亮）', 'The interference fringes disappear; only a broad bright region (brightest at the middle) is seen'),
    [('條紋間距加倍', 'The fringe separation is doubled'),
     ('條紋間距不變，但亮紋較暗', 'The fringe separation is unchanged but the bright fringes are dimmer'),
     ('屏幕完全黑暗', 'The screen becomes completely dark')], 'D',
    r'只餘一條縫時沒有第二個相干波源，不會發生干涉；光經單縫衍射後散開，在屏幕上形成一片光亮區域。屏幕不會全黑，因為仍有光通過另一條縫。',
    r'With only one slit open there is no second coherent source, so no interference occurs. Light diffracts through the single slit and spreads out, forming a broad bright region. The screen is not dark because light still passes through the open slit.'))

# MC6 易：第 2 條暗紋的程差
Q.append(mc(1,
    r'在楊氏雙縫實驗中，P 是屏幕上中央亮紋一邊的第 2 條暗紋。從兩條縫到 P 的程差是多少？（$\lambda$ 為光的波長）',
    r"In a Young's double-slit experiment, P is the second dark fringe on one side of the central bright fringe on the screen. What is the path difference from the two slits to P? ($\lambda$ is the wavelength of the light.)",
    r'$1.5\lambda$', [r'$0.5\lambda$', r'$\lambda$', r'$2\lambda$'], 'B',
    r'暗紋的程差 $=(n-\frac{1}{2})\lambda$：第 1 條暗紋 $0.5\lambda$，第 2 條暗紋 $1.5\lambda$。C、D 的程差是整數倍波長，是亮紋。',
    r'For dark fringes, path difference $=(n-\frac{1}{2})\lambda$: $0.5\lambda$ for the 1st dark fringe and $1.5\lambda$ for the 2nd. C and D are whole numbers of wavelengths, which give bright fringes.'))

# MC7 中：由圖求 λ
a, D, dy = 0.30e-3, 1.80, 3.3e-3
lam = dy * a / D
Q.append(mc(2,
    r'下圖顯示一個楊氏雙縫實驗（不按比例）。圖中標示了雙縫間距、雙縫與屏幕的距離，以及屏幕上相鄰兩條亮紋中心之間的距離。光的波長是多少？',
    r"The figure shows a Young's double-slit experiment (not to scale). The slit separation, the distance between the double slit and the screen, and the distance between the centres of two adjacent bright fringes are marked. What is the wavelength of the light?",
    sf(lam * 1e9, 2) + ' nm', [sf(lam * 1e9 / 2, 3) + ' nm', sf(lam * 1e9 * 2, 3) + ' nm', sf(lam * 1e8, 2) + ' nm'], 'A',
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.30\times10^{-3})(3.3\times10^{-3})}{1.80}=%s$ m $=%s$ nm。B、C：誤把 $\Delta y$ 當作相鄰亮紋距離的兩倍或一半；D：mm 換算錯誤（差 10 倍）。' % (sci(lam, 2), sf(lam * 1e9, 2)),
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.30\times10^{-3})(3.3\times10^{-3})}{1.80}=%s$ m $=%s$ nm. B, C: $\Delta y$ taken as twice or half the adjacent-fringe distance; D: wrong mm conversion (a factor of 10).' % (sci(lam, 2), sf(lam * 1e9, 2)),
    **figs(setup, a='0.30 mm', D='1.80 m', dy='3.3 mm')))
assert sf(lam * 1e9, 2) == '550'

# MC8 中：條紋圖 + λ, D 求 a
lam, D, tot, n = 480e-9, 1.60, 14.0e-3, 8
dy = tot / (n - 1)
a = lam * D / dy
Q.append(mc(2,
    r'波長 480 nm 的光照射雙縫，在距離雙縫 1.60 m 的屏幕上形成下圖所示的條紋。圖中標示了第一條至最後一條亮紋中心的距離。雙縫間距是多少？',
    r'Light of wavelength 480 nm falls on a double slit and forms the fringes shown on a screen 1.60 m from the slits. The distance between the centres of the first and the last bright fringes is marked. What is the slit separation?',
    sf(a * 1e3, 3) + ' mm', [sf(lam * D / (tot / n) * 1e3, 3) + ' mm', sf(lam * D / tot * 1e3, 3) + ' mm', sf(a * 1e4, 3) + ' mm'], 'D',
    r'8 條亮紋有 7 個間距：$\Delta y=\dfrac{14.0}{7}=2.0$ mm；$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(480\times10^{-9})(1.60)}{2.0\times10^{-3}}=%s$ m $=%s$ mm。A：除以 8；B：把 14.0 mm 當作條紋間距；C：單位換算錯誤。' % (sci(a, 3), sf(a * 1e3, 3)),
    r'8 bright fringes give 7 spacings: $\Delta y=\dfrac{14.0}{7}=2.0$ mm; $a=\dfrac{\lambda D}{\Delta y}=\dfrac{(480\times10^{-9})(1.60)}{2.0\times10^{-3}}=%s$ m $=%s$ mm. A: divided by 8; B: 14.0 mm taken as the fringe separation; C: unit conversion error.' % (sci(a, 3), sf(a * 1e3, 3)),
    **figs(strip, n, 1.1, dim=(0, n - 1, '14.0 mm'))))

# MC9 中：比例題
dy0 = 4.0
dy1 = dy0 * (480 / 600) * 1.5 / 2
Q.append(mc(2,
    r'在楊氏雙縫實驗中，以波長 600 nm 的光得到的條紋間距為 4.0 mm。若改用波長 480 nm 的光，把雙縫與屏幕的距離增至原來的 1.5 倍，並改用縫距為原來 2 倍的雙縫，新的條紋間距是多少？',
    r"In a Young's double-slit experiment, the fringe separation is 4.0 mm with light of wavelength 600 nm. The light is changed to one of wavelength 480 nm, the slit-to-screen distance is increased to 1.5 times the original, and a double slit with twice the original slit separation is used. What is the new fringe separation?",
    sf(dy1, 2) + ' mm', [sf(dy0 * 0.8 * 1.5 * 2, 2) + ' mm', sf(dy0 * 1.5 / 2, 2) + ' mm', sf(dy0 * 0.8 * 2 / 1.5, 2) + ' mm'], 'B',
    r'$\Delta y\propto\dfrac{\lambda D}{a}$：$\Delta y^{\prime}=4.0\times\dfrac{480}{600}\times\dfrac{1.5}{2}=%s$ mm。A：把 $a$ 加倍誤當成令 $\Delta y$ 加倍；C：漏了波長的改變；D：把 $D$ 和 $a$ 的比例倒轉。' % sf(dy1, 2),
    r'$\Delta y\propto\dfrac{\lambda D}{a}$: $\Delta y^{\prime}=4.0\times\dfrac{480}{600}\times\dfrac{1.5}{2}=%s$ mm. A: doubling $a$ wrongly taken to double $\Delta y$; C: change of wavelength ignored; D: ratios of $D$ and $a$ inverted.' % sf(dy1, 2)))

# MC10 中：浸入水中
dy0, nw = 2.66, 1.33
Q.append(mc(2,
    r'下圖中，一個楊氏雙縫實驗在空氣中進行時，屏幕上的條紋間距為 2.66 mm。若把整個裝置浸入水中（水的折射率 = 1.33），條紋間距變為多少？',
    r"In the figure, a Young's double-slit experiment is carried out in air and the fringe separation on the screen is 2.66 mm. If the whole set-up is immersed in water (refractive index of water = 1.33), what will the fringe separation become?",
    sf(dy0 / nw, 3) + ' mm', [sf(dy0 * nw, 3) + ' mm', sf(dy0, 3) + ' mm', sf(dy0 / nw ** 2, 3) + ' mm'], 'A',
    r'光進入水中，頻率不變，波長變為 $\lambda_w=\dfrac{\lambda}{n}$。$\Delta y\propto\lambda$，所以 $\Delta y_w=\dfrac{2.66}{1.33}=%s$ mm。B：誤以為波長增大；C：誤以為不變；D：除了兩次 $n$。' % sf(dy0 / nw, 3),
    r'In water the frequency is unchanged and the wavelength becomes $\lambda_w=\dfrac{\lambda}{n}$. Since $\Delta y\propto\lambda$, $\Delta y_w=\dfrac{2.66}{1.33}=%s$ mm. B: wavelength wrongly taken to increase; C: no change assumed; D: divided by $n$ twice.' % sf(dy0 / nw, 3),
    **figs(setup, medium='water')))

# MC11 易：兩種顏色比較
dyr, lr, lb = 3.5, 700, 420
dyb = dyr * lb / lr
Q.append(mc(1,
    r'在同一套楊氏雙縫裝置中，用波長 700 nm 的紅光時條紋間距為 3.5 mm。若改用波長 420 nm 的藍光，條紋間距是多少？',
    r"Using the same Young's double-slit set-up, the fringe separation is 3.5 mm with red light of wavelength 700 nm. What is the fringe separation if blue light of wavelength 420 nm is used instead?",
    sf(dyb, 2) + ' mm', [sf(dyr * lr / lb, 2) + ' mm', sf(dyr, 2) + ' mm', sf(dyr * (lb / lr) ** 2, 2) + ' mm'], 'D',
    r'$\Delta y\propto\lambda$：$\Delta y_b=3.5\times\dfrac{420}{700}=%s$ mm。A：比例倒轉；B：誤以為條紋間距與波長無關；C：誤以為 $\Delta y\propto\lambda^2$。' % sf(dyb, 2),
    r'$\Delta y\propto\lambda$: $\Delta y_b=3.5\times\dfrac{420}{700}=%s$ mm. A: ratio inverted; B: fringe separation wrongly taken as independent of wavelength; C: $\Delta y\propto\lambda^2$ wrongly assumed.' % sf(dyb, 2)))

# MC12 中：中央亮紋至第 4 條亮紋
lam, a, D = 500e-9, 0.50e-3, 1.5
dy = lam * D / a
Q.append(mc(2,
    r'波長 500 nm 的光照射縫距 0.50 mm 的雙縫，屏幕與雙縫相距 1.5 m。中央亮紋的中心與其一邊第 4 條亮紋（中央亮紋不計算在內）的中心相距多遠？',
    r'Light of wavelength 500 nm falls on a double slit of slit separation 0.50 mm. The screen is 1.5 m from the slits. How far is the centre of the central bright fringe from the centre of the 4th bright fringe on one side (not counting the central fringe)?',
    sf(4 * dy * 1e3, 2) + ' mm', [sf(3 * dy * 1e3, 2) + ' mm', sf(5 * dy * 1e3, 2) + ' mm', sf(8 * dy * 1e3, 2) + ' mm'], 'C',
    r'$\Delta y=\dfrac{(500\times10^{-9})(1.5)}{0.50\times10^{-3}}=%s$ mm；第 4 條亮紋距中央 $4\Delta y=%s$ mm。A：$3\Delta y$（把中央亮紋當作第 1 條）；B：$5\Delta y$；D：$8\Delta y$（兩邊第 4 條亮紋之間的距離）。' % (sf(dy * 1e3, 2), sf(4 * dy * 1e3, 2)),
    r'$\Delta y=\dfrac{(500\times10^{-9})(1.5)}{0.50\times10^{-3}}=%s$ mm; the 4th bright fringe is $4\Delta y=%s$ mm from the centre. A: $3\Delta y$ (central fringe counted as the 1st); B: $5\Delta y$; D: $8\Delta y$ (distance between the 4th fringes on both sides).' % (sf(dy * 1e3, 2), sf(4 * dy * 1e3, 2))))

# MC13 中：白光判斷
Q.append(mc(2,
    r'在楊氏雙縫實驗中以白光作光源。下列哪些描述正確？\\(1) 中央亮紋是白色的。\\(2) 離中央較遠的位置，不同顏色的條紋互相重疊，條紋變得模糊。\\(3) 每組彩色條紋中，紫色的一邊離中央亮紋較遠。',
    r"White light is used as the source in a Young's double-slit experiment. Which of the following statements are correct?\\(1) The central bright fringe is white.\\(2) Far from the centre, fringes of different colours overlap and the fringes become blurred.\\(3) In each group of coloured fringes, the violet side is farther from the central fringe.",
    st('12'), [st('13'), st('23'), st('123')], 'A',
    r'(1) 中央程差為零，各色都相長干涉，合成白色。(2) 各色條紋間距不同，離中央愈遠錯開愈多，互相重疊而模糊。(3) 錯：紫光波長最短，$\Delta y$ 最小，所以紫色在內、紅色在外。',
    r'(1) Zero path difference at the centre: all colours interfere constructively to give white. (2) The colours have different fringe separations, so farther out they overlap and the fringes blur. (3) Wrong: violet has the shortest wavelength and smallest $\Delta y$, so violet is on the inner side and red on the outer side.'))

# MC14 中：相干
Q.append(mc(2,
    r'一名學生把兩盞相同的燈泡分別放在雙縫的兩條縫後面，代替單一光源，但在屏幕上看不到穩定的干涉條紋。主要原因是甚麼？',
    r'A student places two identical light bulbs, one behind each slit of a double slit, in place of a single light source. No stable interference fringes are seen on the screen. What is the main reason?',
    ('兩盞燈泡發出的光並非相干光，相位差不斷改變', 'The light from the two bulbs is not coherent; the phase difference keeps changing'),
    [('兩盞燈泡的光強度不相同', 'The intensities of the light from the two bulbs are different'),
     ('兩束光不能在屏幕上相遇', 'The two beams cannot meet on the screen'),
     ('光通過狹縫時不會發生衍射', 'Light does not diffract on passing through the slits')], 'B',
    r'要觀察到穩定的干涉條紋，兩個波源必須相干（頻率相同、相位差恆定）。兩盞獨立燈泡發光的相位隨機改變，相位差不恆定，屏幕上亮暗位置不斷變動，平均起來只見均勻光亮。',
    r'Stable fringes need coherent sources (same frequency, constant phase difference). Two independent bulbs emit light with randomly changing phases, so the bright and dark positions keep shifting and only uniform illumination is seen on average.'))

# MC15 中：微波雙縫
a, D, dy = 0.16, 2.0, 0.25
lam = dy * a / D
Q.append(mc(2,
    r'下圖是一個微波雙縫實驗的俯視圖（不按比例）。發射器 T 對準一塊有兩條狹縫的金屬板，接收器 R 沿直線 XY 移動。P 和 Q 是兩個相鄰的最強訊號位置。圖中標示了狹縫間距、金屬板與 XY 的距離及 PQ。微波的波長是多少？',
    r'The figure shows the top view of a microwave double-slit experiment (not to scale). Transmitter T faces a metal plate with two slits and receiver R is moved along the line XY. P and Q are two adjacent positions of maximum signal. The slit separation, the distance between the plate and XY, and PQ are marked. What is the wavelength of the microwaves?',
    sf(lam * 100, 2) + ' cm', [sf(a * D / dy * 100, 2) + ' cm', sf(dy * D / a * 100, 2) + ' cm', sf(lam * 10, 2) + ' cm'], 'A',
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.16)(0.25)}{2.0}=%s$ m $=%s$ cm。B、C：把公式中的物理量放錯位置；D：m 換算成 cm 時出錯。' % (sf(lam, 2), sf(lam * 100, 2)),
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.16)(0.25)}{2.0}=%s$ m $=%s$ cm. B, C: quantities put in the wrong places in the formula; D: error converting m to cm.' % (sf(lam, 2), sf(lam * 100, 2)),
    **figs(microwave, '16 cm', '2.0 m', '25 cm')))

# MC16 中：程差 2.5λ
Q.append(mc(2,
    r'下圖中，O 是屏幕上的中央亮紋，P 是屏幕上的一點。從縫 S$_1$ 和 S$_2$ 到 P 的程差為 $2.5\lambda$（$\lambda$ 為光的波長）。P 是甚麼位置？',
    r'In the figure, O is the central bright fringe on the screen and P is a point on the screen. The path difference from slits S$_1$ and S$_2$ to P is $2.5\lambda$, where $\lambda$ is the wavelength of the light. What is at P?',
    ('O 一邊的第 3 條暗紋', 'the 3rd dark fringe on one side of O'),
    [('O 一邊的第 2 條暗紋', 'the 2nd dark fringe on one side of O'),
     ('O 一邊的第 2 條亮紋', 'the 2nd bright fringe on one side of O'),
     ('O 一邊的第 3 條亮紋', 'the 3rd bright fringe on one side of O')], 'D',
    r'程差是半波長的奇數倍，兩波反相到達，發生相消干涉，所以是暗紋。暗紋程差 $0.5\lambda,1.5\lambda,2.5\lambda,\ldots$，$2.5\lambda$ 是第 3 條暗紋。',
    r'The path difference is an odd number of half wavelengths, so the waves arrive in antiphase and interfere destructively: a dark fringe. Dark fringes have path differences $0.5\lambda,1.5\lambda,2.5\lambda,\ldots$, so $2.5\lambda$ is the 3rd dark fringe.',
    **figs(setup, S12=True, O=True, P=('P', 1.25))))

# MC17 中：亮紋 P 到暗紋 Q
pq = 8.75
dy = pq / 3.5
Q.append(mc(2,
    r'下圖顯示屏幕上的干涉條紋。P 是中央亮紋的中心，Q 是一條暗紋的中心。P 和 Q 相距 8.75 mm。條紋間距是多少？',
    r'The figure shows the interference fringes on a screen. P is the centre of the central bright fringe and Q is the centre of a dark fringe. P and Q are 8.75 mm apart. What is the fringe separation?',
    sf(dy, 3) + ' mm', [sf(pq / 3, 3) + ' mm', sf(pq / 4, 3) + ' mm', sf(pq / 7, 3) + ' mm'], 'C',
    r'由 P 數起，Q 位於第 3 和第 4 條亮紋之間，與 P 相距 $3.5\Delta y$：$\Delta y=\dfrac{8.75}{3.5}=%s$ mm。A：當成 3 個間距；B：當成 4 個間距；D：把亮紋和暗紋都當成一個間距（7 個）。' % sf(dy, 3),
    r'Counting from P, Q lies between the 3rd and 4th bright fringes, so PQ $=3.5\Delta y$: $\Delta y=\dfrac{8.75}{3.5}=%s$ mm. A: 3 spacings; B: 4 spacings; D: bright and dark fringes each counted as one spacing (7).' % sf(dy, 3),
    **figs(strip, 9, 1.05, dim=(4, 7.5, '8.75 mm'), labels={4: 'P'}, dark=[(7.5, 'Q')])))

# MC18 中：求液體折射率
d1, d2 = 3.00, 2.25
nl = d1 / d2
Q.append(mc(2,
    r'一個楊氏雙縫實驗在空氣中進行時，條紋間距為 3.00 mm。把整個裝置浸入某透明液體後，條紋間距變為 2.25 mm。液體的折射率是多少？',
    r"A Young's double-slit experiment carried out in air gives a fringe separation of 3.00 mm. When the whole set-up is immersed in a transparent liquid, the fringe separation becomes 2.25 mm. What is the refractive index of the liquid?",
    sf(nl, 3), [sf(d2 / d1, 3), sf(nl ** 2, 3), sf(math.sqrt(nl), 3)], 'B',
    r'$\Delta y\propto\lambda$，而 $\lambda_\text{液}=\dfrac{\lambda}{n}$，所以 $n=\dfrac{3.00}{2.25}=%s$。A：比例倒轉（折射率不可小於 1）；C、D：誤以為 $\Delta y$ 與 $n^2$ 或 $\sqrt n$ 有關。' % sf(nl, 3),
    r'$\Delta y\propto\lambda$ and $\lambda_\text{liquid}=\dfrac{\lambda}{n}$, so $n=\dfrac{3.00}{2.25}=%s$. A: ratio inverted (refractive index cannot be less than 1); C, D: $\Delta y$ wrongly related to $n^2$ or $\sqrt n$.' % sf(nl, 3)))

# MC19 難：兩種波長亮紋重疊
l1, l2, a, D = 700e-9, 420e-9, 0.40e-3, 1.2
dy1, dy2 = l1 * D / a, l2 * D / a
co = 3 * dy1
assert abs(3 * l1 - 5 * l2) < 1e-15
Q.append(mc(3,
    r'一束只含波長 700 nm 及 420 nm 兩種光的光照射縫距 0.40 mm 的雙縫，屏幕與雙縫相距 1.2 m。除中央亮紋外，兩種光的亮紋第一次重疊的位置與中央亮紋相距多遠？',
    r'A beam of light containing only two wavelengths, 700 nm and 420 nm, falls on a double slit of slit separation 0.40 mm. The screen is 1.2 m from the slits. Apart from the central fringe, how far from the central fringe do the bright fringes of the two colours first coincide?',
    sf(co * 1e3, 2) + ' mm', [sf(dy1 * 1e3, 2) + ' mm', sf(dy2 * 1e3, 2) + ' mm', sf(5 * dy1 * 1e3, 3) + ' mm'], 'D',
    r'$\Delta y_{700}=\dfrac{(700\times10^{-9})(1.2)}{0.40\times10^{-3}}=%s$ mm，$\Delta y_{420}=%s$ mm。重疊時 $n_1(700)=n_2(420)$，最小整數解 $n_1=3$、$n_2=5$，距離 $=3\times%s=%s$ mm。A、B 只是其中一種光的條紋間距；C：$5\Delta y_{700}$（把 $n$ 配錯）。' % (sf(dy1 * 1e3, 2), sf(dy2 * 1e3, 3), sf(dy1 * 1e3, 2), sf(co * 1e3, 2)),
    r'$\Delta y_{700}=\dfrac{(700\times10^{-9})(1.2)}{0.40\times10^{-3}}=%s$ mm, $\Delta y_{420}=%s$ mm. Coincidence needs $n_1(700)=n_2(420)$; the smallest integers are $n_1=3$, $n_2=5$, so the distance $=3\times%s=%s$ mm. A, B are the fringe separations of one colour only; C: $5\Delta y_{700}$ (orders mismatched).' % (sf(dy1 * 1e3, 2), sf(dy2 * 1e3, 3), sf(dy1 * 1e3, 2), sf(co * 1e3, 2))))

# MC20 難：判斷題（改變裝置）
Q.append(mc(3,
    r'一個楊氏雙縫實驗使用紅色激光，在空氣中進行。下列哪些描述正確？\\(1) 把激光移近雙縫（雙縫與屏幕的距離不變），條紋間距不變。\\(2) 改用綠色激光，條紋間距減小。\\(3) 把整個裝置浸入水中，條紋間距增大。',
    r"A Young's double-slit experiment using a red laser is carried out in air. Which of the following statements are correct?\\(1) If the laser is moved closer to the double slit (slit-to-screen distance unchanged), the fringe separation is unchanged.\\(2) If a green laser is used instead, the fringe separation decreases.\\(3) If the whole set-up is immersed in water, the fringe separation increases.",
    st('12'), [st('1'), st('2'), st('23')], 'C',
    r'(1) $\Delta y=\dfrac{\lambda D}{a}$ 與光源和雙縫的距離無關。(2) 綠光波長較短，$\Delta y$ 減小。(3) 錯：水中波長 $\dfrac{\lambda}{n}$ 較短，$\Delta y$ 減小。',
    r'(1) $\Delta y=\dfrac{\lambda D}{a}$ does not depend on the source-to-slit distance. (2) Green light has a shorter wavelength, so $\Delta y$ decreases. (3) Wrong: in water the wavelength $\dfrac{\lambda}{n}$ is shorter, so $\Delta y$ decreases.'))

# MC21 難：兩邊亮紋 → λ
tot, a, D = 12.5e-3, 0.36e-3, 1.5
dy = tot / 5
lam = dy * a / D
Q.append(mc(3,
    r'下圖顯示雙縫干涉實驗中屏幕上的條紋，O 是中央亮紋。X 是 O 一邊的第 2 條亮紋，Y 是 O 另一邊的第 3 條亮紋（中央亮紋不計算在內）。圖中標示了 X 和 Y 中心的距離。若縫距為 0.36 mm，雙縫與屏幕相距 1.5 m，光的波長是多少？',
    r'The figure shows the fringes on the screen in a double-slit experiment. O is the central bright fringe. X is the 2nd bright fringe on one side of O and Y is the 3rd bright fringe on the other side (not counting the central fringe). The distance between the centres of X and Y is marked. If the slit separation is 0.36 mm and the screen is 1.5 m from the slits, what is the wavelength of the light?',
    sf(lam * 1e9, 3) + ' nm', [sf(tot / 6 * a / D * 1e9, 3) + ' nm', sf(tot / 4 * a / D * 1e9, 3) + ' nm', sf(tot / 1 * a / D * 1e9, 3) + ' nm'], 'A',
    r'X 至 O 有 2 個間距，O 至 Y 有 3 個間距，共 5 個：$\Delta y=\dfrac{12.5}{5}=2.5$ mm。$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.36\times10^{-3})(2.5\times10^{-3})}{1.5}=%s$ m $=%s$ nm。B：除以 6（亮紋數目）；C：除以 4；D：除以 $3-2=1$。' % (sci(lam, 3), sf(lam * 1e9, 3)),
    r'X to O is 2 spacings and O to Y is 3 spacings, 5 in total: $\Delta y=\dfrac{12.5}{5}=2.5$ mm. $\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.36\times10^{-3})(2.5\times10^{-3})}{1.5}=%s$ m $=%s$ nm. B: divided by 6 (number of fringes); C: divided by 4; D: divided by $3-2=1$.' % (sci(lam, 3), sf(lam * 1e9, 3)),
    **figs(strip, 7, 1.15, dim=(1, 6, '12.5 mm'), labels={1: 'X', 3: 'O', 6: 'Y'})))

# MC22 難：百分比變化
r = 1.2 / 0.8
Q.append(mc(3,
    r'在楊氏雙縫實驗中，雙縫間距減少 20\%，雙縫與屏幕的距離增加 20\%，波長不變。條紋間距的百分比變化是多少？',
    r"In a Young's double-slit experiment, the slit separation is decreased by 20\% and the slit-to-screen distance is increased by 20\%, with the wavelength unchanged. What is the percentage change in the fringe separation?",
    r'增加 50\%', [r'增加 40\%', r'增加 44\%', r'不變'], 'B',
    r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{1.2}{0.8}=%s$，即增加 50\%%。A：把兩個百分比直接相加；C：誤算成 $1.2\times1.2$；D：誤以為兩者互相抵消。' % sf(r, 2),
    r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{1.2}{0.8}=%s$, i.e. an increase of 50\%%. A: the two percentages simply added; C: $1.2\times1.2$ used; D: the two changes wrongly assumed to cancel.' % sf(r, 2)))
Q[-1].pop('opts')
Q[-1]['opts_zh'] = [r'增加 40\%', r'增加 50\%', r'增加 44\%', r'不變']
Q[-1]['opts_en'] = [r'increases by 40\%', r'increases by 50\%', r'increases by 44\%', r'no change']
CHECK[-1] = (Q[-1]['opts_zh'], r'增加 50\%', 'B')
CHECK.append((Q[-1]['opts_en'], r'increases by 50\%', 'B'))
assert abs(r - 1.5) < 1e-12

# =====================================================================
# SQ
# =====================================================================
# SQ1 易
lam, a, D = 632e-9, 0.40e-3, 2.5
dy = lam * D / a
Q.append(sq(1,
    r'下圖顯示一個楊氏雙縫實驗的裝置（不按比例），圖中標示了激光的波長、雙縫間距及雙縫與屏幕的距離。屏幕上出現亮暗相間的條紋。',
    r"The figure shows the set-up of a Young's double-slit experiment (not to scale). The wavelength of the laser light, the slit separation and the slit-to-screen distance are marked. Alternate bright and dark fringes appear on the screen.",
    [P(2, 3, r'解釋屏幕上亮紋如何形成。', r'Explain how the bright fringes are formed on the screen.',
       r'從兩條縫到亮紋位置的程差是波長的整數倍（$n\lambda$），兩列光波同相到達 \quad 1\\發生相長干涉，形成亮紋 \quad 1',
       r'The path difference from the two slits is a whole number of wavelengths ($n\lambda$), so the waves arrive in phase \quad 1\\Constructive interference occurs, giving a bright fringe \quad 1', '1+1'),
     P(2, 3, r'計算屏幕上的條紋間距。', r'Calculate the fringe separation on the screen.',
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(632\times10^{-9})(2.5)}{0.40\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3)),
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(632\times10^{-9})(2.5)}{0.40\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3)), '1M+1A')],
    **figs(setup, lam='632 nm', a='0.40 mm', D='2.5 m')))

# SQ2 易：條紋圖
tot, n, a, D = 15.6e-3, 7, 0.30e-3, 1.20
dy = tot / (n - 1)
lam = dy * a / D
Q.append(sq(1,
    r'在楊氏雙縫實驗中，單色光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.20 m。下圖顯示屏幕上的條紋，圖中標示了第一條至最後一條亮紋中心的距離。',
    r"In a Young's double-slit experiment, monochromatic light falls on a double slit of slit separation 0.30 mm. The screen is 1.20 m from the slits. The figure shows the fringes on the screen, with the distance between the centres of the first and the last bright fringes marked.",
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'7 條亮紋有 6 個間距：$\Delta y=\dfrac{15.6}{6}=%s$ mm \quad 1A' % sf(dy * 1e3, 2),
       r'7 bright fringes give 6 spacings: $\Delta y=\dfrac{15.6}{6}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.30\times10^{-3})(2.6\times10^{-3})}{1.20}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.30\times10^{-3})(2.6\times10^{-3})}{1.20}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)), '1M+1A'),
     P(1, 1, r'這種光最可能是甚麼顏色？', r'What is the most likely colour of this light?',
       r'紅色 \quad 1A', r'red \quad 1A', '1A')],
    **figs(strip, n, 1.25, dim=(0, n - 1, '15.6 mm'))))
assert sf(lam * 1e9, 2) == '650'

# SQ3 易：白光
Q.append(sq(1,
    r'在楊氏雙縫實驗中，一名學生以白光源代替激光，照射雙縫。',
    r"In a Young's double-slit experiment, a student replaces the laser with a white light source to illuminate the double slit.",
    [P(2, 3, r'描述屏幕上看到的圖樣。', r'Describe the pattern seen on the screen.',
       r'中央是白色亮紋 \quad 1\\兩旁是數條彩色條紋，每條紫色在內、紅色在外（離中央愈遠愈模糊） \quad 1',
       r'A white central bright fringe \quad 1\\A few coloured fringes on each side, violet on the inner side and red on the outer side (becoming blurred farther out) \quad 1', '1+1'),
     P(2, 3, r'解釋為何中央亮紋是白色的。', r'Explain why the central bright fringe is white.',
       r'中央位置與兩條縫的距離相等，所有波長的程差都是零 \quad 1\\所有顏色都在該處發生相長干涉，合成白色 \quad 1',
       r'The centre is equidistant from the two slits, so the path difference is zero for all wavelengths \quad 1\\All colours interfere constructively there and combine to give white \quad 1', '1+1'),
     P(2, 2, r'學生在光源前先後放置紅色和藍色濾光片。哪一種濾光片得到的條紋間距較大？解釋你的答案。',
       r'The student places a red filter and then a blue filter in front of the source. Which filter gives the larger fringe separation? Explain your answer.',
       r'紅色濾光片 \quad 1\\紅光波長較長，而 $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$ \quad 1',
       r'The red filter \quad 1\\Red light has a longer wavelength and $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$ \quad 1', '1+1')]))

# SQ4 易：微波
lam, a, D = 0.030, 0.12, 1.6
dy = lam * D / a
Q.append(sq(1,
    r'下圖是一個微波雙縫干涉實驗的俯視圖（不按比例）。發射器 T 發出波長 3.0 cm 的微波，射向一塊有兩條狹縫的金屬板。接收器 R 沿與金屬板平行的直線 XY 移動。圖中標示了狹縫間距及金屬板與 XY 的距離。',
    r'The figure shows the top view of a microwave double-slit interference experiment (not to scale). Transmitter T emits microwaves of wavelength 3.0 cm towards a metal plate with two slits. Receiver R is moved along a line XY parallel to the plate. The slit separation and the distance between the plate and XY are marked.',
    [P(2, 3, r'描述 R 沿 XY 移動時接收到的訊號如何改變。', r'Describe how the signal received by R changes as R moves along XY.',
       r'訊號強弱交替改變 \quad 1\\最強訊號（相長干涉）與最弱訊號（相消干涉）的位置交替出現 \quad 1',
       r'The signal strength alternates \quad 1\\Positions of maximum (constructive interference) and minimum (destructive interference) signal alternate \quad 1', '1+1'),
     P(2, 3, r'求兩個相鄰最強訊號位置之間的距離。', r'Find the distance between two adjacent positions of maximum signal.',
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(0.030)(1.6)}{0.12}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dy, 2),
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(0.030)(1.6)}{0.12}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dy, 2), '1M+1A'),
     P(1, 2, r'若用金屬片遮住其中一條狹縫，R 沿 XY 移動時的訊號會怎樣？', r'If one slit is covered with a metal sheet, how will the signal change as R moves along XY?',
       r'不再出現強弱交替（沒有干涉），訊號只隨位置逐漸改變 \quad 1',
       r'No more alternate maxima and minima (no interference); the signal only varies gradually with position \quad 1', '1')],
    **figs(microwave, '12 cm', '1.6 m')))

# SQ5 中：實驗步驟
tot, n, a, D = 21.6e-3, 10, 0.25e-3, 1.0
dy = tot / (n - 1)
lam = dy * a / D
Q.append(sq(2,
    r'一名學生用激光、縫距 0.25 mm 的雙縫及一塊與雙縫相距 1.0 m 的屏幕，量度激光的波長。',
    r'A student measures the wavelength of a laser using a double slit of slit separation 0.25 mm and a screen placed 1.0 m from the double slit.',
    [P(2, 3, r'描述如何準確量度條紋間距。', r'Describe how to measure the fringe separation accurately.',
       r'用米尺量度相隔多條亮紋（例如第 1 條至第 10 條）中心之間的總距離 \quad 1\\再除以間距數目（亮紋數目 − 1），以減少百分誤差 \quad 1',
       r'Use a metre rule to measure the total distance across many bright fringes (e.g. from the centre of the 1st to the 10th) \quad 1\\Divide by the number of spacings (number of fringes − 1) to reduce the percentage error \quad 1', '1+1'),
     P(1, 2, r'學生量得第 1 條至第 10 條亮紋中心相距 21.6 mm。求條紋間距。', r'The student finds that the centres of the 1st and the 10th bright fringes are 21.6 mm apart. Find the fringe separation.',
       r'$\Delta y=\dfrac{21.6}{9}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), r'$\Delta y=\dfrac{21.6}{9}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), '1A'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.4\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.4\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)), '1M+1A'),
     P(1, 2, r'為何雙縫與屏幕的距離應較大？', r'Why should the distance between the double slit and the screen be large?',
       r'$D$ 較大則 $\Delta y$ 較大，量度的百分誤差較小 \quad 1', r'A larger $D$ gives a larger $\Delta y$, so the percentage error in measurement is smaller \quad 1', '1')]))
assert sf(lam * 1e9, 2) == '600'

# SQ6 中：浸入水中
lam, a, D, nw = 600e-9, 0.20e-3, 1.5, 1.33
dy = lam * D / a
Q.append(sq(2,
    r'下圖顯示一個楊氏雙縫實驗（不按比例），實驗先在空氣中進行。圖中標示了光在空氣中的波長、雙縫間距及雙縫與屏幕的距離。',
    r"The figure shows a Young's double-slit experiment (not to scale), first carried out in air. The wavelength of the light in air, the slit separation and the slit-to-screen distance are marked.",
    [P(2, 3, r'求屏幕上的條紋間距。', r'Find the fringe separation on the screen.',
       r'$\Delta y=\dfrac{(600\times10^{-9})(1.5)}{0.20\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy * 1e3, 2),
       r'$\Delta y=\dfrac{(600\times10^{-9})(1.5)}{0.20\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy * 1e3, 2), '1M+1A'),
     P(3, 4, r'把整個裝置浸入水中（水的折射率 = 1.33）。求光在水中的波長，以及新的條紋間距。',
       r'The whole set-up is immersed in water (refractive index of water = 1.33). Find the wavelength of the light in water and the new fringe separation.',
       r'$\lambda_w=\dfrac{600}{1.33}=%s$ nm \quad 1A\\$\Delta y_w=\dfrac{\lambda_w D}{a}$ 或 $\dfrac{%s}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % (sf(lam / nw * 1e9, 3), sf(dy * 1e3, 2), sf(dy / nw * 1e3, 3)),
       r'$\lambda_w=\dfrac{600}{1.33}=%s$ nm \quad 1A\\$\Delta y_w=\dfrac{\lambda_w D}{a}$ or $\dfrac{%s}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % (sf(lam / nw * 1e9, 3), sf(dy * 1e3, 2), sf(dy / nw * 1e3, 3)), '1A+1M+1A'),
     P(1, 1, r'光在水中的頻率比在空氣中的大、小還是相同？', r'Is the frequency of the light in water greater than, smaller than or the same as that in air?',
       r'相同 \quad 1A', r'the same \quad 1A', '1A')],
    **figs(setup, lam='600 nm', a='0.20 mm', D='1.5 m')))

# SQ7 中：程差
lam, a, D = 540e-9, 0.30e-3, 1.2
dy = lam * D / a
Q.append(sq(2,
    r'下圖顯示一個雙縫干涉實驗（不按比例）。O 是屏幕上的中央亮紋，P 是 O 上方的第 2 條暗紋。所用光的波長為 540 nm，雙縫間距為 0.30 mm，雙縫與屏幕相距 1.2 m。',
    r'The figure shows a double-slit interference experiment (not to scale). O is the central bright fringe on the screen and P is the 2nd dark fringe above O. The wavelength of the light is 540 nm, the slit separation is 0.30 mm and the slit-to-screen distance is 1.2 m.',
    [P(2, 2, r'以 $\lambda$ 表示程差 S$_2$P − S$_1$P，並求其數值。', r'Express the path difference S$_2$P − S$_1$P in terms of $\lambda$ and find its value.',
       r'S$_2$P − S$_1$P $=1.5\lambda$ \quad 1A\\$=1.5\times540=%s$ nm \quad 1A' % sf(1.5 * 540, 3),
       r'S$_2$P − S$_1$P $=1.5\lambda$ \quad 1A\\$=1.5\times540=%s$ nm \quad 1A' % sf(1.5 * 540, 3), '1A+1A'),
     P(2, 2, r'屏幕上 Q 點的程差為 $3\lambda$。Q 是亮紋還是暗紋？說明 Q 是 O 一邊的第幾條。', r'The path difference at point Q on the screen is $3\lambda$. Is Q a bright or a dark fringe? State which fringe it is on one side of O.',
       r'亮紋（相長干涉） \quad 1\\O 一邊的第 3 條亮紋 \quad 1', r'A bright fringe (constructive interference) \quad 1\\The 3rd bright fringe on one side of O \quad 1', '1+1'),
     P(2, 3, r'求 O 與 P 的距離。', r'Find the distance between O and P.',
       r'$\Delta y=\dfrac{(540\times10^{-9})(1.2)}{0.30\times10^{-3}}=%s$ mm \quad 1M\\OP $=1.5\Delta y=%s$ mm \quad 1A' % (sf(dy * 1e3, 3), sf(1.5 * dy * 1e3, 3)),
       r'$\Delta y=\dfrac{(540\times10^{-9})(1.2)}{0.30\times10^{-3}}=%s$ mm \quad 1M\\OP $=1.5\Delta y=%s$ mm \quad 1A' % (sf(dy * 1e3, 3), sf(1.5 * dy * 1e3, 3)), '1M+1A')],
    **figs(setup, S12=True, O=True, P=('P', 1.0))))

# SQ8 中：遮縫及改縫距
Q.append(sq(2,
    r'在楊氏雙縫實驗中，綠色激光照射雙縫，屏幕上出現清晰的干涉條紋。',
    r"In a Young's double-slit experiment, a green laser illuminates a double slit and clear interference fringes appear on the screen.",
    [P(2, 3, r'用黑紙遮住其中一條縫。描述屏幕上的變化並加以解釋。', r'One slit is covered with black paper. Describe and explain the change on the screen.',
       r'干涉條紋消失，只見一片較闊的光亮區域 \quad 1\\只有一個波源，不能發生干涉；光經單縫衍射而散開 \quad 1',
       r'The fringes disappear and only a broad bright region is seen \quad 1\\There is only one source so no interference occurs; light spreads out by diffraction at the single slit \quad 1', '1+1'),
     P(2, 2, r'移走黑紙，再改用縫距較大的雙縫。條紋會有甚麼改變？解釋你的答案。', r'The paper is removed and a double slit of larger slit separation is used. How will the fringes change? Explain your answer.',
       r'條紋間距減小（條紋較密） \quad 1\\$\Delta y=\dfrac{\lambda D}{a}$，$a$ 增大則 $\Delta y$ 減小 \quad 1',
       r'The fringe separation decreases (fringes closer together) \quad 1\\$\Delta y=\dfrac{\lambda D}{a}$, so a larger $a$ gives a smaller $\Delta y$ \quad 1', '1+1'),
     P(1, 2, r'為何雙縫實驗中兩條縫要由同一光源照射？', r'Why must the two slits be illuminated by the same source?',
       r'令兩條縫成為相干波源（相位差恆定），才能形成穩定的干涉條紋 \quad 1',
       r'So that the two slits act as coherent sources (constant phase difference) and a stable interference pattern is formed \quad 1', '1')]))

# SQ9 中：兩種激光
tot, n, lr, lg, D = 13.2, 5, 660, 532, 1.5
dyr = tot / (n - 1)
dyg = dyr * lg / lr
Dn = D * lr / lg
Q.append(sq(2,
    r'一套楊氏雙縫裝置中，雙縫與屏幕相距 1.5 m。先用波長 660 nm 的紅色激光，屏幕上的條紋如下圖所示，圖中標示了第一條至最後一條亮紋中心的距離。然後改用波長 532 nm 的綠色激光，雙縫不變。',
    r"In a Young's double-slit set-up, the double slit is 1.5 m from the screen. A red laser of wavelength 660 nm is used first and the fringes on the screen are shown in the figure, with the distance between the centres of the first and the last bright fringes marked. A green laser of wavelength 532 nm is then used with the same double slit.",
    [P(1, 2, r'求紅光的條紋間距。', r'Find the fringe separation for the red light.',
       r'$\Delta y_r=\dfrac{13.2}{4}=%s$ mm \quad 1A' % sf(dyr, 2), r'$\Delta y_r=\dfrac{13.2}{4}=%s$ mm \quad 1A' % sf(dyr, 2), '1A'),
     P(2, 3, r'求綠光的條紋間距。', r'Find the fringe separation for the green light.',
       r'$\Delta y\propto\lambda$：$\Delta y_g=3.3\times\dfrac{532}{660}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dyg, 3),
       r'$\Delta y\propto\lambda$: $\Delta y_g=3.3\times\dfrac{532}{660}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dyg, 3), '1M+1A'),
     P(2, 3, r'使用綠光時，屏幕應向哪個方向移動多遠，條紋間距才會回復至紅光時的數值？', r'With the green light, in which direction and by how much should the screen be moved so that the fringe separation returns to that of the red light?',
       r'$D^{\prime}=1.5\times\dfrac{660}{532}=%s$ m \quad 1M\\屏幕移離雙縫 $%s$ m \quad 1A' % (sf(Dn, 3), sf(Dn - D, 2)),
       r'$D^{\prime}=1.5\times\dfrac{660}{532}=%s$ m \quad 1M\\Move the screen %s m away from the slits \quad 1A' % (sf(Dn, 3), sf(Dn - D, 2)), '1M+1A')],
    **figs(strip, n, 1.5, dim=(0, n - 1, '13.2 mm'))))

# SQ10 中：數據表
lam, a = 580e-9, 0.50e-3
Ds = [0.80, 1.00, 1.20, 1.40]
dys = [lam * d / a * 1e3 for d in Ds]
vals = [sf(v, 3) for v in dys]
ratios = [float(v) / d for v, d in zip(vals, Ds)]
k = 1.16
lam_f = k * 1e-3 * a
Q.append(sq(2,
    r'一名學生用縫距 0.50 mm 的雙縫做楊氏雙縫實驗，改變雙縫與屏幕的距離 $D$，並量度條紋間距 $\Delta y$，結果如下表。',
    r"A student performs a Young's double-slit experiment with a double slit of slit separation 0.50 mm. The slit-to-screen distance $D$ is varied and the fringe separation $\Delta y$ is measured. The results are shown in the table.",
    [P(2, 3, r'利用表中數據，證明 $\Delta y$ 與 $D$ 成正比。', r'Use the data in the table to show that $\Delta y$ is directly proportional to $D$.',
       r'計算每組 $\dfrac{\Delta y}{D}$：%s（mm m$^{-1}$） \quad 1\\比值大致不變（約 1.16 mm m$^{-1}$），所以 $\Delta y\propto D$ \quad 1' % '、'.join(sf(x, 3) for x in ratios),
       r'Calculate $\dfrac{\Delta y}{D}$ for each set: %s (mm m$^{-1}$) \quad 1\\The ratio is nearly constant (about 1.16 mm m$^{-1}$), so $\Delta y\propto D$ \quad 1' % ', '.join(sf(x, 3) for x in ratios), '1+1'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\dfrac{\Delta y}{D}=\dfrac{\lambda}{a}$，$\lambda=(1.16\times10^{-3})(0.50\times10^{-3})$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam_f, 2), sf(lam_f * 1e9, 2)),
       r'$\dfrac{\Delta y}{D}=\dfrac{\lambda}{a}$, $\lambda=(1.16\times10^{-3})(0.50\times10^{-3})$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam_f, 2), sf(lam_f * 1e9, 2)), '1M+1A'),
     P(1, 2, r'預測當 $D=2.00$ m 時的條紋間距。', r'Predict the fringe separation when $D=2.00$ m.',
       r'$\Delta y=1.16\times2.00=%s$ mm \quad 1A' % sf(1.16 * 2, 3), r'$\Delta y=1.16\times2.00=%s$ mm \quad 1A' % sf(1.16 * 2, 3), '1A')],
    fig_zh=table('zh', [('$D$ / m', ['%.2f' % d for d in Ds]), (r'$\Delta y$ / mm', vals)]),
    fig_en=table('en', [('$D$ / m', ['%.2f' % d for d in Ds]), (r'$\Delta y$ / mm', vals)])))
assert all(abs(x - 1.16) < 0.006 for x in ratios)

# SQ11 中：條紋圖中央 O 及 X
ox, a, D = 9.6e-3, 0.40e-3, 2.0
dy = ox / 4
lam = dy * a / D
Q.append(sq(2,
    r'下圖顯示雙縫干涉實驗中屏幕上的條紋。O 是中央亮紋，X 是 O 右邊的第 4 條亮紋（中央亮紋不計算在內）。圖中標示了 O 和 X 中心的距離。雙縫間距為 0.40 mm，雙縫與屏幕相距 2.0 m。',
    r'The figure shows the fringes on the screen in a double-slit interference experiment. O is the central bright fringe and X is the 4th bright fringe to the right of O (not counting the central fringe). The distance between the centres of O and X is marked. The slit separation is 0.40 mm and the slit-to-screen distance is 2.0 m.',
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'$\Delta y=\dfrac{9.6}{4}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), r'$\Delta y=\dfrac{9.6}{4}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.40\times10^{-3})(2.4\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.40\times10^{-3})(2.4\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)), '1M+1A'),
     P(2, 3, r'求 O 與 O 左邊第 2 條暗紋的距離。', r'Find the distance between O and the 2nd dark fringe to the left of O.',
       r'第 2 條暗紋距 O $1.5\Delta y$ \quad 1M\\$=1.5\times2.4=%s$ mm \quad 1A' % sf(1.5 * dy * 1e3, 2),
       r'The 2nd dark fringe is $1.5\Delta y$ from O \quad 1M\\$=1.5\times2.4=%s$ mm \quad 1A' % sf(1.5 * dy * 1e3, 2), '1M+1A')],
    **figs(strip, 9, 1.05, dim=(4, 8, '9.6 mm'), labels={4: 'O', 8: 'X'})))
assert sf(lam * 1e9, 2) == '480'

# SQ12 中：相干與激光
lam, a, D = 635e-9, 0.50e-3, 3.0
dy = lam * D / a
Q.append(sq(2,
    r'早期的雙縫實驗用一盞燈泡加一條單縫作光源，現代實驗多用激光。',
    r'Early double-slit experiments used a lamp with a single slit as the source; modern experiments usually use a laser.',
    [P(2, 3, r'一名學生在每條縫後各放一盞相同的燈泡，卻看不到干涉條紋。解釋原因。', r'A student places an identical lamp behind each slit but sees no interference fringes. Explain why.',
       r'兩盞燈泡發出的光並非相干光，相位差不恆定 \quad 1\\亮紋和暗紋的位置不斷改變，看不到穩定的條紋 \quad 1',
       r'The light from the two lamps is not coherent; the phase difference is not constant \quad 1\\The positions of bright and dark fringes keep changing, so no stable pattern is seen \quad 1', '1+1'),
     P(2, 2, r'寫出激光適合用於這個實驗的兩個特性。', r'State two properties of laser light that make it suitable for this experiment.',
       r'單色（只有一種波長） \quad 1\\相干／光強度高、光束集中（任答兩項） \quad 1',
       r'Monochromatic (single wavelength) \quad 1\\Coherent / high intensity, narrow beam (any two) \quad 1', '1+1'),
     P(2, 3, r'波長 635 nm 的激光照射縫距 0.50 mm 的雙縫，屏幕與雙縫相距 3.0 m。求條紋間距。', r'A laser of wavelength 635 nm falls on a double slit of slit separation 0.50 mm. The screen is 3.0 m from the slits. Find the fringe separation.',
       r'$\Delta y=\dfrac{(635\times10^{-9})(3.0)}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy * 1e3, 3),
       r'$\Delta y=\dfrac{(635\times10^{-9})(3.0)}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy * 1e3, 3), '1M+1A')]))

# SQ13 難：兩種波長重疊
l1, l2, a, D = 480e-9, 640e-9, 0.32e-3, 1.6
d1, d2 = l1 * D / a, l2 * D / a
co = 4 * d1
assert abs(4 * l1 - 3 * l2) < 1e-15
Q.append(sq(3,
    r'一個光源只發出波長 480 nm 和 640 nm 兩種光。這光源照射縫距 0.32 mm 的雙縫，屏幕與雙縫相距 1.6 m。',
    r'A light source emits only two wavelengths, 480 nm and 640 nm. It illuminates a double slit of slit separation 0.32 mm, and the screen is 1.6 m from the slits.',
    [P(2, 3, r'求兩種光各自的條紋間距。', r'Find the fringe separation for each wavelength.',
       r'$\Delta y_{480}=\dfrac{(480\times10^{-9})(1.6)}{0.32\times10^{-3}}=%s$ mm \quad 1A\\$\Delta y_{640}=%s$ mm \quad 1A' % (sf(d1 * 1e3, 2), sf(d2 * 1e3, 2)),
       r'$\Delta y_{480}=\dfrac{(480\times10^{-9})(1.6)}{0.32\times10^{-3}}=%s$ mm \quad 1A\\$\Delta y_{640}=%s$ mm \quad 1A' % (sf(d1 * 1e3, 2), sf(d2 * 1e3, 2)), '1A+1A'),
     P(2, 3, r'除中央亮紋外，兩種光的亮紋第一次重疊的位置與中央亮紋相距多遠？', r'Apart from the central fringe, how far from the central fringe do the bright fringes of the two wavelengths first coincide?',
       r'$4\times2.4=3\times3.2$（480 nm 第 4 條與 640 nm 第 3 條） \quad 1M\\距離 $=%s$ mm \quad 1A' % sf(co * 1e3, 2),
       r'$4\times2.4=3\times3.2$ (4th fringe of 480 nm and 3rd fringe of 640 nm) \quad 1M\\Distance $=%s$ mm \quad 1A' % sf(co * 1e3, 2), '1M+1A'),
     P(2, 3, r'若改用白光，屏幕上只能看到中央附近少數幾條彩色條紋。解釋原因。', r'If white light is used instead, only a few coloured fringes near the centre can be seen. Explain why.',
       r'不同波長的條紋間距不同 \quad 1\\離中央愈遠，各色亮紋錯開並互相重疊，混合後看不出條紋 \quad 1',
       r'Different wavelengths have different fringe separations \quad 1\\Farther from the centre the coloured fringes shift apart and overlap, mixing so that no fringes can be distinguished \quad 1', '1+1')]))

# SQ14 難：浸入液體後移動屏幕
dy0, a, D, nl = 1.8e-3, 0.35e-3, 1.2, 1.40
lam = dy0 * a / D
dyl = dy0 / nl
Dl = D * nl
Q.append(sq(3,
    r'下圖顯示一個在空氣中進行的楊氏雙縫實驗（不按比例），圖中標示了雙縫間距、雙縫與屏幕的距離及條紋間距。',
    r"The figure shows a Young's double-slit experiment carried out in air (not to scale). The slit separation, the slit-to-screen distance and the fringe separation are marked.",
    [P(2, 3, r'求光在空氣中的波長。', r'Find the wavelength of the light in air.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.35\times10^{-3})(1.8\times10^{-3})}{1.2}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 3), sf(lam * 1e9, 3)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.35\times10^{-3})(1.8\times10^{-3})}{1.2}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 3), sf(lam * 1e9, 3)), '1M+1A'),
     P(2, 3, r'把整個裝置浸入折射率為 1.40 的液體中。求新的條紋間距。', r'The whole set-up is immersed in a liquid of refractive index 1.40. Find the new fringe separation.',
       r'$\lambda_\text{液}=\dfrac{\lambda}{1.40}$，所以 $\Delta y^{\prime}=\dfrac{1.8}{1.40}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dyl * 1e3, 3),
       r'$\lambda_\text{liquid}=\dfrac{\lambda}{1.40}$, so $\Delta y^{\prime}=\dfrac{1.8}{1.40}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dyl * 1e3, 3), '1M+1A'),
     P(2, 3, r'在液體中，雙縫與屏幕的距離要改為多少，條紋間距才會回復至 1.8 mm？', r'In the liquid, what should the slit-to-screen distance be changed to so that the fringe separation returns to 1.8 mm?',
       r'$\Delta y\propto\lambda D$，$\lambda$ 變為 $\dfrac{1}{1.40}$ 倍，$D$ 要變為 1.40 倍 \quad 1M\\$D^{\prime}=1.2\times1.40=%s$ m \quad 1A' % sf(Dl, 3),
       r'$\Delta y\propto\lambda D$; $\lambda$ becomes $\dfrac{1}{1.40}$ times, so $D$ must become 1.40 times \quad 1M\\$D^{\prime}=1.2\times1.40=%s$ m \quad 1A' % sf(Dl, 3), '1M+1A')],
    **figs(setup, a='0.35 mm', D='1.2 m', dy='1.8 mm')))
assert sf(lam * 1e9, 3) == '525'

# SQ15 難：學生錯誤
tot, n = 16.8, 8
wrong, right = tot / n, tot / (n - 1)
err = (wrong - right) / right * 100
Q.append(sq(3,
    r'一名學生做楊氏雙縫實驗，量得第 1 條至第 8 條亮紋中心相距 16.8 mm。他寫：「條紋間距 $=\dfrac{16.8}{8}=2.1$ mm」，再用這個數值計算光的波長。',
    r"A student performing a Young's double-slit experiment measures the distance between the centres of the 1st and the 8th bright fringes to be 16.8 mm. He writes: 'fringe separation $=\dfrac{16.8}{8}=2.1$ mm', and uses this value to calculate the wavelength of the light.",
    [P(2, 3, r'指出學生的錯誤，並求正確的條紋間距。', r"Point out the student's mistake and find the correct fringe separation.",
       r'8 條亮紋之間只有 7 個間距，不應除以 8 \quad 1\\$\Delta y=\dfrac{16.8}{7}=%s$ mm \quad 1A' % sf(right, 2),
       r'There are only 7 spacings between 8 bright fringes, so he should not divide by 8 \quad 1\\$\Delta y=\dfrac{16.8}{7}=%s$ mm \quad 1A' % sf(right, 2), '1+1A'),
     P(2, 3, r'學生計算出的波長比正確值大還是小？相差百分之幾？', r"Is the student's calculated wavelength larger or smaller than the correct value? By what percentage?",
       r'$\lambda\propto\Delta y$，所以較小 \quad 1\\$\dfrac{2.1-2.4}{2.4}\times100\%%=%s\%%$，即小了 %s\%% \quad 1A' % (sf(err, 3), sf(-err, 3)),
       r'$\lambda\propto\Delta y$, so it is smaller \quad 1\\$\dfrac{2.1-2.4}{2.4}\times100\%%=%s\%%$, i.e. %s\%% smaller \quad 1A' % (sf(err, 3), sf(-err, 3)), '1+1A'),
     P(2, 2, r'建議兩個方法，在不改變光源的情況下令條紋間距增大，以便量度。', r'Suggest two ways to increase the fringe separation, without changing the light source, to make measurement easier.',
       r'把屏幕移離雙縫（增大 $D$） \quad 1\\改用縫距較小的雙縫（減小 $a$） \quad 1',
       r'Move the screen farther from the double slit (increase $D$) \quad 1\\Use a double slit of smaller slit separation (decrease $a$) \quad 1', '1+1')]))
assert abs(err + 12.5) < 1e-9

# SQ16 難：移動屏幕求 D
d1, d2, s_, a = 2.0, 2.5, 0.50, 0.60e-3
D0 = s_ / (d2 / d1 - 1)
lam = d1 * 1e-3 * a / D0
Q.append(sq(3,
    r'在楊氏雙縫實驗中，雙縫間距為 0.60 mm，條紋間距為 2.0 mm。把屏幕沿垂直於屏幕的方向移離雙縫 0.50 m 後，條紋間距變為 2.5 mm。',
    r"In a Young's double-slit experiment, the slit separation is 0.60 mm and the fringe separation is 2.0 mm. After the screen is moved 0.50 m farther away from the double slit (perpendicular to the screen), the fringe separation becomes 2.5 mm.",
    [P(2, 3, r'求雙縫與屏幕原來的距離。', r'Find the original distance between the double slit and the screen.',
       r'$\Delta y\propto D$：$\dfrac{D+0.50}{D}=\dfrac{2.5}{2.0}$ \quad 1M\\$D=%s$ m \quad 1A' % sf(D0, 2),
       r'$\Delta y\propto D$: $\dfrac{D+0.50}{D}=\dfrac{2.5}{2.0}$ \quad 1M\\$D=%s$ m \quad 1A' % sf(D0, 2), '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.60\times10^{-3})(2.0\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.60\times10^{-3})(2.0\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)), '1M+1A'),
     P(1, 2, r'屏幕移遠後，亮紋會變得較亮還是較暗？', r'After the screen is moved farther away, do the bright fringes become brighter or dimmer?',
       r'較暗（光散布在較大面積上） \quad 1', r'Dimmer (the light spreads over a larger area) \quad 1', '1')]))
assert abs(D0 - 2.0) < 1e-9 and sf(lam * 1e9, 2) == '600'

# =====================================================================
# S 短計算
# =====================================================================
lam, a, D = 590e-9, 0.50e-3, 1.20
dy = lam * D / a
Q.append(s(1, 2, 3,
    r'波長 590 nm 的黃光照射縫距 0.50 mm 的雙縫，屏幕與雙縫相距 1.20 m。求條紋間距，答案以 mm 表示。',
    r'Yellow light of wavelength 590 nm falls on a double slit of slit separation 0.50 mm. The screen is 1.20 m from the slits. Find the fringe separation in mm.',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(590\times10^{-9})(1.20)}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3)),
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(590\times10^{-9})(1.20)}{0.50\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3))))

dy, a, D = 3.0e-3, 0.20e-3, 1.0
lam = dy * a / D
Q.append(s(1, 2, 3,
    r'在楊氏雙縫實驗中，雙縫間距為 0.20 mm，屏幕與雙縫相距 1.0 m，量得條紋間距為 3.0 mm。求光的波長，答案以 nm 表示。',
    r"In a Young's double-slit experiment, the slit separation is 0.20 mm, the screen is 1.0 m from the slits and the fringe separation is 3.0 mm. Find the wavelength of the light in nm.",
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(3.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m $=%s$ nm \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2)),
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(3.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m $=%s$ nm \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 2))))

lam, a, dy = 450e-9, 0.15e-3, 4.5e-3
D = dy * a / lam
Q.append(s(1, 2, 3,
    r'波長 450 nm 的光照射縫距 0.15 mm 的雙縫，屏幕上的條紋間距為 4.5 mm。求雙縫與屏幕的距離。',
    r'Light of wavelength 450 nm falls on a double slit of slit separation 0.15 mm. The fringe separation on the screen is 4.5 mm. Find the distance between the double slit and the screen.',
    r'$D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.15\times10^{-3})(4.5\times10^{-3})}{450\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 2),
    r'$D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.15\times10^{-3})(4.5\times10^{-3})}{450\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 2)))

d0 = 2.8
d1 = d0 * 500 / 700
Q.append(s(1, 2, 3,
    r'用波長 700 nm 的光做楊氏雙縫實驗，條紋間距為 2.8 mm。若只把光源改為波長 500 nm 的光，條紋間距變為多少？',
    r"A Young's double-slit experiment using light of wavelength 700 nm gives a fringe separation of 2.8 mm. If only the light source is changed to one of wavelength 500 nm, what will the fringe separation become?",
    r'$\Delta y\propto\lambda$：$\Delta y^{\prime}=2.8\times\dfrac{500}{700}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(d1, 2),
    r'$\Delta y\propto\lambda$: $\Delta y^{\prime}=2.8\times\dfrac{500}{700}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(d1, 2)))

tot, n, a, D = 20.0e-3, 9, 0.28e-3, 1.4
dy = tot / (n - 1)
lam = dy * a / D
Q.append(s(2, 3, 4,
    r'在楊氏雙縫實驗中，雙縫間距為 0.28 mm，屏幕與雙縫相距 1.4 m。屏幕上第 1 條至第 9 條亮紋中心相距 20.0 mm。求光的波長。',
    r"In a Young's double-slit experiment, the slit separation is 0.28 mm and the screen is 1.4 m from the slits. The centres of the 1st and the 9th bright fringes on the screen are 20.0 mm apart. Find the wavelength of the light.",
    r'$\Delta y=\dfrac{20.0}{8}=%s$ mm \quad 1A\\$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.28\times10^{-3})(2.5\times10^{-3})}{1.4}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sf(dy * 1e3, 2), sci(lam, 2), sf(lam * 1e9, 2)),
    r'$\Delta y=\dfrac{20.0}{8}=%s$ mm \quad 1A\\$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.28\times10^{-3})(2.5\times10^{-3})}{1.4}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sf(dy * 1e3, 2), sci(lam, 2), sf(lam * 1e9, 2))))
assert sf(lam * 1e9, 2) == '500'

d0, nw = 3.6, 1.33
Q.append(s(2, 2, 3,
    r'一個楊氏雙縫實驗在空氣中得到的條紋間距為 3.6 mm。把整個裝置浸入水中（水的折射率 = 1.33），求新的條紋間距。',
    r"A Young's double-slit experiment in air gives a fringe separation of 3.6 mm. The whole set-up is immersed in water (refractive index of water = 1.33). Find the new fringe separation.",
    r'水中波長 $=\dfrac{\lambda}{1.33}$，$\Delta y\propto\lambda$ \quad 1M\\$\Delta y_w=\dfrac{3.6}{1.33}=%s$ mm \quad 1A' % sf(d0 / nw, 3),
    r'Wavelength in water $=\dfrac{\lambda}{1.33}$ and $\Delta y\propto\lambda$ \quad 1M\\$\Delta y_w=\dfrac{3.6}{1.33}=%s$ mm \quad 1A' % sf(d0 / nw, 3)))

lam, D, tot, n = 633e-9, 2.40, 38.0e-3, 11
dy = tot / (n - 1)
a = lam * D / dy
Q.append(s(2, 3, 4,
    r'波長 633 nm 的激光照射雙縫，屏幕與雙縫相距 2.40 m。下圖顯示屏幕上的條紋，圖中標示了第一條至最後一條亮紋中心的距離。求雙縫間距。',
    r'A laser of wavelength 633 nm illuminates a double slit. The screen is 2.40 m from the slits. The figure shows the fringes on the screen, with the distance between the centres of the first and the last bright fringes marked. Find the slit separation.',
    r'11 條亮紋有 10 個間距：$\Delta y=\dfrac{38.0}{10}=%s$ mm \quad 1A\\$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(633\times10^{-9})(2.40)}{3.80\times10^{-3}}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (sf(dy * 1e3, 3), sci(a, 3), sf(a * 1e3, 3)),
    r'11 bright fringes give 10 spacings: $\Delta y=\dfrac{38.0}{10}=%s$ mm \quad 1A\\$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(633\times10^{-9})(2.40)}{3.80\times10^{-3}}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (sf(dy * 1e3, 3), sci(a, 3), sf(a * 1e3, 3)),
    **figs(strip, n, 0.92, dim=(0, n - 1, '38.0 mm'))))

lam, a, D = 550e-9, 0.25e-3, 1.5
dy = lam * D / a
Q.append(s(2, 2, 3,
    r'波長 550 nm 的光照射縫距 0.25 mm 的雙縫，屏幕與雙縫相距 1.5 m。求中央亮紋一邊的第 3 條亮紋與另一邊的第 3 條亮紋（中央亮紋不計算在內）中心之間的距離。',
    r'Light of wavelength 550 nm falls on a double slit of slit separation 0.25 mm. The screen is 1.5 m from the slits. Find the distance between the centres of the 3rd bright fringe on one side of the central fringe and the 3rd bright fringe on the other side (not counting the central fringe).',
    r'$\Delta y=\dfrac{(550\times10^{-9})(1.5)}{0.25\times10^{-3}}=%s$ mm \quad 1M\\距離 $=6\Delta y=%s$ mm \quad 1A' % (sf(dy * 1e3, 2), sf(6 * dy * 1e3, 3)),
    r'$\Delta y=\dfrac{(550\times10^{-9})(1.5)}{0.25\times10^{-3}}=%s$ mm \quad 1M\\Distance $=6\Delta y=%s$ mm \quad 1A' % (sf(dy * 1e3, 2), sf(6 * dy * 1e3, 3))))

lam, a, D = 420e-9, 0.30e-3, 1.8
dy = lam * D / a
Q.append(s(2, 2, 3,
    r'波長 420 nm 的紫光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.8 m。求中央亮紋中心與其一邊第 3 條暗紋中心的距離。',
    r'Violet light of wavelength 420 nm falls on a double slit of slit separation 0.30 mm. The screen is 1.8 m from the slits. Find the distance between the centre of the central bright fringe and the centre of the 3rd dark fringe on one side.',
    r'$\Delta y=\dfrac{(420\times10^{-9})(1.8)}{0.30\times10^{-3}}=%s$ mm \quad 1M\\第 3 條暗紋距中央 $2.5\Delta y=%s$ mm \quad 1A' % (sf(dy * 1e3, 3), sf(2.5 * dy * 1e3, 2)),
    r'$\Delta y=\dfrac{(420\times10^{-9})(1.8)}{0.30\times10^{-3}}=%s$ mm \quad 1M\\The 3rd dark fringe is $2.5\Delta y=%s$ mm from the centre \quad 1A' % (sf(dy * 1e3, 3), sf(2.5 * dy * 1e3, 2))))

d0 = 1.8
d1 = d0 * 0.5 * 3
Q.append(s(2, 2, 3,
    r'楊氏雙縫實驗的條紋間距為 1.8 mm。若把雙縫與屏幕的距離減半，並把雙縫間距減至原來的 $\dfrac{1}{3}$，波長不變，新的條紋間距是多少？',
    r"The fringe separation in a Young's double-slit experiment is 1.8 mm. If the slit-to-screen distance is halved and the slit separation is reduced to $\dfrac{1}{3}$ of the original, with the wavelength unchanged, what is the new fringe separation?",
    r'$\Delta y\propto\dfrac{D}{a}$：$\Delta y^{\prime}=1.8\times\dfrac{1}{2}\times3$ \quad 1M\\$=%s$ mm \quad 1A' % sf(d1, 2),
    r'$\Delta y\propto\dfrac{D}{a}$: $\Delta y^{\prime}=1.8\times\dfrac{1}{2}\times3$ \quad 1M\\$=%s$ mm \quad 1A' % sf(d1, 2)))

d0, d1, lam = 4.20, 3.15, 600
nl = d0 / d1
Q.append(s(3, 3, 4,
    r'用波長 600 nm（在空氣中）的光做楊氏雙縫實驗，在空氣中的條紋間距為 4.20 mm。把整個裝置浸入某液體後，條紋間距變為 3.15 mm。求液體的折射率及光在液體中的波長。',
    r"A Young's double-slit experiment uses light of wavelength 600 nm (in air) and gives a fringe separation of 4.20 mm in air. After the whole set-up is immersed in a liquid, the fringe separation becomes 3.15 mm. Find the refractive index of the liquid and the wavelength of the light in the liquid.",
    r'$\Delta y\propto\lambda$，$n=\dfrac{\lambda}{\lambda_\text{液}}=\dfrac{4.20}{3.15}$ \quad 1M\\$n=%s$ \quad 1A\\$\lambda_\text{液}=600\times\dfrac{3.15}{4.20}=%s$ nm \quad 1A' % (sf(nl, 3), sf(lam / nl, 3)),
    r'$\Delta y\propto\lambda$, $n=\dfrac{\lambda}{\lambda_\text{liquid}}=\dfrac{4.20}{3.15}$ \quad 1M\\$n=%s$ \quad 1A\\$\lambda_\text{liquid}=600\times\dfrac{3.15}{4.20}=%s$ nm \quad 1A' % (sf(nl, 3), sf(lam / nl, 3))))

l1, l2, a, D = 600e-9, 400e-9, 0.40e-3, 2.0
d1, d2 = l1 * D / a, l2 * D / a
co = 2 * d1
assert abs(2 * l1 - 3 * l2) < 1e-15
Q.append(s(3, 3, 4,
    r'一束只含波長 600 nm 及 400 nm 兩種光的光照射縫距 0.40 mm 的雙縫，屏幕與雙縫相距 2.0 m。除中央亮紋外，求兩種光的亮紋第一次重疊的位置與中央亮紋的距離。',
    r'A beam containing only two wavelengths, 600 nm and 400 nm, falls on a double slit of slit separation 0.40 mm. The screen is 2.0 m from the slits. Apart from the central fringe, find the distance from the central fringe at which the bright fringes of the two wavelengths first coincide.',
    r'$\Delta y_{600}=\dfrac{(600\times10^{-9})(2.0)}{0.40\times10^{-3}}=%s$ mm，$\Delta y_{400}=%s$ mm \quad 1M\\$2\times3.0=3\times2.0$ \quad 1M\\距離 $=%s$ mm \quad 1A' % (sf(d1 * 1e3, 2), sf(d2 * 1e3, 2), sf(co * 1e3, 2)),
    r'$\Delta y_{600}=\dfrac{(600\times10^{-9})(2.0)}{0.40\times10^{-3}}=%s$ mm, $\Delta y_{400}=%s$ mm \quad 1M\\$2\times3.0=3\times2.0$ \quad 1M\\Distance $=%s$ mm \quad 1A' % (sf(d1 * 1e3, 2), sf(d2 * 1e3, 2), sf(co * 1e3, 2))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]


_selfcheck()
