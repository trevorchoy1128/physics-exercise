# C5 新題：駐波的粒子運動（sparticle）及駐波的形成與計算（standing）— 批次 C5-b6
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'sparticle': {'zh': '駐波的粒子運動', 'en': 'Particle motion in stationary waves'},
    'standing': {'zh': '駐波的形成與計算', 'en': 'Formation of stationary waves'},
}
SP, ST = 'sparticle', 'standing'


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


MS = r'm s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
LB = {
    'zh': {'vib': '振動器', 'wall': '牆', 'pulley': '滑輪', 'wt': '砝碼', 'disp': '位移', 'time': '時間',
           'pos': '位置', 'amp': '振幅', 'now': '實線：這一刻', 'later': '虛線：稍後', 'ruler': '米尺',
           'tw': '(i) 行進波', 'sw': '(ii) 駐波', 'dir': '傳播方向'},
    'en': {'vib': 'vibrator', 'wall': 'wall', 'pulley': 'pulley', 'wt': 'weight', 'disp': 'displacement', 'time': 'time',
           'pos': 'position', 'amp': 'amplitude', 'now': 'solid: this instant', 'later': 'dashed: a moment later',
           'ruler': 'metre rule', 'tw': '(i) travelling wave', 'sw': '(ii) stationary wave', 'dir': 'direction of travel'},
}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, y + 0.15, x2, y - 0.15, x2, y + 0.15) +
            r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def curve(f, x0, x1, opt='thick', N=160):
    co = ' '.join('(%.3f,%.3f)' % (x0 + (x1 - x0) * k / N, f(x0 + (x1 - x0) * k / N)) for k in range(N + 1))
    return r'\draw[%s] plot coordinates {%s};' % (opt, co)


def ends(L, left, right, W, h=0.9):
    t = LB[L]
    b = ''
    if left == 'vib':
        b += r'\draw[thick,fill=white] (-1.75,-0.4) rectangle (-0.15,0.4); \node[font=\footnotesize] at (-0.95,0) {%s};' % t['vib']
        b += r'\draw[thick] (-0.15,0) -- (0,0);'
    elif left == 'fix':
        b += r'\fill[gray!50] (-0.25,-%.2f) rectangle (0,%.2f); \draw[thick] (0,-%.2f) -- (0,%.2f);' % (h, h, h, h)
    if right == 'wall':
        b += r'\draw[line width=1.1pt] (%.3f,-%.2f) -- (%.3f,%.2f);' % (W, h, W, h)
        for k in range(7):
            yy = -h + 0.05 + k * (2 * h - 0.1) / 6
            b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, yy - 0.12, W + 0.2, yy + 0.08)
        b += r'\node[right,inner sep=4pt] at (%.3f,%.2f) {%s};' % (W + 0.2, h - 0.3, t['wall'])
    elif right == 'fix':
        b += r'\fill[gray!50] (%.3f,-%.2f) rectangle (%.3f,%.2f); \draw[thick] (%.3f,-%.2f) -- (%.3f,%.2f);' % (W, h, W + 0.25, h, W, h, W, h)
    elif right == 'pulley':
        b += r'\draw[thick] (%.3f,-0.3) circle (0.3); \fill (%.3f,-0.3) circle (1pt);' % (W, W)
        b += r'\fill[gray!25] (%.3f,-0.6) rectangle (%.3f,-2.2); \draw (%.3f,-0.6) -- (%.3f,-0.6) -- (%.3f,-2.2);' % (W - 1.2, W - 0.35, W - 1.2, W - 0.35, W - 0.35)
        b += r'\draw[thick] (%.3f,-0.3) -- (%.3f,-1.4); \draw[thick,fill=white] (%.3f,-1.4) rectangle (%.3f,-1.95);' % (W + 0.3, W + 0.3, W + 0.05, W + 0.55)
        b += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.3f,-1.68) {%s};' % (W + 0.55, t['wt'])
        b += r'\node[above right,inner sep=2pt,font=\footnotesize] at (%.3f,0.05) {%s};' % (W + 0.1, t['pulley'])
    return b


def sw(L, n, W=8.0, A=0.6, c=1.0, env=True, left='fix', right='fix', pts=(), grid=None, later=None, eq=True,
       arrows=(), dims=(), extra='', ytop=None):
    """弦上駐波。y = A c sin(nπx/W)。env：虛線畫兩個極端位置；later：虛線畫稍後的形狀（係數）。
    pts=[(標籤, x/W, 位置)]；arrows=[(x/W, +1/-1)]；grid=方格邊長（x、y 同一長度）。"""
    k = n * math.pi / W
    y = lambda x, cc=c: A * cc * math.sin(k * x)
    b = PIC
    if grid:
        gy = grid * math.ceil((A + 0.2) / grid)
        b += r'\draw[gray!40,line width=0.3pt,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (grid, -gy, W, gy)
    if eq:
        b += r'\draw[gray,densely dotted] (0,0) -- (%.3f,0);' % W
    b += ends(L, left, right, W, h=max(0.9, A + 0.3))
    if env:
        b += curve(lambda x: y(x, 1.0), 0, W, 'dashed') if abs(c) < 0.999 or c < 0 else ''
        b += curve(lambda x: y(x, -1.0), 0, W, 'dashed') if c > -0.999 else ''
    if later is not None:
        b += curve(lambda x: y(x, later), 0, W, 'dashed')
    b += curve(y, 0, W, 'thick')
    for lab, xf, pos in pts:
        x = xf * W
        b += r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s,inner sep=3.5pt] at (%.3f,%.3f) {%s};' % (x, y(x), pos, x, y(x), lab)
    for xf, d in arrows:
        x = xf * W + 0.28
        y0 = y(xf * W)
        b += r'\draw[thick,-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0 - 0.25 * d, x, y0 + 0.3 * d)
    for dm in dims:
        b += dimh(*dm)
    return b + extra + END


def tgraph(L, x0, y0, curves, w=4.6, h=0.75, nper=2, title=None, tl=True, yt=None, xt=None, lab='', amp=1.0, xlab=None):
    """位移－時間線圖（scope）。curves=[(係數, 'cos'/'sin', opt)]；係數乘 h。"""
    t = LB[L]
    b = r'\begin{scope}[shift={(%.3f,%.3f)}]' % (x0, y0)
    b += r'\draw[-{Stealth[length=1.8mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (w + 0.3, xlab or (t['time'] if tl else '$t$'))
    b += r'\draw[-{Stealth[length=1.8mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt,font=\footnotesize] {%s};' % (-h - 0.2, h + 0.3, lab or t['disp'])
    for a, kind, opt in curves:
        if kind == 'cos':
            f = lambda x, a=a: a * h * math.cos(2 * math.pi * nper * x / w)
        else:
            f = lambda x, a=a: a * h * math.sin(2 * math.pi * nper * x / w)
        b += curve(f, 0, w, opt)
    for yy, s_ in (yt or []):
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=1pt,font=\footnotesize] {%s};' % (yy * h, yy * h, s_)
    for xx, s_ in (xt or []):
        b += r'\draw[gray,densely dotted] (%.3f,%.3f) -- (%.3f,%.3f); \node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (xx * w, -h, xx * w, h, xx * w, -h, s_)
    if title:
        b += r'\node[left,inner sep=3pt] at (-0.45,%.3f) {%s};' % (0, title)
    return b + r'\end{scope}'


