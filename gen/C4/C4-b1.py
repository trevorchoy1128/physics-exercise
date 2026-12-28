# C4 新題批次 C4-b1：橫波與縱波（types）、描述波的物理量（terms）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401  （本批次沒有用到溫度計／燈泡）

TOPICS = {
    'types': {'zh': '橫波與縱波', 'en': 'Transverse and longitudinal waves'},
    'terms': {'zh': '描述波的物理量', 'en': 'Wave quantities'},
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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    ms = sf(m, n)
    if float(ms) >= 10:
        e += 1
        ms = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (ms, e)


MS = r'm s$^{-1}$'
CMS = r'cm s$^{-1}$'
KMS = r'km s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
U = 0.5   # 方格邊長（cm），x、y 同一長度 → 正方形


def arrowh(x1, x2, y, lab=None, pos='above', opt='thick'):
    s = r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y, x2, y)
    if lab:
        s += r'\node[%s,inner sep=4pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, (x1 + x2) / 2, y, lab)
    return s


def dimh(x1, x2, y, lab, pos='above'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};'
            % (x1, y, x2, y, pos, lab))


def wgraph(f, nx, ny, xlab, ylab, xt, yt, pts=(), arrow=None, extra='', grid=True, samples=240, x0=0.0, y0=0.0):
    """方格線圖。f(x) 以「格」為單位；xt={格: 標籤}（寫在方格底下）；yt={格: 標籤}；pts=[(標籤, x格, 位置)]。"""
    w, h = nx * U, ny * U
    b = r'\begin{scope}[shift={(%.3f,%.3f)}]' % (x0, y0)
    if grid:
        b += r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (U, -h, w, h)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (w + 0.45, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (-h - 0.05, h + 0.45, ylab)
    for i, lab in xt.items():
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (i * U, -h, lab)
    for j, lab in yt.items():
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (j * U, lab)
    co = ' '.join('(%.3f,%.3f)' % (nx * k / samples * U, f(nx * k / samples) * U) for k in range(samples + 1))
    b += r'\draw[thick] plot coordinates {%s};' % co
    for lab, xs, pos in pts:
        b += r'\fill (%.3f,%.3f) circle (1.7pt) node[%s,inner sep=2.5pt] {%s};' % (xs * U, f(xs) * U, pos, lab)
    if arrow:
        b += arrowh(w - 2.0, w - 0.3, h + 0.35, arrow[0], arrow[1] if len(arrow) > 1 else 'above')
    return b + extra + r'\end{scope}'


def sinf(lam, A, ph=0.0):
    return lambda x: A * math.sin(2 * math.pi * x / lam + ph)


def cosf(lam, A, ph=0.0):
    return lambda x: A * math.cos(2 * math.pi * x / lam + ph)


WT = {'zh': '波的傳播方向', 'en': 'direction of travel'}
XD = {'zh': '距離', 'en': 'distance'}
XT = {'zh': '時間', 'en': 'time'}
YD = {'zh': '位移', 'en': 'displacement'}


def spring(L, mode, y0=0.0, lam=3.0, amp=0.55, n=40, length=8.0, lab=None, hand=True, dims=None, wall=True, s=None):
    """軟彈簧（每個線圈畫成窄橢圓）。mode='T' 橫波、'L' 縱波。"""
    b = ''
    s = 0.62 * lam / (2 * math.pi)
    for i in range(n):
        x = 0.25 + i * length / (n - 1)
        if mode == 'T':
            xx, yy = x, y0 + amp * math.sin(2 * math.pi * (x - 0.25) / lam)
        else:
            xx, yy = x + s * math.sin(2 * math.pi * (x - 0.25) / lam), y0
        b += r'\draw[line width=0.5pt] (%.3f,%.3f) ellipse (0.055 and 0.28);' % (xx, yy)
    if wall:
        xw = 0.25 + length + 0.35
        b += r'\draw[line width=1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xw, y0 - 0.8, xw, y0 + 0.8)
        for k in range(6):
            yy = y0 - 0.75 + k * 0.3
            b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xw, yy, xw + 0.2, yy + 0.2)
        b += r'\draw[line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (0.25 + length + (s if mode == 'L' else 0) * 0, y0, xw, y0)
    if hand:
        if mode == 'T':
            b += r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (-0.45,%.3f) -- (-0.45,%.3f);' % (y0 - 0.65, y0 + 0.65)
        else:
            b += r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (-1.15,%.3f) -- (-0.2,%.3f);' % (y0, y0)
    if lab:
        b += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (-1.2 if mode == 'L' else -0.7, y0, lab)
    return b


def rows(L, n, sp, disp, labels, show=None):
    """上排：平衡位置；下排：某一刻的位置。disp：各粒子位移（向右為正，cm 圖上單位）。"""
    t = {'zh': ('平衡位置', '某一刻'), 'en': ('equilibrium positions', 'at an instant')}[L]
    b = PIC
    b += r'\node[left,font=\footnotesize] at (-0.3,1.2) {%s}; \node[left,font=\footnotesize] at (-0.3,0) {%s};' % t
    for i in range(n):
        x = i * sp
        b += r'\fill (%.3f,1.2) circle (2.2pt);' % x
        if labels and labels[i]:
            b += r'\node[above,inner sep=3pt] at (%.3f,1.2) {%s};' % (x, labels[i])
        b += r'\fill (%.3f,0) circle (2.2pt);' % (x + disp[i])
        b += r'\draw[gray,densely dotted] (%.3f,1.1) -- (%.3f,0.12);' % (x, x)
        if labels and labels[i]:
            b += r'\node[below,inner sep=3pt] at (%.3f,-0.05) {%s};' % (x + disp[i], labels[i])
    if show:
        b += show
    return b + END


def water(L, nx, lam, A, objs=(), arrow=True, depth=1.0, extra=''):
    """水面側面圖（不按比例）。objs=[(x, 'cork'/'gull'/'buoy', 標籤)]。"""
    f = lambda x: A * math.cos(2 * math.pi * x / lam)
    w = nx
    co = ' -- '.join('(%.3f,%.3f)' % (w * k / 200, f(w * k / 200)) for k in range(201))
    b = PIC + r'\fill[gray!18] %s -- (%.3f,%.3f) -- (0,%.3f) -- cycle;' % (co, w, -A - depth, -A - depth)
    b += r'\draw[thick] %s;' % co
    b += r'\draw[densely dashed,gray] (0,0) -- (%.3f,0);' % w
    for x, kind, lab in objs:
        y = f(x)
        if kind == 'cork':
            b += r'\fill[gray!70] (%.3f,%.3f) ellipse (0.22 and 0.12); \draw (%.3f,%.3f) ellipse (0.22 and 0.12);' % (x, y + 0.04, x, y + 0.04)
            b += r'\node[above,inner sep=4pt] at (%.3f,%.3f) {%s};' % (x, y + 0.12, lab)
        elif kind == 'buoy':
            b += r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw (%.3f,%.3f) -- (%.3f,%.3f);' % (
                x - 0.15, y - 0.12, x + 0.15, y + 0.28, x, y + 0.28, x, y + 0.6)
            b += r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (x, y + 0.6, x + 0.28, y + 0.5, x, y + 0.42)
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, y + 0.6, lab)
        elif kind == 'gull':
            b += r'\fill[gray!60] (%.3f,%.3f) ellipse (0.3 and 0.13);' % (x, y + 0.1)
            b += r'\draw (%.3f,%.3f) ellipse (0.3 and 0.13); \fill[gray!60] (%.3f,%.3f) circle (0.1); \draw (%.3f,%.3f) circle (0.1);' % (
                x, y + 0.1, x + 0.3, y + 0.28, x + 0.3, y + 0.28)
            b += r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (x + 0.39, y + 0.3, x + 0.55, y + 0.26, x + 0.39, y + 0.24)
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, y + 0.4, lab)
    if arrow:
        b += arrowh(w - 2.4, w - 0.4, A + 1.15, WT[L])
    return b + extra + END


def table(rows_, spec=None):
    """rows_：[[儲存格...], ...]，第一列為表頭。"""
    nc = len(rows_[0])
    spec = spec or '|' + '|'.join(['c'] * nc) + '|'
    s = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows_:
        s += ' & '.join(r) + r' \\ \hline '
    s += r'\end{tabular}}'
    return PIC + r'\node[inner sep=0pt] at (0,0) {%s};' % s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


# =====================================================================
# MC：橫波與縱波（33 題）
# =====================================================================
TY = 'types'

# t1 易
mc(TY, 1, r'下列哪一項是橫波的例子？', r'Which of the following is an example of a transverse wave?',
   ('把一條長繩的一端上下擺動，沿繩傳播的波', 'the wave travelling along a long rope when one end is moved up and down'),
   [('揚聲器在空氣中發出的聲波', 'the sound wave produced by a loudspeaker in air'),
    ('沿軟彈簧的軸來回推拉一端，沿彈簧傳播的波', 'the wave travelling along a slinky spring when one end is pushed and pulled along its axis'),
    ('地震時在地殼中最先到達的 P 波', 'the P wave, which arrives first in the Earth’s crust during an earthquake')], 'A',
   r'上下擺動繩的一端，繩上各點上下振動，與波向前傳播的方向垂直，所以是橫波。聲波、沿彈簧軸推拉產生的波及 P 波中，粒子都沿傳播方向來回振動，是縱波。',
   r'When one end of the rope is moved up and down, each point of the rope vibrates up and down, perpendicular to the direction of travel, so the wave is transverse. In a sound wave, the push-pull wave on a slinky and a P wave, particles vibrate back and forth along the direction of travel, so they are longitudinal.')

# t2 易
mc(TY, 1, r'下列哪一項正確描述縱波？', r'Which of the following correctly describes a longitudinal wave?',
   ('介質粒子的振動方向與波的傳播方向平行', 'The particles of the medium vibrate parallel to the direction of travel of the wave.'),
   [('介質粒子的振動方向與波的傳播方向垂直', 'The particles of the medium vibrate perpendicular to the direction of travel of the wave.'),
    ('介質粒子隨着波由波源移動到遠處', 'The particles of the medium move with the wave from the source to places far away.'),
    ('縱波只能在固體中傳播', 'A longitudinal wave can travel in solids only.')], 'B',
   r'縱波中粒子沿傳播方向（平行）來回振動。A 是橫波的定義；C 錯，粒子只在平衡位置附近振動，不會隨波移走；D 錯，聲波是縱波，可在空氣（氣體）中傳播。',
   r'In a longitudinal wave the particles vibrate back and forth parallel to the direction of travel. A describes a transverse wave; C is wrong because particles only vibrate about their equilibrium positions; D is wrong because sound, a longitudinal wave, travels in air (a gas).')

# t3 易
mc(TY, 1, r'一列波沿一條拉緊的繩由甲端傳到乙端。下列哪一項由甲端傳到乙端？',
   r'A wave travels along a stretched rope from end X to end Y. Which of the following is transferred from X to Y?',
   ('只有能量', 'energy only'),
   [('只有繩的物質', 'the material of the rope only'), ('能量和繩的物質', 'both energy and the material of the rope'),
    ('既沒有能量也沒有物質', 'neither energy nor the material of the rope')], 'C',
   r'波把能量由波源傳到遠處，但介質（繩）的各部分只在平衡位置附近振動，沒有被傳走。',
   r'A wave carries energy from the source to other places, but each part of the medium (the rope) only vibrates about its equilibrium position and is not carried along.')

# t4 易
mc(TY, 1, r'一隻海鷗停在平靜海面上。一列海浪向岸邊傳播並經過海鷗（不計風和水流）。下列哪一項最能描述海鷗的運動？',
   r'A seagull rests on a calm sea. Sea waves travel towards the shore and pass the seagull (ignore wind and currents). Which of the following best describes the motion of the seagull?',
   ('在原來位置附近上下起伏', 'It moves up and down about its original position.'),
   [('隨着海浪向岸邊移動', 'It moves towards the shore with the waves.'),
    ('先向岸邊移動，然後停下', 'It moves towards the shore and then stops.'),
    ('保持靜止不動', 'It stays at rest.')], 'D',
   r'海浪傳送能量而不傳送水。海鷗隨水面在原來位置附近上下起伏，不會被海浪帶到岸邊。',
   r'The waves transfer energy, not water. The seagull rises and falls with the water surface about its original position and is not carried to the shore.')

# t5 易
mc(TY, 1, r'一條軟彈簧平放在光滑地上。一名學生沿彈簧的軸線來回推拉彈簧的一端，產生一列波。這列波是',
   r'A slinky spring lies on a smooth floor. A student pushes and pulls one end of the spring back and forth along its axis, producing a wave. The wave is',
   ('縱波，彈簧線圈沿彈簧軸線來回振動。', 'a longitudinal wave; the coils vibrate back and forth along the axis of the spring.'),
   [('橫波，彈簧線圈沿彈簧軸線來回振動。', 'a transverse wave; the coils vibrate back and forth along the axis of the spring.'),
    ('縱波，彈簧線圈與彈簧軸線垂直地振動。', 'a longitudinal wave; the coils vibrate perpendicular to the axis of the spring.'),
    ('橫波，彈簧線圈與彈簧軸線垂直地振動。', 'a transverse wave; the coils vibrate perpendicular to the axis of the spring.')], 'A',
   r'手沿軸線推拉，線圈也沿軸線（即傳播方向）來回振動，形成密部和疏部，是縱波。',
   r'The hand moves along the axis, so the coils also vibrate along the axis (the direction of travel), forming compressions and rarefactions: a longitudinal wave.')

# t6 易
mc(TY, 1, r'下列哪些是機械波？\\(1) 水面上的水波\\(2) 空氣中的聲波\\(3) 結他弦線上的波',
   r'Which of the following are mechanical waves?\\(1) water waves on a water surface\\(2) sound waves in air\\(3) waves on a guitar string',
   st('123'), [st('1'), st('12'), st('13')], 'D',
   r'三者都要靠介質（水、空氣、弦線）的粒子振動來傳播，都是機械波。',
   r'All three need the vibration of the particles of a medium (water, air, the string) to travel, so all are mechanical waves.')

# t7 易
mc(TY, 1, r'在球場上，觀眾玩「人浪」：每名觀眾輪流站起然後坐下，人浪沿看台水平地傳播。若把人浪看成一列波，下列哪一項正確？',
   r'At a stadium, spectators make a “Mexican wave”: each spectator stands up and sits down in turn, and the wave travels horizontally along the stand. Treating it as a wave, which of the following is correct?',
   ('它是橫波，觀眾沒有沿看台移動。', 'It is a transverse wave and the spectators do not move along the stand.'),
   [('它是縱波，觀眾沒有沿看台移動。', 'It is a longitudinal wave and the spectators do not move along the stand.'),
    ('它是橫波，觀眾隨人浪沿看台移動。', 'It is a transverse wave and the spectators move along the stand with the wave.'),
    ('它是縱波，觀眾隨人浪沿看台移動。', 'It is a longitudinal wave and the spectators move along the stand with the wave.')], 'B',
   r'觀眾上下運動，人浪水平傳播，兩者互相垂直，所以是橫波；每名觀眾只在自己座位站起坐下，沒有沿看台移動。',
   r'The spectators move up and down while the wave travels horizontally; the two directions are perpendicular, so it is transverse. Each spectator stays at his or her own seat.')

# t22 易
mc(TY, 1, r'下列哪一項過程中，物質<b>沒有</b>由一處被傳送到另一處？'.replace('<b>', '').replace('</b>', ''),
   r'In which of the following processes is matter NOT carried from one place to another?',
   ('一個脈衝沿一條拉緊的繩傳播', 'a pulse travelling along a stretched rope'),
   [('河水由上游流到下游', 'river water flowing downstream'),
    ('空氣由氣球的開口噴出', 'air rushing out of the opening of a balloon'),
    ('一個皮球在地上滾動', 'a ball rolling along the ground')], 'C',
   r'脈衝是波，只把能量沿繩傳送，繩本身沒有移走。其餘三項都有物質（水、空氣、皮球）移動。',
   r'A pulse is a wave: it carries energy along the rope but the rope itself is not carried away. In the other three, matter (water, air, the ball) moves.')

# t28 易
mc(TY, 1, r'一名學生上下擺動一條長繩的一端，一列波沿繩向右傳播。下列哪一項沿繩向右移動？',
   r'A student moves one end of a long rope up and down, and a wave travels to the right along the rope. Which of the following moves to the right along the rope?',
   ('波形（波峰、波谷的位置）', 'the waveform (the positions of the crests and troughs)'),
   [('繩上的每一小段繩', 'every small section of the rope'),
    ('繫在繩上的一條絲帶', 'a ribbon tied to the rope'),
    ('學生的手', 'the student’s hand')], 'A',
   r'波峰和波谷（波形）向右移動，代表能量向右傳送；繩上各點及繫在繩上的絲帶只上下振動，手也只上下擺動。',
   r'The crests and troughs (the waveform) move to the right, showing that energy is transferred to the right. Each point of the rope and the ribbon only move up and down, and so does the hand.')

# t32 易
mc(TY, 1, r'一條長繩的一端繫着一個小鈴，另一端由一名學生拿着。學生把手上下擺動一次，一個脈衝沿繩傳播；脈衝到達另一端時，鈴響起來。這個現象顯示',
   r'A small bell is tied to one end of a long rope and a student holds the other end. The student moves the hand up and down once and a pulse travels along the rope. When the pulse reaches the other end, the bell rings. This shows that',
   ('脈衝把能量沿繩傳送到鈴。', 'the pulse carries energy along the rope to the bell.'),
   [('繩上的物質由手移到鈴。', 'the material of the rope moves from the hand to the bell.'),
    ('脈衝是縱波。', 'the pulse is a longitudinal wave.'),
    ('繩的每一點都向鈴移動了一段距離。', 'every point of the rope has moved some distance towards the bell.')], 'B',
   r'鈴響需要能量，能量由手經繩傳到鈴，但繩本身沒有移向鈴。手上下擺動，脈衝是橫波，所以 C 錯。',
   r'The bell needs energy to ring; energy goes from the hand to the bell through the rope, but the rope itself does not move towards the bell. The hand moves up and down, so the pulse is transverse and C is wrong.')

# ---- 中 ----
# t8 中：彈簧圖
def fig_t8(L):
    b = PIC + spring(L, 'T', 1.6, lam=3.2, amp=0.5, lab='X') + spring(L, 'L', -0.6, lam=2.7, lab='Y')
    return b + END


mc(TY, 2, r'下圖顯示兩條相同的軟彈簧 X 和 Y 上的波。圖中雙箭咀表示每條彈簧左端被手擺動的方向，右端固定在牆上。下列哪一項正確？',
   r'The figure shows waves on two identical slinky springs X and Y. The double-headed arrows show the direction in which the left end of each spring is moved by hand. The right ends are fixed to a wall. Which of the following is correct?',
   ('X 上的是橫波，Y 上的是縱波。', 'The wave on X is transverse and the wave on Y is longitudinal.'),
   [('X 上的是縱波，Y 上的是橫波。', 'The wave on X is longitudinal and the wave on Y is transverse.'),
    ('X 和 Y 上的都是橫波。', 'The waves on X and Y are both transverse.'),
    ('X 和 Y 上的都是縱波。', 'The waves on X and Y are both longitudinal.')], 'C',
   r'X：手與彈簧垂直地擺動，線圈上下振動，形成波峰和波谷，是橫波。Y：手沿彈簧軸線推拉，線圈疏密相間（密部和疏部），是縱波。',
   r'X: the hand moves perpendicular to the spring, the coils vibrate up and down and form crests and troughs, so it is transverse. Y: the hand moves along the axis, the coils are bunched and spread out (compressions and rarefactions), so it is longitudinal.',
   **figs(fig_t8))

