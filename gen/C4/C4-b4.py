# C4 新題（批次 C4-b4）：橫波粒子運動方向、相位關係
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb  # noqa: F401  （本批無溫度計／燈泡圖）

TOPICS = {'tmotion': {'zh': '橫波粒子運動', 'en': 'Particle motion in transverse waves'},
          'phase': {'zh': '相位關係', 'en': 'Phase relationships'}}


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


# ---------------- 波的模型 ----------------
class Wv:
    """y = A sin(2π(x − s)/λ)；d = 'R' 向右／'L' 向左傳播。單位：圖格。"""
    def __init__(self, lam=8, A=2, s=0, d='R'):
        self.lam, self.A, self.s, self.d = lam, A, s, d

    def y(self, x):
        return self.A * math.sin(2 * math.pi * (x - self.s) / self.lam)

    def slope(self, x):
        return self.A * 2 * math.pi / self.lam * math.cos(2 * math.pi * (x - self.s) / self.lam)

    def vel(self, x):
        """粒子速度方向：'up'／'down'／'rest'。向右傳：v_y ∝ −dy/dx；向左傳：v_y ∝ +dy/dx。"""
        k = -self.slope(x) if self.d == 'R' else self.slope(x)
        if abs(k) < 1e-9:
            return 'rest'
        return 'up' if k > 0 else 'down'

    def speed(self, x):
        return abs(self.slope(x))

    def acc(self, x):
        y = self.y(x)
        if abs(y) < 1e-9:
            return 'zero'
        return 'down' if y > 0 else 'up'

    def to_crest(self, x):
        """粒子下一次到達波峰前，波形要移動的距離（圖格）。"""
        # 找最近的波峰（在波傳來的一方）
        xc0 = self.s + self.lam / 4
        if self.d == 'R':
            d = (x - xc0) % self.lam
        else:
            d = (xc0 - x) % self.lam
        return d


VZ = {'up': '向上', 'down': '向下', 'rest': '靜止（瞬時速度為零）'}
VE = {'up': 'upwards', 'down': 'downwards', 'rest': 'momentarily at rest'}

LAB = {'zh': {'disp': '位移', 'dist': '距離', 'dir': '波的傳播方向', 'time': '時間', 'rope': '繩'},
       'en': {'disp': 'displacement', 'dist': 'distance', 'dir': 'direction of travel', 'time': 'time', 'rope': 'rope'}}


def lpos(w, x):
    y, sl = w.y(x), w.slope(x)
    if abs(sl) < 1e-9:
        return 'above' if y > 0 else 'below'
    if abs(y) < 1e-9:
        return 'above left' if sl > 0 else 'above right'
    if y > 0:
        return 'above left' if sl > 0 else 'above right'
    return 'below right' if sl > 0 else 'below left'


def wfig(L, w, pts, n=2, axes=True, arrow=True, grid=False, ticks=None, xlab=None, ylab=None, extra='',
         arrows=None, sc=0.4, yticks=None, x0=0, dlab=None):
    """位移–距離圖（或繩的快照）。pts=[(標籤, x)] 或 [(標籤, x, 位置)]。ticks=[(x, 文字)]（放在方格下方）。"""
    t = LAB[L]
    X = x0 + n * w.lam
    H = w.A + 1
    b = r'\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,font=\small,line cap=round]' % (sc, sc)
    if grid:
        for gx in range(0, int(round(X)) + 1):
            b += r'\draw[gray!50,line width=0.3pt] (%d,%d) -- (%d,%d);' % (gx, -H, gx, H)
        for gy in range(-H, H + 1):
            b += r'\draw[gray!50,line width=0.3pt] (0,%d) -- (%d,%d);' % (gy, int(round(X)), gy)
    if axes:
        b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (X + 1.2, xlab or t['dist'])
        b += r'\draw[-{Stealth[length=2mm]}] (0,%.2f) -- (0,%.2f) node[above] {%s};' % (-H - 0.2, H + 0.5, ylab or t['disp'])
    else:
        b += r'\draw[dashed,gray] (-0.4,0) -- (%.2f,0);' % (X + 0.4)
    b += (r'\draw[thick,domain=%.3f:%.3f,samples=241,variable=\t] plot (\t,{%.4f*sin(360*(\t-(%.4f))/%.4f)});'
          % (x0, X, w.A, w.s, w.lam))
    if ticks:
        for x, s in ticks:
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.2f) {%s};' % (x, -H, s)
            if not grid:
                b += r'\draw (%.3f,%.2f) -- ++(0,0.25);' % (x, -H)
        if not grid:
            b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-H, X, -H)
    if yticks:
        for yv, s in yticks:
            b += r'\draw (0,%.3f) -- (-0.25,%.3f) node[left,inner sep=1pt,font=\footnotesize] {%s};' % (yv, yv, s)
    for p in pts:
        lab, x = p[0], p[1]
        pos = p[2] if len(p) > 2 else lpos(w, x)
        y = w.y(x)
        b += r'\fill (%.3f,%.3f) circle (0.17); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    for lab, (x, dirn) in (arrows or {}).items():
        y = w.y(x)
        dy = 1.3 if dirn == 'up' else -1.3
        b += r'\draw[-{Stealth[length=1.8mm]},thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.45, y, x + 0.45, y + dy)
    if arrow:
        yA = H + 1.3
        a1, a2 = (X - 5, X - 1) if w.d == 'R' else (X - 1, X - 5)
        b += r'\draw[-{Stealth[length=2.2mm]},thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (a1, yA, a2, yA)
        b += r'\node[left,inner sep=4pt] at (%.2f,%.2f) {%s};' % (X - 5, yA, dlab or t['dir'])
    return b + extra + r'\end{tikzpicture}'


class Pulse:
    """單一脈衝：中心 c，闊 wd，高 H（負數為向下的脈衝），d 傳播方向。形狀 H sin²（兩端平滑接上繩）。"""
    def __init__(self, c, wd, H, d='R'):
        self.c, self.wd, self.H, self.d = c, wd, H, d

    def y(self, x):
        a = self.c - self.wd / 2
        if a < x < a + self.wd:
            return self.H * math.sin(math.pi * (x - a) / self.wd) ** 2
        return 0.0

    def slope(self, x):
        a = self.c - self.wd / 2
        if a < x < a + self.wd:
            return self.H * math.pi / self.wd * math.sin(2 * math.pi * (x - a) / self.wd)
        return 0.0

    def vel(self, x):
        k = -self.slope(x) if self.d == 'R' else self.slope(x)
        if abs(k) < 1e-9:
            return 'rest'
        return 'up' if k > 0 else 'down'


def pfig(L, p, pts, X=16, arrow=True):
    t = LAB[L]
    a = p.c - p.wd / 2
    b = r'\begin{tikzpicture}[x=0.4cm,y=0.4cm,font=\small,line cap=round]'
    b += r'\draw[dashed,gray] (-0.4,0) -- (%.2f,0);' % (X + 0.4)
    b += r'\draw[thick] (0,0) -- (%.3f,0);' % a
    b += r'\draw[thick,domain=%.3f:%.3f,samples=121,variable=\t] plot (\t,{%.4f*sin(180*(\t-%.4f)/%.4f)*sin(180*(\t-%.4f)/%.4f)});' % (a, a + p.wd, p.H, a, p.wd, a, p.wd)
    b += r'\draw[thick] (%.3f,0) -- (%.2f,0);' % (a + p.wd, X)
    b += r'\node[left] at (-0.4,0) {%s};' % t['rope']
    for q in pts:
        lab, x = q[0], q[1]
        y = p.y(x)
        sl = p.slope(x)
        if len(q) > 2:
            pos = q[2]
        elif abs(y) < 1e-9:
            pos = 'below' if p.H > 0 else 'above'
        elif abs(sl) < 1e-9:
            pos = 'above' if y > 0 else 'below'
        else:
            pos = ('above left' if sl > 0 else 'above right') if y > 0 else ('below right' if sl > 0 else 'below left')
        b += r'\fill (%.3f,%.3f) circle (0.17); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    if arrow:
        yA = max(p.H, 0) + 1.4
        a1, a2 = (X - 5, X - 1) if p.d == 'R' else (X - 1, X - 5)
        b += r'\draw[-{Stealth[length=2.2mm]},thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (a1, yA, a2, yA)
        b += r'\node[left,inner sep=4pt] at (%.2f,%.2f) {%s};' % (X - 5, yA, t['dir'])
    return b + r'\end{tikzpicture}'


def tfig(L, curves, per=2, A=2, Tu=6, ticks=None, ylab=None, legend=True, sc=0.4):
    """位移–時間圖：curves=[(標籤, 初相（度）, 樣式)]，y = A sin(360 t/T + φ)。Tu：一個周期的圖格數。"""
    t = LAB[L]
    X = per * Tu
    H = A + 1
    b = r'\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,font=\small,line cap=round]' % (sc, sc)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (X + 1.2, t['time'])
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.2f) -- (0,%.2f) node[above] {%s};' % (-H, H + 0.5, ylab or t['disp'])
    for i, (lab, ph, sty) in enumerate(curves):
        b += (r'\draw[%s,domain=0:%.3f,samples=241,variable=\t] plot (\t,{%.4f*sin(360*\t/%.4f+(%.4f))});'
              % (sty, X, A, Tu, ph))
    if ticks:
        for x, s in ticks:
            b += r'\draw (%.3f,0) -- (%.3f,-0.25);' % (x, x)
            b += r'\draw[gray,densely dotted] (%.3f,-0.25) -- (%.3f,%.2f);' % (x, x, -H)
            b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.2f) {%s};' % (x, -H, s)
    if legend and len(curves) > 1:
        yl = H + 1.0
        xl = X - 7
        for i, (lab, ph, sty) in enumerate(curves):
            b += r'\draw[%s] (%.2f,%.2f) -- ++(1.6,0) node[right] {%s};' % (sty, xl + i * 4.0, yl, lab)
    return b + r'\end{tikzpicture}'


def tpanels(L, phases, Tu=4, per=2):
    """四幅位移–時間小圖（A–D），phases[i] 為第 i 幅的初相（度）。"""
    t = LAB[L]
    b = r'\begin{tikzpicture}[x=0.32cm,y=0.32cm,font=\small,line cap=round]'
    X = Tu * per
    for i, ph in enumerate(phases):
        ox = (i % 2) * 15
        oy = -(i // 2) * 8.5
        b += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
        b += r'\node[left] at (-1.0,2.6) {\textbf{%s}};' % 'ABCD'[i]
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (%.2f,0) node[right,font=\footnotesize] {$t$};' % (X + 0.8)
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,-2.7) -- (0,3.0) node[above,font=\footnotesize] {$y$};'
        b += r'\draw[thick,domain=0:%.3f,samples=161,variable=\t] plot (\t,{2*sin(360*\t/%.3f+(%.3f))});' % (X, Tu, ph)
        tp = {0: 'below right', 90: 'below', 180: 'above right', 270: 'above'}[int(round(ph)) % 360]
        b += r'\draw (%.2f,0) -- (%.2f,-0.25); \node[%s,inner sep=2pt,font=\footnotesize] at (%.2f,0) {$T$};' % (Tu, Tu, tp, Tu)
        b += r'\end{scope}'
    return b + r'\end{tikzpicture}'


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


O3Z = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
       '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
O3E = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
       '23': '(2) and (3) only', '123': '(1), (2) and (3)'}

Q = []
_cnt = {k: 0 for k in 'ABCD'}


def _pick():
    m = min(_cnt.values())
    for k in 'ABCD':
        if _cnt[k] == m:
            return k


def MC(diff, topic, zh, en, oz, oe, ai, wz, we, fig=None, figz=None, fige=None, order='shuffle', chk=None, **kw):
    """oz/oe：選項（中/英）；ai：正確選項在 oz 的位置。order='shuffle' 時旋轉選項以平衡答案分佈。"""
    oz, oe = list(oz), list(oe or [])
    if order == 'shuffle':
        tgt = 'ABCD'.index(_pick())
        r = (ai - tgt) % 4
        oz = oz[r:] + oz[:r]
        oe = oe[r:] + oe[:r]
        ai = tgt
    elif order == 'o3':
        # oz：可用的錯誤 key（按合理程度排列，最少 3 個）；oe 不用；ai：正確 key（字串）
        import itertools
        allk = ['1', '2', '3', '12', '13', '23', '123']
        ck, pool = ai, [k for k in oz if k != ai]
        tgt = 'ABCD'.index(_pick())
        best = None
        for comb in itertools.combinations(pool, 3):
            seq = sorted(list(comb) + [ck], key=allk.index)
            if seq.index(ck) == tgt:
                best = seq
                break
        if best is None:
            best = sorted(pool[:3] + [ck], key=allk.index)
        ai = best.index(ck)
        oz = [O3Z[k] for k in best]
        oe = [O3E[k] for k in best]
    ans = 'ABCD'[ai]
    _cnt[ans] += 1
    q = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'opts_zh': oz, 'opts_en': oe,
         'answer': ans, 'why_zh': wz, 'why_en': we}
    if fig:
        q['fig'] = fig
    if figz:
        q['fig_zh'], q['fig_en'] = figz, fige
    if chk is not None:
        q['_chk'] = chk
    q.update(kw)
    Q.append(q)
    return q


def MCw(diff, topic, zh, en, oz, oe, ai, wz, we, wave_fn, **kw):
    """圖由 wave_fn(L) 產生（中英各一）。"""
    return MC(diff, topic, zh, en, oz, oe, ai, wz, we, figz=wave_fn('zh'), fige=wave_fn('en'), **kw)


def SQ(diff, topic, zh, en, parts, fn=None, fig=None, **kw):
    q = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    if fn:
        q['fig_zh'], q['fig_en'] = fn('zh'), fn('en')
    if fig:
        q['fig'] = fig
    q.update(kw)
    Q.append(q)
    return q


def P(marks, zh, en, mz, me, mark, lines=None, **kw):
    d = {'marks': marks, 'lines': lines or max(2, marks + 1), 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, zh, en, az, ae, lines=None, fn=None):
    q = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines or marks + 2,
         'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    if fn:
        q['fig_zh'], q['fig_en'] = fn('zh'), fn('en')
    Q.append(q)
    return q


def lw(L, zh, en):
    return zh if L == 'zh' else en


def inner(f):
    i = f.index(']') + 1
    return f[i:f.rindex(r'\end{tikzpicture}')]


def combine(f1, f2, dx, c1=None, c2=None, cy=-4.4, w1=8, w2=6):
    """兩幅 0.4 cm 圖並排；c1、c2 為小標題。"""
    b = r'\begin{tikzpicture}[x=0.4cm,y=0.4cm,font=\small,line cap=round]' + inner(f1)
    if c1:
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (w1, cy, c1)
    b += r'\begin{scope}[shift={(%.2f,0)}]' % dx + inner(f2)
    if c2:
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (w2, cy, c2)
    return b + r'\end{scope}\end{tikzpicture}'


def vcomb(f1, f2, dy=-6.5, dx=0.5, sc2=0.8):
    """上：0.4 cm 圖；下：tpanels（0.32 cm，再縮放 sc2/0.32*0.4）。"""
    b = r'\begin{tikzpicture}[x=0.4cm,y=0.4cm,font=\small,line cap=round]' + inner(f1)
    b += r'\begin{scope}[shift={(%.2f,%.2f)},x=0.32cm,y=0.32cm]' % (dx, dy) + inner(f2) + r'\end{scope}'
    return b + r'\end{tikzpicture}'


DZ = ['向上', '向下', '向左', '向右']
DE = ['upwards', 'downwards', 'to the left', 'to the right']
DI = {'up': 0, 'down': 1}


def whyv(w, lab, x, L):
    v = w.vel(x)
    nx = {'R': ('右', 'right'), 'L': ('左', 'left')}[w.d]
    if v == 'rest':
        return lw(L, '%s 在波峰或波谷，此刻瞬時靜止。' % lab, '%s is at a crest or trough, so it is momentarily at rest.' % lab)
    hi = (v == 'up')
    return lw(L, '波向%s傳播。把波形稍向%s移動畫出下一刻的波形，%s 處的波形會變得較%s，所以 %s 此刻%s運動。'
              % (nx[0], nx[0], lab, '高' if hi else '低', lab, '向上' if hi else '向下'),
              'The wave travels to the %s. Shift the waveform slightly to the %s to get the waveform a moment later: at %s it becomes %s, so %s is moving %s.'
              % (nx[1], nx[1], lab, 'higher' if hi else 'lower', lab, 'upwards' if hi else 'downwards'))


RZ = '橫波中繩上的粒子只會垂直於傳播方向（上下）振動，不會向左或向右移動。'
RE = 'In a transverse wave the particles of the rope vibrate only perpendicular to the direction of travel (up and down); they do not move to the left or right.'

#@@TM_MC@@

# ======================= tmotion：MC（33） =======================
TM = 'tmotion'
IRZ, IRE = '圖示為一列沿繩向右傳播的橫波在某一刻的波形。', 'The figure shows the shape of a rope at an instant as a transverse wave travels to the right along it.'
ILZ, ILE = '圖示為一列沿繩向左傳播的橫波在某一刻的波形。', 'The figure shows the shape of a rope at an instant as a transverse wave travels to the left along it.'

# T1
w = Wv(s=0, d='R')
MCw(1, TM, IRZ + 'P 是繩上的一點。此刻 P 向哪一方向運動？', IRE + ' P is a point on the rope. In which direction is P moving at this instant?',
    DZ, DE, DI[w.vel(5)], whyv(w, 'P', 5, 'zh') + RZ + '選「向右」是把粒子的運動誤當作波的傳播方向。',
    whyv(w, 'P', 5, 'en') + ' ' + RE + ' Choosing “to the right” confuses the particle motion with the direction of travel of the wave.',
    lambda L, w=w: wfig(L, w, [('P', 5)], axes=False), chk=DZ[DI[w.vel(5)]])

# T2
w = Wv(s=2, d='L')
x2 = 11
MCw(1, TM, ILZ + 'Q 是繩上的一點。此刻 Q 向哪一方向運動？', ILE + ' Q is a point on the rope. In which direction is Q moving at this instant?',
    DZ, DE, DI[w.vel(x2)], whyv(w, 'Q', x2, 'zh') + '選「向左」是把波的傳播方向當作粒子的運動方向。',
    whyv(w, 'Q', x2, 'en') + ' “To the left” is the direction of travel of the wave, not the motion of the particle.',
    lambda L, w=w: wfig(L, w, [('Q', x2)], axes=False))

# T3
w = Wv(s=0, d='R')
MCw(1, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。P、Q、R、S 是波上的四顆粒子。此刻哪一顆粒子瞬時靜止？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. P, Q, R and S are four particles on the wave. Which particle is momentarily at rest at this instant?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 1,
    'Q 在波峰，位移最大，正要由向上運動轉為向下運動，所以瞬時速度為零。R 在平衡位置，速率最大；P 和 S 正在運動。',
    'Q is at a crest (maximum displacement) and is about to change from moving up to moving down, so its velocity is momentarily zero. R is at the equilibrium position and has the maximum speed; P and S are moving.',
    lambda L, w=w: wfig(L, w, [('P', 1), ('Q', 2), ('R', 4), ('S', 7)]), order='fixed')
assert w.vel(2) == 'rest' and w.vel(1) != 'rest' and w.vel(4) != 'rest' and w.vel(7) != 'rest'

# T4
w = Wv(s=1, d='L')
MCw(1, TM, '圖示為一列向左傳播的橫波在某一刻的位移–距離關係線圖。P、Q、R、S 是波上的四顆粒子。此刻哪一顆粒子的速率最大？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the left at an instant. P, Q, R and S are four particles on the wave. Which particle has the greatest speed at this instant?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 2,
    'R 在平衡位置（位移為零），粒子經過平衡位置時速率最大。Q 在波峰，瞬時靜止；P 和 S 的位移不為零，速率較小。選 Q 是誤以為位移最大便速率最大。',
    'R is at the equilibrium position (zero displacement), where a particle moves fastest. Q is at a crest and is momentarily at rest; P and S have non-zero displacements and smaller speeds. Choosing Q wrongly assumes that the largest displacement means the largest speed.',
    lambda L, w=w: wfig(L, w, [('P', 2), ('Q', 3), ('R', 5), ('S', 6)]), order='fixed')
assert w.vel(3) == 'rest' and w.speed(5) > max(w.speed(2), w.speed(6))

# T5
MC(1, TM, '一列橫波沿一條水平的長繩向東傳播。繩上的粒子怎樣運動？',
   'A transverse wave travels east along a long horizontal rope. How do the particles of the rope move?',
   ['只會上下振動，不會隨波向東移動', '隨波一起向東移動', '向西移動', '一邊上下振動，一邊慢慢向東移動'],
   ['They only vibrate up and down and do not move east with the wave', 'They move east together with the wave',
    'They move west', 'They vibrate up and down while drifting slowly east'], 0,
   '波傳遞的是能量和波形，不是介質。橫波中粒子只在平衡位置附近垂直於傳播方向（上下）振動，一個周期後回到原來位置，沒有淨向東或向西的移動。',
   'A wave transfers energy and the waveform, not the medium. In a transverse wave each particle vibrates about its equilibrium position perpendicular to the direction of travel (up and down) and returns to the same place after each period, with no net movement east or west.')

# T6
w = Wv(s=0, d='R')
pts6 = [('P', 3), ('Q', 6), ('R', 9), ('S', 12)]
down = [p for p in pts6 if w.vel(p[1]) == 'down']
assert len(down) == 1
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。此刻哪一顆粒子正向下運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which particle is moving downwards at this instant?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], [p[0] for p in pts6].index(down[0][0]),
    '把波形稍向右移：R 處的波形變低，所以 R 向下運動；P 和 S 處的波形變高，向上運動；Q 在波谷，瞬時靜止。選 P 是把波形向左移（弄錯方向）所致。',
    'Shift the waveform slightly to the right: at R the waveform becomes lower, so R moves down; at P and S it becomes higher, so they move up; Q is at a trough and is momentarily at rest. Choosing P comes from shifting the waveform the wrong way.',
    lambda L, w=w: wfig(L, w, pts6), order='fixed')