def table(rows, cw=1.05, hw=2.6, rh=0.62):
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
        yy = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, yy, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, yy, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def loop_of(x, half):
    """x 位於第幾段（由 1 起計）；half = λ/2。"""
    return int(x // half) + 1


def phase(x1, x2, half):
    """同一段/相隔偶數段 → 同相；相隔奇數段 → 反相。"""
    return 'in' if (loop_of(x1, half) - loop_of(x2, half)) % 2 == 0 else 'anti'


# =====================================================================
# MC：駐波的粒子運動（33 題）
# =====================================================================
# ---- s1 易：圖，哪一粒子與 P 反相
mc(SP, 1,
   r'一條兩端固定的弦上形成駐波。下圖顯示弦在某一刻的形狀，此時弦上所有粒子都在最大位移；虛線表示弦的另一個極端位置。P、Q、R 和 S 是弦上的粒子。哪一個粒子與 P 反相振動？',
   r'A stationary wave is formed on a string fixed at both ends. The figure shows the string at an instant when all particles are at their maximum displacements; the dashed line shows the other extreme position of the string. P, Q, R and S are particles on the string. Which particle vibrates in antiphase with P?',
   'Q', ['R', 'S', ('Q 和 R', 'Q and R')], 'B',
   r'P 在第一段。相鄰兩個波節之間（同一段）的粒子同相，相鄰兩段的粒子反相。S 與 P 同在第一段，所以同相；Q 在第二段，與 P 反相；R 在第三段，與第一段相隔兩段，所以與 P 同相。只有 Q 與 P 反相。',
   r'P is in the 1st segment. Particles between the same pair of adjacent nodes are in phase; particles in adjacent segments are in antiphase. S is in the same segment as P (in phase); Q is in the 2nd segment (antiphase); R is in the 3rd segment, two segments away, so it is in phase with P. Only Q is in antiphase with P.',
   **figs(sw, 3, pts=[('P', 1 / 6, 'above'), ('S', 0.055, 'above left'), ('Q', 0.45, 'below'), ('R', 0.78, 'above')]))

# ---- s2 易：同一段粒子
mc(SP, 1,
   r'一條弦上形成駐波。下列哪一項正確描述位於相鄰兩個波節之間的粒子？',
   r'A stationary wave is formed on a string. Which of the following correctly describes the particles between two adjacent nodes?',
   ('它們同相振動', 'They vibrate in phase.'),
   [('它們的振幅相同', 'They have the same amplitude.'), ('相鄰的粒子反相振動', 'Neighbouring particles vibrate in antiphase.'),
    ('它們沿弦的方向移動，把能量傳到下一段', 'They move along the string and carry energy to the next segment.')], 'A',
   r'同一段內的粒子同時到達最大位移、同時通過平衡位置，即同相振動。它們的振幅由波節的零增至波腹的最大，所以振幅不同。粒子只在平衡位置附近上下振動，不會沿弦移動。',
   r'Particles in the same segment reach their maximum displacements and pass through the equilibrium position at the same time, i.e. they vibrate in phase. Their amplitudes increase from zero at a node to a maximum at the antinode, so the amplitudes differ. Particles only vibrate about their equilibrium positions and do not move along the string.')

# ---- s3 易：頻率相同
mc(SP, 1,
   r'一條弦的一端連接頻率為 40 Hz 的振動器，弦上形成駐波。粒子 Y 位於一個波節與相鄰波腹之間的中點。Y 的振動頻率是多少？',
   r'One end of a string is connected to a vibrator of frequency 40 Hz and a stationary wave is formed on the string. Particle Y is at the midpoint between a node and the adjacent antinode. What is the frequency of vibration of Y?',
   '40 Hz', ['20 Hz', '80 Hz', '0 Hz'], 'C',
   r'駐波上所有振動中的粒子（波節除外）都以振動器的頻率振動，與位置無關，所以 Y 的頻率是 40 Hz。改變的只是振幅：Y 的振幅比波腹的小，但頻率相同。',
   r'All vibrating particles of a stationary wave (except nodes) vibrate at the frequency of the vibrator, whatever their positions. So Y vibrates at 40 Hz. Only the amplitude depends on position: Y has a smaller amplitude than the antinode, but the same frequency.')

# ---- s4 易：最高與最低位置距離
A = 2.5
mc(SP, 1,
   r'一條繩上形成駐波，波腹粒子的振幅為 %s cm。波腹粒子的最高位置與最低位置相距多少？' % sf(A, 2),
   r'A stationary wave is formed on a rope. The amplitude of a particle at an antinode is %s cm. What is the distance between the highest and the lowest positions of this particle?' % sf(A, 2),
   sf(2 * A, 2) + ' cm', [sf(A / 2, 3) + ' cm', sf(A, 2) + ' cm', sf(4 * A, 2) + ' cm'], 'D',
   r'振幅是由平衡位置量度的最大位移。最高位置在平衡位置上方 %s cm，最低位置在下方 %s cm，相距 $2\times%s=%s$ cm。B 只計振幅；A 除以 2；C 是一個周期內移動的路程 $4A$。' % (sf(A, 2), sf(A, 2), sf(A, 2), sf(2 * A, 2)),
   r'Amplitude is the maximum displacement measured from the equilibrium position. The highest position is %s cm above and the lowest %s cm below, so they are $2\times%s=%s$ cm apart. B is the amplitude only; A halves it; C is the distance travelled in one period, $4A$.' % (sf(A, 2), sf(A, 2), sf(A, 2), sf(2 * A, 2)))

# ---- s5 易：判斷波節波腹
mc(SP, 1,
   r'關於弦上駐波，下列哪些陳述是正確的？\\(1) 波節上的粒子振幅為零。\\(2) 波腹上的粒子振幅最大。\\(3) 波腹上的粒子一直停留在最大位移的位置。',
   r'Which of the following statements about a stationary wave on a string are correct?\\(1) A particle at a node has zero amplitude.\\(2) A particle at an antinode has the largest amplitude.\\(3) A particle at an antinode always stays at its maximum displacement.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'(1)、(2) 正確。(3) 錯：波腹粒子在兩個最大位移之間不斷上下振動，「最大」只是指它的振幅最大，它會經過平衡位置。',
   r'(1) and (2) are correct. (3) is wrong: the antinode particle keeps vibrating between its two extreme positions. Its amplitude is the largest, but it passes through the equilibrium position.')

# ---- s6 易：動能最大的時刻
mc(SP, 1,
   r'一條弦上形成駐波。波腹上粒子的動能在下列哪一刻最大？',
   r'A stationary wave is formed on a string. At which of the following instants is the kinetic energy of a particle at an antinode the largest?',
   ('弦成一直線的一刻', 'when the string is a straight line'),
   [('弦上所有粒子都在最大位移的一刻', 'when all particles on the string are at their maximum displacements'),
    ('粒子位移等於振幅一半的一刻', 'when the displacement of the particle is half of its amplitude'),
    ('動能不變，任何時刻都一樣', 'the kinetic energy is constant at all times')], 'A',
   r'弦成一直線時，所有粒子都在平衡位置，速率最大，所以動能最大。所有粒子在最大位移時瞬時靜止，動能為零。粒子不斷加速減速，動能並非不變。',
   r'When the string is straight, all particles are at the equilibrium position and move fastest, so the kinetic energy is the largest. At maximum displacement all particles are momentarily at rest (zero kinetic energy). The particle keeps speeding up and slowing down, so its kinetic energy is not constant.')

# ---- s7 易：圖，哪一粒子永遠不動
mc(SP, 1,
   r'下圖顯示一條兩端固定的弦上的駐波，實線及虛線是弦的兩個極端位置。P、Q、R 和 S 是弦上的粒子。哪一個粒子永遠不會移動？',
   r'The figure shows a stationary wave on a string fixed at both ends. The solid and dashed lines are the two extreme positions of the string. P, Q, R and S are particles on the string. Which particle never moves?',
   'R', ['P', 'Q', 'S'], 'C',
   r'R 位於弦的中點，是一個波節。波節的振幅為零，該處的粒子永遠靜止。P、Q、S 都不在波節上，會上下振動。',
   r'R is at the middle of the string, which is a node. A node has zero amplitude, so the particle there never moves. P, Q and S are not at nodes, so they vibrate up and down.',
   **figs(sw, 4, pts=[('P', 0.09, 'above'), ('Q', 0.32, 'below'), ('R', 0.5, 'above'), ('S', 0.66, 'above')]))

# ---- s8 易：所有振動粒子相同的物理量
mc(SP, 1,
   r'一條弦上形成駐波。對弦上所有振動中的粒子（波節除外）來說，下列哪一個物理量都相同？',
   r'A stationary wave is formed on a string. For all vibrating particles on the string (nodes excluded), which of the following quantities is the same?',
   ('振動頻率', 'frequency of vibration'),
   [('振幅', 'amplitude'), ('最高速率', 'maximum speed'), ('某一刻的位移', 'displacement at a given instant')], 'D',
   r'所有粒子都以波源的頻率振動，頻率相同。振幅隨位置改變（波節為零、波腹最大），因此最高速率及某一刻的位移也不同。',
   r'All particles vibrate at the frequency of the source, so the frequency is the same. The amplitude varies with position (zero at nodes, maximum at antinodes), so the maximum speed and the displacement at a given instant also differ.')

# ---- s9 中：相距 λ/2
mc(SP, 2,
   r'在行進波中，相距一個波長的兩個粒子同相振動。在一列駐波中，兩個粒子相距 $\dfrac{\lambda}{2}$（$\lambda$ 為波長），兩者都不在波節上。這兩個粒子',
   r'In a travelling wave, two particles one wavelength apart vibrate in phase. In a stationary wave, two particles are $\dfrac{\lambda}{2}$ apart ($\lambda$ is the wavelength), and neither of them is at a node. The two particles',
   ('反相振動，振幅相同', 'vibrate in antiphase with the same amplitude.'),
   [('同相振動，振幅相同', 'vibrate in phase with the same amplitude.'),
    ('同相振動，振幅不一定相同', 'vibrate in phase, but their amplitudes may differ.'),
    ('反相振動，振幅不一定相同', 'vibrate in antiphase, but their amplitudes may differ.')], 'B',
   r'相鄰兩個波節相距 $\dfrac{\lambda}{2}$，所以相距 $\dfrac{\lambda}{2}$ 的兩點分別在相鄰兩段的對應位置：它們離各自段的波節距離相同，所以振幅相同；相鄰兩段反相，所以兩粒子反相振動。',
   r'Adjacent nodes are $\dfrac{\lambda}{2}$ apart, so two points $\dfrac{\lambda}{2}$ apart are at corresponding positions in adjacent segments: they are the same distance from the nodes of their segments, so their amplitudes are equal; adjacent segments are in antiphase, so the particles vibrate in antiphase.')

# ---- s10 中：2.0 s 內移動路程
A, f, t = 1.2, 15, 2.0
d = 4 * A * f * t / 100
mc(SP, 2,
   r'一條弦上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。在 %s s 內，波腹粒子共移動了多少路程？' % (f, sf(A, 2), sf(t, 2)),
   r'A stationary wave of frequency %d Hz is formed on a string. The amplitude of a particle at an antinode is %s cm. What is the total distance travelled by this particle in %s s?' % (f, sf(A, 2), sf(t, 2)),
   sf(d, 3) + ' m', [sf(d / 2, 2) + ' m', sf(d / 4, 2) + ' m', sf(2 * d, 3) + ' m'], 'A',
   r'一個周期內粒子移動 $4A=%s$ cm。%s s 內有 $%d\times%s=%d$ 個周期，路程 $=%d\times%s=%s$ cm $=%s$ m。B 以 $2A$ 計每個周期；C 以 $A$ 計；D 以 $8A$ 計。' % (sf(4 * A, 2), sf(t, 2), f, sf(t, 2), f * t, f * t, sf(4 * A, 2), sf(d * 100, 3), sf(d, 3)),
   r'In one period the particle travels $4A=%s$ cm. In %s s there are $%d\times%s=%d$ periods, so the distance $=%d\times%s=%s$ cm $=%s$ m. B uses $2A$ per period; C uses $A$; D uses $8A$.' % (sf(4 * A, 2), sf(t, 2), f, sf(t, 2), f * t, f * t, sf(4 * A, 2), sf(d * 100, 3), sf(d, 3)))

# ---- s11 中：每秒成直線次數
f = 30
mc(SP, 2,
   r'一條弦上形成頻率為 %d Hz 的駐波。每秒鐘弦成一直線多少次？' % f,
   r'A stationary wave of frequency %d Hz is formed on a string. How many times per second does the string become a straight line?' % f,
   str(2 * f), [str(f // 2), str(f), str(4 * f)], 'D',
   r'在一個周期內，弦由一個極端位置經直線到另一個極端位置，再經直線返回，即每個周期成直線 2 次。每秒 %d 個周期，共 $2\times%d=%d$ 次。B 只計每周期一次；A、C 計錯周期數。' % (f, f, 2 * f),
   r'In one period the string moves from one extreme through the straight-line position to the other extreme and back through the straight line again: 2 times per period. With %d periods per second, it is $2\times%d=%d$ times. B counts once per period; A and C count the periods wrongly.' % (f, f, 2 * f))

# ---- s12 中：圖，P 向上，Q、R 方向
mc(SP, 2,
   r'下圖顯示一條兩端固定的弦上的駐波在某一刻的形狀（實線），虛線是弦的兩個極端位置。此刻粒子 P 正向上運動。此刻粒子 Q 和 R 怎樣運動？',
   r'The figure shows the shape of a stationary wave on a string fixed at both ends at an instant (solid line). The dashed lines are the two extreme positions of the string. At this instant particle P is moving upwards. How are particles Q and R moving at this instant?',
   ('Q 向下，R 向上', 'Q downwards, R upwards'),
   [('Q 向上，R 向上', 'Q upwards, R upwards'), ('Q 向下，R 向下', 'Q downwards, R downwards'), ('Q 向上，R 向下', 'Q upwards, R downwards')], 'C',
   r'R 與 P 同在第一段，同相，所以 R 也向上。Q 在第二段，與 P 反相，所以 Q 向下。注意不可用行進波「看前一點」的方法判斷，駐波沒有傳播方向。',
   r'R is in the same segment as P, so it is in phase with P and also moves upwards. Q is in the 2nd segment, in antiphase with P, so Q moves downwards. The ‘look at the point ahead’ method for travelling waves cannot be used: a stationary wave has no direction of travel.',
   **figs(sw, 3, A=1.0, c=0.5, pts=[('P', 0.1, 'below'), ('R', 0.23, 'below'), ('Q', 0.52, 'above')], arrows=[(0.1, 1)]))


# ---- s13 中：P 的位移－時間線圖 → Q 的線圖
def fig_s13(L):
    b = PIC
    b += tgraph(L, 3.0, 0, [(1.0, 'cos', 'thick')], title='P')
    opts = [(0.5, 'cos'), (-0.5, 'cos'), (-1.0, 'cos'), (-0.5, 'sin')]
    for i, (a, k) in enumerate(opts):
        x0 = 0.9 + (i % 2) * 6.0
        y0 = -2.9 - (i // 2) * 2.5
        b += tgraph(L, x0, y0, [(a, k, 'thick'), (1.0, 'cos', 'gray!55,densely dotted')], w=3.4, title='%s' % 'ABCD'[i])
    return b + END


mc(SP, 2,
   r'一條弦上形成駐波。P 是第一段的波腹粒子，Q 是第二段的粒子，Q 的振幅是 P 的一半。下圖上方顯示 P 的位移－時間線圖（向上為正）。在 A 至 D 各圖中，點線是 P 的線圖（作參考）。哪一幅圖的實線顯示 Q 的位移－時間線圖？',
   r'A stationary wave is formed on a string. P is the particle at the antinode of the 1st segment and Q is a particle in the 2nd segment. The amplitude of Q is half that of P. The upper graph in the figure shows the displacement-time graph of P (upward positive). In each of graphs A to D, the dotted curve is the graph of P for reference. In which graph does the solid curve show the displacement-time graph of Q?',
   'B', ['A', 'C', 'D'], 'B',
   r'Q 在相鄰的一段，與 P 反相：P 在正的最大位移時，Q 在負的最大位移，兩者同時經過平衡位置，所以線圖上下倒轉；Q 的振幅是 P 的一半。A 同相；C 振幅錯；D 與 P 相差四分之一周期（駐波中不會出現）。',
   r'Q is in the adjacent segment, so it is in antiphase with P: when P is at its positive maximum, Q is at its negative maximum, and both pass through equilibrium together. So the graph is inverted, with half the amplitude. A is in phase; C has the wrong amplitude; D is a quarter period out of step with P, which does not happen in a stationary wave.',
   **figs(fig_s13))

# ---- s14 中：判斷駐波與行進波
mc(SP, 2,
   r'下列哪些有關駐波與行進波的陳述是正確的？\\(1) 在行進波中，相鄰粒子的相位不同；在駐波中，相鄰兩個波節之間的粒子相位相同。\\(2) 行進波及駐波都把能量沿介質由一處傳到另一處。\\(3) 在駐波中，粒子的振幅隨位置而改變。',
   r'Which of the following statements about stationary waves and travelling waves are correct?\\(1) In a travelling wave, neighbouring particles have different phases; in a stationary wave, particles between two adjacent nodes have the same phase.\\(2) Both travelling waves and stationary waves transfer energy from one place to another along the medium.\\(3) In a stationary wave, the amplitude of the particles varies with position.',
   st('13'), [st('12'), st('23'), st('123')], 'C',
   r'(1)、(3) 正確。(2) 錯：駐波的能量被困在各段之內，波節不振動，沒有能量經過波節傳遞；只有行進波把能量由一處傳到另一處。',
   r'(1) and (3) are correct. (2) is wrong: the energy of a stationary wave is trapped within the segments; the nodes do not vibrate and no energy is transferred past them. Only travelling waves transfer energy from one place to another.')

# ---- s15 中：t = T/2 時 Q 的位移
mc(SP, 2,
   r'一條弦上形成周期為 $T$ 的駐波。P 是第一段的波腹粒子，Q 是第二段的粒子，Q 的振幅為 $a$。在 $t=0$ 時，P 在正的最大位移（向上為正）。在 $t=\dfrac{T}{2}$ 時，Q 的位移是多少？',
   r'A stationary wave of period $T$ is formed on a string. P is the particle at the antinode of the 1st segment and Q is a particle in the 2nd segment with amplitude $a$. At $t=0$, P is at its positive maximum displacement (upward positive). What is the displacement of Q at $t=\dfrac{T}{2}$?',
   '$+a$', ['$-a$', '$0$', '$+2a$'], 'A',
   r'Q 與 P 反相，所以 $t=0$ 時 Q 在 $-a$。半個周期後，Q 到達另一個極端位置，即 $+a$。B 是 $t=0$ 時的位移；C 是 $t=\dfrac{T}{4}$ 時的位移；Q 的振幅只是 $a$，不可能是 $2a$。',
   r'Q is in antiphase with P, so at $t=0$, Q is at $-a$. Half a period later Q reaches its other extreme, $+a$. B is the displacement at $t=0$; C is that at $t=\dfrac{T}{4}$; the amplitude of Q is only $a$, so $2a$ is impossible.')

# ---- s16 中：何時 P 在最高點
mc(SP, 2,
   r'一條弦上形成周期為 $T$ 的駐波。在 $t=0$ 時，弦剛好成一直線，此時波腹粒子 P 正向上運動。在下列哪些時刻，P 在它的最高位置？\\(1) $t=\dfrac{T}{4}$\\(2) $t=\dfrac{3T}{4}$\\(3) $t=\dfrac{5T}{4}$',
   r'A stationary wave of period $T$ is formed on a string. At $t=0$, the string is just a straight line and particle P at an antinode is moving upwards. At which of the following times is P at its highest position?\\(1) $t=\dfrac{T}{4}$\\(2) $t=\dfrac{3T}{4}$\\(3) $t=\dfrac{5T}{4}$',
   st('13'), [st('1'), st('12'), st('123')], 'D',
   r'P 由平衡位置向上，經 $\dfrac{T}{4}$ 到達最高點；之後每隔一個周期 $T$ 再到最高點，即 $\dfrac{T}{4}$、$\dfrac{5T}{4}$……。在 $\dfrac{3T}{4}$ 時 P 在最低點。',
   r'P moves up from the equilibrium position and reaches its highest point after $\dfrac{T}{4}$; it returns to the highest point every period $T$, i.e. at $\dfrac{T}{4}$, $\dfrac{5T}{4}$, … At $\dfrac{3T}{4}$, P is at its lowest point.')

# ---- s17 中：由第一次成直線的時間求頻率
t1 = 0.050
f = 1 / (4 * t1)
mc(SP, 2,
   r'在 $t=0$ 時，一條繩上的駐波在最大位移的位置。在 $t=%s$ s 時，繩第一次成一直線。駐波的頻率是多少？' % sf(t1, 2),
   r'At $t=0$, a stationary wave on a rope is at its position of maximum displacement. At $t=%s$ s, the rope becomes a straight line for the first time. What is the frequency of the stationary wave?' % sf(t1, 2),
   sf(f, 2) + ' Hz', [sf(1 / t1, 2) + ' Hz', sf(1 / (2 * t1), 2) + ' Hz', sf(1 / (8 * t1), 2) + ' Hz'], 'B',
   r'由最大位移到成一直線需時 $\dfrac{T}{4}$：$T=4\times%s=%s$ s，$f=\dfrac{1}{T}=%s$ Hz。A 把 %s s 當作周期；C 當作半個周期；D 當作八分之一周期。' % (sf(t1, 2), sf(4 * t1, 2), sf(f, 2), sf(t1, 2)),
   r'From maximum displacement to a straight line takes $\dfrac{T}{4}$: $T=4\times%s=%s$ s, $f=\dfrac{1}{T}=%s$ Hz. A takes %s s as the period; C as half a period; D as one-eighth of a period.' % (sf(t1, 2), sf(4 * t1, 2), sf(f, 2), sf(t1, 2)))

# ---- s18 中：實線這一刻、虛線稍後 → 哪一粒子向下
mc(SP, 2,
   r'下圖顯示一條兩端固定的弦上的駐波。實線是弦在這一刻的形狀，虛線是弦在稍後的形狀。P、Q、R 和 S 是弦上的粒子。此刻哪一個粒子正向下運動？',
   r'The figure shows a stationary wave on a string fixed at both ends. The solid line is the shape of the string at this instant and the dashed line is its shape a moment later. P, Q, R and S are particles on the string. Which particle is moving downwards at this instant?',
   'S', ['P', 'Q', 'R'], 'D',
   r'比較兩條線：在第一及第三段，弦的位移為正並且變小，所以這兩段的粒子向下運動。S 在第三段，向下。P 在第二段、Q 在第四段，位移為負並且變小（向平衡位置靠近），所以向上。R 在波節，靜止。',
   r'Compare the two lines: in the 1st and 3rd segments the displacement is positive and decreasing, so particles there move downwards. S is in the 3rd segment, so it moves down. P (2nd segment) and Q (4th segment) have negative displacements that are getting smaller, so they move up. R is at a node and stays at rest.',
   **figs(sw, 4, A=0.9, c=0.85, env=False, later=0.35, pts=[('P', 0.34, 'below'), ('Q', 0.86, 'below'), ('R', 0.5, 'above left'), ('S', 0.6, 'above')]))

# ---- s19 中：判斷題（同時經過平衡位置等）
mc(SP, 2,
   r'一條弦上形成駐波。下列哪些陳述是正確的？\\(1) 所有振動中的粒子同時經過平衡位置。\\(2) 靠近波節的粒子的最高速率比波腹粒子的小。\\(3) 相鄰兩段的粒子在不同時刻到達最大位移。',
   r'A stationary wave is formed on a string. Which of the following statements are correct?\\(1) All vibrating particles pass through their equilibrium positions at the same time.\\(2) A particle near a node has a smaller maximum speed than a particle at an antinode.\\(3) Particles in adjacent segments reach their maximum displacements at different times.',
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'(1) 正確：弦成一直線時所有粒子都在平衡位置。(2) 正確：各粒子頻率相同，但靠近波節的粒子振幅較小，在相同時間內移動的距離較短，最高速率較小。(3) 錯：相鄰兩段反相，一段在最高點時另一段在最低點，所以它們同時到達最大位移，只是方向相反。',
   r'(1) is correct: when the string is straight all particles are at equilibrium. (2) is correct: all particles have the same frequency, but a particle near a node has a smaller amplitude, so it covers less distance in the same time and its maximum speed is smaller. (3) is wrong: adjacent segments are in antiphase; when one is at its highest point the other is at its lowest, so they reach maximum displacement at the same time, in opposite directions.')

# ---- s20 中：振幅表 → 波的種類及波長
xs = [0, 10, 20, 30, 40, 50, 60, 70, 80]
lam20 = 80  # cm
amps = [3.0 * abs(math.sin(2 * math.pi * x / lam20)) for x in xs]
mc(SP, 2,
   r'一名學生量度一條繩上不同位置的粒子的振幅，結果如下表所示（位置由繩的一端量起）。這列波是哪種波？它的波長是多少？',
   r'A student measures the amplitudes of the particles at different positions along a rope. The results are shown in the table (positions measured from one end of the rope). What type of wave is this and what is its wavelength?',
   ('駐波，0.80 m', 'stationary wave, 0.80 m'),
   [('駐波，0.40 m', 'stationary wave, 0.40 m'), ('行進波，0.80 m', 'travelling wave, 0.80 m'), ('行進波，0.40 m', 'travelling wave, 0.40 m')], 'A',
   r'振幅隨位置改變，並在 0、40 cm、80 cm 處為零（波節），所以是駐波（行進波各點振幅相同）。相鄰波節相距 40 cm $=\dfrac{\lambda}{2}$，所以 $\lambda=80$ cm $=0.80$ m。B 把相鄰波節的距離當作波長。',
   r'The amplitude varies with position and is zero at 0, 40 cm and 80 cm (nodes), so it is a stationary wave (all points of a travelling wave have the same amplitude). Adjacent nodes are 40 cm $=\dfrac{\lambda}{2}$ apart, so $\lambda=80$ cm $=0.80$ m. B takes the node-to-node distance as the wavelength.',
   fig_zh=table([('位置 / cm', [str(x) for x in xs]), ('振幅 / mm', [sf(a, 2) if a > 1e-9 else '0' for a in amps])], cw=0.95, hw=2.3),
   fig_en=table([('position / cm', [str(x) for x in xs]), ('amplitude / mm', [sf(a, 2) if a > 1e-9 else '0' for a in amps])], cw=0.95, hw=2.7))
assert sf(amps[1], 2) == '2.1' and sf(amps[2], 2) == '3.0'


# ---- s21 中：X、Y 線圖 → 位置
def fig_s21(L):
    b = PIC
    b += tgraph(L, 0.6, 0, [(1.0, 'cos', 'thick')], title='X', w=5.0)
    b += tgraph(L, 0.6, -2.7, [(-0.6, 'cos', 'thick')], title='Y', w=5.0)
    return b + END


mc(SP, 2,
   r'一條弦上形成駐波。下圖顯示弦上兩個粒子 X 和 Y 的位移－時間線圖（同一時間軸、同一位移標度）。下列哪一項最能描述 X 和 Y 的位置？',
   r'A stationary wave is formed on a string. The figure shows the displacement-time graphs of two particles X and Y on the string (same time axis and same displacement scale). Which of the following best describes the positions of X and Y?',
   ('X 和 Y 分別在相鄰的兩段', 'X and Y are in adjacent segments.'),
   [('X 和 Y 在同一段', 'X and Y are in the same segment.'),
    ('X 在波腹，Y 在波節', 'X is at an antinode and Y is at a node.'),
    ('X 和 Y 相距一個波長', 'X and Y are one wavelength apart.')], 'C',
   r'兩條線圖頻率相同而上下倒轉，即 X 和 Y 反相振動，所以它們在相鄰的兩段（或相隔奇數段）。同一段的粒子同相；Y 有振動，不在波節；相距一個波長的兩點相隔兩段，同相。',
   r'The two graphs have the same frequency but are inverted, so X and Y vibrate in antiphase: they are in adjacent segments (or an odd number of segments apart). Particles in the same segment are in phase; Y vibrates, so it is not at a node; points one wavelength apart are two segments apart and are in phase.',
   **figs(fig_s21))

# ---- s22 難：相距 0.75λ，駐波 vs 行進波
mc(SP, 3,
   r'粒子 X 與最近的波節相距 $\dfrac{\lambda}{8}$，粒子 Y 在 X 的右方，兩者相距 $\dfrac{3\lambda}{4}$（$\lambda$ 為波長）。若 X 和 Y 位於一列駐波上，它們的相位關係是怎樣的？若它們位於一列行進波上，相位關係又是怎樣的？（駐波中 X 在最近的波節的右方。）',
   r'Particle X is $\dfrac{\lambda}{8}$ from the nearest node, and particle Y is to the right of X at a distance of $\dfrac{3\lambda}{4}$ from X ($\lambda$ is the wavelength). If X and Y are on a stationary wave, what is their phase relationship? What if they are on a travelling wave? (For the stationary wave, X is to the right of its nearest node.)',
   ('駐波：反相；行進波：既非同相，亦非反相', 'stationary: antiphase; travelling: neither in phase nor in antiphase'),
   [('駐波：同相；行進波：反相', 'stationary: in phase; travelling: antiphase'),
    ('駐波：反相；行進波：反相', 'stationary: antiphase; travelling: antiphase'),
    ('駐波：既非同相，亦非反相；行進波：既非同相，亦非反相', 'stationary: neither; travelling: neither')], 'B',
   r'駐波：設該波節在 0，X 在 $\dfrac{\lambda}{8}$（第一段，0 至 $\dfrac{\lambda}{2}$），Y 在 $\dfrac{\lambda}{8}+\dfrac{3\lambda}{4}=\dfrac{7\lambda}{8}$（第二段，$\dfrac{\lambda}{2}$ 至 $\lambda$），相鄰段反相。駐波中的粒子只有同相或反相兩種情況。行進波：相距 $\dfrac{3\lambda}{4}$ 的兩點相差四分之三個周期，既非同相，亦非反相。',
   r'Stationary wave: put the node at 0; X is at $\dfrac{\lambda}{8}$ (1st segment, 0 to $\dfrac{\lambda}{2}$) and Y is at $\dfrac{\lambda}{8}+\dfrac{3\lambda}{4}=\dfrac{7\lambda}{8}$ (2nd segment, $\dfrac{\lambda}{2}$ to $\lambda$). Adjacent segments are in antiphase. In a stationary wave, particles are only ever in phase or in antiphase. Travelling wave: points $\dfrac{3\lambda}{4}$ apart are three-quarters of a cycle out of step, neither in phase nor in antiphase.')
assert phase(1 / 8, 7 / 8, 0.5) == 'anti'

# ---- s23 難：同一段位移成比例
aX, aY, yX = 4.0, 2.0, 3.0
yY = yX * aY / aX
mc(SP, 3,
   r'一條弦上形成駐波。粒子 X 在波腹，振幅為 %s mm；粒子 Y 與 X 在同一段，振幅為 %s mm。在某一刻，X 的位移為 $+%s$ mm。此刻 Y 的位移是多少？' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
   r'A stationary wave is formed on a string. Particle X is at an antinode with amplitude %s mm; particle Y is in the same segment as X with amplitude %s mm. At a certain instant, the displacement of X is $+%s$ mm. What is the displacement of Y at this instant?' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
   '$+%s$ mm' % sf(yY, 2), ['$+%s$ mm' % sf(yX, 2), '$-%s$ mm' % sf(yY, 2), '$+%s$ mm' % sf(aY, 2)], 'A',
   r'同一段的粒子同相：它們同時到達最大位移、同時經過平衡位置，所以任何時刻的位移與振幅成正比。X 的位移是其振幅的 $\dfrac{%s}{%s}$，所以 Y 的位移 $=+%s\times\dfrac{%s}{%s}=+%s$ mm。B 以為位移相同；C 以為反相；D 以為 Y 此刻在最大位移。' % (sf(yX, 2), sf(aX, 2), sf(aY, 2), sf(yX, 2), sf(aX, 2), sf(yY, 2)),
   r'Particles in the same segment are in phase: they reach maximum displacement and pass through equilibrium together, so at any instant their displacements are proportional to their amplitudes. X is at $\dfrac{%s}{%s}$ of its amplitude, so Y is at $+%s\times\dfrac{%s}{%s}=+%s$ mm. B assumes equal displacements; C assumes antiphase; D assumes Y is at its maximum.' % (sf(yX, 2), sf(aX, 2), sf(aY, 2), sf(yX, 2), sf(aX, 2), sf(yY, 2)))

# ---- s24 難：相鄰段，位移及方向（由非波腹粒子求波腹粒子）
aX, aY, yX = 2.0, 5.0, -1.6
yY = -yX * aY / aX
assert abs(yY - 4.0) < 1e-9
mc(SP, 3,
   r'一條弦上形成駐波。粒子 X 的振幅為 %s mm；粒子 Y 在與 X 相鄰的一段的波腹，振幅為 %s mm。在某一刻，X 的位移為 $%s$ mm，並正向下運動（向上為正）。此刻 Y 的位移及運動方向是怎樣的？' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
   r'A stationary wave is formed on a string. Particle X has amplitude %s mm; particle Y is at the antinode of the segment adjacent to X, with amplitude %s mm. At a certain instant, X has displacement $%s$ mm and is moving downwards (upward positive). What are the displacement and the direction of motion of Y at this instant?' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
   ('$+%s$ mm，向上' % sf(yY, 2), '$+%s$ mm, upwards' % sf(yY, 2)),
   [('$+%s$ mm，向下' % sf(yY, 2), '$+%s$ mm, downwards' % sf(yY, 2)),
    ('$%s$ mm，向下' % sf(-yY, 2), '$%s$ mm, downwards' % sf(-yY, 2)),
    ('$+%s$ mm，向上' % sf(-yX, 2), '$+%s$ mm, upwards' % sf(-yX, 2))], 'B',
   r'相鄰兩段反相：Y 的位移與 X 的符號相反、方向相反，大小與振幅成正比：$y_Y=-(%s)\times\dfrac{%s}{%s}=+%s$ mm，Y 向上運動。A 方向錯；C 以為同相；D 以為大小與 X 相同。' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)),
   r'Adjacent segments are in antiphase: Y has the opposite sign of displacement and moves in the opposite direction, with size proportional to its amplitude: $y_Y=-(%s)\times\dfrac{%s}{%s}=+%s$ mm, moving upwards. A has the wrong direction; C assumes in phase; D assumes the same size as X.' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)))

# ---- s25 難：第 1、4、5 段
mc(SP, 3,
   r'一條兩端固定的弦上形成有 5 個波腹的駐波。粒子 P 在第一段，Q 在第四段，R 在第五段（由左數起），三者都不在波節上。下列哪些陳述必定正確？\\(1) P 與 R 同相振動。\\(2) P 與 Q 反相振動。\\(3) Q 與 R 同時到達各自的最大位移。',
   r'A stationary wave with 5 antinodes is formed on a string fixed at both ends. Particle P is in the 1st segment, Q in the 4th and R in the 5th (counting from the left). None of them is at a node. Which of the following statements must be correct?\\(1) P and R vibrate in phase.\\(2) P and Q vibrate in antiphase.\\(3) Q and R reach their maximum displacements at the same time.',
   st('123'), [st('12'), st('13'), st('2')], 'C',
   r'第一與第五段相隔 4 段（偶數），同相，(1) 正確；第一與第四段相隔 3 段（奇數），反相，(2) 正確。(3) 正確：Q 與 R 反相，Q 在最高點時 R 在最低點，兩者同時到達最大位移（駐波上所有粒子都同時到達最大位移）。',
   r'The 1st and 5th segments are 4 segments apart (even), so they are in phase: (1) is correct. The 1st and 4th are 3 apart (odd), so antiphase: (2) is correct. (3) is correct: Q and R are in antiphase; when Q is at its highest R is at its lowest, so they reach maximum displacement at the same time (all particles of a stationary wave do).')

