# B6 新題批次 B6-b4：功率（power）、效率（eff）
# 以功率 P = W/t、P = Fv 及效率計算為主。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'power': {'zh': '功率', 'en': 'Power'},
    'eff': {'zh': '效率', 'en': 'Efficiency'},
}
T = 'power'
g = 9.81
D2R = math.pi / 180


def sind(a):
    return math.sin(a * D2R)


def cosd(a):
    return math.cos(a * D2R)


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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def SC(x, n=3):
    return '$%s$' % sci(x, n)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'motor': '電動機', 'load': '貨物', 'ground': '地面', 'car': '汽車', 'drive': '驅動力', 'res': '阻力',
           'tank': '水缸', 'res_w': '水塘', 'pump': '水泵', 'rope': '繩', 'box': '箱子', 'crate': '貨櫃',
           'input': '輸入能量', 'useful': '有用輸出', 'heat': '熱', 'sound': '聲音', 'not': '（不按比例）',
           'truck': '貨車', 'cabin': '車廂', 'trolley': '手推車', 'sledge': '雪橇', 'platform': '平台',
           'kin': '動能', 'gpe': '重力勢能', 'start': '起點', 'final': '最終位置', 'water': '水'},
    'en': {'motor': 'motor', 'load': 'load', 'ground': 'ground', 'car': 'car', 'drive': 'driving force', 'res': 'resistance',
           'tank': 'tank', 'res_w': 'reservoir', 'pump': 'pump', 'rope': 'rope', 'box': 'box', 'crate': 'container',
           'input': 'energy input', 'useful': 'useful output', 'heat': 'heat', 'sound': 'sound', 'not': '(not to scale)',
           'truck': 'truck', 'cabin': 'cabin', 'trolley': 'trolley', 'sledge': 'sledge', 'platform': 'platform',
           'kin': 'kinetic energy', 'gpe': 'gravitational PE', 'start': 'start', 'final': 'final position', 'water': 'water'},
}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def lab(L, x):
    """x 可以是 (中, 英) 或字串。"""
    if isinstance(x, tuple):
        return x[0] if L == 'zh' else x[1]
    return x


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def graph(L, nx, ny, xt, yt, pts, xl, yl, c=0.6, curve=None, marks=None, xf='%g', yf='%g'):
    """方格圖：nx×ny 個正方形格（邊長 c cm）。xt/yt：每格的刻度值（只標每 1 格）；pts：數據點（數值）。
    curve：額外的 TikZ 路徑（已按格座標）。"""
    sx, sy = c / xt, c / yt
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, nx * c, ny * c)
    b += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * c + 0.5, xl)
    b += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * c + 0.5, yl)
    for i in range(0, nx + 1):
        v = i * xt
        s = ('%g' % v) if i == 0 else (xf % v)
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * c, s)
    for j in range(1, ny + 1):
        v = j * yt
        s = (yf % v)
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * c, s)
    if pts:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in pts) + ';'
    if curve:
        b += curve(sx, sy)
    for (x, y, t, pos) in (marks or []):
        b += r'\fill (%.3f,%.3f) circle (1.6pt) node[%s,inner sep=3pt] {%s};' % (x * sx, y * sy, pos, t)
    return b + END


def table(L, rows, cw=1.6, hw=2.8, rh=0.62):
    """rows: [(標題, [值...]), ...]；標題或值可為 (中, 英)。"""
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, lab(L, h))
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, lab(L, v))
    return b + END


def incline(L, W=6.0, H=2.0, obj='', slen=None, h=None, force=None, v=None, ang=None, wide=1.1):
    """斜面（直角三角形），物件放在斜面中間。slen：斜面長度標籤；h：垂直高度標籤；force：沿斜面向上的力標籤；
    v：速度標籤；ang：角度標籤。"""
    th = math.degrees(math.atan2(H, W))
    ct, st_ = math.cos(math.radians(th)), math.sin(math.radians(th))
    b = PIC
    b += r'\fill[gray!12] (0,0) -- (%.2f,0) -- (%.2f,%.2f) -- cycle;' % (W, W, H)
    b += r'\draw[thick] (0,0) -- (%.2f,0) -- (%.2f,%.2f) -- cycle;' % (W, W, H)
    b += r'\draw (%.2f,0) rectangle ++(-0.22,0.22);' % W
    s0 = 0.48 * math.hypot(W, H)
    x0, y0 = s0 * ct, s0 * st_
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.3f]' % (x0, y0, th)
    b += r'\draw[thick,fill=white] (%.2f,0) rectangle (%.2f,0.62);' % (-wide / 2, wide / 2)
    b += r'\node[font=\footnotesize] at (0,0.31) {%s};' % lab(L, obj)
    if force:
        b += r'\draw[->,very thick] (%.2f,0.31) -- (%.2f,0.31);' % (wide / 2, wide / 2 + 1.3)
    if v:
        b += r'\draw[->] (%.2f,0.95) -- (%.2f,0.95);' % (-0.35, 0.55)
    b += r'\end{scope}'
    if force:
        fx, fy = x0 + (wide / 2 + 1.3) * ct - 0.31 * st_, y0 + (wide / 2 + 1.3) * st_ + 0.31 * ct
        b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (fx, fy + 0.05, lab(L, force))
    if v:
        vx, vy = x0 + 0.1 * ct - 0.95 * st_, y0 + 0.1 * st_ + 0.95 * ct
        b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (vx, vy, lab(L, v))
    if slen:
        # 斜面長度：標在斜邊旁（三角形內）
        Ls_ = math.hypot(W, H)
        px, py = 0.72 * Ls_ * ct + 0.32 * st_, 0.72 * Ls_ * st_ - 0.32 * ct
        b += r'\node[rotate=%.3f] at (%.3f,%.3f) {%s};' % (th, px, py, lab(L, slen))
    if h:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,0) -- (%.2f,0);' % (W, H, W + 0.6, H, W, W + 0.6)
        b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,right,inner sep=3pt] {%s};'
              % (W + 0.45, W + 0.45, H, lab(L, h)))
    if ang:
        b += r'\draw (1.0,0) arc[start angle=0,end angle=%.2f,radius=1.0];' % th
        b += r'\node at (%.3f,%.3f) {%s};' % (1.35 * math.cos(math.radians(th / 2)), 1.35 * math.sin(math.radians(th / 2)), ang)
    return b + END


def crane(L, m, h, v=None):
    """吊機：電動機在頂，貨物由地面（實線）升到虛線位置。"""
    t = LAB[L]
    b = PIC + ground(-0.8, 4.2)
    b += r'\draw[thick] (0,0) -- (0,4.6) -- (3.2,4.6);'
    b += r'\draw[thick] (-0.15,0) -- (-0.15,4.6) -- (0,4.75);'
    b += r'\draw[thick,fill=white] (0.15,4.12) rectangle (1.45,4.55); \node[font=\footnotesize] at (0.8,4.335) {%s};' % t['motor']
    b += r'\draw (1.45,4.45) -- (2.4,4.45);'
    b += r'\draw[thick] (2.55,4.45) circle (0.15);'
    b += r'\draw (2.7,4.45) -- (2.7,0.7);'
    b += r'\draw[thick,fill=white] (2.05,0) rectangle (3.35,0.7); \node[font=\footnotesize] at (2.7,0.35) {%s};' % m
    b += r'\draw[dashed] (2.05,2.6) rectangle (3.35,3.3);'
    b += r'\draw[gray] (3.35,0) -- (4.05,0) (3.35,2.6) -- (4.05,2.6);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (3.9,0) -- (3.9,2.6) node[midway,right,inner sep=3pt] {%s};' % h
    if v:
        b += r'\draw[->] (1.75,0.9) -- (1.75,1.8) node[midway,left,inner sep=2pt] {%s};' % v
    return b + END


def car(L, v=None, F=None, R=None, obj='car'):
    t = LAB[L]
    b = PIC + ground(-2.8, 6.8)
    b += r'\draw[thick,fill=white] (0,0.35) rectangle (4.0,1.15);'
    b += r'\draw[thick,fill=white] (0.9,1.15) -- (1.3,1.75) -- (3.0,1.75) -- (3.4,1.15);'
    b += r'\draw[thick,fill=white] (0.9,0.3) circle (0.3) (3.1,0.3) circle (0.3);'
    b += r'\node[font=\footnotesize] at (2.0,0.75) {%s};' % t[obj]
    if F:
        b += r'\draw[->,very thick] (4.0,0.75) -- (5.9,0.75) node[above,pos=1,inner sep=4pt] {%s};' % F
    if R:
        b += r'\draw[->,very thick] (0,0.75) -- (-1.9,0.75) node[above,pos=1,inner sep=4pt] {%s};' % R
    if v:
        b += r'\draw[->] (1.5,2.1) -- (2.7,2.1) node[right,inner sep=2pt] {%s};' % v
    return b + END


def pull(L, obj, Tl, ang, v=None, angdeg=30):
    """水平地面上的物件被一條與水平成某角度的繩拉動。"""
    b = PIC + ground(-0.5, 5.5)
    b += r'\draw[thick,fill=white] (0,0) rectangle (1.8,0.9); \node[font=\footnotesize] at (0.9,0.45) {%s};' % lab(L, obj)
    ex, ey = 1.8 + 3.0 * cosd(angdeg), 0.9 + 3.0 * sind(angdeg)
    b += r'\draw (1.8,0.9) -- (%.3f,%.3f);' % (ex, ey)
    ax, ay = 1.8 + 2.0 * cosd(angdeg), 0.9 + 2.0 * sind(angdeg)
    b += r'\draw[->,very thick] (1.8,0.9) -- (%.3f,%.3f) node[above left,inner sep=2pt] {%s};' % (ax, ay, Tl)
    b += r'\draw[dashed] (1.8,0.9) -- (3.6,0.9);'
    b += r'\draw (2.9,0.9) arc[start angle=0,end angle=%.1f,radius=1.1];' % angdeg
    b += r'\node at (%.3f,%.3f) {%s};' % (1.8 + 1.45 * cosd(angdeg / 2), 0.9 + 1.45 * sind(angdeg / 2), ang)
    if v:
        b += r'\draw[->] (0.1,1.3) -- (1.2,1.3) node[above,midway,inner sep=4pt] {%s};' % v
    return b + END


def pumpfig(L, h, vout):
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!18] (0,0) rectangle (2.6,0.8); \draw[thick] (0,1.1) -- (0,0) -- (2.6,0) -- (2.6,1.1);'
    b += r'\draw (0,0.8) -- (2.6,0.8); \node[font=\footnotesize] at (0.95,0.4) {%s};' % t['res_w']
    b += r'\draw[thick] (2.1,0.3) -- (2.1,1.4) -- (3.2,1.4);'
    b += r'\draw[thick,fill=white] (3.2,1.0) rectangle (4.3,1.8); \node[font=\footnotesize] at (3.75,1.4) {%s};' % t['pump']
    b += r'\draw[thick] (3.75,1.8) -- (3.75,4.6) -- (5.4,4.6);'
    b += r'\draw[thick] (5.0,4.1) -- (5.0,2.6) -- (7.2,2.6) -- (7.2,4.1);'
    b += r'\fill[gray!18] (5.0,2.6) rectangle (7.2,3.1); \node[font=\footnotesize] at (6.1,2.85) {%s};' % t['tank']
    b += r'\draw[->] (5.4,4.6) -- (6.3,4.6) node[above,midway,inner sep=3pt] {%s};' % vout
    b += r'\draw[gray] (2.6,0.8) -- (8.2,0.8) (6.4,4.6) -- (8.2,4.6);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (8.05,0.8) -- (8.05,4.6) node[midway,right,inner sep=3pt] {%s};' % h
    return b + END


def flow(L, inp, outs, dev):
    """能量流程圖：輸入 → 裝置 → 有用輸出（向右），浪費（向下）。outs：[有用, 浪費1, 浪費2]，每項可為 (中, 英)。"""
    b = PIC
    b += r'\draw[->,line width=1.2pt] (0,0) -- (2.8,0);'
    b += r'\node[above,align=center,inner sep=4pt] at (1.4,0) {%s};' % lab(L, inp)
    b += r'\draw[thick,fill=white] (2.8,-0.6) rectangle (5.8,0.6); \node[align=center,font=\footnotesize] at (4.3,0) {%s};' % lab(L, dev)
    b += r'\draw[->,line width=1.2pt] (5.8,0) -- (8.6,0);'
    b += r'\node[above,align=center,inner sep=4pt] at (7.2,0) {%s};' % lab(L, outs[0])
    xs = [3.5, 5.1] if len(outs) == 3 else [4.3]
    for x, o in zip(xs, outs[1:]):
        b += r'\draw[->,line width=1.0pt] (%.2f,-0.6) -- (%.2f,-1.6);' % (x, x)
        b += r'\node[below,align=center,inner sep=2pt] at (%.2f,-1.6) {%s};' % (x, lab(L, o))
    return b + END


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


def times(k):
    return ('原來的 %s 倍' % k, '%s times the original' % k)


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


Q = []

# =====================================================================
# 功率 MC（33 題：易 10、中 17、難 6）
# =====================================================================
T = 'power'

# PE1 易：單位
Q.append(mc(1,
    r'下列哪一個單位與功率的單位瓦特 (W) 相同？',
    r'Which of the following units is equivalent to the watt (W), the unit of power?',
    r'J s$^{-1}$', [r'J s', r'N s$^{-1}$', r'N m'], 'A',
    r'$P=\dfrac{W}{t}$，所以 1 W = 1 J s$^{-1}$。B：誤把功乘以時間；C：N s$^{-1}$ 是力除以時間，不是功率；D：N m 是功（能量）的單位，即 J。',
    r'$P=\dfrac{W}{t}$, so 1 W = 1 J s$^{-1}$. B: work multiplied by time instead; C: N s$^{-1}$ is force divided by time, not power; D: N m is the unit of work (energy), i.e. J.'))

# PE2 易：舉槓鈴
m, h, t = 80, 1.9, 1.6
Pw = m * g * h / t
Q.append(mc(1,
    r'一名舉重運動員在 1.6 s 內把一支質量 80 kg 的槓鈴由地面垂直舉高 1.9 m。他對槓鈴作功的平均功率是多少？',
    r'A weightlifter raises a barbell of mass 80 kg vertically through 1.9 m from the floor in 1.6 s. What is the average power at which he does work on the barbell?',
    sf(Pw) + ' W', [sf(m * h / t) + ' W', sf(m * g * h) + ' W', sf(m * g * h * t) + ' W'], 'B',
    r'$P=\dfrac{mgh}{t}=\dfrac{(80)(9.81)(1.9)}{1.6}=%s$ W。A：漏了 $g$；C：只計了功 $mgh$，未除以時間；D：誤把功乘以時間。' % sf(Pw),
    r'$P=\dfrac{mgh}{t}=\dfrac{(80)(9.81)(1.9)}{1.6}=%s$ W. A: $g$ omitted; C: only the work $mgh$ found, not divided by time; D: work multiplied by time.' % sf(Pw)))
assert sf(Pw) == '932'

# PE3 易：分鐘換算
Wd, tm = 4500, 1.5
Pw = Wd / (tm * 60)
Q.append(mc(1,
    r'一部電動機在 1.5 分鐘內作功 4500 J。電動機的平均輸出功率是多少？',
    r'A motor does 4500 J of work in 1.5 minutes. What is the average output power of the motor?',
    sf(Pw, 2) + ' W', ['75 W', '3.0 kW', '6.75 kW'], 'C',
    r'1.5 分鐘 = 90 s，$P=\dfrac{W}{t}=\dfrac{4500}{90}=%s$ W。A：誤以為 1.5 分鐘 = 60 s；B：沒有把分鐘換算成秒（$4500\div1.5$）；D：誤把功乘以時間。' % sf(Pw, 2),
    r'1.5 minutes = 90 s, $P=\dfrac{W}{t}=\dfrac{4500}{90}=%s$ W. A: 1.5 minutes wrongly taken as 60 s; B: minutes not converted to seconds ($4500\div1.5$); D: work multiplied by time.' % sf(Pw, 2)))
assert Pw == 50

# PE4 易：P = Fv
F, v = 25, 6.0
Q.append(mc(1,
    r'一名單車手在水平路面上以 6.0 m s$^{-1}$ 的恆速率前進，單車（連車手）所受的總阻力為 25 N。單車手克服阻力的輸出功率是多少？',
    r'A cyclist moves at a constant speed of 6.0 m s$^{-1}$ on a level road. The total resistive force on the bicycle (with the cyclist) is 25 N. What is the output power of the cyclist in overcoming the resistance?',
    sf(F * v, 3) + ' W', [sf(F / v, 2) + ' W', sf(v / F, 2) + ' W', sf(F * v / 2, 2) + ' W'], 'D',
    r'勻速時，驅動力 = 阻力 = 25 N，$P=Fv=(25)(6.0)=150$ W。A：$F\div v$；B：$v\div F$；C：誤用 $\frac{1}{2}Fv$（只有由靜止勻加速時，平均速率才是末速率的一半）。',
    r'At constant speed, driving force = resistance = 25 N, $P=Fv=(25)(6.0)=150$ W. A: $F\div v$; B: $v\div F$; C: $\frac{1}{2}Fv$ used (the average speed is half the final speed only for uniform acceleration from rest).'))

# PE5 易：E = Pt
Q.append(mc(1,
    r'一部吊機的輸出功率為 2.5 kW。它在 40 s 內輸出多少能量？',
    r'The output power of a crane is 2.5 kW. How much energy does it give out in 40 s?',
    r'$1.0\times10^{5}$ J', ['100 J', '62.5 J', '16 J'], 'A',
    r'$E=Pt=(2.5\times10^{3})(40)=1.0\times10^{5}$ J。B：沒有把 kW 換成 W；C：誤以 $P\div t$ 計算（2500 ÷ 40）；D：誤以 $t\div P$ 計算。',
    r'$E=Pt=(2.5\times10^{3})(40)=1.0\times10^{5}$ J. B: kW not converted to W; C: $P\div t$ used (2500 ÷ 40); D: $t\div P$ used.'))

# PE6 易：判斷題 跑樓梯
Q.append(mc(1,
    r'兩名質量相同的學生 X 和 Y 由同一條樓梯的底部跑到頂部。X 用了 8.0 s，Y 用了 10 s。下列哪些敘述正確？\\(1) X 和 Y 增加的重力勢能相同。\\(2) X 的平均輸出功率比 Y 的大。\\(3) X 克服重力所作的功比 Y 的多。',
    r'Two students X and Y of the same mass run from the bottom to the top of the same flight of stairs. X takes 8.0 s and Y takes 10 s. Which of the following statements are correct?\\(1) X and Y gain the same gravitational potential energy.\\(2) The average output power of X is greater than that of Y.\\(3) X does more work against gravity than Y.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'兩人質量和上升高度相同，$mgh$ 相同，所以 (1) 對、(3) 錯（作功相同）。X 用的時間較短，$P=\dfrac{mgh}{t}$ 較大，所以 (2) 對。',
    r'Same mass and same height gained, so $mgh$ is the same: (1) is correct and (3) is wrong (same work done). X takes less time, so $P=\dfrac{mgh}{t}$ is larger: (2) is correct.'))

# PE7 易：勻速 → 阻力 = P/v
Pw, v = 30e3, 20
Q.append(mc(1,
    r'一輛汽車在水平路面上以 20 m s$^{-1}$ 的恆速率行駛，引擎的輸出功率為 30 kW。汽車所受的總阻力是多少？',
    r'A car travels at a constant speed of 20 m s$^{-1}$ on a level road. The output power of the engine is 30 kW. What is the total resistive force on the car?',
    '1500 N', ['0 N', '1.5 N', r'$6.0\times10^{5}$ N'], 'C',
    r'勻速時合力為零，驅動力 = 阻力。$F=\dfrac{P}{v}=\dfrac{30\times10^{3}}{20}=1500$ N。A：誤以為勻速即沒有阻力（合力為零不等於阻力為零）；B：沒有把 kW 換成 W；D：誤把 $P$ 乘以 $v$。',
    r'At constant speed the net force is zero, so driving force = resistance. $F=\dfrac{P}{v}=\dfrac{30\times10^{3}}{20}=1500$ N. A: constant speed wrongly taken to mean no resistance (zero net force is not zero resistance); B: kW not converted to W; D: $P$ multiplied by $v$.'))
assert Pw / v == 1500

# PE8 易：E–t 圖斜率
Q.append(mc(1,
    r'下圖顯示一部電動機輸出的能量 $E$ 隨時間 $t$ 的變化。電動機的輸出功率是多少？',
    r'The graph shows how the energy $E$ given out by a motor varies with time $t$. What is the output power of the motor?',
    '30 W', ['0.033 W', '15 W', r'$1.9\times10^{4}$ W'], 'D',
    r'功率 = $E$–$t$ 圖的斜率 $=\dfrac{750}{25}=30$ W。A：誤以 $t\div E$ 計算；B：誤把斜率除以 2；C：誤把 $E$ 乘以 $t$（$750\times25$）。',
    r'Power = slope of the $E$–$t$ graph $=\dfrac{750}{25}=30$ W. A: $t\div E$ used; B: slope wrongly halved; C: $E$ multiplied by $t$ ($750\times25$).',
    fig=graph('zh', 6, 6, 5, 150, [(0, 0), (30, 900)], r'$t$ / s', r'$E$ / J')))