# t9 中：粒子排圖
_disp9 = [0.32 * math.sin(2 * math.pi * i / 8) for i in range(13)]
mc(TY, 2, r'一列波在介質中向右傳播。下圖上排顯示介質中一些粒子的平衡位置，下排顯示波經過時這些粒子在某一刻的位置。下列哪一項正確？',
   r'A wave travels to the right through a medium. In the figure, the upper row shows the equilibrium positions of some particles of the medium, and the lower row shows their positions at an instant when the wave passes. Which of the following is correct?',
   ('這是縱波，粒子沿左右方向振動。', 'It is a longitudinal wave; the particles vibrate left and right.'),
   [('這是橫波，粒子沿左右方向振動。', 'It is a transverse wave; the particles vibrate left and right.'),
    ('這是縱波，粒子沿上下方向振動。', 'It is a longitudinal wave; the particles vibrate up and down.'),
    ('這是橫波，粒子沿上下方向振動。', 'It is a transverse wave; the particles vibrate up and down.')], 'D',
   r'各粒子只是左右偏離平衡位置（與傳播方向平行），形成粒子較密及較疏的區域，所以是縱波。',
   r'Each particle is displaced only to the left or right of its equilibrium position (parallel to the direction of travel), forming regions where particles are closer together and further apart, so it is a longitudinal wave.',
   **figs(rows, 13, 0.62, _disp9, None))

# t10 中
mc(TY, 2, r'下列哪些有關縱波的敘述正確？\\(1) 縱波有密部和疏部。\\(2) 介質粒子沿波的傳播方向來回振動。\\(3) 介質粒子隨着密部一起向前移動。',
   r'Which of the following statements about longitudinal waves are correct?\\(1) A longitudinal wave has compressions and rarefactions.\\(2) The particles of the medium vibrate back and forth along the direction of travel.\\(3) The particles of the medium move forward together with the compressions.',
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'(1)、(2) 正確。(3) 錯：向前移動的是密部（即波形和能量），粒子只在平衡位置附近來回振動。',
   r'(1) and (2) are correct. (3) is wrong: it is the compression (the waveform and energy) that moves forward; each particle only vibrates about its equilibrium position.')

# t11 中：S 波
mc(TY, 2, r'地震時，地殼中會產生 P 波（縱波）和 S 波（橫波）。科學家發現 S 波不能穿過液體，而 P 波可以。在一個遠離震央的觀測站，只錄得 P 波而沒有錄得 S 波。由此可推斷',
   r'In an earthquake, P waves (longitudinal) and S waves (transverse) are produced in the Earth’s crust. Scientists find that S waves cannot pass through liquids, while P waves can. At a station far from the epicentre, only P waves are recorded and no S waves arrive. It can be deduced that',
   ('波由震央到觀測站的途中，曾經過液體層。', 'on the way from the epicentre to the station, the waves have passed through a liquid layer.'),
   [('P 波不需要介質也可以傳播。', 'P waves can travel without a medium.'),
    ('S 波比 P 波傳得快，已經離開觀測站。', 'S waves travel faster than P waves and have already passed the station.'),
    ('途中只有固體，因為 S 波只可在液體中傳播。', 'only solids lie on the way, because S waves can travel in liquids only.')], 'A',
   r'S 波不能穿過液體，若途中有液體層，S 波便無法到達觀測站，但 P 波可以。P 波是機械波，需要介質，所以 B 錯；若 S 波已經過觀測站，觀測站應已錄得 S 波，所以 C 錯；D 與題目資料不符。',
   r'S waves cannot pass through liquids, so if there is a liquid layer on the way, the S waves cannot reach the station but the P waves can. P waves are mechanical and need a medium, so B is wrong; if the S waves had already passed the station, they would have been recorded, so C is wrong; D contradicts the given information.')

# t12 中：絲帶
mc(TY, 2, r'一條長繩水平放置，繩上繫着一條絲帶 R。一列連續橫波沿繩由左向右傳播並經過 R。在波經過的期間，絲帶 R',
   r'A long rope is horizontal and a ribbon R is tied to it. A continuous transverse wave travels along the rope from left to right and passes R. While the wave passes, the ribbon R',
   ('在原來位置附近上下振動，沒有向右移。', 'vibrates up and down about its original position without moving to the right.'),
   [('一面上下振動，一面慢慢向右移。', 'vibrates up and down while drifting slowly to the right.'),
    ('在原來位置附近左右振動。', 'vibrates left and right about its original position.'),
    ('隨波峰一起向右移動。', 'moves to the right together with a crest.')], 'B',
   r'橫波中繩上各點與傳播方向垂直地振動，即上下振動，並且只在平衡位置附近振動，沒有隨波向右移。',
   r'In a transverse wave each point of the rope vibrates perpendicular to the direction of travel, i.e. up and down, and only about its equilibrium position; it is not carried to the right.')

# t13 中
mc(TY, 2, r'一列水波由池塘中央向四周擴散。下列哪些敘述正確？\\(1) 水波把能量由中央傳到池邊。\\(2) 池中央的水被水波推到池邊。\\(3) 水面上的水粒子在平衡位置附近振動。',
   r'Water waves spread out from the centre of a pond. Which of the following statements are correct?\\(1) The waves carry energy from the centre to the edge of the pond.\\(2) Water at the centre is pushed to the edge of the pond by the waves.\\(3) Water particles at the surface vibrate about their equilibrium positions.',
   st('13'), [st('1'), st('12'), st('23')], 'C',
   r'波傳送能量但不傳送介質：(1)、(3) 正確，(2) 錯。',
   r'A wave transfers energy but not the medium: (1) and (3) are correct, (2) is wrong.')

# t14 中
mc(TY, 2, r'一列橫波沿一條拉緊的水平繩向東傳播。繩上的粒子可以沿下列哪些方向振動？\\(1) 上下（鉛垂方向）\\(2) 南北方向\\(3) 東西方向',
   r'A transverse wave travels east along a stretched horizontal rope. In which of the following directions may the particles of the rope vibrate?\\(1) up and down (vertical)\\(2) north–south\\(3) east–west',
   st('12'), [st('1'), st('3'), st('123')], 'D',
   r'橫波的粒子振動方向與傳播方向（東）垂直。上下和南北方向都與東方垂直，所以 (1)、(2) 都可以；東西方向與傳播方向平行，屬縱波。',
   r'In a transverse wave the particles vibrate perpendicular to the direction of travel (east). Both vertical and north–south directions are perpendicular to east, so (1) and (2) are possible; east–west is parallel to the direction of travel and would give a longitudinal wave.')

# t16 中：彈簧左右擺
mc(TY, 2, r'一條軟彈簧平放在光滑的水平地板上。一名學生在地板上把彈簧的一端左右擺動（擺動方向與彈簧垂直，並與地板平行），產生一列波。這列波是',
   r'A slinky spring lies on a smooth horizontal floor. A student moves one end of the spring from side to side on the floor (perpendicular to the spring and parallel to the floor), producing a wave. The wave is',
   ('橫波，因為線圈的振動方向與傳播方向垂直。', 'transverse, because the coils vibrate perpendicular to the direction of travel.'),
   [('縱波，因為線圈沒有上下振動。', 'longitudinal, because the coils do not vibrate up and down.'),
    ('縱波，因為線圈的振動方向與地板平行。', 'longitudinal, because the coils vibrate parallel to the floor.'),
    ('橫波，因為線圈的振動方向與傳播方向平行。', 'transverse, because the coils vibrate parallel to the direction of travel.')], 'A',
   r'判斷橫波或縱波要比較「振動方向」與「傳播方向」，與是否上下振動無關。線圈左右振動，與沿彈簧的傳播方向垂直，所以是橫波。',
   r'Whether a wave is transverse or longitudinal depends on comparing the direction of vibration with the direction of travel, not on whether the motion is up and down. The coils vibrate sideways, perpendicular to the direction of travel along the spring, so the wave is transverse.')

# t18 中：揚聲器
mc(TY, 2, r'一個揚聲器發出聲音，聲波向右傳播。揚聲器前面的空氣粒子怎樣運動？',
   r'A loudspeaker emits a sound and the sound wave travels to the right. How do the air particles in front of the loudspeaker move?',
   ('在平衡位置附近左右來回振動', 'They vibrate left and right about their equilibrium positions.'),
   [('在平衡位置附近上下振動', 'They vibrate up and down about their equilibrium positions.'),
    ('以聲速向右移動', 'They move to the right at the speed of sound.'),
    ('以聲速向右移動，然後返回揚聲器', 'They move to the right at the speed of sound and then return to the loudspeaker.')], 'B',
   r'聲波是縱波，空氣粒子沿傳播方向（左右）在平衡位置附近振動；以聲速向右移動的是密部和疏部，不是空氣粒子。',
   r'Sound is a longitudinal wave: air particles vibrate left and right (along the direction of travel) about their equilibrium positions. It is the compressions and rarefactions, not the air particles, that move at the speed of sound.')

# t19 中：一個周期後
_f19 = sinf(8, 2.2)
mc(TY, 2, r'下圖顯示一列橫波在時間 $t=0$ 沿一條長繩向右傳播時繩的形狀，P 是繩上一點。波的周期是 $T$。在 $t=T$ 時，P',
   r'The figure shows the shape of a long rope at time $t=0$ when a transverse wave travels to the right along it. P is a point on the rope. The period of the wave is $T$. At $t=T$, P',
   ('回到 $t=0$ 時的位置。', 'is back at its position at $t=0$.'),
   [('向右移動了一個波長。', 'has moved one wavelength to the right.'),
    ('向右移動了半個波長。', 'has moved half a wavelength to the right.'),
    ('位於平衡位置。', 'is at its equilibrium position.')], 'C',
   r'經過一個周期，每個粒子剛好完成一次完整振動，回到原來的位置；向右移動一個波長的是波形，不是 P。',
   r'In one period each particle completes exactly one oscillation and returns to its original position. It is the waveform, not P, that moves one wavelength to the right.',
   fig=PIC + wgraph(_f19, 20, 3, '', '', {}, {}, pts=[('P', 2.0, 'above')], arrow=(WT['zh'],), grid=False) + END,
   fig_en=PIC + wgraph(_f19, 20, 3, '', '', {}, {}, pts=[('P', 2.0, 'above')], arrow=(WT['en'],), grid=False) + END)
Q[-1]['fig_zh'] = Q[-1].pop('fig')

# t20 中
A20, lam20 = 2.0, 30.0
mc(TY, 2, r'一列橫波的振幅為 2.0 cm、波長為 30 cm。在 3 個周期內，繩上一點所走的總路程是多少？',
   r'A transverse wave has an amplitude of 2.0 cm and a wavelength of 30 cm. What is the total distance travelled by a point on the rope in 3 periods?',
   sf(3 * 4 * A20, 2) + ' cm', [sf(3 * 2 * A20, 2) + ' cm', sf(3 * lam20, 2) + ' cm', '0'], 'D',
   r'每個周期粒子走 $4A=8.0$ cm，3 個周期共走 $3\times8.0=%s$ cm。A：每周期只計 $2A$；B：把波形移動的距離 $3\lambda$ 當成粒子路程；C：位移為零但路程不為零。' % sf(24, 2),
   r'In each period a particle travels $4A=8.0$ cm, so in 3 periods it travels $3\times8.0=%s$ cm. A: only $2A$ per period; B: the distance moved by the waveform ($3\lambda$) is taken as the distance travelled by the particle; C: the displacement is zero but the distance travelled is not.' % sf(24, 2))

# t21 中
mc(TY, 2, r'一名學生拿着一條拉緊長繩的一端。下列哪一項會在繩上產生一個<i>脈衝</i>而不是一列連續波？'.replace('<i>', '').replace('</i>', ''),
   r'A student holds one end of a long stretched rope. Which of the following produces a pulse, rather than a continuous wave, on the rope?',
   ('把手迅速上下擺動一次', 'moving the hand up and down quickly once only'),
   [('以固定頻率不停上下擺動手', 'moving the hand up and down continuously at a fixed frequency'),
    ('以逐漸增加的頻率不停上下擺動手', 'moving the hand up and down continuously with increasing frequency'),
    ('以固定頻率不停左右擺動手', 'moving the hand from side to side continuously at a fixed frequency')], 'C',
   r'波源只振動一次產生脈衝；波源持續振動才產生連續波。A、B、D 都是持續振動。',
   r'A single disturbance of the source produces a pulse; a continuous vibration produces a continuous wave. A, B and D are all continuous vibrations.')

# t23 中
mc(TY, 2, r'地震時，P 波（縱波）比 S 波（橫波）傳得快。下列哪些敘述正確？\\(1) 遠處的觀測站會先錄得 P 波。\\(2) P 波經過時，岩石粒子沿 P 波的傳播方向來回振動。\\(3) S 波把震央的岩石帶到觀測站。',
   r'In an earthquake, P waves (longitudinal) travel faster than S waves (transverse). Which of the following statements are correct?\\(1) A distant station records the P waves first.\\(2) When the P waves pass, rock particles vibrate back and forth along the direction of travel of the P waves.\\(3) The S waves carry rock from the epicentre to the station.',
   st('12'), [st('1'), st('13'), st('123')], 'D',
   r'(1)：P 波較快，先到達。(2)：P 波是縱波，粒子沿傳播方向振動。(3) 錯：波只傳送能量，不傳送岩石。',
   r'(1): P waves are faster and arrive first. (2): P waves are longitudinal, so particles vibrate along the direction of travel. (3) is wrong: waves transfer energy, not rock.')

# t25 中：密部至疏部
mc(TY, 2, r'一列縱波沿一條軟彈簧傳播，相鄰兩個密部中心相距 36 cm。一個密部中心與最接近它的疏部中心相距多少？',
   r'A longitudinal wave travels along a slinky spring. The centres of two adjacent compressions are 36 cm apart. What is the distance between the centre of a compression and the centre of the nearest rarefaction?',
   '18 cm', ['9.0 cm', '36 cm', '72 cm'], 'B',
   r'相鄰密部中心相距一個波長 $\lambda=36$ cm；密部中心與相鄰疏部中心相距 $\dfrac{\lambda}{2}=18$ cm。A：誤用 $\dfrac{\lambda}{4}$；C：誤以為相距一個波長。',
   r'Adjacent compression centres are one wavelength apart: $\lambda=36$ cm. A compression centre and the adjacent rarefaction centre are $\dfrac{\lambda}{2}=18$ cm apart. A: $\dfrac{\lambda}{4}$ used; C: taken as one wavelength.')

# t26 中：縱波位移–距離圖意義
mc(TY, 2, r'縱波的位移–距離圖中，縱軸的「位移」是指',
   r'In the displacement–distance graph of a longitudinal wave, the “displacement” on the vertical axis refers to',
   ('粒子沿傳播方向偏離其平衡位置的位移。', 'the displacement of a particle from its equilibrium position along the direction of travel.'),
   [('粒子與傳播方向垂直地偏離平衡位置的位移。', 'the displacement of a particle from its equilibrium position perpendicular to the direction of travel.'),
    ('波由波源出發後移動的距離。', 'the distance moved by the wave from the source.'),
    ('粒子在一個周期內所走的路程。', 'the distance travelled by a particle in one period.')], 'A',
   r'縱波中粒子沿傳播方向振動，所以圖中「位移」是粒子沿傳播方向（例如以向右為正）偏離平衡位置的位移，只是畫在縱軸上，並不表示粒子上下運動。',
   r'In a longitudinal wave particles vibrate along the direction of travel, so the “displacement” is the displacement along the direction of travel (e.g. taking rightwards as positive). It is only plotted on the vertical axis; it does not mean the particles move up and down.')

# t29 中：人浪速率
d29, dt29 = 0.55, 0.050
mc(TY, 2, r'在一場球賽中，觀眾玩「人浪」。相鄰兩個座位相距 0.55 m，每名觀眾在他左邊的觀眾站起後 0.050 s 站起。人浪的傳播速率是多少？',
   r'At a ball game, spectators make a “Mexican wave”. Adjacent seats are 0.55 m apart, and each spectator stands up 0.050 s after the spectator on the left. What is the speed of the Mexican wave?',
   sf(d29 / dt29, 2) + ' ' + MS, [sf(d29 * dt29, 2) + ' ' + MS, sf(dt29 / d29, 2) + ' ' + MS, sf(d29 / dt29 / 2, 2) + ' ' + MS], 'B',
   r'人浪每 0.050 s 前進一個座位：$v=\dfrac{0.55}{0.050}=%s$ m s$^{-1}$。A：距離乘時間；C：時間除以距離；D：多除了 2。' % sf(d29 / dt29, 2),
   r'The wave advances one seat every 0.050 s: $v=\dfrac{0.55}{0.050}=%s$ m s$^{-1}$. A: distance multiplied by time; C: time divided by distance; D: wrongly divided by 2.' % sf(d29 / dt29, 2))

# t30 中
mc(TY, 2, r'下列哪些敘述正確？\\(1) 同一條軟彈簧可以傳播橫波，也可以傳播縱波。\\(2) 波源振動的方向決定所產生的波是橫波還是縱波。\\(3) 水波槽中的水波把起波器附近的水送到水波槽的另一端。',
   r'Which of the following statements are correct?\\(1) The same slinky spring can carry both transverse and longitudinal waves.\\(2) The direction of vibration of the source decides whether the wave produced is transverse or longitudinal.\\(3) Water waves in a ripple tank carry water near the dipper to the other end of the tank.',
   st('12'), [st('1'), st('2'), st('23')], 'C',
   r'(1)：左右擺動彈簧產生橫波，沿軸推拉產生縱波。(2)：波源與傳播方向垂直地振動產生橫波，平行地振動產生縱波。(3) 錯：波不傳送介質。',
   r'(1): moving the slinky sideways gives a transverse wave; pushing and pulling along the axis gives a longitudinal wave. (2): a source vibrating perpendicular to the direction of travel gives a transverse wave; parallel gives a longitudinal wave. (3) is wrong: waves do not carry the medium.')

# ---- 難 ----
# t17 難
mc(TY, 3, r'下列哪些敘述正確？\\(1) 在橫波中，粒子與波的傳播方向垂直地振動。\\(2) 縱波只可在固體中傳播。\\(3) 縱波可以在空氣中傳播。',
   r'Which of the following statements are correct?\\(1) In a transverse wave, the particles vibrate perpendicular to the direction of travel.\\(2) Longitudinal waves can travel in solids only.\\(3) Longitudinal waves can travel in air.',
   st('13'), [st('1'), st('12'), st('123')], 'A',
   r'(1) 是橫波的定義。聲波是縱波，可在固體、液體及氣體中傳播，所以 (2) 錯、(3) 正確。',
   r'(1) is the definition of a transverse wave. Sound is a longitudinal wave and travels in solids, liquids and gases, so (2) is wrong and (3) is correct.')

# t27 難：能量證據
mc(TY, 3, r'一名學生說：「波經過時，水粒子沒有隨波向前移動，所以水波沒有傳送任何東西。」下列哪一項觀察最能說明這句說話是錯的？',
   r'A student says, “When a wave passes, the water particles do not move forward with the wave, so water waves transfer nothing.” Which of the following observations best shows that the statement is wrong?',
   ('水波到達池邊時，令原本靜止的浮標上下振動起來', 'When the waves reach the edge of the pond, a buoy originally at rest there starts to move up and down.'),
   [('水波經過時，水面上的樹葉沒有向池邊移動', 'When the waves pass, a leaf on the water does not move towards the edge.'),
    ('水波的波峰之間的距離保持不變', 'The distance between the crests of the waves stays the same.'),
    ('在水波中，水粒子上下振動', 'In water waves, the water particles move up and down.')], 'C',
   r'靜止的浮標開始振動，得到動能和勢能，顯示水波把能量由波源傳到池邊。A、D 只說明物質沒有被傳送；B 與能量傳送無關。',
   r'The buoy, originally at rest, starts to move and gains kinetic and potential energy, showing that the waves carry energy from the source to the edge. A and D only show that matter is not transferred; B has nothing to do with energy transfer.')