assert w.vel(3) == 'up' and w.vel(12) == 'up' and w.vel(6) == 'rest'

# T7
w = Wv(s=0, d='R')
MCw(2, TM, '圖示為一條繩在某一刻的形狀，一列橫波正沿繩傳播。此刻繩上的點 P 正向上運動。波向哪一方向傳播？',
    'The figure shows the shape of a rope at an instant as a transverse wave travels along it. At this instant, point P on the rope is moving upwards. In which direction does the wave travel?',
    ['向右', '向左', '向上', '不能確定'], ['To the right', 'To the left', 'Upwards', 'It cannot be determined'], 0,
    '假設波向右傳播：把波形稍向右移，P 處的波形變高，P 向上運動，與題目相符。若波向左傳播，P 便會向下運動。所以波向右傳播。波沿繩傳播，不會「向上」傳播；由粒子的運動方向已可判斷傳播方向，並非不能確定。',
    'Suppose the wave travels to the right: shifting the waveform slightly to the right makes it higher at P, so P moves up, as given. If the wave travelled to the left, P would move down. Hence the wave travels to the right. The wave travels along the rope, not “upwards”, and the motion of P is enough to decide the direction.',
    lambda L, w=w: wfig(L, w, [('P', 5)], axes=False, arrow=False))
assert w.vel(5) == 'up'

# T8
w = Wv(s=0, d='R')
assert w.vel(2) == 'rest' and w.vel(4) == 'up' and w.acc(6) == 'up'
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。P 在波峰，Q 在平衡位置，R 在波谷。下列哪些描述此刻的情況是正確的？\\\\'
    '(1) P 瞬時靜止。\\\\(2) Q 正向下運動。\\\\(3) R 的加速度向上。',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. P is at a crest, Q is at the equilibrium position and R is at a trough. Which of the following descriptions of this instant are correct?\\\\'
    '(1) P is momentarily at rest.\\\\(2) Q is moving downwards.\\\\(3) The acceleration of R is upwards.',
    ['1', '3', '123', '12', '23'], None, '13',
    '(1) 正確：波峰的粒子瞬時靜止。(2) 錯誤：把波形稍向右移，Q 處的波形變高，Q 向上運動。(3) 正確：粒子的加速度總是指向平衡位置，R 在平衡位置下方，加速度向上。',
    '(1) Correct: a particle at a crest is momentarily at rest. (2) Incorrect: shifting the waveform slightly to the right makes it higher at Q, so Q moves up. (3) Correct: the acceleration of a particle always points towards the equilibrium position; R is below it, so its acceleration is upwards.',
    lambda L, w=w: wfig(L, w, [('P', 2), ('Q', 4), ('R', 6)]), order='o3')

# T9
MC(2, TM, '一列橫波沿一條弦線傳播。某一刻，弦線上的粒子 X 在平衡位置下方，並正向下運動。此刻 X 的加速度方向是',
   'A transverse wave travels along a string. At an instant, particle X of the string is below its equilibrium position and is moving downwards. At this instant, the direction of the acceleration of X is',
   ['向上', '向下', '沿波的傳播方向', '不能確定，因加速度為零'],
   ['upwards', 'downwards', 'along the direction of travel of the wave', 'undefined, since the acceleration is zero'], 0,
   '粒子在平衡位置附近振動，加速度總是指向平衡位置。X 在平衡位置下方，所以加速度向上（X 向下運動但正在減速）。加速度方向不一定與運動方向相同，選「向下」是把兩者混淆；加速度只在平衡位置才為零。',
   'A particle vibrates about its equilibrium position and its acceleration always points towards that position. X is below the equilibrium position, so its acceleration is upwards (X is moving down but slowing down). The acceleration need not be in the direction of motion, so “downwards” confuses the two; the acceleration is zero only at the equilibrium position.')

# T10
MC(2, TM, '一列橫波沿繩傳播。某一刻，繩上的粒子 Y 剛好經過其平衡位置。此刻 Y 的速率和加速度的量值分別是',
   'A transverse wave travels along a rope. At an instant, particle Y of the rope is passing through its equilibrium position. At this instant, the speed of Y and the magnitude of its acceleration are respectively',
   ['速率最大；加速度為零', '速率為零；加速度最大', '速率最大；加速度最大', '速率為零；加速度為零'],
   ['maximum; zero', 'zero; maximum', 'maximum; maximum', 'zero; zero'], 0,
   '粒子經過平衡位置時位移為零，速率最大；加速度指向平衡位置，其量值隨位移增大而增大，所以在平衡位置時為零。速率為零、加速度最大是粒子在波峰或波谷的情況。',
   'At the equilibrium position the displacement is zero and the particle moves fastest; the acceleration points towards the equilibrium position and increases with the displacement, so it is zero there. Zero speed with maximum acceleration describes a particle at a crest or trough.')

# T11
w = Wv(s=0, d='R', A=2)


def cork(L, w=w, xc=3):
    y = w.y(xc)
    ex = r'\draw[fill=white,thick] (%.3f,%.3f) circle (0.42);' % (xc, y + 0.28)
    ex += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (xc + 0.3, y + 0.6, lw(L, '軟木塞', 'cork'))
    return wfig(L, w, [], axes=False, extra=ex, dlab=lw(L, '波的傳播方向（向岸邊）', 'direction of travel (towards the shore)'))


assert w.vel(3) == 'up'
MC(1, TM, '水波由海面向岸邊（向右）傳播。圖示為某一刻水面的形狀，水面上浮着一個軟木塞。此刻軟木塞向哪一方向運動？（把水波當作橫波處理。）',
   'Water waves travel across the sea towards the shore (to the right). The figure shows the water surface at an instant, with a cork floating on it. In which direction is the cork moving at this instant? (Treat the water waves as transverse waves.)',
   ['向上', '向下', '向岸邊移動', '離開岸邊'], ['Upwards', 'Downwards', 'Towards the shore', 'Away from the shore'], 0,
   '波向右傳播。把波形稍向右移，軟木塞處的水面變高，所以軟木塞向上運動。水波只傳遞能量，軟木塞只在原位附近上下振動，不會被波帶到岸邊。',
   'The wave travels to the right. Shifting the waveform slightly to the right makes the water surface higher at the cork, so the cork moves up. The wave transfers energy only; the cork just bobs up and down about its position and is not carried to the shore.',
   figz=cork('zh'), fige=cork('en'))

# T12
w = Wv(s=0, d='R')
pts12 = [('P', 1), ('Q', 3), ('R', 5), ('S', 7)]
vv = {p[0]: w.vel(p[1]) for p in pts12}
assert vv == {'P': 'down', 'Q': 'up', 'R': 'up', 'S': 'down'}
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。此刻下列哪兩顆粒子的運動方向相同？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which two particles are moving in the same direction at this instant?',
    ['P 和 Q', 'P 和 R', 'Q 和 R', 'Q 和 S'], ['P and Q', 'P and R', 'Q and R', 'Q and S'], 2,
    '把波形稍向右移：Q 和 R 處的波形變高，兩者都向上運動；P 和 S 處的波形變低，兩者都向下運動。選項中只有「Q 和 R」方向相同。選「P 和 Q」是以為位移同為正便運動方向相同。',
    'Shift the waveform slightly to the right: at Q and R the waveform becomes higher, so both move up; at P and S it becomes lower, so both move down. Only “Q and R” among the options move in the same direction. “P and Q” wrongly assumes that particles with positive displacements move the same way.',
    lambda L, w=w: wfig(L, w, pts12), order='fixed')

# T13
w = Wv(s=0, d='R')
assert w.vel(1) == 'down' and w.y(1) > 0
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。下列哪一項正確描述粒子 P 此刻的運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which of the following correctly describes the motion of particle P at this instant?',
    ['向下運動，速率正在增加', '向下運動，速率正在減小', '向上運動，速率正在增加', '向上運動，速率正在減小'],
    ['Moving downwards with increasing speed', 'Moving downwards with decreasing speed', 'Moving upwards with increasing speed', 'Moving upwards with decreasing speed'], 0,
    '把波形稍向右移，P 處的波形變低，所以 P 向下運動。P 在平衡位置上方並正移向平衡位置，而粒子愈接近平衡位置速率愈大，所以速率正在增加。',
    'Shifting the waveform slightly to the right makes it lower at P, so P moves down. P is above the equilibrium position and moving towards it, and a particle moves faster as it approaches the equilibrium position, so its speed is increasing.',
    lambda L, w=w: wfig(L, w, [('P', 1)]))

# T14
w = Wv(s=0)
fP = lambda L: combine(wfig(L, w, [('P', 4)], arrow=False, n=1.5), tfig(L, [('P', 180, 'thick')], per=1.5, Tu=6), 19,
                       lw(L, '位移–距離圖（$t = 0$）', 'displacement–distance graph ($t = 0$)'),
                       lw(L, 'P 的位移–時間圖', 'displacement–time graph of P'), w1=6, w2=4.5)
wl = Wv(s=0, d='L')
assert wl.vel(4) == 'down'
MC(3, TM, '一列橫波沿繩傳播。左圖顯示 $t = 0$ 時繩的位移–距離關係線圖，右圖顯示繩上粒子 P 由 $t = 0$ 開始的位移–時間關係線圖。波向哪一方向傳播？',
   'A transverse wave travels along a rope. The left graph shows the displacement–distance graph of the rope at $t = 0$, and the right graph shows the displacement–time graph of particle P on the rope from $t = 0$. In which direction does the wave travel?',
   ['向左', '向右', '向上', '不能確定'], ['To the left', 'To the right', 'Upwards', 'It cannot be determined'], 0,
   '由位移–時間圖，$t = 0$ 後 P 的位移變為負，所以 $t = 0$ 時 P 由平衡位置向下運動。在位移–距離圖中，若波向右傳播，把波形稍向右移會令 P 處變高（向上），不符；若波向左傳播，P 處變低（向下），相符。所以波向左傳播。',
   'From the displacement–time graph, the displacement of P becomes negative just after $t = 0$, so at $t = 0$ P is moving down from its equilibrium position. In the displacement–distance graph, if the wave travelled to the right, shifting it slightly right would make P higher (moving up), which does not agree; shifting it left makes P lower (moving down), which agrees. So the wave travels to the left.',
   figz=fP('zh'), fige=fP('en'))

# T15
w = Wv(s=0, d='R')
pts15 = [('P', 1), ('Q', 5), ('R', 8), ('S', 11)]
dc = {p[0]: w.to_crest(p[1]) for p in pts15}
assert min(dc, key=dc.get) == 'S'
MCw(3, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。由此刻起，哪一顆粒子會最先到達波峰？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. From this instant, which particle will be the first to reach a crest?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 3,
    '波向右傳播，粒子要等它左方最近的波峰移到它的位置才到達波峰。各粒子與左方最近波峰的距離：P 為 $\\tfrac78\\lambda$、Q 為 $\\tfrac38\\lambda$、R 為 $\\tfrac34\\lambda$、S 為 $\\tfrac18\\lambda$，所以 S 最先到達波峰。選 P 是以為右邊的波峰會向左移過來。',
    'The wave travels to the right, so a particle reaches a crest when the nearest crest on its left arrives. The distances to the nearest crest on the left are: P $\\tfrac78\\lambda$, Q $\\tfrac38\\lambda$, R $\\tfrac34\\lambda$, S $\\tfrac18\\lambda$. So S reaches a crest first. Choosing P assumes that the crest on the right moves leftwards.',
    lambda L, w=w: wfig(L, w, pts15), order='fixed')
assert [dc[k] for k in 'PQRS'] == [7, 3, 6, 1]

# T16
w = Wv(s=0, d='R')
pts16 = [('P', 3), ('Q', 4), ('R', 8), ('S', 10)]
assert w.vel(4) == 'up' and w.vel(8) == 'down' and w.vel(3) == 'up' and w.vel(10) == 'rest'
MCw(1, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。此刻哪一顆粒子以最大速率向下運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which particle is moving downwards with the greatest speed at this instant?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 2,
    'Q 和 R 都在平衡位置，速率最大；把波形稍向右移，Q 處變高（向上），R 處變低（向下），所以答案是 R。P 向上運動，而且不在平衡位置；S 在波峰，瞬時靜止。選 Q 是把波形向左移（弄錯方向）。',
    'Q and R are both at the equilibrium position and move fastest; shifting the waveform slightly to the right, it becomes higher at Q (moving up) and lower at R (moving down), so the answer is R. P moves up and is not at the equilibrium position; S is at a crest and is momentarily at rest. Choosing Q comes from shifting the waveform the wrong way.',
    lambda L, w=w: wfig(L, w, pts16), order='fixed')

# T17
MC(1, TM, '一條長軟彈簧平放在光滑的桌面上。學生把彈簧的一端在桌面上左右來回（垂直於彈簧的長度）擺動，令一列橫波沿彈簧傳播。彈簧中間一圈塗了顏色。這一圈怎樣運動？',
   'A long slinky spring lies on a smooth bench. A student moves one end of the spring from side to side on the bench (perpendicular to the length of the spring), so that a transverse wave travels along the spring. A coil in the middle of the spring is painted. How does this coil move?',
   ['垂直於彈簧的長度來回振動', '沿彈簧的長度來回振動', '沿波的傳播方向移到彈簧的另一端', '保持靜止不動'],
   ['It vibrates to and fro perpendicular to the length of the spring', 'It vibrates to and fro along the length of the spring',
    'It moves along with the wave to the far end of the spring', 'It stays at rest'], 0,
   '橫波中介質粒子的振動方向垂直於波的傳播方向。波沿彈簧的長度傳播，所以塗色的一圈垂直於彈簧的長度來回振動，不會隨波移走。沿長度振動是縱波的情況。',
   'In a transverse wave the particles vibrate perpendicular to the direction of travel. The wave travels along the length of the spring, so the painted coil vibrates perpendicular to the length of the spring and is not carried away. Vibration along the length would be a longitudinal wave.')

# T18
w = Wv(s=2, d='L')
assert w.vel(3) == 'up' and w.vel(5) == 'down' and w.vel(4) == 'rest'
MCw(2, TM, '圖示為一列向左傳播的橫波在某一刻的位移–距離關係線圖。X 和 Y 位於同一個波峰的兩旁。此刻 X 和 Y 分別向哪一方向運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the left at an instant. X and Y are on the two sides of the same crest. In which directions are X and Y moving at this instant?',
    ['X 向上，Y 向下', 'X 向下，Y 向上', 'X 和 Y 都向上', 'X 和 Y 都向下'],
    ['X upwards, Y downwards', 'X downwards, Y upwards', 'Both upwards', 'Both downwards'], 0,
    '波向左傳播，把波形稍向左移，波峰移近 X：X 處的波形變高，X 向上；Y 處的波形變低，Y 向下。選「X 向下，Y 向上」是把波形向右移（弄錯方向）。X 和 Y 位移相近，但運動方向相反。',
    'The wave travels to the left. Shifting the waveform slightly to the left brings the crest towards X: the waveform becomes higher at X (X moves up) and lower at Y (Y moves down). “X down, Y up” comes from shifting the wrong way. X and Y have similar displacements but opposite motions.',
    lambda L, w=w: wfig(L, w, [('X', 3), ('Y', 5)]))

# T19
w = Wv(s=0, d='R')
pts19 = [('W', 3), ('X', 5), ('Y', 9), ('Z', 15)]
ok = [p[0] for p in pts19 if w.y(p[1]) > 0 and w.vel(p[1]) == 'down']
assert ok == ['Y']
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。此刻粒子 K 的位移為正，並正向下運動。K 可能是圖中哪一點？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. At this instant, particle K has a positive displacement and is moving downwards. Which point in the figure could be K?',
    ['W', 'X', 'Y', 'Z'], ['W', 'X', 'Y', 'Z'], 2,
    '位移為正的點只有 W 和 Y。把波形稍向右移：W 處變高（向上），Y 處變低（向下），所以 K 是 Y。X 和 Z 的位移為負（Z 雖向下運動，但位移為負）。',
    'Only W and Y have positive displacements. Shifting the waveform slightly to the right: it becomes higher at W (moving up) and lower at Y (moving down), so K is Y. X and Z have negative displacements (Z moves down but its displacement is negative).',
    lambda L, w=w: wfig(L, w, pts19), order='fixed')
assert w.vel(15) == 'down'

# T20
MC(2, TM, '一列橫波沿繩傳播，周期為 $T$。某一刻繩上的粒子 R 在波谷。在其後的 $\\tfrac14 T$ 內，R 怎樣運動？',
   'A transverse wave of period $T$ travels along a rope. At an instant, particle R of the rope is at a trough. How does R move during the next $\\tfrac14 T$?',
   ['向上運動，速率逐漸增加', '向上運動，速率逐漸減小', '向下運動，速率逐漸增加', '保持靜止'],
   ['It moves upwards with increasing speed', 'It moves upwards with decreasing speed', 'It moves downwards with increasing speed', 'It stays at rest'], 0,
   'R 在波谷時瞬時靜止，其後向上返回平衡位置；$\\tfrac14 T$ 後剛到達平衡位置。粒子愈接近平衡位置速率愈大，所以 R 向上運動，速率逐漸增加。不論波向哪方向傳播，波谷的粒子之後都向上運動。',
   'At the trough R is momentarily at rest; it then moves up towards the equilibrium position, which it reaches after $\\tfrac14 T$. A particle speeds up as it approaches the equilibrium position, so R moves up with increasing speed. Whichever way the wave travels, a particle at a trough moves up next.')

# T21
MC(2, TM, '一列橫波沿繩傳播。一名學生說：「在波峰的粒子位移最大，所以它的速率也最大。」此刻在波峰的粒子，其速率及加速度的方向應是',
   'A transverse wave travels along a rope. A student says, “The particle at a crest has the greatest displacement, so it also has the greatest speed.” For a particle at a crest at this instant, its speed and the direction of its acceleration are actually',
   ['速率為零；加速度向下', '速率為零；加速度向上', '速率最大；加速度向下', '速率最大；加速度為零'],
   ['zero speed; acceleration downwards', 'zero speed; acceleration upwards', 'greatest speed; acceleration downwards', 'greatest speed; zero acceleration'], 0,
   '在波峰的粒子正由向上轉為向下運動，瞬時速率為零（學生說法錯誤）。它在平衡位置上方最遠處，加速度指向平衡位置，即向下，且量值最大。',
   'A particle at a crest is changing from moving up to moving down, so its speed is momentarily zero (the student is wrong). It is furthest above the equilibrium position, so its acceleration points towards the equilibrium position, i.e. downwards, with the greatest magnitude.')

# T22
p = Pulse(8, 6, 2.5, 'R')
pts22 = [('A', 9.8), ('B', 8), ('C', 6.2), ('D', 13.5)]
vv = [p.vel(x) for _, x in pts22]
assert vv == ['up', 'rest', 'down', 'rest']
MC(2, TM, '一個向上的脈衝沿一條長繩向右傳播。圖示為某一刻繩的形狀，A、B、C、D 是繩上的四點，其中 B 在脈衝的最高點。此刻哪一點正向下運動？',
   'An upward pulse travels to the right along a long rope. The figure shows the rope at an instant. A, B, C and D are four points on the rope, where B is at the top of the pulse. Which point is moving downwards at this instant?',
   ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], 2,
   '把脈衝稍向右移：脈衝前方的 A 處變高，A 向上運動；脈衝後方的 C 處變低，C 向下運動；B 在最高點，瞬時靜止；D 在脈衝前方，脈衝未到，D 保持靜止。',
   'Shift the pulse slightly to the right: at A (the front of the pulse) the rope becomes higher, so A moves up; at C (the back) it becomes lower, so C moves down; B is at the top and momentarily at rest; D is ahead of the pulse, which has not reached it, so D is at rest.',
   figz=pfig('zh', p, pts22), fige=pfig('en', p, pts22), order='fixed')

# T23
p = Pulse(8, 6, -2.5, 'L')
pts23 = [('P', 6.2), ('Q', 9.8)]
vv = [p.vel(x) for _, x in pts23]
assert vv == ['down', 'up'], vv
MC(2, TM, '一個向下的脈衝沿一條長繩向左傳播。圖示為某一刻繩的形狀。此刻繩上的點 P 和 Q 分別向哪一方向運動？',
   'A downward pulse travels to the left along a long rope. The figure shows the rope at an instant. In which directions are points P and Q on the rope moving at this instant?',
   ['P 向下，Q 向上', 'P 向上，Q 向下', 'P 和 Q 都向下', 'P 向左，Q 向右'],
   ['P downwards, Q upwards', 'P upwards, Q downwards', 'Both downwards', 'P to the left, Q to the right'], 0,
   '把脈衝稍向左移：P 在脈衝的前方（左邊），該處的繩變低，P 向下運動；Q 在脈衝的後方，該處的繩回升，Q 向上運動。粒子只會上下運動，不會左右移動。',
   'Shift the pulse slightly to the left: P is at the front (left side) of the pulse, where the rope becomes lower, so P moves down; Q is at the back, where the rope rises again, so Q moves up. The particles move only up and down, not left or right.',
   figz=pfig('zh', p, pts23), fige=pfig('en', p, pts23))