# ---- s26 難：t=0 及 t=T/2 的快照
mc(SP, 3,
   r'一列波在一條繩上傳播或振動，周期為 $T$。一名學生拍下繩在 $t=0$ 及 $t=\dfrac{T}{2}$ 時的形狀，發現兩張相片中繩的形狀都是正弦曲線，而且兩者剛好上下倒轉（以平衡位置為軸反轉），兩次繩都不是一直線。由這兩張相片，可以得出甚麼結論？',
   r'A wave of period $T$ is on a rope. A student photographs the rope at $t=0$ and at $t=\dfrac{T}{2}$, and finds that the rope has a sinusoidal shape in both photos, the two shapes being exactly inverted (flipped about the equilibrium position); the rope is not a straight line in either photo. What can be concluded from these two photographs?',
   ('這列波可能是行進波，也可能是駐波', 'The wave may be either a travelling wave or a stationary wave.'),
   [('這列波一定是駐波', 'The wave must be a stationary wave.'),
    ('這列波一定是行進波', 'The wave must be a travelling wave.'),
    ('這列波既不是行進波，也不是駐波', 'The wave is neither a travelling wave nor a stationary wave.')], 'D',
   r'駐波經過半個周期後，每個粒子到達另一個極端，形狀上下倒轉。行進波經過半個周期後向前移了 $\dfrac{\lambda}{2}$，正弦形的波移動半個波長後，形狀亦剛好上下倒轉。兩種情況都符合，所以不能判斷。要判斷，可比較相隔 $\dfrac{T}{4}$ 的相片：駐波的波節位置不變，各點位移只按比例改變（可能成一直線）；行進波則整個波形向前移了 $\dfrac{\lambda}{4}$。',
   r'After half a period every particle of a stationary wave is at its other extreme, so the shape is inverted. A travelling wave moves forward by $\dfrac{\lambda}{2}$ in half a period, and a sinusoidal wave shifted by half a wavelength is also exactly inverted. Both fit, so we cannot tell. Photos $\dfrac{T}{4}$ apart would decide: the nodes of a stationary wave stay in place and the displacements only change in proportion (possibly to a straight line), while the whole waveform of a travelling wave shifts forward by $\dfrac{\lambda}{4}$.')

# ---- s27 中：成直線時速率比較
mc(SP, 2,
   r'一條弦上形成駐波。P 在波腹，Q 在波腹與波節之間，R 在波節。在弦成一直線的一刻，下列哪一項正確比較三個粒子的速率 $v_P$、$v_Q$ 和 $v_R$？',
   r'A stationary wave is formed on a string. P is at an antinode, Q is between the antinode and a node, and R is at a node. At the instant the string is a straight line, which of the following correctly compares the speeds $v_P$, $v_Q$ and $v_R$ of the three particles?',
   '$v_P>v_Q>v_R=0$', ['$v_P=v_Q=v_R=0$', '$v_P=v_Q>v_R=0$', '$v_R>v_Q>v_P$'], 'B',
   r'成直線時所有粒子都在平衡位置，各自的速率最大。頻率相同，振幅越大，最高速率越大：P 振幅最大，Q 次之，R 振幅為零，永遠靜止。A 把此刻誤當作最大位移的一刻；C 以為速率與振幅無關。',
   r'When the string is straight all particles are at equilibrium, moving at their maximum speeds. With the same frequency, a larger amplitude means a larger maximum speed: P has the largest amplitude, then Q; R has zero amplitude and is always at rest. A confuses this instant with maximum displacement; C assumes the speed does not depend on amplitude.')

# ---- s28 中：能量判斷
mc(SP, 2,
   r'下列哪些有關能量的陳述是正確的？\\(1) 弦上的駐波儲存能量於弦的各段之中。\\(2) 弦上駐波的能量不斷經過波節沿弦傳遞。\\(3) 行進波把能量由波源向外傳遞。',
   r'Which of the following statements about energy are correct?\\(1) A stationary wave on a string stores energy in the segments of the string.\\(2) The energy of a stationary wave on a string is continuously transferred along the string through the nodes.\\(3) A travelling wave transfers energy outwards from the source.',
   st('13'), [st('1'), st('3'), st('123')], 'A',
   r'(1)、(3) 正確。(2) 錯：波節永遠靜止，駐波沒有把能量經過波節傳遞；每段內的能量在動能與勢能之間轉換。',
   r'(1) and (3) are correct. (2) is wrong: nodes are always at rest and a stationary wave does not transfer energy through them; the energy in each segment changes between kinetic and potential energy.')

# ---- s29 易：由平衡位置到最高點的時間求頻率
t1 = 0.010
f = 1 / (4 * t1)
mc(SP, 1,
   r'一條弦上形成駐波。波腹粒子由平衡位置移到最高位置需時 %s s。駐波的頻率是多少？' % sf(t1, 2),
   r'A stationary wave is formed on a string. A particle at an antinode takes %s s to move from its equilibrium position to its highest position. What is the frequency of the stationary wave?' % sf(t1, 2),
   sf(f, 2) + ' Hz', [sf(1 / t1, 3) + ' Hz', sf(1 / (2 * t1), 2) + ' Hz', sf(f / 2, 3) + ' Hz'], 'C',
   r'由平衡位置到最高位置是四分之一個周期：$T=4\times%s=%s$ s，$f=\dfrac{1}{T}=%s$ Hz。A 把 %s s 當作周期；B 當作半個周期；D 當作八分之一周期。' % (sf(t1, 2), sf(4 * t1, 2), sf(f, 2), sf(t1, 2)),
   r'From equilibrium to the highest position is a quarter of a period: $T=4\times%s=%s$ s, $f=\dfrac{1}{T}=%s$ Hz. A takes %s s as the period; B as half a period; D as one-eighth of a period.' % (sf(t1, 2), sf(4 * t1, 2), sf(f, 2), sf(t1, 2)))

# ---- s30 易：方格圖讀振幅及相位
xY = (1 + math.asin(2 / 3) / math.pi) / 3
assert abs(0.9 * math.sin(3 * math.pi * xY) + 0.6) < 1e-9
mc(SP, 1,
   r'下圖顯示一條兩端固定的弦上的駐波，此時弦上所有粒子都在最大位移；虛線是弦的另一個極端位置。圖中每一小格的高度代表 1 cm。X 和 Y 是弦上的粒子。Y 的振幅是多少？Y 與 X 的相位關係是怎樣的？',
   r'The figure shows a stationary wave on a string fixed at both ends at an instant when all particles are at their maximum displacements; the dashed line is the other extreme position. The height of each small square represents 1 cm. X and Y are particles on the string. What is the amplitude of Y and what is its phase relationship with X?',
   ('2 cm，反相', '2 cm, antiphase'),
   [('2 cm，同相', '2 cm, in phase'), ('3 cm，反相', '3 cm, antiphase'), ('4 cm，反相', '4 cm, antiphase')], 'D',
   r'此刻所有粒子都在最大位移，所以 Y 的位移大小就是它的振幅：2 格 $=2$ cm。X 在第一段，Y 在第二段，相鄰兩段反相。B 是波腹的振幅；C 把最高點至最低點的距離當作振幅。',
   r'All particles are at maximum displacement, so the size of Y’s displacement equals its amplitude: 2 squares $=2$ cm. X is in the 1st segment and Y in the 2nd; adjacent segments are in antiphase. B is the antinode amplitude; C takes the distance between the highest and lowest positions as the amplitude.',
   **figs(sw, 3, W=8.1, A=0.9, grid=0.3, eq=False, pts=[('X', 1 / 6, 'above'), ('Y', xY, 'below left')]))


