# B1 新題：二維位移與速度（批次 B1-b3）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb  # noqa: F401（本批次不用溫度計／燈泡）

TOPICS = {'vec2d': {'zh': '二維位移與速度', 'en': 'Displacement in two dimensions'}}
TP = 'vec2d'
Q = []


# ---------------- 數字 ----------------
def g(x, sf=3):
    """有效數字（保留尾 0）。"""
    if abs(x) < 1e-12:
        return '0'
    e = math.floor(math.log10(abs(x)))
    d = sf - 1 - e
    v = round(x, d)
    if v != 0 and math.floor(math.log10(abs(v))) != e:
        e += 1; d -= 1; v = round(x, d)
    return ('%.*f' % (d, v)) if d > 0 else '%d' % round(v)


def ang(a):
    """角度（一位小數；整數時不寫小數）。"""
    if abs(a - round(a)) < 1e-6:
        return '%d' % round(a)
    return '%.1f' % a


def vec(legs):
    """legs：[(距離, 方位角)]，方位角由正北順時針量（度）。回傳 (東, 北)。"""
    x = sum(d * math.sin(math.radians(b)) for d, b in legs)
    y = sum(d * math.cos(math.radians(b)) for d, b in legs)
    return x, y


def polar(x, y):
    """(東, 北) → (大小, 方位角)。"""
    return math.hypot(x, y), math.degrees(math.atan2(x, y)) % 360


def bear(b):
    """方位角 → 羅盤方向 (zh, en)，例如 N36.9°E。"""
    b %= 360
    for c, z, e in ((0, '正北', 'due north'), (90, '正東', 'due east'), (180, '正南', 'due south'), (270, '正西', 'due west'), (360, '正北', 'due north')):
        if abs(b - c) < 1e-6:
            return z, e
    if b < 90:
        s = 'N%s°E' % ang(b)
    elif b < 180:
        s = 'S%s°E' % ang(180 - b)
    elif b < 270:
        s = 'S%s°W' % ang(b - 180)
    else:
        s = 'N%s°W' % ang(360 - b)
    return s, s


def bxy(x, y):
    return bear(polar(x, y)[1])


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def T(b):
    return PIC + b + END


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def arrow(x1, y1, x2, y2, opt='thick'):
    """箭咀在末端（表示向量）。"""
    return r'\draw[%s,-{Stealth[length=2.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def lab(x1, y1, x2, y2, text, swap=False, sep='5pt'):
    """在線段旁加標籤（auto 放左邊，swap 放右邊）。"""
    return r'\path (%.3f,%.3f) -- (%.3f,%.3f) node[midway,auto%s,inner sep=%s,font=\footnotesize] {%s};' % (
        x1, y1, x2, y2, ',swap' if swap else '', sep, text)


def pt(x, y, name, anc='above'):
    return r'\fill (%.3f,%.3f) circle (1.8pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, anc, x, y, name)


def north(x, y, L=0.8):
    return r'\draw[thick,-{Stealth[length=2.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=1.5pt] {N};' % (x, y, x, y + L)


def barc(x, y, b, r=0.6, text=None, nline=1.0):
    """在 (x,y) 畫正北虛線及由北量起的方位角弧（順時針 b 度，b<0 表示逆時針）。"""
    s = r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y + nline)
    a0, a1 = 90, 90 - b
    s += r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        x + r * math.cos(math.radians(a0)), y + r * math.sin(math.radians(a0)), a0, a1, r)
    if text:
        am = math.radians((a0 + a1) / 2)
        s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + (r + 0.3) * math.cos(am), y + (r + 0.3) * math.sin(am), text)
    return s


def gridfig(nx, ny, s, pts, path=(), extra='', nx0=0, ny0=0, Npos=None, vec_mode=False):
    """正方形方格（每格 s 單位）。pts：{名稱: (i, j, anchor)}；path：依次連線的名稱（箭咀在線中間）。"""
    b = ''
    for i in range(nx0, nx + 1):
        b += r'\draw[gray!55,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (i * s, ny0 * s, i * s, ny * s)
    for j in range(ny0, ny + 1):
        b += r'\draw[gray!55,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (nx0 * s, j * s, nx * s, j * s)
    for a, c in zip(path, path[1:]):
        (i1, j1, _), (i2, j2, _) = pts[a], pts[c]
        b += (arrow if vec_mode else ray)(i1 * s, j1 * s, i2 * s, j2 * s, 'thick')
    for k, (i, j, anc) in pts.items():
        b += pt(i * s, j * s, k, anc)
    if Npos is None:
        Npos = (nx * s + 0.55, ny * s - 1.0)
    b += north(*Npos)
    return T(b + extra)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 題目 builder ----------------
_CNT = {k: 0 for k in 'ABCD'}
_ORD = [0]


def _pick():
    m = min(_CNT.values())
    c = [k for k in 'ABCD' if _CNT[k] == m]
    _ORD[0] += 1
    return c[(_ORD[0] * 3) % len(c)]


def _L(o, i):
    return o[i] if isinstance(o, tuple) else o


def _figs(d, fig, fz, fe, cap):
    if fig:
        d['fig'] = fig
    if fz:
        d['fig_zh'], d['fig_en'] = fz, fe
    if cap:
        d['cap_zh'], d['cap_en'] = cap
    return d


def MC(diff, zh, en, cor, wrong, wz, we, fig=None, fz=None, fe=None, cap=None, ans=None):
    """cor：正確選項；wrong：三個錯誤選項（字串或 (zh, en)）。答案位置自動平均分配。"""
    if ans is None:
        ans = _pick()
    _CNT[ans] += 1
    k = 'ABCD'.index(ans)
    oz = [_L(w, 0) for w in wrong]; oe = [_L(w, 1) for w in wrong]
    oz.insert(k, _L(cor, 0)); oe.insert(k, _L(cor, 1))
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts_zh': oz, 'opts_en': oe, 'answer': ans,
         '_chk': _L(cor, 0), '_chk_en': _L(cor, 1), 'why_zh': wz, 'why_en': we}
    return _figs(d, fig, fz, fe, cap)


def MCF(diff, zh, en, oz, oe, ans, wz, we, fig=None, fz=None, fe=None, cap=None):
    """選項次序固定（判斷題等）。"""
    _CNT[ans] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts_zh': oz, 'opts_en': oe, 'answer': ans,
         'why_zh': wz, 'why_en': we}
    return _figs(d, fig, fz, fe, cap)


O3Z = ['只有 (1) 和 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)']
O3E = ['(1) and (2) only', '(1) and (3) only', '(2) and (3) only', '(1), (2) and (3)']


def o3(*keys):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return [zh[k] for k in keys], [en[k] for k in keys]


def SQ(diff, zh, en, parts, fig=None, fz=None, fe=None, cap=None, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return _figs(d, fig, fz, fe, cap)


def P(marks, lines, zh, en, mz, me, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, az, ae, fig=None, fz=None, fe=None, cap=None):
    d = {'kind': 'S', 'diff': diff, 'topic': TP, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    return _figs(d, fig, fz, fe, cap)


F1 = ('圖 1', 'Figure 1')
Q1 = r'\quad 1'
QM = r'\quad 1M'
QA = r'\quad 1A'
CHK = []  # (計算值, 預期) 自我檢查

# ======================================================================
#  MC（50 題）
# ======================================================================

# MC1 掃地機械人
r1 = math.hypot(2.4, 1.0)
Q.append(MC(1, r'一部掃地機械人在客廳地板上先向東移動 2.4 m，再向北移動 1.0 m。機械人的位移的大小是多少？',
            r'A robot vacuum cleaner on a living-room floor moves 2.4 m due east and then 1.0 m due north. What is the magnitude of its displacement?',
            '%s m' % g(r1), ['%s m' % g(3.4), '%s m' % g(1.4), '%s m' % g(math.sqrt(2.4 ** 2 - 1))],
            r'兩段位移互相垂直，$s=\sqrt{2.4^2+1.0^2}=%s$ m。3.40 m 是走過的距離（直接相加）；1.40 m 是把兩段相減；%s m 是把畢氏定理的平方相減。' % (g(r1), g(math.sqrt(2.4 ** 2 - 1))),
            r"The two displacements are perpendicular, so $s=\sqrt{2.4^2+1.0^2}=%s$ m. 3.40 m is the distance travelled (simple addition); 1.40 m subtracts the two; %s m subtracts the squares in Pythagoras' theorem." % (g(r1), g(math.sqrt(2.4 ** 2 - 1)))))

# MC2 方格：螞蟻 8 右 6 上，每格 5 cm
Q.append(MC(1, r'圖中每一小格代表 5 cm。一隻螞蟻由 O 沿 O $\to$ P $\to$ Q 爬行。螞蟻由 O 至 Q 的位移的大小是多少？',
            r'In the figure, each small square represents 5 cm. An ant crawls from O along O $\to$ P $\to$ Q. What is the magnitude of the displacement of the ant from O to Q?',
            '50 cm', ['70 cm', '10 cm', '35 cm'],
            r'O 至 Q 向右 8 格、向上 6 格，$\sqrt{8^2+6^2}=10$ 格，$10\times5=50$ cm。70 cm 是走過的距離（14 格）；10 cm 漏乘每格 5 cm；35 cm 是把 $8+6$ 格當作位移再除以 2。',
            r'From O to Q it is 8 squares right and 6 squares up, so $\sqrt{8^2+6^2}=10$ squares $=10\times5=50$ cm. 70 cm is the distance travelled (14 squares); 10 cm forgets that each square is 5 cm; 35 cm halves the 14 squares.',
            fig=gridfig(9, 7, 0.5, {'O': (0, 0, 'below left'), 'P': (8, 0, 'below right'), 'Q': (8, 6, 'above right')}, ['O', 'P', 'Q'])))

# MC3 判斷：5 m 與 3 m 合位移可能值
Q.append(MCF(2, r'一個物體先有 5 m 的位移，再有 3 m 的位移（兩段位移的方向不知道）。物體的合位移的大小可能是\par (1) 2 m\par (2) 8 m\par (3) 9 m',
             r'An object has a displacement of 5 m followed by a displacement of 3 m (the directions are unknown). The magnitude of the resultant displacement may be\par (1) 2 m\par (2) 8 m\par (3) 9 m',
             o3('1', '2', '12', '123')[0], o3('1', '2', '12', '123')[1], 'C',
             r'合位移的大小介乎 $5-3=2$ m（方向相反）和 $5+3=8$ m（方向相同）之間，所以 (1)、(2) 都可能；9 m 大於 8 m，不可能。',
             r'The resultant lies between $5-3=2$ m (opposite directions) and $5+3=8$ m (same direction), so (1) and (2) are possible; 9 m exceeds 8 m and is impossible.'))

# MC4 7.0 km W 然後 2.5 km S，求方向
x4, y4 = -7.0, -2.5
R4, b4 = polar(x4, y4)
a4 = math.degrees(math.atan(7.0 / 2.5))
Q.append(MC(2, r'一名行山人士先向西走 7.0 km，再向南走 2.5 km。他的位移的方向是',
            r'A hiker walks 7.0 km due west and then 2.5 km due south. The direction of his displacement is',
            bear(b4), [('S%s°W' % ang(90 - a4),) * 2, ('N%s°W' % ang(a4),) * 2, ('S%s°E' % ang(a4),) * 2],
            r'向西 7.0 km、向南 2.5 km，由南方量起：$\tan\theta=\dfrac{7.0}{2.5}$，$\theta=%s°$，即 %s。S%s°W 是把 tan 的分子分母倒轉了；N…W 和 S…E 弄錯了南北或東西。' % (ang(a4), bear(b4)[0], ang(90 - a4)),
            r'7.0 km west and 2.5 km south. Measured from south: $\tan\theta=\dfrac{7.0}{2.5}$, $\theta=%s°$, i.e. %s. S%s°W inverts the tangent ratio; N…W and S…E get north/south or east/west wrong.' % (ang(a4), bear(b4)[0], ang(90 - a4))))
CHK.append((b4, 180 + a4))

# MC5 國際象棋馬
r5 = 4.0 * math.sqrt(5)
Q.append(MC(1, r'國際象棋棋盤上每一個方格的邊長是 4.0 cm。一隻「馬」由一個方格的中心向前移動兩格、再向右移動一格，到達另一個方格的中心。馬的位移的大小是多少？',
            r"Each square of a chessboard has sides of 4.0 cm. A knight moves from the centre of one square two squares forward and then one square to the right, ending at the centre of another square. What is the magnitude of the knight's displacement?",
            '%s cm' % g(r5), ['12.0 cm', '%s cm' % g(4 * math.sqrt(3)), '8.00 cm'],
            r'向前 $2\times4.0=8.0$ cm，向右 4.0 cm，$s=\sqrt{8.0^2+4.0^2}=%s$ cm。12.0 cm 是走過的距離；%s cm 誤用 $\sqrt{8^2-4^2}$；8.00 cm 只計向前的部分。' % (g(r5), g(4 * math.sqrt(3))),
            r'Forward $2\times4.0=8.0$ cm and right 4.0 cm, so $s=\sqrt{8.0^2+4.0^2}=%s$ cm. 12.0 cm is the distance moved; %s cm wrongly uses $\sqrt{8^2-4^2}$; 8.00 cm counts only the forward part.' % (g(r5), g(4 * math.sqrt(3)))))

# MC6 分針 3 → 8
def _hu(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x))); d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1; v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)
L6 = 8.0; th6 = (8 - 3) / 12 * 360
r6 = 2 * L6 * math.sin(math.radians(th6 / 2))
arc6 = L6 * math.radians(th6)
Q.append(MC(2, r'一個時鐘的分針長 8.0 cm。分針的尖端由指着「3」轉到指着「8」。分針尖端的位移的大小是多少？',
            r'The minute hand of a clock is 8.0 cm long. Its tip turns from pointing at "3" to pointing at "8". What is the magnitude of the displacement of the tip?',
            '%s cm' % _hu(r6), ['%s cm' % _hu(arc6), '%s cm' % _hu(L6), '%s cm' % _hu(2 * L6)],
            r'由 3 至 8 轉了 $\dfrac{5}{12}\times360°=%d°$。尖端的兩個位置與鐘心組成一個等腰三角形，位移 $=2\times8.0\sin%s°=%s$ cm。%s cm 是弧長（走過的距離）；%s cm 以為轉了 60°；%s cm 是直徑，即轉了 180°。' % (th6, ('%g' % (th6 / 2)), _hu(r6), _hu(arc6), _hu(L6), _hu(2 * L6)),
            r'From 3 to 8 the hand turns $\dfrac{5}{12}\times360°=%d°$. The two positions of the tip and the centre form an isosceles triangle, so the displacement $=2\times8.0\sin%s°=%s$ cm. %s cm is the arc length (distance travelled); %s cm corresponds to turning 60°; %s cm is the diameter, i.e. turning 180°.' % (th6, ('%g' % (th6 / 2)), _hu(r6), _hu(arc6), _hu(L6), _hu(2 * L6)), ans='B'))

# MC7 單車 平均速度
R7 = math.hypot(1200, 500); t7 = 360
v7 = R7 / t7; s7 = 1700 / t7
w7a = math.hypot(1200 / 240, 500 / 120); w7b = (1200 / 240 + 500 / 120) / 2
Q.append(MC(2, r'一名單車手用 4.0 分鐘向北騎行 1.2 km，然後用 2.0 分鐘向東騎行 0.50 km。整段行程中，單車手的平均速度的量值是多少？',
            r"A cyclist rides 1.2 km due north in 4.0 minutes and then 0.50 km due east in 2.0 minutes. What is the magnitude of the cyclist's average velocity for the whole journey?",
            '%s m s$^{-1}$' % g(v7), ['%s m s$^{-1}$' % g(s7), '%s m s$^{-1}$' % g(w7a), '%s m s$^{-1}$' % g(w7b)],
            r'位移 $=\sqrt{1200^2+500^2}=%s$ m，總時間 $=6.0\times60=360$ s，平均速度 $=\dfrac{%s}{360}=%s$ m s$^{-1}$。%s m s$^{-1}$ 是平均速率（1700 m ÷ 360 s）；%s m s$^{-1}$ 把兩段速率當作向量相加；%s m s$^{-1}$ 把兩段速率直接平均。' % (g(R7, 4), g(R7, 4), g(v7), g(s7), g(w7a), g(w7b)),
            r'Displacement $=\sqrt{1200^2+500^2}=%s$ m, total time $=6.0\times60=360$ s, average velocity $=\dfrac{%s}{360}=%s$ m s$^{-1}$. %s m s$^{-1}$ is the average speed (1700 m ÷ 360 s); %s m s$^{-1}$ adds the two speeds as vectors; %s m s$^{-1}$ simply averages the two speeds.' % (g(R7, 4), g(R7, 4), g(v7), g(s7), g(w7a), g(w7b))))

# MC8 方格 O A B C，每格 10 m
R8 = math.hypot(2, 8) * 10
Q.append(MC(2, r'圖中每一小格代表 10 m。一隻小狗在草地上沿 O $\to$ A $\to$ B $\to$ C 奔跑。小狗由 O 至 C 的位移的大小是多少？',
            r'In the figure, each small square represents 10 m. A dog runs on a lawn along O $\to$ A $\to$ B $\to$ C. What is the magnitude of the displacement of the dog from O to C?',
            '%s m' % g(R8), ['160 m', '100 m', '%s m' % g(R8 / 10)],
            r'C 在 O 右方 2 格、上方 8 格，$OC=\sqrt{2^2+8^2}=%s$ 格 $=%s$ m。160 m 是走過的距離（$6+5+5=16$ 格）；100 m 把 $2+8$ 格直接相加；%s m 漏乘每格 10 m。' % (g(R8 / 10), g(R8), g(R8 / 10)),
            r'C is 2 squares right and 8 squares up from O, so $OC=\sqrt{2^2+8^2}=%s$ squares $=%s$ m. 160 m is the distance run ($6+5+5=16$ squares); 100 m adds $2+8$ squares; %s m forgets that each square is 10 m.' % (g(R8 / 10), g(R8), g(R8 / 10)),
            fig=gridfig(7, 9, 0.42, {'O': (0, 0, 'below left'), 'A': (6, 0, 'below right'), 'B': (6, 5, 'right'), 'C': (2, 8, 'above left')}, ['O', 'A', 'B', 'C'])))

# MC9 方格 P → Q 方向
b9 = polar(6, -4)[1]
a9 = math.degrees(math.atan(6 / 4))
Q.append(MC(2, r'圖中方格的每一小格代表 1 km。一艘船由 P 直線航行至 Q。船的位移的方向是',
            r"Each small square of the grid in the figure represents 1 km. A boat sails in a straight line from P to Q. The direction of the boat's displacement is",
            bear(b9), [('S%s°E' % ang(90 - a9),) * 2, ('N%s°E' % ang(a9),) * 2, ('S%s°W' % ang(a9),) * 2],
            r'由 P 至 Q 向東 6 格、向南 4 格。由南方量起，$\tan\theta=\dfrac{6}{4}$，$\theta=%s°$，方向為 %s。S%s°E 把 tan 的比倒轉；N…E 和 S…W 看錯了南北或東西。' % (ang(a9), bear(b9)[0], ang(90 - a9)),
            r'From P to Q: 6 squares east and 4 squares south. Measured from south, $\tan\theta=\dfrac{6}{4}$, $\theta=%s°$, so the direction is %s. S%s°E inverts the ratio; N…E and S…W misread north/south or east/west.' % (ang(a9), bear(b9)[0], ang(90 - a9)),
            fig=gridfig(8, 7, 0.45, {'P': (1, 6, 'above left'), 'Q': (7, 2, 'below right')}, ['P', 'Q'])))
CHK.append((b9, 180 - a9))

# MC10 扶手電梯
r10 = math.hypot(9.0, 15.6)
Q.append(MC(1, r'一名乘客乘搭商場的扶手電梯，由下層到上層時上升了 9.0 m，同時水平移動了 15.6 m。乘客的位移的大小是多少？',
            r"A passenger on a shopping-mall escalator rises 9.0 m vertically while moving 15.6 m horizontally from the lower floor to the upper floor. What is the magnitude of the passenger's displacement?",
            '%s m' % g(r10), ['24.6 m', '6.60 m', '%s m' % g(math.sqrt(15.6 ** 2 - 81))],
            r'豎直和水平的位移互相垂直：$s=\sqrt{9.0^2+15.6^2}=%s$ m。24.6 m 把兩者直接相加；6.60 m 相減；%s m 把平方相減。' % (g(r10), g(math.sqrt(15.6 ** 2 - 81))),
            r'The vertical and horizontal displacements are perpendicular: $s=\sqrt{9.0^2+15.6^2}=%s$ m. 24.6 m adds them; 6.60 m subtracts them; %s m subtracts the squares.' % (g(r10), g(math.sqrt(15.6 ** 2 - 81)))))

# MC11 20 km N40°E 向北分量
n11 = 20 * math.cos(math.radians(40)); e11 = 20 * math.sin(math.radians(40))
Q.append(MC(2, r'一艘船由港口出發，其位移是 20 km N40°E。這時船在港口以北多遠？',
            r'A ship leaves a harbour and its displacement is 20 km N40°E. How far north of the harbour is the ship?',
            '%s km' % g(n11), ['%s km' % g(e11), '20.0 km', '%s km' % g(20 / math.cos(math.radians(40)))],
            r'角度由北量起，向北分量 $=20\cos40°=%s$ km。%s km 是向東分量 $20\sin40°$；20.0 km 是位移的大小；%s km 誤用 $\dfrac{20}{\cos40°}$。' % (g(n11), g(e11), g(20 / math.cos(math.radians(40)))),
            r'The angle is measured from north, so the northward component $=20\cos40°=%s$ km. %s km is the eastward component $20\sin40°$; 20.0 km is the magnitude of the displacement; %s km wrongly uses $\dfrac{20}{\cos40°}$.' % (g(n11), g(e11), g(20 / math.cos(math.radians(40))))))