# PE9 易：升降機 P = mgv
m, v = 800, 1.5
Pw = m * g * v
Q.append(mc(1,
    r'一部升降機（連乘客）的總質量為 800 kg，以 1.5 m s$^{-1}$ 的恆速率上升。不計摩擦，電動機的輸出功率是多少？',
    r'A lift (with passengers) of total mass 800 kg rises at a constant speed of 1.5 m s$^{-1}$. Neglecting friction, what is the output power of the motor?',
    sf(Pw / 1e3) + ' kW', [sf(m * v / 1e3) + ' kW', sf(m * g / v / 1e3) + ' kW', sf(m / v / 1e3) + ' kW'], 'A',
    r'勻速上升時拉力 = 重量 $mg$，$P=Fv=mgv=(800)(9.81)(1.5)=%s$ W $\approx %s$ kW。B：漏了 $g$；C：誤以 $mg\div v$ 計算；D：誤以 $m\div v$ 計算。' % (sf(Pw, 4), sf(Pw / 1e3)),
    r'Rising at constant speed, the pull = weight $mg$, $P=Fv=mgv=(800)(9.81)(1.5)=%s$ W $\approx %s$ kW. B: $g$ omitted; C: $mg\div v$ used; D: $m\div v$ used.' % (sf(Pw, 4), sf(Pw / 1e3))))

# PE10 易：表格比較功率
rows = [(('機器', 'Machine'), ['P', 'Q', 'R', 'S']),
        (('所作的功 / J', 'Work done / J'), ['1200', '900', '2000', '600']),
        (('所需時間 / s', 'Time taken / s'), ['4.0', '2.0', '8.0', '1.5'])]
Q.append(mc(1,
    r'下表顯示四部機器所作的功及所需的時間。哪一部機器的平均功率最大？',
    r'The table shows the work done by four machines and the time taken. Which machine has the greatest average power?',
    ('機器 Q', 'Machine Q'), [('機器 P', 'Machine P'), ('機器 R', 'Machine R'), ('機器 S', 'Machine S')], 'B',
    r'$P=\dfrac{W}{t}$：P 為 300 W，Q 為 450 W，R 為 250 W，S 為 400 W，所以 Q 最大。R 作功最多、S 所用時間最短，但功率不是最大。',
    r'$P=\dfrac{W}{t}$: P 300 W, Q 450 W, R 250 W, S 400 W, so Q is the greatest. R does the most work and S takes the shortest time, but neither has the greatest power.',
    **figs(table, rows, cw=1.3, hw=3.0)))
assert max([1200 / 4, 900 / 2, 2000 / 8, 600 / 1.5]) == 450

# ---------------- 中 ----------------
# PM1 扶手電梯
n, m, h, Ls, t = 20, 60, 8.0, 16, 40
Pw = n * m * g * h / t
Q.append(mc(2,
    r'一條扶手電梯長 16 m，在 40 s 內把 20 名乘客（每名質量 60 kg）由地面送到垂直高度 8.0 m 的上一層。扶手電梯增加乘客重力勢能的功率是多少？',
    r'An escalator of length 16 m carries 20 passengers (each of mass 60 kg) from the ground floor to the floor above, a vertical height of 8.0 m, in 40 s. At what rate does the escalator increase the gravitational potential energy of the passengers?',
    sf(Pw / 1e3) + ' kW', [sf(m * g * h / t) + ' W', sf(n * m * h / t) + ' W', sf(n * m * g * Ls / t / 1e3) + ' kW'], 'C',
    r'$P=\dfrac{nmgh}{t}=\dfrac{(20)(60)(9.81)(8.0)}{40}=%s$ W $\approx %s$ kW。A：只計一名乘客；B：漏了 $g$；D：誤用電梯長度 16 m，重力勢能只取決於垂直高度。' % (sf(Pw, 4), sf(Pw / 1e3)),
    r'$P=\dfrac{nmgh}{t}=\dfrac{(20)(60)(9.81)(8.0)}{40}=%s$ W $\approx %s$ kW. A: only one passenger counted; B: $g$ omitted; D: the length 16 m used, but gravitational PE depends only on the vertical height.' % (sf(Pw, 4), sf(Pw / 1e3))))

# PM2 火車最高速率 km/h
Pw, F = 3.6e6, 80e3
v = Pw / F
Q.append(mc(2,
    r'一列電氣火車的最大輸出功率為 3.6 MW。火車以最高速率在水平路軌上勻速行駛時，所受的總阻力為 80 kN。火車的最高速率是多少？',
    r'The maximum output power of an electric train is 3.6 MW. When the train travels at its maximum speed uniformly on a level track, the total resistive force on it is 80 kN. What is the maximum speed of the train?',
    sf(v * 3.6) + r' km h$^{-1}$', [sf(v / 3.6) + r' km h$^{-1}$', sf(v, 2) + r' km h$^{-1}$', sf(F / Pw * 3.6, 1) + r' km h$^{-1}$'], 'D',
    r'$v=\dfrac{P}{F}=\dfrac{3.6\times10^{6}}{80\times10^{3}}=45$ m s$^{-1}$ $=45\times3.6=%s$ km h$^{-1}$。A：換算單位時誤除以 3.6；B：沒有換算單位；C：誤以 $F\div P$ 計算。' % sf(v * 3.6),
    r'$v=\dfrac{P}{F}=\dfrac{3.6\times10^{6}}{80\times10^{3}}=45$ m s$^{-1}$ $=45\times3.6=%s$ km h$^{-1}$. A: divided by 3.6 when converting; B: not converted; C: $F\div P$ used.' % sf(v * 3.6)))
assert sf(v * 3.6) == '162'

# PM3 阻力 ∝ v，速率加倍
Q.append(mc(2,
    r'一艘小艇在水中勻速前進，所受的阻力與速率成正比。若小艇改以原來兩倍的速率勻速前進，引擎的輸出功率會變為原來的多少倍？',
    r'A small boat moves uniformly through water. The resistive force on it is directly proportional to its speed. If the boat moves uniformly at twice its original speed, how many times the original value does the output power of the engine become?',
    times('4'), [times('2'), times('8'), ('不變', 'unchanged')], 'A',
    r'勻速時 $F$ = 阻力 $=kv$，$P=Fv=kv^{2}$。速率加倍，$P$ 變為 $2^{2}=4$ 倍。B：忘記阻力也加倍；C：誤以為 $P\propto v^{3}$（阻力與 $v^{2}$ 成正比時才是）；D：誤以為功率固定。',
    r'At constant speed $F$ = resistance $=kv$, so $P=Fv=kv^{2}$. Doubling the speed makes $P$ become $2^{2}=4$ times. B: the resistance also doubles; C: $P\propto v^{3}$ only if the resistance is proportional to $v^{2}$; D: power wrongly taken as fixed.'))

# PM4 汽車上斜
m, k, f, v = 1200, 20, 500, 15
Pw = (m * g / k + f) * v
Q.append(mc(2,
    r'一輛質量 1200 kg 的汽車以 15 m s$^{-1}$ 的恆速率駛上一條斜路。汽車沿斜路每行駛 20 m 便上升 1 m（如圖，不按比例）。汽車所受的阻力為 500 N。引擎的輸出功率是多少？',
    r'A car of mass 1200 kg is driven up a slope at a constant speed of 15 m s$^{-1}$. The car rises 1 m for every 20 m it travels along the slope (see the figure, not to scale). The resistive force on the car is 500 N. What is the output power of the engine?',
    sf(Pw / 1e3) + ' kW', [sf(f * v / 1e3) + ' kW', sf(m * g / k * v / 1e3) + ' kW', sf((m * g + f) * v / 1e3) + ' kW'], 'B',
    r'沿斜面的重量分量 $=mg\times\dfrac{1}{20}=%s$ N。驅動力 $=%s+500=%s$ N，$P=Fv=%s\times15=%s$ W $\approx %s$ kW。A：只計阻力；C：只計重量分量；D：誤用整個重量 $mg$。' % (sf(m * g / k, 4), sf(m * g / k, 4), sf(m * g / k + f, 4), sf(m * g / k + f, 4), sf(Pw, 5), sf(Pw / 1e3)),
    r'Component of weight along the slope $=mg\times\dfrac{1}{20}=%s$ N. Driving force $=%s+500=%s$ N, $P=Fv=%s\times15=%s$ W $\approx %s$ kW. A: resistance only; C: weight component only; D: the whole weight $mg$ used.' % (sf(m * g / k, 4), sf(m * g / k, 4), sf(m * g / k + f, 4), sf(m * g / k + f, 4), sf(Pw, 5), sf(Pw / 1e3)),
    **figs(incline, 6.0, 1.6, ('汽車', 'car'), '20 m', '1 m', v='15 m s$^{-1}$')))
assert sf(Pw / 1e3) == '16.3'

# PM5 P–t 圖面積
E = 0.5 * 10 * 400 + 20 * 400
Q.append(mc(2,
    r'下圖顯示一部電動機的輸出功率 $P$ 在 30 s 內隨時間 $t$ 的變化。電動機在這 30 s 內輸出的總能量是多少？',
    r'The graph shows how the output power $P$ of a motor varies with time $t$ over 30 s. What is the total energy given out by the motor in these 30 s?',
    r'$1.0\times10^{4}$ J', [r'$6.0\times10^{3}$ J', r'$8.0\times10^{3}$ J', r'$1.2\times10^{4}$ J'], 'C',
    r'能量 = $P$–$t$ 圖下的面積 $=\frac{1}{2}(10)(400)+(20)(400)=2000+8000=1.0\times10^{4}$ J。A：當作整段都是三角形；B：漏了首 10 s；D：誤以為整段時間功率都是 400 W。',
    r'Energy = area under the $P$–$t$ graph $=\frac{1}{2}(10)(400)+(20)(400)=2000+8000=1.0\times10^{4}$ J. A: whole area treated as a triangle; B: first 10 s ignored; D: power wrongly taken as 400 W throughout.',
    fig=graph('zh', 6, 5, 5, 100, [(0, 0), (10, 400), (30, 400)], r'$t$ / s', r'$P$ / W')))
assert E == 10000

# PM6 掌上壓
n, m, h, t = 20, 35, 0.30, 30
Pw = n * m * g * h / t
Q.append(mc(2,
    r'一名學生在 30 s 內做了 20 次掌上壓。每次撐起身體，相當於把質量 35 kg 的身體部分升高 0.30 m。她撐起身體時克服重力作功的平均功率是多少？（只考慮撐起身體的過程。）',
    r'A student does 20 push-ups in 30 s. Each time she pushes her body up, it is equivalent to raising a mass of 35 kg through 0.30 m. What is her average power in doing work against gravity when pushing up? (Consider only the pushing-up motion.)',
    sf(Pw) + ' W', [sf(m * g * h / t) + ' W', sf(n * m * h / t) + ' W', sf(2 * Pw) + ' W'], 'D',
    r'$P=\dfrac{nmgh}{t}=\dfrac{(20)(35)(9.81)(0.30)}{30}=%s$ W。A：只計一次；B：漏了 $g$；C：把下降過程也當作克服重力作功，乘了 2。' % sf(Pw),
    r'$P=\dfrac{nmgh}{t}=\dfrac{(20)(35)(9.81)(0.30)}{30}=%s$ W. A: only one push-up counted; B: $g$ omitted; C: the lowering motion also counted as work against gravity (multiplied by 2).' % sf(Pw)))

# PM7 抽水
m, h, t = 90, 12, 60
Pw = m * g * h / t
Q.append(mc(2,
    r'一部抽水機每分鐘把 90 kg 的水由井中抽高 12 m。抽水機增加水的重力勢能的功率是多少？（水離開水管時的動能可略去不計。）',
    r'A pump raises 90 kg of water from a well through a height of 12 m every minute. At what rate does the pump increase the gravitational potential energy of the water? (The kinetic energy of the water leaving the pipe is negligible.)',
    sf(Pw) + ' W', [sf(m * h / t) + ' W', SC(m * g * h) + ' W', sf(m * g / t) + ' W'], 'A',
    r'$P=\dfrac{mgh}{t}=\dfrac{(90)(9.81)(12)}{60}=%s$ W。B：漏了 $g$；C：沒有除以 60 s；D：漏了高度 $h$。' % sf(Pw),
    r'$P=\dfrac{mgh}{t}=\dfrac{(90)(9.81)(12)}{60}=%s$ W. B: $g$ omitted; C: not divided by 60 s; D: height $h$ omitted.' % sf(Pw)))

# PM8 繩與水平成角
Tn, a, v = 40, 30, 0.80
Pw = Tn * cosd(a) * v
Q.append(mc(2,
    r'一個箱子被一條與水平成 $30^\circ$ 的繩以 40 N 的張力拉動，沿水平地面以 0.80 m s$^{-1}$ 的恆速率前進（如圖）。繩的拉力對箱子作功的功率是多少？',
    r'A box is pulled along a level floor at a constant speed of 0.80 m s$^{-1}$ by a rope at $30^\circ$ to the horizontal. The tension in the rope is 40 N (see the figure). What is the power at which the pull of the rope does work on the box?',
    sf(Pw) + ' W', [sf(Tn * v) + ' W', sf(Tn * sind(a) * v) + ' W', sf(Tn / v) + ' W'], 'B',
    r'只有沿位移方向的分量作功：$P=Fv\cos\theta=(40)(0.80)\cos30^\circ=%s$ W。A：用了整個張力；C：誤用 $\sin30^\circ$（豎直分量不作功）；D：誤以 $F\div v$ 計算。' % sf(Pw),
    r'Only the component along the displacement does work: $P=Fv\cos\theta=(40)(0.80)\cos30^\circ=%s$ W. A: the whole tension used; C: $\sin30^\circ$ used (the vertical component does no work); D: $F\div v$ used.' % sf(Pw),
    **figs(pull, ('箱子', 'box'), '40 N', r'30$^\circ$', v=r'0.80 m s$^{-1}$')))

# PM9 功率比
PX = 50 * g * 6.0 / 12
PY = 30 * g * 10 / 8.0
assert abs(PX / PY - 2 / 3) < 1e-12
Q.append(mc(2,
    r'電動機 X 在 12 s 內把 50 kg 的貨物勻速升高 6.0 m；電動機 Y 在 8.0 s 內把 30 kg 的貨物勻速升高 10 m。X 和 Y 的輸出功率之比 $P_X:P_Y$ 是多少？',
    r'Motor X raises a 50 kg load uniformly through 6.0 m in 12 s. Motor Y raises a 30 kg load uniformly through 10 m in 8.0 s. What is the ratio of their output powers $P_X:P_Y$?',
    '2 : 3', ['3 : 2', '1 : 1', '5 : 3'], 'C',
    r'$P_X=\dfrac{(50)(9.81)(6.0)}{12}=%s$ W，$P_Y=\dfrac{(30)(9.81)(10)}{8.0}=%s$ W，$P_X:P_Y=2:3$。B：兩者作功相同（都是 $%s$ J），但所需時間不同，不可只比較功；A：比例倒轉；D：只比較質量。' % (sf(PX, 4), sf(PY, 4), sf(50 * g * 6, 4)),
    r'$P_X=\dfrac{(50)(9.81)(6.0)}{12}=%s$ W, $P_Y=\dfrac{(30)(9.81)(10)}{8.0}=%s$ W, so $P_X:P_Y=2:3$. B: both do the same work ($%s$ J) but take different times, so comparing work alone is wrong; A: ratio inverted; D: masses only compared.' % (sf(PX, 4), sf(PY, 4), sf(50 * g * 6, 4))))

# PM10 划艇機
F, d, n = 300, 1.2, 28
Pw = F * d * n / 60
Q.append(mc(2,
    r'一名學生使用划艇機。每次划槳時，他以 300 N 的平均力把手柄拉動 1.2 m，每分鐘划 28 次。只有拉動手柄時才作功。他的平均輸出功率是多少？',
    r'A student uses a rowing machine. In each stroke he pulls the handle through 1.2 m with an average force of 300 N, and he makes 28 strokes per minute. Work is done only when the handle is pulled. What is his average output power?',
    sf(Pw) + ' W', [SC(F * d * n) + ' W', sf(F * d) + ' W', sf(F * d / 60, 2) + ' W'], 'D',
    r'每分鐘作功 $=(300)(1.2)(28)=%s$ J，$P=\dfrac{%s}{60}=%s$ W。A：沒有除以 60 s；B：誤以為每秒划一次；C：漏了每分鐘 28 次。' % (sf(F * d * n, 5), sf(F * d * n, 5), sf(Pw)),
    r'Work per minute $=(300)(1.2)(28)=%s$ J, $P=\dfrac{%s}{60}=%s$ W. A: not divided by 60 s; B: one stroke per second assumed; C: the 28 strokes per minute ignored.' % (sf(F * d * n, 5), sf(F * d * n, 5), sf(Pw))))
assert Pw == 168

# PM11 無人機
m, v, R = 1.8, 3.0, 2.0
Pw = (m * g + R) * v
Q.append(mc(2,
    r'一部質量 1.8 kg 的無人機以 3.0 m s$^{-1}$ 的恆速率垂直上升，所受的空氣阻力為 2.0 N。升力對無人機作功的功率是多少？',
    r'A drone of mass 1.8 kg rises vertically at a constant speed of 3.0 m s$^{-1}$. The air resistance on it is 2.0 N. What is the power at which the lift force does work on the drone?',
    sf(Pw) + ' W', [sf(m * g * v) + ' W', sf((m * g - R) * v) + ' W', sf(R * v, 2) + ' W'], 'A',
    r'勻速上升：升力 = 重量 + 空氣阻力 $=(1.8)(9.81)+2.0=%s$ N，$P=Fv=%s\times3.0=%s$ W。B：漏了空氣阻力；C：誤把空氣阻力減去（上升時阻力向下）；D：只計空氣阻力。' % (sf(m * g + R, 4), sf(m * g + R, 4), sf(Pw)),
    r'Rising at constant speed: lift = weight + air resistance $=(1.8)(9.81)+2.0=%s$ N, $P=Fv=%s\times3.0=%s$ W. B: air resistance omitted; C: air resistance subtracted (it acts downwards when rising); D: air resistance only.' % (sf(m * g + R, 4), sf(m * g + R, 4), sf(Pw))))

# PM12 吊機所需時間
Pw, m, h = 4.0e3, 600, 25
tt = m * g * h / Pw
Q.append(mc(2,
    r'一部輸出功率為 4.0 kW 的吊機把 600 kg 的貨物勻速升高 25 m。不計能量損失，所需的時間是多少？',
    r'A crane of output power 4.0 kW raises a 600 kg load uniformly through 25 m. Neglecting energy losses, how long does it take?',
    sf(tt) + ' s', [sf(m * h / Pw) + ' s', sf(Pw / (m * g * h)) + ' s', SC(m * g * h / 4) + ' s'], 'B',
    r'$t=\dfrac{mgh}{P}=\dfrac{(600)(9.81)(25)}{4.0\times10^{3}}=%s$ s。A：漏了 $g$；C：公式倒轉；D：沒有把 kW 換成 W。' % sf(tt),
    r'$t=\dfrac{mgh}{P}=\dfrac{(600)(9.81)(25)}{4.0\times10^{3}}=%s$ s. A: $g$ omitted; C: formula inverted; D: kW not converted to W.' % sf(tt)))

# PM13 遠足上山
m, h, Ls, tt = 70, 450, 1800, 1.5 * 3600
Pw = m * g * h / tt
Q.append(mc(2,
    r'一名遠足人士（連背包）的總質量為 70 kg。他沿一條長 1.8 km 的山徑走了 1.5 小時，垂直上升了 450 m。他克服重力作功的平均功率是多少？',
    r'A hiker (with his backpack) has a total mass of 70 kg. He walks along a mountain path of length 1.8 km in 1.5 hours and rises a vertical height of 450 m. What is his average power in doing work against gravity?',
    sf(Pw) + ' W', [sf(m * h / tt) + ' W', sf(m * g * Ls / tt) + ' W', SC(m * g * h / 1.5) + ' W'], 'C',
    r'$P=\dfrac{mgh}{t}=\dfrac{(70)(9.81)(450)}{1.5\times3600}=%s$ W。A：漏了 $g$；B：誤用山徑長度 1.8 km，克服重力的功只取決於垂直高度；D：沒有把小時換成秒。' % sf(Pw),
    r'$P=\dfrac{mgh}{t}=\dfrac{(70)(9.81)(450)}{1.5\times3600}=%s$ W. A: $g$ omitted; B: path length 1.8 km used, but work against gravity depends only on the vertical height; D: hours not converted to seconds.' % sf(Pw)))