# t31 難：浮木 5 個周期
A31 = 3.0
mc(TY, 3, r'一塊浮木浮在水面上，在 $t=0$ 時位於波峰。水波的振幅是 3.0 cm，周期是 $T$。由 $t=0$ 至 $t=5T$，浮木相對 $t=0$ 時位置的位移大小及所走的總路程分別是多少？',
   r'A piece of wood floats on water and is at a crest at $t=0$. The water wave has amplitude 3.0 cm and period $T$. From $t=0$ to $t=5T$, what are the magnitude of the displacement of the wood from its position at $t=0$, and the total distance it travels?',
   ('位移 0；路程 60 cm', 'displacement 0; distance 60 cm'),
   [('位移 0；路程 30 cm', 'displacement 0; distance 30 cm'),
    ('位移 6.0 cm；路程 60 cm', 'displacement 6.0 cm; distance 60 cm'),
    ('位移 15 cm；路程 15 cm', 'displacement 15 cm; distance 15 cm')], 'D',
   r'經過整數個周期，浮木回到波峰，位移為零。每周期走 $4A=12$ cm，5 個周期走 $5\times12=%s$ cm。A：每周期只計 $2A$；B：誤以為浮木到了波谷（波峰至波谷相距 $2A$）；C：把振幅乘 5。' % sf(5 * 4 * A31, 2),
   r'After a whole number of periods the wood is back at the crest, so the displacement is zero. It travels $4A=12$ cm per period, i.e. $5\times12=%s$ cm in 5 periods. A: only $2A$ per period; B: wrongly taken as being at a trough ($2A$ below the crest); C: amplitude multiplied by 5.' % sf(5 * 4 * A31, 2))
assert 5 * 4 * A31 == 60

# t33 難：縱波兩粒子距離
sep0, dP, dQ = 4.0, -1.5, 1.0
sep = sep0 - dP + dQ
mc(TY, 3, r'一列縱波沿一條軟彈簧傳播。線圈 P 和 Q 相鄰，在平衡位置時 Q 在 P 右方 4.0 mm。在某一刻，P 偏離平衡位置向左 1.5 mm，Q 偏離平衡位置向右 1.0 mm。此刻 P 和 Q 相距多少？',
   r'A longitudinal wave travels along a slinky spring. Coils P and Q are adjacent; at their equilibrium positions Q is 4.0 mm to the right of P. At an instant, P is displaced 1.5 mm to the left of its equilibrium position and Q is displaced 1.0 mm to the right of its equilibrium position. What is the separation of P and Q at this instant?',
   sf(sep, 2) + ' mm', [sf(sep0 - 1.5 - 1.0, 2) + ' mm', sf(sep0 + 1.5 - 1.0, 2) + ' mm', sf(sep0 - 1.5 + 1.0, 2) + ' mm'], 'B',
   r'P 向左移、Q 向右移，兩者分開：距離 $=4.0+1.5+1.0=%s$ mm（附近是疏部）。A：把兩個位移都減去；C、D：只把其中一個位移的方向弄錯。' % sf(sep, 2),
   r'P moves left and Q moves right, so they separate: distance $=4.0+1.5+1.0=%s$ mm (a rarefaction is nearby). A: both displacements subtracted; C, D: the direction of one displacement taken wrongly.' % sf(sep, 2))
assert abs(sep - 6.5) < 1e-9

# t34 難：P、S 波距離
vP, vS, gap = 8.0, 4.5, 35.0
d34 = gap / (1 / vS - 1 / vP)
mc(TY, 3, r'地震時，P 波以 8.0 km s$^{-1}$、S 波以 4.5 km s$^{-1}$ 在地殼中傳播。一個觀測站錄得 S 波比 P 波遲 35 s 到達。觀測站與震源相距多少？',
   r'In an earthquake, P waves travel at 8.0 km s$^{-1}$ and S waves at 4.5 km s$^{-1}$ in the Earth’s crust. A station records the S waves arriving 35 s after the P waves. How far is the station from the source of the earthquake?',
   sf(d34, 2) + ' km', [sf(gap * (vP - vS), 3) + ' km', sf(gap * vP, 2) + ' km', sf(gap * vS, 3) + ' km'], 'C',
   r'$\dfrac{d}{4.5}-\dfrac{d}{8.0}=35$，$d=\dfrac{35}{\frac{1}{4.5}-\frac{1}{8.0}}=%s$ km。A：誤用 $35\times(8.0-4.5)$；B：$35\times8.0$；D：$35\times4.5$。' % sf(d34, 2),
   r'$\dfrac{d}{4.5}-\dfrac{d}{8.0}=35$, so $d=\dfrac{35}{\frac{1}{4.5}-\frac{1}{8.0}}=%s$ km. A: $35\times(8.0-4.5)$ wrongly used; B: $35\times8.0$; D: $35\times4.5$.' % sf(d34, 2))
assert abs(d34 - 360) < 1e-6

# t35 難
mc(TY, 3, r'下列哪些情況會產生縱波？\\(1) 音叉的叉臂在空氣中來回振動\\(2) 用鎚沿一條長金屬棒的長度方向敲打棒的一端\\(3) 把一條拉緊的繩的一端左右擺動',
   r'In which of the following situations is a longitudinal wave produced?\\(1) the prongs of a tuning fork vibrating back and forth in air\\(2) a hammer hitting one end of a long metal rod along the length of the rod\\(3) one end of a stretched rope being moved from side to side',
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'(1)：叉臂推壓空氣，產生沿傳播方向的密部和疏部（聲波），是縱波。(2)：沿棒的長度方向敲打，棒的粒子沿棒來回振動，是縱波。(3)：繩與傳播方向垂直地振動，是橫波。',
   r'(1): the prongs push and pull the air, producing compressions and rarefactions along the direction of travel (sound), a longitudinal wave. (2): hitting along the length makes the particles of the rod vibrate along the rod, a longitudinal wave. (3): the rope vibrates perpendicular to the direction of travel, a transverse wave.')

# =====================================================================
# MC：描述波的物理量（17 題）
# =====================================================================
TM = 'terms'

# T1 易
mc(TM, 1, r'下列哪一項是波長的定義？', r'Which of the following is the definition of wavelength?',
   ('兩個相鄰而同相的粒子之間的距離', 'the distance between two adjacent particles that are in phase'),
   [('一個波峰與相鄰波谷之間的水平距離', 'the horizontal distance between a crest and an adjacent trough'),
    ('一個粒子在一個周期內所走的路程', 'the distance travelled by a particle in one period'),
    ('一個波峰與一個波谷之間的鉛垂距離', 'the vertical distance between a crest and a trough')], 'A',
   r'波長是兩個相鄰同相粒子之間的距離（例如相鄰兩個波峰）。B 只是半個波長；C 是 $4A$；D 是 $2A$。',
   r'Wavelength is the distance between two adjacent particles in phase (e.g. two adjacent crests). B is only half a wavelength; C is $4A$; D is $2A$.')

# T2 易
T2_ = 0.40
mc(TM, 1, r'水面上一個浮標隨水波上下振動，每完成一次完整振動需時 0.40 s。水波的頻率是多少？',
   r'A buoy on the water moves up and down with the water waves. It takes 0.40 s to complete one full oscillation. What is the frequency of the water waves?',
   sf(1 / T2_, 2) + ' Hz', ['0.40 Hz', sf(1 / T2_ / 2, 3) + ' Hz', sf(1 / (T2_ / 10), 2) + ' Hz'], 'B',
   r'$f=\dfrac{1}{T}=\dfrac{1}{0.40}=%s$ Hz。A：把周期當成頻率；C：多除了 2；D：把 0.40 當成 0.040。' % sf(1 / T2_, 2),
   r'$f=\dfrac{1}{T}=\dfrac{1}{0.40}=%s$ Hz. A: the period is taken as the frequency; C: wrongly divided by 2; D: 0.40 taken as 0.040.' % sf(1 / T2_, 2))

# T3 易：讀波長、振幅
_f3 = sinf(8, 3)
def fig_T3(L):
    xt = {i: str(5 * i) for i in range(0, 21, 4)}
    yt = {2: '2', 0: '0', -2: '$-2$'}
    return PIC + wgraph(_f3, 20, 4, XD[L] + ' / cm', YD[L] + ' / cm', xt, yt) + END


mc(TM, 1, r'下圖是一列沿繩傳播的橫波在某一刻的位移–距離圖。這列波的波長和振幅分別是多少？',
   r'The figure is the displacement–distance graph of a transverse wave travelling along a rope at an instant. What are the wavelength and the amplitude of the wave?',
   ('波長 40 cm，振幅 3 cm', 'wavelength 40 cm, amplitude 3 cm'),
   [('波長 20 cm，振幅 3 cm', 'wavelength 20 cm, amplitude 3 cm'),
    ('波長 40 cm，振幅 6 cm', 'wavelength 40 cm, amplitude 6 cm'),
    ('波長 80 cm，振幅 6 cm', 'wavelength 80 cm, amplitude 6 cm')], 'D',
   r'相鄰兩個波峰相距 8 格，每格 5 cm，$\lambda=40$ cm；波峰離平衡位置 3 格，每格 1 cm，振幅 3 cm。A：把波峰至相鄰波谷當成波長；B、C：把波峰至波谷的鉛垂距離（6 cm）當成振幅。',
   r'Adjacent crests are 8 squares apart and each square is 5 cm, so $\lambda=40$ cm. A crest is 3 squares (1 cm each) from the equilibrium position, so the amplitude is 3 cm. A: crest-to-adjacent-trough distance taken as the wavelength; B, C: the crest-to-trough vertical distance (6 cm) taken as the amplitude.',
   **figs(fig_T3))

# T4 易：單位換算
f4, l4 = 15, 4.0
mc(TM, 1, r'一個振動器以 15 Hz 的頻率在水波槽中產生水波，水波的波長是 4.0 cm。水波的速率是多少？',
   r'A vibrator produces water waves of frequency 15 Hz in a ripple tank. The wavelength of the water waves is 4.0 cm. What is the speed of the water waves?',
   sf(f4 * l4 / 100, 2) + ' ' + MS, [sf(f4 * l4, 2) + ' ' + MS, sf(f4 / l4, 3) + ' ' + MS, sf(l4 / f4, 2) + ' ' + MS], 'C',
   r'$v=f\lambda=15\times0.040=%s$ m s$^{-1}$。A：沒有把 cm 換成 m；B：用 $\dfrac{f}{\lambda}$ 而且 $\lambda$ 以 cm 代入；D：用 $\dfrac{\lambda}{f}$ 而且 $\lambda$ 以 cm 代入。' % sf(f4 * l4 / 100, 2),
   r'$v=f\lambda=15\times0.040=%s$ m s$^{-1}$. A: cm not converted to m; B: $\dfrac{f}{\lambda}$ used with $\lambda$ in cm; D: $\dfrac{\lambda}{f}$ used with $\lambda$ in cm.' % sf(f4 * l4 / 100, 2))

# T15 易
n15, t15 = 1500, 5 * 60
mc(TM, 1, r'一個振動器在一條弦線上產生橫波。5 分鐘內共有 1500 個波峰經過弦線上某一點。這列波的周期是多少？',
   r'A vibrator produces a transverse wave on a string. In 5 minutes, 1500 crests pass a certain point on the string. What is the period of the wave?',
   sf(t15 / n15, 2) + ' s', [sf(n15 / t15, 2) + ' s', sf(5 / n15, 2) + ' s', sf(n15 / 5, 2) + ' s'], 'B',
   r'$f=\dfrac{1500}{300}=%s$ Hz，$T=\dfrac{1}{f}=%s$ s。A：把頻率當成周期；C：沒有把分鐘換成秒；D：$\dfrac{1500}{5}$。' % (sf(n15 / t15, 2), sf(t15 / n15, 2)),
   r'$f=\dfrac{1500}{300}=%s$ Hz and $T=\dfrac{1}{f}=%s$ s. A: frequency taken as period; C: minutes not converted to seconds; D: $\dfrac{1500}{5}$.' % (sf(n15 / t15, 2), sf(t15 / n15, 2)))

# T5 中
mc(TM, 2, r'一個振動器在一條拉緊的弦線上產生橫波。若把振動器的頻率加倍，而弦線及其張力不變，波速及波長會怎樣改變？',
   r'A vibrator produces a transverse wave on a stretched string. If the frequency of the vibrator is doubled while the string and its tension are unchanged, how do the wave speed and the wavelength change?',
   ('波速不變，波長減半', 'wave speed unchanged, wavelength halved'),
   [('波速加倍，波長不變', 'wave speed doubled, wavelength unchanged'),
    ('波速不變，波長加倍', 'wave speed unchanged, wavelength doubled'),
    ('波速加倍，波長減半', 'wave speed doubled, wavelength halved')], 'D',
   r'波速由介質（弦線及張力）決定，所以不變；$\lambda=\dfrac{v}{f}$，$f$ 加倍，$\lambda$ 減半。A、C、D 之誤在以為改變頻率會改變波速，或弄錯 $\lambda$ 與 $f$ 的關係。'.replace('A、C、D', 'A、B、C'),
   r'The wave speed is decided by the medium (the string and its tension), so it is unchanged. $\lambda=\dfrac{v}{f}$, so doubling $f$ halves $\lambda$. A, B and C wrongly assume the speed changes with frequency or reverse the relation between $\lambda$ and $f$.')

# T6 中
mc(TM, 2, r'一名學生以相同頻率擺動一條長繩的一端，但擺動的幅度比之前大。與之前比較，下列哪些量<b>不變</b>？\\(1) 波速\\(2) 波長\\(3) 振幅'.replace('<b>', '').replace('</b>', ''),
   r'A student moves one end of a long rope at the same frequency as before but with a larger swing. Compared with before, which of the following quantities remain UNCHANGED?\\(1) wave speed\\(2) wavelength\\(3) amplitude',
   st('12'), [st('1'), st('3'), st('123')], 'A',
   r'波速由繩決定，不變；頻率不變，所以 $\lambda=\dfrac{v}{f}$ 也不變。手擺動幅度大了，振幅增大。',
   r'The wave speed depends on the rope and is unchanged; the frequency is unchanged, so $\lambda=\dfrac{v}{f}$ is also unchanged. The larger swing increases the amplitude.')

# T7 中
mc(TM, 2, r'一條輕繩接着一條較重的繩。一列橫波由輕繩傳入重繩，在重繩中的波速較慢。波由輕繩進入重繩時，頻率和波長怎樣改變？',
   r'A light rope is joined to a heavier rope. A transverse wave travels from the light rope into the heavy rope, where the wave speed is lower. When the wave enters the heavy rope, how do the frequency and the wavelength change?',
   ('頻率不變，波長減少', 'frequency unchanged, wavelength decreases'),
   [('頻率減少，波長不變', 'frequency decreases, wavelength unchanged'),
    ('頻率不變，波長增加', 'frequency unchanged, wavelength increases'),
    ('頻率減少，波長減少', 'frequency decreases, wavelength decreases')], 'B',
   r'頻率由波源決定，進入另一介質時不變；$\lambda=\dfrac{v}{f}$，$v$ 減少，所以 $\lambda$ 減少。',
   r'The frequency is decided by the source and does not change when the wave enters another medium. $\lambda=\dfrac{v}{f}$ and $v$ decreases, so $\lambda$ decreases.')

# T8 中
mc(TM, 2, r'一名學生在同一條繩上用不同頻率 $f$ 產生橫波，並量度每次的波長 $\lambda$（繩的張力不變）。以下哪一幅線圖會是一條穿過原點的直線？',
   r'A student produces transverse waves of different frequencies $f$ on the same rope and measures the wavelength $\lambda$ each time (the tension of the rope is unchanged). Which of the following graphs would be a straight line through the origin?',
   (r'$\lambda$ 對 $\dfrac{1}{f}$ 的線圖', r'a graph of $\lambda$ against $\dfrac{1}{f}$'),
   [(r'$\lambda$ 對 $f$ 的線圖', r'a graph of $\lambda$ against $f$'),
    (r'$\lambda^2$ 對 $f$ 的線圖', r'a graph of $\lambda^2$ against $f$'),
    (r'$\lambda$ 對 $f^2$ 的線圖', r'a graph of $\lambda$ against $f^2$')], 'C',
   r'波速不變：$\lambda=v\times\dfrac{1}{f}$，所以 $\lambda$ 與 $\dfrac{1}{f}$ 成正比，線圖是穿過原點的直線，斜率為 $v$。$\lambda$ 對 $f$ 的線圖是曲線（反比）。',
   r'The wave speed is constant: $\lambda=v\times\dfrac{1}{f}$, so $\lambda$ is directly proportional to $\dfrac{1}{f}$ and the graph is a straight line through the origin with slope $v$. A graph of $\lambda$ against $f$ is a curve (inverse proportion).')

# T9 中：PQ 1.5λ
_f9 = sinf(8, 2.0)
def fig_T9(L):
    b = PIC + wgraph(_f9, 18, 2.6, XD[L], '', {}, {}, pts=[('P', 2, 'below'), ('Q', 14, 'below')], grid=False)
    b += r'\draw[gray,densely dashed] (1.0,1.0) -- (1.0,2.0) (7.0,-1.0) -- (7.0,2.0);'
    b += dimh(1.0, 7.0, 1.8, '45 cm')
    return b + END


mc(TM, 2, r'下圖顯示一列橫波在某一刻的位移–距離圖。P 位於波峰，Q 位於波谷，兩者的水平距離為 45 cm。這列波的波長是多少？',
   r'The figure shows the displacement–distance graph of a transverse wave at an instant. P is at a crest and Q is at a trough, and their horizontal separation is 45 cm. What is the wavelength of the wave?',
   '30 cm', ['15 cm', '22.5 cm', '45 cm'], 'D',
   r'由 P 到 Q 共有 1.5 個波長：$\lambda=\dfrac{45}{1.5}=30$ cm。A：誤以為有 3 個波長；B：誤以為有 2 個波長；C：誤以為只有 1 個波長。',
   r'There are 1.5 wavelengths from P to Q: $\lambda=\dfrac{45}{1.5}=30$ cm. A: taken as 3 wavelengths; B: taken as 2 wavelengths; C: taken as 1 wavelength.',
   **figs(fig_T9))

# T10 中：位移–時間圖
_f10 = sinf(8, 2.0)
l10, T10_ = 2.0, 0.8
def fig_T10(L):
    xt = {i: ('%.1f' % (0.1 * i)) if i else '0' for i in range(0, 17, 2)}
    yt = {2: '2', 0: '0', -2: '$-2$'}
    return PIC + wgraph(_f10, 16, 3, XT[L] + ' / s', YD[L] + ' / cm', xt, yt) + END


