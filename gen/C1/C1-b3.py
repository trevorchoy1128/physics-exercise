# C1 新題（批次 C1-b3）：平面鏡成像作圖（由像點畫反射光線）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'draw': {'zh': '成像作圖', 'en': 'Ray diagrams for plane mirrors'}}
T = 'draw'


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


def g(x):
    """整數或簡單小數的顯示（去掉多餘的 0）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


# ---------------- 幾何 ----------------
def reflect(P, A, B):
    """P 對直線 AB 的鏡像。"""
    ax, ay = A; bx, by = B
    dx, dy = bx - ax, by - ay
    t = ((P[0] - ax) * dx + (P[1] - ay) * dy) / (dx * dx + dy * dy)
    fx, fy = ax + t * dx, ay + t * dy
    return (2 * fx - P[0], 2 * fy - P[1])


def meet(P, Q, A, B):
    """直線 PQ 與直線 AB 的交點。"""
    x1, y1 = P; x2, y2 = Q; x3, y3 = A; x4, y4 = B
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def near(P, Q, tol=1e-9):
    return abs(P[0] - Q[0]) < tol and abs(P[1] - Q[1]) < tol


def dist(P, Q):
    return math.hypot(P[0] - Q[0], P[1] - Q[1])


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
U = 0.5  # 方格每格 0.5 cm（正方形）


class Fig:
    def __init__(self, u=U):
        self.u = u
        self.s = ''

    def c(self, p):
        return '(%.3f,%.3f)' % (p[0] * self.u, p[1] * self.u)

    def grid(self, x0, y0, x1, y1):
        self.s += r'\draw[gray!50,line width=0.3pt,step=%.3f] %s grid %s;' % (self.u, self.c((x0, y0)), self.c((x1, y1)))
        return self

    def mirror(self, A, B, back, hatch=True):
        """平面鏡 AB；back 為鏡後一點（決定斜線方向）。"""
        u = self.u
        ax, ay = A[0] * u, A[1] * u
        bx, by = B[0] * u, B[1] * u
        L = math.hypot(bx - ax, by - ay)
        tx, ty = (bx - ax) / L, (by - ay) / L
        nx, ny = -ty, tx
        if (back[0] * u - ax) * nx + (back[1] * u - ay) * ny < 0:
            nx, ny = -nx, -ny
        if hatch:
            n = int(L / 0.22)
            for i in range(n + 1):
                px, py = ax + tx * (0.05 + i * (L - 0.1) / max(n, 1)), ay + ty * (0.05 + i * (L - 0.1) / max(n, 1))
                self.s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 0.17 * nx - 0.12 * tx, py + 0.17 * ny - 0.12 * ty)
        self.s += r'\draw[line width=1.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ax, ay, bx, by)
        return self

    def dot(self, P, lab=None, pos='left', hollow=False, size=1.8):
        if hollow:
            self.s += r'\draw[fill=white] %s circle (%.1fpt);' % (self.c(P), size)
        else:
            self.s += r'\fill %s circle (%.1fpt);' % (self.c(P), size)
        if lab:
            self.s += r'\node[%s,inner sep=2.5pt] at %s {%s};' % (pos, self.c(P), lab)
        return self

    def label(self, P, txt, pos='', opt=''):
        self.s += r'\node[%s%s] at %s {%s};' % (pos, (',' + opt) if opt else '', self.c(P), txt)
        return self

    def ray(self, *pts, opt='thick', arrows=True):
        for P, Q in zip(pts[:-1], pts[1:]):
            M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
            if arrows:
                self.s += r'\draw[%s,-{Stealth[length=2.3mm]}] %s -- %s;' % (opt, self.c(P), self.c(M))
                self.s += r'\draw[%s] %s -- %s;' % (opt, self.c(M), self.c(Q))
            else:
                self.s += r'\draw[%s] %s -- %s;' % (opt, self.c(P), self.c(Q))
        return self

    def back(self, *pts):
        """反向箭咀（錯誤示範用）：箭咀指向第一點。"""
        for P, Q in zip(pts[:-1], pts[1:]):
            M = ((P[0] + Q[0]) / 2, (P[1] + Q[1]) / 2)
            self.s += r'\draw[thick,-{Stealth[length=2.3mm]}] %s -- %s;' % (self.c(Q), self.c(M))
            self.s += r'\draw[thick] %s -- %s;' % (self.c(M), self.c(P))
        return self

    def dash(self, P, Q, opt='thick'):
        self.s += r'\draw[%s,dashed] %s -- %s;' % (opt, self.c(P), self.c(Q))
        return self

    def line(self, P, Q, opt='thick'):
        self.s += r'\draw[%s] %s -- %s;' % (opt, self.c(P), self.c(Q))
        return self

    def arrow(self, P, Q, lab=None, pos='left', dashed=False, labP=None):
        """箭咀形物體（P 為底，Q 為頂）；dashed=True 為像。"""
        self.s += r'\draw[line width=1.3pt,%s-{Stealth[length=2.6mm,width=2.2mm]}] %s -- %s;' % ('dashed,' if dashed else '', self.c(P), self.c(Q))
        if lab:
            self.s += r'\node[%s,inner sep=2.5pt] at %s {%s};' % (pos, self.c(Q), lab)
        if labP:
            self.s += r'\node[%s,inner sep=2.5pt] at %s {%s};' % (pos, self.c(P), labP)
        return self

    def eye(self, P, ang=0, lab='E', pos='below', k=1.0):
        """眼睛（側視），望向 ang 方向（度）；P 為眼睛中心（光線終點）。"""
        x, y = P[0] * self.u, P[1] * self.u
        self.s += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f,scale=%.2f]'
                   r'\draw[line width=0.7pt,fill=white] (0.2,0) .. controls (0.08,0.2) and (-0.2,0.2) .. (-0.3,0.0) '
                   r'.. controls (-0.2,-0.2) and (0.08,-0.2) .. (0.2,0);'
                   r'\draw[line width=0.5pt,fill=gray!35] (0.06,0) circle (0.1);'
                   r'\fill (0.08,0) circle (0.045);\end{scope}') % (x, y, ang, k)
        if lab:
            self.s += r'\node[%s,inner sep=%.1fpt] at (%.3f,%.3f) {%s};' % (pos, 6 * k + 1, x, y, lab)
        return self

    def raw(self, s):
        self.s += s
        return self

    def out(self, opt=''):
        return (PIC if not opt else PIC.replace(']', ',' + opt + ']', 1)) + self.s + END


# ---------------- MC helper ----------------
CHECK = []
Q = []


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
    Q.append(d)
    return d


def mcl(diff, zh, en, labs, ans, why_zh, why_en, **kw):
    """選點題：選項為圖中四個標籤 labs，答案為 ans。"""
    letter = 'ABCD'[labs.index(ans)]
    return mc(diff, zh, en, ans, [x for x in labs if x != ans], letter, why_zh, why_en, **kw)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


GRID1 = ('方格每格代表 1 cm。', 'Each square of the grid represents 1 cm.')

# =====================================================================
# MC
# =====================================================================

# ---- MC1 易：平放鏡（地面鏡）找像點 ----
M1, M2 = (1, 1), (11, 1)
O = (4, 5)
I = reflect(O, M1, M2)
pts = {'A': (4, 1), 'B': (4, -1), 'C': (4, -3), 'D': (7, -3)}
assert near(pts['C'], I)
f = Fig().grid(0, -4, 12, 7).mirror(M1, M2, (5, 0)).dot(O, 'O', 'right')
for k, p in pts.items():
    f.dot(p, k, 'right' if k != 'A' else 'above right', hollow=True)
mcl(1, r'一塊平面鏡平放在地上（側視圖，如下）。O 為鏡上方的一個點物體。A、B、C、D 四點中，哪一點是 O 的像的位置？',
    r'A plane mirror lies flat on the floor (side view below). O is a point object above the mirror. Which of the points A, B, C and D is the position of the image of O?',
    list('ABCD'), 'C',
    r'像與物對鏡面對稱：由 O 向鏡面作垂線，像在鏡下 4 格（與 O 在鏡上 4 格相同），即 C。A：以為像在鏡面上；B：像距只取物距一半；D：像不在 O 的垂線上。',
    r'The image is symmetrical to the object about the mirror: on the perpendicular from O to the mirror, 4 squares below the mirror (O is 4 squares above it), i.e. C. A: the image is wrongly taken to be on the mirror surface; B: only half the object distance is used; D: the image is not on the perpendicular through O.',
    fig=f.out())

# ---- MC2 中：45° 鏡找像點（鏡沿 x+y=12，O 離鏡 3 個對角格）----
M1, M2 = (2, 10), (12, 0)        # x + y = 12
O = (4, 2)
I = reflect(O, M1, M2)
Fm = reflect(((O[0] + I[0]) / 2, (O[1] + I[1]) / 2), M1, M2)   # 垂足（在鏡上）
k2 = round(dist(O, Fm) / math.sqrt(2))                          # 對角格數
assert near(I, (10, 8)) and near(Fm, (7, 5)) and abs(dist(O, Fm) - k2 * math.sqrt(2)) < 1e-9 and k2 == 3
Xh = meet(O, (O[0] + 1, O[1]), M1, M2)                           # 水平線與鏡的交點
pts = {'A': (2 * Xh[0] - O[0], O[1]), 'B': (Fm[0] + (k2 + 1) * 1, Fm[1] + (k2 + 1) * 1), 'C': Fm, 'D': I}
assert near(pts['A'], (16, 2)) and near(pts['B'], (11, 9))
f = Fig().grid(0, 0, 16, 10).mirror(M1, M2, (10, 6)).dot(O, 'O', 'left')
for k, p in pts.items():
    f.dot(p, k, {'A': 'above', 'B': 'right', 'C': 'below left', 'D': 'right'}[k], hollow=True)
mcl(2, r'下圖繪於方格上，一塊平面鏡與格線成 $45^\circ$。A、B、C、D 四點中，哪一點是點物體 O 的像的位置？',
    r'The figure is drawn on a grid. A plane mirror makes $45^\circ$ with the grid lines. Which of the points A, B, C and D is the position of the image of the point object O?',
    list('ABCD'), 'D',
    r'像在由 O 到鏡面的垂線上，即沿格子的對角線方向（向右上），鏡前、鏡後距離相等：O 沿對角線走 %d 格對角到達鏡面上的 C，再走 %d 格對角到 D。A：沿水平方向量度距離（O 與鏡的水平距離是 %d 格，但垂線不是水平線）；B：鏡後走了 %d 格對角，距離太遠；C：在鏡面上。' % (k2, k2, round(Xh[0] - O[0]), k2 + 1),
    r'The image lies on the perpendicular from O to the mirror, i.e. along a diagonal of the squares (towards the upper right), at equal distances in front of and behind the mirror: from O, %d diagonal steps reach C on the mirror, and %d more reach D. A: the distance is measured horizontally (O is %d squares from the mirror horizontally, but the perpendicular is not horizontal); B: %d diagonal steps behind the mirror, too far; C: on the mirror surface.' % (k2, k2, round(Xh[0] - O[0]), k2 + 1),
    fig=f.out())

# ---- MC3 易：直立鏡，由像點找反射點 ----
M1, M2 = (6, 0), (6, 8)
O, E = (3, 7), (0, 1)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 5))
pts = {'P': (6, 7), 'Q': (6, 5), 'R': (6, 4), 'S': (6, 1)}
f = Fig().grid(-1, 0, 11, 8).mirror(M1, M2, (7, 4)).dot(O, 'O', 'above').eye(E, 30, 'E', 'below')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True, size=1.6)
mcl(1, r'下圖為俯視圖，繪於方格上。眼睛在 E 看見點物體 O 在平面鏡中的像。由 O 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'The figure is a top view drawn on a grid. The eye at E sees the image of the point object O in the plane mirror. At which point on the mirror is the ray from O, which enters the eye after reflection, reflected?',
    list('PQRS'), 'Q',
    r'先找像 I：在鏡後 3 格、與 O 同一行。連 I 與 E 的直線交鏡面於 Q（由 I 到 E 橫移 9 格、下降 6 格；到鏡面時橫移 3 格，下降 $\dfrac{3}{9}\times6=2$ 格）。P：正對 O 的點；R：O 與 E 高度的中點；S：正對 E 的點。',
    r'First locate the image I: 3 squares behind the mirror, on the same row as O. The line joining I and E cuts the mirror at Q (from I to E the line goes 9 squares across and 6 squares down; at the mirror it has gone 3 across and $\dfrac{3}{9}\times6=2$ down). P: the point directly opposite O; R: the point midway between the levels of O and E; S: the point directly opposite E.',
    fig=f.out())

# ---- MC4 中：平放鏡（側視），由像點找反射點 ----
M1, M2 = (0, 0), (12, 0)
O, E = (2, 6), (10, 2)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (8, 0))
pts = {'P': (2, 0), 'Q': (6, 0), 'R': (8, 0), 'S': (10, 0)}
f = Fig().grid(0, -1, 12, 7).mirror(M1, M2, (5, -1)).dot(O, 'O', 'above').eye(E, 225, 'E', 'above right')
for k, p in pts.items():
    f.dot(p, k, 'above', hollow=True, size=1.6)
mcl(2, r'一塊平面鏡平放在桌上（側視圖，如下）。眼睛在 E 看見點物體 O 在鏡中的像。由 O 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'A plane mirror lies flat on a table (side view below). The eye at E sees the image of the point object O in the mirror. At which point on the mirror is the ray from O, which enters the eye after reflection, reflected?',
    list('PQRS'), 'R',
    r'像 I 在 P 點正下方、鏡下 6 格。連 I 與 E：由 I 到 E 橫移 8 格、上升 8 格；上升 6 格到達鏡面時橫移 6 格，即 R。P：O 的正下方；Q：O 與 E 橫向位置的中點；S：E 的正下方。',
    r'The image I is directly below P, 6 squares below the mirror. Join I and E: from I to E the line goes 8 squares across and 8 squares up; after rising 6 squares it reaches the mirror having gone 6 squares across, i.e. R. P: directly below O; Q: midway between O and E horizontally; S: directly below E.',
    fig=f.out())

# ---- MC5 易：已知入射點，反射光線經過哪一點（直立鏡）----
M1, M2 = (5, 0), (5, 9)
O, X = (1, 2), (5, 4)
I = reflect(O, M1, M2)
d = (X[0] - I[0], X[1] - I[1])
C = (X[0] + d[0], X[1] + d[1])
assert near(C, (1, 6))
pts = {'A': (1, 8), 'B': (1, 6), 'C': (1, 4), 'D': (3, 8)}
f = Fig().grid(0, 0, 9, 9).mirror(M1, M2, (6, 4)).dot(O, 'O', 'below').ray(O, X).dot(X, 'X', 'right', size=1.4)
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True)
mcl(1, r'下圖繪於方格上。由點物體 O 發出的一條光線射到平面鏡上的 X 點。反射光線會經過 A、B、C、D 哪一點？',
    r'The figure is drawn on a grid. A ray from the point object O strikes the plane mirror at X. Through which of the points A, B, C and D will the reflected ray pass?',
    list('ABCD'), 'B',
    r'像 I 在鏡後 4 格、與 O 同高。反射光線看來由 I 發出，所以沿 I 經 X 的直線前進：由 I 到 X 橫移 4 格、上升 2 格，再橫移 4 格、上升 2 格便到 B。（亦可用反射角 = 入射角檢查：入射光線每橫移 2 格上升 1 格，反射光線亦然。）C：以為反射光線沿法線；A、D：反射角不等於入射角。',
    r'The image I is 4 squares behind the mirror, level with O. The reflected ray appears to come from I, so it travels along the line from I through X: from I to X it goes 4 across and 2 up, and another 4 across and 2 up reaches B. (Check: the incident ray rises 1 square for every 2 across, and so does the reflected ray, so the angles are equal.) C: the reflected ray is wrongly taken along the normal; A, D: the angle of reflection is not equal to the angle of incidence.',
    fig=f.out())

# ---- MC6 中：湖面（平放鏡），反射光線經過哪一點 ----
M1, M2 = (0, 0), (11, 0)
L, X = (1, 6), (4, 0)
I = reflect(L, M1, M2)
d = (X[0] - I[0], X[1] - I[1])
C = (X[0] + d[0], X[1] + d[1])
assert near(C, (7, 6))
pts = {'A': (10, 6), 'B': (4, 6), 'C': (6, 6), 'D': (7, 6)}
f = Fig().grid(0, -1, 11, 7).mirror(M1, M2, (5, -1)).dot(L, 'L', 'left').ray(L, X).dot(X, 'X', 'below', size=1.4)
for k, p in pts.items():
    f.dot(p, k, 'above', hollow=True)
mcl(2, r'晚上，平靜的湖面可視為一塊平面鏡（側視圖，繪於方格上）。由街燈 L 發出的一條光線射到湖面上的 X 點。反射光線會經過哪一點？',
    r'At night, the calm surface of a lake can be regarded as a plane mirror (side view, drawn on a grid). A ray from a street lamp L strikes the water surface at X. Through which point will the reflected ray pass?',
    list('ABCD'), 'D',
    r'L 的像 I 在 L 正下方、湖面下 6 格。反射光線沿 I 經 X 的直線：由 I 到 X 橫移 3 格、上升 6 格，所以由 X 再橫移 3 格、上升 6 格到 D。B：以為反射光線沿法線（豎直）；A：以為反射光線一定與湖面成 $45^\circ$；C：反射角小於入射角。',
    r'The image I of L is directly below L, 6 squares below the water surface. The reflected ray lies along the line from I through X: from I to X it goes 3 across and 6 up, so from X another 3 across and 6 up reaches D. B: the reflected ray is wrongly taken along the (vertical) normal; A: the reflected ray is wrongly assumed to make $45^\circ$ with the surface; C: the angle of reflection is smaller than the angle of incidence.',
    fig=f.out())

# ---- MC7 難：45° 鏡，由像點找反射點 ----
M1, M2 = (2, 1), (9, 8)          # y = x - 1
O, E = (3, 6), (1, 4)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(I, (7, 2)) and near(X, (4, 3))
pts = {'P': (3, 2), 'Q': (4, 3), 'R': (5, 4), 'S': (7, 6)}
f = Fig().grid(-1, 0, 11, 9).mirror(M1, M2, (8, 3)).dot(O, 'O', 'above').eye(E, -20, 'E', 'left')
for k, p in pts.items():
    f.dot(p, k, 'below right', hollow=True, size=1.6)
mcl(3, r'下圖為俯視圖，繪於方格上；平面鏡與格線成 $45^\circ$。眼睛在 E 看見點物體 O 在鏡中的像。由 O 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'The figure is a top view drawn on a grid; the plane mirror makes $45^\circ$ with the grid lines. The eye at E sees the image of the point object O in the mirror. At which point on the mirror is the ray from O, which enters the eye after reflection, reflected?',
    list('PQRS'), 'Q',
    r'由 O 沿格子對角線（垂直於鏡面）走 2 格對角到 R，再走 2 格對角，得像 I（R 右下方 2 格對角處）。連 I 與 E：由 I 向左 6 格、向上 2 格，向左 3 格、向上 1 格時到達鏡面，即 Q。P：正對 E 的點；R：正對 O 的點；S：沒有根據像點作圖。',
    r'From O, go 2 diagonal steps (perpendicular to the mirror) to R and 2 more diagonal steps to obtain the image I (2 diagonal steps below-right of R). Join I and E: from I the line goes 6 left and 2 up; after 3 left and 1 up it meets the mirror at Q. P: the point opposite E; R: the point opposite O; S: not based on the image point.',
    fig=f.out())

# ---- MC8 易：作圖第一步 ----
mc(1, r'眼睛在 E 看見點物體 O 在平面鏡中的像。要畫出由 O 經鏡反射進入眼睛的光線，第一步應該做甚麼？',
   r'The eye at E sees the image of a point object O in a plane mirror. To draw the ray from O that enters the eye after reflection, what should be done first?',
   ('由 O 向鏡面作垂線，在鏡後同樣距離處定出像點 I', 'Draw a perpendicular from O to the mirror and mark the image point I at the same distance behind the mirror'),
   [('以直線連接 O 與 E，再延長到鏡面', 'Join O and E with a straight line and extend it to the mirror'),
    ('在鏡上任選一點，畫一條由 O 到該點的直線', 'Choose any point on the mirror and draw a straight line from O to that point'),
    ('在鏡上 O 與 E 的中點畫法線', 'Draw a normal at the point on the mirror midway between O and E')], 'A',
   r'先找像點 I（I 與 O 對鏡面對稱），再連 I 與 E 找反射點。B：O 與 E 的連線不經過鏡；C：任意一點的反射光線不一定進入眼睛；D：只有 O 與 E 離鏡相同距離時，反射點才在中點。',
   r'First locate the image point I (symmetrical to O about the mirror), then join I and E to find the point of reflection. B: the line OE does not involve the mirror; C: the reflected ray from an arbitrary point need not enter the eye; D: the point of reflection is midway only if O and E are at the same distance from the mirror.')

# ---- MC9 易：反射光線看來由哪裏發出 ----
mc(1, r'眼睛在平面鏡中看見點物體 O 的像 I。進入眼睛的反射光線看來是由哪裏發出的？',
   r'An eye sees the image I of a point object O in a plane mirror. Where do the reflected rays entering the eye appear to come from?',
   ('像點 I', 'the image point I'),
   [('物體 O', 'the object O'), ('鏡面上的反射點', 'the point of reflection on the mirror'), ('眼睛本身', 'the eye itself')], 'B',
   r'反射光線的反向延長線都相交於 I，所以眼睛覺得光由 I 發出。光真正由 O 發出（A），但反射光線的方向不是指向 O；C：反射點只是光改變方向的地方；D：眼睛不會發光。',
   r'The backward extensions of the reflected rays all meet at I, so the eye perceives the light as coming from I. The light actually comes from O (A), but the reflected rays do not point back to O; C: the point of reflection is only where the light changes direction; D: the eye does not emit light.')

# ---- MC10 中：判斷 I–E 連線 ----
mc(2, r'在光線圖中，以直線連接像點 I 與眼睛 E，以找出反射點 X。下列哪些有關這條直線的敘述是正確的？\\(1) 在鏡後的一段（I 至 X）要用虛線畫。\\(2) 在鏡前的一段（X 至 E）就是真正的反射光線。\\(3) 在鏡後的一段要加上指向鏡面的箭咀。',
   r'In a ray diagram, the image point I is joined to the eye E with a straight line to locate the point of reflection X. Which of the following statements about this line are correct?\\(1) The part behind the mirror (I to X) is drawn as a dashed line.\\(2) The part in front of the mirror (X to E) is the actual reflected ray.\\(3) An arrow pointing towards the mirror is added to the part behind the mirror.',
   st('12'), [st('1'), st('23'), st('123')], 'A',
   r'光沒有真正在鏡後行走，所以 I 至 X 用虛線、不加箭咀，(3) 錯；X 至 E 是真正的反射光線，用實線並加上指向眼睛的箭咀，(1)、(2) 正確。',
   r'No light actually travels behind the mirror, so I to X is dashed and has no arrow: (3) is wrong. X to E is the actual reflected ray, drawn solid with an arrow towards the eye: (1) and (2) are correct.')

# ---- MC11 易：為何用虛線 ----
mc(1, r'在平面鏡的光線圖中，由像點到鏡面的線用虛線畫出。原因是',
   r'In a ray diagram for a plane mirror, the line from the image point to the mirror is drawn as a dashed line. This is because',
   ('光並沒有真正在鏡後行走，那只是反射光線的反向延長線。', 'no light actually travels behind the mirror; it is only the backward extension of the reflected ray.'),
   [('鏡後的光較弱。', 'the light behind the mirror is weaker.'),
    ('那條線是反射點的法線。', 'that line is the normal at the point of reflection.'),
    ('像是實像，可以投射在屏幕上。', 'the image is real and can be formed on a screen.')], 'D',
   r'鏡不透光，光不會到達鏡後；反射光線只是「看來」由像點發出，像是虛像。A：鏡後根本沒有光；B：法線垂直於鏡面，而 I–X 線一般不垂直於鏡面；C：平面鏡的像是虛像。',
   r'The mirror is opaque, so no light reaches the region behind it; the reflected rays only appear to come from the image point, which is a virtual image. A: there is no light behind the mirror at all; B: the normal is perpendicular to the mirror, while the line I–X is generally not; C: the image in a plane mirror is virtual.')

# ---- 四格光線圖（選圖題）----
def sh(p, o):
    return (p[0] + o[0], p[1] + o[1])


def panel_v(f, o, var):
    """直立鏡：O、E、像 I。var：ok / rev / solid / wrongX / dashinc。"""
    M1, M2 = (4, 0), (4, 7)
    O, E = (1, 5.5), (0.6, 1)
    I = reflect(O, M1, M2)
    X = meet(I, E, M1, M2)
    f.mirror(sh(M1, o), sh(M2, o), sh((5, 3), o))
    f.dot(sh(O, o), 'O', 'above')
    f.eye(sh(E, o), 30, 'E', 'below', k=0.9)
    if var == 'wrongX':
        X = (4, 5.5)
    f.dot(sh(I, o), 'I', 'above', hollow=True)
    if var == 'rev':
        f.back(sh(O, o), sh(X, o), sh(E, o))
    elif var == 'dashinc':
        f.dash(sh(O, o), sh(X, o))
        f.ray(sh(X, o), sh(E, o))
    else:
        f.ray(sh(O, o), sh(X, o), sh(E, o))
    if var == 'solid':
        f.line(sh(I, o), sh(X, o))
    else:
        f.dash(sh(I, o), sh(X, o))


def panel_h(f, o, var):
    """平放鏡（湖面）：燈 L、眼 E。var：ok / rev / half / swap。"""
    M1, M2 = (0, 0), (9, 0)
    L, E = (1, 5), (8, 2.2)
    I = reflect(L, M1, M2)
    if var == 'half':
        I = (1, -2.5)
    X = meet(I, E, M1, M2)
    f.mirror(sh(M1, o), sh(M2, o), sh((4, -1), o))
    f.dot(sh(L, o), 'L', 'right')
    f.eye(sh(E, o), 200, 'E', 'above', k=0.9)
    f.dot(sh(I, o), 'I', 'right', hollow=True)
    if var == 'rev':
        f.back(sh(L, o), sh(X, o), sh(E, o))
    elif var == 'swap':
        f.dash(sh(L, o), sh(X, o))
        f.ray(sh(X, o), sh(E, o))
    else:
        f.ray(sh(L, o), sh(X, o), sh(E, o))
    if var == 'swap':
        f.line(sh(I, o), sh(X, o))
    else:
        f.dash(sh(I, o), sh(X, o))


def panel_2e(f, o, var):
    """兩隻眼睛看同一物體。var：ok / twoI / sameX / rev。"""
    M1, M2 = (4, 0), (4, 8)
    O, E1, E2 = (1.5, 4), (0.5, 7.4), (0.3, 0.6)
    I = reflect(O, M1, M2)
    f.mirror(sh(M1, o), sh(M2, o), sh((5, 3), o))
    f.dot(sh(O, o), 'O', 'left')
    f.eye(sh(E1, o), -25, r'E$_1$', 'above', k=0.85)
    f.eye(sh(E2, o), 25, r'E$_2$', 'below', k=0.85)
    if var == 'twoI':
        I1, I2 = (6, 4), (7.8, 4)
        X1, X2 = meet(I1, E1, M1, M2), meet(I2, E2, M1, M2)
        f.dot(sh(I1, o), r'I$_1$', 'above right', hollow=True).dot(sh(I2, o), r'I$_2$', 'right', hollow=True)
        f.dash(sh(I1, o), sh(X1, o)).dash(sh(I2, o), sh(X2, o))
    else:
        X1, X2 = meet(I, E1, M1, M2), meet(I, E2, M1, M2)
        if var == 'sameX':
            X1 = X2 = (4, 4)
        f.dot(sh(I, o), 'I', 'right', hollow=True)
        f.dash(sh(I, o), sh(X1, o)).dash(sh(I, o), sh(X2, o))
    if var == 'rev':
        f.back(sh(O, o), sh(X1, o), sh(E1, o)).back(sh(O, o), sh(X2, o), sh(E2, o))
    else:
        f.ray(sh(O, o), sh(X1, o), sh(E1, o)).ray(sh(O, o), sh(X2, o), sh(E2, o))


def four(fn, vars_, w, h, u=0.4):
    f = Fig(u)
    for k, v in enumerate(vars_):
        o = ((k % 2) * w, -(k // 2) * h)
        fn(f, o, v)
        f.label(sh((w / 2 - 1.2, -1.6 if fn is not panel_h else -6.4), o), r'\textbf{%s}' % 'ABCD'[k])
    return f.out()


mc(2, r'O 為一塊平面鏡前的點物體，I 為它的像，眼睛在 E 看見 I。下列哪一幅光線圖正確顯示眼睛怎樣看見 I？',
   r'O is a point object in front of a plane mirror and I is its image. The eye at E sees I. Which ray diagram correctly shows how the eye sees I?',
   'C', ['A', 'B', 'D'], 'C',
   r'正確的圖：光由 O 射到鏡上（實線，箭咀指向鏡），反射後射入眼睛（實線，箭咀指向眼睛）；反射點在 I 與 E 的連線上，鏡後的 I 至反射點用虛線。A：箭咀方向相反（光由眼睛射出）；B：反射點不在 I 與 E 的連線上，反射角不等於入射角；D：鏡後的線畫成實線，好像真的有光在鏡後行走。',
   r'Correct diagram: light travels from O to the mirror (solid, arrow towards the mirror) and is reflected into the eye (solid, arrow towards the eye); the point of reflection lies on the line joining I and E, and the part from I to the point of reflection behind the mirror is dashed. A: the arrows are reversed (light coming out of the eye); B: the point of reflection is not on line IE, so the angle of reflection does not equal the angle of incidence; D: the line behind the mirror is solid, as if light really travelled behind the mirror.',
   fig=four(panel_v, ['rev', 'wrongX', 'ok', 'solid'], 11, 9.5), optfig=True)

mc(2, r'晚上，平靜的湖面可視為一塊平面鏡。眼睛在 E 看見街燈 L 在湖中的倒影 I。下列哪一幅光線圖是正確的？',
   r'At night, the calm surface of a lake can be regarded as a plane mirror. The eye at E sees the reflection I of a street lamp L in the lake. Which ray diagram is correct?',
   'D', ['A', 'B', 'C'], 'D',
   r'倒影 I 在 L 正下方，與 L 離湖面的距離相等；光由 L 射到湖面再反射入眼，實線加箭咀；I 至反射點用虛線。A：I 離湖面的距離只有 L 的一半；B：實線與虛線對調了（入射光線是真正的光，要用實線）；C：箭咀方向相反。',
   r'The reflection I is directly below L, at the same distance from the water surface as L; light goes from L to the water and is reflected into the eye (solid lines with arrows); the line from I to the point of reflection is dashed. A: I is only half as far from the surface as L; B: solid and dashed lines are swapped (the incident ray is real light and must be solid); C: the arrows are reversed.',
   fig=four(panel_h, ['half', 'swap', 'rev', 'ok'], 11, 13.5), optfig=True)

mc(3, r'兩位觀察者的眼睛分別在 E$_1$ 和 E$_2$，同時在一塊平面鏡中看見點物體 O 的像。下列哪一幅光線圖是正確的？',
   r'The eyes of two observers, at E$_1$ and E$_2$, both see the image of a point object O in a plane mirror. Which ray diagram is correct?',
   'B', ['A', 'C', 'D'], 'B',
   r'同一物體只有一個像 I（位置與眼睛在哪裏無關），兩條反射光線的反向延長線都經過 I，所以兩人的反射點不同。A：畫了兩個不同位置的像；C：兩條光線在同一點反射，但兩條反射光線的反向延長線不經過同一個像點；D：箭咀方向相反。',
   r'One object has only one image I (its position does not depend on where the eyes are), and the backward extensions of both reflected rays pass through I, so the two points of reflection are different. A: two images at different positions are drawn; C: both rays are reflected at the same point, so their backward extensions do not pass through one image point; D: the arrows are reversed.',
   fig=four(panel_2e, ['twoI', 'ok', 'sameX', 'rev'], 11, 10.5), optfig=True)

# ---- MC15 易：花瓶（數值，相似三角形）----
a, b, dd = 40, 20, 90
x = dd * a / (a + b)
mc(1, r'俯視圖中，一個花瓶（可視為點物體）在牆上一塊平面鏡前 40 cm，一名學生的眼睛在鏡前 20 cm，兩者沿與鏡面平行的方向相距 90 cm。學生在鏡中看見花瓶的像。反射點與鏡上正對花瓶的一點相距多遠？',
   r'In a top view, a vase (regarded as a point object) is 40 cm in front of a plane mirror on a wall, and a student’s eye is 20 cm in front of the mirror. They are 90 cm apart in the direction parallel to the mirror. The student sees the image of the vase in the mirror. How far is the point of reflection from the point on the mirror directly opposite the vase?',
   '%s cm' % g(x), ['%s cm' % g(dd * b / (a + b)), '%s cm' % g(dd / 2), '%s cm' % g(dd * a / b)], 'C',
   r'像在鏡後 40 cm。由像到眼睛的直線，橫越 $40+20=60$ cm 時沿鏡面方向移動 90 cm；到達鏡面時只橫越了 40 cm，所以 $x=90\times\dfrac{40}{60}=%s$ cm。A：%s cm 是由正對眼睛的一點量起；B：取中點；D：比例用錯（$90\times\dfrac{40}{20}$），已超出 90 cm。' % (g(x), g(dd * b / (a + b))),
   r'The image is 40 cm behind the mirror. The line from the image to the eye crosses $40+20=60$ cm while moving 90 cm parallel to the mirror; at the mirror it has crossed only 40 cm, so $x=90\times\dfrac{40}{60}=%s$ cm. A: %s cm is measured from the point opposite the eye; B: the midpoint is taken; D: the wrong ratio ($90\times\dfrac{40}{20}$), which is even larger than 90 cm.' % (g(x), g(dd * b / (a + b))))

# ---- MC16 中：湖邊樹頂倒影 ----
ht, he, D = 6.0, 1.6, 19.0
x = D * he / (ht + he)
mc(2, r'湖邊有一棵樹，樹頂比湖面高 6.0 m。一名學生站在對岸，眼睛比湖面高 1.6 m，與樹沿水平方向相距 19 m。平靜的湖面可視為一塊平面鏡。學生看見樹頂的倒影時，進入眼睛的光線在湖面上的反射點與學生相距多遠（水平距離）？',
   r'The top of a tree beside a lake is 6.0 m above the water surface. A student stands on the opposite bank with her eyes 1.6 m above the water surface, 19 m horizontally from the tree. The calm water surface can be regarded as a plane mirror. When the student sees the reflection of the top of the tree, how far (horizontally) from the student is the point on the water surface where the ray entering her eyes is reflected?',
   '%s m' % sf(x, 2), ['%s m' % sf(D - x, 2), '%s m' % sf(D / 2, 2), '%s m' % sf(D * he / ht, 2)], 'A',
   r'樹頂的像在湖面下 6.0 m。由像到眼睛的直線在豎直方向共橫越 $6.0+1.6=7.6$ m，其中眼睛那一邊佔 1.6 m，所以 $x=19\times\dfrac{1.6}{7.6}=%s$ m。B：%s m 是反射點與樹的距離；C：取中點；D：比例用錯（$19\times\dfrac{1.6}{6.0}$）。' % (sf(x, 2), sf(D - x, 2)),
   r'The image of the treetop is 6.0 m below the surface. The line from the image to the eye spans $6.0+1.6=7.6$ m vertically, of which 1.6 m is on the eye’s side, so $x=19\times\dfrac{1.6}{7.6}=%s$ m. B: %s m is the distance from the tree; C: the midpoint is taken; D: the wrong ratio ($19\times\dfrac{1.6}{6.0}$).' % (sf(x, 2), sf(D - x, 2)))

# ---- MC17 中：玻璃窗反射路燈（側視，求反射點高度）----
yL, a, yE, b = 3.6, 2.0, 1.5, 1.0
y = yL + (yE - yL) * a / (a + b)
mc(2, r'晚上，一間店舖豎直的玻璃窗可視為一塊平面鏡。一盞燈 L 離地 3.6 m、在窗前 2.0 m；一名行人的眼睛離地 1.5 m、在窗前 1.0 m，兩者在同一個與窗垂直的豎直平面上。行人在窗中看見燈的像。進入眼睛的光線在窗上的反射點離地多高？',
   r'At night, the vertical glass window of a shop can be regarded as a plane mirror. A lamp L is 3.6 m above the ground and 2.0 m in front of the window; a pedestrian’s eyes are 1.5 m above the ground and 1.0 m in front of the window, both in the same vertical plane perpendicular to the window. The pedestrian sees the image of the lamp in the window. How high above the ground is the point on the window where the ray entering the eyes is reflected?',
   '%s m' % dp(y), ['%s m' % dp(yL + (yE - yL) * b / (a + b)), '%s m' % dp((yL + yE) / 2), '%s m' % dp(yE)], 'B',
   r'燈的像在窗後 2.0 m、離地 3.6 m。由像到眼睛的直線橫越 3.0 m 時下降 $3.6-1.5=2.1$ m；到達窗面時橫越了 2.0 m，下降 $2.1\times\dfrac{2.0}{3.0}=1.4$ m，所以高度 $=3.6-1.4=%s$ m。A：比例倒轉（只下降 $2.1\times\dfrac{1.0}{3.0}$）；C：取兩者高度的平均；D：以為反射點與眼睛同高。' % dp(y),
   r'The image of the lamp is 2.0 m behind the window and 3.6 m above the ground. The line from the image to the eye drops $3.6-1.5=2.1$ m over a horizontal distance of 3.0 m; at the window it has gone 2.0 m and dropped $2.1\times\dfrac{2.0}{3.0}=1.4$ m, so the height $=3.6-1.4=%s$ m. A: the ratio is inverted (a drop of only $2.1\times\dfrac{1.0}{3.0}$); C: the average of the two heights; D: the point is wrongly taken to be level with the eyes.' % dp(y))
assert dp(y) == '2.2'

# ---- MC18 難：由總路程反求距離 ----
a, b, Ltot = 0.9, 1.5, 4.0
dd = math.sqrt(Ltot ** 2 - (a + b) ** 2)
mc(3, r'一個點物體在一塊平面鏡前 0.9 m，一隻眼睛在鏡前 1.5 m。光由物體經鏡反射到達眼睛，共走了 4.0 m。物體與眼睛沿與鏡面平行的方向相距多遠？',
   r'A point object is 0.9 m in front of a plane mirror and an eye is 1.5 m in front of the mirror. Light travels from the object to the eye via reflection at the mirror, covering a total distance of 4.0 m. How far apart are the object and the eye in the direction parallel to the mirror?',
   '%s m' % sf(dd, 2), ['%s m' % sf(Ltot - a - b, 2), '%s m' % sf(math.sqrt(Ltot ** 2 - a ** 2 - b ** 2), 2), '%s m' % sf(math.sqrt(Ltot ** 2 - (b - a) ** 2), 2)], 'A',
   r'反射光線看來由像發出，所以總路程 = 像到眼睛的直線距離。像與眼睛垂直於鏡面方向相距 $0.9+1.5=2.4$ m：$d=\sqrt{4.0^2-2.4^2}=%s$ m。B：把距離直接相減；C：把 0.9 m 和 1.5 m 分別平方相減；D：用了物體與眼睛到鏡距離之差 0.6 m（即直接由物體到眼睛的直線）。' % sf(dd, 2),
   r'The reflected ray appears to come from the image, so the total path = the straight-line distance from the image to the eye. Perpendicular to the mirror, the image and the eye are $0.9+1.5=2.4$ m apart: $d=\sqrt{4.0^2-2.4^2}=%s$ m. B: the distances are simply subtracted; C: 0.9 m and 1.5 m are squared and subtracted separately; D: the difference 0.6 m of the distances from the mirror is used (i.e. the direct line from object to eye).' % sf(dd, 2))
assert sf(dd, 2) == '3.2'

# ---- MC19 中：由方格求入射角 ----
M1, M2 = (6, 0), (6, 7)
O, E = (2, 6), (2, 0)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 3))
i = math.degrees(math.atan2(3, 4))
f = Fig().grid(-1, -1, 9, 7).mirror(M1, M2, (7, 3)).dot(O, 'O', 'above').eye(E, 20, 'E', 'below')
mc(2, r'下圖為俯視圖，繪於方格上。眼睛在 E 看見點物體 O 在平面鏡中的像。由 O 射到鏡上的光線的入射角約是多少？',
   r'The figure is a top view drawn on a grid. The eye at E sees the image of the point object O in the plane mirror. What is the approximate angle of incidence of the ray from O striking the mirror?',
   r'$%s^\circ$' % sf(i, 2), [r'$%s^\circ$' % sf(90 - i, 2), r'$%s^\circ$' % sf(2 * i, 2), r'$%s^\circ$' % sf(180 - 2 * i, 3)], 'D',
   r'像在鏡後 4 格、與 O 同一行；I 與 E 的連線在鏡上 O 下方 3 格處相交。入射光線由 O 到反射點：沿法線方向 4 格、沿鏡面方向 3 格，$\tan i=\dfrac{3}{4}$，$i=%s^\circ$。A：由鏡面量角；B：入射光線與反射光線的夾角；C：$180^\circ$ 減去兩光線夾角。' % sf(i, 2),
   r'The image is 4 squares behind the mirror, level with O; line IE meets the mirror 3 squares below the level of O. The incident ray from O to the point of reflection goes 4 squares along the normal and 3 squares along the mirror, so $\tan i=\dfrac{3}{4}$ and $i=%s^\circ$. A: measured from the mirror; B: the angle between the incident and reflected rays; C: $180^\circ$ minus the angle between the rays.' % sf(i, 2),
   fig=f.out())

# ---- MC20 中：物體移近鏡面，反射點怎樣移動 ----
mc(2, r'眼睛在 E 看見點物體 O 在一塊平面鏡中的像。眼睛位置不變，把 O 沿垂直於鏡面的方向慢慢移近鏡面。由 O 經鏡反射進入眼睛的光線，其反射點會怎樣移動？',
   r'The eye at E sees the image of a point object O in a plane mirror. With the eye fixed, O is moved slowly towards the mirror along a line perpendicular to the mirror. How does the point of reflection of the ray from O that enters the eye move?',
   ('移向鏡上正對 O 的一點', 'towards the point on the mirror directly opposite O'),
   [('移向鏡上正對 E 的一點', 'towards the point on the mirror directly opposite E'),
    ('保持不動，因為眼睛沒有移動', 'it does not move, because the eye is fixed'),
    ('先移向正對 O 的一點，然後移回原處', 'first towards the point opposite O, then back to where it was')], 'A',
   r'像 I 隨 O 移近鏡面。I 與 E 的連線越來越接近鏡上正對 O 的一點：設 O、E 離鏡分別為 $a$、$b$，沿鏡面相距 $d$，反射點與正對 O 的一點相距 $\dfrac{da}{a+b}$，$a$ 減小時此距離減小。當 O 貼近鏡面時，反射點就在 O 前面。',
   r'The image I moves towards the mirror together with O. The line joining I and E gets closer to the point on the mirror opposite O: if O and E are at distances $a$ and $b$ from the mirror and $d$ apart along it, the point of reflection is $\dfrac{da}{a+b}$ from the point opposite O, which decreases as $a$ decreases. When O almost touches the mirror, the point of reflection is right in front of O.')

# ---- MC21 中：兩位觀察者，反射點相距多遠 ----
a, b, d1, d2 = 0.60, 1.20, 0.90, 1.80
x1, x2 = d1 * a / (a + b), d2 * a / (a + b)
mc(2, r'俯視圖中，一件展品（可視為點物體）在牆上一塊平面鏡前 0.60 m。兩名參觀者的眼睛都在鏡前 1.20 m，在展品的同一側，沿與鏡面平行的方向分別與展品相距 0.90 m 和 1.80 m。兩人都在鏡中看見展品的像。兩條進入他們眼睛的光線在鏡上的反射點相距多遠？',
   r'In a top view, an exhibit (regarded as a point object) is 0.60 m in front of a plane mirror on a wall. The eyes of two visitors are both 1.20 m in front of the mirror, on the same side of the exhibit, at distances 0.90 m and 1.80 m from the exhibit measured parallel to the mirror. Both see the image of the exhibit in the mirror. How far apart on the mirror are the points of reflection of the two rays entering their eyes?',
   '%s m' % sf(x2 - x1, 2), ['%s m' % sf(d2 - d1, 2), '%s m' % sf((d2 - d1) / 2, 2), '%s m' % sf((d2 - d1) * b / (a + b), 2)], 'C',
   r'像在鏡後 0.60 m。由像到眼睛的直線橫越 $0.60+1.20=1.80$ m，到鏡面時只橫越 0.60 m，即三分之一：反射點與正對展品的一點分別相距 $\dfrac{0.90}{3}=%s$ m 及 $\dfrac{1.80}{3}=%s$ m，相距 %s m。A：兩人之間的距離；B：取一半；D：比例用錯（取 $\dfrac{2}{3}$）。' % (sf(x1, 2), sf(x2, 2), sf(x2 - x1, 2)),
   r'The image is 0.60 m behind the mirror. The line from the image to an eye crosses $0.60+1.20=1.80$ m, and only 0.60 m (one third) when it reaches the mirror: the points of reflection are $\dfrac{0.90}{3}=%s$ m and $\dfrac{1.80}{3}=%s$ m from the point opposite the exhibit, i.e. %s m apart. A: the distance between the visitors; B: half of it; D: the wrong ratio ($\dfrac{2}{3}$).' % (sf(x1, 2), sf(x2, 2), sf(x2 - x1, 2)))

# ---- MC22 中：已知像及反射光線，找物體 ----
M1, M2 = (6, -2), (6, 7)
I, X, E = (9, 5), (6, 3), (0, -1)
O = reflect(I, M1, M2)
assert near(O, (3, 5))
# 核對：O→X→E 遵守反射定律（I、X、E 共線）
assert abs((X[0] - I[0]) * (E[1] - I[1]) - (X[1] - I[1]) * (E[0] - I[0])) < 1e-9
pts = {'A': (0, 5), 'B': (4, 5), 'C': (3, 5), 'D': (6, 5)}
f = Fig().grid(-1, -2, 11, 7).mirror(M1, M2, (7, 0)).dot(I, 'I', 'right', hollow=True).dash(I, X).ray(X, E).eye(E, 150, 'E', 'below')
for k, p in pts.items():
    f.dot(p, k, 'above', hollow=True)
mcl(2, r'下圖繪於方格上。I 是某點物體在平面鏡中的像，XE 是由該物體發出、經鏡上 X 點反射後進入眼睛的光線。這個點物體在哪一點？',
    r'The figure is drawn on a grid. I is the image of a point object in the plane mirror, and XE is the ray from that object which enters the eye after reflection at X on the mirror. Where is the point object?',
    list('ABCD'), 'C',
    r'物與像對鏡面對稱：I 在鏡後 3 格，所以物體在鏡前 3 格、與 I 同一行，即 C。（入射光線由 C 射到 X，反射光線 XE 的反向延長線經過 I，符合反射定律。）A：物距取了像距的兩倍；B：只在鏡前 2 格；D：在鏡面上。',
    r'The object and image are symmetrical about the mirror: I is 3 squares behind the mirror, so the object is 3 squares in front, on the same row as I, i.e. C. (The incident ray goes from C to X, and the backward extension of XE passes through I, obeying the law of reflection.) A: twice the image distance; B: only 2 squares in front; D: on the mirror.',
    fig=f.out())

# ---- MC23 難：兩條反射光線，找物體 ----
M1, M2 = (6, -1), (6, 9)
O = (2, 4)
I = reflect(O, M1, M2)
X1, X2 = (6, 6), (6, 2)
R1 = (X1[0] + (X1[0] - I[0]), X1[1] + (X1[1] - I[1]))
R2 = (X2[0] + (X2[0] - I[0]), X2[1] + (X2[1] - I[1]))
assert near(R1, (2, 8)) and near(R2, (2, 0))
pts = {'A': (10, 4), 'B': (2, 4), 'C': (4, 4), 'D': (6, 4)}
f = Fig().grid(0, -1, 11, 9).mirror(M1, M2, (7, 0)).ray(X1, R1).ray(X2, R2)
for k, p in pts.items():
    f.dot(p, k, 'below' if k != 'D' else 'left', hollow=True)
mcl(3, r'下圖繪於方格上。由某點物體發出的兩條光線，分別在平面鏡上反射，圖中只畫出了兩條反射光線。這個點物體在哪一點？',
    r'The figure is drawn on a grid. Two rays from a point object are reflected by the plane mirror; only the two reflected rays are shown. Where is the point object?',
    list('ABCD'), 'B',
    r'把兩條反射光線向鏡後反向延長（虛線），相交於像點，即 A（鏡後 4 格）。物體與像對鏡面對稱，所以物體在鏡前 4 格，即 B。A：那是像而不是物體；C：物距算錯（鏡前 2 格）；D：在鏡面上。',
    r'Extend the two reflected rays backwards behind the mirror (dashed); they meet at the image point A (4 squares behind the mirror). The object is symmetrical to the image about the mirror, so it is 4 squares in front of the mirror, i.e. B. A: that is the image, not the object; C: wrong object distance (2 squares); D: on the mirror.',
    fig=f.out())

# ---- MC24 中：激光筆射中目標，鏡上哪一點 ----
M1, M2 = (7, 0), (7, 9)
Lz, Tg = (1, 1), (4, 7)
Ti = reflect(Tg, M1, M2)
X = meet(Lz, Ti, M1, M2)
assert near(X, (7, 5))
pts = {'P': (7, 1), 'Q': (7, 4), 'R': (7, 5), 'S': (7, 7)}
f = Fig().grid(0, 0, 11, 9).mirror(M1, M2, (8, 4))
f.raw(r'\draw[thick,fill=gray!40] %s rectangle %s;' % (f.c((0.3, 0.75)), f.c((1, 1.25))))
f.label((0.6, 1.25), 'L', 'above')
f.raw(r'\draw[thick] %s circle (0.18); \draw[thick] %s circle (0.07);' % (f.c(Tg), f.c(Tg)))
f.label(Tg, 'T', 'above', 'inner sep=6pt')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True, size=1.6)
mcl(2, r'下圖為俯視圖，繪於方格上。一名學生想用激光筆 L 照向平面鏡，使反射光束射中目標 T 的中心。激光筆應射向鏡上哪一點？',
    r'The figure is a top view drawn on a grid. A student wants to aim a laser pointer L at the plane mirror so that the reflected beam hits the centre of the target T. At which point on the mirror should the laser pointer be aimed?',
    list('PQRS'), 'R',
    r'反射光束射中 T，就好像光束射向 T 的像 T$^\prime$。T$^\prime$ 在鏡後 3 格、與 T 同一行。連 L 與 T$^\prime$：橫移 9 格上升 6 格，到鏡面時橫移 6 格、上升 4 格，交鏡於 R。P：正對 L；Q：L 與 T 高度的中點；S：正對 T。',
    r'For the reflected beam to hit T, the beam must be aimed as if towards the image T$^\prime$ of T, which is 3 squares behind the mirror on the same row as T. Join L and T$^\prime$: 9 across and 6 up; at the mirror it has gone 6 across and 4 up, meeting the mirror at R. P: opposite L; Q: midway between the levels of L and T; S: opposite T.',
    fig=f.out())

# ---- MC25 難：激光筆的射出角度 ----
a, b, dd = 1.2, 0.6, 2.7
x = dd * a / (a + b)
th = math.degrees(math.atan(a / x))
mc(3, r'俯視圖中，一枝激光筆在牆上一塊平面鏡前 1.2 m，一個目標在鏡前 0.6 m，兩者沿與鏡面平行的方向相距 2.7 m。要令反射光束射中目標，激光筆射出的光束與鏡面應成多少度？',
   r'In a top view, a laser pointer is 1.2 m in front of a plane mirror on a wall and a target is 0.6 m in front of the mirror. They are 2.7 m apart in the direction parallel to the mirror. At what angle to the mirror surface should the laser beam be emitted so that the reflected beam hits the target?',
   r'$%s^\circ$' % sf(th, 3), [r'$%s^\circ$' % sf(90 - th, 3), r'$%s^\circ$' % sf(math.degrees(math.atan(a / dd)), 3), r'$%s^\circ$' % sf(math.degrees(math.atan((a - b) / dd)), 3)], 'B',
   r'目標的像在鏡後 0.6 m。由激光筆到像的直線，橫越 1.8 m 時沿鏡面移動 2.7 m，到鏡面時（橫越 1.2 m）沿鏡面移動 $2.7\times\dfrac{1.2}{1.8}=%s$ m。光束與鏡面的夾角 $\theta$：$\tan\theta=\dfrac{1.2}{%s}$，$\theta=%s^\circ$。A：那是入射角（由法線量起）；C：以為反射點在正對目標的一點；D：直接瞄準目標本身。' % (sf(x, 2), sf(x, 2), sf(th, 3)),
   r'The image of the target is 0.6 m behind the mirror. The line from the laser pointer to this image moves 2.7 m along the mirror while crossing 1.8 m, so at the mirror (after crossing 1.2 m) it has moved $2.7\times\dfrac{1.2}{1.8}=%s$ m along the mirror. The angle $\theta$ between the beam and the mirror: $\tan\theta=\dfrac{1.2}{%s}$, $\theta=%s^\circ$. A: that is the angle of incidence (measured from the normal); C: the point of reflection is wrongly taken to be opposite the target; D: aiming straight at the target itself.' % (sf(x, 2), sf(x, 2), sf(th, 3)))

# ---- MC26 中：箭咀物體頂端的反射點 ----
M1, M2 = (6, -1), (6, 7)
Bb, A = (2, 1), (2, 5)
E = (-2, 2)
IA = reflect(A, M1, M2)
X = meet(IA, E, M1, M2)
assert near(X, (6, 4))
pts = {'P': (6, 2), 'Q': (6, 3), 'R': (6, 4), 'S': (6, 5)}
f = Fig().grid(-3, -1, 11, 7).mirror(M1, M2, (7, 3)).arrow(Bb, A, 'A', 'above', labP='B').eye(E, 10, 'E', 'below')
f.s = f.s.replace(r'\node[above,inner sep=2.5pt] at %s {B};' % f.c(Bb), r'\node[below,inner sep=2.5pt] at %s {B};' % f.c(Bb))
for k, p in pts.items():
    f.dot(p, k, 'right', hollow=True, size=1.6)
mcl(2, r'下圖為側視圖，繪於方格上。眼睛在 E 看見豎直箭咀 AB 在平面鏡中的像。由箭咀頂端 A 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'The figure is a side view drawn on a grid. The eye at E sees the image of the vertical arrow AB in the plane mirror. At which point on the mirror is the ray from the tip A, which enters the eye after reflection, reflected?',
    list('PQRS'), 'R',
    r'A 的像 A$^\prime$ 在鏡後 4 格、與 A 同高。連 A$^\prime$ 與 E：橫移 12 格、下降 3 格；到鏡面時橫移 4 格、下降 1 格，所以反射點比 A 低 1 格，即 R。S：正對 A；Q：把下降的 3 格乘以 $\dfrac{8}{12}$（比例倒轉），以為下降 2 格；P：與 E 同高。',
    r'The image A$^\prime$ of A is 4 squares behind the mirror, level with A. Join A$^\prime$ and E: 12 across and 3 down; at the mirror it has gone 4 across and 1 down, so the point of reflection is 1 square below A, i.e. R. S: opposite A; Q: the 3-square drop is multiplied by $\dfrac{8}{12}$ (ratio inverted), giving a drop of 2 squares; P: level with E.',
    fig=f.out())

# ---- MC27 難：海報上下兩端的反射點 ----
h, a, b = 0.60, 3.0, 1.0
dy = h * b / (a + b)
mc(3, r'一名學生坐在牆上一塊平面鏡前 1.0 m，背後的牆上（在鏡前 3.0 m）掛着一張高 0.60 m 的海報，海報與鏡平行。學生從鏡中看見整張海報的像。由海報頂端和底端發出、進入學生眼睛的兩條光線，在鏡上的反射點相距多遠？',
   r'A student sits 1.0 m in front of a plane mirror on a wall. On the wall behind the student (3.0 m in front of the mirror) hangs a poster 0.60 m tall, parallel to the mirror. The student sees the image of the whole poster in the mirror. How far apart on the mirror are the points of reflection of the two rays, from the top and the bottom of the poster, that enter the student’s eye?',
   '%s m' % sf(dy, 2), ['%s m' % sf(h * a / (a + b), 2), '%s m' % sf(h / 2, 2), '%s m' % sf(h * b / a, 2)], 'D',
   r'海報的像在鏡後 3.0 m。由海報頂端的像和底端的像各畫直線到眼睛：兩線在像那一端相距 0.60 m，在眼睛處相交；鏡面離眼睛 1.0 m，而像離眼睛 $3.0+1.0=4.0$ m，所以兩反射點相距 $0.60\times\dfrac{1.0}{4.0}=%s$ m。A：比例倒轉；B：以為一定是一半；C：用了 $\dfrac{1.0}{3.0}$（漏了像在鏡後）。' % sf(dy, 2),
   r'The image of the poster is 3.0 m behind the mirror. Draw straight lines from the images of the top and the bottom of the poster to the eye: they are 0.60 m apart at the image and meet at the eye. The mirror is 1.0 m from the eye, while the image is $3.0+1.0=4.0$ m from the eye, so the points of reflection are $0.60\times\dfrac{1.0}{4.0}=%s$ m apart. A: the ratio is inverted; B: assuming it is always one half; C: using $\dfrac{1.0}{3.0}$ (forgetting that the image is behind the mirror).' % sf(dy, 2))

# ---- MC28 易：鏡後的線 ----
mc(1, r'在平面鏡的光線圖中，像點 I 與反射點之間的一段線應怎樣畫？',
   r'In a ray diagram for a plane mirror, how should the line between the image point I and the point of reflection be drawn?',
   ('虛線，不加箭咀', 'a dashed line without an arrow'),
   [('實線，加上指向鏡面的箭咀', 'a solid line with an arrow pointing towards the mirror'),
    ('虛線，加上指向像點的箭咀', 'a dashed line with an arrow pointing towards the image point'),
    ('實線，不加箭咀', 'a solid line without an arrow')], 'A',
   r'這段線只是反射光線的反向延長線，並沒有光沿它行走，所以畫虛線、不加箭咀。B、D：實線代表真正的光線；C：沒有光行走，不應加箭咀。',
   r'This line is only the backward extension of the reflected ray; no light travels along it, so it is dashed with no arrow. B, D: solid lines represent actual rays; C: no light travels there, so no arrow should be added.')

# ---- MC29 易：判斷像點 ----
mc(1, r'一個點物體 O 放在一塊平面鏡前，I 為它的像。下列哪些敘述是正確的？\\(1) 由 O 發出、經鏡反射的所有光線，其反向延長線都經過 I。\\(2) O 與 I 的連線垂直於鏡面，且被鏡面平分。\\(3) 由 O 發出的光，有部分真正經過 I。',
   r'A point object O is placed in front of a plane mirror and I is its image. Which of the following statements are correct?\\(1) The backward extensions of all rays from O reflected by the mirror pass through I.\\(2) The line joining O and I is perpendicular to the mirror and is bisected by the mirror.\\(3) Some of the light from O actually passes through I.',
   st('12'), [st('2'), st('13'), st('123')], 'D',
   r'(1)、(2) 正確：像與物對鏡面對稱，所有反射光線看來都由 I 發出。(3) 錯：I 在鏡後，光不能穿過鏡到達 I，所以是虛像。',
   r'(1) and (2) are correct: the image is symmetrical to the object about the mirror, and all reflected rays appear to come from I. (3) is wrong: I is behind the mirror and light cannot pass through the mirror to reach it, so the image is virtual.')

# ---- MC30 中：天花板上的鏡 ----
M1, M2 = (0, 8), (12, 8)
O, E = (2, 4), (11, 6)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (8, 8))
pts = {'P': (11, 8), 'Q': (8, 8), 'R': (6, 8), 'S': (2, 8)}
f = Fig().grid(0, 3, 12, 9).mirror(M1, M2, (5, 9)).dot(O, 'O', 'below').eye(E, 135, 'E', 'below')
for k, p in pts.items():
    f.dot(p, k, 'below', hollow=True, size=1.6)
mcl(2, r'一間商店把一塊平面鏡平放在天花板上（鏡面向下），方便店員觀察貨架（側視圖，繪於方格上）。店員的眼睛在 E，在鏡中看見貨品 O 的像。由 O 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'A shop fixes a plane mirror flat on the ceiling (facing downwards) so that the staff can watch the shelves (side view, drawn on a grid). A staff member’s eye is at E and sees the image of an item O in the mirror. At which point on the mirror is the ray from O, which enters the eye after reflection, reflected?',
    list('PQRS'), 'Q',
    r'O 在鏡下 4 格，像 I 在 O 正上方、鏡上 4 格。連 I 與 E：橫移 9 格、下降 6 格；下降 4 格到達鏡面時橫移 6 格，即 Q。S：O 的正上方；R：約在 O 與 E 的中間；P：E 的正上方。',
    r'O is 4 squares below the mirror, so the image I is directly above O, 4 squares above the mirror. Join I and E: 9 across and 6 down; after 4 down it reaches the mirror having gone 6 across, i.e. Q. S: directly above O; R: roughly midway between O and E; P: directly above E.',
    fig=f.out())

# ---- MC31 中：A、B 兩點的反射點相距 ----
M1, M2 = (6, 0), (6, 10)
A, Bp, E = (3, 8), (3, 2), (0, 5)
XA = meet(reflect(A, M1, M2), E, M1, M2)
XB = meet(reflect(Bp, M1, M2), E, M1, M2)
assert near(XA, (6, 7)) and near(XB, (6, 3))
sep = XA[1] - XB[1]
f = Fig().grid(-1, 0, 10, 10).mirror(M1, M2, (7, 5)).dot(A, 'A', 'above').dot(Bp, 'B', 'below').eye(E, 0, 'E', 'below')
mc(2, r'下圖為俯視圖，繪於方格上，方格每格代表 1 cm。眼睛在 E 看見兩個點物體 A 和 B 在平面鏡中的像。由 A 和 B 發出、經鏡反射後進入眼睛的兩條光線，在鏡上的反射點相距多遠？',
   r'The figure is a top view drawn on a grid; each square represents 1 cm. The eye at E sees the images of two point objects A and B in the plane mirror. How far apart on the mirror are the points of reflection of the two rays from A and B that enter the eye?',
   '%s cm' % g(sep), ['%s cm' % g(A[1] - Bp[1]), '%s cm' % g((A[1] - Bp[1]) / 3), '%s cm' % g((A[1] - Bp[1]) / 2)], 'A',
   r'A、B 的像都在鏡後 3 格。連 A$^\prime$E：橫移 9 格、下降 3 格，到鏡面時（橫移 3 格）下降 1 格，反射點比 A 低 1 格；同理 B 的反射點比 B 高 1 格。兩點相距 $6-1-1=%s$ cm。B：A 與 B 的距離；C：只取 $\dfrac{1}{3}$；D：取一半。' % g(sep),
   r'The images of A and B are both 3 squares behind the mirror. Join A$^\prime$E: 9 across and 3 down; at the mirror (3 across) it has dropped 1, so the point of reflection is 1 square below A; similarly the point for B is 1 square above B. They are $6-1-1=%s$ cm apart. B: the distance between A and B; C: taking only $\dfrac{1}{3}$; D: taking one half.' % g(sep),
   fig=f.out())

# ---- MC32 難：兩塊互相垂直的鏡 ----
O, E = (5, 2), (2, 6)
I1 = reflect(O, (0, 0), (1, 0))
I12 = reflect(I1, (0, 0), (0, 1))
X2 = meet(I12, E, (0, 0), (0, 1))
X1 = meet(I1, X2, (0, 0), (1, 0))
assert near(I12, (-5, -2)) and 0 < X2[1] < 7 and 0 < X1[0] < 9
pts = {'A': (5, -2), 'B': (-5, 2), 'C': (-5, -2), 'D': (-2, -5)}
f = Fig().grid(-6, -6, 9, 7).mirror((0, 0), (9, 0), (4, -1)).mirror((0, 0), (0, 7), (-1, 3)).dot(O, 'O', 'right').eye(E, 210, 'E', 'above')
f.label((9, 0), r'M$_1$', 'above left').label((0, 7), r'M$_2$', 'below right')
for k, p in pts.items():
    f.dot(p, k, 'left' if k != 'D' else 'right', hollow=True)
mcl(3, r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直（俯視圖，繪於方格上）。由點物體 O 發出的一條光線先被 M$_1$ 反射，再被 M$_2$ 反射，然後進入眼睛 E。進入眼睛的光線看來由哪一點發出？',
    r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other (top view, drawn on a grid). A ray from the point object O is reflected first by M$_1$, then by M$_2$, and then enters the eye E. From which point does the ray entering the eye appear to come?',
    list('ABCD'), 'C',
    r'經 M$_1$ 反射後，光線看來由 O 在 M$_1$ 中的像 A（M$_1$ 下 2 格）發出；對 M$_2$ 而言，A 就像一個物體，它在 M$_2$ 中的像是 C（M$_2$ 左 5 格）。所以最後進入眼睛的光線看來由 C 發出。A：只考慮第一次反射；B：O 只在 M$_2$ 中的像（光先被 M$_2$ 反射才會看來由此發出）；D：把 O 的位置錯誤地對調。',
    r'After reflection at M$_1$, the ray appears to come from the image A of O in M$_1$ (2 squares below M$_1$). For M$_2$, A acts as an object whose image in M$_2$ is C (5 squares to the left of M$_2$). So the ray finally entering the eye appears to come from C. A: only the first reflection is considered; B: the image of O in M$_2$ alone (that would apply if the ray hit M$_2$ first); D: the coordinates of O are wrongly swapped.',
    fig=f.out())

# ---- MC33 易：為何連 I 與 E ----
mc(1, r'畫光線圖時，以直線連接像點 I 與眼睛 E，它與鏡面的交點就是反射點。這方法根據的是哪一項？',
   r'When drawing a ray diagram, the image point I is joined to the eye E with a straight line, and its intersection with the mirror is the point of reflection. This method is based on which of the following?',
   ('進入眼睛的反射光線看來由 I 發出，所以它的反向延長線經過 I', 'the reflected ray entering the eye appears to come from I, so its backward extension passes through I'),
   [('光由眼睛射出，射到鏡上再到達 I', 'light leaves the eye, strikes the mirror and reaches I'),
    ('入射光線經過 I', 'the incident ray passes through I'),
    ('像點 I 在鏡面上', 'the image point I is on the mirror surface')], 'D',
   r'所有由 O 發出的反射光線都看來由 I 發出（反向延長線經過 I），而進入眼睛的那條也必定經過 E，所以它沿 I–E 直線。A：光由物體發出，不是由眼睛發出；B：經過 I 的是反射光線的延長線，不是入射光線；C：像在鏡後，不在鏡面上。',
   r'All reflected rays from O appear to come from I (their backward extensions pass through I), and the one entering the eye must also pass through E, so it lies along the straight line IE. A: light comes from the object, not the eye; B: it is the extension of the reflected ray, not the incident ray, that passes through I; C: the image is behind the mirror, not on its surface.')

# ---- MC34 難：其他作圖方法 ----
mc(3, r'眼睛在 E 看見點物體 O 在一塊平面鏡中的像。O 和 E 離鏡的距離不相同。下列哪些方法可以正確找出反射點 X？\\(1) 找出 O 的像 I，以直線連接 I 與 E，與鏡面的交點為 X。\\(2) 找出 E 在鏡中的像 E$^\prime$，以直線連接 O 與 E$^\prime$，與鏡面的交點為 X。\\(3) 在鏡上取正對 O 的一點與正對 E 的一點之間的中點為 X。',
   r'The eye at E sees the image of a point object O in a plane mirror. O and E are at different distances from the mirror. Which of the following methods can correctly locate the point of reflection X?\\(1) Locate the image I of O; join I and E with a straight line; X is where it meets the mirror.\\(2) Locate the image E$^\prime$ of E in the mirror; join O and E$^\prime$ with a straight line; X is where it meets the mirror.\\(3) Take X as the midpoint between the point on the mirror opposite O and the point opposite E.',
   st('12'), [st('1'), st('13'), st('123')], 'D',
   r'(1) 是標準方法。(2) 亦正確：整個圖對鏡面對稱，直線 OE$^\prime$ 是直線 IE 的鏡像，兩者在鏡面上交於同一點。(3) 錯：只有 O 和 E 離鏡的距離相等時，反射點才在中點；一般而言，反射點較接近離鏡較近的一方。',
   r'(1) is the standard method. (2) is also correct: the whole diagram is symmetrical about the mirror, line OE$^\prime$ is the mirror image of line IE, and both meet the mirror at the same point. (3) is wrong: the point of reflection is at the midpoint only if O and E are equally far from the mirror; in general it is closer to whichever of the two is nearer the mirror.')

# ---- MC35 中：地上的鏡把燈光反射到感應器 ----
hL, hS, D = 2.4, 1.2, 3.0
x = D * hL / (hL + hS)
mc(2, r'一盞小燈 L 在地面以上 2.4 m。一塊平面鏡平放在地上，把燈光反射到一個感應器 S。S 在地面以上 1.2 m，與 L 沿水平方向相距 3.0 m。反射點與 L 正下方的一點相距多遠？',
   r'A small lamp L is 2.4 m above the floor. A plane mirror lying flat on the floor reflects the light to a sensor S, which is 1.2 m above the floor and 3.0 m horizontally from L. How far is the point of reflection from the point directly below L?',
   '%s m' % sf(x, 2), ['%s m' % sf(D * hS / (hL + hS), 2), '%s m' % sf(D / 2, 2), '%s m' % sf(D, 2)], 'C',
   r'L 的像在地面下 2.4 m。由像到 S 的直線豎直方向共橫越 $2.4+1.2=3.6$ m，其中 2.4 m 在地面以下，所以反射點與 L 正下方相距 $3.0\times\dfrac{2.4}{3.6}=%s$ m。A：%s m 是由 S 正下方量起的距離；B：取中點；D：以為反射點在 S 正下方。' % (sf(x, 2), sf(D * hS / (hL + hS), 2)),
   r'The image of L is 2.4 m below the floor. The line from the image to S spans $2.4+1.2=3.6$ m vertically, 2.4 m of which is below the floor, so the point of reflection is $3.0\times\dfrac{2.4}{3.6}=%s$ m from the point below L. A: %s m is measured from the point below S; B: the midpoint; D: the point is wrongly taken to be directly below S.' % (sf(x, 2), sf(D * hS / (hL + hS), 2)))

# ---- MC36 中：45° 鏡，反射光線經過哪一點 ----
M1, M2 = (0, 0), (8, 8)
O, X = (1, 5), (4, 4)
I = reflect(O, M1, M2)
R = (X[0] + (X[0] - I[0]), X[1] + (X[1] - I[1]))
assert near(I, (5, 1)) and near(R, (3, 7))
pts = {'A': (0, 6), 'B': (1, 7), 'C': (4, 8), 'D': (3, 7)}
f = Fig().grid(-1, 0, 9, 9).mirror(M1, M2, (5, 2)).dot(O, 'O', 'left').ray(O, X).dot(X, 'X', 'below right', size=1.4)
for k, p in pts.items():
    f.dot(p, k, 'above', hollow=True)
mcl(2, r'下圖繪於方格上；平面鏡與格線成 $45^\circ$。由點物體 O 發出的一條光線射到鏡上的 X 點。反射光線會經過哪一點？',
    r'The figure is drawn on a grid; the plane mirror makes $45^\circ$ with the grid lines. A ray from the point object O strikes the mirror at X. Through which point will the reflected ray pass?',
    list('ABCD'), 'D',
    r'O 沿對角線（垂直於鏡面）走到鏡面再走同樣距離，得像 I（O 右 4 格、下 4 格）。反射光線沿 I 經 X 的直線：由 I 到 X 向左 1 格、向上 3 格，再向左 1 格、向上 3 格便到 D。A、B：反射角不等於入射角；C：以為反射光線豎直向上。',
    r'From O go along a diagonal (perpendicular to the mirror) to the mirror and the same distance beyond to get the image I (4 right and 4 down from O). The reflected ray lies along the line from I through X: from I to X it goes 1 left and 3 up, and another 1 left and 3 up reaches D. A, B: the angle of reflection is not equal to the angle of incidence; C: the reflected ray is wrongly taken to be vertical.',
    fig=f.out())

# ---- MC37 易：找像時作的線 ----
mc(1, r'用作圖法找點物體 O 在平面鏡中的像時，由 O 向鏡面畫的線應與鏡面成多少度？',
   r'When locating the image of a point object O in a plane mirror by construction, what angle should the line drawn from O to the mirror make with the mirror?',
   r'$90^\circ$', [r'$45^\circ$', ('等於入射角', 'equal to the angle of incidence'), r'$0^\circ$'], 'A',
   r'像在由物體到鏡面的垂線上，且與物體離鏡的距離相等，所以這條線與鏡面成 $90^\circ$。B：只在特別情況下才是 $45^\circ$；C：這條線是作圖線，不是光線，與入射角無關；D：$0^\circ$ 即沿鏡面，不能到達鏡後。',
   r'The image lies on the perpendicular from the object to the mirror, at the same distance behind it, so the line makes $90^\circ$ with the mirror. B: $45^\circ$ only in special cases; C: this is a construction line, not a ray, and has nothing to do with the angle of incidence; D: $0^\circ$ means along the mirror surface, which never reaches behind it.')

# ---- MC38 中：水窪中的燈柱倒影（反求距離）----
ht, he, x = 5.0, 1.5, 2.0
D = x + x * ht / he
mc(2, r'雨後，路面上平靜的水窪可視為一塊平放的平面鏡。一名學生的眼睛離地 1.5 m，看見一枝燈柱頂部（離地 5.0 m）在水窪中的倒影；進入眼睛的光線在水窪上的反射點與學生的水平距離為 2.0 m。燈柱與學生的水平距離是多少？',
   r'After rain, a calm puddle on the road can be regarded as a horizontal plane mirror. A student whose eyes are 1.5 m above the ground sees the reflection of the top of a lamp post (5.0 m above the ground) in the puddle; the point of reflection of the ray entering the eyes is 2.0 m horizontally from the student. What is the horizontal distance between the lamp post and the student?',
   '%s m' % sf(D, 2), ['%s m' % sf(x * ht / he, 2), '%s m' % sf(x + x * he / ht, 2), '%s m' % sf(x * (ht - he) / he, 2)], 'B',
   r'燈柱頂的像在地面下 5.0 m。像、反射點、眼睛在同一直線上，由相似三角形：$\dfrac{y}{5.0}=\dfrac{2.0}{1.5}$，反射點與燈柱相距 $y=%s$ m。總距離 $=2.0+%s=%s$ m。A：只是反射點至燈柱的距離；C：比例倒轉；D：用了高度差 $5.0-1.5$。' % (sf(x * ht / he, 3), sf(x * ht / he, 3), sf(D, 2)),
   r'The image of the top is 5.0 m below the ground. The image, the point of reflection and the eye are collinear; by similar triangles $\dfrac{y}{5.0}=\dfrac{2.0}{1.5}$, so the point of reflection is $y=%s$ m from the lamp post. Total distance $=2.0+%s=%s$ m. A: only the distance from the point of reflection to the post; C: the ratio is inverted; D: the height difference $5.0-1.5$ is used.' % (sf(x * ht / he, 3), sf(x * ht / he, 3), sf(D, 2)))

# ---- MC39 難：眼睛平行鏡面移動，反射點的速率 ----
a, b, v = 0.50, 1.50, 0.80
u = v * a / (a + b)
mc(3, r'一個點物體固定在一塊平面鏡前 0.50 m。一名學生的眼睛在鏡前 1.50 m，以 0.80 m s$^{-1}$ 沿與鏡面平行的方向行走，並一直在鏡中看見物體的像。進入眼睛的光線在鏡上的反射點以多大的速率移動？',
   r'A point object is fixed 0.50 m in front of a plane mirror. A student’s eye, 1.50 m in front of the mirror, moves at 0.80 m s$^{-1}$ parallel to the mirror and keeps seeing the image of the object in the mirror. At what speed does the point of reflection of the ray entering the eye move along the mirror?',
   '%s m s$^{-1}$' % sf(u, 2), ['%s m s$^{-1}$' % sf(v * b / (a + b), 2), '%s m s$^{-1}$' % sf(v, 2), '%s m s$^{-1}$' % sf(v / 2, 2)], 'A',
   r'像固定在鏡後 0.50 m。反射點是像與眼睛連線和鏡面的交點：鏡面把像至眼睛的距離（垂直於鏡面）分成 0.50 m 及 1.50 m，所以反射點沿鏡面的位移總是眼睛位移的 $\dfrac{0.50}{2.00}$，速率 $=0.80\times\dfrac{0.50}{2.00}=%s$ m s$^{-1}$。B：比例倒轉；C：以為與眼睛一樣快；D：以為一定是一半。' % sf(u, 2),
   r'The image is fixed 0.50 m behind the mirror. The point of reflection is where the line from the image to the eye meets the mirror; the mirror divides the perpendicular distance from the image to the eye into 0.50 m and 1.50 m, so the displacement of the point of reflection along the mirror is always $\dfrac{0.50}{2.00}$ of that of the eye. Speed $=0.80\times\dfrac{0.50}{2.00}=%s$ m s$^{-1}$. B: ratio inverted; C: assuming it moves as fast as the eye; D: assuming it is always one half.' % sf(u, 2))

# ---- MC40 易：作圖步驟次序 ----
mc(1, r'要畫出由點物體 O 經平面鏡反射進入眼睛 E 的光線，下列哪一個步驟次序是正確的？',
   r'Which of the following is the correct sequence of steps for drawing the ray from a point object O that enters the eye E after reflection by a plane mirror?',
   ('找出像 I → 連 I 與 E，交鏡面於 X（鏡後用虛線）→ 畫 O 至 X 及 X 至 E 的實線並加箭咀', 'locate the image I → join I and E, meeting the mirror at X (dashed behind the mirror) → draw solid lines O to X and X to E with arrows'),
   [('連 O 與 E → 在中點畫法線 → 由法線量出反射角', 'join O and E → draw a normal at the midpoint → measure the angle of reflection from the normal'),
    ('找出像 I → 連 I 與 O → 由 O 畫直線到 E', 'locate the image I → join I and O → draw a straight line from O to E'),
    ('找出像 I → 由 E 畫實線到 I 並加指向 I 的箭咀', 'locate the image I → draw a solid line from E to I with an arrow pointing to I')], 'B',
   r'先找像，再用像點找反射點，最後畫真正的光線（實線，箭咀由 O 指向鏡、由鏡指向眼）。A：反射點一般不在中點；C：沒有經過鏡面反射；D：光不是由眼睛發出，鏡後亦不應畫實線。',
   r'First locate the image, then use the image point to find the point of reflection, and finally draw the actual rays (solid lines, arrows from O to the mirror and from the mirror to the eye). A: the point of reflection is generally not at the midpoint; C: no reflection at the mirror is involved; D: light does not come from the eye, and no solid line should be drawn behind the mirror.')

# ---- MC41 中：平放鏡，兩個物體，A 的反射點 ----
M1, M2 = (0, 0), (12, 0)
A, Bp, E = (1, 4), (5, 2), (11, 4)
XA = meet(reflect(A, M1, M2), E, M1, M2)
XB = meet(reflect(Bp, M1, M2), E, M1, M2)
assert near(XA, (6, 0)) and near(XB, (7, 0))
pts = {'P': (1, 0), 'Q': (5, 0), 'R': (6, 0), 'S': (7, 0)}
f = Fig().grid(0, -1, 12, 5).mirror(M1, M2, (5, -1)).dot(A, 'A', 'above').dot(Bp, 'B', 'above').eye(E, 200, 'E', 'above')
for k, p in pts.items():
    f.dot(p, k, 'below', hollow=True, size=1.6)
f.s = f.s.replace(r'\node[below,inner sep=2.5pt]', r'\node[above,inner sep=2.5pt,fill=white,inner sep=1pt]')
mcl(2, r'一塊平面鏡平放在地上（側視圖，繪於方格上）。眼睛在 E 同時看見兩個點物體 A 和 B 在鏡中的像。由 A 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'A plane mirror lies flat on the floor (side view, drawn on a grid). The eye at E sees the images of two point objects A and B in the mirror. At which point on the mirror is the ray from A, which enters the eye after reflection, reflected?',
    list('PQRS'), 'R',
    r'A 的像在 P 正下方、鏡下 4 格。連 A$^\prime$ 與 E：橫移 10 格、上升 8 格，上升 4 格（一半）到達鏡面時橫移 5 格，即 R。S 是 B 的光線的反射點（B 的像在鏡下 2 格，連線橫移 6 格上升 6 格，到鏡面時橫移 2 格）；P：A 的正下方；Q：B 的正下方。',
    r'The image of A is directly below P, 4 squares below the mirror. Join A$^\prime$ and E: 10 across and 8 up; after rising 4 (half way) it reaches the mirror having gone 5 across, i.e. R. S is the point of reflection for B’s ray (B’s image is 2 below the mirror; the line goes 6 across and 6 up, reaching the mirror after 2 across); P: directly below A; Q: directly below B.',
    fig=f.out())

# ---- MC42 中：O 移動後哪些量會改變 ----
mc(2, r'眼睛在 E 看見點物體 O 在一塊平面鏡中的像。眼睛位置不變，把 O 沿與鏡面平行的方向移動一段距離，眼睛仍看見 O 的像。下列哪些量會改變？\\(1) 像的位置\\(2) 反射點的位置\\(3) 進入眼睛的反射光線的方向',
   r'The eye at E sees the image of a point object O in a plane mirror. With the eye fixed, O is moved some distance parallel to the mirror, and the eye still sees the image of O. Which of the following quantities will change?\\(1) the position of the image\\(2) the position of the point of reflection\\(3) the direction of the reflected ray entering the eye',
   st('123'), [st('1'), st('12'), st('13')], 'D',
   r'(1) 像與 O 對鏡面對稱，O 移動，像亦移動。(2)、(3) 像移動了，I 與 E 的連線方向改變，與鏡面的交點亦改變，所以反射點和進入眼睛的光線方向都改變。',
   r'(1) The image is symmetrical to O about the mirror, so it moves when O moves. (2), (3) Since the image moves, the line joining I and E changes direction and meets the mirror at a different point, so both the point of reflection and the direction of the ray entering the eye change.')

# ---- MC43 中：由方格求總路程 ----
M1, M2 = (6, 0), (6, 8)
O, E = (3, 1), (1, 7)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
Ltot = dist(O, X) + dist(X, E)
assert abs(Ltot - dist(I, E)) < 1e-9 and abs(Ltot - 10) < 1e-9
f = Fig().grid(-1, 0, 10, 8).mirror(M1, M2, (7, 4)).dot(O, 'O', 'below').eye(E, -20, 'E', 'above')
mc(2, r'下圖為俯視圖，繪於方格上，方格每格代表 1 cm。眼睛在 E 看見點物體 O 在平面鏡中的像。光由 O 經鏡反射到達 E，共走了多遠？',
   r'The figure is a top view drawn on a grid; each square represents 1 cm. The eye at E sees the image of the point object O in the plane mirror. What is the total distance travelled by light from O to E via reflection at the mirror?',
   '%s cm' % sf(Ltot, 3), ['%s cm' % sf(dist(O, E), 2), '%s cm' % sf(8, 2), '%s cm' % sf(14, 3)], 'B',
   r'O 至反射點的距離等於像 I 至反射點的距離，所以總路程 = I 至 E 的直線距離。I 在鏡後 3 格，I 與 E 橫向相距 $3+5=8$ cm、縱向相距 6 cm：$\sqrt{8^2+6^2}=%s$ cm。A：O 直接到 E 的距離；C：只計算垂直於鏡面的距離；D：把三段距離直接相加。' % sf(Ltot, 3),
   r'The distance from O to the point of reflection equals that from the image I to it, so the total path = the straight-line distance from I to E. I is 3 squares behind the mirror; I and E are $3+5=8$ cm apart horizontally and 6 cm apart vertically: $\sqrt{8^2+6^2}=%s$ cm. A: the direct distance from O to E; C: only the distances perpendicular to the mirror; D: simply adding three distances.' % sf(Ltot, 3),
   fig=f.out())

# ---- MC44 中：感應器在直線 L 上哪一點 ----
M1, M2 = (6, 0), (6, 10)
O, X = (3, 2), (6, 5)
I = reflect(O, M1, M2)
R = meet(I, X, (2, 0), (2, 1))
assert near(R, (2, 9))
pts = {'A': (2, 9), 'B': (2, 8), 'C': (2, 5), 'D': (2, 2)}
f = Fig().grid(0, 0, 9, 10).mirror(M1, M2, (7, 5)).dot(O, 'O', 'below').ray(O, X).dot(X, 'X', 'right', size=1.4)
f.raw(r'\draw[thick,dashed,gray] %s -- %s;' % (f.c((2, 0)), f.c((2, 10))))
f.label((2, 0), 'L', 'below')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True)
mcl(2, r'下圖為俯視圖，繪於方格上。由點光源 O 發出的一條光線射到平面鏡上的 X 點，反射光線射到一個放在直線 L 上的感應器。感應器在哪一點？',
    r'The figure is a top view drawn on a grid. A ray from a point source O strikes the plane mirror at X, and the reflected ray reaches a sensor placed on the line L. At which point is the sensor?',
    list('ABCD'), 'A',
    r'O 的像 I 在鏡後 3 格、與 O 同一行。反射光線沿 I 經 X 的直線：由 I 到 X 向左 3 格、向上 3 格；由 X 再向左 4 格到達 L 時再向上 4 格，即 A。B：反射角小於入射角；C：以為反射光線沿法線；D：以為反射光線回到與 O 同高的位置。',
    r'The image I of O is 3 squares behind the mirror, level with O. The reflected ray lies along the line from I through X: from I to X it goes 3 left and 3 up; from X, going 4 more to the left to reach L, it rises another 4, i.e. A. B: the angle of reflection is smaller than the angle of incidence; C: the reflected ray is wrongly taken along the normal; D: the reflected ray is wrongly assumed to return to the level of O.',
    fig=f.out())

# ---- MC45 易：光線圖中不需要的線 ----
mc(1, r'要用光線圖顯示眼睛怎樣看見點物體 O 在平面鏡中的像 I，下列哪一條線是不應該畫的？',
   r'In a ray diagram showing how an eye sees the image I of a point object O in a plane mirror, which of the following lines should NOT be drawn?',
   ('由 O 到 I、加上指向 I 的箭咀的實線', 'a solid line from O to I with an arrow pointing towards I'),
   [('由 I 到反射點的虛線', 'a dashed line from I to the point of reflection'),
    ('由 O 到反射點、加上箭咀的實線', 'a solid line from O to the point of reflection with an arrow'),
    ('由反射點到眼睛、加上箭咀的實線', 'a solid line from the point of reflection to the eye with an arrow')], 'D',
   r'光不會由 O 穿過鏡面到達 I；O 與 I 之間最多只畫一條作圖用的虛線（不加箭咀）來定出像的位置。A、B、C 都是光線圖應有的線。',
   r'Light does not pass through the mirror from O to I; at most a dashed construction line (without an arrow) is drawn between O and I to locate the image. A, B and C are all lines that should appear in the ray diagram.')

# ---- MC46 中：舞台射燈經鏡照亮演員 ----
a, b, dd = 2.4, 1.2, 4.5
x = dd * a / (a + b)
mc(2, r'在一個舞台上，一盞射燈 S 把光束射向後台牆上的一塊平面鏡，反射光束照亮一名演員所站的位置 P。俯視圖中，S 在鏡前 2.4 m，P 在鏡前 1.2 m，兩者沿與鏡面平行的方向相距 4.5 m。光束應射向鏡上哪裏？（以與鏡上正對 S 的一點的距離表示。）',
   r'On a stage, a spotlight S aims its beam at a plane mirror on the back wall, and the reflected beam lights up the position P where an actor stands. In a top view, S is 2.4 m in front of the mirror and P is 1.2 m in front of it; they are 4.5 m apart in the direction parallel to the mirror. Where on the mirror should the beam be aimed? (Give the distance from the point on the mirror directly opposite S.)',
   '%s m' % sf(x, 2), ['%s m' % sf(dd * b / (a + b), 2), '%s m' % sf(dd / 2, 2), '%s m' % sf(dd, 2)], 'A',
   r'P 的像 P$^\prime$ 在鏡後 1.2 m。光束要射向 P$^\prime$：由 S 到 P$^\prime$ 的直線橫越 $2.4+1.2=3.6$ m 時沿鏡面移動 4.5 m，到鏡面時橫越了 2.4 m，所以距離 $=4.5\times\dfrac{2.4}{3.6}=%s$ m。B：由正對 P 的一點量起；C：取中點；D：正對 P 的一點。' % sf(x, 2),
   r'The image P$^\prime$ of P is 1.2 m behind the mirror, and the beam must be aimed towards P$^\prime$: the line from S to P$^\prime$ moves 4.5 m along the mirror while crossing $2.4+1.2=3.6$ m; at the mirror it has crossed 2.4 m, so the distance $=4.5\times\dfrac{2.4}{3.6}=%s$ m. B: measured from the point opposite P; C: the midpoint; D: the point opposite P.' % sf(x, 2))

# ---- MC47 易：物與眼離鏡相同距離 ----
M1, M2 = (6, 0), (6, 8)
O, E = (2, 7), (2, 1)
X = meet(reflect(O, M1, M2), E, M1, M2)
assert near(X, (6, 4))
pts = {'P': (6, 7), 'Q': (6, 5), 'R': (6, 4), 'S': (6, 1)}
f = Fig().grid(0, 0, 9, 8).mirror(M1, M2, (7, 4)).dot(O, 'O', 'above').eye(E, 15, 'E', 'below')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True, size=1.6)
mcl(1, r'下圖為俯視圖，繪於方格上。點物體 O 和眼睛 E 都在平面鏡前 4 格。眼睛看見 O 的像時，進入眼睛的光線在鏡上哪一點反射？',
    r'The figure is a top view drawn on a grid. The point object O and the eye E are both 4 squares in front of the plane mirror. When the eye sees the image of O, at which point on the mirror is the ray entering the eye reflected?',
    list('PQRS'), 'R',
    r'像 I 在鏡後 4 格、與 O 同一行。I 與 E 的連線橫移 8 格、下降 6 格，到鏡面時剛好走了一半（4 格），下降 3 格，即 R——O 和 E 離鏡距離相等，反射點在兩者的正中。P：正對 O；S：正對 E；Q：沒有根據像點作圖。',
    r'The image I is 4 squares behind the mirror, level with O. Line IE goes 8 across and 6 down; it reaches the mirror exactly half way (4 across), having dropped 3, i.e. R. Since O and E are equally far from the mirror, the point of reflection is midway between them. P: opposite O; S: opposite E; Q: not based on the image point.',
    fig=f.out())

# ---- MC48 難：物體移近鏡面後的反射點 ----
M1, M2 = (10, -1), (10, 11)
E, O0, O1 = (4, 0), (4, 10), (6, 10)
X0 = meet(reflect(O0, M1, M2), E, M1, M2)
X1 = meet(reflect(O1, M1, M2), E, M1, M2)
assert near(X0, (10, 5)) and near(X1, (10, 6))
pts = {'P': (10, 4), 'Q': (10, 5), 'R': (10, 6), 'S': (10, 7)}
f = Fig().grid(1, -1, 13, 11).mirror(M1, M2, (11, 5)).dot(O0, 'O', 'above').dot(O1, r'O$^\prime$', 'above', hollow=True)
f.raw(r'\draw[-{Stealth[length=2mm]}] %s -- %s;' % (f.c((4.35, 10)), f.c((5.65, 10))))
f.eye(E, 40, 'E', 'below')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True, size=1.6)
mcl(3, r'下圖為俯視圖，繪於方格上。眼睛在 E 看見點物體 O 在平面鏡中的像，進入眼睛的光線在鏡上的 Q 點反射。眼睛不動，把物體由 O 移到 O$^\prime$（向鏡移近 2 格）。眼睛看見物體的像時，進入眼睛的光線現在在鏡上哪一點反射？',
    r'The figure is a top view drawn on a grid. The eye at E sees the image of a point object O in the plane mirror, and the ray entering the eye is reflected at Q on the mirror. With the eye fixed, the object is moved from O to O$^\prime$ (2 squares closer to the mirror). When the eye sees the image of the object, at which point on the mirror is the ray entering the eye now reflected?',
    list('PQRS'), 'R',
    r'新的像在鏡後 4 格、與 O$^\prime$ 同一行。由像到 E 的直線橫移 $4+6=10$ 格、下降 10 格；到鏡面時橫移了 4 格，下降 4 格，即在 O$^\prime$ 下方 4 格的 R。（原來像在鏡後 6 格，橫移 12 格中的 6 格，下降 5 格到 Q。）物體移近鏡面，反射點移向正對物體的一點。P：方向相反；Q：以為反射點不變；S：移動過多。',
    r'The new image is 4 squares behind the mirror, level with O$^\prime$. The line from it to E goes $4+6=10$ across and 10 down; at the mirror it has gone 4 across and 4 down, i.e. R, 4 squares below O$^\prime$. (Originally the image was 6 behind; after 6 of the 12 squares across, the line had dropped 5, reaching Q.) When the object moves closer to the mirror, the point of reflection moves towards the point opposite the object. P: the wrong direction; Q: assuming the point does not change; S: too large a shift.',
    fig=f.out())

# ---- MC49 易：已畫出像，找交點 ----
M1, M2 = (6, 0), (6, 9)
O, E = (2, 2), (-2, 8)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 4))
pts = {'P': (6, 2), 'Q': (6, 4), 'R': (6, 5), 'S': (6, 8)}
f = Fig().grid(-3, 0, 11, 9).mirror(M1, M2, (7, 4)).dot(O, 'O', 'below').dot(I, 'I', 'below', hollow=True).eye(E, -20, 'E', 'above')
for k, p in pts.items():
    f.dot(p, k, 'left', hollow=True, size=1.6)
mcl(1, r'下圖為俯視圖，繪於方格上。I 是點物體 O 在平面鏡中的像，眼睛在 E。由 O 發出、經鏡反射後進入眼睛的光線，在鏡上哪一點反射？',
    r'The figure is a top view drawn on a grid. I is the image of the point object O in the plane mirror, and the eye is at E. At which point on the mirror is the ray from O, which enters the eye after reflection, reflected?',
    list('PQRS'), 'Q',
    r'以直線連接 I 與 E：橫移 12 格、上升 6 格；到鏡面時橫移 4 格，上升 2 格，即 Q。P：正對 O；R：O 與 E 高度的中點；S：正對 E。',
    r'Join I and E with a straight line: 12 across and 6 up; at the mirror it has gone 4 across and 2 up, i.e. Q. P: opposite O; R: midway between the levels of O and E; S: opposite E.',
    fig=f.out())

# ---- MC50 中：眼睛垂直移離鏡面 ----
mc(2, r'眼睛在 E 看見點物體 O 在一塊平面鏡中的像。O 不動，眼睛沿垂直於鏡面的方向移離鏡面，並仍看見 O 的像。下列哪些敘述是正確的？\\(1) 像的位置不變。\\(2) 反射點移向鏡上正對 O 的一點。\\(3) 反射光線與鏡面的夾角變小。',
   r'The eye at E sees the image of a point object O in a plane mirror. O is fixed, and the eye moves away from the mirror along a line perpendicular to it, still seeing the image of O. Which of the following statements are correct?\\(1) The position of the image does not change.\\(2) The point of reflection moves towards the point on the mirror opposite O.\\(3) The angle between the reflected ray and the mirror decreases.',
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'(1) 像只由 O 和鏡決定，不變。(2) 設 O、E 離鏡 $a$、$b$，沿鏡面相距 $d$，反射點與正對 O 的一點相距 $\dfrac{da}{a+b}$，$b$ 增大時此距離減小，正確。(3) 錯：入射角 $i$ 滿足 $\tan i=\dfrac{d}{a+b}$，$b$ 增大時 $i$ 減小，反射角亦減小，所以反射光線與鏡面的夾角 $(90^\circ-i)$ 變大。',
   r'(1) The image depends only on O and the mirror, so it does not change. (2) If O and E are at distances $a$ and $b$ from the mirror and $d$ apart along it, the point of reflection is $\dfrac{da}{a+b}$ from the point opposite O, which decreases as $b$ increases: correct. (3) Wrong: the angle of incidence $i$ satisfies $\tan i=\dfrac{d}{a+b}$, which decreases as $b$ increases; so the angle of reflection decreases and the angle between the reflected ray and the mirror $(90^\circ-i)$ increases.')

# =====================================================================
# SQ
# =====================================================================
DRAW_ZH = '連 I 與 E，鏡後部分用虛線'
DRAW_EN = 'join I and E, dashed behind the mirror'

# ---- SQ1 易：房間俯視圖，杯 ----
M1, M2 = (7, -1), (7, 8)
O, E = (4, 6), (1, 0)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (7, 4))
f = Fig().grid(-1, -1, 11, 8).mirror(M1, M2, (8, 3)).dot(O, 'O', 'above').eye(E, 25, 'E', 'below')
sq(1, r'下圖為一間房的俯視圖，繪於方格上，方格每格代表 10 cm。牆上掛了一塊平面鏡，枱上有一個杯 O（可視為點物體）。一名學生的眼睛在 E，在鏡中看見杯的像。',
   r'The figure is a top view of a room drawn on a grid; each square represents 10 cm. A plane mirror hangs on a wall, and a cup O (regarded as a point object) is on a table. A student’s eye is at E and sees the image of the cup in the mirror.',
   [P(1, 1, r'在圖中標出杯的像 I。I 在鏡後多遠？', r'Mark the image I of the cup in the figure. How far behind the mirror is I?',
      r'I 在鏡後 3 格、與 O 同一行，即鏡後 30 cm。', r'I is 3 squares behind the mirror on the same row as O, i.e. 30 cm behind the mirror.', '1A'),
    P(3, 2, r'畫出由 O 經鏡反射進入眼睛的光線，並標出反射點 X。X 與鏡上正對 O 的一點相距多遠？',
      r'Draw the ray from O that enters the eye after reflection, and mark the point of reflection X. How far is X from the point on the mirror directly opposite O?',
      r'%s，交鏡面於 X \quad 1\\畫出 O→X、X→E 實線，箭咀指向光前進方向 \quad 1\\I 至 E 橫移 9 格下降 6 格，到鏡面時下降 2 格：X 在正對 O 的一點以下 20 cm \quad 1A' % DRAW_ZH,
      r'%s, meeting the mirror at X \quad 1\\solid lines O→X and X→E with arrows in the direction of travel \quad 1\\from I to E: 9 across, 6 down; at the mirror it has dropped 2 squares, so X is 20 cm below the point opposite O \quad 1A' % DRAW_EN, '1+1+1A'),
    P(2, 2, r'這個像是實像還是虛像？試加以解釋。', r'Is this image real or virtual? Explain.',
      r'虛像 \quad 1\\反射光線並沒有真正經過 I，只是它們的反向延長線相交於 I（像不能投射在屏幕上） \quad 1',
      r'Virtual \quad 1\\The reflected rays do not actually pass through I; only their backward extensions meet at I (the image cannot be formed on a screen) \quad 1', '1+1')],
   fig=f.out())

# ---- SQ2 易：地上的鏡（側視）----
M1, M2 = (0, 0), (12, 0)
L, E = (3, 6), (11, 2)
I = reflect(L, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (9, 0))
f = Fig().grid(0, -1, 12, 7).mirror(M1, M2, (5, -1)).eye(E, 205, 'E', 'above')
f.raw(r'\draw[thick] %s -- %s;' % (f.c((3, 7)), f.c((3, 6.3))))
f.dot(L, 'L', 'right')
sq(1, r'一塊平面鏡平放在課室的地上（側視圖，繪於方格上，方格每格代表 0.25 m）。天花板吊着一盞小燈 L（可視為點光源）。一名蹲下的學生，眼睛在 E，在鏡中看見燈的像。',
   r'A plane mirror lies flat on the floor of a classroom (side view, drawn on a grid; each square represents 0.25 m). A small lamp L (regarded as a point source) hangs from the ceiling. A squatting student, with the eye at E, sees the image of the lamp in the mirror.',
   [P(1, 1, r'在圖中標出燈的像 L$^\prime$。', r'Mark the image L$^\prime$ of the lamp in the figure.',
      r'L$^\prime$ 在 L 正下方、鏡下 6 格（1.5 m） \quad 1', r'L$^\prime$ is directly below L, 6 squares (1.5 m) below the mirror \quad 1', '1'),
    P(2, 2, r'畫出由 L 經鏡反射進入眼睛的光線。反射點與 L 正下方的一點相距多遠？',
      r'Draw the ray from L that enters the eye after reflection. How far is the point of reflection from the point directly below L?',
      r'連 L$^\prime$ 與 E，鏡下部分用虛線；L→X→E 實線加箭咀 \quad 1\\L$^\prime$ 至 E 橫移 8 格上升 8 格，到鏡面時橫移 6 格：$6\times0.25=1.5$ m \quad 1A',
      r'Join L$^\prime$ and E, dashed below the mirror; solid L→X→E with arrows \quad 1\\L$^\prime$ to E: 8 across, 8 up; at the mirror it has gone 6 across: $6\times0.25=1.5$ m \quad 1A', '1+1A'),
    P(1, 2, r'為何由 L$^\prime$ 到鏡面的一段要用虛線畫？', r'Why is the part from L$^\prime$ to the mirror drawn as a dashed line?',
      r'光不會穿過鏡到達鏡下，該線只是反射光線的反向延長線 \quad 1', r'Light does not pass through the mirror to the region below it; the line is only the backward extension of the reflected ray \quad 1', '1')],
   fig=f.out())

# ---- SQ3 中：湖邊樹頂 ----
ht, he, D = 6.0, 1.5, 15.0
x = D * he / (ht + he)
he2 = 0.75
x2 = D * he2 / (ht + he2)
uu = 0.35
f = Fig(uu)
f.mirror((-1, 0), (18, 0), (5, -1))
f.raw(r'\draw[line width=1.2pt] %s -- %s;' % (f.c((1, 0)), f.c((1, 4.4))))
f.raw(r'\draw[thick,fill=gray!25] %s -- %s -- %s -- cycle;' % (f.c((-0.6, 3.0)), f.c((1, 6)), f.c((2.6, 3.0))))
f.dot((1, 6), 'T', 'above')
f.eye((16, 1.5), 195, 'E', 'above', k=0.9)
f.raw(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] %s -- %s node[midway,left] {6.0 m};' % (f.c((-1.3, 0)), f.c((-1.3, 6))))
f.raw(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] %s -- %s node[midway,right] {1.5 m};' % (f.c((17.2, 0)), f.c((17.2, 1.5))))
f.raw(r'\draw[gray] %s -- %s; \draw[gray] %s -- %s;' % (f.c((16.3, 1.5)), f.c((17.5, 1.5)), f.c((-1.6, 6)), f.c((0.7, 6))))
f.raw(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] %s -- %s node[midway,below=3pt] {15 m};' % (f.c((1, -1.6)), f.c((16, -1.6))))
f.raw(r'\draw[gray] %s -- %s; \draw[gray] %s -- %s;' % (f.c((1, -0.9)), f.c((1, -1.9)), f.c((16, 1.0)), f.c((16, -1.9))))
sq(2, r'湖邊有一棵樹，樹頂 T 比湖面高 6.0 m。一名學生在對岸，眼睛 E 比湖面高 1.5 m，與樹沿水平方向相距 15 m（側視圖，按比例繪畫）。平靜的湖面可視為一塊平面鏡，學生看見樹頂的倒影。',
   r'The top T of a tree beside a lake is 6.0 m above the water surface. A student on the opposite bank has the eye E 1.5 m above the water surface, 15 m horizontally from the tree (side view, drawn to scale). The calm water surface can be regarded as a plane mirror, and the student sees the reflection of the treetop.',
   [P(2, 2, r'在圖中標出 T 的像 T$^\prime$，並畫出由 T 經湖面反射進入眼睛的光線。',
      r'Mark the image T$^\prime$ of T in the figure, and draw the ray from T that enters the eye after reflection at the water surface.',
      r'T$^\prime$ 在 T 正下方、湖面下 6.0 m \quad 1\\連 T$^\prime$ 與 E（湖面下用虛線），T→X→E 實線加箭咀 \quad 1',
      r'T$^\prime$ is directly below T, 6.0 m below the surface \quad 1\\join T$^\prime$ and E (dashed below the surface); solid T→X→E with arrows \quad 1', '1+1'),
    P(2, 3, r'求反射點與學生的水平距離。', r'Find the horizontal distance between the point of reflection and the student.',
      r'相似三角形：$\dfrac{x}{1.5}=\dfrac{15}{6.0+1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
      r'Similar triangles: $\dfrac{x}{1.5}=\dfrac{15}{6.0+1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2), '1M+1A'),
    P(2, 3, r'學生蹲下，眼睛降至湖面以上 0.75 m（水平位置不變）。反射點會移近還是移離學生？求新的水平距離。',
      r'The student squats so that the eye is now 0.75 m above the water surface (same horizontal position). Will the point of reflection move towards or away from the student? Find the new horizontal distance.',
      r'$x^\prime=15\times\dfrac{0.75}{6.0+0.75}=%s$ m \quad 1A\\移近學生 \quad 1' % sf(x2, 2),
      r'$x^\prime=15\times\dfrac{0.75}{6.0+0.75}=%s$ m \quad 1A\\It moves towards the student \quad 1' % sf(x2, 2), '1A+1')],
   fig=f.out())
assert sf(x, 2) == '3.0'

# ---- SQ4 中：激光射中目標 ----
M1, M2 = (8, 0), (8, 9)
Lz, Tg = (2, 2), (5, 8)
Ti = reflect(Tg, M1, M2)
X = meet(Lz, Ti, M1, M2)
assert near(X, (8, 6))
inc = math.degrees(math.atan2(X[1] - Lz[1], X[0] - Lz[0]))   # 與法線（水平）的夾角
f = Fig().grid(0, 0, 12, 9).mirror(M1, M2, (9, 4))
f.raw(r'\draw[thick,fill=gray!40] %s rectangle %s;' % (f.c((1.2, 1.75)), f.c((2, 2.25))))
f.label((1.6, 2.25), 'L', 'above')
f.raw(r'\draw[thick] %s circle (0.18); \draw[thick] %s circle (0.07);' % (f.c(Tg), f.c(Tg)))
f.label(Tg, 'T', 'above', 'inner sep=6pt')
f.label((8, 0), 'Y', 'below')
sq(2, r'下圖為俯視圖，繪於方格上，方格每格代表 10 cm。一名學生把激光筆 L 射向一塊豎直的平面鏡，想令反射光束射中目標 T 的中心。鏡的一端為 Y。',
   r'The figure is a top view drawn on a grid; each square represents 10 cm. A student aims a laser pointer L at a vertical plane mirror so that the reflected beam hits the centre of the target T. One end of the mirror is Y.',
   [P(1, 1, r'在圖中標出 T 在鏡中的像 T$^\prime$。', r'Mark the image T$^\prime$ of T in the mirror in the figure.',
      r'T$^\prime$ 在鏡後 3 格、與 T 同一行 \quad 1', r'T$^\prime$ is 3 squares behind the mirror, on the same row as T \quad 1', '1'),
    P(2, 2, r'畫出光束由 L 到 T 的路徑，標出反射點 X，並求 X 與 Y 的距離。',
      r'Draw the path of the beam from L to T, mark the point of reflection X, and find the distance between X and Y.',
      r'連 L 與 T$^\prime$ 交鏡於 X；L→X→T 實線加箭咀 \quad 1\\L 至 T$^\prime$ 橫移 9 格上升 6 格，到鏡面時（橫移 6 格）上升 4 格，X 在 Y 以上 6 格：XY $=%s$ cm \quad 1A' % g((X[1] - M1[1]) * 10),
      r'Join L and T$^\prime$, meeting the mirror at X; solid L→X→T with arrows \quad 1\\L to T$^\prime$: 9 across, 6 up; at the mirror (6 across) it has risen 4, so X is 6 squares above Y: XY $=%s$ cm \quad 1A' % g((X[1] - M1[1]) * 10), '1+1A'),
    P(2, 3, r'求光束射到鏡上的入射角。', r'Find the angle of incidence of the beam on the mirror.',
      r'$\tan i=\dfrac{4}{6}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % sf(inc, 3), r'$\tan i=\dfrac{4}{6}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % sf(inc, 3), '1M+1A'),
    P(1, 2, r'若 T 沿與鏡面垂直的方向移離鏡面，L 不動，要射中 T，X 應向 Y 移近還是移離 Y？',
      r'If T is moved away from the mirror along a line perpendicular to it, with L fixed, should X move towards or away from Y to hit T?',
      r'T$^\prime$ 移離鏡面，L 至 T$^\prime$ 的直線較平，X 向 Y 移近（移向正對 L 的一點） \quad 1',
      r'T$^\prime$ moves further behind the mirror, so line LT$^\prime$ is less steep and X moves towards Y (towards the point opposite L) \quad 1', '1')],
   fig=f.out())

# ---- SQ5 中：兩隻眼睛 ----
M1, M2 = (6, 0), (6, 10)
O, E1, E2 = (3, 5), (0, 8), (0, 2)
I = reflect(O, M1, M2)
X1, X2 = meet(I, E1, M1, M2), meet(I, E2, M1, M2)
assert near(X1, (6, 6)) and near(X2, (6, 4))
f = Fig().grid(-1, 0, 10, 10).mirror(M1, M2, (7, 5)).dot(O, 'O', 'above').eye(E1, -15, r'E$_1$', 'above').eye(E2, 15, r'E$_2$', 'below')
sq(2, r'下圖為一間博物館展廳的俯視圖，繪於方格上，方格每格代表 10 cm。一件細小的展品 O 放在牆上一塊平面鏡前。兩名參觀者的眼睛分別在 E$_1$ 和 E$_2$，都在鏡中看見展品的像。',
   r'The figure is a top view of a museum gallery drawn on a grid; each square represents 10 cm. A small exhibit O is placed in front of a plane mirror on a wall. Two visitors have their eyes at E$_1$ and E$_2$, and both see the image of the exhibit in the mirror.',
   [P(3, 2, r'畫出由 O 分別經鏡反射進入兩隻眼睛的光線。', r'Draw the rays from O that enter each of the two eyes after reflection.',
      r'像 I 在鏡後 3 格、與 O 同一行 \quad 1\\I 分別與 E$_1$、E$_2$ 相連，鏡後用虛線，交鏡於 X$_1$、X$_2$ \quad 1\\O→X$_1$→E$_1$、O→X$_2$→E$_2$ 實線，箭咀方向正確 \quad 1',
      r'Image I is 3 squares behind the mirror, level with O \quad 1\\join I to E$_1$ and to E$_2$, dashed behind the mirror, meeting it at X$_1$ and X$_2$ \quad 1\\solid O→X$_1$→E$_1$ and O→X$_2$→E$_2$ with correct arrows \quad 1', '1+1+1'),
    P(2, 2, r'兩人看見的像是否在同一位置？試加以解釋。', r'Do the two visitors see the image at the same position? Explain.',
      r'是 \quad 1\\像的位置只由物體和鏡決定（與物對鏡面對稱），所有反射光線的反向延長線都經過同一點 I \quad 1',
      r'Yes \quad 1\\The image position depends only on the object and the mirror (symmetrical about the mirror); the backward extensions of all reflected rays pass through the same point I \quad 1', '1+1'),
    P(1, 1, r'求兩條光線在鏡上的反射點相距多遠。', r'Find the distance between the two points of reflection on the mirror.',
      r'X$_1$ 在 O 那一行上方 1 格，X$_2$ 在下方 1 格：相距 20 cm \quad 1A', r'X$_1$ is 1 square above the level of O and X$_2$ is 1 square below: 20 cm apart \quad 1A', '1A')],
   fig=f.out())

# ---- SQ6 中：箭咀物體 ----
M1, M2 = (7, 0), (7, 10)
Bb, A, E = (5, 1), (5, 5), (1, 9)
XA = meet(reflect(A, M1, M2), E, M1, M2)
XB = meet(reflect(Bb, M1, M2), E, M1, M2)
assert near(XA, (7, 6)) and near(XB, (7, 3))
f = Fig().grid(0, 0, 11, 10).mirror(M1, M2, (8, 5)).arrow(Bb, A, 'A', 'above').label(Bb, 'B', 'below', 'inner sep=2.5pt').eye(E, -30, 'E', 'above')
sq(2, r'下圖為側視圖，繪於方格上，方格每格代表 5 cm。一枝豎直的箭咀 AB 放在一塊豎直的平面鏡前，眼睛在 E。',
   r'The figure is a side view drawn on a grid; each square represents 5 cm. A vertical arrow AB stands in front of a vertical plane mirror, and the eye is at E.',
   [P(1, 1, r'在圖中畫出 AB 的像 A$^\prime$B$^\prime$。', r'Draw the image A$^\prime$B$^\prime$ of AB in the figure.',
      r'A$^\prime$B$^\prime$ 在鏡後 2 格，豎直、與 AB 等長、正立（虛線畫出） \quad 1', r'A$^\prime$B$^\prime$ is 2 squares behind the mirror, vertical, the same length as AB and upright (drawn dashed) \quad 1', '1'),
    P(3, 2, r'畫出由 A 和 B 分別經鏡反射進入眼睛的兩條光線。', r'Draw the two rays from A and from B that enter the eye after reflection.',
      r'A$^\prime$E、B$^\prime$E 連線，鏡後用虛線 \quad 1\\反射點：A 的在 A 以上 1 格，B 的在 B 以上 2 格 \quad 1\\A→X$_\mathrm{A}$→E、B→X$_\mathrm{B}$→E 實線，箭咀正確 \quad 1',
      r'Lines A$^\prime$E and B$^\prime$E, dashed behind the mirror \quad 1\\points of reflection: 1 square above A for A, 2 squares above B for B \quad 1\\solid A→X$_\mathrm{A}$→E and B→X$_\mathrm{B}$→E with correct arrows \quad 1', '1+1+1'),
    P(2, 2, r'眼睛要看見整個像，鏡上最少要有多長的一段？這一段的下端比 B 高多少？',
      r'What is the minimum length of the mirror needed for the eye to see the whole image? How much higher than B is the lower end of this part?',
      r'由 X$_\mathrm{B}$ 至 X$_\mathrm{A}$：3 格 $=15$ cm \quad 1A\\下端比 B 高 2 格 $=10$ cm \quad 1A',
      r'From X$_\mathrm{B}$ to X$_\mathrm{A}$: 3 squares $=15$ cm \quad 1A\\The lower end is 2 squares $=10$ cm above B \quad 1A', '1A+1A')],
   fig=f.out())

# ---- SQ7 中：插針法找像 ----
M1, M2 = (6, 0), (6, 10)
O = (3, 5)
I = reflect(O, M1, M2)
P1, P2, P3, P4 = (3, 8), (1, 9), (3, 2), (1, 1)
for a_, b_ in ((P1, P2), (P3, P4)):
    Z = meet(a_, b_, (I[0], 0), (I[0], 1))
    assert near(Z, I)
f = Fig().grid(0, 0, 11, 10).mirror(M1, M2, (7, 5)).dot(O, 'O', 'below')
for p, lab in ((P1, r'P$_1$'), (P2, r'P$_2$'), (P3, r'P$_3$'), (P4, r'P$_4$')):
    f.dot(p, lab, 'below' if p[1] < 5 else 'above', size=2.2)
sq(2, r'一名學生用插針法找平面鏡所成的像。她把一塊平面鏡豎立在白紙上，在鏡前插一枝大頭針 O。',
   r'A student uses pins to locate the image formed by a plane mirror. She stands a plane mirror vertically on a sheet of white paper and sticks a pin O in front of it.',
   [P(3, 4, r'描述她怎樣利用另外四枝大頭針找出 O 的像的位置。', r'Describe how she can use four more pins to locate the position of the image of O.',
      r'由鏡的一側望向 O 的像，插兩枝針 P$_1$、P$_2$，使 P$_1$、P$_2$ 與 O 的像看來在同一直線上 \quad 1\\由另一側觀看，同樣插 P$_3$、P$_4$ \quad 1\\移去針，畫直線 P$_1$P$_2$ 及 P$_3$P$_4$ 並延長到鏡後（虛線），交點就是像的位置 \quad 1',
      r'Looking at the image of O from one side, stick two pins P$_1$ and P$_2$ so that P$_1$, P$_2$ and the image of O appear in a straight line \quad 1\\repeat from another side with P$_3$ and P$_4$ \quad 1\\remove the pins, draw lines P$_1$P$_2$ and P$_3$P$_4$ and extend them behind the mirror (dashed); their intersection is the position of the image \quad 1', '1+1+1'),
    P(2, 2, r'下圖（繪於方格上）顯示她所插的針的位置。找出像的位置，並比較像距與物距。',
      r'The figure below (drawn on a grid) shows the positions of her pins. Locate the image and compare the image distance with the object distance.',
      r'兩直線延長後交於鏡後 3 格、與 O 同一行的一點 \quad 1\\像距 = 物距（都是 3 格），O 與像的連線垂直於鏡面 \quad 1',
      r'The two lines, extended, meet at a point 3 squares behind the mirror on the same row as O \quad 1\\image distance = object distance (3 squares each), and the line joining O and its image is perpendicular to the mirror \quad 1', '1+1', fig=f.out()),
    P(1, 2, r'為何要由兩個不同方向觀察？', r'Why must the image be viewed from two different directions?',
      r'一條視線只能顯示像在哪個方向，要兩條直線相交才可定出像的位置 \quad 1', r'One line of sight only shows the direction of the image; two lines must intersect to fix its position \quad 1', '1')])

# ---- SQ8 難：由反射光線找物體 ----
M1, M2 = (7, 0), (7, 11)
O = (3, 4)
I = reflect(O, M1, M2)
X1, X2, X3 = (7, 8), (7, 2), (7, 6)
R = lambda X, k: (X[0] + k * (X[0] - I[0]), X[1] + k * (X[1] - I[1]))
R1, R2, R3 = R(X1, 0.75), R(X2, 1), R(X3, 1)
assert near(R2, (3, 0)) and near(R3, (3, 8))
f = Fig().grid(0, 0, 13, 11).mirror(M1, M2, (8, 5)).ray(X1, R1).ray(X2, R2).dot(X3, r'X$_3$', 'right', size=1.4)
f.label(X1, r'X$_1$', 'right').label(X2, r'X$_2$', 'right')
sq(3, r'下圖繪於方格上。由一個點物體發出的兩條光線，在平面鏡上的 X$_1$ 和 X$_2$ 反射，圖中只畫出了兩條反射光線。',
   r'The figure is drawn on a grid. Two rays from a point object are reflected at X$_1$ and X$_2$ on a plane mirror; only the two reflected rays are shown.',
   [P(2, 2, r'在圖中找出像 I 的位置。', r'Locate the image I in the figure.',
      r'把兩條反射光線向鏡後反向延長（虛線） \quad 1\\交於鏡後 4 格、X$_2$ 以上 2 格的一點，即 I \quad 1',
      r'Extend the two reflected rays backwards behind the mirror (dashed) \quad 1\\they meet 4 squares behind the mirror and 2 squares above X$_2$, i.e. at I \quad 1', '1+1'),
    P(2, 2, r'找出點物體 O 的位置，並畫出兩條入射光線。', r'Locate the point object O and draw the two incident rays.',
      r'O 與 I 對鏡面對稱：鏡前 4 格、與 I 同一行 \quad 1\\畫 O→X$_1$、O→X$_2$ 實線，箭咀指向鏡 \quad 1',
      r'O is symmetrical to I about the mirror: 4 squares in front, on the same row as I \quad 1\\draw solid O→X$_1$ and O→X$_2$ with arrows towards the mirror \quad 1', '1+1'),
    P(1, 2, r'由 O 發出的另一條光線射到鏡上的 X$_3$。不用量角器，畫出這條光線的反射光線，並說明方法。',
      r'Another ray from O strikes the mirror at X$_3$. Without using a protractor, draw its reflected ray and state the method.',
      r'由 I 經 X$_3$ 畫直線並延長到鏡前（鏡後部分虛線）：反射光線每向左 2 格上升 1 格 \quad 1',
      r'Draw a straight line from I through X$_3$ and extend it in front of the mirror (dashed behind): the reflected ray rises 1 square for every 2 squares to the left \quad 1', '1')],
   fig=f.out())

# ---- SQ9 中：玻璃窗反射燈光（側視）----
M1, M2 = (6, 0), (6, 9)
L, E = (2, 7), (4, 4)
I = reflect(L, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 5))
path = dist(I, E) * 0.4
f = Fig().grid(0, 0, 10, 9).mirror(M1, M2, (7, 4), hatch=True).dot(L, 'L', 'above').eye(E, -10, 'E', 'below')
f.raw(r'\draw[line width=1pt] %s -- %s;' % (f.c((0, 0)), f.c((10, 0))))
sq(2, r'晚上，一間店舖豎直的玻璃窗可視為一塊平面鏡。下圖為側視圖，繪於方格上，方格每格代表 0.4 m，最底的格線為地面。L 為一盞燈，一名行人的眼睛在 E，他在窗中看見燈的像。',
   r'At night, the vertical glass window of a shop can be regarded as a plane mirror. The figure is a side view drawn on a grid; each square represents 0.4 m and the bottom grid line is the ground. L is a lamp, and a pedestrian’s eye is at E. He sees the image of the lamp in the window.',
   [P(2, 2, r'在圖中畫出由 L 經窗反射進入眼睛的光線。', r'Draw in the figure the ray from L that enters the eye after reflection at the window.',
      r'L 的像在窗後 4 格、與 L 同高；連像與 E，窗後用虛線 \quad 1\\L→X→E 實線，箭咀正確 \quad 1',
      r'The image of L is 4 squares behind the window, level with L; join it to E, dashed behind the window \quad 1\\solid L→X→E with correct arrows \quad 1', '1+1'),
    P(1, 1, r'反射點離地多高？', r'How high above the ground is the point of reflection?',
      r'像至 E 橫移 6 格下降 3 格，到窗面時下降 2 格：離地 5 格 $=2.0$ m \quad 1A', r'From the image to E: 6 across, 3 down; at the window it has dropped 2: 5 squares above the ground $=2.0$ m \quad 1A', '1A'),
    P(2, 3, r'求光由燈到眼睛所走的總路程。', r'Find the total distance travelled by the light from the lamp to the eye.',
      r'總路程 = 像至 E 的距離 $=\sqrt{6^2+3^2}$ 格 \quad 1M\\$=\sqrt{45}\times0.4=%s$ m \quad 1A' % sf(path, 2),
      r'Total path = distance from the image to E $=\sqrt{6^2+3^2}$ squares \quad 1M\\$=\sqrt{45}\times0.4=%s$ m \quad 1A' % sf(path, 2), '1M+1A')],
   fig=f.out())

# ---- SQ10 易：浴室鏡（俯視）----
M1, M2 = (0, 8), (10, 8)
O, E = (2, 5), (8, 2)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (4, 8))
f = Fig().grid(0, 1, 10, 8).mirror(M1, M2, (5, 9)).dot(O, 'O', 'below').eye(E, 120, 'E', 'below')
sq(1, r'下圖為浴室的俯視圖，繪於方格上，方格每格代表 5 cm。洗手盆旁放着一個牙刷杯 O，牆上有一塊平面鏡，眼睛在 E。',
   r'The figure is a top view of a bathroom drawn on a grid; each square represents 5 cm. A toothbrush cup O is beside the basin, a plane mirror is on the wall, and the eye is at E.',
   [P(1, 1, r'在圖中標出 O 的像 I。', r'Mark the image I of O in the figure.',
      r'I 在 O 正上方、鏡後 3 格 \quad 1', r'I is directly above O, 3 squares behind the mirror \quad 1', '1'),
    P(2, 2, r'畫出由 O 經鏡反射進入眼睛的光線。反射點與鏡上正對 O 的一點相距多遠？',
      r'Draw the ray from O that enters the eye after reflection. How far is the point of reflection from the point on the mirror directly opposite O?',
      r'連 I 與 E（鏡後虛線），O→X→E 實線加箭咀 \quad 1\\I 至 E 橫移 6 格、縱向 9 格，到鏡面時（縱向 3 格）橫移 2 格：10 cm \quad 1A',
      r'Join I and E (dashed behind the mirror); solid O→X→E with arrows \quad 1\\I to E: 6 across, 9 down; at the mirror (3 down) it has gone 2 across: 10 cm \quad 1A', '1+1A'),
    P(1, 1, r'若眼睛移到另一位置，像 I 的位置會否改變？', r'If the eye moves to another position, will the position of the image I change?',
      r'不會；像的位置只由物體和鏡決定 \quad 1', r'No; the position of the image depends only on the object and the mirror \quad 1', '1')],
   fig=f.out())

# ---- SQ11 中：45° 鏡 ----
M1, M2 = (1, 0), (9, 8)             # y = x - 1
O, E = (2, 5), (0, 3)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
Ep = reflect(E, M1, M2)
X2 = meet(O, Ep, M1, M2)
assert near(I, (6, 1)) and near(X, (3, 2)) and near(Ep, (4, -1)) and near(X2, X)
f = Fig().grid(-1, -2, 10, 8).mirror(M1, M2, (6, 3)).dot(O, 'O', 'above').eye(E, -30, 'E', 'above')
sq(2, r'下圖為俯視圖，繪於方格上。一塊平面鏡與格線成 $45^\circ$，O 為點物體，眼睛在 E。',
   r'The figure is a top view drawn on a grid. A plane mirror makes $45^\circ$ with the grid lines; O is a point object and the eye is at E.',
   [P(2, 2, r'在圖中找出 O 的像 I，並說明你的方法。', r'Locate the image I of O in the figure and state your method.',
      r'由 O 作鏡面的垂線（沿格子對角線向右下） \quad 1\\鏡後取相同距離：I 在 O 右 4 格、下 4 格 \quad 1',
      r'Draw the perpendicular from O to the mirror (along a diagonal of the squares, towards the lower right) \quad 1\\take the same distance behind the mirror: I is 4 squares right and 4 squares down from O \quad 1', '1+1'),
    P(2, 2, r'畫出由 O 經鏡反射進入眼睛的光線，並標出反射點 X。', r'Draw the ray from O that enters the eye after reflection, and mark the point of reflection X.',
      r'連 I 與 E（鏡後虛線），交鏡於 X：X 在 E 右 3 格、下 1 格 \quad 1\\O→X→E 實線加箭咀 \quad 1',
      r'Join I and E (dashed behind the mirror), meeting the mirror at X: 3 squares right and 1 down from E \quad 1\\solid O→X→E with arrows \quad 1', '1+1'),
    P(2, 3, r'另一名學生先找出 E 在鏡中的像 E$^\prime$，再以直線連接 O 與 E$^\prime$。她找到的反射點與 X 是否相同？在圖中驗證並解釋。',
      r'Another student first locates the image E$^\prime$ of E in the mirror, and then joins O and E$^\prime$ with a straight line. Is the point of reflection she finds the same as X? Verify in the figure and explain.',
      r'E$^\prime$ 在 E 右 4 格、下 4 格；O 至 E$^\prime$ 的直線亦經過 X，相同 \quad 1\\整個圖對鏡面對稱，OE$^\prime$ 是 IE 的鏡像，兩線在鏡面上相交於同一點 \quad 1',
      r'E$^\prime$ is 4 right and 4 down from E; the line from O to E$^\prime$ also passes through X, so it is the same \quad 1\\The diagram is symmetrical about the mirror: OE$^\prime$ is the mirror image of IE, so both lines meet the mirror at the same point \quad 1', '1+1')],
   fig=f.out())

# ---- SQ12 難：兩塊互相垂直的鏡 ----
O, E = (5, 2), (2, 6)
I1 = reflect(O, (0, 0), (1, 0))
I2 = reflect(O, (0, 0), (0, 1))
I3 = reflect(I1, (0, 0), (0, 1))
X2 = meet(I3, E, (0, 0), (0, 1))
X1 = meet(I1, X2, (0, 0), (1, 0))
assert near(I3, (-5, -2)) and 0 < X2[1] < 8 and 0 < X1[0] < 9
f = Fig().grid(-6, -3, 9, 8).mirror((0, 0), (9, 0), (4, -1)).mirror((0, 0), (0, 8), (-1, 3)).dot(O, 'O', 'right').eye(E, 210, 'E', 'above')
f.label((9, 0), r'M$_1$', 'above left').label((0, 8), r'M$_2$', 'below right')
sq(3, r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直（俯視圖，繪於方格上）。O 為點物體，眼睛在 E。',
   r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other (top view, drawn on a grid). O is a point object and the eye is at E.',
   [P(2, 2, r'在圖中標出 O 在 M$_1$ 中的像 I$_1$ 及在 M$_2$ 中的像 I$_2$。', r'Mark in the figure the image I$_1$ of O in M$_1$ and the image I$_2$ of O in M$_2$.',
      r'I$_1$：O 正下方、M$_1$ 下 2 格 \quad 1\\I$_2$：O 正左方、M$_2$ 左 5 格 \quad 1',
      r'I$_1$: directly below O, 2 squares below M$_1$ \quad 1\\I$_2$: directly to the left of O, 5 squares to the left of M$_2$ \quad 1', '1+1'),
    P(2, 2, r'眼睛還可看見第三個像 I$_3$。標出 I$_3$，並解釋它是怎樣形成的。', r'The eye can also see a third image I$_3$. Mark I$_3$ and explain how it is formed.',
      r'I$_3$ 在 M$_2$ 左 5 格、M$_1$ 下 2 格（兩鏡交點的對角位置） \quad 1\\光先後被兩塊鏡各反射一次；I$_1$ 對 M$_2$ 來說就像一個物體，I$_3$ 是 I$_1$ 在 M$_2$ 中的像 \quad 1',
      r'I$_3$ is 5 squares left of M$_2$ and 2 squares below M$_1$ (diagonally opposite across the corner) \quad 1\\The light is reflected once by each mirror; I$_1$ acts as an object for M$_2$, and I$_3$ is the image of I$_1$ in M$_2$ \quad 1', '1+1'),
    P(3, 3, r'畫出由 O 發出、先經 M$_1$ 再經 M$_2$ 反射後進入眼睛的光線。', r'Draw the ray from O that is reflected first by M$_1$ and then by M$_2$ before entering the eye.',
      r'連 I$_3$ 與 E（鏡後虛線），交 M$_2$ 於 X$_2$ \quad 1\\連 X$_2$ 與 I$_1$（虛線部分在 M$_1$ 下），交 M$_1$ 於 X$_1$ \quad 1\\O→X$_1$→X$_2$→E 實線，每段加箭咀 \quad 1',
      r'Join I$_3$ and E (dashed behind the mirror), meeting M$_2$ at X$_2$ \quad 1\\join X$_2$ and I$_1$ (dashed below M$_1$), meeting M$_1$ at X$_1$ \quad 1\\solid O→X$_1$→X$_2$→E with an arrow on each segment \quad 1', '1+1+1')],
   fig=f.out())

# ---- SQ13 中：天花板鏡（側視）----
M1, M2 = (0, 6), (12, 6)
O, E = (2, 2), (11, 4)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (8, 6))
path = dist(I, E) * 0.5
f = Fig().grid(0, 0, 12, 6).mirror(M1, M2, (5, 7)).dot(O, 'O', 'below').eye(E, 135, 'E', 'below')
f.raw(r'\draw[line width=1pt] %s -- %s;' % (f.c((0, 0)), f.c((12, 0))))
sq(2, r'一間便利店在天花板上裝了一塊平放、鏡面向下的平面鏡。下圖為側視圖，繪於方格上，方格每格代表 0.5 m。O 為貨架上的一件貨品，收銀員的眼睛在 E，他在鏡中看見 O 的像。',
   r'A convenience store has a plane mirror fixed flat on the ceiling, facing downwards. The figure is a side view drawn on a grid; each square represents 0.5 m. O is an item on a shelf, and the cashier’s eye is at E. He sees the image of O in the mirror.',
   [P(2, 2, r'在圖中畫出由 O 經鏡反射進入眼睛的光線。', r'Draw in the figure the ray from O that enters the eye after reflection.',
      r'O 的像在 O 正上方、鏡上 4 格；連像與 E，鏡上部分用虛線 \quad 1\\O→X→E 實線加箭咀 \quad 1',
      r'The image of O is directly above O, 4 squares above the mirror; join it to E, dashed above the mirror \quad 1\\solid O→X→E with arrows \quad 1', '1+1'),
    P(1, 1, r'反射點與 O 正上方的一點相距多遠？', r'How far is the point of reflection from the point directly above O?',
      r'像至 E 橫移 9 格、下降 6 格，下降 4 格時到鏡面，橫移 6 格 $=3.0$ m \quad 1A', r'From the image to E: 9 across and 6 down; it reaches the mirror after 4 down, having gone 6 across $=3.0$ m \quad 1A', '1A'),
    P(2, 3, r'求光由 O 到眼睛所走的總路程。', r'Find the total distance travelled by the light from O to the eye.',
      r'總路程 = 像至 E 的距離 $=\sqrt{9^2+6^2}\times0.5$ \quad 1M\\$=%s$ m \quad 1A' % sf(path, 2),
      r'Total path = distance from the image to E $=\sqrt{9^2+6^2}\times0.5$ \quad 1M\\$=%s$ m \quad 1A' % sf(path, 2), '1M+1A')],
   fig=f.out())

# ---- SQ14 易：改正錯誤光線圖 ----
M1, M2 = (6, 0), (6, 9)
O, E = (3, 7), (0, 1)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 5))
f = Fig().grid(-1, 0, 11, 9).mirror(M1, M2, (7, 4)).dot(O, 'O', 'above').eye(E, 30, 'E', 'below').dot(I, 'I', 'above', hollow=True)
f.back(O, X, E)
f.raw(r'\draw[thick,-{Stealth[length=2.3mm]}] %s -- %s;' % (f.c(I), f.c(((I[0] + X[0]) / 2, (I[1] + X[1]) / 2))) + r'\draw[thick] %s -- %s;' % (f.c(((I[0] + X[0]) / 2, (I[1] + X[1]) / 2)), f.c(X)))
sq(1, r'一名學生畫了下面的光線圖（繪於方格上），以顯示眼睛 E 怎樣看見點物體 O 在平面鏡中的像 I。',
   r'A student drew the ray diagram below (on a grid) to show how the eye E sees the image I of a point object O in a plane mirror.',
   [P(2, 3, r'指出圖中兩個錯誤。', r'Point out two mistakes in the diagram.',
      r'箭咀方向相反：光應由 O 射到鏡，再反射到眼睛 \quad 1\\I 至鏡面的一段應畫虛線、不加箭咀（光沒有在鏡後行走） \quad 1',
      r'The arrows are reversed: light should travel from O to the mirror and then to the eye \quad 1\\the part from I to the mirror should be dashed with no arrow (no light travels behind the mirror) \quad 1', '1+1'),
    P(1, 2, r'圖中反射點的位置是否正確？試加以解釋。', r'Is the position of the point of reflection in the diagram correct? Explain.',
      r'正確；它在 I 與 E 的連線上（I 至 E 橫移 9 格下降 6 格，到鏡面時下降 2 格） \quad 1',
      r'Correct; it lies on the line joining I and E (from I to E: 9 across, 6 down; at the mirror it has dropped 2) \quad 1', '1')],
   fig=f.out())

# ---- SQ15 中：路程最短 ----
M1, M2 = (5, 0), (5, 10)
O, E = (2, 1), (0, 9)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (5, 4))
path = dist(I, E) * 5
f = Fig().grid(-1, 0, 9, 10).mirror(M1, M2, (6, 5)).dot(O, 'O', 'below').eye(E, -35, 'E', 'above')
sq(2, r'下圖為俯視圖，繪於方格上，方格每格代表 5 cm。O 為點物體，眼睛在 E。',
   r'The figure is a top view drawn on a grid; each square represents 5 cm. O is a point object and the eye is at E.',
   [P(2, 2, r'畫出由 O 經鏡反射進入眼睛的光線，並標出反射點 X。', r'Draw the ray from O that enters the eye after reflection, and mark the point of reflection X.',
      r'像 I 在鏡後 3 格；連 I 與 E（鏡後虛線），交鏡於 X（O 那一行以上 3 格） \quad 1\\O→X→E 實線加箭咀 \quad 1',
      r'Image I is 3 squares behind the mirror; join I and E (dashed behind the mirror), meeting the mirror at X (3 squares above the level of O) \quad 1\\solid O→X→E with arrows \quad 1', '1+1'),
    P(1, 2, r'解釋為何光所走的路程 OX + XE 等於 IE。', r'Explain why the path length OX + XE equals IE.',
      r'O 與 I 對鏡面對稱，所以 OX = IX；I、X、E 在同一直線上，所以 OX + XE = IX + XE = IE \quad 1',
      r'O and I are symmetrical about the mirror, so OX = IX; I, X and E are collinear, so OX + XE = IX + XE = IE \quad 1', '1'),
    P(2, 3, r'求光由 O 到 E 所走的總路程。', r'Find the total distance travelled by the light from O to E.',
      r'$IE=\sqrt{8^2+8^2}$ 格 \quad 1M\\$=%s$ cm \quad 1A' % sf(path, 3), r'$IE=\sqrt{8^2+8^2}$ squares \quad 1M\\$=%s$ cm \quad 1A' % sf(path, 3), '1M+1A')],
   fig=f.out())

# ---- SQ16 難：眼睛平行鏡面移動 ----
a, b, dE, t = 0.40, 1.20, 0.80, 2.0
dX = dE * a / (a + b)
sq(3, r'一個點物體 O 固定在一塊平面鏡前 0.40 m。一名學生的眼睛在鏡前 1.20 m，在 2.0 s 內沿與鏡面平行的方向由 E$_1$ 走到 E$_2$，共走了 0.80 m，期間一直在鏡中看見 O 的像。',
   r'A point object O is fixed 0.40 m in front of a plane mirror. A student’s eye, 1.20 m in front of the mirror, moves parallel to the mirror from E$_1$ to E$_2$, a distance of 0.80 m, in 2.0 s, and keeps seeing the image of O in the mirror throughout.',
   [P(1, 2, r'說明怎樣用作圖法找出眼睛在 E$_1$ 時的反射點。', r'State how to find, by construction, the point of reflection when the eye is at E$_1$.',
      r'找出 O 的像 I（鏡後 0.40 m），以直線連接 I 與 E$_1$，與鏡面的交點即為反射點 \quad 1',
      r'Locate the image I of O (0.40 m behind the mirror), join I and E$_1$ with a straight line; it meets the mirror at the point of reflection \quad 1', '1'),
    P(2, 3, r'求反射點沿鏡面移動了多遠。', r'Find how far the point of reflection moves along the mirror.',
      r'I 與眼睛垂直於鏡面相距 1.60 m，鏡面在離 I 0.40 m 處：位移 $=0.80\times\dfrac{0.40}{1.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dX, 2),
      r'I and the eye are 1.60 m apart perpendicular to the mirror, and the mirror is 0.40 m from I: displacement $=0.80\times\dfrac{0.40}{1.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dX, 2), '1M+1A'),
    P(1, 1, r'求反射點移動的平均速率。', r'Find the average speed of the point of reflection.',
      r'$\dfrac{%s}{2.0}=%s$ m s$^{-1}$ \quad 1A' % (sf(dX, 2), sf(dX / t, 2)), r'$\dfrac{%s}{2.0}=%s$ m s$^{-1}$ \quad 1A' % (sf(dX, 2), sf(dX / t, 2)), '1A'),
    P(1, 2, r'在這段時間內，O 的像有沒有移動？試加以解釋。', r'Does the image of O move during this time? Explain.',
      r'沒有；像的位置只由 O 和鏡決定，與眼睛的位置無關 \quad 1', r'No; the image position depends only on O and the mirror, not on the position of the eye \quad 1', '1')])

# ---- SQ17 易：桌上的鏡與小球（側視）----
M1, M2 = (0, 0), (12, 0)
O, E = (2, 4), (10, 4)
X = meet(reflect(O, M1, M2), E, M1, M2)
assert near(X, (6, 0))
f = Fig().grid(0, -1, 12, 5).mirror(M1, M2, (5, -1)).eye(E, 225, 'E', 'above')
f.raw(r'\draw[thick,fill=gray!30] %s circle (0.16);' % f.c(O)).label(O, 'O', 'above', 'inner sep=5pt')
sq(1, r'一塊平面鏡平放在桌上（側視圖，繪於方格上，方格每格代表 2 cm）。一個小球 O 用細線吊在鏡上方（細線沒有畫出），眼睛在 E。',
   r'A plane mirror lies flat on a table (side view, drawn on a grid; each square represents 2 cm). A small ball O hangs above the mirror on a thread (not shown), and the eye is at E.',
   [P(1, 1, r'在圖中標出小球的像 I。', r'Mark the image I of the ball in the figure.',
      r'I 在 O 正下方、鏡下 4 格（8 cm） \quad 1', r'I is directly below O, 4 squares (8 cm) below the mirror \quad 1', '1'),
    P(2, 2, r'畫出由小球經鏡反射進入眼睛的光線。', r'Draw the ray from the ball that enters the eye after reflection.',
      r'連 I 與 E（鏡下虛線），交鏡於 O 與 E 之間正中的一點 \quad 1\\O→X→E 實線加箭咀 \quad 1',
      r'Join I and E (dashed below the mirror), meeting the mirror midway between O and E \quad 1\\solid O→X→E with arrows \quad 1', '1+1'),
    P(1, 1, r'入射角是多少？', r'What is the angle of incidence?',
      r'入射光線沿法線方向 4 格、沿鏡面方向 4 格：$i=45^\circ$ \quad 1A', r'The incident ray goes 4 squares along the normal and 4 along the mirror: $i=45^\circ$ \quad 1A', '1A')],
   fig=f.out())

# ---- SQ18 難：由物和像找鏡的位置 ----
O, I = (2, 2), (8, 6)
M1, M2 = (1, 10), (7, 1)
E = (-2, 8)
assert near(reflect(O, M1, M2), I) and near(meet(I, E, M1, M2), (3, 7))
f = Fig().grid(-3, 0, 10, 10).dot(O, 'O', 'below').dot(I, 'I', 'right', hollow=True).eye(E, -30, 'E', 'above')
sq(3, r'下圖為俯視圖，繪於方格上。I 是點物體 O 在一塊平面鏡中的像，但鏡沒有畫出。眼睛在 E。',
   r'The figure is a top view drawn on a grid. I is the image of a point object O in a plane mirror, but the mirror is not shown. The eye is at E.',
   [P(2, 2, r'在圖中畫出平面鏡的位置，並說明根據。', r'Draw the position of the plane mirror in the figure and state the reason.',
      r'鏡面是 OI 的垂直平分線 \quad 1\\鏡經過 OI 的中點（O 右 3 格、上 2 格），每向左 2 格上升 3 格 \quad 1',
      r'The mirror is the perpendicular bisector of OI \quad 1\\it passes through the midpoint of OI (3 right and 2 up from O), rising 3 squares for every 2 squares to the left \quad 1', '1+1'),
    P(2, 2, r'畫出由 O 經鏡反射進入眼睛的光線，並標出反射點 X。', r'Draw the ray from O that enters the eye after reflection, and mark the point of reflection X.',
      r'連 I 與 E（鏡後虛線），交鏡於 X：X 在 O 右 1 格、上 5 格 \quad 1\\O→X→E 實線加箭咀 \quad 1',
      r'Join I and E (dashed behind the mirror), meeting the mirror at X: 1 square right and 5 up from O \quad 1\\solid O→X→E with arrows \quad 1', '1+1'),
    P(1, 2, r'為何鏡面一定垂直平分 OI？', r'Why must the mirror be the perpendicular bisector of OI?',
      r'平面鏡的像與物對鏡面對稱：OI 垂直於鏡面，且 O、I 與鏡的距離相等 \quad 1',
      r'The image in a plane mirror is symmetrical to the object about the mirror: OI is perpendicular to the mirror and O and I are equally far from it \quad 1', '1')],
   fig=f.out())

# ---- SQ19 中：拍攝鏡中畫像 ----
a, b, dd = 1.2, 3.0, 1.4
fd = math.hypot(a + b, dd)
xr = dd * a / (a + b)
sq(2, r'一名學生用照相機 C 拍攝一幅畫 P 在牆上一塊平面鏡中的像。俯視圖中，C 在鏡前 1.2 m，P 在鏡前 3.0 m（掛在對面的牆上），兩者沿與鏡面平行的方向相距 1.4 m。照相機要按像與照相機之間的距離對焦。',
   r'A student uses a camera C to photograph the image of a painting P in a plane mirror on a wall. In a top view, C is 1.2 m in front of the mirror and P is 3.0 m in front of it (on the opposite wall); they are 1.4 m apart in the direction parallel to the mirror. The camera must be focused at the distance between the image and the camera.',
   [P(1, 1, r'畫的像在鏡後多遠？', r'How far behind the mirror is the image of the painting?',
      r'3.0 m \quad 1A', r'3.0 m \quad 1A', '1A'),
    P(2, 3, r'求照相機應對焦的距離。', r'Find the distance at which the camera should be focused.',
      r'像與 C 垂直於鏡面相距 $3.0+1.2=4.2$ m：$\sqrt{4.2^2+1.4^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fd, 2),
      r'The image and C are $3.0+1.2=4.2$ m apart perpendicular to the mirror: $\sqrt{4.2^2+1.4^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fd, 2), '1M+1A'),
    P(2, 3, r'由畫發出、進入照相機的光線在鏡上的反射點，與鏡上正對 C 的一點相距多遠？', r'How far is the point of reflection of the ray from the painting entering the camera from the point on the mirror directly opposite C?',
      r'像與 C 的連線橫越 4.2 m 時沿鏡面移動 1.4 m；C 離鏡 1.2 m：$1.4\times\dfrac{1.2}{4.2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(xr, 2),
      r'The line from the image to C moves 1.4 m along the mirror while crossing 4.2 m; C is 1.2 m from the mirror: $1.4\times\dfrac{1.2}{4.2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(xr, 2), '1M+1A')])

# ---- SQ20 易：兩個點物體 ----
M1, M2 = (6, 0), (6, 10)
A, Bp, E = (2, 8), (2, 5), (-2, 2)
XA = meet(reflect(A, M1, M2), E, M1, M2)
XB = meet(reflect(Bp, M1, M2), E, M1, M2)
assert near(XA, (6, 6)) and near(XB, (6, 4))
f = Fig().grid(-3, 0, 10, 10).mirror(M1, M2, (7, 5)).dot(A, 'A', 'above').dot(Bp, 'B', 'above').eye(E, 15, 'E', 'below')
sq(1, r'下圖為俯視圖，繪於方格上，方格每格代表 1 cm。A 和 B 為兩個點物體，眼睛在 E。',
   r'The figure is a top view drawn on a grid; each square represents 1 cm. A and B are two point objects and the eye is at E.',
   [P(1, 1, r'在圖中標出 A 和 B 的像 A$^\prime$ 和 B$^\prime$。', r'Mark the images A$^\prime$ and B$^\prime$ of A and B in the figure.',
      r'A$^\prime$、B$^\prime$ 都在鏡後 4 格，分別與 A、B 同一行 \quad 1', r'A$^\prime$ and B$^\prime$ are both 4 squares behind the mirror, on the same rows as A and B \quad 1', '1'),
    P(2, 2, r'畫出由 A 和 B 分別經鏡反射進入眼睛的光線。', r'Draw the rays from A and from B that enter the eye after reflection.',
      r'A$^\prime$E、B$^\prime$E 連線，鏡後虛線 \quad 1\\A→X$_\mathrm{A}$→E、B→X$_\mathrm{B}$→E 實線加箭咀 \quad 1',
      r'Lines A$^\prime$E and B$^\prime$E, dashed behind the mirror \quad 1\\solid A→X$_\mathrm{A}$→E and B→X$_\mathrm{B}$→E with arrows \quad 1', '1+1'),
    P(1, 1, r'兩個反射點相距多遠？', r'How far apart are the two points of reflection?',
      r'X$_\mathrm{A}$ 在 A 那一行以下 2 格，X$_\mathrm{B}$ 在 B 那一行以下 1 格：相距 2 cm \quad 1A',
      r'X$_\mathrm{A}$ is 2 squares below the level of A and X$_\mathrm{B}$ is 1 square below the level of B: 2 cm apart \quad 1A', '1A')],
   fig=f.out())

# ---- SQ21 中：水窪中燈柱倒影，反求高度 ----
he, x, D = 1.6, 2.4, 9.0
hL = he * (D - x) / x
uu = 0.42
f = Fig(uu)
f.raw(r'\draw[line width=1pt] %s -- %s;' % (f.c((-1, 0)), f.c((11, 0))))
f.mirror((0.3, 0), (3.6, 0), (2, -1))
f.raw(r'\draw[line width=1.4pt] %s -- %s;' % (f.c((9.0, 0)), f.c((9.0, 6.0))))
f.dot((9.0, 6.2), 'L', 'above', size=2.4)
f.eye((0, 1.6), -15, 'E', 'above', k=0.9)
f.raw(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] %s -- %s node[midway,left] {1.6 m};' % (f.c((-0.9, 0)), f.c((-0.9, 1.6))))
f.raw(r'\draw[gray] %s -- %s;' % (f.c((-1.2, 1.6)), f.c((-0.35, 1.6))))
sq(2, r'雨後，一名學生站在路上，看見前面一個水窪中一盞街燈 L 的倒影。平靜的水窪可視為一塊平放的平面鏡。學生的眼睛 E 離地 1.6 m；進入眼睛的光線在水窪上的反射點與學生的水平距離為 2.4 m；燈柱與學生的水平距離為 9.0 m（側視圖，不按比例）。',
   r'After rain, a student standing on a road sees the reflection of a street lamp L in a puddle ahead. The calm puddle can be regarded as a horizontal plane mirror. The student’s eye E is 1.6 m above the ground; the point of reflection of the ray entering the eye is 2.4 m horizontally from the student; the lamp post is 9.0 m horizontally from the student (side view, not to scale).',
   [P(2, 2, r'在圖中畫出 L 的像 L$^\prime$，並畫出由 L 經水窪反射進入眼睛的光線。', r'Draw in the figure the image L$^\prime$ of L and the ray from L that enters the eye after reflection at the puddle.',
      r'L$^\prime$ 在 L 正下方，與 L 離地的距離相等 \quad 1\\連 L$^\prime$ 與 E（地面下用虛線），L→X→E 實線加箭咀 \quad 1',
      r'L$^\prime$ is directly below L, as far below the ground as L is above it \quad 1\\join L$^\prime$ and E (dashed below the ground); solid L→X→E with arrows \quad 1', '1+1'),
    P(2, 3, r'求街燈離地多高。', r'Find the height of the street lamp above the ground.',
      r'相似三角形：$\dfrac{h}{9.0-2.4}=\dfrac{1.6}{2.4}$ \quad 1M\\$h=%s$ m \quad 1A' % sf(hL, 2),
      r'Similar triangles: $\dfrac{h}{9.0-2.4}=\dfrac{1.6}{2.4}$ \quad 1M\\$h=%s$ m \quad 1A' % sf(hL, 2), '1M+1A'),
    P(1, 2, r'學生向街燈走近（仍看見倒影），反射點與他的水平距離會增大還是減小？', r'As the student walks towards the lamp (still seeing the reflection), will the horizontal distance between him and the point of reflection increase or decrease?',
      r'減小（距離 $=D\times\dfrac{1.6}{h+1.6}$，$D$ 減小） \quad 1', r'Decrease (distance $=D\times\dfrac{1.6}{h+1.6}$, and $D$ decreases) \quad 1', '1')],
   fig_zh=f.out().replace(END, r'\node[anchor=north east,font=\footnotesize] at %s {（不按比例）};' % f.c((11, -0.3)) + END),
   fig_en=f.out().replace(END, r'\node[anchor=north east,font=\footnotesize] at %s {(not to scale)};' % f.c((11, -0.3)) + END))

# ---- SQ22 中：舞台射燈 ----
M1, M2 = (-1, 8), (12, 8)
S, Pp = (0, 2), (9, 5)
Pi = reflect(Pp, M1, M2)
X = meet(S, Pi, M1, M2)
assert near(X, (6, 8))
ang = math.degrees(math.atan2(X[1] - S[1], X[0] - S[0]))
f = Fig().grid(-1, 0, 12, 8).mirror(M1, M2, (5, 9))
f.raw(r'\draw[thick,fill=gray!40] %s rectangle %s;' % (f.c((-0.6, 1.6)), f.c((0, 2.4))))
f.label((-0.3, 1.6), 'S', 'below')
f.raw(r'\draw[thick] %s circle (0.15);' % f.c(Pp)).label(Pp, 'P', 'below', 'inner sep=5pt')
sq(2, r'下圖為舞台的俯視圖，繪於方格上，方格每格代表 0.5 m。後台牆上有一塊平面鏡。燈光組同學想把射燈 S 的光束射向鏡，使反射光束照亮演員站立的位置 P。',
   r'The figure is a top view of a stage drawn on a grid; each square represents 0.5 m. A plane mirror is on the back wall. Members of the lighting crew want to aim the beam of the spotlight S at the mirror so that the reflected beam lights up the position P where an actor stands.',
   [P(1, 2, r'解釋為何射燈應瞄準 P 在鏡中的像 P$^\prime$。', r'Explain why the spotlight should be aimed at the image P$^\prime$ of P in the mirror.',
      r'反射光線看來由像點發出／沿像點方向前進；射向 P$^\prime$ 的光束經鏡反射後，必定經過 P \quad 1',
      r'Reflected rays behave as if coming from (or going to) the image point; a beam aimed at P$^\prime$ will, after reflection, pass through P \quad 1', '1'),
    P(2, 2, r'在圖中畫出光束由 S 到 P 的路徑，並標出反射點 X。', r'Draw in the figure the path of the beam from S to P and mark the point of reflection X.',
      r'P$^\prime$ 在 P 正上方、鏡後 3 格；連 S 與 P$^\prime$（鏡後虛線），交鏡於 X \quad 1\\S→X→P 實線加箭咀 \quad 1',
      r'P$^\prime$ is directly above P, 3 squares behind the mirror; join S and P$^\prime$ (dashed behind the mirror), meeting the mirror at X \quad 1\\solid S→X→P with arrows \quad 1', '1+1'),
    P(1, 1, r'X 與鏡上正對 S 的一點相距多遠？', r'How far is X from the point on the mirror directly opposite S?',
      r'S 至 P$^\prime$ 橫移 9 格、縱向 9 格，到鏡面時（縱向 6 格）橫移 6 格 $=3.0$ m \quad 1A',
      r'S to P$^\prime$: 9 across, 9 up; at the mirror (6 up) it has gone 6 across $=3.0$ m \quad 1A', '1A'),
    P(2, 2, r'光束射向鏡時與鏡面成多少度？', r'At what angle to the mirror does the beam strike it?',
      r'S 至 X：沿鏡面 6 格、垂直於鏡面 6 格 \quad 1M\\$%s^\circ$ \quad 1A' % sf(ang, 2),
      r'S to X: 6 squares along the mirror and 6 squares perpendicular to it \quad 1M\\$%s^\circ$ \quad 1A' % sf(ang, 2), '1M+1A')],
   fig=f.out())

# ---- SQ23 易：兩條入射光線 ----
M1, M2 = (6, 0), (6, 10)
O = (2, 4)
I = reflect(O, M1, M2)
X1, X2 = (6, 7), (6, 2)
R1 = (X1[0] + (X1[0] - I[0]), X1[1] + (X1[1] - I[1]))
R2 = (X2[0] + (X2[0] - I[0]), X2[1] + (X2[1] - I[1]))
assert near(R1, (2, 10)) and near(R2, (2, 0))
f = Fig().grid(0, 0, 11, 10).mirror(M1, M2, (7, 5)).dot(O, 'O', 'left').ray(O, X1).ray(O, X2)
f.label(X1, r'X$_1$', 'right').label(X2, r'X$_2$', 'right')
sq(1, r'下圖繪於方格上。由點物體 O 發出的兩條光線分別射到平面鏡上的 X$_1$ 和 X$_2$。',
   r'The figure is drawn on a grid. Two rays from the point object O strike the plane mirror at X$_1$ and X$_2$.',
   [P(2, 2, r'利用 O 的像 I，畫出兩條反射光線。', r'Using the image I of O, draw the two reflected rays.',
      r'I 在鏡後 4 格、與 O 同一行 \quad 1\\由 I 經 X$_1$、X$_2$ 畫直線並延長到鏡前（鏡後虛線）：經 X$_1$ 的反射光線每向左 4 格上升 3 格，經 X$_2$ 的每向左 2 格下降 1 格 \quad 1',
      r'I is 4 squares behind the mirror, level with O \quad 1\\draw straight lines from I through X$_1$ and X$_2$ and extend them in front of the mirror (dashed behind): the reflected ray from X$_1$ rises 3 for every 4 to the left, that from X$_2$ falls 1 for every 2 to the left \quad 1', '1+1'),
    P(1, 2, r'一名觀察者的眼睛接收到其中一條反射光線。他覺得光由哪裏發出？', r'An observer’s eye receives one of the reflected rays. Where does the light seem to come from?',
      r'由像點 I 發出（反射光線的反向延長線經過 I） \quad 1', r'From the image point I (the backward extension of the reflected ray passes through I) \quad 1', '1'),
    P(1, 2, r'解釋為何這個像是虛像。', r'Explain why this image is virtual.',
      r'反射光線沒有真正經過 I，只是看來由 I 發出 \quad 1', r'The reflected rays do not actually pass through I; they only appear to come from it \quad 1', '1')],
   fig=f.out())

# ---- SQ24 難：眼睛後退，入射角的改變 ----
a, b, dd, b2 = 0.30, 0.60, 1.20, 1.50
x1 = dd * a / (a + b)
i1 = math.degrees(math.atan(x1 / a))
x2 = dd * a / (a + b2)
i2 = math.degrees(math.atan(x2 / a))
sq(3, r'一個點物體 O 在一塊平面鏡前 0.30 m，眼睛 E 在鏡前 0.60 m，兩者沿與鏡面平行的方向相距 1.20 m。眼睛在鏡中看見 O 的像。',
   r'A point object O is 0.30 m in front of a plane mirror and the eye E is 0.60 m in front of it; they are 1.20 m apart in the direction parallel to the mirror. The eye sees the image of O in the mirror.',
   [P(2, 3, r'求反射點與鏡上正對 O 的一點相距多遠。', r'Find the distance between the point of reflection and the point on the mirror directly opposite O.',
      r'由像到 E 的直線：$\dfrac{x}{0.30}=\dfrac{1.20}{0.30+0.60}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x1, 2),
      r'Line from the image to E: $\dfrac{x}{0.30}=\dfrac{1.20}{0.30+0.60}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x1, 2), '1M+1A'),
    P(2, 2, r'求入射角。', r'Find the angle of incidence.',
      r'$\tan i=\dfrac{%s}{0.30}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x1, 2), sf(i1, 3)), r'$\tan i=\dfrac{%s}{0.30}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x1, 2), sf(i1, 3)), '1M+1A'),
    P(2, 3, r'眼睛沿垂直於鏡面的方向後退至鏡前 1.50 m，並仍看見 O 的像。求新的入射角，並說明反射點向哪一方向移動。',
      r'The eye moves back, perpendicular to the mirror, to 1.50 m in front of it, and still sees the image of O. Find the new angle of incidence and state the direction in which the point of reflection moves.',
      r'$x^\prime=1.20\times\dfrac{0.30}{1.80}=%s$ m，$\tan i^\prime=\dfrac{%s}{0.30}$，$i^\prime=%s^\circ$ \quad 1A\\反射點移向正對 O 的一點 \quad 1' % (sf(x2, 2), sf(x2, 2), sf(i2, 3)),
      r'$x^\prime=1.20\times\dfrac{0.30}{1.80}=%s$ m, $\tan i^\prime=\dfrac{%s}{0.30}$, $i^\prime=%s^\circ$ \quad 1A\\The point of reflection moves towards the point opposite O \quad 1' % (sf(x2, 2), sf(x2, 2), sf(i2, 3)), '1A+1')])

# ---- SQ25 中：激光經地上的鏡射到天花板 ----
M1, M2 = (0, 0), (12, 0)
Lz, Tg = (0, 4), (9, 8)
Ti = reflect(Tg, M1, M2)
X = meet(Lz, Ti, M1, M2)
assert near(X, (3, 0))
ang = math.degrees(math.atan2(4, 3))
f = Fig().grid(0, -1, 12, 8).mirror(M1, M2, (5, -1))
f.raw(r'\draw[line width=1pt] %s -- %s; \draw[line width=1pt] %s -- %s;' % (f.c((0, -1)), f.c((0, 8)), f.c((0, 8)), f.c((12, 8))))
f.raw(r'\draw[thick,fill=gray!40] %s rectangle %s;' % (f.c((0, 3.7)), f.c((0.7, 4.3))))
f.label((0.7, 4.3), 'L', 'above right')
f.dot(Tg, 'T', 'below')
sq(2, r'下圖為一個房間的側視圖，繪於方格上，方格每格代表 0.25 m。一枝激光筆 L 裝在左面牆上，一塊平面鏡平放在地上。學生想令激光經鏡反射後射中天花板上的 T 點。',
   r'The figure is a side view of a room drawn on a grid; each square represents 0.25 m. A laser pointer L is fixed on the left wall, and a plane mirror lies flat on the floor. A student wants the laser beam, after reflection by the mirror, to hit the point T on the ceiling.',
   [P(2, 2, r'在圖中標出 T 在鏡中的像 T$^\prime$，並畫出光束的路徑。', r'Mark the image T$^\prime$ of T in the mirror and draw the path of the beam.',
      r'T$^\prime$ 在 T 正下方、鏡下 8 格 \quad 1\\連 L 與 T$^\prime$ 交鏡於 X（鏡下虛線）；L→X→T 實線加箭咀 \quad 1',
      r'T$^\prime$ is directly below T, 8 squares below the mirror \quad 1\\join L and T$^\prime$, meeting the mirror at X (dashed below); solid L→X→T with arrows \quad 1', '1+1'),
    P(1, 1, r'反射點 X 與左面牆相距多遠？', r'How far is the point of reflection X from the left wall?',
      r'L 至 T$^\prime$ 橫移 9 格、下降 12 格，下降 4 格時到鏡面，橫移 3 格 $=0.75$ m \quad 1A',
      r'L to T$^\prime$: 9 across, 12 down; it reaches the mirror after 4 down, having gone 3 across $=0.75$ m \quad 1A', '1A'),
    P(2, 2, r'激光筆射出的光束與地面成多少度？', r'At what angle to the floor is the laser beam emitted?',
      r'$\tan\theta=\dfrac{4}{3}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(ang, 3), r'$\tan\theta=\dfrac{4}{3}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(ang, 3), '1M+1A')],
   fig=f.out())

# ---- SQ26 易：方格紙上的小鏡 ----
M1, M2 = (6, 0), (6, 8)
O, E = (4, 6), (2, 0)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 4))
f = Fig().grid(0, -1, 10, 8).mirror(M1, M2, (7, 4)).dot(O, 'O', 'above').eye(E, 50, 'E', 'left')
sq(1, r'一名學生把一塊小平面鏡豎立在方格紙上（俯視圖如下，方格每格代表 1 cm）。O 為一枝大頭針，眼睛在 E。',
   r'A student stands a small plane mirror vertically on a sheet of graph paper (top view below; each square represents 1 cm). O is a pin and the eye is at E.',
   [P(1, 1, r'在圖中標出 O 的像 I。', r'Mark the image I of O in the figure.',
      r'I 在鏡後 2 格、與 O 同一行 \quad 1', r'I is 2 squares behind the mirror, on the same row as O \quad 1', '1'),
    P(2, 2, r'畫出由 O 經鏡反射進入眼睛的光線。', r'Draw the ray from O that enters the eye after reflection.',
      r'連 I 與 E（鏡後虛線），交鏡於 O 那一行以下 2 格的一點 X \quad 1\\O→X→E 實線，箭咀指向光前進方向 \quad 1',
      r'Join I and E (dashed behind the mirror), meeting the mirror at X, 2 squares below the level of O \quad 1\\solid O→X→E with arrows in the direction of travel \quad 1', '1+1'),
    P(1, 2, r'在圖中標出入射角 $i$ 和反射角 $r$。兩者有何關係？', r'Mark the angle of incidence $i$ and the angle of reflection $r$ in the figure. How are they related?',
      r'在 X 畫法線，$i$、$r$ 由法線量起，$i=r$ \quad 1', r'Draw the normal at X; $i$ and $r$ are measured from the normal, and $i=r$ \quad 1', '1')],
   fig=f.out())

# ---- SQ27 中：電筒光束在牆上的光點 ----
M1, M2 = (8, 0), (8, 13)
O, X = (2, 1), (8, 4)
I = reflect(O, M1, M2)
S1 = meet(I, X, (0, 0), (0, 1))
O2 = (5, 1)
S2 = meet(reflect(O2, M1, M2), X, (0, 0), (0, 1))
assert near(S1, (0, 8)) and near(S2, (0, 12))
f = Fig().grid(0, 0, 10, 13).mirror(M1, M2, (9, 5)).ray(O, X).dot(O, 'O', 'below').dot(X, 'X', 'right', size=1.4)
f.raw(r'\draw[line width=1.6pt] %s -- %s;' % (f.c((0, 0)), f.c((0, 13))))
f.label((0, 0), 'K', 'below left').label((0, 13), 'W', 'left')
sq(2, r'下圖為俯視圖，繪於方格上，方格每格代表 0.2 m。電筒 O 的光束射到平面鏡上的 X 點，反射光束射到對面的牆 KW 上，形成一個光點。',
   r'The figure is a top view drawn on a grid; each square represents 0.2 m. The beam from a torch O strikes the plane mirror at X, and the reflected beam reaches the opposite wall KW, forming a spot of light.',
   [P(2, 2, r'利用 O 的像，畫出反射光束，並在牆上標出光點 S。', r'Using the image of O, draw the reflected beam and mark the spot S on the wall.',
      r'O 的像在鏡後 6 格、與 O 同一行；由像經 X 畫直線（鏡後虛線） \quad 1\\反射光束每向左 2 格上升 1 格，S 在 K 以上 8 格 \quad 1',
      r'The image of O is 6 squares behind the mirror, level with O; draw a straight line from it through X (dashed behind) \quad 1\\the reflected beam rises 1 for every 2 to the left, so S is 8 squares above K \quad 1', '1+1'),
    P(1, 1, r'KS 是多少？', r'What is the length KS?', r'$8\times0.2=1.6$ m \quad 1A', r'$8\times0.2=1.6$ m \quad 1A', '1A'),
    P(2, 3, r'把電筒沿與鏡面垂直的方向移近鏡面 3 格（仍射向 X）。求新的 KS。', r'The torch is moved 3 squares closer to the mirror along a line perpendicular to it (still aimed at X). Find the new KS.',
      r'新的像在鏡後 3 格；由像到 X 向左 3 格上升 3 格，反射光束每向左 1 格上升 1 格 \quad 1M\\由 X 向左 8 格到牆，上升 8 格：KS $=12\times0.2=2.4$ m \quad 1A',
      r'The new image is 3 squares behind the mirror; from it to X: 3 left and 3 up, so the reflected beam rises 1 for every 1 to the left \quad 1M\\from X, 8 squares to the wall, rising 8: KS $=12\times0.2=2.4$ m \quad 1A', '1M+1A')],
   fig=f.out())

# ---- SQ28 難：中點法的錯誤 ----
a, b, dd = 0.20, 0.60, 0.80
xc = dd * a / (a + b)
xm = dd / 2
iw = math.degrees(math.atan(xm / a))
rw = math.degrees(math.atan((dd - xm) / b))
ic = math.degrees(math.atan(xc / a))
rc = math.degrees(math.atan((dd - xc) / b))
assert abs(ic - rc) < 1e-9
sq(3, r'一個點物體 O 在一塊平面鏡前 0.20 m，眼睛 E 在鏡前 0.60 m，兩者沿與鏡面平行的方向相距 0.80 m。一名學生說：「由 O 進入眼睛的光線，一定在鏡上正對 O 與正對 E 兩點之間的中點反射。」',
   r'A point object O is 0.20 m in front of a plane mirror and the eye E is 0.60 m in front of it; they are 0.80 m apart in the direction parallel to the mirror. A student says, ‘The ray from O entering the eye must be reflected at the midpoint between the points on the mirror directly opposite O and directly opposite E.’',
   [P(2, 3, r'利用像點，求正確的反射點與鏡上正對 O 的一點相距多遠。', r'Using the image point, find the distance between the correct point of reflection and the point on the mirror directly opposite O.',
      r'像在鏡後 0.20 m；$x=0.80\times\dfrac{0.20}{0.20+0.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(xc, 2),
      r'The image is 0.20 m behind the mirror; $x=0.80\times\dfrac{0.20}{0.20+0.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(xc, 2), '1M+1A'),
    P(3, 4, r'若光線真的在學生所說的中點反射，計算入射角，以及要射到眼睛所需的反射角，從而說明學生的說法錯誤。',
      r'If the ray were reflected at the midpoint suggested by the student, calculate the angle of incidence and the angle of reflection needed for the ray to reach the eye, and hence show that the student is wrong.',
      r'入射角：$\tan i=\dfrac{0.40}{0.20}$，$i=%s^\circ$ \quad 1A\\所需反射角：$\tan r=\dfrac{0.40}{0.60}$，$r=%s^\circ$ \quad 1A\\$i\neq r$，違反反射定律，所以說法錯誤 \quad 1' % (sf(iw, 3), sf(rw, 3)),
      r'Angle of incidence: $\tan i=\dfrac{0.40}{0.20}$, $i=%s^\circ$ \quad 1A\\required angle of reflection: $\tan r=\dfrac{0.40}{0.60}$, $r=%s^\circ$ \quad 1A\\$i\neq r$, violating the law of reflection, so the statement is wrong \quad 1' % (sf(iw, 3), sf(rw, 3)), '1A+1A+1'),
    P(1, 2, r'在甚麼情況下，學生的說法才正確？', r'Under what condition would the student’s statement be correct?',
      r'O 與 E 離鏡的距離相等時 \quad 1', r'When O and E are at equal distances from the mirror \quad 1', '1')])

# ---- SQ29 中：斜放的箭咀 ----
M1, M2 = (7, -1), (7, 10)
A, Bb, E = (4, 8), (1, 5), (-2, 0)
XA = meet(reflect(A, M1, M2), E, M1, M2)
XB = meet(reflect(Bb, M1, M2), E, M1, M2)
assert near(XA, (7, 6)) and near(XB, (7, 3))
f = Fig().grid(-3, -1, 14, 10).mirror(M1, M2, (8, 4)).arrow(Bb, A, 'A', 'above').label(Bb, 'B', 'below', 'inner sep=3pt').eye(E, 25, 'E', 'below')
sq(2, r'下圖為俯視圖，繪於方格上，方格每格代表 2 cm。一枝斜放的箭咀 AB 在一塊平面鏡前，眼睛在 E。',
   r'The figure is a top view drawn on a grid; each square represents 2 cm. A slanting arrow AB lies in front of a plane mirror, and the eye is at E.',
   [P(2, 2, r'在圖中畫出 AB 的像 A$^\prime$B$^\prime$。', r'Draw the image A$^\prime$B$^\prime$ of AB in the figure.',
      r'A$^\prime$ 在鏡後 3 格、與 A 同一行；B$^\prime$ 在鏡後 6 格、與 B 同一行 \quad 1\\以虛線連 A$^\prime$B$^\prime$，箭咀在 A$^\prime$ \quad 1',
      r'A$^\prime$ is 3 squares behind the mirror level with A; B$^\prime$ is 6 squares behind the mirror level with B \quad 1\\join A$^\prime$B$^\prime$ with a dashed line, arrowhead at A$^\prime$ \quad 1', '1+1'),
    P(2, 2, r'畫出由 A 和 B 分別經鏡反射進入眼睛的光線。', r'Draw the rays from A and from B that enter the eye after reflection.',
      r'A$^\prime$E 交鏡於 A 那一行以下 2 格，B$^\prime$E 交鏡於 B 那一行以下 2 格（鏡後虛線） \quad 1\\A→X$_\mathrm{A}$→E、B→X$_\mathrm{B}$→E 實線加箭咀 \quad 1',
      r'A$^\prime$E meets the mirror 2 squares below the level of A, and B$^\prime$E meets it 2 squares below the level of B (dashed behind) \quad 1\\solid A→X$_\mathrm{A}$→E and B→X$_\mathrm{B}$→E with arrows \quad 1', '1+1'),
    P(1, 1, r'兩個反射點相距多遠？', r'How far apart are the two points of reflection?',
      r'3 格 $=6$ cm \quad 1A', r'3 squares $=6$ cm \quad 1A', '1A')],
   fig=f.out())

# ---- SQ30 易：用文字描述作圖步驟 ----
M1, M2 = (6, 0), (6, 9)
O, E = (2, 3), (4, 9)
I = reflect(O, M1, M2)
X = meet(I, E, M1, M2)
assert near(X, (6, 7))
f = Fig().grid(0, 0, 11, 9).mirror(M1, M2, (7, 4)).dot(O, 'O', 'below').eye(E, -20, 'E', 'above')
sq(1, r'下圖為俯視圖，繪於方格上。O 為一塊平面鏡前的點物體，眼睛在 E。',
   r'The figure is a top view drawn on a grid. O is a point object in front of a plane mirror and the eye is at E.',
   [P(2, 3, r'用文字描述怎樣畫出由 O 經鏡反射進入眼睛的光線。', r'Describe in words how to draw the ray from O that enters the eye after reflection.',
      r'由 O 作鏡面的垂線，在鏡後同樣距離定出像 I \quad 1\\連 I 與 E（鏡後虛線）交鏡於 X，再畫 O→X、X→E 實線並加箭咀 \quad 1',
      r'Draw the perpendicular from O to the mirror and mark the image I at the same distance behind it \quad 1\\join I and E (dashed behind the mirror), meeting the mirror at X; then draw solid O→X and X→E with arrows \quad 1', '1+1'),
    P(2, 2, r'在圖中完成光線圖。反射點在 O 那一行以上多少格？', r'Complete the ray diagram in the figure. How many squares above the level of O is the point of reflection?',
      r'I 在鏡後 4 格；I 至 E 橫移 6 格上升 6 格 \quad 1\\到鏡面時橫移 4 格，上升 4 格 \quad 1A',
      r'I is 4 squares behind the mirror; from I to E: 6 across and 6 up \quad 1\\at the mirror it has gone 4 across, so 4 squares up \quad 1A', '1+1A')],
   fig=f.out())

# =====================================================================
# S（短計算）
# =====================================================================
def sim_zh(a, b, d, x):
    return r'像在鏡後 %s；由像到眼睛的直線：$x=%s\times\dfrac{%s}{%s+%s}$ \quad 1M\\$x=%s$' % (a, d, a, a, b, x)


# S1 易（改問反射角，避免與 MC15、S3 同一問法）
a, b, dd = 25, 25, 60
x = dd * a / (a + b)
r1 = math.degrees(math.atan(x / a))
s(1, 2, 3, r'一個點物體在一塊平面鏡前 25 cm，眼睛亦在鏡前 25 cm，兩者沿與鏡面平行的方向相距 60 cm。眼睛在鏡中看見物體的像。求進入眼睛的反射光線的反射角。',
  r'A point object is 25 cm in front of a plane mirror, and an eye is also 25 cm in front of it; they are 60 cm apart in the direction parallel to the mirror. The eye sees the image of the object. Find the angle of reflection of the reflected ray entering the eye.',
  r'像在鏡後 25 cm，像至眼睛的直線在鏡面處剛好走了一半：反射點與正對眼睛的一點相距 $\dfrac{60}{2}=%s$ cm \quad 1M\\$\tan r=\dfrac{%s}{25}$，$r=%s^\circ$ \quad 1A' % (g(x), g(x), sf(r1, 3)),
  r'The image is 25 cm behind the mirror and the line from the image to the eye is exactly half way at the mirror: the point of reflection is $\dfrac{60}{2}=%s$ cm from the point opposite the eye \quad 1M\\$\tan r=\dfrac{%s}{25}$, $r=%s^\circ$ \quad 1A' % (g(x), g(x), sf(r1, 3)))
assert sf(r1, 3) == '50.2'

# S2 易
s(1, 2, 3, r'一盞小燈吊在一塊平放在地上的平面鏡正上方 2.5 m。畫光線圖時，燈的像應畫在哪裏？像與燈相距多遠？',
  r'A small lamp hangs 2.5 m directly above a plane mirror lying flat on the floor. In a ray diagram, where should the image of the lamp be drawn? How far is the image from the lamp?',
  r'像在燈的正下方、鏡下 2.5 m \quad 1A\\像與燈相距 $2\times2.5=5.0$ m \quad 1A',
  r'The image is directly below the lamp, 2.5 m below the mirror \quad 1A\\Distance between image and lamp $=2\times2.5=5.0$ m \quad 1A')

# S3 中
a, b, dd = 0.50, 1.50, 1.60
x = dd * a / (a + b)
s(2, 2, 3, r'一個點物體在牆上一塊平面鏡前 0.50 m，眼睛在鏡前 1.50 m，兩者沿與鏡面平行的方向相距 1.60 m。求由物體進入眼睛的光線在鏡上的反射點與鏡上正對物體的一點的距離。',
  r'A point object is 0.50 m in front of a plane mirror on a wall and an eye is 1.50 m in front of it; they are 1.60 m apart in the direction parallel to the mirror. Find the distance between the point of reflection of the ray from the object entering the eye and the point on the mirror directly opposite the object.',
  r'像在鏡後 0.50 m；由像到眼睛：$x=1.60\times\dfrac{0.50}{0.50+1.50}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
  r'The image is 0.50 m behind the mirror; from the image to the eye: $x=1.60\times\dfrac{0.50}{0.50+1.50}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2))

# S4 中（改問光程，避免與 MC16、S14 同一問法）
ht, he, D = 24.0, 1.6, 64.0
Lp = math.hypot(D, ht + he)
s(2, 2, 3, r'湖邊有一座鐘樓，樓頂比湖面高 24 m。一名學生在對岸，眼睛比湖面高 1.6 m，與鐘樓的水平距離為 64 m。平靜的湖面可視為平面鏡。學生看見樓頂的倒影。求光由樓頂經湖面反射到達學生眼睛所走的總路程。',
  r'A clock tower stands beside a lake, its top 24 m above the water surface. A student on the opposite bank has the eyes 1.6 m above the water surface, 64 m horizontally from the tower. The calm water surface can be regarded as a plane mirror. The student sees the reflection of the top of the tower. Find the total distance travelled by light from the top of the tower to the student’s eyes via reflection at the water surface.',
  r'樓頂的像在湖面下 24 m；總路程 = 像至眼睛的距離 $=\sqrt{64^2+(24+1.6)^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Lp, 2),
  r'The image of the top is 24 m below the surface; total path = distance from the image to the eyes $=\sqrt{64^2+(24+1.6)^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Lp, 2))
assert sf(Lp, 2) == '69'

# S5 中
a, b, dd = 0.8, 1.6, 1.8
Ltot = math.hypot(a + b, dd)
s(2, 2, 3, r'一個點物體在一塊平面鏡前 0.8 m，眼睛在鏡前 1.6 m，兩者沿與鏡面平行的方向相距 1.8 m。求光由物體經鏡反射到達眼睛所走的總路程。',
  r'A point object is 0.8 m in front of a plane mirror and an eye is 1.6 m in front of it; they are 1.8 m apart in the direction parallel to the mirror. Find the total distance travelled by light from the object to the eye via reflection at the mirror.',
  r'總路程 = 像至眼睛的距離 $=\sqrt{(0.8+1.6)^2+1.8^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Ltot, 2),
  r'Total path = distance from the image to the eye $=\sqrt{(0.8+1.6)^2+1.8^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Ltot, 2))

# S6 中
a, b, dd = 0.40, 0.80, 0.90
x = dd * a / (a + b)
i = math.degrees(math.atan(x / a))
s(2, 3, 4, r'一個點物體在一塊平面鏡前 0.40 m，眼睛在鏡前 0.80 m，兩者沿與鏡面平行的方向相距 0.90 m。求由物體進入眼睛的光線的入射角。',
  r'A point object is 0.40 m in front of a plane mirror and an eye is 0.80 m in front of it; they are 0.90 m apart in the direction parallel to the mirror. Find the angle of incidence of the ray from the object that enters the eye.',
  r'反射點與正對物體的一點相距 $0.90\times\dfrac{0.40}{1.20}=%s$ m \quad 1A\\$\tan i=\dfrac{%s}{0.40}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(i, 3)),
  r'The point of reflection is $0.90\times\dfrac{0.40}{1.20}=%s$ m from the point opposite the object \quad 1A\\$\tan i=\dfrac{%s}{0.40}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(i, 3)))

# S7 難
a, b, x = 0.30, 0.90, 0.50
dd = x * (a + b) / a
s(3, 2, 3, r'一個點物體在一塊平面鏡前 0.30 m，眼睛在鏡前 0.90 m。眼睛看見物體的像，進入眼睛的光線在鏡上的反射點與鏡上正對物體的一點相距 0.50 m。物體與眼睛沿與鏡面平行的方向相距多遠？',
  r'A point object is 0.30 m in front of a plane mirror and an eye is 0.90 m in front of it. The eye sees the image of the object, and the point of reflection of the ray entering the eye is 0.50 m from the point on the mirror directly opposite the object. How far apart are the object and the eye in the direction parallel to the mirror?',
  r'$\dfrac{0.50}{d}=\dfrac{0.30}{0.30+0.90}$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dd, 2),
  r'$\dfrac{0.50}{d}=\dfrac{0.30}{0.30+0.90}$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dd, 2))

# S8 易
s(1, 2, 3, r'一塊平面鏡平放在天花板上，鏡面向下。一件貨品在鏡下 1.2 m。在光線圖中，貨品的像在哪裏？由貨品到像的作圖線有多長？',
  r'A plane mirror is fixed flat on a ceiling, facing downwards. An item is 1.2 m below the mirror. In a ray diagram, where is the image of the item? How long is the construction line from the item to its image?',
  r'像在貨品正上方、鏡上 1.2 m \quad 1A\\作圖線長 $2\times1.2=2.4$ m（垂直於鏡面） \quad 1A',
  r'The image is directly above the item, 1.2 m above the mirror \quad 1A\\Length of the construction line $=2\times1.2=2.4$ m (perpendicular to the mirror) \quad 1A')

# S9 中（改問入射角，避免與 MC17 同一問法）
yL, a, yE, b = 4.0, 3.0, 1.6, 1.0
drop = (yL - yE) * a / (a + b)
i9 = math.degrees(math.atan(drop / a))
s(2, 3, 4, r'晚上，一間店舖豎直的玻璃窗可視為平面鏡。一盞燈離地 4.0 m、在窗前 3.0 m；一名行人的眼睛離地 1.6 m、在窗前 1.0 m，兩者在同一個與窗垂直的豎直平面上。行人在窗中看見燈的像。求由燈射到窗上、經反射進入行人眼睛的光線的入射角。',
  r'At night, the vertical glass window of a shop can be regarded as a plane mirror. A lamp is 4.0 m above the ground and 3.0 m in front of the window; a pedestrian’s eyes are 1.6 m above the ground and 1.0 m in front of the window, both in the same vertical plane perpendicular to the window. The pedestrian sees the image of the lamp in the window. Find the angle of incidence of the ray from the lamp that is reflected by the window into the pedestrian’s eyes.',
  r'燈的像在窗後 3.0 m、離地 4.0 m；由像到眼睛橫越 4.0 m 時下降 2.4 m，到窗面時下降 $2.4\times\dfrac{3.0}{4.0}=%s$ m \quad 1M\\入射光線由燈到反射點：沿法線（水平）3.0 m、豎直下降 %s m，$\tan i=\dfrac{%s}{3.0}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(drop, 2), sf(drop, 2), sf(drop, 2), sf(i9, 3)),
  r'The image of the lamp is 3.0 m behind the window, 4.0 m above the ground; from the image to the eyes the line drops 2.4 m over 4.0 m horizontally, so at the window it has dropped $2.4\times\dfrac{3.0}{4.0}=%s$ m \quad 1M\\the incident ray from the lamp to the point of reflection goes 3.0 m along the (horizontal) normal and drops %s m: $\tan i=\dfrac{%s}{3.0}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(drop, 2), sf(drop, 2), sf(drop, 2), sf(i9, 3)))
assert sf(i9, 3) == '31.0'

# S10 中
a, b, d1, d2 = 0.50, 1.00, 0.60, 1.50
x1, x2 = d1 * a / (a + b), d2 * a / (a + b)
s(2, 2, 3, r'一個點物體在一塊平面鏡前 0.50 m。兩隻眼睛都在鏡前 1.00 m、在物體的同一側，沿與鏡面平行的方向分別與物體相距 0.60 m 和 1.50 m，都看見物體的像。求兩條進入眼睛的光線在鏡上的反射點相距多遠。',
  r'A point object is 0.50 m in front of a plane mirror. Two eyes are both 1.00 m in front of the mirror, on the same side of the object, at 0.60 m and 1.50 m from it measured parallel to the mirror; both see the image of the object. Find the distance between the points of reflection of the two rays entering the eyes.',
  r'反射點與正對物體一點的距離為 $d\times\dfrac{0.50}{1.50}$：$%s$ m 及 $%s$ m \quad 1M\\相距 $%s$ m \quad 1A' % (sf(x1, 2), sf(x2, 2), sf(x2 - x1, 2)),
  r'The distance of each point of reflection from the point opposite the object is $d\times\dfrac{0.50}{1.50}$: $%s$ m and $%s$ m \quad 1M\\They are $%s$ m apart \quad 1A' % (sf(x1, 2), sf(x2, 2), sf(x2 - x1, 2)))

# S11 難
a, b, v = 0.60, 0.90, 1.5
u = v * a / (a + b)
s(3, 2, 3, r'一個點物體固定在一塊平面鏡前 0.60 m。一隻眼睛在鏡前 0.90 m，以 1.5 m s$^{-1}$ 沿與鏡面平行的方向移動，並一直看見物體的像。求進入眼睛的光線的反射點沿鏡面移動的速率。',
  r'A point object is fixed 0.60 m in front of a plane mirror. An eye 0.90 m in front of the mirror moves parallel to the mirror at 1.5 m s$^{-1}$ and keeps seeing the image of the object. Find the speed at which the point of reflection of the ray entering the eye moves along the mirror.',
  r'像不動；反射點的位移 $=$ 眼睛位移 $\times\dfrac{0.60}{0.60+0.90}$ \quad 1M\\速率 $=1.5\times0.40=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2),
  r'The image is fixed; displacement of the point of reflection $=$ displacement of the eye $\times\dfrac{0.60}{0.60+0.90}$ \quad 1M\\speed $=1.5\times0.40=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2))

# S12 中
a, b, dd = 0.50, 1.00, 1.20
x = dd * a / (a + b)
th = math.degrees(math.atan(a / x))
s(2, 3, 4, r'俯視圖中，一枝激光筆在牆上一塊平面鏡前 0.50 m，一個目標在鏡前 1.00 m，兩者沿與鏡面平行的方向相距 1.20 m。要令反射光束射中目標，激光筆射出的光束與鏡面應成多少度？',
  r'In a top view, a laser pointer is 0.50 m in front of a plane mirror on a wall and a target is 1.00 m in front of it; they are 1.20 m apart in the direction parallel to the mirror. At what angle to the mirror should the laser beam be emitted so that the reflected beam hits the target?',
  r'光束射向目標的像（鏡後 1.00 m）：反射點與正對激光筆的一點相距 $1.20\times\dfrac{0.50}{1.50}=%s$ m \quad 1M+1A\\$\tan\theta=\dfrac{0.50}{%s}$，$\theta=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(th, 3)),
  r'The beam is aimed at the image of the target (1.00 m behind the mirror): the point of reflection is $1.20\times\dfrac{0.50}{1.50}=%s$ m from the point opposite the laser \quad 1M+1A\\$\tan\theta=\dfrac{0.50}{%s}$, $\theta=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(th, 3)))

# S13 易
s(1, 2, 3, r'在方格紙上，一塊平面鏡沿一條格線豎立。點物體 O 和眼睛 E 都在鏡前 3 格，沿鏡面方向相距 8 格。用像點作圖時，反射點在哪裏？',
  r'On a sheet of graph paper, a plane mirror stands along a grid line. A point object O and the eye E are both 3 squares in front of the mirror, 8 squares apart along the mirror. Using the image point, where is the point of reflection?',
  r'像在鏡後 3 格；像至 E 的直線在鏡面處剛好走了一半 \quad 1M\\反射點在正對 O 的一點與正對 E 的一點之間正中，即離正對 O 的一點 4 格 \quad 1A',
  r'The image is 3 squares behind the mirror; the line from the image to E is exactly half way at the mirror \quad 1M\\The point of reflection is midway between the points opposite O and E, i.e. 4 squares from the point opposite O \quad 1A')

# S14 易
ht, he, D = 6.0, 1.5, 10.0
x = D * he / (ht + he)
s(1, 2, 3, r'雨後，路面上的水窪可視為平放的平面鏡。一名學生的眼睛離地 1.5 m，看見 10 m 外（水平距離）一枝燈柱頂部（離地 6.0 m）在水窪中的倒影。反射點與學生的水平距離是多少？',
  r'After rain, a puddle on the road can be regarded as a horizontal plane mirror. A student whose eyes are 1.5 m above the ground sees, in the puddle, the reflection of the top of a lamp post (6.0 m above the ground) 10 m away horizontally. What is the horizontal distance between the student and the point of reflection?',
  r'$\dfrac{x}{1.5}=\dfrac{10}{6.0+1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2),
  r'$\dfrac{x}{1.5}=\dfrac{10}{6.0+1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x, 2))

# S15 難
he, x, D = 1.5, 3.0, 17.0
h = he * (D - x) / x
s(3, 3, 4, r'一名學生站在湖邊，眼睛比湖面高 1.5 m，看見對岸一棵樹的樹頂在湖中的倒影。進入眼睛的光線在湖面上的反射點與學生的水平距離為 3.0 m，樹與學生的水平距離為 17 m。求樹頂比湖面高多少。',
  r'A student standing by a lake, with the eyes 1.5 m above the water surface, sees the reflection of the top of a tree on the opposite bank. The point of reflection of the ray entering the eyes is 3.0 m horizontally from the student, and the tree is 17 m horizontally from the student. Find the height of the treetop above the water surface.',
  r'樹頂的像在湖面下 $h$；像、反射點、眼睛共線 \quad 1M\\$\dfrac{h}{17-3.0}=\dfrac{1.5}{3.0}$ \quad 1M\\$h=%s$ m \quad 1A' % sf(h, 2),
  r'The image of the treetop is a depth $h$ below the surface; the image, the point of reflection and the eye are collinear \quad 1M\\$\dfrac{h}{17-3.0}=\dfrac{1.5}{3.0}$ \quad 1M\\$h=%s$ m \quad 1A' % sf(h, 2))

# S16 中
a, b, dd = 2, 7, 12
Lsq = math.hypot(a + b, dd)
s(2, 2, 3, r'在方格紙上，方格每格代表 2 cm。一塊平面鏡沿一條格線豎立，點物體 O 在鏡前 2 格，眼睛 E 在鏡前 7 格，兩者沿鏡面方向相距 12 格。求光由 O 經鏡反射到達 E 所走的總路程。',
  r'On a sheet of graph paper, each square represents 2 cm. A plane mirror stands along a grid line; a point object O is 2 squares in front of it and the eye E is 7 squares in front of it, 12 squares apart along the mirror. Find the total distance travelled by light from O to E via reflection at the mirror.',
  r'總路程 = 像至 E 的距離 $=\sqrt{(2+7)^2+12^2}=%s$ 格 \quad 1M\\$=%s\times2=%s$ cm \quad 1A' % (g(Lsq), g(Lsq), sf(2 * Lsq, 2)),
  r'Total path = distance from the image to E $=\sqrt{(2+7)^2+12^2}=%s$ squares \quad 1M\\$=%s\times2=%s$ cm \quad 1A' % (g(Lsq), g(Lsq), sf(2 * Lsq, 2)))

# S17 易
s(1, 2, 3, r'畫光線圖時，一名學生由點物體 O 向平面鏡畫了一條長 6 cm 的垂線，並延長到鏡後定出像 I。O 與 I 相距多遠？I 至鏡面的線應怎樣畫？',
  r'In drawing a ray diagram, a student draws a perpendicular 6 cm long from a point object O to a plane mirror, and extends it behind the mirror to locate the image I. How far apart are O and I? How should the line from I to the mirror be drawn?',
  r'$OI=2\times6=12$ cm \quad 1A\\用虛線畫（鏡後沒有真正的光） \quad 1',
  r'$OI=2\times6=12$ cm \quad 1A\\As a dashed line (no real light behind the mirror) \quad 1')

# S18 中（改問光程，避免與 MC46、SQ22 同一問法）
a, b, dd = 3.0, 1.0, 6.0
Lp = math.hypot(dd, a + b)
s(2, 2, 3, r'舞台上，射燈 S 在後牆一塊平面鏡前 3.0 m，演員站立的位置 P 在鏡前 1.0 m，兩者沿與鏡面平行的方向相距 6.0 m。射燈的光束經鏡反射後照亮 P。求光由 S 經鏡反射到達 P 所走的總路程。',
  r'On a stage, a spotlight S is 3.0 m in front of a plane mirror on the back wall, and the position P where an actor stands is 1.0 m in front of the mirror; they are 6.0 m apart in the direction parallel to the mirror. The beam from S is reflected by the mirror and lights up P. Find the total distance travelled by the light from S to P via reflection at the mirror.',
  r'光束射向 P 的像 P$^\prime$（鏡後 1.0 m），總路程 = S 至 P$^\prime$ 的距離 $=\sqrt{6.0^2+(3.0+1.0)^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Lp, 2),
  r'The beam is aimed at the image P$^\prime$ of P (1.0 m behind the mirror), so total path = distance from S to P$^\prime$ $=\sqrt{6.0^2+(3.0+1.0)^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(Lp, 2))
assert sf(Lp, 2) == '7.2'

# S19 難
p, q = 0.30, 0.40
dI = 2 * math.hypot(p, q)
s(3, 2, 3, r'兩塊豎直的平面鏡 M$_1$ 和 M$_2$ 互相垂直。一個點物體 O 與 M$_1$ 相距 0.30 m，與 M$_2$ 相距 0.40 m。由 O 發出、先後被兩塊鏡各反射一次的光線所形成的像，與 O 相距多遠？',
  r'Two vertical plane mirrors M$_1$ and M$_2$ are perpendicular to each other. A point object O is 0.30 m from M$_1$ and 0.40 m from M$_2$. How far from O is the image formed by rays from O that are reflected once by each mirror?',
  r'該像與 O 對兩鏡的交線成中心對稱，與 O 沿兩個方向分別相距 0.60 m 及 0.80 m \quad 1M\\距離 $=\sqrt{0.60^2+0.80^2}=%s$ m \quad 1A' % sf(dI, 2),
  r'This image is symmetrical to O about the line where the mirrors meet; it is 0.60 m and 0.80 m from O in the two directions \quad 1M\\distance $=\sqrt{0.60^2+0.80^2}=%s$ m \quad 1A' % sf(dI, 2))

# S20 中
a, b, dd = 0.8, 1.6, 1.0
fd = math.hypot(a + b, dd)
s(2, 2, 3, r'一部照相機在牆上一塊平面鏡前 0.8 m，拍攝一個在鏡前 1.6 m 的花瓶在鏡中的像。照相機與花瓶沿與鏡面平行的方向相距 1.0 m。照相機應對焦在多遠的距離？',
  r'A camera 0.8 m in front of a plane mirror on a wall photographs the image of a vase that is 1.6 m in front of the mirror. The camera and the vase are 1.0 m apart in the direction parallel to the mirror. At what distance should the camera be focused?',
  r'像在鏡後 1.6 m，與照相機垂直於鏡面相距 2.4 m：$\sqrt{2.4^2+1.0^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fd, 2),
  r'The image is 1.6 m behind the mirror, 2.4 m from the camera perpendicular to the mirror: $\sqrt{2.4^2+1.0^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fd, 2))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {'MC': 0, 'SQ': 0, 'S': 0}
    dif = {1: 0, 2: 0, 3: 0}
    for q in Q:
        n[q['kind']] += 1
        dif[q['diff']] += 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            for w in ('上題', '參考上題', 'previous question'):
                assert w not in q[k]
    assert n == {'MC': 50, 'SQ': 30, 'S': 20}, n
    tot = sum(dif.values())
    assert 0.25 <= dif[1] / tot <= 0.35 and 0.45 <= dif[2] / tot <= 0.55 and 0.15 <= dif[3] / tot <= 0.25, dif
    return n, dif


_selfcheck()