# PM14 恆功率下驅動力
P0 = 3000 * 10
Q.append(mc(2,
    r'一輛汽車的引擎以恆定的輸出功率工作。汽車速率為 10 m s$^{-1}$ 時，驅動力為 3000 N。當速率增至 25 m s$^{-1}$ 時，驅動力是多少？',
    r'The engine of a car works at a constant output power. When the speed of the car is 10 m s$^{-1}$, the driving force is 3000 N. What is the driving force when the speed increases to 25 m s$^{-1}$?',
    sf(P0 / 25, 2) + ' N', [sf(3000 * 2.5, 2) + ' N', '3000 N', sf(3000 / 2.5 ** 2, 2) + ' N'], 'D',
    r'$P=Fv$ 恆定：$P=(3000)(10)=3.0\times10^{4}$ W，$F=\dfrac{3.0\times10^{4}}{25}=1200$ N。A：誤以為 $F\propto v$；B：誤以為驅動力不變；C：誤以為 $F\propto\dfrac{1}{v^{2}}$。',
    r'$P=Fv$ is constant: $P=(3000)(10)=3.0\times10^{4}$ W, $F=\dfrac{3.0\times10^{4}}{25}=1200$ N. A: $F\propto v$ assumed; B: force assumed unchanged; C: $F\propto\dfrac{1}{v^{2}}$ assumed.'))

# PM15 判斷題 升降機功率
Q.append(mc(2,
    r'一部電動機把升降機勻速吊起。在下列哪些情況下，電動機的輸出功率會增大（摩擦可略去不計）？\\(1) 升降機載有較多乘客，以相同速率上升\\(2) 升降機的負載不變，以較高的恆速率上升\\(3) 升降機的負載和速率不變，但上升較大的高度',
    r'A motor raises a lift uniformly. In which of the following cases will the output power of the motor increase (friction is negligible)?\\(1) The lift carries more passengers and rises at the same speed.\\(2) The load in the lift is unchanged and the lift rises at a higher constant speed.\\(3) The load and the speed are unchanged but the lift rises through a greater height.',
    st('12'), [st('1'), st('123'), st('23')], 'A',
    r'$P=mgv$：(1) $m$ 增大，(2) $v$ 增大，$P$ 都增大。(3) 上升較高只是作功較多、所需時間較長，功率不變。',
    r'$P=mgv$: in (1) $m$ increases and in (2) $v$ increases, so $P$ increases. In (3) rising higher only means more work done over a longer time; the power is unchanged.'))

# PM16 斜台推手推車
m, Ls, h, tt = 40, 5.0, 1.2, 8.0
Pw = m * g * h / tt
Q.append(mc(2,
    r'一名工人把一架質量 40 kg 的手推車沿一條長 5.0 m、高 1.2 m 的光滑斜台勻速推上平台，用了 8.0 s（如圖）。工人作功的平均功率是多少？',
    r'A worker pushes a trolley of mass 40 kg uniformly up a smooth ramp 5.0 m long and 1.2 m high onto a platform in 8.0 s (see the figure). What is the average power of the worker in doing work?',
    sf(Pw) + ' W', [sf(m * g * Ls / tt) + ' W', sf(m * h / tt, 2) + ' W', sf(m * g * h) + ' W'], 'B',
    r'斜台光滑，勻速推上時工人所作的功 = 重力勢能的增加 $=mgh$。$P=\dfrac{(40)(9.81)(1.2)}{8.0}=%s$ W。A：誤把斜台長度當作高度；C：漏了 $g$；D：未除以時間。' % sf(Pw),
    r'The ramp is smooth and the trolley moves uniformly, so the work done by the worker = gain in gravitational PE $=mgh$. $P=\dfrac{(40)(9.81)(1.2)}{8.0}=%s$ W. A: ramp length used as the height; C: $g$ omitted; D: not divided by time.' % sf(Pw),
    **figs(incline, 5.5, 1.8, ('手推車', 'trolley'), '5.0 m', '1.2 m', wide=1.4)))

# PM17 平均功率 vs 末功率
m, v, tt = 1200, 20, 8.0
Pav = 0.5 * m * v ** 2 / tt
Q.append(mc(2,
    r'一輛質量 1200 kg 的汽車在水平路面上由靜止勻加速，8.0 s 後速率達 20 m s$^{-1}$。不計阻力，引擎在這 8.0 s 內的平均輸出功率是多少？',
    r'A car of mass 1200 kg accelerates uniformly from rest on a level road and reaches 20 m s$^{-1}$ after 8.0 s. Neglecting resistance, what is the average output power of the engine in these 8.0 s?',
    sf(Pav / 1e3, 2) + ' kW', ['1.5 kW', '3.0 kW', '60 kW'], 'C',
    r'平均功率 = 動能增加 ÷ 時間 $=\dfrac{\frac{1}{2}(1200)(20)^{2}}{8.0}=%s$ W $=30$ kW。D：$F=ma=3000$ N，$Fv=3000\times20$ 是 $t=8.0$ s 時的瞬時功率，不是平均值；B：$mv\div t$ 不是能量除以時間；A：$\frac{1}{2}mv\div t$。' % sf(Pav, 5),
    r'Average power = gain in KE ÷ time $=\dfrac{\frac{1}{2}(1200)(20)^{2}}{8.0}=%s$ W $=30$ kW. D: $F=ma=3000$ N and $Fv=3000\times20$ is the instantaneous power at $t=8.0$ s, not the average; B: $mv\div t$ is not energy divided by time; A: $\frac{1}{2}mv\div t$.' % sf(Pav, 5)))
assert Pav == 30000

# ---------------- 難 ----------------
# PH1 加速中的瞬時功率
m, v, a, f = 1000, 12, 1.5, 600
F = m * a + f
Q.append(mc(3,
    r'一輛質量 1000 kg 的汽車在水平路面上加速。在某一刻，汽車的速率為 12 m s$^{-1}$，加速度為 1.5 m s$^{-2}$，所受的阻力為 600 N。這一刻引擎的輸出功率是多少？',
    r'A car of mass 1000 kg accelerates on a level road. At a certain instant, its speed is 12 m s$^{-1}$, its acceleration is 1.5 m s$^{-2}$ and the resistive force on it is 600 N. What is the output power of the engine at this instant?',
    sf(F * v / 1e3) + ' kW', [sf(m * a * v / 1e3) + ' kW', sf(f * v / 1e3) + ' kW', sf((m * a - f) * v / 1e3) + ' kW'], 'D',
    r'$F-f=ma$，驅動力 $F=(1000)(1.5)+600=2100$ N，$P=Fv=(2100)(12)=%s$ W $=%s$ kW。A：漏了阻力；B：只計阻力；C：誤把阻力減去。' % (sf(F * v, 5), sf(F * v / 1e3)),
    r'$F-f=ma$, so driving force $F=(1000)(1.5)+600=2100$ N, $P=Fv=(2100)(12)=%s$ W $=%s$ kW. A: resistance omitted; B: resistance only; C: resistance subtracted.' % (sf(F * v, 5), sf(F * v / 1e3))))

# PH2 上斜最高速率
Pw, f, m = 45e3, 1500, 1000
comp = m * g / 10
v2 = Pw / (f + comp)
Q.append(mc(3,
    r'一輛質量 1000 kg 的汽車的最大輸出功率為 45 kW。它在水平路面上的最高速率為 30 m s$^{-1}$。假設阻力恆為 1500 N。汽車駛上一條斜路，沿斜路每行駛 10 m 便上升 1 m。汽車在斜路上的最高速率是多少？',
    r'The maximum output power of a car of mass 1000 kg is 45 kW. Its maximum speed on a level road is 30 m s$^{-1}$. Assume that the resistive force is always 1500 N. The car goes up a slope which rises 1 m for every 10 m along the slope. What is the maximum speed of the car on the slope?',
    sf(v2) + ' m s$^{-1}$', ['30.0 m s$^{-1}$', sf(Pw / comp) + ' m s$^{-1}$', sf(Pw / (f - comp)) + ' m s$^{-1}$'], 'A',
    r'在斜路上以最高速率勻速行駛時，驅動力 = 阻力 + 重量沿斜面分量 $=1500+\dfrac{(1000)(9.81)}{10}=%s$ N。$v=\dfrac{P}{F}=\dfrac{45\times10^{3}}{%s}=%s$ m s$^{-1}$。B：忽略了斜路；C：漏了阻力；D：誤把重量分量減去。' % (sf(f + comp, 4), sf(f + comp, 4), sf(v2)),
    r'At maximum speed on the slope the car moves uniformly: driving force = resistance + component of weight along the slope $=1500+\dfrac{(1000)(9.81)}{10}=%s$ N. $v=\dfrac{P}{F}=\dfrac{45\times10^{3}}{%s}=%s$ m s$^{-1}$. B: slope ignored; C: resistance omitted; D: weight component subtracted.' % (sf(f + comp, 4), sf(f + comp, 4), sf(v2))))

# PH3 恆功率下的運動（概念）
Q.append(mc(3,
    r'一輛汽車在水平路面上以 10 m s$^{-1}$ 行駛。司機隨即令引擎以恆定的最大輸出功率工作，假設阻力恆定。下列哪一項最能描述汽車隨後的運動？',
    r'A car is travelling at 10 m s$^{-1}$ on a level road. The driver then makes the engine work at a constant maximum output power. Assume that the resistive force is constant. Which of the following best describes the subsequent motion of the car?',
    ('速率增加，但加速度逐漸減小，速率趨向一個最高值', 'The speed increases, but the acceleration decreases gradually and the speed approaches a maximum value'),
    [('速率以恆定的加速度一直增加', 'The speed keeps increasing at a constant acceleration'),
     ('速率以恆定的加速度增加，直至達到最高速率後突然停止加速', 'The speed increases at a constant acceleration until the maximum speed is reached, then the acceleration stops suddenly'),
     ('速率增加，而加速度逐漸增大', 'The speed increases and the acceleration increases gradually')], 'C',
    r'$P$ 恆定，驅動力 $F=\dfrac{P}{v}$ 隨速率增加而減小，合力 $F-f$ 及加速度隨之減小。當 $F=f$ 時加速度為零，汽車以最高速率 $\dfrac{P}{f}$ 勻速行駛。A、B 誤以為驅動力恆定；D 方向相反。',
    r'With constant $P$, the driving force $F=\dfrac{P}{v}$ decreases as the speed increases, so the net force $F-f$ and the acceleration decrease. When $F=f$ the acceleration is zero and the car moves at the maximum speed $\dfrac{P}{f}$. A and B assume a constant driving force; D is the opposite trend.'))

# PH4 自由下墜時重力的瞬時功率
m, tt = 0.50, 2.0
v = g * tt
Pi = m * g * v
Q.append(mc(3,
    r'一個質量 0.50 kg 的球由靜止開始自由下墜。空氣阻力可略去不計。在 $t=2.0$ s 時，重力對球作功的功率是多少？',
    r'A ball of mass 0.50 kg falls freely from rest. Air resistance is negligible. What is the power at which gravity does work on the ball at $t=2.0$ s?',
    sf(Pi) + ' W', [sf(Pi / 2) + ' W', '0 W', sf(m * g) + ' W'], 'B',
    r'$t=2.0$ s 時 $v=gt=%s$ m s$^{-1}$，$P=Fv=mgv=(0.50)(9.81)(%s)=%s$ W。A：是首 2.0 s 的平均功率（平均速率為末速率的一半）；C：誤以為自由下墜時機械能守恆，重力便不作功（其實重力作正功，把重力勢能轉為動能）；D：只是球的重量的數值。' % (sf(v, 4), sf(v, 4), sf(Pi)),
    r'At $t=2.0$ s, $v=gt=%s$ m s$^{-1}$, $P=Fv=mgv=(0.50)(9.81)(%s)=%s$ W. A: this is the average power over the first 2.0 s (average speed is half the final speed); C: wrongly assumes that gravity does no work because mechanical energy is conserved (in fact gravity does positive work, converting PE into KE); D: only the value of the weight.' % (sf(v, 4), sf(v, 4), sf(Pi))))

# PH5 阻力 ∝ v，功率加倍 → 速率
Q.append(mc(3,
    r'一艘船所受的阻力與其速率成正比。船以某恆速率前進時，引擎的輸出功率為 $P$。若輸出功率增至 $2P$，船最終的恆速率會變為原來的多少倍？',
    r'The resistive force on a ship is directly proportional to its speed. When the ship moves at a certain constant speed, the output power of the engine is $P$. If the output power is increased to $2P$, how many times the original value will the final constant speed of the ship be?',
    times('1.41'), [times('2'), times('4'), times('1.26')], 'D',
    r'勻速時 $P=Fv=(kv)v=kv^{2}$，所以 $v\propto\sqrt{P}$。功率加倍，$v$ 變為 $\sqrt{2}\approx1.41$ 倍。A：誤以為 $v\propto P$；B：誤以為 $v\propto P^{2}$；C：$\sqrt[3]{2}$ 只適用於阻力與 $v^{2}$ 成正比的情況。',
    r'At constant speed $P=Fv=(kv)v=kv^{2}$, so $v\propto\sqrt{P}$. Doubling the power makes $v$ become $\sqrt{2}\approx1.41$ times. A: $v\propto P$ assumed; B: $v\propto P^{2}$ assumed; C: $\sqrt[3]{2}$ applies only when the resistance is proportional to $v^{2}$.'))

# PH6 判斷題 恆力由靜止
Q.append(mc(3,
    r'一架小車放在光滑的水平路軌上，受一個恆定的水平力 $F$ 作用，由靜止開始運動。下列哪些敘述正確？\\(1) $F$ 作功的功率隨時間增加。\\(2) 小車的動能與時間的平方成正比。\\(3) $F$ 作功的功率與小車的動能成正比。',
    r'A trolley on a smooth horizontal track is acted on by a constant horizontal force $F$ and starts moving from rest. Which of the following statements are correct?\\(1) The power at which $F$ does work increases with time.\\(2) The kinetic energy of the trolley is directly proportional to the square of the time.\\(3) The power at which $F$ does work is directly proportional to the kinetic energy of the trolley.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'加速度恆定，$v=at\propto t$。(1) $P=Fv\propto t$，對。(2) $KE=\frac{1}{2}mv^{2}\propto t^{2}$，對。(3) $P\propto v$ 而 $KE\propto v^{2}$，兩者不成正比，錯。',
    r'The acceleration is constant, so $v=at\propto t$. (1) $P=Fv\propto t$: correct. (2) $KE=\frac{1}{2}mv^{2}\propto t^{2}$: correct. (3) $P\propto v$ but $KE\propto v^{2}$, so they are not directly proportional: wrong.'))

# =====================================================================
# 功率 SQ（20 題：易 6、中 10、難 4）
# =====================================================================
T = 'power'