mc(TM, 2, r'一列橫波沿一條繩傳播，波長為 2.0 m。下圖是繩上一點的位移–時間圖。這列波的速率是多少？',
   r'A transverse wave of wavelength 2.0 m travels along a rope. The figure is the displacement–time graph of a point on the rope. What is the speed of the wave?',
   sf(l10 / T10_, 2) + ' ' + MS, [sf(l10 / 0.4, 2) + ' ' + MS, sf(l10 * T10_, 2) + ' ' + MS, sf(l10 / 1.6, 3) + ' ' + MS], 'A',
   r'由圖，周期 $T=0.8$ s，$f=\dfrac{1}{0.8}=1.25$ Hz，$v=f\lambda=1.25\times2.0=%s$ m s$^{-1}$。B：把半個周期 0.4 s 當成周期；C：$\lambda T$；D：把 1.6 s（兩個周期）當成周期。' % sf(l10 / T10_, 2),
   r'From the graph, $T=0.8$ s, so $f=\dfrac{1}{0.8}=1.25$ Hz and $v=f\lambda=1.25\times2.0=%s$ m s$^{-1}$. B: half a period (0.4 s) taken as the period; C: $\lambda T$ used; D: 1.6 s (two periods) taken as the period.' % sf(l10 / T10_, 2),
   **figs(fig_T10))

# T11 中
f11, l11, d11 = 3.0, 0.50, 6.0
mc(TM, 2, r'一名學生每秒把一條長繩的一端上下擺動 3 次，繩上相鄰兩個波峰相距 0.50 m。波峰由手傳到 6.0 m 外的一點需時多少？',
   r'A student moves one end of a long rope up and down 3 times per second. Adjacent crests on the rope are 0.50 m apart. How long does a crest take to travel from the hand to a point 6.0 m away?',
   sf(d11 / (f11 * l11), 2) + ' s', [sf(d11 / l11, 2) + ' s', sf(d11 / f11, 2) + ' s', sf(d11 * f11 / l11, 2) + ' s'], 'B',
   r'$v=f\lambda=3.0\times0.50=1.5$ m s$^{-1}$，$t=\dfrac{6.0}{1.5}=%s$ s。A：$\dfrac{6.0}{0.50}$；C：$\dfrac{6.0}{3.0}$；D：$\dfrac{6.0\times3.0}{0.50}$。' % sf(d11 / (f11 * l11), 2),
   r'$v=f\lambda=3.0\times0.50=1.5$ m s$^{-1}$, so $t=\dfrac{6.0}{1.5}=%s$ s. A: $\dfrac{6.0}{0.50}$; C: $\dfrac{6.0}{3.0}$; D: $\dfrac{6.0\times3.0}{0.50}$.' % sf(d11 / (f11 * l11), 2))

# T13 中
mc(TM, 2, r'一列波由一種介質進入另一種介質。下列哪一項只由波源決定，不會因介質改變而改變？',
   r'A wave passes from one medium into another. Which of the following is decided by the source only and does not change when the medium changes?',
   ('頻率', 'frequency'), [('波速', 'wave speed'), ('波長', 'wavelength'), ('波速和波長', 'both wave speed and wavelength')], 'D',
   r'頻率等於波源每秒振動的次數，由波源決定；波速由介質決定，波長 $\lambda=\dfrac{v}{f}$ 隨波速改變。',
   r'The frequency equals the number of oscillations of the source per second and is decided by the source. The wave speed is decided by the medium, and the wavelength $\lambda=\dfrac{v}{f}$ changes with the speed.')

# T12 難：兩個浮標
dist12, n12 = 6.0, 20
lam12 = 2 * dist12
v12 = lam12 * n12 / 60
mc(TM, 3, r'海面上兩個浮標相距 6.0 m，沿水波傳播方向排列。某一刻，一個浮標在波峰，另一個在相鄰的波谷，兩者之間沒有其他波峰或波谷。每個浮標每分鐘上下振動 20 次。水波的速率是多少？',
   r'Two buoys on the sea are 6.0 m apart along the direction of travel of the water waves. At an instant, one buoy is at a crest and the other is at the adjacent trough, with no other crest or trough between them. Each buoy moves up and down 20 times per minute. What is the speed of the water waves?',
   sf(v12, 2) + ' ' + MS, [sf(dist12 * n12 / 60, 2) + ' ' + MS, sf(lam12 * n12, 3) + ' ' + MS, sf(dist12 * n12, 3) + ' ' + MS], 'C',
   r'波峰與相鄰波谷相距 $\dfrac{\lambda}{2}$：$\lambda=12$ m；$f=\dfrac{20}{60}=\dfrac{1}{3}$ Hz；$v=f\lambda=%s$ m s$^{-1}$。A：把 6.0 m 當成波長；B：沒有把每分鐘換成每秒；D：兩項錯誤都有。' % sf(v12, 2),
   r'A crest and the adjacent trough are $\dfrac{\lambda}{2}$ apart, so $\lambda=12$ m; $f=\dfrac{20}{60}=\dfrac{1}{3}$ Hz; $v=f\lambda=%s$ m s$^{-1}$. A: 6.0 m taken as the wavelength; B: per minute not converted to per second; D: both mistakes.' % sf(v12, 2))

# T14 難
mc(TM, 3, r'兩列橫波 X 和 Y 先後沿同一條拉緊的弦線傳播（張力不變）。X 的頻率是 Y 的兩倍，X 的振幅是 Y 的一半。下列哪些敘述正確？\\(1) X 和 Y 的波速相同。\\(2) X 的波長是 Y 的兩倍。\\(3) 在相同時間內，X 經過時弦線上一點完成的振動次數是 Y 經過時的兩倍。',
   r'Two transverse waves X and Y travel, one after the other, along the same stretched string (tension unchanged). The frequency of X is twice that of Y and the amplitude of X is half that of Y. Which of the following statements are correct?\\(1) X and Y have the same wave speed.\\(2) The wavelength of X is twice that of Y.\\(3) In the same time, a point on the string completes twice as many oscillations when X passes as when Y passes.',
   st('13'), [st('1'), st('12'), st('23')], 'D',
   r'(1)：同一弦線、同一張力，波速相同。(2) 錯：$\lambda=\dfrac{v}{f}$，X 的頻率是兩倍，波長是一半。(3)：頻率是每秒振動次數，X 的頻率是兩倍。振幅與這三點無關。',
   r'(1): same string and tension, so the same speed. (2) is wrong: $\lambda=\dfrac{v}{f}$, and X has twice the frequency, so half the wavelength. (3): frequency is the number of oscillations per second, and X has twice the frequency. The amplitude does not affect these.')

# T16 難
_f16 = cosf(12, 2.0)
t16 = 0.050
T16_ = 4 * t16
v16 = 0.60 / T16_
def fig_T16(L):
    xt = {i: ('%.1f' % (0.05 * i)) if i else '0' for i in range(0, 25, 4)}
    yt = {2: '2', 0: '0', -2: '$-2$'}
    return PIC + wgraph(_f16, 24, 3, XD[L] + ' / m', YD[L] + ' / cm', xt, yt, arrow=(WT[L],)) + END


mc(TM, 3, r'下圖是一列向右傳播的橫波在某一刻的位移–距離圖。繩上一點由波峰移到平衡位置需時 0.050 s。這列波的速率是多少？',
   r'The figure is the displacement–distance graph of a transverse wave travelling to the right at an instant. A point on the rope takes 0.050 s to move from a crest to its equilibrium position. What is the speed of the wave?',
   sf(v16, 2) + ' ' + MS, [sf(0.60 / t16, 2) + ' ' + MS, sf(0.60 / (2 * t16), 2) + ' ' + MS, sf(0.30 / T16_, 2) + ' ' + MS], 'A',
   r'由波峰到平衡位置是 $\dfrac{T}{4}$：$T=4\times0.050=0.20$ s；由圖 $\lambda=0.60$ m；$v=\dfrac{\lambda}{T}=%s$ m s$^{-1}$。B：把 0.050 s 當成周期；C：把 0.050 s 當成半個周期；D：把波峰至波谷的 0.30 m 當成波長。' % sf(v16, 2),
   r'From a crest to the equilibrium position takes $\dfrac{T}{4}$, so $T=4\times0.050=0.20$ s. From the graph $\lambda=0.60$ m, so $v=\dfrac{\lambda}{T}=%s$ m s$^{-1}$. B: 0.050 s taken as the period; C: 0.050 s taken as half a period; D: the crest-to-trough distance 0.30 m taken as the wavelength.' % sf(v16, 2),
   **figs(fig_T16))

# T17 難：頻率改變，波長減少
f1_, f2_, dl = 5.0, 8.0, 1.2
v17 = dl / (1 / f1_ - 1 / f2_)
mc(TM, 3, r'在水波槽中，水深均勻。起波器的頻率由 5.0 Hz 增至 8.0 Hz，水波的波長因而減少了 1.2 cm。水波的速率是多少？',
   r'In a ripple tank the water depth is uniform. The frequency of the dipper is increased from 5.0 Hz to 8.0 Hz, and the wavelength of the water waves decreases by 1.2 cm. What is the speed of the water waves?',
   sf(v17, 2) + ' ' + CMS, [sf(dl * (f2_ - f1_), 2) + ' ' + CMS, sf(dl / (f2_ - f1_), 2) + ' ' + CMS, sf(dl * f2_, 2) + ' ' + CMS], 'B',
   r'水深不變，波速不變：$\dfrac{v}{5.0}-\dfrac{v}{8.0}=1.2$，$v=%s$ cm s$^{-1}$。A：$1.2\times(8.0-5.0)$；C：$\dfrac{1.2}{8.0-5.0}$；D：把 1.2 cm 當成新波長。' % sf(v17, 2),
   r'The depth is unchanged, so the speed is unchanged: $\dfrac{v}{5.0}-\dfrac{v}{8.0}=1.2$, giving $v=%s$ cm s$^{-1}$. A: $1.2\times(8.0-5.0)$; C: $\dfrac{1.2}{8.0-5.0}$; D: 1.2 cm taken as the new wavelength.' % sf(v17, 2))
assert abs(v17 - 16) < 1e-9

# =====================================================================
# SQ：橫波與縱波（20 題）
# =====================================================================
LBL = {'zh': {'hand': '手', 'wall': '牆', 'vib': '振動器', 'clamp': '夾子', 'spk': '揚聲器', 'candle': '燭火'},
       'en': {'hand': 'hand', 'wall': 'wall', 'vib': 'vibrator', 'clamp': 'clamp', 'spk': 'loudspeaker', 'candle': 'candle flame'}}


# SQ1 易：彈簧 X、Y
def fig_sq1(L):
    return PIC + spring(L, 'L', 1.5, lam=2.4, s=0.38, lab='X') + spring(L, 'T', -0.8, lam=4.0, amp=0.5, lab='Y') + END


sq(TY, 1, r'下圖顯示兩條相同的軟彈簧 X 和 Y，右端固定在牆上。一名學生用兩種不同方式擺動每條彈簧的左端（雙箭咀表示手的運動方向），在彈簧上產生波。',
   r'The figure shows two identical slinky springs X and Y with their right ends fixed to a wall. A student moves the left end of each spring in a different way (the double-headed arrows show the motion of the hand), producing waves on the springs.',
   [P(2, 2, r'指出 X 和 Y 上的波分別是橫波還是縱波。', r'State whether the wave on X and the wave on Y are transverse or longitudinal.',
      r'X：縱波 \quad 1A\\Y：橫波 \quad 1A', r'X: longitudinal \quad 1A\\Y: transverse \quad 1A', '1A+1A'),
    P(2, 3, r'描述在每條彈簧上，線圈的振動方向與波的傳播方向有甚麼關係。', r'For each spring, describe how the direction of vibration of the coils is related to the direction of travel of the wave.',
      r'X：線圈的振動方向與傳播方向平行（沿彈簧軸來回振動） \quad 1\\Y：線圈的振動方向與傳播方向垂直 \quad 1',
      r'X: the coils vibrate parallel to the direction of travel (back and forth along the axis) \quad 1\\Y: the coils vibrate perpendicular to the direction of travel \quad 1', '1+1')],
   **figs(fig_sq1))


# SQ2 易：浮木
sq(TY, 1, r'下圖顯示一列水波向岸邊傳播時水面的形狀（不按比例），一塊浮木 W 浮在水面上。不計風和水流的影響。',
   r'The figure shows the water surface when water waves travel towards the shore (not to scale). A piece of wood W floats on the water. Ignore the effects of wind and water currents.',
   [P(1, 2, r'描述水波經過時浮木 W 的運動。', r'Describe the motion of the wood W as the waves pass.',
      r'W 在原來位置附近上下振動 \quad 1', r'W moves up and down about its original position \quad 1', '1'),
    P(2, 3, r'一名學生說：「過了一段時間，浮木會被水波推到岸邊。」解釋這句說話為何不正確。', r'A student says, “After some time the wood will be pushed to the shore by the waves.” Explain why this statement is incorrect.',
      r'水波只傳送能量，不傳送介質（水） \quad 1\\水粒子（及浮木）只在平衡位置附近振動，不會隨波向岸邊移動 \quad 1',
      r'Water waves transfer energy only, not the medium (water) \quad 1\\The water particles (and the wood) only vibrate about their equilibrium positions and do not move towards the shore with the waves \quad 1', '1+1')],
   **figs(water, 9.0, 3.0, 0.4, objs=[(3.0, 'cork', 'W')]))

# SQ3 中：粒子排圖
_d3 = [0.3 * math.sin(2 * math.pi * i / 8) for i in range(11)]
_lab3 = list('ABCDEFGHIJK')
sq(TY, 2, r'一列波在介質中向右傳播。下圖上排顯示粒子 A 至 K 的平衡位置，下排顯示波經過時它們在某一刻的位置。',
   r'A wave travels to the right through a medium. In the figure, the upper row shows the equilibrium positions of particles A to K, and the lower row shows their positions at an instant when the wave passes.',
   [P(2, 3, r'這是橫波還是縱波？解釋你的答案。', r'Is this a transverse or a longitudinal wave? Explain your answer.',
      r'縱波 \quad 1A\\粒子沿左右方向（與傳播方向平行）偏離平衡位置 \quad 1',
      r'Longitudinal \quad 1A\\The particles are displaced left or right, i.e. parallel to the direction of travel \quad 1', '1A+1'),
    P(1, 1, r'在圖示時刻，哪一個粒子位於粒子最密集的區域的中心？', r'At the instant shown, which particle is at the centre of the region where the particles are closest together?',
      r'E \quad 1A', r'E \quad 1A', '1A'),
    P(1, 2, r'寫出 (b) 中的區域及粒子 I 附近的區域的名稱。', r'Name the region in (b) and the region around particle I.',
      r'E 附近：密部；I 附近：疏部 \quad 1A', r'Around E: compression; around I: rarefaction \quad 1A', '1A')],
   **figs(rows, 11, 0.85, _d3, _lab3))
_pos3 = [i * 0.85 + _d3[i] for i in range(11)]
_gaps3 = [_pos3[i + 1] - _pos3[i] for i in range(10)]
assert abs(min(_gaps3) - _gaps3[3]) < 1e-9 and abs(_gaps3[3] - _gaps3[4]) < 1e-9
assert abs(max(_gaps3) - _gaps3[7]) < 1e-9 and abs(_gaps3[7] - _gaps3[8]) < 1e-9

# SQ4 中：P、S 波距離
vP4, vS4, gap4 = 6.5, 3.8, 54.0
d4 = gap4 / (1 / vS4 - 1 / vP4)
sq(TY, 2, r'地震時，地殼中產生 P 波和 S 波。P 波是縱波，速率為 6.5 km s$^{-1}$；S 波是橫波，速率為 3.8 km s$^{-1}$。一個觀測站錄得 S 波比 P 波遲 54 s 到達。',
   r'In an earthquake, P waves and S waves are produced in the Earth’s crust. P waves are longitudinal with speed 6.5 km s$^{-1}$; S waves are transverse with speed 3.8 km s$^{-1}$. A station records the S waves arriving 54 s after the P waves.',
   [P(2, 3, r'比較 P 波和 S 波經過時，岩石粒子的振動方向有甚麼分別。', r'Compare the directions of vibration of the rock particles when P waves and S waves pass.',
      r'P 波：粒子沿波的傳播方向來回振動 \quad 1\\S 波：粒子與波的傳播方向垂直地振動 \quad 1',
      r'P waves: particles vibrate back and forth along the direction of travel \quad 1\\S waves: particles vibrate perpendicular to the direction of travel \quad 1', '1+1'),
    P(3, 4, r'求觀測站與震源的距離。', r'Find the distance between the station and the source of the earthquake.',
      r'$\dfrac{d}{3.8}-\dfrac{d}{6.5}=54$ \quad 1M+1M\\$d=%s$ km \quad 1A' % sf(d4, 3),
      r'$\dfrac{d}{3.8}-\dfrac{d}{6.5}=54$ \quad 1M+1M\\$d=%s$ km \quad 1A' % sf(d4, 3), '2M+1A')])

# SQ5 易：人浪
seat5, dt5, track5 = 0.60, 0.050, 540
v5 = seat5 / dt5
sq(TY, 1, r'在一個運動場內，觀眾玩「人浪」：每名觀眾在他左邊的觀眾站起後 0.050 s 站起，然後坐下。相鄰兩個座位相距 0.60 m。',
   r'In a stadium, spectators make a “Mexican wave”: each spectator stands up 0.050 s after the spectator on the left and then sits down. Adjacent seats are 0.60 m apart.',
   [P(2, 3, r'人浪是橫波還是縱波？解釋你的答案。', r'Is the Mexican wave a transverse or a longitudinal wave? Explain your answer.',
      r'橫波 \quad 1A\\觀眾上下運動，與人浪的水平傳播方向垂直 \quad 1',
      r'Transverse \quad 1A\\The spectators move up and down, perpendicular to the horizontal direction of travel of the wave \quad 1', '1A+1'),
    P(1, 2, r'在人浪傳播期間，有沒有觀眾沿看台移動？', r'While the Mexican wave travels, does any spectator move along the stand?',
      r'沒有，每名觀眾只在自己的座位站起坐下（傳播的是波形／能量） \quad 1', r'No. Each spectator only stands up and sits down at his or her own seat (only the waveform/energy travels) \quad 1', '1'),
    P(2, 2, r'求人浪的速率。', r'Find the speed of the Mexican wave.',
      r'$v=\dfrac{0.60}{0.050}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v5, 2), r'$v=\dfrac{0.60}{0.050}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v5, 2), '1M+1A'),
    P(1, 2, r'看台環繞運動場一周長 540 m。人浪環繞運動場一周需時多少？', r'The stand goes round the stadium for a length of 540 m. How long does the Mexican wave take to go round the stadium once?',
      r'$t=\dfrac{540}{%s}=%s$ s \quad 1A' % (sf(v5, 2), sf(track5 / v5, 2)), r'$t=\dfrac{540}{%s}=%s$ s \quad 1A' % (sf(v5, 2), sf(track5 / v5, 2)), '1A')])

# SQ6 中：繩上絲帶
_f6 = sinf(12, 4)
f6, A6, t6 = 2.0, 0.04, 3.0
lam6 = 1.2
v6 = f6 * lam6
def fig_sq6(L):
    xt = {i: ('%.1f' % (0.1 * i)) if i else '0' for i in range(0, 25, 4)}
    yt = {4: '4', 0: '0', -4: '$-4$'}
    return PIC + wgraph(_f6, 24, 5, XD[L] + ' / m', YD[L] + ' / cm', xt, yt, pts=[('R', 6, 'above right')], arrow=(WT[L],)) + END


