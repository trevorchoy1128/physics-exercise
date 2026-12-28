# B8 新題 批次 B8-b5：軌跡及圖像（traj）、水平與垂直運動互相獨立（indep）
# focus：以軌跡、頻閃照片及各種線圖為主（圖像題）。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'traj': {'zh': '軌跡及圖像', 'en': 'Trajectories and graphs'},
    'indep': {'zh': '水平與垂直運動互相獨立', 'en': 'Independence of horizontal and vertical motion'},
}
G = 9.81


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
    """x 取 n 位小數（四捨五入）。"""
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    return '%.*f' % (n, v)


MS = r'm s$^{-1}$'
MS2 = r'm s$^{-2}$'
NAZ = '忽略空氣阻力。'
NAE = ' Neglect air resistance.'
GZ = r'取 $g=9.81$ %s。' % MS2
GE = r' Take $g=9.81$ %s.' % MS2

PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def ray(x1, y1, x2, y2, opt='thick'):
    """箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def poly(pts, opt='very thick'):
    return r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % p for p in pts))


def curve(f, a, b, n=40):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


# ---------------- 四幅小線圖（optfig）----------------
def g4(panels, ylab, xlab='$t$', mid=False):
    """panels：四個 list，每個是若干 polyline（單位坐標：x 0–1；y 0–1，mid 時 −1–1）。"""
    s = PIC
    w, h = 1.9, 1.35
    for k, lines in enumerate(panels):
        x0 = k * 3.2
        if mid:
            s += r'\draw[thick,%s] (%.2f,0) -- (%.2f,0) node[right,font=\footnotesize] {%s};' % (AR, x0, x0 + w + 0.3, xlab)
            s += r'\draw[thick,%s] (%.2f,-1.1) -- (%.2f,1.2) node[above,font=\footnotesize] {%s};' % (AR, x0, x0, ylab)
            sy, base, lab_y = 0.95, 0, -1.5
        else:
            s += r'\draw[thick,%s] (%.2f,0) -- (%.2f,0) node[right,font=\footnotesize] {%s};' % (AR, x0, x0 + w + 0.3, xlab)
            s += r'\draw[thick,%s] (%.2f,0) -- (%.2f,%.2f) node[above,font=\footnotesize] {%s};' % (AR, x0, x0, h + 0.3, ylab)
            sy, base, lab_y = h, 0, -0.5
        s += r'\node[below left,font=\footnotesize,inner sep=1pt] at (%.2f,0) {0};' % x0
        for ln in lines:
            opt = 'very thick'
            if isinstance(ln, tuple):
                ln, opt = ln
            s += poly([(x0 + w * x, base + sy * y) for x, y in ln], opt)
        s += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (x0 + w / 2, lab_y, 'ABCD'[k])
    return s + END


def p4(panels):
    """四幅小圖（軌跡或點陣），每幅 panel 是 TikZ 字串，以 (0,0) 為左上角，向右 x、向下 −y，闊約 2.4、高約 2.2。"""
    s = PIC
    for k, body in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\end{scope}' % (k * 3.3, body)
        s += r'\node[font=\bfseries] at (%.2f,-2.75) {%s};' % (k * 3.3 + 1.2, 'ABCD'[k])
    return s + END


def dots(pts, r=0.075):
    return ''.join(r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r) for x, y in pts)


# ---------------- 數據線圖（無方格，標出數值）----------------
def graph(xl, yl, W, H, xmax, ymax, lines=(), marks=(), ymin=0.0, extra='', xticks=(), yticks=()):
    """lines：[(pts 數據坐標, opt)]；marks：[(x, y, x 標籤, y 標籤)] 畫虛線到兩軸並標值。"""
    X = lambda x: x / xmax * W
    Y = lambda y: y / ymax * H
    s = PIC
    yb = Y(ymin) - 0.35 if ymin < 0 else 0
    s += r'\draw[thick,%s] (0,0) -- (%.2f,0) node[right] {%s};' % (AR, W + 0.5, xl)
    s += r'\draw[thick,%s] (0,%.2f) -- (0,%.2f) node[above] {%s};' % (AR, yb, H + 0.5, yl)
    s += r'\node[below left,inner sep=2pt] at (0,0) {0};'
    for pts, opt in lines:
        s += poly([(X(x), Y(y)) for x, y in pts], opt)
    for x, y, lx, ly in marks:
        if lx is not None:
            s += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,0);' % (X(x), Y(y), X(x))
            pos = 'below' if y >= 0 else 'above'
            s += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (pos, X(x), lx)
        if ly is not None:
            s += r'\draw[dashed] (%.3f,%.3f) -- (0,%.3f);' % (X(x), Y(y), Y(y))
            s += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(y), ly)
    for x, lab in xticks:
        s += r'\draw (%.3f,0) -- ++(0,0.08); \node[below left,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (X(x), X(x), lab)
    for y, lab in yticks:
        s += r'\draw (0,%.3f) -- ++(0.08,0); \node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (Y(y), Y(y), lab)
    return s + extra + END


def two_graphs(a, b):
    """把兩幅 graph() 並排（a、b 為 tikzpicture 字串）。"""
    ia = a[len(PIC):-len(END)]
    ib = b[len(PIC):-len(END)]
    return PIC + ia + r'\begin{scope}[shift={(6.3,0)}]' + ib + r'\end{scope}' + END


# ---------------- 頻閃照片（正方形方格）----------------
def strobe(sets, sq, nx, ny, cell=0.3, scale='', grid=True, labels=()):
    """sets：[點列（m，原點為方格左上角，x 向右、y 向下）]；sq：每小格代表的長度 (m)。"""
    s = PIC
    W, H = nx * cell, ny * cell
    if grid:
        s += r'\draw[gray!45,step=%.3f] (0,%.3f) grid (%.3f,0);' % (cell, -H, W)
        s += r'\draw[gray!70] (0,%.3f) rectangle (%.3f,0);' % (-H, W)
    for pts in sets:
        s += ''.join(r'\fill (%.3f,%.3f) circle (0.085);' % (x / sq * cell, -y / sq * cell) for x, y in pts)
    for x, y, lab, pos in labels:
        s += r'\node[%s,inner sep=3pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, x / sq * cell, -y / sq * cell, lab)
    if scale:
        x1 = W - cell
        s += r'\draw[|-|,thin] (%.3f,0.18) -- (%.3f,0.18) node[above right,inner sep=1pt,font=\footnotesize] {%s};' % (x1, W, scale)
    return s + END


# ---------------- 表格 ----------------
def table(rows, hw=2.6, cw=1.35, rh=0.62):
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


# ---------------- 題目建構 ----------------
CHECK = []
Q = []


def _sub(txt, letter):
    slots = [l for l in 'ABCD' if l != letter]
    for i, l in enumerate(slots):
        txt = txt.replace('{w%d}' % i, l)
    return txt.replace('{c}', letter)


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    """wrong 依次放入答案以外的位置；why 內可用 {w0}{w1}{w2} 代表錯誤選項字母。"""
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': _sub(why_zh, letter), 'why_en': _sub(why_en, letter)}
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


def mcfig(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, builder):
    """圖像選項題：correct／wrong 是圖件內容，builder(list) 產生四格圖。"""
    pos = 'ABCD'.index(letter)
    panels = list(wrong)
    panels.insert(pos, correct)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'optfig': True, 'fig': builder(panels),
         'why_zh': _sub(why_zh, letter), 'why_en': _sub(why_en, letter)}
    CHECK.append((['A', 'B', 'C', 'D'], letter, letter))
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def fall(t):
    return 0.5 * G * t * t


# =====================================================================
# 課題 indep：水平與垂直運動互相獨立
# =====================================================================
I = 'indep'

# ---- MC ----
# I1 易：兩枚硬幣同時落地
mc(1, I,
   r'一名學生把兩枚相同的硬幣 X 和 Y 放在水平桌面的邊緣。他用間尺一敲，X 被水平撥出桌面，同一時間 Y 由靜止垂直落下。' + NAZ + '下列哪一項正確？',
   r'A student places two identical coins X and Y at the edge of a horizontal desk. With one flick of a ruler, X is knocked horizontally off the desk while Y falls vertically from rest at the same instant.' + NAE + ' Which of the following is correct?',
   ('X 和 Y 同時到達地面', 'X and Y reach the floor at the same time'),
   [('X 先到達地面，因為 X 的速率較大', 'X reaches the floor first because its speed is larger'),
    ('Y 先到達地面，因為 Y 走的路徑較短', 'Y reaches the floor first because its path is shorter'),
    ('哪一枚先到達地面視乎間尺敲得多大力', 'Which coin lands first depends on how hard the ruler hits')], 'C',
   r'兩枚硬幣的垂直初速都是零，垂直加速度都是 $g$，下落高度相同，所以下落時間相同。水平速度不影響垂直運動。{w0}、{w2}：誤以為水平速度影響下落時間；{w1}：路徑長短與時間無關，時間只由垂直運動決定。',
   r'Both coins have zero initial vertical velocity, the same vertical acceleration $g$ and fall the same height, so they take the same time. The horizontal velocity does not affect the vertical motion. {w0}, {w2}: the horizontal velocity is wrongly thought to affect the time; {w1}: the path length is irrelevant, the time depends only on the vertical motion.')

# I2 易：判斷題（平拋）
mc(1, I,
   r'一個球從高處被水平拋出。' + NAZ + r'下列哪些描述正確？\\(1) 球的水平速度在飛行期間保持不變。\\(2) 球在飛行期間的加速度恆為 $g$，方向垂直向下。\\(3) 球的速率在飛行期間保持不變。',
   r'A ball is projected horizontally from a height.' + NAE + r' Which of the following statements are correct?\\(1) The horizontal velocity of the ball remains unchanged during the flight.\\(2) The acceleration of the ball is always $g$, vertically downwards, during the flight.\\(3) The speed of the ball remains unchanged during the flight.',
   st('12'), [st('1'), st('23'), st('123')], 'B',
   r'水平方向沒有力，水平速度不變；唯一的力是重力，加速度恆為 $g$ 向下，所以 (1)、(2) 正確。垂直速度不斷增加，合速度的大小（速率）增加，(3) 錯。',
   r'There is no horizontal force, so the horizontal velocity is constant; the only force is the weight, so the acceleration is always $g$ downwards. (1) and (2) are correct. The vertical velocity keeps increasing, so the speed increases and (3) is wrong.')

# I3 易：頻閃照片中兩個球
sqm, T = 0.05, 0.10
ts = [i * T for i in range(5)]
dropB = [(0.05, 0.025 + fall(t)) for t in ts]
projB = [(0.15 + 0.10 * i, 0.025 + fall(t)) for i, t in enumerate(ts)]
fig_I3 = strobe([dropB, projB], sqm, 13, 17, cell=0.3,
                labels=[(0.05, 0.025, 'X', 'above'), (0.15, 0.025, 'Y', 'above')])
mc(1, I,
   r'下圖是一張頻閃照片，顯示兩個球 X 和 Y 同時從同一高度開始運動：X 由靜止釋放，Y 被水平拋出。圖中相鄰兩個影像相隔的時間相同。' + NAZ + '下列哪一項最能描述 Y 的相鄰影像之間的\\textbf{水平}距離？',
   r'The stroboscopic photograph below shows two balls X and Y starting to move from the same height at the same instant: X is released from rest and Y is projected horizontally. Successive images are taken at equal time intervals.' + NAE + r' Which of the following best describes the \textbf{horizontal} distance between successive images of Y?',
   ('保持不變', 'It remains unchanged.'),
   [('逐漸增加', 'It increases gradually.'), ('逐漸減少', 'It decreases gradually.'),
    ('先增加後減少', 'It first increases and then decreases.')], 'D',
   r'Y 在水平方向不受力，以勻速運動，所以在相等時距內移動相同的水平距離。從照片可見 Y 每次都向右移動 2 格。垂直方向的距離才會逐漸增加。',
   r'Y has no horizontal force, so it moves with uniform horizontal velocity and covers equal horizontal distances in equal time intervals. In the photograph, Y moves 2 squares to the right each time. It is the vertical distance that increases.',
   fig=fig_I3)

# I4 中：兩欄列表求位移
u, t = 6.0, 0.80
x, y = u * t, fall(t)
mc(2, I,
   r'一塊石頭以 6.0 %s 的速度從高處水平拋出。' % MS + NAZ + GZ + '拋出後 0.80 s，石頭相對拋出點的水平位移和垂直位移分別是多少？',
   r'A stone is thrown horizontally from a height with a speed of 6.0 %s.' % MS + NAE + GE + ' What are the horizontal and vertical displacements of the stone from the point of projection 0.80 s after it is thrown?',
   ('水平 %s m，垂直 %s m' % (sf(x, 2), sf(y)), 'horizontal %s m, vertical %s m' % (sf(x, 2), sf(y))),
   [('水平 %s m，垂直 %s m' % (sf(x, 2), sf(G * t)), 'horizontal %s m, vertical %s m' % (sf(x, 2), sf(G * t))),
    ('水平 %s m，垂直 %s m' % (sf(x / 2, 2), sf(y)), 'horizontal %s m, vertical %s m' % (sf(x / 2, 2), sf(y))),
    ('水平 %s m，垂直 %s m' % (sf(x - y), sf(y)), 'horizontal %s m, vertical %s m' % (sf(x - y), sf(y)))], 'A',
   r'水平：勻速，$x=ut=6.0\times0.80=%s$ m。垂直：初速為零，$y=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.80)^2=%s$ m。{w0}：$gt$ 是垂直速度，不是位移；{w1}：誤把 $\frac{1}{2}$ 用在水平方向；{w2}：誤以為重力令水平位移減少。' % (sf(x, 2), sf(y)),
   r'Horizontal: uniform, $x=ut=6.0\times0.80=%s$ m. Vertical: zero initial velocity, $y=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(0.80)^2=%s$ m. {w0}: $gt$ is the vertical velocity, not the displacement; {w1}: the factor $\frac{1}{2}$ is wrongly applied to the horizontal motion; {w2}: gravity is wrongly thought to reduce the horizontal displacement.' % (sf(x, 2), sf(y)))

# I5 中：火車上掉下的球（車上觀察）
mc(2, I,
   r'一列火車在水平路軌上以勻速行駛。車廂內一名乘客從手上由靜止釋放一個球。' + NAZ + '球會落在車廂地板哪裏？',
   r'A train moves with uniform velocity along a horizontal track. A passenger inside a carriage releases a ball from rest from his hand.' + NAE + ' Where on the carriage floor will the ball land?',
   ('在釋放點的正下方', 'directly below the point of release'),
   [('在釋放點正下方的後面（即火車行駛方向的相反方向）', 'behind the point directly below the point of release (opposite to the direction of motion of the train)'),
    ('在釋放點正下方的前面', 'in front of the point directly below the point of release'),
    ('視乎火車的速率，速率愈大，落點愈後', 'It depends on the speed of the train; the greater the speed, the farther behind it lands')], 'B',
   r'釋放時球已具有與火車相同的水平速度。下落期間水平方向不受力，球的水平速度保持與火車相同，所以相對車廂只是垂直下落，落在釋放點正下方。{w0}、{w2}：誤以為球離手後水平速度變為零；{w1}：球沒有比火車快。',
   r'At release the ball already has the same horizontal velocity as the train. With no horizontal force during the fall, its horizontal velocity stays equal to that of the train, so relative to the carriage it simply falls vertically and lands directly below the point of release. {w0}, {w2}: the ball is wrongly thought to lose its horizontal velocity; {w1}: the ball does not move faster than the train.')

# I6 中：月台上的人觀察
mc(2, I,
   r'一列火車在水平路軌上以勻速向東行駛。車廂內一名乘客由靜止釋放一個球。' + NAZ + '站在月台上的人看見球在下落期間的路徑是怎樣的？',
   r'A train moves east with uniform velocity along a horizontal track. A passenger in the carriage releases a ball from rest.' + NAE + ' What is the path of the ball during its fall as seen by a person standing on the platform?',
   ('一條向東彎下的拋物線', 'a parabola curving downwards towards the east'),
   [('一條垂直向下的直線', 'a vertical straight line'),
    ('一條向西彎下的拋物線', 'a parabola curving downwards towards the west'),
    ('一條斜向東下方的直線', 'a straight line slanting downwards towards the east')], 'C',
   r'對月台上的人來說，球有向東的水平初速（等於火車速度）及向下的加速度 $g$，即是平拋運動，路徑是向東彎下的拋物線。{w0}：是車廂內乘客看到的情況；{w1}：球的水平速度向東，不是向西；{w2}：垂直速度不斷增加，路徑不會是直線。',
   r'For the person on the platform, the ball has an eastward horizontal initial velocity (equal to the train’s velocity) and a downward acceleration $g$, i.e. horizontal projection, so the path is a parabola curving downwards towards the east. {w0}: this is what the passenger sees; {w1}: the horizontal velocity is eastward, not westward; {w2}: the vertical velocity keeps increasing, so the path is not straight.')

# I7 中：飛機投下物資的排列（optfig）
def _plane(body):
    return r'\draw[thick] (0.2,-0.25) -- (1.2,-0.25) -- (1.4,-0.1) (0.2,-0.25) -- (0.05,-0.05);' + body


def _col(xs_ys):
    return dots(xs_ys, 0.07)


ys4 = [-0.55, -0.85, -1.35, -2.05]
pA = _plane(_col([(1.0, y) for y in ys4]))                                     # 正下方垂直一行
pB = _plane(_col([(1.0 - 0.3 * i, y) for i, y in enumerate(ys4)]))             # 斜向後
pC = _plane(_col([(1.0 - 0.6 * (i * i) / 9 * 3 / 3, y) for i, y in enumerate(ys4)]))  # 向後彎
pD = _plane(_col([(1.0 + 0.3 * i, y) for i, y in enumerate(ys4)]))             # 斜向前
mcfig(2, I,
      r'一架飛機在高空以勻速水平飛行，每隔 1 s 投下一包物資。' + NAZ + '在某一時刻，有四包物資仍在空中。下列哪一幅圖最能顯示該時刻飛機與四包物資的相對位置？',
      r'An aeroplane flies horizontally at a high altitude with uniform velocity and drops a package every 1 s.' + NAE + ' At a certain instant, four packages are still in the air. Which diagram best shows the relative positions of the aeroplane and the four packages at that instant?',
      pA, [pB, pC, pD], 'A',
      r'每包物資離開飛機時都有與飛機相同的水平速度，下落期間水平速度不變，所以所有物資都一直在飛機的正下方，排成一條垂直線；愈早投下的下落愈遠，相鄰兩包的距離愈下愈大。{w0}、{w1}：誤以為物資的水平速度比飛機小；{w2}：物資不會比飛機快。',
      r'Each package leaves with the same horizontal velocity as the aeroplane and keeps it during the fall, so all packages stay directly below the aeroplane in a vertical line; earlier packages have fallen farther, so the gaps increase downwards. {w0}, {w1}: the packages are wrongly thought to move horizontally slower than the aeroplane; {w2}: the packages cannot move faster than the aeroplane.',
      p4)

# I8 中：瞄準下落的目標
mc(2, I,
   r'在一個示範實驗中，一支玩具槍水平地瞄準掛在遠處的一個罐。罐被電磁鐵吸住，當子彈離開槍管的一刻，電磁鐵斷電，罐由靜止開始下落。' + NAZ + '假設子彈在罐落地前已飛到罐所在的垂直線，下列哪一項正確？',
   r'In a demonstration, a toy gun is aimed horizontally at a can held by an electromagnet some distance away. At the instant the bullet leaves the barrel, the electromagnet is switched off and the can starts to fall from rest.' + NAE + ' Assuming the bullet reaches the vertical line of the can before the can hits the ground, which of the following is correct?',
   ('子彈會擊中罐', 'The bullet hits the can.'),
   [('子彈會在罐的上方經過', 'The bullet passes above the can.'),
    ('子彈會在罐的下方經過', 'The bullet passes below the can.'),
    ('只有子彈速率足夠大時才會擊中罐', 'The bullet hits the can only if its speed is large enough.')], 'D',
   r'子彈和罐的垂直初速都是零，垂直加速度都是 $g$，所以在任何時刻兩者下落了相同的距離，一直在同一高度。只要子彈在罐落地前到達罐的垂直線，就會擊中罐。{w2}：子彈速率只影響到達時間，題目已假設子彈在罐落地前到達；{w0}、{w1}：兩者下落距離相同。',
   r'The bullet and the can both have zero initial vertical velocity and vertical acceleration $g$, so at any instant they have fallen the same distance and stay at the same height. As long as the bullet reaches the can’s vertical line before the can lands, it hits the can. {w2}: the speed only affects when the bullet arrives, and the question assumes it arrives before the can lands; {w0}, {w1}: both fall the same distance.')

# I9 中：u 與 2u
mc(2, I,
   r'兩個球 P 和 Q 從同一高度同時被水平拋出，P 的速率是 $u$，Q 的速率是 $2u$。' + NAZ + '下列哪一項正確？',
   r'Two balls P and Q are projected horizontally from the same height at the same instant. P has a speed of $u$ and Q has a speed of $2u$.' + NAE + ' Which of the following is correct?',
   ('飛行時間之比 P : Q = 1 : 1；水平射程之比 P : Q = 1 : 2', 'ratio of times of flight P : Q = 1 : 1; ratio of horizontal ranges P : Q = 1 : 2'),
   [('飛行時間之比 P : Q = 2 : 1；水平射程之比 P : Q = 1 : 1', 'ratio of times of flight P : Q = 2 : 1; ratio of horizontal ranges P : Q = 1 : 1'),
    ('飛行時間之比 P : Q = 1 : 1；水平射程之比 P : Q = 1 : 4', 'ratio of times of flight P : Q = 1 : 1; ratio of horizontal ranges P : Q = 1 : 4'),
    ('飛行時間之比 P : Q = 1 : 2；水平射程之比 P : Q = 1 : 4', 'ratio of times of flight P : Q = 1 : 2; ratio of horizontal ranges P : Q = 1 : 4')], 'A',
   r'飛行時間只由下落高度決定：$h=\frac{1}{2}gt^2$，兩者相同。射程 $=ut$，時間相同，所以射程與速率成正比，即 1 : 2。{w0}：誤以為速率大的時間短；{w1}：誤以為射程與 $u^2$ 成正比；{w2}：誤以為速率大的飛行時間較長。',
   r'The time of flight depends only on the height: $h=\frac{1}{2}gt^2$, so the times are equal. Range $=ut$ with the same $t$, so the range is proportional to the speed: 1 : 2. {w0}: the faster ball is wrongly thought to take less time; {w1}: the range is wrongly taken to be proportional to $u^2$; {w2}: the faster ball is wrongly thought to stay longer in the air.')

# I10 易：保持不變的物理量
mc(1, I,
   r'一個網球被水平擊出後在空中飛行。' + NAZ + r'在飛行期間，下列哪些物理量保持不變？\\(1) 水平速度\\(2) 加速度\\(3) 垂直速度',
   r'A tennis ball is hit horizontally and flies through the air.' + NAE + r' Which of the following quantities remain unchanged during the flight?\\(1) horizontal velocity\\(2) acceleration\\(3) vertical velocity',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'水平方向不受力，水平速度不變；加速度恆為 $g$ 向下，不變。垂直速度每秒增加 9.81 %s，(3) 錯。{w0}：漏了加速度不變；{w1}：漏了水平速度不變；{w2}：垂直速度會改變。' % MS,
   r'No horizontal force, so the horizontal velocity is constant; the acceleration is always $g$ downwards. The vertical velocity increases by 9.81 %s every second, so (3) is wrong. {w0}: the constant acceleration is missed; {w1}: the constant horizontal velocity is missed; {w2}: the vertical velocity changes.' % MS)

# I11 中：0.60 s 後的垂直速度
u, t = 4.0, 0.70
vy = G * t
mc(2, I,
   r'一個球以 4.0 %s 的速度從高台水平拋出。' % MS + NAZ + GZ + '拋出後 0.70 s，球的速度的垂直分量是多少？',
   r'A ball is projected horizontally from a platform with a speed of 4.0 %s.' % MS + NAE + GE + ' What is the vertical component of the velocity of the ball 0.70 s after projection?',
   sf(vy) + ' ' + MS, [sf(math.hypot(u, vy)) + ' ' + MS, sf(u, 2) + ' ' + MS, sf(vy / 2) + ' ' + MS], 'B',
   r'垂直方向：初速為零，$v_y=gt=9.81\times0.70=%s$ %s。{w0}：是合速度的大小，不是垂直分量；{w1}：是水平分量；{w2}：把 $\frac{1}{2}gt$ 當作速度。' % (sf(vy), MS),
   r'Vertical: zero initial velocity, $v_y=gt=9.81\times0.70=%s$ %s. {w0}: this is the magnitude of the resultant velocity, not the vertical component; {w1}: this is the horizontal component; {w2}: $\frac{1}{2}gt$ is wrongly used as the velocity.' % (sf(vy), MS))

# I12 難：兩球相撞的高度
H, u, d = 5.0, 8.0, 6.0
t = d / u
hc = H - fall(t)
assert fall(t) < H
mc(3, I,
   r'球 A 和球 B 在離地面 5.0 m 的同一高度，水平相距 6.0 m。A 以 8.0 %s 的速度水平拋向 B，同一時間 B 由靜止釋放。' % MS + NAZ + GZ + '兩球在離地面多高的位置相撞？',
   r'Balls A and B are at the same height of 5.0 m above the ground and are 6.0 m apart horizontally. A is projected horizontally towards B with a speed of 8.0 %s, and B is released from rest at the same instant.' % MS + NAE + GE + ' At what height above the ground do the two balls collide?',
   sf(hc) + ' m', [sf(fall(t)) + ' m', sf(H - 0.5 * G * t) + ' m', ('兩球不會相撞', 'The balls do not collide.')], 'C',
   r'兩球垂直方向的運動相同，一直在同一高度。A 到達 B 的垂直線需時 $t=\dfrac{6.0}{8.0}=%s$ s，期間下落 $\frac{1}{2}(9.81)(%s)^2=%s$ m，所以相撞高度 $=5.0-%s=%s$ m。{w0}：是下落的距離，不是離地高度；{w1}：把 $\frac{1}{2}gt$ 當作下落距離（漏了時間的平方）；{w2}：兩球一直在同一高度，而 A 在 B 落地前已到達。' % (sf(t), sf(t), sf(fall(t)), sf(fall(t)), sf(hc)),
   r'The two balls have identical vertical motion and stay at the same height. A reaches B’s vertical line after $t=\dfrac{6.0}{8.0}=%s$ s, having fallen $\frac{1}{2}(9.81)(%s)^2=%s$ m, so the collision height is $5.0-%s=%s$ m. {w0}: this is the distance fallen, not the height; {w1}: $\frac{1}{2}gt$ is used as the distance fallen (the square of the time is missed); {w2}: the balls are always at the same height and A arrives before B lands.' % (sf(t), sf(t), sf(fall(t)), sf(fall(t)), sf(hc)))
I12_ok = True

# I13 中：連續相等時距的垂直位移比
mc(2, I,
   r'一個球從高處被水平拋出。' + NAZ + '在拋出後的第 1 秒、第 2 秒和第 3 秒內，球的垂直位移之比是多少？',
   r'A ball is projected horizontally from a height.' + NAE + ' What is the ratio of the vertical displacements of the ball during the 1st, 2nd and 3rd seconds after projection?',
   '1 : 3 : 5', ['1 : 1 : 1', '1 : 2 : 3', '1 : 4 : 9'], 'D',
   r'垂直方向是由靜止開始的勻加速運動：首 1 s、2 s、3 s 的總位移之比為 $1:4:9$，所以每一秒內的位移之比為 $1:(4-1):(9-4)=1:3:5$。{w0}：是水平位移之比；{w1}：是每秒末垂直速度之比；{w2}：是總位移之比，不是每一秒內的位移。',
   r'The vertical motion is uniformly accelerated from rest: the total displacements after 1 s, 2 s and 3 s are in the ratio $1:4:9$, so the displacements during each second are $1:(4-1):(9-4)=1:3:5$. {w0}: this is the ratio of horizontal displacements; {w1}: this is the ratio of vertical velocities at the end of each second; {w2}: this is the ratio of total displacements, not those during each second.')

# I14 難：月球上平拋
mc(3, I,
   r'在地球及月球上，各自把一個球從離地面相同高度以相同速率水平拋出。月球表面的重力加速度約為地球的 $\dfrac{1}{6}$，兩處均沒有空氣阻力。與在地球上相比，在月球上：\\(1) 球的飛行時間較長。\\(2) 球的水平射程較大。\\(3) 球着地時速度的水平分量相同。\\以上哪些正確？',
   r'On the Earth and on the Moon, a ball is projected horizontally with the same speed from the same height above the ground. The acceleration due to gravity on the Moon is about $\dfrac{1}{6}$ of that on the Earth, and there is no air resistance at either place. Compared with that on the Earth, on the Moon:\\(1) the time of flight of the ball is longer.\\(2) the horizontal range of the ball is larger.\\(3) the horizontal component of the velocity of the ball on landing is the same.\\Which of the above are correct?',
   st('123'), [st('12'), st('13'), st('3')], 'D',
   r'(1) $t=\sqrt{2h/g}$，$g$ 較小，$t$ 較長。(2) 射程 $=ut$，$u$ 相同而 $t$ 較長，射程較大。(3) 水平方向不受力，水平速度一直等於 $u$，兩處相同。三句都正確。',
   r'(1) $t=\sqrt{2h/g}$; a smaller $g$ gives a longer $t$. (2) Range $=ut$; same $u$ and longer $t$ give a larger range. (3) No horizontal force, so the horizontal velocity stays equal to $u$ at both places. All three are correct.')

# I15 易：小車上垂直射出的球
fig_cart = (PIC + r'\draw[thick] (0,0.25) rectangle (2.4,0.85);' +
            r'\draw[thick] (0.5,0.12) circle (0.13) (1.9,0.12) circle (0.13);' +
            r'\draw[thick] (1.05,0.85) rectangle (1.35,1.35); \fill (1.2,1.5) circle (0.13);' +
            r'\draw[dashed,%s] (1.2,1.75) -- (1.2,2.6);' % AR +
            ray(2.7, 0.55, 3.9, 0.55) +
            r'\draw[thick] (-0.6,-0.01) -- (4.4,-0.01);' + END)
fig_cart_zh = fig_cart.replace(END, r'\node[right] at (3.9,0.55) {勻速};\node[right] at (1.4,1.15) {發射器};' + END)
fig_cart_en = fig_cart.replace(END, r'\node[right] at (3.9,0.55) {uniform velocity};\node[right] at (1.4,1.15) {launcher};' + END)
mc(1, I,
   r'一輛小車在水平路軌上以勻速向右行駛。車上的發射器把一個球相對小車垂直向上射出。' + NAZ + '球會落在哪裏？',
   r'A trolley moves to the right with uniform velocity on a horizontal track. A launcher on the trolley fires a ball vertically upwards relative to the trolley.' + NAE + ' Where will the ball land?',
   ('落回發射器內', 'back into the launcher'),
   [('落在發射器的後方（左方）', 'behind (to the left of) the launcher'),
    ('落在發射器的前方（右方）', 'in front of (to the right of) the launcher'),
    ('視乎球射出的速率而定', 'It depends on the speed at which the ball is fired.')], 'A',
   r'射出時球已有與小車相同的水平速度，在空中水平方向不受力，水平速度不變，所以球與小車在任何時刻都在同一垂直線上，球落回發射器內。{w0}：誤以為球離開小車後水平速度變為零；{w1}：球不會比小車快；{w2}：射出速率只影響飛行時間，球仍與小車同步。',
   r'When fired, the ball already has the same horizontal velocity as the trolley and keeps it in the air (no horizontal force), so the ball and trolley are always on the same vertical line and the ball falls back into the launcher. {w0}: the ball is wrongly thought to lose its horizontal velocity; {w1}: the ball does not move faster than the trolley; {w2}: the firing speed only affects the time of flight; the ball still keeps pace with the trolley.',
   fig_zh=fig_cart_zh, fig_en=fig_cart_en)

# I16 中：小車在球飛行期間加速
mc(2, I,
   r'一輛小車在水平路軌上向右行駛，車上的發射器把一個球相對小車垂直向上射出。球在空中期間，小車\textbf{向右加速}。' + NAZ + '球會落在哪裏？',
   r'A trolley moves to the right on a horizontal track, and a launcher on it fires a ball vertically upwards relative to the trolley. While the ball is in the air, the trolley \textbf{accelerates to the right}.' + NAE + ' Where will the ball land?',
   ('落在發射器的後方（左方）', 'behind (to the left of) the launcher'),
   [('落回發射器內', 'back into the launcher'),
    ('落在發射器的前方（右方）', 'in front of (to the right of) the launcher'),
    ('在射出點的正上方停留', 'It stays directly above the point of firing.')], 'B',
   r'球在空中的水平速度保持為射出時小車的速度，但小車加速，水平速度愈來愈大，在相同時間內走得比球遠，所以球落在發射器後方。{w0}：只有小車勻速時才成立；{w1}：是小車減速時的情況；{w2}：沒有物理根據，球會落下。',
   r'In the air the ball keeps the horizontal velocity the trolley had at firing, but the trolley speeds up and covers a greater horizontal distance in the same time, so the ball lands behind the launcher. {w0}: only true if the trolley moves uniformly; {w1}: this happens if the trolley slows down; {w2}: not physical; the ball falls back down.')

# I17 難：水平拋出 vs 垂直向下拋出
H, uP, uQ = 20.0, 12.0, 3.0
tP = math.sqrt(2 * H / G)
tQ = (-uQ + math.sqrt(uQ ** 2 + 2 * G * H)) / G
dt = tP - tQ
mc(3, I,
   r'在 20 m 高的大廈天台，球 P 以 12 %s 的速度被水平拋出，同一時間球 Q 以 3.0 %s 的速度被垂直向下拋出。' % (MS, MS) + NAZ + GZ + '下列哪一項正確？',
   r'On the roof of a 20 m tall building, ball P is thrown horizontally with a speed of 12 %s, and at the same instant ball Q is thrown vertically downwards with a speed of 3.0 %s.' % (MS, MS) + NAE + GE + ' Which of the following is correct?',
   ('Q 先着地，早 %s s' % sf(dt, 2), 'Q lands first, %s s earlier' % sf(dt, 2)),
   [('兩球同時着地', 'The two balls land at the same time.'),
    ('P 先着地，早 %s s' % sf(dt, 2), 'P lands first, %s s earlier' % sf(dt, 2)),
    ('Q 先着地，早 %s s' % sf(tQ), 'Q lands first, %s s earlier' % sf(tQ))], 'C',
   r'P 的垂直初速為零：$20=\frac{1}{2}(9.81)t_P^2$，$t_P=%s$ s。Q 的垂直初速為 3.0 %s：$20=3.0t_Q+\frac{1}{2}(9.81)t_Q^2$，$t_Q=%s$ s。Q 早 %s s 着地。{w0}：只有兩球垂直初速相同時才同時着地；{w1}：P 的 12 %s 是水平速度，不會令它下落得快；{w2}：是 Q 的飛行時間，不是時間差。' % (sf(tP), MS, sf(tQ), sf(dt, 2), MS),
   r'P has zero initial vertical velocity: $20=\frac{1}{2}(9.81)t_P^2$, $t_P=%s$ s. Q has an initial vertical velocity of 3.0 %s: $20=3.0t_Q+\frac{1}{2}(9.81)t_Q^2$, $t_Q=%s$ s. Q lands %s s earlier. {w0}: they would land together only if their initial vertical velocities were equal; {w1}: P’s 12 %s is horizontal and does not make it fall faster; {w2}: this is Q’s time of flight, not the time difference.' % (sf(tP), MS, sf(tQ), sf(dt, 2), MS))

# ---- SQ（indep）----
# ISQ1 易：頻閃照片——一球落下、一球平拋
sqm, T = 0.05, 0.10
ts = [i * T for i in range(5)]
dX = [(0.05, 0.025 + fall(t)) for t in ts]
pY = [(0.15 + 0.15 * i, 0.025 + fall(t)) for i, t in enumerate(ts)]
fig = strobe([dX, pY], sqm, 17, 17, cell=0.3, scale='5.0 cm',
             labels=[(0.05, 0.025, 'X', 'above'), (0.15, 0.025, 'Y', 'above')])
sq(1, I,
   r'下圖是一張頻閃照片：球 X 由靜止釋放，同一時間球 Y 從同一高度被水平拋出。閃光燈每隔 0.10 s 閃光一次，方格每小格代表 5.0 cm。' + NAZ,
   r'The stroboscopic photograph below shows ball X released from rest and, at the same instant, ball Y projected horizontally from the same height. The lamp flashes every 0.10 s and each small square of the grid represents 5.0 cm.' + NAE,
   [P(1, 2, r'比較每次閃光時 X 和 Y 的高度。', r'Compare the heights of X and Y at each flash.',
      r'每次閃光時 X 和 Y 都在同一高度。', r'X and Y are at the same height at each flash.', '1A'),
    P(2, 3, r'由照片求 Y 的水平速度。', r'Find the horizontal velocity of Y from the photograph.',
      r'Y 每 0.10 s 向右移動 3 格 $=3\times5.0=15$ cm \quad 1M\\$u=\dfrac{0.15}{0.10}=1.5$ %s \quad 1A' % MS,
      r'Y moves 3 squares $=3\times5.0=15$ cm to the right every 0.10 s \quad 1M\\$u=\dfrac{0.15}{0.10}=1.5$ %s \quad 1A' % MS, '1M+1A'),
    P(2, 3, r'這張照片顯示了水平運動與垂直運動之間有甚麼關係？加以解釋。', r'What does the photograph show about the relation between horizontal and vertical motion? Explain.',
      r'Y 雖有水平速度，但它的垂直位置與 X 一樣（同時落下相同距離） \quad 1\\所以水平運動不影響垂直運動，兩者互相獨立 \quad 1',
      r'Although Y has a horizontal velocity, its vertical position is always the same as that of X (they fall the same distance in the same time) \quad 1\\so the horizontal motion does not affect the vertical motion; they are independent \quad 1', '1+1')],
   fig=fig)

# ISQ2 中：兩欄列表（填表）
h, u = 0.80, 2.4
t = math.sqrt(2 * h / G)
xR = u * t
tb_zh = table([('', ['水平方向', '垂直方向']), ('初速 / ' + MS, ['2.4', '(i)']),
               ('加速度 / ' + MS2, ['(ii)', '9.81']), ('位移 / m', ['(iii)', '0.80'])], hw=2.9, cw=2.0)
tb_en = table([('', ['horizontal', 'vertical']), ('initial velocity / ' + MS, ['2.4', '(i)']),
               ('acceleration / ' + MS2, ['(ii)', '9.81']), ('displacement / m', ['(iii)', '0.80'])], hw=3.9, cw=2.0)
sq(2, I,
   r'一個球以 2.4 %s 的速度從 0.80 m 高的桌面邊緣水平滾出，然後落在地上。一名學生把球在空中的運動分成水平和垂直兩欄列表（取向下為正），如下所示。' % MS + NAZ + GZ,
   r'A ball rolls horizontally off the edge of a table 0.80 m high with a speed of 2.4 %s and lands on the floor. A student lists the motion of the ball in the air in two columns, horizontal and vertical (taking downward as positive), as shown below.' % MS + NAE + GE,
   [P(2, 2, r'寫出表中 (i) 和 (ii) 的數值。', r'Write down the values of (i) and (ii) in the table.',
      r'(i) 0 \quad 1A\\(ii) 0 \quad 1A', r'(i) 0 \quad 1A\\(ii) 0 \quad 1A', '1A+1A'),
    P(2, 3, r'求球在空中的時間。', r'Find the time for which the ball is in the air.',
      r'$0.80=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
      r'$0.80=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(1, 2, r'求表中 (iii) 的數值。', r'Find the value of (iii) in the table.',
      r'$x=2.4\times%s=%s$ m \quad 1A' % (sf(t), sf(xR)),
      r'$x=2.4\times%s=%s$ m \quad 1A' % (sf(t), sf(xR)), '1A')],
   fig_zh=tb_zh, fig_en=tb_en)

# ISQ3 中：火車上向上拋球
vtr, vu = 15.0, 4.0
t = 2 * vu / G
dtr = vtr * t
sq(2, I,
   r'一列火車在水平路軌上以 15 %s 勻速行駛。車廂內一名乘客把一個球相對車廂以 4.0 %s 垂直向上拋出，然後在同一高度接回。' % (MS, MS) + NAZ + GZ,
   r'A train travels along a horizontal track at a uniform speed of 15 %s. A passenger in the carriage throws a ball vertically upwards at 4.0 %s relative to the carriage and catches it at the same height.' % (MS, MS) + NAE + GE,
   [P(1, 2, r'描述乘客看到球的路徑。', r'Describe the path of the ball as seen by the passenger.',
      r'一條垂直上落的直線 \quad 1A', r'a vertical straight line (straight up and down) \quad 1A', '1A'),
    P(1, 2, r'描述站在路軌旁的人看到球的路徑。', r'Describe the path of the ball as seen by a person standing beside the track.',
      r'一條拋物線（向火車行駛方向彎曲） \quad 1A', r'a parabola (curving in the direction of motion of the train) \quad 1A', '1A'),
    P(2, 3, r'求球在空中期間火車走過的距離。', r'Find the distance travelled by the train while the ball is in the air.',
      r'$t=\dfrac{2\times4.0}{9.81}=%s$ s \quad 1M\\距離 $=15\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(dtr)),
      r'$t=\dfrac{2\times4.0}{9.81}=%s$ s \quad 1M\\distance $=15\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(dtr)), '1M+1A'),
    P(2, 3, r'解釋為何乘客能在手上原來的位置接回球。', r'Explain why the passenger can catch the ball at the original position of his hand.',
      r'拋出時球已有 15 %s 的水平速度（與火車相同） \quad 1\\在空中水平方向不受力，水平速度不變，所以球與手的水平位移一樣 \quad 1' % MS,
      r'At release the ball already has a horizontal velocity of 15 %s (same as the train) \quad 1\\no horizontal force acts in the air, so its horizontal velocity is unchanged and it has the same horizontal displacement as the hand \quad 1' % MS, '1+1')])

# ISQ4 難：兩塔之間相撞
H, d, u2 = 15.0, 8.0, 10.0
tg = math.sqrt(2 * H / G)
umin = d / tg
t2 = d / u2
hc = H - fall(t2)
fig_t = (PIC + r'\draw[thick] (-0.3,0) -- (6.3,0);' +
         r'\draw[thick] (0,0) rectangle (0.6,3.0) (5.0,0) rectangle (5.6,3.0);' +
         r'\fill (0.75,3.15) circle (0.12); \fill (4.85,3.15) circle (0.12);' +
         r'\node[above] at (0.75,3.3) {A}; \node[above] at (4.85,3.3) {B};' +
         ray(1.0, 3.15, 2.0, 3.15) + r'\node[below] at (1.5,3.1) {$u$};' +
         r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0.75,3.9) -- (4.85,3.9) node[midway,above] {8.0 m};' +
         r'\draw[gray] (0.75,3.6) -- (0.75,4.0) (4.85,3.6) -- (4.85,4.0);' +
         r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (6.0,0) -- (6.0,3.15) node[midway,right] {15.0 m};' +
         r'\draw[gray] (5.0,3.15) -- (6.1,3.15);' + END)
sq(3, I,
   r'如下圖所示，兩座塔相距 8.0 m。球 A 從左塔頂以速率 $u$ 向右水平拋出，同一時間球 B 從右塔頂邊緣由靜止釋放。兩球開始時都在離地面 15.0 m 的高度。' + NAZ + GZ,
   r'As shown below, two towers are 8.0 m apart. Ball A is projected horizontally to the right with speed $u$ from the top of the left tower, and at the same instant ball B is released from rest at the edge of the top of the right tower. Both balls start 15.0 m above the ground.' + NAE + GE,
   [P(2, 3, r'解釋為何 A 和 B 在任何時刻都在同一高度。', r'Explain why A and B are at the same height at any instant.',
      r'兩球的垂直初速都是零，垂直加速度都是 $g$ \quad 1\\A 的水平運動不影響其垂直運動，所以兩者在相同時間內下落相同距離 \quad 1',
      r'Both have zero initial vertical velocity and vertical acceleration $g$ \quad 1\\The horizontal motion of A does not affect its vertical motion, so both fall the same distance in the same time \quad 1', '1+1'),
    P(2, 3, r'要兩球在 B 着地前相撞，求 $u$ 的最小值。', r'Find the minimum value of $u$ for the balls to collide before B reaches the ground.',
      r'B 着地需時 $t=\sqrt{\dfrac{2(15.0)}{9.81}}=%s$ s \quad 1M\\$u_{\min}=\dfrac{8.0}{%s}=%s$ %s \quad 1A' % (sf(tg), sf(tg), sf(umin), MS),
      r'Time for B to land $t=\sqrt{\dfrac{2(15.0)}{9.81}}=%s$ s \quad 1M\\$u_{\min}=\dfrac{8.0}{%s}=%s$ %s \quad 1A' % (sf(tg), sf(tg), sf(umin), MS), '1M+1A'),
    P(2, 3, r'若 $u=10$ %s，求兩球相撞時離地面的高度。' % MS, r'If $u=10$ %s, find the height above the ground at which the balls collide.' % MS,
      r'$t=\dfrac{8.0}{10}=0.80$ s；下落 $\frac{1}{2}(9.81)(0.80)^2=%s$ m \quad 1M\\高度 $=15.0-%s=%s$ m \quad 1A' % (sf(fall(t2)), sf(fall(t2)), sf(hc)),
      r'$t=\dfrac{8.0}{10}=0.80$ s; distance fallen $\frac{1}{2}(9.81)(0.80)^2=%s$ m \quad 1M\\height $=15.0-%s=%s$ m \quad 1A' % (sf(fall(t2)), sf(fall(t2)), sf(hc)), '1M+1A')],
   fig=fig_t)

# ISQ5 中：設計實驗（硬幣與間尺）
sq(2, I,
   r'一名學生想用兩枚相同的硬幣、一把間尺及一張水平桌子，證明物體的水平運動不會影響其垂直運動。',
   r'A student wants to use two identical coins, a ruler and a horizontal table to show that the horizontal motion of an object does not affect its vertical motion.',
   [P(2, 4, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
      r'把兩枚硬幣放在桌邊（同一高度），一枚稍為伸出桌邊 \quad 1\\用間尺迅速水平一揮，把一枚硬幣水平撥出，同時令另一枚由靜止落下；聆聽着地的聲音 \quad 1',
      r'Place the two coins at the edge of the table (same height), one slightly overhanging the edge \quad 1\\Swing the ruler quickly and horizontally so that one coin is knocked off horizontally while the other drops from rest at the same instant; listen to the sounds of landing \quad 1', '1+1'),
    P(2, 3, r'寫出預期的觀察結果，並作出結論。', r'State the expected observation and draw a conclusion.',
      r'只聽到一下着地聲，即兩枚硬幣同時着地 \quad 1\\結論：水平速度不影響下落時間，水平與垂直運動互相獨立 \quad 1',
      r'Only one sound of landing is heard, i.e. the coins land at the same time \quad 1\\Conclusion: the horizontal velocity does not affect the time of fall; horizontal and vertical motions are independent \quad 1', '1+1'),
    P(1, 2, r'為何兩枚硬幣必須在同一時間開始運動？', r'Why must the two coins start moving at the same instant?',
      r'否則即使下落時間相同，着地時間也會不同，無法比較 \quad 1',
      r'Otherwise they would land at different times even if their times of fall were equal, so no fair comparison can be made \quad 1', '1')])

# ISQ6 中：數據表（x、y 隨 t）
u = 1.8
tt = [0.0, 0.1, 0.2, 0.3, 0.4]
xs = [u * t for t in tt]
ys = [fall(t) for t in tt]
rows_x = [sf(x, 2) if x else '0' for x in xs]
rows_y = ['0'] + [sf(y) for y in ys[1:]]
gcalc = 2 * float(rows_y[4]) / 0.4 ** 2
tb_zh = table([('$t$ / s', ['0', '0.10', '0.20', '0.30', '0.40']), ('水平位移 $x$ / m', rows_x),
               ('垂直位移 $y$ / m', rows_y)], hw=3.0, cw=1.25)
tb_en = table([('$t$ / s', ['0', '0.10', '0.20', '0.30', '0.40']), ('horizontal disp. $x$ / m', rows_x),
               ('vertical disp. $y$ / m', rows_y)], hw=3.9, cw=1.25)
sq(2, I,
   r'一個球從架子邊緣水平滾出。一名學生用錄影分析球離開架子後的位置，結果如下表（$y$ 向下量度）。' + NAZ,
   r'A ball rolls horizontally off the edge of a shelf. A student analyses a video of the ball after it leaves the shelf and obtains the results in the table below ($y$ measured downwards).' + NAE,
   [P(2, 3, r'利用表中數據，說明球的水平運動是勻速運動，並求其水平速度。', r'Using the data, show that the horizontal motion of the ball is uniform and find its horizontal velocity.',
      r'每 0.10 s 的水平位移都是 0.18 m，相等 \quad 1\\$u=\dfrac{0.18}{0.10}=1.8$ %s \quad 1A' % MS,
      r'The horizontal displacement in every 0.10 s is 0.18 m, which is constant \quad 1\\$u=\dfrac{0.18}{0.10}=1.8$ %s \quad 1A' % MS, '1+1A'),
    P(2, 3, r'利用 $t=0.40$ s 的數據，求球的垂直加速度。', r'Using the data at $t=0.40$ s, find the vertical acceleration of the ball.',
      r'$%s=\frac{1}{2}a(0.40)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (rows_y[4], sf(gcalc), MS2),
      r'$%s=\frac{1}{2}a(0.40)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (rows_y[4], sf(gcalc), MS2), '1M+1A'),
    P(1, 2, r'若球以較大的速率滾出架子，表中哪一行數據會改變？', r'If the ball rolls off the shelf at a higher speed, which row of data in the table would change?',
      r'只有水平位移 $x$ 一行（$y$ 不變） \quad 1A', r'Only the horizontal displacement $x$ row ($y$ is unchanged) \quad 1A', '1A')],
   fig_zh=tb_zh, fig_en=tb_en)

# ISQ7 難：飛機先後投下兩包物資
alt, vp = 180.0, 50.0
sep = fall(3.0) - fall(2.0)
tl = math.sqrt(2 * alt / G)
xl = vp * tl
sq(3, I,
   r'一架飛機在離地面 180 m 的高度以 50 %s 勻速水平飛行，先後相隔 1.0 s 投下兩包物資 X 和 Y（X 先投下）。' % MS + NAZ + GZ,
   r'An aeroplane flies horizontally with a uniform speed of 50 %s at a height of 180 m above the ground. It drops two packages X and Y 1.0 s apart (X first).' % MS + NAE + GE,
   [P(2, 3, r'解釋為何兩包物資在空中時一直在飛機的正下方。', r'Explain why both packages are always directly below the aeroplane while in the air.',
      r'物資離開飛機時有 50 %s 的水平速度，與飛機相同 \quad 1\\空中水平方向不受力，水平速度不變，所以水平位移與飛機相同 \quad 1' % MS,
      r'When released, each package has a horizontal velocity of 50 %s, the same as the aeroplane \quad 1\\No horizontal force acts, so its horizontal velocity is unchanged and its horizontal displacement equals that of the aeroplane \quad 1' % MS, '1+1'),
    P(2, 3, r'當 Y 已下落了 2.0 s，求 X 和 Y 之間的距離。', r'When Y has been falling for 2.0 s, find the distance between X and Y.',
      r'X 已下落 3.0 s：$\frac{1}{2}(9.81)(3.0^2-2.0^2)$ \quad 1M\\$=%s$ m（垂直相隔） \quad 1A' % sf(sep),
      r'X has been falling for 3.0 s: $\frac{1}{2}(9.81)(3.0^2-2.0^2)$ \quad 1M\\$=%s$ m (vertically apart) \quad 1A' % sf(sep), '1M+1A'),
    P(2, 3, r'求 X 着地點與其投下點的水平距離。', r'Find the horizontal distance between the landing point of X and the point where it was released.',
      r'$180=\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\$x=50\times%s=%s$ m \quad 1A' % (sf(tl), sf(tl), sf(xl)),
      r'$180=\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\$x=50\times%s=%s$ m \quad 1A' % (sf(tl), sf(tl), sf(xl)), '1M+1A')])

# ISQ8 易：兩球不同速率從同一長凳拋出
h, u1, u2 = 1.25, 3.0, 6.0
t = math.sqrt(2 * h / G)
sq(1, I,
   r'兩個球 X 和 Y 同時從 1.25 m 高的長凳邊緣被水平拋出，X 的速率為 3.0 %s，Y 的速率為 6.0 %s。' % (MS, MS) + NAZ + GZ,
   r'Two balls X and Y are projected horizontally at the same instant from the edge of a bench 1.25 m high. X has a speed of 3.0 %s and Y has a speed of 6.0 %s.' % (MS, MS) + NAE + GE,
   [P(2, 3, r'哪一個球先着地？解釋你的答案。', r'Which ball lands first? Explain your answer.',
      r'同時着地 \quad 1A\\兩者垂直初速都是零、加速度都是 $g$、下落高度相同 \quad 1',
      r'They land at the same time \quad 1A\\Both have zero initial vertical velocity, acceleration $g$ and the same height of fall \quad 1', '1A+1'),
    P(2, 3, r'求球在空中的時間。', r'Find the time the balls are in the air.',
      r'$1.25=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t),
      r'$1.25=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(t), '1M+1A'),
    P(1, 2, r'求兩球着地點之間的距離。', r'Find the distance between the landing points of the two balls.',
      r'$(6.0-3.0)\times%s=%s$ m \quad 1A' % (sf(t), sf(3.0 * t)),
      r'$(6.0-3.0)\times%s=%s$ m \quad 1A' % (sf(t), sf(3.0 * t)), '1A')])

# ISQ9 中：小車上的發射器
vc, vb = 0.80, 3.5
t = 2 * vb / G
dc = vc * t
fig_c2_zh = fig_cart_zh
fig_c2_en = fig_cart_en
sq(2, I,
   r'如下圖所示，一輛小車在水平路軌上以 0.80 %s 勻速向右行駛。車上的發射器把一個鋼球相對小車以 3.5 %s 垂直向上射出。' % (MS, MS) + NAZ + GZ,
   r'As shown below, a trolley moves to the right on a horizontal track with a uniform speed of 0.80 %s. A launcher on the trolley fires a steel ball vertically upwards at 3.5 %s relative to the trolley.' % (MS, MS) + NAE + GE,
   [P(2, 3, r'求鋼球在空中的時間，以及在這段時間內小車移動的距離。', r'Find the time the ball is in the air and the distance moved by the trolley during this time.',
      r'$t=\dfrac{2\times3.5}{9.81}=%s$ s \quad 1A\\距離 $=0.80\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(dc)),
      r'$t=\dfrac{2\times3.5}{9.81}=%s$ s \quad 1A\\distance $=0.80\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(dc)), '1A+1A'),
    P(1, 2, r'鋼球在空中期間的水平位移是多少？', r'What is the horizontal displacement of the ball while it is in the air?',
      r'%s m（與小車相同） \quad 1A' % sf(dc), r'%s m (same as the trolley) \quad 1A' % sf(dc), '1A'),
    P(2, 3, r'若路軌有摩擦，令小車在鋼球飛行期間減速，鋼球會落在發射器的前方還是後方？解釋你的答案。', r'If friction on the track makes the trolley slow down while the ball is in the air, will the ball land in front of or behind the launcher? Explain your answer.',
      r'前方 \quad 1A\\鋼球的水平速度保持 0.80 %s，小車速度減少，在相同時間內小車走的距離較短 \quad 1' % MS,
      r'In front \quad 1A\\The ball keeps a horizontal velocity of 0.80 %s, while the trolley slows down and covers a shorter distance in the same time \quad 1' % MS, '1A+1')],
   fig_zh=fig_c2_zh, fig_en=fig_c2_en)

# ISQ10 難：地球與月球
h, u, gm = 1.5, 4.0, 1.62
tE, tM = math.sqrt(2 * h / G), math.sqrt(2 * h / gm)
sq(3, I,
   r'一名太空人在月球上從 1.5 m 高處以 4.0 %s 水平拋出一塊石頭。月球表面的重力加速度為 1.62 %s，月球上沒有空氣。' % (MS, MS2) + GZ,
   r'An astronaut on the Moon throws a rock horizontally at 4.0 %s from a height of 1.5 m. The acceleration due to gravity on the Moon’s surface is 1.62 %s and there is no air on the Moon.' % (MS, MS2) + GE,
   [P(2, 3, r'求石頭在月球上的飛行時間及水平射程。', r'Find the time of flight and the horizontal range of the rock on the Moon.',
      r'$1.5=\frac{1}{2}(1.62)t^2$，$t=%s$ s \quad 1A\\射程 $=4.0\times%s=%s$ m \quad 1A' % (sf(tM), sf(tM), sf(u * tM)),
      r'$1.5=\frac{1}{2}(1.62)t^2$, $t=%s$ s \quad 1A\\range $=4.0\times%s=%s$ m \quad 1A' % (sf(tM), sf(tM), sf(u * tM)), '1A+1A'),
    P(2, 3, r'若在地球上以相同方式拋出（忽略空氣阻力），求水平射程。', r'If the rock were thrown in the same way on the Earth (neglecting air resistance), find the horizontal range.',
      r'$t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s \quad 1M\\射程 $=4.0\times%s=%s$ m \quad 1A' % (sf(tE), sf(tE), sf(u * tE)),
      r'$t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s \quad 1M\\range $=4.0\times%s=%s$ m \quad 1A' % (sf(tE), sf(tE), sf(u * tE)), '1M+1A'),
    P(2, 3, r'石頭在兩處着地時，速度的哪一個分量相同？解釋你的答案。', r'Which component of the velocity of the rock on landing is the same at both places? Explain your answer.',
      r'水平分量（4.0 %s） \quad 1A\\兩處水平方向都不受力，水平速度保持不變；重力只影響垂直分量 \quad 1' % MS,
      r'The horizontal component (4.0 %s) \quad 1A\\At both places no horizontal force acts, so the horizontal velocity is unchanged; gravity only affects the vertical component \quad 1' % MS, '1A+1')])

# ---- S（indep）----
u, t = 7.0, 0.50
s(1, I, 3, 4,
  r'一個球以 7.0 %s 的速度被水平拋出。' % MS + NAZ + GZ + '求拋出後 0.50 s 球相對拋出點的水平位移和垂直位移。',
  r'A ball is projected horizontally with a speed of 7.0 %s.' % MS + NAE + GE + ' Find the horizontal and vertical displacements of the ball from the point of projection 0.50 s after projection.',
  r'水平：$x=7.0\times0.50=%s$ m \quad 1A\\垂直：$y=\frac{1}{2}(9.81)(0.50)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(u * t, 2), sf(fall(t))),
  r'Horizontal: $x=7.0\times0.50=%s$ m \quad 1A\\Vertical: $y=\frac{1}{2}(9.81)(0.50)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(u * t, 2), sf(fall(t))))

h = 0.76
t = math.sqrt(2 * h / G)
s(1, I, 2, 3,
  r'一枚硬幣被水平撥離 0.76 m 高的書桌，同一時間另一枚硬幣從同一高度由靜止落下。' + NAZ + GZ + '求兩枚硬幣各需多少時間着地。',
  r'A coin is flicked horizontally off a desk 0.76 m high, and at the same instant another coin drops from rest from the same height.' + NAE + GE + ' Find the time taken by each coin to reach the floor.',
  r'$0.76=\frac{1}{2}(9.81)t^2$ \quad 1M\\兩枚都需 $t=%s$ s \quad 1A' % sf(t),
  r'$0.76=\frac{1}{2}(9.81)t^2$ \quad 1M\\Both take $t=%s$ s \quad 1A' % sf(t))

h, R = 2.0, 3.2
t = math.sqrt(2 * h / G)
s(2, I, 3, 4,
  r'一個球從 2.0 m 高處被水平拋出，落地點與拋出點的水平距離為 3.2 m。' + NAZ + GZ + '求球被拋出時的速率。',
  r'A ball is projected horizontally from a height of 2.0 m and lands 3.2 m horizontally from the point of projection.' + NAE + GE + ' Find the speed at which the ball was projected.',
  r'時間由垂直方向求：$2.0=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{3.2}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(R / t), MS),
  r'Time from the vertical motion: $2.0=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{3.2}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(R / t), MS))

vb, vs = 4.5, 1.5
t = 2 * vb / G
s(2, I, 2, 3,
  r'一名少年站在以 1.5 %s 勻速前進的滑板上，把一個球相對自己以 4.5 %s 垂直向上拋出，並在同一高度接回。' % (MS, MS) + NAZ + GZ + '求球在空中期間滑板前進的距離。',
  r'A boy standing on a skateboard moving forward at a uniform 1.5 %s throws a ball vertically upwards at 4.5 %s relative to himself and catches it at the same height.' % (MS, MS) + NAE + GE + ' Find the distance moved by the skateboard while the ball is in the air.',
  r'$t=\dfrac{2\times4.5}{9.81}=%s$ s \quad 1M\\距離 $=1.5\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(vs * t)),
  r'$t=\dfrac{2\times4.5}{9.81}=%s$ s \quad 1M\\distance $=1.5\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(vs * t)))

alt, v = 245.0, 55.0
t = math.sqrt(2 * alt / G)
s(2, I, 3, 4,
  r'一架救援直升機在離海面 245 m 的高度以 55 %s 勻速水平飛行，要把救生圈投到海面上的一點 X。' % MS + NAZ + GZ + '直升機應在離 X 多遠的水平距離處投下救生圈？',
  r'A rescue helicopter flies horizontally with a uniform speed of 55 %s at a height of 245 m above the sea. It is to drop a life buoy onto a point X on the sea.' % MS + NAE + GE + ' At what horizontal distance from X should the helicopter release the buoy?',
  r'$245=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\水平距離 $=55\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(v * t)),
  r'$245=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\horizontal distance $=55\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(v * t)))

h, lag = 20.0, 0.40
tA = math.sqrt(2 * h / G)
yB = fall(tA - lag)
s(3, I, 3, 4,
  r'球 A 從 20 m 高處由靜止釋放。0.40 s 後，球 B 從同一高度被水平拋出。' + NAZ + GZ + '當 A 着地時，B 離地面多高？',
  r'Ball A is released from rest at a height of 20 m. 0.40 s later, ball B is projected horizontally from the same height.' + NAE + GE + ' How high above the ground is B when A reaches the ground?',
  r'A 着地需時 $t_A=\sqrt{\dfrac{2(20)}{9.81}}=%s$ s \quad 1A\\B 已下落 $%s-0.40=%s$ s：$\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\B 離地 $20-%s=%s$ m \quad 1A' % (sf(tA), sf(tA), sf(tA - lag), sf(tA - lag), sf(yB), sf(yB), sf(h - yB)),
  r'Time for A to land $t_A=\sqrt{\dfrac{2(20)}{9.81}}=%s$ s \quad 1A\\B has fallen for $%s-0.40=%s$ s: $\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1M\\B is $20-%s=%s$ m above the ground \quad 1A' % (sf(tA), sf(tA), sf(tA - lag), sf(tA - lag), sf(yB), sf(yB), sf(h - yB)))

u, t1, t2 = 4.0, 0.30, 0.50
dyv = fall(t2) - fall(t1)
s(3, I, 3, 4,
  r'一個球以 4.0 %s 的速度從高處被水平拋出。' % MS + NAZ + GZ + '求在拋出後 0.30 s 至 0.50 s 這段時間內，球的水平位移和垂直位移。',
  r'A ball is projected horizontally from a height with a speed of 4.0 %s.' % MS + NAE + GE + ' Find the horizontal and vertical displacements of the ball between 0.30 s and 0.50 s after projection.',
  r'水平：$4.0\times(0.50-0.30)=%s$ m \quad 1A\\垂直：$\frac{1}{2}(9.81)(0.50^2-0.30^2)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(u * 0.2, 2), sf(dyv)),
  r'Horizontal: $4.0\times(0.50-0.30)=%s$ m \quad 1A\\Vertical: $\frac{1}{2}(9.81)(0.50^2-0.30^2)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(u * 0.2, 2), sf(dyv)))

# =====================================================================
# 課題 traj：軌跡及圖像
# =====================================================================
T_ = 'traj'
up = lambda f: curve(f, 0, 1)

# T1 易：平拋 v_x–t
mcfig(1, T_,
      r'一個球從高處被水平拋出。' + NAZ + '下列哪一幅線圖最能顯示球的速度的水平分量 $v_x$ 如何隨時間 $t$ 變化？',
      r'A ball is projected horizontally from a height.' + NAE + ' Which graph best shows how the horizontal component of velocity $v_x$ of the ball varies with time $t$?',
      [[(0, 0.6), (1, 0.6)]], [[[(0, 0), (1, 0.9)]], [[(0, 0.9), (1, 0.1)]], [up(lambda x: 0.3 + 0.6 * x * x)]], 'B',
      r'水平方向不受力，$v_x$ 保持不變，是一條水平線（$v_x$ 等於初速，不是零）。{w0}：是垂直分量的線圖；{w1}：誤以為水平速度逐漸減小；{w2}：誤以為水平速度增加。',
      r'No horizontal force acts, so $v_x$ stays constant: a horizontal line ($v_x$ equals the initial speed, not zero). {w0}: this is the graph of the vertical component; {w1}: the horizontal velocity is wrongly thought to decrease; {w2}: the horizontal velocity is wrongly thought to increase.',
      lambda p: g4(p, '$v_x$'))

# T2 易：平拋 v_y–t（向下為正）
mcfig(1, T_,
      r'一個球從高處被水平拋出。取\textbf{向下}為正，' + NAZ + '下列哪一幅線圖最能顯示球的速度的垂直分量 $v_y$ 如何隨時間 $t$ 變化？',
      r'A ball is projected horizontally from a height. Taking \textbf{downward} as positive and neglecting air resistance, which graph best shows how the vertical component of velocity $v_y$ of the ball varies with time $t$?',
      [[(0, 0), (1, 0.9)]], [[[(0, 0.6), (1, 0.6)]], [up(lambda x: 0.9 * x * x)], [[(0, 0.35), (1, 0.95)]]], 'D',
      r'垂直初速為零，$v_y=gt$，是一條通過原點、斜率為 $g$ 的直線。{w0}：是水平分量；{w1}：是垂直位移–時間圖的形狀；{w2}：平拋的垂直初速是零，線不會有正截距。',
      r'The initial vertical velocity is zero and $v_y=gt$: a straight line through the origin with slope $g$. {w0}: this is the horizontal component; {w1}: this is the shape of the vertical displacement–time graph; {w2}: the initial vertical velocity of a horizontal projection is zero, so there is no positive intercept.',
      lambda p: g4(p, '$v_y$'))


# T3 易：平拋路徑形狀（p4）
def _ledge(path):
    b = r'\draw[thick] (0,-0.25) -- (0.25,-0.25) -- (0.25,-2.25); \draw[thick] (0.25,-2.25) -- (2.6,-2.25);'
    b += r'\fill (0.25,-0.25) circle (0.07);'
    return b + poly(path, 'thick')


L0 = 2.2
pc = _ledge(curve(lambda x: -0.25 - 2.0 * ((x - 0.25) / L0) ** 2, 0.25, 0.25 + L0))
pw1 = _ledge([(0.25, -0.25), (2.45, -2.25)])
pw2 = _ledge([(0.25, -0.25), (1.7, -0.25), (1.7, -2.25)])
pw3 = _ledge(curve(lambda x: -0.25 - 2.0 * math.sqrt((x - 0.25) / L0), 0.25, 0.25 + L0))
mcfig(1, T_,
      r'一個球從桌面邊緣水平滾出，然後落在地上。' + NAZ + '下列哪一幅圖最能顯示球在空中的路徑？',
      r'A ball rolls horizontally off the edge of a table and lands on the floor.' + NAE + ' Which diagram best shows the path of the ball in the air?',
      pc, [pw1, pw2, pw3], 'A',
      r'水平位移 $x=ut$，垂直位移 $y=\frac{1}{2}gt^2$，所以 $y\propto x^2$，路徑是拋物線：起初接近水平，然後愈來愈陡。{w0}：是直線，表示垂直速度不變；{w1}：誤以為球先水平走一段才落下（卡通式想法）；{w2}：曲線起初最陡，與 $y\propto x^2$ 相反。',
      r'Horizontal displacement $x=ut$ and vertical displacement $y=\frac{1}{2}gt^2$, so $y\propto x^2$ and the path is a parabola: almost horizontal at first and then steeper and steeper. {w0}: a straight line means a constant vertical velocity; {w1}: the ball does not travel horizontally first and then drop (a cartoon idea); {w2}: this curve is steepest at the start, the opposite of $y\propto x^2$.',
      p4)

# T4 中：斜拋 v_y–t（向上為正）
mcfig(2, T_,
      r'一個球從地面以某角度向上斜拋，最後落回地面。取\textbf{向上}為正，' + NAZ + '下列哪一幅線圖最能顯示球的速度的垂直分量 $v_y$ 如何隨時間 $t$ 變化？',
      r'A ball is projected from the ground at an angle above the horizontal and lands back on the ground. Taking \textbf{upward} as positive and neglecting air resistance, which graph best shows how the vertical component of velocity $v_y$ varies with time $t$?',
      [[(0, 0.8), (1, -0.8)]], [[[(0, 0.8), (0.5, 0), (1, 0.8)]], [[(0, 0.8), (1, 0.8)]], [[(0, 0.8), (0.5, 0), (1, 0)]]], 'C',
      r'加速度恆為 $-g$，$v_y$ 由 $+u\sin\theta$ 均勻減少，在最高點為零，然後變為負值，落地時為 $-u\sin\theta$；整條線是斜率 $-g$ 的直線。{w0}：是 $v_y$ 大小（沒有考慮方向）；{w1}：是水平分量的形狀；{w2}：誤以為球到達最高點後垂直速度保持為零。',
      r'The acceleration is always $-g$, so $v_y$ decreases uniformly from $+u\sin\theta$ to zero at the top, then becomes negative, reaching $-u\sin\theta$ on landing: one straight line of slope $-g$. {w0}: this is the magnitude of $v_y$ (direction ignored); {w1}: this is the shape for the horizontal component; {w2}: the vertical velocity does not stay zero after the top.',
      lambda p: g4(p, '$v_y$', mid=True))

# T5 難：斜拋 速率–時間
spd = lambda x: math.sqrt(0.25 + 0.55 * (1 - 2 * x) ** 2)
mcfig(3, T_,
      r'一個球從地面以某角度向上斜拋，最後落回地面。' + NAZ + '下列哪一幅線圖最能顯示球的\\textbf{速率} $v$ 如何隨時間 $t$ 變化？',
      r'A ball is projected from the ground at an angle above the horizontal and lands back on the ground.' + NAE + r' Which graph best shows how the \textbf{speed} $v$ of the ball varies with time $t$?',
      [up(spd)], [[[(0, 0.89), (0.5, 0), (1, 0.89)]], [[(0, 0.6), (1, 0.6)]], [up(lambda x: 0.89 * (1 - 2 * x) ** 2)]], 'D',
      r'$v=\sqrt{v_x^2+v_y^2}$，$v_x$ 不變，$v_y$ 由正值均勻變為負值。速率先減少，在最高點最小（等於 $v_x$，不是零），然後增加，落地時回復初速率；曲線兩邊對稱。{w0}、{w2}：誤以為最高點速率為零（只有垂直上拋才會）；{w1}：是水平分量。',
      r'$v=\sqrt{v_x^2+v_y^2}$ with $v_x$ constant and $v_y$ changing uniformly from positive to negative. The speed first decreases to a minimum at the top (equal to $v_x$, not zero), then increases back to the initial speed on landing; the curve is symmetric. {w0}, {w2}: the speed at the top is wrongly taken as zero (true only for vertical projection); {w1}: this is the horizontal component.',
      lambda p: g4(p, '$v$'))

# T6 中：斜拋 垂直位移–時間
mcfig(2, T_,
      r'一個球從地面以某角度向上斜拋，最後落回地面。取\textbf{向上}為正，' + NAZ + '下列哪一幅線圖最能顯示球離地面的高度 $y$ 如何隨時間 $t$ 變化？',
      r'A ball is projected from the ground at an angle above the horizontal and lands back on the ground. Taking \textbf{upward} as positive and neglecting air resistance, which graph best shows how the height $y$ of the ball above the ground varies with time $t$?',
      [up(lambda x: 3.4 * x * (1 - x))], [[[(0, 0), (0.5, 0.85), (1, 0)]], [[(0, 0), (1, 0.85)]], [up(lambda x: 0.85 * x * x)]], 'A',
      r'$y=(u\sin\theta)t-\frac{1}{2}gt^2$，是開口向下的拋物線；斜率（垂直速度）在開始時最大，在最高點為零，然後變為負。{w0}：直線表示垂直速度大小不變，在最高點突然反向；{w1}：是水平位移–時間圖；{w2}：是由靜止開始加速的形狀。',
      r'$y=(u\sin\theta)t-\frac{1}{2}gt^2$, a parabola opening downwards; the slope (vertical velocity) is greatest at the start, zero at the top and then negative. {w0}: straight lines would mean a constant vertical speed that suddenly reverses at the top; {w1}: this is the horizontal displacement–time graph; {w2}: this is the shape for accelerating from rest.',
      lambda p: g4(p, '$y$'))

# T7 易：斜拋 水平位移–時間
mcfig(1, T_,
      r'一個球從地面以某角度向上斜拋。' + NAZ + '下列哪一幅線圖最能顯示球的水平位移 $x$ 如何隨時間 $t$ 變化？',
      r'A ball is projected from the ground at an angle above the horizontal.' + NAE + ' Which graph best shows how the horizontal displacement $x$ of the ball varies with time $t$?',
      [[(0, 0), (1, 0.85)]], [[up(lambda x: 3.4 * x * (1 - x))], [[(0, 0.6), (1, 0.6)]], [up(lambda x: 0.85 * x * x)]], 'B',
      r'水平速度不變，$x=(u\cos\theta)t$，是通過原點的直線。{w0}：是高度–時間圖；{w1}：表示球的水平位置不變；{w2}：表示水平方向在加速。',
      r'The horizontal velocity is constant, so $x=(u\cos\theta)t$, a straight line through the origin. {w0}: this is the height–time graph; {w1}: this means the horizontal position does not change; {w2}: this means horizontal acceleration.',
      lambda p: g4(p, '$x$'))

# T8 中：斜拋 a–t（向上為正）
mcfig(2, T_,
      r'一個球被向上斜拋。取\textbf{向上}為正，' + NAZ + '下列哪一幅線圖最能顯示球的加速度 $a$ 在飛行期間如何隨時間 $t$ 變化？',
      r'A ball is projected upwards at an angle. Taking \textbf{upward} as positive and neglecting air resistance, which graph best shows how the acceleration $a$ of the ball varies with time $t$ during the flight?',
      [[(0, -0.6), (1, -0.6)]], [[[(0, 0.6), (1, 0.6)]], [[(0, 0.7), (1, -0.7)]], [[(0, -0.6), (0.5, 0), (1, -0.6)]]], 'C',
      r'飛行期間唯一的力是重力，加速度恆為 $g$ 向下；取向上為正，$a=-9.81$ %s，是時間軸下方的水平線。{w0}：方向錯了；{w1}：是 $v_y$–$t$ 圖；{w2}：誤以為在最高點加速度為零。' % MS2,
      r'The only force during the flight is the weight, so the acceleration is always $g$ downwards; with upward positive $a=-9.81$ %s, a horizontal line below the time axis. {w0}: wrong direction; {w1}: this is the $v_y$–$t$ graph; {w2}: the acceleration is wrongly taken to be zero at the top.' % MS2,
      lambda p: g4(p, '$a$', mid=True))

# T9 中：頻閃照片求水平速度
sqm, Tf = 0.04, 0.10
ptsT9 = [(0.04 + 0.12 * i, 0.02 + fall(i * Tf)) for i in range(5)]
uT9 = 0.12 / Tf
mc(2, T_,
   r'下圖是一個被水平拋出的球的頻閃照片。閃光燈每隔 0.10 s 閃光一次，方格每小格代表 4.0 cm。' + NAZ + '球的水平速度是多少？',
   r'The figure shows a stroboscopic photograph of a ball projected horizontally. The lamp flashes every 0.10 s and each small square represents 4.0 cm.' + NAE + ' What is the horizontal velocity of the ball?',
   sf(uT9, 2) + ' ' + MS, ['0.12 ' + MS, '3.0 ' + MS, '0.012 ' + MS], 'A',
   r'相鄰影像水平相隔 3 格 $=3\times4.0=12$ cm $=0.12$ m，所以 $u=\dfrac{0.12}{0.10}=%s$ %s。{w0}：只計了距離，沒有除以時間；{w1}：把格數當作速度；{w2}：把距離乘以時間。' % (sf(uT9, 2), MS),
   r'Successive images are 3 squares $=3\times4.0=12$ cm $=0.12$ m apart horizontally, so $u=\dfrac{0.12}{0.10}=%s$ %s. {w0}: distance not divided by time; {w1}: the number of squares is taken as the speed; {w2}: distance multiplied by time.' % (sf(uT9, 2), MS),
   fig=strobe([ptsT9], sqm, 15, 21, cell=0.26, scale='4.0 cm'))

# T10 中：由頻閃數據求 g（用 y = ½gt²）
Tf = 0.050
yv = [fall(i * Tf) * 1000 for i in range(5)]
yl = ['0'] + [dp(v, 1) for v in yv[1:]]
t5 = 4 * Tf
gT10 = 2 * float(yl[4]) / 1000 / t5 ** 2
tb_zh = table([('影像', ['1', '2', '3', '4', '5']), ('下落距離 / mm', yl)], hw=2.7, cw=1.2)
tb_en = table([('image', ['1', '2', '3', '4', '5']), ('distance fallen / mm', yl)], hw=3.4, cw=1.2)
mc(2, T_,
   r'一名學生分析一個平拋球的頻閃照片，相鄰兩次閃光相隔 0.050 s。他量度每個影像與第 1 個影像（拋出的一刻）的垂直距離，結果如下表。利用第 5 個影像的數據，求得的重力加速度是多少？',
   r'A student analyses a stroboscopic photograph of a horizontally projected ball. Successive flashes are 0.050 s apart. He measures the vertical distance of each image from the 1st image (at the moment of projection), as shown in the table. Using the data of the 5th image, what is the acceleration due to gravity obtained?',
   sf(gT10) + ' ' + MS2, [sf(gT10 / 2) + ' ' + MS2, sf(2 * float(yl[4]) / 1000 / (5 * Tf) ** 2) + ' ' + MS2, sf(gT10 / 10) + ' ' + MS2], 'D',
   r'垂直方向由靜止開始勻加速：$y=\frac{1}{2}gt^2$。第 1 至第 5 個影像之間有 4 個時距，$t=4\times0.050=0.20$ s。$%s\times10^{-3}=\frac{1}{2}g(0.20)^2$，$g=%s$ %s。{w0}：漏了 $\frac{1}{2}$（用了 $y=gt^2$）；{w1}：把 5 個影像當作 5 個時距（$t=0.25$ s）；{w2}：mm 換算成 m 時錯了 10 倍。' % (yl[4], sf(gT10), MS2),
   r'The vertical motion is uniformly accelerated from rest: $y=\frac{1}{2}gt^2$. There are 4 intervals between the 1st and the 5th images, so $t=4\times0.050=0.20$ s. $%s\times10^{-3}=\frac{1}{2}g(0.20)^2$, $g=%s$ %s. {w0}: the $\frac{1}{2}$ is omitted ($y=gt^2$ used); {w1}: 5 images are taken as 5 intervals ($t=0.25$ s); {w2}: a factor of 10 error in converting mm to m.' % (yl[4], sf(gT10), MS2),
   fig_zh=tb_zh, fig_en=tb_en)
assert sf(gT10) == '9.81'

# T11 易：頻閃照片哪一特徵顯示水平勻速
mc(1, T_,
   r'在一個平拋球的頻閃照片中，閃光燈以固定時距閃光。照片的哪一項特徵顯示球的水平速度保持不變？',
   r'In a stroboscopic photograph of a horizontally projected ball, the lamp flashes at regular time intervals. Which feature of the photograph shows that the horizontal velocity of the ball is constant?',
   ('相鄰影像之間的水平距離相等', 'The horizontal distances between successive images are equal.'),
   [('相鄰影像之間的垂直距離相等', 'The vertical distances between successive images are equal.'),
    ('相鄰影像之間的直線距離相等', 'The straight-line distances between successive images are equal.'),
    ('所有影像排成一條直線', 'All the images lie on a straight line.')], 'B',
   r'時距相等而水平距離相等，表示水平速度不變。{w0}：垂直距離其實逐漸增加；{w1}：直線距離也逐漸增加，因為速率增加；{w2}：影像排成拋物線，不是直線。',
   r'Equal horizontal distances in equal time intervals mean a constant horizontal velocity. {w0}: the vertical distances actually increase; {w1}: the straight-line distances also increase as the speed increases; {w2}: the images lie on a parabola, not a straight line.')


# T12 中：哪一幅頻閃圖樣正確（p4）
def _sb(xs, ys):
    return dots([(0.2 + x, -0.2 - y) for x, y in zip(xs, ys)], 0.08)


xe = [0.5 * i for i in range(5)]
yq = [1.9 * (i / 4) ** 2 for i in range(5)]
pc12 = _sb(xe, yq)
pw12a = _sb(xe, [0.475 * i for i in range(5)])
pw12b = _sb([0.2 * i + 0.075 * i * i for i in range(5)], yq)
pw12c = _sb(xe, [1.9 * math.sqrt(i / 4) for i in range(5)])
mcfig(2, T_,
      r'一個球從高處被水平拋出，閃光燈以固定時距閃光。' + NAZ + '下列哪一幅圖最能顯示球的頻閃照片？（第一個影像在左上角。）',
      r'A ball is projected horizontally from a height and a lamp flashes at regular time intervals.' + NAE + ' Which diagram best shows the stroboscopic photograph of the ball? (The first image is at the top left.)',
      pc12, [pw12a, pw12b, pw12c], 'C',
      r'水平方向勻速：相鄰影像水平距離相等；垂直方向由靜止加速：垂直距離逐漸增加（$1:3:5:7$）。{w0}：垂直距離相等，表示垂直速度不變；{w1}：水平距離逐漸增加，表示水平方向有加速度；{w2}：垂直距離逐漸減少，表示垂直方向在減速。',
      r'Uniform horizontal motion: equal horizontal gaps; vertical motion accelerating from rest: increasing vertical gaps ($1:3:5:7$). {w0}: equal vertical gaps mean a constant vertical velocity; {w1}: increasing horizontal gaps mean horizontal acceleration; {w2}: decreasing vertical gaps mean vertical deceleration.',
      p4)

# T13 中：軌跡通過某點求 u
X13, Y13 = 2.0, 1.0
t13 = math.sqrt(2 * Y13 / G)
u13 = X13 / t13
mc(2, T_,
   r'一個球從 O 點被水平拋出，其軌跡通過 O 點水平方向 2.0 m、垂直下方 1.0 m 的一點。' + NAZ + GZ + '球被拋出時的速率是多少？',
   r'A ball is projected horizontally from point O, and its path passes through a point 2.0 m horizontally from O and 1.0 m vertically below O.' + NAE + GE + ' What is the speed at which the ball was projected?',
   sf(u13) + ' ' + MS, [sf(X13 * G / Y13) + ' ' + MS, sf(X13 / math.sqrt(Y13 / G)) + ' ' + MS, sf(u13 / 2) + ' ' + MS], 'A',
   r'$1.0=\frac{1}{2}(9.81)t^2$，$t=%s$ s；$u=\dfrac{2.0}{%s}=%s$ %s。{w0}：誤用 $y=gt$ 求時間；{w1}：漏了 $\frac{1}{2}$（用了 $y=gt^2$）；{w2}：誤把 $\frac{1}{2}$ 用於水平方向。' % (sf(t13), sf(t13), sf(u13), MS),
   r'$1.0=\frac{1}{2}(9.81)t^2$, $t=%s$ s; $u=\dfrac{2.0}{%s}=%s$ %s. {w0}: $y=gt$ wrongly used for the time; {w1}: the $\frac{1}{2}$ is omitted ($y=gt^2$ used); {w2}: the $\frac{1}{2}$ is wrongly applied to the horizontal motion.' % (sf(t13), sf(t13), sf(u13), MS))

# T14 中：y ∝ x²
y1, x1, x2 = 0.20, 0.50, 1.50
y2 = y1 * (x2 / x1) ** 2
mc(2, T_,
   r'一個球從高處被水平拋出。當球的水平位移為 0.50 m 時，它已下落了 0.20 m。' + NAZ + '當球的水平位移為 1.50 m 時，它共下落了多少？（假設球仍未着地。）',
   r'A ball is projected horizontally from a height. When its horizontal displacement is 0.50 m, it has fallen 0.20 m.' + NAE + ' How far has it fallen in total when its horizontal displacement is 1.50 m? (Assume the ball has not yet landed.)',
   sf(y2) + ' m', [sf(y1 * x2 / x1) + ' m', sf(y1 * (x2 / x1) ** 3) + ' m', sf(y1 * ((x2 - x1) / x1) ** 2) + ' m'], 'B',
   r'$x=ut\propto t$，$y=\frac{1}{2}gt^2\propto t^2$，所以 $y\propto x^2$：$y=0.20\times\left(\dfrac{1.50}{0.50}\right)^2=%s$ m。{w0}：誤以為 $y\propto x$；{w1}：誤以為 $y\propto x^3$；{w2}：用了水平位移的差 1.00 m 計算。' % sf(y2),
   r'$x=ut\propto t$ and $y=\frac{1}{2}gt^2\propto t^2$, so $y\propto x^2$: $y=0.20\times\left(\dfrac{1.50}{0.50}\right)^2=%s$ m. {w0}: $y\propto x$ wrongly assumed; {w1}: $y\propto x^3$ wrongly assumed; {w2}: the difference in horizontal displacement, 1.00 m, is used.' % sf(y2))

# T15 難：y–x² 線圖的斜率求 u
k = 0.40 / 0.80
u15 = math.sqrt(G / (2 * k))
fig15 = graph(r'$x^2$ / m$^2$', r'$y$ / m', 4.2, 2.6, 1.0, 0.5,
              lines=[([(0, 0), (1.0, 0.5)], 'very thick')], marks=[(0.80, 0.40, '0.80', '0.40')])
mc(3, T_,
   r'一個球從 O 點被水平拋出。$x$ 和 $y$ 分別是球離 O 點的水平距離和垂直下落距離。下圖顯示 $y$ 與 $x^2$ 的關係線圖。' + NAZ + GZ + '球被拋出時的速率是多少？',
   r'A ball is projected horizontally from point O. $x$ and $y$ are the horizontal distance and the vertical distance fallen from O respectively. The graph shows $y$ against $x^2$.' + NAE + GE + ' What is the speed at which the ball was projected?',
   sf(u15) + ' ' + MS, [sf(math.sqrt(G * k / 2)) + ' ' + MS, sf(math.sqrt(G / k)) + ' ' + MS, sf(G / (2 * k)) + ' ' + MS], 'D',
   r'$t=\dfrac{x}{u}$，$y=\frac{1}{2}g\left(\dfrac{x}{u}\right)^2=\dfrac{g}{2u^2}x^2$。斜率 $=\dfrac{0.40}{0.80}=0.50$ m$^{-1}=\dfrac{g}{2u^2}$，$u=\sqrt{\dfrac{9.81}{2(0.50)}}=%s$ %s。{w0}：把斜率放錯位置；{w1}：漏了 2；{w2}：忘記開方。' % (sf(u15), MS),
   r'$t=\dfrac{x}{u}$ and $y=\frac{1}{2}g\left(\dfrac{x}{u}\right)^2=\dfrac{g}{2u^2}x^2$. Slope $=\dfrac{0.40}{0.80}=0.50$ m$^{-1}=\dfrac{g}{2u^2}$, so $u=\sqrt{\dfrac{9.81}{2(0.50)}}=%s$ %s. {w0}: the slope is put in the wrong place; {w1}: the factor 2 is omitted; {w2}: the square root is not taken.' % (sf(u15), MS),
   fig=fig15)

# T16 中：射程–速率線圖求桌高
h16 = 0.80
t16 = math.sqrt(2 * h16 / G)
R4 = sf(4.0 * t16)
sl = float(R4) / 4.0
hh = 0.5 * G * sl ** 2
fig16 = graph(r'$u$ / %s' % MS, r'$R$ / m', 4.4, 2.6, 5.0, 2.0,
              lines=[([(0, 0), (5.0, 5.0 * t16)], 'very thick')], marks=[(4.0, 4.0 * t16, '4.0', R4)])
mc(2, T_,
   r'一名學生從同一張桌的邊緣以不同速率 $u$ 把一個球水平射出，並量度水平射程 $R$，得出下圖所示的線圖。' + NAZ + GZ + '桌面離地面的高度約是多少？',
   r'A student fires a ball horizontally from the edge of the same table at different speeds $u$ and measures the horizontal range $R$. The graph obtained is shown.' + NAE + GE + ' What is the approximate height of the table top above the floor?',
   sf(hh, 2) + ' m', [sf(sl, 2) + ' m', sf(0.5 * G * sl, 2) + ' m', sf(float(R4), 2) + ' m'], 'C',
   r'$R=ut$，斜率 $=t=\dfrac{%s}{4.0}=%s$ s。$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(%s)^2=%s$ m。{w0}：把斜率（時間）當作高度；{w1}：用了 $h=\frac{1}{2}gt$；{w2}：把射程讀數當作高度。' % (R4, sf(sl), sf(sl), sf(hh, 2)),
   r'$R=ut$, so the slope $=t=\dfrac{%s}{4.0}=%s$ s. $h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(%s)^2=%s$ m. {w0}: the slope (time) is taken as the height; {w1}: $h=\frac{1}{2}gt$ is used; {w2}: the range reading is taken as the height.' % (R4, sf(sl), sf(sl), sf(hh, 2)),
   fig=fig16)

# T17 中：v_y–t 線圖面積求高度
t17 = 0.60
v17 = G * t17
fig17 = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.0, 2.4, 0.8, 7.5,
              lines=[([(0, 0), (t17, v17)], 'very thick')], marks=[(t17, v17, '0.60', sf(v17))])
mc(2, T_,
   r'一個球從懸崖頂被水平拋出，0.60 s 後落到崖底的地面。下圖顯示球的速度的垂直分量 $v_y$（向下為正）隨時間 $t$ 的變化。' + NAZ + '懸崖的高度是多少？',
   r'A ball is projected horizontally from the top of a cliff and lands on the ground at the foot of the cliff 0.60 s later. The graph shows how the vertical component of its velocity $v_y$ (downward positive) varies with time $t$.' + NAE + ' What is the height of the cliff?',
   sf(0.5 * v17 * t17) + ' m', [sf(v17 * t17) + ' m', sf(v17) + ' m', sf(0.25 * v17 * t17) + ' m'], 'A',
   r'垂直位移 = $v_y$–$t$ 線圖下的面積 $=\frac{1}{2}(0.60)(%s)=%s$ m。{w0}：漏了三角形面積的 $\frac{1}{2}$；{w1}：把速度讀數當作高度；{w2}：多除了一次 2。' % (sf(v17), sf(0.5 * v17 * t17)),
   r'Vertical displacement = area under the $v_y$–$t$ graph $=\frac{1}{2}(0.60)(%s)=%s$ m. {w0}: the $\frac{1}{2}$ of the triangle is omitted; {w1}: the velocity reading is taken as the height; {w2}: divided by 2 once too often.' % (sf(v17), sf(0.5 * v17 * t17)),
   fig=fig17)

# T18 中：v_x、v_y 兩線圖求射程
ux, t18 = 3.5, 0.80
vy18 = G * t18
ga = graph(r'$t$ / s', r'$v_x$ / %s' % MS, 3.6, 2.2, 1.0, 9.0,
           lines=[([(0, ux), (t18, ux)], 'very thick')], marks=[(t18, ux, '0.80', '3.5')])
gb = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 3.6, 2.2, 1.0, 9.0,
           lines=[([(0, 0), (t18, vy18)], 'very thick')], marks=[(t18, vy18, '0.80', sf(vy18))])
area_y = 0.5 * t18 * vy18
mc(2, T_,
   r'一個球從高處被水平拋出，0.80 s 後着地。下圖顯示球的速度的水平分量 $v_x$ 及垂直分量 $v_y$（向下為正）隨時間 $t$ 的變化。' + NAZ + '球的水平射程是多少？',
   r'A ball is projected horizontally from a height and lands 0.80 s later. The graphs show how the horizontal component $v_x$ and the vertical component $v_y$ (downward positive) of its velocity vary with time $t$.' + NAE + ' What is the horizontal range of the ball?',
   sf(ux * t18, 2) + ' m', [sf(area_y, 2) + ' m', sf(ux * t18 / 2, 2) + ' m', sf(ux * t18 + area_y, 2) + ' m'], 'B',
   r'水平射程 = $v_x$–$t$ 線圖下的面積 $=3.5\times0.80=%s$ m。{w0}：是 $v_y$–$t$ 線圖的面積，即下落高度；{w1}：誤把長方形當作三角形；{w2}：把兩個面積相加。' % sf(ux * t18, 2),
   r'Horizontal range = area under the $v_x$–$t$ graph $=3.5\times0.80=%s$ m. {w0}: this is the area under the $v_y$–$t$ graph, i.e. the height fallen; {w1}: the rectangle is treated as a triangle; {w2}: the two areas are added.' % sf(ux * t18, 2),
   fig=two_graphs(ga, gb))

# T19 中：斜拋 v_y–t 線圖求最大高度
uy = 12.0
tt = uy / G
ttl = float(sf(tt))  # 圖中標示的數值
H19 = 0.5 * uy * ttl
fig19 = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.6, 1.5, 2.8, 14.0, ymin=-14.0,
              lines=[([(0, uy), (2 * tt, -uy)], 'very thick')],
              marks=[(0, uy, None, '12.0'), (2 * tt, -uy, sf(2 * tt), '$-12.0$')],
              xticks=[(tt, sf(tt))])
mc(2, T_,
   r'一個球從地面被向上斜拋，最後落回地面。下圖顯示球的速度的垂直分量 $v_y$（向上為正）隨時間 $t$ 的變化。' + NAZ + '球離地面的最大高度是多少？',
   r'A ball is projected upwards at an angle from the ground and lands back on the ground. The graph shows how the vertical component of its velocity $v_y$ (upward positive) varies with time $t$.' + NAE + ' What is the maximum height of the ball above the ground?',
   sf(H19) + ' m', [sf(uy * ttl) + ' m', '0', sf(uy * float(sf(2 * tt))) + ' m'], 'D',
   r'最高點時 $v_y=0$（$t=%s$ s）。最大高度 = 首段三角形面積 $=\frac{1}{2}(%s)(12.0)=%s$ m。{w0}：漏了 $\frac{1}{2}$；{w1}：是整段時間的淨垂直位移（球回到地面）；{w2}：用了整段飛行時間乘以 12.0。' % (sf(tt), sf(tt), sf(H19)),
   r'At the top $v_y=0$ ($t=%s$ s). Maximum height = area of the first triangle $=\frac{1}{2}(%s)(12.0)=%s$ m. {w0}: the $\frac{1}{2}$ is omitted; {w1}: this is the net vertical displacement for the whole flight (the ball returns to the ground); {w2}: the whole time of flight is multiplied by 12.0.' % (sf(tt), sf(tt), sf(H19)),
   fig=fig19)

# T20 難：由 v_x、v_y 線圖求初速及角度
vx0, vy0 = 8.0, 6.0
t20 = 2 * vy0 / G
u20 = math.hypot(vx0, vy0)
th = math.degrees(math.atan2(vy0, vx0))
ga = graph(r'$t$ / s', r'$v_x$ / %s' % MS, 3.6, 1.3, 1.5, 10.0,
           lines=[([(0, vx0), (t20, vx0)], 'very thick')], marks=[(t20, vx0, sf(t20), '8.0')])
gb = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 3.6, 1.3, 1.5, 10.0, ymin=-8.0,
           lines=[([(0, vy0), (t20, -vy0)], 'very thick')], marks=[(0, vy0, None, '6.0'), (t20, -vy0, sf(t20), '$-6.0$')])
w = lambda a, b: ('%s %s，水平以上 %s$^\\circ$' % (sf(a, 2), MS, dp(b, 1)), '%s %s, %s$^\\circ$ above the horizontal' % (sf(a, 2), MS, dp(b, 1)))
mc(3, T_,
   r'一個球從地面被向上斜拋。下圖顯示球的速度的水平分量 $v_x$ 及垂直分量 $v_y$（向上為正）隨時間 $t$ 的變化。' + NAZ + '球被拋出時的速度是多少？',
   r'A ball is projected upwards at an angle from the ground. The graphs show how the horizontal component $v_x$ and the vertical component $v_y$ (upward positive) of its velocity vary with time $t$.' + NAE + ' What is the velocity of the ball at projection?',
   w(u20, th), [w(u20, 90 - th), w(vx0 + vy0, th), w(vx0 + vy0, 90 - th)], 'A',
   r'初速 $=\sqrt{8.0^2+6.0^2}=%s$ %s；$\tan\theta=\dfrac{6.0}{8.0}$，$\theta=%s^\circ$。{w0}：把 $\tan\theta$ 倒轉了；{w1}、{w2}：把兩個分量直接相加。' % (sf(u20, 2), MS, dp(th, 1)),
   r'Initial speed $=\sqrt{8.0^2+6.0^2}=%s$ %s; $\tan\theta=\dfrac{6.0}{8.0}$, $\theta=%s^\circ$. {w0}: $\tan\theta$ is inverted; {w1}, {w2}: the two components are added directly.' % (sf(u20, 2), MS, dp(th, 1)),
   fig=two_graphs(ga, gb))


# T21 中：軌跡上的 P、Q、R
def arc_fig(extra=''):
    b = PIC + r'\draw[thick] (-0.5,0) -- (6.6,0);'
    b += poly(curve(lambda x: 2.2 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick,dashed')
    b += r'\fill (0,0) circle (0.08) node[below] {P}; \fill (3,2.2) circle (0.08) node[above] {Q}; \fill (6,0) circle (0.08) node[below] {R};'
    return b + extra + END


mc(2, T_,
   r'一個球從地面的 P 點被向上斜拋，沿下圖的軌跡經最高點 Q 落到與 P 同一高度的 R 點。' + NAZ + r'下列哪些描述正確？\\(1) 球在 Q 點的速度是水平的。\\(2) 球在 Q 點的加速度是零。\\(3) 球在 P 點和 R 點的速率相同。',
   r'A ball is projected upwards at an angle from point P on the ground. It follows the path shown, passes the highest point Q and lands at point R, at the same level as P.' + NAE + r' Which of the following statements are correct?\\(1) The velocity of the ball at Q is horizontal.\\(2) The acceleration of the ball at Q is zero.\\(3) The speed of the ball at P is the same as that at R.',
   st('13'), [st('1'), st('12'), st('123')], 'B',
   r'(1) 在 Q 點 $v_y=0$，只餘水平分量，所以速度水平。(2) 錯：加速度一直是 $g$ 向下，在 Q 點也一樣。(3) P、R 同高，$v_x$ 相同，$v_y$ 大小相同（方向相反），所以速率相同。{w0}：漏了 (3)；{w1}、{w2}：(2) 錯。',
   r'(1) At Q, $v_y=0$ and only the horizontal component remains, so the velocity is horizontal. (2) Wrong: the acceleration is always $g$ downwards, at Q as well. (3) P and R are at the same level: same $v_x$ and the same magnitude of $v_y$ (opposite directions), so the speeds are equal. {w0}: (3) is missed; {w1}, {w2}: (2) is wrong.',
   fig=arc_fig())


# T22 易：加速度箭咀（p4）
def _arc_panel(arrows):
    f = lambda x: -2.15 + 1.55 * (1 - ((x - 1.2) / 1.1) ** 2)
    b = r'\draw (0,-2.15) -- (2.5,-2.15);' + poly(curve(f, 0.1, 2.3), 'thick')
    for x, dx, dy in arrows:
        y = f(x)
        b += r'\fill (%.3f,%.3f) circle (0.06);' % (x, y)
        if dx or dy:
            b += r'\draw[thick,-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + dx, y + dy)
    return b


xs3 = [0.45, 1.2, 1.95]
fd = lambda x: -1.55 * 2 * (x - 1.2) / 1.1 ** 2
def _tan(x, L=0.6):
    m = fd(x); n = math.hypot(1, m)
    return (x, L / n, L * m / n)
pc22 = _arc_panel([(x, 0, -0.55) for x in xs3])
pw22a = _arc_panel([_tan(x) for x in xs3])
pw22b = _arc_panel([(0.45, 0, -0.55), (1.2, 0, 0), (1.95, 0, -0.55)])
pw22c = _arc_panel([(0.45, 0, -0.3), (1.2, 0, -0.55), (1.95, 0, -0.8)])
mcfig(1, T_,
      r'一個球被向上斜拋。' + NAZ + '下列哪一幅圖最能顯示球在軌跡上三點的加速度（以箭咀表示）？',
      r'A ball is projected upwards at an angle.' + NAE + ' Which diagram best shows the acceleration of the ball (represented by arrows) at three points on its path?',
      pc22, [pw22a, pw22b, pw22c], 'C',
      r'飛行期間唯一的力是重力，加速度在任何位置都是 $g$，垂直向下，大小相同。{w0}：箭咀沿切線方向，是速度不是加速度；{w1}：在最高點加速度不是零；{w2}：加速度大小不變。',
      r'The only force during the flight is the weight, so the acceleration everywhere is $g$, vertically downwards and of the same size. {w0}: arrows along the tangent show the velocity, not the acceleration; {w1}: the acceleration at the top is not zero; {w2}: the size of the acceleration does not change.',
      p4)

# T23 難：兩條軌跡同高不同射程
fig23 = (PIC + r'\draw[thick] (-0.3,0) -- (6.6,0);' +
         poly(curve(lambda x: 2.0 * (1 - ((x - 1.5) / 1.5) ** 2), 0, 3), 'thick') +
         poly(curve(lambda x: 2.0 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick,dashed') +
         r'\node[below] at (3,0) {P}; \node[below] at (6,0) {Q};' + END)
mc(3, T_,
   r'兩個球 P 和 Q 從地面同一點被向上斜拋，軌跡如下圖所示：兩者到達相同的最大高度，但 Q 的水平射程是 P 的兩倍。' + NAZ + r'下列哪些描述正確？\\(1) P 和 Q 的飛行時間相同。\\(2) Q 的水平速度是 P 的兩倍。\\(3) P 和 Q 的垂直初速相同。',
   r'Two balls P and Q are projected upwards at angles from the same point on the ground. Their paths are shown below: both reach the same maximum height, but the horizontal range of Q is twice that of P.' + NAE + r' Which of the following statements are correct?\\(1) P and Q have the same time of flight.\\(2) The horizontal velocity of Q is twice that of P.\\(3) P and Q have the same initial vertical velocity.',
   st('123'), [st('12'), st('13'), st('23')], 'D',
   r'最大高度 $H=\dfrac{u_y^2}{2g}$ 相同，所以 $u_y$ 相同 (3)；飛行時間 $=\dfrac{2u_y}{g}$ 也相同 (1)。射程 $=u_x t$，時間相同而 Q 的射程是兩倍，所以 Q 的 $u_x$ 是兩倍 (2)。三句都正確。',
   r'The same maximum height $H=\dfrac{u_y^2}{2g}$ means the same $u_y$ (3); the time of flight $\dfrac{2u_y}{g}$ is then also the same (1). Range $=u_x t$; with equal times and Q’s range twice P’s, Q’s $u_x$ is twice P’s (2). All three are correct.',
   fig=fig23)

# T24 中：30° 與 60°
fig24 = (PIC + r'\draw[thick] (-0.3,0) -- (6.6,0);' +
         poly(curve(lambda x: 1.0 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick') +
         poly(curve(lambda x: 3.0 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick,dashed') +
         r'\node[above] at (3,1.0) {$30^\circ$}; \node[above] at (3,3.0) {$60^\circ$};' + END)
mc(2, T_,
   r'兩個相同的球以相同速率從地面同一點分別以 $30^\circ$ 及 $60^\circ$（與水平所成的角）被拋出，兩者落在同一點，軌跡如下圖所示（圖中標示了拋射角）。' + NAZ + r'下列哪些描述正確？\\(1) 以 $60^\circ$ 拋出的球飛行時間較長。\\(2) 以 $60^\circ$ 拋出的球到達的最大高度較高。\\(3) 在最高點，以 $60^\circ$ 拋出的球速率較大。',
   r'Two identical balls are projected with the same speed from the same point on the ground at $30^\circ$ and $60^\circ$ to the horizontal respectively. They land at the same point; their paths are shown below (labelled with the angles of projection).' + NAE + r' Which of the following statements are correct?\\(1) The ball projected at $60^\circ$ has a longer time of flight.\\(2) The ball projected at $60^\circ$ reaches a greater maximum height.\\(3) At the highest point, the ball projected at $60^\circ$ has a greater speed.',
   st('12'), [st('13'), st('23'), st('123')], 'A',
   r'$60^\circ$ 的垂直初速 $u\sin60^\circ$ 較大，所以最大高度較高 (2)，飛行時間 $\dfrac{2u\sin\theta}{g}$ 也較長 (1)。最高點的速率等於水平分量 $u\cos\theta$，$\cos60^\circ<\cos30^\circ$，所以 $60^\circ$ 的球在最高點較慢，(3) 錯。',
   r'At $60^\circ$ the initial vertical velocity $u\sin60^\circ$ is larger, so the maximum height is greater (2) and the time of flight $\dfrac{2u\sin\theta}{g}$ is longer (1). The speed at the top equals the horizontal component $u\cos\theta$; since $\cos60^\circ<\cos30^\circ$, the $60^\circ$ ball is slower at the top, so (3) is wrong.',
   fig=fig24)

# T25 難：平拋 動能–時間
mcfig(3, T_,
      r'一個球從高處被水平拋出，着地前一直在空中。' + NAZ + '下列哪一幅線圖最能顯示球的動能 $E_\\mathrm{K}$ 如何隨時間 $t$ 變化？',
      r'A ball is projected horizontally from a height and stays in the air until it lands.' + NAE + r' Which graph best shows how the kinetic energy $E_\mathrm{K}$ of the ball varies with time $t$?',
      [up(lambda x: 0.3 + 0.6 * x * x)], [[up(lambda x: 0.9 * x * x)], [up(lambda x: 0.3 + 0.6 * (1 - 2 * x) ** 2)], [[(0, 0.6), (1, 0.6)]]], 'B',
      r'$E_\mathrm{K}=\frac{1}{2}m(u^2+g^2t^2)$：$t=0$ 時 $E_\mathrm{K}=\frac{1}{2}mu^2\ne0$（有正截距），之後隨 $t^2$ 增加，是向上彎的曲線。{w0}：漏了水平速度的動能，起點不是零；{w1}：動能先減後增是向上斜拋的情況，平拋時垂直速度由零開始一直增加，動能不會減少；{w2}：重力對球作功，動能增加。',
      r'$E_\mathrm{K}=\frac{1}{2}m(u^2+g^2t^2)$: at $t=0$, $E_\mathrm{K}=\frac{1}{2}mu^2\ne0$ (positive intercept), then it increases with $t^2$, a curve bending upwards. {w0}: the kinetic energy of the horizontal motion is missed; it does not start from zero; {w1}: a kinetic energy that first decreases and then increases is for a ball projected upwards at an angle; in horizontal projection the vertical velocity increases from zero all the time, so the kinetic energy never decreases; {w2}: gravity does work on the ball, so its kinetic energy increases.',
      lambda p: g4(p, r'$E_\mathrm{K}$'))

# T26 中：斜拋頻閃（判斷題）
Tf = 0.10
uy26 = 4 * Tf * G
H26 = uy26 ** 2 / (2 * G)
pts26 = [(0.1 + 0.15 * i, 0.06 + H26 - (uy26 * i * Tf - fall(i * Tf))) for i in range(9)]
fig26 = strobe([pts26], 0.1, 14, 9, cell=0.32, grid=False).replace(END, r'\draw[thick] (0,%.3f) -- (4.4,%.3f);' % (-(0.06 + H26) / 0.1 * 0.32 - 0.09, -(0.06 + H26) / 0.1 * 0.32 - 0.09) + END)
mc(2, T_,
   r'下圖是一個被向上斜拋的球的頻閃照片，閃光燈以固定時距閃光。' + NAZ + r'下列哪些描述正確？\\(1) 相鄰影像之間的水平距離相等。\\(2) 球在最高點的速率最小。\\(3) 相鄰影像之間的垂直距離在整個飛行過程中都相等。',
   r'The figure shows a stroboscopic photograph of a ball projected upwards at an angle. The lamp flashes at regular time intervals.' + NAE + r' Which of the following statements are correct?\\(1) The horizontal distances between successive images are equal.\\(2) The speed of the ball is the least at the highest point.\\(3) The vertical distances between successive images are equal throughout the flight.',
   st('12'), [st('1'), st('13'), st('123')], 'C',
   r'(1) 水平速度不變，水平距離相等。(2) 最高點 $v_y=0$，速率 $=v_x$ 為最小。(3) 錯：上升時垂直距離逐漸減少，下降時逐漸增加（照片中最高點附近的影像最密）。{w0}：漏了 (2)；{w1}、{w2}：(3) 錯。',
   r'(1) Constant horizontal velocity, so equal horizontal gaps. (2) At the top $v_y=0$, so the speed $=v_x$ is the least. (3) Wrong: the vertical gaps decrease on the way up and increase on the way down (images are closest near the top). {w0}: (2) is missed; {w1}, {w2}: (3) is wrong.',
   fig=fig26)

# T27 中：方格頻閃（最高點速率）
Tf, sqm = 0.10, 0.10
uy27 = 5 * Tf * G
H27 = uy27 ** 2 / (2 * G)
pts27 = [(0.1 + 0.2 * i, 0.05 + H27 - (uy27 * i * Tf - fall(i * Tf))) for i in range(11)]
vx27 = 0.2 / Tf
u27 = math.hypot(vx27, uy27)
mc(2, T_,
   r'下圖是一個從地面被向上斜拋的球的頻閃照片。閃光燈每隔 0.10 s 閃光一次，方格每小格代表 10 cm。' + NAZ + '球在最高點的速率是多少？',
   r'The figure shows a stroboscopic photograph of a ball projected upwards at an angle from the ground. The lamp flashes every 0.10 s and each small square represents 10 cm.' + NAE + ' What is the speed of the ball at its highest point?',
   sf(vx27, 2) + ' ' + MS, ['0', sf(u27) + ' ' + MS, '0.20 ' + MS], 'D',
   r'最高點的速度只有水平分量。相鄰影像水平相隔 2 格 $=0.20$ m，$v_x=\dfrac{0.20}{0.10}=%s$ %s。{w0}：最高點只是垂直分量為零；{w1}：是拋出時的速率；{w2}：只計了距離，沒有除以時間。' % (sf(vx27, 2), MS),
   r'At the highest point the velocity has only its horizontal component. Successive images are 2 squares $=0.20$ m apart horizontally, so $v_x=\dfrac{0.20}{0.10}=%s$ %s. {w0}: only the vertical component is zero at the top; {w1}: this is the speed of projection; {w2}: the distance is not divided by the time.' % (sf(vx27, 2), MS),
   fig=strobe([pts27], sqm, 23, 14, cell=0.27, scale='10 cm'))

# T28 中：最高點在第 5 個影像
Tf = 0.080
uy28 = 4 * Tf * G
mc(2, T_,
   r'在一個斜拋球的頻閃照片中，閃光燈每隔 0.080 s 閃光一次。第 1 個影像是球被拋出的一刻，第 5 個影像剛好是軌跡的最高點。' + NAZ + GZ + '球的初速的垂直分量是多少？',
   r'In a stroboscopic photograph of a ball projected at an angle, the lamp flashes every 0.080 s. The 1st image is at the moment of projection and the 5th image is exactly at the highest point of the path.' + NAE + GE + ' What is the vertical component of the initial velocity of the ball?',
   sf(uy28) + ' ' + MS, [sf(uy28 / 2) + ' ' + MS, sf(uy28 * 2) + ' ' + MS, sf(5 * Tf * G) + ' ' + MS], 'A',
   r'第 1 至第 5 個影像之間有 4 個時距：$t=4\times0.080=0.32$ s。最高點 $v_y=0$：$u_y=gt=9.81\times0.32=%s$ %s。{w0}：多除了 2；{w1}：用了整段飛行時間；{w2}：把 5 個影像當作 5 個時距。' % (sf(uy28), MS),
   r'There are 4 intervals between the 1st and 5th images: $t=4\times0.080=0.32$ s. At the top $v_y=0$: $u_y=gt=9.81\times0.32=%s$ %s. {w0}: divided by 2 wrongly; {w1}: the whole time of flight is used; {w2}: 5 images are taken as 5 intervals.' % (sf(uy28), MS))

# T29 中：y–x² 線圖形狀
mcfig(2, T_,
      r'一個球從 O 點被水平拋出。$x$ 和 $y$ 分別是球離 O 點的水平距離和垂直下落距離。' + NAZ + '下列哪一幅線圖最能顯示 $y$ 與 $x^2$ 的關係？',
      r'A ball is projected horizontally from point O. $x$ and $y$ are the horizontal distance and the vertical distance fallen from O respectively.' + NAE + ' Which graph best shows the relation between $y$ and $x^2$?',
      [[(0, 0), (1, 0.85)]], [[up(lambda x: 0.85 * x * x)], [up(lambda x: 0.85 * math.sqrt(x))], [[(0, 0.55), (1, 0.55)]]], 'B',
      r'$y=\dfrac{g}{2u^2}x^2$，$y$ 與 $x^2$ 成正比，線圖是通過原點的直線。{w0}：是 $y$ 對 $x^4$ 的形狀，即誤以為 $y\propto x^4$；{w1}：是 $y\propto x$ 時 $y$ 對 $x^2$ 的形狀；{w2}：表示 $y$ 不變。',
      r'$y=\dfrac{g}{2u^2}x^2$, so $y$ is directly proportional to $x^2$: a straight line through the origin. {w0}: this would mean $y\propto x^4$; {w1}: this is the shape of $y$ against $x^2$ if $y\propto x$; {w2}: this means $y$ is constant.',
      lambda p: g4(p, '$y$', xlab='$x^2$'))

# T30 難：從懸崖向上斜拋的 v_y–t
mcfig(3, T_,
      r'一個球從懸崖頂被向上斜拋，最後落在崖底的地面上。取\textbf{向上}為正，' + NAZ + '下列哪一幅線圖最能顯示球的速度的垂直分量 $v_y$ 如何隨時間 $t$ 變化？',
      r'A ball is projected upwards at an angle from the top of a cliff and finally lands on the ground at the foot of the cliff. Taking \textbf{upward} as positive and neglecting air resistance, which graph best shows how the vertical component of velocity $v_y$ varies with time $t$?',
      [[(0, 0.4), (1, -0.9)]], [[[(0, 0.4), (0.31, 0), (0.62, -0.4)]], [[(0, -0.4), (1, 0.9)]], [[(0, 0.4), (0.31, 0), (1, 0.9)]]], 'D',
      r'加速度恆為 $-g$，$v_y$ 是一條斜率為負的直線；球落到比拋出點低的地方，下降時間比上升時間長，所以落地時 $v_y$ 的負值比初值大。{w0}：是落回同一高度的情況；{w1}：是取向下為正的情況；{w2}：是速度垂直分量的大小，沒有考慮方向。',
      r'The acceleration is always $-g$, so $v_y$ is a straight line of negative slope; the ball lands lower than its starting point, so it falls for longer than it rises and its final $v_y$ is more negative than the initial value is positive. {w0}: this is for landing at the same level; {w1}: this is for downward positive; {w2}: this is the magnitude of the vertical component, direction ignored.',
      lambda p: g4(p, '$v_y$', mid=True))


# T31 易：平拋軌跡上垂直速度最大的點
def cliff_fig(pts_lab, h=2.6, L=4.2, extra=''):
    b = PIC + r'\draw[thick] (-0.8,%.2f) -- (0,%.2f) -- (0,0) -- (%.2f,0);' % (h, h, L + 0.6)
    f = lambda x: h * (1 - (x / L) ** 2)
    b += poly(curve(f, 0, L), 'thick,dashed')
    for x, lab, pos in pts_lab:
        b += r'\fill (%.3f,%.3f) circle (0.08) node[%s] {%s};' % (x, f(x), pos, lab)
    return b + extra + END


fig31 = cliff_fig([(0.0, 'P', 'above'), (1.4, 'Q', 'above right'), (2.8, 'R', 'above right'), (4.05, 'S', 'above right')])
mc(1, T_,
   r'一個球從懸崖頂的 P 點被水平拋出，沿下圖的軌跡經過 Q、R 及 S 點（S 點剛在着地之前）。' + NAZ + '球在哪一點的速度垂直分量最大？',
   r'A ball is projected horizontally from point P at the top of a cliff and follows the path shown, passing points Q, R and S (S is just before landing).' + NAE + ' At which point is the vertical component of the velocity of the ball the largest?',
   'S', ['P', 'Q', ('四點都相同', 'the same at all four points')], 'A',
   r'垂直方向由靜止開始勻加速，$v_y=gt$，愈遲到達的點 $v_y$ 愈大，所以 S 點最大。{w0}：P 點的 $v_y$ 是零；{w1}：Q 點比 R、S 早到達；{w2}：保持不變的是水平分量。',
   r'The vertical motion accelerates uniformly from rest, $v_y=gt$, so the later the point, the larger $v_y$: largest at S. {w0}: $v_y$ is zero at P; {w1}: Q is reached before R and S; {w2}: it is the horizontal component that stays the same.',
   fig=fig31)

# T32 中：某行星上的 v_y–t 線圖求 g
gp, t32 = 3.7, 2.0
fig32 = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.0, 2.4, 2.6, 9.0,
              lines=[([(0, 0), (t32, gp * t32)], 'very thick')], marks=[(t32, gp * t32, '2.0', sf(gp * t32, 2))])
mc(2, T_,
   r'一架探測器在某行星表面把一個球水平拋出（該行星沒有大氣）。下圖顯示球的速度的垂直分量 $v_y$（向下為正）隨時間 $t$ 的變化。該行星表面的重力加速度是多少？',
   r'A probe projects a ball horizontally on the surface of a planet that has no atmosphere. The graph shows how the vertical component of the velocity of the ball $v_y$ (downward positive) varies with time $t$. What is the acceleration due to gravity on the surface of the planet?',
   sf(gp, 2) + ' ' + MS2, [sf(gp * t32, 2) + ' ' + MS2, sf(gp * t32 * t32, 2) + ' ' + MS2, sf(gp / 2, 3) + ' ' + MS2], 'B',
   r'重力加速度 = $v_y$–$t$ 線圖的斜率 $=\dfrac{%s}{2.0}=%s$ %s。{w0}：把速度讀數當作加速度（亦等於線下面積）；{w1}：把速度乘以時間；{w2}：多除了 2。' % (sf(gp * t32, 2), sf(gp, 2), MS2),
   r'Acceleration due to gravity = slope of the $v_y$–$t$ graph $=\dfrac{%s}{2.0}=%s$ %s. {w0}: the velocity reading is taken as the acceleration (it also equals the area under the line); {w1}: velocity multiplied by time; {w2}: divided by 2 wrongly.' % (sf(gp * t32, 2), sf(gp, 2), MS2),
   fig=fig32)

# T33 難：射程與高度的關係
mcfig(3, T_,
      r'一個球每次都以相同速率從不同高度 $h$ 的平台被水平拋出，水平射程為 $R$。' + NAZ + '下列哪一幅線圖最能顯示 $R$ 如何隨 $h$ 變化？',
      r'A ball is projected horizontally with the same speed each time from platforms of different heights $h$. The horizontal range is $R$.' + NAE + ' Which graph best shows how $R$ varies with $h$?',
      [up(lambda x: 0.85 * math.sqrt(x))], [[[(0, 0), (1, 0.85)]], [up(lambda x: 0.85 * x * x)], [[(0, 0.55), (1, 0.55)]]], 'C',
      r'$t=\sqrt{\dfrac{2h}{g}}$，$R=ut=u\sqrt{\dfrac{2h}{g}}\propto\sqrt h$：曲線通過原點，斜率逐漸減少。{w0}：誤以為 $R\propto h$；{w1}：誤以為 $R\propto h^2$；{w2}：誤以為射程只由速率決定。',
      r'$t=\sqrt{\dfrac{2h}{g}}$, so $R=ut=u\sqrt{\dfrac{2h}{g}}\propto\sqrt h$: a curve through the origin with decreasing slope. {w0}: $R\propto h$ wrongly assumed; {w1}: $R\propto h^2$ wrongly assumed; {w2}: the range is wrongly thought to depend only on the speed.',
      lambda p: g4(p, '$R$', xlab='$h$'))

# ---- SQ（traj）----
# TS1 易：方格頻閃（平拋）
sqm, Tf = 0.02, 0.050
pts = [(0.02 + 0.08 * i, 0.01 + fall(i * Tf)) for i in range(6)]
y6 = fall(5 * Tf)
sq(1, T_,
   r'下圖是一個從桌邊被水平拋出的球的頻閃照片。閃光燈每隔 0.050 s 閃光一次，方格每小格代表 2.0 cm。第 1 個影像是球離開桌邊的一刻。' + NAZ + GZ,
   r'The figure shows a stroboscopic photograph of a ball projected horizontally from the edge of a table. The lamp flashes every 0.050 s and each small square represents 2.0 cm. The 1st image is at the moment the ball leaves the table.' + NAE + GE,
   [P(1, 2, r'照片中哪一項特徵顯示球的水平速度不變？', r'Which feature of the photograph shows that the horizontal velocity of the ball is constant?',
      r'相鄰影像的水平距離相等（每次 4 格） \quad 1', r'Successive images are equally spaced horizontally (4 squares each) \quad 1', '1'),
    P(2, 3, r'求球的水平速度。', r'Find the horizontal velocity of the ball.',
      r'$4\times2.0=8.0$ cm $=0.080$ m \quad 1M\\$u=\dfrac{0.080}{0.050}=1.6$ %s \quad 1A' % MS,
      r'$4\times2.0=8.0$ cm $=0.080$ m \quad 1M\\$u=\dfrac{0.080}{0.050}=1.6$ %s \quad 1A' % MS, '1M+1A'),
    P(2, 3, r'計算第 1 個至第 6 個影像之間球下落的垂直距離。', r'Calculate the vertical distance fallen by the ball between the 1st and the 6th images.',
      r'$t=5\times0.050=0.25$ s \quad 1M\\$y=\frac{1}{2}(9.81)(0.25)^2=%s$ m（約 15 格） \quad 1A' % sf(y6),
      r'$t=5\times0.050=0.25$ s \quad 1M\\$y=\frac{1}{2}(9.81)(0.25)^2=%s$ m (about 15 squares) \quad 1A' % sf(y6), '1M+1A'),
    P(1, 2, r'解釋為何相鄰影像之間的垂直距離愈來愈大。', r'Explain why the vertical distance between successive images increases.',
      r'球在垂直方向有向下的加速度 $g$，垂直速度不斷增加 \quad 1', r'The ball has a downward acceleration $g$, so its vertical velocity keeps increasing \quad 1', '1')],
   fig=strobe([pts], sqm, 23, 17, cell=0.27, scale='2.0 cm'))

# TS2 易：v_y–t 線圖
t2, u = 0.70, 3.0
v2 = G * t2
H2 = 0.5 * t2 * v2
fig = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.2, 2.5, 0.9, 8.0,
            lines=[([(0, 0), (t2, v2)], 'very thick')], marks=[(t2, v2, '0.70', sf(v2))])
sq(1, T_,
   r'一個球以 3.0 %s 的速度從陽台被水平拋出，0.70 s 後落在地上。下圖顯示球的速度的垂直分量 $v_y$（向下為正）隨時間 $t$ 的變化。' % MS + NAZ,
   r'A ball is projected horizontally from a balcony with a speed of 3.0 %s and lands on the ground 0.70 s later. The graph shows how the vertical component of its velocity $v_y$ (downward positive) varies with time $t$.' % MS + NAE,
   [P(2, 3, r'線圖的斜率代表甚麼？求其數值。', r'What does the slope of the graph represent? Find its value.',
      r'重力加速度（球的加速度） \quad 1\\斜率 $=\dfrac{%s}{0.70}=9.81$ %s \quad 1A' % (sf(v2), MS2),
      r'The acceleration due to gravity (acceleration of the ball) \quad 1\\slope $=\dfrac{%s}{0.70}=9.81$ %s \quad 1A' % (sf(v2), MS2), '1+1A'),
    P(2, 3, r'利用線圖求陽台離地面的高度。', r'Use the graph to find the height of the balcony above the ground.',
      r'高度 = 線下面積 $=\frac{1}{2}(0.70)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v2), sf(H2)),
      r'height = area under the graph $=\frac{1}{2}(0.70)(%s)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(v2), sf(H2)), '1M+1A'),
    P(1, 2, r'求球的水平射程。', r'Find the horizontal range of the ball.',
      r'$3.0\times0.70=2.1$ m \quad 1A', r'$3.0\times0.70=2.1$ m \quad 1A', '1A'),
    P(1, 2, r'描述同一時段內速度的水平分量 $v_x$ 隨時間變化的線圖。', r'Describe the graph of the horizontal component of velocity $v_x$ against time for the same period.',
      r'一條在 $v_x=3.0$ %s 的水平線（由 $t=0$ 至 0.70 s） \quad 1' % MS, r'a horizontal line at $v_x=3.0$ %s (from $t=0$ to 0.70 s) \quad 1' % MS, '1')],
   fig=fig)

# TS3 中：x、y 數據表與 y ∝ x²
u = 2.0
xx = [0.20, 0.40, 0.60, 0.80]
yy = [G * x * x / (2 * u * u) for x in xx]
yl3 = [dp(v, 3) for v in yy]
k1, k4 = float(yl3[0]) / 0.04, float(yl3[3]) / 0.64
kk = float(sf((k1 + k4) / 2))
u3 = math.sqrt(G / (2 * kk))
tb_zh = table([('$x$ / m', ['0.20', '0.40', '0.60', '0.80']), ('$y$ / m', yl3)], hw=1.6, cw=1.35)
tb_en = tb_zh
sq(2, T_,
   r'一個球從 O 點被水平拋出。下表列出軌跡上四點離 O 點的水平距離 $x$ 和垂直下落距離 $y$。' + NAZ + GZ,
   r'A ball is projected horizontally from point O. The table lists the horizontal distance $x$ and vertical distance fallen $y$ from O of four points on its path.' + NAE + GE,
   [P(2, 3, r'計算第一點及第四點的 $\dfrac{y}{x^2}$，並說明結果顯示軌跡是甚麼形狀。', r'Calculate $\dfrac{y}{x^2}$ for the first and the fourth points, and state what the results show about the shape of the path.',
      r'$\dfrac{%s}{0.20^2}=%s$ m$^{-1}$，$\dfrac{%s}{0.80^2}=%s$ m$^{-1}$ \quad 1A\\兩者相同，$y\propto x^2$，軌跡是拋物線 \quad 1' % (yl3[0], sf(k1), yl3[3], sf(k4)),
      r'$\dfrac{%s}{0.20^2}=%s$ m$^{-1}$, $\dfrac{%s}{0.80^2}=%s$ m$^{-1}$ \quad 1A\\They are the same, $y\propto x^2$, so the path is a parabola \quad 1' % (yl3[0], sf(k1), yl3[3], sf(k4)), '1A+1'),
    P(2, 3, r'已知 $y=\dfrac{g}{2u^2}x^2$，求球被拋出時的速率 $u$。', r'Given that $y=\dfrac{g}{2u^2}x^2$, find the speed of projection $u$.',
      r'$\dfrac{9.81}{2u^2}=%s$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(kk), sf(u3, 2), MS),
      r'$\dfrac{9.81}{2u^2}=%s$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(kk), sf(u3, 2), MS), '1M+1A'),
    P(1, 2, r'預測當 $x=1.00$ m 時 $y$ 的數值（假設球仍未着地）。', r'Predict the value of $y$ when $x=1.00$ m (assume the ball has not landed).',
      r'$y=%s\times1.00^2=%s$ m \quad 1A' % (sf(kk), sf(kk)), r'$y=%s\times1.00^2=%s$ m \quad 1A' % (sf(kk), sf(kk)), '1A')],
   fig_zh=tb_zh, fig_en=tb_en)

# TS4 中：斜拋 v_x、v_y 線圖
vx, vy = 8.0, 15.0
T4 = 2 * vy / G
T4l = float(sf(T4))  # 圖中標示的飛行時間
u4 = math.hypot(vx, vy)
th4 = math.degrees(math.atan2(vy, vx))
ga = graph(r'$t$ / s', r'$v_x$ / %s' % MS, 3.6, 1.3, 3.6, 17.0,
           lines=[([(0, vx), (T4, vx)], 'very thick')], marks=[(T4, vx, sf(T4), '8.0')])
gb = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 3.6, 1.3, 3.6, 17.0, ymin=-17.0,
           lines=[([(0, vy), (T4, -vy)], 'very thick')], marks=[(0, vy, None, '15.0'), (T4, -vy, sf(T4), '$-15.0$')])
sq(2, T_,
   r'一個足球從地面被踢出，最後落回地面。下圖顯示足球的速度的水平分量 $v_x$ 及垂直分量 $v_y$（向上為正）隨時間 $t$ 的變化。' + NAZ + GZ,
   r'A football is kicked from the ground and lands back on the ground. The graphs show how the horizontal component $v_x$ and the vertical component $v_y$ (upward positive) of its velocity vary with time $t$.' + NAE + GE,
   [P(2, 3, r'求足球被踢出時的速率及其與水平所成的角。', r'Find the speed of the football when kicked and its angle to the horizontal.',
      r'$u=\sqrt{8.0^2+15.0^2}=%s$ %s \quad 1A\\$\tan\theta=\dfrac{15.0}{8.0}$，$\theta=%s^\circ$ \quad 1A' % (sf(u4, 2), MS, dp(th4, 1)),
      r'$u=\sqrt{8.0^2+15.0^2}=%s$ %s \quad 1A\\$\tan\theta=\dfrac{15.0}{8.0}$, $\theta=%s^\circ$ \quad 1A' % (sf(u4, 2), MS, dp(th4, 1)), '1A+1A'),
    P(2, 3, r'利用 $v_y$–$t$ 線圖求足球的最大高度。', r'Use the $v_y$–$t$ graph to find the maximum height of the football.',
      r'由對稱，$v_y=0$ 時 $t=\dfrac{%s}{2}=%s$ s；最大高度 = 首段三角形面積 $=\frac{1}{2}(%s)(15.0)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(T4l), sf(T4l / 2), sf(T4l / 2), sf(0.5 * vy * T4l / 2)),
      r'by symmetry $v_y=0$ at $t=\dfrac{%s}{2}=%s$ s; maximum height = area of the first triangle $=\frac{1}{2}(%s)(15.0)$ \quad 1M\\$=%s$ m \quad 1A' % (sf(T4l), sf(T4l / 2), sf(T4l / 2), sf(0.5 * vy * T4l / 2)), '1M+1A'),
    P(1, 2, r'求足球的水平射程。', r'Find the horizontal range of the football.',
      r'$8.0\times%s=%s$ m \quad 1A' % (sf(T4l), sf(vx * T4l)), r'$8.0\times%s=%s$ m \quad 1A' % (sf(T4l), sf(vx * T4l)), '1A'),
    P(1, 2, r'足球在最高點的速率是多少？', r'What is the speed of the football at its highest point?',
      r'8.0 %s（只有水平分量） \quad 1A' % MS, r'8.0 %s (horizontal component only) \quad 1A' % MS, '1A')],
   fig=two_graphs(ga, gb))

# TS5 難：方格頻閃（斜拋）
Tf, sqm = 0.10, 0.10
uy5 = 4 * Tf * G
H5 = uy5 ** 2 / (2 * G)
pts = [(0.1 + 0.3 * i, 0.05 + H5 - (uy5 * i * Tf - fall(i * Tf))) for i in range(9)]
u5 = math.hypot(3.0, uy5)
th5 = math.degrees(math.atan2(uy5, 3.0))
sq(3, T_,
   r'下圖是一個從地面被向上斜拋的球的頻閃照片。閃光燈每隔 0.10 s 閃光一次，方格每小格代表 10 cm。第 1 個影像是球被拋出的一刻，第 5 個影像是軌跡的最高點。' + NAZ + GZ,
   r'The figure shows a stroboscopic photograph of a ball projected upwards at an angle from the ground. The lamp flashes every 0.10 s and each small square represents 10 cm. The 1st image is at the moment of projection and the 5th image is at the highest point of the path.' + NAE + GE,
   [P(1, 2, r'求球的速度的水平分量。', r'Find the horizontal component of the velocity of the ball.',
      r'每 0.10 s 水平移動 3 格 $=0.30$ m，$v_x=3.0$ %s \quad 1A' % MS, r'It moves 3 squares $=0.30$ m horizontally every 0.10 s, $v_x=3.0$ %s \quad 1A' % MS, '1A'),
    P(2, 3, r'求球的初速的垂直分量。', r'Find the vertical component of the initial velocity of the ball.',
      r'到達最高點需時 $4\times0.10=0.40$ s，最高點 $v_y=0$ \quad 1M\\$u_y=9.81\times0.40=%s$ %s \quad 1A' % (sf(uy5), MS),
      r'Time to reach the top $=4\times0.10=0.40$ s, where $v_y=0$ \quad 1M\\$u_y=9.81\times0.40=%s$ %s \quad 1A' % (sf(uy5), MS), '1M+1A'),
    P(2, 3, r'求球被拋出時的速率及其與水平所成的角。', r'Find the speed of projection and its angle to the horizontal.',
      r'$u=\sqrt{3.0^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{3.0}=%s^\circ$ \quad 1A' % (sf(uy5), sf(u5), MS, sf(uy5), dp(th5, 1)),
      r'$u=\sqrt{3.0^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{3.0}=%s^\circ$ \quad 1A' % (sf(uy5), sf(u5), MS, sf(uy5), dp(th5, 1)), '1A+1A'),
    P(2, 3, r'計算球的最大高度，並與照片比較。', r'Calculate the maximum height of the ball and compare it with the photograph.',
      r'$H=\dfrac{u_y^2}{2g}=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A\\照片中最高點比第 1 個影像高約 8 格（約 0.8 m），兩者吻合 \quad 1' % (sf(uy5), sf(H5)),
      r'$H=\dfrac{u_y^2}{2g}=\dfrac{%s^2}{2(9.81)}=%s$ m \quad 1A\\In the photograph the top image is about 8 squares (about 0.8 m) above the 1st image, which agrees \quad 1' % (sf(uy5), sf(H5)), '1A+1')],
   fig=strobe([pts], sqm, 27, 9, cell=0.25, scale='10 cm'))

# TS6 中：射程–速率線圖
h6 = 1.10
t6 = math.sqrt(2 * h6 / G)
R6 = sf(3.0 * t6)
sl6 = float(R6) / 3.0
h6c = 0.5 * G * sl6 ** 2
fig = graph(r'$u$ / %s' % MS, r'$R$ / m', 4.4, 2.6, 4.0, 2.0,
            lines=[([(0, 0), (4.0, 4.0 * t6)], 'very thick')], marks=[(3.0, 3.0 * t6, '3.0', R6)])
sq(2, T_,
   r'一名學生用發射器從一張高桌的邊緣以不同速率 $u$ 把小球水平射出，並量度水平射程 $R$。下圖顯示 $R$ 與 $u$ 的關係線圖。' + NAZ + GZ,
   r'A student uses a launcher to fire a small ball horizontally at different speeds $u$ from the edge of a high table and measures the horizontal range $R$. The graph shows $R$ against $u$.' + NAE + GE,
   [P(2, 3, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line through the origin.',
      r'飛行時間只由桌高決定，每次都相同 \quad 1\\$R=ut$，$t$ 不變，所以 $R\propto u$ \quad 1',
      r'The time of flight depends only on the table height, so it is the same every time \quad 1\\$R=ut$ with constant $t$, so $R\propto u$ \quad 1', '1+1'),
    P(1, 2, r'由線圖求球的飛行時間。', r'Find the time of flight of the ball from the graph.',
      r'$t$ = 斜率 $=\dfrac{%s}{3.0}=%s$ s \quad 1A' % (R6, sf(sl6)), r'$t$ = slope $=\dfrac{%s}{3.0}=%s$ s \quad 1A' % (R6, sf(sl6)), '1A'),
    P(2, 3, r'求桌面離地面的高度。', r'Find the height of the table top above the floor.',
      r'$h=\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(sl6), sf(h6c)),
      r'$h=\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(sl6), sf(h6c)), '1M+1A'),
    P(1, 2, r'若改用一張較高的桌子重做實驗，線圖會有甚麼改變？', r'If the experiment is repeated using a higher table, how would the graph change?',
      r'仍是通過原點的直線，但斜率較大 \quad 1', r'Still a straight line through the origin, but with a greater slope \quad 1', '1')],
   fig=fig)

# TS7 易：x–t 及 y–t 線圖
u, t7 = 4.0, 0.60
ga = graph(r'$t$ / s', r'$x$ / m', 3.6, 2.2, 0.8, 3.2,
           lines=[([(0, 0), (t7, u * t7)], 'very thick')], marks=[(t7, u * t7, '0.60', sf(u * t7, 2))])
gb = graph(r'$t$ / s', r'$y$ / m', 3.6, 2.2, 0.8, 3.2,
           lines=[(curve(fall, 0, t7), 'very thick')], marks=[(t7, fall(t7), '0.60', sf(fall(t7)))])
v7 = math.hypot(u, G * t7)
sq(1, T_,
   r'一個球從高處被水平拋出。下圖顯示球離拋出點的水平距離 $x$ 和垂直下落距離 $y$ 隨時間 $t$ 的變化（$t=0.60$ s 時球着地）。' + NAZ + GZ,
   r'A ball is projected horizontally from a height. The graphs show how the horizontal distance $x$ and the vertical distance fallen $y$ from the point of projection vary with time $t$ (the ball lands at $t=0.60$ s).' + NAE + GE,
   [P(2, 3, r'描述兩幅線圖的形狀，並說明各自顯示球在該方向的運動是怎樣的。', r'Describe the shapes of the two graphs and state what each shows about the motion of the ball in that direction.',
      r'$x$–$t$：通過原點的直線，水平方向勻速 \quad 1\\$y$–$t$：向上彎的曲線（斜率漸增），垂直方向加速 \quad 1',
      r'$x$–$t$: a straight line through the origin, uniform horizontal motion \quad 1\\$y$–$t$: a curve bending upwards (increasing slope), accelerated vertical motion \quad 1', '1+1'),
    P(1, 2, r'由 $x$–$t$ 線圖求球被拋出時的速率。', r'Find the speed of projection from the $x$–$t$ graph.',
      r'$u=\dfrac{2.4}{0.60}=4.0$ %s \quad 1A' % MS, r'$u=\dfrac{2.4}{0.60}=4.0$ %s \quad 1A' % MS, '1A'),
    P(2, 3, r'求球着地前一刻的速率。', r'Find the speed of the ball just before it lands.',
      r'$v_y=9.81\times0.60=%s$ %s \quad 1M\\$v=\sqrt{4.0^2+%s^2}=%s$ %s \quad 1A' % (sf(G * t7), MS, sf(G * t7), sf(v7), MS),
      r'$v_y=9.81\times0.60=%s$ %s \quad 1M\\$v=\sqrt{4.0^2+%s^2}=%s$ %s \quad 1A' % (sf(G * t7), MS, sf(G * t7), sf(v7), MS), '1M+1A')],
   fig=two_graphs(ga, gb))

# TS8 易：懸崖軌跡上的點
u = 3.0
sq(1, T_,
   r'一個球以 3.0 %s 的速度從懸崖頂的 P 點被水平拋出，沿下圖的虛線軌跡運動。拋出後 0.20 s、0.40 s 及 0.60 s，球分別到達 Q、R 及 S 點。' % MS + NAZ + GZ,
   r'A ball is projected horizontally with a speed of 3.0 %s from point P at the top of a cliff and follows the dashed path shown. It reaches points Q, R and S at 0.20 s, 0.40 s and 0.60 s after projection respectively.' % MS + NAE + GE,
   [P(1, 2, r'寫出球在 R 點的加速度的大小和方向。', r'State the magnitude and direction of the acceleration of the ball at R.',
      r'9.81 %s，垂直向下 \quad 1A' % MS2, r'9.81 %s, vertically downwards \quad 1A' % MS2, '1A'),
    P(1, 2, r'求 Q 點與 R 點之間的水平距離。', r'Find the horizontal distance between Q and R.',
      r'$3.0\times0.20=0.60$ m \quad 1A', r'$3.0\times0.20=0.60$ m \quad 1A', '1A'),
    P(1, 2, r'求 S 點在 P 點下方多遠。', r'Find how far S is below P.',
      r'$\frac{1}{2}(9.81)(0.60)^2=%s$ m \quad 1A' % sf(fall(0.6)), r'$\frac{1}{2}(9.81)(0.60)^2=%s$ m \quad 1A' % sf(fall(0.6)), '1A'),
    P(1, 2, r'解釋為何軌跡愈來愈陡。', r'Explain why the path becomes steeper and steeper.',
      r'水平速度不變而垂直速度不斷增加，速度方向愈來愈接近垂直 \quad 1', r'The horizontal velocity is constant while the vertical velocity keeps increasing, so the velocity becomes more and more vertical \quad 1', '1')],
   fig=cliff_fig([(0.0, 'P', 'above'), (1.4, 'Q', 'above right'), (2.8, 'R', 'above right'), (4.2, 'S', 'above right')]))

# TS9 難：繪畫斜拋的線圖（描述）
u, th = 15.0, 40.0
vx9, vy9 = u * math.cos(math.radians(th)), u * math.sin(math.radians(th))
T9 = 2 * vy9 / G
sq(3, T_,
   r'一個球以 15 %s 的速度從地面以與水平成 $40^\circ$ 的角度被拋出，最後落回地面。' % MS + NAZ + GZ,
   r'A ball is projected from the ground with a speed of 15 %s at $40^\circ$ to the horizontal and lands back on the ground.' % MS + NAE + GE,
   [P(2, 4, r'繪畫球的速度的垂直分量 $v_y$（向上為正）由拋出至着地隨時間 $t$ 變化的線圖，並在圖上標示 $v_y$ 的起點值、終點值及 $v_y=0$ 的時間。', r'Sketch a graph of the vertical component of velocity $v_y$ (upward positive) against time $t$ from projection to landing. Label the initial and final values of $v_y$ and the time at which $v_y=0$.',
      r'斜率為負的直線，由 $+%s$ %s 至 $-%s$ %s，於 $t=%s$ s 結束 \quad 1\\在 $t=%s$ s 時穿過時間軸 \quad 1' % (sf(vy9), MS, sf(vy9), MS, sf(T9), sf(T9 / 2)),
      r'A straight line of negative slope from $+%s$ %s to $-%s$ %s, ending at $t=%s$ s \quad 1\\crossing the time axis at $t=%s$ s \quad 1' % (sf(vy9), MS, sf(vy9), MS, sf(T9), sf(T9 / 2)), '1+1'),
    P(1, 3, r'在同一時段內，繪畫速度的水平分量 $v_x$ 隨時間 $t$ 變化的線圖，並標示其數值。', r'For the same period, sketch a graph of the horizontal component of velocity $v_x$ against time $t$ and label its value.',
      r'在 $v_x=%s$ %s 的水平線 \quad 1' % (sf(vx9), MS), r'a horizontal line at $v_x=%s$ %s \quad 1' % (sf(vx9), MS), '1'),
    P(2, 3, r'描述球的速率在飛行期間如何變化，並寫出最小速率。', r'Describe how the speed of the ball changes during the flight and state the minimum speed.',
      r'速率先減少，在最高點最小，然後增加至 15 %s \quad 1\\最小速率 $=%s$ %s \quad 1A' % (MS, sf(vx9), MS),
      r'The speed first decreases, is the least at the highest point, then increases back to 15 %s \quad 1\\minimum speed $=%s$ %s \quad 1A' % (MS, sf(vx9), MS), '1+1A')])

# TS10 中：35° 與 55° 的射程
u = 20.0
def proj(u, th):
    ux, uy = u * math.cos(math.radians(th)), u * math.sin(math.radians(th))
    T = 2 * uy / G
    return ux, uy, T, ux * T, uy ** 2 / (2 * G)
a30, a60 = proj(u, 35), proj(u, 55)
assert sf(a30[3]) == sf(a60[3])
figS10 = (PIC + r'\draw[thick] (-0.3,0) -- (6.6,0);' +
          poly(curve(lambda x: 1.47 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick') +
          poly(curve(lambda x: 3.0 * (1 - ((x - 3) / 3) ** 2), 0, 6), 'thick,dashed') +
          r'\node[above] at (3,1.47) {$35^\circ$}; \node[above] at (3,3.0) {$55^\circ$};' + END)
sq(2, T_,
   r'兩個球以相同速率 20 %s 從地面同一點分別以 $35^\circ$ 及 $55^\circ$（與水平所成的角）被拋出，軌跡如下圖所示。' % MS + NAZ + GZ,
   r'Two balls are projected with the same speed of 20 %s from the same point on the ground at $35^\circ$ and $55^\circ$ to the horizontal respectively. Their paths are shown below.' % MS + NAE + GE,
   [P(3, 5, r'計算兩個球各自的飛行時間及水平射程。', r'Calculate the time of flight and the horizontal range of each ball.',
      r'$35^\circ$：$T=\dfrac{2(20\sin35^\circ)}{9.81}=%s$ s，$R=(20\cos35^\circ)(%s)=%s$ m \quad 1M+1A\\$55^\circ$：$T=%s$ s，$R=(20\cos55^\circ)(%s)=%s$ m \quad 1A' % (sf(a30[2]), sf(a30[2]), sf(a30[3]), sf(a60[2]), sf(a60[2]), sf(a60[3])),
      r'$35^\circ$: $T=\dfrac{2(20\sin35^\circ)}{9.81}=%s$ s, $R=(20\cos35^\circ)(%s)=%s$ m \quad 1M+1A\\$55^\circ$: $T=%s$ s, $R=(20\cos55^\circ)(%s)=%s$ m \quad 1A' % (sf(a30[2]), sf(a30[2]), sf(a30[3]), sf(a60[2]), sf(a60[2]), sf(a60[3])), '1M+2A'),
    P(2, 3, r'求兩個球各自的最大高度。', r'Find the maximum height of each ball.',
      r'$35^\circ$：$\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A\\$55^\circ$：$\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(a30[1]), sf(a30[4]), sf(a60[1]), sf(a60[4])),
      r'$35^\circ$: $\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A\\$55^\circ$: $\dfrac{(%s)^2}{2(9.81)}=%s$ m \quad 1A' % (sf(a30[1]), sf(a30[4]), sf(a60[1]), sf(a60[4])), '1A+1A'),
    P(1, 2, r'在最高點時，哪一個球的速率較大？', r'At the highest point, which ball has the greater speed?',
      r'以 $35^\circ$ 拋出的球（$%s$ %s $>$ $%s$ %s） \quad 1A' % (sf(a30[0]), MS, sf(a60[0]), MS), r'The ball projected at $35^\circ$ ($%s$ %s $>$ $%s$ %s) \quad 1A' % (sf(a30[0]), MS, sf(a60[0]), MS), '1A')],
   fig=figS10)

# TS11 中：水喉射水
h, u = 1.2, 6.0
t11 = math.sqrt(2 * h / G)
R11 = u * t11
fig11 = (PIC + r'\draw[thick] (-0.5,0) -- (6.0,0);' +
         r'\draw[thick] (0,0) -- (0,1.6); \draw[thick,fill=white] (0,1.5) rectangle (0.5,1.7);' +
         poly(curve(lambda x: 1.6 * (1 - ((x - 0.5) / 4.6) ** 2), 0.5, 5.1), 'thick,dashed') +
         r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.3,0) -- (-0.3,1.6) node[midway,left] {1.2 m};' + END)
sq(2, T_,
   r'一名園丁把水喉的噴嘴水平地固定在離地面 1.2 m 的高度，水以 6.0 %s 的速率水平射出，如下圖所示。' % MS + NAZ + GZ,
   r'A gardener fixes the nozzle of a hose horizontally at 1.2 m above the ground. Water leaves the nozzle horizontally at 6.0 %s, as shown below.' % MS + NAE + GE,
   [P(2, 3, r'解釋為何水柱的路徑是曲線。', r'Explain why the path of the water jet is curved.',
      r'水在水平方向以勻速運動 \quad 1\\垂直方向受重力加速，垂直位移與時間的平方成正比，所以路徑是拋物線 \quad 1',
      r'The water moves with uniform velocity horizontally \quad 1\\and accelerates vertically under gravity, with vertical displacement proportional to $t^2$, so the path is a parabola \quad 1', '1+1'),
    P(2, 3, r'求水落地點與噴嘴的水平距離。', r'Find the horizontal distance between the nozzle and where the water hits the ground.',
      r'$1.2=\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(t11), sf(t11), sf(R11)),
      r'$1.2=\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\$x=6.0\times%s=%s$ m \quad 1A' % (sf(t11), sf(t11), sf(R11)), '1M+1A'),
    P(2, 3, r'若把噴嘴升高至 2.4 m，水射出的速率不變，新的水平距離是多少？', r'If the nozzle is raised to 2.4 m with the same speed of the water, what is the new horizontal distance?',
      r'$t\propto\sqrt h$，時間變為 $\sqrt2$ 倍 \quad 1M\\$x=%s\times\sqrt2=%s$ m \quad 1A' % (sf(R11), sf(R11 * math.sqrt(2))),
      r'$t\propto\sqrt h$, so the time becomes $\sqrt2$ times \quad 1M\\$x=%s\times\sqrt2=%s$ m \quad 1A' % (sf(R11), sf(R11 * math.sqrt(2))), '1M+1A')],
   fig=fig11)

# TS12 難：y–x² 線圖
k12 = 0.35
u12 = math.sqrt(G / (2 * k12))
fig = graph(r'$x^2$ / m$^2$', r'$y$ / m', 4.4, 2.4, 1.2, 0.45,
            lines=[([(0, 0), (1.2, 1.2 * k12)], 'very thick')], marks=[(1.0, 0.35, '1.00', '0.35')])
sq(3, T_,
   r'一個球從 O 點被水平拋出。一名學生從錄影量度軌跡上多點離 O 點的水平距離 $x$ 和垂直下落距離 $y$，並繪畫 $y$ 對 $x^2$ 的線圖，如下所示。' + NAZ + GZ,
   r'A ball is projected horizontally from point O. A student measures, from a video, the horizontal distance $x$ and vertical distance fallen $y$ from O for several points on the path, and plots $y$ against $x^2$ as shown.' + NAE + GE,
   [P(2, 3, r'證明 $y=\dfrac{g}{2u^2}x^2$，其中 $u$ 是拋出時的速率，並由此解釋為何線圖是通過原點的直線。', r'Show that $y=\dfrac{g}{2u^2}x^2$, where $u$ is the speed of projection, and hence explain why the graph is a straight line through the origin.',
      r'$x=ut$，$y=\frac{1}{2}gt^2$，消去 $t$ 得 $y=\dfrac{g}{2u^2}x^2$ \quad 1\\$\dfrac{g}{2u^2}$ 是常數，$y\propto x^2$ \quad 1',
      r'$x=ut$ and $y=\frac{1}{2}gt^2$; eliminating $t$ gives $y=\dfrac{g}{2u^2}x^2$ \quad 1\\$\dfrac{g}{2u^2}$ is a constant, so $y\propto x^2$ \quad 1', '1+1'),
    P(2, 3, r'由線圖的斜率求 $u$。', r'Find $u$ from the slope of the graph.',
      r'斜率 $=\dfrac{0.35}{1.00}=0.35$ m$^{-1}=\dfrac{9.81}{2u^2}$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u12), MS),
      r'slope $=\dfrac{0.35}{1.00}=0.35$ m$^{-1}=\dfrac{9.81}{2u^2}$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(u12), MS), '1M+1A'),
    P(2, 3, r'若球以兩倍的速率拋出，新線圖的斜率是多少？', r'If the ball is projected at twice the speed, what is the slope of the new graph?',
      r'斜率 $\propto\dfrac{1}{u^2}$，變為 $\dfrac{1}{4}$ \quad 1M\\$=\dfrac{0.35}{4}=%s$ m$^{-1}$ \quad 1A' % sf(0.35 / 4),
      r'slope $\propto\dfrac{1}{u^2}$, so it becomes $\dfrac{1}{4}$ \quad 1M\\$=\dfrac{0.35}{4}=%s$ m$^{-1}$ \quad 1A' % sf(0.35 / 4), '1M+1A')],
   fig=fig)

# TS13 中：樓梯
hs, ws, u = 0.15, 0.30, 2.0
t1 = math.sqrt(2 * hs / G); x1 = u * t1
t2_ = math.sqrt(2 * 2 * hs / G); x2_ = u * t2_
assert x1 > ws and ws < x2_ <= 2 * ws
c = 0.9
kx = ws / hs * c * 0.8  # 每級深度的圖長（約按比例）
stairs = r'\draw[thick] (-0.6,0) -- (0,0)'
for i in range(4):
    stairs += r' -- (%.3f,%.3f) -- (%.3f,%.3f)' % (i * kx, -(i + 1) * c, (i + 1) * kx, -(i + 1) * c)
stairs += ';'
path13 = curve(lambda X: -fall((X / kx * ws) / u) / hs * c, 0, x2_ / ws * kx)
fig13 = (PIC + stairs + poly(path13, 'thick,dashed') + r'\fill (0,0) circle (0.08);' +
         ray(-1.0, 0.25, -0.15, 0.25) +
         r'\node[above] at (-0.6,0.3) {2.0 %s};' % MS +
         r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above] {0.30 m};' % (2 * kx, -3 * c + 0.3, 3 * kx, -3 * c + 0.3) +
         r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,right] {0.15 m};' % (3 * kx + 0.25, -3 * c, 3 * kx + 0.25, -4 * c) +
         r'\node at (%.3f,%.3f) {1}; \node at (%.3f,%.3f) {2}; \node at (%.3f,%.3f) {3};' % (0.5 * kx, -c - 0.3, 1.5 * kx, -2 * c - 0.3, 2.5 * kx, -3 * c - 0.3) + END)
sq(2, T_,
   r'一個球以 2.0 %s 的速度從一道樓梯的頂級邊緣水平滾出。每級樓梯高 0.15 m、深 0.30 m，如下圖所示（圖中數字為樓梯級數）。' % MS + NAZ + GZ,
   r'A ball rolls horizontally off the edge of the top of a staircase with a speed of 2.0 %s. Each step is 0.15 m high and 0.30 m deep, as shown below (the numbers label the steps).' % MS + NAE + GE,
   [P(2, 3, r'求球下落至第 1 級樓梯面的高度所需的時間，以及這段時間內的水平位移。', r'Find the time for the ball to fall to the level of step 1 and its horizontal displacement during this time.',
      r'$0.15=\frac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1A\\$x=2.0\times%s=%s$ m \quad 1A' % (sf(t1), sf(t1), sf(x1)),
      r'$0.15=\frac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1A\\$x=2.0\times%s=%s$ m \quad 1A' % (sf(t1), sf(t1), sf(x1)), '1A+1A'),
    P(1, 2, r'由此解釋為何球不會落在第 1 級。', r'Hence explain why the ball does not land on step 1.',
      r'到達第 1 級的高度時，水平位移 %s m 大於樓梯深度 0.30 m，球已越過第 1 級 \quad 1' % sf(x1),
      r'When it reaches the level of step 1, its horizontal displacement %s m is greater than the depth 0.30 m, so it has passed step 1 \quad 1' % sf(x1), '1'),
    P(2, 3, r'證明球會落在第 2 級。', r'Show that the ball lands on step 2.',
      r'下落 0.30 m：$t=%s$ s，$x=2.0\times%s=%s$ m \quad 1M\\$0.30<%s\leq0.60$，所以球落在第 2 級 \quad 1A' % (sf(t2_), sf(t2_), sf(x2_), sf(x2_)),
      r'Falling 0.30 m: $t=%s$ s, $x=2.0\times%s=%s$ m \quad 1M\\$0.30<%s\leq0.60$, so the ball lands on step 2 \quad 1A' % (sf(t2_), sf(t2_), sf(x2_), sf(x2_)), '1M+1A')],
   fig=fig13)

# TS14 易：v_x、v_y 數據表
u = 2.5
tt = [0.0, 0.1, 0.2, 0.3, 0.4]
vyl = ['0'] + [sf(G * t) if G * t >= 1 else dp(G * t, 2) for t in tt[1:]]
a14 = float(vyl[4]) / 0.4
v14 = math.hypot(u, float(vyl[4]))
tb_zh = table([('$t$ / s', ['0', '0.10', '0.20', '0.30', '0.40']), ('$v_x$ / ' + MS, ['2.5'] * 5),
               ('$v_y$ / ' + MS, vyl)], hw=2.2, cw=1.2)
sq(1, T_,
   r'一個球從桌邊被水平拋出。一部數據記錄器記錄了球的速度的水平分量 $v_x$ 及垂直分量 $v_y$（向下為正），結果如下表。' + NAZ,
   r'A ball is projected horizontally from the edge of a table. A data logger records the horizontal component $v_x$ and the vertical component $v_y$ (downward positive) of its velocity, as shown in the table.' + NAE,
   [P(1, 2, r'表中 $v_x$ 的數據顯示球的水平運動是怎樣的？', r'What do the $v_x$ data show about the horizontal motion of the ball?',
      r'$v_x$ 不變，水平方向勻速運動（沒有水平加速度） \quad 1', r'$v_x$ is constant: uniform horizontal motion (no horizontal acceleration) \quad 1', '1'),
    P(2, 3, r'利用 $v_y$ 的數據求球的垂直加速度。', r'Use the $v_y$ data to find the vertical acceleration of the ball.',
      r'$v_y$ 每 0.10 s 增加約 0.98 %s \quad 1M\\$a=\dfrac{%s-0}{0.40}=%s$ %s \quad 1A' % (MS, vyl[4], sf(a14, 2), MS2),
      r'$v_y$ increases by about 0.98 %s every 0.10 s \quad 1M\\$a=\dfrac{%s-0}{0.40}=%s$ %s \quad 1A' % (MS, vyl[4], sf(a14, 2), MS2), '1M+1A'),
    P(2, 3, r'求 $t=0.40$ s 時球的速率。', r'Find the speed of the ball at $t=0.40$ s.',
      r'$v=\sqrt{2.5^2+%s^2}$ \quad 1M\\$=%s$ %s \quad 1A' % (vyl[4], sf(v14), MS),
      r'$v=\sqrt{2.5^2+%s^2}$ \quad 1M\\$=%s$ %s \quad 1A' % (vyl[4], sf(v14), MS), '1M+1A')],
   fig=tb_zh)

# TS15 中：從懸崖向上斜拋
h, u, th = 22.0, 12.0, 50.0
ux, uy = u * math.cos(math.radians(th)), u * math.sin(math.radians(th))
ttop = uy / G
T15 = (uy + math.sqrt(uy ** 2 + 2 * G * h)) / G
vyf = uy - G * T15
X15 = ux * T15
sc15 = 4.0 / h
fig15c = (PIC + r'\draw[thick] (-1.0,4.0) -- (0,4.0) -- (0,0) -- (5.9,0);' +
          poly([(ux * t * sc15, 4.0 + (uy * t - fall(t)) * sc15) for t in [T15 * i / 40 for i in range(41)]], 'thick,dashed') +
          r'\fill (0,4.0) circle (0.08);' +
          r'\draw[thick,-{Stealth[length=2.2mm]}] (0,4.0) -- (%.3f,%.3f);' % (1.5 * math.cos(math.radians(th)), 4.0 + 1.5 * math.sin(math.radians(th))) +
          r'\draw[thin,dashed] (0,4.0) -- (2.6,4.0);' +
          r'\draw[thin] (0.95,4.0) arc (0:%g:0.95);' % th +
          r'\node[font=\footnotesize,anchor=west,inner sep=1pt] at (%.3f,%.3f) {$%g^\circ$};' % (1.0 * math.cos(math.radians(th / 2)) + 0.05, 4.0 + 1.0 * math.sin(math.radians(th / 2)), th) +
          r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {12 %s};' % (1.5 * math.cos(math.radians(th)), 4.0 + 1.5 * math.sin(math.radians(th)), MS) +
          r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.4,0) -- (-0.4,4.0) node[midway,left] {22 m};' + END)
sq(2, T_,
   r'一個球以 12 %s 的速度從 22 m 高的懸崖頂以與水平成 $50^\circ$ 的角度向上拋出，最後落在崖底的地面上，如下圖所示。' % MS + NAZ + GZ,
   r'A ball is thrown upwards with a speed of 12 %s at $50^\circ$ to the horizontal from the top of a 22 m high cliff and finally lands on the ground at the foot of the cliff, as shown below.' % MS + NAE + GE,
   [P(1, 2, r'求球到達最高點所需的時間。', r'Find the time for the ball to reach its highest point.',
      r'$t=\dfrac{12\sin50^\circ}{9.81}=%s$ s \quad 1A' % sf(ttop), r'$t=\dfrac{12\sin50^\circ}{9.81}=%s$ s \quad 1A' % sf(ttop), '1A'),
    P(2, 3, r'求球的飛行時間。', r'Find the time of flight of the ball.',
      r'取向上為正：$-22=%st-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(T15)),
      r'Taking upward as positive: $-22=%st-\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(uy), sf(T15)), '1M+1A'),
    P(1, 2, r'求落地點與崖底的水平距離。', r'Find the horizontal distance of the landing point from the foot of the cliff.',
      r'$(12\cos50^\circ)(%s)=%s$ m \quad 1A' % (sf(T15), sf(X15)), r'$(12\cos50^\circ)(%s)=%s$ m \quad 1A' % (sf(T15), sf(X15)), '1A'),
    P(2, 4, r'繪畫 $v_y$（向上為正）由拋出至着地隨時間 $t$ 變化的線圖，並標示起點值、終點值及 $v_y=0$ 的時間。', r'Sketch the graph of $v_y$ (upward positive) against time $t$ from projection to landing, labelling the initial and final values and the time at which $v_y=0$.',
      r'斜率為負的直線，由 $+%s$ %s 開始，於 $t=%s$ s 穿過時間軸 \quad 1\\於 $t=%s$ s 結束，終點值 $%s$ %s \quad 1' % (sf(uy), MS, sf(ttop), sf(T15), sf(vyf), MS),
      r'A straight line of negative slope starting at $+%s$ %s, crossing the time axis at $t=%s$ s \quad 1\\ending at $t=%s$ s with final value $%s$ %s \quad 1' % (sf(uy), MS, sf(ttop), sf(T15), sf(vyf), MS), '1+1')],
   fig_zh=fig15c, fig_en=fig15c.replace('，', ', '))

# TS16 易：學生畫錯的速率–時間線圖
u = 3.0
v16 = math.hypot(u, G * 0.5)
fig16s = graph(r'$t$ / s', r'速率 / %s' % MS, 3.8, 2.2, 0.8, 8.0, lines=[([(0, 0), (0.7, 6.9)], 'very thick')])
fig16e = graph(r'$t$ / s', r'speed / %s' % MS, 3.8, 2.2, 0.8, 8.0, lines=[([(0, 0), (0.7, 6.9)], 'very thick')])
sq(1, T_,
   r'一個球以 3.0 %s 的速度從高處被水平拋出。一名學生畫出下圖，表示球的\textbf{速率}隨時間 $t$ 的變化。' % MS + NAZ + GZ,
   r'A ball is projected horizontally from a height with a speed of 3.0 %s. A student draws the graph below to show how the \textbf{speed} of the ball varies with time $t$.' % MS + NAE + GE,
   [P(1, 2, r'指出這幅線圖的一個錯誤。', r'Point out one mistake in this graph.',
      r'$t=0$ 時速率應為 3.0 %s，不是零 \quad 1' % MS, r'At $t=0$ the speed should be 3.0 %s, not zero \quad 1' % MS, '1'),
    P(2, 3, r'求 $t=0.50$ s 時球的速率。', r'Find the speed of the ball at $t=0.50$ s.',
      r'$v_y=9.81\times0.50=%s$ %s \quad 1M\\$v=\sqrt{3.0^2+%s^2}=%s$ %s \quad 1A' % (sf(G * 0.5), MS, sf(G * 0.5), sf(v16), MS),
      r'$v_y=9.81\times0.50=%s$ %s \quad 1M\\$v=\sqrt{3.0^2+%s^2}=%s$ %s \quad 1A' % (sf(G * 0.5), MS, sf(G * 0.5), sf(v16), MS), '1M+1A'),
    P(2, 3, r'描述正確的速率–時間線圖的形狀。', r'Describe the shape of the correct speed–time graph.',
      r'由 3.0 %s 開始的曲線，速率不斷增加 \quad 1\\曲線起初較平，然後愈來愈陡（斜率趨近 $g$），不是直線 \quad 1' % MS,
      r'A curve starting at 3.0 %s with the speed increasing all the time \quad 1\\It is flatter at first and becomes steeper (slope approaching $g$); it is not a straight line \quad 1' % MS, '1+1')],
   fig_zh=fig16s, fig_en=fig16e)

# TS17 中：動能–時間線圖
m, K0, Kmin = 0.25, 8.0, 2.0
u17 = math.sqrt(2 * K0 / m)
vx17 = math.sqrt(2 * Kmin / m)
th17 = math.degrees(math.acos(vx17 / u17))
uy17 = math.sqrt(u17 ** 2 - vx17 ** 2)
tt17 = uy17 / G
H17 = (K0 - Kmin) / (m * G)
Kf = lambda t: 0.5 * m * (vx17 ** 2 + (uy17 - G * t) ** 2)
fig = graph(r'$t$ / s', r'$E_\mathrm{K}$ / J', 4.4, 2.4, 1.6, 9.0,
            lines=[(curve(Kf, 0, 2 * tt17), 'very thick')],
            marks=[(0, K0, None, '8.0'), (tt17, Kmin, sf(tt17), '2.0'), (2 * tt17, K0, sf(2 * tt17), None)])
sq(2, T_,
   r'一個質量為 0.25 kg 的球從地面被斜拋，最後落回地面。下圖顯示球的動能 $E_\mathrm{K}$ 隨時間 $t$ 的變化。' + NAZ + GZ,
   r'A ball of mass 0.25 kg is projected at an angle from the ground and lands back on the ground. The graph shows how the kinetic energy $E_\mathrm{K}$ of the ball varies with time $t$.' + NAE + GE,
   [P(1, 2, r'解釋為何在最高點球的動能不是零。', r'Explain why the kinetic energy of the ball is not zero at the highest point.',
      r'在最高點球仍有水平速度（只有垂直分量為零） \quad 1', r'At the highest point the ball still has a horizontal velocity (only the vertical component is zero) \quad 1', '1'),
    P(2, 3, r'求球的速度的水平分量。', r'Find the horizontal component of the velocity of the ball.',
      r'$2.0=\frac{1}{2}(0.25)v_x^2$ \quad 1M\\$v_x=%s$ %s \quad 1A' % (sf(vx17, 2), MS),
      r'$2.0=\frac{1}{2}(0.25)v_x^2$ \quad 1M\\$v_x=%s$ %s \quad 1A' % (sf(vx17, 2), MS), '1M+1A'),
    P(2, 3, r'求球被拋出時的速率及其與水平所成的角。', r'Find the speed of projection and its angle to the horizontal.',
      r'$8.0=\frac{1}{2}(0.25)u^2$，$u=%s$ %s \quad 1A\\$\cos\theta=\dfrac{4.0}{8.0}$，$\theta=%s^\circ$ \quad 1A' % (sf(u17, 2), MS, sf(th17, 2)),
      r'$8.0=\frac{1}{2}(0.25)u^2$, $u=%s$ %s \quad 1A\\$\cos\theta=\dfrac{4.0}{8.0}$, $\theta=%s^\circ$ \quad 1A' % (sf(u17, 2), MS, sf(th17, 2)), '1A+1A'),
    P(2, 3, r'利用能量守恆求球的最大高度。', r'Use the conservation of energy to find the maximum height of the ball.',
      r'$mgH=8.0-2.0$ \quad 1M\\$H=\dfrac{6.0}{0.25\times9.81}=%s$ m \quad 1A' % sf(H17),
      r'$mgH=8.0-2.0$ \quad 1M\\$H=\dfrac{6.0}{0.25\times9.81}=%s$ m \quad 1A' % sf(H17), '1M+1A')],
   fig=fig)

# TS18 中：斜拋位置數據表
ux, uy = 6.0, 5.0
tt = [0.0, 0.2, 0.4, 0.6, 0.8, 1.0]
xl18 = ['0'] + [sf(ux * t, 2) for t in tt[1:]]
yl18 = ['0'] + [dp(uy * t - fall(t), 3) for t in tt[1:]]
uy_c = (float(yl18[2]) + fall(0.4)) / 0.4
th18 = math.degrees(math.atan2(uy_c, ux))
tt18 = uy_c / G
tb_zh = table([('$t$ / s', ['0', '0.20', '0.40', '0.60', '0.80', '1.00']), ('$x$ / m', xl18), ('$y$ / m', yl18)], hw=1.5, cw=1.15)
sq(2, T_,
   r'一個球從地面被斜拋。下表列出球在不同時刻 $t$ 離拋出點的水平距離 $x$ 及高度 $y$。' + NAZ + GZ,
   r'A ball is projected at an angle from the ground. The table lists the horizontal distance $x$ from the point of projection and the height $y$ of the ball at different times $t$.' + NAE + GE,
   [P(2, 3, r'利用表中數據，說明球的水平運動是勻速運動，並求速度的水平分量。', r'Using the data, show that the horizontal motion of the ball is uniform and find the horizontal component of its velocity.',
      r'每 0.20 s 水平移動 1.2 m，相等 \quad 1\\$v_x=\dfrac{1.2}{0.20}=6.0$ %s \quad 1A' % MS,
      r'It moves 1.2 m horizontally every 0.20 s, which is constant \quad 1\\$v_x=\dfrac{1.2}{0.20}=6.0$ %s \quad 1A' % MS, '1+1A'),
    P(2, 3, r'利用 $t=0.40$ s 的數據，求球的初速的垂直分量 $u_y$。', r'Using the data at $t=0.40$ s, find the vertical component $u_y$ of the initial velocity.',
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (yl18[2], sf(uy_c, 2), MS),
      r'$%s=u_y(0.40)-\frac{1}{2}(9.81)(0.40)^2$ \quad 1M\\$u_y=%s$ %s \quad 1A' % (yl18[2], sf(uy_c, 2), MS), '1M+1A'),
    P(1, 2, r'求拋射角。', r'Find the angle of projection.',
      r'$\theta=\tan^{-1}\dfrac{5.0}{6.0}=%s^\circ$ \quad 1A' % dp(th18, 1), r'$\theta=\tan^{-1}\dfrac{5.0}{6.0}=%s^\circ$ \quad 1A' % dp(th18, 1), '1A'),
    P(1, 2, r'表中最大的 $y$ 值出現在 $t=0.60$ s。求球真正到達最高點的時間。', r'The largest value of $y$ in the table occurs at $t=0.60$ s. Find the time at which the ball actually reaches its highest point.',
      r'$t=\dfrac{5.0}{9.81}=%s$ s \quad 1A' % sf(tt18), r'$t=\dfrac{5.0}{9.81}=%s$ s \quad 1A' % sf(tt18), '1A')],
   fig=tb_zh)

# TS19 易：不同速率從同一桌邊滾出
R2 = 0.90
fig19p = (PIC + r'\draw[thick] (-1.2,2.0) -- (0,2.0) -- (0,0) -- (5.0,0);' +
          poly(curve(lambda x: 2.0 * (1 - (x / 3.0) ** 2), 0, 3.0), 'thick,dashed') + r'\fill (0,2.0) circle (0.08);' +
          r'\fill (3.0,0) circle (0.06);' +
          r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,-0.35) -- (3.0,-0.35) node[midway,below] {0.90 m};' + END)
fig19z = fig19p.replace(END, r'\node[above] at (-0.6,2.0) {2.0 %s};' % MS + END)
sq(1, T_,
   r'一個彈珠以 2.0 %s 的速度從桌邊水平滾出，落在離桌邊 0.90 m 的地上，路徑如下圖所示。' % MS + NAZ,
   r'A marble rolls horizontally off the edge of a table at 2.0 %s and lands on the floor 0.90 m from the edge of the table. Its path is shown below.' % MS + NAE,
   [P(2, 3, r'若彈珠以 3.0 %s 從同一桌邊滾出，它在空中的時間會比原來長、短還是相同？解釋你的答案。' % MS, r'If the marble rolls off the same edge at 3.0 %s, will its time in the air be longer than, shorter than or the same as before? Explain your answer.' % MS,
      r'相同 \quad 1A\\下落時間只由桌高（垂直運動）決定，與水平速度無關 \quad 1', r'The same \quad 1A\\The time of fall depends only on the table height (vertical motion), not on the horizontal velocity \quad 1', '1A+1'),
    P(1, 2, r'求彈珠以 3.0 %s 滾出時的落地點與桌邊的距離。' % MS, r'Find the distance of the landing point from the edge when the marble rolls off at 3.0 %s.' % MS,
      r'$0.90\times\dfrac{3.0}{2.0}=%s$ m \quad 1A' % sf(R2 * 1.5), r'$0.90\times\dfrac{3.0}{2.0}=%s$ m \quad 1A' % sf(R2 * 1.5), '1A'),
    P(1, 2, r'若彈珠以 1.0 %s 滾出，其路徑與圖中路徑比較有何不同？' % MS, r'If the marble rolls off at 1.0 %s, how would its path differ from the one shown?' % MS,
      r'路徑較陡（彎得較急），落在離桌邊 0.45 m 處 \quad 1', r'The path is steeper (curves more sharply) and lands 0.45 m from the edge \quad 1', '1')],
   fig_zh=fig19z, fig_en=fig19z)

# TS20 中：頻閃數據求 g（不同時距）
Tf = 0.060
yv = [fall(i * Tf) * 1000 for i in range(5)]
yl20 = ['0'] + [dp(v, 1) for v in yv[1:]]
dif = [float(yl20[i + 1]) - float(yl20[i]) for i in range(4)]
inc = (dif[3] - dif[0]) / 3
g20 = inc / 1000 / Tf ** 2
tb_zh = table([('影像', ['1', '2', '3', '4', '5']), ('下落距離 / mm', yl20)], hw=2.7, cw=1.2)
tb_en = table([('image', ['1', '2', '3', '4', '5']), ('distance fallen / mm', yl20)], hw=3.4, cw=1.2)
sq(2, T_,
   r'一名學生拍攝一個平拋球的頻閃照片，相鄰兩次閃光相隔 0.060 s。相鄰影像的水平距離都是 7.5 cm。他量度每個影像與第 1 個影像（拋出的一刻）的垂直距離，結果如下表。' + NAZ,
   r'A student takes a stroboscopic photograph of a horizontally projected ball. Successive flashes are 0.060 s apart. The horizontal distance between successive images is always 7.5 cm. He measures the vertical distance of each image from the 1st image (at the moment of projection), as shown in the table.' + NAE,
   [P(2, 3, r'計算相鄰影像之間的垂直距離，並說明它們如何變化。', r'Calculate the vertical distances between successive images and state how they change.',
      r'%s mm \quad 1A\\每次增加約相同的數值（約 %s mm） \quad 1' % ('、'.join(dp(x, 1) for x in dif), dp(inc, 1)),
      r'%s mm \quad 1A\\They increase by about the same amount each time (about %s mm) \quad 1' % (', '.join(dp(x, 1) for x in dif), dp(inc, 1)), '1A+1'),
    P(2, 3, r'已知相鄰垂直距離的增量等於 $gT^2$（$T$ 為閃光時距），求 $g$。', r'Given that the increase in successive vertical distances equals $gT^2$ ($T$ is the flash interval), find $g$.',
      r'$g=\dfrac{%s\times10^{-3}}{(0.060)^2}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(inc, 1), sf(g20), MS2),
      r'$g=\dfrac{%s\times10^{-3}}{(0.060)^2}$ \quad 1M\\$=%s$ %s \quad 1A' % (dp(inc, 1), sf(g20), MS2), '1M+1A'),
    P(1, 2, r'求球的水平速度。', r'Find the horizontal velocity of the ball.',
      r'$\dfrac{0.075}{0.060}=1.25$ %s \quad 1A' % MS, r'$\dfrac{0.075}{0.060}=1.25$ %s \quad 1A' % MS, '1A')],
   fig_zh=tb_zh, fig_en=tb_en)

# ---- S（traj）----
h, u = 1.8, 4.0
t = math.sqrt(2 * h / G)
s(1, T_, 3, 4,
  r'一個球以 4.0 %s 的速度從 1.8 m 高的平台邊緣被水平拋出。' % MS + NAZ + GZ + '求球的水平射程。',
  r'A ball is projected horizontally with a speed of 4.0 %s from the edge of a platform 1.8 m high.' % MS + NAE + GE + ' Find the horizontal range of the ball.',
  r'$1.8=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$R=4.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(u * t)),
  r'$1.8=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$R=4.0\times%s=%s$ m \quad 1A' % (sf(t), sf(t), sf(u * t)))

vy = 6.0
t = vy / G
s(1, T_, 3, 4,
  r'一個球從高處被水平拋出。' + NAZ + GZ + '當球的速度的垂直分量達到 6.0 %s 時，球已在空中多久？在這段時間內球下落了多少？' % MS,
  r'A ball is projected horizontally from a height.' + NAE + GE + ' When the vertical component of its velocity reaches 6.0 %s, how long has the ball been in the air, and how far has it fallen during this time?' % MS,
  r'$t=\dfrac{6.0}{9.81}=%s$ s \quad 1A\\$y=\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(fall(t))),
  r'$t=\dfrac{6.0}{9.81}=%s$ s \quad 1A\\$y=\frac{1}{2}(9.81)(%s)^2$ \quad 1M\\$=%s$ m \quad 1A' % (sf(t), sf(t), sf(fall(t))))

Tf, gap = 0.050, 0.060
s(1, T_, 3, 4,
  r'在一個平拋球的頻閃照片中，閃光燈每隔 0.050 s 閃光一次，相鄰影像的水平距離為 6.0 cm。第 1 個影像是球被拋出的一刻。' + NAZ + GZ + '求球的水平速度，以及第 1 個與第 5 個影像之間的垂直距離。',
  r'In a stroboscopic photograph of a horizontally projected ball, the lamp flashes every 0.050 s and successive images are 6.0 cm apart horizontally. The 1st image is at the moment of projection.' + NAE + GE + ' Find the horizontal velocity of the ball and the vertical distance between the 1st and the 5th images.',
  r'$u=\dfrac{0.060}{0.050}=1.2$ %s \quad 1A\\$t=4\times0.050=0.20$ s \quad 1M\\$y=\frac{1}{2}(9.81)(0.20)^2=%s$ m \quad 1A' % (MS, sf(fall(0.2))),
  r'$u=\dfrac{0.060}{0.050}=1.2$ %s \quad 1A\\$t=4\times0.050=0.20$ s \quad 1M\\$y=\frac{1}{2}(9.81)(0.20)^2=%s$ m \quad 1A' % (MS, sf(fall(0.2))))

X, Y = 1.2, 0.45
t = math.sqrt(2 * Y / G)
s(2, T_, 3, 4,
  r'一個球從 O 點被水平拋出，其軌跡通過 O 點水平方向 1.2 m、垂直下方 0.45 m 的一點。' + NAZ + GZ + '求球被拋出時的速率。',
  r'A ball is projected horizontally from point O and its path passes through a point 1.2 m horizontally from O and 0.45 m vertically below O.' + NAE + GE + ' Find the speed of projection.',
  r'$0.45=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{1.2}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(X / t), MS),
  r'$0.45=\frac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\$u=\dfrac{1.2}{%s}=%s$ %s \quad 1A' % (sf(t), sf(t), sf(X / t), MS))

u, th = 18.0, 50.0
uy = u * math.sin(math.radians(th))
s(1, T_, 2, 3,
  r'一個球以 18 %s 的速度從地面以與水平成 $50^\circ$ 的角度被拋出。' % MS + NAZ + GZ + '求球的最大高度。',
  r'A ball is projected from the ground with a speed of 18 %s at $50^\circ$ to the horizontal.' % MS + NAE + GE + ' Find the maximum height of the ball.',
  r'$u_y=18\sin50^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), MS, sf(uy ** 2 / (2 * G))),
  r'$u_y=18\sin50^\circ=%s$ %s \quad 1M\\$H=\dfrac{u_y^2}{2g}=%s$ m \quad 1A' % (sf(uy), MS, sf(uy ** 2 / (2 * G))))

uy, ux = 7.0, 5.0
T6 = 2 * uy / G
fig = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.4, 1.4, 1.8, 8.0, ymin=-8.0,
            lines=[([(0, uy), (T6, -uy)], 'very thick')], marks=[(0, uy, None, '7.0'), (T6, -uy, '$T$', '$-7.0$')])
s(2, T_, 3, 4,
  r'一個球從地面被斜拋，最後落回地面，速度的水平分量為 5.0 %s。下圖顯示其速度的垂直分量 $v_y$（向上為正）隨時間 $t$ 的變化，$T$ 為飛行時間。' % MS + NAZ + GZ + '求 $T$ 及球的水平射程。',
  r'A ball is projected at an angle from the ground and lands back on the ground. The horizontal component of its velocity is 5.0 %s. The graph shows how the vertical component $v_y$ (upward positive) varies with time $t$, where $T$ is the time of flight.' % MS + NAE + GE + ' Find $T$ and the horizontal range of the ball.',
  r'斜率 $=-9.81$：$T=\dfrac{7.0-(-7.0)}{9.81}$ \quad 1M\\$T=%s$ s \quad 1A\\射程 $=5.0\times%s=%s$ m \quad 1A' % (sf(T6), sf(T6), sf(ux * T6)),
  r'Slope $=-9.81$: $T=\dfrac{7.0-(-7.0)}{9.81}$ \quad 1M\\$T=%s$ s \quad 1A\\range $=5.0\times%s=%s$ m \quad 1A' % (sf(T6), sf(T6), sf(ux * T6)),
  fig=fig)

m, u, th = 0.40, 12.0, 35.0
vx = u * math.cos(math.radians(th))
s(2, T_, 2, 3,
  r'一個質量為 0.40 kg 的球以 12 %s 的速度從地面以與水平成 $35^\circ$ 的角度被拋出。' % MS + NAZ + '求球在最高點的動能。',
  r'A ball of mass 0.40 kg is projected from the ground with a speed of 12 %s at $35^\circ$ to the horizontal.' % MS + NAE + ' Find the kinetic energy of the ball at its highest point.',
  r'最高點速率 $=12\cos35^\circ=%s$ %s \quad 1M\\$E_\mathrm{K}=\frac{1}{2}(0.40)(%s)^2=%s$ J \quad 1A' % (sf(vx), MS, sf(vx), sf(0.5 * m * vx ** 2)),
  r'Speed at the top $=12\cos35^\circ=%s$ %s \quad 1M\\$E_\mathrm{K}=\frac{1}{2}(0.40)(%s)^2=%s$ J \quad 1A' % (sf(vx), MS, sf(vx), sf(0.5 * m * vx ** 2)))

y1, x1, x2 = 0.30, 0.60, 0.90
s(1, T_, 2, 3,
  r'一個球從高處被水平拋出。當球的水平位移為 0.60 m 時，它已下落了 0.30 m。' + NAZ + '求球的水平位移為 0.90 m 時共下落了多少。（假設球仍未着地。）',
  r'A ball is projected horizontally from a height. When its horizontal displacement is 0.60 m, it has fallen 0.30 m.' + NAE + ' Find the total distance fallen when its horizontal displacement is 0.90 m. (Assume the ball has not landed.)',
  r'$y\propto x^2$ \quad 1M\\$y=0.30\times\left(\dfrac{0.90}{0.60}\right)^2=%s$ m \quad 1A' % sf(y1 * (x2 / x1) ** 2),
  r'$y\propto x^2$ \quad 1M\\$y=0.30\times\left(\dfrac{0.90}{0.60}\right)^2=%s$ m \quad 1A' % sf(y1 * (x2 / x1) ** 2))

fig = graph(r'$u$ / %s' % MS, r'$R$ / m', 4.4, 2.4, 5.0, 1.8,
            lines=[([(0, 0), (5.0, 1.75)], 'very thick')], marks=[(4.0, 1.40, '4.0', '1.40')])
tsl = 1.40 / 4.0
s(2, T_, 2, 3,
  r'一個球每次從同一桌邊以不同速率 $u$ 被水平射出，水平射程 $R$ 與 $u$ 的關係如下圖所示。' + NAZ + GZ + '求桌面離地面的高度。',
  r'A ball is fired horizontally at different speeds $u$ from the same table edge. The relation between the horizontal range $R$ and $u$ is shown below.' + NAE + GE + ' Find the height of the table top above the floor.',
  r'飛行時間 = 斜率 $=\dfrac{1.40}{4.0}=%s$ s \quad 1M\\$h=\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1A' % (sf(tsl), sf(tsl), sf(0.5 * G * tsl ** 2)),
  r'Time of flight = slope $=\dfrac{1.40}{4.0}=%s$ s \quad 1M\\$h=\frac{1}{2}(9.81)(%s)^2=%s$ m \quad 1A' % (sf(tsl), sf(tsl), sf(0.5 * G * tsl ** 2)),
  fig=fig)

u, th, t = 20.0, 25.0, 1.5
xx = u * math.cos(math.radians(th)) * t
s(1, T_, 2, 3,
  r'一支箭以 20 %s 的速度以與水平成 $25^\circ$ 的角度向上射出。' % MS + NAZ + '求射出後 1.5 s 箭的水平位移（假設箭仍在空中）。',
  r'An arrow is shot upwards with a speed of 20 %s at $25^\circ$ to the horizontal.' % MS + NAE + ' Find the horizontal displacement of the arrow 1.5 s after it is shot (assume it is still in the air).',
  r'$u_x=20\cos25^\circ=%s$ %s \quad 1M\\$x=%s\times1.5=%s$ m \quad 1A' % (sf(u * math.cos(math.radians(th))), MS, sf(u * math.cos(math.radians(th))), sf(xx)),
  r'$u_x=20\cos25^\circ=%s$ %s \quad 1M\\$x=%s\times1.5=%s$ m \quad 1A' % (sf(u * math.cos(math.radians(th))), MS, sf(u * math.cos(math.radians(th))), sf(xx)))

ttop, vx = 0.30, 2.4
uy = G * ttop
u11 = math.hypot(vx, uy)
th11 = math.degrees(math.atan2(uy, vx))
s(3, T_, 3, 4,
  r'在一個斜拋球的頻閃照片中，球在拋出後 0.30 s 到達最高點，相鄰影像的水平距離顯示球的水平速度為 2.4 %s。' % MS + NAZ + GZ + '求球被拋出時的速率及拋射角。',
  r'In a stroboscopic photograph of a ball projected at an angle, the ball reaches its highest point 0.30 s after projection, and the horizontal spacing of the images shows a horizontal velocity of 2.4 %s.' % MS + NAE + GE + ' Find the speed of projection and the angle of projection.',
  r'$u_y=9.81\times0.30=%s$ %s \quad 1M\\$u=\sqrt{2.4^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{2.4}=%s^\circ$ \quad 1A' % (sf(uy), MS, sf(uy), sf(u11), MS, sf(uy), dp(th11, 1)),
  r'$u_y=9.81\times0.30=%s$ %s \quad 1M\\$u=\sqrt{2.4^2+%s^2}=%s$ %s \quad 1A\\$\theta=\tan^{-1}\dfrac{%s}{2.4}=%s^\circ$ \quad 1A' % (sf(uy), MS, sf(uy), sf(u11), MS, sf(uy), dp(th11, 1)))

u = 5.0
s(2, T_, 2, 3,
  r'一個球以 5.0 %s 的速度從高處被水平拋出。' % MS + NAZ + GZ + r'拋出後多久，球的速度方向與水平成 $45^\circ$？',
  r'A ball is projected horizontally from a height with a speed of 5.0 %s.' % MS + NAE + GE + r' How long after projection does the velocity of the ball make an angle of $45^\circ$ with the horizontal?',
  r'$45^\circ$ 時 $v_y=v_x=5.0$ %s \quad 1M\\$t=\dfrac{5.0}{9.81}=%s$ s \quad 1A' % (MS, sf(u / G)),
  r'At $45^\circ$, $v_y=v_x=5.0$ %s \quad 1M\\$t=\dfrac{5.0}{9.81}=%s$ s \quad 1A' % (MS, sf(u / G)))

fig = graph(r'$t$ / s', r'$v_y$ / %s' % MS, 4.0, 2.4, 1.0, 9.0,
            lines=[([(0, 0), (0.80, 8.0)], 'very thick')], marks=[(0.80, 8.0, '0.80', '8.0')])
s(1, T_, 2, 3,
  r'在某行星表面（沒有大氣），一個球從懸崖頂被水平拋出，0.80 s 後着地。下圖顯示球的速度的垂直分量 $v_y$（向下為正）隨時間 $t$ 的變化。求懸崖的高度。',
  r'On the surface of a planet with no atmosphere, a ball is projected horizontally from the top of a cliff and lands 0.80 s later. The graph shows how the vertical component of its velocity $v_y$ (downward positive) varies with time $t$. Find the height of the cliff.',
  r'高度 = 線下面積 $=\frac{1}{2}(0.80)(8.0)$ \quad 1M\\$=3.2$ m \quad 1A',
  r'height = area under the graph $=\frac{1}{2}(0.80)(8.0)$ \quad 1M\\$=3.2$ m \quad 1A',
  fig=fig)


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = {}
    for q in Q:
        kinds[(q['topic'], q['kind'])] = kinds.get((q['topic'], q['kind']), 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
            assert not ('fig' in q and 'fig_zh' in q)
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            assert '{w' not in q.get(k, '') and '<br>' not in q.get(k, '')
    assert kinds == {('indep', 'MC'): 17, ('indep', 'SQ'): 10, ('indep', 'S'): 7,
                     ('traj', 'MC'): 33, ('traj', 'SQ'): 20, ('traj', 'S'): 13}, kinds
    d = [q['diff'] for q in Q]
    assert 25 <= d.count(1) <= 35 and 45 <= d.count(2) <= 55 and 15 <= d.count(3) <= 25, (d.count(1), d.count(2), d.count(3))
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(11 <= let.count(c) <= 14 for c in 'ABCD'), [let.count(c) for c in 'ABCD']
    return d, let


_D, _L = _selfcheck()

if __name__ == '__main__':
    print('題數', len(Q), '難度', [_D.count(i) for i in (1, 2, 3)], 'MC 答案', [_L.count(c) for c in 'ABCD'],
          '有圖', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q or any('fig' in p for p in q.get('parts', []))))