# MC12 3.0 km E 然後 5.0 km N60°E
x12, y12 = vec([(3.0, 90), (5.0, 60)])
R12 = math.hypot(x12, y12)
xw, yw = 3.0 + 5 * math.cos(math.radians(60)), 5 * math.sin(math.radians(60))
Rw12 = math.hypot(xw, yw)
Q.append(MC(3, r'一部航拍機先向正東飛行 3.0 km，再向 N60°E 方向飛行 5.0 km（兩段都是水平飛行）。航拍機的位移的大小是多少？',
            r"A drone flies 3.0 km due east and then 5.0 km in the direction N60°E (both horizontally). What is the magnitude of the drone's displacement?",
            '%s km' % g(R12), ['%s km' % g(Rw12), '8.00 km', '%s km' % g(math.hypot(3, 5))],
            r'第二段：向東 $5.0\sin60°=%s$ km、向北 $5.0\cos60°=2.50$ km。總共向東 %s km、向北 2.50 km，$s=\sqrt{%s^2+2.50^2}=%s$ km。%s km 把 sin、cos 用錯（以為 60° 由東量起）；8.00 km 把大小直接相加；%s km 誤當兩段互相垂直。' % (g(5 * math.sin(math.radians(60))), g(x12), g(x12), g(R12), g(Rw12), g(math.hypot(3, 5))),
            r'Second leg: east $5.0\sin60°=%s$ km, north $5.0\cos60°=2.50$ km. In total %s km east and 2.50 km north, so $s=\sqrt{%s^2+2.50^2}=%s$ km. %s km mixes up sin and cos (measuring 60° from east); 8.00 km adds the magnitudes; %s km wrongly treats the legs as perpendicular.' % (g(5 * math.sin(math.radians(60))), g(x12), g(x12), g(R12), g(Rw12), g(math.hypot(3, 5)))))

# MC13 逆向：已知合位移求北段
n13 = math.sqrt(10.6 ** 2 - 5.6 ** 2)
Q.append(MC(2, r'一名定向越野參加者由起點向東走 5.6 km，然後轉向正北走一段距離。此時他與起點的直線距離是 10.6 km。他向北走了多遠？',
            r'An orienteer walks 5.6 km due east from the start and then turns due north and walks some distance. He is then 10.6 km from the start in a straight line. How far did he walk north?',
            '%s km' % g(n13), ['5.00 km', '16.2 km', '%s km' % g(math.hypot(10.6, 5.6))],
            r'$10.6^2=5.6^2+d^2$，$d=\sqrt{10.6^2-5.6^2}=%s$ km。5.00 km 直接相減；16.2 km 直接相加；%s km 把平方相加。' % (g(n13), g(math.hypot(10.6, 5.6))),
            r'$10.6^2=5.6^2+d^2$, so $d=\sqrt{10.6^2-5.6^2}=%s$ km. 5.00 km subtracts directly; 16.2 km adds directly; %s km adds the squares.' % (g(n13), g(math.hypot(10.6, 5.6)))))

# MC14 正方形跑道半圈
r14 = 100 * math.sqrt(2)
Q.append(MC(1, r'一條跑道是邊長 100 m 的正方形。一名跑手由其中一角出發，沿跑道跑到對角的一角。跑手的位移的大小是多少？',
            r"A track is a square of side 100 m. A runner starts at one corner and runs along the track to the opposite corner. What is the magnitude of the runner's displacement?",
            '%s m' % g(r14), ['200 m', '100 m', '0 m'],
            r'對角線長 $\sqrt{100^2+100^2}=%s$ m。200 m 是走過的距離；100 m 只是一條邊；0 m 是跑完一整圈的情況。' % g(r14),
            r'The diagonal is $\sqrt{100^2+100^2}=%s$ m. 200 m is the distance run; 100 m is one side; 0 m is for a complete lap.' % g(r14)))

# MC15 判斷：的士在街道方格
Q.append(MCF(2, r'圖中每一小格代表 80 m 長的街段。一部的士由 P 沿街道經 X 和 Y 駛到 Q。以下哪些陳述是正確的？\par (1) 的士走過的距離是 %s m。\par (2) 的士的位移的大小是 %s m。\par (3) 若的士改為沿另一條街道路線由 P 駛到 Q，其位移的大小會改變。' % ('720', g(math.hypot(6, 3) * 80)),
             r'In the figure, each small square represents a street block of length 80 m. A taxi drives along the streets from P via X and Y to Q. Which of the following statements is/are correct?\par (1) The distance travelled by the taxi is %s m.\par (2) The magnitude of the displacement of the taxi is %s m.\par (3) If the taxi took another street route from P to Q, the magnitude of its displacement would change.' % ('720', g(math.hypot(6, 3) * 80)),
             o3('1', '12', '23', '123')[0], o3('1', '12', '23', '123')[1], 'B',
             r'路線：P→X 向東 4 格、X→Y 向北 3 格、Y→Q 向東 2 格，共 9 格 $=720$ m，(1) 正確。P 至 Q 向東 6 格、向北 3 格，$\sqrt{6^2+3^2}\times80=%s$ m，(2) 正確。位移只由起點和終點決定，與路線無關，(3) 錯誤。' % g(math.hypot(6, 3) * 80),
             r'Route: P→X 4 squares east, X→Y 3 squares north, Y→Q 2 squares east, 9 squares in total $=720$ m, so (1) is correct. From P to Q: 6 squares east and 3 squares north, $\sqrt{6^2+3^2}\times80=%s$ m, so (2) is correct. Displacement depends only on the initial and final positions, not the route, so (3) is incorrect.' % g(math.hypot(6, 3) * 80),
             fig=gridfig(7, 4, 0.55, {'P': (0, 0, 'below left'), 'X': (4, 0, 'below right'), 'Y': (4, 3, 'above left'), 'Q': (6, 3, 'above right')}, ['P', 'X', 'Y', 'Q'], extra='')))

# MC16 圓形跑道 3/4 圈
r16 = 40 * math.sqrt(2); v16 = r16 / 50; s16 = 1.5 * math.pi * 40 / 50
Q.append(MC(2, r'一條圓形跑道的半徑是 40 m。一名跑手用 50 s 沿跑道跑了四分三圈。他的平均速度的量值是多少？',
            r'A circular track has a radius of 40 m. A runner runs three-quarters of a lap along the track in 50 s. What is the magnitude of his average velocity?',
            '%s m s$^{-1}$' % g(v16), ['%s m s$^{-1}$' % g(s16), '%s m s$^{-1}$' % g(40 / 50), '%s m s$^{-1}$' % g(80 / 50)],
            r'跑了四分三圈，起點和終點與圓心成 90°，位移 $=\sqrt{40^2+40^2}=%s$ m，平均速度 $=\dfrac{%s}{50}=%s$ m s$^{-1}$。%s m s$^{-1}$ 是平均速率（弧長 $\dfrac{3}{4}\times2\pi\times40$ m）；%s m s$^{-1}$ 用了半徑；%s m s$^{-1}$ 用了直徑。' % (g(r16), g(r16), g(v16), g(s16), g(40 / 50), g(80 / 50)),
            r'After three-quarters of a lap, the start and end points make 90° at the centre, so the displacement $=\sqrt{40^2+40^2}=%s$ m and the average velocity $=\dfrac{%s}{50}=%s$ m s$^{-1}$. %s m s$^{-1}$ is the average speed (arc $\dfrac{3}{4}\times2\pi\times40$ m); %s m s$^{-1}$ uses the radius; %s m s$^{-1}$ uses the diameter.' % (g(r16), g(r16), g(v16), g(s16), g(40 / 50), g(80 / 50))))

# MC17 兩人相對位置
R17, b17 = polar(-270, -360)
a17 = math.degrees(math.atan(270 / 360))
Q.append(MC(3, r'甲、乙兩名學生由同一地點出發。甲向北走 360 m，乙向西走 270 m。乙相對甲的位移（即由甲的位置到乙的位置的位移）是',
            r'Students X and Y start from the same point. X walks 360 m due north and Y walks 270 m due west. The displacement of Y relative to X (i.e. from the position of X to the position of Y) is',
            ('%s m，%s' % (g(R17), bear(b17)[0]), '%s m, %s' % (g(R17), bear(b17)[1])),
            [('%s m，N%s°E' % (g(R17), ang(a17)), '%s m, N%s°E' % (g(R17), ang(a17))),
             ('%s m，S%s°W' % (g(R17), ang(90 - a17)), '%s m, S%s°W' % (g(R17), ang(90 - a17))),
             ('630 m，%s' % bear(b17)[0], '630 m, %s' % bear(b17)[1])],
            r'取甲為參考點：乙在甲以南 360 m、以西 270 m。大小 $=\sqrt{360^2+270^2}=%s$ m；由南方量起 $\tan\theta=\dfrac{270}{360}$，$\theta=%s°$，即 %s。N%s°E 是甲相對乙的位移（方向相反）；S%s°W 把 tan 的比倒轉；630 m 把距離直接相加。' % (g(R17), ang(a17), bear(b17)[0], ang(a17), ang(90 - a17)),
            r'Taking X as reference: Y is 360 m south and 270 m west of X. Magnitude $=\sqrt{360^2+270^2}=%s$ m; from south $\tan\theta=\dfrac{270}{360}$, $\theta=%s°$, i.e. %s. N%s°E is the displacement of X relative to Y (opposite direction); S%s°W inverts the ratio; 630 m adds the distances.' % (g(R17), ang(a17), bear(b17)[0], ang(a17), ang(90 - a17))))
CHK.append((b17, 180 + a17))

# MC18 比例圖換算
Q.append(MC(1, r'一名學生用比例 1 cm : 20 m 作圖求合位移。他在圖上量得合位移的長度是 6.4 cm。實際的合位移的大小是多少？',
            r'A student finds a resultant displacement by scale drawing with a scale of 1 cm : 20 m. The resultant measures 6.4 cm on his drawing. What is the actual magnitude of the resultant displacement?',
            '128 m', ['12.8 m', '3.20 m', '26.4 m'],
            r'$6.4\times20=128$ m。12.8 m 錯了 10 倍；3.20 m 把 6.4 除以 2（誤以為 1 cm 代表 0.5 m）；26.4 m 把兩數相加。',
            r'$6.4\times20=128$ m. 12.8 m is out by a factor of 10; 3.20 m divides 6.4 by 2; 26.4 m adds the two numbers.'))

# MC19 判斷：比例圖步驟
Q.append(MCF(2, r'一名學生用比例圖求兩段位移的合位移。以下哪些做法是正確的？\par (1) 把兩個位移向量「首尾相接」地畫出。\par (2) 合位移由第一個向量的尾畫到第二個向量的首。\par (3) 先畫哪一個向量會令合位移的大小不同。',
             r'A student uses a scale drawing to find the resultant of two displacements. Which of the following is/are correct?\par (1) The two displacement vectors are drawn "tip to tail".\par (2) The resultant is drawn from the tail of the first vector to the tip of the second vector.\par (3) The magnitude of the resultant depends on which vector is drawn first.',
             O3Z, O3E, 'A',
             r'向量相加時把向量首尾相接，(1) 正確；合位移由第一個向量的尾指向最後一個向量的首，(2) 正確。向量相加的次序不影響結果，(3) 錯誤。',
             r'Vectors are added tip to tail, so (1) is correct; the resultant goes from the tail of the first to the tip of the last, so (2) is correct. The order of addition does not affect the result, so (3) is incorrect.'))

# MC20 航拍機 三維
r20 = math.sqrt(45 ** 2 + 60 ** 2 + 25 ** 2)
Q.append(MC(3, r'一部航拍機由地面上的 O 點豎直上升 45 m，然後水平向東飛行 60 m，再水平向北飛行 25 m 到達 P 點。航拍機由 O 至 P 的位移的大小是多少？',
            r'A drone rises vertically 45 m from point O on the ground, then flies horizontally 60 m due east and then horizontally 25 m due north to reach point P. What is the magnitude of the displacement of the drone from O to P?',
            '%s m' % g(r20), ['130 m', '65.0 m', '75.0 m'],
            r'水平位移 $=\sqrt{60^2+25^2}=65.0$ m，再與豎直的 45 m 互相垂直：$s=\sqrt{65.0^2+45^2}=%s$ m。130 m 是走過的距離；65.0 m 漏了上升的 45 m；75.0 m 漏了向北的 25 m。' % g(r20),
            r'Horizontal displacement $=\sqrt{60^2+25^2}=65.0$ m, which is perpendicular to the vertical 45 m: $s=\sqrt{65.0^2+45^2}=%s$ m. 130 m is the distance travelled; 65.0 m ignores the 45 m rise; 75.0 m ignores the 25 m north.' % g(r20)))

# MC21 蝸牛在牆上
Q.append(MC(1, r'一隻蝸牛在一幅豎直的牆上先向上爬 15 cm，再水平向右爬 8.0 cm。蝸牛的位移的大小是多少？',
            r"A snail on a vertical wall crawls 15 cm upwards and then 8.0 cm horizontally to the right. What is the magnitude of the snail's displacement?",
            '17.0 cm', ['23.0 cm', '7.00 cm', '%s cm' % g(math.sqrt(15 ** 2 - 64))],
            r'$s=\sqrt{15^2+8.0^2}=17.0$ cm。23.0 cm 是走過的距離；7.00 cm 直接相減；%s cm 把平方相減。' % g(math.sqrt(15 ** 2 - 64)),
            r'$s=\sqrt{15^2+8.0^2}=17.0$ cm. 23.0 cm is the distance crawled; 7.00 cm subtracts directly; %s cm subtracts the squares.' % g(math.sqrt(15 ** 2 - 64))))

# MC22 方向表示法
Q.append(MC(1, r'以下哪一個方向與 N30°E 相同？',
            r'Which of the following directions is the same as N30°E?',
            ('東偏北 60°（由正東向北量 60°）', '60° north of east'),
            [('東偏北 30°（由正東向北量 30°）', '30° north of east'), ('N60°E', 'N60°E'), ('南偏東 30°（由正南向東量 30°）', '30° east of south')],
            r'N30°E 是由正北向東量 30°，即與正東相差 $90°-30°=60°$，偏向北方，所以是東偏北 60°。東偏北 30° 等於 N60°E；南偏東 30° 是 S30°E。',
            r'N30°E is 30° from north towards east, i.e. $90°-30°=60°$ from east towards north, which is 60° north of east. 30° north of east is the same as N60°E; 30° east of south is S30°E.'))

# MC23 座標
x23, y23 = 350 - (-450), -400 - 200
R23, b23 = polar(x23, y23)
a23 = math.degrees(math.atan(800 / 600))
Q.append(MC(2, r'在一幅地圖上，以學校為原點，向東為 $+x$、向北為 $+y$。圖書館的位置是 $(-450\text{ m}, 200\text{ m})$，公園的位置是 $(350\text{ m}, -400\text{ m})$。由圖書館到公園的位移是',
            r'On a map, the school is taken as the origin, with east as $+x$ and north as $+y$. The library is at $(-450\text{ m}, 200\text{ m})$ and the park is at $(350\text{ m}, -400\text{ m})$. The displacement from the library to the park is',
            ('%s m，%s' % (g(R23), bear(b23)[0]), '%s m, %s' % (g(R23), bear(b23)[1])),
            [('%s m，N%s°W' % (g(R23), ang(a23)), '%s m, N%s°W' % (g(R23), ang(a23))),
             ('%s m，S%s°E' % (g(R23), ang(90 - a23)), '%s m, S%s°E' % (g(R23), ang(90 - a23))),
             ('%s m，%s' % (g(math.hypot(100, 600)), bxy(-100, -600)[0]), '%s m, %s' % (g(math.hypot(100, 600)), bxy(-100, -600)[1]))],
            r'$\Delta x=350-(-450)=800$ m（向東），$\Delta y=-400-200=-600$ m（向南）。大小 $=\sqrt{800^2+600^2}=%s$ m；由南方量起 $\tan\theta=\dfrac{800}{600}$，$\theta=%s°$，即 %s。N…W 是由公園到圖書館；S%s°E 把比倒轉；%s m 那項計 $\Delta x$ 時誤寫成 $350-450=-100$ m（漏了負號）。' % (g(R23), ang(a23), bear(b23)[0], ang(90 - a23), g(math.hypot(100, 600))),
            r'$\Delta x=350-(-450)=800$ m (east), $\Delta y=-400-200=-600$ m (south). Magnitude $=\sqrt{800^2+600^2}=%s$ m; from south $\tan\theta=\dfrac{800}{600}$, $\theta=%s°$, i.e. %s. N…W is from the park to the library; S%s°E inverts the ratio; the %s m option wrongly takes $\Delta x=350-450=-100$ m (sign of $-450$ ignored).' % (g(R23), ang(a23), bear(b23)[0], ang(90 - a23), g(math.hypot(100, 600)))))
CHK.append((b23, 180 - a23))

# MC24 圓形賽道 1/6 圈
arc24 = 2 * math.pi * 150 / 6
Q.append(MC(2, r'一部賽車在半徑 150 m 的圓形賽道上行駛了六分之一圈。賽車的位移的大小是多少？',
            r"A racing car travels one-sixth of a lap on a circular track of radius 150 m. What is the magnitude of the car's displacement?",
            '150 m', ['%s m' % g(arc24), '300 m', '75.0 m'],
            r'六分之一圈對應圓心角 60°，兩個位置與圓心組成等邊三角形，位移 = 半徑 = 150 m。%s m 是弧長（走過的距離）；300 m 是直徑（半圈）；75.0 m 誤取半徑的一半。' % g(arc24),
            r'One-sixth of a lap subtends 60° at the centre, so the two positions and the centre form an equilateral triangle: displacement = radius = 150 m. %s m is the arc length (distance); 300 m is the diameter (half a lap); 75.0 m wrongly halves the radius.' % g(arc24)))

# MC25 不可能的合位移
Q.append(MC(2, r'一名學生先後有兩段位移，大小分別是 6 m 和 8 m，方向不知道。他的合位移的大小不可能是',
            r'A student has two successive displacements of magnitudes 6 m and 8 m in unknown directions. The magnitude of his resultant displacement CANNOT be',
            '15 m', ['2 m', '10 m', '14 m'],
            r'合位移介乎 $8-6=2$ m 和 $8+6=14$ m 之間（包括兩端）。2 m（方向相反）、14 m（方向相同）、10 m（互相垂直）都可能；15 m 超過 14 m，不可能。',
            r'The resultant lies between $8-6=2$ m and $8+6=14$ m inclusive. 2 m (opposite), 14 m (same direction) and 10 m (perpendicular) are all possible; 15 m exceeds 14 m and is impossible.'))

# MC26 距離等於位移大小的條件
Q.append(MC(1, r'在以下哪一種情況下，物體走過的距離必定等於其位移的大小？',
            r'In which of the following situations must the distance travelled by an object be equal to the magnitude of its displacement?',
            ('物體沿直線運動，而且沒有改變運動方向。', 'The object moves along a straight line without changing its direction of motion.'),
            [('物體以恆定速率沿圓周運動。', 'The object moves in a circle at constant speed.'),
             ('物體以恆定速率運動。', 'The object moves at constant speed.'),
             ('物體最後回到出發點。', 'The object finally returns to its starting point.')],
            r'只有沿直線向同一方向運動時，路徑長度才等於起點至終點的直線距離。沿圓周或改變方向時，距離大於位移的大小；回到出發點時位移為零，但距離不為零。恆定速率與方向是否改變無關。',
            r'Only when moving along a straight line in one direction is the path length equal to the straight-line distance from start to end. Moving in a circle or changing direction makes the distance larger than the magnitude of the displacement; returning to the start gives zero displacement but non-zero distance. Constant speed says nothing about direction.'))

# MC27 方格：哪一點離 O 50 m
d27 = {k: math.hypot(*v) * 10 for k, v in {'A': (4, 2), 'B': (-3, 4), 'C': (5, -2), 'D': (1, -5)}.items()}
CHK.append((d27['B'], 50))
Q.append(MCF(2, r'圖中每一小格代表 10 m。A、B、C、D 是公園內的四個地點。由 O 點出發，到達哪一個地點的位移的大小剛好是 50 m？',
             r'In the figure, each small square represents 10 m. A, B, C and D are four places in a park. Starting from O, the displacement to which place has a magnitude of exactly 50 m?',
             ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], 'B',
             r'OA $=\sqrt{4^2+2^2}\times10=%s$ m；OB $=\sqrt{3^2+4^2}\times10=50$ m；OC $=\sqrt{5^2+2^2}\times10=%s$ m；OD $=\sqrt{1^2+5^2}\times10=%s$ m。只有 B 剛好 50 m。數格時若把橫、直的格數相加（例如 A 是 6 格、C 是 7 格），便會選錯。' % (g(d27['A']), g(d27['C']), g(d27['D'])),
             r'OA $=\sqrt{4^2+2^2}\times10=%s$ m; OB $=\sqrt{3^2+4^2}\times10=50$ m; OC $=\sqrt{5^2+2^2}\times10=%s$ m; OD $=\sqrt{1^2+5^2}\times10=%s$ m. Only B is exactly 50 m. Adding the horizontal and vertical squares (e.g. 6 squares for A, 7 for C) leads to wrong choices.' % (g(d27['A']), g(d27['C']), g(d27['D'])),
             fig=gridfig(6, 5, 0.36, {'O': (0, 0, 'below left'), 'A': (4, 2, 'above right'), 'B': (-3, 4, 'above left'), 'C': (5, -2, 'right'), 'D': (1, -5, 'right')}, nx0=-6, ny0=-6,
                         Npos=(6 * 0.36 + 0.55, 5 * 0.36 - 0.9))))