sq(TY, 2, r'一名學生以 2.0 Hz 的頻率上下擺動一條長繩的一端，一列橫波沿繩向右傳播。繩上繫着一條絲帶 R。下圖是繩在某一刻的位移–距離圖。',
   r'A student moves one end of a long rope up and down at a frequency of 2.0 Hz, and a transverse wave travels to the right along the rope. A ribbon R is tied to the rope. The figure is the displacement–distance graph of the rope at an instant.',
   [P(1, 2, r'描述波經過時絲帶 R 的運動。', r'Describe the motion of the ribbon R as the wave passes.',
      r'R 在原來位置附近上下振動，不會向右移 \quad 1', r'R moves up and down about its original position and does not move to the right \quad 1', '1'),
    P(2, 3, r'求在 3.0 s 內絲帶 R 所走的總路程。', r'Find the total distance travelled by the ribbon R in 3.0 s.',
      r'3.0 s 內有 $2.0\times3.0=6$ 個周期，每周期走 $4A=16$ cm \quad 1M\\總路程 $=6\times16=%s$ cm \quad 1A' % sf(6 * 16, 2),
      r'There are $2.0\times3.0=6$ periods in 3.0 s and the ribbon travels $4A=16$ cm per period \quad 1M\\Total distance $=6\times16=%s$ cm \quad 1A' % sf(6 * 16, 2), '1M+1A'),
    P(2, 3, r'求在同一段 3.0 s 內波形移動的距離。', r'Find the distance moved by the waveform in the same 3.0 s.',
      r'由圖 $\lambda=1.2$ m，$v=f\lambda=2.0\times1.2=%s$ m s$^{-1}$ \quad 1M\\距離 $=%s\times3.0=%s$ m \quad 1A' % (sf(v6, 2), sf(v6, 2), sf(v6 * t6, 2)),
      r'From the graph $\lambda=1.2$ m, $v=f\lambda=2.0\times1.2=%s$ m s$^{-1}$ \quad 1M\\Distance $=%s\times3.0=%s$ m \quad 1A' % (sf(v6, 2), sf(v6, 2), sf(v6 * t6, 2)), '1M+1A')],
   **figs(fig_sq6))

# SQ7 中：彈簧實驗
sq(TY, 2, r'一名學生有一條軟彈簧、一小片彩色膠紙和一塊光滑的長桌面。她想示範橫波和縱波，並證明波不會把介質傳走。',
   r'A student has a slinky spring, a small piece of coloured tape and a long smooth table top. She wants to demonstrate transverse and longitudinal waves, and to show that a wave does not carry the medium away.',
   [P(2, 3, r'描述她怎樣用彈簧產生一列橫波。', r'Describe how she can produce a transverse wave on the spring.',
      r'把彈簧拉長平放在桌上，一端固定（或由同學握着） \quad 1\\把另一端與彈簧垂直地左右（或上下）來回擺動 \quad 1',
      r'Stretch the spring along the table with one end fixed (or held by a classmate) \quad 1\\Move the other end from side to side (or up and down), perpendicular to the spring \quad 1', '1+1'),
    P(2, 3, r'描述她怎樣用同一條彈簧產生一列縱波。', r'Describe how she can produce a longitudinal wave on the same spring.',
      r'把彈簧一端沿彈簧的軸線來回推拉 \quad 1\\彈簧上出現沿彈簧傳播的密部和疏部 \quad 1',
      r'Push and pull one end of the spring back and forth along its axis \quad 1\\Compressions and rarefactions travel along the spring \quad 1', '1+1'),
    P(2, 3, r'她怎樣利用膠紙證明波不會把彈簧的線圈傳走？寫出預期的觀察結果。', r'How can she use the tape to show that the wave does not carry the coils of the spring away? State the expected observation.',
      r'把膠紙貼在彈簧中間的一個線圈上，觀察波經過時膠紙的運動 \quad 1\\膠紙只在原來位置附近來回振動，波過後回到原位，沒有隨波移到另一端 \quad 1',
      r'Stick the tape on a coil near the middle of the spring and watch it as the wave passes \quad 1\\The tape only vibrates about its original position and returns there after the wave has passed; it does not move to the other end with the wave \quad 1', '1+1')])


# SQ8 中：揚聲器與燭火
def fig_sq8(L):
    t = LBL[L]
    b = PIC
    b += r'\draw[thick,fill=gray!25] (0,-0.45) rectangle (0.45,0.45);'
    b += r'\draw[thick] (0.45,0.45) -- (1.05,1.0) -- (1.05,-1.0) -- (0.45,-0.45);'
    b += r'\node[below,inner sep=4pt] at (0.5,-1.0) {%s};' % t['spk']
    for k in range(4):
        x = 1.6 + 0.45 * k
        b += r'\draw[gray] (%.2f,-0.7) arc[start angle=-35,end angle=35,radius=1.22];' % x
    # 蠟燭
    b += r'\draw[thick,fill=white] (5.0,-1.4) rectangle (5.4,0.0); \draw (5.2,0.0) -- (5.2,0.18);'
    b += r'\draw[fill=gray!35] (5.2,0.18) .. controls (5.02,0.32) and (5.08,0.6) .. (5.2,0.82) .. controls (5.32,0.6) and (5.38,0.32) .. (5.2,0.18);'
    b += r'\node[right,inner sep=6pt] at (5.35,0.5) {%s};' % t['candle']
    b += r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (4.75,1.15) -- (5.65,1.15);'
    b += arrowh(1.4, 3.2, 1.45, WT[L])
    return b + END


sq(TY, 2, r'如下圖所示，一支點着的蠟燭放在一個揚聲器前面。揚聲器發出低頻的聲音時，燭火沿雙箭咀所示方向左右來回擺動。',
   r'As shown in the figure, a lit candle is placed in front of a loudspeaker. When the loudspeaker produces a low-frequency sound, the candle flame moves back and forth along the direction shown by the double-headed arrow.',
   [P(2, 3, r'燭火的運動顯示聲波是哪一種波？解釋你的答案。', r'What type of wave does the motion of the flame show sound to be? Explain your answer.',
      r'縱波 \quad 1A\\燭火（空氣粒子）沿聲波的傳播方向來回振動 \quad 1',
      r'Longitudinal \quad 1A\\The flame (the air particles) vibrates back and forth along the direction of travel of the sound \quad 1', '1A+1'),
    P(2, 3, r'一名學生說：「燭火擺動，是因為揚聲器把空氣吹到燭火那邊。」你同意嗎？解釋你的答案。', r'A student says, “The flame moves because the loudspeaker blows air over to the flame.” Do you agree? Explain your answer.',
      r'不同意 \quad 1A\\聲波只傳送能量，空氣粒子只在平衡位置附近來回振動，沒有由揚聲器流向燭火（燭火來回擺動而不是只被吹向一邊） \quad 1',
      r'No \quad 1A\\Sound carries energy only; the air particles just vibrate about their equilibrium positions and do not flow from the loudspeaker to the flame (the flame moves back and forth instead of being blown to one side) \quad 1', '1A+1'),
    P(1, 2, r'若把聲音調大（振幅增大），而頻率不變，預測燭火的運動有甚麼改變。', r'If the sound is made louder (larger amplitude) with the frequency unchanged, predict how the motion of the flame changes.',
      r'燭火擺動的幅度增大（擺動頻率不變） \quad 1', r'The flame moves back and forth through a larger distance (at the same frequency) \quad 1', '1')],
   **figs(fig_sq8))

# SQ9 中：繩與小鈴
sq(TY, 2, r'一條長繩水平拉緊，遠端繫着一個小鈴。一名學生把繩的近端迅速上下擺動一次，一個脈衝沿繩傳播；脈衝到達遠端時，小鈴響起來。',
   r'A long rope is stretched horizontally with a small bell tied to its far end. A student moves the near end of the rope up and down quickly once, and a pulse travels along the rope. When the pulse reaches the far end, the bell rings.',
   [P(1, 1, r'由手傳到小鈴的是甚麼？', r'What is transferred from the hand to the bell?', r'能量 \quad 1', r'Energy \quad 1', '1'),
    P(2, 3, r'解釋脈衝怎樣沿繩向前傳播。', r'Explain how the pulse travels along the rope.',
      r'繩的每一小段被拉動時，會拉動相鄰的一小段，使它也上下運動 \quad 1\\這樣一段接一段地重複同樣的運動，擾動（能量）便向前傳播，而每段繩只在原位附近運動 \quad 1',
      r'When a small section of rope is pulled, it pulls the neighbouring section and makes it move up and down too \quad 1\\Section after section repeats the same motion, so the disturbance (energy) travels forward while each section only moves about its own position \quad 1', '1+1'),
    P(1, 2, r'學生怎樣做才可在繩上產生一列連續波而不是一個脈衝？', r'What should the student do to produce a continuous wave instead of a pulse on the rope?',
      r'不停地（以固定頻率）上下擺動繩的一端 \quad 1', r'Keep moving the end of the rope up and down continuously (at a steady frequency) \quad 1', '1')])

# SQ10 難：縱波表格
x10 = [0, 3, 6, 9, 12, 15, 18]
s10 = [0, 0.8, 1.2, 0.8, 0, -0.8, -1.2]
p10 = [x10[i] + s10[i] for i in range(7)]
g10 = [p10[i + 1] - p10[i] for i in range(6)]
assert abs(min(g10) - 2.2) < 1e-9 and abs(g10[3] - 2.2) < 1e-9 and abs(g10[4] - 2.2) < 1e-9
def _sg(v):
    return '0' if v == 0 else ('$+%.1f$' % v if v > 0 else '$-%.1f$' % -v)
def fig_sq10(L):
    h = {'zh': ('粒子', '平衡位置 / cm', '位移 / cm'), 'en': ('particle', 'equilibrium position / cm', 'displacement / cm')}[L]
    return table([[h[0]] + list('ABCDEFG'), [h[1]] + [str(v) for v in x10], [h[2]] + [_sg(v) for v in s10]])


sq(TY, 3, r'一列縱波沿一條長彈簧傳播。下表列出彈簧上線圈 A 至 G 的平衡位置，以及它們在某一刻的位移（向右的位移為正）。',
   r'A longitudinal wave travels along a long spring. The table gives the equilibrium positions of coils A to G on the spring and their displacements at an instant (displacements to the right are positive).',
   [P(2, 3, r'求線圈 B、D 和 F 在該刻的實際位置。', r'Find the actual positions of coils B, D and F at that instant.',
      r'B：$3+0.8=%s$ cm；D：$9+0.8=%s$ cm \quad 1A\\F：$15-0.8=%s$ cm \quad 1A' % (sf(p10[1], 2), sf(p10[3], 2), sf(p10[5], 3)),
      r'B: $3+0.8=%s$ cm; D: $9+0.8=%s$ cm \quad 1A\\F: $15-0.8=%s$ cm \quad 1A' % (sf(p10[1], 2), sf(p10[3], 2), sf(p10[5], 3)), '1A+1A'),
    P(2, 3, r'在該刻，哪一個線圈位於密部的中心？用計算支持你的答案。', r'At that instant, which coil is at the centre of a compression? Support your answer with calculation.',
      r'D、E 相距 $12-9.8=2.2$ cm，E、F 相距 $14.2-12=2.2$ cm，是表中最小的間距（平衡時為 3 cm） \quad 1\\E 位於密部的中心 \quad 1A',
      r'D and E are $12-9.8=2.2$ cm apart and E and F are $14.2-12=2.2$ cm apart, the smallest separations in the table (3 cm at equilibrium) \quad 1\\E is at the centre of a compression \quad 1A', '1+1A'),
    P(1, 2, r'線圈 A 附近是密部還是疏部？解釋你的答案。', r'Is there a compression or a rarefaction around coil A? Explain your answer.',
      r'疏部：A、B 相距 3.8 cm，比平衡時的 3 cm 大，線圈較疏 \quad 1', r'A rarefaction: A and B are 3.8 cm apart, more than the 3 cm at equilibrium, so the coils are spread out \quad 1', '1')],
   **figs(fig_sq10))

# SQ11 易：分類表
_w11 = [('上下擺動一條拉緊的繩所產生的波', 'the wave produced by moving a stretched rope up and down'),
        ('空氣中的聲波', 'a sound wave in air'),
        ('沿軟彈簧軸線推拉所產生的波', 'the wave produced by pushing and pulling a slinky along its axis'),
        ('地震的 S 波', 'the S wave of an earthquake'),
        ('球場觀眾的「人浪」', 'a “Mexican wave” of spectators in a stadium'),
        ('用鎚沿長度方向敲打金屬棒一端所產生的波', 'the wave produced by hitting one end of a metal rod along its length with a hammer')]
_a11 = ['T', 'L', 'L', 'T', 'T', 'L']
def fig_sq11(L):
    i = 0 if L == 'zh' else 1
    h = {'zh': ('', '波', '橫波／縱波'), 'en': ('', 'wave', 'transverse / longitudinal')}[L]
    rr = [[h[0], h[1], h[2]]] + [['(%s)' % ['i', 'ii', 'iii', 'iv', 'v', 'vi'][k], w[i], r'\hspace{2.6cm}'] for k, w in enumerate(_w11)]
    return table(rr, '|c|p{%s}|c|' % ('6.9cm' if L == 'zh' else '7.0cm'))


_ans11 = {'zh': '、'.join('(%s) %s' % (['i', 'ii', 'iii', 'iv', 'v', 'vi'][k], '橫波' if a == 'T' else '縱波') for k, a in enumerate(_a11)),
          'en': '; '.join('(%s) %s' % (['i', 'ii', 'iii', 'iv', 'v', 'vi'][k], 'transverse' if a == 'T' else 'longitudinal') for k, a in enumerate(_a11))}
sq(TY, 1, r'下表列出六種波。', r'The table lists six waves.',
   [P(3, 3, r'把每種波分類為橫波或縱波。', r'Classify each wave as transverse or longitudinal.',
      _ans11['zh'] + r'\\每答對兩項得 1 分 \quad 3', _ans11['en'] + r'\\1 mark for every two correct \quad 3', '3'),
    P(1, 2, r'寫出這六種波的一個共同點。', r'State one feature common to all six waves.',
      r'它們都是機械波，需要介質才可傳播（或：都傳送能量而不傳送介質） \quad 1', r'They are all mechanical waves and need a medium to travel (or: they all transfer energy but not the medium) \quad 1', '1')],
   **figs(fig_sq11))

# SQ12 中：P、Q、R
_f12 = sinf(8, 2.2)
def fig_sq12(L):
    return PIC + wgraph(_f12, 18, 3, XD[L], YD[L], {}, {}, pts=[('P', 2, 'above'), ('Q', 6, 'below'), ('R', 10, 'above')], arrow=(WT[L],), grid=False) + END


sq(TY, 2, r'下圖顯示一列橫波沿一條長繩向右傳播時，繩在某一刻的位移–距離圖。P 和 R 位於波峰，Q 位於波谷。',
   r'The figure shows the displacement–distance graph of a long rope at an instant when a transverse wave travels to the right along it. P and R are at crests and Q is at a trough.',
   [P(1, 2, r'繩上粒子的振動方向與波的傳播方向有甚麼關係？', r'How is the direction of vibration of the particles of the rope related to the direction of travel of the wave?',
      r'互相垂直 \quad 1', r'They are perpendicular to each other \quad 1', '1'),
    P(1, 2, r'經過一個周期後，粒子 P 在哪裏？', r'Where is particle P after one period?',
      r'回到原來的位置（波峰） \quad 1', r'Back at its original position (at a crest) \quad 1', '1'),
    P(2, 3, r'一名學生說：「經過一個周期，P 處的波峰會移到 R，所以粒子 P 也移到 R。」解釋他錯在哪裏。', r'A student says, “After one period, the crest at P moves to R, so particle P also moves to R.” Explain what is wrong with this statement.',
      r'波峰（波形）確實向右移了一個波長到 R \quad 1\\但粒子 P 只在平衡位置附近上下振動，沒有向右移；波傳送的是能量而不是介質 \quad 1',
      r'The crest (the waveform) does move one wavelength to the right to R \quad 1\\but particle P only vibrates up and down about its equilibrium position and does not move to the right; the wave transfers energy, not the medium \quad 1', '1+1')],
   **figs(fig_sq12))

# SQ13 難：地震與建築物
dq, vP13, vS13 = 140.0, 7.0, 4.0
tP13, tS13 = dq / vP13, dq / vS13
sq(TY, 3, r'一個城市與某次地震的震源相距 140 km，震源在城市的地底深處。P 波（縱波）以 7.0 km s$^{-1}$ 傳播，S 波（橫波）以 4.0 km s$^{-1}$ 傳播。',
   r'A city is 140 km from the source of an earthquake, which lies deep underground. P waves (longitudinal) travel at 7.0 km s$^{-1}$ and S waves (transverse) travel at 4.0 km s$^{-1}$.',
   [P(2, 3, r'地震發生後，P 波和 S 波分別要多久才到達該城市？', r'How long after the earthquake do the P waves and the S waves reach the city respectively?',
      r'P 波：$\dfrac{140}{7.0}=%s$ s \quad 1A\\S 波：$\dfrac{140}{4.0}=%s$ s \quad 1A' % (sf(tP13, 2), sf(tS13, 2)),
      r'P waves: $\dfrac{140}{7.0}=%s$ s \quad 1A\\S waves: $\dfrac{140}{4.0}=%s$ s \quad 1A' % (sf(tP13, 2), sf(tS13, 2)), '1A+1A'),
    P(1, 2, r'若城市在偵測到 P 波時立即發出警報，市民在 S 波到達前有多少時間準備？', r'If the city gives a warning as soon as the P waves are detected, how much time do people have before the S waves arrive?',
      r'$%s-%s=%s$ s \quad 1A' % (sf(tS13, 2), sf(tP13, 2), sf(tS13 - tP13, 2)), r'$%s-%s=%s$ s \quad 1A' % (sf(tS13, 2), sf(tP13, 2), sf(tS13 - tP13, 2)), '1A'),
    P(2, 3, r'波由城市正下方向上傳到地面。解釋為何 P 波經過時，地面主要是上下震動，而 S 波經過時，地面主要是水平地左右搖晃。',
      r'The waves travel upwards to the ground from directly below the city. Explain why the ground shakes mainly up and down when the P waves pass, but mainly sideways (horizontally) when the S waves pass.',
      r'P 波是縱波，粒子沿傳播方向（向上）振動，所以地面上下震動 \quad 1\\S 波是橫波，粒子與傳播方向垂直地振動，即沿水平方向振動，所以地面左右搖晃 \quad 1',
      r'P waves are longitudinal: particles vibrate along the direction of travel (vertical), so the ground moves up and down \quad 1\\S waves are transverse: particles vibrate perpendicular to the direction of travel, i.e. horizontally, so the ground shakes sideways \quad 1', '1+1')])


# SQ14 易：振動器與橡皮繩
def fig_sq14(L):
    t = LBL[L]
    b = PIC + r'\draw[thick,fill=gray!20] (-0.9,-0.6) rectangle (0,0.6); \node[below,inner sep=4pt] at (-0.45,-0.6) {%s};' % t['vib']
    b += r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (-0.45,0.85) -- (-0.45,1.75);'
    co = ' '.join('(%.3f,%.3f)' % (8.0 * k / 200, 0.45 * math.sin(2 * math.pi * 8.0 * k / 200 / 2.6)) for k in range(201))
    b += r'\draw[thick] plot coordinates {%s};' % co
    b += r'\draw[thick,fill=gray!20] (8.0,-0.5) rectangle (8.4,0.5); \node[below,inner sep=4pt] at (8.2,-0.5) {%s};' % t['clamp']
    xp = 4.55
    b += r'\fill (%.3f,%.3f) circle (1.8pt) node[above,inner sep=3pt] {P};' % (xp, 0.45 * math.sin(2 * math.pi * xp / 2.6))
    return b + END


