# D5 新題（批次 D5-b2）：長直導線的磁場（以 B = μ0I/(2πr) 計算及出紙入紙符號為主）
# 只用 A、B、C 冊及 D1–D5 內容：不用電勢、不出現任何磁場量度儀器（只用指南針或直接給出磁場數值）、
# 電磁感應、磁力 F = BIl。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有溫度計及燈泡圖）

TOPICS = {'wire': {'zh': '長直導線的磁場', 'en': 'Field of a long straight wire'}}
W = 'wire'
MU0 = 4 * math.pi * 1e-7
E_CH = 1.60e-19


def Bw(I, r):
    return MU0 * I / (2 * math.pi * r)


# ---------------- 方向（右手握拳定則，用叉積核對） ----------------
VEC = {'E': (1, 0, 0), 'W': (-1, 0, 0), 'N': (0, 1, 0), 'S': (0, -1, 0), 'U': (0, 0, 1), 'D': (0, 0, -1)}
# 紙面圖：E=向右、W=向左、N=向上（紙頂）、S=向下、U=出紙、D=入紙。俯視圖：N=北、U=向上（向觀看者）。


def bdir(cur, pos):
    """電流方向 cur、該點相對導線的位置 pos（與導線垂直）→ 磁場方向字母。"""
    a, b = VEC[cur], VEC[pos]
    c = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    for k, v in VEC.items():
        if v == c:
            return k
    raise ValueError((cur, pos))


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