# MC28 渡輪 平均速度及方向
R28, b28 = polar(-900, 1600)
v28 = R28 / 720
a28 = math.degrees(math.atan(900 / 1600))
Q.append(MC(2, r'一艘渡輪由碼頭出發，先向北航行 1.6 km，再向西航行 0.90 km，共需 12 分鐘。渡輪在這段時間內的平均速度是',
            r'A ferry leaves a pier and sails 1.6 km due north and then 0.90 km due west, taking 12 minutes in total. The average velocity of the ferry during this time is',
            ('%s m s$^{-1}$，%s' % (g(v28), bear(b28)[0]), '%s m s$^{-1}$, %s' % (g(v28), bear(b28)[1])),
            [('%s m s$^{-1}$，N%s°W' % (g(v28), ang(90 - a28)), '%s m s$^{-1}$, N%s°W' % (g(v28), ang(90 - a28))),
             ('%s m s$^{-1}$，%s' % (g(2500 / 720), bear(b28)[0]), '%s m s$^{-1}$, %s' % (g(2500 / 720), bear(b28)[1])),
             ('%s m s$^{-1}$，S%s°E' % (g(v28), ang(a28)), '%s m s$^{-1}$, S%s°E' % (g(v28), ang(a28)))],
            r'位移 $=\sqrt{1600^2+900^2}=%s$ m，時間 $=720$ s，平均速度 $=%s$ m s$^{-1}$。由北方量起 $\tan\theta=\dfrac{900}{1600}$，$\theta=%s°$，方向 %s。N%s°W 把比倒轉；%s m s$^{-1}$ 用了總距離 2500 m（平均速率）；S…E 是反方向。' % (g(R28, 4), g(v28), ang(a28), bear(b28)[0], ang(90 - a28), g(2500 / 720)),
            r'Displacement $=\sqrt{1600^2+900^2}=%s$ m, time $=720$ s, average velocity $=%s$ m s$^{-1}$. From north, $\tan\theta=\dfrac{900}{1600}$, $\theta=%s°$, direction %s. N%s°W inverts the ratio; %s m s$^{-1}$ uses the total distance 2500 m (average speed); S…E is the opposite direction.' % (g(R28, 4), g(v28), ang(a28), bear(b28)[0], ang(90 - a28), g(2500 / 720))))
CHK.append((b28, 360 - a28))

# MC29 逆向：已知合位移 10 km N30°E，第一段 4.0 km 正東
xf, yf = vec([(10, 30)])
R29, b29 = polar(xf - 4.0, yf)
Q.append(MC(3, r'一艘遊艇先向正東航行 4.0 km，然後轉向再直線航行一段路程。最後遊艇相對出發點的位移是 10 km N30°E。第二段航程的位移是',
            r'A yacht sails 4.0 km due east, then changes course and sails in a straight line again. Its final displacement from the starting point is 10 km N30°E. The displacement of the second part of the trip is',
            ('%s km，%s' % (g(R29), bear(b29)[0]), '%s km, %s' % (g(R29), bear(b29)[1])),
            [('6.00 km，N30°E', '6.00 km, N30°E'),
             ('%s km，N%s°E' % (g(R29), ang(90 - b29)), '%s km, N%s°E' % (g(R29), ang(90 - b29))),
             ('14.0 km，N30°E', '14.0 km, N30°E')],
            r'終點：向東 $10\sin30°=5.0$ km、向北 $10\cos30°=%s$ km。第二段 = 終點 − 第一段：向東 $5.0-4.0=1.0$ km、向北 %s km，大小 $=\sqrt{1.0^2+%s^2}=%s$ km，$\tan\theta=\dfrac{1.0}{%s}$，$\theta=%s°$，即 %s。6.00 km 和 14.0 km 把大小直接相減／相加；N%s°E 把比倒轉。' % (g(yf), g(yf), g(yf), g(R29), g(yf), ang(b29), bear(b29)[0], ang(90 - b29)),
            r'Final position: east $10\sin30°=5.0$ km, north $10\cos30°=%s$ km. Second leg = final − first: east $5.0-4.0=1.0$ km, north %s km, magnitude $=\sqrt{1.0^2+%s^2}=%s$ km, $\tan\theta=\dfrac{1.0}{%s}$, $\theta=%s°$, i.e. %s. 6.00 km and 14.0 km simply subtract/add magnitudes; N%s°E inverts the ratio.' % (g(yf), g(yf), g(yf), g(R29), g(yf), ang(b29), bear(b29)[0], ang(90 - b29))))


# MC30 圖：哪一箭咀是 S20°W
def compass_arrows(bs, L=1.7):
    b = r'\draw[gray,dashed] (-2.1,0) -- (2.1,0) (0,-2.1) -- (0,2.1);'
    b += r'\node[above] at (0,2.1) {N}; \node[below] at (0,-2.1) {S}; \node[right] at (2.1,0) {E}; \node[left] at (-2.1,0) {W};'
    for k, bb in bs:
        x, y = L * math.sin(math.radians(bb)), L * math.cos(math.radians(bb))
        b += arrow(0, 0, x, y)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x * 1.16, y * 1.16, k)
    return T(b + r'\fill (0,0) circle (1.5pt);')


Q.append(MCF(1, r'圖中四個箭咀 A、B、C、D 代表四個不同方向。哪一個箭咀的方向是 S20°W？',
             r'The four arrows A, B, C and D in the figure represent four different directions. Which arrow points in the direction S20°W?',
             ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], 'B',
             r'S20°W 是由正南向西偏 20°，箭咀 B 接近正南、略偏西。A 是 S20°E（偏東）；C 是 S70°W（較接近正西）；D 是 N20°W。',
             r'S20°W is 20° from due south towards west, so arrow B (close to south, slightly west) is correct. A is S20°E (towards east); C is S70°W (closer to west); D is N20°W.',
             fig=compass_arrows([('A', 160), ('B', 200), ('C', 250), ('D', 340)])))

# MC31 判斷：兩條路線
Q.append(MCF(2, r'小明每天由家到學校，可選路線一（沿兩條互相垂直的街道步行）或路線二（沿一條筆直的斜路步行）。以下哪些陳述是正確的？\par (1) 兩條路線的位移相同。\par (2) 兩條路線走過的距離相同。\par (3) 若兩條路線所需的時間相同，兩者的平均速度相同。',
             r'A student walks from home to school either by Route 1 (along two perpendicular streets) or Route 2 (along one straight slanting road). Which of the following statements is/are correct?\par (1) The displacements for the two routes are the same.\par (2) The distances travelled for the two routes are the same.\par (3) If the two routes take the same time, their average velocities are the same.',
             O3Z, O3E, 'B',
             r'起點和終點相同，所以位移相同，(1) 正確。路線一是直角三角形的兩條直角邊，比斜邊（路線二）長，(2) 錯誤。平均速度 = 位移 ÷ 時間，位移和時間都相同，(3) 正確。',
             r'Same start and end points, so same displacement: (1) is correct. Route 1 is the two shorter sides of a right-angled triangle, longer than the hypotenuse (Route 2): (2) is incorrect. Average velocity = displacement ÷ time, and both are the same: (3) is correct.'))

# MC32 機械人三段，含休息
v32 = 10 / 40; s32 = 58 / 40
Q.append(MC(3, r'一部送貨機械人在倉庫內先用 10 s 向東移動 24 m，停下 5 s，然後用 15 s 向北移動 10 m，最後用 10 s 向西移動 24 m。整段 40 s 內，機械人的平均速度的量值是多少？',
            r"A delivery robot in a warehouse moves 24 m due east in 10 s, stops for 5 s, then moves 10 m due north in 15 s and finally 24 m due west in 10 s. What is the magnitude of the robot's average velocity over the whole 40 s?",
            '%s m s$^{-1}$' % g(v32), ['%s m s$^{-1}$' % g(s32), '%s m s$^{-1}$' % g(10 / 35), '%s m s$^{-1}$' % g(26 / 40)],
            r'向東 24 m 與向西 24 m 抵消，總位移是向北 10 m。平均速度 $=\dfrac{10}{40}=%s$ m s$^{-1}$（停下的 5 s 也要計入）。%s m s$^{-1}$ 是平均速率（58 m ÷ 40 s）；%s m s$^{-1}$ 漏了停下的時間；%s m s$^{-1}$ 只計前兩段的位移 $\sqrt{24^2+10^2}=26$ m。' % (g(v32), g(s32), g(10 / 35), g(26 / 40)),
            r'The 24 m east and 24 m west cancel, leaving a displacement of 10 m north. Average velocity $=\dfrac{10}{40}=%s$ m s$^{-1}$ (the 5 s stop counts). %s m s$^{-1}$ is the average speed (58 m ÷ 40 s); %s m s$^{-1}$ leaves out the stop; %s m s$^{-1}$ uses only the first two legs $\sqrt{24^2+10^2}=26$ m.' % (g(v32), g(s32), g(10 / 35), g(26 / 40))))

# MC33 方格箭咀方向
b33 = polar(5, 3)[1]
Q.append(MC(2, r'圖中每一小格代表 1 km。箭咀表示一架滑翔傘由 S 飛到 F 的位移。這位移的方向是',
            r'In the figure, each small square represents 1 km. The arrow shows the displacement of a paraglider flying from S to F. The direction of this displacement is',
            bear(b33), [('N%s°E' % ang(90 - b33),) * 2, ('S%s°E' % ang(b33),) * 2, ('N%s°W' % ang(b33),) * 2],
            r'由 S 至 F 向東 5 格、向北 3 格。由北方量起 $\tan\theta=\dfrac{5}{3}$，$\theta=%s°$，即 %s。N%s°E 是由正東量起的角度，卻寫成由北量起；S…E、N…W 看錯南北或東西。' % (ang(b33), bear(b33)[0], ang(90 - b33)),
            r'From S to F: 5 squares east and 3 squares north. From north $\tan\theta=\dfrac{5}{3}$, $\theta=%s°$, i.e. %s. N%s°E is the angle from east but written as if measured from north; S…E and N…W misread the directions.' % (ang(b33), bear(b33)[0], ang(90 - b33)),
            fig=gridfig(7, 5, 0.5, {'S': (1, 1, 'below left'), 'F': (6, 4, 'above right')}, ['S', 'F'], vec_mode=True)))

# MC34 吊機
Q.append(MC(1, r'一部吊機把一件貨物豎直吊高 8.0 m，然後水平移動 6.0 m。貨物的位移的大小是多少？',
            r'A crane lifts a load 8.0 m vertically and then moves it 6.0 m horizontally. What is the magnitude of the displacement of the load?',
            '10.0 m', ['14.0 m', '2.00 m', '%s m' % g(math.sqrt(28))],
            r'$s=\sqrt{8.0^2+6.0^2}=10.0$ m。14.0 m 是走過的距離；2.00 m 直接相減；%s m 把平方相減。' % g(math.sqrt(28)),
            r'$s=\sqrt{8.0^2+6.0^2}=10.0$ m. 14.0 m is the distance moved; 2.00 m subtracts; %s m subtracts the squares.' % g(math.sqrt(28))))

# MC35 250 m N 然後 250 m W
R35 = 250 * math.sqrt(2)
Q.append(MC(2, r'一部汽車在路口前向北行駛 250 m，轉彎後再向西行駛 250 m。汽車的位移是',
            r'A car travels 250 m due north to a junction, turns and travels 250 m due west. The displacement of the car is',
            ('%s m，N45°W' % g(R35), '%s m, N45°W' % g(R35)),
            [('500 m，N45°W', '500 m, N45°W'), ('%s m，S45°E' % g(R35), '%s m, S45°E' % g(R35)), ('%s m，N45°E' % g(R35), '%s m, N45°E' % g(R35))],
            r'$s=\sqrt{250^2+250^2}=%s$ m；向北和向西的位移相等，所以方向是 N45°W。500 m 是距離；S45°E 方向相反；N45°E 弄錯東西。' % g(R35),
            r'$s=\sqrt{250^2+250^2}=%s$ m; the north and west parts are equal, so the direction is N45°W. 500 m is the distance; S45°E is the opposite direction; N45°E confuses east and west.' % g(R35)))


# MC36 正六邊形三邊
def hexfig(names, path, side=1.3, extra=''):
    pts = [(side * math.cos(math.radians(180 - 60 * i)), side * math.sin(math.radians(180 - 60 * i))) for i in range(6)]
    b = r'\draw[gray] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ' -- cycle;'
    for i, j in zip(path, path[1:]):
        b += ray(*pts[i], *pts[j])
    for i, n in enumerate(names):
        x, y = pts[i]
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node at (%.3f,%.3f) {%s};' % (x, y, x * 1.2, y * 1.2, n)
    return T(b + extra)


Q.append(MC(2, r'一個正六邊形花槽 ABCDEF 的每邊長 10 cm。一隻甲蟲由 A 沿花槽的邊爬行，經 B、C 到達 D，如圖所示。甲蟲的位移的大小是多少？',
            r"A flower bed is a regular hexagon ABCDEF of side 10 cm. A beetle crawls along the edges from A via B and C to D, as shown. What is the magnitude of the beetle's displacement?",
            '20.0 cm', ['30.0 cm', '10.0 cm', '%s cm' % g(10 * math.sqrt(3))],
            r'A 和 D 是正六邊形相對的頂點，AD 是對角線，長度是邊長的 2 倍 = 20.0 cm。30.0 cm 是走過的距離；10.0 cm 是一條邊；%s cm 是 AC（相隔一個頂點）的長度。' % g(10 * math.sqrt(3)),
            r'A and D are opposite vertices of the regular hexagon, so AD is a long diagonal equal to twice the side = 20.0 cm. 30.0 cm is the distance crawled; 10.0 cm is one side; %s cm is the length of AC (skipping one vertex).' % g(10 * math.sqrt(3)),
            fig=hexfig('ABCDEF', [0, 1, 2, 3])))


# MC37 長方形球場 A → B → M
def rectfig():
    W, H = 4.0, 2.4
    b = r'\draw[gray] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    b += ray(0, 0, W, 0) + ray(W, 0, W, H / 2)
    b += pt(0, 0, 'A', 'below left') + pt(W, 0, 'B', 'below right') + pt(W, H, 'C', 'above right') + pt(0, H, 'D', 'above left') + pt(W, H / 2, 'M', 'right')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,-0.55) -- (%.2f,-0.55) node[midway,below] {100 m};' % W
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-0.55,0) -- (-0.55,%.2f) node[midway,left] {60 m};' % H
    return T(b)


r37 = math.hypot(100, 30)
Q.append(MC(2, r'圖中長方形 ABCD 是一個足球場，AB = 100 m、BC = 60 m，M 是 BC 的中點。一名球員由 A 沿邊線跑到 B，再沿底線跑到 M。球員的位移的大小是多少？',
            r"Rectangle ABCD in the figure is a football pitch with AB = 100 m and BC = 60 m. M is the midpoint of BC. A player runs from A along the touchline to B and then along the goal line to M. What is the magnitude of the player's displacement?",
            '%s m' % g(r37), ['130 m', '%s m' % g(math.hypot(100, 60)), '%s m' % g(math.sqrt(100 ** 2 - 30 ** 2))],
            r'BM $=30$ m，與 AB 垂直。$AM=\sqrt{100^2+30^2}=%s$ m。130 m 是走過的距離；%s m 是對角線 AC（跑到 C 的情況）；%s m 把平方相減。' % (g(r37), g(math.hypot(100, 60)), g(math.sqrt(100 ** 2 - 30 ** 2))),
            r'BM $=30$ m, perpendicular to AB. $AM=\sqrt{100^2+30^2}=%s$ m. 130 m is the distance run; %s m is the diagonal AC (running to C); %s m subtracts the squares.' % (g(r37), g(math.hypot(100, 60)), g(math.sqrt(100 ** 2 - 30 ** 2))),
            fig=rectfig()))

# MC38 反方向的方位
Q.append(MC(2, r'村莊 P 位於村莊 Q 的 5.0 km N40°E 處。村莊 Q 相對 P 的位移是',
            r'Village P is 5.0 km N40°E of village Q. The displacement of village Q relative to P is',
            ('5.0 km，S40°W', '5.0 km, S40°W'),
            [('5.0 km，N40°E', '5.0 km, N40°E'), ('5.0 km，S50°W', '5.0 km, S50°W'), ('5.0 km，S40°E', '5.0 km, S40°E')],
            r'由 P 指向 Q 的位移與由 Q 指向 P 的位移大小相同、方向相反。N40°E 的相反方向是 S40°W（北↔南、東↔西，角度不變）。S50°W 誤把角度改為餘角；S40°E 只倒轉了南北。',
            r'The displacement from P to Q has the same magnitude as, but is opposite to, that from Q to P. The opposite of N40°E is S40°W (north↔south, east↔west, same angle). S50°W wrongly uses the complementary angle; S40°E reverses only north/south.'))

# MC39 旋轉木馬 240°
r39 = 2 * 4.0 * math.sin(math.radians(120)); arc39 = 4.0 * math.radians(240)
Q.append(MC(2, r'一名小童坐在旋轉木馬上，與轉軸相距 4.0 m。旋轉木馬轉了 240°。小童的位移的大小是多少？',
            r"A child sits on a merry-go-round 4.0 m from its axis. The merry-go-round turns through 240°. What is the magnitude of the child's displacement?",
            '%s m' % g(r39), ['%s m' % g(arc39), '8.00 m', '4.00 m'],
            r'轉了 240° 後，起點和終點與轉軸之間的夾角是 $360°-240°=120°$。位移 $=2\times4.0\sin60°=%s$ m。%s m 是弧長；8.00 m 是轉半圈時的位移；4.00 m 是轉 60° 時的位移。' % (g(r39), g(arc39)),
            r'After turning 240°, the angle between the start and end positions at the axis is $360°-240°=120°$. Displacement $=2\times4.0\sin60°=%s$ m. %s m is the arc length; 8.00 m is for half a turn; 4.00 m is for a 60° turn.' % (g(r39), g(arc39))))

# MC40 方格：距離與位移
Q.append(MC(1, r'圖中每一小格代表 0.5 m。一部玩具車沿 O $\to$ P $\to$ Q $\to$ R 行駛。玩具車走過的距離和它的位移的大小分別是',
            r'In the figure, each small square represents 0.5 m. A toy car travels along O $\to$ P $\to$ Q $\to$ R. The distance travelled by the car and the magnitude of its displacement are respectively',
            ('距離 10 m，位移 4.0 m', 'distance 10 m, displacement 4.0 m'),
            [('距離 4.0 m，位移 10 m', 'distance 4.0 m, displacement 10 m'), ('距離 10 m，位移 0', 'distance 10 m, displacement 0'), ('距離 20 m，位移 8.0 m', 'distance 20 m, displacement 8.0 m')],
            r'距離 $=6+8+6=20$ 格 $=10$ m；位移由 O 至 R，向右 8 格 $=4.0$ m。第二項把兩者倒轉；第三項以為回到起點；第四項漏乘每格 0.5 m。',
            r'Distance $=6+8+6=20$ squares $=10$ m; displacement from O to R is 8 squares to the right $=4.0$ m. The second option swaps them; the third assumes it returns to the start; the fourth forgets each square is 0.5 m.',
            fig=gridfig(9, 7, 0.4, {'O': (0, 0, 'below left'), 'P': (0, 6, 'above left'), 'Q': (8, 6, 'above right'), 'R': (8, 0, 'below right')}, ['O', 'P', 'Q', 'R'])))

# MC41 航拍機方格 平均速度
R41 = math.hypot(9, 4) * 20; v41 = R41 / 50; s41 = 380 / 50
Q.append(MC(3, r'圖中每一小格代表 20 m。一部航拍機在同一高度沿 O $\to$ A $\to$ B $\to$ C 飛行，共需 50 s。航拍機的平均速度的量值是多少？',
            r"In the figure, each small square represents 20 m. A drone flies at a constant height along O $\to$ A $\to$ B $\to$ C, taking 50 s in total. What is the magnitude of the drone's average velocity?",
            '%s m s$^{-1}$' % g(v41), ['%s m s$^{-1}$' % g(s41), '%s m s$^{-1}$' % g(R41 / 20 / 50), '%s m s$^{-1}$' % g(100 / 50)],
            r'O 至 C：向右 9 格、向下 4 格，$OC=\sqrt{9^2+4^2}\times20=%s$ m，平均速度 $=\dfrac{%s}{50}=%s$ m s$^{-1}$。%s m s$^{-1}$ 是平均速率（OA $=5$ 格、AB $=6$ 格、BC $=8$ 格，共 380 m）；%s m s$^{-1}$ 漏乘每格 20 m；%s m s$^{-1}$ 把 $9-4=5$ 格當作位移。' % (g(R41), g(R41), g(v41), g(s41), g(R41 / 20 / 50), g(100 / 50)),
            r'O to C: 9 squares right and 4 squares down, $OC=\sqrt{9^2+4^2}\times20=%s$ m, average velocity $=\dfrac{%s}{50}=%s$ m s$^{-1}$. %s m s$^{-1}$ is the average speed (OA $=5$, AB $=6$, BC $=8$ squares, 380 m in total); %s m s$^{-1}$ forgets the 20 m per square; %s m s$^{-1}$ takes $9-4=5$ squares as the displacement.' % (g(R41), g(R41), g(v41), g(s41), g(R41 / 20 / 50), g(100 / 50)),
            fig=gridfig(10, 9, 0.36, {'O': (0, 4, 'left'), 'A': (3, 8, 'above'), 'B': (9, 8, 'above right'), 'C': (9, 0, 'below right')}, ['O', 'A', 'B', 'C'])))