sq(TY, 1, r'如下圖所示，一個振動器上下振動，在一條水平拉緊的長橡皮繩上產生一列波。P 是繩上的一點。',
   r'As shown in the figure, a vibrator moves up and down and produces a wave on a long horizontal stretched rubber cord. P is a point on the cord.',
   [P(1, 1, r'繩上的波是橫波還是縱波？', r'Is the wave on the cord transverse or longitudinal?', r'橫波 \quad 1A', r'Transverse \quad 1A', '1A'),
    P(1, 1, r'描述 P 的運動方向。', r'Describe the direction of motion of P.', r'上下（鉛垂方向）振動 \quad 1', r'Up and down (vertically) \quad 1', '1'),
    P(1, 2, r'把振動器轉向，使它在水平面上沿與繩垂直的方向前後振動。繩上的波是橫波還是縱波？', r'The vibrator is turned so that it vibrates horizontally in a direction perpendicular to the cord. Is the wave on the cord transverse or longitudinal?',
      r'橫波（振動方向仍與傳播方向垂直） \quad 1A', r'Transverse (the vibration is still perpendicular to the direction of travel) \quad 1A', '1A'),
    P(1, 2, r'若振動器沿繩的方向來回振動，繩上會產生哪一種波？', r'If the vibrator vibrates back and forth along the cord, what type of wave is produced on the cord?',
      r'縱波 \quad 1A', r'Longitudinal \quad 1A', '1A')],
   **figs(fig_sq14))

# SQ15 難：浮木能量
m15, A15, T15 = 6.0e-3, 0.025, 1.6
t15b = 8.0
nT15 = t15b / T15
dist15 = nT15 * 4 * A15
E15 = m15 * G * 2 * A15
sq(TY, 3, r'一塊質量 6.0 g 的浮木浮在水面上。一列振幅為 2.5 cm、周期為 1.6 s 的水波經過浮木。取 $g=9.81$ m s$^{-2}$。',
   r'A piece of wood of mass 6.0 g floats on water. Water waves of amplitude 2.5 cm and period 1.6 s pass the wood. Take $g=9.81$ m s$^{-2}$.',
   [P(2, 3, r'求在 8.0 s 內浮木所走的總路程。', r'Find the total distance travelled by the wood in 8.0 s.',
      r'$\dfrac{8.0}{1.6}=5$ 個周期 \quad 1M\\路程 $=5\times4\times2.5=%s$ cm \quad 1A' % sf(dist15 * 100, 2),
      r'$\dfrac{8.0}{1.6}=5$ periods \quad 1M\\Distance $=5\times4\times2.5=%s$ cm \quad 1A' % sf(dist15 * 100, 2), '1M+1A'),
    P(2, 3, r'浮木由波谷升到波峰時，求它增加的重力勢能。', r'Find the gain in gravitational potential energy of the wood when it rises from a trough to a crest.',
      r'$h=2A=0.050$ m \quad 1M\\$\Delta E_p=mgh=(6.0\times10^{-3})(9.81)(0.050)=%s$ J \quad 1A' % sci(E15, 3),
      r'$h=2A=0.050$ m \quad 1M\\$\Delta E_p=mgh=(6.0\times10^{-3})(9.81)(0.050)=%s$ J \quad 1A' % sci(E15, 3), '1M+1A'),
    P(2, 3, r'浮木得到的能量從哪裏來？浮木經過一段長時間後會否移到遠處？解釋你的答案。', r'Where does the energy gained by the wood come from? Will the wood move far away after a long time? Explain your answer.',
      r'能量由水波從波源傳來 \quad 1\\不會：波只傳送能量，浮木只在原位附近上下振動 \quad 1',
      r'The energy is carried by the water waves from the source \quad 1\\No: a wave transfers energy only, and the wood just moves up and down about its original position \quad 1', '1+1')])
assert abs(nT15 - 5) < 1e-9


# SQ16 易：手與脈衝
def fig_sq16(L):
    t = LBL[L]
    b = PIC + r'\draw[thick,{Stealth[length=2mm]}-{Stealth[length=2mm]}] (-0.35,-0.7) -- (-0.35,0.7); \node[left,inner sep=4pt] at (-0.4,0) {%s};' % t['hand']
    pulse = lambda x: 0.75 * math.exp(-((x - 4.0) / 0.55) ** 2)
    co = ' '.join('(%.3f,%.3f)' % (8.5 * k / 200, pulse(8.5 * k / 200)) for k in range(201))
    b += r'\draw[thick] plot coordinates {%s};' % co
    b += arrowh(5.2, 6.8, 0.9, WT[L])
    return b + END


sq(TY, 1, r'一名學生把一條長繩的一端迅速上下擺動一次，一個脈衝沿繩向右傳播，如下圖所示（雙箭咀表示手的運動方向）。',
   r'A student moves one end of a long rope up and down quickly once, and a pulse travels to the right along the rope, as shown in the figure (the double-headed arrow shows the motion of the hand).',
   [P(2, 2, r'這個脈衝是橫脈衝還是縱脈衝？解釋你的答案。', r'Is the pulse transverse or longitudinal? Explain your answer.',
      r'橫脈衝 \quad 1A\\繩上各點上下運動，與脈衝的傳播方向（向右）垂直 \quad 1',
      r'Transverse \quad 1A\\Points on the rope move up and down, perpendicular to the direction of travel (to the right) \quad 1', '1A+1'),
    P(1, 2, r'脈衝向右傳播時，繩上的物質有沒有向右移？甚麼東西向右傳送？', r'As the pulse travels to the right, does the material of the rope move to the right? What is transferred to the right?',
      r'沒有，向右傳送的是能量 \quad 1', r'No; energy is transferred to the right \quad 1', '1')],
   **figs(fig_sq16))