def sci(x, n=2):
    """科學記數（數學模式內用，不含 $）。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def T(x, n=2):
    """磁場值（文字中用）：$a\times10^{b}$ T。"""
    return '$%s$ T' % sci(x, n)


def uT(x, n=2):
    return r'%s $\mu$T' % sf(x * 1e6, n)


def mT(x, n=2):
    return r'%s mT' % sf(x * 1e3, n)


def SUB(I, r):
    """代入式（數學模式內）。"""
    return r'\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}' % (I, r)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt]'
END = r'\end{tikzpicture}'


def wsym(x, y, d, r=0.2):
    """出紙 ⊙／入紙 ⊗ 符號。"""
    s = r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    if d == 'out':
        s += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r * 0.28)
    else:
        k = r * 0.7
        s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
            x - k, y - k, x + k, y + k, x - k, y + k, x + k, y - k)
    return s


def pt(x, y, lab, pos='right'):
    return r'\fill (%.3f,%.3f) circle (1.6pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)


def dim(x1, y1, x2, y2, lab, pos='below'):
    return (r'\draw[gray!70!black,{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) '
            r'node[midway,%s,inner sep=2pt,text=black] {%s};' % (x1, y1, x2, y2, pos, lab))


def wline(x1, y1, x2, y2, lab='$I$', pos='left', at=0.55):
    """紙面上的導線，箭咀在線中間。"""
    return (r'\draw[line width=1.3pt,postaction={decorate},decoration={markings,mark=at position %.2f with '
            r'{\arrow{Stealth[length=2.6mm,width=2.2mm]}}}] (%.3f,%.3f) -- (%.3f,%.3f);' % (at, x1, y1, x2, y2) +
            (r'\node[%s,inner sep=4pt] at (%.3f,%.3f) {%s};' % (pos, (x1 + x2) / 2, (y1 + y2) / 2, lab) if lab else ''))


def fcirc(cx, cy, r, d):
    """以 (cx,cy) 為圓心的磁場線，d='out' 逆時針，'in' 順時針。"""
    ea = 360 if d == 'out' else -360
    return (r'\draw[postaction={decorate},decoration={markings,mark=at position 0.125 with {\arrow{Stealth[length=2mm]}},'
            r'mark=at position 0.625 with {\arrow{Stealth[length=2mm]}}}] (%.3f,%.3f) arc[start angle=0,end angle=%d,radius=%.3f];'
            % (cx + r, cy, ea, r))


def north(x, y, L):
    return r'\draw[->,>=Stealth,thick] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=2pt] {%s};' % (x, y, x, y + 0.8, '北' if L == 'zh' else 'N')


def ground(x1, x2, y=0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    n = int((x2 - x1) / 0.3)
    for i in range(n):
        xx = x1 + 0.15 + 0.3 * i
        s += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (xx, y, xx - 0.2, y - 0.2)
    return s


def tabfig(head, rows, spec=None):
    spec = spec or ('|l|' + 'c|' * (len(head) - 1))
    t = r'\renewcommand{\arraystretch}{1.35}\begin{tabular}{%s}\hline ' % spec
    t += ' & '.join(head) + r'\\\hline '
    for r in rows:
        t += ' & '.join(r) + r'\\\hline '
    t += r'\end{tabular}'
    return PIC + r'\node[inner sep=0pt] {%s};' % t + END


def graph(xmax, ymax, nx, ny, xlab, ylab, pts=(), line=None, curve=None, W=6.0, minor=2, extra=''):
    """座標圖（正方形格）。pts：數據點（×）；line：直線兩端點；curve：函數 f(x)（由 x0 至 xmax）。"""
    H = W * ny / nx
    sx, sy = W / xmax, H / ymax
    t = PIC
    for i in range(nx * minor + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / (nx * minor), W * i / (nx * minor), H)
    for j in range(ny * minor + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / (ny * minor), W, H * j / (ny * minor))
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (W * i / nx, W * i / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / ny, W, H * j / ny)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    for i in range(1, nx + 1):
        t += r'\node[below] at (%.3f,0) {\footnotesize %g};' % (W * i / nx, xmax * i / nx)
    for j in range(1, ny + 1):
        t += r'\node[left] at (0,%.3f) {\footnotesize %g};' % (H * j / ny, ymax * j / ny)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    if line:
        (x1, y1), (x2, y2) = line
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 * sx, y1 * sy, x2 * sx, y2 * sy)
    if curve:
        f, x0 = curve
        xs = [x0 + (xmax - x0) * k / 60 for k in range(61)]
        t += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (x * sx, f(x) * sy) for x in xs)
    for x, y in pts:
        X, Y = x * sx, y * sy
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X - 0.09, Y - 0.09, X + 0.09, Y + 0.09, X - 0.09, Y + 0.09, X + 0.09, Y - 0.09)
    return t + extra + END


def compass_setup(L, rlab='$r$', cur='up'):
    """側視：豎直長直導線穿過水平卡紙，小指南針放在卡紙上，與導線相距 r。"""
    zh = L == 'zh'
    s = PIC
    s += r'\draw[fill=gray!12] (-2.0,-0.45) -- (2.9,-0.45) -- (3.7,0.45) -- (-1.2,0.45) -- cycle;'
    s += r'\node[anchor=west,font=\footnotesize] at (3.05,-0.35) {%s};' % ('卡紙' if zh else 'card')
    if cur == 'up':
        s += wline(0.1, -2.0, 0.1, 2.2, '$I$', 'left', 0.78)
    else:
        s += wline(0.1, 2.2, 0.1, -2.0, '$I$', 'left', 0.3)
    s += r'\draw[line width=3.5pt,white] (0.1,-0.42) -- (0.1,-1.95);'
    s += r'\draw[line width=1.3pt,dash pattern=on 3pt off 2pt] (0.1,-0.45) -- (0.1,-2.0);'
    s += r'\node[anchor=north,font=\footnotesize] at (0.1,-2.05) {%s};' % ('長直導線' if zh else 'long straight wire')
    s += r'\draw[thick,fill=white] (1.9,0.0) ellipse (0.42 and 0.17);'
    s += r'\fill (1.9,0.0) circle (0.8pt);'
    s += r'\draw[gray] (2.25,0.1) -- (3.3,0.9); \node[anchor=south west,font=\footnotesize,inner sep=2pt] at (3.3,0.9) {%s};' % ('小指南針' if zh else 'small compass')
    s += r'\draw[gray] (0.1,0.15) -- (0.1,1.0) (1.9,0.2) -- (1.9,1.0);'
    s += dim(0.1, 0.85, 1.9, 0.85, rlab, 'above')
    return s + END


def circuit(L, top='', R_lab='$R$', emf='', rheo=False, P=None, cur_right=True, ammeter=False):
    """電路（手畫 DSE 符號）：左邊電池（長板為正極，在上），底邊電阻器（或變阻器）及電流錶，
    頂邊是長直導線；P=(標籤, 距離文字) 在頂邊導線上方。"""
    zh = L == 'zh'
    s = PIC
    # 電池（豎放，正極長板在上）
    s += r'\draw (0,0) -- (0,1.42) (0,1.62) -- (0,3.0);'
    s += r'\draw[line width=0.8pt] (-0.4,1.62) -- (0.4,1.62); \draw[line width=2.2pt] (-0.2,1.42) -- (0.2,1.42);'
    if emf:
        s += r'\node[left,inner sep=6pt] at (-0.3,1.52) {%s};' % emf
    s += r'\draw (0,3.0) -- (1.2,3.0);'
    s += wline(1.2, 3.0, 6.8, 3.0, '', 'above', 0.5) if cur_right else wline(6.8, 3.0, 1.2, 3.0, '', 'above', 0.5)
    s += r'\node[below,inner sep=4pt] at (4.0,3.0) {$I$};'
    s += r'\draw (6.8,3.0) -- (8.0,3.0) -- (8.0,0);'
    # 電阻器／變阻器
    xr = 5.6
    s += r'\draw (8.0,0) -- (%.2f,0); \draw[fill=white] (%.2f,-0.25) rectangle (%.2f,0.25);' % (xr + 0.7, xr - 0.7, xr + 0.7)
    if rheo:
        s += r'\draw[-{Stealth[length=2mm]}] (%.2f,-0.5) -- (%.2f,0.55);' % (xr - 0.8, xr + 0.8)
    s += r'\node[below,inner sep=7pt] at (%.2f,-0.25) {%s};' % (xr, R_lab)
    if ammeter:
        s += r'\draw (%.2f,0) -- (3.0,0); \draw[fill=white] (2.6,0) circle (0.4); \node at (2.6,0) {A}; \draw (2.2,0) -- (0,0);' % (xr - 0.7)
    else:
        s += r'\draw (%.2f,0) -- (0,0);' % (xr - 0.7)
    s += r'\node[above,font=\footnotesize,inner sep=3pt] at (2.2,3.0) {%s};' % ('長直導線' if zh else 'long straight wire')
    if P:
        lab, d = P
        s += pt(5.4, 4.0, lab, 'right')
        s += dim(5.4, 3.05, 5.4, 3.95, d, 'left')
    if top:
        s += top
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- MC / SQ / S helper ----------------
_CNT = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
_ROT = [0]


def _next_letter():
    m = min(_CNT.values())
    cands = [L for L in 'ABCD' if _CNT[L] == m]
    L = cands[_ROT[0] % len(cands)]
    _ROT[0] += 1
    return L


def mc(diff, zh, en, correct, wrong=None, why_zh='', why_en='', opts=None, letter=None, **kw):
    """opts 給出時：選項固定次序。否則把 correct 插入最少用的字母位置。"""
    if opts is not None:
        o = list(opts)
    else:
        if letter is None:
            letter = _next_letter()
        o = list(wrong)
        o.insert('ABCD'.index(letter), correct)
    assert len(o) == 4
    letter = 'ABCD'[o.index(correct)]
    _CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': W, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(x, tuple) for x in o):
        d['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in o]
        d['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in o]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = o
        d['_chk'] = correct
    d.update(kw)
    return d


def mcn(diff, zh, en, val, wrongs, fmt, why_zh, why_en, **kw):
    """數值選項：由小至大排列；從 wrongs（按優先次序）選三個，令答案落在最少用的字母。"""
    c = fmt(val)
    seen, ws = {c}, []
    for w in wrongs:
        s = fmt(w)
        if s not in seen:
            seen.add(s)
            ws.append((w, s))
    below = [x for x in ws if x[0] < val]
    above = [x for x in ws if x[0] > val]
    order = sorted('ABCD', key=lambda L: (_CNT[L], (('ABCD'.index(L) - _ROT[0]) % 4)))
    _ROT[0] += 1
    for L in order:
        k = 'ABCD'.index(L)
        if len(below) >= k and len(above) >= 3 - k:
            chosen = below[:k] + above[:3 - k]
            break
    else:
        raise ValueError('cannot place', c, ws)
    allv = sorted(chosen + [(val, c)], key=lambda x: x[0])
    o = [s for _, s in allv]
    return mc(diff, zh, en, c, opts=o, why_zh=why_zh, why_en=why_en, _val=val, **kw)


def st(k):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[k]


def stm(correct, wrong):
    return st(correct), [st(w) for w in wrong]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': W, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': W, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


MU_ZH = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MU_EN = r'($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'
DZ = {'E': '向右', 'W': '向左', 'N': '向上（指向紙頂）', 'S': '向下（指向紙底）', 'U': '出紙', 'D': '入紙'}
DE = {'E': 'to the right', 'W': 'to the left', 'N': 'upwards (towards the top of the page)',
      'S': 'downwards (towards the bottom of the page)', 'U': 'out of the paper', 'D': 'into the paper'}
DZc = {'E': '東', 'W': '西', 'N': '北', 'S': '南'}
DEc = {'E': 'east', 'W': 'west', 'N': 'north', 'S': 'south'}

Q = []

# =====================================================================
# MC 易（15 題）
# =====================================================================

# E1 基本計算
I, r = 6.0, 0.040
B = Bw(I, r)
Q.append(mcn(1,
    r'一條長直導線載有 %s A 的穩定電流。求電流在距離導線 %s cm 處所產生的磁場強度。%s' % (sf(I, 2), sf(r * 100, 2), MU_ZH),
    r'A long straight wire carries a steady current of %s A. Find the magnetic field strength produced by the current at a distance of %s cm from the wire. %s' % (sf(I, 2), sf(r * 100, 2), MU_EN),
    B, [Bw(I, r * 100), 2 * B, MU0 * I / r, B / 2], T,
    r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T。若把 $r$ 代入 4.0（以 cm 為單位）會得 $%s$ T；漏了分母的 2 會得 $%s$ T；漏了 $2\pi$ 會得 $%s$ T。' % (SUB(sf(I, 2), sf(r, 2)), sci(B), sci(Bw(I, r * 100)), sci(2 * B), sci(MU0 * I / r)),
    r'$B=\dfrac{\mu_0 I}{2\pi r}=%s=%s$ T. Substituting $r=4.0$ (in cm) gives $%s$ T; leaving out the 2 gives $%s$ T; leaving out $2\pi$ gives $%s$ T.' % (SUB(sf(I, 2), sf(r, 2)), sci(B), sci(Bw(I, r * 100)), sci(2 * B), sci(MU0 * I / r))))

# E2 ⊗ 導線右面一點的磁場方向（圖）
d = bdir('D', 'E')
assert d == 'S'
fz = PIC + wsym(0, 0, 'in') + r'\node[below left,inner sep=3pt] at (-0.1,-0.1) {$I$};' + pt(2.2, 0, 'P', 'right') + END
Q.append(mc(1,
    r'一條垂直於紙面的長直導線載有入紙的電流（以 ⊗ 表示）。P 為紙面上位於導線右面的一點。電流在 P 點所產生的磁場方向為何？',
    r'A long straight wire perpendicular to the paper carries a current into the paper (shown by ⊗). P is a point on the paper to the right of the wire. What is the direction of the magnetic field produced by the current at P?',
    (DZ['S'], DE['S']), [(DZ['N'], DE['N']), (DZ['E'], DE['E']), (DZ['W'], DE['W'])], fig=fz,
    why_zh=r'用右手握拳定則：拇指指入紙，四指沿順時針方向彎曲，故磁場線是順時針的同心圓。在導線右面，順時針方向是向下（指向紙底）。磁場沿圓的切線方向，不會沿半徑「向左」或「向右」；選「向上」的同學把 ⊗ 當作出紙。',
    why_en=r'By the right-hand grip rule, with the thumb into the paper the fingers curl clockwise, so the field lines are clockwise circles. To the right of the wire, clockwise is downwards. The field is tangential, not radial (left/right). Choosing upwards treats ⊗ as out of the paper.'))

# E3 B ∝ 1/r
B1, r1, r2 = 8.0e-6, 5.0, 2.0
B2 = B1 * r1 / r2
Q.append(mcn(1,
    r'一條長直導線載有穩定電流，在距離導線 %s cm 處所產生的磁場強度為 %s。在距離導線 %s cm 處，磁場強度是多少？' % (sf(r1, 2), uT(B1), sf(r2, 2)),
    r'A long straight wire carries a steady current. The magnetic field strength it produces at %s cm from the wire is %s. What is the field strength at %s cm from the wire?' % (sf(r1, 2), uT(B1), sf(r2, 2)),
    B2, [B1 * r2 / r1, B1 * (r1 / r2) ** 2, B1 * r1 * r2 * 1e0 / 10, B1 * (r2 / r1) ** 2], uT,
    r'$B\propto\dfrac{1}{r}$：$B=%s\times\dfrac{%s}{%s}=%s\ \mu$T。誤把 $B$ 當作與 $r$ 成正比會得 %s；誤以為 $B$ 與 $r^2$ 成正比會得 %s；以為磁場與距離無關會得 %s。' % (sf(B1 * 1e6, 2), sf(r1, 2), sf(r2, 2), sf(B2 * 1e6, 2), uT(B1 * r2 / r1), uT(B1 * (r2 / r1) ** 2), uT(B1)),
    r'$B\propto\dfrac{1}{r}$: $B=%s\times\dfrac{%s}{%s}=%s\ \mu$T. Taking $B\propto r$ gives %s; taking $B\propto r^2$ gives %s; assuming the field does not depend on distance gives %s.' % (sf(B1 * 1e6, 2), sf(r1, 2), sf(r2, 2), sf(B2 * 1e6, 2), uT(B1 * r2 / r1), uT(B1 * (r2 / r1) ** 2), uT(B1))))

# E4 求電流
B, r = 2.0e-5, 0.10
I = B * 2 * math.pi * r / MU0
Q.append(mcn(1,
    r'一條長直導線在距離它 %s cm 處產生 %s 的磁場。導線中的電流是多少？%s' % (sf(r * 100, 2), T(B), MU_ZH),
    r'A long straight wire produces a magnetic field of %s at %s cm from it. What is the current in the wire? %s' % (T(B), sf(r * 100, 2), MU_EN),
    I, [I * 100, I / 2, 2 * I, I / 100], lambda x: sf(x, 2) + ' A',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A。把 $r$ 當作 10（cm）會得 %s A；漏了 2 會得 %s A；把 $\mu_0$ 的 $4\pi$ 當作 $2\pi$ 會得 %s A。' % (sf(r, 2), sci(B), sf(I, 2), sf(I * 100, 2), sf(I / 2, 2), sf(2 * I, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A. Using $r=10$ (in cm) gives %s A; leaving out the 2 gives %s A; taking the $4\pi$ in $\mu_0$ as $2\pi$ gives %s A.' % (sf(r, 2), sci(B), sf(I, 2), sf(I * 100, 2), sf(I / 2, 2), sf(2 * I, 2))))

# E5 r 的意思
Q.append(mc(1,
    r'在長直導線的磁場公式 $B=\dfrac{\mu_0 I}{2\pi r}$ 中，$r$ 代表甚麼？',
    r'In the formula $B=\dfrac{\mu_0 I}{2\pi r}$ for the field of a long straight wire, what does $r$ stand for?',
    ('該點與導線之間的垂直距離', 'the perpendicular distance between the point and the wire'),
    [('導線的半徑', 'the radius of the wire'), ('導線的長度', 'the length of the wire'),
     ('由電源沿導線量到該點附近的長度', 'the length along the wire from the power supply to the point')],
    why_zh=r'$r$ 是該點與導線（中心軸）的垂直距離；磁場線是以導線為圓心的圓，$r$ 就是圓的半徑。公式適用於很長的直導線，與導線本身的長度及半徑無關。',
    why_en=r'$r$ is the perpendicular distance from the point to the wire (its axis). The field lines are circles centred on the wire and $r$ is their radius. The formula is for a very long wire and does not involve the wire’s length or its own radius.'))

# E6 架空電纜
I, h = 400, 8.0
B = Bw(I, h)
Q.append(mcn(1,
    r'一條直流架空電纜水平懸掛，離地面 %s m，載有 %d A 的電流。電流在電纜正下方地面上所產生的磁場強度是多少？%s' % (sf(h, 2), I, MU_ZH),
    r'A d.c. overhead cable hangs horizontally %s m above the ground and carries a current of %d A. What is the magnetic field strength produced by the current on the ground directly below the cable? %s' % (sf(h, 2), I, MU_EN),
    B, [2 * B, MU0 * I / h, B / 2, Bw(I, h ** 2)], T,
    r'$B=%s=%s$ T。漏了 2 會得 $%s$ T；用 $r=2h$ 會得 $%s$ T；把 $r$ 代入 $8.0^2$（誤用 $B\propto\dfrac{1}{r^2}$）會得 $%s$ T。' % (SUB(I, sf(h, 2)), sci(B), sci(2 * B), sci(B / 2), sci(Bw(I, h ** 2))),
    r'$B=%s=%s$ T. Leaving out the 2 gives $%s$ T; using $r=2h$ gives $%s$ T; substituting $8.0^2$ for $r$ (wrongly using $B\propto\dfrac{1}{r^2}$) gives $%s$ T.' % (SUB(I, sf(h, 2)), sci(B), sci(2 * B), sci(B / 2), sci(Bw(I, h ** 2)))))

# E7 ⊙ 導線四周四點，哪一點磁場向左（圖）
pos = {'P': 'N', 'Q': 'E', 'R': 'S', 'S': 'W'}
ans = [k for k, v in pos.items() if bdir('U', v) == 'W']
assert ans == ['P']
fz = PIC + wsym(0, 0, 'out') + pt(0, 1.6, 'P', 'above') + pt(1.6, 0, 'Q', 'right') + pt(0, -1.6, 'R', 'below') + pt(-1.6, 0, 'S', 'left') + END
Q.append(mc(1,
    r'圖中的長直導線垂直於紙面，載有出紙的電流（以 ⊙ 表示）。P、Q、R 和 S 為紙面上與導線等距的點，分別在導線的上、右、下、左面。在哪一點，電流所產生的磁場方向是向左？',
    r'In the figure, a long straight wire perpendicular to the paper carries a current out of the paper (shown by ⊙). P, Q, R and S are points on the paper at equal distances above, to the right of, below and to the left of the wire. At which point is the magnetic field produced by the current directed to the left?',
    'P', opts=['P', 'Q', 'R', 'S'], fig=fz,
    why_zh=r'電流出紙，由右手握拳定則，磁場線沿逆時針方向。逆時針方向在 P（上面）向左、在 Q（右面）向上、在 R（下面）向右、在 S（左面）向下。選 R 的同學把 ⊙ 當作入紙。',
    why_en=r'The current is out of the paper, so by the right-hand grip rule the field lines are anticlockwise: to the left at P (above), upwards at Q (right), to the right at R (below) and downwards at S (left). Choosing R treats ⊙ as into the paper.'))

# E8 紙面上的導線，電流向左，P 在下方
d = bdir('S', 'W')
assert d == 'D'
Q.append(mc(1,
    r'一條長直導線豎直放在紙面上，載有向下（指向紙底）的電流。P 為紙面上位於導線左面的一點。電流在 P 點所產生的磁場方向為何？',
    r'A long straight wire lies vertically on the paper and carries a current downwards (towards the bottom of the page). P is a point on the paper to the left of the wire. What is the direction of the magnetic field produced by the current at P?',
    (DZ['D'], DE['D']), [(DZ['U'], DE['U']), (DZ['W'], DE['W']), (DZ['S'], DE['S'])],
    why_zh=r'右手拇指指向下，四指在導線左面由紙外向紙內彎入，故 P 的磁場入紙（⊗）。選「出紙」是方向弄反；磁場與導線及 P 到導線的連線都垂直，不會向左或向下。',
    why_en=r'With the right thumb pointing down, the fingers go into the paper on the left of the wire, so the field at P is into the paper (⊗). ‘Out of the paper’ has the direction reversed; the field is perpendicular both to the wire and to the line from the wire to P, so it cannot be to the left or downwards.'))

# E9 B 對 1/r 的線圖
Q.append(mc(1,
    r'$B$ 是一條載有穩定電流的長直導線在距離 $r$ 處所產生的磁場強度。若把 $B$ 對 $\dfrac{1}{r}$ 作線圖，所得的線圖是',
    r'$B$ is the magnetic field strength produced at a distance $r$ from a long straight wire carrying a steady current. If $B$ is plotted against $\dfrac{1}{r}$, the graph is',
    ('一條穿過原點的直線。', 'a straight line through the origin.'),
    [('一條不穿過原點的直線。', 'a straight line not passing through the origin.'),
     ('一條向下彎的曲線。', 'a curve bending downwards.'),
     ('一條水平直線。', 'a horizontal line.')],
    why_zh=r'$B=\dfrac{\mu_0 I}{2\pi}\cdot\dfrac{1}{r}$，$B$ 與 $\dfrac{1}{r}$ 成正比，故是穿過原點的直線，斜率為 $\dfrac{\mu_0 I}{2\pi}$。$B$ 對 $r$ 的線圖才是曲線。',
    why_en=r'$B=\dfrac{\mu_0 I}{2\pi}\cdot\dfrac{1}{r}$, so $B$ is directly proportional to $\dfrac{1}{r}$: a straight line through the origin with slope $\dfrac{\mu_0 I}{2\pi}$. It is the graph of $B$ against $r$ that is a curve.'))

# E10 哪一項改變令 B 減半
Q.append(mc(1,
    r'P 為一條載有穩定電流的長直導線附近的一點。以下哪一項改變會令電流在 P 點所產生的磁場強度減半？',
    r'P is a point near a long straight wire carrying a steady current. Which of the following changes would halve the magnetic field strength produced by the current at P?',
    ('電流減半，P 與導線的距離不變', 'halving the current, keeping the distance of P from the wire unchanged'),
    [('P 與導線的距離減半，電流不變', 'halving the distance of P from the wire, keeping the current unchanged'),
     ('電流和距離都加倍', 'doubling both the current and the distance'),
     ('電流加倍，距離減半', 'doubling the current and halving the distance')],
    why_zh=r'$B\propto\dfrac{I}{r}$。電流減半，$B$ 減半。距離減半，$B$ 加倍；電流和距離都加倍，$B$ 不變；電流加倍而距離減半，$B$ 變為 4 倍。',
    why_en=r'$B\propto\dfrac{I}{r}$. Halving $I$ halves $B$. Halving $r$ doubles $B$; doubling both leaves $B$ unchanged; doubling $I$ and halving $r$ makes $B$ four times as large.'))

# E11 μ0 單位
Q.append(mc(1,
    r'由 $B=\dfrac{\mu_0 I}{2\pi r}$ 可知，真空磁導率 $\mu_0$ 的單位是',
    r'From $B=\dfrac{\mu_0 I}{2\pi r}$, the unit of the permeability of free space $\mu_0$ is',
    r'T m A$^{-1}$', [r'T A m$^{-1}$', r'T m$^{2}$ A$^{-1}$', r'A m T$^{-1}$'],
    why_zh=r'$\mu_0=\dfrac{2\pi rB}{I}$，單位為 $\dfrac{(\mathrm{m})(\mathrm{T})}{\mathrm{A}}$ = T m A$^{-1}$（$2\pi$ 沒有單位）。其他選項是把公式倒轉或多乘了 m。',
    why_en=r'$\mu_0=\dfrac{2\pi rB}{I}$, so its unit is $\dfrac{(\mathrm{m})(\mathrm{T})}{\mathrm{A}}$ = T m A$^{-1}$ ($2\pi$ has no unit). The other options come from inverting the formula or an extra metre.'))

# E12 電子束上方一點
d = bdir('W', 'S')
assert d == 'U'
Q.append(mc(1,
    r'一束電子在真空管內沿紙面向右運動。P 為紙面上位於電子束下方的一點。電子束在 P 點所產生的磁場方向為何？',
    r'A beam of electrons moves to the right on the paper inside a vacuum tube. P is a point on the paper below the beam. What is the direction of the magnetic field produced by the beam at P?',
    (DZ['U'], DE['U']), [(DZ['D'], DE['D']), (DZ['S'], DE['S']), (DZ['E'], DE['E'])],
    why_zh=r'電子帶負電，向右運動的電子束相當於向左的電流。右手拇指指向左，在電流下方四指由紙內彎出紙外，故 P 的磁場出紙（⊙）。選入紙的同學把電子運動方向當作電流方向。磁場與電子束及 P 到電子束的連線都垂直，不會向下或向右。',
    why_en=r'Electrons are negative, so electrons moving to the right are equivalent to a current to the left. With the thumb to the left, the fingers come out of the paper below the current, so the field at P is out of the paper (⊙). Choosing ‘into the paper’ takes the electron motion as the current direction. The field is perpendicular to the beam and to the line from the beam to P, so it is neither downwards nor to the right.'))

# E13 由 mT 求電流
B, r = 2.5e-4, 0.020
I = B * 2 * math.pi * r / MU0
Q.append(mcn(1,
    r'一間電鍍工場的一條長直導電銅條載有穩定電流，電流在距離銅條中心 %s cm 處所產生的磁場為 0.25 mT。銅條中的電流是多少？%s' % (sf(r * 100, 2), MU_ZH),
    r'A long straight copper bar in an electroplating workshop carries a steady current. The field produced by the current at %s cm from the centre of the bar is 0.25 mT. What is the current in the bar? %s' % (sf(r * 100, 2), MU_EN),
    I, [I / 1000, I * 1000 / 1000 * 2, I / 2, I * 100], lambda x: sf(x, 2) + ' A',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(2.5\times10^{-4})}{4\pi\times10^{-7}}=%s$ A。把 0.25 mT 當作 $2.5\times10^{-7}$ T 會得 %s A；用 $r=2.0$ 會得 %s A；把 $\mu_0$ 的 $4\pi$ 當作 $2\pi$ 會得 %s A。' % (sf(r, 2), sf(I, 2), sf(I / 1000, 2), sf(I * 100, 2), sf(2 * I, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(2.5\times10^{-4})}{4\pi\times10^{-7}}=%s$ A. Taking 0.25 mT as $2.5\times10^{-7}$ T gives %s A; using $r=2.0$ gives %s A; taking the $4\pi$ in $\mu_0$ as $2\pi$ gives %s A.' % (sf(r, 2), sf(I, 2), sf(I / 1000, 2), sf(I * 100, 2), sf(2 * I, 2))))

# E14 豎直導線向上電流，東面一點（俯視）
d = bdir('U', 'E')
assert d == 'N'
Q.append(mc(1,
    r'一條豎直的長直導線穿過一張水平卡紙，載有向上的電流。X 為卡紙上位於導線正東面的一點。由上方俯視，電流在 X 點所產生的磁場指向哪方？',
    r'A vertical long straight wire passes through a horizontal card and carries an upward current. X is a point on the card due east of the wire. Seen from above, in which direction does the magnetic field produced by the current at X point?',
    ('北', 'north'), [('南', 'south'), ('東', 'east'), ('西', 'west')],
    why_zh=r'由上方俯視，向上的電流向着觀看者，即出紙（⊙），磁場線沿逆時針方向。逆時針方向在導線東面（右面）是向北（向上）。磁場是切向的，不會指向東或西。',
    why_en=r'Seen from above, the upward current comes towards the viewer (⊙), so the field lines are anticlockwise. To the east (right) of the wire, anticlockwise is towards the north. The field is tangential, not east or west.'))

# E15 磁場線圖樣
Q.append(mc(1,
    r'以下哪一項正確描述一條載有穩定電流的長直導線周圍的磁場線？',
    r'Which of the following correctly describes the magnetic field lines around a long straight wire carrying a steady current?',
    ('以導線為圓心的同心圓，離導線愈遠愈疏', 'concentric circles centred on the wire, further apart further from the wire'),
    [('以導線為圓心的同心圓，間距處處相等', 'concentric circles centred on the wire, equally spaced everywhere'),
     ('由導線向外輻射的直線', 'straight lines radiating outwards from the wire'),
     ('與導線平行的直線', 'straight lines parallel to the wire')],
    why_zh=r'磁場線是在垂直於導線的平面上、以導線為圓心的同心圓。$B\propto\dfrac{1}{r}$，離導線愈遠磁場愈弱，磁場線愈疏。',
    why_en=r'The field lines are concentric circles centred on the wire in planes perpendicular to it. As $B\propto\dfrac{1}{r}$, the field is weaker further away, so the lines are further apart.'))

# =====================================================================
# MC 中（25 題）
# =====================================================================

# M1 I 和 r 同時改變的比
I1, r1, I2, r2 = 4.0, 3.0, 6.0, 9.0
k = (I2 / I1) * (r1 / r2)
Q.append(mcn(2,
    r'一條長直導線載有 %s A 的電流時，P 點（距離導線 %s cm）的磁場強度為 $B_P$。電流增至 %s A 後，Q 點（距離導線 %s cm）的磁場強度為 $B_Q$。$\dfrac{B_Q}{B_P}$ 是多少？' % (sf(I1, 2), sf(r1, 2), sf(I2, 2), sf(r2, 2)),
    r'When a long straight wire carries %s A, the field strength at P (%s cm from the wire) is $B_P$. After the current is increased to %s A, the field strength at Q (%s cm from the wire) is $B_Q$. What is $\dfrac{B_Q}{B_P}$?' % (sf(I1, 2), sf(r1, 2), sf(I2, 2), sf(r2, 2)),
    k, [(I1 / I2) * (r1 / r2), (I2 / I1) * (r2 / r1), (I2 / I1) * (r1 / r2) ** 2, 1 / k], lambda x: sf(x, 2),
    r'$\dfrac{B_Q}{B_P}=\dfrac{I_2}{I_1}\times\dfrac{r_1}{r_2}=\dfrac{%s}{%s}\times\dfrac{%s}{%s}=%s$。把電流比倒轉會得 %s；把距離比倒轉會得 %s；誤用 $\dfrac{1}{r^2}$ 會得 %s。' % (sf(I2, 2), sf(I1, 2), sf(r1, 2), sf(r2, 2), sf(k, 2), sf((I1 / I2) * (r1 / r2), 2), sf((I2 / I1) * (r2 / r1), 2), sf((I2 / I1) * (r1 / r2) ** 2, 2)),
    r'$\dfrac{B_Q}{B_P}=\dfrac{I_2}{I_1}\times\dfrac{r_1}{r_2}=\dfrac{%s}{%s}\times\dfrac{%s}{%s}=%s$. Inverting the current ratio gives %s; inverting the distance ratio gives %s; using $\dfrac{1}{r^2}$ gives %s.' % (sf(I2, 2), sf(I1, 2), sf(r1, 2), sf(r2, 2), sf(k, 2), sf((I1 / I2) * (r1 / r2), 2), sf((I2 / I1) * (r2 / r1), 2), sf((I2 / I1) * (r1 / r2) ** 2, 2))))

# M2 太陽能直流電纜：P = VI
V_, Pw, r = 48, 2400, 0.025
I = Pw / V_
B = Bw(I, r)
Q.append(mcn(2,
    r'一套太陽能發電系統以一條直流電纜把 %d W 的電功率以 %d V 輸送到電池組。把電纜當作長直導線，求電流在距離電纜 %s cm 處所產生的磁場強度。%s' % (Pw, V_, sf(r * 100, 2), MU_ZH),
    r'A solar power system delivers %d W of electrical power at %d V to a battery bank through a d.c. cable. Treating the cable as a long straight wire, find the field strength produced by the current at %s cm from the cable. %s' % (Pw, V_, sf(r * 100, 2), MU_EN),
    B, [2 * B, Bw(I, r * 100), MU0 * I / r, Bw(V_ / Pw * 1000, r)], T,
    r'$I=\dfrac{P}{V}=\dfrac{%d}{%d}=%s$ A，$B=%s=%s$ T。漏了 2 會得 $%s$ T；把 $r$ 當作 2.5 會得 $%s$ T；漏了 $2\pi$ 會得 $%s$ T。' % (Pw, V_, sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(I, r * 100)), sci(MU0 * I / r)),
    r'$I=\dfrac{P}{V}=\dfrac{%d}{%d}=%s$ A, $B=%s=%s$ T. Leaving out the 2 gives $%s$ T; using $r=2.5$ gives $%s$ T; leaving out $2\pi$ gives $%s$ T.' % (Pw, V_, sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(I, r * 100)), sci(MU0 * I / r))))

# M3 電池內阻
emf, rin, R, r = 9.0, 0.50, 2.5, 0.012
I = emf / (R + rin)
B = Bw(I, r)
Q.append(mcn(2,
    r'一個電動勢為 %s V、內阻為 %s $\Omega$ 的電池，與一個 %s $\Omega$ 的電阻器及一段長直導線串聯（導線電阻可略去不計）。求電流在距離長直導線 %s cm 處所產生的磁場強度。%s' % (sf(emf, 2), sf(rin, 2), sf(R, 2), sf(r * 100, 2), MU_ZH),
    r'A battery of e.m.f. %s V and internal resistance %s $\Omega$ is connected in series with a %s $\Omega$ resistor and a long straight wire of negligible resistance. Find the field strength produced by the current at %s cm from the long straight wire. %s' % (sf(emf, 2), sf(rin, 2), sf(R, 2), sf(r * 100, 2), MU_EN),
    B, [Bw(emf / R, r), 2 * B, Bw(I, r * 100), 2 * Bw(emf / R, r)], T,
    r'$I=\dfrac{\varepsilon}{R+r_{\text{內}}}=\dfrac{%s}{%s+%s}=%s$ A，$B=%s=%s$ T。忽略內阻（$I=%s$ A）會得 $%s$ T；漏了 2 會得 $%s$ T；忽略內阻又漏了 2 會得 $%s$ T。' % (sf(emf, 2), sf(R, 2), sf(rin, 2), sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sf(emf / R, 2), sci(Bw(emf / R, r)), sci(2 * B), sci(2 * Bw(emf / R, r))),
    r'$I=\dfrac{\varepsilon}{R+r_{\text{int}}}=\dfrac{%s}{%s+%s}=%s$ A, $B=%s=%s$ T. Ignoring the internal resistance ($I=%s$ A) gives $%s$ T; leaving out the 2 gives $%s$ T; making both mistakes gives $%s$ T.' % (sf(emf, 2), sf(R, 2), sf(rin, 2), sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sf(emf / R, 2), sci(Bw(emf / R, r)), sci(2 * B), sci(2 * Bw(emf / R, r)))))

# M4 電子束電流
n, r = 2.5e16, 0.020
I = n * E_CH
B = Bw(I, r)
Q.append(mcn(2,
    r'在一支真空管內，每秒有 $2.5\times10^{16}$ 粒電子沿直線通過。把電子束當作長直導線，求電子束在距離它 %s cm 處所產生的磁場強度。（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % (sf(r * 100, 2), MU_ZH[1:-1]),
    r'In a vacuum tube, $2.5\times10^{16}$ electrons pass along a straight line every second. Treating the beam as a long straight wire, find the field strength produced by the beam at %s cm from it. (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % (sf(r * 100, 2), MU_EN[1:-1]),
    B, [2 * B, Bw(I, r * 100), B * 10, MU0 * I / r], T,
    r'$I=ne=(2.5\times10^{16})(1.60\times10^{-19})=%s$ A，$B=%s=%s$ T。漏了 2 會得 $%s$ T；把 $r$ 當作 2.0 會得 $%s$ T；把 2.0 cm 當作 $2.0\times10^{-3}$ m 會得 $%s$ T。' % (sci(I), SUB(sci(I), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(I, r * 100)), sci(B * 10)),
    r'$I=ne=(2.5\times10^{16})(1.60\times10^{-19})=%s$ A, $B=%s=%s$ T. Leaving out the 2 gives $%s$ T; using $r=2.0$ gives $%s$ T; taking 2.0 cm as $2.0\times10^{-3}$ m gives $%s$ T.' % (sci(I), SUB(sci(I), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(I, r * 100)), sci(B * 10))))

# M5 由電纜表面量度
I, a, d = 120, 0.010, 0.030
r = a + d
B = Bw(I, r)
Q.append(mcn(2,
    r'一條半徑為 %s cm 的圓柱形電纜載有 %d A 的穩定電流。P 點在電纜外，離電纜表面 %s cm。求電流在 P 點所產生的磁場強度。%s' % (sf(a * 100, 2), I, sf(d * 100, 2), MU_ZH),
    r'A cylindrical cable of radius %s cm carries a steady current of %d A. Point P is outside the cable, %s cm from its surface. Find the field strength produced by the current at P. %s' % (sf(a * 100, 2), I, sf(d * 100, 2), MU_EN),
    B, [Bw(I, d), Bw(I, d - a), Bw(I, r * 100), Bw(I, d + 2 * a)], T,
    r'距離要由電纜中心量起：$r=%s+%s=%s$ cm。$B=%s=%s$ T。用 3.0 cm 會得 $%s$ T；加上直徑（$5.0$ cm）會得 $%s$ T；把 $r$ 以 cm 代入（4.0）會得 $%s$ T。' % (sf(a * 100, 2), sf(d * 100, 2), sf(r * 100, 2), SUB(I, sf(r, 2)), sci(B), sci(Bw(I, d)), sci(Bw(I, d + 2 * a)), sci(Bw(I, r * 100))),
    r'The distance is measured from the centre: $r=%s+%s=%s$ cm. $B=%s=%s$ T. Using 3.0 cm gives $%s$ T; adding the diameter (5.0 cm) gives $%s$ T; substituting $r$ in cm (4.0) gives $%s$ T.' % (sf(a * 100, 2), sf(d * 100, 2), sf(r * 100, 2), SUB(I, sf(r, 2)), sci(B), sci(Bw(I, d)), sci(Bw(I, d + 2 * a)), sci(Bw(I, r * 100)))))

# M6 安全距離
I, Bmax = 300, 5.0e-5
r = MU0 * I / (2 * math.pi * Bmax)
Q.append(mcn(2,
    r'醫生建議裝有心臟起搏器的人避免處身於超過 %s 的磁場中。一條長直直流電纜載有 %d A 的電流。人最少要與電纜相距多遠？%s' % (T(Bmax), I, MU_ZH),
    r'A doctor advises people with a heart pacemaker to avoid magnetic fields stronger than %s. A long straight d.c. cable carries a current of %d A. What is the minimum distance a person should keep from the cable? %s' % (T(Bmax), I, MU_EN),
    r, [r / 2, 2 * r, MU0 * I / Bmax, MU0 * I / (2 * Bmax)], lambda x: sf(x, 2) + ' m',
    r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}=%s$ m。漏了 2 會得 %s m；漏了 $\pi$ 會得 %s m；漏了 $2\pi$ 會得 %s m。距離小於 %s m 時磁場便超過上限。' % (I, sci(Bmax), sf(r, 2), sf(2 * r, 2), sf(MU0 * I / (2 * Bmax), 2), sf(MU0 * I / Bmax, 2), sf(r, 2)),
    r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}=%s$ m. Leaving out the 2 gives %s m; leaving out $\pi$ gives %s m; leaving out $2\pi$ gives %s m. Closer than %s m, the field exceeds the limit.' % (I, sci(Bmax), sf(r, 2), sf(2 * r, 2), sf(MU0 * I / (2 * Bmax), 2), sf(MU0 * I / Bmax, 2), sf(r, 2))))

# M7 ⊗ 導線，P 在左 2 cm，Q 在上 4 cm（判斷題，圖）
assert bdir('D', 'W') == 'N' and bdir('D', 'N') == 'E'
fz = (PIC + wsym(0, 0, 'in') + r'\node[below right,inner sep=3pt] at (0.12,-0.12) {$I$};' + pt(-1.2, 0, 'P', 'left') + pt(0, 2.4, 'Q', 'right') +
      dim(-1.2, -0.55, 0, -0.55, '2.0 cm', 'below') + dim(-0.5, 0, -0.5, 2.4, '4.0 cm', 'left') + END)
c, w = stm('12', ['1', '3', '123'])
Q.append(mc(2,
    r'圖中的長直導線垂直於紙面，載有入紙的電流。P 在導線左面 2.0 cm，Q 在導線上面 4.0 cm。以下哪些陳述正確？\par (1) P 點的磁場強度是 Q 點的 2 倍。\par (2) P 點的磁場方向向上（指向紙頂）。\par (3) Q 點的磁場方向向左。',
    r'In the figure, a long straight wire perpendicular to the paper carries a current into the paper. P is 2.0 cm to the left of the wire and Q is 4.0 cm above it. Which of the following statements is/are correct? \par (1) The field strength at P is twice that at Q. \par (2) The field at P is upwards (towards the top of the page). \par (3) The field at Q is to the left.',
    c, w, fig=fz,
    why_zh=r'$B\propto\dfrac{1}{r}$，$r_P=\dfrac{1}{2}r_Q$，故 $B_P=2B_Q$，(1) 正確。電流入紙，磁場線順時針：在左面向上，(2) 正確；在上面向右，(3) 錯。',
    why_en=r'$B\propto\dfrac{1}{r}$ and $r_P=\dfrac{1}{2}r_Q$, so $B_P=2B_Q$: (1) is correct. The current is into the paper, so the field lines are clockwise: upwards on the left, so (2) is correct; to the right above the wire, so (3) is wrong.'))

# M8 B 對 1/r 線圖求電流（圖）
I_true = 15.0
k = MU0 * I_true / (2 * math.pi)  # T m
gx = [10, 20, 30, 40, 50]
gp = [(x, k * x * 1e6) for x in gx]
fig8 = graph(50, 160, 5, 4, r'$\dfrac{1}{r}$ / m$^{-1}$', r'$B$ / $\mu$T', pts=gp, line=((0, 0), (52, k * 52 * 1e6)))
I_read = 120e-6 / (MU0 / (2 * math.pi) * 40)
assert abs(I_read - I_true) < 1e-9
Q.append(mcn(2,
    r'圖中顯示一條長直導線在不同距離 $r$ 處所產生的磁場強度 $B$ 對 $\dfrac{1}{r}$ 的線圖。導線中的電流是多少？%s' % MU_ZH,
    r'The graph shows the field strength $B$ produced by a long straight wire at different distances $r$, plotted against $\dfrac{1}{r}$. What is the current in the wire? %s' % MU_EN,
    I_true, [I_true / 2, I_true * 2 * math.pi, I_true / (2 * math.pi), I_true * 2], lambda x: sf(x, 2) + ' A',
    r'斜率 $=\dfrac{120\times10^{-6}}{40}=3.0\times10^{-6}$ T m $=\dfrac{\mu_0 I}{2\pi}$，故 $I=\dfrac{2\pi(3.0\times10^{-6})}{4\pi\times10^{-7}}=%s$ A。漏了 2 會得 %s A；多乘了 $2\pi$ 會得 %s A；以為斜率等於 $\mu_0 I$（漏了 $2\pi$）會得 %s A。' % (sf(I_true, 2), sf(I_true / 2, 2), sf(I_true * 2 * math.pi, 2), sf(I_true / (2 * math.pi), 2)),
    r'Slope $=\dfrac{120\times10^{-6}}{40}=3.0\times10^{-6}$ T m $=\dfrac{\mu_0 I}{2\pi}$, so $I=\dfrac{2\pi(3.0\times10^{-6})}{4\pi\times10^{-7}}=%s$ A. Leaving out the 2 gives %s A; an extra factor of $2\pi$ gives %s A; taking the slope as $\mu_0 I$ (leaving out $2\pi$) gives %s A.' % (sf(I_true, 2), sf(I_true / 2, 2), sf(I_true * 2 * math.pi, 2), sf(I_true / (2 * math.pi), 2)),
    fig=fig8))

# M9 指南針在豎直導線北面
assert bdir('U', 'N') == 'W'
Q.append(mc(2,
    r'一條豎直的長直導線穿過一張水平卡紙。一個小指南針放在卡紙上導線的正北面，未接通電流時指向北。讓向上的電流通過導線後，指南針的 N 極會怎樣？',
    r'A vertical long straight wire passes through a horizontal card. A small compass is placed on the card due north of the wire and points north before the current is switched on. When an upward current passes through the wire, what happens to the N-pole of the compass?',
    ('向西偏轉', 'It turns towards the west.'),
    [('向東偏轉', 'It turns towards the east.'), ('不偏轉', 'It does not turn.'), ('調轉指向南', 'It turns round to point south.')],
    why_zh=r'俯視時電流出紙（⊙），磁場線逆時針；在導線北面（上面）逆時針方向是向西。導線的磁場向西，地磁場向北，合磁場指向西北，故 N 極向西偏轉。選「向東」是方向弄反；導線的磁場與地磁場垂直，不會令 N 極不偏轉或調轉指向南。',
    why_en=r'Seen from above the current is out of the paper (⊙) and the field lines are anticlockwise; north of the wire this is towards the west. The wire’s field (west) adds to the Earth’s field (north) to give a resultant towards the north-west, so the N-pole turns west. ‘East’ has the direction reversed; the wire’s field is perpendicular to the Earth’s field, so the needle neither stays still nor turns round to point south.'))

# M12 數據表找出異常讀數（表）
I12 = 9.0
rs = [2.0, 3.0, 4.0, 5.0, 6.0]
Bs = [Bw(I12, x / 100) * 1e6 for x in rs]
Bs_shown = list(Bs)
Bs_shown[3] = 40.0
assert abs(Bs[3] - 36) < 1e-9
tb = tabfig([r'$r$ / cm'] + [sf(x, 2) for x in rs], [[r'$B$ / $\mu$T'] + [sf(x, 2) for x in Bs_shown]])
Q.append(mc(2,
    r'下表顯示一條載有穩定電流的長直導線在不同距離 $r$ 處所產生的磁場強度 $B$，其中一個 $B$ 的數值抄錯了。是哪一個？',
    r'The table shows the field strength $B$ produced at different distances $r$ from a long straight wire carrying a steady current. One value of $B$ has been copied wrongly. Which one is it?',
    ('$r=5.0$ cm 的讀數', 'the reading at $r=5.0$ cm'),
    opts=[('$r=2.0$ cm 的讀數', 'the reading at $r=2.0$ cm'), ('$r=3.0$ cm 的讀數', 'the reading at $r=3.0$ cm'),
          ('$r=5.0$ cm 的讀數', 'the reading at $r=5.0$ cm'), ('$r=6.0$ cm 的讀數', 'the reading at $r=6.0$ cm')],
    fig=tb,
    why_zh=r'$B\propto\dfrac{1}{r}$，故 $Br$ 應為常數。$Br$ 的值依次為 180、180、180、200、180（$\mu$T cm），只有 $r=5.0$ cm 不符；正確讀數應為 $\dfrac{180}{5.0}=36\ \mu$T。',
    why_en=r'$B\propto\dfrac{1}{r}$, so $Br$ should be constant. The values of $Br$ are 180, 180, 180, 200 and 180 ($\mu$T cm); only $r=5.0$ cm does not fit. The correct reading should be $\dfrac{180}{5.0}=36\ \mu$T.'))

# M13 閃電
I, r = 3.0e4, 200
B = Bw(I, r)
Q.append(mcn(2,
    r'一次閃電中，$3.0\times10^{4}$ A 的電流沿豎直方向流入地面，持續了一段很短的時間。把閃電當作長直導線，求電流在 %d m 外地面上一點 X 所產生的磁場強度。%s' % (r, MU_ZH),
    r'In a lightning strike, a current of $3.0\times10^{4}$ A flows vertically into the ground for a very short time. Treating the lightning as a long straight wire, find the field strength produced by the current at a point X on the ground %d m away. %s' % (r, MU_EN),
    B, [2 * B, MU0 * I / r, B / 2, B / 1000], T,
    r'$B=\dfrac{(4\pi\times10^{-7})(3.0\times10^{4})}{2\pi(%d)}=%s$ T，與地磁場的數量級相若。漏了 2 會得 $%s$ T；漏了 $2\pi$ 會得 $%s$ T；把距離加倍（用 %d m）會得 $%s$ T。' % (r, sci(B), sci(2 * B), sci(MU0 * I / r), 2 * r, sci(B / 2)),
    r'$B=\dfrac{(4\pi\times10^{-7})(3.0\times10^{4})}{2\pi(%d)}=%s$ T, of the same order as the Earth’s field. Leaving out the 2 gives $%s$ T; leaving out $2\pi$ gives $%s$ T; doubling the distance (using %d m) gives $%s$ T.' % (r, sci(B), sci(2 * B), sci(MU0 * I / r), 2 * r, sci(B / 2))))

# M14 鋁冶煉廠母線
I, r = 1.5e5, 3.0
B = Bw(I, r)
Q.append(mcn(2,
    r'在鋁冶煉廠中，一條長直的導電母線載有 $1.5\times10^{5}$ A 的直流電流。一名工人站在距離母線 %s m 處。電流在工人處所產生的磁場強度是多少？%s' % (sf(r, 2), MU_ZH),
    r'In an aluminium smelter, a long straight busbar carries a d.c. current of $1.5\times10^{5}$ A. A worker stands %s m from the busbar. What is the field strength produced by the current at the worker? %s' % (sf(r, 2), MU_EN),
    B, [2 * B, MU0 * I / r, B / 3, B / 100], T,
    r'$B=\dfrac{(4\pi\times10^{-7})(1.5\times10^{5})}{2\pi(%s)}=%s$ T，約為地磁場的 200 倍。漏了 2 會得 $%s$ T；漏了 $2\pi$ 會得 $%s$ T；多除了 $r$ 一次會得 $%s$ T。' % (sf(r, 2), sci(B), sci(2 * B), sci(MU0 * I / r), sci(B / 3)),
    r'$B=\dfrac{(4\pi\times10^{-7})(1.5\times10^{5})}{2\pi(%s)}=%s$ T, about 200 times the Earth’s field. Leaving out the 2 gives $%s$ T; leaving out $2\pi$ gives $%s$ T; dividing by $r$ twice gives $%s$ T.' % (sf(r, 2), sci(B), sci(2 * B), sci(MU0 * I / r), sci(B / 3))))

# M15 焊接電纜，mm
I, r = 250, 0.0050
B = Bw(I, r)
Q.append(mcn(2,
    r'一條焊接用的長直電纜載有 %d A 的電流。電流在距離電纜中心 5.0 mm 處所產生的磁場強度是多少？%s' % (I, MU_ZH),
    r'A long straight welding cable carries a current of %d A. What is the field strength produced by the current at 5.0 mm from the centre of the cable? %s' % (I, MU_EN),
    B, [B / 10, B / 100, 2 * B, B / 1000], mT,
    r'$r=5.0\text{ mm}=5.0\times10^{-3}$ m，$B=%s=%s$ T，即 %s。把 5.0 mm 當作 0.050 m 會得 %s；當作 0.50 m 會得 %s；當作 5.0 m 會得 %s。' % (SUB(I, r'5.0\times10^{-3}'), sci(B), mT(B), mT(B / 10), mT(B / 100), mT(B / 1000)),
    r'$r=5.0\text{ mm}=5.0\times10^{-3}$ m, $B=%s=%s$ T, i.e. %s. Taking 5.0 mm as 0.050 m gives %s; as 0.50 m gives %s; as 5.0 m gives %s.' % (SUB(I, r'5.0\times10^{-3}'), sci(B), mT(B), mT(B / 10), mT(B / 100), mT(B / 1000))))

# M17 架空電纜截面 ⊗，地面 P 點大小及方向（圖）
I, h = 450, 6.0
B = Bw(I, h)
assert bdir('D', 'S') == 'W'
fz = (PIC + ground(-2.6, 2.6) + wsym(0, 2.6, 'in') + r'\node[right,inner sep=5pt] at (0.15,2.6) {%d A};' % I +
      pt(0, 0, 'P', 'below') + dim(-0.6, 0, -0.6, 2.6, '%s m' % sf(h, 2), 'left') + END)
bs, b2 = T(B), T(2 * B)
Q.append(mc(2,
    r'圖示一條直流架空電纜的截面，電纜水平懸掛在地面上方 %s m，載有 %d A 入紙的電流。P 為電纜正下方地面上的一點。電流在 P 點所產生的磁場是%s' % (sf(h, 2), I, MU_ZH),
    r'The figure shows the cross-section of a d.c. overhead cable hanging horizontally %s m above the ground and carrying a current of %d A into the paper. P is a point on the ground directly below the cable. The magnetic field produced by the current at P is %s' % (sf(h, 2), I, MU_EN),
    (bs + '，向左', bs + ', to the left'),
    [(bs + '，向右', bs + ', to the right'), (b2 + '，向左', b2 + ', to the left'), (b2 + '，向右', b2 + ', to the right')],
    fig=fz,
    why_zh=r'$B=%s=%s$ T。電流入紙，磁場線順時針，在電纜正下方的方向是向左；選「向右」是方向弄反。$%s$ T 是漏了分母的 2。' % (SUB(I, sf(h, 2)), sci(B), sci(2 * B)),
    why_en=r'$B=%s=%s$ T. The current is into the paper, so the field lines are clockwise; directly below the cable this is to the left; ‘to the right’ has the direction reversed. $%s$ T comes from leaving out the 2.' % (SUB(I, sf(h, 2)), sci(B), sci(2 * B))))

# M18 判斷題：影響磁場的因素
c, w = stm('13', ['1', '12', '123'])
Q.append(mc(2,
    r'一條長直導線載有穩定的直流電流。以下有關電流所產生的磁場的陳述，哪些正確？\par (1) 距離導線加倍時，磁場強度減半。\par (2) 把銅導線換成同樣電流的鋁導線，磁場強度會改變。\par (3) 把電流反向，每一點的磁場都反向，但強度不變。',
    r'A long straight wire carries a steady d.c. current. Which of the following statements about the magnetic field produced by the current is/are correct? \par (1) When the distance from the wire is doubled, the field strength is halved. \par (2) Replacing the copper wire by an aluminium wire carrying the same current changes the field strength. \par (3) When the current is reversed, the field at every point reverses but its strength is unchanged.',
    c, w,
    why_zh=r'$B=\dfrac{\mu_0 I}{2\pi r}$ 只與 $I$ 和 $r$ 有關（周圍是空氣）。(1) 正確；(2) 錯：電流相同，磁場便相同，與導線的物料無關；(3) 正確：方向由右手握拳定則決定，強度只由 $I$ 和 $r$ 決定。',
    why_en=r'$B=\dfrac{\mu_0 I}{2\pi r}$ depends only on $I$ and $r$ (in air). (1) is correct; (2) is wrong: the same current gives the same field whatever the material; (3) is correct: the direction follows the right-hand grip rule, the strength depends only on $I$ and $r$.'))

# M19 由磁場求電流
B, r = 4.0e-5, 0.015
I = B * 2 * math.pi * r / MU0
Q.append(mcn(2,
    r'一條長直導線垂直穿過一張卡紙。電流在卡紙上距離導線中心 %s cm 處所產生的磁場為 %s。導線中的電流是多少？%s' % (sf(r * 100, 2), T(B), MU_ZH),
    r'A long straight wire passes perpendicularly through a card. The field produced by the current on the card at %s cm from the centre of the wire is %s. What is the current in the wire? %s' % (sf(r * 100, 2), T(B), MU_EN),
    I, [I / 2, 2 * I, I * 100, I * 2 * math.pi], lambda x: sf(x, 2) + ' A',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A。把 $\mu_0$ 的 $4\pi$ 當作 $2\pi$ 會得 %s A；多乘了 $2\pi$ 會得 %s A；用 $r=1.5$ 會得 %s A。' % (sf(r, 2), sci(B), sf(I, 2), sf(2 * I, 2), sf(I * 2 * math.pi, 2), sf(I * 100, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A. Taking the $4\pi$ in $\mu_0$ as $2\pi$ gives %s A; an extra factor of $2\pi$ gives %s A; using $r=1.5$ gives %s A.' % (sf(r, 2), sci(B), sf(I, 2), sf(2 * I, 2), sf(I * 2 * math.pi, 2), sf(I * 100, 2))))

# M20 南北向導線與指南針（判斷題）
assert bdir('N', 'U') == 'E' and bdir('N', 'D') == 'W'
c, w = stm('12', ['1', '2', '123'])
Q.append(mc(2,
    r'一條長直導線沿南北方向水平放在桌上，載有向北的電流。一個小指南針放在導線的正上方。以下哪些陳述正確？\par (1) 指南針的 N 極向東偏轉。\par (2) 若把指南針移到導線的正下方，N 極會向西偏轉。\par (3) 若電流加倍，偏轉角會加倍。',
    r'A long straight wire lies horizontally on a table along the north–south direction and carries a current to the north. A small compass is placed directly above the wire. Which of the following statements is/are correct? \par (1) The N-pole of the compass turns towards the east. \par (2) If the compass is moved directly below the wire, the N-pole turns towards the west. \par (3) If the current is doubled, the angle of deflection is doubled.',
    c, w,
    why_zh=r'右手拇指指向北，導線上方的磁場向東，下方的磁場向西，故 (1)、(2) 正確。偏轉角 $\theta$ 滿足 $\tan\theta=\dfrac{B_{\text{導線}}}{B_{\text{地}}}$，電流加倍時 $\tan\theta$ 加倍，但 $\theta$ 不會加倍，(3) 錯。',
    why_en=r'With the right thumb pointing north, the field is towards the east above the wire and towards the west below it, so (1) and (2) are correct. The deflection satisfies $\tan\theta=\dfrac{B_{\text{wire}}}{B_{\text{Earth}}}$; doubling the current doubles $\tan\theta$, not $\theta$, so (3) is wrong.'))

# M21 ⊙ 導線，P 在右 2.0 cm，Q 在下 5.0 cm（圖）
BP, rP, rQ = 25e-6, 2.0, 5.0
BQ = BP * rP / rQ
assert bdir('U', 'S') == 'E'
fz = (PIC + wsym(0, 0, 'out') + r'\node[above left,inner sep=3pt] at (-0.12,0.12) {$I$};' + pt(1.2, 0, 'P', 'right') + pt(0, -3.0, 'Q', 'right') +
      dim(0, 0.55, 1.2, 0.55, '2.0 cm', 'above') + dim(-0.5, 0, -0.5, -3.0, '5.0 cm', 'left') + END)
q1, q2 = uT(BQ), uT(BP * rQ / rP)
Q.append(mc(2,
    r'圖中的長直導線垂直於紙面，載有出紙的電流。電流在 P 點（導線右面 2.0 cm）所產生的磁場強度為 %s。電流在 Q 點（導線下面 5.0 cm）所產生的磁場是' % uT(BP),
    r'In the figure, a long straight wire perpendicular to the paper carries a current out of the paper. The field strength produced by the current at P (2.0 cm to the right of the wire) is %s. The field produced by the current at Q (5.0 cm below the wire) is' % uT(BP),
    (q1 + '，向右', q1 + ', to the right'),
    [(q1 + '，向左', q1 + ', to the left'), (q2 + '，向右', q2 + ', to the right'), (q2 + '，向左', q2 + ', to the left')],
    fig=fz,
    why_zh=r'$B_Q=%s\ \mu\text{T}\times\dfrac{2.0}{5.0}=%s\ \mu\text{T}$。電流出紙，磁場線逆時針，在導線下面的方向是向右；選「向左」是方向弄反。%s 是誤把 $B$ 當作與 $r$ 成正比。' % (sf(BP * 1e6, 2), sf(BQ * 1e6, 2), q2),
    why_en=r'$B_Q=%s\ \mu\text{T}\times\dfrac{2.0}{5.0}=%s\ \mu\text{T}$. The current is out of the paper, so the field lines are anticlockwise; below the wire this is to the right (‘to the left’ has the direction reversed). %s comes from taking $B\propto r$.' % (sf(BP * 1e6, 2), sf(BQ * 1e6, 2), q2)))

# M22 何處磁場為 48 μT
B1, r1, B2 = 12e-6, 6.0, 48e-6
r2 = r1 * B1 / B2
Q.append(mcn(2,
    r'一條長直導線載有穩定電流，在距離導線 %s cm 處所產生的磁場強度為 %s。在距離導線多遠處，磁場強度為 %s？' % (sf(r1, 2), uT(B1), uT(B2)),
    r'A long straight wire carries a steady current. The field strength it produces at %s cm from the wire is %s. At what distance from the wire is the field strength %s?' % (sf(r1, 2), uT(B1), uT(B2)),
    r2, [r1 * B2 / B1, r1 / 2, r1 * (B1 / B2) ** 0.5 * 1.0, r1 * (B1 / B2) ** 2], lambda x: sf(x, 2) + ' cm',
    r'$r\propto\dfrac{1}{B}$：$r=%s\times\dfrac{12}{48}=%s$ cm。誤把 $r$ 當作與 $B$ 成正比會得 %s cm；誤用 $B\propto\dfrac{1}{r^2}$ 會得 %s cm；誤用 $B\propto\dfrac{1}{\sqrt{r}}$ 會得 %s cm。' % (sf(r1, 2), sf(r2, 2), sf(r1 * B2 / B1, 2), sf(r1 * (B1 / B2) ** 0.5, 2), sf(r1 * (B1 / B2) ** 2, 2)),
    r'$r\propto\dfrac{1}{B}$: $r=%s\times\dfrac{12}{48}=%s$ cm. Taking $r\propto B$ gives %s cm; using $B\propto\dfrac{1}{r^2}$ gives %s cm; using $B\propto\dfrac{1}{\sqrt{r}}$ gives %s cm.' % (sf(r1, 2), sf(r2, 2), sf(r1 * B2 / B1, 2), sf(r1 * (B1 / B2) ** 0.5, 2), sf(r1 * (B1 / B2) ** 2, 2))))

# M23 質子束
n, r = 6.25e16, 0.010
I = n * E_CH
B = Bw(I, r)
Q.append(mcn(2,
    r'一部粒子加速器內，每秒有 $6.25\times10^{16}$ 粒質子沿直線通過。把質子束當作長直導線，求它在距離質子束 %s cm 處所產生的磁場強度。（質子電荷 $=1.60\times10^{-19}$ C，%s）' % (sf(r * 100, 2), MU_ZH[1:-1]),
    r'In a particle accelerator, $6.25\times10^{16}$ protons pass along a straight line every second. Treating the beam as a long straight wire, find the field strength it produces at %s cm from the beam. (charge of a proton $=1.60\times10^{-19}$ C, %s)' % (sf(r * 100, 2), MU_EN[1:-1]),
    B, [2 * B, Bw(I, r * 100), B * 10, MU0 * I / r], T,
    r'$I=ne=(6.25\times10^{16})(1.60\times10^{-19})=%s$ A，$B=%s=%s$ T。漏了 2 會得 $%s$ T；漏了 $2\pi$ 會得 $%s$ T；把 1.0 cm 當作 $1.0\times10^{-3}$ m 會得 $%s$ T。' % (sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sci(2 * B), sci(MU0 * I / r), sci(B * 10)),
    r'$I=ne=(6.25\times10^{16})(1.60\times10^{-19})=%s$ A, $B=%s=%s$ T. Leaving out the 2 gives $%s$ T; leaving out $2\pi$ gives $%s$ T; taking 1.0 cm as $1.0\times10^{-3}$ m gives $%s$ T.' % (sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B), sci(2 * B), sci(MU0 * I / r), sci(B * 10))))

# M24 電動車直流充電電纜
V_, Pw, r = 400, 80e3, 0.040
I = Pw / V_
B = Bw(I, r)
Q.append(mcn(2,
    r'一部電動車以直流快速充電，充電器以 %d V 輸出 80 kW 的功率。把充電電纜的其中一條導線當作長直導線（忽略其他導線），求它在距離它 %s cm 處所產生的磁場強度。%s' % (V_, sf(r * 100, 2), MU_ZH),
    r'An electric car is charged by d.c. fast charging. The charger delivers 80 kW at %d V. Treating one conductor of the charging cable as a long straight wire (ignore the other conductors), find the field strength it produces at %s cm from it. %s' % (V_, sf(r * 100, 2), MU_EN),
    B, [2 * B, Bw(Pw / V_ / 1000, r), MU0 * I / r, Bw(I, r * 100)], T,
    r'$I=\dfrac{P}{V}=\dfrac{80\times10^{3}}{%d}=%d$ A，$B=%s=%s$ T。漏了 2 會得 $%s$ T；把 80 kW 當作 80 W 會得 $%s$ T；把 $r$ 當作 4.0 會得 $%s$ T。' % (V_, I, SUB(int(I), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(Pw / V_ / 1000, r)), sci(Bw(I, r * 100))),
    r'$I=\dfrac{P}{V}=\dfrac{80\times10^{3}}{%d}=%d$ A, $B=%s=%s$ T. Leaving out the 2 gives $%s$ T; taking 80 kW as 80 W gives $%s$ T; using $r=4.0$ gives $%s$ T.' % (V_, I, SUB(int(I), sf(r, 2)), sci(B), sci(2 * B), sci(Bw(Pw / V_ / 1000, r)), sci(Bw(I, r * 100)))))

# M25 B 對 I 線圖斜率（概念）
Q.append(mc(2,
    r'X 和 Y 兩點分別距離一條長直導線 $r$ 和 $2r$。改變導線中的電流 $I$，並把電流在 X 和 Y 所產生的磁場強度 $B$ 對 $I$ 作線圖。以下哪一項正確描述兩條線？',
    r'Points X and Y are at distances $r$ and $2r$ from a long straight wire. The current $I$ in the wire is varied, and the field strengths $B$ produced by the current at X and Y are plotted against $I$. Which of the following correctly describes the two lines?',
    ('兩條都是穿過原點的直線，Y 的斜率是 X 的一半', 'Both are straight lines through the origin; the slope for Y is half that for X.'),
    [('兩條都是穿過原點的直線，Y 的斜率是 X 的 2 倍', 'Both are straight lines through the origin; the slope for Y is twice that for X.'),
     ('兩條都是穿過原點的直線，Y 的斜率是 X 的四分之一', 'Both are straight lines through the origin; the slope for Y is a quarter of that for X.'),
     ('X 是直線，Y 是曲線', 'X gives a straight line but Y gives a curve.')],
    why_zh=r'在固定的 $r$，$B=\dfrac{\mu_0}{2\pi r}I$，$B$ 與 $I$ 成正比，斜率 $=\dfrac{\mu_0}{2\pi r}$。Y 的距離是 $2r$，斜率是 X 的一半。選四分之一的同學誤用了 $\dfrac{1}{r^2}$；選 2 倍的同學誤以為 $B$ 與 $r$ 成正比；$B$ 只與 $I$ 成正比，兩條都是直線。',
    why_en=r'At fixed $r$, $B=\dfrac{\mu_0}{2\pi r}I$, so $B\propto I$ with slope $\dfrac{\mu_0}{2\pi r}$. Y is at $2r$, so its slope is half that of X. ‘A quarter’ comes from using $\dfrac{1}{r^2}$; ‘twice’ wrongly takes $B\propto r$; since $B\propto I$ at each point, both graphs are straight lines.'))

# M_H9 由磁場求電荷
B, r, tmin = 5.0e-5, 0.020, 2.0
I = B * 2 * math.pi * r / MU0
Qc = I * tmin * 60
Q.append(mcn(2,
    r'一條長直導線載有穩定電流，電流在距離導線 %s cm 處所產生的磁場為 %s。在 %s 分鐘內，有多少電荷流經導線？%s' % (sf(r * 100, 2), T(B), sf(tmin, 2), MU_ZH),
    r'A long straight wire carries a steady current. The field produced by the current at %s cm from the wire is %s. How much charge flows through the wire in %s minutes? %s' % (sf(r * 100, 2), T(B), sf(tmin, 2), MU_EN),
    Qc, [I * tmin, Qc / 2, Qc * 2, I * tmin * 3600], lambda x: sf(x, 2) + ' C',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A；$Q=It=%s\times(%s\times60)=%s$ C。忘記把分鐘換成秒會得 %s C；把 $\mu_0$ 的 $4\pi$ 當作 $2\pi$ 會得 %s C；把 2.0 分鐘當作 2.0 小時會得 %s C。' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(tmin, 2), sf(Qc, 2), sf(I * tmin, 2), sf(Qc * 2, 2), sf(I * tmin * 3600, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A; $Q=It=%s\times(%s\times60)=%s$ C. Not changing minutes to seconds gives %s C; taking the $4\pi$ in $\mu_0$ as $2\pi$ gives %s C; taking 2.0 minutes as 2.0 hours gives %s C.' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(tmin, 2), sf(Qc, 2), sf(I * tmin, 2), sf(Qc * 2, 2), sf(I * tmin * 3600, 2))))

# M26 電流改變引致磁場改變，求距離
I1, I2, dB = 2.0, 5.0, 3.0e-5
r = MU0 * (I2 - I1) / (2 * math.pi * dB)
Q.append(mcn(2,
    r'一條長直導線中的電流由 %s A 增至 %s A 時，電流在 P 點所產生的磁場強度增加了 %s。P 與導線相距多遠？%s' % (sf(I1, 2), sf(I2, 2), T(dB), MU_ZH),
    r'When the current in a long straight wire increases from %s A to %s A, the field strength produced by the current at P increases by %s. How far is P from the wire? %s' % (sf(I1, 2), sf(I2, 2), T(dB), MU_EN),
    r, [MU0 * I2 / (2 * math.pi * dB), MU0 * I1 / (2 * math.pi * dB), 2 * r, MU0 * (I1 + I2) / (2 * math.pi * dB)], lambda x: sf(x * 100, 2) + ' cm',
    r'$\Delta B=\dfrac{\mu_0\,\Delta I}{2\pi r}$，$r=\dfrac{(4\pi\times10^{-7})(%s-%s)}{2\pi(%s)}=%s$ m $=%s$ cm。只用 %s A 會得 %s cm；把兩個電流相加會得 %s cm；漏了 2 會得 %s cm。' % (sf(I2, 2), sf(I1, 2), sci(dB), sf(r, 2), sf(r * 100, 2), sf(I2, 2), sf(MU0 * I2 / (2 * math.pi * dB) * 100, 2), sf(MU0 * (I1 + I2) / (2 * math.pi * dB) * 100, 2), sf(2 * r * 100, 2)),
    r'$\Delta B=\dfrac{\mu_0\,\Delta I}{2\pi r}$, $r=\dfrac{(4\pi\times10^{-7})(%s-%s)}{2\pi(%s)}=%s$ m $=%s$ cm. Using %s A alone gives %s cm; adding the two currents gives %s cm; leaving out the 2 gives %s cm.' % (sf(I2, 2), sf(I1, 2), sci(dB), sf(r, 2), sf(r * 100, 2), sf(I2, 2), sf(MU0 * I2 / (2 * math.pi * dB) * 100, 2), sf(MU0 * (I1 + I2) / (2 * math.pi * dB) * 100, 2), sf(2 * r * 100, 2))))

# M27 由數據求 μ0
B, r, I = 2.4e-5, 0.050, 6.0
mu = 2 * math.pi * r * B / I
Q.append(mcn(2,
    r'在一個實驗中，一條長直導線載有 %s A 的電流，電流在距離導線 %s cm 處所產生的磁場為 %s。由這些數據求得的 $\mu_0$ 是多少？' % (sf(I, 2), sf(r * 100, 2), T(B)),
    r'In an experiment, a long straight wire carries %s A and the field produced by the current at %s cm from the wire is %s. What value of $\mu_0$ do these data give?' % (sf(I, 2), sf(r * 100, 2), T(B)),
    mu, [r * B / I, mu / 2 / math.pi * 1.0 * 0 + mu * 100, 2 * mu, mu / 2], lambda x: '$%s$ T m A$^{-1}$' % sci(x),
    r'$\mu_0=\dfrac{2\pi rB}{I}=\dfrac{2\pi(%s)(%s)}{%s}=%s$ T m A$^{-1}$。漏了 $2\pi$ 會得 $%s$ T m A$^{-1}$；漏了 2 會得 $%s$ T m A$^{-1}$；把 $r$ 當作 5.0 會大 100 倍，得 $%s$ T m A$^{-1}$。' % (sf(r, 2), sci(B), sf(I, 2), sci(mu), sci(r * B / I), sci(mu / 2), sci(mu * 100)),
    r'$\mu_0=\dfrac{2\pi rB}{I}=\dfrac{2\pi(%s)(%s)}{%s}=%s$ T m A$^{-1}$. Leaving out $2\pi$ gives $%s$ T m A$^{-1}$; leaving out the 2 gives $%s$ T m A$^{-1}$; using $r=5.0$ makes it 100 times too large, $%s$ T m A$^{-1}$.' % (sf(r, 2), sci(B), sf(I, 2), sci(mu), sci(r * B / I), sci(mu / 2), sci(mu * 100))))

# =====================================================================
# MC 難（10 題）
# =====================================================================

# H1 指南針偏轉角
I, r, BE = 12.0, 0.040, 4.0e-5
Bwire = Bw(I, r)
th = math.degrees(math.atan(Bwire / BE))
assert bdir('U', 'N') == 'W'
deg = lambda x: '$%s^\\circ$' % sf(x, 2)
Q.append(mcn(3,
    r'一條豎直的長直導線載有 %s A 向上的電流。一個小指南針放在導線正北面 %s cm 處的水平卡紙上。地磁場的水平分量為 %s，指向北。指南針靜止時，N 極偏離北方多少度？%s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_ZH),
    r'A vertical long straight wire carries an upward current of %s A. A small compass is placed on a horizontal card %s cm due north of the wire. The horizontal component of the Earth’s field is %s, pointing north. When the compass comes to rest, by how many degrees does its N-pole deviate from north? %s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_EN),
    th, [90 - th, math.degrees(math.atan(2 * Bwire / BE)), math.degrees(math.atan(Bw(I, r * 10) / BE))], deg,
    r'$B_{\text{導線}}=%s=%s$ T，方向向西，與地磁場垂直。$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$（偏向西）。把比倒轉會得 $%s^\circ$；漏了 2 會得 $%s^\circ$；把 4.0 cm 當作 0.40 m 會得 $%s^\circ$。' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire), sci(Bwire), sci(BE), sf(th, 2), sf(90 - th, 2), sf(math.degrees(math.atan(2 * Bwire / BE)), 2), sf(math.degrees(math.atan(Bw(I, r * 10) / BE)), 2)),
    r'$B_{\text{wire}}=%s=%s$ T towards the west, perpendicular to the Earth’s field. $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$ (towards the west). Inverting the ratio gives $%s^\circ$; leaving out the 2 gives $%s^\circ$; taking 4.0 cm as 0.40 m gives $%s^\circ$.' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire), sci(Bwire), sci(BE), sf(th, 2), sf(90 - th, 2), sf(math.degrees(math.atan(2 * Bwire / BE)), 2), sf(math.degrees(math.atan(Bw(I, r * 10) / BE)), 2))))

# H2 與地磁場合成的零磁場位置
I, BE = 6.0, 3.0e-5
r0 = MU0 * I / (2 * math.pi * BE)
assert bdir('U', 'W') == 'S'
a1 = sf(r0 * 100, 2)
a2 = sf(2 * r0 * 100, 2)
Q.append(mc(3,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。地磁場的水平分量為 %s，指向北；只考慮這個分量。卡紙上哪一點的合磁場為零？%s' % (sf(I, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries an upward current of %s A. The horizontal component of the Earth’s field is %s, pointing north; consider only this component. At which point on the card is the resultant field zero? %s' % (sf(I, 2), T(BE), MU_EN),
    ('導線正西面 %s cm 處' % a1, '%s cm due west of the wire' % a1),
    [('導線正東面 %s cm 處' % a1, '%s cm due east of the wire' % a1), ('導線正西面 %s cm 處' % a2, '%s cm due west of the wire' % a2),
     ('導線正東面 %s cm 處' % a2, '%s cm due east of the wire' % a2)],
    why_zh=r'合磁場為零時，導線的磁場須指向南，大小為 $%s$ T。俯視時電流出紙，磁場線逆時針，在導線西面磁場向南。$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}=%s$ m。在東面，導線的磁場向北，與地磁場相加。%s cm 是漏了 2。' % (sci(BE), sf(I, 2), sci(BE), sf(r0, 2), a2),
    why_en=r'For zero resultant, the wire’s field must point south with magnitude $%s$ T. Seen from above the current is out of the paper and the field lines are anticlockwise, so west of the wire the field points south. $r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}=%s$ m. East of the wire the field points north and adds to the Earth’s field. %s cm comes from leaving out the 2.' % (sci(BE), sf(I, 2), sci(BE), sf(r0, 2), a2)))

# H3 電流改變後指南針偏轉角（tan 不是 θ 成正比）
I1, I2, th1 = 3.0, 5.0, 30.0
t2 = math.tan(math.radians(th1)) * I2 / I1
th2 = math.degrees(math.atan(t2))
deg = lambda x: '$%s^\\circ$' % sf(x, 2)
Q.append(mcn(3,
    r'一條豎直的長直導線穿過一張水平卡紙。一個小指南針放在卡紙上導線的正北面，沒有電流時指向北。電流為 %s A 時，N 極偏離北方 $%d^\circ$。若電流增至 %s A，指南針位置不變，N 極偏離北方多少度？' % (sf(I1, 2), th1, sf(I2, 2)),
    r'A vertical long straight wire passes through a horizontal card. A small compass is on the card due north of the wire and points north when there is no current. With a current of %s A, the N-pole deviates $%d^\circ$ from north. If the current is increased to %s A with the compass in the same position, by how many degrees does the N-pole deviate from north?' % (sf(I1, 2), th1, sf(I2, 2)),
    th2, [th1 * I2 / I1, math.degrees(math.atan(math.tan(math.radians(th1)) * (I2 / I1) ** 2)), 90 - th2], deg,
    r'導線的磁場與地磁場垂直，$\tan\theta=\dfrac{B_{\text{導線}}}{B_E}$，而 $B_{\text{導線}}\propto I$。$\tan\theta_2=\tan30^\circ\times\dfrac{%s}{%s}=%s$，$\theta_2=%s^\circ$。以為 $\theta\propto I$ 會得 $%s^\circ$；誤用 $I^2$ 會得 $%s^\circ$；$%s^\circ$ 是偏離西方的角度。' % (sf(I2, 2), sf(I1, 2), sf(t2, 3), sf(th2, 2), sf(th1 * I2 / I1, 2), sf(math.degrees(math.atan(math.tan(math.radians(th1)) * (I2 / I1) ** 2)), 2), sf(90 - th2, 2)),
    r'The wire’s field is perpendicular to the Earth’s field, so $\tan\theta=\dfrac{B_{\text{wire}}}{B_E}$ with $B_{\text{wire}}\propto I$. $\tan\theta_2=\tan30^\circ\times\dfrac{%s}{%s}=%s$, $\theta_2=%s^\circ$. Taking $\theta\propto I$ gives $%s^\circ$; using $I^2$ gives $%s^\circ$; $%s^\circ$ is the angle from west.' % (sf(I2, 2), sf(I1, 2), sf(t2, 3), sf(th2, 2), sf(th1 * I2 / I1, 2), sf(math.degrees(math.atan(math.tan(math.radians(th1)) * (I2 / I1) ** 2)), 2), sf(90 - th2, 2))))

# H4 移近 2.0 cm，讀數由 15 增至 25 μT
Ba, Bb, dr = 15e-6, 25e-6, 0.020
ra = Bb * dr / (Bb - Ba)
I = Ba * 2 * math.pi * ra / MU0
assert abs(ra - 0.05) < 1e-12
Q.append(mcn(3,
    r'一條長直導線載有穩定電流，電流在 X 點所產生的磁場為 %s。Y 點在 X 與導線的垂直連線上，比 X 近導線 2.0 cm，電流在 Y 點所產生的磁場為 %s。導線中的電流是多少？%s' % (uT(Ba), uT(Bb), MU_ZH),
    r'A long straight wire carries a steady current. The field produced by the current at point X is %s. Point Y lies on the perpendicular line from X to the wire, 2.0 cm closer to the wire than X, and the field there is %s. What is the current in the wire? %s' % (uT(Ba), uT(Bb), MU_EN),
    I, [Ba * 2 * math.pi * (ra - dr) / MU0, Bb * 2 * math.pi * ra / MU0, Ba * 2 * math.pi * dr / MU0, I / 2], lambda x: sf(x, 2) + ' A',
    r'$\dfrac{B_2}{B_1}=\dfrac{r}{r-2.0}$：$\dfrac{25}{15}=\dfrac{r}{r-2.0}$，$r=5.0$ cm。$I=\dfrac{2\pi(0.050)(15\times10^{-6})}{4\pi\times10^{-7}}=%s$ A。把 15 $\mu$T 配上 3.0 cm 會得 %s A；把 15 $\mu$T 配上 2.0 cm 會得 %s A；漏了 2 會得 %s A。' % (sf(I, 2), sf(Ba * 2 * math.pi * (ra - dr) / MU0, 2), sf(Ba * 2 * math.pi * dr / MU0, 2), sf(I / 2, 2)),
    r'$\dfrac{B_2}{B_1}=\dfrac{r}{r-2.0}$: $\dfrac{25}{15}=\dfrac{r}{r-2.0}$, $r=5.0$ cm. $I=\dfrac{2\pi(0.050)(15\times10^{-6})}{4\pi\times10^{-7}}=%s$ A. Pairing 15 $\mu$T with 3.0 cm gives %s A; pairing 15 $\mu$T with 2.0 cm gives %s A; leaving out the 2 gives %s A.' % (sf(I, 2), sf(Ba * 2 * math.pi * (ra - dr) / MU0, 2), sf(Ba * 2 * math.pi * dr / MU0, 2), sf(I / 2, 2))))

# H5 由偏轉角求電流
th, r, BE = 30.0, 0.030, 4.0e-5
Bwire = BE * math.tan(math.radians(th))
I = Bwire * 2 * math.pi * r / MU0
Q.append(mcn(3,
    r'一條長直導線沿南北方向水平放在桌上，一個小指南針放在導線正上方，指南針中心與導線相距 %s cm。地磁場的水平分量為 %s，指向北。接通電流後，指南針的 N 極向東偏轉了 $%d^\circ$。導線中的電流是多少？%s' % (sf(r * 100, 2), T(BE), th, MU_ZH),
    r'A long straight wire lies horizontally on a table along the north–south direction. A small compass is placed directly above the wire with its centre %s cm from the wire. The horizontal component of the Earth’s field is %s, pointing north. When the current is switched on, the N-pole turns $%d^\circ$ towards the east. What is the current in the wire? %s' % (sf(r * 100, 2), T(BE), th, MU_EN),
    I, [BE * math.sin(math.radians(th)) * 2 * math.pi * r / MU0, BE * math.tan(math.radians(90 - th)) * 2 * math.pi * r / MU0, I / 2, BE * math.cos(math.radians(th)) * 2 * math.pi * r / MU0], lambda x: sf(x, 2) + ' A',
    r'導線的磁場（向東）與地磁場垂直：$B_{\text{導線}}=B_E\tan30^\circ=%s$ T。$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A。用 $\sin30^\circ$ 會得 %s A；用 $\cos30^\circ$ 會得 %s A；用 $\tan60^\circ$ 會得 %s A。' % (sci(Bwire, 3), sf(r, 2), sci(Bwire, 3), sf(I, 2), sf(BE * 0.5 * 2 * math.pi * r / MU0, 2), sf(BE * math.cos(math.radians(30)) * 2 * math.pi * r / MU0, 2), sf(BE * math.tan(math.radians(60)) * 2 * math.pi * r / MU0, 2)),
    r'The wire’s field (east) is perpendicular to the Earth’s field: $B_{\text{wire}}=B_E\tan30^\circ=%s$ T. $I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A. Using $\sin30^\circ$ gives %s A; using $\cos30^\circ$ gives %s A; using $\tan60^\circ$ gives %s A.' % (sci(Bwire, 3), sf(r, 2), sci(Bwire, 3), sf(I, 2), sf(BE * 0.5 * 2 * math.pi * r / MU0, 2), sf(BE * math.cos(math.radians(30)) * 2 * math.pi * r / MU0, 2), sf(BE * math.tan(math.radians(60)) * 2 * math.pi * r / MU0, 2))))

# H6 偏轉 45° 的距離
I, BE = 8.0, 4.0e-5
r45 = MU0 * I / (2 * math.pi * BE)
Q.append(mcn(3,
    r'一條豎直的長直導線載有 %s A 的電流。地磁場的水平分量為 %s，指向北。把一個小指南針放在導線正南面的水平卡紙上，要令 N 極偏離北方 $45^\circ$，指南針應放在離導線多遠處？%s' % (sf(I, 2), T(BE), MU_ZH),
    r'A vertical long straight wire carries a current of %s A. The horizontal component of the Earth’s field is %s, pointing north. A small compass is placed on a horizontal card due south of the wire. How far from the wire should it be placed so that its N-pole deviates $45^\circ$ from north? %s' % (sf(I, 2), T(BE), MU_EN),
    r45, [2 * r45, r45 / 2, r45 * 2 ** 0.5, r45 / 2 ** 0.5], lambda x: sf(x * 100, 2) + ' cm',
    r'在導線南面，導線的磁場向東或向西，與地磁場垂直。偏轉 $45^\circ$ 時 $B_{\text{導線}}=B_E$：$r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}=%s$ m $=%s$ cm。誤以為合磁場等於 $B_E$，令 $B_{\text{導線}}=B_E\sin45^\circ$，會得 %s cm；把分母 $2\pi r$ 寫成 $4\pi r$ 會得 %s cm；漏了 2 會得 %s cm。' % (sf(I, 2), sci(BE), sf(r45, 2), sf(r45 * 100, 2), sf(r45 * 2 ** 0.5 * 100, 2), sf(r45 / 2 * 100, 2), sf(2 * r45 * 100, 2)),
    r'South of the wire, the wire’s field is east or west, perpendicular to the Earth’s field. For $45^\circ$, $B_{\text{wire}}=B_E$: $r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}=%s$ m $=%s$ cm. Wrongly taking the resultant as $B_E$, so that $B_{\text{wire}}=B_E\sin45^\circ$, gives %s cm; writing the denominator $2\pi r$ as $4\pi r$ gives %s cm; leaving out the 2 gives %s cm.' % (sf(I, 2), sci(BE), sf(r45, 2), sf(r45 * 100, 2), sf(r45 * 2 ** 0.5 * 100, 2), sf(r45 / 2 * 100, 2), sf(2 * r45 * 100, 2))))

# H7 變阻器的電阻
emf, Rw, Bt, r = 12.0, 0.40, 6.0e-5, 0.020
I = Bt * 2 * math.pi * r / MU0
Rv = emf / I - Rw
Q.append(mcn(3,
    r'一條長直導線（電阻 %s $\Omega$）與一個變阻器串聯，接到一個 %s V、內阻可略去不計的電池。要令電流在距離導線 %s cm 處產生 %s 的磁場，變阻器的電阻應調至多少？%s' % (sf(Rw, 2), sf(emf, 2), sf(r * 100, 2), T(Bt), MU_ZH),
    r'A long straight wire (resistance %s $\Omega$) is connected in series with a rheostat to a %s V battery of negligible internal resistance. To produce a field of %s at %s cm from the wire, what should the resistance of the rheostat be? %s' % (sf(Rw, 2), sf(emf, 2), T(Bt), sf(r * 100, 2), MU_EN),
    Rv, [emf / I, emf / I + Rw, emf / (I / 2) - Rw, emf / (2 * I) - Rw], lambda x: sf(x, 2) + r' $\Omega$',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A，總電阻 $=\dfrac{%s}{%s}=%s\ \Omega$，變阻器 $=%s-%s=%s\ \Omega$。忘記減去導線電阻會得 %s $\Omega$；把導線電阻加上而不是減去會得 %s $\Omega$；漏了 2（$I=%s$ A）會得 %s $\Omega$。' % (sf(r, 2), sci(Bt), sf(I, 2), sf(emf, 2), sf(I, 2), sf(emf / I, 2), sf(emf / I, 2), sf(Rw, 2), sf(Rv, 2), sf(emf / I, 2), sf(emf / I + Rw, 2), sf(I / 2, 2), sf(emf / (I / 2) - Rw, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A, total resistance $=\dfrac{%s}{%s}=%s\ \Omega$, rheostat $=%s-%s=%s\ \Omega$. Forgetting the wire’s resistance gives %s $\Omega$; adding the wire’s resistance instead of subtracting it gives %s $\Omega$; leaving out the 2 ($I=%s$ A) gives %s $\Omega$.' % (sf(r, 2), sci(Bt), sf(I, 2), sf(emf, 2), sf(I, 2), sf(emf / I, 2), sf(emf / I, 2), sf(Rw, 2), sf(Rv, 2), sf(emf / I, 2), sf(emf / I + Rw, 2), sf(I / 2, 2), sf(emf / (I / 2) - Rw, 2))))

# H8 由磁場求每秒電子數
B, r = 3.2e-9, 0.010
I = B * 2 * math.pi * r / MU0
n = I / E_CH
Q.append(mcn(3,
    r'一束沿直線運動的電子在距離電子束 %s cm 處產生 %s 的磁場。每秒有多少粒電子通過電子束的任何一個截面？（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % (sf(r * 100, 2), T(B), MU_ZH[1:-1]),
    r'A beam of electrons moving in a straight line produces a field of %s at %s cm from the beam. How many electrons pass any cross-section of the beam per second? (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % (T(B), sf(r * 100, 2), MU_EN[1:-1]),
    n, [n / 2, n * 100, 2 * n, n / (2 * math.pi)], lambda x: '$%s$' % sci(x),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A，$n=\dfrac{I}{e}=\dfrac{%s}{1.60\times10^{-19}}=%s$ s$^{-1}$。漏了 2 會得 $%s$；漏了 $2\pi$ 會得 $%s$；把 $r$ 當作 1.0 會得 $%s$。' % (sf(r, 2), sci(B), sci(I), sci(I), sci(n), sci(n / 2), sci(n / (2 * math.pi)), sci(n * 100)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A, $n=\dfrac{I}{e}=\dfrac{%s}{1.60\times10^{-19}}=%s$ s$^{-1}$. Leaving out the 2 gives $%s$; leaving out $2\pi$ gives $%s$; using $r=1.0$ gives $%s$.' % (sf(r, 2), sci(B), sci(I), sci(I), sci(n), sci(n / 2), sci(n / (2 * math.pi)), sci(n * 100))))

# H10 電纜每米發熱功率
B, r, Rpm = 1.2e-4, 0.010, 0.010
I = B * 2 * math.pi * r / MU0
Pm = I ** 2 * Rpm
Q.append(mcn(3,
    r'一條長直電纜每米的電阻為 %s $\Omega$。電流在距離電纜中心 %s cm 處所產生的磁場為 %s。電纜每米產生熱的功率是多少？%s' % (sf(Rpm, 2), sf(r * 100, 2), T(B), MU_ZH),
    r'A long straight cable has a resistance of %s $\Omega$ per metre. The field produced by its current at %s cm from the centre of the cable is %s. What is the rate of heat produced per metre of the cable? %s' % (sf(Rpm, 2), sf(r * 100, 2), T(B), MU_EN),
    Pm, [I * Rpm, (I / 2) ** 2 * Rpm, (2 * I) ** 2 * Rpm, I * Rpm / 2], lambda x: sf(x, 2) + ' W',
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A，$P=I^2R=%s^2\times%s=%s$ W。用 $P=IR$ 會得 %s W；漏了 2（$I=%s$ A）會得 %s W；漏了 2 又用 $P=IR$ 會得 %s W。' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(Rpm, 2), sf(Pm, 2), sf(I * Rpm, 2), sf(I / 2, 2), sf((I / 2) ** 2 * Rpm, 2), sf(I * Rpm / 2, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A, $P=I^2R=%s^2\times%s=%s$ W. Using $P=IR$ gives %s W; leaving out the 2 ($I=%s$ A) gives %s W; making both mistakes gives %s W.' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(Rpm, 2), sf(Pm, 2), sf(I * Rpm, 2), sf(I / 2, 2), sf((I / 2) ** 2 * Rpm, 2), sf(I * Rpm / 2, 2))))

# H11 斜線距離（圖）
I, OP, ang = 5.0, 0.050, 30
rp = OP * math.sin(math.radians(ang))
B = Bw(I, rp)
fz = (PIC + wline(-0.6, 0, 5.4, 0, '$I=%s$ A' % sf(I, 2), 'below', 0.85) + pt(0.6, 0, 'O', 'below') +
      r'\draw[dashed] (0.6,0) -- (%.3f,%.3f);' % (0.6 + 4 * math.cos(math.radians(ang)), 4 * math.sin(math.radians(ang))) +
      pt(0.6 + 4 * math.cos(math.radians(ang)), 4 * math.sin(math.radians(ang)), 'P', 'above') +
      r'\draw (1.6,0) arc[start angle=0,end angle=%d,radius=1.0]; \node at (1.85,0.28) {$%d^\circ$};' % (ang, ang) +
      r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {5.0 cm};' % (0.6 + 2 * math.cos(math.radians(ang)), 2 * math.sin(math.radians(ang))) + END)
Q.append(mcn(3,
    r'一條長直導線放在紙面上，載有 %s A 的電流。O 為導線上的一點，P 為紙面上的一點，OP = 5.0 cm，OP 與導線成 $%d^\circ$（如圖）。電流在 P 點所產生的磁場強度是多少？%s' % (sf(I, 2), ang, MU_ZH),
    r'A long straight wire on the paper carries a current of %s A. O is a point on the wire and P is a point on the paper with OP = 5.0 cm, OP making $%d^\circ$ with the wire (see the figure). What is the field strength produced by the current at P? %s' % (sf(I, 2), ang, MU_EN),
    B, [Bw(I, OP), Bw(I, OP * math.cos(math.radians(ang))), 2 * B, B / 2 * 0 + Bw(I, OP * math.tan(math.radians(ang)))], T,
    r'P 與導線的垂直距離 $r=5.0\sin%d^\circ=%s$ cm。$B=%s=%s$ T。用 5.0 cm 會得 $%s$ T；用 $5.0\cos%d^\circ$ 會得 $%s$ T；用 $5.0\tan%d^\circ$ 會得 $%s$ T。' % (ang, sf(rp * 100, 2), SUB(sf(I, 2), sf(rp, 2)), sci(B), sci(Bw(I, OP)), ang, sci(Bw(I, OP * math.cos(math.radians(ang)))), ang, sci(Bw(I, OP * math.tan(math.radians(ang))))),
    r'The perpendicular distance of P from the wire is $r=5.0\sin%d^\circ=%s$ cm. $B=%s=%s$ T. Using 5.0 cm gives $%s$ T; using $5.0\cos%d^\circ$ gives $%s$ T; using $5.0\tan%d^\circ$ gives $%s$ T.' % (ang, sf(rp * 100, 2), SUB(sf(I, 2), sf(rp, 2)), sci(B), sci(Bw(I, OP)), ang, sci(Bw(I, OP * math.cos(math.radians(ang)))), ang, sci(Bw(I, OP * math.tan(math.radians(ang))))),
    fig=fz))

# =====================================================================
# SQ（30 題：易 9、中 15、難 6）
# =====================================================================
def topview(L, d, pts=(), extra='', N=True, nx=-2.6, ny=0.6, curlab=True):
    s = PIC + wsym(0, 0, d)
    if curlab:
        s += r'\node[above left,inner sep=3pt] at (-0.12,0.12) {$I$};'
    for lab, x, y, pos in pts:
        s += pt(x, y, lab, pos)
    if N:
        s += north(nx, ny, L)
    return s + extra + END


# SQ1 ⊙ 導線，P 右 3.0 cm，Q 左 6.0 cm（易）
I, rP, rQ = 4.5, 0.030, 0.060
BP, BQ = Bw(I, rP), Bw(I, rQ)
assert bdir('U', 'W') == 'S'
f1 = (PIC + wsym(0, 0, 'out') + r'\node[above,inner sep=5pt] at (0,0.15) {$I$};' + pt(1.5, 0, 'P', 'right') + pt(-3.0, 0, 'Q', 'left') +
      dim(0, -0.5, 1.5, -0.5, '3.0 cm', 'below') + dim(-3.0, -0.5, 0, -0.5, '6.0 cm', 'below') + END)
Q.append(sq(1,
    r'圖 1 中，一條長直導線垂直於紙面，載有 %s A 出紙的電流。P 和 Q 為紙面上的點，P 在導線右面 3.0 cm，Q 在導線左面 6.0 cm。%s' % (sf(I, 2), MU_ZH),
    r'In Figure 1, a long straight wire perpendicular to the paper carries a current of %s A out of the paper. P and Q are points on the paper, P being 3.0 cm to the right of the wire and Q 6.0 cm to the left. %s' % (sf(I, 2), MU_EN),
    [P(1, 1, r'在紙面上，電流所產生的磁場線沿順時針還是逆時針方向？', r'On the paper, are the field lines produced by the current clockwise or anticlockwise?',
       r'逆時針（右手拇指指出紙，四指沿逆時針彎曲）', r'Anticlockwise (thumb out of the paper, fingers curl anticlockwise)', '1A'),
     P(2, 3, r'求電流在 P 點所產生的磁場強度。', r'Find the field strength produced by the current at P.',
       r'$B_P=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rP, 2)), sci(BP)),
       r'$B_P=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rP, 2)), sci(BP)), '1M+1A'),
     P(2, 2, r'求電流在 Q 點所產生的磁場的大小及方向。', r'Find the magnitude and direction of the field produced by the current at Q.',
       r'$B_Q=\dfrac{1}{2}B_P=%s$ T \quad 1A\\方向向下（指向紙底）\quad 1A' % sci(BQ),
       r'$B_Q=\dfrac{1}{2}B_P=%s$ T \quad 1A\\directed downwards (towards the bottom of the page) \quad 1A' % sci(BQ), '1A+1A')],
    fig=f1, cap_zh='圖 1', cap_en='Figure 1'))

# SQ2 架空電纜 ⊗ 在地面上方 5.0 m（易）
I, h, BE = 250, 5.0, 5.0e-5
B = Bw(I, h)
f2 = (PIC + ground(-2.6, 2.6) + wsym(0, 2.6, 'in') + r'\node[right,inner sep=5pt] at (0.15,2.6) {%s};' % ('電纜' if True else '') +
      pt(0, 0, 'P', 'below') + dim(-0.6, 0, -0.6, 2.6, '5.0 m', 'left') + END)
f2e = f2.replace('{電纜}', '{cable}')
Q.append(sq(1,
    r'圖 1 顯示一條直流架空電纜的截面。電纜水平懸掛在地面上方 %s m，載有 %d A 入紙的電流。P 為電纜正下方地面上的一點。%s' % (sf(h, 2), I, MU_ZH),
    r'Figure 1 shows the cross-section of a d.c. overhead cable hanging horizontally %s m above the ground and carrying a current of %d A into the paper. P is a point on the ground directly below the cable. %s' % (sf(h, 2), I, MU_EN),
    [P(1, 1, r'電流在 P 點所產生的磁場方向為何？', r'What is the direction of the field produced by the current at P?',
       r'向左', r'To the left', '1A'),
     P(2, 3, r'求電流在 P 點所產生的磁場強度。', r'Find the field strength produced by the current at P.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(h, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(h, 2)), sci(B)), '1M+1A'),
     P(1, 2, r'地磁場的強度約為 %s。電流在 P 點的磁場是地磁場的幾分之幾？' % T(BE), r'The Earth’s field is about %s. What fraction of the Earth’s field is the field of the current at P?' % T(BE),
       r'$\dfrac{%s}{%s}=\dfrac{1}{5}$ \quad 1A' % (sci(B), sci(BE)), r'$\dfrac{%s}{%s}=\dfrac{1}{5}$ \quad 1A' % (sci(B), sci(BE)), '1A')],
    fig_zh=f2, fig_en=f2e, cap_zh='圖 1', cap_en='Figure 1'))

# SQ3 紙面上豎直導線，電流向上，X 左 2.0 cm，Y 右 4.0 cm（易）
I, rX, rY = 8.0, 0.020, 0.040
BX, BY = Bw(I, rX), Bw(I, rY)
assert bdir('N', 'W') == 'U' and bdir('N', 'E') == 'D'
f3 = (PIC + wline(0, -1.8, 0, 1.8, '$I$', 'right', 0.6) + pt(-1.0, 0, 'X', 'left') + pt(2.0, 0, 'Y', 'right') +
      r'\draw[gray] (-1.0,-0.15) -- (-1.0,-2.15) (2.0,-0.15) -- (2.0,-2.15) (0,-1.85) -- (0,-2.15);' + dim(-1.0, -2.1, 0, -2.1, '2.0 cm', 'below') + dim(0, -2.1, 2.0, -2.1, '4.0 cm', 'below') + END)
Q.append(sq(1,
    r'圖 1 中，一條長直導線放在紙面上，載有 %s A 向上的電流。X 在導線左面 2.0 cm，Y 在導線右面 4.0 cm。%s' % (sf(I, 2), MU_ZH),
    r'In Figure 1, a long straight wire on the paper carries an upward current of %s A. X is 2.0 cm to the left of the wire and Y is 4.0 cm to the right. %s' % (sf(I, 2), MU_EN),
    [P(2, 2, r'用 ⊙（出紙）或 ⊗（入紙）表示電流在 X 和 Y 所產生的磁場方向。', r'Use ⊙ (out of the paper) or ⊗ (into the paper) to show the direction of the field produced by the current at X and at Y.',
       r'X：⊙ \quad 1A\\Y：⊗ \quad 1A', r'X: ⊙ \quad 1A\\Y: ⊗ \quad 1A', '1A+1A'),
     P(2, 3, r'求電流在 X 所產生的磁場強度。', r'Find the field strength produced by the current at X.',
       r'$B_X=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rX, 2)), sci(BX)), r'$B_X=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rX, 2)), sci(BX)), '1M+1A'),
     P(1, 2, r'不用公式，寫出電流在 Y 所產生的磁場強度，並說明原因。', r'Without using the formula, write down the field strength produced by the current at Y and explain.',
       r'Y 的距離是 X 的 2 倍，$B\propto\dfrac{1}{r}$，$B_Y=%s$ T \quad 1A' % sci(BY), r'Y is twice as far as X and $B\propto\dfrac{1}{r}$, so $B_Y=%s$ T \quad 1A' % sci(BY), '1A')],
    fig=f3, cap_zh='圖 1', cap_en='Figure 1'))

# SQ4 卡紙上的指南針（易，圖）
I, r = 5.0, 0.025
B = Bw(I, r)
assert bdir('U', 'N') == 'W'
Q.append(sq(1,
    r'圖 1 中，一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。一個小指南針放在卡紙上導線的正北面，與導線相距 %s cm。%s' % (sf(I, 2), sf(r * 100, 2), MU_ZH),
    r'In Figure 1, a vertical long straight wire passes through a horizontal card and carries an upward current of %s A. A small compass is on the card due north of the wire, %s cm from it. %s' % (sf(I, 2), sf(r * 100, 2), MU_EN),
    [P(1, 2, r'電流在指南針處所產生的磁場指向哪方？', r'In which direction does the field of the current at the compass point?',
       r'向西（俯視時電流出紙，磁場線逆時針）\quad 1A', r'West (seen from above the current is out of the paper and the field lines are anticlockwise) \quad 1A', '1A'),
     P(2, 3, r'求電流在指南針處所產生的磁場強度。', r'Find the field strength produced by the current at the compass.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(B)), '1M+1A'),
     P(2, 2, r'若把電流加倍，同時把指南針沿同一方向移至與導線相距 %s cm 處，電流在指南針處的磁場會怎樣？說明原因。' % sf(2 * r * 100, 2), r'If the current is doubled and the compass is moved in the same direction to %s cm from the wire, what happens to the field of the current at the compass? Explain.' % sf(2 * r * 100, 2),
       r'$B\propto\dfrac{I}{r}$，$I$ 和 $r$ 都加倍，比值不變 \quad 1M\\磁場不變，仍為 $%s$ T \quad 1A' % sci(B), r'$B\propto\dfrac{I}{r}$; both $I$ and $r$ are doubled so the ratio is unchanged \quad 1M\\The field is unchanged, still $%s$ T \quad 1A' % sci(B), '1M+1A')],
    **figs(compass_setup, '$%s$ cm' % sf(r * 100, 2)), cap_zh='圖 1', cap_en='Figure 1'))

# SQ5 數據表（易）：四條導線，B ∝ I/r
rows5 = [('P', 2.0, 1.0), ('Q', 4.0, 2.0), ('R', 6.0, 2.0), ('S', 3.0, 4.0)]
B5v = [Bw(I_, r_ / 100) * 1e6 for _, I_, r_ in rows5]
assert [round(x, 9) for x in B5v] == [40, 40, 60, 15]
k5 = [b_ * 1e-6 * (r_ / 100) / I_ for b_, (_, I_, r_) in zip(B5v, rows5)]
assert all(abs(x - 2.0e-7) < 1e-18 for x in k5)
r5x = 2.0e-7 * 5.0 / 25e-6
tb5_zh = tabfig([r'導線', r'$I$ / A', r'$r$ / cm', r'$B$ / $\mu$T'], [[n_, sf(I_, 2), sf(r_, 2), sf(b_, 2)] for (n_, I_, r_), b_ in zip(rows5, B5v)], spec='|c|c|c|c|')
tb5_en = tabfig([r'Wire', r'$I$ / A', r'$r$ / cm', r'$B$ / $\mu$T'], [[n_, sf(I_, 2), sf(r_, 2), sf(b_, 2)] for (n_, I_, r_), b_ in zip(rows5, B5v)], spec='|c|c|c|c|')
Q.append(sq(1,
    r'下表顯示四條長直導線 P、Q、R、S 的電流 $I$，以及電流在距離導線 $r$ 處所產生的磁場強度 $B$。%s' % MU_ZH,
    r'The table shows the currents $I$ in four long straight wires P, Q, R and S, and the field strength $B$ produced by each current at a distance $r$ from the wire. %s' % MU_EN,
    [P(2, 3, r'利用表中數據，說明 $B$ 與 $\dfrac{I}{r}$ 成正比。', r'Use the data to show that $B$ is directly proportional to $\dfrac{I}{r}$.',
       r'計算 $\dfrac{Br}{I}$：每條導線都是 $2.0\times10^{-7}$ T m A$^{-1}$（或 $20\ \mu$T cm A$^{-1}$）\quad 1M\\$\dfrac{Br}{I}$ 為常數，故 $B\propto\dfrac{I}{r}$ \quad 1A',
       r'Calculate $\dfrac{Br}{I}$: $2.0\times10^{-7}$ T m A$^{-1}$ (or $20\ \mu$T cm A$^{-1}$) for every wire \quad 1M\\$\dfrac{Br}{I}$ is constant, so $B\propto\dfrac{I}{r}$ \quad 1A', '1M+1A'),
     P(2, 3, r'另一條長直導線載有 5.0 A 的電流。在距離導線多遠處，電流所產生的磁場強度是 25 $\mu$T？', r'Another long straight wire carries a current of 5.0 A. At what distance from the wire is the field strength due to the current 25 $\mu$T?',
       r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(5.0)}{2\pi(25\times10^{-6})}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r5x, 2),
       r'$r=\dfrac{\mu_0I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(5.0)}{2\pi(25\times10^{-6})}$ \quad 1M\\$=%s$ m \quad 1A' % sf(r5x, 2), '1M+1A'),
     P(1, 1, r'表中哪兩條導線的數據可直接顯示：距離相同時，$B$ 與 $I$ 成正比？', r'Which two wires in the table directly show that, at the same distance, $B$ is directly proportional to $I$?',
       r'Q 和 R（$r$ 同為 2.0 cm，$I$ 由 4.0 A 變為 6.0 A，$B$ 由 40 $\mu$T 變為 60 $\mu$T）\quad 1A', r'Q and R (both at $r=2.0$ cm; $I$ goes from 4.0 A to 6.0 A and $B$ from 40 $\mu$T to 60 $\mu$T) \quad 1A', '1A')],
    fig_zh=tb5_zh, fig_en=tb5_en, cap_zh='表 1', cap_en='Table 1'))

# SQ6 升降機電纜（易）
I, r = 50, 0.50
B = Bw(I, r)
Q.append(sq(1,
    r'升降機槽內一條豎直的長直電纜載有 %d A 向下的直流電流。%s' % (I, MU_ZH),
    r'A vertical long straight cable in a lift shaft carries a downward d.c. current of %d A. %s' % (I, MU_EN),
    [P(1, 1, r'由上方俯視，電流所產生的磁場線沿順時針還是逆時針方向？', r'Seen from above, are the field lines produced by the current clockwise or anticlockwise?',
       r'順時針（俯視時電流入紙，即 ⊗）\quad 1A', r'Clockwise (seen from above the current is into the paper, ⊗) \quad 1A', '1A'),
     P(2, 3, r'求電流在距離電纜 %s m 處所產生的磁場強度。' % sf(r, 2), r'Find the field strength produced by the current at %s m from the cable.' % sf(r, 2),
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B)), '1M+1A'),
     P(1, 1, r'在距離電纜多遠處，磁場強度是 (b) 部答案的一半？', r'At what distance from the cable is the field strength half of the answer to (b)?',
       r'%s m \quad 1A' % sf(2 * r, 2), r'%s m \quad 1A' % sf(2 * r, 2), '1A')]))

# SQ7 電子束（易）
n, r = 3.0e15, 0.015
I = n * E_CH
B = Bw(I, r)
Q.append(sq(1,
    r'在一支真空管內，一束電子沿直線向左運動，每秒有 $3.0\times10^{15}$ 粒電子通過。把電子束當作長直導線。（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % MU_ZH[1:-1],
    r'In a vacuum tube, a beam of electrons moves to the left in a straight line, with $3.0\times10^{15}$ electrons passing every second. Treat the beam as a long straight wire. (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % MU_EN[1:-1],
    [P(1, 1, r'電子束相當於向哪方的電流？', r'The beam is equivalent to a current in which direction?',
       r'向右（電子帶負電）\quad 1A', r'To the right (electrons are negative) \quad 1A', '1A'),
     P(2, 2, r'求電子束的電流。', r'Find the current of the beam.',
       r'$I=ne=(3.0\times10^{15})(1.60\times10^{-19})$ \quad 1M\\$=%s$ A \quad 1A' % sci(I), r'$I=ne=(3.0\times10^{15})(1.60\times10^{-19})$ \quad 1M\\$=%s$ A \quad 1A' % sci(I), '1M+1A'),
     P(2, 3, r'求電子束在距離它 %s cm 處所產生的磁場強度。' % sf(r * 100, 2), r'Find the field strength produced by the beam at %s cm from it.' % sf(r * 100, 2),
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sci(I), sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sci(I), sf(r, 2)), sci(B)), '1M+1A')]))

# SQ8 電路（易，圖）
emf, R, r = 6.0, 3.0, 0.010
I = emf / R
B = Bw(I, r)
assert bdir('E', 'N') == 'U'
Q.append(sq(1,
    r'圖 1 的電路中，電池的電動勢為 %s V，內阻可略去不計；電阻器的電阻為 %s $\Omega$；頂邊是一段長直導線，電阻可略去不計，電流方向如圖所示。P 在長直導線上方 1.0 cm。%s' % (sf(emf, 2), sf(R, 2), MU_ZH),
    r'In the circuit of Figure 1, the battery has an e.m.f. of %s V and negligible internal resistance; the resistor is %s $\Omega$; the top side is a long straight wire of negligible resistance, with the current in the direction shown. P is 1.0 cm above the long straight wire. %s' % (sf(emf, 2), sf(R, 2), MU_EN),
    [P(1, 2, r'求電路中的電流。', r'Find the current in the circuit.',
       r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(emf, 2), sf(R, 2), sf(I, 2)), r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(emf, 2), sf(R, 2), sf(I, 2)), '1A'),
     P(2, 3, r'求長直導線中的電流在 P 點所產生的磁場強度。（只考慮頂邊的導線）', r'Find the field strength produced at P by the current in the long straight wire. (Consider the top wire only.)',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(B)), '1M+1A'),
     P(1, 1, r'該磁場的方向是出紙還是入紙？', r'Is this field out of or into the paper?',
       r'出紙 \quad 1A', r'Out of the paper \quad 1A', '1A')],
    **figs(circuit, emf='%s V' % sf(emf, 2), R_lab=r'%s $\Omega$' % sf(R, 2), P=('P', '1.0 cm')), cap_zh='圖 1', cap_en='Figure 1'))

# SQ9 B 對 I 線圖（易，圖）
r9 = 0.025
k9 = MU0 / (2 * math.pi * r9)  # T/A
g9 = graph(5, 40, 5, 4, r'$I$ / A', r'$B$ / $\mu$T', pts=[(i, k9 * i * 1e6) for i in range(1, 6)], line=((0, 0), (5, k9 * 5 * 1e6)))
Q.append(sq(1,
    r'P 點與一條長直導線的距離固定。改變導線中的電流 $I$，電流在 P 點所產生的磁場 $B$ 與 $I$ 的關係如圖 1。%s' % MU_ZH,
    r'Point P is at a fixed distance from a long straight wire. The current $I$ is varied, and the field $B$ produced by the current at P is shown against $I$ in Figure 1. %s' % MU_EN,
    [P(1, 2, r'圖 1 顯示 $B$ 與 $I$ 有甚麼關係？說明原因。', r'What relationship between $B$ and $I$ does Figure 1 show? Explain.',
       r'線圖是穿過原點的直線，故 $B$ 與 $I$ 成正比 \quad 1', r'The graph is a straight line through the origin, so $B\propto I$ \quad 1', '1'),
     P(1, 2, r'求線圖的斜率（以 T A$^{-1}$ 為單位）。', r'Find the slope of the graph in T A$^{-1}$.',
       r'斜率 $=\dfrac{40\times10^{-6}}{5}=%s$ T A$^{-1}$ \quad 1A' % sci(k9), r'Slope $=\dfrac{40\times10^{-6}}{5}=%s$ T A$^{-1}$ \quad 1A' % sci(k9), '1A'),
     P(2, 3, r'求 P 點與導線的距離。', r'Find the distance between P and the wire.',
       r'斜率 $=\dfrac{\mu_0}{2\pi r}$，$r=\dfrac{4\pi\times10^{-7}}{2\pi(%s)}$ \quad 1M\\$=%s$ m（%s cm）\quad 1A' % (sci(k9), sf(r9, 2), sf(r9 * 100, 2)),
       r'Slope $=\dfrac{\mu_0}{2\pi r}$, $r=\dfrac{4\pi\times10^{-7}}{2\pi(%s)}$ \quad 1M\\$=%s$ m (%s cm) \quad 1A' % (sci(k9), sf(r9, 2), sf(r9 * 100, 2)), '1M+1A')],
    fig=g9, cap_zh='圖 1', cap_en='Figure 1'))

# SQ10 指南針在豎直導線北面（中）
I, r, BE = 5.0, 0.020, 4.0e-5
Bwire = Bw(I, r)
th10 = math.degrees(math.atan(Bwire / BE))
assert abs(Bwire - 5.0e-5) < 1e-12 and bdir('U', 'N') == 'W' and bdir('D', 'N') == 'E' and sf(th10, 2) == '51'
Q.append(sq(2,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。一個小指南針放在卡紙上導線正北面 %s cm 處。地磁場的水平分量為 %s，指向北。%s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries an upward current of %s A. A small compass is placed on the card %s cm due north of the wire. The horizontal component of the Earth’s field is %s, pointing north. %s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_EN),
    [P(1, 1, r'電流在指南針處所產生的磁場指向哪方？', r'In which direction does the field of the current at the compass point?',
       r'向西 \quad 1A', r'West \quad 1A', '1A'),
     P(2, 3, r'求該磁場的強度。', r'Find the strength of this field.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), '1M+1A'),
     P(2, 3, r'指南針靜止時，N 極指向哪方？', r'When the compass comes to rest, in which direction does its N-pole point?',
       r'$\tan\theta=\dfrac{%s}{%s}=1.25$ \quad 1M\\$\theta=%s^\circ$，北偏西 $%s^\circ$ \quad 1A' % (sci(Bwire), sci(BE), sf(th10, 2), sf(th10, 2)), r'$\tan\theta=\dfrac{%s}{%s}=1.25$ \quad 1M\\$\theta=%s^\circ$, i.e. $%s^\circ$ west of north \quad 1A' % (sci(Bwire), sci(BE), sf(th10, 2), sf(th10, 2)), '1M+1A'),
     P(1, 1, r'若把電流反向，指南針的 N 極指向哪方？', r'If the current is reversed, in which direction does the N-pole point?',
       r'北偏東 $%s^\circ$ \quad 1A' % sf(th10, 2), r'$%s^\circ$ east of north \quad 1A' % sf(th10, 2), '1A')]))

# SQ11 與地磁場的零磁場點（中，圖）
I, BE = 7.0, 3.5e-5
r0 = MU0 * I / (2 * math.pi * BE)
assert bdir('D', 'E') == 'S'
f11 = lambda L: topview(L, 'in', nx=-2.2, ny=-0.4, extra=r'\node[right,font=\footnotesize,align=left] at (0.4,-0.9) {%s};' % ('（俯視圖）' if L == 'zh' else '(top view)'))
Q.append(sq(2,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向下的電流。圖 1 為卡紙的俯視圖。地磁場的水平分量為 %s，指向北；只考慮這個分量。卡紙上有一點 X，該處的合磁場為零。%s' % (sf(I, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries a downward current of %s A. Figure 1 is a top view of the card. The horizontal component of the Earth’s field is %s, pointing north; consider only this component. At a point X on the card the resultant field is zero. %s' % (sf(I, 2), T(BE), MU_EN),
    [P(1, 2, r'在 X 點，電流所產生的磁場的方向及大小須符合甚麼條件？', r'At X, what conditions must the field of the current satisfy?',
       r'方向向南，大小等於 %s \quad 1' % T(BE), r'It must point south with magnitude %s \quad 1' % T(BE), '1'),
     P(1, 1, r'X 在導線的哪一面（北、南、東或西）？', r'On which side of the wire (north, south, east or west) is X?',
       r'東面（俯視時電流入紙，磁場線順時針，東面的磁場向南）\quad 1A', r'East (seen from above the current is into the paper; the clockwise field points south on the east side) \quad 1A', '1A'),
     P(2, 3, r'求 X 與導線的距離。', r'Find the distance of X from the wire.',
       r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(I, 2), sci(BE), sf(r0, 2)),
       r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(I, 2), sci(BE), sf(r0, 2)), '1M+1A'),
     P(1, 1, r'若電流增至 %s A，X 的位置會怎樣改變？' % sf(2 * I, 2), r'If the current is increased to %s A, how does the position of X change?' % sf(2 * I, 2),
       r'仍在東面，距離加倍至 %s m \quad 1A' % sf(2 * r0, 2), r'Still on the east side, at twice the distance, %s m \quad 1A' % sf(2 * r0, 2), '1A')],
    **figs(f11), cap_zh='圖 1', cap_en='Figure 1'))

# SQ12 B 對 1/r 線圖（中，圖）
I12 = 8.0
k12 = MU0 * I12 / (2 * math.pi) * 1e6  # μT per m^-1
pts12 = [(10, 16.6), (20, 31.4), (30, 48.6), (40, 63.4), (50, 80.4)]
g12 = graph(50, 80, 5, 4, r'$\dfrac{1}{r}$ / m$^{-1}$', r'$B$ / $\mu$T', pts=pts12, line=((0, 0), (50, k12 * 50)))
Q.append(sq(2,
    r'圖 1 顯示一條長直導線在不同距離 $r$ 處所產生的磁場強度 $B$ 對 $\dfrac{1}{r}$ 的數據點及最佳擬合直線。%s' % MU_ZH,
    r'Figure 1 shows data points of the field strength $B$ produced by a long straight wire at different distances $r$, plotted against $\dfrac{1}{r}$, with the best-fit line. %s' % MU_EN,
    [P(1, 2, r'線圖顯示 $B$ 與 $r$ 有甚麼關係？', r'What relationship between $B$ and $r$ does the graph show?',
       r'穿過原點的直線，$B\propto\dfrac{1}{r}$（$B$ 與 $r$ 成反比）\quad 1', r'A straight line through the origin: $B\propto\dfrac{1}{r}$ ($B$ inversely proportional to $r$) \quad 1', '1'),
     P(3, 4, r'利用線圖的斜率，求導線中的電流。', r'Use the slope of the graph to find the current in the wire.',
       r'斜率 $=\dfrac{80\times10^{-6}}{50}=1.6\times10^{-6}$ T m \quad 1A\\斜率 $=\dfrac{\mu_0 I}{2\pi}$，$I=\dfrac{2\pi(1.6\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I12, 2),
       r'Slope $=\dfrac{80\times10^{-6}}{50}=1.6\times10^{-6}$ T m \quad 1A\\Slope $=\dfrac{\mu_0 I}{2\pi}$, $I=\dfrac{2\pi(1.6\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I12, 2), '1A+1M+1A'),
     P(1, 2, r'利用線圖，估計在 $r=4.0$ cm 處的 $B$。', r'Use the graph to estimate $B$ at $r=4.0$ cm.',
       r'$\dfrac{1}{r}=25$ m$^{-1}$，$B=%s\ \mu$T \quad 1A' % sf(k12 * 25, 2), r'$\dfrac{1}{r}=25$ m$^{-1}$, $B=%s\ \mu$T \quad 1A' % sf(k12 * 25, 2), '1A')],
    fig=g12, cap_zh='圖 1', cap_en='Figure 1'))

# SQ13 指南針與牆內直流電纜（中）
I, r, BE, frac = 30, 0.10, 4.0e-5, 0.10
B = Bw(I, r)
rmin = MU0 * I / (2 * math.pi * frac * BE)
Q.append(sq(2,
    r'一條太陽能發電系統的直流電纜藏在牆內，載有 %d A 的電流。一名工人把一個小指南針放在距離電纜 %s cm 處，想用它判斷北方。地磁場的水平分量約為 %s。%s' % (I, sf(r * 100, 2), T(BE), MU_ZH),
    r'A d.c. cable of a solar power system is hidden in a wall and carries a current of %d A. A worker places a small compass %s cm from the cable to find north. The horizontal component of the Earth’s field is about %s. %s' % (I, sf(r * 100, 2), T(BE), MU_EN),
    [P(2, 3, r'求電流在指南針處所產生的磁場強度。', r'Find the field strength produced by the current at the compass.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B)), '1M+1A'),
     P(2, 3, r'解釋為何指南針在這位置可能指示錯誤的北方。', r'Explain why the compass may show the wrong north at this position.',
       r'電纜的磁場比地磁場還大 \quad 1\\指南針沿兩者的合磁場方向排列，合磁場的方向與地磁場不同，故指示的「北」有偏差 \quad 1',
       r'The field of the cable is even larger than the Earth’s field \quad 1\\The needle lines up with the resultant of the two fields, whose direction differs from the Earth’s field, so the ‘north’ shown is wrong \quad 1', '1+1'),
     P(2, 3, r'指南針最少要離電纜多遠，電纜的磁場才不超過地磁場水平分量的 10\%？', r'How far from the cable must the compass be so that the field of the cable is at most 10\% of the horizontal component of the Earth’s field?',
       r'$B=0.10\times%s=%s$ T，$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(BE), sci(frac * BE), I, sci(frac * BE), sf(rmin, 2)),
       r'$B=0.10\times%s=%s$ T, $r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(BE), sci(frac * BE), I, sci(frac * BE), sf(rmin, 2)), '1M+1A')]))

# SQ14 粗電纜表面及外面的點（中，圖）
I, a, d2 = 40, 0.0080, 0.016
B1 = Bw(I, a)
B2 = Bw(I, a + d2)


def f14(L):
    zh = L == 'zh'
    s = PIC + r'\draw[thick,fill=gray!15] (0,0) circle (0.8);' + wsym(0, 0, 'out', 0.18)
    s += pt(0.8, 0, 'P', 'above right') + pt(2.4, 0, 'Q', 'above right')
    s += r'\draw[gray,dashed] (0.2,0) -- (2.4,0);'
    s += r'\draw[gray] (0.8,-0.1) -- (0.8,-0.7) (2.4,-0.1) -- (2.4,-0.7);' + dim(0.8, -0.55, 2.4, -0.55, '1.6 cm', 'below')
    s += r'\node[below,font=\footnotesize] at (0,-0.85) {%s};' % ('電纜（截面）' if zh else 'cable (cross-section)')
    s += r'\draw[gray!60!black] (-0.141,0.141) -- (-0.566,0.566); \draw[gray!60!black] (-0.566,0.566) -- (-1.0,1.0); \node[above left,inner sep=1pt,font=\footnotesize] at (-1.0,1.0) {%s};' % ('半徑 0.80 cm' if zh else 'radius 0.80 cm')
    return s + END


Q.append(sq(2,
    r'圖 1 顯示一條粗圓柱形電纜的截面，電纜半徑為 0.80 cm，載有 %d A 出紙的穩定電流。P 點在電纜表面上，Q 點在 P 的外面、離電纜表面 1.6 cm，P、Q 與電纜中心在同一直線上。把電纜當作長直導線。%s' % (I, MU_ZH),
    r'Figure 1 shows the cross-section of a thick cylindrical cable of radius 0.80 cm carrying a steady current of %d A out of the paper. Point P is on the surface of the cable and point Q is beyond P, 1.6 cm from the surface; P, Q and the centre of the cable lie on a straight line. Treat the cable as a long straight wire. %s' % (I, MU_EN),
    [P(1, 1, r'P 點與電纜中心軸的距離是多少？', r'What is the distance of P from the axis of the cable?',
       r'0.80 cm（$=8.0\times10^{-3}$ m）\quad 1A', r'0.80 cm ($=8.0\times10^{-3}$ m) \quad 1A', '1A'),
     P(2, 3, r'求電流在 P 點所產生的磁場強度。', r'Find the field strength produced by the current at P.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, r'8.0\times10^{-3}'), sci(B1)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, r'8.0\times10^{-3}'), sci(B1)), '1M+1A'),
     P(2, 3, r'求電流在 Q 點所產生的磁場強度。', r'Find the field strength produced by the current at Q.',
       r'$r=0.80+1.6=2.4$ cm \quad 1M\\$B=%s\times\dfrac{0.80}{2.4}=%s$ T \quad 1A' % (sci(B1), sci(B2)), r'$r=0.80+1.6=2.4$ cm \quad 1M\\$B=%s\times\dfrac{0.80}{2.4}=%s$ T \quad 1A' % (sci(B1), sci(B2)), '1M+1A')],
    **figs(f14), cap_zh='圖 1', cap_en='Figure 1'))

# SQ15 B 對 I 數據表，有異常讀數（中，表）
r15 = 0.020
Is = [1.0, 2.0, 3.0, 4.0, 5.0]
Bt = [Bw(i, r15) * 1e6 for i in Is]
Bsh = list(Bt)
Bsh[3] = 44.0
tb15 = tabfig([r'$I$ / A'] + [sf(x, 2) for x in Is], [[r'$B$ / $\mu$T'] + [sf(x, 2) for x in Bsh]])
mu15 = 2 * math.pi * r15 * 10e-6
Q.append(sq(2,
    r'P 點與一條長直導線相距 %s cm。表 1 列出導線中不同電流 $I$ 時，電流在 P 點所產生的磁場 $B$，其中一個數值抄錯了。' % sf(r15 * 100, 2),
    r'Point P is %s cm from a long straight wire. Table 1 lists the field $B$ produced at P for different currents $I$ in the wire; one of the values has been copied wrongly.' % sf(r15 * 100, 2),
    [P(1, 1, r'哪一個數值抄錯了？', r'Which value has been copied wrongly?',
       r'$I=4.0$ A 時的 44 $\mu$T（應為 40 $\mu$T）\quad 1A', r'44 $\mu$T at $I=4.0$ A (it should be 40 $\mu$T) \quad 1A', '1A'),
     P(2, 3, r'利用其他數據，求 $\mu_0$ 的實驗值。', r'Use the other data to find an experimental value of $\mu_0$.',
       r'$\dfrac{B}{I}=10\ \mu$T A$^{-1}$，$\mu_0=2\pi r\dfrac{B}{I}=2\pi(%s)(1.0\times10^{-5})$ \quad 1M\\$=%s$ T m A$^{-1}$ \quad 1A' % (sf(r15, 2), sci(mu15, 3)),
       r'$\dfrac{B}{I}=10\ \mu$T A$^{-1}$, $\mu_0=2\pi r\dfrac{B}{I}=2\pi(%s)(1.0\times10^{-5})$ \quad 1M\\$=%s$ T m A$^{-1}$ \quad 1A' % (sf(r15, 2), sci(mu15, 3)), '1M+1A'),
     P(1, 2, r'解釋為何 $\dfrac{B}{I}$ 應為常數。', r'Explain why $\dfrac{B}{I}$ should be constant.',
       r'$B=\dfrac{\mu_0 I}{2\pi r}$，$r$ 不變，故 $\dfrac{B}{I}=\dfrac{\mu_0}{2\pi r}$ 是常數 \quad 1', r'$B=\dfrac{\mu_0 I}{2\pi r}$ with $r$ fixed, so $\dfrac{B}{I}=\dfrac{\mu_0}{2\pi r}$ is constant \quad 1', '1'),
     P(1, 1, r'預測電流為 6.0 A 時 P 點的磁場。', r'Predict the field at P when the current is 6.0 A.',
       r'60 $\mu$T \quad 1A', r'60 $\mu$T \quad 1A', '1A')],
    fig=tb15, cap_zh='表 1', cap_en='Table 1'))

# SQ16 母線與心臟起搏器（中）
I, Bl = 2000, 0.50e-3
r1 = MU0 * I / (2 * math.pi * Bl)
r2 = r1 * 1.25
assert bdir('U', 'W') == 'S'
Q.append(sq(2,
    r'一間工廠的一條豎直長直母線載有 %d A 向上的直流電流。為安全起見，裝有心臟起搏器的工人所處的磁場不可超過 0.50 mT。%s' % (I, MU_ZH),
    r'In a factory, a vertical long straight busbar carries an upward d.c. current of %d A. For safety, a worker with a heart pacemaker must not be in a field stronger than 0.50 mT. %s' % (I, MU_EN),
    [P(2, 3, r'求工人與母線的最小距離。', r'Find the minimum distance between the worker and the busbar.',
       r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(5.0\times10^{-4})}$ \quad 1M\\$=%s$ m \quad 1A' % (I, sf(r1, 2)), r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(5.0\times10^{-4})}$ \quad 1M\\$=%s$ m \quad 1A' % (I, sf(r1, 2)), '1M+1A'),
     P(2, 2, r'若電流增加 25\%，最小距離變為多少？', r'If the current increases by 25\%, what is the new minimum distance?',
       r'$r\propto I$ \quad 1M\\$r=1.25\times%s=%s$ m \quad 1A' % (sf(r1, 2), sf(r2, 2)), r'$r\propto I$ \quad 1M\\$r=1.25\times%s=%s$ m \quad 1A' % (sf(r1, 2), sf(r2, 2)), '1M+1A'),
     P(1, 1, r'一名工人站在母線的正西面。由上方俯視，電流在工人處所產生的磁場指向哪方？', r'A worker stands due west of the busbar. Seen from above, in which direction does the field of the current at the worker point?',
       r'向南 \quad 1A', r'South \quad 1A', '1A')]))

# SQ17 電車架空電纜（中，圖）
I, h, ht = 550, 5.5, 1.5
Bg, Bh = Bw(I, h), Bw(I, h - ht)
assert bdir('D', 'S') == 'W'


def f17(L):
    zh = L == 'zh'
    s = PIC + ground(-2.8, 2.8) + wsym(0, 2.75, 'in') + r'\node[right,inner sep=5pt] at (0.15,2.75) {%s};' % ('電纜' if zh else 'cable')
    s += pt(0, 0, 'P', 'above left') + pt(0, 0.75, 'H', 'right')
    s += dim(-0.9, 0, -0.9, 2.75, '5.5 m', 'left') + dim(0.9, 0, 0.9, 0.75, '1.5 m', 'right')
    s += r'\draw[gray,dashed] (0,0) -- (0,2.5);'
    return s + END


Q.append(sq(2,
    r'圖 1 顯示一條電車直流架空電纜的截面。電纜在路面上方 %s m，載有 %d A 入紙的電流。P 為電纜正下方路面上的一點，H 在 P 的正上方 %s m（相當於一名行人頭頂的高度）。%s' % (sf(h, 2), I, sf(ht, 2), MU_ZH),
    r'Figure 1 shows the cross-section of a d.c. overhead tram cable %s m above the road, carrying a current of %d A into the paper. P is a point on the road directly below the cable, and H is %s m directly above P (about the height of a pedestrian’s head). %s' % (sf(h, 2), I, sf(ht, 2), MU_EN),
    [P(2, 3, r'求電流在 P 點所產生的磁場強度。', r'Find the field strength produced by the current at P.',
       r'$B_P=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(h, 2)), sci(Bg)), r'$B_P=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(h, 2)), sci(Bg)), '1M+1A'),
     P(2, 3, r'求電流在 H 點所產生的磁場強度。', r'Find the field strength produced by the current at H.',
       r'$r=5.5-1.5=4.0$ m \quad 1M\\$B_H=%s$ T \quad 1A' % sci(Bh), r'$r=5.5-1.5=4.0$ m \quad 1M\\$B_H=%s$ T \quad 1A' % sci(Bh), '1M+1A'),
     P(1, 1, r'電流在 H 點所產生的磁場方向為何？', r'What is the direction of the field produced by the current at H?',
       r'向左 \quad 1A', r'To the left \quad 1A', '1A')],
    **figs(f17), cap_zh='圖 1', cap_en='Figure 1'))

# SQ18 導線在指南針下方（中）
I, r, BE = 3.0, 0.020, 4.0e-5
Bwire = Bw(I, r)
Bres = math.hypot(Bwire, BE)
th = math.degrees(math.atan(Bwire / BE))
assert bdir('N', 'U') == 'E'
Q.append(sq(2,
    r'一條長直導線沿南北方向水平放在桌上，載有 %s A 向北的電流。一個小指南針放在導線正上方，指南針中心與導線相距 %s cm。地磁場的水平分量為 %s，指向北。%s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_ZH),
    r'A long straight wire lies horizontally on a table along the north–south direction and carries a current of %s A to the north. A small compass is placed directly above the wire, its centre %s cm from the wire. The horizontal component of the Earth’s field is %s, pointing north. %s' % (sf(I, 2), sf(r * 100, 2), T(BE), MU_EN),
    [P(1, 1, r'電流在指南針處所產生的磁場指向哪方？', r'In which direction does the field of the current at the compass point?',
       r'向東 \quad 1A', r'East \quad 1A', '1A'),
     P(2, 3, r'求該磁場的強度。', r'Find the strength of this field.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), '1M+1A'),
     P(2, 3, r'求指南針處合磁場的大小，以及指南針 N 極偏離北方的角度。', r'Find the magnitude of the resultant field at the compass and the angle by which the N-pole deviates from north.',
       r'$B_{\text{合}}=\sqrt{(%s)^2+(%s)^2}=%s$ T \quad 1A\\$\tan\theta=\dfrac{3.0}{4.0}$，$\theta=%s^\circ$（北偏東）\quad 1A' % (sci(Bwire), sci(BE), sci(Bres), sf(th, 2)),
       r'$B_{\text{res}}=\sqrt{(%s)^2+(%s)^2}=%s$ T \quad 1A\\$\tan\theta=\dfrac{3.0}{4.0}$, $\theta=%s^\circ$ (east of north) \quad 1A' % (sci(Bwire), sci(BE), sci(Bres), sf(th, 2)), '1A+1A')]))

# SQ19 變阻器電路（中，圖）
emf, Ia, r = 6.0, 2.5, 0.010
B1 = Bw(Ia, r)
Bt = 2.0e-5
It = Bt * 2 * math.pi * r / MU0
Rt = emf / It
Q.append(sq(2,
    r'圖 1 的電路中，電池的電動勢為 %s V，內阻可略去不計。頂邊是一段長直導線，P 在它上方 1.0 cm。電流錶的讀數為 %s A。%s' % (sf(emf, 2), sf(Ia, 2), MU_ZH),
    r'In the circuit of Figure 1, the battery has an e.m.f. of %s V and negligible internal resistance. The top side is a long straight wire, and P is 1.0 cm above it. The ammeter reads %s A. %s' % (sf(emf, 2), sf(Ia, 2), MU_EN),
    [P(2, 3, r'求長直導線中的電流在 P 點所產生的磁場強度。（只考慮頂邊的導線）', r'Find the field strength produced at P by the current in the long straight wire. (Consider the top wire only.)',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(Ia, 2), sf(r, 2)), sci(B1)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(Ia, 2), sf(r, 2)), sci(B1)), '1M+1A'),
     P(2, 2, r'把變阻器的電阻調大。P 點的磁場會怎樣改變？解釋你的答案。', r'The resistance of the rheostat is increased. How does the field at P change? Explain.',
       r'總電阻增加，電流減小 \quad 1\\$B\propto I$，故 P 點的磁場減弱（方向不變）\quad 1', r'The total resistance increases so the current decreases \quad 1\\$B\propto I$, so the field at P becomes weaker (same direction) \quad 1', '1+1'),
     P(2, 3, r'要令 P 點的磁場為 %s，電路的總電阻應為多少？' % T(Bt), r'For the field at P to be %s, what should the total resistance of the circuit be?' % T(Bt),
       r'$I=\dfrac{2\pi(0.010)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1M\\$R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sci(Bt), sf(It, 2), sf(emf, 2), sf(It, 2), sf(Rt, 2)),
       r'$I=\dfrac{2\pi(0.010)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1M\\$R=\dfrac{%s}{%s}=%s\ \Omega$ \quad 1A' % (sci(Bt), sf(It, 2), sf(emf, 2), sf(It, 2), sf(Rt, 2)), '1M+1A')],
    **figs(circuit, emf='%s V' % sf(emf, 2), R_lab='', rheo=True, ammeter=True, P=('P', '1.0 cm')), cap_zh='圖 1', cap_en='Figure 1'))

# SQ20 示波管電子束（中，圖）
n, r = 5.0e15, 0.020
I = n * E_CH
B = Bw(I, r)
assert bdir('W', 'N') == 'D'


def f20(L):
    zh = L == 'zh'
    s = PIC + r'\draw[thick,rounded corners=6pt] (-0.8,-1.0) rectangle (6.4,1.9);'
    s += r'\draw[thick,fill=gray!30] (-0.2,-0.25) rectangle (0.5,0.25);'
    s += r'\node[below right,font=\footnotesize,inner sep=1pt] at (-0.3,-0.3) {%s};' % ('電子槍' if zh else 'electron gun')
    s += r'\draw[dashed,thick] (0.5,0) -- (6.1,0);'
    s += r'\draw[-{Stealth[length=2.4mm]},thick] (2.6,-0.35) -- (3.8,-0.35) node[right,font=\footnotesize] {%s};' % ('電子' if zh else 'electrons')
    s += pt(3.2, 1.0, 'P', 'right') + dim(2.9, 0.05, 2.9, 0.95, '2.0 cm', 'left')
    return s + END


Q.append(sq(2,
    r'圖 1 中，真空管內的電子槍發出一束沿直線向右運動的電子，每秒有 $5.0\times10^{15}$ 粒電子通過。P 在電子束上方 2.0 cm。把電子束當作長直導線。（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % MU_ZH[1:-1],
    r'In Figure 1, an electron gun in a vacuum tube emits a beam of electrons moving to the right in a straight line, with $5.0\times10^{15}$ electrons passing every second. P is 2.0 cm above the beam. Treat the beam as a long straight wire. (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % MU_EN[1:-1],
    [P(1, 1, r'電子束相當於向哪方的電流？', r'The beam is equivalent to a current in which direction?', r'向左 \quad 1A', r'To the left \quad 1A', '1A'),
     P(1, 2, r'求電子束的電流。', r'Find the current of the beam.', r'$I=(5.0\times10^{15})(1.60\times10^{-19})=%s$ A \quad 1A' % sci(I), r'$I=(5.0\times10^{15})(1.60\times10^{-19})=%s$ A \quad 1A' % sci(I), '1A'),
     P(2, 3, r'求電子束在 P 點所產生的磁場強度。', r'Find the field strength produced by the beam at P.',
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sci(I), sf(r, 2)), sci(B)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sci(I), sf(r, 2)), sci(B)), '1M+1A'),
     P(1, 1, r'該磁場的方向是出紙還是入紙？', r'Is this field out of or into the paper?', r'入紙 \quad 1A', r'Into the paper \quad 1A', '1A')],
    **figs(f20), cap_zh='圖 1', cap_en='Figure 1'))

# SQ21 閃電（中）
I, r, BE = 2.0e4, 2000, 5.0e-5
B = Bw(I, r)
rE = MU0 * I / (2 * math.pi * BE)
Q.append(sq(2,
    r'一次閃電中，$2.0\times10^{4}$ A 的電流沿豎直方向由雲層流入地面。把閃電當作長直導線。地磁場的強度約為 %s。%s' % (T(BE), MU_ZH),
    r'In a lightning strike, a current of $2.0\times10^{4}$ A flows vertically from the cloud into the ground. Treat the lightning as a long straight wire. The Earth’s field is about %s. %s' % (T(BE), MU_EN),
    [P(2, 3, r'求閃電電流在 2.0 km 外的一點所產生的磁場強度。', r'Find the field strength produced by the lightning current at a point 2.0 km away.',
       r'$B=\dfrac{(4\pi\times10^{-7})(2.0\times10^{4})}{2\pi(2000)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B), r'$B=\dfrac{(4\pi\times10^{-7})(2.0\times10^{4})}{2\pi(2000)}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B), '1M+1A'),
     P(1, 2, r'這磁場是地磁場的百分之幾？', r'What percentage of the Earth’s field is this?',
       r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(B), sci(BE), sf(B / BE * 100, 2)), r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sci(B), sci(BE), sf(B / BE * 100, 2)), '1A'),
     P(2, 3, r'在距離閃電多遠處，閃電電流的磁場與地磁場的強度相等？', r'At what distance from the lightning is the field of the current equal in strength to the Earth’s field?',
       r'$r=\dfrac{(4\pi\times10^{-7})(2.0\times10^{4})}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(BE), sf(rE, 2)), r'$r=\dfrac{(4\pi\times10^{-7})(2.0\times10^{4})}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(BE), sf(rE, 2)), '1M+1A')]))

# SQ22 B 對 r 曲線（中，圖）
I22 = 6.0
f22 = lambda x: MU0 * I22 / (2 * math.pi * x / 100) * 1e6
g22 = graph(6, 120, 6, 6, r'$r$ / cm', r'$B$ / $\mu$T', pts=[(x, f22(x)) for x in [1, 2, 3, 4, 5, 6]], curve=(f22, 1.0))
Q.append(sq(2,
    r'圖 1 顯示一條長直導線的磁場強度 $B$ 隨距離 $r$ 的變化。%s' % MU_ZH,
    r'Figure 1 shows how the field strength $B$ of a long straight wire varies with the distance $r$. %s' % MU_EN,
    [P(2, 3, r'讀出 $r=2.0$ cm 和 $r=4.0$ cm 時的 $B$，並說明它們如何顯示 $B$ 與 $r$ 成反比。', r'Read $B$ at $r=2.0$ cm and $r=4.0$ cm, and state how they show that $B$ is inversely proportional to $r$.',
       r'60 $\mu$T 和 30 $\mu$T \quad 1A\\$r$ 加倍時 $B$ 減半（$Br$ 不變）\quad 1', r'60 $\mu$T and 30 $\mu$T \quad 1A\\When $r$ doubles, $B$ halves ($Br$ constant) \quad 1', '1A+1'),
     P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       r'$I=\dfrac{2\pi(0.020)(60\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I22, 2), r'$I=\dfrac{2\pi(0.020)(60\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I22, 2), '1M+1A'),
     P(1, 1, r'應把 $B$ 對甚麼作圖，才會得到一條穿過原點的直線？', r'Against what should $B$ be plotted to give a straight line through the origin?',
       r'$\dfrac{1}{r}$ \quad 1A', r'$\dfrac{1}{r}$ \quad 1A', '1A')],
    fig=g22, cap_zh='圖 1', cap_en='Figure 1'))

# SQ23 ⊙ 豎直導線，兩個指南針（中，圖）
I, rA, rB = 10.0, 0.020, 0.040
BA, BB = Bw(I, rA), Bw(I, rB)
assert bdir('U', 'E') == 'N' and bdir('U', 'S') == 'E'


def f23(L):
    s = PIC + wsym(0, 0, 'out') + r'\node[above left,inner sep=3pt] at (-0.12,0.12) {$I$};'
    for x, y, lab, pos in [(1.4, 0, 'A', 'above right'), (0, -2.8, 'B', 'below right')]:
        s += r'\draw[thick] (%.2f,%.2f) circle (0.3); \node[%s,inner sep=6pt] at (%.2f,%.2f) {%s};' % (x, y, pos, x, y, lab)
    s += dim(0, -0.6, 1.4, -0.6, '2.0 cm', 'below') + dim(-0.7, 0, -0.7, -2.8, '4.0 cm', 'left')
    s += north(2.4, -2.2, L)
    s += r'\node[font=\footnotesize] at (2.6,0.9) {%s};' % ('（俯視圖）' if L == 'zh' else '(top view)')
    return s + END


Q.append(sq(2,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。兩個小指南針 A 和 B 放在卡紙上：A 在導線正東面 2.0 cm，B 在導線正南面 4.0 cm（圖 1 為俯視圖）。忽略地磁場。%s' % (sf(I, 2), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries an upward current of %s A. Two small compasses A and B are on the card: A is 2.0 cm due east of the wire and B is 4.0 cm due south of it (Figure 1 is a top view). Ignore the Earth’s field. %s' % (sf(I, 2), MU_EN),
    [P(2, 2, r'指南針 A 和 B 的 N 極分別指向哪方？', r'In which directions do the N-poles of compasses A and B point?',
       r'A：北 \quad 1A\\B：東 \quad 1A', r'A: north \quad 1A\\B: east \quad 1A', '1A+1A'),
     P(2, 3, r'求電流在 A 處所產生的磁場強度。', r'Find the field strength produced by the current at A.',
       r'$B_A=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rA, 2)), sci(BA)), r'$B_A=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(rA, 2)), sci(BA)), '1M+1A'),
     P(1, 1, r'B 處的磁場強度是 A 處的多少倍？', r'How many times the field strength at A is that at B?',
       r'$\dfrac{2.0}{4.0}=0.5$ 倍 \quad 1A', r'$\dfrac{2.0}{4.0}=0.5$ times \quad 1A', '1A')],
    **figs(f23), cap_zh='圖 1', cap_en='Figure 1'))

# SQ24 由磁場求電荷及電子數（中）
B, r, tm = 3.0e-5, 0.040, 10
I = B * 2 * math.pi * r / MU0
Qc = I * tm * 60
ne = I / E_CH
Q.append(sq(2,
    r'一條長直導線載有穩定電流，電流在距離導線 %s cm 處所產生的磁場為 %s。（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % (sf(r * 100, 2), T(B), MU_ZH[1:-1]),
    r'A long straight wire carries a steady current. The field produced by the current at %s cm from the wire is %s. (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % (sf(r * 100, 2), T(B), MU_EN[1:-1]),
    [P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       r'$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sci(B), sf(I, 2)), r'$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sci(B), sf(I, 2)), '1M+1A'),
     P(1, 2, r'求 %d 分鐘內流經導線的電荷。' % tm, r'Find the charge that flows through the wire in %d minutes.' % tm,
       r'$Q=It=%s\times%d=%s$ C \quad 1A' % (sf(I, 2), tm * 60, sf(Qc, 2)), r'$Q=It=%s\times%d=%s$ C \quad 1A' % (sf(I, 2), tm * 60, sf(Qc, 2)), '1A'),
     P(1, 2, r'每秒有多少粒電子流經導線的任何一個截面？', r'How many electrons pass any cross-section of the wire per second?',
       r'$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(I, 2), sci(ne)), r'$n=\dfrac{%s}{1.60\times10^{-19}}=%s$ \quad 1A' % (sf(I, 2), sci(ne)), '1A')]))

# SQ25 由偏轉角求電流，再預測（難）
th, r, BE = 60.0, 0.030, 4.0e-5
Bwire = BE * math.tan(math.radians(th))
I = Bwire * 2 * math.pi * r / MU0
th2 = math.degrees(math.atan(Bwire / 2 / BE))
Q.append(sq(3,
    r'一條豎直的長直導線穿過一張水平卡紙。一個小指南針放在卡紙上導線正北面 %s cm 處。地磁場的水平分量為 %s，指向北。讓電流通過導線後，指南針的 N 極轉向西，靜止時偏離北方 $60^\circ$。%s' % (sf(r * 100, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card. A small compass is on the card %s cm due north of the wire. The horizontal component of the Earth’s field is %s, pointing north. When a current flows in the wire, the N-pole turns towards the west and comes to rest $60^\circ$ from north. %s' % (sf(r * 100, 2), T(BE), MU_EN),
    [P(1, 2, r'導線中的電流是向上還是向下？說明原因。', r'Is the current in the wire upwards or downwards? Explain.',
       r'向上：導線北面的磁場向西，俯視時磁場線逆時針，電流出紙（向上）\quad 1A', r'Upwards: the field north of the wire points west, so seen from above the field lines are anticlockwise and the current is out of the paper (upwards) \quad 1A', '1A'),
     P(3, 4, r'求導線中的電流。', r'Find the current in the wire.',
       r'$B_{\text{導線}}=B_E\tan60^\circ=%s$ T \quad 1M\\$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sci(Bwire, 3), sf(r, 2), sci(Bwire, 3), sf(I, 2)),
       r'$B_{\text{wire}}=B_E\tan60^\circ=%s$ T \quad 1M\\$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sci(Bwire, 3), sf(r, 2), sci(Bwire, 3), sf(I, 2)), '1M+1M+1A'),
     P(2, 3, r'若電流減半，偏轉角會否減半至 $30^\circ$？以計算支持你的答案。', r'If the current is halved, is the angle of deflection halved to $30^\circ$? Support your answer with a calculation.',
       r'$\tan\theta=\dfrac{1}{2}\tan60^\circ=%s$ \quad 1M\\$\theta=%s^\circ$，不是 $30^\circ$ \quad 1A' % (sf(math.tan(math.radians(60)) / 2, 3), sf(th2, 2)),
       r'$\tan\theta=\dfrac{1}{2}\tan60^\circ=%s$ \quad 1M\\$\theta=%s^\circ$, not $30^\circ$ \quad 1A' % (sf(math.tan(math.radians(60)) / 2, 3), sf(th2, 2)), '1M+1A')]))

# SQ26 兩個讀數求 r 和 I（難，圖）
BX, BY, dXY = 48e-6, 32e-6, 1.5
rX = BY * dXY / (BX - BY)
I = BX * 2 * math.pi * rX / 100 / MU0
assert abs(rX - 3.0) < 1e-9


def f26(L):
    s = PIC + wsym(0, 0, 'out') + r'\node[above,inner sep=5pt] at (0,0.15) {$I$};'
    s += pt(2.4, 0, 'X', 'above') + pt(4.2, 0, 'Y', 'above')
    s += r'\draw[gray,dashed] (0.25,0) -- (5.0,0);'
    s += r'\draw[gray] (2.4,-0.15) -- (2.4,-0.75) (4.2,-0.15) -- (4.2,-0.75);'
    s += dim(2.4, -0.6, 4.2, -0.6, '1.5 cm', 'below')
    return s + END


Q.append(sq(3,
    r'圖 1 中，一條長直導線垂直於紙面，載有出紙的穩定電流。X 和 Y 位於通過導線的同一直線上，Y 比 X 離導線遠 1.5 cm。電流在 X 所產生的磁場為 %s，在 Y 所產生的磁場為 %s。%s' % (uT(BX), uT(BY), MU_ZH),
    r'In Figure 1, a long straight wire perpendicular to the paper carries a steady current out of the paper. X and Y lie on the same line through the wire, Y being 1.5 cm further from the wire than X. The field produced by the current is %s at X and %s at Y. %s' % (uT(BX), uT(BY), MU_EN),
    [P(1, 2, r'寫出 X 和 Y 的磁場與它們離導線的距離之間的關係。', r'Write down the relationship between the fields at X and Y and their distances from the wire.',
       r'$B_X r_X=B_Y r_Y$（$B\propto\dfrac{1}{r}$）\quad 1', r'$B_X r_X=B_Y r_Y$ ($B\propto\dfrac{1}{r}$) \quad 1', '1'),
     P(2, 3, r'求 X 與導線的距離。', r'Find the distance of X from the wire.',
       r'$48r_X=32(r_X+1.5)$ \quad 1M\\$r_X=%s$ cm \quad 1A' % sf(rX, 2), r'$48r_X=32(r_X+1.5)$ \quad 1M\\$r_X=%s$ cm \quad 1A' % sf(rX, 2), '1M+1A'),
     P(2, 3, r'求導線中的電流。', r'Find the current in the wire.',
       r'$I=\dfrac{2\pi(0.030)(48\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), r'$I=\dfrac{2\pi(0.030)(48\times10^{-6})}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I, 2), '1M+1A')],
    **figs(f26), cap_zh='圖 1', cap_en='Figure 1'))

# SQ27 用指南針設計實驗驗證 B ∝ 1/r（難，圖）
Q.append(sq(3,
    r'一名學生想用圖 1 的裝置驗證一條豎直長直導線的磁場強度 $B$ 與距離 $r$ 成反比。可用的儀器包括直流電源、變阻器、電流錶、小指南針及米尺。地磁場的水平分量 $B_E$ 指向北，大小不變。',
    r'A student wants to use the set-up in Figure 1 to verify that the field strength $B$ of a vertical long straight wire is inversely proportional to the distance $r$. The apparatus available includes a d.c. supply, a rheostat, an ammeter, a small compass and a metre rule. The horizontal component $B_E$ of the Earth’s field points north and is constant.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
       r'沒有電流時，把指南針放在導線的正北面（或正南面），令導線的磁場與地磁場垂直 \quad 1\\接通電流，用變阻器保持電流（電流錶讀數）不變；把指南針放在不同的 $r$（由導線中心量起），記錄偏轉角 $\theta$ \quad 1\\$B=B_E\tan\theta$，把 $\tan\theta$ 對 $\dfrac{1}{r}$ 作圖，若得穿過原點的直線，即 $B\propto\dfrac{1}{r}$ \quad 1',
       r'With no current, place the compass due north (or south) of the wire so that the wire’s field is perpendicular to the Earth’s field \quad 1\\Switch on and keep the current (ammeter reading) constant with the rheostat; place the compass at different $r$ (measured from the centre of the wire) and record the deflection $\theta$ \quad 1\\$B=B_E\tan\theta$; plot $\tan\theta$ against $\dfrac{1}{r}$; a straight line through the origin shows $B\propto\dfrac{1}{r}$ \quad 1', '1+1+1'),
     P(2, 3, r'寫出兩項令結果更準確的注意事項。', r'State two precautions that make the results more accurate.',
       r'任何兩項：把磁鐵、鐵器及連接導線移離指南針；用小指南針，並輕敲卡紙令磁針不黏住；讀角度時視線垂直於刻度；導線要豎直及夠長；電流不要太大或通電太久，以免導線發熱 \quad 1+1',
       r'Any two: keep magnets, iron objects and connecting leads away from the compass; use a small compass and tap the card so the needle does not stick; read the angle with the eye perpendicular to the scale; keep the wire vertical and long; avoid large currents for long periods so the wire does not overheat \quad 1+1', '1+1'),
     P(1, 2, r'若在 $r=2.0$ cm 處 $\tan\theta=1.0$，預測在 $r=5.0$ cm 處的 $\tan\theta$。', r'If $\tan\theta=1.0$ at $r=2.0$ cm, predict $\tan\theta$ at $r=5.0$ cm.',
       r'$1.0\times\dfrac{2.0}{5.0}=0.40$ \quad 1A', r'$1.0\times\dfrac{2.0}{5.0}=0.40$ \quad 1A', '1A')],
    **figs(compass_setup, '$r$'), cap_zh='圖 1', cap_en='Figure 1'))

# SQ28 導線磁場與地磁場在東西兩點合成（難，圖）
I, r, BE = 2.0, 0.020, 4.0e-5
Bwire = Bw(I, r)
assert bdir('U', 'E') == 'N' and bdir('U', 'W') == 'S'
I0 = BE * 2 * math.pi * r / MU0
f28 = lambda L: topview(L, 'out', pts=[('E', 1.6, 0, 'right'), ('W', -1.6, 0, 'left')], nx=2.6, ny=0.4,
                        extra=dim(0, -0.6, 1.6, -0.6, '2.0 cm', 'below') + dim(-1.6, -0.6, 0, -0.6, '2.0 cm', 'below'))
Q.append(sq(3,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。E 和 W 分別在導線正東面及正西面 2.0 cm（圖 1 為俯視圖）。地磁場的水平分量為 %s，指向北；只考慮這個分量。%s' % (sf(I, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries an upward current of %s A. E and W are 2.0 cm due east and due west of the wire (Figure 1 is a top view). The horizontal component of the Earth’s field is %s, pointing north; consider only this component. %s' % (sf(I, 2), T(BE), MU_EN),
    [P(1, 2, r'求電流在 E 處所產生的磁場強度。', r'Find the field strength produced by the current at E.',
       r'$B=%s=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), r'$B=%s=%s$ T \quad 1A' % (SUB(sf(I, 2), sf(r, 2)), sci(Bwire)), '1A'),
     P(2, 3, r'求 E 處合磁場的大小及方向。', r'Find the magnitude and direction of the resultant field at E.',
       r'電流的磁場在 E 處向北，與地磁場同向 \quad 1M\\$B=%s+%s=%s$ T，向北 \quad 1A' % (sci(Bwire), sci(BE), sci(Bwire + BE)),
       r'The field of the current at E points north, along the Earth’s field \quad 1M\\$B=%s+%s=%s$ T, north \quad 1A' % (sci(Bwire), sci(BE), sci(Bwire + BE)), '1M+1A'),
     P(2, 3, r'求 W 處合磁場的大小及方向。', r'Find the magnitude and direction of the resultant field at W.',
       r'電流的磁場在 W 處向南 \quad 1M\\$B=%s-%s=%s$ T，向北 \quad 1A' % (sci(BE), sci(Bwire), sci(BE - Bwire)),
       r'The field of the current at W points south \quad 1M\\$B=%s-%s=%s$ T, north \quad 1A' % (sci(BE), sci(Bwire), sci(BE - Bwire)), '1M+1A'),
     P(1, 2, r'電流要增至多少，W 處的合磁場才為零？', r'To what value must the current be increased for the resultant field at W to be zero?',
       r'$I=\dfrac{2\pi(0.020)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sci(BE), sf(I0, 2)), r'$I=\dfrac{2\pi(0.020)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sci(BE), sf(I0, 2)), '1A')],
    **figs(f28), cap_zh='圖 1', cap_en='Figure 1'))

# SQ29 低壓直流供電的電纜（難）
V1, Pw, r, Bl, V2 = 12, 3600, 0.20, 1.0e-4, 24
I1 = Pw / V1
B1 = Bw(I1, r)
rmin1 = MU0 * I1 / (2 * math.pi * Bl)
I2 = Pw / V2
rmin2 = MU0 * I2 / (2 * math.pi * Bl)
Q.append(sq(3,
    r'一艘遊艇以 %d V 直流電源為一部 %d W 的電器供電。把其中一條供電導線當作長直導線，忽略回路導線的磁場。%s' % (V1, Pw, MU_ZH),
    r'On a yacht, a %d V d.c. supply powers a %d W appliance. Treat one of the supply conductors as a long straight wire and ignore the field of the return conductor. %s' % (V1, Pw, MU_EN),
    [P(1, 2, r'求該導線中的電流。', r'Find the current in the conductor.',
       r'$I=\dfrac{%d}{%d}=%d$ A \quad 1A' % (Pw, V1, I1), r'$I=\dfrac{%d}{%d}=%d$ A \quad 1A' % (Pw, V1, I1), '1A'),
     P(2, 3, r'船上的磁羅盤與該導線相距 %s m。求電流在羅盤處所產生的磁場強度。' % sf(r, 2), r'The ship’s magnetic compass is %s m from this conductor. Find the field strength produced by the current at the compass.' % sf(r, 2),
       r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(int(I1), sf(r, 2)), sci(B1)), r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(int(I1), sf(r, 2)), sci(B1)), '1M+1A'),
     P(2, 3, r'要令該導線在羅盤處的磁場不超過 %s，羅盤最少要離該導線多遠？' % T(Bl), r'For the field of this conductor at the compass to be at most %s, what is the minimum distance of the compass from the conductor?' % T(Bl),
       r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (I1, sci(Bl), sf(rmin1, 2)), r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (I1, sci(Bl), sf(rmin1, 2)), '1M+1A'),
     P(2, 3, r'若改用 %d V 電源，電器功率不變，(c) 部的最小距離變為多少？解釋為何較高的電壓有助減少對羅盤的影響。' % V2, r'If a %d V supply is used instead with the same power, what does the minimum distance in (c) become? Explain why a higher voltage helps to reduce the effect on the compass.' % V2,
       r'電流減半至 %d A，最小距離 $=%s$ m \quad 1A\\功率相同時電壓愈高，電流愈小，磁場便愈弱 \quad 1' % (I2, sf(rmin2, 2)),
       r'The current halves to %d A, so the minimum distance $=%s$ m \quad 1A\\For the same power, a higher voltage means a smaller current and hence a weaker field \quad 1' % (I2, sf(rmin2, 2)), '1A+1')]))

# SQ30 斜線距離及等磁場的點（難，圖）
I, OP, ang = 6.0, 0.080, 30
rp = OP * math.sin(math.radians(ang))
B = Bw(I, rp)
assert bdir('E', 'N') == 'U'
px, py = 0.6 + 4.8 * math.cos(math.radians(ang)), 4.8 * math.sin(math.radians(ang))
f30 = (PIC + wline(-0.6, 0, 6.4, 0, '$I$', 'below', 0.9) + pt(0.6, 0, 'O', 'below') +
       r'\draw[dashed] (0.6,0) -- (%.3f,%.3f);' % (px, py) + pt(px, py, 'P', 'above') +
       r'\draw (1.6,0) arc[start angle=0,end angle=%d,radius=1.0]; \node at (1.85,0.28) {$%d^\circ$};' % (ang, ang) +
       r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {8.0 cm};' % (0.6 + 2.4 * math.cos(math.radians(ang)), 2.4 * math.sin(math.radians(ang))) + END)
Q.append(sq(3,
    r'圖 1 中，一條長直導線放在紙面上，載有 %s A 向右的電流。O 為導線上的一點，P 為紙面上的一點，OP = 8.0 cm，OP 與導線成 $30^\circ$。%s' % (sf(I, 2), MU_ZH),
    r'In Figure 1, a long straight wire on the paper carries a current of %s A to the right. O is a point on the wire and P is a point on the paper with OP = 8.0 cm, OP making $30^\circ$ with the wire. %s' % (sf(I, 2), MU_EN),
    [P(1, 2, r'求 P 與導線的垂直距離。', r'Find the perpendicular distance of P from the wire.',
       r'$r=8.0\sin30^\circ=%s$ cm \quad 1A' % sf(rp * 100, 2), r'$r=8.0\sin30^\circ=%s$ cm \quad 1A' % sf(rp * 100, 2), '1A'),
     P(2, 3, r'求電流在 P 點所產生的磁場的大小及方向。', r'Find the magnitude and direction of the field produced by the current at P.',
       r'$B=%s=%s$ T \quad 1A\\出紙 \quad 1A' % (SUB(sf(I, 2), sf(rp, 2)), sci(B)), r'$B=%s=%s$ T \quad 1A\\out of the paper \quad 1A' % (SUB(sf(I, 2), sf(rp, 2)), sci(B)), '1A+1A'),
     P(2, 3, r'在紙面上，哪些點的磁場與 P 點的磁場大小相同？當中哪些點的磁場方向與 P 點的相反？', r'On the paper, at which points does the field have the same magnitude as at P? At which of these is the field opposite in direction to that at P?',
       r'與導線相距 %s cm 的兩條平行線上的所有點 \quad 1\\在導線下方那一條線上的點（磁場入紙）\quad 1' % sf(rp * 100, 2),
       r'All points on the two lines parallel to the wire at %s cm from it \quad 1\\Those on the line below the wire (field into the paper) \quad 1' % sf(rp * 100, 2), '1+1')],
    fig=f30, cap_zh='圖 1', cap_en='Figure 1'))

# =====================================================================
# S 短計算（20 題：易 6、中 10、難 4）
# =====================================================================
def s_calcB(diff, I, r, zh, en, rtxt=None, Itxt=None):
    B = Bw(I, r)
    Itxt = Itxt or sf(I, 2)
    rtxt = rtxt or sf(r, 2)
    Q.append(S(diff, 2, 3, zh + MU_ZH, en + ' ' + MU_EN,
               r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(Itxt, rtxt), sci(B)),
               r'$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(Itxt, rtxt), sci(B))))


# S1
s_calcB(1, 3.0, 0.020, r'一條長直導線載有 3.0 A 的電流。求電流在距離導線 2.0 cm 處所產生的磁場強度。',
        r'A long straight wire carries a current of 3.0 A. Find the field strength produced by the current at 2.0 cm from the wire.')

# S2 求電流
B, r = 5.0e-5, 0.040
I = B * 2 * math.pi * r / MU0
Q.append(S(1, 2, 3,
    r'一條長直導線在距離它 %s cm 處產生 %s 的磁場。求導線中的電流。%s' % (sf(r * 100, 2), T(B), MU_ZH),
    r'A long straight wire produces a field of %s at %s cm from it. Find the current in the wire. %s' % (T(B), sf(r * 100, 2), MU_EN),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sci(B), sf(I, 2)),
    r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r, 2), sci(B), sf(I, 2))))

# S3 求距離
B, I = 2.0e-4, 15
r = MU0 * I / (2 * math.pi * B)
Q.append(S(1, 2, 3,
    r'一條長直導線載有 %d A 的電流。在距離導線多遠處，電流所產生的磁場強度為 %s？%s' % (I, T(B), MU_ZH),
    r'A long straight wire carries a current of %d A. At what distance from the wire is the field strength produced by the current %s? %s' % (I, T(B), MU_EN),
    r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m（%s cm）\quad 1A' % (I, sci(B), sf(r, 2), sf(r * 100, 2)),
    r'$r=\dfrac{\mu_0 I}{2\pi B}=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m (%s cm) \quad 1A' % (I, sci(B), sf(r, 2), sf(r * 100, 2))))

# S4 比例：1/r
B1, r1, r2 = 36e-6, 1.0, 4.0
B2 = B1 * r1 / r2
Q.append(S(1, 2, 2,
    r'一條長直導線在距離它 %s cm 處產生 %s 的磁場。求在距離導線 %s cm 處的磁場強度（電流不變）。' % (sf(r1, 2), uT(B1), sf(r2, 2)),
    r'A long straight wire produces a field of %s at %s cm from it. Find the field strength at %s cm from the wire (same current).' % (uT(B1), sf(r1, 2), sf(r2, 2)),
    r'$B\propto\dfrac{1}{r}$，$B=36\times\dfrac{%s}{%s}$ \quad 1M\\$=$ %s \quad 1A' % (sf(r1, 2), sf(r2, 2), uT(B2)),
    r'$B\propto\dfrac{1}{r}$, $B=36\times\dfrac{%s}{%s}$ \quad 1M\\$=$ %s \quad 1A' % (sf(r1, 2), sf(r2, 2), uT(B2))))

# S5 比例：I
B1, I1, I2 = 12e-6, 2.0, 7.0
B2 = B1 * I2 / I1
Q.append(S(1, 2, 2,
    r'一條長直導線載有 %s A 的電流時，P 點的磁場強度為 %s。若電流增至 %s A，求 P 點的磁場強度。' % (sf(I1, 2), uT(B1), sf(I2, 2)),
    r'When a long straight wire carries %s A, the field strength at P is %s. If the current is increased to %s A, find the field strength at P.' % (sf(I1, 2), uT(B1), sf(I2, 2)),
    r'$B\propto I$，$B=12\times\dfrac{%s}{%s}$ \quad 1M\\$=$ %s \quad 1A' % (sf(I2, 2), sf(I1, 2), uT(B2)),
    r'$B\propto I$, $B=12\times\dfrac{%s}{%s}$ \quad 1M\\$=$ %s \quad 1A' % (sf(I2, 2), sf(I1, 2), uT(B2))))

# S6 架空輸電線
s_calcB(1, 1000, 20, r'一條直流架空輸電線離地面 20 m，載有 1000 A 的電流。求電流在輸電線正下方地面上所產生的磁場強度。',
        r'A d.c. overhead power line 20 m above the ground carries a current of 1000 A. Find the field strength produced by the current on the ground directly below the line.', rtxt='20', Itxt='1000')

# S7 電路
emf, R, r = 12.0, 4.0, 0.0050
I = emf / R
B = Bw(I, r)
Q.append(S(2, 3, 4,
    r'一個 %s V 的電池（內阻可略去不計）與一個 %s $\Omega$ 的電阻器及一段長直導線串聯，導線電阻可略去不計。求電流在距離長直導線 0.50 cm 處所產生的磁場強度。%s' % (sf(emf, 2), sf(R, 2), MU_ZH),
    r'A %s V battery (negligible internal resistance) is connected in series with a %s $\Omega$ resistor and a long straight wire of negligible resistance. Find the field strength produced by the current at 0.50 cm from the long straight wire. %s' % (sf(emf, 2), sf(R, 2), MU_EN),
    r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (sf(emf, 2), sf(R, 2), sf(I, 2), SUB(sf(I, 2), r'5.0\times10^{-3}'), sci(B)),
    r'$I=\dfrac{%s}{%s}=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (sf(emf, 2), sf(R, 2), sf(I, 2), SUB(sf(I, 2), r'5.0\times10^{-3}'), sci(B))))

# S8 每秒電子數
n, r = 5.0e18, 0.020
I = n * E_CH
B = Bw(I, r)
Q.append(S(2, 3, 4,
    r'每秒有 $5.0\times10^{18}$ 粒電子流經一條長直導線的任何一個截面。求電流在距離導線 %s cm 處所產生的磁場強度。（電子電荷 $=-1.60\times10^{-19}$ C，%s）' % (sf(r * 100, 2), MU_ZH[1:-1]),
    r'$5.0\times10^{18}$ electrons pass any cross-section of a long straight wire every second. Find the field strength produced by the current at %s cm from the wire. (charge of an electron $=-1.60\times10^{-19}$ C, %s)' % (sf(r * 100, 2), MU_EN[1:-1]),
    r'$I=ne=(5.0\times10^{18})(1.60\times10^{-19})=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B)),
    r'$I=ne=(5.0\times10^{18})(1.60\times10^{-19})=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B))))

# S9 P = VI
V_, Pw, r = 24, 360, 0.030
I = Pw / V_
B = Bw(I, r)
Q.append(S(2, 3, 4,
    r'一部 %d V、%d W 的直流水泵以一條電纜供電。把電纜中的一條導線當作長直導線（忽略其他導線），求它在距離它 %s cm 處所產生的磁場強度。%s' % (V_, Pw, sf(r * 100, 2), MU_ZH),
    r'A %d V, %d W d.c. water pump is supplied through a cable. Treating one conductor of the cable as a long straight wire (ignore the other conductors), find the field strength it produces at %s cm from it. %s' % (V_, Pw, sf(r * 100, 2), MU_EN),
    r'$I=\dfrac{P}{V}=\dfrac{%d}{%d}=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (Pw, V_, sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B)),
    r'$I=\dfrac{P}{V}=\dfrac{%d}{%d}=%s$ A \quad 1A\\$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (Pw, V_, sf(I, 2), SUB(sf(I, 2), sf(r, 2)), sci(B))))

# S10 電纜表面
I, a, d = 50, 0.0050, 0.020
r = a + d
B = Bw(I, r)
Q.append(S(2, 2, 3,
    r'一條半徑為 0.50 cm 的圓柱形電纜載有 %d A 的電流。P 點在電纜外，離電纜表面 2.0 cm。求電流在 P 點所產生的磁場強度。%s' % (I, MU_ZH),
    r'A cylindrical cable of radius 0.50 cm carries a current of %d A. Point P is outside the cable, 2.0 cm from its surface. Find the field strength produced by the current at P. %s' % (I, MU_EN),
    r'$r=0.50+2.0=2.5$ cm，$B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B)),
    r'$r=0.50+2.0=2.5$ cm, $B=%s$ \quad 1M\\$=%s$ T \quad 1A' % (SUB(I, sf(r, 2)), sci(B))))

# S11 I、r 同時改變
B1 = 40e-6
B2 = B1 * 3 / 2
Q.append(S(2, 2, 3,
    r'P 點與一條長直導線相距 $r$，電流在 P 點所產生的磁場強度為 %s。若電流增至原來的 3 倍，並把 P 點移至與導線相距 $2r$ 處，求新的磁場強度。' % uT(B1),
    r'Point P is at distance $r$ from a long straight wire, and the field strength produced by the current at P is %s. If the current is increased to 3 times its value and P is moved to a distance $2r$ from the wire, find the new field strength.' % uT(B1),
    r'$B\propto\dfrac{I}{r}$，$B=40\times\dfrac{3}{2}$ \quad 1M\\$=$ %s \quad 1A' % uT(B2),
    r'$B\propto\dfrac{I}{r}$, $B=40\times\dfrac{3}{2}$ \quad 1M\\$=$ %s \quad 1A' % uT(B2)))

# S12 何處等於地磁場
I, BE = 20, 5.0e-5
r = MU0 * I / (2 * math.pi * BE)
Q.append(S(2, 2, 3,
    r'地磁場的強度約為 %s。一條長直導線載有 %d A 的電流。在距離導線多遠處，電流的磁場與地磁場的強度相等？%s' % (T(BE), I, MU_ZH),
    r'The Earth’s field is about %s. A long straight wire carries a current of %d A. At what distance from the wire is the field of the current equal in strength to the Earth’s field? %s' % (T(BE), I, MU_EN),
    r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (I, sci(BE), sf(r, 2)),
    r'$r=\dfrac{(4\pi\times10^{-7})(%d)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (I, sci(BE), sf(r, 2))))

# S13 B 對 I 斜率求距離
k = 4.0e-6
r = MU0 / (2 * math.pi * k)
Q.append(S(2, 2, 3,
    r'P 點與一條長直導線的距離固定。改變電流 $I$，電流在 P 點所產生的磁場 $B$ 對 $I$ 的線圖是穿過原點的直線，斜率為 %s A$^{-1}$。求 P 點與導線的距離。%s' % (T(k), MU_ZH),
    r'Point P is at a fixed distance from a long straight wire. The current $I$ is varied; the graph of the field $B$ produced at P against $I$ is a straight line through the origin with slope %s A$^{-1}$. Find the distance between P and the wire. %s' % (T(k), MU_EN),
    r'斜率 $=\dfrac{\mu_0}{2\pi r}$，$r=\dfrac{4\pi\times10^{-7}}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(k), sf(r, 2)),
    r'Slope $=\dfrac{\mu_0}{2\pi r}$, $r=\dfrac{4\pi\times10^{-7}}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sci(k), sf(r, 2))))

# S14 B 對 1/r 斜率求電流
k = 3.0e-6
I = 2 * math.pi * k / MU0
Q.append(S(2, 2, 3,
    r'一名學生把一條長直導線的磁場 $B$ 對 $\dfrac{1}{r}$ 作圖，得出穿過原點的直線，斜率為 %s m。求導線中的電流。%s' % (T(k), MU_ZH),
    r'A student plots the field $B$ of a long straight wire against $\dfrac{1}{r}$ and obtains a straight line through the origin with slope %s m. Find the current in the wire. %s' % (T(k), MU_EN),
    r'斜率 $=\dfrac{\mu_0 I}{2\pi}$，$I=\dfrac{2\pi(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sci(k), sf(I, 2)),
    r'Slope $=\dfrac{\mu_0 I}{2\pi}$, $I=\dfrac{2\pi(%s)}{4\pi\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % (sci(k), sf(I, 2))))

# S15 ΔI 與 ΔB
dI, dB = 2.0, 1.6e-5
r = MU0 * dI / (2 * math.pi * dB)
Q.append(S(2, 2, 3,
    r'一條長直導線中的電流增加 %s A 時，P 點的磁場強度增加 %s。求 P 與導線的距離。%s' % (sf(dI, 2), T(dB), MU_ZH),
    r'When the current in a long straight wire increases by %s A, the field strength at P increases by %s. Find the distance of P from the wire. %s' % (sf(dI, 2), T(dB), MU_EN),
    r'$\Delta B=\dfrac{\mu_0\Delta I}{2\pi r}$，$r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(dI, 2), sci(dB), sf(r, 2)),
    r'$\Delta B=\dfrac{\mu_0\Delta I}{2\pi r}$, $r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(dI, 2), sci(dB), sf(r, 2))))

# S16 與地磁場合成
Bwv, BE = 3.0e-5, 4.0e-5
Br = math.hypot(Bwv, BE)
th = math.degrees(math.atan(Bwv / BE))
Q.append(S(2, 3, 4,
    r'在水平桌面上一點，一條長直導線的電流所產生的磁場為 %s，向東；地磁場的水平分量為 %s，向北。求該點的合磁場（水平）的大小及方向。' % (T(Bwv), T(BE)),
    r'At a point on a horizontal table, the field produced by the current in a long straight wire is %s towards the east, and the horizontal component of the Earth’s field is %s towards the north. Find the magnitude and direction of the resultant (horizontal) field at the point.' % (T(Bwv), T(BE)),
    r'$B=\sqrt{(3.0\times10^{-5})^2+(4.0\times10^{-5})^2}=%s$ T \quad 1M+1A\\$\tan\theta=\dfrac{3.0}{4.0}$，北偏東 $%s^\circ$ \quad 1A' % (sci(Br), sf(th, 2)),
    r'$B=\sqrt{(3.0\times10^{-5})^2+(4.0\times10^{-5})^2}=%s$ T \quad 1M+1A\\$\tan\theta=\dfrac{3.0}{4.0}$, $%s^\circ$ east of north \quad 1A' % (sci(Br), sf(th, 2))))

# S17 零磁場點（難）
I, BE = 3.0, 2.5e-5
r = MU0 * I / (2 * math.pi * BE)
assert bdir('U', 'W') == 'S'
Q.append(S(3, 3, 4,
    r'一條豎直的長直導線穿過一張水平卡紙，載有 %s A 向上的電流。地磁場的水平分量為 %s，指向北；只考慮這個分量。求卡紙上合磁場為零的位置。%s' % (sf(I, 2), T(BE), MU_ZH),
    r'A vertical long straight wire passes through a horizontal card and carries an upward current of %s A. The horizontal component of the Earth’s field is %s, pointing north; consider only this component. Find the position on the card where the resultant field is zero. %s' % (sf(I, 2), T(BE), MU_EN),
    r'電流的磁場須向南，故在導線正西面 \quad 1A\\$r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(I, 2), sci(BE), sf(r, 2)),
    r'The field of the current must point south, so the point is due west of the wire \quad 1A\\$r=\dfrac{(4\pi\times10^{-7})(%s)}{2\pi(%s)}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(I, 2), sci(BE), sf(r, 2))))

# S18 兩個讀數（難）
Ba, Bb, dr = 30e-6, 20e-6, 1.0
ra = Bb * dr / (Ba - Bb)
I = Ba * 2 * math.pi * ra / 100 / MU0
Q.append(S(3, 3, 4,
    r'一條長直導線載有穩定電流，電流在 X 點所產生的磁場為 %s。Y 點在通過 X 並垂直於導線的直線上，比 X 離導線遠 1.0 cm，電流在 Y 點所產生的磁場為 %s。求 X 與導線的距離及導線中的電流。%s' % (uT(Ba), uT(Bb), MU_ZH),
    r'A long straight wire carries a steady current. The field produced by the current is %s at point X and %s at point Y, which lies on the line through X perpendicular to the wire, 1.0 cm further from the wire than X. Find the distance of X from the wire and the current in the wire. %s' % (uT(Ba), uT(Bb), MU_EN),
    r'$30r=20(r+1.0)$，$r=%s$ cm \quad 1M+1A\\$I=\dfrac{2\pi(0.020)(30\times10^{-6})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sf(ra, 2), sf(I, 2)),
    r'$30r=20(r+1.0)$, $r=%s$ cm \quad 1M+1A\\$I=\dfrac{2\pi(0.020)(30\times10^{-6})}{4\pi\times10^{-7}}=%s$ A \quad 1A' % (sf(ra, 2), sf(I, 2))))

# S19 斜線距離（難）
I, OP = 9.0, 0.060
rp = OP * math.sin(math.radians(30))
B = Bw(I, rp)
Q.append(S(3, 2, 3,
    r'一條長直導線放在紙面上，載有 %s A 的電流。O 為導線上的一點，P 為紙面上的一點，OP = 6.0 cm，OP 與導線成 $30^\circ$。求電流在 P 點所產生的磁場強度。%s' % (sf(I, 2), MU_ZH),
    r'A long straight wire on the paper carries a current of %s A. O is a point on the wire and P is a point on the paper with OP = 6.0 cm, OP making $30^\circ$ with the wire. Find the field strength produced by the current at P. %s' % (sf(I, 2), MU_EN),
    r'$r=6.0\sin30^\circ=%s$ cm \quad 1M\\$B=%s=%s$ T \quad 1A' % (sf(rp * 100, 2), SUB(sf(I, 2), sf(rp, 2)), sci(B)),
    r'$r=6.0\sin30^\circ=%s$ cm \quad 1M\\$B=%s=%s$ T \quad 1A' % (sf(rp * 100, 2), SUB(sf(I, 2), sf(rp, 2)), sci(B))))

# S20 每米發熱功率（難）
B, r, Rpm = 8.0e-5, 0.010, 0.050
I = B * 2 * math.pi * r / MU0
Pm = I ** 2 * Rpm
Q.append(S(3, 3, 4,
    r'一條長直導線每米的電阻為 %s $\Omega$。電流在距離導線 %s cm 處所產生的磁場為 %s。求導線每米產生熱的功率。%s' % (sf(Rpm, 2), sf(r * 100, 2), T(B), MU_ZH),
    r'A long straight wire has a resistance of %s $\Omega$ per metre. The field produced by its current at %s cm from it is %s. Find the rate of heat produced per metre of the wire. %s' % (sf(Rpm, 2), sf(r * 100, 2), T(B), MU_EN),
    r'$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1M+1A\\$P=I^2R=%s^2\times%s=%s$ W \quad 1A' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(Rpm, 2), sf(Pm, 2)),
    r'$I=\dfrac{2\pi(%s)(%s)}{4\pi\times10^{-7}}=%s$ A \quad 1M+1A\\$P=I^2R=%s^2\times%s=%s$ W \quad 1A' % (sf(r, 2), sci(B), sf(I, 2), sf(I, 2), sf(Rpm, 2), sf(Pm, 2))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if '_chk_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br>' not in txt and '上題' not in txt, i
        assert "\\'" not in txt, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    dk = {k: dict(sorted(Counter(q['diff'] for q in Q if q['kind'] == k).items())) for k in ('MC', 'SQ', 'S')}
    return dict(diff=dict(sorted(d.items())), by_kind=dk, ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