# MC42 判斷：8.0 km N50°W
n42, w42 = 8 * math.cos(math.radians(50)), 8 * math.sin(math.radians(50))
Q.append(MCF(3, r'一隻信鴿的位移是 8.0 km N50°W。以下哪些陳述是正確的？\par (1) 信鴿在出發點以北 %s km。\par (2) 信鴿在出發點以西 %s km。\par (3) 這位移的方向也可以寫成「西偏北 40°」。' % (g(n42), g(w42)),
             r'The displacement of a homing pigeon is 8.0 km N50°W. Which of the following statements is/are correct?\par (1) The pigeon is %s km north of its starting point.\par (2) The pigeon is %s km west of its starting point.\par (3) The direction can also be written as "40° north of west".' % (g(n42), g(w42)),
             O3Z, O3E, 'D',
             r'由北量起 50°：向北 $8.0\cos50°=%s$ km，向西 $8.0\sin50°=%s$ km，(1)、(2) 正確。N50°W 與正西相差 $90°-50°=40°$，偏向北方，即西偏北 40°，(3) 正確。' % (g(n42), g(w42)),
             r'Measured 50° from north: north $8.0\cos50°=%s$ km, west $8.0\sin50°=%s$ km, so (1) and (2) are correct. N50°W is $90°-50°=40°$ from west towards north, i.e. 40° north of west, so (3) is correct.' % (g(n42), g(w42))))

# MC43 飛機 150 km S, 80 km W
Q.append(MC(1, r'一架小型飛機先向南飛行 150 km，再向西飛行 80 km。飛機的位移的大小是多少？',
            r"A light aircraft flies 150 km due south and then 80 km due west. What is the magnitude of the aircraft's displacement?",
            '170 km', ['230 km', '70.0 km', '%s km' % g(math.sqrt(150 ** 2 - 80 ** 2))],
            r'$s=\sqrt{150^2+80^2}=170$ km。230 km 是距離；70.0 km 直接相減；%s km 把平方相減。' % g(math.sqrt(150 ** 2 - 80 ** 2)),
            r'$s=\sqrt{150^2+80^2}=170$ km. 230 km is the distance; 70.0 km subtracts; %s km subtracts the squares.' % g(math.sqrt(150 ** 2 - 80 ** 2))))

# MC44 三段 2.5 N, 3.0 E, 4.5 S
R44, b44 = polar(3.0, -2.0)
a44 = math.degrees(math.atan(3.0 / 2.0))
Q.append(MC(2, r'一名行山人士先向北走 2.5 km，再向東走 3.0 km，然後向南走 4.5 km。他的位移是',
            r'A hiker walks 2.5 km due north, then 3.0 km due east and then 4.5 km due south. His displacement is',
            ('%s km，%s' % (g(R44), bear(b44)[0]), '%s km, %s' % (g(R44), bear(b44)[1])),
            [('10.0 km，%s' % bear(b44)[0], '10.0 km, %s' % bear(b44)[1]),
             ('%s km，S%s°E' % (g(R44), ang(90 - a44)), '%s km, S%s°E' % (g(R44), ang(90 - a44))),
             ('%s km，N%s°E' % (g(R44), ang(a44)), '%s km, N%s°E' % (g(R44), ang(a44)))],
            r'南北方向：$4.5-2.5=2.0$ km 向南；東西方向：3.0 km 向東。大小 $=\sqrt{2.0^2+3.0^2}=%s$ km；由南量起 $\tan\theta=\dfrac{3.0}{2.0}$，$\theta=%s°$，即 %s。10.0 km 是距離；S%s°E 把比倒轉；N…E 弄錯淨位移在北面還是南面。' % (g(R44), ang(a44), bear(b44)[0], ang(90 - a44)),
            r'North–south: $4.5-2.5=2.0$ km south; east–west: 3.0 km east. Magnitude $=\sqrt{2.0^2+3.0^2}=%s$ km; from south $\tan\theta=\dfrac{3.0}{2.0}$, $\theta=%s°$, i.e. %s. 10.0 km is the distance; S%s°E inverts the ratio; N…E gets the net north/south wrong.' % (g(R44), ang(a44), bear(b44)[0], ang(90 - a44))))
CHK.append((b44, 180 - a44))

# MC45 返回正東 600 m 的地點
x45, y45 = vec([(600, 30)])
R45, b45 = polar(600 - x45, -y45)
CHK.append((R45, 600)); CHK.append((b45, 150))
Q.append(MC(3, r'一名學生由營地 O 出發，走了 600 m N30°E 到達 P。營地正東 600 m 處有一個水站 W。學生要由 P 直接走到 W，他的位移應該是',
            r'A student leaves camp O and walks 600 m N30°E to P. A water station W is 600 m due east of the camp. The student now walks directly from P to W. His displacement should be',
            ('600 m，S30°E', '600 m, S30°E'),
            [('600 m，S60°E', '600 m, S60°E'), ('%s m，正南' % g(y45), '%s m, due south' % g(y45)), ('%s m，S30°E' % g(2 * y45), '%s m, S30°E' % g(2 * y45))],
            r'P：向東 $600\sin30°=300$ m、向北 $600\cos30°=%s$ m。P→W：向東 $600-300=300$ m、向南 %s m，大小 $=\sqrt{300^2+%s^2}=600$ m；由南量起 $\tan\theta=\dfrac{300}{%s}$，$\theta=30°$，即 S30°E（OPW 是等邊三角形）。S60°E 用錯了量角的基準；「正南」漏了向東的 300 m；%s m 把北向分量乘了 2。' % (g(y45), g(y45), g(y45), g(y45), g(2 * y45)),
            r'P: east $600\sin30°=300$ m, north $600\cos30°=%s$ m. P→W: east $600-300=300$ m, south %s m, magnitude $=\sqrt{300^2+%s^2}=600$ m; from south $\tan\theta=\dfrac{300}{%s}$, $\theta=30°$, i.e. S30°E (OPW is an equilateral triangle). S60°E uses the wrong reference direction; "due south" ignores the 300 m east; %s m doubles the north component.' % (g(y45), g(y45), g(y45), g(y45), g(2 * y45))))

# MC46 與路線無關的量
Q.append(MC(2, r'一名郵差由郵局到某大廈，可選三條不同的路線。以下哪一個物理量與所選的路線無關？',
            r'A postman can take three different routes from the post office to a building. Which of the following quantities does NOT depend on the route taken?',
            ('郵差的位移', 'the displacement of the postman'),
            [('郵差走過的距離', 'the distance travelled by the postman'), ('郵差的平均速率', 'the average speed of the postman'), ('郵差所需的時間', 'the time taken by the postman')],
            r'位移只由起點和終點決定，與路線無關。不同路線的長度不同，所以距離、所需時間和平均速率一般都會改變。',
            r'Displacement depends only on the initial and final positions, not on the route. Different routes have different lengths, so the distance, the time and the average speed generally change.'))

# MC47 船 km/h → m/s
R47 = math.hypot(9.0, 14); v47 = R47 / 1.5 / 3.6
Q.append(MC(2, r'一艘漁船用 1.5 小時先向北航行 9.0 km，再向東航行 14 km。漁船的平均速度的量值是多少？',
            r'A fishing boat takes 1.5 hours to sail 9.0 km due north and then 14 km due east. What is the magnitude of its average velocity?',
            '%s m s$^{-1}$' % g(v47), ['%s m s$^{-1}$' % g(23 / 1.5 / 3.6), '%s m s$^{-1}$' % g(R47 / 1.5), '%s m s$^{-1}$' % g(R47 / 1.5 * 3.6)],
            r'位移 $=\sqrt{9.0^2+14^2}=%s$ km，平均速度 $=\dfrac{%s}{1.5}=%s$ km h$^{-1}$ $=\dfrac{%s}{3.6}=%s$ m s$^{-1}$。%s m s$^{-1}$ 用了距離 23 km（平均速率）；%s 是 km h$^{-1}$ 的數值，未換算；%s 換算時誤乘 3.6。' % (g(R47, 4), g(R47, 4), g(R47 / 1.5), g(R47 / 1.5), g(v47), g(23 / 1.5 / 3.6), g(R47 / 1.5), g(R47 / 1.5 * 3.6)),
            r'Displacement $=\sqrt{9.0^2+14^2}=%s$ km, average velocity $=\dfrac{%s}{1.5}=%s$ km h$^{-1}$ $=\dfrac{%s}{3.6}=%s$ m s$^{-1}$. %s m s$^{-1}$ uses the distance 23 km (average speed); %s is the value in km h$^{-1}$, not converted; %s multiplies by 3.6 instead of dividing.' % (g(R47, 4), g(R47, 4), g(R47 / 1.5), g(R47 / 1.5), g(v47), g(23 / 1.5 / 3.6), g(R47 / 1.5), g(R47 / 1.5 * 3.6))))

# MC48 方格 6 右 8 上，每格 2 m
Q.append(MC(1, r'圖中每一小格代表 2 m。一名小童在操場上由 O 走到 P，再走到 Q。小童由 O 至 Q 的位移的大小是多少？',
            r"In the figure, each small square represents 2 m. A child in a playground walks from O to P and then to Q. What is the magnitude of the child's displacement from O to Q?",
            '20 m', ['28 m', '10 m', '14 m'],
            r'O 至 Q：向右 6 格、向上 8 格，$\sqrt{6^2+8^2}=10$ 格 $=20$ m。28 m 是走過的距離（14 格）；10 m 漏乘每格 2 m；14 m 把格數相加而沒有乘 2。',
            r'O to Q: 6 squares right and 8 squares up, $\sqrt{6^2+8^2}=10$ squares $=20$ m. 28 m is the distance walked (14 squares); 10 m forgets the 2 m per square; 14 m adds the squares without multiplying by 2.',
            fig=gridfig(7, 9, 0.38, {'O': (0, 0, 'below left'), 'P': (6, 0, 'below right'), 'Q': (6, 8, 'above right')}, ['O', 'P', 'Q'])))

# MC49 40 m E 然後 30 m N50°E，求方向
x49, y49 = vec([(40, 90), (30, 50)])
R49, b49 = polar(x49, y49)
Q.append(MC(3, r'一部割草機械人先向正東移動 40 m，再向 N50°E 方向移動 30 m。機械人的位移的方向是',
            r"A lawn-mowing robot moves 40 m due east and then 30 m in the direction N50°E. The direction of the robot's displacement is",
            bear(b49), [('N%s°E' % ang(90 - b49),) * 2, ('N%s°E' % ang(polar(40, 30)[1]),) * 2, ('N50°E',) * 2],
            r'第二段：向東 $30\sin50°=%s$ m、向北 $30\cos50°=%s$ m。總共向東 %s m、向北 %s m，$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s°$，即 %s。N%s°E 把比倒轉；N%s°E 誤當兩段互相垂直（40 m 東、30 m 北）；N50°E 只是第二段的方向。' % (g(30 * math.sin(math.radians(50))), g(30 * math.cos(math.radians(50))), g(x49), g(y49), g(x49), g(y49), ang(b49), bear(b49)[0], ang(90 - b49), ang(polar(40, 30)[1])),
            r'Second leg: east $30\sin50°=%s$ m, north $30\cos50°=%s$ m. In total %s m east and %s m north, $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s°$, i.e. %s. N%s°E inverts the ratio; N%s°E treats the legs as perpendicular (40 m east, 30 m north); N50°E is only the direction of the second leg.' % (g(30 * math.sin(math.radians(50))), g(30 * math.cos(math.radians(50))), g(x49), g(y49), g(x49), g(y49), ang(b49), bear(b49)[0], ang(90 - b49), ang(polar(40, 30)[1]))))

# MC50 比例圖長度
Q.append(MC(1, r'一名學生用比例 1 cm : 5 km 作比例圖。一段 32 km 的位移在圖上應畫成多長？',
            r'A student makes a scale drawing using a scale of 1 cm : 5 km. How long should a displacement of 32 km be drawn?',
            '6.4 cm', ['160 cm', '0.16 cm', '3.2 cm'],
            r'$\dfrac{32}{5}=6.4$ cm。160 cm 是把 32 乘 5；0.16 cm 是把 5 除以 32（除錯了方向）；3.2 cm 誤把比例當作 1 cm : 10 km。',
            r'$\dfrac{32}{5}=6.4$ cm. 160 cm multiplies 32 by 5; 0.16 cm divides the wrong way; 3.2 cm uses 1 cm : 10 km by mistake.'))

# ======================================================================
#  SQ（30 題）
# ======================================================================
def arcd(x, y, a0, a1, r=0.55, text=None, ref=1.0, tr=0.32):
    """由數學角 a0（並畫虛線參考方向）到 a1 的角弧。"""
    s = r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + ref * math.cos(math.radians(a0)), y + ref * math.sin(math.radians(a0)))
    s += r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        x + r * math.cos(math.radians(a0)), y + r * math.sin(math.radians(a0)), a0, a1, r)
    if text:
        am = math.radians((a0 + a1) / 2)
        s += r'\node[font=\footnotesize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + (r + tr) * math.cos(am), y + (r + tr) * math.sin(am), text)
    return s


def pathfig(pts, path, labels=(), extra='', Npos=None, dashed=()):
    """pts：{名稱: (x, y, anchor)}；path：依次連線（箭咀在中間）；labels：[(a, b, 文字, swap)]；dashed：[(a, b)] 虛線。"""
    b = ''
    for a, c in dashed:
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (pts[a][0], pts[a][1], pts[c][0], pts[c][1])
    for a, c in zip(path, path[1:]):
        b += ray(pts[a][0], pts[a][1], pts[c][0], pts[c][1])
    for a, c, t, sw in labels:
        b += lab(pts[a][0], pts[a][1], pts[c][0], pts[c][1], t, sw)
    for k, (x, y, anc) in pts.items():
        if k.startswith('_'):
            continue
        b += pt(x, y, k, anc)
    b += extra
    if Npos:
        b += north(*Npos)
    return T(b)


# SQ1 方格：家 → 商店 → 公園（每格 50 m）
R_1 = math.hypot(5, 6) * 50; b_1 = polar(5, 6)[1]
Q.append(SQ(1, r'圖 1 中每一小格代表 50 m。小明由家 H 向北走到商店 S，再向東走到公園 K。',
            r'In Figure 1, each small square represents 50 m. A student walks due north from his home H to a shop S, and then due east to a park K.',
            [P(1, 2, r'求小明走過的總距離。', r'Find the total distance walked by the student.',
               r'$(6+5)\times50=550$ m %s' % Q1, r'$(6+5)\times50=550$ m %s' % Q1, '1'),
             P(2, 3, r'求小明由 H 至 K 的位移的大小。', r"Find the magnitude of the student's displacement from H to K.",
               r'$HK=\sqrt{6^2+5^2}\times50$ %s\\ $=%s$ m %s' % (QM, g(R_1), QA), r'$HK=\sqrt{6^2+5^2}\times50$ %s\\ $=%s$ m %s' % (QM, g(R_1), QA), '1M+1A'),
             P(2, 3, r'求這位移的方向（以羅盤方位表示，例如 N$\theta$E）。', r'Find the direction of this displacement (as a compass bearing, e.g. N$\theta$E).',
               r'$\tan\theta=\dfrac{5}{6}$ %s\\ $\theta=%s°$，方向 %s %s' % (QM, ang(b_1), bear(b_1)[0], QA), r'$\tan\theta=\dfrac{5}{6}$ %s\\ $\theta=%s°$, direction %s %s' % (QM, ang(b_1), bear(b_1)[1], QA), '1M+1A')],
            fig=gridfig(6, 7, 0.45, {'H': (0, 0, 'below left'), 'S': (0, 6, 'above left'), 'K': (5, 6, 'above right')}, ['H', 'S', 'K']), cap=F1))

# SQ2 定向越野 400 m N 然後 300 m N60°E
pe2, pn2 = 300 * math.sin(math.radians(60)), 300 * math.cos(math.radians(60))
R_2, b_2 = polar(pe2, 400 + pn2)
k2 = 0.006
P2 = {'O': (0, 0, 'below'), 'P': (0, 400 * k2, 'left'), 'Q': (pe2 * k2, (400 + pn2) * k2, 'above right')}
Q.append(SQ(2, r'一名定向越野參加者由起點 O 向北跑 400 m 到達 P，然後向 N60°E 方向跑 300 m 到達檢查站 Q，如圖 1 所示。',
            r'An orienteer runs 400 m due north from the start O to P, and then 300 m in the direction N60°E to checkpoint Q, as shown in Figure 1.',
            [P(2, 3, r'求 PQ 段位移向東及向北的分量。', r'Find the eastward and northward components of the displacement PQ.',
               r'向東 $=300\sin60°=%s$ m %s\\ 向北 $=300\cos60°=%s$ m %s' % (g(pe2), Q1, g(pn2), Q1),
               r'East $=300\sin60°=%s$ m %s\\ North $=300\cos60°=%s$ m %s' % (g(pe2), Q1, g(pn2), Q1), '1+1'),
             P(2, 3, r'求參加者由 O 至 Q 的位移的大小。', r'Find the magnitude of the displacement of the orienteer from O to Q.',
               r'向北共 $400+%s=%s$ m %s\\ $OQ=\sqrt{%s^2+%s^2}=%s$ m %s' % (g(pn2), g(400 + pn2), QM, g(pe2), g(400 + pn2), g(R_2), QA),
               r'Total north $=400+%s=%s$ m %s\\ $OQ=\sqrt{%s^2+%s^2}=%s$ m %s' % (g(pn2), g(400 + pn2), QM, g(pe2), g(400 + pn2), g(R_2), QA), '1M+1A'),
             P(2, 3, r'求 O 至 Q 的位移的方向。', r'Find the direction of the displacement from O to Q.',
               r'$\tan\theta=\dfrac{%s}{%s}$ %s\\ $\theta=%s°$，方向 %s %s' % (g(pe2), g(400 + pn2), QM, ang(b_2), bear(b_2)[0], QA),
               r'$\tan\theta=\dfrac{%s}{%s}$ %s\\ $\theta=%s°$, direction %s %s' % (g(pe2), g(400 + pn2), QM, ang(b_2), bear(b_2)[1], QA), '1M+1A')],
            fig=pathfig(P2, ['O', 'P', 'Q'], [('O', 'P', '400 m', False), ('P', 'Q', '300 m', True)],
                        extra=arcd(0, 400 * k2, 90, 30, 0.5, '60°', 0.9), Npos=(2.6, 0.4)), cap=F1))

# SQ3 比例圖步驟 + 計算
e3, n3 = vec([(50, 90), (35, 330)])
R_3, b_3 = polar(e3, n3)
Q.append(SQ(2, r'一隻小狗在草地上先向正東跑 50 m，再向 N30°W 方向跑 35 m。',
            r'A dog on a field runs 50 m due east and then 35 m in the direction N30°W.',
            [P(3, 5, r'描述如何用比例圖（比例 1 cm : 10 m）求小狗的合位移。', r'Describe how to find the resultant displacement of the dog by a scale drawing (scale 1 cm : 10 m).',
               r'畫一條指向正東、長 5.0 cm 的箭咀代表第一段位移。 %s\\ 由它的箭首，用量角器量出 N30°W，畫一條長 3.5 cm 的箭咀（首尾相接）。 %s\\ 由第一個箭咀的尾至第二個箭咀的首畫合位移，量其長度（乘 10 m）及與正北的夾角。 %s' % (Q1, Q1, Q1),
               r'Draw an arrow 5.0 cm long pointing due east to represent the first displacement. %s\\ From its tip, measure N30°W with a protractor and draw an arrow 3.5 cm long (tip to tail). %s\\ Draw the resultant from the tail of the first arrow to the tip of the second; measure its length (× 10 m) and its angle from north. %s' % (Q1, Q1, Q1), '1+1+1'),
             P(3, 5, r'用計算求小狗的合位移（大小及方向）。', r'Find the resultant displacement of the dog (magnitude and direction) by calculation.',
               r'向東 $=50-35\sin30°=%s$ m，向北 $=35\cos30°=%s$ m %s\\ 大小 $=\sqrt{%s^2+%s^2}=%s$ m %s\\ $\tan\theta=\dfrac{%s}{%s}$，方向 %s %s' % (g(e3), g(n3), QM, g(e3), g(n3), g(R_3), QA, g(e3), g(n3), bear(b_3)[0], QA),
               r'East $=50-35\sin30°=%s$ m, north $=35\cos30°=%s$ m %s\\ Magnitude $=\sqrt{%s^2+%s^2}=%s$ m %s\\ $\tan\theta=\dfrac{%s}{%s}$, direction %s %s' % (g(e3), g(n3), QM, g(e3), g(n3), g(R_3), QA, g(e3), g(n3), bear(b_3)[1], QA), '1M+1A+1A'),
             P(1, 2, r'用比例圖得出的結果往往與計算結果略有不同。寫出一個原因。', r'The result of a scale drawing is often slightly different from the calculated result. Give one reason.',
               r'量度長度或角度時有誤差（例如直尺／量角器的讀數不準、線條有一定粗度）。 %s' % Q1,
               r'Errors in measuring the lengths or angles (e.g. limited precision of the ruler/protractor, thickness of the lines). %s' % Q1, '1')]))