# SQ17 中：海鷗
T17, lam17, d17 = 4.0, 20.0, 100.0
v17b = lam17 / T17
sq(TY, 2, r'一隻海鷗停在海面上。海浪向岸邊傳播，每 4.0 s 便有一個波峰經過海鷗，相鄰兩個波峰相距 20 m。海鷗與岸邊相距 100 m。不計風和水流。',
   r'A seagull rests on the sea. Waves travel towards the shore and a crest passes the seagull every 4.0 s. Adjacent crests are 20 m apart. The seagull is 100 m from the shore. Ignore wind and currents.',
   [P(1, 2, r'描述海浪經過時海鷗的運動。', r'Describe the motion of the seagull as the waves pass.',
      r'在原來位置附近上下起伏 \quad 1', r'It rises and falls about its original position \quad 1', '1'),
    P(2, 3, r'求海浪的速率。', r'Find the speed of the waves.',
      r'$f=\dfrac{1}{4.0}=0.25$ Hz，$v=f\lambda=0.25\times20$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v17b, 2),
      r'$f=\dfrac{1}{4.0}=0.25$ Hz, $v=f\lambda=0.25\times20$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v17b, 2), '1M+1A'),
    P(2, 3, r'一名學生說：「海浪以這個速率前進，所以海鷗 %s s 後便會被帶到岸邊。」評論這句說話。' % sf(d17 / v17b, 2),
      r'A student says, “The waves move forward at this speed, so the seagull will be carried to the shore after %s s.” Comment on this statement.' % sf(d17 / v17b, 2),
      r'%s s 後到達岸邊的是波峰（能量），不是海鷗 \quad 1\\波不傳送介質，海鷗只在原位上下起伏，不會被帶到岸邊，所以說法不正確 \quad 1' % sf(d17 / v17b, 2),
      r'What reaches the shore after %s s is the crest (energy), not the seagull \quad 1\\A wave does not carry the medium; the seagull only rises and falls at its position and is not carried to the shore, so the statement is wrong \quad 1' % sf(d17 / v17b, 2), '1+1')])


# SQ18 易：縱波彈簧
def fig_sq18(L):
    lam = 2.7
    b = PIC + spring(L, 'L', 0.0, lam=lam, s=0.42, lab=None)
    c1, c2 = 0.25 + lam / 2, 0.25 + 1.5 * lam
    b += r'\draw[gray,densely dashed] (%.3f,0.35) -- (%.3f,0.95) (%.3f,0.35) -- (%.3f,0.95);' % (c1, c1, c2, c2)
    b += dimh(c1, c2, 0.8, '30 cm')
    b += r'\node[above,inner sep=6pt] at (-0.67,0.0) {%s};' % LBL[L]['hand']
    return b + END


f18, lam18 = 2.0, 0.30
sq(TY, 1, r'一名學生每秒把一條長軟彈簧的一端沿軸線來回推拉 2 次，彈簧上出現一列波。下圖顯示彈簧在某一刻的情況，圖中標示了兩個相鄰密部中心的距離。',
   r'A student pushes and pulls one end of a long slinky spring back and forth along its axis twice per second, and a wave appears on the spring. The figure shows the spring at an instant, with the distance between the centres of two adjacent compressions marked.',
   [P(1, 1, r'這是橫波還是縱波？', r'Is this a transverse or a longitudinal wave?', r'縱波 \quad 1A', r'Longitudinal \quad 1A', '1A'),
    P(1, 2, r'描述彈簧線圈的振動方向。', r'Describe the direction of vibration of the coils.',
      r'沿彈簧軸線（與傳播方向平行）來回振動 \quad 1', r'Back and forth along the axis of the spring (parallel to the direction of travel) \quad 1', '1'),
    P(2, 3, r'求波的速率。', r'Find the speed of the wave.',
      r'$\lambda=30$ cm $=0.30$ m，$f=2.0$ Hz \quad 1M\\$v=f\lambda=%s$ m s$^{-1}$ \quad 1A' % sf(f18 * lam18, 2),
      r'$\lambda=30$ cm $=0.30$ m, $f=2.0$ Hz \quad 1M\\$v=f\lambda=%s$ m s$^{-1}$ \quad 1A' % sf(f18 * lam18, 2), '1M+1A')],
   **figs(fig_sq18))

# SQ19 中：概念解釋
sq(TY, 2, r'波可以分為橫波和縱波兩類。', r'Waves can be classified as transverse waves and longitudinal waves.',
   [P(2, 3, r'以介質粒子的運動，說明橫波與縱波的分別。', r'In terms of the motion of the particles of the medium, state the difference between a transverse wave and a longitudinal wave.',
      r'橫波：粒子的振動方向與波的傳播方向垂直 \quad 1\\縱波：粒子的振動方向與波的傳播方向平行 \quad 1',
      r'Transverse: particles vibrate perpendicular to the direction of travel \quad 1\\Longitudinal: particles vibrate parallel to the direction of travel \quad 1', '1+1'),
    P(2, 2, r'橫波和縱波各舉一個例子。', r'Give one example each of a transverse wave and a longitudinal wave.',
      r'橫波：例如繩上上下擺動產生的波／地震 S 波 \quad 1\\縱波：例如空氣中的聲波／地震 P 波 \quad 1',
      r'Transverse: e.g. a wave on a rope moved up and down / seismic S wave \quad 1\\Longitudinal: e.g. sound in air / seismic P wave \quad 1', '1+1'),
    P(2, 3, r'一名學生說：「在縱波中，粒子沿波的方向運動，所以縱波會把介質一起帶走。」評論這句說話。', r'A student says, “In a longitudinal wave the particles move along the direction of the wave, so a longitudinal wave carries the medium along with it.” Comment on this statement.',
      r'說法錯誤 \quad 1A\\粒子雖然沿傳播方向運動，但只在平衡位置附近來回振動，沒有淨位移；縱波只傳送能量 \quad 1',
      r'The statement is wrong \quad 1A\\Although the particles move along the direction of travel, they only vibrate back and forth about their equilibrium positions with no net displacement; the wave transfers energy only \quad 1', '1A+1')])

# SQ20 難：觀測站表格
vP20, vS20 = 8.0, 5.0
D20 = [100, 200, 300]
tp20 = [d / vP20 for d in D20]
ts20 = [d / vS20 for d in D20]
d20x = 450
def fig_sq20(L):
    h = {'zh': ('觀測站', '與震源的距離 / km', 'P 波到達時間 / s', 'S 波到達時間 / s'),
         'en': ('station', 'distance from source / km', 'arrival time of P wave / s', 'arrival time of S wave / s')}[L]
    rr = [[h[0], h[1], h[2], h[3]]] + [[n, str(D20[i]), sf(tp20[i], 3), sf(ts20[i], 3)] for i, n in enumerate('XYZ')]
    return table(rr)


sq(TY, 3, r'某次地震發生後，三個觀測站 X、Y、Z 錄得 P 波（縱波）及 S 波（橫波）的到達時間（由地震發生時起計），如下表所示。',
   r'After an earthquake, three stations X, Y and Z record the arrival times of the P waves (longitudinal) and the S waves (transverse), measured from the moment the earthquake occurs, as shown in the table.',
   [P(2, 3, r'利用表中數據，求 P 波和 S 波的速率。', r'Using the data in the table, find the speeds of the P waves and the S waves.',
      r'P 波：$\dfrac{300-100}{%s-%s}=%s$ km s$^{-1}$ \quad 1A\\S 波：$\dfrac{300-100}{%s-%s}=%s$ km s$^{-1}$ \quad 1A' % (sf(tp20[2], 3), sf(tp20[0], 3), sf(vP20, 2), sf(ts20[2], 3), sf(ts20[0], 3), sf(vS20, 2)),
      r'P waves: $\dfrac{300-100}{%s-%s}=%s$ km s$^{-1}$ \quad 1A\\S waves: $\dfrac{300-100}{%s-%s}=%s$ km s$^{-1}$ \quad 1A' % (sf(tp20[2], 3), sf(tp20[0], 3), sf(vP20, 2), sf(ts20[2], 3), sf(ts20[0], 3), sf(vS20, 2)), '1A+1A'),
    P(2, 3, r'另一個觀測站 W 與震源相距 450 km。預測 W 錄得 P 波與 S 波到達的時間相差多少。', r'Another station W is 450 km from the source. Predict the time interval between the arrivals of the P waves and the S waves at W.',
      r'$\Delta t=\dfrac{450}{5.0}-\dfrac{450}{8.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(d20x / vS20 - d20x / vP20, 3),
      r'$\Delta t=\dfrac{450}{5.0}-\dfrac{450}{8.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(d20x / vS20 - d20x / vP20, 3), '1M+1A'),
    P(2, 3, r'某觀測站只錄得 P 波，錄不到 S 波。已知 S 波不能在液體中傳播，而 P 波可以。就此提出一個解釋。', r'A certain station records only P waves and no S waves. It is known that S waves cannot travel through liquids while P waves can. Suggest an explanation.',
      r'由震源到該觀測站的路徑上有液體層（例如地球內部的液態層） \quad 1\\S 波（橫波）不能穿過液體層，P 波（縱波）可以，所以只錄得 P 波 \quad 1',
      r'The path from the source to that station passes through a liquid layer (e.g. a liquid layer inside the Earth) \quad 1\\S waves (transverse) cannot pass through the liquid but P waves (longitudinal) can, so only P waves are recorded \quad 1', '1+1')],
   **figs(fig_sq20))

# =====================================================================
# SQ：描述波的物理量（10 題）
# =====================================================================
# TS1 易：位移–距離圖
_fs1 = sinf(10, 2)
f_s1, lam_s1 = 5.0, 0.40
def fig_ts1(L):
    xt = {i: ('%.1f' % (0.04 * i)) if i else '0' for i in range(0, 21, 5)}
    yt = {2: '2', 0: '0', -2: '$-2$'}
    return PIC + wgraph(_fs1, 20, 3, XD[L] + ' / m', YD[L] + ' / cm', xt, yt, arrow=(WT[L],)) + END


sq(TM, 1, r'一個頻率為 5.0 Hz 的振動器在一條長繩上產生一列橫波。下圖是這列波在某一刻的位移–距離圖。',
   r'A vibrator of frequency 5.0 Hz produces a transverse wave on a long rope. The figure is the displacement–distance graph of the wave at an instant.',
   [P(1, 1, r'寫出波的振幅。', r'State the amplitude of the wave.', r'2 cm \quad 1A', r'2 cm \quad 1A', '1A'),
    P(1, 1, r'寫出波的波長。', r'State the wavelength of the wave.', r'0.40 m \quad 1A', r'0.40 m \quad 1A', '1A'),
    P(2, 3, r'求波的速率。', r'Find the speed of the wave.',
      r'$v=f\lambda=5.0\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(f_s1 * lam_s1, 2),
      r'$v=f\lambda=5.0\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(f_s1 * lam_s1, 2), '1M+1A')],
   **figs(fig_ts1))

# TS2 中：位移–時間圖
_fs2 = sinf(8, 3)
T_s2, lam_s2 = 0.40, 0.60
def fig_ts2(L):
    xt = {i: ('%.1f' % (0.05 * i)) if i else '0' for i in range(0, 21, 4)}
    yt = {3: '3', 0: '0', -3: '$-3$'}
    return PIC + wgraph(_fs2, 20, 4, XT[L] + ' / s', YD[L] + ' / cm', xt, yt) + END


sq(TM, 2, r'一列橫波沿一條繩傳播，波長為 0.60 m。下圖是繩上一點 X 的位移–時間圖。',
   r'A transverse wave of wavelength 0.60 m travels along a rope. The figure is the displacement–time graph of a point X on the rope.',
   [P(2, 2, r'寫出波的振幅和周期。', r'State the amplitude and the period of the wave.',
      r'振幅 3 cm \quad 1A\\周期 0.40 s \quad 1A', r'Amplitude 3 cm \quad 1A\\Period 0.40 s \quad 1A', '1A+1A'),
    P(1, 2, r'求波的頻率。', r'Find the frequency of the wave.',
      r'$f=\dfrac{1}{0.40}=%s$ Hz \quad 1A' % sf(1 / T_s2, 2), r'$f=\dfrac{1}{0.40}=%s$ Hz \quad 1A' % sf(1 / T_s2, 2), '1A'),
    P(2, 3, r'求波的速率。', r'Find the speed of the wave.',
      r'$v=f\lambda=%s\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(1 / T_s2, 2), sf(lam_s2 / T_s2, 2)),
      r'$v=f\lambda=%s\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(1 / T_s2, 2), sf(lam_s2 / T_s2, 2)), '1M+1A')],
   **figs(fig_ts2))

# TS3 中：頻率–波長表
F3 = [10, 15, 20, 30]
L3 = [1.20, 0.80, 0.60, 0.40]
V3 = [F3[i] * L3[i] for i in range(4)]
assert all(abs(v - 12) < 1e-9 for v in V3)
def fig_ts3(L):
    h = {'zh': ('頻率 $f$ / Hz', '波長 $\\lambda$ / m'), 'en': ('frequency $f$ / Hz', 'wavelength $\\lambda$ / m')}[L]
    return table([[h[0]] + [str(v) for v in F3], [h[1]] + ['%.2f' % v for v in L3]])


sq(TM, 2, r'一名學生用振動器在一條拉緊的弦線上產生橫波，弦線的張力保持不變。她改變振動器的頻率，並量度每次的波長，結果如下表。',
   r'A student uses a vibrator to produce transverse waves on a stretched string, keeping the tension of the string unchanged. She changes the frequency of the vibrator and measures the wavelength each time. The results are shown in the table.',
   [P(2, 3, r'計算每次的波速。', r'Calculate the wave speed in each case.',
      r'$v=f\lambda$：$10\times1.20$、$15\times0.80$、$20\times0.60$、$30\times0.40$ \quad 1M\\四次都是 12 m s$^{-1}$ \quad 1A',
      r'$v=f\lambda$: $10\times1.20$, $15\times0.80$, $20\times0.60$, $30\times0.40$ \quad 1M\\All four are 12 m s$^{-1}$ \quad 1A', '1M+1A'),
    P(1, 2, r'由 (a) 的結果可得出甚麼結論？', r'What conclusion can be drawn from the results of (a)?',
      r'波速不隨頻率改變，由介質（弦線及其張力）決定 \quad 1', r'The wave speed does not change with frequency; it is decided by the medium (the string and its tension) \quad 1', '1'),
    P(2, 2, r'預測頻率為 48 Hz 時的波長。', r'Predict the wavelength when the frequency is 48 Hz.',
      r'$\lambda=\dfrac{v}{f}=\dfrac{12}{48}$ \quad 1M\\$=%s$ m \quad 1A' % sf(12 / 48, 2), r'$\lambda=\dfrac{v}{f}=\dfrac{12}{48}$ \quad 1M\\$=%s$ m \quad 1A' % sf(12 / 48, 2), '1M+1A')],
   **figs(fig_ts3))


# TS4 中：水波槽俯視
def fig_ts4(L):
    t = {'zh': ('起波器', '波峰'), 'en': ('dipper', 'crests')}[L]
    b = PIC + r'\draw[thick] (0,-1.6) rectangle (9.2,1.6);'
    b += r'\draw[line width=3pt,gray] (0.6,-1.3) -- (0.6,1.3); \node[above,inner sep=3pt,fill=white] at (0.6,1.6) {%s};' % t[0]
    xs = [1.5 + 1.1 * k for k in range(7)]
    for x in xs:
        b += r'\draw[thick] (%.3f,-1.4) -- (%.3f,1.4);' % (x, x)
    b += r'\node[above,inner sep=3pt] at (%.3f,1.6) {%s};' % (xs[3], t[1])
    b += r'\draw[gray] (%.3f,-1.4) -- (%.3f,-2.15) (%.3f,-1.4) -- (%.3f,-2.15);' % (xs[0], xs[0], xs[-1], xs[-1])
    b += dimh(xs[0], xs[-1], -2.0, '8.4 cm', 'below')
    return b + END


lam_t4, f_t4 = 8.4 / 6, 12
sq(TM, 2, r'下圖顯示水波槽中直線水波的俯視圖（不按比例），實線表示某一刻的波峰。起波器的頻率是 12 Hz。圖中標示了第一條至最後一條波峰的距離。',
   r'The figure shows a top view of straight water waves in a ripple tank (not to scale). The solid lines show the crests at an instant. The frequency of the dipper is 12 Hz. The distance between the first and the last crests is marked.',
   [P(2, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
      r'7 條波峰之間有 6 個波長 \quad 1M\\$\lambda=\dfrac{8.4}{6}=%s$ cm \quad 1A' % sf(lam_t4, 2),
      r'There are 6 wavelengths between 7 crests \quad 1M\\$\lambda=\dfrac{8.4}{6}=%s$ cm \quad 1A' % sf(lam_t4, 2), '1M+1A'),
    P(1, 2, r'求水波的速率。', r'Find the speed of the water waves.',
      r'$v=f\lambda=12\times%s=%s$ cm s$^{-1}$ \quad 1A' % (sf(lam_t4, 2), sf(f_t4 * lam_t4, 3)),
      r'$v=f\lambda=12\times%s=%s$ cm s$^{-1}$ \quad 1A' % (sf(lam_t4, 2), sf(f_t4 * lam_t4, 3)), '1A'),
    P(2, 3, r'若把起波器的頻率增至 24 Hz，水深不變，預測水波的波長，並解釋你的答案。', r'If the frequency of the dipper is increased to 24 Hz with the water depth unchanged, predict the wavelength of the water waves and explain your answer.',
      r'水深不變，波速不變 \quad 1\\$\lambda=\dfrac{%s}{24}=%s$ cm（頻率加倍，波長減半） \quad 1A' % (sf(f_t4 * lam_t4, 3), sf(lam_t4 / 2, 2)),
      r'The depth is unchanged, so the wave speed is unchanged \quad 1\\$\lambda=\dfrac{%s}{24}=%s$ cm (doubling the frequency halves the wavelength) \quad 1A' % (sf(f_t4 * lam_t4, 3), sf(lam_t4 / 2, 2)), '1+1A')],
   **figs(fig_ts4))

# TS5 難：深水進入淺水
ld5, vd5, vs5 = 3.00, 24.0, 15.0
f5 = vd5 / ld5
ls5 = vs5 / f5
sq(TM, 3, r'在水波槽中，直線水波由深水區進入淺水區。在深水區，水波的波長是 3.00 cm，速率是 24.0 cm s$^{-1}$；在淺水區，水波的速率是 15.0 cm s$^{-1}$。',
   r'In a ripple tank, straight water waves pass from a deep region into a shallow region. In the deep region the wavelength is 3.00 cm and the speed is 24.0 cm s$^{-1}$; in the shallow region the speed is 15.0 cm s$^{-1}$.',
   [P(2, 3, r'求水波在淺水區的頻率，並解釋你的答案。', r'Find the frequency of the water waves in the shallow region and explain your answer.',
      r'$f=\dfrac{24.0}{3.00}=%s$ Hz \quad 1A\\頻率由起波器（波源）決定，進入淺水區後不變 \quad 1' % sf(f5, 3),
      r'$f=\dfrac{24.0}{3.00}=%s$ Hz \quad 1A\\The frequency is decided by the dipper (the source) and is unchanged in the shallow region \quad 1' % sf(f5, 3), '1A+1'),
    P(2, 2, r'求水波在淺水區的波長。', r'Find the wavelength of the water waves in the shallow region.',
      r'$\lambda=\dfrac{v}{f}=\dfrac{15.0}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(f5, 3), sf(ls5, 3)),
      r'$\lambda=\dfrac{v}{f}=\dfrac{15.0}{%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(f5, 3), sf(ls5, 3)), '1M+1A'),
    P(1, 2, r'一名學生說：「水波在淺水區慢了，所以頻率也減少了。」指出這句說話的錯處。', r'A student says, “The water waves are slower in the shallow region, so their frequency also decreases.” Point out the mistake in this statement.',
      r'波速減少是因為介質（水深）改變，頻率不變，減少的是波長 \quad 1', r'The speed drops because the medium (depth) changes; the frequency stays the same and it is the wavelength that decreases \quad 1', '1')])

# TS6 中：兩個浮標
lam6b = 6.0
dXY = 2.5 * lam6b
f6b = 12 / 60
v6b = f6b * lam6b
def fig_ts6(L):
    b = water(L, 9.6, 2.4, 0.4, objs=[(2.4, 'buoy', 'X'), (8.4, 'buoy', 'Y')], depth=0.9,
              extra=(r'\draw[gray] (2.4,-1.3) -- (2.4,-1.85) (8.4,-1.3) -- (8.4,-1.85);' + dimh(2.4, 8.4, -1.7, '15 m', 'below')))
    return b


sq(TM, 2, r'下圖顯示海面上兩個浮標 X 和 Y 在某一刻的情況（不按比例），兩者沿海浪的傳播方向相距 15 m。此刻 X 在波峰、Y 在波谷，兩者之間有兩個波峰。每個浮標每分鐘上下振動 12 次。',
   r'The figure shows two buoys X and Y on the sea at an instant (not to scale). They are 15 m apart along the direction of travel of the waves. At this instant X is at a crest and Y is at a trough, and there are two crests between them. Each buoy moves up and down 12 times per minute.',
   [P(1, 2, r'求海浪的波長。', r'Find the wavelength of the waves.',
      r'X 至 Y 有 2.5 個波長：$\lambda=\dfrac{15}{2.5}=%s$ m \quad 1A' % sf(lam6b, 2),
      r'There are 2.5 wavelengths from X to Y: $\lambda=\dfrac{15}{2.5}=%s$ m \quad 1A' % sf(lam6b, 2), '1A'),
    P(2, 2, r'求海浪的頻率和周期。', r'Find the frequency and the period of the waves.',
      r'$f=\dfrac{12}{60}=%s$ Hz \quad 1A\\$T=\dfrac{1}{f}=%s$ s \quad 1A' % (sf(f6b, 2), sf(1 / f6b, 2)),
      r'$f=\dfrac{12}{60}=%s$ Hz \quad 1A\\$T=\dfrac{1}{f}=%s$ s \quad 1A' % (sf(f6b, 2), sf(1 / f6b, 2)), '1A+1A'),
    P(1, 2, r'求海浪的速率。', r'Find the speed of the waves.',
      r'$v=f\lambda=%s\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(f6b, 2), sf(lam6b, 2), sf(v6b, 2)),
      r'$v=f\lambda=%s\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(f6b, 2), sf(lam6b, 2), sf(v6b, 2)), '1A'),
    P(1, 2, r'X 處的波峰要多久才傳到 Y？', r'How long does the crest at X take to reach Y?',
      r'$t=\dfrac{15}{%s}=%s$ s \quad 1A' % (sf(v6b, 2), sf(dXY / v6b, 3)), r'$t=\dfrac{15}{%s}=%s$ s \quad 1A' % (sf(v6b, 2), sf(dXY / v6b, 3)), '1A')],
   **figs(fig_ts6))

# TS7 中：手擺繩
f7, A7, lam7 = 3.0, 0.20, 1.0
sq(TM, 2, r'一名學生每秒把一條長繩的一端上下擺動 3 次，手由最高點至最低點相距 0.40 m。繩上相鄰兩個波峰相距 1.0 m。',
   r'A student moves one end of a long rope up and down 3 times per second. The hand moves 0.40 m from its highest point to its lowest point. Adjacent crests on the rope are 1.0 m apart.',
   [P(2, 3, r'求波的振幅和速率。', r'Find the amplitude and the speed of the wave.',
      r'振幅 $=\dfrac{0.40}{2}=%s$ m \quad 1A\\$v=f\lambda=3.0\times1.0=%s$ m s$^{-1}$ \quad 1A' % (sf(A7, 2), sf(f7 * lam7, 2)),
      r'Amplitude $=\dfrac{0.40}{2}=%s$ m \quad 1A\\$v=f\lambda=3.0\times1.0=%s$ m s$^{-1}$ \quad 1A' % (sf(A7, 2), sf(f7 * lam7, 2)), '1A+1A'),
    P(1, 2, r'在 1 s 內，手走了多少路程？', r'What distance does the hand travel in 1 s?',
      r'$3\times4\times0.20=%s$ m \quad 1A' % sf(3 * 4 * A7, 2), r'$3\times4\times0.20=%s$ m \quad 1A' % sf(3 * 4 * A7, 2), '1A'),
    P(2, 3, r'學生改為每秒擺動 5 次，繩及其張力不變。預測新的波速和波長。', r'The student now moves the rope 5 times per second, with the rope and its tension unchanged. Predict the new wave speed and wavelength.',
      r'波速不變，仍為 %s m s$^{-1}$ \quad 1A\\$\lambda=\dfrac{%s}{5.0}=%s$ m \quad 1A' % (sf(f7 * lam7, 2), sf(f7 * lam7, 2), sf(f7 * lam7 / 5, 2)),
      r'The wave speed is unchanged at %s m s$^{-1}$ \quad 1A\\$\lambda=\dfrac{%s}{5.0}=%s$ m \quad 1A' % (sf(f7 * lam7, 2), sf(f7 * lam7, 2), sf(f7 * lam7 / 5, 2)), '1A+1A')])

# TS8 易：定義
sq(TM, 1, r'一個振動器在一條弦線上產生頻率為 25 Hz、波長為 0.12 m 的橫波。',
   r'A vibrator produces a transverse wave of frequency 25 Hz and wavelength 0.12 m on a string.',
   [P(1, 2, r'甚麼是波的「頻率」？', r'What is meant by the “frequency” of a wave?',
      r'每秒內介質粒子完成振動的次數（或每秒經過某點的完整波數目） \quad 1', r'The number of complete oscillations made by a particle of the medium per second (or the number of complete waves passing a point per second) \quad 1', '1'),
    P(1, 2, r'甚麼是波的「振幅」？', r'What is meant by the “amplitude” of a wave?',
      r'粒子偏離平衡位置的最大位移 \quad 1', r'The maximum displacement of a particle from its equilibrium position \quad 1', '1'),
    P(1, 1, r'求波的周期。', r'Find the period of the wave.',
      r'$T=\dfrac{1}{25}=%s$ s \quad 1A' % sf(1 / 25, 2), r'$T=\dfrac{1}{25}=%s$ s \quad 1A' % sf(1 / 25, 2), '1A'),
    P(1, 1, r'求波的速率。', r'Find the speed of the wave.',
      r'$v=f\lambda=25\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(25 * 0.12, 2), r'$v=f\lambda=25\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(25 * 0.12, 2), '1A')])

# TS9 中：兩幅線圖
_fa9 = sinf(8, 2)
_fb9 = sinf(8, 2, math.pi)
lam9, T9 = 0.80, 0.40
def fig_ts9(L):
    g = {'zh': ('圖 1', '圖 2'), 'en': ('Graph 1', 'Graph 2')}[L]
    xa = {i: ('%.1f' % (0.1 * i)) if i else '0' for i in range(0, 17, 4)}
    xb = {i: ('%.1f' % (0.05 * i)) if i else '0' for i in range(0, 17, 4)}
    yt = {2: '2', 0: '0', -2: '$-2$'}
    b = PIC + wgraph(_fa9, 16, 3, XD[L] + ' / m', YD[L] + ' / cm', xa, yt, y0=0.0)
    b += r'\node[right,font=\bfseries] at (9.3,1.2) {%s};' % g[0]
    b += wgraph(_fb9, 16, 3, XT[L] + ' / s', YD[L] + ' / cm', xb, yt, y0=-5.2)
    b += r'\node[right,font=\bfseries] at (9.3,-4.0) {%s};' % g[1]
    return b + END


sq(TM, 2, r'圖 1 是一列沿繩傳播的橫波在某一刻的位移–距離圖；圖 2 是同一條繩上一點的位移–時間圖。',
   r'Graph 1 is the displacement–distance graph, at an instant, of a transverse wave travelling along a rope. Graph 2 is the displacement–time graph of a point on the same rope.',
   [P(1, 1, r'寫出波長。', r'State the wavelength.', r'0.80 m（由圖 1） \quad 1A', r'0.80 m (from Graph 1) \quad 1A', '1A'),
    P(1, 1, r'寫出周期。', r'State the period.', r'0.40 s（由圖 2） \quad 1A', r'0.40 s (from Graph 2) \quad 1A', '1A'),
    P(2, 2, r'求波的速率。', r'Find the speed of the wave.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.80}{0.40}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(lam9 / T9, 2),
      r'$v=\dfrac{\lambda}{T}=\dfrac{0.80}{0.40}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(lam9 / T9, 2), '1M+1A'),
    P(1, 2, r'一名學生由圖 2 讀出相鄰兩個波峰相距 0.40，便說波長是 0.40 m。指出他的錯處。', r'A student reads from Graph 2 that adjacent crests are 0.40 apart and says that the wavelength is 0.40 m. Point out his mistake.',
      r'圖 2 的橫軸是時間，相鄰波峰的間隔 0.40 s 是周期，不是波長 \quad 1', r'The horizontal axis of Graph 2 is time; the 0.40 s between adjacent crests is the period, not the wavelength \quad 1', '1')],
   **figs(fig_ts9))

# TS10 難：頻率增加、波長減少
la10, lb10, df10 = 30.0, 20.0, 4.0
f10 = lb10 * df10 / (la10 - lb10)
v10 = f10 * la10
sq(TM, 3, r'一個振動器在一條拉緊的弦線上產生橫波，波長為 30 cm。把振動器的頻率增加 4.0 Hz（弦線張力不變）後，波長變為 20 cm。',
   r'A vibrator produces a transverse wave of wavelength 30 cm on a stretched string. After the frequency of the vibrator is increased by 4.0 Hz (the tension of the string is unchanged), the wavelength becomes 20 cm.',
   [P(1, 2, r'頻率改變前後，哪一個物理量保持不變？', r'Which physical quantity stays the same before and after the change of frequency?',
      r'波速 \quad 1A', r'The wave speed \quad 1A', '1A'),
    P(3, 4, r'求振動器原來的頻率。', r'Find the original frequency of the vibrator.',
      r'$v=f\times30=(f+4.0)\times20$ \quad 1M+1M\\$f=%s$ Hz \quad 1A' % sf(f10, 2),
      r'$v=f\times30=(f+4.0)\times20$ \quad 1M+1M\\$f=%s$ Hz \quad 1A' % sf(f10, 2), '2M+1A'),
    P(1, 2, r'求波速。', r'Find the wave speed.',
      r'$v=%s\times0.30=%s$ m s$^{-1}$ \quad 1A' % (sf(f10, 2), sf(v10 / 100, 2)), r'$v=%s\times0.30=%s$ m s$^{-1}$ \quad 1A' % (sf(f10, 2), sf(v10 / 100, 2)), '1A')])
assert abs(f10 - 8) < 1e-9

# =====================================================================
# S：短計算（橫波與縱波 13 題、描述波的物理量 7 題）
# =====================================================================
vP, vS, gap = 6.0, 3.5, 50.0
d = gap / (1 / vS - 1 / vP)
s(TY, 2, 3, 4, r'地震時，P 波（縱波）以 6.0 km s$^{-1}$、S 波（橫波）以 3.5 km s$^{-1}$ 在地殼中傳播。一個觀測站錄得 P 波比 S 波早 50 s 到達。求觀測站與震源的距離。',
  r'In an earthquake, P waves (longitudinal) travel at 6.0 km s$^{-1}$ and S waves (transverse) at 3.5 km s$^{-1}$ in the Earth’s crust. A station records the P waves 50 s before the S waves. Find the distance between the station and the source.',
  r'$\dfrac{d}{3.5}-\dfrac{d}{6.0}=50$ \quad 1M+1M\\$d=%s$ km \quad 1A' % sf(d, 2),
  r'$\dfrac{d}{3.5}-\dfrac{d}{6.0}=50$ \quad 1M+1M\\$d=%s$ km \quad 1A' % sf(d, 2))
assert abs(d - 420) < 1e-6

d2, vP2, vS2 = 180.0, 7.2, 4.0
s(TY, 1, 2, 3, r'一個觀測站與地震的震源相距 180 km。P 波以 7.2 km s$^{-1}$、S 波以 4.0 km s$^{-1}$ 傳播。求觀測站錄得兩種波到達的時間相差多少。',
  r'A station is 180 km from the source of an earthquake. P waves travel at 7.2 km s$^{-1}$ and S waves at 4.0 km s$^{-1}$. Find the time interval between the arrivals of the two waves at the station.',
  r'$t_P=\dfrac{180}{7.2}=%s$ s，$t_S=\dfrac{180}{4.0}=%s$ s \quad 1M\\相差 $%s$ s \quad 1A' % (sf(d2 / vP2, 2), sf(d2 / vS2, 2), sf(d2 / vS2 - d2 / vP2, 2)),
  r'$t_P=\dfrac{180}{7.2}=%s$ s, $t_S=\dfrac{180}{4.0}=%s$ s \quad 1M\\Interval $=%s$ s \quad 1A' % (sf(d2 / vP2, 2), sf(d2 / vS2, 2), sf(d2 / vS2 - d2 / vP2, 2)))

s(TY, 2, 2, 3, r'一個浮標浮在水面上，在 $t=0$ 時位於波峰。水波的振幅是 3.0 cm，周期是 2.0 s。求由 $t=0$ 至 $t=10$ s 浮標所走的總路程，以及在 $t=10$ s 時浮標相對 $t=0$ 時位置的位移。',
  r'A buoy floats on water and is at a crest at $t=0$. The water waves have amplitude 3.0 cm and period 2.0 s. Find the total distance travelled by the buoy from $t=0$ to $t=10$ s, and its displacement at $t=10$ s from its position at $t=0$.',
  r'$\dfrac{10}{2.0}=5$ 個周期，路程 $=5\times4\times3.0=%s$ cm \quad 1A\\經過整數個周期，回到波峰，位移 $=0$ \quad 1A' % sf(60, 2),
  r'$\dfrac{10}{2.0}=5$ periods, distance $=5\times4\times3.0=%s$ cm \quad 1A\\After a whole number of periods it is back at the crest, so displacement $=0$ \quad 1A' % sf(60, 2))

C4_, t4_, st4 = 600.0, 40.0, 0.80
v4_ = C4_ / t4_
s(TY, 2, 2, 3, r'一個運動場的看台環繞一周長 600 m，觀眾玩「人浪」，人浪環繞一周需時 40 s。每名觀眾站起後維持站立 0.80 s 才坐下。求在任何時刻，站立的觀眾所佔看台的長度。',
  r'The stand of a stadium goes round for a length of 600 m. Spectators make a “Mexican wave” which takes 40 s to go round once. Each spectator stays standing for 0.80 s before sitting down. Find the length of the stand occupied by standing spectators at any instant.',
  r'$v=\dfrac{600}{40}=%s$ m s$^{-1}$ \quad 1M\\長度 $=%s\times0.80=%s$ m \quad 1A' % (sf(v4_, 2), sf(v4_, 2), sf(v4_ * st4, 2)),
  r'$v=\dfrac{600}{40}=%s$ m s$^{-1}$ \quad 1M\\Length $=%s\times0.80=%s$ m \quad 1A' % (sf(v4_, 2), sf(v4_, 2), sf(v4_ * st4, 2)))

s(TY, 1, 2, 3, r'一個橫脈衝沿一條拉緊的長繩傳播，在 1.5 s 內前進了 6.0 m。繩上繫着一條絲帶，與脈衝現時位置相距 4.5 m。求脈衝的速率，以及絲帶開始運動前還要等多久。',
  r'A transverse pulse travels along a long stretched rope and advances 6.0 m in 1.5 s. A ribbon is tied to the rope 4.5 m ahead of the present position of the pulse. Find the speed of the pulse and how long it takes before the ribbon starts to move.',
  r'$v=\dfrac{6.0}{1.5}=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{4.5}{%s}=%s$ s \quad 1A' % (sf(4.0, 2), sf(4.0, 2), sf(4.5 / 4.0, 3)),
  r'$v=\dfrac{6.0}{1.5}=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{4.5}{%s}=%s$ s \quad 1A' % (sf(4.0, 2), sf(4.0, 2), sf(4.5 / 4.0, 3)))

sp7, dA7, dB7 = 2.0, 0.6, -0.4
sep7 = sp7 - dA7 + dB7
s(TY, 3, 3, 4, r'一列縱波沿一條長彈簧傳播。在平衡位置時，線圈 B 在相鄰線圈 A 右方 2.0 cm。在某一刻，A 向右偏離平衡位置 0.6 cm，B 向左偏離平衡位置 0.4 cm。求此刻 A 與 B 的距離，並指出 A、B 附近是密部還是疏部。',
  r'A longitudinal wave travels along a long spring. At equilibrium, coil B is 2.0 cm to the right of the adjacent coil A. At an instant, A is displaced 0.6 cm to the right of its equilibrium position and B is displaced 0.4 cm to the left of its equilibrium position. Find the separation of A and B at this instant, and state whether there is a compression or a rarefaction near A and B.',
  r'A 的位置 $=0.6$ cm，B 的位置 $=2.0-0.4=1.6$ cm（以 A 的平衡位置為原點） \quad 1M\\距離 $=%s$ cm \quad 1A\\小於 2.0 cm，線圈較密，附近是密部 \quad 1A' % sf(sep7, 2),
  r'Taking the equilibrium position of A as origin: A is at $0.6$ cm and B is at $2.0-0.4=1.6$ cm \quad 1M\\Separation $=%s$ cm \quad 1A\\It is less than 2.0 cm, so the coils are closer together: a compression \quad 1A' % sf(sep7, 2))
assert abs(sep7 - 1.0) < 1e-9

s(TY, 1, 2, 3, r'一名學生把一條長 3.6 m 的軟彈簧的一端向前推一下，一個密部在 1.2 s 內由一端傳到另一端。彈簧上一個線圈貼有膠紙，與手相距 2.4 m。密部離開手後，貼有膠紙的線圈要多久才開始運動？',
  r'A student gives one end of a slinky spring of length 3.6 m a single push, and a compression travels from one end to the other in 1.2 s. A coil marked with tape is 2.4 m from the hand. How long after the compression leaves the hand does the marked coil start to move?',
  r'$v=\dfrac{3.6}{1.2}=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{2.4}{%s}=%s$ s \quad 1A' % (sf(3.0, 2), sf(3.0, 2), sf(0.8, 2)),
  r'$v=\dfrac{3.6}{1.2}=%s$ m s$^{-1}$ \quad 1M\\$t=\dfrac{2.4}{%s}=%s$ s \quad 1A' % (sf(3.0, 2), sf(3.0, 2), sf(0.8, 2)))

vP9, vS9, gap9 = 7.5, 4.2, 45.0
d9 = gap9 / (1 / vS9 - 1 / vP9)
tP9 = d9 / vP9
t0 = 10 * 3600 + 20 - tP9
hh, mm, ss = int(t0 // 3600), int(t0 % 3600 // 60), t0 % 60
ss_s = str(int(Decimal(repr(ss)).quantize(Decimal(1), rounding=ROUND_HALF_UP)))
s(TY, 3, 3, 4, r'一個觀測站在上午 10:00:20 錄得某次地震的 P 波，在上午 10:01:05 錄得 S 波。P 波和 S 波的速率分別為 7.5 km s$^{-1}$ 和 4.2 km s$^{-1}$。求觀測站與震源的距離，並估計地震發生的時間（準確至秒）。',
  r'A station records the P waves of an earthquake at 10:00:20 a.m. and the S waves at 10:01:05 a.m. The speeds of the P waves and the S waves are 7.5 km s$^{-1}$ and 4.2 km s$^{-1}$ respectively. Find the distance between the station and the source, and estimate the time at which the earthquake occurred (to the nearest second).',
  r'$\dfrac{d}{4.2}-\dfrac{d}{7.5}=45$ \quad 1M\\$d=%s$ km \quad 1A\\P 波行了 $\dfrac{%s}{7.5}=%s$ s，地震約在上午 %d:%02d:%s 發生 \quad 1A' % (sf(d9, 3), sf(d9, 3), sf(tP9, 3), hh, mm, ss_s.zfill(2)),
  r'$\dfrac{d}{4.2}-\dfrac{d}{7.5}=45$ \quad 1M\\$d=%s$ km \quad 1A\\The P waves took $\dfrac{%s}{7.5}=%s$ s, so the earthquake occurred at about %d:%02d:%s a.m. \quad 1A' % (sf(d9, 3), sf(d9, 3), sf(tP9, 3), hh, mm, ss_s.zfill(2)))

d10_, gap10, vP10 = 210.0, 25.0, 7.0
tP10 = d10_ / vP10
vS10 = d10_ / (tP10 + gap10)
s(TY, 3, 3, 4, r'一個觀測站與地震的震源相距 210 km。P 波的速率是 7.0 km s$^{-1}$。觀測站錄得 S 波比 P 波遲 25 s 到達。求 S 波的速率。',
  r'A station is 210 km from the source of an earthquake. The speed of the P waves is 7.0 km s$^{-1}$. The station records the S waves 25 s after the P waves. Find the speed of the S waves.',
  r'$t_P=\dfrac{210}{7.0}=%s$ s \quad 1M\\$t_S=%s+25=%s$ s \quad 1M\\$v_S=\dfrac{210}{%s}=%s$ km s$^{-1}$ \quad 1A' % (sf(tP10, 2), sf(tP10, 2), sf(tP10 + gap10, 2), sf(tP10 + gap10, 2), sf(vS10, 2)),
  r'$t_P=\dfrac{210}{7.0}=%s$ s \quad 1M\\$t_S=%s+25=%s$ s \quad 1M\\$v_S=\dfrac{210}{%s}=%s$ km s$^{-1}$ \quad 1A' % (sf(tP10, 2), sf(tP10, 2), sf(tP10 + gap10, 2), sf(tP10 + gap10, 2), sf(vS10, 2)))

v11, t11 = 3.0, 0.20
s(TY, 2, 2, 3, r'一個橫脈衝以 3.0 m s$^{-1}$ 沿一條長繩傳播。脈衝經過繩上一條絲帶時，絲帶由靜止向上升起，再回到原來位置，整個過程歷時 0.20 s。求脈衝沿繩的長度。',
  r'A transverse pulse travels along a long rope at 3.0 m s$^{-1}$. As the pulse passes a ribbon on the rope, the ribbon rises from rest and returns to its original position, taking 0.20 s altogether. Find the length of the pulse along the rope.',
  r'脈衝經過絲帶需時 0.20 s，即脈衝長度 $=vt$ \quad 1M\\$=3.0\times0.20=%s$ m \quad 1A' % sf(v11 * t11, 2),
  r'The pulse takes 0.20 s to pass the ribbon, so its length $=vt$ \quad 1M\\$=3.0\times0.20=%s$ m \quad 1A' % sf(v11 * t11, 2))

s(TY, 1, 2, 3, r'一個運動場的看台環繞一周長 800 m。觀眾玩「人浪」，人浪環繞看台一周需時 50 s。求人浪的速率，以及人浪環繞看台 3 周所需的時間。',
  r'The stand of a stadium goes round for a length of 800 m. Spectators make a “Mexican wave”, which takes 50 s to go round the stand once. Find the speed of the Mexican wave and the time it takes to go round the stand 3 times.',
  r'$v=\dfrac{800}{50}=%s$ m s$^{-1}$ \quad 1A\\$t=3\times50=%s$ s \quad 1A' % (sf(16, 2), sf(150, 3)),
  r'$v=\dfrac{800}{50}=%s$ m s$^{-1}$ \quad 1A\\$t=3\times50=%s$ s \quad 1A' % (sf(16, 2), sf(150, 3)))

m13, v13 = 4.0e-3, 0.25
KE13 = 0.5 * m13 * v13 ** 2
s(TY, 2, 2, 3, r'一塊質量 4.0 g 的軟木塞浮在水面上。水波經過時，軟木塞上下振動，最高速率為 0.25 m s$^{-1}$。求軟木塞的最大動能，並指出這能量從哪裏來。',
  r'A cork of mass 4.0 g floats on water. When water waves pass, the cork moves up and down with a maximum speed of 0.25 m s$^{-1}$. Find the maximum kinetic energy of the cork and state where this energy comes from.',
  r'$E_k=\dfrac{1}{2}mv^2=\dfrac{1}{2}(4.0\times10^{-3})(0.25)^2=%s$ J \quad 1A\\能量由水波從波源傳來 \quad 1A' % sci(KE13, 3),
  r'$E_k=\dfrac{1}{2}mv^2=\dfrac{1}{2}(4.0\times10^{-3})(0.25)^2=%s$ J \quad 1A\\The energy is carried by the water waves from the source \quad 1A' % sci(KE13, 3))

hw14 = 0.45
s(TY, 2, 2, 3, r'一隻玩具船浮在水面上，水波的一個波峰與相鄰波谷的水平距離為 0.45 m。水波向前傳播了 3 個波長。求這段時間內波形前進的距離，以及玩具船在水平方向的淨位移。',
  r'A toy boat floats on water. The horizontal distance between a crest and the adjacent trough of the water waves is 0.45 m. The waves travel forward through 3 wavelengths. Find the distance moved by the waveform during this time, and the net horizontal displacement of the toy boat.',
  r'$\lambda=2\times0.45=0.90$ m，波形前進 $3\times0.90=%s$ m \quad 1A\\玩具船只上下振動，水平淨位移 $=0$ \quad 1A' % sf(3 * 2 * hw14, 2),
  r'$\lambda=2\times0.45=0.90$ m, so the waveform moves $3\times0.90=%s$ m \quad 1A\\The boat only moves up and down, so its net horizontal displacement $=0$ \quad 1A' % sf(3 * 2 * hw14, 2))

# ---- S：描述波的物理量 ----
s(TM, 1, 2, 3, r'一個振動器以 12 Hz 的頻率在一條繩上產生橫波，波長為 0.25 m。求波的速率。',
  r'A vibrator produces a transverse wave of frequency 12 Hz and wavelength 0.25 m on a rope. Find the speed of the wave.',
  r'$v=f\lambda=12\times0.25$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(3.0, 2), r'$v=f\lambda=12\times0.25$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(3.0, 2))

l2_ = 36.0 / 4
s(TM, 2, 2, 3, r'在水波槽中，第 1 個波峰與第 5 個波峰相距 36 cm。起波器的頻率是 10 Hz。求水波的速率（以 m s$^{-1}$ 表示）。',
  r'In a ripple tank, the 1st crest and the 5th crest are 36 cm apart. The frequency of the dipper is 10 Hz. Find the speed of the water waves in m s$^{-1}$.',
  r'第 1 至第 5 個波峰有 4 個波長：$\lambda=\dfrac{36}{4}=%s$ cm \quad 1M\\$v=10\times0.090=%s$ m s$^{-1}$ \quad 1A' % (sf(l2_, 2), sf(10 * l2_ / 100, 2)),
  r'From the 1st to the 5th crest there are 4 wavelengths: $\lambda=\dfrac{36}{4}=%s$ cm \quad 1M\\$v=10\times0.090=%s$ m s$^{-1}$ \quad 1A' % (sf(l2_, 2), sf(10 * l2_ / 100, 2)))

v3_ = 4.8 / 2.0
s(TM, 1, 2, 3, r'一列橫波在 2.0 s 內沿一條繩前進了 4.8 m，波長為 0.30 m。求波的頻率。',
  r'A transverse wave advances 4.8 m along a rope in 2.0 s. Its wavelength is 0.30 m. Find the frequency of the wave.',
  r'$v=\dfrac{4.8}{2.0}=%s$ m s$^{-1}$ \quad 1M\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.30}=%s$ Hz \quad 1A' % (sf(v3_, 2), sf(v3_, 2), sf(v3_ / 0.30, 2)),
  r'$v=\dfrac{4.8}{2.0}=%s$ m s$^{-1}$ \quad 1M\\$f=\dfrac{v}{\lambda}=\dfrac{%s}{0.30}=%s$ Hz \quad 1A' % (sf(v3_, 2), sf(v3_, 2), sf(v3_ / 0.30, 2)))

T4_ = 30 / 15
s(TM, 2, 2, 3, r'海面上一個水泡浮標在 30 s 內上下振動了 15 次，相鄰兩個波峰相距 1.6 m。求海浪的速率。',
  r'A float on the sea moves up and down 15 times in 30 s. Adjacent crests are 1.6 m apart. Find the speed of the waves.',
  r'$f=\dfrac{15}{30}=%s$ Hz \quad 1M\\$v=f\lambda=%s\times1.6=%s$ m s$^{-1}$ \quad 1A' % (sf(1 / T4_, 2), sf(1 / T4_, 2), sf(1.6 / T4_, 2)),
  r'$f=\dfrac{15}{30}=%s$ Hz \quad 1M\\$v=f\lambda=%s\times1.6=%s$ m s$^{-1}$ \quad 1A' % (sf(1 / T4_, 2), sf(1 / T4_, 2), sf(1.6 / T4_, 2)))

v5_ = 20 * 0.75
s(TM, 2, 2, 3, r'一個振動器以 20 Hz 在一條拉緊的弦線上產生波長 0.75 m 的橫波。把頻率改為 50 Hz，弦線及其張力不變。求新的波長。',
  r'A vibrator at 20 Hz produces a transverse wave of wavelength 0.75 m on a stretched string. The frequency is changed to 50 Hz with the string and its tension unchanged. Find the new wavelength.',
  r'波速不變：$v=20\times0.75=%s$ m s$^{-1}$ \quad 1M\\$\lambda=\dfrac{%s}{50}=%s$ m \quad 1A' % (sf(v5_, 2), sf(v5_, 2), sf(v5_ / 50, 2)),
  r'The speed is unchanged: $v=20\times0.75=%s$ m s$^{-1}$ \quad 1M\\$\lambda=\dfrac{%s}{50}=%s$ m \quad 1A' % (sf(v5_, 2), sf(v5_, 2), sf(v5_ / 50, 2)))

vd6, vs6, ld6 = 0.30, 0.20, 2.4
f6_ = vd6 / (ld6 / 100)
ls6 = vs6 / f6_ * 100
s(TM, 3, 3, 4, r'水波在深水區的速率是 0.30 m s$^{-1}$，波長是 2.4 cm。水波進入淺水區後，速率變為 0.20 m s$^{-1}$。求水波的頻率及在淺水區的波長。',
  r'Water waves in a deep region have speed 0.30 m s$^{-1}$ and wavelength 2.4 cm. After entering a shallow region, their speed becomes 0.20 m s$^{-1}$. Find the frequency of the waves and their wavelength in the shallow region.',
  r'$f=\dfrac{0.30}{0.024}=%s$ Hz \quad 1A\\頻率由波源決定，在淺水區不變 \quad 1M\\$\lambda=\dfrac{0.20}{%s}=%s$ m $=%s$ cm \quad 1A' % (sf(f6_, 3), sf(f6_, 3), sf(ls6 / 100, 2), sf(ls6, 2)),
  r'$f=\dfrac{0.30}{0.024}=%s$ Hz \quad 1A\\The frequency is decided by the source and is unchanged in the shallow region \quad 1M\\$\lambda=\dfrac{0.20}{%s}=%s$ m $=%s$ cm \quad 1A' % (sf(f6_, 3), sf(f6_, 3), sf(ls6 / 100, 2), sf(ls6, 2)))

T7_, l7_ = 4.0, 18.0
v7_ = l7_ / T7_
s(TM, 2, 3, 4, r'海浪經過一個碼頭時，每 4.0 s 便有一個波峰經過碼頭的一根柱子，相鄰兩個波峰相距 18 m。求海浪的速率，以及一個波峰前進 1.0 km 所需的時間。',
  r'As sea waves pass a pier, a crest passes one of the pier’s pillars every 4.0 s. Adjacent crests are 18 m apart. Find the speed of the waves and the time for a crest to travel 1.0 km.',
  r'$f=\dfrac{1}{4.0}=0.25$ Hz，$v=f\lambda=0.25\times18$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{1000}{%s}=%s$ s \quad 1A' % (sf(v7_, 2), sf(v7_, 2), sf(1000 / v7_, 3)),
  r'$f=\dfrac{1}{4.0}=0.25$ Hz, $v=f\lambda=0.25\times18$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\$t=\dfrac{1000}{%s}=%s$ s \quad 1A' % (sf(v7_, 2), sf(v7_, 2), sf(1000 / v7_, 3)))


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
            assert 2 <= len(q['parts']) <= 4, q['zh']
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8, (tot, q['zh'])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('types', 'MC'): 33, ('types', 'SQ'): 20, ('types', 'S'): 13,
                             ('terms', 'MC'): 17, ('terms', 'SQ'): 10, ('terms', 'S'): 7}), kinds
    dd = Counter(q['diff'] for q in Q)
    assert 26 <= dd[1] <= 34 and 45 <= dd[2] <= 55 and 16 <= dd[3] <= 24, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[k] <= 15 for k in 'ABCD'), ans
    return kinds, dd, ans


_selfcheck()