# T24
p = Pulse(6, 6, 2.5, 'R')
pts24 = [('X', 6), ('Y', 12.5)]
MC(3, TM, '一個向上的脈衝沿一條長繩向右傳播。圖示為某一刻繩的形狀，X 在脈衝的最高點，Y 在脈衝的前方。下列哪些敘述是正確的？\\\\'
   '(1) 此刻 Y 靜止。\\\\(2) 此刻 X 正向右運動。\\\\(3) 整個脈衝經過 Y 之後，Y 會回到原來的位置。',
   'An upward pulse travels to the right along a long rope. The figure shows the rope at an instant. X is at the top of the pulse and Y is ahead of the pulse. Which of the following statements are correct?\\\\'
   '(1) Y is at rest at this instant.\\\\(2) X is moving to the right at this instant.\\\\(3) After the whole pulse has passed Y, Y returns to its original position.',
   ['1', '3', '12', '23', '123'], None, '13',
   '(1) 正確：脈衝未到 Y，Y 靜止。(2) 錯誤：X 在最高點，瞬時靜止；而且繩上的點只會上下運動，不會隨脈衝向右移。(3) 正確：脈衝經過時 Y 先向上、再向下，脈衝過後回到原來位置，繩沒有被移走。',
   '(1) Correct: the pulse has not reached Y, so Y is at rest. (2) Incorrect: X is at the top and momentarily at rest; besides, points on the rope only move up and down and are not carried to the right. (3) Correct: as the pulse passes, Y moves up then down and finally returns to its original position; the rope is not carried along.',
   figz=pfig('zh', p, pts24), fige=pfig('en', p, pts24), order='o3')

# T25（人浪）
w = Wv(s=0, d='R', A=2)


def crowd(L, w=w, labs=(('P', 1), ('Q', 3), ('R', 6), ('S', 10)), d='R'):
    b = r'\begin{tikzpicture}[x=0.4cm,y=0.4cm,font=\small,line cap=round]'
    b += r'\draw[dashed,gray] (-0.4,0) -- (16.4,0);'
    for i in range(17):
        y = w.y(i)
        b += r'\draw[thick] (%d,-3.2) -- (%d,%.3f); \fill (%d,%.3f) circle (0.3);' % (i, i, y, i, y)
    for lab, x in labs:
        b += r'\node[below,inner sep=2pt] at (%d,-3.2) {%s};' % (x, lab)
    a1, a2 = (11, 15) if d == 'R' else (15, 11)
    b += r'\draw[-{Stealth[length=2.2mm]},thick] (%d,3.6) -- (%d,3.6); \node[left,inner sep=4pt] at (11,3.6) {%s};' % (a1, a2, lw(L, '人浪的傳播方向', 'direction of travel of the wave'))
    b += r'\node[left,align=right,font=\footnotesize] at (-0.6,0) {%s};' % lw(L, '頭部的\\\\平均高度', 'average\\\\head height')
    return b + r'\end{tikzpicture}'


wl25 = Wv(s=0, d='L', A=2)
vv = {lab: wl25.vel(x) for lab, x in (('P', 1), ('Q', 3), ('R', 6), ('S', 10))}
assert vv == {'P': 'up', 'Q': 'down', 'R': 'rest', 'S': 'rest'}
MC(2, TM, '在一個籃球場的看台上，觀眾玩「人浪」：每名觀眾輪流站起再坐下，令「人浪」沿看台向左傳播。圖示為某一刻一排觀眾頭部的高度（每條直線代表一名觀眾），可把人浪當作橫波處理。此刻哪一名觀眾正在坐下（頭部向下移）？',
   'Spectators in a basketball arena perform a “Mexican wave”: each spectator stands up and sits down in turn, so that the wave travels to the left along the stand. The figure shows the heights of the heads of a row of spectators at an instant (each line represents one spectator). Treat the wave as a transverse wave. Which spectator is sitting down (head moving downwards) at this instant?',
   ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 1,
   '把「波形」稍向左移：Q 處變低，Q 正坐下；P 處變高，P 正站起來；R 在最低點、S 在最高點，瞬時不動。選 P 是把波形向右移（弄錯方向）。觀眾本身沒有沿看台移動，傳播的只是「站起」這個動作（波形）。',
   'Shift the “waveform” slightly to the left: it becomes lower at Q, so Q is sitting down; it becomes higher at P, so P is standing up; R is at the lowest point and S at the highest point, momentarily not moving. Choosing P comes from shifting the waveform the wrong way. The spectators do not move along the stand; only the pattern (the waveform) travels.',
   figz=crowd('zh', wl25, d='L'), fige=crowd('en', wl25, d='L'), order='fixed')

# T26（選位移–時間圖）
w = Wv(s=0, d='R')
x26 = 6
ph0 = 360 * (x26 - w.s) / w.lam
ph_ok = (180 - ph0) % 360      # y_P(t) = A sin(φ0 − 360 t/T) = A sin(360 t/T + 180 − φ0)
assert abs(ph_ok - 270) < 1e-9
_t = 'ABCD'.index(_pick())
cands = [90, 0, 180]
phs = cands[:]
phs.insert(_t, ph_ok)
MC(3, TM, '圖示為一列向右傳播的橫波在 $t = 0$ 時的位移–距離關係線圖，周期為 $T$。下列哪一幅線圖顯示粒子 P 由 $t = 0$ 開始的位移–時間關係？',
   'The figure shows the displacement–distance graph of a transverse wave of period $T$ travelling to the right at $t = 0$. Which graph shows the displacement–time relation of particle P from $t = 0$?',
   ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], _t,
   '$t = 0$ 時 P 在波谷，位移為負的最大值，瞬時靜止，之後向上運動。所以位移–時間圖由 $-A$ 開始上升，在 $t = \\tfrac14T$ 回到零、$t = \\tfrac12T$ 到達 $+A$。由 $+A$ 開始的線圖是把 P 誤當在波峰；由零開始的兩幅線圖是誤以為 P 在平衡位置。',
   'At $t = 0$ P is at a trough: its displacement is the negative maximum, it is momentarily at rest and then moves up. So the graph starts at $-A$ and rises, reaching zero at $t = \\tfrac14T$ and $+A$ at $t = \\tfrac12T$. A graph starting at $+A$ treats P as being at a crest; the graphs starting at zero wrongly put P at the equilibrium position.',
   figz=vcomb(wfig('zh', w, [('P', x26)]), tpanels('zh', phs)), fige=vcomb(wfig('en', w, [('P', x26)]), tpanels('en', phs)), order='fixed')

# T27
MC(2, TM, '一列橫波沿繩傳播。某一刻，繩上的粒子 W 在平衡位置上方，並正向下運動。下列哪一項正確描述 W 此刻的速率及加速度？',
   'A transverse wave travels along a rope. At an instant, particle W of the rope is above its equilibrium position and is moving downwards. Which of the following correctly describes the speed and acceleration of W at this instant?',
   ['速率正在增加；加速度向下', '速率正在減小；加速度向下', '速率正在增加；加速度向上', '速率正在減小；加速度向上'],
   ['Speed increasing; acceleration downwards', 'Speed decreasing; acceleration downwards', 'Speed increasing; acceleration upwards', 'Speed decreasing; acceleration upwards'], 0,
   'W 在平衡位置上方，加速度指向平衡位置，即向下。W 正向下移向平衡位置，加速度與運動方向相同，所以速率正在增加（到平衡位置時速率最大）。選「加速度向上」是誤以為加速度與位移同方向。',
   'W is above the equilibrium position, so its acceleration points towards it, i.e. downwards. W is moving down towards the equilibrium position, in the same direction as the acceleration, so its speed is increasing (greatest at the equilibrium position). “Acceleration upwards” wrongly takes the acceleration to be in the direction of the displacement.')

# T28
MC(2, TM, '一個振動器令一列橫波沿一條長繩傳播。下列哪些敘述是正確的？\\\\'
   '(1) 繩上每顆粒子的振動頻率都與振動器的頻率相同。\\\\(2) 在波峰的粒子速率最大。\\\\(3) 在平衡位置的粒子加速度最大。',
   'A vibrator sends a transverse wave along a long rope. Which of the following statements are correct?\\\\'
   '(1) Every particle of the rope vibrates at the same frequency as the vibrator.\\\\(2) A particle at a crest has the greatest speed.\\\\(3) A particle at the equilibrium position has the greatest acceleration.',
   ['12', '13', '123', '2', '3', '23'], None, '1',
   '(1) 正確：波的頻率由波源決定，每顆粒子都跟着振動器以相同頻率振動。(2) 錯誤：在波峰的粒子瞬時靜止，速率為零。(3) 錯誤：在平衡位置的粒子位移為零，加速度為零（速率才是最大）。',
   '(1) Correct: the frequency is set by the source, and every particle vibrates at the frequency of the vibrator. (2) Incorrect: a particle at a crest is momentarily at rest. (3) Incorrect: at the equilibrium position the displacement is zero, so the acceleration is zero (it is the speed that is greatest).',
   order='o3')

# T29
w = Wv(s=0, d='R')
assert w.vel(3) == 'up' and w.vel(6) == 'rest' and w.vel(12) == 'up'
MCw(1, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。此刻 P、Q、R 中哪些粒子正向上運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which of the particles P, Q and R are moving upwards at this instant?',
    ['只有 P', '只有 P 和 Q', '只有 P 和 R', 'P、Q 和 R'], ['P only', 'P and Q only', 'P and R only', 'P, Q and R'], 2,
    '把波形稍向右移，P 和 R 處的波形都變高，兩者向上運動。Q 在波谷，此刻瞬時靜止（之後才向上運動），所以不計 Q。',
    'Shifting the waveform slightly to the right makes it higher at both P and R, so both move up. Q is at a trough and is momentarily at rest (it moves up only afterwards), so Q is not included.',
    lambda L, w=w: wfig(L, w, [('P', 3), ('Q', 6), ('R', 12)]), order='fixed')

# T30
w0 = Wv(s=0)
wl = Wv(s=0, d='L')
assert wl.vel(4) == 'down' and Wv(s=0, d='R').vel(4) == 'up'
pts30 = [('W', 2), ('X', 6), ('Y', 12), ('Z', 9)]
assert [wl.vel(x) for _, x in pts30] == ['rest', 'rest', 'down', 'up']
MCw(3, TM, '圖示為一列橫波在某一刻的位移–距離關係線圖，但沒有標示波的傳播方向。已知此刻粒子 Q 正向下運動。此刻哪一顆粒子正向上運動？',
    'The figure shows the displacement–distance graph of a transverse wave at an instant, but the direction of travel is not shown. At this instant particle Q is known to be moving downwards. Which particle is moving upwards at this instant?',
    ['W', 'X', 'Y', 'Z'], ['W', 'X', 'Y', 'Z'], 3,
    '先判斷傳播方向：若波向右，把波形稍向右移，Q 處變高（向上），不符；所以波向左傳播。把波形稍向左移：Z 處變高，Z 向上運動；Y 處變低，Y 向下；W 在波峰、X 在波谷，都瞬時靜止。選 Y 是誤把波當作向右傳播。',
    'First find the direction of travel: if the wave travelled to the right, shifting it slightly right would make Q higher (moving up), which is not the case, so the wave travels to the left. Shifting the waveform slightly to the left: it becomes higher at Z, so Z moves up; lower at Y, so Y moves down; W (crest) and X (trough) are momentarily at rest. Choosing Y assumes the wave travels to the right.',
    lambda L, w=w0: wfig(L, w, [('Q', 4)] + pts30, arrow=False), order='fixed')

# T31
w = Wv(s=0, d='R')
up = [seg for seg, xm in (('AB', 4), ('BC', 8), ('CD', 12)) if w.vel(xm) == 'up']
assert up == ['AB', 'CD']
MCw(2, TM, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。A 和 C 為波峰，B 和 D 為波谷。此刻在 AB、BC、CD 三段中，哪些段上的粒子（端點除外）全部正向上運動？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. A and C are crests; B and D are troughs. Of the sections AB, BC and CD, in which section(s) are all the particles (excluding the end points) moving upwards at this instant?',
    ['只有 AB', '只有 BC', '只有 AB 和 CD', '只有 BC 和 CD'], ['AB only', 'BC only', 'AB and CD only', 'BC and CD only'], 2,
    '把波形稍向右移：在由波峰下降到波谷的一段（AB、CD），波形變高，粒子向上運動；在由波谷上升到波峰的一段（BC），波形變低，粒子向下運動。所以答案是 AB 和 CD。',
    'Shift the waveform slightly to the right: on the sections falling from a crest to a trough (AB and CD) the waveform becomes higher, so the particles move up; on the section rising from a trough to a crest (BC) it becomes lower, so the particles move down. The answer is AB and CD.',
    lambda L, w=w: wfig(L, w, [('A', 2), ('B', 6), ('C', 10), ('D', 14)]), order='fixed')

# T32
MC(3, TM, '一列橫波沿繩向右傳播，周期為 $T$，波長為 $\\lambda$。某一刻，繩上的粒子 P 以最大速率向上運動。下列哪些敘述是正確的？\\\\'
   '(1) 此刻 P 在平衡位置。\\\\(2) 此刻離 P 最近的波峰在 P 的左方，與 P 相距 $\\tfrac14\\lambda$。\\\\(3) 再過 $\\tfrac14 T$，P 會到達波峰。',
   'A transverse wave of period $T$ and wavelength $\\lambda$ travels to the right along a rope. At an instant, particle P of the rope is moving upwards with the greatest speed. Which of the following statements are correct?\\\\'
   '(1) P is at its equilibrium position at this instant.\\\\(2) At this instant, the crest nearest to P is on the left of P, $\\tfrac14\\lambda$ from P.\\\\(3) P will reach a crest $\\tfrac14 T$ later.',
   ['12', '13', '23', '1', '3'], None, '123',
   '(1) 正確：速率最大的粒子在平衡位置。(2) 正確：波向右傳播，P 要向上運動，P 處的波形必須由波峰向下斜到波谷，即 P 左方 $\\tfrac14\\lambda$ 處是波峰。(3) 正確：這個波峰向右移動 $\\tfrac14\\lambda$ 需時 $\\tfrac14T$，屆時 P 到達波峰。',
   '(1) Correct: the particle with the greatest speed is at the equilibrium position. (2) Correct: as the wave travels to the right and P moves up, the waveform at P must slope down from a crest to a trough, so a crest lies $\\tfrac14\\lambda$ to the left of P. (3) Correct: this crest takes $\\tfrac14T$ to move $\\tfrac14\\lambda$ to the right, and then P is at a crest.',
   order='o3')
assert Wv(s=0, d='R').vel(4) == 'up' and Wv(s=0).to_crest(4) == 2  # 2 格 = λ/4

# T33
w = Wv(s=1, d='L')
pts33 = [('P', 1), ('Q', 4), ('R', 10), ('S', 13)]


def to_ext(w, x):
    """粒子下一次到達波峰或波谷前，波形要移動的距離。"""
    return min(w.to_crest(x), (w.to_crest(x) - w.lam / 2) % w.lam)


de = {lab: to_ext(w, x) for lab, x in pts33}
assert min(de, key=de.get) == 'R' and sorted(de.values())[0] < sorted(de.values())[1], de
MCw(3, TM, '圖示為一列向左傳播的橫波在某一刻的位移–距離關係線圖，方格每邊代表相同的距離。由此刻起，P、Q、R、S 中哪一顆粒子會最先變為瞬時靜止？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the left at an instant. Each side of a square represents the same distance. From this instant, which of the particles P, Q, R and S will be the first to become momentarily at rest?',
    ['P', 'Q', 'R', 'S'], ['P', 'Q', 'R', 'S'], 2,
    '粒子在波峰或波谷時瞬時靜止。波向左傳播，粒子要等右方最近的波峰或波谷移到它的位置。各粒子與右方最近的波峰／波谷相距：P 為 %s 格、Q 為 %s 格、R 為 %s 格、S 為 %s 格，所以 R 最先瞬時靜止。'
    % tuple(sf(de[k], 1) for k in 'PQRS'),
    'A particle is momentarily at rest at a crest or trough. The wave travels to the left, so a particle must wait for the nearest crest or trough on its right to arrive. The distances to it are: P %s squares, Q %s, R %s, S %s. So R becomes momentarily at rest first.'
    % tuple(sf(de[k], 1) for k in 'PQRS'),
    lambda L, w=w: wfig(L, w, pts33, grid=True), order='fixed')


# ======================= tmotion：SQ（20） =======================
def vz(v):
    return VZ[v]


def ve(v):
    return VE[v]