# SQ4 渡輪 L 形路徑
R_4, b_4 = polar(2000, 2400)
v_4 = R_4 / 900; s_4 = 4400 / 900
k4 = 1.3
P4 = {'A': (0, 0, 'below left'), 'B': (2.0 * k4, 0, 'below right'), 'C': (2.0 * k4, 2.4 * k4, 'above right')}
Q.append(SQ(2, r'一艘小輪由碼頭 A 用 6.0 分鐘向東航行 2.0 km 到達浮標 B，再用 9.0 分鐘向北航行 2.4 km 到達碼頭 C，如圖 1 所示。',
            r'A ferry sails 2.0 km due east from pier A to buoy B in 6.0 minutes, and then 2.4 km due north to pier C in 9.0 minutes, as shown in Figure 1.',
            [P(2, 3, r'求小輪由 A 至 C 的平均速率。', r'Find the average speed of the ferry from A to C.',
               r'平均速率 $=\dfrac{2000+2400}{(6.0+9.0)\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (QM, g(s_4), QA),
               r'Average speed $=\dfrac{2000+2400}{(6.0+9.0)\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (QM, g(s_4), QA), '1M+1A'),
             P(4, 5, r'求小輪由 A 至 C 的平均速度（大小及方向）。', r'Find the average velocity of the ferry from A to C (magnitude and direction).',
               r'位移 $=\sqrt{2000^2+2400^2}=%s$ m %s\\ 平均速度 $=\dfrac{%s}{900}=%s$ m s$^{-1}$ %s\\ $\tan\theta=\dfrac{2.0}{2.4}$ %s\\ 方向 %s %s' % (g(R_4, 4), QM, g(R_4, 4), g(v_4), QA, QM, bear(b_4)[0], QA),
               r'Displacement $=\sqrt{2000^2+2400^2}=%s$ m %s\\ Average velocity $=\dfrac{%s}{900}=%s$ m s$^{-1}$ %s\\ $\tan\theta=\dfrac{2.0}{2.4}$ %s\\ Direction %s %s' % (g(R_4, 4), QM, g(R_4, 4), g(v_4), QA, QM, bear(b_4)[1], QA), '1M+1A+1M+1A'),
             P(1, 2, r'解釋為何 (a) 的答案大於 (b) 中平均速度的量值。', r'Explain why the answer to (a) is larger than the magnitude of the average velocity in (b).',
               r'小輪走過的距離（4.4 km）大於位移的大小（AC 是直線，最短），而兩者所需時間相同。 %s' % Q1,
               r'The distance travelled (4.4 km) is larger than the magnitude of the displacement (AC is a straight line, the shortest path), while the time is the same. %s' % Q1, '1')],
            fig=pathfig(P4, ['A', 'B', 'C'], [('A', 'B', '2.0 km', True), ('B', 'C', '2.4 km', True)], Npos=(-0.6, 2.0)), cap=F1))

# SQ5 直升機 25 km N40°W 然後 18 km E，再直飛返回
w5, n5 = 25 * math.sin(math.radians(40)), 25 * math.cos(math.radians(40))
e5 = 18 - w5
R_5, b_5 = polar(e5, n5)
t_5 = R_5 * 1000 / 50
k5 = 0.12
P5 = {'O': (0, 0, 'below'), 'P': (-w5 * k5, n5 * k5, 'above left'), 'Q': (e5 * k5, n5 * k5, 'above right')}
Q.append(SQ(3, r'一架搜救直升機由基地 O 出發，先飛行 25 km N40°W 到達 P，再向正東飛行 18 km 到達 Q，如圖 1 所示（不按比例）。',
            r'A rescue helicopter leaves base O and flies 25 km N40°W to P, and then 18 km due east to Q, as shown in Figure 1 (not to scale).',
            [P(2, 3, r'求 P 在 O 以北及以西多遠。', r'Find how far P is north and west of O.',
               r'以北 $25\cos40°=%s$ km %s\\ 以西 $25\sin40°=%s$ km %s' % (g(n5), Q1, g(w5), Q1),
               r'North: $25\cos40°=%s$ km %s\\ West: $25\sin40°=%s$ km %s' % (g(n5), Q1, g(w5), Q1), '1+1'),
             P(3, 4, r'求直升機由 O 至 Q 的位移（大小及方向）。', r'Find the displacement of the helicopter from O to Q (magnitude and direction).',
               r'Q 在 O 以東 $18-%s=%s$ km、以北 %s km %s\\ 大小 $=\sqrt{%s^2+%s^2}=%s$ km %s\\ 方向 %s %s' % (g(w5, 4), g(e5), g(n5, 4), QM, g(e5), g(n5, 4), g(R_5), QA, bear(b_5)[0], QA),
               r'Q is $18-%s=%s$ km east and %s km north of O %s\\ Magnitude $=\sqrt{%s^2+%s^2}=%s$ km %s\\ Direction %s %s' % (g(w5, 4), g(e5), g(n5, 4), QM, g(e5), g(n5, 4), g(R_5), QA, bear(b_5)[1], QA), '1M+1A+1A'),
             P(3, 4, r'直升機由 Q 沿直線以 50 m s$^{-1}$ 飛回基地。寫出它應飛行的方向，並求所需時間。', r'The helicopter then flies in a straight line from Q back to the base at 50 m s$^{-1}$. State the direction in which it should fly and find the time taken.',
               r'方向 %s（與 OQ 相反） %s\\ $t=\dfrac{%s\times1000}{50}$ %s\\ $=%s$ s %s' % (bear(b_5 + 180)[0], Q1, g(R_5, 4), QM, g(t_5), QA),
               r'Direction %s (opposite to OQ) %s\\ $t=\dfrac{%s\times1000}{50}$ %s\\ $=%s$ s %s' % (bear(b_5 + 180)[1], Q1, g(R_5, 4), QM, g(t_5), QA), '1+1M+1A')],
            fig=pathfig(P5, ['O', 'P', 'Q'], [('O', 'P', '25 km', False), ('P', 'Q', '18 km', False)], extra=arcd(0, 0, 90, 130, 0.6, '40°', 1.1), Npos=(1.6, 0.3)), cap=F1))

# SQ6 扶手電梯（傾角 30°，長 16 m）
h6 = 16 * math.sin(math.radians(30)); x6 = 16 * math.cos(math.radians(30))
R_6 = math.hypot(x6 + 5.0, h6)
k6 = 0.28
def esc_fig():
    X, Y = x6 * k6, h6 * k6
    b = r'\draw[thick] (-1.2,0) -- (0,0); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X, Y, X + 1.6, Y)
    b += r'\draw[line width=1.2pt] (0,0) -- (%.3f,%.3f);' % (X, Y)
    b += lab(0, 0, X, Y, '16 m', False, '4pt')
    b += r'\draw[dashed,gray] (0,0) -- (1.4,0);'
    b += r'\draw (0.8,0) arc[start angle=0,end angle=30,radius=0.8]; \node[font=\footnotesize] at (1.1,0.28) {30°};'
    b += pt(0, 0, 'X', 'below') + pt(X, Y, 'Y', 'above left')
    return T(b)


Q.append(SQ(1, r'圖 1 顯示商場內的一條扶手電梯 XY，長 16 m，與水平成 30°。一名顧客站在電梯上由 X 到達 Y。',
            r'Figure 1 shows an escalator XY in a shopping mall. It is 16 m long and inclined at 30° to the horizontal. A customer stands on the escalator and travels from X to Y.',
            [P(2, 3, r'求顧客上升的高度。', r'Find the height risen by the customer.',
               r'$h=16\sin30°$ %s\\ $=%s$ m %s' % (QM, g(h6), QA), r'$h=16\sin30°$ %s\\ $=%s$ m %s' % (QM, g(h6), QA), '1M+1A'),
             P(1, 2, r'求顧客移動的水平距離。', r'Find the horizontal distance moved by the customer.',
               r'$16\cos30°=%s$ m %s' % (g(x6), Q1), r'$16\cos30°=%s$ m %s' % (g(x6), Q1), '1'),
             P(2, 3, r'到達 Y 後，顧客沿同一方向在上層水平地面再向前走 5.0 m。求顧客由 X 起計的位移的大小。', r"After reaching Y, the customer walks a further 5.0 m forward horizontally in the same direction on the upper floor. Find the magnitude of the customer's displacement from X.",
               r'水平共 $%s+5.0=%s$ m %s\\ $s=\sqrt{%s^2+%s^2}=%s$ m %s' % (g(x6), g(x6 + 5), QM, g(x6 + 5), g(h6), g(R_6), QA),
               r'Total horizontal $=%s+5.0=%s$ m %s\\ $s=\sqrt{%s^2+%s^2}=%s$ m %s' % (g(x6), g(x6 + 5), QM, g(x6 + 5), g(h6), g(R_6), QA), '1M+1A')],
            fig=esc_fig(), cap=F1))

# SQ7 座標表
A7, B7, C7 = (120, 80), (-60, 200), (-150, -90)
ab = (B7[0] - A7[0], B7[1] - A7[1]); bc = (C7[0] - B7[0], C7[1] - B7[1]); ac = (C7[0] - A7[0], C7[1] - A7[1])
Rab, bab = polar(*ab); Rbc = math.hypot(*bc); Rac = math.hypot(*ac)
Q.append(SQ(2, r'在一個郊野公園的地圖上，以旗桿為原點，向東為 $+x$、向北為 $+y$。下表列出三個地點的位置。',
            r'On a map of a country park, the flagpole is taken as the origin, with east as $+x$ and north as $+y$. The table shows the positions of three places.',
            [P(3, 4, r'求由 A 至 B 的位移（大小及方向）。', r'Find the displacement from A to B (magnitude and direction).',
               r'$\Delta x=-60-120=-180$ m，$\Delta y=200-80=120$ m %s\\ 大小 $=\sqrt{180^2+120^2}=%s$ m %s\\ 方向 %s %s' % (QM, g(Rab), QA, bear(bab)[0], QA),
               r'$\Delta x=-60-120=-180$ m, $\Delta y=200-80=120$ m %s\\ Magnitude $=\sqrt{180^2+120^2}=%s$ m %s\\ Direction %s %s' % (QM, g(Rab), QA, bear(bab)[1], QA), '1M+1A+1A'),
             P(2, 3, r'求由 B 至 C 的位移的大小。', r'Find the magnitude of the displacement from B to C.',
               r'$\Delta x=-90$ m，$\Delta y=-290$ m %s\\ 大小 $=%s$ m %s' % (QM, g(Rbc), QA), r'$\Delta x=-90$ m, $\Delta y=-290$ m %s\\ Magnitude $=%s$ m %s' % (QM, g(Rbc), QA), '1M+1A'),
             P(2, 3, r'一名遊人沿直線由 A 走到 B，再沿直線走到 C。比較他走過的距離與他由 A 至 C 的位移的大小。', r'A visitor walks in a straight line from A to B, and then in a straight line to C. Compare the distance walked with the magnitude of his displacement from A to C.',
               r'距離 $=%s+%s=%s$ m %s\\ 位移 $AC=\sqrt{270^2+170^2}=%s$ m，比距離小。 %s' % (g(Rab), g(Rbc), g(Rab + Rbc), Q1, g(Rac), Q1),
               r'Distance $=%s+%s=%s$ m %s\\ Displacement $AC=\sqrt{270^2+170^2}=%s$ m, smaller than the distance. %s' % (g(Rab), g(Rbc), g(Rab + Rbc), Q1, g(Rac), Q1), '1+1')],
            fig_zh=tab([[r'\textbf{地點}', r'$x$ / m', r'$y$ / m'], ['A（涼亭）', '120', '80'], ['B（燒烤場）', '$-60$', '200'], ['C（洗手間）', '$-150$', '$-90$']], '|c|c|c|'),
            fig_en=tab([[r'\textbf{Place}', r'$x$ / m', r'$y$ / m'], ['A (pavilion)', '120', '80'], ['B (barbecue site)', '$-60$', '200'], ['C (toilets)', '$-150$', '$-90$']], '|c|c|c|')))

# SQ8 圓形跑道
r8 = 32
SP8 = r8 * math.sqrt(2); SQ8d = 2 * r8
v8 = SP8 / 60; s8 = 1.5 * math.pi * r8 / 60
def circ_fig():
    R = 1.6
    b = r'\draw[thick] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (1.4pt); \node[above right,inner sep=2pt] at (0,0) {O};'
    b += pt(R, 0, 'S', 'right') + pt(0, R, 'P', 'above') + pt(-R, 0, 'Q', 'left') + pt(0, -R, 'R', 'below')
    b += r'\draw[-{Stealth[length=2.4mm]}] (%.3f,%.3f) arc[start angle=20,end angle=60,radius=%.2f];' % ((R + 0.35) * math.cos(math.radians(20)), (R + 0.35) * math.sin(math.radians(20)), R + 0.35)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f) node[midway,above left,inner sep=1pt,font=\footnotesize] {32 m};' % (R * math.cos(math.radians(225)), R * math.sin(math.radians(225)))
    return T(b)


Q.append(SQ(3, r'圖 1 顯示一條半徑為 32 m 的圓形跑道，圓心為 O。一名跑手由 S 出發，以恆定速率沿逆時針方向跑，經 P、Q、R 回到 S，跑一圈需時 80 s。P、Q、R 把跑道平分為四等份。',
            r'Figure 1 shows a circular track of radius 32 m with centre O. A runner starts at S and runs anticlockwise at constant speed via P, Q and R back to S, taking 80 s for one lap. P, Q and R divide the track into four equal parts.',
            [P(2, 3, r'求跑手由 S 到達 P 時及到達 Q 時的位移的大小。', r"Find the magnitude of the runner's displacement from S when he reaches P and when he reaches Q.",
               r'到 P：$\sqrt{32^2+32^2}=%s$ m %s\\ 到 Q：$2\times32=64$ m %s' % (g(SP8), Q1, Q1), r'At P: $\sqrt{32^2+32^2}=%s$ m %s\\ At Q: $2\times32=64$ m %s' % (g(SP8), Q1, Q1), '1+1'),
             P(2, 3, r'在跑一圈的過程中，跑手在哪一點的位移的大小最大？解釋你的答案。', r"During one lap, at which point is the magnitude of the runner's displacement the greatest? Explain your answer.",
               r'在 Q。 %s\\ Q 與 S 位於直徑的兩端，SQ 是圓上兩點之間最長的直線距離。 %s' % (Q1, Q1),
               r'At Q. %s\\ Q and S are at the two ends of a diameter, which is the longest straight-line distance between two points on the circle. %s' % (Q1, Q1), '1+1'),
             P(3, 4, r'求跑手由 S 跑到 R 的平均速率和平均速度的量值。', r'Find the average speed and the magnitude of the average velocity of the runner from S to R.',
               r'時間 $=\dfrac{3}{4}\times80=60$ s %s\\ 平均速率 $=\dfrac{\frac{3}{4}\times2\pi\times32}{60}=%s$ m s$^{-1}$ %s\\ 平均速度 $=\dfrac{%s}{60}=%s$ m s$^{-1}$ %s' % (QM, g(s8), QA, g(SP8), g(v8), QA),
               r'Time $=\dfrac{3}{4}\times80=60$ s %s\\ Average speed $=\dfrac{\frac{3}{4}\times2\pi\times32}{60}=%s$ m s$^{-1}$ %s\\ Average velocity $=\dfrac{%s}{60}=%s$ m s$^{-1}$ %s' % (QM, g(s8), QA, g(SP8), g(v8), QA), '1M+1A+1A'),
             P(1, 2, r'跑手跑完一整圈的平均速度是多少？', r"What is the runner's average velocity for one complete lap?",
               r'0（回到起點，位移為零） %s' % Q1, r'0 (back at the start, so the displacement is zero) %s' % Q1, '1')],
            fig=circ_fig(), cap=F1))

# SQ9 的士街道方格
R_9, b_9 = polar(7, 4); R_9 *= 120
Q.append(SQ(2, r'圖 1 中每一小格代表 120 m 長的街段。一部的士沿街道由 P 經 A、B、C 駛到 Q，共需 4.0 分鐘。',
            r'In Figure 1, each small square represents a street block of length 120 m. A taxi drives along the streets from P via A, B and C to Q, taking 4.0 minutes in total.',
            [P(1, 2, r'求的士走過的距離。', r'Find the distance travelled by the taxi.',
               r'$(5+2+2+2)\times120=1320$ m %s' % Q1, r'$(5+2+2+2)\times120=1320$ m %s' % Q1, '1'),
             P(3, 4, r'求的士由 P 至 Q 的位移（大小及方向）。', r'Find the displacement of the taxi from P to Q (magnitude and direction).',
               r'向東 7 格、向北 4 格 %s\\ 大小 $=\sqrt{7^2+4^2}\times120=%s$ m %s\\ $\tan\theta=\dfrac{7}{4}$，方向 %s %s' % (QM, g(R_9), QA, bear(b_9)[0], QA),
               r'7 squares east, 4 squares north %s\\ Magnitude $=\sqrt{7^2+4^2}\times120=%s$ m %s\\ $\tan\theta=\dfrac{7}{4}$, direction %s %s' % (QM, g(R_9), QA, bear(b_9)[1], QA), '1M+1A+1A'),
             P(2, 3, r'求的士的平均速度的量值。', r'Find the magnitude of the average velocity of the taxi.',
               r'$v=\dfrac{%s}{4.0\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (g(R_9), QM, g(R_9 / 240), QA), r'$v=\dfrac{%s}{4.0\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (g(R_9), QM, g(R_9 / 240), QA), '1M+1A'),
             P(1, 2, r'的士司機說：「無論走哪一條街道路線，的士走過的距離都不可能小於 (b) 的答案。」解釋為何這說法正確。', r'The taxi driver says, "Whichever street route is taken, the distance travelled cannot be less than the answer to (b)." Explain why this is correct.',
               r'位移的大小是 P 與 Q 之間的直線距離，是兩點之間最短的路徑；任何其他路線都不會比它短。 %s' % Q1,
               r'The magnitude of the displacement is the straight-line distance between P and Q, which is the shortest path between the two points; no other route can be shorter. %s' % Q1, '1')],
            fig=gridfig(8, 5, 0.5, {'P': (0, 0, 'below left'), 'A': (5, 0, 'below right'), 'B': (5, 2, 'left'), 'C': (7, 2, 'right'), 'Q': (7, 4, 'above right')}, ['P', 'A', 'B', 'C', 'Q']), cap=F1))

# SQ10 機械人指令
x10, y10 = 0.80 - 0.30, 0.60
R_10, b_10 = polar(x10, y10)
Q.append(SQ(1, r'一部玩具機械人放在地板上，起初面向正東。它依次執行以下指令：向前 0.80 m；向左轉 90°；向前 0.60 m；向左轉 90°；向前 0.30 m。',
            r'A toy robot on the floor initially faces due east. It carries out the following commands in order: forward 0.80 m; turn left 90°; forward 0.60 m; turn left 90°; forward 0.30 m.',
            [P(1, 2, r'求機械人走過的總距離。', r'Find the total distance moved by the robot.',
               r'$0.80+0.60+0.30=1.70$ m %s' % Q1, r'$0.80+0.60+0.30=1.70$ m %s' % Q1, '1'),
             P(2, 3, r'機械人最後在起點以東及以北多遠？', r'How far east and north of the starting point does the robot end up?',
               r'以東 $0.80-0.30=0.50$ m %s\\ 以北 0.60 m %s' % (Q1, Q1), r'East: $0.80-0.30=0.50$ m %s\\ North: 0.60 m %s' % (Q1, Q1), '1+1'),
             P(2, 3, r'求機械人的位移的大小。', r"Find the magnitude of the robot's displacement.",
               r'$s=\sqrt{0.50^2+0.60^2}$ %s\\ $=%s$ m %s' % (QM, g(R_10), QA), r'$s=\sqrt{0.50^2+0.60^2}$ %s\\ $=%s$ m %s' % (QM, g(R_10), QA), '1M+1A')]))


# SQ11 航拍機側視
def drone_fig(L):
    k = 0.026
    H, D = 50 * k, 120 * k
    b = r'\draw[thick] (-0.6,0) -- (%.3f,0);' % (D + 0.8)
    for i in range(14):
        b += r'\draw[line width=0.3pt] (%.3f,0) -- (%.3f,-0.15);' % (-0.5 + i * 0.32, -0.65 + i * 0.32)
    b += ray(0, 0, 0, H) + ray(0, H, D, H)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,0);' % (D, H, D)
    b += lab(0, 0, 0, H, '50 m', False) + lab(0, H, D, H, '120 m', False)
    b += pt(0, 0, 'P', 'above left') + pt(D, H, 'Q', 'above right') + pt(D, 0, 'R', 'above right')
    b += r'\draw[-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize] {%s};' % (D + 0.3, H + 0.75, D + 1.0, H + 0.75, '向北' if L == 'zh' else 'north')
    return T(b)


R_11 = math.hypot(50, 120); a_11 = math.degrees(math.atan(50 / 120))
Q.append(SQ(2, r'一部航拍機由地面上的 P 點豎直上升 50 m，然後水平向北飛行 120 m 到達 Q 點，最後豎直下降到地面上的 R 點，如圖 1 所示（側視圖）。',
            r'A drone rises vertically 50 m from point P on the ground, then flies horizontally 120 m due north to point Q, and finally descends vertically to point R on the ground, as shown in Figure 1 (side view).',
            [P(2, 3, r'求航拍機由 P 至 Q 的位移的大小。', r"Find the magnitude of the drone's displacement from P to Q.",
               r'$PQ=\sqrt{50^2+120^2}$ %s\\ $=%s$ m %s' % (QM, g(R_11), QA), r'$PQ=\sqrt{50^2+120^2}$ %s\\ $=%s$ m %s' % (QM, g(R_11), QA), '1M+1A'),
             P(2, 3, r'求這位移與水平面所成的角。', r'Find the angle between this displacement and the horizontal.',
               r'$\tan\theta=\dfrac{50}{120}$ %s\\ $\theta=%s°$（向北、水平以上） %s' % (QM, ang(a_11), QA), r'$\tan\theta=\dfrac{50}{120}$ %s\\ $\theta=%s°$ (above the horizontal, towards north) %s' % (QM, ang(a_11), QA), '1M+1A'),
             P(2, 3, r'求航拍機由 P 至 R 走過的總距離及位移。', r'Find the total distance travelled and the displacement of the drone from P to R.',
               r'距離 $=50+120+50=220$ m %s\\ 位移 $=120$ m，正北 %s' % (Q1, Q1), r'Distance $=50+120+50=220$ m %s\\ Displacement $=120$ m due north %s' % (Q1, Q1), '1+1')],
            fz=drone_fig('zh'), fe=drone_fig('en'), cap=F1))