# PSQ1 易：舉啞鈴估算功率
m, h, n, tt = 5.0, 0.60, 15, 20
E1 = m * g * h
Pw = n * E1 / tt
Q.append(sq(1,
    r'一名學生想估算自己舉啞鈴時的平均輸出功率。她把一個質量 5.0 kg 的啞鈴由肩膊垂直舉高 0.60 m，在 20 s 內重複了 15 次。',
    r'A student wants to estimate her average output power when lifting a dumbbell. She raises a dumbbell of mass 5.0 kg vertically through 0.60 m from her shoulder, and repeats this 15 times in 20 s.',
    [P(2, 3, r'除了啞鈴的質量外，她還需要量度哪兩個物理量？分別寫出所用的儀器。',
       r'Apart from the mass of the dumbbell, which two physical quantities does she need to measure? State the instrument used for each.',
       r'每次舉起的高度：米尺 \quad 1\\完成 15 次所需的時間：停表 \quad 1',
       r'Height through which the dumbbell is raised each time: metre rule \quad 1\\Time taken for the 15 lifts: stop-watch \quad 1', '1+1'),
     P(2, 2, r'求每次舉起啞鈴時，啞鈴增加的重力勢能。', r'Find the gain in gravitational potential energy of the dumbbell in each lift.',
       r'$\Delta PE=mgh=(5.0)(9.81)(0.60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E1),
       r'$\Delta PE=mgh=(5.0)(9.81)(0.60)$ \quad 1M\\$=%s$ J \quad 1A' % sf(E1), '1M+1A'),
     P(2, 2, r'求她舉啞鈴的平均輸出功率。', r'Find her average output power in lifting the dumbbell.',
       r'$P=\dfrac{15\times%s}{20}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(E1, 4), sf(Pw)),
       r'$P=\dfrac{15\times%s}{20}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(E1, 4), sf(Pw)), '1M+1A'),
     P(1, 2, r'她的肌肉實際輸出的功率比 (c) 的答案大。提出一個原因。',
       r'The actual power output of her muscles is greater than the answer in (c). Suggest one reason.',
       r'她每次也要舉起自己的前臂／手臂（或身體內部有能量轉為熱）。 \quad 1',
       r'She also has to raise her own forearm / arm each time (or some energy is converted to heat in her body). \quad 1', '1')]))

# PSQ2 易：吊機吊貨櫃
m, h, tt = 2400, 18, 45
W = m * g
E = W * h
Pw = E / tt
v = h / tt
Q.append(sq(1,
    r'一部吊機把一個質量 2400 kg 的貨櫃由地面以恆速率吊高 18 m，用了 45 s（如圖，不按比例）。不計空氣阻力。',
    r'A crane lifts a container of mass 2400 kg from the ground through 18 m at a constant speed in 45 s (see the figure, not to scale). Neglect air resistance.',
    [P(2, 2, r'求吊索對貨櫃的拉力。解釋你的答案。', r'Find the pull of the cable on the container. Explain your answer.',
       r'貨櫃以恆速率上升，合力為零，所以拉力 = 重量 \quad 1\\$=(2400)(9.81)=%s$ N \quad 1A' % sci(W),
       r'The container rises at constant speed, so the net force is zero and the pull = weight \quad 1\\$=(2400)(9.81)=%s$ N \quad 1A' % sci(W), '1+1A'),
     P(2, 2, r'求吊機對貨櫃所作的功。', r'Find the work done by the crane on the container.',
       r'$W=Fs=(%s)(18)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(W), sci(E)),
       r'$W=Fs=(%s)(18)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(W), sci(E)), '1M+1A'),
     P(2, 2, r'求吊機的輸出功率。', r'Find the output power of the crane.',
       r'$P=\dfrac{W}{t}=\dfrac{%s}{45}$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sci(E), sci(Pw), sf(Pw / 1e3)),
       r'$P=\dfrac{W}{t}=\dfrac{%s}{45}$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sci(E), sci(Pw), sf(Pw / 1e3)), '1M+1A'),
     P(2, 2, r'求貨櫃上升的速率，並以 $P=Fv$ 驗證 (c) 的答案。', r'Find the speed at which the container rises, and use $P=Fv$ to verify the answer in (c).',
       r'$v=\dfrac{18}{45}=0.40$ m s$^{-1}$ \quad 1A\\$P=Fv=(%s)(0.40)=%s$ W，與 (c) 相同 \quad 1' % (sci(W), sci(Pw)),
       r'$v=\dfrac{18}{45}=0.40$ m s$^{-1}$ \quad 1A\\$P=Fv=(%s)(0.40)=%s$ W, same as (c) \quad 1' % (sci(W), sci(Pw)), '1A+1')],
    fig_zh=crane('zh', '2400 kg', '18 m', r'$v$'), fig_en=crane('en', '2400 kg', '18 m', r'$v$')))
assert abs(v - 0.40) < 1e-12

# PSQ3 易：汽車勻速
v, f = 25, 800
Pw = f * v
Q.append(sq(1,
    r'一輛汽車在水平路面上以 25 m s$^{-1}$ 的恆速率行駛，所受的總阻力為 800 N（如圖）。',
    r'A car travels at a constant speed of 25 m s$^{-1}$ on a level road. The total resistive force on it is 800 N (see the figure).',
    [P(2, 2, r'驅動力是多少？解釋你的答案。', r'What is the driving force? Explain your answer.',
       r'汽車勻速行駛，合力為零 \quad 1\\驅動力 = 阻力 = 800 N \quad 1A',
       r'The car moves at constant velocity, so the net force is zero \quad 1\\Driving force = resistance = 800 N \quad 1A', '1+1A'),
     P(2, 2, r'求引擎的輸出功率。', r'Find the output power of the engine.',
       r'$P=Fv=(800)(25)$ \quad 1M\\$=%s$ W（20 kW） \quad 1A' % SC(Pw, 2)[1:-1],
       r'$P=Fv=(800)(25)$ \quad 1M\\$=%s$ W (20 kW) \quad 1A' % SC(Pw, 2)[1:-1], '1M+1A'),
     P(2, 2, r'求驅動力在 10 分鐘內所作的功。', r'Find the work done by the driving force in 10 minutes.',
       r'$W=Pt=(%s)(10\times60)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Pw, 2), sci(Pw * 600, 2)),
       r'$W=Pt=(%s)(10\times60)$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Pw, 2), sci(Pw * 600, 2)), '1M+1A')],
    fig_zh=car('zh', v=r'25 m s$^{-1}$', F='驅動力', R='阻力 800 N'),
    fig_en=car('en', v=r'25 m s$^{-1}$', F='driving force', R='resistance 800 N')))

# PSQ4 易：三部升降機表格
data = {'X': (400, 15, 20), 'Y': (250, 28, 18), 'Z': (600, 12, 30)}
Wk = {k: mm * g * hh for k, (mm, hh, tt) in data.items()}
Pk = {k: Wk[k] / data[k][2] for k in data}
assert max(Pk, key=Pk.get) == 'Y' and max(Wk, key=Wk.get) == 'Z' and min(Pk, key=Pk.get) == 'Z'
rows = [(('升降機', 'Lift'), ['X', 'Y', 'Z']),
        (('負載質量 / kg', 'Mass of load / kg'), ['400', '250', '600']),
        (('上升高度 / m', 'Height risen / m'), ['15', '28', '12']),
        (('所需時間 / s', 'Time taken / s'), ['20', '18', '30'])]
Q.append(sq(1,
    r'下表顯示三部載貨升降機 X、Y 和 Z 把負載勻速吊起的資料。不計升降機本身的質量及摩擦。',
    r'The table shows data for three goods lifts X, Y and Z raising their loads uniformly. Neglect the mass of the lifts themselves and friction.',
    [P(2, 2, r'求升降機 X 對負載所作的功。', r'Find the work done by lift X on its load.',
       r'$W=mgh=(400)(9.81)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wk['X']),
       r'$W=mgh=(400)(9.81)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Wk['X']), '1M+1A'),
     P(3, 3, r'求每部升降機的輸出功率，並指出哪一部的功率最大。', r'Find the output power of each lift and state which one has the greatest power.',
       r'$P=\dfrac{mgh}{t}$ \quad 1M\\X：%s kW；Y：%s kW；Z：%s kW \quad 1A\\Y 的功率最大 \quad 1A' % (sf(Pk['X'] / 1e3), sf(Pk['Y'] / 1e3), sf(Pk['Z'] / 1e3)),
       r'$P=\dfrac{mgh}{t}$ \quad 1M\\X: %s kW; Y: %s kW; Z: %s kW \quad 1A\\Y has the greatest power \quad 1A' % (sf(Pk['X'] / 1e3), sf(Pk['Y'] / 1e3), sf(Pk['Z'] / 1e3)), '1M+1A+1A'),
     P(2, 2, r'一名學生說：「Z 所作的功最多，所以 Z 的功率最大。」評論這說法。', r'A student says, ‘Z does the most work, so Z has the greatest power.’ Comment on this statement.',
       r'Z 確實作功最多（$%s$ J），但所需時間最長 \quad 1\\功率是作功的快慢（$W/t$），Z 的功率反而最小，所以說法錯誤 \quad 1' % sci(Wk['Z']),
       r'Z does do the most work ($%s$ J), but it takes the longest time \quad 1\\Power is the rate of doing work ($W/t$); Z actually has the smallest power, so the statement is wrong \quad 1' % sci(Wk['Z']), '1+1')],
    **figs(table, rows, cw=1.3, hw=3.4)))

# PSQ5 易：P–t 圖面積
E1, E2, E3 = 0.5 * 4 * 12, 6 * 12, 0.5 * 2 * 12
Et = E1 + E2 + E3
Q.append(sq(1,
    r'下圖顯示一部玩具吊機的電動機輸出功率 $P$ 在 12 s 內隨時間 $t$ 的變化。',
    r'The graph shows how the output power $P$ of the motor of a toy crane varies with time $t$ over 12 s.',
    [P(2, 2, r'求電動機在 $t=4$ s 至 $t=10$ s 期間輸出的能量。', r'Find the energy given out by the motor from $t=4$ s to $t=10$ s.',
       r'能量 = $P$–$t$ 圖下的面積 $=(12)(10-4)$ \quad 1M\\$=72$ J \quad 1A',
       r'Energy = area under the $P$–$t$ graph $=(12)(10-4)$ \quad 1M\\$=72$ J \quad 1A', '1M+1A'),
     P(2, 2, r'求電動機在整段 12 s 內輸出的總能量。', r'Find the total energy given out by the motor in the whole 12 s.',
       r'$E=\frac{1}{2}(4)(12)+72+\frac{1}{2}(2)(12)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Et),
       r'$E=\frac{1}{2}(4)(12)+72+\frac{1}{2}(2)(12)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Et), '1M+1A'),
     P(2, 2, r'求電動機在這 12 s 內的平均輸出功率。', r'Find the average output power of the motor in these 12 s.',
       r'$P_\text{平均}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Et), sf(Et / 12, 2)),
       r'$P_\text{av}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Et), sf(Et / 12, 2)), '1M+1A')],
    fig=graph('zh', 6, 5, 2, 3, [(0, 0), (4, 12), (10, 12), (12, 0)], r'$t$ / s', r'$P$ / W')))
assert Et == 108

# PSQ6 易：滑水
Tn, v = 450, 12
Pw = Tn * v
Q.append(sq(1,
    r'一艘快艇用一條水平的繩拉動一名滑水人士，兩者以 12 m s$^{-1}$ 的恆速率前進。繩的張力為 450 N。',
    r'A speedboat tows a water-skier with a horizontal rope. Both move at a constant speed of 12 m s$^{-1}$. The tension in the rope is 450 N.',
    [P(2, 2, r'求繩對滑水人士作功的功率。', r'Find the power at which the rope does work on the water-skier.',
       r'$P=Fv=(450)(12)$ \quad 1M\\$=5400$ W \quad 1A', r'$P=Fv=(450)(12)$ \quad 1M\\$=5400$ W \quad 1A', '1M+1A'),
     P(2, 2, r'求繩的拉力在 30 s 內對滑水人士所作的功。', r'Find the work done by the pull of the rope on the water-skier in 30 s.',
       r'$W=Pt=(5400)(30)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Pw * 30),
       r'$W=Pt=(5400)(30)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Pw * 30), '1M+1A'),
     P(1, 2, r'解釋為何快艇引擎的輸出功率必須大於 (a) 的答案。', r'Explain why the output power of the engine of the speedboat must be greater than the answer in (a).',
       r'快艇本身也受水和空氣的阻力，引擎也要克服這些阻力作功。 \quad 1',
       r'The speedboat itself also experiences water and air resistance, and the engine must also do work against these. \quad 1', '1')]))

# ---------------- 中 ----------------
# PSQ7 中：貨車上斜
m, k, v, f = 8000, 25, 10, 2400
comp = m * g / k
F = comp + f
Pw = F * v
v2 = Pw / f
Q.append(sq(2,
    r'一輛質量 8000 kg 的貨車以 10 m s$^{-1}$ 的恆速率駛上一條斜路。貨車沿斜路每行駛 25 m 便上升 1 m（如圖，不按比例）。貨車所受的總阻力為 2400 N。',
    r'A truck of mass 8000 kg is driven up a slope at a constant speed of 10 m s$^{-1}$. The truck rises 1 m for every 25 m it travels along the slope (see the figure, not to scale). The total resistive force on the truck is 2400 N.',
    [P(2, 2, r'求貨車重量沿斜面的分量。', r'Find the component of the weight of the truck along the slope.',
       r'分量 $=mg\times\dfrac{1}{25}=\dfrac{(8000)(9.81)}{25}$ \quad 1M\\$=%s$ N \quad 1A' % sf(comp),
       r'Component $=mg\times\dfrac{1}{25}=\dfrac{(8000)(9.81)}{25}$ \quad 1M\\$=%s$ N \quad 1A' % sf(comp), '1M+1A'),
     P(1, 2, r'求驅動力。', r'Find the driving force.',
       r'驅動力 $=%s+2400=%s$ N \quad 1A' % (sf(comp, 4), sf(F)),
       r'Driving force $=%s+2400=%s$ N \quad 1A' % (sf(comp, 4), sf(F)), '1A'),
     P(2, 2, r'求引擎的輸出功率。', r'Find the output power of the engine.',
       r'$P=Fv=(%s)(10)$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sf(F, 4), sci(Pw), sf(Pw / 1e3)),
       r'$P=Fv=(%s)(10)$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sf(F, 4), sci(Pw), sf(Pw / 1e3)), '1M+1A'),
     P(2, 2, r'貨車駛到水平路面後，司機保持引擎的輸出功率不變。假設阻力仍為 2400 N，求貨車在水平路面上可達的最高速率。',
       r'After reaching a level road, the driver keeps the output power of the engine unchanged. Assuming the resistive force is still 2400 N, find the maximum speed the truck can reach on the level road.',
       r'最高速率時驅動力 = 阻力：$v=\dfrac{P}{f}=\dfrac{%s}{2400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(Pw), sf(v2)),
       r'At maximum speed, driving force = resistance: $v=\dfrac{P}{f}=\dfrac{%s}{2400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sci(Pw), sf(v2)), '1M+1A')],
    **figs(incline, 6.0, 1.4, ('貨車', 'truck'), '25 m', '1 m', v=r'10 m s$^{-1}$')))

# PSQ8 中：v–t 圖，加速中功率
m, f = 1500, 900
a = 12 / 6.0
F = m * a + f
P4 = F * 8.0
Q.append(sq(2,
    r'一輛質量 1500 kg 的汽車在水平路面上由靜止開始行駛，其速度–時間線圖如下。汽車所受的阻力恆為 900 N。',
    r'A car of mass 1500 kg starts from rest on a level road. Its velocity–time graph is shown below. The resistive force on the car is always 900 N.',
    [P(1, 1, r'求汽車在首 6.0 s 的加速度。', r'Find the acceleration of the car in the first 6.0 s.',
       r'$a=\dfrac{12}{6.0}=2.0$ m s$^{-2}$ \quad 1A', r'$a=\dfrac{12}{6.0}=2.0$ m s$^{-2}$ \quad 1A', '1A'),
     P(2, 2, r'求首 6.0 s 內的驅動力。', r'Find the driving force in the first 6.0 s.',
       r'$F-900=(1500)(2.0)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2),
       r'$F-900=(1500)(2.0)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2), '1M+1A'),
     P(2, 2, r'求 $t=4.0$ s 時引擎的輸出功率。', r'Find the output power of the engine at $t=4.0$ s.',
       r'$t=4.0$ s 時 $v=8.0$ m s$^{-1}$，$P=Fv=(3900)(8.0)$ \quad 1M\\$=%s$ W \quad 1A' % sci(P4),
       r'At $t=4.0$ s, $v=8.0$ m s$^{-1}$, $P=Fv=(3900)(8.0)$ \quad 1M\\$=%s$ W \quad 1A' % sci(P4), '1M+1A'),
     P(2, 2, r'在首 6.0 s 內驅動力不變，但引擎的輸出功率卻不斷增加。解釋為何如此。並求 $t=6.0$ s 後引擎的輸出功率。',
       r'In the first 6.0 s the driving force is constant, but the output power of the engine keeps increasing. Explain why. Also find the output power of the engine after $t=6.0$ s.',
       r'$P=Fv$，$F$ 不變而 $v$ 增加，所以 $P$ 增加 \quad 1\\$t>6.0$ s 時勻速，$F=900$ N，$P=(900)(12)=%s$ W \quad 1A' % sf(900 * 12),
       r'$P=Fv$; $F$ is constant while $v$ increases, so $P$ increases \quad 1\\For $t>6.0$ s the car moves uniformly, $F=900$ N, $P=(900)(12)=%s$ W \quad 1A' % sf(900 * 12), '1+1A')],
    fig=graph('zh', 8, 7, 1, 2, [(0, 0), (6, 12), (8, 12)], r'$t$ / s', r'$v$ / m s$^{-1}$')))
assert F == 3900

# PSQ9 中：升降機（有摩擦）
mc_, n, mp, v, fr = 600, 8, 65, 2.0, 1200
M = mc_ + n * mp
Tn = M * g + fr
Pw = Tn * v
t45 = 45 / v
E45 = Pw * t45
M2 = M - 3 * mp
P2 = (M2 * g + fr) * v
Q.append(sq(2,
    r'一部升降機的機廂質量為 600 kg，載有 8 名乘客（每名質量 65 kg），以 2.0 m s$^{-1}$ 的恆速率上升。機廂所受的摩擦力為 1200 N。',
    r'The car of a lift has a mass of 600 kg. It carries 8 passengers (each of mass 65 kg) and rises at a constant speed of 2.0 m s$^{-1}$. The frictional force on the car is 1200 N.',
    [P(2, 2, r'求吊索的張力。', r'Find the tension in the cable.',
       r'$T=(600+8\times65)(9.81)+1200$ \quad 1M\\$=%s$ N \quad 1A' % sci(Tn),
       r'$T=(600+8\times65)(9.81)+1200$ \quad 1M\\$=%s$ N \quad 1A' % sci(Tn), '1M+1A'),
     P(2, 2, r'求電動機的輸出功率。', r'Find the output power of the motor.',
       r'$P=Tv=(%s)(2.0)$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sf(Tn, 5), sci(Pw), sf(Pw / 1e3)),
       r'$P=Tv=(%s)(2.0)$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sf(Tn, 5), sci(Pw), sf(Pw / 1e3)), '1M+1A'),
     P(2, 2, r'升降機上升了 45 m。求電動機在這段時間內輸出的能量。', r'The lift rises through 45 m. Find the energy given out by the motor during this time.',
       r'$t=\dfrac{45}{2.0}=22.5$ s \quad 1M\\$E=Pt=%s$ J \quad 1A' % sci(E45),
       r'$t=\dfrac{45}{2.0}=22.5$ s \quad 1M\\$E=Pt=%s$ J \quad 1A' % sci(E45), '1M+1A'),
     P(2, 2, r'在另一次行程中，只有 5 名乘客，升降機以相同速率上升。摩擦力不變，求電動機的輸出功率。', r'On another trip there are only 5 passengers and the lift rises at the same speed. The frictional force is unchanged. Find the output power of the motor.',
       r'$P=[(600+5\times65)(9.81)+1200](2.0)$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sci(P2), sf(P2 / 1e3)),
       r'$P=[(600+5\times65)(9.81)+1200](2.0)$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sci(P2), sf(P2 / 1e3)), '1M+1A')]))

# PSQ10 中：纜車沿路軌上山
m, Ls, h, v, fr = 3000, 1500, 300, 4.0, 2000
tt = Ls / v
dPE = m * g * h
Wf = fr * Ls
Pav = (dPE + Wf) / tt
Q.append(sq(2,
    r'一輛登山纜車（連乘客）的總質量為 3000 kg，以 4.0 m s$^{-1}$ 的恆速率沿一條長 1500 m 的路軌上山，垂直上升 300 m（如圖，不按比例）。纜車所受的摩擦力恆為 2000 N。',
    r'A funicular car (with passengers) of total mass 3000 kg travels up a track of length 1500 m at a constant speed of 4.0 m s$^{-1}$, rising a vertical height of 300 m (see the figure, not to scale). The frictional force on the car is always 2000 N.',
    [P(1, 1, r'求纜車上山所需的時間。', r'Find the time taken for the car to travel up the track.',
       r'$t=\dfrac{1500}{4.0}=375$ s \quad 1A', r'$t=\dfrac{1500}{4.0}=375$ s \quad 1A', '1A'),
     P(2, 2, r'求纜車增加的重力勢能。', r'Find the gain in gravitational potential energy of the car.',
       r'$\Delta PE=mgh=(3000)(9.81)(300)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE),
       r'$\Delta PE=mgh=(3000)(9.81)(300)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE), '1M+1A'),
     P(1, 1, r'求纜車克服摩擦所作的功。', r'Find the work done against friction.',
       r'$W=(2000)(1500)=%s$ J \quad 1A' % sci(Wf, 2), r'$W=(2000)(1500)=%s$ J \quad 1A' % sci(Wf, 2), '1A'),
     P(2, 2, r'求拖動纜車的電動機的輸出功率。', r'Find the output power of the motor hauling the car.',
       r'$P=\dfrac{%s+%s}{375}$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sci(dPE), sci(Wf, 2), sci(Pav), sf(Pav / 1e3)),
       r'$P=\dfrac{%s+%s}{375}$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sci(dPE), sci(Wf, 2), sci(Pav), sf(Pav / 1e3)), '1M+1A')],
    **figs(incline, 6.0, 2.2, ('纜車', 'car'), '1500 m', '300 m', v=r'4.0 m s$^{-1}$')))

# PSQ11 中：恆功率 表格
vs = [10, 15, 20, 25]
Fs = [6000, 4000, 3000, 2400]
assert all(a * b == 60000 for a, b in zip(vs, Fs))
m, f15 = 1250, 1100
a15 = (4000 - f15) / m
rows = [(('速率 / m s$^{-1}$', 'Speed / m s$^{-1}$'), [str(x) for x in vs]),
        (('驅動力 / N', 'Driving force / N'), [str(x) for x in Fs])]
Q.append(sq(2,
    r'一輛質量 1250 kg 的汽車在水平路面上以最大輸出功率加速。下表顯示汽車在不同速率時的驅動力。',
    r'A car of mass 1250 kg accelerates on a level road at its maximum output power. The table shows the driving force on the car at different speeds.',
    [P(2, 2, r'證明汽車的輸出功率恆定，並求其數值。', r'Show that the output power of the car is constant, and find its value.',
       r'每組數據 $Fv=10\times6000=15\times4000=\cdots=60\,000$ W \quad 1\\$P=60$ kW \quad 1A',
       r'For each set of data $Fv=10\times6000=15\times4000=\cdots=60\,000$ W \quad 1\\$P=60$ kW \quad 1A', '1+1A'),
     P(2, 2, r'汽車在這路面上的最高速率為 30 m s$^{-1}$。求汽車以最高速率行駛時所受的阻力。', r'The maximum speed of the car on this road is 30 m s$^{-1}$. Find the resistive force on the car when it travels at its maximum speed.',
       r'最高速率時加速度為零，阻力 = 驅動力 \quad 1M\\$f=\dfrac{60\,000}{30}=2000$ N \quad 1A',
       r'At maximum speed the acceleration is zero, so resistance = driving force \quad 1M\\$f=\dfrac{60\,000}{30}=2000$ N \quad 1A', '1M+1A'),
     P(2, 2, r'汽車速率為 15 m s$^{-1}$ 時所受的阻力為 1100 N。求這時汽車的加速度。', r'When the speed of the car is 15 m s$^{-1}$, the resistive force on it is 1100 N. Find the acceleration of the car at this moment.',
       r'$a=\dfrac{4000-1100}{1250}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a15),
       r'$a=\dfrac{4000-1100}{1250}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a15), '1M+1A')],
    **figs(table, rows, cw=1.3, hw=3.6)))

# PSQ12 中：水泵把水抽到高處
mr, h, vo = 180 / 60, 25, 3.0
pPE = mr * g * h
pKE = 0.5 * mr * vo ** 2
Q.append(sq(2,
    r'一部水泵把水由水塘抽到 25 m 高的水缸，每分鐘抽 180 kg 的水。水以 3.0 m s$^{-1}$ 的速率離開水管流入水缸（如圖，不按比例）。',
    r'A pump raises water from a reservoir to a tank 25 m above it, at a rate of 180 kg of water per minute. The water leaves the pipe and flows into the tank at a speed of 3.0 m s$^{-1}$ (see the figure, not to scale).',
    [P(2, 2, r'求水每秒增加的重力勢能。', r'Find the gain in gravitational potential energy of the water per second.',
       r'每秒質量 $=\dfrac{180}{60}=3.0$ kg \quad 1M\\每秒 $\Delta PE=(3.0)(9.81)(25)=%s$ J \quad 1A' % sf(pPE),
       r'Mass per second $=\dfrac{180}{60}=3.0$ kg \quad 1M\\$\Delta PE$ per second $=(3.0)(9.81)(25)=%s$ J \quad 1A' % sf(pPE), '1M+1A'),
     P(1, 1, r'求水每秒得到的動能。', r'Find the kinetic energy gained by the water per second.',
       r'每秒 $KE=\frac{1}{2}(3.0)(3.0)^{2}=%s$ J \quad 1A' % sf(pKE),
       r'$KE$ per second $=\frac{1}{2}(3.0)(3.0)^{2}=%s$ J \quad 1A' % sf(pKE), '1A'),
     P(1, 1, r'求水泵所需的最小輸出功率。', r'Find the minimum output power of the pump.',
       r'$P=%s+%s=%s$ W \quad 1A' % (sf(pPE, 4), sf(pKE), sf(pPE + pKE)),
       r'$P=%s+%s=%s$ W \quad 1A' % (sf(pPE, 4), sf(pKE), sf(pPE + pKE)), '1A'),
     P(1, 2, r'實際上水泵的輸出功率比 (c) 的答案大。提出一個原因。', r'In fact the output power of the pump is greater than the answer in (c). Suggest one reason.',
       r'水與水管之間有摩擦，部分能量轉為熱（或水管中的水也有動能損失）。 \quad 1',
       r'There is friction between the water and the pipe, so some energy is converted to heat. \quad 1', '1')],
    **figs(pumpfig, '25 m', r'3.0 m s$^{-1}$')))

# PSQ13 中：抓舉
m, h, tt = 100, 1.8, 0.75
dPE = m * g * h
Q.append(sq(2,
    r'一名舉重運動員在抓舉時，把一支質量 100 kg 的槓鈴由地面靜止舉起，在 0.75 s 內舉高 1.8 m 至頭頂，槓鈴在最高點時靜止。',
    r'In a snatch, a weightlifter raises a barbell of mass 100 kg from rest on the floor through 1.8 m to above his head in 0.75 s. The barbell is at rest at the highest point.',
    [P(2, 2, r'求槓鈴增加的重力勢能。', r'Find the gain in gravitational potential energy of the barbell.',
       r'$\Delta PE=(100)(9.81)(1.8)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE),
       r'$\Delta PE=(100)(9.81)(1.8)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE), '1M+1A'),
     P(2, 2, r'求他舉起槓鈴的平均功率。', r'Find his average power in raising the barbell.',
       r'$P=\dfrac{%s}{0.75}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(dPE), sci(dPE / tt)),
       r'$P=\dfrac{%s}{0.75}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(dPE), sci(dPE / tt)), '1M+1A'),
     P(2, 2, r'他隨後把槓鈴靜止地舉在頭頂 3.0 s。在這 3.0 s 內，他對槓鈴作功的功率是多少？解釋你的答案。', r'He then holds the barbell stationary above his head for 3.0 s. What is the power at which he does work on the barbell during these 3.0 s? Explain your answer.',
       r'功率為零 \quad 1A\\槓鈴沒有位移，他對槓鈴不作功（雖然他仍感到疲累） \quad 1',
       r'The power is zero \quad 1A\\The barbell has no displacement, so no work is done on it (although he still feels tired) \quad 1', '1A+1')]))

# PSQ14 中：雪橇
Tn, a, v, d = 60, 25, 1.5, 120
Fx = Tn * cosd(a)
Wk = Fx * d
Pw = Fx * v
Q.append(sq(2,
    r'一名小孩坐在雪橇上，被一條與水平成 $25^\circ$ 的繩以 60 N 的張力拉動，沿水平雪地以 1.5 m s$^{-1}$ 的恆速率前進 120 m（如圖）。',
    r'A child sitting on a sledge is pulled by a rope at $25^\circ$ to the horizontal with a tension of 60 N. The sledge moves 120 m along level snow at a constant speed of 1.5 m s$^{-1}$ (see the figure).',
    [P(1, 1, r'求張力的水平分量。', r'Find the horizontal component of the tension.',
       r'$F_x=60\cos25^\circ=%s$ N \quad 1A' % sf(Fx), r'$F_x=60\cos25^\circ=%s$ N \quad 1A' % sf(Fx), '1A'),
     P(2, 2, r'求繩的拉力在這 120 m 內所作的功。', r'Find the work done by the pull of the rope over the 120 m.',
       r'$W=F_x s=(%s)(120)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(Fx, 4), sci(Wk)),
       r'$W=F_x s=(%s)(120)$ \quad 1M\\$=%s$ J \quad 1A' % (sf(Fx, 4), sci(Wk)), '1M+1A'),
     P(2, 2, r'求繩的拉力作功的功率。', r'Find the power at which the pull of the rope does work.',
       r'$P=F_x v=(%s)(1.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Fx, 4), sf(Pw)),
       r'$P=F_x v=(%s)(1.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Fx, 4), sf(Pw)), '1M+1A'),
     P(1, 2, r'雪橇所受的摩擦力是多少？解釋你的答案。', r'What is the frictional force on the sledge? Explain your answer.',
       r'雪橇勻速前進，水平合力為零，摩擦力 $=F_x=%s$ N \quad 1' % sf(Fx),
       r'The sledge moves uniformly, so the horizontal net force is zero and friction $=F_x=%s$ N \quad 1' % sf(Fx), '1')],
    **figs(pull, ('雪橇', 'sledge'), '60 N', r'25$^\circ$', v=r'1.5 m s$^{-1}$', angdeg=25)))

# PSQ15 中：單車手阻力表
vs = [4.0, 6.0, 8.0]
fs = [12, 20, 32]
Ps = [a * b for a, b in zip(vs, fs)]
rows = [(('速率 / m s$^{-1}$', 'Speed / m s$^{-1}$'), ['4.0', '6.0', '8.0']),
        (('總阻力 / N', 'Total resistance / N'), [str(x) for x in fs])]
Q.append(sq(2,
    r'一名單車手在水平路面上以不同的恆速率踏單車。下表顯示單車（連車手）在不同速率時所受的總阻力。',
    r'A cyclist rides at different constant speeds on a level road. The table shows the total resistive force on the bicycle (with the cyclist) at different speeds.',
    [P(2, 2, r'求單車手在每個速率時的輸出功率。', r'Find the output power of the cyclist at each speed.',
       r'勻速時 $P=fv$ \quad 1M\\4.0 m s$^{-1}$：%s W；6.0 m s$^{-1}$：%s W；8.0 m s$^{-1}$：%s W \quad 1A' % tuple(sf(x) for x in Ps),
       r'At constant speed $P=fv$ \quad 1M\\4.0 m s$^{-1}$: %s W; 6.0 m s$^{-1}$: %s W; 8.0 m s$^{-1}$: %s W \quad 1A' % tuple(sf(x) for x in Ps), '1M+1A'),
     P(2, 2, r'速率由 4.0 m s$^{-1}$ 加倍至 8.0 m s$^{-1}$ 時，所需的功率增至超過原來的兩倍。解釋為何如此。', r'When the speed is doubled from 4.0 m s$^{-1}$ to 8.0 m s$^{-1}$, the power required becomes more than twice the original. Explain why.',
       r'$P=fv$ \quad 1\\速率增加時阻力 $f$ 也增加（由 12 N 增至 32 N），所以 $P$ 增至多於兩倍（約 %s 倍） \quad 1' % sf(Ps[2] / Ps[0], 3),
       r'$P=fv$ \quad 1\\The resistance $f$ also increases with speed (from 12 N to 32 N), so $P$ becomes more than doubled (about %s times) \quad 1' % sf(Ps[2] / Ps[0], 3), '1+1'),
     P(1, 1, r'單車手可持續的最大輸出功率為 180 W。他在這路面上的最高速率在哪兩個表列速率之間？', r'The maximum output power that the cyclist can sustain is 180 W. Between which two speeds in the table does his maximum speed on this road lie?',
       r'在 6.0 m s$^{-1}$ 與 8.0 m s$^{-1}$ 之間（120 W < 180 W < 256 W） \quad 1',
       r'Between 6.0 m s$^{-1}$ and 8.0 m s$^{-1}$ (120 W < 180 W < 256 W) \quad 1', '1')],
    **figs(table, rows, cw=1.4, hw=3.8)))

# PSQ16 中：直接舉起 vs 斜台
m, h, Ls, t1, t2 = 25, 0.80, 3.2, 1.2, 4.0
Wk = m * g * h
Fr = Wk / Ls
P1, P2 = Wk / t1, Wk / t2
Q.append(sq(2,
    r'一名學生要把一個質量 25 kg 的箱子放到 0.80 m 高的平台上。\\方法 1：在 1.2 s 內把箱子垂直勻速舉上平台。\\方法 2：沿一條長 3.2 m 的光滑斜台，以平行於斜台的力在 4.0 s 內把箱子勻速推上平台（如圖，不按比例）。',
    r'A student wants to put a box of mass 25 kg onto a platform 0.80 m high.\\Method 1: lift the box vertically onto the platform at constant speed in 1.2 s.\\Method 2: push the box at constant speed up a smooth ramp of length 3.2 m onto the platform in 4.0 s, with a force parallel to the ramp (see the figure, not to scale).',
    [P(2, 2, r'求方法 1 中學生所作的功。', r'Find the work done by the student in method 1.',
       r'$W=mgh=(25)(9.81)(0.80)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wk),
       r'$W=mgh=(25)(9.81)(0.80)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wk), '1M+1A'),
     P(2, 2, r'求方法 2 中所需的推力。', r'Find the pushing force required in method 2.',
       r'斜台光滑，推力所作的功 = $mgh$：$F(3.2)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(Wk, 4), sf(Fr)),
       r'The ramp is smooth, so work done by the push = $mgh$: $F(3.2)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(Wk, 4), sf(Fr)), '1M+1A'),
     P(2, 2, r'分別求兩個方法中學生作功的平均功率。', r'Find the average power of the student in each method.',
       r'方法 1：$P=\dfrac{%s}{1.2}=%s$ W \quad 1A\\方法 2：$P=\dfrac{%s}{4.0}=%s$ W \quad 1A' % (sf(Wk, 4), sf(P1), sf(Wk, 4), sf(P2)),
       r'Method 1: $P=\dfrac{%s}{1.2}=%s$ W \quad 1A\\Method 2: $P=\dfrac{%s}{4.0}=%s$ W \quad 1A' % (sf(Wk, 4), sf(P1), sf(Wk, 4), sf(P2)), '1A+1A'),
     P(1, 2, r'兩個方法所作的功相同。指出方法 2 的一個好處。', r'The work done in the two methods is the same. State one advantage of method 2.',
       r'所需的力較小（或所需的功率較小）。 \quad 1', r'A smaller force (or a smaller power) is needed. \quad 1', '1')],
    **figs(incline, 5.5, 1.6, ('箱子', 'box'), '3.2 m', '0.80 m', force=('推力', 'push'))))

# ---------------- 難 ----------------
# PSQ17 難：扶手電梯
h, Ls, v, n, m, Pf, Pmax = 6.0, 12, 0.50, 25, 60, 1.5e3, 8.0e3
vy = v * h / Ls
Pg = n * m * g * vy
Pt = Pg + Pf
P40 = 40 * m * g * vy + Pf
Q.append(sq(3,
    r'一條扶手電梯長 12 m，垂直上升 6.0 m，梯級沿電梯以 0.50 m s$^{-1}$ 的恆速率移動（如圖，不按比例）。平均任何時刻都有 25 名乘客（每名質量 60 kg）站在電梯上。電動機另需 1.5 kW 的功率克服摩擦。',
    r'An escalator is 12 m long and rises a vertical height of 6.0 m. Its steps move along the escalator at a constant speed of 0.50 m s$^{-1}$ (see the figure, not to scale). On average there are 25 passengers (each of mass 60 kg) standing on it at any moment. The motor also needs a power of 1.5 kW to overcome friction.',
    [P(1, 1, r'求乘客上升的垂直速率。', r'Find the vertical rate at which the passengers rise.',
       r'$v_y=0.50\times\dfrac{6.0}{12}=0.25$ m s$^{-1}$ \quad 1A', r'$v_y=0.50\times\dfrac{6.0}{12}=0.25$ m s$^{-1}$ \quad 1A', '1A'),
     P(2, 2, r'求乘客的重力勢能增加的總功率。', r'Find the total rate of increase of the gravitational potential energy of the passengers.',
       r'$P=nmgv_y=(25)(60)(9.81)(0.25)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pg),
       r'$P=nmgv_y=(25)(60)(9.81)(0.25)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pg), '1M+1A'),
     P(1, 1, r'求電動機的輸出功率。', r'Find the output power of the motor.',
       r'$P=%s+1500=%s$ W（%s kW） \quad 1A' % (sf(Pg, 4), sf(Pt), sf(Pt / 1e3)),
       r'$P=%s+1500=%s$ W (%s kW) \quad 1A' % (sf(Pg, 4), sf(Pt), sf(Pt / 1e3)), '1A'),
     P(2, 2, r'電動機的最大輸出功率為 8.0 kW。在繁忙時間，電梯上平均有 40 名乘客。判斷電動機能否保持梯級的速率不變。', r'The maximum output power of the motor is 8.0 kW. In rush hours there are on average 40 passengers on the escalator. Determine whether the motor can keep the speed of the steps unchanged.',
       r'所需功率 $=(40)(60)(9.81)(0.25)+1500=%s$ W \quad 1M\\$%s$ W < 8000 W，所以可以 \quad 1A' % (sf(P40), sf(P40)),
       r'Power required $=(40)(60)(9.81)(0.25)+1500=%s$ W \quad 1M\\$%s$ W < 8000 W, so it can \quad 1A' % (sf(P40), sf(P40)), '1M+1A')],
    **figs(incline, 5.5, 2.75, ('乘客', 'passenger'), '12 m', '6.0 m', v=r'0.50 m s$^{-1}$', wide=1.8)))
assert P40 < Pmax

# PSQ18 難：空波落斜與上斜
m, sn, v = 1200, 0.040, 15
f = m * g * sn
Pup = 2 * f * v
Plev = f * v
Q.append(sq(3,
    r'一輛質量 1200 kg 的汽車關掉引擎後，沿一條斜路以 15 m s$^{-1}$ 的恆速率向下滑行。汽車沿斜路每行駛 100 m 便下降 4.0 m（如圖，不按比例）。假設在以下各情況中，汽車所受的阻力都相同。',
    r'With its engine switched off, a car of mass 1200 kg rolls down a slope at a constant speed of 15 m s$^{-1}$. The car descends 4.0 m for every 100 m it travels along the slope (see the figure, not to scale). Assume that the resistive force on the car is the same in all the situations below.',
    [P(2, 2, r'求汽車所受的阻力。解釋你的答案。', r'Find the resistive force on the car. Explain your answer.',
       r'汽車勻速，合力為零，阻力 = 重量沿斜面的分量 \quad 1\\$f=(1200)(9.81)(0.040)=%s$ N \quad 1A' % sf(f),
       r'The car moves uniformly, so the net force is zero and resistance = component of weight along the slope \quad 1\\$f=(1200)(9.81)(0.040)=%s$ N \quad 1A' % sf(f), '1+1A'),
     P(2, 2, r'汽車以 15 m s$^{-1}$ 的恆速率沿同一斜路向上行駛。求引擎所需的輸出功率。', r'The car is driven up the same slope at a constant speed of 15 m s$^{-1}$. Find the output power required from the engine.',
       r'驅動力 = 阻力 + 重量分量 $=2\times%s$ N \quad 1M\\$P=(%s)(15)=%s$ W（%s kW） \quad 1A' % (sf(f, 4), sf(2 * f, 4), sf(Pup), sf(Pup / 1e3)),
       r'Driving force = resistance + weight component $=2\times%s$ N \quad 1M\\$P=(%s)(15)=%s$ W (%s kW) \quad 1A' % (sf(f, 4), sf(2 * f, 4), sf(Pup), sf(Pup / 1e3)), '1M+1A'),
     P(2, 2, r'求汽車以相同速率在水平路面上行駛時引擎所需的輸出功率，並指出它與 (b) 的答案的關係。', r'Find the output power required when the car travels at the same speed on a level road, and state how it is related to the answer in (b).',
       r'$P=fv=(%s)(15)=%s$ W \quad 1A\\是上斜時的一半，因上斜時驅動力需同時克服阻力及大小相同的重量分量 \quad 1' % (sf(f, 4), sf(Plev)),
       r'$P=fv=(%s)(15)=%s$ W \quad 1A\\It is half of that up the slope, because uphill the driving force must overcome both the resistance and a weight component of the same size \quad 1' % (sf(f, 4), sf(Plev)), '1A+1')],
    **figs(incline, 6.0, 1.3, ('汽車', 'car'), '100 m', '4.0 m', v=r'15 m s$^{-1}$')))

# PSQ19 難：先恆力後恆功率
m, F, f, Pm = 1000, 4000, 2000, 60e3
a = (F - f) / m
v1 = Pm / F
t1 = v1 / a
vmax = Pm / f
Q.append(sq(3,
    r'一輛質量 1000 kg 的汽車在水平路面上由靜止開始，以 4000 N 的恆定驅動力加速，直至引擎達到最大輸出功率 60 kW；之後引擎保持以 60 kW 工作。假設阻力恆為 2000 N。',
    r'A car of mass 1000 kg starts from rest on a level road and accelerates with a constant driving force of 4000 N until the engine reaches its maximum output power of 60 kW. After that the engine keeps working at 60 kW. Assume that the resistive force is always 2000 N.',
    [P(1, 1, r'求汽車起初的加速度。', r'Find the initial acceleration of the car.',
       r'$a=\dfrac{4000-2000}{1000}=2.0$ m s$^{-2}$ \quad 1A', r'$a=\dfrac{4000-2000}{1000}=2.0$ m s$^{-2}$ \quad 1A', '1A'),
     P(2, 2, r'求引擎剛達到最大輸出功率時汽車的速率，以及所需的時間。', r'Find the speed of the car when the engine just reaches its maximum output power, and the time taken.',
       r'$v=\dfrac{P}{F}=\dfrac{60\times10^{3}}{4000}=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{%s}{2.0}=%s$ s \quad 1A' % (sf(v1, 2), sf(v1, 2), sf(t1, 2)),
       r'$v=\dfrac{P}{F}=\dfrac{60\times10^{3}}{4000}=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{%s}{2.0}=%s$ s \quad 1A' % (sf(v1, 2), sf(v1, 2), sf(t1, 2)), '1A+1A'),
     P(3, 4, r'求汽車的最高速率，並描述汽車達到最大輸出功率後至達到最高速率期間的運動。', r'Find the maximum speed of the car, and describe the motion of the car from the moment the engine reaches its maximum output power until the car reaches its maximum speed.',
       r'最高速率時驅動力 = 阻力：$v_\text{max}=\dfrac{60\times10^{3}}{2000}=%s$ m s$^{-1}$ \quad 1M+1A\\功率不變，$F=\dfrac{P}{v}$ 隨速率增加而減小，所以汽車的加速度逐漸減小（速率仍增加），直至加速度為零 \quad 1' % sf(vmax, 2),
       r'At maximum speed, driving force = resistance: $v_\text{max}=\dfrac{60\times10^{3}}{2000}=%s$ m s$^{-1}$ \quad 1M+1A\\With constant power, $F=\dfrac{P}{v}$ decreases as the speed increases, so the acceleration decreases gradually (the speed still increases) until it becomes zero \quad 1' % sf(vmax, 2), '1M+1A+1')]))
assert v1 == 15 and vmax == 30

# PSQ20 難：E–t 圖兩段
Wt = 5000
P1s, P2s = 60e3 / 15, 50e3 / 25
v1s, v2s = P1s / Wt, P2s / Wt
H = 110e3 / Wt
Q.append(sq(3,
    r'一部吊機把一件重 5000 N 的貨物垂直吊起。下圖顯示吊機對貨物作的功 $E$ 隨時間 $t$ 的變化。在每段時間內貨物都以恆速率上升（速率改變所需的時間可略去不計），空氣阻力可略去不計。',
    r'A crane lifts a load of weight 5000 N vertically. The graph shows how the work $E$ done by the crane on the load varies with time $t$. In each time interval the load rises at a constant speed (the time needed to change speed is negligible), and air resistance is negligible.',
    [P(2, 2, r'分別求吊機在 $t=0$ 至 15 s 及 $t=15$ s 至 40 s 期間的輸出功率。', r'Find the output power of the crane from $t=0$ to 15 s and from $t=15$ s to 40 s.',
       r'功率 = 斜率：$P_1=\dfrac{60\times10^{3}}{15}=4000$ W \quad 1A\\$P_2=\dfrac{(110-60)\times10^{3}}{25}=2000$ W \quad 1A',
       r'Power = slope: $P_1=\dfrac{60\times10^{3}}{15}=4000$ W \quad 1A\\$P_2=\dfrac{(110-60)\times10^{3}}{25}=2000$ W \quad 1A', '1A+1A'),
     P(2, 2, r'求貨物在這兩段時間的上升速率。', r'Find the speed of the load in each of the two time intervals.',
       r'$v=\dfrac{P}{F}$，勻速時 $F=5000$ N \quad 1M\\$v_1=%s$ m s$^{-1}$，$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1s, 2), sf(v2s, 2)),
       r'$v=\dfrac{P}{F}$, with $F=5000$ N at constant speed \quad 1M\\$v_1=%s$ m s$^{-1}$, $v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1s, 2), sf(v2s, 2)), '1M+1A'),
     P(2, 2, r'求貨物在這 40 s 內上升的總高度。', r'Find the total height risen by the load in these 40 s.',
       r'$h=\dfrac{E}{mg}=\dfrac{110\times10^{3}}{5000}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 2),
       r'$h=\dfrac{E}{mg}=\dfrac{110\times10^{3}}{5000}$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 2), '1M+1A')],
    fig=graph('zh', 8, 6, 5, 20, [(0, 0), (15, 60), (40, 110)], r'$t$ / s', r'$E$ / kJ')))
assert abs(H - (v1s * 15 + v2s * 25)) < 1e-9

# =====================================================================
# 功率 S（13 題：易 4、中 6、難 3）
# =====================================================================
T = 'power'

m, h, tt = 12, 1.5, 2.0
Pw = m * g * h / tt
Q.append(s(1, 2, 3,
    r'一名學生在 2.0 s 內把一個質量 12 kg 的箱子由地面勻速舉到 1.5 m 高的架上。求她作功的平均功率。',
    r'A student lifts a box of mass 12 kg uniformly from the floor onto a shelf 1.5 m high in 2.0 s. Find her average power in doing work.',
    r'$P=\dfrac{mgh}{t}=\dfrac{(12)(9.81)(1.5)}{2.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw),
    r'$P=\dfrac{mgh}{t}=\dfrac{(12)(9.81)(1.5)}{2.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw)))

Q.append(s(1, 2, 3,
    r'一名園丁以 120 N 的水平力推動剪草機，使它沿水平草地以 1.2 m s$^{-1}$ 的恆速率前進。求園丁推剪草機的功率。',
    r'A gardener pushes a lawn mower with a horizontal force of 120 N so that it moves along level grass at a constant speed of 1.2 m s$^{-1}$. Find the power at which the gardener pushes the mower.',
    r'$P=Fv=(120)(1.2)$ \quad 1M\\$=144$ W \quad 1A',
    r'$P=Fv=(120)(1.2)$ \quad 1M\\$=144$ W \quad 1A'))

Q.append(s(1, 2, 3,
    r'一部輸出功率為 750 W 的電動機運作了 3.0 分鐘。求電動機在這段時間內輸出的能量。',
    r'A motor of output power 750 W works for 3.0 minutes. Find the energy given out by the motor during this time.',
    r'$E=Pt=(750)(3.0\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(750 * 180),
    r'$E=Pt=(750)(3.0\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(750 * 180)))

Q.append(s(1, 2, 3,
    r'一輛貨車在水平公路上以 25 m s$^{-1}$ 的恆速率行駛，引擎的輸出功率為 150 kW。求貨車所受的總阻力。',
    r'A truck travels at a constant speed of 25 m s$^{-1}$ on a level highway. The output power of its engine is 150 kW. Find the total resistive force on the truck.',
    r'勻速時驅動力 = 阻力，$f=\dfrac{P}{v}=\dfrac{150\times10^{3}}{25}$ \quad 1M\\$=6000$ N \quad 1A',
    r'At constant speed, driving force = resistance, $f=\dfrac{P}{v}=\dfrac{150\times10^{3}}{25}$ \quad 1M\\$=6000$ N \quad 1A'))

# 中
m, k, f, Pw = 75, 20, 20, 300
comp = m * g / k
vm = Pw / (comp + f)
Q.append(s(2, 3, 4,
    r'一名單車手（連單車）的總質量為 75 kg，可持續的最大輸出功率為 300 W。他駛上一條斜路，斜路沿路面每 20 m 上升 1 m，單車所受的阻力為 20 N。求他在斜路上可保持的最高恆速率。',
    r'A cyclist (with the bicycle) has a total mass of 75 kg and can sustain a maximum output power of 300 W. He rides up a slope which rises 1 m for every 20 m along the road. The resistive force on the bicycle is 20 N. Find the maximum constant speed he can keep on the slope.',
    r'所需的力 $=\dfrac{(75)(9.81)}{20}+20=%s$ N \quad 1M\\$v=\dfrac{P}{F}=\dfrac{300}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(comp + f, 4), sf(comp + f, 4), sf(vm)),
    r'Force needed $=\dfrac{(75)(9.81)}{20}+20=%s$ N \quad 1M\\$v=\dfrac{P}{F}=\dfrac{300}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(comp + f, 4), sf(comp + f, 4), sf(vm))))

m, h, tt = 1500, 120, 48
v = h / tt
Pw = m * g * v
Q.append(s(2, 3, 4,
    r'一部高速升降機（連乘客）的總質量為 1500 kg，在 48 s 內以恆速率上升 120 m。不計摩擦，求電動機的輸出功率。',
    r'A high-speed lift (with passengers) of total mass 1500 kg rises 120 m at a constant speed in 48 s. Neglecting friction, find the output power of the motor.',
    r'$v=\dfrac{120}{48}=2.5$ m s$^{-1}$ \quad 1A\\$P=mgv=(1500)(9.81)(2.5)$ \quad 1M\\$=%s$ W（%s kW） \quad 1A' % (sci(Pw), sf(Pw / 1e3)),
    r'$v=\dfrac{120}{48}=2.5$ m s$^{-1}$ \quad 1A\\$P=mgv=(1500)(9.81)(2.5)$ \quad 1M\\$=%s$ W (%s kW) \quad 1A' % (sci(Pw), sf(Pw / 1e3))))

m, v, tt = 70, 9.0, 3.0
KE = 0.5 * m * v ** 2
Q.append(s(2, 2, 3,
    r'一名質量 70 kg 的短跑運動員在起跑後首 3.0 s 內由靜止加速至 9.0 m s$^{-1}$。不計阻力，求他在這 3.0 s 內的平均輸出功率。',
    r'A sprinter of mass 70 kg accelerates from rest to 9.0 m s$^{-1}$ in the first 3.0 s of a race. Neglecting resistance, find his average output power in these 3.0 s.',
    r'$\Delta KE=\frac{1}{2}(70)(9.0)^{2}=%s$ J \quad 1M\\$P=\dfrac{%s}{3.0}=%s$ W \quad 1A' % (sf(KE), sf(KE), sf(KE / tt)),
    r'$\Delta KE=\frac{1}{2}(70)(9.0)^{2}=%s$ J \quad 1M\\$P=\dfrac{%s}{3.0}=%s$ W \quad 1A' % (sf(KE), sf(KE), sf(KE / tt))))

m, v = 80, 5.5
Pw = m * g * v
Q.append(s(2, 2, 3,
    r'一名跳傘人員（連降落傘）的總質量為 80 kg，打開降落傘後以 5.5 m s$^{-1}$ 的恆速率垂直下降。求他克服空氣阻力作功的功率。',
    r'A parachutist (with the parachute) of total mass 80 kg descends vertically at a constant speed of 5.5 m s$^{-1}$ after the parachute opens. Find the rate at which work is done against air resistance.',
    r'勻速下降，空氣阻力 = 重量 $=(80)(9.81)$ N \quad 1M\\$P=Fv=(80)(9.81)(5.5)=%s$ W \quad 1A' % sci(Pw),
    r'Descending uniformly, air resistance = weight $=(80)(9.81)$ N \quad 1M\\$P=Fv=(80)(9.81)(5.5)=%s$ W \quad 1A' % sci(Pw)))

m, v, a = 65, 2.5, 15
Pw = m * g * sind(a) * v
Q.append(s(2, 2, 3,
    r'滑雪場的拖索把一名質量 65 kg 的滑雪人士沿一條與水平成 $15^\circ$ 的雪坡，以 2.5 m s$^{-1}$ 的恆速率拖上山。拖索與雪坡平行，摩擦可略去不計。求拖索對滑雪人士作功的功率。',
    r'A ski tow pulls a skier of mass 65 kg up a snow slope inclined at $15^\circ$ to the horizontal at a constant speed of 2.5 m s$^{-1}$. The tow rope is parallel to the slope and friction is negligible. Find the power at which the tow does work on the skier.',
    r'拉力 $=mg\sin15^\circ=(65)(9.81)\sin15^\circ=%s$ N \quad 1M\\$P=Fv=%s$ W \quad 1A' % (sf(m * g * sind(a)), sf(Pw)),
    r'Pull $=mg\sin15^\circ=(65)(9.81)\sin15^\circ=%s$ N \quad 1M\\$P=Fv=%s$ W \quad 1A' % (sf(m * g * sind(a)), sf(Pw))))

Tn, a, v = 800, 20, 1.2
Pw = Tn * cosd(a) * v
Q.append(s(2, 2, 3,
    r'一匹馬在河岸上用一條繩拉動一艘駁船，繩與駁船的運動方向成 $20^\circ$，張力為 800 N。駁船以 1.2 m s$^{-1}$ 的恆速率沿河前進。求繩的拉力對駁船作功的功率。',
    r'A horse on a river bank pulls a barge with a rope at $20^\circ$ to the direction of motion of the barge. The tension in the rope is 800 N. The barge moves along the river at a constant speed of 1.2 m s$^{-1}$. Find the power at which the pull of the rope does work on the barge.',
    r'$P=Fv\cos\theta=(800)(1.2)\cos20^\circ$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw),
    r'$P=Fv\cos\theta=(800)(1.2)\cos20^\circ$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw)))

# 難
k = 800 / 20
Pm = 50e3
vm = math.sqrt(Pm / k)
Q.append(s(3, 3, 4,
    r'一輛汽車所受的阻力與其速率成正比。汽車以 20 m s$^{-1}$ 行駛時所受的阻力為 800 N。若引擎的最大輸出功率為 50 kW，求汽車在水平路面上的最高速率。',
    r'The resistive force on a car is directly proportional to its speed. When the car travels at 20 m s$^{-1}$, the resistive force is 800 N. If the maximum output power of the engine is 50 kW, find the maximum speed of the car on a level road.',
    r'$f=kv$，$k=\dfrac{800}{20}=40$ N s m$^{-1}$ \quad 1M\\最高速率時 $P=fv=kv^{2}$：$50\times10^{3}=40v^{2}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vm),
    r'$f=kv$, $k=\dfrac{800}{20}=40$ N s m$^{-1}$ \quad 1M\\At maximum speed $P=fv=kv^{2}$: $50\times10^{3}=40v^{2}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vm)))

m, v, Pw, f = 1100, 18, 36e3, 900
F = Pw / v
a = (F - f) / m
Q.append(s(3, 3, 4,
    r'一輛質量 1100 kg 的汽車在水平路面上行駛。在某一刻，汽車的速率為 18 m s$^{-1}$，引擎的輸出功率為 36 kW，所受的阻力為 900 N。求這一刻汽車的加速度。',
    r'A car of mass 1100 kg travels on a level road. At a certain instant, its speed is 18 m s$^{-1}$, the output power of the engine is 36 kW and the resistive force on it is 900 N. Find the acceleration of the car at this instant.',
    r'$F=\dfrac{P}{v}=\dfrac{36\times10^{3}}{18}=2000$ N \quad 1M\\$a=\dfrac{2000-900}{1100}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a, 2),
    r'$F=\dfrac{P}{v}=\dfrac{36\times10^{3}}{18}=2000$ N \quad 1M\\$a=\dfrac{2000-900}{1100}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a, 2)))
assert abs(a - 1.0) < 1e-12

Pw, m, a, f = 600, 50, 30, 80
F = m * g * sind(a) + f
vm = Pw / F
Q.append(s(3, 3, 4,
    r'一部輸出功率為 600 W 的絞車用一條與斜面平行的繩，把一個質量 50 kg 的箱子沿一個與水平成 $30^\circ$ 的斜面勻速拉上。箱子所受的摩擦力為 80 N。求箱子上升的速率。',
    r'A winch of output power 600 W pulls a box of mass 50 kg uniformly up a slope inclined at $30^\circ$ to the horizontal, using a rope parallel to the slope. The frictional force on the box is 80 N. Find the speed of the box.',
    r'拉力 $=mg\sin30^\circ+f=(50)(9.81)(0.5)+80=%s$ N \quad 1M\\$v=\dfrac{P}{F}=\dfrac{600}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(F, 4), sf(F, 4), sf(vm)),
    r'Pull $=mg\sin30^\circ+f=(50)(9.81)(0.5)+80=%s$ N \quad 1M\\$v=\dfrac{P}{F}=\dfrac{600}{%s}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(F, 4), sf(F, 4), sf(vm))))

# =====================================================================
# 效率 MC（17 題：易 5、中 9、難 3）
# =====================================================================
T = 'eff'


def pc(x, n=3):
    return sf(x * 100, n) + '%'


# EE1 易：定義
Q.append(mc(1,
    r'下列哪一項是機器效率的正確表達式？',
    r'Which of the following is the correct expression for the efficiency of a machine?',
    (r'$\dfrac{\text{有用輸出能量}}{\text{總輸入能量}}\times100\%$', r'$\dfrac{\text{useful energy output}}{\text{total energy input}}\times100\%$'),
    [(r'$\dfrac{\text{總輸入能量}}{\text{有用輸出能量}}\times100\%$', r'$\dfrac{\text{total energy input}}{\text{useful energy output}}\times100\%$'),
     (r'$\dfrac{\text{有用輸出能量}}{\text{浪費的能量}}\times100\%$', r'$\dfrac{\text{useful energy output}}{\text{energy wasted}}\times100\%$'),
     (r'$\dfrac{\text{浪費的能量}}{\text{總輸入能量}}\times100\%$', r'$\dfrac{\text{energy wasted}}{\text{total energy input}}\times100\%$')], 'B',
    r'效率是有用輸出能量佔總輸入能量的百分比。A 倒轉了，數值會大於 100%，而效率不可能超過 100%；C 分母應是總輸入能量；D 是浪費能量的百分比。',
    r'Efficiency is the useful energy output as a percentage of the total energy input. A is inverted and would exceed 100%, which is impossible for efficiency; C has the wrong denominator; D is the percentage of energy wasted.'))

# EE2 易：能量流程圖
Q.append(mc(1,
    r'下圖是一部電動玩具車的能量流程圖。玩具車的效率是多少？',
    r'The figure shows the energy flow diagram of an electric toy car. What is the efficiency of the toy car?',
    '25%', ['33%', '75%', '400%'], 'C',
    r'效率 $=\dfrac{200}{800}\times100\%=25\%$。A：誤以有用能量除以浪費的能量（$200\div600$）；B：浪費能量的百分比；D：倒轉了（效率不可能超過 100%）。',
    r'Efficiency $=\dfrac{200}{800}\times100\%=25\%$. A: useful energy divided by wasted energy ($200\div600$); B: percentage of energy wasted; D: inverted (efficiency cannot exceed 100%).',
    **figs(flow, ('輸入電能\\\\800 J', 'electrical energy\\\\input 800 J'), [('動能\\\\200 J', 'kinetic energy\\\\200 J'), ('熱\\\\520 J', 'heat\\\\520 J'), ('聲音\\\\80 J', 'sound\\\\80 J')], ('玩具車', 'toy car'))))

# EE3 易：電動機吊重物
Ein, m, h = 500, 4.0, 5.0
Eu = m * g * h
Q.append(mc(1,
    r'一部電動機獲供給 500 J 的電能，把一個 4.0 kg 的重物勻速吊高 5.0 m。電動機的效率是多少？',
    r'A motor is supplied with 500 J of electrical energy and raises a 4.0 kg mass uniformly through 5.0 m. What is the efficiency of the motor?',
    pc(Eu / Ein), [pc(m * h / Ein, 2), pc(1 - Eu / Ein), pc(Ein / Eu)], 'D',
    r'有用輸出 $=mgh=(4.0)(9.81)(5.0)=%s$ J，效率 $=\dfrac{%s}{500}\times100\%%=%s$。A：漏了 $g$；B：浪費能量的百分比；C：倒轉了（效率不可能超過 100%%）。' % (sf(Eu, 4), sf(Eu, 4), pc(Eu / Ein)),
    r'Useful output $=mgh=(4.0)(9.81)(5.0)=%s$ J, efficiency $=\dfrac{%s}{500}\times100\%%=%s$. A: $g$ omitted; B: percentage wasted; C: inverted (efficiency cannot exceed 100%%).' % (sf(Eu, 4), sf(Eu, 4), pc(Eu / Ein))))

# EE4 易：判斷題
Q.append(mc(1,
    r'下列哪些有關機器效率的敘述正確？\\(1) 實際機器的效率總是低於 100%。\\(2) 機器浪費了的能量被消滅了。\\(3) 為機器的活動部分加潤滑油可提高其效率。',
    r'Which of the following statements about the efficiency of machines are correct?\\(1) The efficiency of a real machine is always less than 100%.\\(2) The energy wasted by a machine is destroyed.\\(3) Lubricating the moving parts of a machine can increase its efficiency.',
    st('13'), [st('1'), st('3'), st('123')], 'A',
    r'(1) 實際機器總有摩擦等損耗，對。(2) 能量不會被消滅，只是轉為熱、聲音等無用的形式，錯。(3) 潤滑油減少摩擦，轉為熱的能量減少，對。',
    r'(1) Real machines always have losses such as friction: correct. (2) Energy cannot be destroyed; it is converted to useless forms such as heat and sound: wrong. (3) Lubrication reduces friction, so less energy becomes heat: correct.'))

# EE5 易：輸出功率
Q.append(mc(1,
    r'一部電動機的輸入功率為 1200 W，效率為 75%。它的有用輸出功率是多少？',
    r'The input power of a motor is 1200 W and its efficiency is 75%. What is its useful output power?',
    '900 W', ['300 W', '1600 W', '1275 W'], 'B',
    r'有用輸出功率 $=75\%\times1200=900$ W。A：浪費的功率；C：誤以 $1200\div0.75$ 計算；D：誤把 75 加到 1200。',
    r'Useful output power $=75\%\times1200=900$ W. A: the power wasted; C: $1200\div0.75$ used; D: 75 added to 1200.'))

# ---------------- 中 ----------------
# EM1 吊機效率（功率）
Pin, m, v = 3.0e3, 500, 0.40
Pu = m * g * v
Q.append(mc(2,
    r'一部吊機的輸入功率為 3.0 kW，它把 500 kg 的貨物以 0.40 m s$^{-1}$ 的恆速率吊起。吊機的效率是多少？',
    r'The input power of a crane is 3.0 kW. It lifts a 500 kg load at a constant speed of 0.40 m s$^{-1}$. What is the efficiency of the crane?',
    pc(Pu / Pin), [pc(m * v / Pin), pc(Pin / Pu), pc(1 - Pu / Pin)], 'C',
    r'有用輸出功率 $=mgv=(500)(9.81)(0.40)=%s$ W，效率 $=\dfrac{%s}{3000}\times100\%%=%s$。A：漏了 $g$；B：倒轉了（效率不可能超過 100%%）；D：浪費功率的百分比。' % (sf(Pu, 4), sf(Pu, 4), pc(Pu / Pin)),
    r'Useful output power $=mgv=(500)(9.81)(0.40)=%s$ W, efficiency $=\dfrac{%s}{3000}\times100\%%=%s$. A: $g$ omitted; B: inverted (efficiency cannot exceed 100%%); D: percentage wasted.' % (sf(Pu, 4), sf(Pu, 4), pc(Pu / Pin))))

# EM2 滑輪組輸入功
m, h, e = 30, 2.0, 0.60
Eu = m * g * h
Ein = Eu / e
Q.append(mc(2,
    r'一個效率為 60% 的滑輪組把 30 kg 的重物勻速吊高 2.0 m。拉動繩子的人所作的功是多少？',
    r'A pulley system of efficiency 60% raises a 30 kg load uniformly through 2.0 m. How much work is done by the person pulling the rope?',
    sf(Ein) + ' J', [sf(Eu * e) + ' J', sf(Eu) + ' J', sf(Eu + Ein) + ' J'], 'D',
    r'有用輸出 $=mgh=%s$ J，輸入 $=\dfrac{%s}{0.60}=%s$ J。A：誤乘以 0.60；B：當作效率 100%%；C：把有用輸出及輸入相加。' % (sf(Eu, 4), sf(Eu, 4), sf(Ein)),
    r'Useful output $=mgh=%s$ J, input $=\dfrac{%s}{0.60}=%s$ J. A: multiplied by 0.60; B: 100%% efficiency assumed; C: useful output and input added.' % (sf(Eu, 4), sf(Eu, 4), sf(Ein))))

# EM3 電熱器加熱水
Pw, tt, m, c, T1, T2 = 2000, 4.0 * 60, 1.5, 4200, 20, 80
Eu = m * c * (T2 - T1)
Ein = Pw * tt
Q.append(mc(2,
    r'一個功率為 2000 W 的電熱水煲在 4.0 分鐘內把 1.5 kg 的水由 20 °C 加熱至 80 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。電熱水煲的效率是多少？',
    r'An electric kettle of power 2000 W heats 1.5 kg of water from 20 °C to 80 °C in 4.0 minutes. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. What is the efficiency of the kettle?',
    pc(Eu / Ein), [pc(1 - Eu / Ein), pc(m * c * T2 / Ein), pc(Ein / Eu)], 'A',
    r'水吸收的能量 $=mc\Delta T=(1.5)(4200)(60)=%s$ J；供給的能量 $=Pt=(2000)(240)=%s$ J；效率 $=%s$。B：浪費能量的百分比；C：誤用 $\Delta T=80$ °C（效率不可能超過 100%%）；D：倒轉了（同樣超過 100%%，不可能）。' % (sci(Eu), sci(Ein, 2), pc(Eu / Ein)),
    r'Energy absorbed by water $=mc\Delta T=(1.5)(4200)(60)=%s$ J; energy supplied $=Pt=(2000)(240)=%s$ J; efficiency $=%s$. B: percentage wasted; C: $\Delta T=80$ °C wrongly used (efficiency cannot exceed 100%%); D: inverted (also above 100%%, impossible).' % (sci(Eu), sci(Ein, 2), pc(Eu / Ein))))
assert pc(Eu / Ein) == '78.8%'

# EM4 汽車引擎效率
v, f, d, Ef = 20, 600, 1000, 2.4e6
Eu = f * d
Q.append(mc(2,
    r'一輛汽車以 20 m s$^{-1}$ 的恆速率在水平路面上行駛 1.0 km，所受的阻力為 600 N。在這段路程中，燃料放出 $2.4\times10^{6}$ J 的化學能。引擎的效率是多少？',
    r'A car travels 1.0 km on a level road at a constant speed of 20 m s$^{-1}$. The resistive force on it is 600 N. During this journey the fuel releases $2.4\times10^{6}$ J of chemical energy. What is the efficiency of the engine?',
    '25%', ['0.025%', '75%', '0.50%'], 'B',
    r'有用的功 = 克服阻力的功 $=fs=(600)(1000)=6.0\times10^{5}$ J，效率 $=\dfrac{6.0\times10^{5}}{2.4\times10^{6}}\times100\%=25\%$。A：沒有把 km 換成 m；C：浪費能量的百分比；D：誤用 $fv$（功率）代替功。',
    r'Useful work = work against resistance $=fs=(600)(1000)=6.0\times10^{5}$ J, efficiency $=\dfrac{6.0\times10^{5}}{2.4\times10^{6}}\times100\%=25\%$. A: km not converted to m; C: percentage wasted; D: $fv$ (a power) used instead of work.'))
assert Eu / Ef == 0.25 and abs(f * v / Ef - 0.005) < 1e-12

# EM5 水力發電
mr, h, Pout = 2000, 50, 0.75e6
Pin = mr * g * h
Q.append(mc(2,
    r'在一座小型水力發電站，每秒有 2000 kg 的水下降 50 m 推動渦輪機。發電機的輸出功率為 0.75 MW。整個發電過程的效率是多少？',
    r'In a small hydroelectric power station, 2000 kg of water falls through 50 m every second to drive the turbines. The output power of the generator is 0.75 MW. What is the efficiency of the whole process?',
    pc(Pout / Pin), [pc(1 - Pout / Pin), pc(Pin / Pout), pc(Pout / (mr * h), 2)], 'C',
    r'水每秒失去的重力勢能 $=(2000)(9.81)(50)=%s$ W，效率 $=\dfrac{0.75\times10^{6}}{%s}\times100\%%=%s$。A：浪費的百分比；B：倒轉了（效率不可能超過 100%%）；D：漏了 $g$，得出超過 100%% 的不合理答案。' % (sci(Pin), sci(Pin), pc(Pout / Pin)),
    r'Loss of gravitational PE of water per second $=(2000)(9.81)(50)=%s$ W, efficiency $=\dfrac{0.75\times10^{6}}{%s}\times100\%%=%s$. A: percentage wasted; B: inverted (efficiency cannot exceed 100%%); D: $g$ omitted, giving an impossible value above 100%%.' % (sci(Pin), sci(Pin), pc(Pout / Pin))))

# EM6 兩級效率
Q.append(mc(2,
    r'一部效率為 80% 的電動機推動一部效率為 60% 的水泵。整個系統的效率是多少？',
    r'A motor of efficiency 80% drives a water pump of efficiency 60%. What is the efficiency of the whole system?',
    '48%', ['140%', '70%', '20%'], 'D',
    r'總效率 $=0.80\times0.60=0.48=48\%$。A：誤把兩個效率相加（效率不可能超過 100%）；B：誤取平均值；C：誤把兩個效率相減。',
    r'Overall efficiency $=0.80\times0.60=0.48=48\%$. A: efficiencies added (efficiency cannot exceed 100%); B: average taken; C: efficiencies subtracted.'))

# EM7 斜台推箱
m, Ls, h, F = 50, 4.0, 1.0, 180
Eu = m * g * h
Ein = F * Ls
Q.append(mc(2,
    r'一名工人用 180 N 平行於斜台的力，把一個質量 50 kg 的箱子沿一條長 4.0 m、高 1.0 m 的粗糙斜台勻速推上（如圖，不按比例）。這個過程的效率是多少？',
    r'A worker pushes a box of mass 50 kg uniformly up a rough ramp 4.0 m long and 1.0 m high with a force of 180 N parallel to the ramp (see the figure, not to scale). What is the efficiency of this process?',
    pc(Eu / Ein), [pc(Ein / Eu), pc(1 - Eu / Ein), pc(m * h / Ein)], 'A',
    r'有用輸出 $=mgh=(50)(9.81)(1.0)=%s$ J；輸入 $=Fs=(180)(4.0)=720$ J；效率 $=%s$。B：倒轉了（效率不可能超過 100%%）；C：浪費能量的百分比；D：漏了 $g$。' % (sf(Eu, 4), pc(Eu / Ein)),
    r'Useful output $=mgh=(50)(9.81)(1.0)=%s$ J; input $=Fs=(180)(4.0)=720$ J; efficiency $=%s$. B: inverted (efficiency cannot exceed 100%%); C: percentage wasted; D: $g$ omitted.' % (sf(Eu, 4), pc(Eu / Ein)),
    **figs(incline, 5.5, 1.5, ('箱子', 'box'), '4.0 m', '1.0 m', force='180 N')))

# EM8 判斷題 兩盞燈
Q.append(mc(2,
    r'燈 X 的輸入功率為 60 W，每秒發出 3.0 J 的光能；燈 Y 的輸入功率為 8.0 W，每秒也發出 3.0 J 的光能。下列哪些敘述正確？\\(1) 燈 Y 的效率較高。\\(2) 燈 X 每秒浪費 57 J 的能量。\\(3) 兩盞燈每秒發出的光能相同。',
    r'Lamp X has an input power of 60 W and gives out 3.0 J of light energy per second. Lamp Y has an input power of 8.0 W and also gives out 3.0 J of light energy per second. Which of the following statements are correct?\\(1) Lamp Y has a higher efficiency.\\(2) Lamp X wastes 57 J of energy per second.\\(3) The two lamps give out the same light energy per second.',
    st('123'), [st('12'), st('13'), st('1')], 'B',
    r'X 的效率 $=\dfrac{3.0}{60}=5.0\%$，Y 的效率 $=\dfrac{3.0}{8.0}=37.5\%$，(1) 對。X 每秒浪費 $60-3.0=57$ J，(2) 對。(3) 題目已說明，對。',
    r'Efficiency of X $=\dfrac{3.0}{60}=5.0\%$ and of Y $=\dfrac{3.0}{8.0}=37.5\%$, so (1) is correct. X wastes $60-3.0=57$ J per second, so (2) is correct. (3) is given, so it is correct.'))

# EM9 有用輸出–輸入圖
Q.append(mc(2,
    r'下圖顯示一部機器的有用輸出能量 $E_\text{out}$ 與輸入能量 $E_\text{in}$ 的關係。機器的效率是多少？',
    r'The graph shows the relation between the useful energy output $E_\text{out}$ and the energy input $E_\text{in}$ of a machine. What is the efficiency of the machine?',
    '40%', ['60%', '2.5%', '250%'], 'C',
    r'效率 = 斜率 $=\dfrac{200}{500}\times100\%=40\%$。A：浪費能量的百分比；B、D：倒轉了（$500\div200=2.5$）；D 的 250% 超過 100%，效率不可能如此。',
    r'Efficiency = slope $=\dfrac{200}{500}\times100\%=40\%$. A: percentage wasted; B, D: inverted ($500\div200=2.5$); D, at 250%, exceeds 100%, which is impossible for efficiency.',
    fig=graph('zh', 6, 6, 100, 50, [(0, 0), (600, 240)], r'$E_\text{in}$ / J', r'$E_\text{out}$ / J')))

# ---------------- 難 ----------------
# EH1 最大吊重
e, Pin, v = 0.70, 2.0e3, 0.50
mmax = e * Pin / (g * v)
Q.append(mc(3,
    r'一部吊機的輸入功率為 2.0 kW，效率為 70%。它以 0.50 m s$^{-1}$ 的恆速率吊起貨物。它最多能吊起多大質量的貨物？',
    r'A crane has an input power of 2.0 kW and an efficiency of 70%. It lifts loads at a constant speed of 0.50 m s$^{-1}$. What is the maximum mass of load it can lift?',
    sf(mmax) + ' kg', [sf(Pin / (g * v)) + ' kg', sf(e * Pin / v, 2) + ' kg', sf((1 - e) * Pin / (g * v)) + ' kg'], 'D',
    r'有用輸出功率 $=0.70\times2000=1400$ W $=mgv$，$m=\dfrac{1400}{(9.81)(0.50)}=%s$ kg。A：漏了效率；B：漏了 $g$；C：誤用 30%%。' % sf(mmax),
    r'Useful output power $=0.70\times2000=1400$ W $=mgv$, $m=\dfrac{1400}{(9.81)(0.50)}=%s$ kg. A: efficiency ignored; B: $g$ omitted; C: 30%% used instead.' % sf(mmax)))

# EH2 燃料消耗
e, f, d, Epl = 0.30, 720, 100e3, 3.4e7
Eu = f * d
L = Eu / e / Epl
Q.append(mc(3,
    r'一輛汽車以 25 m s$^{-1}$ 的恆速率在水平公路上行駛，所受的阻力為 720 N。引擎的效率為 30%，每升汽油燃燒時放出 $3.4\times10^{7}$ J 的能量。汽車每行駛 100 km 消耗多少升汽油？',
    r'A car travels at a constant speed of 25 m s$^{-1}$ on a level highway. The resistive force on it is 720 N. The efficiency of the engine is 30%, and each litre of petrol releases $3.4\times10^{7}$ J of energy when burnt. How many litres of petrol does the car use for every 100 km travelled?',
    sf(L) + ' L', [sf(Eu / Epl) + ' L', sf(Eu * e / Epl) + ' L', sf(Eu / Epl / e ** 2) + ' L'], 'A',
    r'有用的功 $=fs=(720)(100\times10^{3})=7.2\times10^{7}$ J；所需燃料能量 $=\dfrac{7.2\times10^{7}}{0.30}=2.4\times10^{8}$ J；汽油 $=\dfrac{2.4\times10^{8}}{3.4\times10^{7}}=%s$ L。B：漏了效率；C：誤乘以效率；D：除了兩次效率。速率在此不需要。' % sf(L),
    r'Useful work $=fs=(720)(100\times10^{3})=7.2\times10^{7}$ J; fuel energy needed $=\dfrac{7.2\times10^{7}}{0.30}=2.4\times10^{8}$ J; petrol $=\dfrac{2.4\times10^{8}}{3.4\times10^{7}}=%s$ L. B: efficiency ignored; C: multiplied by the efficiency; D: divided by the efficiency twice. The speed is not needed.' % sf(L)))

# EH3 由總效率求齒輪箱效率
Q.append(mc(3,
    r'一部電動機透過一個齒輪箱吊起貨物。電動機的效率為 80%，整個系統（電動機連齒輪箱）的效率為 72%。齒輪箱的效率是多少？',
    r'A motor lifts loads through a gearbox. The efficiency of the motor is 80% and the efficiency of the whole system (motor with gearbox) is 72%. What is the efficiency of the gearbox?',
    '90%', ['57.6%', '8.0%', '111%'], 'B',
    r'總效率 = 電動機效率 × 齒輪箱效率：$0.72=0.80\times\eta$，$\eta=0.90=90\%$。A：誤把兩個效率相乘；C：誤把兩個效率相減；D：比例倒轉（效率不可能超過 100%）。',
    r'Overall efficiency = motor efficiency × gearbox efficiency: $0.72=0.80\times\eta$, $\eta=0.90=90\%$. A: the two efficiencies multiplied; C: subtracted; D: ratio inverted (efficiency cannot exceed 100%).'))

# =====================================================================
# 效率 SQ（10 題：易 3、中 5、難 2）
# =====================================================================
T = 'eff'

# ESQ1 易：能量流程圖（電動機吊重物）
Ein, Eh, Es = 2400, 600, 120
Eu = Ein - Eh - Es
m = Eu / (g * 3.0)
Q.append(sq(1,
    r'一部電動機把一件貨物勻速吊起。下圖是電動機在這過程中的能量流程圖。',
    r'A motor lifts a load uniformly. The figure shows the energy flow diagram of the motor in this process.',
    [P(1, 1, r'求電動機的有用輸出能量 $E$。', r'Find the useful energy output $E$ of the motor.',
       r'$E=2400-600-120=%s$ J \quad 1A' % sf(Eu), r'$E=2400-600-120=%s$ J \quad 1A' % sf(Eu), '1A'),
     P(2, 2, r'求電動機的效率。', r'Find the efficiency of the motor.',
       r'效率 $=\dfrac{%s}{2400}\times100\%%$ \quad 1M\\$=70\%%$ \quad 1A' % sf(Eu),
       r'Efficiency $=\dfrac{%s}{2400}\times100\%%$ \quad 1M\\$=70\%%$ \quad 1A' % sf(Eu), '1M+1A'),
     P(2, 2, r'貨物被吊高了 3.0 m。求貨物的質量。', r'The load is raised through 3.0 m. Find the mass of the load.',
       r'$mgh=%s$：$m=\dfrac{%s}{(9.81)(3.0)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(Eu), sf(Eu), sf(m)),
       r'$mgh=%s$: $m=\dfrac{%s}{(9.81)(3.0)}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(Eu), sf(Eu), sf(m)), '1M+1A')],
    **figs(flow, ('輸入電能\\\\2400 J', 'electrical energy\\\\input 2400 J'), [('重力勢能\\\\$E$', 'gravitational PE\\\\$E$'), ('熱\\\\600 J', 'heat\\\\600 J'), ('聲音\\\\120 J', 'sound\\\\120 J')], ('電動機', 'motor'))))
assert Eu / Ein == 0.7

# ESQ2 易：斜台實驗
Wt, F, Ls, h = 20, 4.0, 2.0, 0.30
Eu, Ein = Wt * h, F * Ls
Q.append(sq(1,
    r'一名學生用彈簧秤沿一條長 2.0 m、高 0.30 m 的斜台，把一架重 20 N 的小車勻速拉上斜台頂。彈簧秤與斜台平行，讀數為 4.0 N（如圖，不按比例）。',
    r'A student uses a spring balance to pull a trolley of weight 20 N uniformly up a ramp 2.0 m long and 0.30 m high to the top. The spring balance is parallel to the ramp and its reading is 4.0 N (see the figure, not to scale).',
    [P(1, 1, r'求小車增加的重力勢能（有用的功）。', r'Find the gain in gravitational potential energy of the trolley (the useful work).',
       r'$\Delta PE=Wh=(20)(0.30)=6.0$ J \quad 1A', r'$\Delta PE=Wh=(20)(0.30)=6.0$ J \quad 1A', '1A'),
     P(1, 1, r'求拉力所作的功。', r'Find the work done by the pull.',
       r'$W=Fs=(4.0)(2.0)=8.0$ J \quad 1A', r'$W=Fs=(4.0)(2.0)=8.0$ J \quad 1A', '1A'),
     P(2, 2, r'求這個過程的效率。', r'Find the efficiency of this process.',
       r'效率 $=\dfrac{6.0}{8.0}\times100\%$ \quad 1M\\$=75\%$ \quad 1A',
       r'Efficiency $=\dfrac{6.0}{8.0}\times100\%$ \quad 1M\\$=75\%$ \quad 1A', '1M+1A'),
     P(1, 2, r'提出一個可提高這個過程效率的方法。', r'Suggest one way to increase the efficiency of this process.',
       r'為小車的車輪加潤滑油／使斜台表面更光滑，以減少摩擦。 \quad 1',
       r'Lubricate the wheels of the trolley / use a smoother ramp surface to reduce friction. \quad 1', '1')],
    **figs(incline, 5.5, 1.5, ('小車', 'trolley'), '2.0 m', '0.30 m', force='4.0 N')))
assert Eu / Ein == 0.75

# ESQ3 易：浸入式電熱器
Pw, tt, m, c, dT = 1500, 3.0 * 60, 0.80, 4200, 75 - 20
Ein = Pw * tt
Eu = m * c * dT
Q.append(sq(1,
    r'一個功率為 1500 W 的浸入式電熱器放在一個盛有 0.80 kg 水的燒杯中，開動 3.0 分鐘後，水溫由 20 °C 升至 75 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。',
    r'An immersion heater of power 1500 W is placed in a beaker containing 0.80 kg of water. After it has been switched on for 3.0 minutes, the water temperature rises from 20 °C to 75 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$.',
    [P(2, 2, r'求電熱器在這段時間內供給的能量。', r'Find the energy supplied by the heater during this time.',
       r'$E=Pt=(1500)(3.0\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ein, 2),
       r'$E=Pt=(1500)(3.0\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ein, 2), '1M+1A'),
     P(2, 2, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$E=mc\Delta T=(0.80)(4200)(75-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eu, 4),
       r'$E=mc\Delta T=(0.80)(4200)(75-20)$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eu, 4), '1M+1A'),
     P(2, 2, r'求電熱器加熱水的效率。', r'Find the efficiency of the heater in heating the water.',
       r'效率 $=\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Eu, 4), sci(Ein, 2), pc(Eu / Ein)),
       r'Efficiency $=\dfrac{%s}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Eu, 4), sci(Ein, 2), pc(Eu / Ein)), '1M+1A'),
     P(1, 2, r'指出供給的能量中，沒有被水吸收的部分到了哪裏。', r'State where the energy supplied but not absorbed by the water has gone.',
       r'被燒杯吸收／散失到周圍的空氣。 \quad 1', r'It is absorbed by the beaker / lost to the surrounding air. \quad 1', '1')]))

# ---------------- 中 ----------------
# ESQ4 中：吊機效率與負載（表格）
ms_ = [100, 200, 300]
Pins = [1000, 1500, 2000]
v = 0.50
effs = [mm * g * v / pp for mm, pp in zip(ms_, Pins)]
rows = [(('負載質量 / kg', 'Mass of load / kg'), [str(x) for x in ms_]),
        (('輸入功率 / W', 'Input power / W'), [str(x) for x in Pins])]
Q.append(sq(2,
    r'一部小型吊機以 0.50 m s$^{-1}$ 的恆速率吊起不同質量的負載。下表顯示每次吊起時吊機的輸入功率。',
    r'A small crane lifts loads of different masses at a constant speed of 0.50 m s$^{-1}$. The table shows the input power of the crane for each lift.',
    [P(3, 3, r'求吊機在每次吊起時的效率。', r'Find the efficiency of the crane in each lift.',
       r'效率 $=\dfrac{mgv}{P_\text{輸入}}\times100\%%$ \quad 1M\\100 kg：%s；200 kg：%s \quad 1A\\300 kg：%s \quad 1A' % tuple(pc(x) for x in effs),
       r'Efficiency $=\dfrac{mgv}{P_\text{in}}\times100\%%$ \quad 1M\\100 kg: %s; 200 kg: %s \quad 1A\\300 kg: %s \quad 1A' % tuple(pc(x) for x in effs), '1M+1A+1A'),
     P(2, 3, r'描述吊機效率隨負載的變化，並提出一個解釋。', r'Describe how the efficiency of the crane varies with the load, and suggest an explanation.',
       r'負載愈大，效率愈高 \quad 1\\每次輸入功率中有一部分（約 %s W）用於克服吊機本身的摩擦等損耗，這部分大致不變；負載愈大，有用輸出佔總輸入的比例便愈大 \quad 1' % sf(1000 - 100 * g * v, 3),
       r'The greater the load, the higher the efficiency \quad 1\\Part of the input power (about %s W) is used against friction and other losses in the crane, and this part is roughly constant; with a larger load, the useful output is a larger fraction of the total input \quad 1' % sf(1000 - 100 * g * v, 3), '1+1')],
    **figs(table, rows, cw=1.4, hw=3.4)))

# ESQ5 中：小型水壩發電
Vr, rho, h, e = 1.2, 1000, 30, 0.85
mr = Vr * rho
Pin = mr * g * h
Pout = e * Pin
nh = Pout / 2000
Q.append(sq(2,
    r'在一座小型水力發電站，每秒有 1.2 m$^{3}$ 的水由水壩下降 30 m 推動渦輪機。1 m$^{3}$ 水的質量為 1000 kg。整個發電系統的效率為 85%。',
    r'In a small hydroelectric power station, 1.2 m$^{3}$ of water falls 30 m from a dam every second to drive the turbines. The mass of 1 m$^{3}$ of water is 1000 kg. The efficiency of the whole generating system is 85%.',
    [P(1, 1, r'求每秒流過渦輪機的水的質量。', r'Find the mass of water passing through the turbines per second.',
       r'$m=1.2\times1000=1200$ kg \quad 1A', r'$m=1.2\times1000=1200$ kg \quad 1A', '1A'),
     P(2, 2, r'求水每秒失去的重力勢能。', r'Find the loss of gravitational potential energy of the water per second.',
       r'$\Delta PE=(1200)(9.81)(30)$ \quad 1M\\$=%s$ J（即 $%s$ W） \quad 1A' % (sci(Pin), sci(Pin)),
       r'$\Delta PE=(1200)(9.81)(30)$ \quad 1M\\$=%s$ J (i.e. $%s$ W) \quad 1A' % (sci(Pin), sci(Pin)), '1M+1A'),
     P(2, 2, r'求發電站的輸出功率。', r'Find the output power of the power station.',
       r'$P=0.85\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Pin), sci(Pout)),
       r'$P=0.85\times%s$ \quad 1M\\$=%s$ W \quad 1A' % (sci(Pin), sci(Pout)), '1M+1A'),
     P(1, 1, r'若每個家庭平均使用 2.0 kW 的功率，估算發電站可同時供應多少個家庭。', r'If each household uses an average power of 2.0 kW, estimate how many households the power station can supply at the same time.',
       r'$\dfrac{%s}{2000}\approx%d$ 個家庭 \quad 1A' % (sci(Pout), int(nh)),
       r'$\dfrac{%s}{2000}\approx%d$ households \quad 1A' % (sci(Pout), int(nh)), '1A')]))
assert int(nh) == 150

# ESQ6 中：滑輪組
F, dr, m, h = 250, 4.0, 80, 1.0
Eu = m * g * h
Ein = F * dr
Q.append(sq(2,
    r'一名工人用一個滑輪組吊起一件質量 80 kg 的貨物。他以 250 N 的力把繩向下拉 4.0 m，貨物便勻速上升 1.0 m。',
    r'A worker uses a pulley system to lift a load of mass 80 kg. He pulls the rope down through 4.0 m with a force of 250 N, and the load rises uniformly through 1.0 m.',
    [P(2, 2, r'求滑輪組對貨物所作的有用功。', r'Find the useful work done on the load by the pulley system.',
       r'$W=mgh=(80)(9.81)(1.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Eu),
       r'$W=mgh=(80)(9.81)(1.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Eu), '1M+1A'),
     P(1, 1, r'求工人所作的功。', r'Find the work done by the worker.',
       r'$W=Fs=(250)(4.0)=1000$ J \quad 1A', r'$W=Fs=(250)(4.0)=1000$ J \quad 1A', '1A'),
     P(1, 1, r'求滑輪組的效率。', r'Find the efficiency of the pulley system.',
       r'效率 $=\dfrac{%s}{1000}\times100\%%=%s$ \quad 1A' % (sf(Eu, 4), pc(Eu / Ein)),
       r'Efficiency $=\dfrac{%s}{1000}\times100\%%=%s$ \quad 1A' % (sf(Eu, 4), pc(Eu / Ein)), '1A'),
     P(2, 2, r'提出兩個原因，解釋為何滑輪組的效率低於 100%。', r'Suggest two reasons why the efficiency of the pulley system is less than 100%.',
       r'滑輪與軸之間有摩擦 \quad 1\\工人也要把下方的滑輪（及繩）一起吊起 \quad 1',
       r'There is friction between the pulleys and their axles \quad 1\\The worker also has to lift the lower pulley block (and the rope) \quad 1', '1+1')]))

# ESQ7 中：汽車引擎效率及燃料
v, f, Pf = 30, 750, 90e3
Pu = f * v
e = Pu / Pf
Ekm = Pf * (1000 / v)
Q.append(sq(2,
    r'一輛汽車在水平公路上以 30 m s$^{-1}$ 的恆速率行駛，所受的總阻力為 750 N。燃料在引擎內燃燒，每秒放出 90 kJ 的化學能。',
    r'A car travels at a constant speed of 30 m s$^{-1}$ on a level highway. The total resistive force on it is 750 N. Fuel burns in the engine and releases 90 kJ of chemical energy every second.',
    [P(2, 2, r'求引擎的有用輸出功率。', r'Find the useful output power of the engine.',
       r'$P=Fv=(750)(30)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pu),
       r'$P=Fv=(750)(30)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pu), '1M+1A'),
     P(1, 1, r'求引擎的效率。', r'Find the efficiency of the engine.',
       r'效率 $=\dfrac{22.5}{90}\times100\%%=%s$ \quad 1A' % pc(e, 2), r'Efficiency $=\dfrac{22.5}{90}\times100\%%=%s$ \quad 1A' % pc(e, 2), '1A'),
     P(2, 2, r'求汽車每行駛 1.0 km 燃料所放出的化學能。', r'Find the chemical energy released by the fuel for every 1.0 km travelled.',
       r'所需時間 $=\dfrac{1000}{30}=%s$ s \quad 1M\\$E=(90\times10^{3})(%s)=%s$ J \quad 1A' % (sf(1000 / v), sf(1000 / v), sci(Ekm, 2)),
       r'Time taken $=\dfrac{1000}{30}=%s$ s \quad 1M\\$E=(90\times10^{3})(%s)=%s$ J \quad 1A' % (sf(1000 / v), sf(1000 / v), sci(Ekm, 2)), '1M+1A'),
     P(1, 2, r'引擎浪費的能量主要轉為甚麼形式？', r'Into what form is the energy wasted by the engine mainly converted?',
       r'熱（內能），例如引擎變熱及廢氣帶走的熱。 \quad 1', r'Heat (internal energy), e.g. the engine gets hot and heat is carried away by the exhaust gases. \quad 1', '1')]))
assert e == 0.25

# ESQ8 中：過山車鏈條提升
m, h, tt, Pin, hd = 4000, 40, 50, 50e3, 38
dPE = m * g * h
Pu = dPE / tt
vb = math.sqrt(2 * g * hd)
Q.append(sq(2,
    r'過山車的鏈條提升系統在 50 s 內把一列質量 4000 kg 的列車由地面勻速拉到 40 m 高的頂點。提升系統電動機的輸入功率為 50 kW。',
    r'The chain-lift system of a roller coaster pulls a train of mass 4000 kg uniformly from ground level to the top, 40 m high, in 50 s. The input power of the motor of the lift system is 50 kW.',
    [P(2, 2, r'求列車增加的重力勢能。', r'Find the gain in gravitational potential energy of the train.',
       r'$\Delta PE=(4000)(9.81)(40)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE),
       r'$\Delta PE=(4000)(9.81)(40)$ \quad 1M\\$=%s$ J \quad 1A' % sci(dPE), '1M+1A'),
     P(1, 1, r'求提升系統的有用輸出功率。', r'Find the useful output power of the lift system.',
       r'$P=\dfrac{%s}{50}=%s$ W \quad 1A' % (sci(dPE), sci(Pu)), r'$P=\dfrac{%s}{50}=%s$ W \quad 1A' % (sci(dPE), sci(Pu)), '1A'),
     P(2, 2, r'求提升系統的效率。', r'Find the efficiency of the lift system.',
       r'效率 $=\dfrac{%s}{50\times10^{3}}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Pu), pc(Pu / Pin)),
       r'Efficiency $=\dfrac{%s}{50\times10^{3}}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Pu), pc(Pu / Pin)), '1M+1A'),
     P(2, 2, r'列車在頂點的速率可視為零。列車隨即沿路軌下降 38 m。不計摩擦，求列車在該處的速率。', r'The speed of the train at the top can be taken as zero. The train then descends 38 m along the track. Neglecting friction, find its speed there.',
       r'$\frac{1}{2}mv^{2}=mgh$：$v=\sqrt{2(9.81)(38)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vb),
       r'$\frac{1}{2}mv^{2}=mgh$: $v=\sqrt{2(9.81)(38)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vb), '1M+1A')]))

# ---------------- 難 ----------------
# ESQ9 難：水泵注滿水缸
e, Pin, Vt, h = 0.65, 1.5e3, 2.0, 18
mw = Vt * 1000
dPE = mw * g * h
Ein = dPE / e
tt = Ein / Pin
t2 = dPE / (0.80 * Pin)
Q.append(sq(3,
    r'一部效率為 65% 的水泵把水由地面抽到天台上一個容量為 2.0 m$^{3}$ 的空水缸，水缸比地面高 18 m。水泵的輸入功率為 1.5 kW。1 m$^{3}$ 水的質量為 1000 kg，水離開水管時的動能可略去不計。',
    r'A water pump of efficiency 65% pumps water from ground level into an empty tank of capacity 2.0 m$^{3}$ on a rooftop 18 m above the ground. The input power of the pump is 1.5 kW. The mass of 1 m$^{3}$ of water is 1000 kg, and the kinetic energy of the water leaving the pipe is negligible.',
    [P(2, 2, r'求注滿水缸時水增加的重力勢能。', r'Find the gain in gravitational potential energy of the water when the tank is filled.',
       r'$m=2.0\times1000=2000$ kg \quad 1M\\$\Delta PE=(2000)(9.81)(18)=%s$ J \quad 1A' % sci(dPE),
       r'$m=2.0\times1000=2000$ kg \quad 1M\\$\Delta PE=(2000)(9.81)(18)=%s$ J \quad 1A' % sci(dPE), '1M+1A'),
     P(2, 2, r'求水泵所需的輸入能量。', r'Find the energy input required by the pump.',
       r'$E_\text{輸入}=\dfrac{%s}{0.65}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(dPE), sci(Ein)),
       r'$E_\text{in}=\dfrac{%s}{0.65}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(dPE), sci(Ein)), '1M+1A'),
     P(2, 2, r'求注滿水缸所需的時間。', r'Find the time needed to fill the tank.',
       r'$t=\dfrac{%s}{1500}$ \quad 1M\\$=%s$ s（約 %s 分鐘） \quad 1A' % (sci(Ein), sf(tt), sf(tt / 60)),
       r'$t=\dfrac{%s}{1500}$ \quad 1M\\$=%s$ s (about %s minutes) \quad 1A' % (sci(Ein), sf(tt), sf(tt / 60)), '1M+1A'),
     P(2, 2, r'若改用一部輸入功率相同、效率為 80% 的水泵，注滿水缸所需的時間縮短了多少？', r'If a pump of the same input power but an efficiency of 80% is used instead, by how much is the time to fill the tank reduced?',
       r'$t^\prime=\dfrac{%s}{0.80\times1500}=%s$ s \quad 1M\\縮短了 $%s-%s=%s$ s（接受 67 s 至 68 s；未經捨入相減得 %s s） \quad 1A' % (sci(dPE), sf(t2), sf(tt), sf(t2), sf(float(sf(tt)) - float(sf(t2)), 2), sf(tt - t2)),
       r'$t^\prime=\dfrac{%s}{0.80\times1500}=%s$ s \quad 1M\\Reduced by $%s-%s=%s$ s (accept 67 s to 68 s; subtracting unrounded values gives %s s) \quad 1A' % (sci(dPE), sf(t2), sf(tt), sf(t2), sf(float(sf(tt)) - float(sf(t2)), 2), sf(tt - t2)), '1M+1A')]))

# ESQ10 難：電動機實驗 h–t 圖
m, Ej = 0.20, 3.6
vs_ = (0.90 - 0.10) / (2.5 - 0.5)
Pu = m * g * vs_
Eu = m * g * 0.80
e = Eu / Ej


def _curve(sx, sy):
    pts = ['(%.3f,%.3f)' % (t * sx, 0.4 * t * t * sy) for t in [i * 0.05 for i in range(11)]]
    return r'\draw[very thick] ' + ' -- '.join(pts) + ';'


Q.append(sq(3,
    r'一名學生用一部小型電動機把一個質量 0.20 kg 的砝碼由桌面垂直吊起。下圖顯示砝碼的高度 $h$ 隨時間 $t$ 的變化。由 $t=0.5$ s 至 $t=2.5$ s，焦耳計顯示電動機獲供給 3.6 J 的電能。',
    r'A student uses a small motor to lift a mass of 0.20 kg vertically from a bench. The graph shows how the height $h$ of the mass varies with time $t$. From $t=0.5$ s to $t=2.5$ s, a joulemeter shows that 3.6 J of electrical energy is supplied to the motor.',
    [P(2, 2, r'由圖求砝碼在 $t=0.5$ s 至 $t=2.5$ s 期間的速率。', r'Use the graph to find the speed of the mass from $t=0.5$ s to $t=2.5$ s.',
       r'$v$ = 斜率 $=\dfrac{0.90-0.10}{2.5-0.5}$ \quad 1M\\$=0.40$ m s$^{-1}$ \quad 1A',
       r'$v$ = slope $=\dfrac{0.90-0.10}{2.5-0.5}$ \quad 1M\\$=0.40$ m s$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 2, r'求電動機在這段時間的有用輸出功率。', r'Find the useful output power of the motor during this time.',
       r'$P=mgv=(0.20)(9.81)(0.40)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu),
       r'$P=mgv=(0.20)(9.81)(0.40)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu), '1M+1A'),
     P(2, 2, r'求電動機的效率。', r'Find the efficiency of the motor.',
       r'有用輸出 $=(0.20)(9.81)(0.90-0.10)=%s$ J（或 $%s\times2.0$） \quad 1M\\效率 $=\dfrac{%s}{3.6}\times100\%%=%s$ \quad 1A' % (sf(Eu), sf(Pu), sf(Eu, 4), pc(e)),
       r'Useful output $=(0.20)(9.81)(0.90-0.10)=%s$ J (or $%s\times2.0$) \quad 1M\\Efficiency $=\dfrac{%s}{3.6}\times100\%%=%s$ \quad 1A' % (sf(Eu), sf(Pu), sf(Eu, 4), pc(e)), '1M+1A'),
     P(1, 2, r'解釋為何學生只用 $t=0.5$ s 之後的數據計算效率。', r'Explain why the student uses only the data after $t=0.5$ s to calculate the efficiency.',
       r'首 0.5 s 砝碼在加速，部分輸出能量轉為動能；之後砝碼勻速上升，有用輸出全部是重力勢能，計算較準確。 \quad 1',
       r'In the first 0.5 s the mass is accelerating and part of the output becomes kinetic energy; afterwards the mass rises uniformly and all the useful output is gravitational PE, so the calculation is more accurate. \quad 1', '1')],
    fig=graph('zh', 6, 5, 0.5, 0.2, [(0.5, 0.10), (2.5, 0.90), (3.0, 0.90)], r'$t$ / s', r'$h$ / m', c=0.75, curve=_curve, yf='%.1f')))
assert abs(vs_ - 0.40) < 1e-12 and abs(0.4 * 0.5 ** 2 - 0.10) < 1e-12

# =====================================================================
# 效率 S（7 題：易 2、中 4、難 1）
# =====================================================================
Q.append(s(1, 2, 3,
    r'一盞輸入功率為 40 W 的燈每秒發出 3.6 J 的光能。求這盞燈的效率。',
    r'A lamp with an input power of 40 W gives out 3.6 J of light energy per second. Find the efficiency of the lamp.',
    r'效率 $=\dfrac{3.6}{40}\times100\%$ \quad 1M\\$=9.0\%$ \quad 1A',
    r'Efficiency $=\dfrac{3.6}{40}\times100\%$ \quad 1M\\$=9.0\%$ \quad 1A'))

Q.append(s(1, 2, 3,
    r'一部機器的效率為 85%。若它輸出 1700 J 的有用能量，求輸入的能量。',
    r'The efficiency of a machine is 85%. If it gives out 1700 J of useful energy, find the energy input.',
    r'$E_\text{輸入}=\dfrac{1700}{0.85}$ \quad 1M\\$=2000$ J \quad 1A',
    r'$E_\text{in}=\dfrac{1700}{0.85}$ \quad 1M\\$=2000$ J \quad 1A'))

m, h, tt, Pin = 250, 12, 20, 2.0e3
Pu = m * g * h / tt
Q.append(s(2, 3, 4,
    r'一部輸入功率為 2.0 kW 的絞車在 20 s 內把一件質量 250 kg 的貨物勻速吊高 12 m。求絞車的效率。',
    r'A winch of input power 2.0 kW raises a 250 kg load uniformly through 12 m in 20 s. Find the efficiency of the winch.',
    r'有用輸出功率 $=\dfrac{(250)(9.81)(12)}{20}=%s$ W \quad 1M\\效率 $=\dfrac{%s}{2000}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu, 4), sf(Pu, 4), pc(Pu / Pin)),
    r'Useful output power $=\dfrac{(250)(9.81)(12)}{20}=%s$ W \quad 1M\\Efficiency $=\dfrac{%s}{2000}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu, 4), sf(Pu, 4), pc(Pu / Pin))))

m, c, dT, Eg = 1.0, 4200, 100 - 25, 4.5e5
Eu = m * c * dT
Q.append(s(2, 2, 3,
    r'用煤氣爐把 1.0 kg 的水由 25 °C 加熱至 100 °C（未沸騰），燃燒的煤氣放出 $4.5\times10^{5}$ J 的能量。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。求加熱過程的效率。',
    r'A gas stove heats 1.0 kg of water from 25 °C to 100 °C (not yet boiling). The burning gas releases $4.5\times10^{5}$ J of energy. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. Find the efficiency of the heating process.',
    r'水吸收的能量 $=(1.0)(4200)(75)=%s$ J \quad 1M\\效率 $=\dfrac{%s}{4.5\times10^{5}}\times100\%%=%s$ \quad 1A' % (sci(Eu, 3), sci(Eu, 3), pc(Eu / Eg, 2)),
    r'Energy absorbed by water $=(1.0)(4200)(75)=%s$ J \quad 1M\\Efficiency $=\dfrac{%s}{4.5\times10^{5}}\times100\%%=%s$ \quad 1A' % (sci(Eu, 3), sci(Eu, 3), pc(Eu / Eg, 2))))
assert abs(Eu / Eg - 0.70) < 1e-12

Q.append(s(2, 2, 3,
    r'一部風力渦輪機的效率為 30%，輸出功率為 1.5 kW。求每秒吹過渦輪機葉片的風所具有的動能。',
    r'A wind turbine has an efficiency of 30% and an output power of 1.5 kW. Find the kinetic energy of the wind passing through the blades of the turbine per second.',
    r'輸入功率 $=\dfrac{1.5\times10^{3}}{0.30}$ \quad 1M\\每秒動能 $=5.0\times10^{3}$ J \quad 1A',
    r'Input power $=\dfrac{1.5\times10^{3}}{0.30}$ \quad 1M\\KE per second $=5.0\times10^{3}$ J \quad 1A'))

e, Pf, v = 0.25, 80e3, 20
f = e * Pf / v
Q.append(s(2, 3, 4,
    r'一輛汽車引擎的效率為 25%，燃料燃燒時每秒放出 80 kJ 的化學能。汽車在水平路面上以 20 m s$^{-1}$ 的恆速率行駛。求汽車所受的總阻力。',
    r'The engine of a car has an efficiency of 25%. The burning fuel releases 80 kJ of chemical energy per second. The car travels at a constant speed of 20 m s$^{-1}$ on a level road. Find the total resistive force on the car.',
    r'有用輸出功率 $=0.25\times80\times10^{3}=2.0\times10^{4}$ W \quad 1M\\勻速時 $f=\dfrac{P}{v}=\dfrac{2.0\times10^{4}}{20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 4),
    r'Useful output power $=0.25\times80\times10^{3}=2.0\times10^{4}$ W \quad 1M\\At constant speed $f=\dfrac{P}{v}=\dfrac{2.0\times10^{4}}{20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f, 4)))
assert f == 1000

m, v, e1, e2 = 120, 0.60, 0.80, 0.75
Pu = m * g * v
Pin = Pu / (e1 * e2)
Q.append(s(3, 3, 4,
    r'一部效率為 80% 的電動機推動一部效率為 75% 的起重裝置，把一件質量 120 kg 的貨物以 0.60 m s$^{-1}$ 的恆速率吊起。求電動機的輸入功率。',
    r'A motor of efficiency 80% drives a hoist of efficiency 75%, which lifts a 120 kg load at a constant speed of 0.60 m s$^{-1}$. Find the input power of the motor.',
    r'有用輸出功率 $=mgv=(120)(9.81)(0.60)=%s$ W \quad 1M\\總效率 $=0.80\times0.75=0.60$ \quad 1M\\輸入功率 $=\dfrac{%s}{0.60}=%s$ W（%s kW） \quad 1A' % (sf(Pu, 4), sf(Pu, 4), sf(Pin), sf(Pin / 1e3)),
    r'Useful output power $=mgv=(120)(9.81)(0.60)=%s$ W \quad 1M\\Overall efficiency $=0.80\times0.75=0.60$ \quad 1M\\Input power $=\dfrac{%s}{0.60}=%s$ W (%s kW) \quad 1A' % (sf(Pu, 4), sf(Pu, 4), sf(Pin), sf(Pin / 1e3))))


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
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = {}
    for q in Q:
        cnt[(q['topic'], q['kind'])] = cnt.get((q['topic'], q['kind']), 0) + 1
    assert cnt == {('power', 'MC'): 33, ('power', 'SQ'): 20, ('power', 'S'): 13,
                   ('eff', 'MC'): 17, ('eff', 'SQ'): 10, ('eff', 'S'): 7}, cnt
    assert len(Q) == 100
    d = [q['diff'] for q in Q]
    assert 25 <= d.count(1) <= 35 and 45 <= d.count(2) <= 55 and 15 <= d.count(3) <= 25, (d.count(1), d.count(2), d.count(3))
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    for L in 'ABCD':
        assert 10 <= let.count(L) <= 15, (L, let.count(L))
    return cnt, (d.count(1), d.count(2), d.count(3)), {L: let.count(L) for L in 'ABCD'}


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