# ---- s31 中：振幅－位置線圖
def fig_s31(L):
    t = LB[L]
    b = PIC
    W, H = 3.6, 0.7
    fs = [lambda x: 0.75 * H,
          lambda x: H * abs(math.sin(2 * math.pi * x / W)),
          lambda x: H * math.sin(2 * math.pi * x / W),
          lambda x: H * abs(math.cos(2 * math.pi * x / W))]
    for i, f in enumerate(fs):
        x0 = 0.9 + (i % 2) * 6.4
        y0 = -(i // 2) * 2.4
        b += r'\begin{scope}[shift={(%.3f,%.3f)}]' % (x0, y0)
        b += r'\draw[-{Stealth[length=1.8mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (W + 0.3, t['pos'])
        b += r'\draw[-{Stealth[length=1.8mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt,font=\footnotesize] {%s};' % (-H - 0.15, H + 0.35, t['amp'])
        b += curve(f, 0, W, 'thick')
        b += r'\draw[gray,densely dotted] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, -H, W, H)
        b += r'\node[left,inner sep=3pt] at (-0.4,0) {%s};' % 'ABCD'[i]
        b += r'\end{scope}'
    return b + END


mc(SP, 2,
   r'一條兩端固定的弦上形成有 2 個波腹的駐波。下列哪一幅線圖最能顯示弦上粒子的振幅隨位置的變化？（橫軸由弦的一端畫至另一端，點線表示弦的另一端。）',
   r'A stationary wave with 2 antinodes is formed on a string fixed at both ends. Which graph best shows how the amplitude of the particles varies with position along the string? (The horizontal axis runs from one end of the string to the other; the dotted line marks the other end.)',
   'B', ['A', 'C', 'D'], 'B',
   r'兩端固定，是波節，振幅為零；中間還有一個波節；兩個波腹的振幅最大。振幅是大小，不會是負數。A 是行進波（各點振幅相同）；C 有負的振幅；D 兩端振幅最大，與兩端固定不符。',
   r'The fixed ends are nodes with zero amplitude; there is another node in the middle and two antinodes of maximum amplitude. Amplitude is a magnitude and cannot be negative. A describes a travelling wave (same amplitude everywhere); C has negative amplitudes; D has maximum amplitude at the fixed ends, which is impossible.',
   **figs(fig_s31))

# ---- s32 中：一個周期內瞬時靜止次數
mc(SP, 2,
   r'一條弦上形成周期為 $T$ 的駐波。在 $t=0$ 時，弦在最大位移的位置。在 $0<t\le T$ 期間，波腹粒子 P 瞬時靜止多少次？',
   r'A stationary wave of period $T$ is formed on a string. At $t=0$, the string is at its position of maximum displacement. During $0<t\le T$, how many times is particle P at an antinode momentarily at rest?',
   '2', ['1', '4', '0'], 'C',
   r'粒子在每個極端位置瞬時靜止。$t=0$ 時 P 在一個極端（不計在內），$t=\dfrac{T}{2}$ 時在另一個極端，$t=T$ 時回到原來的極端，所以共 2 次。B 把經過平衡位置也計算在內；D 以為波腹不停移動故從不靜止。',
   r'A particle is momentarily at rest at each extreme position. At $t=0$ P is at one extreme (not counted); it is at the other extreme at $t=\dfrac{T}{2}$ and back at the first at $t=T$: 2 times. B also counts passing through equilibrium; D assumes an antinode particle is never at rest.')

# ---- s33 難：弦 1.2 m，3 段，50 Hz，t = 0.010 s
Ls, n, f = 1.2, 3, 50
half = Ls / n
T = 1 / f
xP, xQ, t1 = 0.10, 0.70, 0.010
assert loop_of(xP, half) == 1 and loop_of(xQ, half) == 2 and abs(t1 / T - 0.5) < 1e-12
mc(SP, 3,
   r'一條長 %s m、兩端固定的弦以 %d Hz 振動，形成有 %d 個波腹的駐波。粒子 P 與左端相距 %s m，粒子 Q 與左端相距 %s m。在 $t=0$ 時，弦上所有粒子都在最大位移，P 在平衡位置上方。在 $t=%s$ s 時，下列哪一項正確描述 P 和 Q 的位置？' % (sf(Ls, 2), f, n, sf(xP, 2), sf(xQ, 2), sf(t1, 2)),
   r'A string of length %s m fixed at both ends vibrates at %d Hz, forming a stationary wave with %d antinodes. Particle P is %s m from the left end and particle Q is %s m from the left end. At $t=0$, all particles are at their maximum displacements, with P above the equilibrium position. At $t=%s$ s, which of the following correctly describes the positions of P and Q?' % (sf(Ls, 2), f, n, sf(xP, 2), sf(xQ, 2), sf(t1, 2)),
   ('P 在平衡位置下方，Q 在平衡位置上方', 'P below the equilibrium position, Q above it'),
   [('P 在平衡位置上方，Q 在平衡位置下方', 'P above the equilibrium position, Q below it'),
    ('P 和 Q 都在平衡位置', 'Both P and Q at the equilibrium position'),
    ('P 和 Q 都在平衡位置下方', 'Both P and Q below the equilibrium position')], 'D',
   r'相鄰波節相距 $\dfrac{%s}{%d}=%s$ m，P 在第一段（0 至 %s m），Q 在第二段（%s m 至 %s m），兩者反相：$t=0$ 時 P 在上方，Q 在下方。$T=\dfrac{1}{%d}=%s$ s，$%s$ s 即 $\dfrac{T}{2}$，兩者都到了另一個極端：P 在下方，Q 在上方。A 是 $t=0$（或 $t=T$）的情況；B 是 $t=\dfrac{T}{4}$ 的情況。' % (sf(Ls, 2), n, sf(half, 2), sf(half, 2), sf(half, 2), sf(2 * half, 2), f, sf(T, 2), sf(t1, 2)),
   r'Adjacent nodes are $\dfrac{%s}{%d}=%s$ m apart. P is in the 1st segment (0 to %s m) and Q in the 2nd (%s m to %s m), so they are in antiphase: at $t=0$ P is above and Q below. $T=\dfrac{1}{%d}=%s$ s, so $%s$ s is $\dfrac{T}{2}$ and both are at their other extremes: P below, Q above. A describes $t=0$ (or $t=T$); B describes $t=\dfrac{T}{4}$.' % (sf(Ls, 2), n, sf(half, 2), sf(half, 2), sf(half, 2), sf(2 * half, 2), f, sf(T, 2), sf(t1, 2)))

# =====================================================================
# MC：駐波的形成與計算（17 題）
# =====================================================================
# ---- t1 易：波腹振幅 → 每列波振幅
a = 8
mc(ST, 1,
   r'兩列相同的行進波沿一條繩向相反方向傳播，形成駐波。波腹粒子的振幅為 %d mm。每列行進波的振幅是多少？' % a,
   r'Two identical travelling waves travel in opposite directions along a rope and form a stationary wave. The amplitude of a particle at an antinode is %d mm. What is the amplitude of each travelling wave?' % a,
   '%d mm' % (a // 2), ['%d mm' % a, '%d mm' % (2 * a), '%d mm' % (a // 4)], 'A',
   r'在波腹，兩列波永遠同相相遇，發生建設性干涉，合成振幅是每列波振幅的兩倍：$2a=%d$ mm，$a=%d$ mm。B 把波腹的振幅當作每列波的振幅；C 誤乘以 2；D 誤除以 4。' % (a, a // 2),
   r'At an antinode the two waves always meet in phase and interfere constructively, so the resultant amplitude is twice that of each wave: $2a=%d$ mm, $a=%d$ mm. B takes the antinode amplitude as that of each wave; C wrongly multiplies by 2; D wrongly divides by 4.' % (a, a // 2))

# ---- t2 易：相鄰波節 → 波長
dn = 0.35
mc(ST, 1,
   r'一條繩上形成駐波，相鄰兩個波節相距 %s m。繩上波的波長是多少？' % sf(dn, 2),
   r'A stationary wave is formed on a rope. Two adjacent nodes are %s m apart. What is the wavelength of the wave on the rope?' % sf(dn, 2),
   sf(2 * dn, 2) + ' m', [sf(dn, 2) + ' m', sf(dn / 2, 3) + ' m', sf(4 * dn, 3) + ' m'], 'B',
   r'相鄰波節相距 $\dfrac{\lambda}{2}$：$\lambda=2\times%s=%s$ m。A 把相鄰波節的距離當作波長；C 當作 $2\lambda$；D 當作 $\dfrac{\lambda}{4}$。' % (sf(dn, 2), sf(2 * dn, 2)),
   r'Adjacent nodes are $\dfrac{\lambda}{2}$ apart: $\lambda=2\times%s=%s$ m. A takes the node-to-node distance as $\lambda$; C as $2\lambda$; D as $\dfrac{\lambda}{4}$.' % (sf(dn, 2), sf(2 * dn, 2)))

# ---- t3 易：波節至相鄰波腹 → 波長
d = 12
mc(ST, 1,
   r'在一條弦上的駐波中，一個波節與相鄰的波腹相距 %d cm。弦上波的波長是多少？' % d,
   r'In a stationary wave on a string, a node and the adjacent antinode are %d cm apart. What is the wavelength of the wave on the string?' % d,
   '%d cm' % (4 * d), ['%d cm' % (2 * d), '%d cm' % d, '%d cm' % (3 * d)], 'C',
   r'波節至相鄰波腹相距 $\dfrac{\lambda}{4}$：$\lambda=4\times%d=%d$ cm。A 以為相距 $\dfrac{\lambda}{2}$；B 以為相距 $\lambda$；D 誤乘以 3。' % (d, 4 * d),
   r'A node and the adjacent antinode are $\dfrac{\lambda}{4}$ apart: $\lambda=4\times%d=%d$ cm. A assumes $\dfrac{\lambda}{2}$; B assumes $\lambda$; D wrongly multiplies by 3.' % (d, 4 * d))

# ---- t4 易：圖，2.4 m 弦 3 段 → 波長
Ls, n = 2.4, 3
lam = 2 * Ls / n
mc(ST, 1,
   r'一條長 %s m 的弦兩端固定，弦上形成如下圖所示的駐波（實線及虛線是弦的兩個極端位置）。弦上波的波長是多少？' % sf(Ls, 2),
   r'A string of length %s m is fixed at both ends. A stationary wave is formed on it as shown (the solid and dashed lines are the two extreme positions). What is the wavelength of the wave on the string?' % sf(Ls, 2),
   sf(lam, 2) + ' m', [sf(Ls, 2) + ' m', sf(Ls / n, 2) + ' m', sf(2 * Ls, 2) + ' m'], 'D',
   r'弦上有 %d 段，每段長 $\dfrac{\lambda}{2}$：$%d\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m。B 把每段長度當作波長；A 把弦長當作波長；C 把它當作一段。' % (n, n, sf(Ls, 2), sf(lam, 2)),
   r'There are %d segments, each $\dfrac{\lambda}{2}$ long: $%d\times\dfrac{\lambda}{2}=%s$, so $\lambda=%s$ m. B takes one segment as $\lambda$; A takes the string length as $\lambda$; C treats the whole string as one segment.' % (n, n, sf(Ls, 2), sf(lam, 2)),
   **figs(sw, 3, dims=[(0, 8.0, -1.25, sf(Ls, 2) + ' m')]))

# ---- t5 易：4 個波腹 → 波節數目
mc(ST, 1,
   r'一條兩端固定的弦上形成有 6 個波腹的駐波。弦上共有多少個波節（包括兩端）？',
   r'A stationary wave with 6 antinodes is formed on a string fixed at both ends. How many nodes are there on the string (including the two ends)?',
   '7', ['6', '5', '12'], 'A',
   r'兩端都是波節，每兩個相鄰波節之間有一個波腹：6 個波腹需要 $6+1=7$ 個波節。B 以為波節數目等於波腹數目；C 漏計兩端的波節（$7-2=5$）；D 以為每個波腹兩旁各有兩個獨立的波節（$2\times6$），把相鄰兩段共用的波節重複計算。',
   r'Both ends are nodes and there is one antinode between each pair of adjacent nodes, so 6 antinodes need $6+1=7$ nodes. B assumes equal numbers of nodes and antinodes; C leaves out the two end nodes ($7-2=5$); D counts two separate nodes for every antinode ($2\times6$), double-counting the nodes shared by adjacent segments.')

# ---- t6 中：120 Hz，0.90 m，3 個波腹 → 波速
f, Ls, n = 120, 0.90, 3
lam = 2 * Ls / n
v = f * lam
mc(ST, 2,
   r'一條長 %s m 的弦，一端連接振動器，另一端固定在牆上。振動器的頻率為 %d Hz 時，弦上形成有 %d 個波腹的駐波。弦上波的速率是多少？' % (sf(Ls, 2), f, n),
   r'A string of length %s m has one end connected to a vibrator and the other end fixed to a wall. When the frequency of the vibrator is %d Hz, a stationary wave with %d antinodes is formed on the string. What is the speed of the wave on the string?' % (sf(Ls, 2), f, n),
   '%s %s' % (sf(v, 2), MS), ['%s %s' % (sf(f * Ls / n, 2), MS), '%s %s' % (sf(f * Ls, 3), MS), '%s %s' % (sf(f * 2 * Ls, 3), MS)], 'B',
   r'$%d\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m；$v=f\lambda=%d\times%s=%s$ %s。A 以 $\lambda=%s$ m（一段長度）計；C 以弦長作波長；D 以兩倍弦長作波長。' % (n, sf(Ls, 2), sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS, sf(Ls / n, 2)),
   r'$%d\times\dfrac{\lambda}{2}=%s$, $\lambda=%s$ m; $v=f\lambda=%d\times%s=%s$ %s. A uses $\lambda=%s$ m (one segment); C uses the string length as $\lambda$; D uses twice the string length.' % (n, sf(Ls, 2), sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS, sf(Ls / n, 2)))

# ---- t7 中：L 1.4 m，v 56 → 4 個波腹的頻率
Ls, v, n = 1.4, 56, 4
f = n * v / (2 * Ls)
mc(ST, 2,
   r'一條長 %s m 的弦兩端固定，弦上波的速率為 %d %s。要在弦上形成有 %d 個波腹的駐波，振動頻率應是多少？' % (sf(Ls, 2), v, MS, n),
   r'A string of length %s m is fixed at both ends. The speed of waves on the string is %d %s. At what frequency should the string vibrate to form a stationary wave with %d antinodes?' % (sf(Ls, 2), v, MS, n),
   '%s Hz' % sf(f, 2), ['%s Hz' % sf(f / 2, 2), '%s Hz' % sf(f / 4, 2), '%s Hz' % sf(2 * f, 3)], 'C',
   r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m，$f=\dfrac{v}{\lambda}=\dfrac{%d}{%s}=%s$ Hz。A 以 $\lambda=%s$ m（正確值的兩倍）計；B 是只有一個波腹時的頻率；D 以 $\lambda=\dfrac{L}{4}$ 計。' % (sf(Ls, 2), n, sf(2 * Ls / n, 2), v, sf(2 * Ls / n, 2), sf(f, 2), sf(4 * Ls / n, 2)),
   r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m, $f=\dfrac{v}{\lambda}=\dfrac{%d}{%s}=%s$ Hz. A uses $\lambda=%s$ m (double the correct value); B is the frequency for one antinode; D uses $\lambda=\dfrac{L}{4}$.' % (sf(Ls, 2), n, sf(2 * Ls / n, 2), v, sf(2 * Ls / n, 2), sf(f, 2), sf(4 * Ls / n, 2)))

# ---- t8 中：5 個波腹 150 Hz，調低頻率 → 下一個圖樣
f5 = 200
f1 = f5 / 5
mc(ST, 2,
   r'一條弦的一端連接振動器，另一端固定在支架上。振動器的頻率為 %d Hz 時，弦上形成有 5 個波腹的駐波。弦的張力保持不變，把頻率逐漸調低，直至弦上再次出現駐波。此時的頻率及波腹數目是多少？' % f5,
   r'One end of a string is connected to a vibrator and the other end is fixed to a stand. When the vibrator frequency is %d Hz, a stationary wave with 5 antinodes is formed. Keeping the tension unchanged, the frequency is gradually lowered until a stationary wave appears again. What are the frequency and the number of antinodes at this moment?' % f5,
   ('%d Hz，4 個波腹' % (4 * f1), '%d Hz, 4 antinodes' % (4 * f1)),
   [('%d Hz，6 個波腹' % (4 * f1), '%d Hz, 6 antinodes' % (4 * f1)), ('%d Hz，6 個波腹' % (6 * f1), '%d Hz, 6 antinodes' % (6 * f1)),
    ('%d Hz，1 個波腹' % f1, '%d Hz, 1 antinode' % f1)], 'D',
   r'波速不變，頻率與波腹數目成正比：$f_1=\dfrac{%d}{5}=%d$ Hz。頻率調低後，下一個駐波有 4 個波腹，頻率 $=4\times%d=%d$ Hz。頻率越低，波長越長，波腹越少，所以不會是 6 個。B 是調高頻率時的下一個圖樣；C 是最低頻率，中間還會先出現 4、3、2 個波腹的圖樣。' % (f5, f1, f1, 4 * f1),
   r'With the wave speed unchanged, frequency is proportional to the number of antinodes: $f_1=\dfrac{%d}{5}=%d$ Hz. Lowering the frequency, the next pattern has 4 antinodes at $4\times%d=%d$ Hz. A lower frequency gives a longer wavelength and fewer antinodes, so 6 is impossible. B is the next pattern when raising the frequency; C is the lowest frequency, but the 4-, 3- and 2-antinode patterns come first.' % (f5, f1, f1, 4 * f1))

# ---- t9 中：波速變 1.5 倍
n0, k = 6, 1.5
n1 = n0 / k
assert n1 == 4
mc(ST, 2,
   r'一條兩端固定的弦以某固定頻率振動，形成有 %d 個波腹的駐波。把這條弦換成另一條長度相同的弦，弦上波的速率是原來的 1.5 倍，振動頻率不變。新的弦上會形成有多少個波腹的駐波？' % n0,
   r'A string fixed at both ends vibrates at a fixed frequency, forming a stationary wave with %d antinodes. The string is replaced by another string of the same length on which the wave speed is 1.5 times the original. The frequency is unchanged. How many antinodes will the stationary wave on the new string have?' % n0,
   '4', ['9', '6', '3'], 'A',
   r'$f$ 不變，$v$ 變為 1.5 倍，所以 $\lambda=\dfrac{v}{f}$ 變為 1.5 倍，每段 $\dfrac{\lambda}{2}$ 亦變為 1.5 倍。弦長不變，段數 $=\dfrac{%d}{1.5}=4$。B 乘以 1.5；C 以為段數不變；D 除以 2。' % n0,
   r'$f$ is unchanged and $v$ becomes 1.5 times, so $\lambda=\dfrac{v}{f}$ and each segment $\dfrac{\lambda}{2}$ become 1.5 times longer. The length is unchanged, so the number of segments $=\dfrac{%d}{1.5}=4$. B multiplies by 1.5; C assumes no change; D halves it.' % n0)

# ---- t10 中：相繼頻率 90、120 Hz
fa, fb = 90, 120
f1 = fb - fa
mc(ST, 2,
   r'一條兩端固定的弦，由低至高調較振動頻率。在 %d Hz 及 %d Hz 時相繼出現駐波，兩者之間沒有其他駐波。這條弦能形成駐波的最低頻率是多少？在 %d Hz 時，駐波有多少個波腹？' % (fa, fb, fb),
   r'The vibration frequency of a string fixed at both ends is raised gradually. Stationary waves appear at %d Hz and %d Hz in succession, with no other stationary wave in between. What is the lowest frequency at which a stationary wave can form on this string? How many antinodes does the stationary wave at %d Hz have?' % (fa, fb, fb),
   ('%d Hz，%d 個' % (f1, fb // f1), '%d Hz, %d' % (f1, fb // f1)),
   [('%d Hz，%d 個' % (f1, fa // f1), '%d Hz, %d' % (f1, fa // f1)), ('%s Hz，%d 個' % (sf(f1 / 2, 3), fb * 2 // f1), '%s Hz, %d' % (sf(f1 / 2, 3), fb * 2 // f1)),
    ('%d Hz，2 個' % (fb // 2), '%d Hz, 2' % (fb // 2))], 'B',
   r'能形成駐波的頻率是最低頻率 $f_1$ 的整數倍，相繼兩個頻率相差 $f_1$：$f_1=%d-%d=%d$ Hz。$%d=%d\times%d$，所以有 %d 個波腹。A 是 %d Hz 時的波腹數目；D 誤以為 %d Hz 只是最低頻率的兩倍。' % (fb, fa, f1, fb, fb // f1, f1, fb // f1, fa, fb),
   r'Stationary waves occur at whole-number multiples of the lowest frequency $f_1$, so successive frequencies differ by $f_1$: $f_1=%d-%d=%d$ Hz. $%d=%d\times%d$, so there are %d antinodes. A gives the number at %d Hz; D wrongly takes %d Hz as just twice the lowest frequency.' % (fb, fa, f1, fb, fb // f1, f1, fb // f1, fa, fb))

# ---- t11 中：第 1 至第 6 個波節 1.50 m，40 Hz
d16, f = 1.50, 40
half = d16 / 5
v = f * 2 * half
mc(ST, 2,
   r'一條繩上形成駐波，振動器的頻率為 %d Hz。由一端數起，第 1 個波節與第 6 個波節相距 %s m。繩上波的速率是多少？' % (f, sf(d16, 3)),
   r'A stationary wave is formed on a rope by a vibrator of frequency %d Hz. Counting from one end, the 1st node and the 6th node are %s m apart. What is the speed of the wave on the rope?' % (f, sf(d16, 3)),
   '%s %s' % (sf(v, 2), MS), ['%s %s' % (sf(f * 2 * d16 / 6, 2), MS), '%s %s' % (sf(f * half, 2), MS), '%s %s' % (sf(f * d16, 2), MS)], 'C',
   r'第 1 至第 6 個波節之間有 5 段：$\dfrac{\lambda}{2}=\dfrac{%s}{5}=%s$ m，$\lambda=%s$ m，$v=f\lambda=%d\times%s=%s$ %s。A 誤當作 6 段；B 把 $\dfrac{\lambda}{2}$ 當作波長；D 把 %s m 當作波長。' % (sf(d16, 3), sf(half, 2), sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS, sf(d16, 3)),
   r'There are 5 segments between the 1st and 6th nodes: $\dfrac{\lambda}{2}=\dfrac{%s}{5}=%s$ m, $\lambda=%s$ m, $v=f\lambda=%d\times%s=%s$ %s. A counts 6 segments; B takes $\dfrac{\lambda}{2}$ as $\lambda$; D takes %s m as $\lambda$.' % (sf(d16, 3), sf(half, 2), sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS, sf(d16, 3)))
assert sf(v, 2) == '24'

# ---- t12 中：圖，振動器至滑輪 1.25 m，5 段，v 30
Ls, n, v = 1.25, 5, 30
lam = 2 * Ls / n
f = v / lam
mc(ST, 2,
   r'如下圖所示，一條弦的一端連接振動器，另一端跨過滑輪，由砝碼拉緊。振動器與滑輪之間的弦長 %s m，弦上波的速率為 %d %s。弦上形成圖示的駐波（實線及虛線是弦的兩個極端位置）。振動器的頻率是多少？' % (sf(Ls, 3), v, MS),
   r'As shown, one end of a string is connected to a vibrator and the other end passes over a pulley and is kept taut by a weight. The length of string between the vibrator and the pulley is %s m and the wave speed on the string is %d %s. The stationary wave shown is formed (the solid and dashed lines are the two extreme positions). What is the frequency of the vibrator?' % (sf(Ls, 3), v, MS),
   '%s Hz' % sf(f, 2), ['%s Hz' % sf(v / Ls, 2), '%s Hz' % sf(f / 2, 2), '%s Hz' % sf(v / (Ls / n), 3)], 'D',
   r'圖中有 %d 段：$\lambda=\dfrac{2\times%s}{%d}=%s$ m，$f=\dfrac{v}{\lambda}=\dfrac{%d}{%s}=%s$ Hz。A 以弦長作波長；B 把波長多乘了 2（以為每段長 $\dfrac{\lambda}{4}$）；C 把每段長度當作波長。' % (n, sf(Ls, 3), n, sf(lam, 2), v, sf(lam, 2), sf(f, 2)),
   r'There are %d segments: $\lambda=\dfrac{2\times%s}{%d}=%s$ m, $f=\dfrac{v}{\lambda}=\dfrac{%d}{%s}=%s$ Hz. A uses the string length as $\lambda$; B doubles the wavelength (taking each segment as $\dfrac{\lambda}{4}$); C takes one segment as $\lambda$.' % (n, sf(Ls, 3), n, sf(lam, 2), v, sf(lam, 2), sf(f, 2)),
   **figs(sw, 5, A=0.45, left='vib', right='pulley', dims=[(0, 8.0, 0.85, sf(Ls, 3) + ' m', 'above')]))
assert sf(f / 2, 2) != sf(v / Ls, 2)

# ---- t13 中：形成駐波的判斷
mc(ST, 2,
   r'一條弦的一端連接振動器，另一端固定在牆上，弦上形成駐波。下列哪些陳述是正確的？\\(1) 由牆反射的波與振動器發出的波頻率相同、波長相同。\\(2) 弦與牆連接的一點是波節。\\(3) 把振動器調至任何頻率，弦上都能形成駐波。',
   r'One end of a string is connected to a vibrator and the other end is fixed to a wall. A stationary wave is formed on the string. Which of the following statements are correct?\\(1) The wave reflected from the wall has the same frequency and wavelength as the wave sent out by the vibrator.\\(2) The point where the string is attached to the wall is a node.\\(3) A stationary wave can be formed on the string at any frequency of the vibrator.',
   st('12'), [st('1'), st('13'), st('123')], 'A',
   r'(1) 正確：反射不改變頻率，在同一條弦上波速相同，所以波長亦相同。(2) 正確：弦在牆上的一點被固定，不能移動，位移永遠為零，所以是波節。(3) 錯：兩端都是波節，弦長必須是 $\dfrac{\lambda}{2}$ 的整數倍，只有某些特定頻率才能形成駐波。',
   r'(1) is correct: reflection does not change the frequency and the wave speed on the same string is the same, so the wavelength is the same. (2) is correct: the string is fixed at the wall and cannot move there, so its displacement is always zero and it is a node. (3) is wrong: both ends are nodes, so the length must be a whole number of $\dfrac{\lambda}{2}$; only certain particular frequencies can form stationary waves.')

# ---- t14 中：f1 40 Hz，200 Hz，相鄰波腹距離
Ls, f1, f = 1.5, 40, 200
n = f // f1
lam = 2 * Ls / n
mc(ST, 2,
   r'一條長 %s m、兩端固定的弦能形成駐波的最低頻率為 %d Hz。當弦以 %d Hz 振動時，相鄰兩個波腹相距多少？' % (sf(Ls, 2), f1, f),
   r'The lowest frequency at which a stationary wave can form on a string of length %s m fixed at both ends is %d Hz. When the string vibrates at %d Hz, what is the distance between two adjacent antinodes?' % (sf(Ls, 2), f1, f),
   sf(lam / 2, 2) + ' m', [sf(lam / 4, 2) + ' m', sf(lam, 2) + ' m', sf(Ls / 4, 3) + ' m'], 'B',
   r'$\dfrac{%d}{%d}=%d$，所以弦上有 %d 段，每段 $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m，相鄰波腹相距 $\dfrac{\lambda}{2}=%s$ m。A 是波節至波腹的距離；C 是波長；D 誤以為有 4 段。' % (f, f1, n, n, sf(Ls, 2), n, sf(lam / 2, 2), sf(lam / 2, 2)),
   r'$\dfrac{%d}{%d}=%d$, so there are %d segments, each $\dfrac{\lambda}{2}=\dfrac{%s}{%d}=%s$ m. Adjacent antinodes are $\dfrac{\lambda}{2}=%s$ m apart. A is the node-to-antinode distance; C is the wavelength; D assumes 4 segments.' % (f, f1, n, n, sf(Ls, 2), n, sf(lam / 2, 2), sf(lam / 2, 2)))

# ---- t15 難：縮短 0.40 m，3 → 2 段
dL = 0.40
Ls = 3 * dL  # L/3 = (L - dL)/2 → L = 3 dL
assert abs(Ls / 3 - (Ls - dL) / 2) < 1e-12
mc(ST, 3,
   r'一條兩端固定的弦以某固定頻率振動時，形成有 3 個波腹的駐波。保持頻率及弦上的波速不變，把弦的振動部分縮短 %s m 後，弦上形成有 2 個波腹的駐波。弦原來的振動部分有多長？' % sf(dL, 2),
   r'A string fixed at both ends vibrates at a fixed frequency and forms a stationary wave with 3 antinodes. Keeping the frequency and the wave speed unchanged, the vibrating part of the string is shortened by %s m, and a stationary wave with 2 antinodes is then formed. What was the original length of the vibrating part?' % sf(dL, 2),
   sf(Ls, 2) + ' m', [sf(dL * 2, 2) + ' m', sf(dL * 1.5, 2) + ' m', sf(Ls * 2, 2) + ' m'], 'C',
   r'頻率及波速不變，所以 $\dfrac{\lambda}{2}$ 不變：$\dfrac{L}{3}=\dfrac{L-%s}{2}$，$2L=3L-%s$，$L=%s$ m（每段 %s m，正好少了一段）。A 是縮短後的長度；B 以為縮短的長度是半段；D 多乘了 2。' % (sf(dL, 2), sf(3 * dL, 2), sf(Ls, 2), sf(dL, 2)),
   r'The frequency and wave speed are unchanged, so $\dfrac{\lambda}{2}$ is unchanged: $\dfrac{L}{3}=\dfrac{L-%s}{2}$, $2L=3L-%s$, $L=%s$ m (each segment is %s m, so exactly one segment is removed). A is the new length; B assumes half a segment was removed; D is doubled.' % (sf(dL, 2), sf(3 * dL, 2), sf(Ls, 2), sf(dL, 2)))

# ---- t16 難：f → n 段，f+20 → n+1 段，L 0.90 → v
Ls, df = 0.85, 30
v = 2 * Ls * df
mc(ST, 3,
   r'一條長 %s m、兩端固定的弦以頻率 $f$ 振動時形成駐波。把頻率增加 %d Hz 後，弦上的駐波多了一個波腹，而在這兩個頻率之間沒有其他駐波。弦上波的速率是多少？' % (sf(Ls, 2), df),
   r'A string of length %s m fixed at both ends forms a stationary wave when it vibrates at frequency $f$. When the frequency is increased by %d Hz, the stationary wave has one more antinode, and no other stationary wave appears between the two frequencies. What is the speed of the wave on the string?' % (sf(Ls, 2), df),
   '%s %s' % (sf(v, 3), MS), ['%s %s' % (sf(Ls * df, 3), MS), '%s %s' % (sf(4 * Ls * df, 3), MS), '%s %s' % (sf(Ls * df / 2, 3), MS)], 'D',
   r'相繼兩個駐波頻率相差最低頻率 $f_1$，所以 $f_1=%d$ Hz。最低頻率時弦上只有一段，$\lambda_1=2L=%s$ m，$v=f_1\lambda_1=%d\times%s=%s$ %s。A 以 $\lambda_1=L$ 計；B 以 $\lambda_1=4L$ 計；C 以 $\lambda_1=\dfrac{L}{2}$ 計。' % (df, sf(2 * Ls, 2), df, sf(2 * Ls, 2), sf(v, 3), MS),
   r'Successive stationary-wave frequencies differ by the lowest frequency $f_1$, so $f_1=%d$ Hz. At $f_1$ there is one segment: $\lambda_1=2L=%s$ m, $v=f_1\lambda_1=%d\times%s=%s$ %s. A uses $\lambda_1=L$; B uses $\lambda_1=4L$; C uses $\lambda_1=\dfrac{L}{2}$.' % (df, sf(2 * Ls, 2), df, sf(2 * Ls, 2), sf(v, 3), MS))

# ---- t17 難：判斷題計算
Ls, v = 1.0, 80
f1 = v / (2 * Ls)
assert 120 % f1 == 0 and abs(v / 200 / 2 - 0.20) < 1e-12 and 100 % f1 != 0
mc(ST, 3,
   r'一條長 %s m 的弦兩端固定，弦上波的速率為 %d %s。下列哪些陳述是正確的？\\(1) 弦以 120 Hz 振動時能形成駐波。\\(2) 弦以 200 Hz 振動形成駐波時，相鄰兩個波節相距 0.20 m。\\(3) 弦以 100 Hz 振動時，形成有 2.5 個波腹的駐波。' % (sf(Ls, 2), v, MS),
   r'A string of length %s m is fixed at both ends. The wave speed on the string is %d %s. Which of the following statements are correct?\\(1) A stationary wave can form when the string vibrates at 120 Hz.\\(2) When a stationary wave forms at 200 Hz, adjacent nodes are 0.20 m apart.\\(3) At 100 Hz, a stationary wave with 2.5 antinodes is formed.' % (sf(Ls, 2), v, MS),
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'$f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%d$ Hz。(1) 正確：$120=3\times%d$，有 3 個波腹。(2) 正確：$\lambda=\dfrac{%d}{200}=0.40$ m，相鄰波節相距 0.20 m。(3) 錯：100 Hz 不是 %d Hz 的整數倍，兩端都必須是波節，不能形成「半個」波腹，所以不會形成清楚的駐波。' % (v, sf(Ls, 2), f1, f1, v, f1),
   r'$f_1=\dfrac{v}{2L}=\dfrac{%d}{2\times%s}=%d$ Hz. (1) is correct: $120=3\times%d$, giving 3 antinodes. (2) is correct: $\lambda=\dfrac{%d}{200}=0.40$ m, so adjacent nodes are 0.20 m apart. (3) is wrong: 100 Hz is not a whole-number multiple of %d Hz; both ends must be nodes, so there cannot be ‘half’ an antinode and no clear stationary wave forms.' % (v, sf(Ls, 2), f1, f1, v, f1))

# =====================================================================
# SQ：駐波的粒子運動（20 題）
# =====================================================================
# ---- q1 易：圖，A、B、C、D
sq(SP, 1,
   r'一條弦的一端連接振動器，另一端固定在牆上，弦上形成駐波。下圖顯示弦在某一刻的形狀，此時弦上所有粒子都在最大位移；虛線是弦的另一個極端位置。A、B、C 和 D 是弦上的粒子，其中 A 在波腹，D 在波節。',
   r'One end of a string is connected to a vibrator and the other end is fixed to a wall. A stationary wave is formed on the string. The figure shows the string at an instant when all particles are at their maximum displacements; the dashed line is the other extreme position. A, B, C and D are particles on the string; A is at an antinode and D is at a node.',
   [P(1, 1, r'哪一個粒子永遠不會移動？', r'Which particle never moves?', r'D \quad 1A', r'D \quad 1A', '1A'),
    P(1, 1, r'哪一個粒子與 A 同相振動？', r'Which particle vibrates in phase with A?', r'B（與 A 在同一段） \quad 1A', r'B (in the same segment as A) \quad 1A', '1A'),
    P(1, 1, r'哪一個粒子與 A 反相振動？', r'Which particle vibrates in antiphase with A?', r'C（在相鄰的一段） \quad 1A', r'C (in the adjacent segment) \quad 1A', '1A'),
    P(2, 2, r'比較 A 和 B 的 (i) 振幅，(ii) 振動頻率。', r'Compare (i) the amplitudes and (ii) the frequencies of vibration of A and B.',
      r'(i) A 的振幅比 B 的大 \quad 1A\\(ii) 兩者頻率相同（都等於振動器的頻率） \quad 1A', r'(i) A has a larger amplitude than B \quad 1A\\(ii) They have the same frequency (equal to that of the vibrator) \quad 1A', '1A+1A')],
   **figs(sw, 3, left='vib', right='wall', pts=[('A', 1 / 6, 'above'), ('B', 0.05, 'above'), ('C', 0.56, 'below'), ('D', 2 / 3, 'above')]))

# ---- q2 易：16 Hz，1.5 cm
f, A = 16, 1.5
T = 1 / f
sq(SP, 1,
   r'一條繩上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。' % (f, sf(A, 2)),
   r'A stationary wave of frequency %d Hz is formed on a rope. The amplitude of a particle at an antinode is %s cm.' % (f, sf(A, 2)),
   [P(1, 1, r'求駐波的周期。', r'Find the period of the stationary wave.', r'$T=\dfrac{1}{%d}=%s$ s \quad 1A' % (f, sf(T, 3)), r'$T=\dfrac{1}{%d}=%s$ s \quad 1A' % (f, sf(T, 3)), '1A'),
    P(1, 1, r'波腹粒子在一個周期內共移動了多少路程？', r'What distance does the antinode particle travel in one period?', r'$4\times%s=%s$ cm \quad 1A' % (sf(A, 2), sf(4 * A, 2)), r'$4\times%s=%s$ cm \quad 1A' % (sf(A, 2), sf(4 * A, 2)), '1A'),
    P(2, 2, r'求相繼兩次弦成一直線之間的時間間隔。', r'Find the time interval between two successive instants at which the rope is a straight line.',
      r'弦每半個周期成一直線一次 \quad 1M\\時間 $=\dfrac{T}{2}=%s$ s \quad 1A' % sf(T / 2, 3), r'The rope is straight once every half period \quad 1M\\Time $=\dfrac{T}{2}=%s$ s \quad 1A' % sf(T / 2, 3), '1M+1A')])

# ---- q3 易：駐波與行進波比較
sq(SP, 1,
   r'一條長繩上有一列行進波，另一條繩上有一列駐波，兩列波的頻率及波長都相同。',
   r'A travelling wave is on a long rope and a stationary wave is on another rope. The two waves have the same frequency and the same wavelength.',
   [P(2, 2, r'比較兩條繩上粒子的振幅。', r'Compare the amplitudes of the particles on the two ropes.',
      r'行進波：所有粒子的振幅相同 \quad 1\\駐波：振幅隨位置改變，波節為零，波腹最大 \quad 1', r'Travelling wave: all particles have the same amplitude \quad 1\\Stationary wave: the amplitude varies with position, zero at nodes and maximum at antinodes \quad 1', '1+1'),
    P(2, 2, r'考慮相距少於 $\dfrac{\lambda}{2}$ 的兩個相鄰粒子（都不在波節上）。比較它們在兩列波中的相位關係。', r'Consider two neighbouring particles less than $\dfrac{\lambda}{2}$ apart (neither at a node). Compare their phase relationship in the two waves.',
      r'行進波：兩粒子的相位不同（不同時到達最大位移） \quad 1\\駐波：若在同一段則同相；若在相鄰兩段（中間隔着波節）則反相 \quad 1', r'Travelling wave: the two particles have different phases (they do not reach maximum displacement together) \quad 1\\Stationary wave: in phase if in the same segment; in antiphase if in adjacent segments (with a node between them) \quad 1', '1+1'),
    P(1, 1, r'哪一列波把能量沿繩傳遞？', r'Which wave transfers energy along the rope?', r'行進波 \quad 1', r'The travelling wave \quad 1', '1')])

# ---- q9 易：用疊加解釋波節及波腹
sq(SP, 1,
   r'振幅為 $a$ 的兩列相同行進波沿一條弦向相反方向傳播，疊加後形成駐波。',
   r'Two identical travelling waves of amplitude $a$ travel in opposite directions along a string and superpose to form a stationary wave.',
   [P(2, 2, r'利用疊加原理，解釋為何波節上的粒子永遠靜止。', r'Using the principle of superposition, explain why the particle at a node is always at rest.',
      r'在波節，兩列波永遠反相相遇 \quad 1\\兩者的位移任何時刻都大小相同、方向相反，合成位移永遠為零（相消干涉） \quad 1', r'At a node, the two waves always meet in antiphase \quad 1\\Their displacements are always equal and opposite, so the resultant displacement is always zero (destructive interference) \quad 1', '1+1'),
    P(2, 2, r'波腹上的粒子的振幅是多少？解釋你的答案。', r'What is the amplitude of the particle at an antinode? Explain your answer.',
      r'在波腹，兩列波永遠同相相遇，發生建設性干涉 \quad 1\\振幅 $=2a$ \quad 1', r'At an antinode, the two waves always meet in phase and interfere constructively \quad 1\\Amplitude $=2a$ \quad 1', '1+1')])

# ---- q10 易：方格圖，振幅及相位
xP = (1 + 1 / 6) / 2
assert abs(1.2 * math.sin(2 * math.pi * xP) + 0.6) < 1e-9
sq(SP, 1,
   r'一條弦的一端連接振動器，另一端固定在牆上，弦上形成駐波。下圖顯示弦在某一刻的形狀，此時弦上所有粒子都在最大位移；虛線是弦的另一個極端位置。圖中每一小格的高度代表 0.5 cm。Q 在波腹，P 是弦上另一個粒子。',
   r'One end of a string is connected to a vibrator and the other end is fixed to a wall. A stationary wave is formed on the string. The figure shows the string at an instant when all particles are at their maximum displacements; the dashed line is the other extreme position. The height of each small square represents 0.5 cm. Q is at an antinode and P is another particle on the string.',
   [P(1, 1, r'Q 的振幅是多少？', r'What is the amplitude of Q?', r'4 格 $\times0.5=2.0$ cm \quad 1A', r'4 squares $\times0.5=2.0$ cm \quad 1A', '1A'),
    P(1, 1, r'P 的振幅是多少？', r'What is the amplitude of P?', r'2 格 $\times0.5=1.0$ cm \quad 1A', r'2 squares $\times0.5=1.0$ cm \quad 1A', '1A'),
    P(1, 1, r'P 與 Q 是同相還是反相振動？', r'Do P and Q vibrate in phase or in antiphase?', r'反相（兩者在相鄰的兩段） \quad 1A', r'In antiphase (they are in adjacent segments) \quad 1A', '1A')],
   **figs(sw, 2, W=8.1, A=1.2, grid=0.3, eq=False, left='vib', right='wall', pts=[('Q', 0.25, 'above'), ('P', xP, 'below')]))

# ---- q15 易：軟彈簧 2 個波腹
sq(SP, 1,
   r'一條長軟彈簧平放在光滑的地上，一端固定，一名學生左右搖動另一端，在彈簧上形成有 2 個波腹的駐波（搖動的一端可當作波節）。X 和 Y 分別位於彈簧全長的 $\dfrac{1}{4}$ 和 $\dfrac{3}{4}$ 處。',
   r'A long slinky spring lies on a smooth floor. One end is fixed and a student shakes the other end from side to side, forming a stationary wave with 2 antinodes on the spring (the shaken end can be taken as a node). X and Y are at $\dfrac{1}{4}$ and $\dfrac{3}{4}$ of the length of the spring respectively.',
   [P(1, 1, r'彈簧上共有多少個波節（包括兩端）？', r'How many nodes are there on the spring (including both ends)?', r'3 個 \quad 1A', r'3 \quad 1A', '1A'),
    P(1, 1, r'X 與 Y 是同相還是反相振動？', r'Do X and Y vibrate in phase or in antiphase?', r'反相 \quad 1A', r'In antiphase \quad 1A', '1A'),
    P(2, 2, r'一名同學說：「X 的振動能量會沿彈簧傳到 Y。」他的說法是否正確？解釋你的答案。', r'A classmate says, ‘The vibrational energy of X is transferred along the spring to Y.’ Is he correct? Explain your answer.',
      r'不正確 \quad 1\\X 與 Y 之間的中點是波節，永遠靜止，駐波沒有把能量經過波節傳遞 \quad 1', r'Not correct \quad 1\\The midpoint between X and Y is a node, which is always at rest; a stationary wave does not transfer energy past a node \quad 1', '1+1')])

# ---- q4 中：圖，P 向下
sq(SP, 2,
   r'下圖顯示一條兩端固定的弦上的駐波在某一刻的形狀（實線），虛線是弦的兩個極端位置。此刻粒子 P 正向下運動。Q、R 是弦上另外兩個粒子，N 是一個波節。',
   r'The figure shows the shape of a stationary wave on a string fixed at both ends at an instant (solid line). The dashed lines are the two extreme positions. At this instant particle P is moving downwards. Q and R are two other particles and N is a node.',
   [P(2, 2, r'此刻 Q 和 R 分別向哪個方向運動？', r'In which directions are Q and R moving at this instant?',
      r'Q：向上（與 P 反相） \quad 1A\\R：向下（與 P 同相） \quad 1A', r'Q: upwards (antiphase with P) \quad 1A\\R: downwards (in phase with P) \quad 1A', '1A+1A'),
    P(1, 1, r'描述半個周期後弦的形狀。', r'Describe the shape of the string half a period later.',
      r'與此刻的形狀上下倒轉（每個粒子的位移大小相同、方向相反） \quad 1', r'It is upside down compared with this instant (each particle has the same size of displacement in the opposite direction) \quad 1', '1'),
    P(2, 2, r'解釋為何 N 上的粒子永遠不會移動。', r'Explain why the particle at N never moves.',
      r'駐波由兩列相同、反向傳播的波疊加而成 \quad 1\\在 N，兩列波永遠反相相遇，互相抵消，合成位移永遠為零 \quad 1', r'The stationary wave is formed by the superposition of two identical waves travelling in opposite directions \quad 1\\At N they always meet in antiphase and cancel, so the resultant displacement is always zero \quad 1', '1+1')],
   **figs(sw, 3, A=1.0, c=0.55, pts=[('Q', 0.2, 'above'), ('N', 1 / 3, 'above right'), ('P', 0.45, 'above'), ('R', 0.6, 'above')], arrows=[(0.45, -1)]))


# ---- q5 中：X 的位移－時間線圖
def fig_q5(L):
    t = LB[L]
    b = PIC + tgraph(L, 0, 0, [(1.0, 'cos', 'thick')], w=7.2, h=1.0, nper=2,
                     yt=[(1, '5'), (-1, r'$-5$')], xt=[(0.25, '0.02'), (0.5, '0.04'), (0.75, '0.06'), (1.0, '0.08')],
                     lab=t['disp'] + ' / mm', xlab='$t$ / s')
    return b + END


sq(SP, 2,
   r'一條弦上形成駐波。下圖顯示波腹上的粒子 X 的位移－時間線圖（向上為正）。',
   r'A stationary wave is formed on a string. The figure shows the displacement-time graph of particle X at an antinode (upward positive).',
   [P(1, 1, r'求駐波的頻率。', r'Find the frequency of the stationary wave.', r'$T=0.04$ s，$f=\dfrac{1}{0.04}=25$ Hz \quad 1A', r'$T=0.04$ s, $f=\dfrac{1}{0.04}=25$ Hz \quad 1A', '1A'),
    P(2, 2, r'粒子 Y 與 X 在同一段，振幅為 2 mm。寫出 Y 在 $t=0.02$ s 及 $t=0.03$ s 時的位移。', r'Particle Y is in the same segment as X and has amplitude 2 mm. Write down the displacement of Y at $t=0.02$ s and at $t=0.03$ s.',
      r'Y 與 X 同相；$t=0.02$ s：$-2$ mm \quad 1A\\$t=0.03$ s：0 \quad 1A', r'Y is in phase with X; $t=0.02$ s: $-2$ mm \quad 1A\\$t=0.03$ s: 0 \quad 1A', '1A+1A'),
    P(1, 1, r'粒子 Z 在相鄰的一段的波腹上。寫出 Z 在 $t=0.04$ s 時的位移。', r'Particle Z is at the antinode of the adjacent segment. Write down the displacement of Z at $t=0.04$ s.',
      r'Z 與 X 反相、振幅同為 5 mm：$-5$ mm \quad 1A', r'Z is in antiphase with X with the same amplitude 5 mm: $-5$ mm \quad 1A', '1A')],
   **figs(fig_q5))


# ---- q6 中：行進波與駐波上的粒子
def fig_q6(L):
    t = LB[L]
    W = 7.2
    lam = W / 2
    A = 0.55
    b = PIC
    b += r'\node[left,inner sep=3pt] at (-0.2,1.1) {%s};' % t['tw']
    b += r'\draw[gray,densely dotted] (0,0) -- (%.3f,0);' % W
    b += curve(lambda x: A * math.sin(2 * math.pi * x / lam), 0, W)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,1.0) -- (%.3f,1.0) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (W - 2.0, W - 0.6, t['dir'])
    for lab, x, pos in (('P$_1$', lam / 4, 'above'), ('P$_2$', 3 * lam / 4, 'below')):
        b += r'\fill (%.3f,%.3f) circle (1.7pt) node[%s,inner sep=3pt] {%s};' % (x, A * math.sin(2 * math.pi * x / lam), pos, lab)
    y0 = -2.4
    b += r'\node[left,inner sep=3pt] at (-0.2,%.3f) {%s};' % (y0 + 1.1, t['sw'])
    b += r'\draw[gray,densely dotted] (0,%.3f) -- (%.3f,%.3f);' % (y0, W, y0)
    f = lambda x: A * math.sin(2 * math.pi * x / lam)
    b += r'\begin{scope}[shift={(0,%.3f)}]' % y0
    b += curve(f, 0, W) + curve(lambda x: -f(x), 0, W, 'dashed')
    for lab, x, pos in (('Q$_1$', lam / 4, 'above'), ('Q$_2$', 0.42 * lam, 'above right')):
        b += r'\fill (%.3f,%.3f) circle (1.7pt) node[%s,inner sep=3pt] {%s};' % (x, f(x), pos, lab)
    b += r'\end{scope}'
    return b + END


sq(SP, 2,
   r'下圖 (i) 顯示一列向右傳播的行進波在某一刻的形狀；(ii) 顯示一列駐波在所有粒子都在最大位移時的形狀，虛線是另一個極端位置。兩列波的波長相同。P$_1$、P$_2$ 是行進波上的粒子，相距半個波長；Q$_1$、Q$_2$ 是駐波上的粒子，Q$_1$ 在波腹。',
   r'Figure (i) shows a travelling wave moving to the right at an instant; (ii) shows a stationary wave when all particles are at maximum displacement, with the dashed line showing the other extreme position. The two waves have the same wavelength. P$_1$ and P$_2$ are particles on the travelling wave, half a wavelength apart; Q$_1$ and Q$_2$ are particles on the stationary wave, with Q$_1$ at an antinode.',
   [P(2, 2, r'寫出 (i) P$_1$ 與 P$_2$，(ii) Q$_1$ 與 Q$_2$ 的相位關係。', r'State the phase relationship between (i) P$_1$ and P$_2$, (ii) Q$_1$ and Q$_2$.',
      r'(i) 反相 \quad 1A\\(ii) 同相（同一段） \quad 1A', r'(i) Antiphase \quad 1A\\(ii) In phase (same segment) \quad 1A', '1A+1A'),
    P(2, 2, r'比較 (i) P$_1$ 與 P$_2$，(ii) Q$_1$ 與 Q$_2$ 的振幅。', r'Compare the amplitudes of (i) P$_1$ and P$_2$, (ii) Q$_1$ and Q$_2$.',
      r'(i) 相同 \quad 1A\\(ii) Q$_1$ 的振幅較大 \quad 1A', r'(i) The same \quad 1A\\(ii) Q$_1$ has the larger amplitude \quad 1A', '1A+1A'),
    P(1, 1, r'哪一列波把能量沿介質傳遞？', r'Which wave transfers energy along the medium?', r'行進波 (i) \quad 1A', r'The travelling wave (i) \quad 1A', '1A')],
   **figs(fig_q6))

# ---- q7 中：繩 2.4 m，4 段，5.0 Hz
Ls, n, f, A = 2.4, 4, 5.0, 8.0
lam = 2 * Ls / n
v = f * lam
T = 1 / f
t1 = 0.30
assert abs(t1 / T - 1.5) < 1e-12
sq(SP, 2,
   r'一條長 %s m 的繩兩端固定，以 %s Hz 振動，形成有 %d 個波腹的駐波，波腹粒子的振幅為 %s cm。在 $t=0$ 時，繩上所有粒子都在最大位移。P 是第一段的波腹粒子，在 $t=0$ 時位移為 $+%s$ cm（向上為正）；Q 是第四段的波腹粒子。' % (sf(Ls, 2), sf(f, 2), n, sf(A, 2), sf(A, 2)),
   r'A rope of length %s m fixed at both ends vibrates at %s Hz, forming a stationary wave with %d antinodes. The amplitude of the antinode particles is %s cm. At $t=0$, all particles are at maximum displacement. P is the antinode particle of the 1st segment with displacement $+%s$ cm at $t=0$ (upward positive); Q is the antinode particle of the 4th segment.' % (sf(Ls, 2), sf(f, 2), n, sf(A, 2), sf(A, 2)),
   [P(2, 2, r'求繩上波的波長及速率。', r'Find the wavelength and the speed of the wave on the rope.',
      r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1A\\$v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), sf(f, 2), sf(lam, 2), sf(v, 2), MS),
      r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1A\\$v=f\lambda=%s\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), sf(f, 2), sf(lam, 2), sf(v, 2), MS), '1A+1A'),
    P(1, 1, r'繩在何時第一次成一直線？', r'When does the rope first become a straight line?', r'$\dfrac{T}{4}=\dfrac{0.20}{4}=%s$ s \quad 1A' % sf(T / 4, 2), r'$\dfrac{T}{4}=\dfrac{0.20}{4}=%s$ s \quad 1A' % sf(T / 4, 2), '1A'),
    P(2, 2, r'求 Q 在 $t=%s$ s 時的位移。' % sf(t1, 2), r'Find the displacement of Q at $t=%s$ s.' % sf(t1, 2),
      r'第一與第四段反相，$t=0$ 時 Q 的位移為 $-%s$ cm；$%s$ s $=1.5T$ \quad 1M\\位移 $=+%s$ cm \quad 1A' % (sf(A, 2), sf(t1, 2), sf(A, 2)),
      r'The 1st and 4th segments are in antiphase, so Q is at $-%s$ cm at $t=0$; $%s$ s $=1.5T$ \quad 1M\\Displacement $=+%s$ cm \quad 1A' % (sf(A, 2), sf(t1, 2), sf(A, 2)), '1M+1A')])

# ---- q11 中：學生說法（成直線時沒有能量）
sq(SP, 2,
   r'一條弦上形成駐波。一名學生說：「弦成一直線的一刻，所有粒子都在平衡位置，所以它們都靜止，弦在這一刻沒有能量。」',
   r'A stationary wave is formed on a string. A student says, ‘At the instant the string is a straight line, all particles are at their equilibrium positions, so they are all at rest and the string has no energy at that instant.’',
   [P(2, 2, r'指出這名學生說法中的錯誤。', r'Point out the mistakes in the student’s statement.',
      r'粒子在平衡位置時並非靜止，而是速率最大（波節除外） \quad 1\\所以弦在這一刻仍有能量 \quad 1', r'At the equilibrium position the particles are not at rest; they move at their maximum speeds (except at nodes) \quad 1\\So the string still has energy at that instant \quad 1', '1+1'),
    P(1, 1, r'在這一刻，弦的能量主要是哪種形式？', r'At this instant, in what form is the energy of the string mainly stored?', r'動能 \quad 1', r'Kinetic energy \quad 1', '1'),
    P(1, 1, r'在這一刻，哪些粒子的速率最大？', r'At this instant, which particles have the greatest speed?', r'波腹上的粒子 \quad 1', r'The particles at the antinodes \quad 1', '1')])

# ---- q12 中：圖，25 Hz，t = 0 最大位移
f = 25
T = 1 / f
sq(SP, 2,
   r'一條弦的一端連接頻率為 %d Hz 的振動器，另一端固定在牆上，弦上形成駐波。下圖顯示弦在 $t=0$ 時的形狀，此時所有粒子都在最大位移；虛線是另一個極端位置。P 是第一段的波腹粒子，Q 是第二段的粒子。' % f,
   r'One end of a string is connected to a vibrator of frequency %d Hz and the other end is fixed to a wall. A stationary wave is formed. The figure shows the string at $t=0$, when all particles are at maximum displacement; the dashed line is the other extreme position. P is the antinode particle of the 1st segment and Q is a particle in the 2nd segment.' % f,
   [P(1, 1, r'求駐波的周期。', r'Find the period of the stationary wave.', r'$T=\dfrac{1}{%d}=%s$ s \quad 1A' % (f, sf(T, 2)), r'$T=\dfrac{1}{%d}=%s$ s \quad 1A' % (f, sf(T, 2)), '1A'),
    P(1, 1, r'描述弦在 $t=%s$ s 時的形狀。' % sf(T / 4, 2), r'Describe the shape of the string at $t=%s$ s.' % sf(T / 4, 2), r'$t=\dfrac{T}{4}$，弦成一直線 \quad 1A', r'$t=\dfrac{T}{4}$: the string is a straight line \quad 1A', '1A'),
    P(2, 2, r'在 $t=%s$ s 時，P 和 Q 分別在哪裏？' % sf(T / 2, 2), r'Where are P and Q at $t=%s$ s?' % sf(T / 2, 2),
      r'$t=\dfrac{T}{2}$：P 在最低位置（平衡位置下方最大位移） \quad 1A\\Q 在最高位置（平衡位置上方最大位移） \quad 1A', r'$t=\dfrac{T}{2}$: P is at its lowest position (maximum displacement below equilibrium) \quad 1A\\Q is at its highest position (maximum displacement above equilibrium) \quad 1A', '1A+1A'),
    P(1, 1, r'在 $0\le t\le 0.10$ s 期間，寫出 P 在最高位置的所有時刻。', r'Write down all the times during $0\le t\le 0.10$ s at which P is at its highest position.',
      r'$t=0$、0.04 s、0.08 s \quad 1A', r'$t=0$, 0.04 s, 0.08 s \quad 1A', '1A')],
   **figs(sw, 2, left='vib', right='wall', pts=[('P', 0.25, 'above'), ('Q', 0.62, 'below')]))

# ---- q14 中：紅、藍絲帶
sq(SP, 2,
   r'一條繩上形成駐波。一名學生在繩上綁上兩條輕絲帶：紅絲帶在某段的波腹，藍絲帶在相鄰的一段，但不在波腹或波節。',
   r'A stationary wave is formed on a rope. A student ties two light ribbons on the rope: a red ribbon at the antinode of one segment, and a blue ribbon in the adjacent segment, at neither an antinode nor a node.',
   [P(1, 1, r'比較兩條絲帶的振動頻率。', r'Compare the frequencies of vibration of the two ribbons.', r'相同 \quad 1', r'The same \quad 1', '1'),
    P(1, 1, r'當紅絲帶在最高位置時，藍絲帶在哪裏？', r'When the red ribbon is at its highest position, where is the blue ribbon?', r'在它的最低位置 \quad 1', r'At its lowest position \quad 1', '1'),
    P(1, 1, r'當紅絲帶向下經過平衡位置時，藍絲帶怎樣運動？', r'When the red ribbon passes downwards through its equilibrium position, how is the blue ribbon moving?', r'向上經過它的平衡位置 \quad 1', r'It passes upwards through its equilibrium position \quad 1', '1'),
    P(1, 2, r'解釋為何藍絲帶的最高速率比紅絲帶的小。', r'Explain why the maximum speed of the blue ribbon is smaller than that of the red ribbon.',
      r'兩者頻率相同（周期相同），但藍絲帶振幅較小，每個周期移動的路程較短，所以最高速率較小 \quad 1', r'They have the same frequency (same period), but the blue ribbon has a smaller amplitude and travels a shorter distance per period, so its maximum speed is smaller \quad 1', '1')])

# ---- q16 中：圖，P 振幅為波腹一半，描繪線圖
A, Tq = 4.0, 0.20
sq(SP, 2,
   r'一條兩端固定的弦上形成駐波，周期為 %s s。下圖顯示弦在 $t=0$ 時的形狀，此時所有粒子都在最大位移；虛線是另一個極端位置。波腹粒子的振幅為 %s cm。P 在第一段，此刻 P 的位移為 $+%s$ cm（向上為正）。Q 是第二段的波腹粒子。' % (sf(Tq, 2), sf(A, 2), sf(A / 2, 2)),
   r'A stationary wave of period %s s is formed on a string fixed at both ends. The figure shows the string at $t=0$, when all particles are at maximum displacement; the dashed line is the other extreme position. The amplitude of the antinode particles is %s cm. P is in the 1st segment and its displacement at this instant is $+%s$ cm (upward positive). Q is the antinode particle of the 2nd segment.' % (sf(Tq, 2), sf(A, 2), sf(A / 2, 2)),
   [P(1, 1, r'P 的振幅是多少？', r'What is the amplitude of P?', r'此刻 P 在最大位移，振幅 $=%s$ cm \quad 1A' % sf(A / 2, 2), r'P is at maximum displacement now, so amplitude $=%s$ cm \quad 1A' % sf(A / 2, 2), '1A'),
    P(2, 3, r'描繪 P 由 $t=0$ 至 $t=%s$ s 的位移－時間線圖，並標示適當的數值。' % sf(Tq, 2), r'Sketch the displacement-time graph of P from $t=0$ to $t=%s$ s, labelling suitable values.' % sf(Tq, 2),
      r'由 $+%s$ cm 開始的餘弦形曲線，振幅 %s cm \quad 1\\在 $t=%s$ s 到達 $-%s$ cm，在 $t=%s$ s 回到 $+%s$ cm（在 %s s 及 %s s 經過零） \quad 1' % (sf(A / 2, 2), sf(A / 2, 2), sf(Tq / 2, 2), sf(A / 2, 2), sf(Tq, 2), sf(A / 2, 2), sf(Tq / 4, 2), sf(3 * Tq / 4, 2)),
      r'A cosine-shaped curve starting at $+%s$ cm with amplitude %s cm \quad 1\\Reaching $-%s$ cm at $t=%s$ s and back to $+%s$ cm at $t=%s$ s (zero at %s s and %s s) \quad 1' % (sf(A / 2, 2), sf(A / 2, 2), sf(A / 2, 2), sf(Tq / 2, 2), sf(A / 2, 2), sf(Tq, 2), sf(Tq / 4, 2), sf(3 * Tq / 4, 2)), '1+1'),
    P(1, 1, r'寫出 Q 在 $t=%s$ s 時的位移。' % sf(Tq / 2, 2), r'Write down the displacement of Q at $t=%s$ s.' % sf(Tq / 2, 2),
      r'$t=0$ 時 Q 在 $-%s$ cm；半個周期後在 $+%s$ cm \quad 1A' % (sf(A, 2), sf(A, 2)), r'Q is at $-%s$ cm at $t=0$; half a period later it is at $+%s$ cm \quad 1A' % (sf(A, 2), sf(A, 2)), '1A')],
   **figs(sw, 2, A=0.8, pts=[('P', 1 / 12, 'above left'), ('Q', 0.75, 'below')]))

# ---- q18 中：圖，相鄰波節 0.50 m，10 Hz，6.0 cm
dn, f, A, t1 = 0.50, 10, 6.0, 0.50
lam = 2 * dn
v = f * lam
dist = 4 * A * f * t1
sq(SP, 2,
   r'一條繩的一端連接頻率為 %d Hz 的振動器，另一端固定在牆上，繩上形成如下圖所示的駐波（實線及虛線是繩的兩個極端位置）。相鄰兩個波節相距 %s m，波腹粒子的振幅為 %s cm。P 是第一段的波腹粒子。' % (f, sf(dn, 2), sf(A, 2)),
   r'One end of a rope is connected to a vibrator of frequency %d Hz and the other end is fixed to a wall. The stationary wave shown is formed (the solid and dashed lines are the two extreme positions). Adjacent nodes are %s m apart and the amplitude of the antinode particles is %s cm. P is the antinode particle of the 1st segment.' % (f, sf(dn, 2), sf(A, 2)),
   [P(2, 2, r'求繩上波的波長及速率。', r'Find the wavelength and the speed of the wave on the rope.',
      r'$\lambda=2\times%s=%s$ m \quad 1A\\$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS),
      r'$\lambda=2\times%s=%s$ m \quad 1A\\$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS), '1A+1A'),
    P(2, 2, r'求 P 在 %s s 內共移動了多少路程。' % sf(t1, 2), r'Find the total distance travelled by P in %s s.' % sf(t1, 2),
      r'%s s 內有 $%d\times%s=%d$ 個周期，每個周期移動 $4\times%s=%s$ cm \quad 1M\\路程 $=%d\times%s=%s$ cm \quad 1A' % (sf(t1, 2), f, sf(t1, 2), f * t1, sf(A, 2), sf(4 * A, 2), f * t1, sf(4 * A, 2), sf(dist, 3)),
      r'In %s s there are $%d\times%s=%d$ periods; each period P travels $4\times%s=%s$ cm \quad 1M\\Distance $=%d\times%s=%s$ cm \quad 1A' % (sf(t1, 2), f, sf(t1, 2), f * t1, sf(A, 2), sf(4 * A, 2), f * t1, sf(4 * A, 2), sf(dist, 3)), '1M+1A'),
    P(2, 2, r'粒子 Q 在 P 右方 %s m 處。寫出 Q 的振幅及 Q 與 P 的相位關係。' % sf(dn, 2), r'Particle Q is %s m to the right of P. State the amplitude of Q and its phase relationship with P.' % sf(dn, 2),
      r'Q 是第二段的波腹，振幅 %s cm \quad 1A\\與 P 反相 \quad 1A' % sf(A, 2), r'Q is the antinode of the 2nd segment, amplitude %s cm \quad 1A\\In antiphase with P \quad 1A' % sf(A, 2), '1A+1A')],
   **figs(sw, 3, A=0.6, left='vib', right='wall', pts=[('P', 1 / 6, 'above')], dims=[(0, 8.0 / 3, -1.2, sf(dn, 2) + ' m')]))

# ---- q19 中：圖，P 向上（4 段）
sq(SP, 2,
   r'下圖顯示一條兩端固定的弦上的駐波在某一刻的形狀（實線），虛線是弦的兩個極端位置。此刻粒子 P 正向上運動。Q 和 R 是弦上另外兩個粒子。',
   r'The figure shows the shape of a stationary wave on a string fixed at both ends at an instant (solid line). The dashed lines are the two extreme positions. At this instant particle P is moving upwards. Q and R are two other particles on the string.',
   [P(2, 2, r'此刻 Q 和 R 分別向哪個方向運動？', r'In which directions are Q and R moving at this instant?',
      r'Q（第二段，與 P 反相）：向下 \quad 1A\\R（第三段，與 P 同相）：向上 \quad 1A', r'Q (2nd segment, antiphase with P): downwards \quad 1A\\R (3rd segment, in phase with P): upwards \quad 1A', '1A+1A'),
    P(1, 1, r'此刻弦是否在最大位移的位置？解釋你的答案。', r'Is the string at its position of maximum displacement at this instant? Explain your answer.',
      r'否，實線在兩條虛線（極端位置）之間，粒子仍在運動 \quad 1', r'No. The solid line lies between the dashed lines (extreme positions), and the particles are still moving \quad 1', '1'),
    P(1, 1, r'解釋為何 Q 與 R 會同時到達各自的最大位移。', r'Explain why Q and R reach their maximum displacements at the same time.',
      r'Q 與 R 反相（相差半個周期的振動），一個到達最高點時另一個剛好到達最低點 \quad 1', r'Q and R are in antiphase, so when one reaches its highest point the other reaches its lowest point at the same moment \quad 1', '1')],
   **figs(sw, 4, A=1.0, c=0.6, pts=[('P', 0.07, 'below'), ('Q', 0.32, 'above'), ('R', 0.6, 'below')], arrows=[(0.07, 1)]))

# ---- q8 難：振幅表
lamq = 1.20
xq = [0, 0.15, 0.30, 0.45, 0.60, 0.75, 0.90, 1.05, 1.20]
aq = [4.0 * abs(math.sin(2 * math.pi * x / lamq)) for x in xq]
fq = 15
vq = fq * lamq
assert phase(0.15, 0.45, 0.6) == 'in' and phase(0.30, 0.90, 0.6) == 'anti'
sq(SP, 3,
   r'一條長繩的一端連接頻率為 %d Hz 的振動器。一名學生量度繩上不同位置的粒子的振幅，結果如下表所示（位置由振動器量起）。' % fq,
   r'One end of a long rope is connected to a vibrator of frequency %d Hz. A student measures the amplitudes of the particles at different positions along the rope. The results are shown in the table (positions measured from the vibrator).' % fq,
   [P(2, 2, r'利用表中的數據，解釋為何繩上的波是駐波而不是行進波。', r'Using the data in the table, explain why the wave on the rope is a stationary wave rather than a travelling wave.',
      r'振幅隨位置改變（行進波各點振幅相同） \quad 1\\在 0.60 m、1.20 m 等位置振幅為零，即有波節 \quad 1', r'The amplitude varies with position (a travelling wave has the same amplitude everywhere) \quad 1\\The amplitude is zero at 0.60 m, 1.20 m, etc., i.e. there are nodes \quad 1', '1+1'),
    P(1, 1, r'求繩上波的波長。', r'Find the wavelength of the wave on the rope.', r'相鄰波節相距 0.60 m $=\dfrac{\lambda}{2}$，$\lambda=1.20$ m \quad 1A', r'Adjacent nodes are 0.60 m $=\dfrac{\lambda}{2}$ apart, $\lambda=1.20$ m \quad 1A', '1A'),
    P(2, 2, r'寫出下列各對粒子的相位關係：(i) 位於 0.15 m 與 0.45 m 的粒子；(ii) 位於 0.30 m 與 0.90 m 的粒子。', r'State the phase relationship between each pair of particles: (i) the particles at 0.15 m and 0.45 m; (ii) the particles at 0.30 m and 0.90 m.',
      r'(i) 同相（同在 0 至 0.60 m 一段） \quad 1A\\(ii) 反相（分別在相鄰兩段） \quad 1A', r'(i) In phase (both in the segment 0 to 0.60 m) \quad 1A\\(ii) In antiphase (in adjacent segments) \quad 1A', '1A+1A'),
    P(1, 1, r'求繩上波的速率。', r'Find the speed of the wave on the rope.', r'$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (fq, sf(lamq, 3), sf(vq, 2), MS), r'$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (fq, sf(lamq, 3), sf(vq, 2), MS), '1A')],
   fig_zh=table([('位置 / m', ['%.2f' % x if x else '0' for x in xq]), ('振幅 / mm', [sf(a, 2) if a > 1e-9 else '0' for a in aq])], cw=0.95, hw=2.3),
   fig_en=table([('position / m', ['%.2f' % x if x else '0' for x in xq]), ('amplitude / mm', [sf(a, 2) if a > 1e-9 else '0' for a in aq])], cw=0.95, hw=2.7))


# ---- q13 難：X、Y 線圖 → 距離
def fig_q13(L):
    t = LB[L]
    b = PIC
    b += tgraph(L, 0.6, 0, [(1.0, 'cos', 'thick')], title='X', w=5.4, yt=[(1, '4'), (-1, r'$-4$')], lab=t['disp'] + ' / mm', xlab='$t$')
    b += tgraph(L, 0.6, -2.8, [(-1.0, 'cos', 'thick')], title='Y', w=5.4, yt=[(1, '4'), (-1, r'$-4$')], lab=t['disp'] + ' / mm', xlab='$t$')
    return b + END


dn = 0.30
sq(SP, 3,
   r'一條長繩上形成駐波，相鄰兩個波節相距 %s m。X 是繩上一個波腹的粒子。下圖顯示 X 及繩上另一粒子 Y 的位移－時間線圖。' % sf(dn, 2),
   r'A stationary wave is formed on a long rope. Adjacent nodes are %s m apart. X is a particle at an antinode. The figure shows the displacement-time graphs of X and of another particle Y on the rope.' % sf(dn, 2),
   [P(1, 1, r'X 與 Y 是同相還是反相振動？', r'Do X and Y vibrate in phase or in antiphase?', r'反相 \quad 1A', r'In antiphase \quad 1A', '1A'),
    P(1, 2, r'解釋為何 Y 也一定在波腹上。', r'Explain why Y must also be at an antinode.', r'Y 的振幅等於 X 的振幅，即駐波的最大振幅，只有波腹的粒子有最大振幅 \quad 1', r'Y has the same amplitude as X, which is the maximum amplitude of the stationary wave; only antinode particles have the maximum amplitude \quad 1', '1'),
    P(1, 1, r'X 與 Y 最少相距多少？', r'What is the minimum distance between X and Y?', r'相鄰的波腹相距 $\dfrac{\lambda}{2}=%s$ m \quad 1A' % sf(dn, 2), r'Adjacent antinodes are $\dfrac{\lambda}{2}=%s$ m apart \quad 1A' % sf(dn, 2), '1A'),
    P(2, 2, r'一名學生說 X 與 Y 可能相距 %s m。他的說法是否正確？解釋你的答案。' % sf(3 * dn, 2), r'A student says that X and Y may be %s m apart. Is he correct? Explain your answer.' % sf(3 * dn, 2),
      r'$%s$ m $=3\times%s$ m，即相隔 3 段（奇數），兩點都是波腹並且反相 \quad 1\\所以正確 \quad 1' % (sf(3 * dn, 2), sf(dn, 2)), r'$%s$ m $=3\times%s$ m, i.e. 3 segments apart (an odd number), so both points are antinodes in antiphase \quad 1\\So he is correct \quad 1' % (sf(3 * dn, 2), sf(dn, 2)), '1+1')],
   **figs(fig_q13))

# ---- q17 難：能量
sq(SP, 3,
   r'一條弦的一端連接振動器，另一端固定在牆上，弦上形成穩定的駐波。',
   r'One end of a string is connected to a vibrator and the other end is fixed to a wall. A steady stationary wave is formed on the string.',
   [P(1, 1, r'在甚麼時刻，弦上所有粒子都瞬時靜止？', r'At what instants are all particles on the string momentarily at rest?', r'所有粒子都在最大位移（極端位置）的時刻 \quad 1', r'When all particles are at their maximum displacements (extreme positions) \quad 1', '1'),
    P(2, 2, r'弦由最大位移的位置變為一直線，描述在這四分之一周期內弦的一段的能量轉換。', r'The string changes from its position of maximum displacement to a straight line. Describe the energy conversion in one segment of the string during this quarter period.',
      r'在最大位移時，能量以（彈性）勢能形式儲存在拉長了的弦中 \quad 1\\勢能逐漸轉為動能，成一直線時能量全為動能 \quad 1', r'At maximum displacement, the energy is stored as (elastic) potential energy in the stretched string \quad 1\\It is gradually converted into kinetic energy; when the string is straight the energy is all kinetic \quad 1', '1+1'),
    P(1, 2, r'駐波不會把能量沿弦傳遞。解釋為何振動器仍要不斷工作，駐波才能維持。', r'A stationary wave does not transfer energy along the string. Explain why the vibrator must still keep working to maintain the stationary wave.',
      r'弦振動時因空氣阻力及摩擦等損失能量，振動器要不斷補充這些能量 \quad 1', r'The vibrating string loses energy due to air resistance, friction, etc., and the vibrator must keep supplying energy to make up for this loss \quad 1', '1'),
    P(1, 2, r'若把牆上的一端換成一條極長的繩（波不會被反射），繩上會形成行進波。振動器輸出的能量會怎樣？', r'If the end at the wall is replaced by a very long rope (so that the waves are not reflected), a travelling wave is formed. What happens to the energy supplied by the vibrator?',
      r'能量被行進波沿繩不斷傳離振動器 \quad 1', r'The energy is carried continuously along the rope away from the vibrator by the travelling wave \quad 1', '1')])

# ---- q20 難：行進波與駐波上相距 0.60 m 的兩點
f, lam, A, dxy = 4.0, 1.2, 5.0, 0.60
v = f * lam
tc = dxy / v
sq(SP, 3,
   r'繩甲上有一列行進波，振幅 %s cm；繩乙上有一列駐波，波腹粒子的振幅為 %s cm。兩列波的頻率都是 %s Hz，波長都是 %s m。在兩條繩上各取兩點 X 和 Y，相距 %s m。' % (sf(A, 2), sf(A, 2), sf(f, 2), sf(lam, 2), sf(dxy, 2)),
   r'Rope A carries a travelling wave of amplitude %s cm; rope B carries a stationary wave whose antinode particles have amplitude %s cm. Both waves have frequency %s Hz and wavelength %s m. On each rope, two points X and Y are %s m apart.' % (sf(A, 2), sf(A, 2), sf(f, 2), sf(lam, 2), sf(dxy, 2)),
   [P(2, 2, r'在繩甲上，寫出 X 與 Y 的振幅及相位關係。', r'On rope A, state the amplitudes of X and Y and their phase relationship.',
      r'兩者振幅都是 %s cm \quad 1A\\相距 $\dfrac{\lambda}{2}$，反相 \quad 1A' % sf(A, 2), r'Both have amplitude %s cm \quad 1A\\They are $\dfrac{\lambda}{2}$ apart, so in antiphase \quad 1A' % sf(A, 2), '1A+1A'),
    P(1, 1, r'在繩乙上，若 X 在波節，Y 的振幅是多少？', r'On rope B, if X is at a node, what is the amplitude of Y?', r'相距 $\dfrac{\lambda}{2}$，Y 也是波節，振幅為零 \quad 1A', r'They are $\dfrac{\lambda}{2}$ apart, so Y is also a node, with zero amplitude \quad 1A', '1A'),
    P(1, 1, r'在繩乙上，若 X 在波腹，寫出 Y 的振幅及 Y 與 X 的相位關係。', r'On rope B, if X is at an antinode, state the amplitude of Y and its phase relationship with X.', r'Y 是相鄰的波腹，振幅 %s cm，與 X 反相 \quad 1A' % sf(A, 2), r'Y is the adjacent antinode, amplitude %s cm, in antiphase with X \quad 1A' % sf(A, 2), '1A'),
    P(2, 2, r'在繩甲上，波峰由 X 傳到 Y 需時多少？', r'On rope A, how long does it take a crest to travel from X to Y?',
      r'$v=f\lambda=%s\times%s=%s$ %s \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2), MS, sf(dxy, 2), sf(v, 2), sf(tc, 3)),
      r'$v=f\lambda=%s\times%s=%s$ %s \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(f, 2), sf(lam, 2), sf(v, 2), MS, sf(dxy, 2), sf(v, 2), sf(tc, 3)), '1M+1A')])

# =====================================================================
# SQ：駐波的形成與計算（10 題）
# =====================================================================
# ---- u1 易：圖，1.2 m，100 Hz，4 段
Ls, f, n = 1.2, 100, 4
lam = 2 * Ls / n
v = f * lam
sq(ST, 1,
   r'一條長 %s m 的弦兩端固定。弦以 %d Hz 振動時，形成如下圖所示的駐波（實線及虛線是弦的兩個極端位置）。' % (sf(Ls, 2), f),
   r'A string of length %s m is fixed at both ends. When it vibrates at %d Hz, the stationary wave shown is formed (the solid and dashed lines are the two extreme positions).' % (sf(Ls, 2), f),
   [P(1, 1, r'求弦上波的波長。', r'Find the wavelength of the wave on the string.', r'$%d\times\dfrac{\lambda}{2}=%s$，$\lambda=%s$ m \quad 1A' % (n, sf(Ls, 2), sf(lam, 2)), r'$%d\times\dfrac{\lambda}{2}=%s$, $\lambda=%s$ m \quad 1A' % (n, sf(Ls, 2), sf(lam, 2)), '1A'),
    P(2, 2, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$v=f\lambda$ \quad 1M\\$=%d\times%s=%s$ %s \quad 1A' % (f, sf(lam, 2), sf(v, 2), MS), r'$v=f\lambda$ \quad 1M\\$=%d\times%s=%s$ %s \quad 1A' % (f, sf(lam, 2), sf(v, 2), MS), '1M+1A'),
    P(1, 1, r'要形成有 2 個波腹的駐波，頻率應是多少？', r'At what frequency would a stationary wave with 2 antinodes be formed?', r'$f=\dfrac{2}{%d}\times%d=%d$ Hz \quad 1A' % (n, f, 2 * f // n), r'$f=\dfrac{2}{%d}\times%d=%d$ Hz \quad 1A' % (n, f, 2 * f // n), '1A')],
   **figs(sw, n, dims=[(0, 8.0, -1.25, sf(Ls, 2) + ' m')]))
assert 2 * f % n == 0

# ---- u2 易：形成及速率
dn, f = 0.25, 60
v = f * 2 * dn
sq(ST, 1,
   r'一條弦的一端連接振動器，另一端固定在牆上。調較振動器的頻率至 %d Hz 時，弦上形成駐波，相鄰兩個波節相距 %s m。' % (f, sf(dn, 2)),
   r'One end of a string is connected to a vibrator and the other end is fixed to a wall. When the vibrator frequency is adjusted to %d Hz, a stationary wave is formed with adjacent nodes %s m apart.' % (f, sf(dn, 2)),
   [P(2, 3, r'弦與牆連接的一點是波節還是波腹？解釋你的答案。', r'Is the point where the string is attached to the wall a node or an antinode? Explain your answer.',
      r'波節 \quad 1\\弦在該點被牆固定，不能移動，位移永遠為零 \quad 1', r'A node \quad 1\\The string is fixed by the wall at that point and cannot move, so its displacement is always zero \quad 1', '1+1'),
    P(2, 2, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$\lambda=2\times%s=%s$ m \quad 1M\\$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS), r'$\lambda=2\times%s=%s$ m \quad 1M\\$v=f\lambda=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS), '1M+1A')])

# ---- u3 易：頻率表
Ls, f1 = 1.2, 18
sq(ST, 1,
   r'一條長 %s m、兩端固定的弦，由低至高調較振動頻率，在下表所列的頻率出現駐波。' % sf(Ls, 2),
   r'The vibration frequency of a string of length %s m fixed at both ends is raised gradually. Stationary waves appear at the frequencies listed in the table.' % sf(Ls, 2),
   [P(1, 1, r'填寫表中 54 Hz 及 72 Hz 時的波腹數目。', r'Fill in the numbers of antinodes at 54 Hz and 72 Hz in the table.', r'3 個、4 個 \quad 1A', r'3 and 4 \quad 1A', '1A'),
    P(1, 1, r'求 36 Hz 時弦上波的波長。', r'Find the wavelength of the wave on the string at 36 Hz.', r'2 個波腹：$\lambda=\dfrac{2\times%s}{2}=%s$ m \quad 1A' % (sf(Ls, 2), sf(Ls, 2)), r'2 antinodes: $\lambda=\dfrac{2\times%s}{2}=%s$ m \quad 1A' % (sf(Ls, 2), sf(Ls, 2)), '1A'),
    P(1, 1, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$v=36\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), sf(36 * Ls, 3), MS), r'$v=36\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), sf(36 * Ls, 3), MS), '1A')],
   fig_zh=table([('頻率 / Hz', ['18', '36', '54', '72']), ('波腹數目', ['1', '2', '\\rule{0.6cm}{0.4pt}', '\\rule{0.6cm}{0.4pt}'])], cw=1.3, hw=2.3),
   fig_en=table([('frequency / Hz', ['18', '36', '54', '72']), ('no. of antinodes', ['1', '2', '\\rule{0.6cm}{0.4pt}', '\\rule{0.6cm}{0.4pt}'])], cw=1.3, hw=3.0))

# ---- u4 中：實驗
dn4, f, f2 = 0.28, 50, 70
v = f * 2 * dn4
dn4b = v / f2 / 2
assert abs(dn4b - 0.20) < 1e-12
sq(ST, 2,
   r'下圖顯示一個量度弦上波速的實驗裝置。弦的一端連接振動器（由信號產生器推動，頻率可調），另一端跨過滑輪，由砝碼拉緊。',
   r'The figure shows a set-up for measuring the speed of waves on a string. One end of the string is connected to a vibrator (driven by a signal generator of adjustable frequency); the other end passes over a pulley and is kept taut by a weight.',
   [P(2, 2, r'描述怎樣調較裝置，使弦上出現清楚的駐波。', r'Describe how to adjust the set-up to obtain a clear stationary wave on the string.',
      r'由低頻率開始慢慢調高振動器的頻率 \quad 1\\直至弦上出現穩定、振幅大的駐波（波節清楚） \quad 1', r'Starting from a low frequency, slowly increase the frequency of the vibrator \quad 1\\until a steady stationary wave of large amplitude with clear nodes appears \quad 1', '1+1'),
    P(2, 2, r'描述怎樣準確量度波長。', r'Describe how to measure the wavelength accurately.',
      r'用米尺量度相隔多段的兩個波節之間的距離 $d$（例如第一個至最後一個波節） \quad 1\\若中間有 $n$ 段，$\lambda=\dfrac{2d}{n}$（量度多段可減少誤差） \quad 1', r'Use a metre rule to measure the distance $d$ between two nodes several segments apart (e.g. the first and the last node) \quad 1\\If there are $n$ segments between them, $\lambda=\dfrac{2d}{n}$ (measuring many segments reduces the error) \quad 1', '1+1'),
    P(2, 2, r'頻率為 %d Hz 時，相鄰兩個波節相距 %s m。砝碼不變，把頻率調至 %d Hz，弦上再次形成駐波。求 (i) 弦上波的速率，(ii) %d Hz 時相鄰兩個波節的距離。' % (f, sf(dn4, 2), f2, f2), r'At %d Hz, adjacent nodes are %s m apart. With the same weight, the frequency is changed to %d Hz and a stationary wave forms again. Find (i) the speed of the wave on the string, (ii) the distance between adjacent nodes at %d Hz.' % (f, sf(dn4, 2), f2, f2),
      r'(i) $v=%d\times(2\times%s)=%s$ %s \quad 1A\\(ii) $\lambda^{\prime}=\dfrac{%s}{%d}=%s$ m，距離 $=%s$ m \quad 1A' % (f, sf(dn4, 2), sf(v, 2), MS, sf(v, 2), f2, sf(2 * dn4b, 2), sf(dn4b, 2)),
      r'(i) $v=%d\times(2\times%s)=%s$ %s \quad 1A\\(ii) $\lambda^{\prime}=\dfrac{%s}{%d}=%s$ m, distance $=%s$ m \quad 1A' % (f, sf(dn4, 2), sf(v, 2), MS, sf(v, 2), f2, sf(2 * dn4b, 2), sf(dn4b, 2)), '1A+1A')],
   **figs(sw, 3, A=0.45, left='vib', right='pulley'))

# ---- u5 中：圖，改變砝碼
Ls, f, n = 1.5, 50, 3
lam = 2 * Ls / n
v = f * lam
v2 = 60
lam2 = v2 / f
nn = 2 * Ls / lam2
v3 = f * Ls
assert abs(nn - 2.5) < 1e-9
sq(ST, 2,
   r'如下圖所示，一條弦的一端連接頻率為 %d Hz 的振動器，另一端跨過滑輪，由砝碼拉緊。振動器與滑輪之間的弦長 %s m，弦上形成圖示的駐波。' % (f, sf(Ls, 2)),
   r'As shown, one end of a string is connected to a vibrator of frequency %d Hz and the other end passes over a pulley and is kept taut by a weight. The length of string between the vibrator and the pulley is %s m and the stationary wave shown is formed.' % (f, sf(Ls, 2)),
   [P(2, 2, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS), r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS), '1M+1A'),
    P(2, 3, r'加重砝碼後，弦上波的速率變為 %d %s，頻率不變。解釋弦上會否出現清楚的駐波。' % (v2, MS), r'After the weight is increased, the wave speed becomes %d %s, with the frequency unchanged. Explain whether a clear stationary wave will appear on the string.' % (v2, MS),
      r'$\lambda=\dfrac{%d}{%d}=%s$ m，段數 $=\dfrac{%s}{%s/2}=%s$ \quad 1M\\不是整數，兩端不能同時是波節，所以不會出現清楚的駐波 \quad 1' % (v2, f, sf(lam2, 2), sf(Ls, 2), sf(lam2, 2), sf(nn, 2)),
      r'$\lambda=\dfrac{%d}{%d}=%s$ m, number of segments $=\dfrac{%s}{%s/2}=%s$ \quad 1M\\Not a whole number, so both ends cannot be nodes and no clear stationary wave appears \quad 1' % (v2, f, sf(lam2, 2), sf(Ls, 2), sf(lam2, 2), sf(nn, 2)), '1M+1'),
    P(1, 1, r'頻率不變，弦上波的速率要變為多少，弦上才會形成有 2 個波腹的駐波？', r'With the frequency unchanged, what wave speed is needed to form a stationary wave with 2 antinodes?', r'$\lambda=%s$ m，$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), f, sf(Ls, 2), sf(v3, 2), MS), r'$\lambda=%s$ m, $v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), f, sf(Ls, 2), sf(v3, 2), MS), '1A')],
   **figs(sw, n, A=0.45, left='vib', right='pulley', dims=[(0, 8.0, 0.85, sf(Ls, 2) + ' m', 'above')]))


# ---- u6 中：圖，米尺讀波節位置
def fig_u6(L):
    t = LB[L]
    s = 0.085
    b = PIC
    nodes = [12, 37, 62, 87]
    A = 0.55
    f = lambda xcm: A * math.sin(math.pi * (xcm - 12) / 25)
    b += curve(lambda x: f(x / s), 0, 100 * s) + curve(lambda x: -f(x / s), 0, 100 * s, 'dashed')
    b += r'\draw[gray,densely dotted] (0,0) -- (%.3f,0);' % (100 * s)
    y0 = -1.4
    b += r'\draw[fill=gray!10] (-0.2,%.3f) rectangle (%.3f,%.3f);' % (y0, 100 * s + 0.3, y0 - 0.6)
    for c in range(0, 101, 2):
        ln = 0.25 if c % 10 == 0 else 0.12
        b += r'\draw[line width=0.3pt] (%.3f,%.3f) -- ++(0,%.3f);' % (c * s, y0, -ln)
        if c % 10 == 0:
            b += r'\node[font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%d};' % (c * s, y0 - 0.42, c)
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {cm};' % (100 * s + 0.35, y0 - 0.3)
    for c in nodes:
        b += r'\draw[gray,dashed] (%.3f,0) -- (%.3f,%.3f); \fill (%.3f,0) circle (1.5pt);' % (c * s, c * s, y0, c * s)
    b += r'\node[left,font=\footnotesize] at (-0.2,%.3f) {%s};' % (y0 - 0.3, t['ruler'])
    return b + END


f = 30
lam = 2 * 0.25
v = f * lam
sq(ST, 2,
   r'一條長弦上形成駐波，振動器的頻率為 %d Hz。一名學生把米尺放在弦下，量度弦的一部分。下圖顯示這部分弦的兩個極端位置，波節（黑點）的位置已用虛線對到米尺上。' % f,
   r'A stationary wave is formed on a long string by a vibrator of frequency %d Hz. A student places a metre rule under the string and studies part of it. The figure shows the two extreme positions of this part of the string; the positions of the nodes (dots) are projected onto the metre rule by dashed lines.' % f,
   [P(2, 2, r'由圖求弦上波的波長。', r'Find the wavelength of the wave on the string from the figure.', r'波節在 12 cm、37 cm、62 cm、87 cm，相鄰波節相距 25 cm \quad 1M\\$\lambda=2\times25=50$ cm $=0.50$ m \quad 1A', r'The nodes are at 12 cm, 37 cm, 62 cm and 87 cm, so adjacent nodes are 25 cm apart \quad 1M\\$\lambda=2\times25=50$ cm $=0.50$ m \quad 1A', '1M+1A'),
    P(1, 1, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$v=%d\times%s=%s$ %s \quad 1A' % (f, sf(lam, 2), sf(v, 2), MS), r'$v=%d\times%s=%s$ %s \quad 1A' % (f, sf(lam, 2), sf(v, 2), MS), '1A'),
    P(1, 1, r'若把頻率加倍，而波速不變，弦上再形成駐波。相鄰兩個波節相距多少？', r'If the frequency is doubled with the wave speed unchanged and a stationary wave forms again, how far apart are adjacent nodes?', r'$\lambda$ 減半為 0.25 m，相鄰波節相距 12.5 cm \quad 1A', r'$\lambda$ is halved to 0.25 m, so adjacent nodes are 12.5 cm apart \quad 1A', '1A')],
   **figs(fig_u6))

# ---- u7 中：相繼頻率 50、60 Hz
Ls, fa, fb = 1.6, 50, 60
f1 = fb - fa
v = 2 * Ls * f1
sq(ST, 2,
   r'一條長 %s m、兩端固定的弦，由低至高調較振動頻率。在 %d Hz 及 %d Hz 時相繼出現駐波，兩者之間沒有其他駐波。' % (sf(Ls, 2), fa, fb),
   r'The vibration frequency of a string of length %s m fixed at both ends is raised gradually. Stationary waves appear at %d Hz and %d Hz in succession, with no other stationary wave in between.' % (sf(Ls, 2), fa, fb),
   [P(1, 1, r'這條弦能形成駐波的最低頻率是多少？', r'What is the lowest frequency at which a stationary wave can form on this string?', r'$f_1=%d-%d=%d$ Hz \quad 1A' % (fb, fa, f1), r'$f_1=%d-%d=%d$ Hz \quad 1A' % (fb, fa, f1), '1A'),
    P(1, 1, r'在 %d Hz 時，駐波有多少個波腹？' % fa, r'How many antinodes does the stationary wave have at %d Hz?' % fa, r'$\dfrac{%d}{%d}=%d$ 個 \quad 1A' % (fa, f1, fa // f1), r'$\dfrac{%d}{%d}=%d$ \quad 1A' % (fa, f1, fa // f1), '1A'),
    P(2, 2, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'最低頻率時 $\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(v, 2), MS), r'At the lowest frequency, $\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), sf(2 * Ls, 2), f1, sf(2 * Ls, 2), sf(v, 2), MS), '1M+1A')])

# ---- u8 中：2.0 m，60 m/s
Ls, v = 2.0, 60
f1 = v / (2 * Ls)
lam45 = v / 45
sq(ST, 2,
   r'一條長 %s m 的弦兩端固定，弦上波的速率為 %d %s。' % (sf(Ls, 2), v, MS),
   r'A string of length %s m is fixed at both ends. The wave speed on the string is %d %s.' % (sf(Ls, 2), v, MS),
   [P(1, 1, r'求弦能形成駐波的最低頻率。', r'Find the lowest frequency at which a stationary wave can form on the string.', r'$\lambda=2\times%s=%s$ m，$f_1=\dfrac{%d}{%s}=%d$ Hz \quad 1A' % (sf(Ls, 2), sf(2 * Ls, 2), v, sf(2 * Ls, 2), f1), r'$\lambda=2\times%s=%s$ m, $f_1=\dfrac{%d}{%s}=%d$ Hz \quad 1A' % (sf(Ls, 2), sf(2 * Ls, 2), v, sf(2 * Ls, 2), f1), '1A'),
    P(1, 1, r'寫出低於 50 Hz 而能形成駐波的所有頻率。', r'Write down all frequencies below 50 Hz at which stationary waves can form.', r'15 Hz、30 Hz、45 Hz \quad 1A', r'15 Hz, 30 Hz, 45 Hz \quad 1A', '1A'),
    P(2, 2, r'弦以 45 Hz 振動時，求一個波節與相鄰波腹的距離。', r'When the string vibrates at 45 Hz, find the distance between a node and the adjacent antinode.', r'$\lambda=\dfrac{%d}{45}=%s$ m \quad 1M\\距離 $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % (v, sf(lam45, 3), sf(lam45 / 4, 3)), r'$\lambda=\dfrac{%d}{45}=%s$ m \quad 1M\\Distance $=\dfrac{\lambda}{4}=%s$ m \quad 1A' % (v, sf(lam45, 3), sf(lam45 / 4, 3)), '1M+1A')])

# ---- u9 難：移動支架改變長度
f, L0, n0, n1 = 60, 1.2, 4, 3
lam = 2 * L0 / n0
v = f * lam
L1 = n1 * lam / 2
sq(ST, 3,
   r'一條弦的一端連接頻率為 %d Hz 的振動器，弦跨過一個可移動的支架，再由砝碼拉緊。振動器與支架之間的弦長 %s m 時，這段弦上形成有 %d 個波腹的駐波。' % (f, sf(L0, 2), n0),
   r'One end of a string is connected to a vibrator of frequency %d Hz; the string passes over a movable support and is kept taut by a weight. When the length of string between the vibrator and the support is %s m, a stationary wave with %d antinodes is formed on this part.' % (f, sf(L0, 2), n0),
   [P(2, 2, r'求弦上波的速率。', r'Find the speed of the wave on the string.', r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(L0, 2), n0, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS), r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(L0, 2), n0, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS), '1M+1A'),
    P(1, 1, r'把支架移近振動器，直至弦上形成有 %d 個波腹的駐波。此時振動器與支架相距多少？' % n1, r'The support is moved towards the vibrator until a stationary wave with %d antinodes is formed. How far is the support from the vibrator now?' % n1, r'$%d\times\dfrac{%s}{2}=%s$ m \quad 1A' % (n1, sf(lam, 2), sf(L1, 2)), r'$%d\times\dfrac{%s}{2}=%s$ m \quad 1A' % (n1, sf(lam, 2), sf(L1, 2)), '1A'),
    P(2, 3, r'解釋為何支架在這兩個位置之間時，弦上不會出現清楚的駐波。', r'Explain why no clear stationary wave appears when the support is between these two positions.',
      r'頻率及波速不變，波長不變，每段長 %s m \quad 1\\弦長須為 %s m 的整數倍，兩端才可以都是波節；介於 %s m 與 %s m 之間的長度不符合 \quad 1' % (sf(lam / 2, 2), sf(lam / 2, 2), sf(L1, 2), sf(L0, 2)),
      r'The frequency and wave speed are unchanged, so the wavelength is unchanged and each segment is %s m long \quad 1\\The length must be a whole number of %s m segments for both ends to be nodes; lengths between %s m and %s m do not satisfy this \quad 1' % (sf(lam / 2, 2), sf(lam / 2, 2), sf(L1, 2), sf(L0, 2)), '1+1')])

# ---- u10 難：66 Hz → 3 段；77 Hz？110 Hz？
Ls, f3, fx, fy = 1.5, 66, 77, 110
f1 = f3 / 3
assert fx / f1 == 3.5 and fy / f1 == 5
sq(ST, 3,
   r'一條長 %s m、兩端固定的弦以 %d Hz 振動時，形成有 3 個波腹的駐波。弦上的波速保持不變。' % (sf(Ls, 2), f3),
   r'A string of length %s m fixed at both ends forms a stationary wave with 3 antinodes when it vibrates at %d Hz. The wave speed on the string remains unchanged.' % (sf(Ls, 2), f3),
   [P(1, 1, r'求弦能形成駐波的最低頻率。', r'Find the lowest frequency at which a stationary wave can form on the string.', r'$f_1=\dfrac{%d}{3}=%d$ Hz \quad 1A' % (f3, f1), r'$f_1=\dfrac{%d}{3}=%d$ Hz \quad 1A' % (f3, f1), '1A'),
    P(2, 3, r'一名學生把頻率調至 %d Hz，預期會看到駐波。解釋他會否看到清楚的駐波。' % fx, r'A student sets the frequency to %d Hz and expects to see a stationary wave. Explain whether he will see a clear stationary wave.' % fx,
      r'$\dfrac{%d}{%d}=3.5$，不是整數 \quad 1\\弦上要有 3.5 段，兩端不能同時是波節，所以不會看到清楚的駐波 \quad 1' % (fx, f1),
      r'$\dfrac{%d}{%d}=3.5$, not a whole number \quad 1\\The string would need 3.5 segments, so both ends cannot be nodes; no clear stationary wave is seen \quad 1' % (fx, f1), '1+1'),
    P(2, 2, r'弦以 %d Hz 振動時，求相鄰兩個波節的距離。' % fy, r'When the string vibrates at %d Hz, find the distance between adjacent nodes.' % fy,
      r'$\dfrac{%d}{%d}=5$，有 5 段 \quad 1M\\距離 $=\dfrac{%s}{5}=%s$ m \quad 1A' % (fy, f1, sf(Ls, 2), sf(Ls / 5, 2)), r'$\dfrac{%d}{%d}=5$, so there are 5 segments \quad 1M\\Distance $=\dfrac{%s}{5}=%s$ m \quad 1A' % (fy, f1, sf(Ls, 2), sf(Ls / 5, 2)), '1M+1A')])

# =====================================================================
# S：駐波的粒子運動（13 題）
# =====================================================================
f = 125
s(SP, 1, 2, 3,
  r'一條弦上形成頻率為 %d Hz 的駐波。求相繼兩次弦成一直線之間的時間間隔。' % f,
  r'A stationary wave of frequency %d Hz is formed on a string. Find the time interval between two successive instants at which the string is a straight line.' % f,
  r'$T=\dfrac{1}{%d}=%s$ s \quad 1M\\間隔 $=\dfrac{T}{2}=%s$ s \quad 1A' % (f, sf(1 / f, 3), sf(1 / (2 * f), 3)),
  r'$T=\dfrac{1}{%d}=%s$ s \quad 1M\\Interval $=\dfrac{T}{2}=%s$ s \quad 1A' % (f, sf(1 / f, 3), sf(1 / (2 * f), 3)))

A, f, t = 2.2, 10, 3.0
d = 4 * A * f * t
s(SP, 1, 2, 3,
  r'一條繩上形成頻率為 %d Hz 的駐波，波腹粒子的振幅為 %s cm。求波腹粒子在 %s s 內共移動的路程。' % (f, sf(A, 2), sf(t, 2)),
  r'A stationary wave of frequency %d Hz is formed on a rope. The amplitude of the antinode particles is %s cm. Find the total distance travelled by an antinode particle in %s s.' % (f, sf(A, 2), sf(t, 2)),
  r'周期數 $=%d\times%s=%d$，每周期 $4A=%s$ cm \quad 1M\\路程 $=%d\times%s=%s$ cm $=%s$ m \quad 1A' % (f, sf(t, 2), f * t, sf(4 * A, 2), f * t, sf(4 * A, 2), sf(d, 3), sf(d / 100, 3)),
  r'Number of periods $=%d\times%s=%d$, each $4A=%s$ cm \quad 1M\\Distance $=%d\times%s=%s$ cm $=%s$ m \quad 1A' % (f, sf(t, 2), f * t, sf(4 * A, 2), f * t, sf(4 * A, 2), sf(d, 3), sf(d / 100, 3)))

t1 = 0.015
f = 1 / (2 * t1)
s(SP, 1, 2, 3,
  r'一條弦上形成駐波。波腹粒子由最高位置移到最低位置需時 %s s。求駐波的頻率。' % sf(t1, 2),
  r'A stationary wave is formed on a string. A particle at an antinode takes %s s to move from its highest position to its lowest position. Find the frequency of the stationary wave.' % sf(t1, 2),
  r'$\dfrac{T}{2}=%s$ s，$T=%s$ s \quad 1M\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(t1, 2), sf(2 * t1, 2), sf(2 * t1, 2), sf(f, 3)),
  r'$\dfrac{T}{2}=%s$ s, $T=%s$ s \quad 1M\\$f=\dfrac{1}{%s}=%s$ Hz \quad 1A' % (sf(t1, 2), sf(2 * t1, 2), sf(2 * t1, 2), sf(f, 3)))

a = 2.5
s(SP, 1, 2, 3,
  r'兩列相同的行進波，振幅都是 %s mm，沿一條弦向相反方向傳播，形成駐波。求波腹粒子的最高位置與最低位置之間的距離。' % sf(a, 2),
  r'Two identical travelling waves, each of amplitude %s mm, travel in opposite directions along a string and form a stationary wave. Find the distance between the highest and the lowest positions of a particle at an antinode.' % sf(a, 2),
  r'波腹振幅 $=2\times%s=%s$ mm \quad 1M\\距離 $=2\times%s=%s$ mm \quad 1A' % (sf(a, 2), sf(2 * a, 2), sf(2 * a, 2), sf(4 * a, 2)),
  r'Antinode amplitude $=2\times%s=%s$ mm \quad 1M\\Distance $=2\times%s=%s$ mm \quad 1A' % (sf(a, 2), sf(2 * a, 2), sf(2 * a, 2), sf(4 * a, 2)))

dn, f = 0.45, 20
v = f * 2 * dn
s(SP, 2, 3, 4,
  r'一條繩上形成頻率為 %d Hz 的駐波，相鄰兩個波節相距 %s m。P 是一個波腹上的粒子，Q 是在 P 右方 %s m 處的粒子。寫出 P 與 Q 的相位關係，並求繩上波的速率。' % (f, sf(dn, 2), sf(dn, 2)),
  r'A stationary wave of frequency %d Hz is formed on a rope. Adjacent nodes are %s m apart. P is a particle at an antinode and Q is the particle %s m to the right of P. State the phase relationship between P and Q, and find the speed of the wave on the rope.' % (f, sf(dn, 2), sf(dn, 2)),
  r'Q 是相鄰的波腹，與 P 反相 \quad 1A\\$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS),
  r'Q is the adjacent antinode, in antiphase with P \quad 1A\\$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS))

aX, aY, yX = 6.0, 4.0, -4.5
yY = yX * aY / aX
s(SP, 2, 2, 3,
  r'一條弦上形成駐波。粒子 X 在波腹，振幅為 %s mm；粒子 Y 與 X 在同一段，振幅為 %s mm。在某一刻，X 的位移為 $%s$ mm（向上為正）。求此刻 Y 的位移。' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
  r'A stationary wave is formed on a string. Particle X is at an antinode with amplitude %s mm; particle Y is in the same segment with amplitude %s mm. At a certain instant the displacement of X is $%s$ mm (upward positive). Find the displacement of Y at this instant.' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
  r'同一段同相，位移與振幅成正比 \quad 1M\\$y_Y=%s\times\dfrac{%s}{%s}=%s$ mm \quad 1A' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)),
  r'Same segment, in phase: displacement is proportional to amplitude \quad 1M\\$y_Y=%s\times\dfrac{%s}{%s}=%s$ mm \quad 1A' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)))

aX, aY, yX = 3.0, 8.0, -2.4
yY = -yX * aY / aX
assert abs(yY - 6.4) < 1e-9
s(SP, 2, 2, 3,
  r'一條弦上形成駐波。粒子 X 振幅為 %s mm；粒子 Y 在與 X 相鄰的一段的波腹，振幅為 %s mm。在某一刻，X 的位移為 $%s$ mm（向上為正）。求此刻 Y 的位移。' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
  r'A stationary wave is formed on a string. Particle X has amplitude %s mm; particle Y is at the antinode of the segment adjacent to X, with amplitude %s mm. At a certain instant the displacement of X is $%s$ mm (upward positive). Find the displacement of Y at this instant.' % (sf(aX, 2), sf(aY, 2), sf(yX, 2)),
  r'相鄰段反相，位移方向相反，大小與振幅成正比 \quad 1M\\$y_Y=-(%s)\times\dfrac{%s}{%s}=+%s$ mm \quad 1A' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)),
  r'Adjacent segments are in antiphase: opposite direction, size proportional to amplitude \quad 1M\\$y_Y=-(%s)\times\dfrac{%s}{%s}=+%s$ mm \quad 1A' % (sf(yX, 2), sf(aY, 2), sf(aX, 2), sf(yY, 2)))

f, t = 8, 2.0
s(SP, 2, 2, 3,
  r'一條繩上形成頻率為 %d Hz 的駐波。在 $t=0$ 時，繩剛好成一直線。在 $0<t\le%s$ s 期間，繩成一直線多少次？' % (f, sf(t, 2)),
  r'A stationary wave of frequency %d Hz is formed on a rope. At $t=0$ the rope is just a straight line. How many times is the rope a straight line during $0<t\le%s$ s?' % (f, sf(t, 2)),
  r'每個周期成直線 2 次；周期數 $=%d\times%s=%d$ \quad 1M\\次數 $=2\times%d=%d$ \quad 1A' % (f, sf(t, 2), f * t, f * t, 2 * f * t),
  r'Twice per period; number of periods $=%d\times%s=%d$ \quad 1M\\Number of times $=2\times%d=%d$ \quad 1A' % (f, sf(t, 2), f * t, f * t, 2 * f * t))

Ls, n, f = 3.0, 5, 2.0
half = Ls / n
xP, xQ = 0.20, 1.50
assert phase(xP, xQ, half) == 'in' and loop_of(xQ, half) == 3
s(SP, 2, 3, 4,
  r'一條長 %s m、兩端固定的繩以 %s Hz 振動，形成有 %d 個波腹的駐波。粒子 P 與左端相距 %s m，粒子 Q 與左端相距 %s m。寫出 P 與 Q 的相位關係，並求 P 由最大位移移到平衡位置所需的時間。' % (sf(Ls, 2), sf(f, 2), n, sf(xP, 2), sf(xQ, 3)),
  r'A rope of length %s m fixed at both ends vibrates at %s Hz, forming a stationary wave with %d antinodes. Particle P is %s m and particle Q is %s m from the left end. State the phase relationship between P and Q, and find the time taken by P to move from maximum displacement to its equilibrium position.' % (sf(Ls, 2), sf(f, 2), n, sf(xP, 2), sf(xQ, 3)),
  r'每段長 $\dfrac{%s}{%d}=%s$ m；P 在第一段，Q 在第三段（%s m 至 %s m），同相 \quad 1A\\$T=\dfrac{1}{%s}=%s$ s \quad 1M\\時間 $=\dfrac{T}{4}=%s$ s \quad 1A' % (sf(Ls, 2), n, sf(half, 2), sf(2 * half, 2), sf(3 * half, 2), sf(f, 2), sf(1 / f, 2), sf(1 / (4 * f), 3)),
  r'Each segment is $\dfrac{%s}{%d}=%s$ m long; P is in the 1st segment and Q in the 3rd (%s m to %s m), so they are in phase \quad 1A\\$T=\dfrac{1}{%s}=%s$ s \quad 1M\\Time $=\dfrac{T}{4}=%s$ s \quad 1A' % (sf(Ls, 2), n, sf(half, 2), sf(2 * half, 2), sf(3 * half, 2), sf(f, 2), sf(1 / f, 2), sf(1 / (4 * f), 3)))

npass, dn = 50, 0.60
f = npass / 2
v = f * 2 * dn
s(SP, 2, 3, 4,
  r'一條繩上的駐波中，波腹粒子每秒經過平衡位置 %d 次，相鄰兩個波節相距 %s m。求繩上波的速率。' % (npass, sf(dn, 2)),
  r'In a stationary wave on a rope, an antinode particle passes through its equilibrium position %d times per second. Adjacent nodes are %s m apart. Find the speed of the wave on the rope.' % (npass, sf(dn, 2)),
  r'每個周期經過平衡位置 2 次，$f=\dfrac{%d}{2}=%d$ Hz \quad 1A\\$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (npass, f, sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS),
  r'It passes equilibrium twice per period, so $f=\dfrac{%d}{2}=%d$ Hz \quad 1A\\$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (npass, f, sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS))

a, f, t = 3.0, 60, 0.50
d = 4 * a * f * t
s(SP, 2, 2, 3,
  r'一條弦以 %d Hz 振動形成駐波。粒子 R 不在波腹，它的振幅為 %s mm。求 R 在 %s s 內共移動的路程。' % (f, sf(a, 2), sf(t, 2)),
  r'A string vibrates at %d Hz, forming a stationary wave. Particle R is not at an antinode; its amplitude is %s mm. Find the total distance travelled by R in %s s.' % (f, sf(a, 2), sf(t, 2)),
  r'周期數 $=%d\times%s=%d$，每周期 $4\times%s=%s$ mm \quad 1M\\路程 $=%d\times%s=%s$ mm \quad 1A' % (f, sf(t, 2), f * t, sf(a, 2), sf(4 * a, 2), f * t, sf(4 * a, 2), sf(d, 3)),
  r'Number of periods $=%d\times%s=%d$, each $4\times%s=%s$ mm \quad 1M\\Distance $=%d\times%s=%s$ mm \quad 1A' % (f, sf(t, 2), f * t, sf(a, 2), sf(4 * a, 2), f * t, sf(4 * a, 2), sf(d, 3)))

aX, yX, dXY, lam = 4.0, 3.0, 0.35, 0.70
assert abs(dXY - lam / 2) < 1e-12
s(SP, 3, 3, 4,
  r'一條繩上形成駐波，波長為 %s m。粒子 X 在波腹，振幅為 %s mm；粒子 Y 在 X 右方 %s m 處。在某一刻，X 的位移為 $+%s$ mm 並正向上運動（向上為正）。求此刻 Y 的位移，並寫出 Y 的運動方向。' % (sf(lam, 2), sf(aX, 2), sf(dXY, 2), sf(yX, 2)),
  r'A stationary wave of wavelength %s m is formed on a rope. Particle X is at an antinode with amplitude %s mm; particle Y is %s m to the right of X. At a certain instant X has displacement $+%s$ mm and is moving upwards (upward positive). Find the displacement of Y at this instant and state its direction of motion.' % (sf(lam, 2), sf(aX, 2), sf(dXY, 2), sf(yX, 2)),
  r'$%s$ m $=\dfrac{\lambda}{2}$，Y 是相鄰的波腹，振幅同為 %s mm，與 X 反相 \quad 1M\\位移 $=-%s$ mm \quad 1A\\向下運動 \quad 1A' % (sf(dXY, 2), sf(aX, 2), sf(yX, 2)),
  r'$%s$ m $=\dfrac{\lambda}{2}$, so Y is the adjacent antinode with the same amplitude %s mm, in antiphase with X \quad 1M\\Displacement $=-%s$ mm \quad 1A\\Moving downwards \quad 1A' % (sf(dXY, 2), sf(aX, 2), sf(yX, 2)))

Ls, n, f = 1.6, 4, 25
half = Ls / n
T = 1 / f
xP, xQ, t1 = 0.10, 1.30, 0.06
assert loop_of(xQ, half) == 4 and abs(t1 / T - 1.5) < 1e-12
s(SP, 3, 3, 4,
  r'一條長 %s m、兩端固定的弦以 %d Hz 振動，形成有 %d 個波腹的駐波。在 $t=0$ 時，所有粒子都在最大位移，與左端相距 %s m 的粒子 P 在平衡位置上方。與左端相距 %s m 的粒子 Q 在 $t=%s$ s 時在平衡位置上方還是下方？解釋你的答案。' % (sf(Ls, 2), f, n, sf(xP, 2), sf(xQ, 3), sf(t1, 2)),
  r'A string of length %s m fixed at both ends vibrates at %d Hz, forming a stationary wave with %d antinodes. At $t=0$ all particles are at maximum displacement, and particle P, %s m from the left end, is above the equilibrium position. Is particle Q, %s m from the left end, above or below the equilibrium position at $t=%s$ s? Explain your answer.' % (sf(Ls, 2), f, n, sf(xP, 2), sf(xQ, 3), sf(t1, 2)),
  r'每段 %s m；P 在第一段，Q 在第四段（%s m 至 %s m），兩者反相，$t=0$ 時 Q 在下方 \quad 1M\\$T=%s$ s，$%s$ s $=1.5T$，Q 到了另一個極端 \quad 1M\\所以 Q 在平衡位置上方 \quad 1A' % (sf(half, 2), sf(3 * half, 2), sf(4 * half, 2), sf(T, 2), sf(t1, 2)),
  r'Each segment is %s m; P is in the 1st segment and Q in the 4th (%s m to %s m), so they are in antiphase and Q is below at $t=0$ \quad 1M\\$T=%s$ s, $%s$ s $=1.5T$, so Q is at its other extreme \quad 1M\\So Q is above the equilibrium position \quad 1A' % (sf(half, 2), sf(3 * half, 2), sf(4 * half, 2), sf(T, 2), sf(t1, 2)))

# =====================================================================
# S：駐波的形成與計算（7 題）
# =====================================================================
dn, f = 0.22, 150
v = f * 2 * dn
s(ST, 1, 2, 3,
  r'一條弦上形成頻率為 %d Hz 的駐波，相鄰兩個波節相距 %d cm。求弦上波的速率。' % (f, round(dn * 100)),
  r'A stationary wave of frequency %d Hz is formed on a string. Adjacent nodes are %d cm apart. Find the speed of the wave on the string.' % (f, round(dn * 100)),
  r'$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS),
  r'$\lambda=2\times%s=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(dn, 2), sf(2 * dn, 2), f, sf(2 * dn, 2), sf(v, 2), MS))

Ls, n, f = 2.1, 3, 35
lam = 2 * Ls / n
v = f * lam
s(ST, 1, 2, 3,
  r'一條長 %s m、兩端固定的弦以 %d Hz 振動，形成有 %d 個波腹的駐波。求弦上波的速率。' % (sf(Ls, 2), f, n),
  r'A string of length %s m fixed at both ends vibrates at %d Hz, forming a stationary wave with %d antinodes. Find the speed of the wave on the string.' % (sf(Ls, 2), f, n),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), f, sf(lam, 2), sf(v, 2), MS))

Ls, v, n = 0.80, 96, 4
lam = 2 * Ls / n
f = v / lam
s(ST, 2, 2, 3,
  r'一條長 %s m 的弦兩端固定，弦上波的速率為 %d %s。求要形成有 %d 個波腹的駐波所需的頻率。' % (sf(Ls, 2), v, MS, n),
  r'A string of length %s m is fixed at both ends. The wave speed on the string is %d %s. Find the frequency needed to form a stationary wave with %d antinodes.' % (sf(Ls, 2), v, MS, n),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$f=\dfrac{%d}{%s}=%s$ Hz \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), v, sf(lam, 2), sf(f, 3)),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m \quad 1M\\$f=\dfrac{%d}{%s}=%s$ Hz \quad 1A' % (sf(Ls, 2), n, sf(lam, 2), v, sf(lam, 2), sf(f, 3)))

d26, f = 0.84, 50
half = d26 / 4
v = f * 2 * half
s(ST, 2, 3, 4,
  r'一條繩上形成頻率為 %d Hz 的駐波。由一端數起，第 2 個波腹與第 6 個波腹相距 %s m。求繩上波的波長及速率。' % (f, sf(d26, 2)),
  r'A stationary wave of frequency %d Hz is formed on a rope. Counting from one end, the 2nd and the 6th antinodes are %s m apart. Find the wavelength and the speed of the wave on the rope.' % (f, sf(d26, 2)),
  r'兩者之間有 4 個 $\dfrac{\lambda}{2}$：$\dfrac{\lambda}{2}=\dfrac{%s}{4}=%s$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(d26, 2), sf(half, 2), sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS),
  r'There are 4 half-wavelengths between them: $\dfrac{\lambda}{2}=\dfrac{%s}{4}=%s$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$v=%d\times%s=%s$ %s \quad 1A' % (sf(d26, 2), sf(half, 2), sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS))

fa, fb = 42, 56
f1 = fb - fa
s(ST, 2, 2, 3,
  r'一條兩端固定的弦，由低至高調較振動頻率，在 %d Hz 及 %d Hz 時相繼出現駐波，兩者之間沒有其他駐波。求 %d Hz 時駐波的波腹數目。' % (fa, fb, fb),
  r'The vibration frequency of a string fixed at both ends is raised gradually. Stationary waves appear at %d Hz and %d Hz in succession, with none in between. Find the number of antinodes of the stationary wave at %d Hz.' % (fa, fb, fb),
  r'最低頻率 $f_1=%d-%d=%d$ Hz \quad 1M\\波腹數目 $=\dfrac{%d}{%d}=%d$ \quad 1A' % (fb, fa, f1, fb, f1, fb // f1),
  r'Lowest frequency $f_1=%d-%d=%d$ Hz \quad 1M\\Number of antinodes $=\dfrac{%d}{%d}=%d$ \quad 1A' % (fb, fa, f1, fb, f1, fb // f1))

f, L0, n0, n1 = 45, 1.2, 3, 4
half = L0 / n0
v = f * 2 * half
dL = n1 * half - L0
s(ST, 3, 3, 4,
  r'一條弦的一端連接頻率為 %d Hz 的振動器，弦跨過一個可移動的支架。振動器與支架之間的弦長 %s m 時，形成有 %d 個波腹的駐波。求弦上波的速率；若要形成有 %d 個波腹的駐波（頻率及波速不變），弦長要增加多少？' % (f, sf(L0, 2), n0, n1),
  r'One end of a string is connected to a vibrator of frequency %d Hz and the string passes over a movable support. When the length between the vibrator and the support is %s m, a stationary wave with %d antinodes forms. Find the wave speed on the string. By how much must the length be increased to form a stationary wave with %d antinodes (frequency and wave speed unchanged)?' % (f, sf(L0, 2), n0, n1),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m，$v=%d\times%s=%s$ %s \quad 1A\\新長度 $=%d\times%s=%s$ m \quad 1M\\增加 %s m \quad 1A' % (sf(L0, 2), n0, sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS, n1, sf(half, 2), sf(n1 * half, 2), sf(dL, 2)),
  r'$\lambda=\dfrac{2\times%s}{%d}=%s$ m, $v=%d\times%s=%s$ %s \quad 1A\\New length $=%d\times%s=%s$ m \quad 1M\\Increase $=%s$ m \quad 1A' % (sf(L0, 2), n0, sf(2 * half, 2), f, sf(2 * half, 2), sf(v, 2), MS, n1, sf(half, 2), sf(n1 * half, 2), sf(dL, 2)))

Ls, df = 1.5, 12
v = 2 * Ls * df
s(ST, 3, 3, 4,
  r'一條長 %s m、兩端固定的弦以頻率 $f$ 振動時，形成有 5 個波腹的駐波；頻率增至 $f+%d$ Hz 時，形成有 6 個波腹的駐波。求 $f$ 及弦上波的速率。' % (sf(Ls, 2), df),
  r'A string of length %s m fixed at both ends forms a stationary wave with 5 antinodes at frequency $f$, and one with 6 antinodes at frequency $f+%d$ Hz. Find $f$ and the speed of the wave on the string.' % (sf(Ls, 2), df),
  r'最低頻率 $f_1=%d$ Hz \quad 1M\\$f=5\times%d=%d$ Hz \quad 1A\\$v=f_1\times2L=%d\times%s=%s$ %s \quad 1A' % (df, df, 5 * df, df, sf(2 * Ls, 2), sf(v, 2), MS),
  r'Lowest frequency $f_1=%d$ Hz \quad 1M\\$f=5\times%d=%d$ Hz \quad 1A\\$v=f_1\times2L=%d\times%s=%s$ %s \quad 1A' % (df, df, 5 * df, df, sf(2 * Ls, 2), sf(v, 2), MS))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert 'zh' in q and 'en' in q
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, q['zh']
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8, (tot, q['zh'])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({(SP, 'MC'): 33, (SP, 'SQ'): 20, (SP, 'S'): 13,
                             (ST, 'MC'): 17, (ST, 'SQ'): 10, (ST, 'S'): 7}), kinds
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 46 <= dd[2] <= 54 and 17 <= dd[3] <= 23, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(11 <= ans[k] <= 14 for k in 'ABCD'), ans
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert nfig >= 15, nfig
    return kinds, dd, ans


_selfcheck()