# SQ12 兩名行山人士
BA = (-2.4, 3.2 - 1.5)
R_12, b_12 = polar(*BA)
t_12 = R_12 * 1000 / 1.2 / 60
k12 = 0.9
P12 = {'C': (0, 0, 'below left'), 'A': (0, 3.2 * k12, 'above left'), '_D': (2.4 * k12, 0, 'below'), 'B': (2.4 * k12, 1.5 * k12, 'right')}
Q.append(SQ(3, r'甲、乙兩名行山人士由營地 C 出發。甲向北走 3.2 km 到達 A；乙先向東走 2.4 km，再向北走 1.5 km 到達 B，如圖 1 所示。',
            r'Hikers X and Y leave camp C. X walks 3.2 km due north to A. Y walks 2.4 km due east and then 1.5 km due north to B, as shown in Figure 1.',
            [P(2, 3, r'求乙相對營地的位移的大小。', r"Find the magnitude of Y's displacement from the camp.",
               r'$CB=\sqrt{2.4^2+1.5^2}$ %s\\ $=%s$ km %s' % (QM, g(math.hypot(2.4, 1.5)), QA), r'$CB=\sqrt{2.4^2+1.5^2}$ %s\\ $=%s$ km %s' % (QM, g(math.hypot(2.4, 1.5)), QA), '1M+1A'),
             P(3, 4, r'乙決定由 B 沿直線走到 A 與甲會合。求由 B 至 A 的位移（大小及方向）。', r'Y decides to walk in a straight line from B to A to meet X. Find the displacement from B to A (magnitude and direction).',
               r'A 在 B 以西 2.4 km、以北 $3.2-1.5=1.7$ km %s\\ 大小 $=\sqrt{2.4^2+1.7^2}=%s$ km %s\\ $\tan\theta=\dfrac{2.4}{1.7}$，方向 %s %s' % (QM, g(R_12), QA, bear(b_12)[0], QA),
               r'A is 2.4 km west and $3.2-1.5=1.7$ km north of B %s\\ Magnitude $=\sqrt{2.4^2+1.7^2}=%s$ km %s\\ $\tan\theta=\dfrac{2.4}{1.7}$, direction %s %s' % (QM, g(R_12), QA, bear(b_12)[1], QA), '1M+1A+1A'),
             P(2, 3, r'乙以 1.2 m s$^{-1}$ 的平均速率由 B 沿直線走到 A。求所需時間（以分鐘表示）。', r'Y walks in a straight line from B to A at an average speed of 1.2 m s$^{-1}$. Find the time taken in minutes.',
               r'$t=\dfrac{%s}{1.2}$ s %s\\ $=%s$ min %s' % (g(R_12 * 1000, 4), QM, g(t_12), QA), r'$t=\dfrac{%s}{1.2}$ s %s\\ $=%s$ min %s' % (g(R_12 * 1000, 4), QM, g(t_12), QA), '1M+1A')],
            fig=pathfig(P12, [], [('C', 'A', '3.2 km', False), ('C', '_D', '2.4 km', True), ('_D', 'B', '1.5 km', True)],
                        extra=ray(0, 0, 0, 3.2 * k12) + ray(0, 0, 2.4 * k12, 0) + ray(2.4 * k12, 0, 2.4 * k12, 1.5 * k12), Npos=(3.2, 1.6)), cap=F1))

# SQ13 獨木舟往小島
e13, n13 = 6 * math.sin(math.radians(35)), 6 * math.cos(math.radians(35))
R_13, b_13 = polar(e13, n13 - 3)
k13 = 0.55
P13 = {'H': (0, 0, 'below'), 'K': (0, 3 * k13, 'left'), 'I': (e13 * k13, n13 * k13, 'above right')}
Q.append(SQ(2, r'小島 I 位於港口 H 的 6.0 km N35°E 處。一名獨木舟手由 H 先向北划 3.0 km 到達 K，如圖 1 所示。',
            r'Island I is 6.0 km N35°E of harbour H. A kayaker paddles 3.0 km due north from H to K, as shown in Figure 1.',
            [P(2, 3, r'求小島 I 在港口 H 以東及以北多遠。', r'Find how far island I is east and north of harbour H.',
               r'以東 $6.0\sin35°=%s$ km %s\\ 以北 $6.0\cos35°=%s$ km %s' % (g(e13), Q1, g(n13), Q1), r'East: $6.0\sin35°=%s$ km %s\\ North: $6.0\cos35°=%s$ km %s' % (g(e13), Q1, g(n13), Q1), '1+1'),
             P(2, 3, r'求獨木舟手由 K 到小島 I 還需划多遠（直線距離）。', r'Find how much further (in a straight line) the kayaker must paddle from K to island I.',
               r'由 K：向東 %s km，向北 $%s-3.0=%s$ km %s\\ $KI=\sqrt{%s^2+%s^2}=%s$ km %s' % (g(e13), g(n13), g(n13 - 3), QM, g(e13), g(n13 - 3), g(R_13), QA),
               r'From K: east %s km, north $%s-3.0=%s$ km %s\\ $KI=\sqrt{%s^2+%s^2}=%s$ km %s' % (g(e13), g(n13), g(n13 - 3), QM, g(e13), g(n13 - 3), g(R_13), QA), '1M+1A'),
             P(2, 3, r'他應向甚麼方向划？', r'In which direction should he paddle?',
               r'$\tan\theta=\dfrac{%s}{%s}$ %s\\ 方向 %s %s' % (g(e13), g(n13 - 3), QM, bear(b_13)[0], QA), r'$\tan\theta=\dfrac{%s}{%s}$ %s\\ Direction %s %s' % (g(e13), g(n13 - 3), QM, bear(b_13)[1], QA), '1M+1A')],
            fig=pathfig(P13, ['H', 'K'], [('H', 'K', '3.0 km', False), ('H', 'I', '6.0 km', True)], dashed=[('H', 'I')],
                        extra=arcd(0, 0, 90, 55, 0.95, '35°', 0.01, 0.3), Npos=(2.6, 0.2)), cap=F1))

# SQ14 地磚上的螞蟻
AC14 = math.hypot(5, 2) * 30
Q.append(SQ(1, r'圖 1 中每一小格代表一塊邊長 30 cm 的正方形地磚。一隻螞蟻由 A 沿地磚的邊爬到 B，再爬到 C。',
            r'In Figure 1, each small square represents a square floor tile of side 30 cm. An ant crawls along the edges of the tiles from A to B and then to C.',
            [P(1, 2, r'求螞蟻走過的距離。', r'Find the distance crawled by the ant.',
               r'$(5+2)\times30=210$ cm %s' % Q1, r'$(5+2)\times30=210$ cm %s' % Q1, '1'),
             P(2, 3, r'求螞蟻由 A 至 C 的位移的大小。', r"Find the magnitude of the ant's displacement from A to C.",
               r'$AC=\sqrt{5^2+2^2}\times30$ %s\\ $=%s$ cm %s' % (QM, g(AC14), QA), r'$AC=\sqrt{5^2+2^2}\times30$ %s\\ $=%s$ cm %s' % (QM, g(AC14), QA), '1M+1A'),
             P(2, 3, r'螞蟻其後由 C 沿直線爬回 A。求整段旅程（A $\to$ B $\to$ C $\to$ A）的總距離及總位移。', r'The ant then crawls in a straight line from C back to A. Find the total distance and the total displacement for the whole trip (A $\to$ B $\to$ C $\to$ A).',
               r'距離 $=210+%s=%s$ cm %s\\ 位移 $=0$（回到起點） %s' % (g(AC14), g(210 + AC14), Q1, Q1), r'Distance $=210+%s=%s$ cm %s\\ Displacement $=0$ (back at the start) %s' % (g(AC14), g(210 + AC14), Q1, Q1), '1+1')],
            fig=gridfig(6, 3, 0.6, {'A': (0, 0, 'below left'), 'B': (5, 0, 'below right'), 'C': (5, 2, 'above right')}, ['A', 'B', 'C'], Npos=(6 * 0.6 + 0.55, 0.4)), cap=F1))

# SQ15 足球傳送（方格 5 m）
PQ15 = math.hypot(6, 2) * 5; QR15 = math.hypot(3, 5) * 5; R_15, b_15 = polar(3, 7); R_15 *= 5
Q.append(SQ(2, r'圖 1 中每一小格代表 5 m。足球由 P 被傳到 Q，再由 Q 被傳到 R（每次都沿直線在地面滾動）。',
            r'In Figure 1, each small square represents 5 m. A football is passed from P to Q and then from Q to R (each time rolling along a straight line on the ground).',
            [P(2, 3, r'求 PQ 和 QR 的長度。', r'Find the lengths of PQ and QR.',
               r'$PQ=\sqrt{6^2+2^2}\times5=%s$ m %s\\ $QR=\sqrt{3^2+5^2}\times5=%s$ m %s' % (g(PQ15), Q1, g(QR15), Q1),
               r'$PQ=\sqrt{6^2+2^2}\times5=%s$ m %s\\ $QR=\sqrt{3^2+5^2}\times5=%s$ m %s' % (g(PQ15), Q1, g(QR15), Q1), '1+1'),
             P(3, 4, r'求足球由 P 至 R 的位移（大小及方向）。', r'Find the displacement of the football from P to R (magnitude and direction).',
               r'向東 3 格、向北 7 格 %s\\ 大小 $=\sqrt{3^2+7^2}\times5=%s$ m %s\\ $\tan\theta=\dfrac{3}{7}$，方向 %s %s' % (QM, g(R_15), QA, bear(b_15)[0], QA),
               r'3 squares east, 7 squares north %s\\ Magnitude $=\sqrt{3^2+7^2}\times5=%s$ m %s\\ $\tan\theta=\dfrac{3}{7}$, direction %s %s' % (QM, g(R_15), QA, bear(b_15)[1], QA), '1M+1A+1A'),
             P(1, 2, r'解釋為何 PQ 與 QR 的長度之和不等於 (b) 中位移的大小。', r'Explain why the sum of the lengths of PQ and QR is not equal to the magnitude of the displacement in (b).',
               r'兩段位移的方向不同，位移是向量，要按方向相加（首尾相接），不能把大小直接相加。 %s' % Q1,
               r'The two displacements are in different directions; displacements are vectors and must be added tip to tail according to direction, not by simply adding magnitudes. %s' % Q1, '1')],
            fig=gridfig(8, 9, 0.38, {'P': (1, 1, 'below left'), 'Q': (7, 3, 'right'), 'R': (4, 8, 'above')}, ['P', 'Q', 'R']), cap=F1))

# SQ16 飛行三段（表）
L16 = [(120, 90, 15), (150, 340, 20), (80, 270, 10)]
x16, y16 = vec([(d, b) for d, b, _ in L16])
R_16, b_16 = polar(x16, y16)
D16 = sum(d for d, _, _ in L16); T16 = sum(t for _, _, t in L16) / 60
Q.append(SQ(3, r'一架小型飛機的航程分為三段，下表列出各段的位移及所需時間。',
            r'The flight of a light aircraft has three legs. The table shows the displacement and time taken for each leg.',
            [P(2, 3, r'求飛機的平均速率（以 km h$^{-1}$ 表示）。', r'Find the average speed of the aircraft in km h$^{-1}$.',
               r'距離 $=%d$ km，時間 $=45$ min $=0.75$ h %s\\ 平均速率 $=\dfrac{%d}{0.75}=%s$ km h$^{-1}$ %s' % (D16, QM, D16, g(D16 / T16), QA),
               r'Distance $=%d$ km, time $=45$ min $=0.75$ h %s\\ Average speed $=\dfrac{%d}{0.75}=%s$ km h$^{-1}$ %s' % (D16, QM, D16, g(D16 / T16), QA), '1M+1A'),
             P(3, 5, r'求飛機的最終位移（大小及方向）。', r'Find the final displacement of the aircraft (magnitude and direction).',
               r'向東：$120-150\sin20°-80=%s$ km；向北：$150\cos20°=%s$ km %s\\ 大小 $=\sqrt{(%s)^2+%s^2}=%s$ km %s\\ 方向 %s %s' % (g(x16), g(y16), QM, g(x16), g(y16), g(R_16), QA, bear(b_16)[0], QA),
               r'East: $120-150\sin20°-80=%s$ km; north: $150\cos20°=%s$ km %s\\ Magnitude $=\sqrt{(%s)^2+%s^2}=%s$ km %s\\ Direction %s %s' % (g(x16), g(y16), QM, g(x16), g(y16), g(R_16), QA, bear(b_16)[1], QA), '1M+1A+1A'),
             P(2, 3, r'求飛機的平均速度的量值（以 m s$^{-1}$ 表示）。', r'Find the magnitude of the average velocity of the aircraft in m s$^{-1}$.',
               r'$v=\dfrac{%s\times1000}{45\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (g(R_16), QM, g(R_16 * 1000 / 2700), QA),
               r'$v=\dfrac{%s\times1000}{45\times60}$ %s\\ $=%s$ m s$^{-1}$ %s' % (g(R_16), QM, g(R_16 * 1000 / 2700), QA), '1M+1A')],
            fig_zh=tab([[r'\textbf{航段}', r'\textbf{位移}', r'\textbf{時間}'], ['1', '120 km，正東', '15 min'], ['2', '150 km，N20°W', '20 min'], ['3', '80 km，正西', '10 min']], '|c|c|c|'),
            fig_en=tab([[r'\textbf{Leg}', r'\textbf{Displacement}', r'\textbf{Time}'], ['1', '120 km, due east', '15 min'], ['2', '150 km, N20°W', '20 min'], ['3', '80 km, due west', '10 min']], '|c|c|c|')))

# SQ17 高爾夫球
e17, n17 = 180 * math.sin(math.radians(25)), 180 * math.cos(math.radians(25))
R_17, b_17 = polar(e17, n17 - 150)
k17 = 0.016
P17 = {'T': (0, 0, 'below'), 'B': (0, 150 * k17, 'left'), 'H': (e17 * k17, n17 * k17, 'right')}
Q.append(SQ(2, r'在高爾夫球場上，球洞 H 位於發球台 T 的 180 m N25°E 處。一名球手第一桿把球打到 T 正北 150 m 的 B 點，如圖 1 所示（不按比例）。',
            r"On a golf course, the hole H is 180 m N25°E of the tee T. A golfer's first shot sends the ball to point B, 150 m due north of T, as shown in Figure 1 (not to scale).",
            [P(2, 3, r'求球洞 H 在 T 以東及以北多遠。', r'Find how far the hole H is east and north of T.',
               r'以東 $180\sin25°=%s$ m %s\\ 以北 $180\cos25°=%s$ m %s' % (g(e17), Q1, g(n17), Q1), r'East: $180\sin25°=%s$ m %s\\ North: $180\cos25°=%s$ m %s' % (g(e17), Q1, g(n17), Q1), '1+1'),
             P(3, 4, r'求球由 B 到 H 所需的位移（大小及方向）。', r'Find the displacement needed for the ball to go from B to H (magnitude and direction).',
               r'向東 %s m，向北 $%s-150=%s$ m %s\\ 大小 $=%s$ m %s\\ 方向 %s %s' % (g(e17), g(n17), g(n17 - 150), QM, g(R_17), QA, bear(b_17)[0], QA),
               r'East %s m, north $%s-150=%s$ m %s\\ Magnitude $=%s$ m %s\\ Direction %s %s' % (g(e17), g(n17), g(n17 - 150), QM, g(R_17), QA, bear(b_17)[1], QA), '1M+1A+1A'),
             P(1, 2, r'球手的朋友建議他第二桿仍向 N25°E 方向打。解釋為何這建議不正確。', r"The golfer's friend suggests that he should hit the second shot in the direction N25°E again. Explain why this suggestion is incorrect.",
               r'N25°E 是由 T 到 H 的方向；球現在在 B，由 B 到 H 的方向是 %s，所以要向這方向打。 %s' % (bear(b_17)[0], Q1),
               r'N25°E is the direction from T to H; the ball is now at B, and the direction from B to H is %s, so the shot must be in that direction. %s' % (bear(b_17)[1], Q1), '1')],
            fig=pathfig(P17, ['T', 'B'], [('T', 'B', '150 m', False), ('T', 'H', '180 m', True)], dashed=[('T', 'H')],
                        extra=arcd(0, 0, 90, 65, 1.3, '25°', 0.01, 0.3), Npos=(2.4, 0.3)), cap=F1))


# SQ18 泳池
def pool_fig():
    W, H = 25 * 0.18, 10 * 0.18
    b = r'\fill[gray!12] (0,0) rectangle (%.3f,%.3f); \draw (0,0) rectangle (%.3f,%.3f);' % (W, H, W, H)
    b += ray(0, 0, W, 0) + ray(W, 0, W, H)
    b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (W, H)
    b += pt(0, 0, 'A', 'below left') + pt(W, 0, 'B', 'below right') + pt(W, H, 'C', 'above right') + pt(0, H, 'D', 'above left')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,-0.55) -- (%.3f,-0.55) node[midway,below] {25 m};' % W
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,0) -- (%.3f,%.3f) node[midway,right] {10 m};' % (W + 0.6, W + 0.6, H)
    return T(b)


R_18 = math.hypot(25, 10); a_18 = math.degrees(math.atan(10 / 25))
Q.append(SQ(1, r'圖 1 顯示一個長方形泳池 ABCD，長 25 m、闊 10 m。一名救生員由 A 沿池邊走到 B，再走到 C。',
            r'Figure 1 shows a rectangular swimming pool ABCD, 25 m long and 10 m wide. A lifeguard walks along the edge of the pool from A to B and then to C.',
            [P(1, 2, r'求救生員走過的距離。', r'Find the distance walked by the lifeguard.', r'$25+10=35$ m %s' % Q1, r'$25+10=35$ m %s' % Q1, '1'),
             P(2, 3, r'求救生員由 A 至 C 的位移的大小。', r"Find the magnitude of the lifeguard's displacement from A to C.",
               r'$AC=\sqrt{25^2+10^2}$ %s\\ $=%s$ m %s' % (QM, g(R_18), QA), r'$AC=\sqrt{25^2+10^2}$ %s\\ $=%s$ m %s' % (QM, g(R_18), QA), '1M+1A'),
             P(2, 3, r'求位移 AC 與池邊 AB 所成的角。', r'Find the angle between the displacement AC and the side AB.',
               r'$\tan\theta=\dfrac{10}{25}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a_18), QA), r'$\tan\theta=\dfrac{10}{25}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a_18), QA), '1M+1A')],
            fig=pool_fig(), cap=F1))

# SQ19 正六邊形步道
AC19 = 12 * math.sqrt(3)
Q.append(SQ(2, r'圖 1 顯示公園內一條正六邊形的步道 ABCDEF，每邊長 12 m。一名長者由 A 出發，沿 A $\to$ B $\to$ C $\to$ D $\to$ E $\to$ F $\to$ A 方向散步。',
            r'Figure 1 shows a walkway in a park in the shape of a regular hexagon ABCDEF, each side 12 m long. An elderly man starts at A and walks in the direction A $\to$ B $\to$ C $\to$ D $\to$ E $\to$ F $\to$ A.',
            [P(2, 3, r'求他到達 C 時的位移的大小（相對 A）。', r'Find the magnitude of his displacement (from A) when he reaches C.',
               r'$\angle ABC=120°$，$AC=2\times12\sin60°$ %s\\ $=%s$ m %s' % (QM, g(AC19), QA), r'$\angle ABC=120°$, $AC=2\times12\sin60°$ %s\\ $=%s$ m %s' % (QM, g(AC19), QA), '1M+1A'),
             P(1, 2, r'求他到達 D 時的位移的大小。', r'Find the magnitude of his displacement when he reaches D.',
               r'AD 是對角線 $=2\times12=24$ m %s' % Q1, r'AD is the long diagonal $=2\times12=24$ m %s' % Q1, '1'),
             P(2, 3, r'在走一圈的過程中，他在哪一點的位移最大？他回到 A 時的位移是多少？', r'During one round, at which point is his displacement the greatest? What is his displacement when he returns to A?',
               r'在 D（與 A 相對的頂點） %s\\ 回到 A 時位移為 0 %s' % (Q1, Q1), r'At D (the vertex opposite A) %s\\ Zero when he returns to A %s' % (Q1, Q1), '1+1'),
             P(1, 2, r'求他到達 E 時走過的距離。', r'Find the distance he has walked when he reaches E.', r'$4\times12=48$ m %s' % Q1, r'$4\times12=48$ m %s' % Q1, '1')],
            fig=hexfig('ABCDEF', [0, 1, 2, 3, 4, 5, 0]), cap=F1))