# SQ1
w = Wv(s=0, d='R')
assert w.vel(3) == 'up' and w.vel(6) == 'rest' and w.vel(9) == 'down'
SQ(1, TM, '圖 1 顯示一列沿繩向右傳播的橫波在某一刻的位移–距離關係線圖。P、Q、R 是繩上的三顆粒子。',
   'Figure 1 shows the displacement–distance graph of a transverse wave travelling to the right along a rope at an instant. P, Q and R are three particles of the rope.',
   [P(2, '寫出此刻 P 和 R 的運動方向。', 'State the directions of motion of P and R at this instant.',
      'P：向上 \\quad 1\\\\R：向下 \\quad 1', 'P: upwards \\quad 1\\\\R: downwards \\quad 1', '1+1'),
    P(1, '此刻 P、Q、R 中哪一顆粒子瞬時靜止？', 'Which of P, Q and R is momentarily at rest at this instant?',
      'Q（在波谷） \\quad 1', 'Q (at a trough) \\quad 1', '1'),
    P(1, '一名學生說：「繩上的粒子會隨波向右移動。」這說法是否正確？簡略解釋。', 'A student says, “The particles of the rope move to the right with the wave.” Is this correct? Explain briefly.',
      '不正確；粒子只在平衡位置附近上下振動，波傳遞的是能量（波形），粒子不會隨波向右移。 \\quad 1',
      'No; the particles only vibrate up and down about their equilibrium positions. The wave transfers energy (the waveform), not the particles. \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('P', 3), ('Q', 6), ('R', 9)]), cap_zh='圖 1', cap_en='Figure 1')

# SQ2
n2, t2 = 15, 60.0
T2 = t2 / n2
w = Wv(s=0, d='L', A=2)
assert w.vel(5) == 'down'


def buoy(L, w=w, xb=5):
    y = w.y(xb)
    ex = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xb - 0.5, y - 0.3, xb + 0.5, y + 0.5, xb, y + 0.5, xb, y + 2.0)
    ex += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb, y + 2.0, lw(L, '浮標', 'buoy'))
    return wfig(L, w, [], axes=False, extra=ex, dlab=lw(L, '波的傳播方向（向岸邊）', 'direction of travel (towards the shore)'))


SQ(1, TM, '水波由海面向左面的岸邊傳播。圖 2 顯示某一刻的水面，海面上浮着一個浮標。浮標在 %d s 內上下振動了 %d 次。（把水波當作橫波處理。）' % (t2, n2),
   'Water waves travel across the sea towards the shore on the left. Figure 2 shows the water surface at an instant, with a buoy floating on it. The buoy makes %d up-and-down oscillations in %d s. (Treat the water waves as transverse waves.)' % (n2, t2),
   [P(1, '此刻浮標向上還是向下運動？', 'Is the buoy moving upwards or downwards at this instant?', '向下 \\quad 1', 'Downwards \\quad 1', '1'),
    P(2, '求浮標由最高點移到最低點所需的時間。', 'Find the time taken for the buoy to move from its highest point to its lowest point.',
      '$T = \\dfrac{%d}{%d} = %s$ s \\quad 1M\\\\所需時間 $= \\dfrac{T}{2} = %s$ s \\quad 1A' % (t2, n2, sf(T2, 2), sf(T2 / 2, 2)),
      '$T = \\dfrac{%d}{%d} = %s$ s \\quad 1M\\\\Time $= \\dfrac{T}{2} = %s$ s \\quad 1A' % (t2, n2, sf(T2, 2), sf(T2 / 2, 2)), '1M+1A'),
    P(1, '浮標會否被水波帶到岸邊？解釋你的答案。', 'Will the buoy be carried to the shore by the waves? Explain your answer.',
      '不會；水波只傳遞能量，浮標只在原位附近上下振動。 \\quad 1', 'No; the waves transfer energy only and the buoy just oscillates up and down about its position. \\quad 1', '1')],
   fn=buoy, cap_zh='圖 2', cap_en='Figure 2')

# SQ3
p = Pulse(5, 6, 2.5, 'R')
v3, d3 = 2.0, 0.80
pts3 = [('A', 6.8), ('C', 3.2), ('X', 13)]
assert p.vel(6.8) == 'up' and p.vel(3.2) == 'down' and p.vel(13) == 'rest'
SQ(2, TM, '圖 3 顯示一個向上的脈衝以 %s m s$^{-1}$ 的速率沿一條長繩向右傳播。A 和 C 是脈衝上的兩點；繩上的點 X 綁了一條絲帶，此刻 X 與脈衝前端相距 %s m。' % (sf(v3, 2), sf(d3, 2)),
   'Figure 3 shows an upward pulse travelling to the right along a long rope at %s m s$^{-1}$. A and C are two points on the pulse; a ribbon is tied to point X of the rope, which is %s m from the front of the pulse at this instant.' % (sf(v3, 2), sf(d3, 2)),
   [P(2, '寫出此刻 A 和 C 的運動方向。', 'State the directions of motion of A and C at this instant.', 'A：向上 \\quad 1\\\\C：向下 \\quad 1', 'A: upwards \\quad 1\\\\C: downwards \\quad 1', '1+1'),
    P(2, '求絲帶開始移動前經過的時間。', 'Find the time that passes before the ribbon starts to move.',
      '$t = \\dfrac{%s}{%s}$ \\quad 1M\\\\$= %s$ s \\quad 1A' % (sf(d3, 2), sf(v3, 2), sf(d3 / v3, 2)),
      '$t = \\dfrac{%s}{%s}$ \\quad 1M\\\\$= %s$ s \\quad 1A' % (sf(d3, 2), sf(v3, 2), sf(d3 / v3, 2)), '1M+1A'),
    P(2, '描述整個脈衝經過 X 時絲帶的運動。', 'Describe the motion of the ribbon as the whole pulse passes X.',
      '絲帶先向上移到最高點，然後向下移， \\quad 1\\\\最後回到原來位置並靜止（沒有向右移動）。 \\quad 1',
      'The ribbon first moves up to a highest point, then moves down, \\quad 1\\\\and finally returns to its original position and stays at rest (it does not move to the right). \\quad 1', '1+1')],
   fn=lambda L: pfig(L, p, pts3), cap_zh='圖 3', cap_en='Figure 3')

# SQ4
w = Wv(s=2, d='L')
cell = 2.0  # cm
lam4 = w.lam * cell
v4 = 0.40   # m/s
f4 = v4 / (lam4 / 100)
T4 = 1 / f4
pts4 = [('A', 4), ('B', 8), ('C', 6), ('D', 10)]
assert w.vel(4) == 'rest' and w.vel(8) == 'rest' and w.y(8) < 0 and w.vel(6) == 'down' and w.vel(10) == 'up'
assert abs(w.y(6)) < 1e-9 and abs(w.y(10)) < 1e-9
ticks4 = [(i, '%d' % (i * cell)) for i in range(0, 17, 4)]
SQ(2, TM, '圖 4 顯示一列向左傳播的橫波在某一刻的位移–距離關係線圖，波速為 %s m s$^{-1}$。A、B、C、D 是波上的四顆粒子。' % sf(v4, 2),
   'Figure 4 shows the displacement–distance graph of a transverse wave travelling to the left at an instant. The wave speed is %s m s$^{-1}$. A, B, C and D are four particles on the wave.' % sf(v4, 2),
   [P(1, 'A、B、C、D 中，哪一顆粒子此刻以最大速率向下運動？', 'Which of A, B, C and D is moving downwards with the greatest speed at this instant?',
      'C \\quad 1', 'C \\quad 1', '1'),
    P(1, '寫出此刻 B 的加速度方向。', 'State the direction of the acceleration of B at this instant.', '向上（指向平衡位置） \\quad 1', 'Upwards (towards the equilibrium position) \\quad 1', '1'),
    P(3, '求 C 由此刻起到達波谷所需的最短時間。', 'Find the shortest time for C to reach a trough from this instant.',
      '$\\lambda = %s$ cm $= %s$ m \\quad 1A\\\\$T = \\dfrac{\\lambda}{v} = \\dfrac{%s}{%s} = %s$ s \\quad 1M\\\\C 向下運動，需時 $\\dfrac{T}{4} = %s$ s \\quad 1A'
      % (sf(lam4, 2), sf(lam4 / 100, 2), sf(lam4 / 100, 2), sf(v4, 2), sf(T4, 2), sf(T4 / 4, 2)),
      '$\\lambda = %s$ cm $= %s$ m \\quad 1A\\\\$T = \\dfrac{\\lambda}{v} = \\dfrac{%s}{%s} = %s$ s \\quad 1M\\\\C moves down, so time $= \\dfrac{T}{4} = %s$ s \\quad 1A'
      % (sf(lam4, 2), sf(lam4 / 100, 2), sf(lam4 / 100, 2), sf(v4, 2), sf(T4, 2), sf(T4 / 4, 2)), '1A+1M+1A', lines=4)],
   fn=lambda L, w=w: wfig(L, w, pts4, grid=True, ticks=ticks4, xlab=lw(L, '距離 / cm', 'distance / cm')), cap_zh='圖 4', cap_en='Figure 4')
assert abs(T4 / 4 - 0.1) < 1e-9

# SQ5
w = Wv(s=0, d='R')
assert w.vel(9) == 'down'
SQ(1, TM, '圖 5 顯示一條繩在某一刻的形狀，一列橫波正沿繩向右傳播。一名學生說：「因為波向右傳播，所以繩上的點 P 此刻正向右運動。」',
   'Figure 5 shows the shape of a rope at an instant as a transverse wave travels to the right along it. A student says, “Since the wave travels to the right, point P on the rope is moving to the right at this instant.”',
   [P(2, '解釋為何這名學生的說法不正確。', 'Explain why the student is wrong.',
      '這是橫波，繩上各點的振動方向垂直於波的傳播方向， \\quad 1\\\\所以 P 只會上下運動，不會向右移動（向右傳播的是波形／能量）。 \\quad 1',
      'This is a transverse wave: the points of the rope vibrate perpendicular to the direction of travel, \\quad 1\\\\so P only moves up and down and does not move to the right (it is the waveform / energy that travels to the right). \\quad 1', '1+1'),
    P(2, '寫出 P 此刻的運動方向，並說明你如何得出答案。', 'State the direction of motion of P at this instant and explain how you obtain your answer.',
      '向下 \\quad 1\\\\把波形稍向右移（下一刻的波形），P 處的繩變低。 \\quad 1',
      'Downwards \\quad 1\\\\Shifting the waveform slightly to the right (the waveform a moment later), the rope at P becomes lower. \\quad 1', '1+1')],
   fn=lambda L, w=w: wfig(L, w, [('P', 9)], axes=False), cap_zh='圖 5', cap_en='Figure 5')

# SQ6
nseat, t6, wseat = 24, 3.0, 0.50
v6 = nseat * wseat / t6
w = Wv(s=0, d='R')
assert w.vel(1) == 'down'
SQ(2, TM, '球場觀眾玩「人浪」，人浪沿看台向右傳播，可當作橫波處理。圖 6 顯示某一刻一排觀眾頭部的高度（每條直線代表一名觀眾）。人浪在 %s s 內經過 %d 個座位，每個座位闊 %s m。' % (sf(t6, 2), nseat, sf(wseat, 2)),
   'Spectators in a stadium perform a “Mexican wave”, which travels to the right along the stand and can be treated as a transverse wave. Figure 6 shows the heights of the heads of a row of spectators at an instant (each line represents one spectator). The wave passes %d seats in %s s, and each seat is %s m wide.' % (nseat, sf(t6, 2), sf(wseat, 2)),
   [P(1, '此刻 P、Q、R、S 中哪一名觀眾正在坐下（頭部向下移）？', 'Which of the spectators P, Q, R and S is sitting down (head moving down) at this instant?', 'P \\quad 1', 'P \\quad 1', '1'),
    P(1, '人浪傳播時，觀眾有沒有沿看台移動？', 'Do the spectators move along the stand as the wave travels?', '沒有，觀眾只在原位站起和坐下（只有波形向右傳播）。 \\quad 1', 'No, they only stand up and sit down in their seats (only the waveform travels to the right). \\quad 1', '1'),
    P(2, '求人浪的傳播速率。', 'Find the speed of the Mexican wave.',
      '$v = \\dfrac{%d \\times %s}{%s}$ \\quad 1M\\\\$= %s$ m s$^{-1}$ \\quad 1A' % (nseat, sf(wseat, 2), sf(t6, 2), sf(v6, 2)),
      '$v = \\dfrac{%d \\times %s}{%s}$ \\quad 1M\\\\$= %s$ m s$^{-1}$ \\quad 1A' % (nseat, sf(wseat, 2), sf(t6, 2), sf(v6, 2)), '1M+1A')],
   fn=crowd, cap_zh='圖 6', cap_en='Figure 6')

# SQ7
w0 = Wv(s=2)
wR, wL = Wv(s=2, d='R'), Wv(s=2, d='L')
assert wR.vel(3) == 'down' and wL.vel(3) == 'up'
assert wR.vel(7) == 'up' and wR.vel(11) == 'down'
SQ(2, TM, '圖 7 顯示一列沿繩傳播的橫波在某一刻的位移–距離關係線圖，但沒有標示傳播方向。已知此刻粒子 P 正向下運動。',
   'Figure 7 shows the displacement–distance graph of a transverse wave on a rope at an instant, but the direction of travel is not shown. At this instant particle P is known to be moving downwards.',
   [P(3, '波向左還是向右傳播？解釋你如何得出答案。', 'Does the wave travel to the left or to the right? Explain how you obtain your answer.',
      '向右 \\quad 1\\\\若波向右傳播，下一刻的波形是把現在的波形稍向右移， \\quad 1\\\\P 處的波形會變低，與 P 向下運動相符。 \\quad 1',
      'To the right \\quad 1\\\\If the wave travels to the right, the waveform a moment later is the present one shifted slightly to the right; \\quad 1\\\\the waveform at P then becomes lower, which agrees with P moving down. \\quad 1', '1+1+1', lines=4),
    P(2, '寫出此刻 Q 和 R 的運動方向。', 'State the directions of motion of Q and R at this instant.', 'Q：向上 \\quad 1\\\\R：向下 \\quad 1', 'Q: upwards \\quad 1\\\\R: downwards \\quad 1', '1+1')],
   fn=lambda L: wfig(L, w0, [('P', 3), ('Q', 7), ('R', 11)], arrow=False), cap_zh='圖 7', cap_en='Figure 7')

# SQ8
SQ(1, TM, '一條長軟彈簧平放在光滑的桌面上。一名學生把彈簧的一端在桌面上左右來回擺動（垂直於彈簧的長度），令一列連續的橫波沿彈簧傳播。彈簧中間的一圈貼上了一小片膠紙。',
   'A long slinky spring lies on a smooth bench. A student moves one end of the spring from side to side on the bench (perpendicular to the length of the spring), so that a continuous transverse wave travels along the spring. A small piece of tape is stuck on a coil in the middle of the spring.',
   [P(1, '描述膠紙的運動方向。', 'Describe the direction of motion of the tape.', '垂直於彈簧的長度（左右）來回振動。 \\quad 1', 'It vibrates to and fro perpendicular to the length of the spring. \\quad 1', '1'),
    P(1, '膠紙在甚麼位置時運動得最快？', 'At which position does the tape move fastest?', '在平衡位置（原來靜止時的位置）。 \\quad 1', 'At its equilibrium position (where it rests when there is no wave). \\quad 1', '1'),
    P(1, '學生把手擺動得更快，但擺動的幅度不變。膠紙的運動有甚麼改變？', 'The student moves the hand faster, with the same size of swing. How does the motion of the tape change?',
      '膠紙振動得更快（頻率增加，與手的頻率相同）。 \\quad 1', 'The tape vibrates faster (its frequency increases to match that of the hand). \\quad 1', '1')])

# SQ9
f9 = 4.0
T9 = 1 / f9
t9 = 0.10
SQ(2, TM, '一列橫波沿繩傳播，頻率為 %s Hz。在 $t = 0$ 時，繩上的粒子 P 在平衡位置並正向上運動。' % sf(f9, 2),
   'A transverse wave of frequency %s Hz travels along a rope. At $t = 0$, particle P of the rope is at its equilibrium position and is moving upwards.' % sf(f9, 2),
   [P(2, '在 $t = 0$ 至 $t = %s$ s 期間，P 在哪些時刻瞬時靜止？' % sf(T9, 2), 'Between $t = 0$ and $t = %s$ s, at what times is P momentarily at rest?' % sf(T9, 2),
      '$T = %s$ s；P 在 $t = \\tfrac14T = %s$ s（波峰） \\quad 1\\\\及 $t = \\tfrac34T = %s$ s（波谷）瞬時靜止。 \\quad 1' % (sf(T9, 2), sf(T9 / 4, 3), sf(3 * T9 / 4, 3)),
      '$T = %s$ s; P is momentarily at rest at $t = \\tfrac14T = %s$ s (crest) \\quad 1\\\\and $t = \\tfrac34T = %s$ s (trough). \\quad 1' % (sf(T9, 2), sf(T9 / 4, 3), sf(3 * T9 / 4, 3)), '1+1'),
    P(2, '在 $t = %s$ s 時，P 的位移是正還是負？寫出 P 此時的加速度方向。' % sf(t9, 2), 'At $t = %s$ s, is the displacement of P positive or negative? State the direction of the acceleration of P at that time.' % sf(t9, 2),
      '$t = %s$ s $= %s\\,T$，在 $\\tfrac14T$ 與 $\\tfrac12T$ 之間，位移為正 \\quad 1\\\\加速度向下（指向平衡位置） \\quad 1' % (sf(t9, 2), sf(t9 / T9, 2)),
      '$t = %s$ s $= %s\\,T$, between $\\tfrac14T$ and $\\tfrac12T$, so the displacement is positive \\quad 1\\\\The acceleration is downwards (towards the equilibrium position) \\quad 1' % (sf(t9, 2), sf(t9 / T9, 2)), '1+1'),
    P(1, '描述 P 在 $t = %s$ s 時的運動。' % sf(T9 / 2, 3), 'Describe the motion of P at $t = %s$ s.' % sf(T9 / 2, 3),
      '在平衡位置以最大速率向下運動。 \\quad 1', 'It passes through the equilibrium position moving downwards with the greatest speed. \\quad 1', '1')])
assert T9 / 4 < t9 < T9 / 2

# SQ10
lam10, T10 = 1.2, 0.40
v10 = lam10 / T10
w = Wv(s=0)
wl = Wv(s=0, d='L')
assert wl.vel(4) == 'down' and wl.vel(9) == 'up'


def f10(L):
    a = wfig(L, w, [('P', 4), ('Q', 9)], arrow=False, n=2, ticks=[(i, sf(i * lam10 / 8, 2)) for i in (0, 4, 8, 12, 16)],
             xlab=lw(L, '$x$ / m', '$x$ / m'))
    b = tfig(L, [('P', 180, 'thick')], per=2, Tu=6, ticks=[(3, '0.20'), (6, '0.40'), (9, '0.60'), (12, '0.80')], ylab=lw(L, '位移', 'displacement'))
    b = b.replace(lw(L, '時間', 'time') + '}', '$t$ / s}')
    return combine(a, b, 22, lw(L, '圖 10.1：$t = 0$ 時的波形', 'Fig. 10.1: waveform at $t = 0$'), lw(L, '圖 10.2：P 的位移–時間圖', 'Fig. 10.2: displacement–time graph of P'), cy=-5.4, w1=8, w2=6)


SQ(3, TM, '一列橫波沿繩傳播。圖 10.1 顯示 $t = 0$ 時繩的位移–距離關係線圖；圖 10.2 顯示繩上粒子 P 的位移–時間關係線圖。',
   'A transverse wave travels along a rope. Fig. 10.1 shows the displacement–distance graph of the rope at $t = 0$; Fig. 10.2 shows the displacement–time graph of particle P of the rope.',
   [P(2, '波向左還是向右傳播？解釋你的答案。', 'Does the wave travel to the left or to the right? Explain your answer.',
      '由圖 10.2，$t = 0$ 時 P 向下運動 \\quad 1\\\\把波形稍向左移時 P 處變低，所以波向左傳播。 \\quad 1',
      'From Fig. 10.2, P is moving down at $t = 0$. \\quad 1\\\\Shifting the waveform slightly to the left makes it lower at P, so the wave travels to the left. \\quad 1', '1+1'),
    P(2, '求波速。', 'Find the wave speed.',
      '$\\lambda = %s$ m，$T = %s$ s \\quad 1M\\\\$v = \\dfrac{\\lambda}{T} = %s$ m s$^{-1}$ \\quad 1A' % (sf(lam10, 2), sf(T10, 2), sf(v10, 2)),
      '$\\lambda = %s$ m, $T = %s$ s \\quad 1M\\\\$v = \\dfrac{\\lambda}{T} = %s$ m s$^{-1}$ \\quad 1A' % (sf(lam10, 2), sf(T10, 2), sf(v10, 2)), '1M+1A'),
    P(1, '寫出 $t = 0$ 時粒子 Q 的運動方向。', 'State the direction of motion of particle Q at $t = 0$.', '向上 \\quad 1', 'Upwards \\quad 1', '1')],
   fn=f10)

# SQ11
w = Wv(s=4, d='R')
assert w.vel(9) == 'up'


def ripple(L, w=w):
    y = w.y(9)
    ex = r'\fill[white] (9,%.3f) circle (0.45); \draw[thick] (9,%.3f) circle (0.45);' % (y + 0.4, y + 0.4)
    ex += r'\draw[gray] (9.2,%.3f) -- (9.9,2.4); \node[above,inner sep=1pt] at (9.9,2.4) {%s};' % (y + 0.8, lw(L, '乒乓球', 'table-tennis ball'))
    ex += r'\draw[thick] (-1.2,3.2) -- (-1.2,0.6); \fill[gray!40] (-1.7,0.6) rectangle (-0.7,-0.6); \draw (-1.7,0.6) rectangle (-0.7,-0.6);'
    ex += r'\node[above] at (-1.2,3.2) {%s};' % lw(L, '振動器', 'vibrator')
    return wfig(L, w, [], axes=False, extra=ex)


SQ(2, TM, '振動器在水槽的左端產生水波，水波向右傳播。圖 11 顯示某一刻水面的側面形狀，水面上浮着一個乒乓球。（把水波當作橫波處理。）',
   'A vibrator at the left end of a water tank produces water waves that travel to the right. Figure 11 shows the side view of the water surface at an instant, with a table-tennis ball floating on it. (Treat the water waves as transverse waves.)',
   [P(1, '此刻乒乓球向哪一方向運動？', 'In which direction is the ball moving at this instant?', '向上 \\quad 1', 'Upwards \\quad 1', '1'),
    P(1, '經過一個周期後，乒乓球在哪裏？', 'Where is the ball one period later?', '回到現在的位置（同一高度、同一水平位置）。 \\quad 1', 'Back at its present position (same height and same horizontal position). \\quad 1', '1'),
    P(2, '把振動器的頻率加倍，而水深不變。乒乓球的運動和水波的波長各有甚麼改變？', 'The frequency of the vibrator is doubled while the water depth is unchanged. How do the motion of the ball and the wavelength of the waves change?',
      '乒乓球上下振動的頻率加倍（振動得更快）。 \\quad 1\\\\波速不變，波長減半。 \\quad 1', 'The ball oscillates up and down at double the frequency (faster). \\quad 1\\\\The wave speed is unchanged, so the wavelength is halved. \\quad 1', '1+1')],
   fn=ripple, cap_zh='圖 11', cap_en='Figure 11')

# SQ12（表）
w = Wv(s=0, d='L')
assert w.vel(2) == 'rest' and w.vel(8) == 'up' and w.vel(13) == 'down' and w.y(13) < 0
SQ(2, TM, '圖 12 顯示一列向左傳播的橫波在某一刻的位移–距離關係線圖。X 在波峰，Y 在平衡位置，Z 在平衡位置下方。就每顆粒子，寫出此刻 (i) 運動方向（或寫「瞬時靜止」）及 (ii) 加速度方向（或寫「零」）。',
   'Figure 12 shows the displacement–distance graph of a transverse wave travelling to the left at an instant. X is at a crest, Y is at the equilibrium position and Z is below the equilibrium position. For each particle, state at this instant (i) its direction of motion (or “momentarily at rest”) and (ii) the direction of its acceleration (or “zero”).',
   [P(2, '粒子 X', 'Particle X', '(i) 瞬時靜止 \\quad 1\\\\(ii) 向下 \\quad 1', '(i) Momentarily at rest \\quad 1\\\\(ii) Downwards \\quad 1', '1+1'),
    P(2, '粒子 Y', 'Particle Y', '(i) 向上 \\quad 1\\\\(ii) 零 \\quad 1', '(i) Upwards \\quad 1\\\\(ii) Zero \\quad 1', '1+1'),
    P(2, '粒子 Z', 'Particle Z', '(i) 向下 \\quad 1\\\\(ii) 向上 \\quad 1', '(i) Downwards \\quad 1\\\\(ii) Upwards \\quad 1', '1+1')],
   fn=lambda L, w=w: wfig(L, w, [('X', 2), ('Y', 8), ('Z', 13)]), cap_zh='圖 12', cap_en='Figure 12')

# SQ13（實驗）
w = Wv(s=0, d='R')
assert w.vel(5) == 'up'
SQ(2, TM, '一名學生用振動器令一列連續的橫波沿一條長繩向右傳播，並在繩上的點 K 綁上一條絲帶。圖 13 顯示某一刻繩的形狀。',
   'A student uses a vibrator to send a continuous transverse wave to the right along a long rope, and ties a ribbon to point K of the rope. Figure 13 shows the shape of the rope at an instant.',
   [P(2, '描述學生可以怎樣用手機拍攝影片，證明繩上的粒子不會隨波移動。', 'Describe how the student could use a video taken with a mobile phone to show that the particles of the rope do not move along with the wave.',
      '在絲帶後面放一把直立的米尺／參考標記，拍攝影片後逐格（慢鏡）重播。 \\quad 1\\\\觀察到絲帶只在原位上下振動，水平位置不變，而波峰則向右移。 \\quad 1',
      'Place a vertical metre rule / reference mark behind the ribbon, film the rope and play the video frame by frame (slow motion). \\quad 1\\\\The ribbon only moves up and down at the same horizontal position while the crests move to the right. \\quad 1', '1+1'),
    P(1, '此刻絲帶向哪一方向運動？', 'In which direction is the ribbon moving at this instant?', '向上 \\quad 1', 'Upwards \\quad 1', '1'),
    P(1, '若波改為向左傳播，而這一刻繩的形狀相同，絲帶此刻的運動方向會怎樣？', 'If the wave travelled to the left instead, with the rope having the same shape at this instant, what would be the direction of motion of the ribbon?',
      '向下（方向相反）。 \\quad 1', 'Downwards (the opposite direction). \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('K', 5)], axes=False), cap_zh='圖 13', cap_en='Figure 13')

# SQ14
lam14, v14, d14 = 0.80, 2.4, 1.0
T14 = lam14 / v14
r14 = d14 / lam14
assert abs(r14 - 1.25) < 1e-9
t14 = (d14 - lam14) / v14
SQ(3, TM, '一列橫波沿一條長繩向右傳播，波長為 %s m，波速為 %s m s$^{-1}$。在 $t = 0$ 時，繩上的粒子 P 在波峰。粒子 Q 在 P 的右方，兩者的平衡位置相距 %s m。' % (sf(lam14, 2), sf(v14, 2), sf(d14, 2)),
   'A transverse wave of wavelength %s m travels to the right along a long rope at %s m s$^{-1}$. At $t = 0$, particle P of the rope is at a crest. Particle Q is on the right of P, and their equilibrium positions are %s m apart.' % (sf(lam14, 2), sf(v14, 2), sf(d14, 2)),
   [P(3, '在 $t = 0$ 時，Q 在哪裏？Q 向哪一方向運動？', 'At $t = 0$, where is Q and in which direction is it moving?',
      '$\\dfrac{%s}{%s} = %s$，即 Q 在 P 右方 $1\\tfrac14\\lambda$ 處 \\quad 1M\\\\Q 在平衡位置 \\quad 1A\\\\Q 在波峰右方 $\\tfrac14\\lambda$（波形由波峰下降的一段），所以向上運動 \\quad 1A' % (sf(d14, 2), sf(lam14, 2), sf(r14, 3)),
      '$\\dfrac{%s}{%s} = %s$, so Q is $1\\tfrac14\\lambda$ to the right of P \\quad 1M\\\\Q is at its equilibrium position \\quad 1A\\\\Q is $\\tfrac14\\lambda$ to the right of a crest (on the falling part of the waveform), so it is moving upwards \\quad 1A' % (sf(d14, 2), sf(lam14, 2), sf(r14, 3)), '1M+1A+1A', lines=4),
    P(2, '求 Q 第一次到達波峰的時間。', 'Find the time when Q first reaches a crest.',
      'Q 左方最近的波峰（在 P 右方 $\\lambda$ 處）與 Q 相距 $%s - %s = %s$ m \\quad 1M\\\\$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(d14, 2), sf(lam14, 2), sf(d14 - lam14, 1), sf(d14 - lam14, 1), sf(v14, 2), sf(t14, 3)),
      'The nearest crest on the left of Q (a distance $\\lambda$ to the right of P) is $%s - %s = %s$ m from Q \\quad 1M\\\\$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(d14, 2), sf(lam14, 2), sf(d14 - lam14, 1), sf(d14 - lam14, 1), sf(v14, 2), sf(t14, 3)), '1M+1A')])
assert abs(t14 - T14 / 4) < 1e-9

# SQ15（地震橫波）
v15, f15 = 3.5e3, 2.0
lam15 = v15 / f15
SQ(1, TM, '地震時，一列地震橫波以 %s km s$^{-1}$ 的速率沿地面向東傳播，地面粒子沿南北方向振動，頻率為 %s Hz。' % (sf(v15 / 1e3, 2), sf(f15, 2)),
   'During an earthquake, a transverse seismic wave travels east along the ground at %s km s$^{-1}$. The ground particles vibrate in the north–south direction at a frequency of %s Hz.' % (sf(v15 / 1e3, 2), sf(f15, 2)),
   [P(1, '為甚麼這種波屬於橫波？', 'Why is this wave a transverse wave?', '粒子的振動方向（南北）垂直於波的傳播方向（東）。 \\quad 1', 'The particles vibrate (north–south) perpendicular to the direction of travel (east). \\quad 1', '1'),
    P(1, '一座大廈建在地面上。地震橫波經過時，大廈的地基主要怎樣運動？', 'A building stands on the ground. How does its foundation mainly move as the wave passes?', '沿南北方向來回振動（不會被推向東）。 \\quad 1', 'It vibrates to and fro in the north–south direction (it is not pushed east). \\quad 1', '1'),
    P(2, '求這列波的波長。', 'Find the wavelength of the wave.',
      '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s\\times10^{3}}{%s}$ \\quad 1M\\\\$= %s\\times10^{3}$ m \\quad 1A' % (sf(v15 / 1e3, 2), sf(f15, 2), sf(lam15 / 1e3, 3)),
      '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s\\times10^{3}}{%s}$ \\quad 1M\\\\$= %s\\times10^{3}$ m \\quad 1A' % (sf(v15 / 1e3, 2), sf(f15, 2), sf(lam15 / 1e3, 3)), '1M+1A')])
assert sf(lam15 / 1e3, 3) == '1.75'  # 1750 m，符合地殼中 S 波（約 3.5 km s^-1、數 Hz）

# SQ16
w = Wv(s=0, d='R')
c16 = 5.0   # 每格 cm
ticks16 = [(i, '%d' % (i * c16)) for i in range(0, 17, 2)]
upmax = [x for x in range(0, 17) if abs(w.y(x)) < 1e-9 and w.vel(x) == 'up']
rest = [x for x in range(0, 17) if w.vel(x) == 'rest']
assert upmax == [4, 12] and rest == [2, 6, 10, 14]
SQ(3, TM, '圖 16 顯示一列向右傳播的橫波在某一刻的位移–距離關係線圖，$x$ 為與繩端的距離。',
   'Figure 16 shows the displacement–distance graph of a transverse wave travelling to the right at an instant, where $x$ is the distance from the end of the rope.',
   [P(2, '在圖示範圍內，哪些 $x$ 位置的粒子此刻以最大速率向上運動？', 'Within the range shown, at which values of $x$ are the particles moving upwards with the greatest speed at this instant?',
      '$x = %s$ cm 和 $x = %s$ cm \\quad 1+1' % tuple(sf(x * c16, 2) for x in upmax), '$x = %s$ cm and $x = %s$ cm \\quad 1+1' % tuple(sf(x * c16, 2) for x in upmax), '1+1'),
    P(1, '在 $x = %s$ cm 的粒子此刻的速率是多少？' % sf(rest[1] * c16, 2), 'What is the speed of the particle at $x = %s$ cm at this instant?' % sf(rest[1] * c16, 2),
      '零（在波谷，瞬時靜止） \\quad 1', 'Zero (it is at a trough and momentarily at rest) \\quad 1', '1'),
    P(2, '在 $x = %s$ cm 至 $x = %s$ cm 之間的粒子（端點除外），此刻向上還是向下運動？解釋你的答案。' % (sf(rest[1] * c16, 2), sf(rest[2] * c16, 2)),
      'Are the particles between $x = %s$ cm and $x = %s$ cm (excluding the end points) moving upwards or downwards at this instant? Explain your answer.' % (sf(rest[1] * c16, 2), sf(rest[2] * c16, 2)),
      '向下 \\quad 1\\\\把波形稍向右移，這一段（由波谷上升到波峰）的波形變低。 \\quad 1',
      'Downwards \\quad 1\\\\Shifting the waveform slightly to the right, this section (rising from a trough to a crest) becomes lower. \\quad 1', '1+1')],
   fn=lambda L, w=w: wfig(L, w, [], grid=True, ticks=ticks16, xlab='$x$ / cm'), cap_zh='圖 16', cap_en='Figure 16')
assert Wv(s=0, d='R').vel(8) == 'down'

# SQ17
w = Wv(s=6, d='L')
assert w.vel(9) == 'down' and w.vel(13) == 'up' and w.y(9) > 0
SQ(2, TM, '撥動一條拉緊的弦線後，一列橫波沿弦線向左傳播。圖 17 顯示某一刻弦線的形狀，X 和 Y 是弦線上的兩點。',
   'After a stretched string is plucked, a transverse wave travels to the left along it. Figure 17 shows the shape of the string at an instant. X and Y are two points on the string.',
   [P(2, '寫出此刻 X 和 Y 的運動方向。', 'State the directions of motion of X and Y at this instant.', 'X：向下 \\quad 1\\\\Y：向上 \\quad 1', 'X: downwards \\quad 1\\\\Y: upwards \\quad 1', '1+1'),
    P(1, '此刻 X 的速率正在增加還是減小？', 'Is the speed of X increasing or decreasing at this instant?', '增加（X 正移向平衡位置）。 \\quad 1', 'Increasing (X is moving towards its equilibrium position). \\quad 1', '1'),
    P(1, '寫出此刻 X 的加速度方向。', 'State the direction of the acceleration of X at this instant.', '向下 \\quad 1', 'Downwards \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('X', 9), ('Y', 13)], axes=False), cap_zh='圖 17', cap_en='Figure 17')

# SQ18
w = Wv(s=0, d='R')
spd = {'P': w.speed(4), 'Q': w.speed(1), 'R': w.speed(2)}
assert spd['P'] > spd['Q'] > spd['R'] == 0 or abs(spd['R']) < 1e-9
assert w.vel(1) == 'down' and w.vel(4) == 'up'
SQ(3, TM, '圖 18 顯示一列向右傳播的橫波在某一刻的位移–距離關係線圖。P 在平衡位置，Q 的位移約為振幅的 0.7 倍，R 在波峰。',
   'Figure 18 shows the displacement–distance graph of a transverse wave travelling to the right at an instant. P is at the equilibrium position, the displacement of Q is about 0.7 times the amplitude, and R is at a crest.',
   [P(2, '把 P、Q、R 此刻的速率由大至小排列。', 'Arrange P, Q and R in descending order of their speeds at this instant.',
      'P $>$ Q $>$ R \\quad 2\\\\（P 在平衡位置速率最大；R 在波峰速率為零）', 'P $>$ Q $>$ R \\quad 2\\\\(P at the equilibrium position is fastest; R at the crest has zero speed)', '2'),
    P(2, 'P、Q 中哪一顆粒子此刻正在加速（速率增加）？解釋你的答案。', 'Which of P and Q is speeding up at this instant? Explain your answer.',
      'Q \\quad 1\\\\Q 向下運動，正移向平衡位置（P 剛經過平衡位置向上，之後減速）。 \\quad 1',
      'Q \\quad 1\\\\Q is moving down towards its equilibrium position (P has just passed the equilibrium position moving up and will slow down). \\quad 1', '1+1'),
    P(1, '寫出 R 此刻的加速度方向。', 'State the direction of the acceleration of R at this instant.', '向下 \\quad 1', 'Downwards \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('P', 4), ('Q', 1), ('R', 2)]), cap_zh='圖 18', cap_en='Figure 18')

# SQ19
w = Wv(s=2, d='R')
assert w.vel(11) == 'down' and w.y(11) > 0


def leaf(L, w=w, xl=11):
    y = w.y(xl)
    ex = r'\fill[gray!60] (%.3f,%.3f) ellipse (0.6 and 0.22);' % (xl, y + 0.25)
    ex += r'\draw[gray] (%.3f,%.3f) -- (8.6,2.1); \node[above,inner sep=1pt] at (8.4,2.1) {%s};' % (xl - 0.4, y + 0.4, lw(L, '浮木', 'floating wood'))
    return wfig(L, w, [], axes=False, extra=ex)


SQ(1, TM, '水波在港口的水面向右傳播。圖 19 顯示某一刻水面的側面形狀，水面上浮着一塊浮木。（把水波當作橫波處理。）',
   'Water waves travel to the right across the water in a harbour. Figure 19 shows the side view of the water surface at an instant, with a piece of wood floating on it. (Treat the water waves as transverse waves.)',
   [P(1, '此刻浮木向上還是向下運動？', 'Is the wood moving upwards or downwards at this instant?', '向下 \\quad 1', 'Downwards \\quad 1', '1'),
    P(2, '半個周期後，浮木在平衡位置的上方還是下方？它向上還是向下運動？', 'Half a period later, is the wood above or below its equilibrium position? Is it moving upwards or downwards?',
      '下方 \\quad 1\\\\向上 \\quad 1', 'Below \\quad 1\\\\Upwards \\quad 1', '1+1')],
   fn=leaf, cap_zh='圖 19', cap_en='Figure 19')

# SQ20
w = Wv(s=1, d='L')
c20 = 4.0  # cm per square
v20 = 0.20  # m/s
pts20 = [('P', 4), ('Q', 9), ('R', 13), ('S', 15)]
dc20 = {k: w.to_crest(x) for k, x in pts20}
first = min(dc20, key=dc20.get)
assert first == 'Q' and sorted(dc20.values())[0] < sorted(dc20.values())[1], dc20
t20 = dc20[first] * c20 / 100 / v20
SQ(2, TM, '圖 20 顯示一列向左傳播的橫波在某一刻的位移–距離關係線圖，方格每邊代表 %d cm，波速為 %s m s$^{-1}$。' % (c20, sf(v20, 2)),
   'Figure 20 shows the displacement–distance graph of a transverse wave travelling to the left at an instant. Each side of a square represents %d cm, and the wave speed is %s m s$^{-1}$.' % (c20, sf(v20, 2)),
   [P(1, '寫出此刻粒子 R 的運動方向。', 'State the direction of motion of particle R at this instant.', vz(w.vel(13)) + ' \\quad 1', ve(w.vel(13)).capitalize() + ' \\quad 1', '1'),
    P(2, '由此刻起，P、Q、R、S 中哪一顆粒子會最先到達波峰？解釋你的答案。', 'From this instant, which of P, Q, R and S will be the first to reach a crest? Explain your answer.',
      'Q \\quad 1\\\\波向左傳播，各粒子要等右方的波峰移到；Q 與右方最近的波峰最近（相距 %s 格）。 \\quad 1' % sf(dc20['Q'], 1),
      'Q \\quad 1\\\\The wave travels to the left, so each particle waits for the crest on its right; Q is closest to such a crest (%s squares away). \\quad 1' % sf(dc20['Q'], 1), '1+1'),
    P(2, '求該粒子到達波峰所需的時間。', 'Find the time taken for that particle to reach the crest.',
      '距離 $= %s \\times %d = %s$ cm \\quad 1M\\\\$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(dc20['Q'], 1), c20, sf(dc20['Q'] * c20, 1), sf(dc20['Q'] * c20 / 100, 2), sf(v20, 2), sf(t20, 2)),
      'Distance $= %s \\times %d = %s$ cm \\quad 1M\\\\$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(dc20['Q'], 1), c20, sf(dc20['Q'] * c20, 1), sf(dc20['Q'] * c20 / 100, 2), sf(v20, 2), sf(t20, 2)), '1M+1A')],
   fn=lambda L, w=w: wfig(L, w, pts20, grid=True), cap_zh='圖 20', cap_en='Figure 20')


# ======================= tmotion：S（13） =======================
def ms(zh_lines, en_lines):
    return '\\\\'.join(zh_lines), '\\\\'.join(en_lines)


# S1
f = 2.5
T = 1 / f
a, b = ms(['$T = \\dfrac{1}{f} = \\dfrac{1}{%s} = %s$ s \\quad 1M' % (sf(f, 2), sf(T, 2)), '由波峰到平衡位置需時 $\\dfrac{T}{4} = %s$ s \\quad 1A' % sf(T / 4, 2)],
          ['$T = \\dfrac{1}{f} = \\dfrac{1}{%s} = %s$ s \\quad 1M' % (sf(f, 2), sf(T, 2)), 'From a crest to the equilibrium position takes $\\dfrac{T}{4} = %s$ s \\quad 1A' % sf(T / 4, 2)])
S(1, TM, 2, '一列頻率為 %s Hz 的橫波沿繩傳播。某一刻繩上的粒子 A 在波峰。求 A 由此刻起第一次回到平衡位置所需的時間。' % sf(f, 2),
  'A transverse wave of frequency %s Hz travels along a rope. At an instant, particle A of the rope is at a crest. Find the time taken for A to return to its equilibrium position for the first time.' % sf(f, 2), a, b)

# S2
v, lam = 3.0, 1.5
T = lam / v
a, b = ms(['$T = \\dfrac{\\lambda}{v} = \\dfrac{%s}{%s} = %s$ s \\quad 1M' % (sf(lam, 2), sf(v, 2), sf(T, 2)), '向上到波峰（$\\tfrac14T$）、回平衡位置（$\\tfrac12T$）、再到波谷：$\\tfrac34T = %s$ s \\quad 1A' % sf(0.75 * T, 3)],
          ['$T = \\dfrac{\\lambda}{v} = \\dfrac{%s}{%s} = %s$ s \\quad 1M' % (sf(lam, 2), sf(v, 2), sf(T, 2)), 'Up to the crest ($\\tfrac14T$), back to equilibrium ($\\tfrac12T$), then to the trough: $\\tfrac34T = %s$ s \\quad 1A' % sf(0.75 * T, 3)])
S(1, TM, 2, '一列波長為 %s m 的橫波以 %s m s$^{-1}$ 沿繩傳播。某一刻，繩上的粒子 B 在平衡位置並正向上運動。求 B 由此刻起第一次到達波谷所需的時間。' % (sf(lam, 2), sf(v, 2)),
  'A transverse wave of wavelength %s m travels along a rope at %s m s$^{-1}$. At an instant, particle B of the rope is at its equilibrium position and is moving upwards. Find the time taken for B to reach a trough for the first time.' % (sf(lam, 2), sf(v, 2)), a, b)

# S3
lam, v = 0.60, 1.2
T = lam / v
a, b = ms(['$T = \\dfrac{%s}{%s} = %s$ s \\quad 1M' % (sf(lam, 2), sf(v, 2), sf(T, 2)), '粒子在波峰和波谷時瞬時靜止，相隔 $\\dfrac{T}{2} = %s$ s \\quad 1A' % sf(T / 2, 2)],
          ['$T = \\dfrac{%s}{%s} = %s$ s \\quad 1M' % (sf(lam, 2), sf(v, 2), sf(T, 2)), 'The particle is momentarily at rest at the crest and at the trough, $\\dfrac{T}{2} = %s$ s apart \\quad 1A' % sf(T / 2, 2)])
S(1, TM, 2, '一列橫波沿繩傳播，波長為 %s m，波速為 %s m s$^{-1}$。繩上某粒子連續兩次瞬時靜止相隔多少時間？' % (sf(lam, 2), sf(v, 2)),
  'A transverse wave of wavelength %s m travels along a rope at %s m s$^{-1}$. What is the time interval between two successive instants at which a particle of the rope is momentarily at rest?' % (sf(lam, 2), sf(v, 2)), a, b)

# S4
v, xc, xp, lam = 0.80, 0.30, 0.42, 0.60
t = (xp - xc) / v
a, b = ms(['波峰要向右移動 $%s - %s = %s$ m \\quad 1M' % (sf(xp, 2), sf(xc, 2), sf(xp - xc, 2)), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(xp - xc, 2), sf(v, 2), sf(t, 2))],
          ['The crest must move $%s - %s = %s$ m to the right \\quad 1M' % (sf(xp, 2), sf(xc, 2), sf(xp - xc, 2)), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(xp - xc, 2), sf(v, 2), sf(t, 2))])
assert xp - xc < lam
S(2, TM, 2, '一列波長為 %s m 的橫波以 %s m s$^{-1}$ 沿繩向右傳播。某一刻，一個波峰在 $x = %s$ m 處，而 $x = %s$ m 與 $x = %s$ m 之間沒有其他波峰。求在 $x = %s$ m 的粒子 C 由此刻起第一次到達波峰所需的時間。'
  % (sf(lam, 2), sf(v, 2), sf(xc, 2), sf(xc, 2), sf(xp, 2), sf(xp, 2)),
  'A transverse wave of wavelength %s m travels to the right along a rope at %s m s$^{-1}$. At an instant, a crest is at $x = %s$ m and there is no other crest between $x = %s$ m and $x = %s$ m. Find the time taken for particle C at $x = %s$ m to reach a crest for the first time from this instant.'
  % (sf(lam, 2), sf(v, 2), sf(xc, 2), sf(xc, 2), sf(xp, 2), sf(xp, 2)), a, b)

# S5
v, xt, xp, lam = 1.5, 2.4, 1.8, 1.6
d = xt - xp
assert d < lam / 2   # 右方最近的極端是這個波谷（波峰在 x = xt − λ/2 = 1.6 m，在 C 左方）
t = d / v
a, b = ms(['向下 \\quad 1A', '波谷要向左移動 $%s - %s = %s$ m \\quad 1M' % (sf(xt, 2), sf(xp, 2), sf(d, 1)), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(d, 1), sf(v, 2), sf(t, 2))],
          ['Downwards \\quad 1A', 'The trough must move $%s - %s = %s$ m to the left \\quad 1M' % (sf(xt, 2), sf(xp, 2), sf(d, 1)), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(d, 1), sf(v, 2), sf(t, 2))])
S(2, TM, 3, '一列波長為 %s m 的橫波以 %s m s$^{-1}$ 沿繩向左傳播。某一刻，在 $x = %s$ m 處有一個波谷，在 $x = %s$ m 處有一個波峰，兩者之間沒有其他波峰或波谷。粒子 D 在 $x = %s$ m。寫出 D 此刻的運動方向，並求 D 由此刻起第一次到達波谷所需的時間。'
  % (sf(lam, 2), sf(v, 2), sf(xt, 2), sf(xt - lam / 2, 2), sf(xp, 2)),
  'A transverse wave of wavelength %s m travels to the left along a rope at %s m s$^{-1}$. At an instant, there is a trough at $x = %s$ m and a crest at $x = %s$ m, with no other crest or trough between them. Particle D is at $x = %s$ m. State the direction of motion of D at this instant and find the time taken for D to reach a trough for the first time.'
  % (sf(lam, 2), sf(v, 2), sf(xt, 2), sf(xt - lam / 2, 2), sf(xp, 2)), a, b, lines=5)

# S6
th = 0.60
T = 2 * th
f = 1 / T
a, b = ms(['$\\dfrac{T}{2} = %s$ s，$T = %s$ s \\quad 1M' % (sf(th, 2), sf(T, 2)), '$f = \\dfrac{1}{T} = %s$ Hz \\quad 1A' % sf(f, 3)],
          ['$\\dfrac{T}{2} = %s$ s, so $T = %s$ s \\quad 1M' % (sf(th, 2), sf(T, 2)), '$f = \\dfrac{1}{T} = %s$ Hz \\quad 1A' % sf(f, 3)])
S(1, TM, 2, '水波經過一個浮在海面的浮標。浮標由最高點移到最低點需時 %s s。求水波的頻率。' % sf(th, 2),
  'Water waves pass a buoy floating on the sea. The buoy takes %s s to move from its highest point to its lowest point. Find the frequency of the waves.' % sf(th, 2), a, b)

# S7
f, tt = 3.0, 5.0
n = int(round(2 * f * tt))
a, b = ms(['每個周期瞬時靜止 2 次（波峰及波谷） \\quad 1M', '次數 $= 2 \\times %s \\times %s = %d$ \\quad 1A' % (sf(f, 2), sf(tt, 2), n)],
          ['It is momentarily at rest twice per period (at the crest and the trough) \\quad 1M', 'Number $= 2 \\times %s \\times %s = %d$ \\quad 1A' % (sf(f, 2), sf(tt, 2), n)])
S(2, TM, 2, '一列頻率為 %s Hz 的連續橫波沿繩傳播。在 %s s 內，繩上的某粒子瞬時靜止多少次？' % (sf(f, 2), sf(tt, 2)),
  'A continuous transverse wave of frequency %s Hz travels along a rope. How many times is a particle of the rope momentarily at rest in %s s?' % (sf(f, 2), sf(tt, 2)), a, b)

# S8
f = 5.0
T = 1 / f
a, b = ms(['P 經過平衡位置向下，半個周期後經過平衡位置向上（最大速率）。 \\quad 1M', '$t = \\dfrac{T}{2} = \\dfrac{1}{2 \\times %s} = %s$ s \\quad 1A' % (sf(f, 2), sf(T / 2, 2))],
          ['P passes the equilibrium position moving down; half a period later it passes it moving up (greatest speed). \\quad 1M', '$t = \\dfrac{T}{2} = \\dfrac{1}{2 \\times %s} = %s$ s \\quad 1A' % (sf(f, 2), sf(T / 2, 2))])
S(2, TM, 2, '一列頻率為 %s Hz 的橫波沿繩傳播。某一刻，繩上的粒子 P 以最大速率向下運動。求 P 由此刻起第一次以最大速率向上運動所需的時間。' % sf(f, 2),
  'A transverse wave of frequency %s Hz travels along a rope. At an instant, particle P of the rope is moving downwards with the greatest speed. Find the time taken for P to move upwards with the greatest speed for the first time.' % sf(f, 2), a, b)

# S9
lam, v, xq = 1.2, 3.0, 0.9
assert abs(xq / lam - 0.75) < 1e-9
t = xq / v
a, b = ms(['Q 在 P 右方 $\\tfrac34\\lambda$：Q 在平衡位置，向下運動 \\quad 1A', '在 $x = 0$ 的波峰要向右移 %s m 才到 Q \\quad 1M' % sf(xq, 2), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(xq, 2), sf(v, 2), sf(t, 2))],
          ['Q is $\\tfrac34\\lambda$ to the right of P: Q is at its equilibrium position, moving downwards \\quad 1A', 'The crest at $x = 0$ must move %s m to the right to reach Q \\quad 1M' % sf(xq, 2), '$t = \\dfrac{%s}{%s} = %s$ s \\quad 1A' % (sf(xq, 2), sf(v, 2), sf(t, 2))])
S(3, TM, 3, '一列波長為 %s m 的橫波以 %s m s$^{-1}$ 沿繩向右傳播。在 $t = 0$ 時，在 $x = 0$ 的粒子 P 在波峰。粒子 Q 在 $x = %s$ m。描述 $t = 0$ 時 Q 的位置及運動方向，並求 Q 第一次到達波峰的時間。' % (sf(lam, 2), sf(v, 2), sf(xq, 2)),
  'A transverse wave of wavelength %s m travels to the right along a rope at %s m s$^{-1}$. At $t = 0$, particle P at $x = 0$ is at a crest. Particle Q is at $x = %s$ m. Describe the position and direction of motion of Q at $t = 0$, and find the time when Q first reaches a crest.' % (sf(lam, 2), sf(v, 2), sf(xq, 2)), a, b, lines=5)
assert Wv(lam=1.2, s=-0.3, d='R').vel(0.9) == 'down' and abs(Wv(lam=1.2, s=-0.3).y(0.9)) < 1e-9

# S10
lam = 0.84
a, b = ms(['粒子由平衡位置到波峰需時 $\\tfrac14T$，這段時間內波形移動 $\\tfrac14\\lambda$ \\quad 1M', '$= \\dfrac{%s}{4} = %s$ m \\quad 1A' % (sf(lam, 2), sf(lam / 4, 2))],
          ['The particle takes $\\tfrac14T$ to go from equilibrium to the crest; in this time the waveform moves $\\tfrac14\\lambda$ \\quad 1M', '$= \\dfrac{%s}{4} = %s$ m \\quad 1A' % (sf(lam, 2), sf(lam / 4, 2))])
S(2, TM, 2, '一列波長為 %s m 的橫波沿繩傳播。繩上某粒子由平衡位置向上移到波峰期間，波形沿繩移動了多少距離？' % sf(lam, 2),
  'A transverse wave of wavelength %s m travels along a rope. While a particle of the rope moves up from its equilibrium position to a crest, how far does the waveform move along the rope?' % sf(lam, 2), a, b)

# S11
f = 50
T = 1 / f
a, b = ms(['粒子向上運動到波峰便轉向，向上運動的時間為 $\\dfrac{T}{4}$ \\quad 1M', '$= \\dfrac{1}{4 \\times %d} = %s$ s \\quad 1A' % (f, sf(T / 4, 2))],
          ['The particle moves up until it reaches the crest and then turns back, so it moves up for $\\dfrac{T}{4}$ \\quad 1M', '$= \\dfrac{1}{4 \\times %d} = %s$ s \\quad 1A' % (f, sf(T / 4, 2))])
S(1, TM, 2, '一列頻率為 %d Hz 的橫波沿一條弦線傳播。某一刻，弦線上的粒子 E 在平衡位置並正向上運動。E 由此刻起會連續向上運動多久？' % f,
  'A transverse wave of frequency %d Hz travels along a string. At an instant, particle E of the string is at its equilibrium position and is moving upwards. For how long from this instant does E keep moving upwards?' % f, a, b)

# S12
n, tt = 18, 12.0
T = tt / n
a, b = ms(['$T = \\dfrac{%s}{%d} = %s$ s \\quad 1M' % (sf(tt, 2), n, sf(T, 3)), '由最高點到平衡位置需時 $\\dfrac{T}{4} = %s$ s \\quad 1A' % sf(T / 4, 3)],
          ['$T = \\dfrac{%s}{%d} = %s$ s \\quad 1M' % (sf(tt, 2), n, sf(T, 3)), 'From the highest point to the equilibrium position takes $\\dfrac{T}{4} = %s$ s \\quad 1A' % sf(T / 4, 3)])
S(2, TM, 2, '一條長繩上綁了一條絲帶。一列連續的橫波沿繩傳播時，絲帶在 %s s 內上下振動了 %d 次。求絲帶由最高點移到平衡位置所需的時間。' % (sf(tt, 2), n),
  'A ribbon is tied to a long rope. As a continuous transverse wave travels along the rope, the ribbon makes %d up-and-down oscillations in %s s. Find the time taken for the ribbon to move from its highest point to its equilibrium position.' % (n, sf(tt, 2)), a, b)

# S13
v, th = 0.50, 0.30
T = 2 * th
lam = v * T
a, b = ms(['由波谷到波峰需時 $\\dfrac{T}{2}$，所以 $T = 2 \\times %s = %s$ s \\quad 1M' % (sf(th, 2), sf(T, 2)), '$\\lambda = vT = %s \\times %s$ \\quad 1M' % (sf(v, 2), sf(T, 2)), '$= %s$ m \\quad 1A' % sf(lam, 2)],
          ['From a trough to a crest takes $\\dfrac{T}{2}$, so $T = 2 \\times %s = %s$ s \\quad 1M' % (sf(th, 2), sf(T, 2)), '$\\lambda = vT = %s \\times %s$ \\quad 1M' % (sf(v, 2), sf(T, 2)), '$= %s$ m \\quad 1A' % sf(lam, 2)])
S(3, TM, 3, '一列橫波以 %s m s$^{-1}$ 沿繩傳播。在 $t = 0$ 時，繩上的粒子 F 在波谷；在 $t = %s$ s 時，F 第一次到達波峰。求波長。' % (sf(v, 2), sf(th, 2)),
  'A transverse wave travels along a rope at %s m s$^{-1}$. At $t = 0$, particle F of the rope is at a trough; at $t = %s$ s, F reaches a crest for the first time. Find the wavelength.' % (sf(v, 2), sf(th, 2)), a, b)


# ======================= phase：MC（17） =======================
PH = 'phase'

# P1
w = Wv(s=0, d='R')
pts = [('P', 1), ('A', 5), ('B', 9), ('C', 7), ('D', 11)]
MCw(1, PH, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。A、B、C、D 中哪一顆粒子與 P 同相？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. Which of A, B, C and D is in phase with P?',
    ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], 1,
    'B 與 P 相距一個波長，任何時刻位移和運動方向都與 P 相同，所以同相。A 與 P 相距 $\\tfrac12\\lambda$，是反相；C 和 D 與 P 相距 $\\tfrac34\\lambda$ 及 $1\\tfrac14\\lambda$，既不同相也不反相。',
    'B is one wavelength from P, so at all times it has the same displacement and direction of motion as P: they are in phase. A is $\\tfrac12\\lambda$ from P (antiphase); C and D are $\\tfrac34\\lambda$ and $1\\tfrac14\\lambda$ from P, neither in phase nor in antiphase.',
    lambda L, w=w: wfig(L, w, pts), order='fixed')
assert abs(w.y(9) - w.y(1)) < 1e-9 and w.vel(9) == w.vel(1)

# P2
w = Wv(s=0, d='L')
pts = [('Q', 2), ('A', 4), ('B', 10), ('C', 12), ('D', 14)]
MCw(1, PH, '圖示為一列向左傳播的橫波在某一刻的位移–距離關係線圖，Q 在波峰。A、B、C、D 中哪一顆粒子與 Q 反相？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the left at an instant. Q is at a crest. Which of A, B, C and D is in antiphase with Q?',
    ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], 3,
    'D 與 Q 相距 $1\\tfrac12\\lambda$（半波長的奇數倍），Q 在波峰時 D 在波谷，兩者的位移和運動方向總是相反，所以反相。B 在波峰，與 Q 相距 $\\lambda$，是同相；A 和 C 與 Q 相距 $\\tfrac14\\lambda$ 及 $1\\tfrac14\\lambda$，既不同相也不反相。',
    'D is $1\\tfrac12\\lambda$ from Q (an odd number of half-wavelengths): when Q is at a crest D is at a trough, and their displacements and directions of motion are always opposite, so they are in antiphase. B is at a crest, $\\lambda$ from Q (in phase); A and C are $\\tfrac14\\lambda$ and $1\\tfrac14\\lambda$ from Q (neither).',
    lambda L, w=w: wfig(L, w, pts), order='fixed')

# P3
lam = 0.80
o = [lam / 4, lam / 2, lam, 2 * lam]
MC(1, PH, '一列橫波沿繩傳播，波長為 %s m。繩上兩顆同相的粒子，其平衡位置最少相距多少？' % sf(lam, 2),
   'A transverse wave of wavelength %s m travels along a rope. What is the minimum separation between the equilibrium positions of two particles of the rope that are in phase?' % sf(lam, 2),
   ['%s m' % sf(x, 2) for x in o], ['%s m' % sf(x, 2) for x in o], 2,
   '同相的粒子相距波長的整數倍，最少相距一個波長，即 %s m。%s m（$\\tfrac12\\lambda$）是反相粒子的最短距離；%s m 是 $\\tfrac14\\lambda$。' % (sf(lam, 2), sf(lam / 2, 2), sf(lam / 4, 2)),
   'Particles in phase are a whole number of wavelengths apart, so the minimum separation is one wavelength, %s m. %s m ($\\tfrac12\\lambda$) is the minimum separation for antiphase; %s m is $\\tfrac14\\lambda$.' % (sf(lam, 2), sf(lam / 2, 2), sf(lam / 4, 2)),
   order='fixed', chk='%s m' % sf(lam, 2))

# P4
f, v = 25.0, 12.0
lam = v / f
o = [lam / 4, lam / 2, lam, 2 * lam]
MC(2, PH, '一個振動器以 %s Hz 的頻率在繩上產生橫波，波速為 %s m s$^{-1}$。繩上兩顆反相的粒子，其平衡位置最少相距多少？' % (sf(f, 2), sf(v, 2)),
   'A vibrator produces a transverse wave on a rope at a frequency of %s Hz. The wave speed is %s m s$^{-1}$. What is the minimum separation between the equilibrium positions of two particles of the rope that are in antiphase?' % (sf(f, 2), sf(v, 2)),
   ['%s m' % sf(x, 2) for x in o], ['%s m' % sf(x, 2) for x in o], 1,
   '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m。反相粒子最少相距 $\\tfrac12\\lambda = %s$ m。%s m 是同相粒子的最短距離；%s m 是把反相誤當作相距 $\\tfrac14\\lambda$。'
   % (sf(v, 2), sf(f, 2), sf(lam, 2), sf(lam / 2, 2), sf(lam, 2), sf(lam / 4, 2)),
   '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m. Particles in antiphase are at least $\\tfrac12\\lambda = %s$ m apart. %s m is the minimum separation for particles in phase; %s m wrongly takes antiphase as $\\tfrac14\\lambda$ apart.'
   % (sf(v, 2), sf(f, 2), sf(lam, 2), sf(lam / 2, 2), sf(lam, 2), sf(lam / 4, 2)),
   order='fixed', chk='%s m' % sf(lam / 2, 2))

# P5
w = Wv(s=0, d='R')
assert abs(w.y(1) - w.y(3)) < 1e-9 and w.vel(1) != w.vel(3)
MCw(2, PH, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖。P 和 Q 位於同一個波峰的兩旁，此刻兩者的位移相同。下列哪些敘述是正確的？\\\\'
    '(1) P 和 Q 同相。\\\\(2) 此刻 P 和 Q 的位移相同。\\\\(3) 此刻 P 和 Q 的運動方向相反。',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant. P and Q are on the two sides of the same crest and have the same displacement at this instant. Which of the following statements are correct?\\\\'
    '(1) P and Q are in phase.\\\\(2) P and Q have the same displacement at this instant.\\\\(3) P and Q are moving in opposite directions at this instant.',
    ['2', '3', '12', '123', '13'], None, '23',
    '(2) 正確，圖中可見。(3) 正確：把波形稍向右移，P 處變低（向下），Q 處變高（向上）。(1) 錯誤：同相要求任何時刻位移和運動方向都相同；P 和 Q 只是此刻位移相同，運動方向卻相反，而且兩者相距只有 $\\tfrac14\\lambda$。',
    '(2) Correct, as seen in the figure. (3) Correct: shifting the waveform slightly to the right, it becomes lower at P (moving down) and higher at Q (moving up). (1) Incorrect: being in phase requires the same displacement and the same direction of motion at all times; P and Q only share the same displacement at this instant and move oppositely, and they are only $\\tfrac14\\lambda$ apart.',
    lambda L, w=w: wfig(L, w, [('P', 1), ('Q', 3)]), order='o3')

# P6
fz = tfig('zh', [('P', 0, 'thick'), ('Q', 180, 'thick,dashed')], per=2, Tu=6)
fe = tfig('en', [('P', 0, 'thick'), ('Q', 180, 'thick,dashed')], per=2, Tu=6)
MC(2, PH, '圖示為一列波上兩顆粒子 P（實線）和 Q（虛線）的位移–時間關係線圖。下列哪一項正確描述 P 和 Q 的相位關係？',
   'The figure shows the displacement–time graphs of two particles P (solid line) and Q (dashed line) on a wave. Which of the following correctly describes the phase relationship between P and Q?',
   ['反相', '同相', '既不同相也不反相', '不能確定，因為不知道兩者的距離'],
   ['In antiphase', 'In phase', 'Neither in phase nor in antiphase', 'It cannot be determined, as their separation is not known'], 0,
   '在任何時刻，P 和 Q 的位移大小相等、方向相反：P 在最高點時 Q 在最低點，兩者同時經過平衡位置但運動方向相反，所以兩者反相。由位移–時間圖已可直接判斷相位關係，不需要知道距離。',
   'At every instant P and Q have equal and opposite displacements: when P is at its highest point Q is at its lowest, and they pass the equilibrium position together but in opposite directions. So they are in antiphase. The graphs alone are enough to decide this; the separation is not needed.',
   figz=fz, fige=fe)

# P7
MC(2, PH, '一列橫波沿繩傳播，繩上的粒子 X 和 Y 反相。下列哪些敘述是正確的？\\\\'
   '(1) 在任何時刻，X 和 Y 的位移大小相等、方向相反。\\\\(2) 在任何時刻，X 和 Y 的運動方向相反。\\\\(3) X 和 Y 的平衡位置相距一個波長。',
   'A transverse wave travels along a rope. Particles X and Y of the rope are in antiphase. Which of the following statements are correct?\\\\'
   '(1) At any instant, the displacements of X and Y are equal in magnitude and opposite in direction.\\\\(2) At any instant, X and Y move in opposite directions.\\\\(3) The equilibrium positions of X and Y are one wavelength apart.',
   ['1', '2', '13', '123', '23'], None, '12',
   '(1) 和 (2) 正確：反相的兩顆粒子，一顆在波峰時另一顆在波谷，位移和速度總是相反。(3) 錯誤：相距一個波長的粒子是同相的；反相粒子相距 $\\tfrac12\\lambda$、$1\\tfrac12\\lambda$ 等（半波長的奇數倍）。',
   '(1) and (2) are correct: for two particles in antiphase, when one is at a crest the other is at a trough, and their displacements and velocities are always opposite. (3) is incorrect: particles one wavelength apart are in phase; particles in antiphase are $\\tfrac12\\lambda$, $1\\tfrac12\\lambda$, ... (an odd number of half-wavelengths) apart.',
   order='o3')

# P8
w = Wv(s=0, d='R')
c8 = 2.0
xp8, xq8 = 5, 17   # 兩點遠離方格角落
r8 = (xq8 - xp8) / w.lam
assert r8 == 1.5
MCw(2, PH, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖，$x$ 為與波源的距離。在 $x = %s$ cm 的粒子 P 與在 $x = %s$ cm 的粒子 Q 的相位關係是' % (sf(xp8 * c8, 1), sf(xq8 * c8, 2)),
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant, where $x$ is the distance from the source. The phase relationship between particle P at $x = %s$ cm and particle Q at $x = %s$ cm is' % (sf(xp8 * c8, 1), sf(xq8 * c8, 2)),
    ['反相', '同相', '既不同相也不反相', 'Q 比 P 超前半個周期，所以同相'],
    ['in antiphase', 'in phase', 'neither in phase nor in antiphase', 'in phase, since Q is half a period ahead of P'], 0,
    '由圖，$\\lambda = %s$ cm。P 和 Q 相距 $%s - %s = %s$ cm $= %s\\lambda$（半波長的奇數倍），所以兩者反相：P 在平衡位置上方時，Q 在平衡位置下方同樣距離處。'
    % (sf(w.lam * c8, 2), sf(xq8 * c8, 2), sf(xp8 * c8, 1), sf((xq8 - xp8) * c8, 2), sf(r8, 2)),
    'From the graph, $\\lambda = %s$ cm. P and Q are $%s - %s = %s$ cm $= %s\\lambda$ apart (an odd number of half-wavelengths), so they are in antiphase: when P is above its equilibrium position, Q is the same distance below.'
    % (sf(w.lam * c8, 2), sf(xq8 * c8, 2), sf(xp8 * c8, 1), sf((xq8 - xp8) * c8, 2), sf(r8, 2)),
    lambda L, w=w: wfig(L, w, [('P', xp8), ('Q', xq8)], n=2.5, grid=True, ticks=[(i, '%d' % (i * c8)) for i in range(0, 21, 2)], xlab='$x$ / cm'))
assert abs(w.y(xp8) + w.y(xq8)) < 1e-9

# P9
d9 = 1.2
o = [d9 / 3, d9 / 2, d9, 2 * d9]
ok = [l for l in o if abs((d9 / l - 0.5) - round(d9 / l - 0.5)) < 1e-9]
assert ok == [2 * d9]
MC(3, PH, '一列橫波沿一條長繩傳播。繩上兩顆粒子的平衡位置相距 %s m，兩者總是反相。下列哪一項可能是這列波的波長？' % sf(d9, 2),
   'A transverse wave travels along a long rope. Two particles of the rope have equilibrium positions %s m apart and are always in antiphase. Which of the following could be the wavelength of the wave?' % sf(d9, 2),
   ['%s m' % sf(x, 2) for x in o], ['%s m' % sf(x, 2) for x in o], 3,
   '反相粒子相距半波長的奇數倍：$%s = (n + \\tfrac12)\\lambda$，所以 $\\lambda = %s$ m、$%s$ m、$%s$ m……。選項中只有 %s m 符合（相距 $\\tfrac12\\lambda$）。%s m、%s m 和 %s m 分別令兩者相距 $3\\lambda$、$2\\lambda$ 和 $\\lambda$，是同相。'
   % (sf(d9, 2), sf(2 * d9, 2), sf(2 * d9 / 3, 2), sf(2 * d9 / 5, 2), sf(2 * d9, 2), sf(d9 / 3, 2), sf(d9 / 2, 2), sf(d9, 2)),
   'Particles in antiphase are an odd number of half-wavelengths apart: $%s = (n + \\tfrac12)\\lambda$, so $\\lambda = %s$ m, $%s$ m, $%s$ m, ... Only %s m among the options fits (separation $\\tfrac12\\lambda$). %s m, %s m and %s m make the separation $3\\lambda$, $2\\lambda$ and $\\lambda$, which would be in phase.'
   % (sf(d9, 2), sf(2 * d9, 2), sf(2 * d9 / 3, 2), sf(2 * d9 / 5, 2), sf(2 * d9, 2), sf(d9 / 3, 2), sf(d9 / 2, 2), sf(d9, 2)),
   order='fixed', chk='%s m' % sf(2 * d9, 2))

# P10
w = Wv(s=0, d='R')
same_y = [x for x in range(0, 25) if abs(w.y(x) - w.y(1)) < 1e-9 and x != 1]
same_ph = [x for x in same_y if w.vel(x) == w.vel(1)]
assert len(same_ph) == 2 and len(same_y) == 5
MCw(2, PH, '圖示為一列向右傳播的橫波在某一刻的位移–距離關係線圖，圖中顯示了三個波長。在圖示範圍內，除 P 以外，還有多少顆粒子與 P 同相？',
    'The figure shows the displacement–distance graph of a transverse wave travelling to the right at an instant; three wavelengths are shown. Within the range shown, how many particles other than P are in phase with P?',
    ['1', '2', '3', '5'], ['1', '2', '3', '5'], 1,
    '同相的粒子與 P 相距 $\\lambda$、$2\\lambda$……，在圖示範圍內有 2 顆。圖中另有 5 點與 P 此刻的位移相同，但其中 3 點的運動方向與 P 相反（在波峰的另一旁），不是同相；選 5 便是把「位移相同」誤當作「同相」。',
    'Particles in phase with P are $\\lambda$, $2\\lambda$, ... from it; there are 2 within the range. There are 5 other points with the same displacement as P at this instant, but 3 of them move opposite to P (on the other side of a crest), so they are not in phase. Choosing 5 mistakes “same displacement” for “in phase”.',
    lambda L, w=w: wfig(L, w, [('P', 1)], n=3, sc=0.32), order='fixed')

# P11
MC(3, PH, '一列橫波沿繩向右傳播，波長為 $\\lambda$。繩上的粒子 Q 在粒子 P 右方 $\\lambda$ 處，粒子 R 在 P 右方 $\\tfrac12\\lambda$ 處。某一刻，P 在平衡位置上方並正向上運動。下列哪些敘述是正確的？\\\\'
   '(1) 此刻 Q 正向上運動。\\\\(2) 此刻 R 正向下運動。\\\\(3) P 到達波峰時，R 剛好到達波谷。',
   'A transverse wave of wavelength $\\lambda$ travels to the right along a rope. Particle Q is $\\lambda$ to the right of particle P, and particle R is $\\tfrac12\\lambda$ to the right of P. At an instant, P is above its equilibrium position and is moving upwards. Which of the following statements are correct?\\\\'
   '(1) Q is moving upwards at this instant.\\\\(2) R is moving downwards at this instant.\\\\(3) When P reaches a crest, R reaches a trough at the same time.',
   ['1', '12', '13', '23', '2'], None, '123',
   'Q 與 P 相距 $\\lambda$，同相，所以 Q 也向上運動：(1) 正確。R 與 P 相距 $\\tfrac12\\lambda$，反相，位移和運動方向總與 P 相反：R 在平衡位置下方並向下運動，(2) 正確；P 在波峰時 R 在波谷，(3) 正確。',
   'Q is $\\lambda$ from P and in phase with it, so Q also moves up: (1) is correct. R is $\\tfrac12\\lambda$ from P and in antiphase, so its displacement and motion are always opposite to those of P: R is below its equilibrium position moving down, so (2) is correct; when P is at a crest R is at a trough, so (3) is correct.',
   order='o3')

# P12
MC(1, PH, '一列波上兩顆粒子「同相」，意思是',
   'Two particles on a wave are “in phase”. This means that',
   ['兩者在任何時刻的位移和運動方向都相同', '兩者只在這一刻的位移相同', '兩者的振幅相同', '兩者的平衡位置相距半個波長'],
   ['they have the same displacement and direction of motion at all times', 'they have the same displacement at this instant only',
    'they have the same amplitude', 'their equilibrium positions are half a wavelength apart'], 0,
   '同相表示兩顆粒子的振動步伐一致：任何時刻位移相同、運動方向相同（例如同時到達波峰）。某一刻位移相同不足以判斷同相；同一列波上所有粒子的振幅本來就相同；相距半個波長的粒子是反相的。',
   'In phase means the two particles vibrate in step: at all times they have the same displacement and the same direction of motion (e.g. they reach a crest together). Having the same displacement at one instant is not enough; all particles on the same wave have the same amplitude anyway; particles half a wavelength apart are in antiphase.')

# P13
v, f, d = 0.60, 2.0, 0.45
lam = v / f
r = d / lam
assert abs(r - 1.5) < 1e-9
MC(2, PH, '水波以 %s m s$^{-1}$ 的速率在湖面傳播，頻率為 %s Hz。兩個浮在水面的軟木塞 A 和 B 沿傳播方向相距 %s m。當 A 在最高點時，B 在哪裏？（把水波當作橫波處理。）' % (sf(v, 2), sf(f, 2), sf(d, 2)),
   'Water waves travel across a lake at %s m s$^{-1}$ with a frequency of %s Hz. Two floating corks A and B are %s m apart along the direction of travel. When A is at its highest point, where is B? (Treat the water waves as transverse waves.)' % (sf(v, 2), sf(f, 2), sf(d, 2)),
   ['在最低點', '在最高點', '在平衡位置並正向上運動', '在平衡位置並正向下運動'],
   ['At its lowest point', 'At its highest point', 'At its equilibrium position, moving upwards', 'At its equilibrium position, moving downwards'], 0,
   '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m。A 和 B 相距 $\\dfrac{%s}{%s} = %s\\lambda$（半波長的奇數倍），兩者反相，所以 A 在最高點時 B 在最低點。若誤用 $\\lambda = vf$ 便會得出錯誤的相位關係。'
   % (sf(v, 2), sf(f, 2), sf(lam, 2), sf(d, 2), sf(lam, 2), sf(r, 2)),
   '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m. A and B are $\\dfrac{%s}{%s} = %s\\lambda$ apart (an odd number of half-wavelengths), so they are in antiphase: when A is at its highest point, B is at its lowest. Using $\\lambda = vf$ by mistake would give a wrong phase relationship.'
   % (sf(v, 2), sf(f, 2), sf(lam, 2), sf(d, 2), sf(lam, 2), sf(r, 2)))

# P14
w = Wv(s=-2, d='R')   # 波峰在 x = 0
assert w.vel(0) == 'rest' and w.y(0) > 0 and w.vel(2) == 'up' and abs(w.y(2)) < 1e-9
MC(3, PH, '一列橫波沿繩向右傳播，波長為 $\\lambda$。粒子 Q 在粒子 P 右方 $\\tfrac14\\lambda$ 處。某一刻，P 在波峰。此刻 Q 的情況是',
   'A transverse wave of wavelength $\\lambda$ travels to the right along a rope. Particle Q is $\\tfrac14\\lambda$ to the right of particle P. At an instant, P is at a crest. At this instant, Q is',
   ['在平衡位置並正向上運動', '在平衡位置並正向下運動', '在波谷', '在波峰'],
   ['at its equilibrium position, moving upwards', 'at its equilibrium position, moving downwards', 'at a trough', 'at a crest'], 0,
   '波峰右方 $\\tfrac14\\lambda$ 處是平衡位置，波形在該處由波峰向下斜。把波形稍向右移，Q 處變高，所以 Q 向上運動。P 和 Q 相距 $\\tfrac14\\lambda$，既不同相也不反相：Q 要再等 $\\tfrac14T$ 才到達波峰。選「向下」是把波形向左移；選「在波谷」是把 $\\tfrac14\\lambda$ 誤當作 $\\tfrac12\\lambda$。',
   'A point $\\tfrac14\\lambda$ to the right of a crest is at the equilibrium position, where the waveform slopes down from the crest. Shifting the waveform slightly to the right makes it higher at Q, so Q moves up. P and Q, $\\tfrac14\\lambda$ apart, are neither in phase nor in antiphase: Q reaches the crest $\\tfrac14T$ later. “Downwards” comes from shifting the waveform to the left; “at a trough” mistakes $\\tfrac14\\lambda$ for $\\tfrac12\\lambda$.')

# P15（選 Q 的位移–時間圖）
_t = 'ABCD'.index(_pick())
phs = [0, 90, 270]
phs.insert(_t, 180)
MC(2, PH, '一列橫波沿繩傳播，周期為 $T$。粒子 Q 與粒子 P 相距半個波長。上圖是 P 的位移–時間關係線圖。下列 A–D 中哪一幅是 Q 的位移–時間關係線圖？',
   'A transverse wave of period $T$ travels along a rope. Particle Q is half a wavelength from particle P. The upper graph is the displacement–time graph of P. Which of A–D below is the displacement–time graph of Q?',
   ['A', 'B', 'C', 'D'], ['A', 'B', 'C', 'D'], _t,
   'P 和 Q 相距半個波長，兩者反相：P 由零開始向正方向移動時，Q 由零開始向負方向移動，位移總是與 P 大小相等、方向相反。與 P 相同的線圖是同相的情況；由 $+A$ 或 $-A$ 開始的線圖相差四分之一周期。',
   'P and Q are half a wavelength apart, so they are in antiphase: as P starts from zero towards positive displacement, Q starts from zero towards negative displacement, and its displacement is always equal and opposite to that of P. The graph identical to P would mean in phase; the graphs starting at $+A$ or $-A$ differ by a quarter of a period.',
   figz=vcomb(tfig('zh', [('P', 0, 'thick')], per=2, Tu=4, ticks=[(4, '$T$')]).replace('{位移}', '{P 的位移}'), tpanels('zh', phs), dy=-8.0),
   fige=vcomb(tfig('en', [('P', 0, 'thick')], per=2, Tu=4, ticks=[(4, '$T$')]).replace('{displacement}', '{displacement of P}'), tpanels('en', phs), dy=-8.0), order='fixed')

# P16
MC(1, PH, '一列橫波沿繩傳播，波長為 $\\lambda$。繩上粒子 X 和 Y 的平衡位置相距 $2\\lambda$。X 和 Y 的相位關係是',
   'A transverse wave of wavelength $\\lambda$ travels along a rope. The equilibrium positions of particles X and Y of the rope are $2\\lambda$ apart. The phase relationship between X and Y is',
   ['同相', '反相', '既不同相也不反相', '要視乎振幅而定'], ['in phase', 'in antiphase', 'neither in phase nor in antiphase', 'dependent on the amplitude'], 0,
   '相距波長整數倍（$\\lambda$、$2\\lambda$……）的粒子同相。反相要相距半波長的奇數倍。相位關係只取決於兩者相距多少個波長，與振幅無關。',
   'Particles a whole number of wavelengths apart ($\\lambda$, $2\\lambda$, ...) are in phase. Antiphase needs an odd number of half-wavelengths. The phase relationship depends only on the separation in wavelengths, not on the amplitude.')

# P17
MC(2, PH, '一列橫波由繩 X 傳到繩 Y，在 Y 上的波速是在 X 上的一半。與在 X 上比較，在 Y 上兩顆最接近的同相粒子的距離',
   'A transverse wave passes from rope X into rope Y, where its speed is half of that on X. Compared with that on X, the distance between two nearest particles in phase on Y is',
   ['減半', '加倍', '不變', '變為四分之一'], ['halved', 'doubled', 'unchanged', 'quartered'], 0,
   '頻率由波源決定，進入繩 Y 後不變。$\\lambda = \\dfrac{v}{f}$，波速減半，波長也減半。最接近的同相粒子相距一個波長，所以距離減半。選「不變」是誤以為波長不變；選「加倍」是誤用 $\\lambda = vf$ 的反比關係。',
   'The frequency is set by the source and does not change on entering rope Y. Since $\\lambda = \\dfrac{v}{f}$, halving the speed halves the wavelength. The nearest particles in phase are one wavelength apart, so the distance is halved. “Unchanged” assumes the wavelength stays the same; “doubled” gets the proportionality the wrong way round.')


# ======================= phase：SQ（10） =======================
# PS1
w = Wv(s=0, d='R')
ptsA = [('A', 1), ('B', 3), ('C', 5), ('D', 7), ('E', 9), ('F', 11), ('G', 13)]
inph = [k for k, x in ptsA[1:] if abs(w.y(x) - w.y(1)) < 1e-9 and w.vel(x) == w.vel(1)]
anti = [k for k, x in ptsA[1:] if abs(w.y(x) + w.y(1)) < 1e-9 and w.vel(x) != w.vel(1) and w.vel(x) != 'rest']
assert inph == ['E'] and anti == ['C', 'G'], (inph, anti)
SQ(1, PH, '圖 21 顯示一列向右傳播的橫波在某一刻的位移–距離關係線圖，A 至 G 是波上的七顆粒子。',
   'Figure 21 shows the displacement–distance graph of a transverse wave travelling to the right at an instant. A to G are seven particles on the wave.',
   [P(1, '哪一顆粒子與 A 同相？', 'Which particle is in phase with A?', 'E \\quad 1', 'E \\quad 1', '1'),
    P(2, '哪些粒子與 A 反相？', 'Which particles are in antiphase with A?', 'C \\quad 1\\\\G \\quad 1', 'C \\quad 1\\\\G \\quad 1', '1+1'),
    P(2, 'B 與 A 此刻的位移相同。解釋為何 A 和 B 不是同相。', 'B has the same displacement as A at this instant. Explain why A and B are not in phase.',
      '此刻 A 向下運動而 B 向上運動（運動方向相反）， \\quad 1\\\\同相的粒子在任何時刻的位移和運動方向都必須相同（相距波長的整數倍）。 \\quad 1',
      'At this instant A moves down while B moves up (opposite directions). \\quad 1\\\\Particles in phase must have the same displacement and direction of motion at all times (a whole number of wavelengths apart). \\quad 1', '1+1')],
   fn=lambda L, w=w: wfig(L, w, ptsA), cap_zh='圖 21', cap_en='Figure 21')
assert w.vel(1) == 'down' and w.vel(3) == 'up'

# PS2
v, f, d = 1.5, 2.0, 2.25
lam = v / f
r = d / lam
assert abs(r - 3) < 1e-9
SQ(2, PH, '兩個浮標 X 和 Y 浮在海面上，沿水波的傳播方向相距 %s m。水波的速率為 %s m s$^{-1}$，頻率為 %s Hz。（把水波當作橫波處理。）' % (sf(d, 3), sf(v, 2), sf(f, 2)),
   'Two buoys X and Y float on the sea, %s m apart along the direction of travel of the water waves. The waves travel at %s m s$^{-1}$ with a frequency of %s Hz. (Treat the water waves as transverse waves.)' % (sf(d, 3), sf(v, 2), sf(f, 2)),
   [P(2, '求水波的波長。', 'Find the wavelength of the waves.', '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s}$ \\quad 1M\\\\$= %s$ m \\quad 1A' % (sf(v, 2), sf(f, 2), sf(lam, 2)),
      '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s}$ \\quad 1M\\\\$= %s$ m \\quad 1A' % (sf(v, 2), sf(f, 2), sf(lam, 2)), '1M+1A'),
    P(2, 'X 和 Y 是同相、反相，還是兩者皆不是？解釋你的答案。', 'Are X and Y in phase, in antiphase, or neither? Explain your answer.',
      '$\\dfrac{%s}{%s} = %d$，兩者相距 %d 個波長（整數倍） \\quad 1\\\\所以同相 \\quad 1' % (sf(d, 3), sf(lam, 2), r, r),
      '$\\dfrac{%s}{%s} = %d$, so they are %d wavelengths apart (a whole number) \\quad 1\\\\They are in phase \\quad 1' % (sf(d, 3), sf(lam, 2), r, r), '1+1'),
    P(1, '某一刻 X 在最低點。此刻 Y 在哪裏？', 'At an instant X is at its lowest point. Where is Y at this instant?', '也在最低點。 \\quad 1', 'Also at its lowest point. \\quad 1', '1')])

# PS3
Tp, v = 0.40, 0.60
lam = v * Tp


def f_ps3(L):
    b = tfig(L, [('P', 90, 'thick'), ('Q', 270, 'thick,dashed')], per=2, Tu=6, ticks=[(3, '0.20'), (6, '0.40'), (9, '0.60'), (12, '0.80')])
    return b.replace('{%s}' % lw(L, '時間', 'time'), '{$t$ / s}')


SQ(2, PH, '一列橫波沿繩傳播，波速為 %s m s$^{-1}$。圖 23 顯示繩上兩顆粒子 P（實線）和 Q（虛線）的位移–時間關係線圖。' % sf(v, 2),
   'A transverse wave travels along a rope at %s m s$^{-1}$. Figure 23 shows the displacement–time graphs of two particles P (solid line) and Q (dashed line) of the rope.' % sf(v, 2),
   [P(1, '寫出波的周期。', 'State the period of the wave.', '%s s \\quad 1' % sf(Tp, 2), '%s s \\quad 1' % sf(Tp, 2), '1'),
    P(1, 'P 和 Q 的相位關係是甚麼？', 'What is the phase relationship between P and Q?', '反相 \\quad 1', 'In antiphase \\quad 1', '1'),
    P(2, '求 P 和 Q 的平衡位置之間的最短可能距離。', 'Find the shortest possible distance between the equilibrium positions of P and Q.',
      '$\\lambda = vT = %s \\times %s = %s$ m \\quad 1M\\\\最短距離 $= \\tfrac12\\lambda = %s$ m \\quad 1A' % (sf(v, 2), sf(Tp, 2), sf(lam, 2), sf(lam / 2, 2)),
      '$\\lambda = vT = %s \\times %s = %s$ m \\quad 1M\\\\Shortest distance $= \\tfrac12\\lambda = %s$ m \\quad 1A' % (sf(v, 2), sf(Tp, 2), sf(lam, 2), sf(lam / 2, 2)), '1M+1A')],
   fn=f_ps3, cap_zh='圖 23', cap_en='Figure 23')

# PS4（實驗）
d15, f4 = 1.6, 12.0
lam = d15 / 4
v = f4 * lam
SQ(2, PH, '一名學生用頻率為 %s Hz 的振動器令一列連續的橫波沿一條長繩傳播，並想利用同相的粒子量度波長。' % sf(f4, 2),
   'A student uses a vibrator of frequency %s Hz to send a continuous transverse wave along a long rope, and wants to measure the wavelength using particles that are in phase.' % sf(f4, 2),
   [P(2, '建議學生可以怎樣找出繩上兩顆同相的粒子。', 'Suggest how the student could identify two particles of the rope that are in phase.',
      '拍攝影片並逐格重播（或用頻閃燈）， \\quad 1\\\\找出總是同時到達波峰（同時上下、步伐一致）的兩點。 \\quad 1',
      'Film the rope and play the video frame by frame (or use a stroboscope), \\quad 1\\\\and find two points that always reach a crest at the same time (move up and down in step). \\quad 1', '1+1'),
    P(2, '學生在繩上標記了五個相鄰的同相點，第一點與第五點相距 %s m。求波長。' % sf(d15, 2), 'The student marks five neighbouring points in phase on the rope. The first and the fifth points are %s m apart. Find the wavelength.' % sf(d15, 2),
      '第一點與第五點相距 4 個波長 \\quad 1M\\\\$\\lambda = \\dfrac{%s}{4} = %s$ m \\quad 1A' % (sf(d15, 2), sf(lam, 2)),
      'The first and fifth points are 4 wavelengths apart \\quad 1M\\\\$\\lambda = \\dfrac{%s}{4} = %s$ m \\quad 1A' % (sf(d15, 2), sf(lam, 2)), '1M+1A'),
    P(1, '求波速。', 'Find the wave speed.', '$v = f\\lambda = %s \\times %s = %s$ m s$^{-1}$ \\quad 1' % (sf(f4, 2), sf(lam, 2), sf(v, 2)),
      '$v = f\\lambda = %s \\times %s = %s$ m s$^{-1}$ \\quad 1' % (sf(f4, 2), sf(lam, 2), sf(v, 2)), '1')])

# PS5
D, f = 2.4, 15.0
lam = D / 3
v = f * lam
SQ(3, PH, '一列頻率為 %s Hz 的橫波沿一條長繩傳播。繩上粒子 P 和 Q 的平衡位置相距 %s m，兩者同相，而在 P 和 Q 之間另有剛好兩顆粒子與 P 同相。' % (sf(f, 2), sf(D, 2)),
   'A transverse wave of frequency %s Hz travels along a long rope. Particles P and Q of the rope have equilibrium positions %s m apart and are in phase, and there are exactly two other particles between P and Q that are in phase with P.' % (sf(f, 2), sf(D, 2)),
   [P(2, '求波長。', 'Find the wavelength.', 'P 和 Q 相距 3 個波長 \\quad 1M\\\\$\\lambda = \\dfrac{%s}{3} = %s$ m \\quad 1A' % (sf(D, 2), sf(lam, 2)),
      'P and Q are 3 wavelengths apart \\quad 1M\\\\$\\lambda = \\dfrac{%s}{3} = %s$ m \\quad 1A' % (sf(D, 2), sf(lam, 2)), '1M+1A'),
    P(2, '求波速。', 'Find the wave speed.', '$v = f\\lambda = %s \\times %s$ \\quad 1M\\\\$= %s$ m s$^{-1}$ \\quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2)),
      '$v = f\\lambda = %s \\times %s$ \\quad 1M\\\\$= %s$ m s$^{-1}$ \\quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2)), '1M+1A'),
    P(1, '粒子 R 在 P 和 Q 之間，與 P 相距 %s m。R 與 P 的相位關係是甚麼？' % sf(lam / 2, 2), 'Particle R lies between P and Q, %s m from P. What is the phase relationship between R and P?' % sf(lam / 2, 2),
      '反相（相距 $\\tfrac12\\lambda$） \\quad 1', 'In antiphase ($\\tfrac12\\lambda$ apart) \\quad 1', '1')])

# PS6
w = Wv(s=0, d='R')
assert w.vel(4) == 'up' and w.vel(8) == 'down' and w.vel(12) == 'up'
SQ(2, PH, '圖 26 顯示一列向右傳播的橫波在某一刻的位移–距離關係線圖。P、Q、R 都在平衡位置。一名學生說：「P 和 Q 此刻的位移都是零，所以兩者同相。」',
   'Figure 26 shows the displacement–distance graph of a transverse wave travelling to the right at an instant. P, Q and R are all at their equilibrium positions. A student says, “P and Q both have zero displacement at this instant, so they are in phase.”',
   [P(2, '寫出此刻 P 和 Q 的運動方向。', 'State the directions of motion of P and Q at this instant.', 'P：向上 \\quad 1\\\\Q：向下 \\quad 1', 'P: upwards \\quad 1\\\\Q: downwards \\quad 1', '1+1'),
    P(2, '解釋為何學生的說法不正確，並寫出 P 和 Q 的正確相位關係。', 'Explain why the student is wrong, and state the correct phase relationship between P and Q.',
      'P 和 Q 運動方向相反，同相的粒子任何時刻的位移和運動方向都要相同 \\quad 1\\\\P 和 Q 相距 $\\tfrac12\\lambda$，是反相 \\quad 1',
      'P and Q move in opposite directions, while particles in phase must have the same displacement and motion at all times. \\quad 1\\\\P and Q are $\\tfrac12\\lambda$ apart, so they are in antiphase. \\quad 1', '1+1'),
    P(1, 'P、Q、R 中，哪兩顆粒子同相？', 'Which two of P, Q and R are in phase?', 'P 和 R \\quad 1', 'P and R \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('P', 4), ('Q', 8), ('R', 12)]), cap_zh='圖 26', cap_en='Figure 26')

# PS7
d, f0, v = 0.60, 20.0, 6.0
lam0 = v / f0
f1 = 25.0
lam1 = v / f1
n_next = None
for n in range(1, 50):
    fn_ = n * v / d
    if fn_ > f0 + 1e-9:
        n_next = n
        break
f2 = n_next * v / d
assert abs(d / lam0 - 2) < 1e-9 and abs(d / lam1 - 2.5) < 1e-9 and abs(f2 - 30) < 1e-9
SQ(3, PH, '一個振動器在一條長繩上產生橫波，波速保持 %s m s$^{-1}$。繩上粒子 P 和 Q 的平衡位置相距 %s m。起初振動器的頻率為 %s Hz。' % (sf(v, 2), sf(d, 2), sf(f0, 2)),
   'A vibrator produces a transverse wave on a long rope; the wave speed stays at %s m s$^{-1}$. Particles P and Q of the rope have equilibrium positions %s m apart. Initially the frequency of the vibrator is %s Hz.' % (sf(v, 2), sf(d, 2), sf(f0, 2)),
   [P(2, '起初 P 和 Q 的相位關係是甚麼？試加以說明。', 'What is the phase relationship between P and Q initially? Explain.',
      '$\\lambda = \\dfrac{%s}{%s} = %s$ m，P 和 Q 相距 $%s\\lambda$ \\quad 1\\\\同相 \\quad 1' % (sf(v, 2), sf(f0, 2), sf(lam0, 2), sf(d / lam0, 1)),
      '$\\lambda = \\dfrac{%s}{%s} = %s$ m, so P and Q are $%s\\lambda$ apart \\quad 1\\\\In phase \\quad 1' % (sf(v, 2), sf(f0, 2), sf(lam0, 2), sf(d / lam0, 1)), '1+1'),
    P(2, '振動器的頻率改為 %s Hz。P 和 Q 的相位關係變成甚麼？' % sf(f1, 2), 'The frequency of the vibrator is changed to %s Hz. What is the phase relationship between P and Q now?' % sf(f1, 2),
      '$\\lambda = \\dfrac{%s}{%s} = %s$ m，相距 $%s\\lambda$ \\quad 1\\\\反相 \\quad 1' % (sf(v, 2), sf(f1, 2), sf(lam1, 2), sf(d / lam1, 2)),
      '$\\lambda = \\dfrac{%s}{%s} = %s$ m, so they are $%s\\lambda$ apart \\quad 1\\\\In antiphase \\quad 1' % (sf(v, 2), sf(f1, 2), sf(lam1, 2), sf(d / lam1, 2)), '1+1'),
    P(2, '求高於 %s Hz、而令 P 和 Q 再次同相的最低頻率。' % sf(f0, 2), 'Find the lowest frequency above %s Hz at which P and Q are in phase again.' % sf(f0, 2),
      '需要 $%s = 3\\lambda$，$\\lambda = %s$ m \\quad 1M\\\\$f = \\dfrac{%s}{%s} = %s$ Hz \\quad 1A' % (sf(d, 2), sf(d / 3, 2), sf(v, 2), sf(d / 3, 2), sf(f2, 2)),
      'Need $%s = 3\\lambda$, so $\\lambda = %s$ m \\quad 1M\\\\$f = \\dfrac{%s}{%s} = %s$ Hz \\quad 1A' % (sf(d, 2), sf(d / 3, 2), sf(v, 2), sf(d / 3, 2), sf(f2, 2)), '1M+1A')])

# PS8
w = Wv(s=2, d='L')
c8 = 3.0
pts8 = [('P', 3), ('Q', 7), ('R', 11), ('S', 15)]
inph8 = [k for k, x in pts8[1:] if abs(w.y(x) - w.y(3)) < 1e-9 and w.vel(x) == w.vel(3)]
anti8 = [k for k, x in pts8[1:] if abs(w.y(x) + w.y(3)) < 1e-9 and w.vel(x) != w.vel(3)]
assert inph8 == ['R'] and anti8 == ['Q', 'S'], (inph8, anti8)
assert w.vel(3) == 'up' and w.vel(7) == 'down'
SQ(2, PH, '圖 28 顯示一列向左傳播的橫波在某一刻的位移–距離關係線圖。P、Q、R、S 是波上的四顆粒子。',
   'Figure 28 shows the displacement–distance graph of a transverse wave travelling to the left at an instant. P, Q, R and S are four particles on the wave.',
   [P(1, '寫出波長。', 'State the wavelength.', '%s cm \\quad 1' % sf(w.lam * c8, 2), '%s cm \\quad 1' % sf(w.lam * c8, 2), '1'),
    P(2, 'Q、R、S 中，哪些與 P 同相？哪些與 P 反相？', 'Which of Q, R and S are in phase with P? Which are in antiphase with P?',
      '同相：R \\quad 1\\\\反相：Q 和 S \\quad 1', 'In phase: R \\quad 1\\\\In antiphase: Q and S \\quad 1', '1+1'),
    P(2, '寫出此刻 P 和 Q 的運動方向。', 'State the directions of motion of P and Q at this instant.', 'P：向上 \\quad 1\\\\Q：向下 \\quad 1', 'P: upwards \\quad 1\\\\Q: downwards \\quad 1', '1+1')],
   fn=lambda L, w=w: wfig(L, w, pts8, grid=True, ticks=[(i, '%d' % (i * c8)) for i in range(0, 17, 2)], xlab=lw(L, '距離 / cm', 'distance / cm')),
   cap_zh='圖 28', cap_en='Figure 28')

# PS9
w = Wv(s=0, d='R')
SQ(1, PH, '圖 29 顯示一條繩在某一刻的形狀，一列橫波正沿繩向右傳播。A 在波峰，B 在相鄰的波谷。',
   'Figure 29 shows the shape of a rope at an instant as a transverse wave travels to the right along it. A is at a crest and B is at the neighbouring trough.',
   [P(1, 'A 和 B 的平衡位置相距多少個波長？', 'How many wavelengths apart are the equilibrium positions of A and B?', '$\\tfrac12$ 個波長 \\quad 1', 'Half a wavelength \\quad 1', '1'),
    P(1, 'A 和 B 的相位關係是甚麼？', 'What is the phase relationship between A and B?', '反相 \\quad 1', 'In antiphase \\quad 1', '1'),
    P(1, '稍後 A 向下運動時，B 怎樣運動？', 'A moment later, when A is moving downwards, how does B move?', '向上運動。 \\quad 1', 'B moves upwards. \\quad 1', '1')],
   fn=lambda L, w=w: wfig(L, w, [('A', 2), ('B', 6)], axes=False), cap_zh='圖 29', cap_en='Figure 29')

# PS10（與 C4-b3 M39 情境相近，改為 Q 落後 3T/4、數據不同）
Tq = 0.60
d10 = 0.36
lag = 3 * Tq / 4
lam10 = 4 * d10 / 3
v10 = lam10 / Tq
assert abs(lag - 0.45) < 1e-9 and abs(lam10 - 0.48) < 1e-9 and abs(v10 - 0.80) < 1e-9


def f_ps10(L):
    # P：y = A cos(2πt/T)；Q：y = A cos(2π(t − 3T/4)/T) = −A sin(2πt/T)（Q 落後 3T/4）
    b = tfig(L, [('P', 90, 'thick'), ('Q', 180, 'thick,dashed')], per=2, Tu=8, ticks=[(2, '0.15'), (4, '0.30'), (6, '0.45'), (8, '0.60'), (12, '0.90'), (16, '1.20')], sc=0.34)
    return b.replace('{%s}' % lw(L, '時間', 'time'), '{$t$ / s}')


SQ(3, PH, '一列橫波沿繩由 P 傳向 Q。圖 30 顯示繩上兩顆粒子 P（實線）和 Q（虛線）的位移–時間關係線圖。已知 P 和 Q 的平衡位置相距 %s m，而這距離少於一個波長。' % sf(d10, 2),
   'A transverse wave travels along a rope from P towards Q. Figure 30 shows the displacement–time graphs of two particles P (solid line) and Q (dashed line) of the rope. The equilibrium positions of P and Q are %s m apart, which is less than one wavelength.' % sf(d10, 2),
   [P(1, 'P 和 Q 是否同相？', 'Are P and Q in phase?', '不是（既不同相也不反相）。 \\quad 1', 'No (they are neither in phase nor in antiphase). \\quad 1', '1'),
    P(2, '波先到達 P。P 在 $t = 0$ 到達最高點，Q 在其後哪一刻第一次到達最高點？Q 比 P 遲多少時間振動？', 'The wave reaches P first. P is at its highest point at $t = 0$. When does Q first reach its highest point after that? By how much time does the vibration of Q lag behind that of P?',
      'Q 在 $t = %s$ s 到達最高點 \\quad 1\\\\波由 P 傳向 Q，Q 落後於 P，而相距少於一個波長，所以落後 %s s（$\\tfrac34T$） \\quad 1' % (sf(lag, 2), sf(lag, 2)),
      'Q reaches its highest point at $t = %s$ s \\quad 1\\\\The wave travels from P to Q, so Q lags behind P; as they are less than one wavelength apart, the lag is %s s ($\\tfrac34T$) \\quad 1' % (sf(lag, 2), sf(lag, 2)), '1+1'),
    P(3, '求波長及波速。', 'Find the wavelength and the wave speed.',
      'Q 落後 $\\tfrac34T$，所以 P、Q 相距 $\\tfrac34\\lambda$ \\quad 1M\\\\$\\lambda = \\dfrac{4 \\times %s}{3} = %s$ m \\quad 1A\\\\$v = \\dfrac{\\lambda}{T} = \\dfrac{%s}{%s} = %s$ m s$^{-1}$ \\quad 1A' % (sf(d10, 2), sf(lam10, 2), sf(lam10, 2), sf(Tq, 2), sf(v10, 2)),
      'Q lags by $\\tfrac34T$, so P and Q are $\\tfrac34\\lambda$ apart \\quad 1M\\\\$\\lambda = \\dfrac{4 \\times %s}{3} = %s$ m \\quad 1A\\\\$v = \\dfrac{\\lambda}{T} = \\dfrac{%s}{%s} = %s$ m s$^{-1}$ \\quad 1A' % (sf(d10, 2), sf(lam10, 2), sf(lam10, 2), sf(Tq, 2), sf(v10, 2)), '1M+1A+1A', lines=4)],
   fn=f_ps10, cap_zh='圖 30', cap_en='Figure 30')


# ======================= phase：S（7） =======================
# PS-S1
v, f = 6.0, 20.0
lam = v / f
a, b = ms(['$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s}$ \\quad 1M' % (sf(v, 2), sf(f, 2)), '最短距離 $= \\lambda = %s$ m \\quad 1A' % sf(lam, 2)],
          ['$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s}$ \\quad 1M' % (sf(v, 2), sf(f, 2)), 'Minimum separation $= \\lambda = %s$ m \\quad 1A' % sf(lam, 2)])
S(1, PH, 2, '一列頻率為 %s Hz 的橫波以 %s m s$^{-1}$ 沿繩傳播。求繩上兩顆同相粒子的平衡位置之間的最短距離。' % (sf(f, 2), sf(v, 2)),
  'A transverse wave of frequency %s Hz travels along a rope at %s m s$^{-1}$. Find the minimum distance between the equilibrium positions of two particles of the rope that are in phase.' % (sf(f, 2), sf(v, 2)), a, b)

# PS-S2
v, f = 4.8, 12.0
lam = v / f
a, b = ms(['$\\lambda = \\dfrac{%s}{%s} = %s$ m \\quad 1M' % (sf(v, 2), sf(f, 2), sf(lam, 2)), '最短距離 $= \\tfrac12\\lambda = %s$ m \\quad 1A' % sf(lam / 2, 2)],
          ['$\\lambda = \\dfrac{%s}{%s} = %s$ m \\quad 1M' % (sf(v, 2), sf(f, 2), sf(lam, 2)), 'Minimum separation $= \\tfrac12\\lambda = %s$ m \\quad 1A' % sf(lam / 2, 2)])
S(1, PH, 2, '一條長繩上的橫波頻率為 %s Hz，波速為 %s m s$^{-1}$。求繩上兩顆反相粒子的平衡位置之間的最短距離。' % (sf(f, 2), sf(v, 2)),
  'A transverse wave on a long rope has a frequency of %s Hz and a speed of %s m s$^{-1}$. Find the minimum distance between the equilibrium positions of two particles of the rope that are in antiphase.' % (sf(f, 2), sf(v, 2)), a, b)

# PS-S3
d, lam = 1.5, 0.60
r = d / lam
assert abs(r - 2.5) < 1e-9
a, b = ms(['$\\dfrac{%s}{%s} = %s$，即相距 $%s\\lambda$（半波長的奇數倍） \\quad 1M' % (sf(d, 2), sf(lam, 2), sf(r, 2), sf(r, 2)), '所以反相 \\quad 1A'],
          ['$\\dfrac{%s}{%s} = %s$, so they are $%s\\lambda$ apart (an odd number of half-wavelengths) \\quad 1M' % (sf(d, 2), sf(lam, 2), sf(r, 2), sf(r, 2)), 'So they are in antiphase \\quad 1A'])
S(1, PH, 2, '一列波長為 %s m 的橫波沿繩傳播。繩上粒子 A 和 B 的平衡位置相距 %s m。A 和 B 是同相、反相，還是兩者皆不是？試加以說明。' % (sf(lam, 2), sf(d, 2)),
  'A transverse wave of wavelength %s m travels along a rope. Particles A and B of the rope have equilibrium positions %s m apart. Are A and B in phase, in antiphase, or neither? Explain.' % (sf(lam, 2), sf(d, 2)), a, b)

# PS-S4
lam, L4 = 0.75, 3.0
n4 = int(L4 / lam + 1e-9)
assert n4 == 4
a, b = ms(['同相粒子與 P 相距 $\\lambda$、$2\\lambda$、……，即 %s m、%s m、%s m、%s m \\quad 1M' % tuple(sf(k * lam, 2) for k in range(1, 5)), '共 %d 顆 \\quad 1A' % n4],
          ['Particles in phase with P are $\\lambda$, $2\\lambda$, ... from it, i.e. at %s m, %s m, %s m, %s m \\quad 1M' % tuple(sf(k * lam, 2) for k in range(1, 5)), '%d particles in total \\quad 1A' % n4])
S(2, PH, 2, '一列波長為 %s m 的橫波沿一條長繩傳播。在粒子 P 前方 %s m 以內（包括 %s m 處），有多少顆粒子與 P 同相？' % (sf(lam, 2), sf(L4, 2), sf(L4, 2)),
  'A transverse wave of wavelength %s m travels along a long rope. Within %s m ahead of particle P (including the point %s m away), how many particles are in phase with P?' % (sf(lam, 2), sf(L4, 2), sf(L4, 2)), a, b)

# PS-S5
dd, f = 0.25, 8.0
lam = 2 * dd
v = f * lam
a, b = ms(['$\\tfrac12\\lambda = %s$ m，$\\lambda = %s$ m \\quad 1M' % (sf(dd, 2), sf(lam, 2)), '$v = f\\lambda = %s \\times %s = %s$ m s$^{-1}$ \\quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2))],
          ['$\\tfrac12\\lambda = %s$ m, so $\\lambda = %s$ m \\quad 1M' % (sf(dd, 2), sf(lam, 2)), '$v = f\\lambda = %s \\times %s = %s$ m s$^{-1}$ \\quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2))])
S(2, PH, 2, '一列頻率為 %s Hz 的橫波沿繩傳播。繩上兩顆最接近的反相粒子，其平衡位置相距 %s cm。求波速。' % (sf(f, 2), sf(dd * 100, 2)),
  'A transverse wave of frequency %s Hz travels along a rope. Two nearest particles of the rope in antiphase have equilibrium positions %s cm apart. Find the wave speed.' % (sf(f, 2), sf(dd * 100, 2)), a, b)

# PS-S6
d, v = 0.90, 4.5
cands = [d / n for n in range(1, 20) if 0.25 < d / n < 0.40]
assert len(cands) == 1
lam = cands[0]
f = v / lam
a, b = ms(['$%s = n\\lambda$；在 0.25 m 與 0.40 m 之間只有 $n = 3$ 符合 \\quad 1M' % sf(d, 2), '$\\lambda = \\dfrac{%s}{3} = %s$ m \\quad 1A' % (sf(d, 2), sf(lam, 2)), '$f = \\dfrac{%s}{%s} = %s$ Hz \\quad 1A' % (sf(v, 2), sf(lam, 2), sf(f, 2))],
          ['$%s = n\\lambda$; only $n = 3$ gives a value between 0.25 m and 0.40 m \\quad 1M' % sf(d, 2), '$\\lambda = \\dfrac{%s}{3} = %s$ m \\quad 1A' % (sf(d, 2), sf(lam, 2)), '$f = \\dfrac{%s}{%s} = %s$ Hz \\quad 1A' % (sf(v, 2), sf(lam, 2), sf(f, 2))])
S(3, PH, 3, '一列橫波以 %s m s$^{-1}$ 沿繩傳播。繩上兩顆粒子的平衡位置相距 %s m，兩者同相。已知波長在 0.25 m 與 0.40 m 之間，求波長及頻率。' % (sf(v, 2), sf(d, 2)),
  'A transverse wave travels along a rope at %s m s$^{-1}$. Two particles of the rope with equilibrium positions %s m apart are in phase. Given that the wavelength is between 0.25 m and 0.40 m, find the wavelength and the frequency.' % (sf(v, 2), sf(d, 2)), a, b, lines=5)

# PS-S7
dt, d, f = 0.05, 0.30, 5.0
v = d / dt
lam = v / f
assert dt < 1 / f
a, b = ms(['波峰由 P 移到 Q 需時 %s s：$v = \\dfrac{%s}{%s} = %s$ m s$^{-1}$ \\quad 1M+1A' % (sf(dt, 1), sf(d, 2), sf(dt, 1), sf(v, 2)), '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m \\quad 1A' % (sf(v, 2), sf(f, 2), sf(lam, 2))],
          ['The crest takes %s s to move from P to Q: $v = \\dfrac{%s}{%s} = %s$ m s$^{-1}$ \\quad 1M+1A' % (sf(dt, 1), sf(d, 2), sf(dt, 1), sf(v, 2)), '$\\lambda = \\dfrac{v}{f} = \\dfrac{%s}{%s} = %s$ m \\quad 1A' % (sf(v, 2), sf(f, 2), sf(lam, 2))])
S(2, PH, 3, '一列頻率為 %s Hz 的橫波沿繩由粒子 P 傳向粒子 Q，P 和 Q 的平衡位置相距 %s m（少於一個波長）。Q 比 P 遲 %s s 到達波峰。求波速及波長。' % (sf(f, 2), sf(d, 2), sf(dt, 1)),
  'A transverse wave of frequency %s Hz travels along a rope from particle P to particle Q, whose equilibrium positions are %s m apart (less than one wavelength). Q reaches a crest %s s later than P. Find the wave speed and the wavelength.' % (sf(f, 2), sf(d, 2), sf(dt, 1)), a, b)


# ---------------- 圖號統一（網站逐題抽題，每題由「圖 1」起） ----------------
import re as _re


def _renum(q):
    keys = ['zh', 'en', 'cap_zh', 'cap_en', 'fig_zh', 'fig_en']
    found = []
    for k in keys:
        for m in _re.finditer(r'(圖|Figure|Fig\.) (\d+)', q.get(k, '')):
            if m.group(2) not in found:
                found.append(m.group(2))
    if not found:
        return
    mp = {n: str(i + 1) for i, n in enumerate(found)}
    for k in keys:
        if k in q:
            q[k] = _re.sub(r'(圖|Figure|Fig\.) (\d+)', lambda m: '%s %s' % (m.group(1), mp[m.group(2)]), q[k])


for _q in Q:
    if _q['kind'] == 'SQ':
        _renum(_q)


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('tmotion', 'MC'): 33, ('tmotion', 'SQ'): 20, ('tmotion', 'S'): 13,
                           ('phase', 'MC'): 17, ('phase', 'SQ'): 10, ('phase', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        txt = repr(q)
        assert '<br' not in txt and '上題' not in txt
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
            if '_chk' in q:
                assert q['opts_zh']['ABCD'.index(q['answer'])] == q['_chk'], (i, q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    nsq = sum(1 for q in Q if q['kind'] == 'SQ')
    assert sqf * 2 >= nsq, (sqf, nsq)
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