# SQ20 數據記錄器的位置數據
G20 = [(0, 0, 0), (30, 150, 0), (60, 150, 120), (90, 60, 240)]
D20 = sum(math.hypot(b[1] - a[1], b[2] - a[2]) for a, b in zip(G20, G20[1:]))
R_20, b_20 = polar(60, 240)
Q.append(SQ(3, r'一名學生帶着 GPS 數據記錄器在運動場上步行。以出發點為原點，向東為 $+x$、向北為 $+y$，下表列出不同時刻他的位置。假設他在每兩個記錄時刻之間都沿直線行走。',
            r'A student walks on a sports ground carrying a GPS data logger. Taking the starting point as the origin, with east as $+x$ and north as $+y$, the table shows his positions at different times. Assume he walks in a straight line between successive readings.',
            [P(3, 4, r'求由 $t=0$ 至 $t=90$ s 學生的位移（大小及方向）。', r'Find the displacement of the student from $t=0$ to $t=90$ s (magnitude and direction).',
               r'$\Delta x=60$ m，$\Delta y=240$ m %s\\ 大小 $=\sqrt{60^2+240^2}=%s$ m %s\\ $\tan\theta=\dfrac{60}{240}$，方向 %s %s' % (QM, g(R_20), QA, bear(b_20)[0], QA),
               r'$\Delta x=60$ m, $\Delta y=240$ m %s\\ Magnitude $=\sqrt{60^2+240^2}=%s$ m %s\\ $\tan\theta=\dfrac{60}{240}$, direction %s %s' % (QM, g(R_20), QA, bear(b_20)[1], QA), '1M+1A+1A'),
             P(1, 2, r'求這 90 s 內的平均速度的量值。', r'Find the magnitude of the average velocity over these 90 s.',
               r'$\dfrac{%s}{90}=%s$ m s$^{-1}$ %s' % (g(R_20), g(R_20 / 90), Q1), r'$\dfrac{%s}{90}=%s$ m s$^{-1}$ %s' % (g(R_20), g(R_20 / 90), Q1), '1'),
             P(2, 3, r'求學生走過的總距離及平均速率。', r'Find the total distance walked and the average speed of the student.',
               r'距離 $=150+120+\sqrt{90^2+120^2}=%s$ m %s\\ 平均速率 $=\dfrac{%s}{90}=%s$ m s$^{-1}$ %s' % (g(D20), Q1, g(D20), g(D20 / 90), Q1),
               r'Distance $=150+120+\sqrt{90^2+120^2}=%s$ m %s\\ Average speed $=\dfrac{%s}{90}=%s$ m s$^{-1}$ %s' % (g(D20), Q1, g(D20), g(D20 / 90), Q1), '1+1'),
             P(1, 2, r'實際上學生走過的距離可能比 (c) 的答案大。解釋原因。', r'In fact the distance walked may be larger than the answer to (c). Explain why.',
               r'在兩個記錄時刻之間他未必沿直線行走（可能轉彎或來回），直線是兩點之間最短的路徑。 %s' % Q1,
               r'He may not walk in a straight line between readings (he may turn or go back and forth), and a straight line is the shortest path between two points. %s' % Q1, '1')],
            fig=tab([[r'$t$ / s', '0', '30', '60', '90'], [r'$x$ / m', '0', '150', '150', '60'], [r'$y$ / m', '0', '0', '120', '240']], '|c|c|c|c|c|')))


# SQ21 分針
def clock_fig():
    R = 1.4
    b = r'\draw[thick] (0,0) circle (%.2f);' % R
    for i in range(12):
        a = math.radians(90 - 30 * i)
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (R * math.cos(a), R * math.sin(a), 0.9 * R * math.cos(a), 0.9 * R * math.sin(a))
    for n, a in ((12, 90), (3, 0), (6, -90), (9, 180)):
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%d};' % (1.2 * R * math.cos(math.radians(a)), 1.2 * R * math.sin(math.radians(a)), n)
    L = 0.8 * R
    b += r'\draw[line width=1.6pt] (0,0) -- (0,%.3f);' % L
    b += r'\draw[line width=1.2pt,dashed] (0,0) -- (%.3f,0);' % L
    b += r'\fill (0,0) circle (2pt);'
    b += r'\fill (0,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (0,%.3f) {X};' % (L, L)
    b += r'\fill (%.3f,0) circle (1.6pt); \node[below,inner sep=3pt] at (%.3f,0) {Y};' % (L, L)
    return T(b)


R_21 = 15 * math.sqrt(2)
Q.append(SQ(2, r'一個掛鐘的分針長 15 cm。圖 1 中分針的尖端由指着「12」的位置 X 轉到指着「3」的位置 Y（虛線），需時 15 分鐘。',
            r'The minute hand of a wall clock is 15 cm long. In Figure 1, the tip of the minute hand moves from position X (pointing at "12") to position Y (pointing at "3", dashed), taking 15 minutes.',
            [P(2, 3, r'求分針尖端由 X 至 Y 的位移的大小。', r'Find the magnitude of the displacement of the tip from X to Y.',
               r'$XY=\sqrt{15^2+15^2}$ %s\\ $=%s$ cm %s' % (QM, g(R_21), QA), r'$XY=\sqrt{15^2+15^2}$ %s\\ $=%s$ cm %s' % (QM, g(R_21), QA), '1M+1A'),
             P(2, 3, r'求這 15 分鐘內分針尖端的平均速度的量值（以 cm s$^{-1}$ 表示）。', r'Find the magnitude of the average velocity of the tip in these 15 minutes, in cm s$^{-1}$.',
               r'$v=\dfrac{%s}{15\times60}$ %s\\ $=%s$ cm s$^{-1}$ %s' % (g(R_21), QM, g(R_21 / 900), QA), r'$v=\dfrac{%s}{15\times60}$ %s\\ $=%s$ cm s$^{-1}$ %s' % (g(R_21), QM, g(R_21 / 900), QA), '1M+1A'),
             P(2, 3, r'小明說：「分針尖端一直在移動，所以它在 60 分鐘內的平均速度不可能是零。」你是否同意？解釋你的答案。', r'A student says, "The tip of the minute hand keeps moving, so its average velocity over 60 minutes cannot be zero." Do you agree? Explain your answer.',
               r'不同意。 %s\\ 60 分鐘後尖端回到原來位置，位移為零，所以平均速度為零（平均速率則不是零）。 %s' % (Q1, Q1),
               r'No. %s\\ After 60 minutes the tip returns to its original position, so the displacement is zero and the average velocity is zero (the average speed is not zero). %s' % (Q1, Q1), '1+1')],
            fig=clock_fig(), cap=F1))

# SQ22 信鴿 3.6 km W、1.5 km S
R_22, b_22 = polar(-3.6, -1.5)
k22 = 0.9
P22 = {'O': (0, 0, 'above right'), 'A': (-3.6 * k22, 0, 'above left'), 'B': (-3.6 * k22, -1.5 * k22, 'below left')}
Q.append(SQ(1, r'一隻信鴿由鴿舍 O 向西飛 3.6 km 到達 A，再向南飛 1.5 km 到達 B，如圖 1 所示。',
            r'A homing pigeon flies 3.6 km due west from its loft O to A, and then 1.5 km due south to B, as shown in Figure 1.',
            [P(1, 2, r'求信鴿飛行的距離。', r'Find the distance flown by the pigeon.', r'$3.6+1.5=5.1$ km %s' % Q1, r'$3.6+1.5=5.1$ km %s' % Q1, '1'),
             P(2, 3, r'求信鴿由 O 至 B 的位移的大小。', r"Find the magnitude of the pigeon's displacement from O to B.",
               r'$OB=\sqrt{3.6^2+1.5^2}$ %s\\ $=%s$ km %s' % (QM, g(R_22), QA), r'$OB=\sqrt{3.6^2+1.5^2}$ %s\\ $=%s$ km %s' % (QM, g(R_22), QA), '1M+1A'),
             P(2, 3, r'求這位移的方向。', r'Find the direction of this displacement.',
               r'$\tan\theta=\dfrac{3.6}{1.5}$ %s\\ 方向 %s %s' % (QM, bear(b_22)[0], QA), r'$\tan\theta=\dfrac{3.6}{1.5}$ %s\\ Direction %s %s' % (QM, bear(b_22)[1], QA), '1M+1A')],
            fig=pathfig(P22, ['O', 'A', 'B'], [('O', 'A', '3.6 km', True), ('A', 'B', '1.5 km', True)], Npos=(0.7, -1.3)), cap=F1))


# SQ23 桌球檯
def table_fig():
    k = 2.0
    W, H = 2.4 * k, 1.2 * k
    b = r'\draw[line width=1.4pt] (0,0) rectangle (%.2f,%.2f);' % (W, H)
    Pp, Qp, Rp = (0.40 * k, 0.30 * k), (1.60 * k, 1.20 * k), (2.20 * k, 0.50 * k)
    b += ray(*Pp, *Qp) + ray(*Qp, *Rp)
    b += pt(*Pp, 'P', 'below left') + pt(*Qp, 'Q', 'above') + pt(*Rp, 'R', 'below right')
    b += r'\node[below left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[-{Stealth[length=2mm]}] (0,-0.5) -- (1.0,-0.5) node[right] {$x$}; \draw[-{Stealth[length=2mm]}] (-0.5,0) -- (-0.5,1.0) node[above] {$y$};'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,%.2f) -- (%.2f,%.2f) node[midway,above] {2.4 m};' % (H + 0.4, W, H + 0.4)
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,right] {1.2 m};' % (W + 0.4, W + 0.4, H)
    return T(b)


PQ23 = math.hypot(1.2, 0.9); QR23 = math.hypot(0.6, 0.7); PR23 = math.hypot(1.8, 0.2)
Q.append(SQ(2, r'圖 1 顯示一張桌球檯的俯視圖。以角落 O 為原點，一個球由 P $(0.40\text{ m}, 0.30\text{ m})$ 出發，撞到檯邊上的 Q $(1.60\text{ m}, 1.20\text{ m})$ 後反彈，最後停在 R $(2.20\text{ m}, 0.50\text{ m})$。球由 P 到 R 共需 2.0 s。',
            r'Figure 1 shows the top view of a pool table. Taking corner O as the origin, a ball starts at P $(0.40\text{ m}, 0.30\text{ m})$, hits the cushion at Q $(1.60\text{ m}, 1.20\text{ m})$, rebounds and finally stops at R $(2.20\text{ m}, 0.50\text{ m})$. The ball takes 2.0 s from P to R.',
            [P(2, 3, r'求球走過的距離。', r'Find the distance travelled by the ball.',
               r'$PQ=\sqrt{1.2^2+0.9^2}=%s$ m，$QR=\sqrt{0.6^2+0.7^2}=%s$ m %s\\ 距離 $=%s$ m %s' % (g(PQ23), g(QR23), QM, g(PQ23 + QR23), QA),
               r'$PQ=\sqrt{1.2^2+0.9^2}=%s$ m, $QR=\sqrt{0.6^2+0.7^2}=%s$ m %s\\ Distance $=%s$ m %s' % (g(PQ23), g(QR23), QM, g(PQ23 + QR23), QA), '1M+1A'),
             P(2, 3, r'求球由 P 至 R 的位移的大小。', r'Find the magnitude of the displacement of the ball from P to R.',
               r'$\Delta x=1.80$ m，$\Delta y=0.20$ m %s\\ $PR=%s$ m %s' % (QM, g(PR23), QA), r'$\Delta x=1.80$ m, $\Delta y=0.20$ m %s\\ $PR=%s$ m %s' % (QM, g(PR23), QA), '1M+1A'),
             P(2, 3, r'求球的平均速率和平均速度的量值。', r'Find the average speed and the magnitude of the average velocity of the ball.',
               r'平均速率 $=\dfrac{%s}{2.0}=%s$ m s$^{-1}$ %s\\ 平均速度 $=\dfrac{%s}{2.0}=%s$ m s$^{-1}$ %s' % (g(PQ23 + QR23), g((PQ23 + QR23) / 2), Q1, g(PR23), g(PR23 / 2), Q1),
               r'Average speed $=\dfrac{%s}{2.0}=%s$ m s$^{-1}$ %s\\ Average velocity $=\dfrac{%s}{2.0}=%s$ m s$^{-1}$ %s' % (g(PQ23 + QR23), g((PQ23 + QR23) / 2), Q1, g(PR23), g(PR23 / 2), Q1), '1+1')],
            fig=table_fig(), cap=F1))

# SQ24 糾正學生的錯誤
R_24, b_24 = polar(4.5, 2.0)
Q.append(SQ(3, r'一名學生向北走 2.0 km，再向東走 4.5 km。他的同學寫道：「他的位移是 6.5 km，方向是東北（N45°E）。」',
            r'A student walks 2.0 km due north and then 4.5 km due east. His classmate writes: "His displacement is 6.5 km, in the north-east direction (N45°E)."',
            [P(2, 3, r'指出同學的答案中的兩個錯誤。', r"Point out two mistakes in the classmate's answer.",
               r'把兩段位移的大小直接相加（位移是向量，不能直接相加）。 %s\\ 以為方向是 45°；只有兩段的大小相等時才是 N45°E。 %s' % (Q1, Q1),
               r'The magnitudes were simply added (displacements are vectors and cannot be added directly). %s\\ The direction was assumed to be 45°; N45°E is only correct when the two parts are equal. %s' % (Q1, Q1), '1+1'),
             P(3, 4, r'求學生的正確位移（大小及方向）。', r'Find the correct displacement of the student (magnitude and direction).',
               r'大小 $=\sqrt{2.0^2+4.5^2}$ %s\\ $=%s$ km %s\\ $\tan\theta=\dfrac{4.5}{2.0}$，方向 %s %s' % (QM, g(R_24), QA, bear(b_24)[0], QA),
               r'Magnitude $=\sqrt{2.0^2+4.5^2}$ %s\\ $=%s$ km %s\\ $\tan\theta=\dfrac{4.5}{2.0}$, direction %s %s' % (QM, g(R_24), QA, bear(b_24)[1], QA), '1M+1A+1A'),
             P(1, 2, r'在甚麼情況下，兩段 2.0 km 和 4.5 km 的位移的合位移才會是 6.5 km？', r'Under what condition would the resultant of displacements of 2.0 km and 4.5 km be 6.5 km?',
               r'兩段位移的方向相同（沿同一直線向同一方向）。 %s' % Q1, r'When the two displacements are in the same direction (along the same straight line). %s' % Q1, '1')]))

# SQ25 小艇 2.0 km S30°E 然後 1.2 km E
e25, n25 = vec([(2.0, 150), (1.2, 90)])
R_25, b_25 = polar(e25, n25)
k25 = 1.2
A25 = (2.0 * math.sin(math.radians(150)) * k25, 2.0 * math.cos(math.radians(150)) * k25)
P25 = {'O': (0, 0, 'above'), 'A': (A25[0], A25[1], 'below left'), 'B': (A25[0] + 1.2 * k25, A25[1], 'below right')}
Q.append(SQ(2, r'一艘小艇由碼頭 O 用 10 分鐘航行 2.0 km S30°E 到達 A，再用 6.0 分鐘向正東航行 1.2 km 到達 B，如圖 1 所示。',
            r'A boat sails 2.0 km S30°E from pier O to A in 10 minutes, and then 1.2 km due east to B in 6.0 minutes, as shown in Figure 1.',
            [P(2, 3, r'求 A 在 O 以南及以東多遠。', r'Find how far A is south and east of O.',
               r'以南 $2.0\cos30°=%s$ km %s\\ 以東 $2.0\sin30°=1.00$ km %s' % (g(-n25), Q1, Q1), r'South: $2.0\cos30°=%s$ km %s\\ East: $2.0\sin30°=1.00$ km %s' % (g(-n25), Q1, Q1), '1+1'),
             P(3, 4, r'求小艇由 O 至 B 的位移（大小及方向）。', r'Find the displacement of the boat from O to B (magnitude and direction).',
               r'向東 $1.00+1.2=2.20$ km，向南 %s km %s\\ 大小 $=\sqrt{2.20^2+%s^2}=%s$ km %s\\ 方向 %s %s' % (g(-n25), QM, g(-n25), g(R_25), QA, bear(b_25)[0], QA),
               r'East $1.00+1.2=2.20$ km, south %s km %s\\ Magnitude $=\sqrt{2.20^2+%s^2}=%s$ km %s\\ Direction %s %s' % (g(-n25), QM, g(-n25), g(R_25), QA, bear(b_25)[1], QA), '1M+1A+1A'),
             P(2, 3, r'求小艇的平均速度的量值（以 km h$^{-1}$ 表示）。', r'Find the magnitude of the average velocity of the boat in km h$^{-1}$.',
               r'$v=\dfrac{%s}{16/60}$ %s\\ $=%s$ km h$^{-1}$ %s' % (g(R_25), QM, g(R_25 / (16 / 60)), QA), r'$v=\dfrac{%s}{16/60}$ %s\\ $=%s$ km h$^{-1}$ %s' % (g(R_25), QM, g(R_25 / (16 / 60)), QA), '1M+1A')],
            fig=pathfig(P25, ['O', 'A', 'B'], [('O', 'A', '2.0 km', False), ('A', 'B', '1.2 km', True)], extra=arcd(0, 0, 270, 300, 0.9, '30°', 1.35), Npos=(-1.2, -1.2)), cap=F1))

# SQ26 升降機及走廊
a_26 = math.degrees(math.atan(24 / 18))
Q.append(SQ(1, r'一名清潔工人乘升降機由大廈地面上升 24 m，出了升降機後在走廊上水平向東走 18 m。',
            r'A cleaner takes a lift up 24 m from the ground floor of a building, and after leaving the lift walks 18 m horizontally due east along a corridor.',
            [P(2, 3, r'求工人的位移的大小。', r"Find the magnitude of the cleaner's displacement.",
               r'$s=\sqrt{24^2+18^2}$ %s\\ $=30$ m %s' % (QM, QA), r'$s=\sqrt{24^2+18^2}$ %s\\ $=30$ m %s' % (QM, QA), '1M+1A'),
             P(2, 3, r'求這位移與水平面所成的角。', r'Find the angle between this displacement and the horizontal.',
               r'$\tan\theta=\dfrac{24}{18}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a_26), QA), r'$\tan\theta=\dfrac{24}{18}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a_26), QA), '1M+1A'),
             P(1, 2, r'求工人走過（包括乘升降機）的總距離。', r'Find the total distance travelled by the cleaner (including the lift ride).', r'$24+18=42$ m %s' % Q1, r'$24+18=42$ m %s' % Q1, '1')]))

# SQ27 尋寶指示
e27, n27 = vec([(30, 60), (40, 180)])
R_27, b_27 = polar(e27, n27)
Q.append(SQ(2, r'一張尋寶指示寫着：「由水井 W 出發，先走 30 m N60°E，再向正南走 40 m，寶物就在那裏。」',
            r'A treasure-hunt clue says: "Start at the well W, walk 30 m N60°E and then 40 m due south. The treasure is there."',
            [P(2, 3, r'求第一段位移向東及向北的分量。', r'Find the eastward and northward components of the first displacement.',
               r'向東 $30\sin60°=%s$ m %s\\ 向北 $30\cos60°=15.0$ m %s' % (g(e27), Q1, Q1), r'East: $30\sin60°=%s$ m %s\\ North: $30\cos60°=15.0$ m %s' % (g(e27), Q1, Q1), '1+1'),
             P(3, 4, r'求寶物相對水井的位移（大小及方向）。', r'Find the displacement of the treasure from the well (magnitude and direction).',
               r'向東 %s m，向南 $40-15=25$ m %s\\ 大小 $=\sqrt{%s^2+25^2}=%s$ m %s\\ 方向 %s %s' % (g(e27), QM, g(e27), g(R_27), QA, bear(b_27)[0], QA),
               r'East %s m, south $40-15=25$ m %s\\ Magnitude $=\sqrt{%s^2+25^2}=%s$ m %s\\ Direction %s %s' % (g(e27), QM, g(e27), g(R_27), QA, bear(b_27)[1], QA), '1M+1A+1A'),
             P(2, 3, r'若要在一張闊 20 cm 的紙上用比例圖求這答案，建議一個合適的比例，並寫出合位移在圖上的長度。', r'To find this answer by a scale drawing on a sheet of paper 20 cm wide, suggest a suitable scale and state the length of the resultant on the drawing.',
               r'例如 1 cm : 5 m（最長的 40 m 畫成 8 cm，放得進紙內） %s\\ 合位移長 $\dfrac{%s}{5}=%s$ cm %s' % (Q1, g(R_27), g(R_27 / 5), Q1),
               r'e.g. 1 cm : 5 m (the longest, 40 m, is 8 cm and fits on the paper) %s\\ Resultant length $=\dfrac{%s}{5}=%s$ cm %s' % (Q1, g(R_27), g(R_27 / 5), Q1), '1+1')]))


# SQ28 擴展方形搜索
def spiral_fig():
    pts = {'O': (0, 0, 'below left'), 'A': (2, 0, 'below right'), 'B': (2, 2, 'above right'), 'C': (-2, 2, 'above left'), 'D': (-2, -2, 'below left'), 'F': (4, -2, 'below right')}
    return gridfig(5, 3, 0.45, pts, ['O', 'A', 'B', 'C', 'D', 'F'], nx0=-3, ny0=-3, Npos=(5 * 0.45 + 0.55, 3 * 0.45 - 0.9))


R_28, b_28 = polar(200, -100)
Q.append(SQ(3, r'一部搜救航拍機由 O 點出發，在同一高度依次飛行：100 m 正東、100 m 正北、200 m 正西、200 m 正南、300 m 正東，到達 F 點，如圖 1 所示（每一小格代表 50 m）。航拍機的速率保持 8.0 m s$^{-1}$。',
            r'A search-and-rescue drone starts at point O and flies at constant height: 100 m due east, 100 m due north, 200 m due west, 200 m due south and 300 m due east, reaching point F, as shown in Figure 1 (each small square represents 50 m). The drone keeps a speed of 8.0 m s$^{-1}$.',
            [P(2, 3, r'F 在 O 以東及以南多遠？', r'How far east and south of O is F?',
               r'以東 $100-200+300=200$ m %s\\ 以南 $200-100=100$ m %s' % (Q1, Q1), r'East: $100-200+300=200$ m %s\\ South: $200-100=100$ m %s' % (Q1, Q1), '1+1'),
             P(3, 4, r'求航拍機由 O 至 F 的位移（大小及方向）。', r'Find the displacement of the drone from O to F (magnitude and direction).',
               r'大小 $=\sqrt{200^2+100^2}$ %s\\ $=%s$ m %s\\ 方向 %s %s' % (QM, g(R_28), QA, bear(b_28)[0], QA),
               r'Magnitude $=\sqrt{200^2+100^2}$ %s\\ $=%s$ m %s\\ Direction %s %s' % (QM, g(R_28), QA, bear(b_28)[1], QA), '1M+1A+1A'),
             P(2, 3, r'航拍機由 F 沿直線飛回 O 需時多少？這比原路飛回少用多少時間？', r'How long does the drone take to fly straight back from F to O? How much time does this save compared with flying back along the original route?',
               r'直飛 $t=\dfrac{%s}{8.0}=%s$ s %s\\ 原路 $\dfrac{900}{8.0}=112.5$ s，少用 $%s$ s %s' % (g(R_28), g(R_28 / 8), Q1, g(112.5 - R_28 / 8), Q1),
               r'Straight: $t=\dfrac{%s}{8.0}=%s$ s %s\\ Original route $\dfrac{900}{8.0}=112.5$ s, saving $%s$ s %s' % (g(R_28), g(R_28 / 8), Q1, g(112.5 - R_28 / 8), Q1), '1+1')],
            fig=spiral_fig(), cap=F1))

# SQ29 比例圖結果與計算比較
e29, n29 = vec([(4.0, 90), (3.0, 45)])
R_29, b_29 = polar(e29, n29)
Q.append(SQ(2, r'一名學生先向正東走 4.0 km，再向 N45°E 方向走 3.0 km。他用比例 1 cm : 0.5 km 作比例圖，量得合位移的長度是 12.9 cm，方向是 N71°E。',
            r'A student walks 4.0 km due east and then 3.0 km in the direction N45°E. He makes a scale drawing with a scale of 1 cm : 0.5 km and measures the resultant to be 12.9 cm long in the direction N71°E.',
            [P(1, 2, r'由比例圖求合位移的大小。', r'Find the magnitude of the resultant displacement from the scale drawing.',
               r'$12.9\times0.5=6.45$ km %s' % Q1, r'$12.9\times0.5=6.45$ km %s' % Q1, '1'),
             P(3, 4, r'用計算求合位移（大小及方向）。', r'Find the resultant displacement (magnitude and direction) by calculation.',
               r'向東 $4.0+3.0\sin45°=%s$ km，向北 $3.0\cos45°=%s$ km %s\\ 大小 $=%s$ km %s\\ 方向 %s %s' % (g(e29), g(n29), QM, g(R_29), QA, bear(b_29)[0], QA),
               r'East $4.0+3.0\sin45°=%s$ km, north $3.0\cos45°=%s$ km %s\\ Magnitude $=%s$ km %s\\ Direction %s %s' % (g(e29), g(n29), QM, g(R_29), QA, bear(b_29)[1], QA), '1M+1A+1A'),
             P(2, 3, r'寫出一個方法，使比例圖的結果更準確。', r'Suggest one way to make the result of the scale drawing more accurate.',
               r'用較大的比例（例如 1 cm : 0.25 km），令線段較長，量度的百分誤差較小； %s\\ 或用削尖的鉛筆畫幼線、量角器的中心準確對正等。 %s' % (Q1, Q1),
               r'Use a larger scale (e.g. 1 cm : 0.25 km) so the lines are longer and the percentage error in measuring is smaller; %s\\ or draw thin lines with a sharp pencil and place the protractor centre accurately, etc. %s' % (Q1, Q1), '1+1')]))

# SQ30 船 9.6 km E 然後 2.8 km S
R_30, b_30 = polar(9.6, -2.8)
Q.append(SQ(1, r'一艘貨船用 0.80 小時先向東航行 9.6 km，再向南航行 2.8 km。',
            r'A cargo ship takes 0.80 hours to sail 9.6 km due east and then 2.8 km due south.',
            [P(2, 3, r'求貨船的位移的大小。', r"Find the magnitude of the ship's displacement.",
               r'$s=\sqrt{9.6^2+2.8^2}$ %s\\ $=%s$ km %s' % (QM, g(R_30), QA), r'$s=\sqrt{9.6^2+2.8^2}$ %s\\ $=%s$ km %s' % (QM, g(R_30), QA), '1M+1A'),
             P(2, 3, r'求這位移的方向。', r'Find the direction of this displacement.',
               r'$\tan\theta=\dfrac{9.6}{2.8}$ %s\\ 方向 %s %s' % (QM, bear(b_30)[0], QA), r'$\tan\theta=\dfrac{9.6}{2.8}$ %s\\ Direction %s %s' % (QM, bear(b_30)[1], QA), '1M+1A'),
             P(1, 2, r'求貨船的平均速率（以 km h$^{-1}$ 表示）。', r'Find the average speed of the ship in km h$^{-1}$.',
               r'$\dfrac{9.6+2.8}{0.80}=%s$ km h$^{-1}$ %s' % (g(12.4 / 0.8), Q1), r'$\dfrac{9.6+2.8}{0.80}=%s$ km h$^{-1}$ %s' % (g(12.4 / 0.8), Q1), '1')]))

# ======================================================================
#  S 短計算（20 題）
# ======================================================================
def two(zh_a, en_a, zh_b, en_b):
    return zh_a + r'\\ ' + zh_b, en_a + r'\\ ' + en_b


# S1
r = math.hypot(45, 28)
Q.append(S(1, 2, 3, r'一名攀石者在攀石牆上向上攀了 4.5 m，同時向右橫移了 2.8 m。求他的位移的大小。',
           r'A climber on a climbing wall moves 4.5 m upwards and at the same time 2.8 m sideways to the right. Find the magnitude of his displacement.',
           r'$s=\sqrt{4.5^2+2.8^2}$ %s\\ $=%s$ m %s' % (QM, g(r / 10), QA), r'$s=\sqrt{4.5^2+2.8^2}$ %s\\ $=%s$ m %s' % (QM, g(r / 10), QA)))

# S2
b = polar(-1.8, 2.6)[1]
Q.append(S(1, 2, 3, r'一隻海鷗先向北飛 2.6 km，再向西飛 1.8 km。求它的位移的方向（以羅盤方位表示）。',
           r'A seagull flies 2.6 km due north and then 1.8 km due west. Find the direction of its displacement as a compass bearing.',
           r'$\tan\theta=\dfrac{1.8}{2.6}$ %s\\ $\theta=%s°$，方向 %s %s' % (QM, ang(360 - b), bear(b)[0], QA), r'$\tan\theta=\dfrac{1.8}{2.6}$ %s\\ $\theta=%s°$, direction %s %s' % (QM, ang(360 - b), bear(b)[1], QA)))

# S3
e = 2.5 * math.sin(math.radians(35)); s_ = 2.5 * math.cos(math.radians(35))
Q.append(S(1, 2, 3, r'一名跑手相對起點的位移是 2.5 km S35°E。求他在起點以南及以東多遠。',
           r'The displacement of a runner from the start is 2.5 km S35°E. Find how far south and east of the start he is.',
           r'以南 $2.5\cos35°=%s$ km %s\\ 以東 $2.5\sin35°=%s$ km %s' % (g(s_), Q1, g(e), Q1), r'South: $2.5\cos35°=%s$ km %s\\ East: $2.5\sin35°=%s$ km %s' % (g(s_), Q1, g(e), Q1)))

# S4
R = math.hypot(360, 150)
Q.append(S(2, 3, 4, r'一名學生用 3.0 分鐘向東走 360 m，再用 1.5 分鐘向南走 150 m。求他整段時間的平均速度的量值。',
           r'A student walks 360 m due east in 3.0 minutes and then 150 m due south in 1.5 minutes. Find the magnitude of his average velocity for the whole time.',
           r'位移 $=\sqrt{360^2+150^2}=%s$ m %s\\ 時間 $=4.5\times60=270$ s %s\\ $v=\dfrac{%s}{270}=%s$ m s$^{-1}$ %s' % (g(R), QM, QM, g(R), g(R / 270), QA),
           r'Displacement $=\sqrt{360^2+150^2}=%s$ m %s\\ Time $=4.5\times60=270$ s %s\\ $v=\dfrac{%s}{270}=%s$ m s$^{-1}$ %s' % (g(R), QM, QM, g(R), g(R / 270), QA)))

# S5
d = math.sqrt(2.9 ** 2 - 2.0 ** 2)
Q.append(S(2, 2, 3, r'一艘小艇先向西划 2.0 km，再向北划一段距離。這時小艇與出發點相距 2.9 km。求小艇向北划了多遠。',
           r'A boat is rowed 2.0 km due west and then some distance due north. It is then 2.9 km from its starting point. Find how far it was rowed north.',
           r'$2.9^2=2.0^2+d^2$ %s\\ $d=%s$ km %s' % (QM, g(d), QA), r'$2.9^2=2.0^2+d^2$ %s\\ $d=%s$ km %s' % (QM, g(d), QA)))

# S6
Q.append(S(1, 2, 3, r'在一幅比例圖中，比例是 1 cm : 25 m。(i) 一段 160 m 的位移應畫成多長？(ii) 合位移量得長 9.2 cm，代表多大的位移？',
           r'A scale drawing uses a scale of 1 cm : 25 m. (i) How long should a displacement of 160 m be drawn? (ii) The resultant measures 9.2 cm. What displacement does it represent?',
           r'(i) $\dfrac{160}{25}=6.4$ cm %s\\ (ii) $9.2\times25=230$ m %s' % (Q1, Q1), r'(i) $\dfrac{160}{25}=6.4$ cm %s\\ (ii) $9.2\times25=230$ m %s' % (Q1, Q1)))

# S7
c7 = 2 * 12 * math.sin(math.radians(45))
Q.append(S(2, 2, 3, r'一個摩天輪的半徑是 12 m。一個車廂由最高點隨摩天輪轉了 90°。求車廂的位移的大小。',
           r'An observation wheel has a radius of 12 m. A capsule turns through 90° with the wheel from the top. Find the magnitude of the displacement of the capsule.',
           r'兩個位置與軸心成 90°：$s=\sqrt{12^2+12^2}$ %s\\ $=%s$ m %s' % (QM, g(c7), QA), r'The two positions make 90° at the axle: $s=\sqrt{12^2+12^2}$ %s\\ $=%s$ m %s' % (QM, g(c7), QA)))

# S8
dx, dy = 2.5 - (-1.5), -3.0 - 0.6
R8, b8 = polar(dx, dy)
Q.append(S(2, 3, 4, r'在一幅地圖上，向東為 $+x$、向北為 $+y$（單位：km）。一艘船由 $(-1.5, 0.6)$ 駛到 $(2.5, -3.0)$。求船的位移（大小及方向）。',
           r'On a map, east is $+x$ and north is $+y$ (unit: km). A ship sails from $(-1.5, 0.6)$ to $(2.5, -3.0)$. Find the displacement of the ship (magnitude and direction).',
           r'$\Delta x=4.0$ km，$\Delta y=-3.6$ km %s\\ 大小 $=\sqrt{4.0^2+3.6^2}=%s$ km %s\\ 方向 %s %s' % (QM, g(R8), QA, bear(b8)[0], QA),
           r'$\Delta x=4.0$ km, $\Delta y=-3.6$ km %s\\ Magnitude $=\sqrt{4.0^2+3.6^2}=%s$ km %s\\ Direction %s %s' % (QM, g(R8), QA, bear(b8)[1], QA)))
CHK.append((dx, 4.0)); CHK.append((dy, -3.6))

# S9
x9, y9 = vec([(5.0, 0), (3.0, 120)])
R9 = math.hypot(x9, y9)
Q.append(S(3, 3, 4, r'一名行山人士先向正北走 5.0 km，再向 S60°E 方向走 3.0 km。求他的位移的大小。',
           r'A hiker walks 5.0 km due north and then 3.0 km in the direction S60°E. Find the magnitude of his displacement.',
           r'第二段：向東 $3.0\sin60°=%s$ km，向南 $3.0\cos60°=1.5$ km %s\\ 淨向北 $5.0-1.5=3.5$ km %s\\ $s=\sqrt{3.5^2+%s^2}=%s$ km %s' % (g(x9), QM, QM, g(x9), g(R9), QA),
           r'Second leg: east $3.0\sin60°=%s$ km, south $3.0\cos60°=1.5$ km %s\\ Net north $5.0-1.5=3.5$ km %s\\ $s=\sqrt{3.5^2+%s^2}=%s$ km %s' % (g(x9), QM, QM, g(x9), g(R9), QA)))

# S10
c10 = 2 * 9.0 * math.sin(math.radians(60))
Q.append(S(2, 2, 3, r'一個掛鐘的分針長 9.0 cm。求分針尖端在 20 分鐘內的位移的大小。',
           r'The minute hand of a clock is 9.0 cm long. Find the magnitude of the displacement of its tip in 20 minutes.',
           r'20 分鐘轉 120°，$s=2\times9.0\sin60°$ %s\\ $=%s$ cm %s' % (QM, g(c10), QA), r'In 20 minutes it turns 120°, $s=2\times9.0\sin60°$ %s\\ $=%s$ cm %s' % (QM, g(c10), QA)))

# S11 方格
r11 = math.hypot(4, 7) * 3
Q.append(S(1, 2, 3, r'圖中每一小格代表 3 m。一隻小貓由 A 走到 B。求小貓的位移的大小。',
           r"In the figure, each small square represents 3 m. A kitten walks from A to B. Find the magnitude of the kitten's displacement.",
           r'向右 4 格、向上 7 格：$\sqrt{4^2+7^2}\times3$ %s\\ $=%s$ m %s' % (QM, g(r11), QA), r'4 squares right, 7 squares up: $\sqrt{4^2+7^2}\times3$ %s\\ $=%s$ m %s' % (QM, g(r11), QA),
           fig=gridfig(5, 8, 0.36, {'A': (0, 0, 'below left'), 'B': (4, 7, 'above right')}, ['A', 'B'], vec_mode=True)))

# S12
v12 = math.hypot(600, 250) / 300; s12 = 850 / 300
Q.append(S(2, 3, 4, r'一部巡邏車用 5.0 分鐘先向東行 600 m，再向北行 250 m。求它的平均速率與平均速度的量值的比。',
           r'A patrol car takes 5.0 minutes to travel 600 m due east and then 250 m due north. Find the ratio of its average speed to the magnitude of its average velocity.',
           r'距離 $=850$ m，位移 $=\sqrt{600^2+250^2}=650$ m %s\\ 時間相同，比 $=\dfrac{850}{650}$ %s\\ $=%s$ %s' % (QM, QM, g(s12 / v12), QA),
           r'Distance $=850$ m, displacement $=\sqrt{600^2+250^2}=650$ m %s\\ Same time, so ratio $=\dfrac{850}{650}$ %s\\ $=%s$ %s' % (QM, QM, g(s12 / v12), QA)))
CHK.append((math.hypot(600, 250), 650))

# S13
r13 = math.sqrt(30 ** 2 + 72 ** 2 + 40 ** 2)
Q.append(S(3, 3, 4, r'一個熱氣球由地面上升 40 m，同時被風吹得水平向東移動 72 m 及水平向北移動 30 m。求熱氣球的位移的大小。',
           r"A hot-air balloon rises 40 m from the ground while the wind carries it 72 m horizontally due east and 30 m horizontally due north. Find the magnitude of the balloon's displacement.",
           r'水平位移 $=\sqrt{72^2+30^2}=78$ m %s\\ $s=\sqrt{78^2+40^2}$ %s\\ $=%s$ m %s' % (QM, QM, g(r13), QA),
           r'Horizontal displacement $=\sqrt{72^2+30^2}=78$ m %s\\ $s=\sqrt{78^2+40^2}$ %s\\ $=%s$ m %s' % (QM, QM, g(r13), QA)))
CHK.append((math.hypot(72, 30), 78))

# S14
a14 = math.degrees(math.asin(6.0 / 14))
Q.append(S(2, 2, 3, r'一條斜坡長 14 m，一部手推車由斜坡底推到斜坡頂，上升了 6.0 m。求斜坡與水平所成的角。',
           r'A ramp is 14 m long. A trolley is pushed from the bottom to the top of the ramp and rises 6.0 m. Find the angle between the ramp and the horizontal.',
           r'$\sin\theta=\dfrac{6.0}{14}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a14), QA), r'$\sin\theta=\dfrac{6.0}{14}$ %s\\ $\theta=%s°$ %s' % (QM, ang(a14), QA)))

# S15
r15 = math.hypot(68, 105)
Q.append(S(1, 2, 3, r'一個足球場長 105 m、闊 68 m。一名球員由一個角旗跑到對角的角旗。求球員的位移的大小。',
           r"A football pitch is 105 m long and 68 m wide. A player runs from one corner flag to the diagonally opposite corner flag. Find the magnitude of the player's displacement.",
           r'$s=\sqrt{105^2+68^2}$ %s\\ $=%s$ m %s' % (QM, g(r15), QA), r'$s=\sqrt{105^2+68^2}$ %s\\ $=%s$ m %s' % (QM, g(r15), QA)))

# S16
c16 = 8.0 * math.sqrt(3)
Q.append(S(2, 2, 3, r'一個正六邊形亭子 ABCDEF 的每邊長 8.0 m。一名小童沿亭子的邊由 A 經 B 走到 C。求小童的位移的大小。',
           r"A pavilion is a regular hexagon ABCDEF with each side 8.0 m. A child walks along the edges from A via B to C. Find the magnitude of the child's displacement.",
           r'$\angle ABC=120°$，$AC=2\times8.0\sin60°$ %s\\ $=%s$ m %s' % (QM, g(c16), QA), r'$\angle ABC=120°$, $AC=2\times8.0\sin60°$ %s\\ $=%s$ m %s' % (QM, g(c16), QA)))

# S17
x17, y17 = vec([(1.5, 90), (2.0, 0)])
R17_, b17_ = polar(-x17, -y17)
Q.append(S(3, 3, 4, r'一名定向越野參加者由起點先向東走 1.5 km，再向北走 2.0 km。他要沿直線返回起點。求他應走的距離及方向。',
           r'An orienteer walks 1.5 km due east and then 2.0 km due north from the start. He wants to return to the start in a straight line. Find the distance and direction he should walk.',
           r'距離 $=\sqrt{1.5^2+2.0^2}=2.5$ km %s\\ $\tan\theta=\dfrac{1.5}{2.0}$ %s\\ 方向 %s %s' % (Q1, QM, bear(b17_)[0], QA),
           r'Distance $=\sqrt{1.5^2+2.0^2}=2.5$ km %s\\ $\tan\theta=\dfrac{1.5}{2.0}$ %s\\ Direction %s %s' % (Q1, QM, bear(b17_)[1], QA)))

# S18
v18 = math.hypot(15, 8) / 0.5 / 3.6
Q.append(S(2, 3, 4, r'一艘快艇用 30 分鐘先向南航行 15 km，再向東航行 8.0 km。求它的平均速度的量值（以 m s$^{-1}$ 表示）。',
           r'A speedboat takes 30 minutes to sail 15 km due south and then 8.0 km due east. Find the magnitude of its average velocity in m s$^{-1}$.',
           r'位移 $=\sqrt{15^2+8.0^2}=17$ km %s\\ $v=\dfrac{17}{0.50}=34$ km h$^{-1}$ %s\\ $=\dfrac{34}{3.6}=%s$ m s$^{-1}$ %s' % (QM, QM, g(v18), QA),
           r'Displacement $=\sqrt{15^2+8.0^2}=17$ km %s\\ $v=\dfrac{17}{0.50}=34$ km h$^{-1}$ %s\\ $=\dfrac{34}{3.6}=%s$ m s$^{-1}$ %s' % (QM, QM, g(v18), QA)))

# S19 方格分量
Q.append(S(1, 2, 3, r'圖中每一小格代表 2.0 km。箭咀代表一架滑翔機由 X 到 Y 的位移。這位移向東及向南的分量各是多少？',
           r'In the figure, each small square represents 2.0 km. The arrow represents the displacement of a glider from X to Y. What are the eastward and southward components of this displacement?',
           r'向東 $6\times2.0=12$ km %s\\ 向南 $3\times2.0=6.0$ km %s' % (Q1, Q1), r'East: $6\times2.0=12$ km %s\\ South: $3\times2.0=6.0$ km %s' % (Q1, Q1),
           fig=gridfig(7, 4, 0.45, {'X': (0, 4, 'above left'), 'Y': (6, 1, 'below right')}, ['X', 'Y'], vec_mode=True)))

# S20 相對位置
R20, b20 = polar(1.2 - 0, 0 - 0.9)
Q.append(S(3, 3, 4, r'兩艘漁船同時由同一碼頭出發。甲船向北航行 0.90 km 後停下，乙船向東航行 1.2 km 後停下。求乙船相對甲船的位移（即由甲船到乙船），包括大小及方向。',
           r'Two fishing boats leave the same pier at the same time. Boat X sails 0.90 km due north and stops; boat Y sails 1.2 km due east and stops. Find the displacement of Y relative to X (i.e. from X to Y), both magnitude and direction.',
           r'乙在甲以東 1.2 km、以南 0.90 km %s\\ 大小 $=\sqrt{1.2^2+0.90^2}=1.5$ km %s\\ $\tan\theta=\dfrac{1.2}{0.90}$，方向 %s %s' % (QM, QA, bear(b20)[0], QA),
           r'Y is 1.2 km east and 0.90 km south of X %s\\ Magnitude $=\sqrt{1.2^2+0.90^2}=1.5$ km %s\\ $\tan\theta=\dfrac{1.2}{0.90}$, direction %s %s' % (QM, QA, bear(b20)[1], QA)))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS, i
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q['opts_' + L]
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            k = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                assert q['opts_zh'][k] == q['_chk'] and q['opts_en'][k] == q['_chk_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
        for k_ in ('zh', 'en'):
            assert '上題' not in q[k_] and 'previous question' not in q[k_]
    for a, b_ in CHK:
        assert abs(a - b_) < 1e-6, (a, b_)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert sqf >= 15
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
