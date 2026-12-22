# A1 新題：固定點與定標（批次 A1-b2）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {'fix': {'zh': '固定點與定標', 'en': 'Fixed points and calibration'}}
T = 'fix'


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


def f1(x):
    """一位小數（負號用 $-$）。"""
    s = '%.1f' % (math.floor(x * 10 + 0.5 + 1e-9) / 10)
    if s in ('-0.0',):
        s = '0.0'
    return s


def th(L, L0, L100):
    """比例法求攝氏溫度。"""
    return (L - L0) / (L100 - L0) * 100


def inv(t, L0, L100):
    """由溫度反求測溫性質的數值。"""
    return L0 + t / 100 * (L100 - L0)


FR = r'\dfrac{%s-%s}{%s-%s}\times100'   # (L-L0)/(L100-L0)×100

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def _geom(y, length):
    r, w = 0.15, 0.075
    a = math.degrees(math.acos(w / r))
    jy = y + r * math.sin(math.radians(a))
    top = y + length
    return jy, top


def colpos(y, length, level):
    """figlib.thermometer 液柱頂的 y 座標。"""
    jy, top = _geom(y, length)
    return jy + 0.2 + level * (top - jy - 0.45)


def level_for(y, length, yc):
    jy, top = _geom(y, length)
    return (yc - jy - 0.2) / (top - jy - 0.45)


def dimv(x, y1, y2, lab, side='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)
    s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (side, x, (y1 + y2) / 2, lab)
    return s


def thermos(items, length=3.6, gap=2.6, dim_from='jy', note=None):
    """多支溫度計並排。items: [(標題, level, 長度標籤)]；在右邊畫由玻璃泡頂到液柱頂的長度箭咀。"""
    b = PIC
    for i, (cap, lev, lab) in enumerate(items):
        x = i * gap
        b += thermometer(x, 0, length=length, level=lev)
        jy, top = _geom(0, length)
        yc = colpos(0, length, lev)
        if lab:
            b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.09, jy, x + 0.5, jy, x + 0.04, yc, x + 0.5, yc)
            b += dimv(x + 0.42, jy, yc, lab)
        b += r'\node[below,align=center,font=\footnotesize] at (%.3f,-0.3) {%s};' % (x + 0.25, cap)
    if note:
        b += r'\node[below,font=\footnotesize] at (%.3f,-1.15) {%s};' % ((len(items) - 1) * gap / 2 + 0.25, note)
    return b + END


def ruler_thermo(L, marks, col, rmax=20, unit='cm', length=5.4):
    """溫度計旁放一把直尺（0 至 rmax）；marks: [(讀數, 標籤)] 畫成記號；col：液柱頂的直尺讀數。"""
    y0 = 0.6       # 直尺 0 的位置
    k = (length - 0.9) / rmax
    Y = lambda v: y0 + v * k
    b = PIC
    b += thermometer(0, 0, length=length, level=level_for(0, length, Y(col)))
    # 直尺
    b += r'\draw (-1.35,%.3f) rectangle (-0.75,%.3f);' % (Y(0) - 0.15, Y(rmax) + 0.15)
    for v in range(rmax + 1):
        lw = 0.28 if v % 5 == 0 else 0.16
        b += r'\draw[line width=0.4pt] (-0.75,%.3f) -- ++(-%.2f,0);' % (Y(v), lw)
        if v % 2 == 0:
            b += r'\node[left,font=\scriptsize,inner sep=1pt] at (-1.0,%.3f) {%d};' % (Y(v), v)
    b += r'\node[above,font=\footnotesize] at (-1.05,%.3f) {%s};' % (Y(rmax) + 0.15, unit)
    for v, lab in marks:
        b += r'\draw[dashed] (-0.75,%.3f) -- (0.45,%.3f); \node[right,font=\footnotesize] at (0.45,%.3f) {%s};' % (Y(v), Y(v), Y(v), lab)
    return b + END


def coil_meter(L, lab_meter=None):
    """燒杯內的電阻線圈接到電阻表（圓圈內寫 Ω）。"""
    t = {'zh': ('水', '電阻線圈', '電阻表'), 'en': ('water', 'resistance coil', 'ohmmeter')}[L]
    b = PIC
    b += r'\draw[thick] (0,2.2) -- (0,0) -- (2.4,0) -- (2.4,2.2);'
    b += r'\draw[gray] (0,1.7) -- (2.4,1.7); \node[left,font=\footnotesize] at (0,1.2) {%s};' % t[0]
    zz = ' -- '.join('(%.3f,%.3f)' % (0.75 + i * 0.1125, 0.55 + (0.18 if i % 2 else -0.18)) for i in range(9))
    b += r'\draw (0.75,0.55) -- %s -- (1.65,0.55);' % zz
    b += r'\draw (0.75,0.55) -- (0.75,2.8) -- (3.9,2.8) -- (3.9,1.62);'
    b += r'\draw (1.65,0.55) -- (1.65,2.4) -- (3.1,2.4) -- (3.1,1.2) -- (3.48,1.2);'
    b += r'\draw (3.9,1.2) circle (0.42); \node at (3.9,1.2) {$\Omega$};'
    b += r'\node[below,font=\footnotesize] at (1.2,-0.05) {%s};' % t[1]
    b += r'\node[below,font=\footnotesize] at (3.9,0.75) {%s};' % t[2]
    if lab_meter:
        b += r'\node[right,font=\footnotesize] at (4.35,1.2) {%s};' % lab_meter
    return b + END


def scales(L, left, right, rows):
    """兩條並排的溫標。left/right：溫標名稱；rows：[(y, 左標籤, 右標籤)]（y 由 0 至 4）。"""
    b = PIC
    b += r'\draw[thick] (0,-0.2) -- (0,4.4); \draw[thick] (3.0,-0.2) -- (3.0,4.4);'
    b += r'\node[above] at (0,4.4) {%s}; \node[above] at (3.0,4.4) {%s};' % (left, right)
    for y, a, c in rows:
        b += r'\draw[dashed,gray] (0,%.2f) -- (3.0,%.2f);' % (y, y)
        b += r'\draw (-0.12,%.2f) -- (0.12,%.2f) (2.88,%.2f) -- (3.12,%.2f);' % (y, y, y, y)
        b += r'\node[left] at (-0.15,%.2f) {%s}; \node[right] at (3.15,%.2f) {%s};' % (y, a, y, c)
    return b + END


def aircol(L, lab, idx_lab=True):
    """一端封閉的幼玻璃管（直立），管內一段水銀柱困住空氣柱；lab 標示空氣柱長度。"""
    t = {'zh': ('水銀柱', '空氣柱', '封閉端', '開口端'), 'en': ('mercury thread', 'air column', 'sealed end', 'open end')}[L]
    b = PIC
    b += r'\draw[thick] (-0.15,4.2) -- (-0.15,0) arc[start angle=180,end angle=360,radius=0.15] -- (0.15,4.2);'
    b += r'\fill[gray!15] (-0.15,0) arc[start angle=180,end angle=360,radius=0.15] -- (0.15,2.3) -- (-0.15,2.3) -- cycle;'
    b += r'\fill (-0.15,2.3) rectangle (0.15,2.9);'
    b += r'\draw[gray] (0.2,-0.15) -- (0.75,-0.15) (0.2,2.3) -- (0.75,2.3);'
    b += dimv(0.65, -0.15, 2.3, lab)
    b += r'\draw[-{Stealth[length=1.6mm]}] (-1.1,2.6) node[left,font=\footnotesize] {%s} -- (-0.2,2.6);' % t[0]
    b += r'\draw[-{Stealth[length=1.6mm]}] (-1.1,1.1) node[left,font=\footnotesize] {%s} -- (-0.2,1.1);' % t[1]
    b += r'\node[below,font=\footnotesize] at (0,-0.2) {%s};' % t[2]
    b += r'\node[above,font=\footnotesize] at (0,4.2) {%s};' % t[3]
    return b + END


def bulb_dims(L, h_bulb, l_top):
    """一支溫度計：標示玻璃泡底至泡頂、泡頂至液柱頂的長度。"""
    length = 4.6
    b = PIC + thermometer(0, 0, length=length, level=0.55)
    jy, top = _geom(0, length)
    yc = colpos(0, length, 0.55)
    b += r'\draw[gray] (-0.1,-0.15) -- (-0.6,-0.15) (-0.12,%.3f) -- (-0.6,%.3f) (0.1,%.3f) -- (1.3,%.3f) (0.05,%.3f) -- (1.3,%.3f);' % (jy, jy, jy, jy, yc, yc)
    b += dimv(-0.5, -0.15, jy, h_bulb, side='left')
    b += dimv(1.2, jy, yc, l_top)
    return b + END


def funnel(L):
    """漏斗內的碎冰定下固定點。"""
    t = {'zh': ('碎純冰', '水', '燒杯', '漏斗'), 'en': ('crushed pure ice', 'water', 'beaker', 'funnel')}[L]
    b = PIC
    b += r'\draw[thick] (-1.3,2.4) -- (-0.18,0.6) -- (-0.18,0.0) (1.3,2.4) -- (0.18,0.6) -- (0.18,0.0);'
    for (x, y) in [(-0.9, 2.0), (-0.55, 2.1), (0.55, 2.05), (0.9, 1.95), (-0.65, 1.6), (0.6, 1.6), (-0.35, 1.25), (0.38, 1.25),
                   (-0.42, 1.85), (0.42, 1.85), (0.0, 0.95), (-0.25, 2.2), (0.25, 2.2)]:
        b += r'\draw[gray] (%.2f,%.2f) rectangle ++(0.18,0.15);' % (x - 0.09, y - 0.07)
    b += thermometer(0, 1.2, length=3.6, level=0.12)
    b += r'\draw[thick] (-0.9,-0.1) -- (-0.9,-1.5) -- (0.9,-1.5) -- (0.9,-0.1);'
    b += r'\draw[gray] (-0.9,-1.15) -- (0.9,-1.15); \node[right,font=\footnotesize] at (0.9,-1.3) {%s};' % t[1]
    b += r'\draw[-{Stealth[length=1.6mm]}] (1.9,2.0) node[right,font=\footnotesize] {%s} -- (0.95,1.9);' % t[0]
    b += r'\draw[-{Stealth[length=1.6mm]}] (-2.0,1.3) node[left,font=\footnotesize] {%s} -- (-0.95,1.85);' % t[3]
    b += r'\node[left,font=\footnotesize] at (-0.9,-0.8) {%s};' % t[2]
    return b + END


def tab(rows, colfmt=None):
    """rows: [[格, 格, ...], ...]；第一行為標題。輸出 tabular。"""
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}' % (cf, body)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- MC helper ----------------
CHECK = []


def _neg(o):
    """選項文字（非數學模式）中的負號改為 $-$。"""
    import re
    if isinstance(o, tuple):
        return tuple(_neg(x) for x in o)
    return re.sub(r'^-(?=\d)', '$-$', o)


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    correct, wrong = _neg(correct), [_neg(w) for w in wrong]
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
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# MC（50 題）
# =====================================================================
def fx(L, L0, L100, u=''):
    return r'\dfrac{%s-%s}{%s-%s}\times100' % (L, L0, L100, L0)


# MC1 易：液柱 mm 求溫度
L0, L100, L = 24, 184, 112
t = th(L, L0, L100)
Q.append(mc(1,
    r'一支未有刻度的液體溫度計，把玻璃泡放在熔化中的純冰時，液柱長 24 mm；放在標準大氣壓下沸水上方的蒸汽中時，液柱長 184 mm。把它放進一杯溫水中，液柱長 112 mm。假設液柱長度隨溫度線性改變，溫水的溫度是多少？',
    r'An unmarked liquid-in-glass thermometer has a liquid column of length 24 mm when its bulb is in pure melting ice, and 184 mm when it is in the steam above water boiling at standard atmospheric pressure. When it is put into a cup of warm water, the column is 112 mm long. Assuming the length varies linearly with temperature, what is the temperature of the warm water?',
    f1(t) + ' °C', [f1(L / L100 * 100) + ' °C', f1((L - L0) / L100 * 100) + ' °C', f1(L / (L100 - L0) * 100) + ' °C'], 'A',
    r'$\theta=%s=%s$ °C。B：用 $\dfrac{L}{L_{100}}$，沒有減 $L_0$；C：分子減了 $L_0$ 但分母沒有減；D：分子沒有減 $L_0$。' % (fx(112, 24, 184), f1(t)),
    r'$\theta=%s=%s$ °C. B: used $\dfrac{L}{L_{100}}$ without subtracting $L_0$; C: $L_0$ subtracted in the numerator only; D: $L_0$ not subtracted in the numerator.' % (fx(112, 24, 184), f1(t))))
assert abs(t - 55.0) < 1e-6

# MC2 易：銅線電阻求溫度
R0, R100, R = 40.0, 56.0, 46.4
t = th(R, R0, R100)
Q.append(mc(1,
    r'一個銅線電阻溫度計在冰點的電阻為 40.0 $\Omega$，在汽點的電阻為 56.0 $\Omega$。把它放在一個魚缸的水中，電阻為 46.4 $\Omega$。假設電阻隨溫度線性改變，魚缸水的溫度是多少？',
    r'A copper-wire resistance thermometer has a resistance of 40.0 $\Omega$ at the ice point and 56.0 $\Omega$ at the steam point. When it is placed in the water of a fish tank, its resistance is 46.4 $\Omega$. Assuming the resistance varies linearly with temperature, what is the temperature of the water in the tank?',
    f1(t) + ' °C', [f1(R / R100 * 100) + ' °C', f1((R - R0) / R100 * 100) + ' °C', f1(R / R0 * 100) + ' °C'], 'B',
    r'$\theta=%s=%s$ °C。A：$\dfrac{46.4}{56.0}\times100$；C：分母沒有減 $R_0$；D：$\dfrac{46.4}{40.0}\times100$。' % (fx('46.4', '40.0', '56.0'), f1(t)),
    r'$\theta=%s=%s$ °C. A: $\dfrac{46.4}{56.0}\times100$; C: $R_0$ not subtracted in the denominator; D: $\dfrac{46.4}{40.0}\times100$.' % (fx('46.4', '40.0', '56.0'), f1(t))))
assert abs(t - 40.0) < 1e-6

# MC3 易：由溫度反求液柱長度（cm）
L0, L100, t = 3.5, 23.5, 35
L = inv(t, L0, L100)
Q.append(mc(1,
    r'一支液體溫度計在冰點時液柱長 3.5 cm，在汽點時液柱長 23.5 cm。假設液柱長度隨溫度線性改變，溫度為 35 °C 時，液柱有多長？',
    r'The liquid column of a liquid-in-glass thermometer is 3.5 cm long at the ice point and 23.5 cm long at the steam point. Assuming the length varies linearly with temperature, how long is the column at 35 °C?',
    f1(L) + ' cm', [f1(t / 100 * (L100 - L0)) + ' cm', f1(t / 100 * L100) + ' cm', f1(L0 + t / 100 * L100) + ' cm'], 'C',
    r'每 1 °C 液柱增長 $\dfrac{23.5-3.5}{100}=0.20$ cm。$L=3.5+35\times0.20=%s$ cm。A：漏了加 $L_0$；B：用 $0.35\times23.5$；D：用 $3.5+0.35\times23.5$，沒有用 $L_{100}-L_0$。' % f1(L),
    r'The column grows by $\dfrac{23.5-3.5}{100}=0.20$ cm per °C. $L=3.5+35\times0.20=%s$ cm. A: $L_0$ not added; B: $0.35\times23.5$; D: $3.5+0.35\times23.5$, without using $L_{100}-L_0$.' % f1(L)))
assert abs(L - 10.5) < 1e-6

# MC4 易：每 1 °C 液柱增長
L0, L100 = 15, 215
k = (L100 - L0) / 100
Q.append(mc(1,
    r'一支酒精溫度計在冰點時液柱長 15 mm，在汽點時液柱長 215 mm。溫度每上升 1 °C，液柱增長多少？（假設液柱長度隨溫度線性改變）',
    r'An alcohol thermometer has a liquid column of 15 mm at the ice point and 215 mm at the steam point. By how much does the column lengthen for each 1 °C rise in temperature? (Assume the length varies linearly with temperature.)',
    '%.1f mm' % k, ['%.2f mm' % (L100 / 100), '%.1f mm' % (1 / k), '%.1f mm' % ((L100 + L0) / 100)], 'D',
    r'由 0 °C 至 100 °C 液柱增長 $215-15=200$ mm，所以每 1 °C 增長 $\dfrac{200}{100}=2.0$ mm。A：用 $\dfrac{215}{100}$；B：倒數；C：把兩個長度相加。',
    r'From 0 °C to 100 °C the column grows by $215-15=200$ mm, so it grows by $\dfrac{200}{100}=2.0$ mm per °C. A: $\dfrac{215}{100}$; B: the reciprocal; C: the two lengths added.'))

# MC5 易：比例式（概念）
Q.append(mc(1,
    r'一支液體溫度計在冰點、汽點及溫度 $\theta$ 時的液柱長度分別為 $L_0$、$L_{100}$ 及 $L_\theta$。假設液柱長度隨溫度線性改變，下列哪一條式正確？',
    r'The column lengths of a liquid-in-glass thermometer at the ice point, the steam point and temperature $\theta$ are $L_0$, $L_{100}$ and $L_\theta$ respectively. Assuming the length varies linearly with temperature, which of the following equations is correct?',
    r'$\theta=\dfrac{L_\theta-L_0}{L_{100}-L_0}\times100$ °C',
    [r'$\theta=\dfrac{L_\theta}{L_{100}-L_0}\times100$ °C', r'$\theta=\dfrac{L_{100}-L_\theta}{L_{100}-L_0}\times100$ °C', r'$\theta=\dfrac{L_\theta-L_0}{L_{100}}\times100$ °C'], 'B',
    r'液柱由 $L_0$ 增至 $L_\theta$ 的增量佔由 0 °C 至 100 °C 總增量 $L_{100}-L_0$ 的比例，就是 $\dfrac{\theta}{100}$。A：漏減 $L_0$；C：量度的是離汽點的距離，會得出 $100-\theta$；D：分母漏減 $L_0$。',
    r'The fraction of the total increase $L_{100}-L_0$ (from 0 °C to 100 °C) reached at $\theta$ is $\dfrac{L_\theta-L_0}{L_{100}-L_0}=\dfrac{\theta}{100}$. A: $L_0$ not subtracted; C: measures the distance from the steam point and gives $100-\theta$; D: $L_0$ not subtracted in the denominator.'))

# MC6 易：答案以 K 表示
L0, L100, L = 20, 220, 100
t = th(L, L0, L100)
Q.append(mc(1,
    r'一支溫度計在冰點時液柱長 20 mm，在汽點時液柱長 220 mm。量度某液體時液柱長 100 mm。以開爾文溫標表示，液體的溫度是多少？（假設液柱長度隨溫度線性改變）',
    r'A thermometer has a column length of 20 mm at the ice point and 220 mm at the steam point. When measuring a liquid, the column is 100 mm long. What is the temperature of the liquid on the Kelvin scale? (Assume the length varies linearly with temperature.)',
    '%d K' % round(t + 273), ['%d K' % round(t), '%d K' % round(273 - t), '%d K' % round(L / L100 * 100 + 273)], 'D',
    r'$\theta=%s=%d$ °C，$T=\theta+273=%d$ K。A：沒有加 273；B：誤用 $273-\theta$；C：沒有減 $L_0$（$\dfrac{100}{220}\times100\approx45$ °C）。' % (fx(100, 20, 220), round(t), round(t + 273)),
    r'$\theta=%s=%d$ °C, $T=\theta+273=%d$ K. A: 273 not added; B: $273-\theta$ wrongly used; C: $L_0$ not subtracted ($\dfrac{100}{220}\times100\approx45$ °C).' % (fx(100, 20, 220), round(t), round(t + 273))))

# MC7 中：直尺讀數（圖）
r0, r100, rc = 3, 18, 12
t = th(rc, r0, r100)
Q.append(mc(2,
    r'一支未有刻度的溫度計旁邊放了一把直尺，如下圖所示。圖中虛線分別是溫度計在冰點及汽點時液柱頂的位置。現在把溫度計放進一杯液體中，液柱頂的位置如圖所示。假設液柱長度隨溫度線性改變，液體的溫度是多少？',
    r'An unmarked thermometer is placed beside a ruler as shown. The dashed lines show the positions of the top of the liquid column at the ice point and at the steam point. The thermometer is now put into a beaker of liquid and the top of the column is at the position shown. Assuming the length varies linearly with temperature, what is the temperature of the liquid?',
    f1(t) + ' °C', [f1(rc / r100 * 100) + ' °C', f1((rc - r0) / r100 * 100) + ' °C', f1(rc / (r100 - r0) * 100) + ' °C'], 'C',
    r'由圖讀得：冰點記號 3 cm，汽點記號 18 cm，液柱頂 12 cm。$\theta=%s=%s$ °C。A：直接用直尺讀數 $\dfrac{12}{18}$；B：分母沒有減 3；D：分子沒有減 3。直尺的零點不在冰點記號，必須用讀數的差。' % (fx(12, 3, 18), f1(t)),
    r'From the figure: ice mark at 3 cm, steam mark at 18 cm, column top at 12 cm. $\theta=%s=%s$ °C. A: used the ruler readings directly, $\dfrac{12}{18}$; B: 3 not subtracted in the denominator; D: 3 not subtracted in the numerator. The zero of the ruler is not at the ice mark, so differences of readings must be used.' % (fx(12, 3, 18), f1(t)),
    fig_zh=ruler_thermo('zh', [(3, '冰點時'), (18, '汽點時')], 12), fig_en=ruler_thermo('en', [(3, 'at ice point'), (18, 'at steam point')], 12)))
assert abs(t - 60.0) < 1e-6

# MC8 中：負溫度（冰箱）
L0, L100, L = 30, 180, 21
t = th(L, L0, L100)
Q.append(mc(2,
    r'一支液體溫度計在冰點時液柱長 30 mm，在汽點時液柱長 180 mm。把它放入冰箱的冷凍格內，液柱長 21 mm。冷凍格內的溫度是多少？（假設液柱長度隨溫度線性改變）',
    r'A liquid-in-glass thermometer has a column length of 30 mm at the ice point and 180 mm at the steam point. When it is put into the freezer compartment of a refrigerator, the column is 21 mm long. What is the temperature in the freezer compartment? (Assume the length varies linearly with temperature.)',
    f1(t) + ' °C', [f1(-t) + ' °C', f1(L / (L100 - L0) * 100) + ' °C', f1(-L / (L100 - L0) * 100) + ' °C'], 'A',
    r'$\theta=%s=\dfrac{-9}{150}\times100=%s$ °C。液柱比冰點時短，溫度低於 0 °C。B：漏了負號；C、D：分子沒有減 $L_0$。' % (fx(21, 30, 180), f1(t)),
    r'$\theta=%s=\dfrac{-9}{150}\times100=%s$ °C. The column is shorter than at the ice point, so the temperature is below 0 °C. B: negative sign omitted; C, D: $L_0$ not subtracted in the numerator.' % (fx(21, 30, 180), f1(t))))
assert abs(t + 6.0) < 1e-6

# MC9 中：高於 100 °C（外推）
R0, R100, R = 80.0, 110.0, 125.0
t = th(R, R0, R100)
Q.append(mc(2,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 80.0 $\Omega$ 及 110.0 $\Omega$。把它放進熱油中，電阻為 125.0 $\Omega$。假設電阻隨溫度線性改變，熱油的溫度是多少？',
    r'A resistance thermometer has resistances of 80.0 $\Omega$ and 110.0 $\Omega$ at the ice point and the steam point respectively. When it is put into hot oil, its resistance is 125.0 $\Omega$. Assuming the resistance varies linearly with temperature, what is the temperature of the hot oil?',
    '%d °C' % round(t), ['%d °C' % round(R / R100 * 100), '%d °C' % round((R - R100) / (R100 - R0) * 100), '%d °C' % round(R / R0 * 100)], 'D',
    r'$\theta=%s=\dfrac{45.0}{30.0}\times100=%d$ °C。比例法可外推至 100 °C 以上。A：$\dfrac{125}{110}\times100$；B：誤減 $R_{100}$，只求出高於 100 °C 的部分；C：$\dfrac{125}{80}\times100$。' % (fx('125.0', '80.0', '110.0'), round(t)),
    r'$\theta=%s=\dfrac{45.0}{30.0}\times100=%d$ °C. The ratio method can be extrapolated above 100 °C. A: $\dfrac{125}{110}\times100$; B: $R_{100}$ subtracted, giving only the part above 100 °C; C: $\dfrac{125}{80}\times100$.' % (fx('125.0', '80.0', '110.0'), round(t))))
assert round(t) == 150

# MC10 中：熱敏電阻（電阻下降）
R0, R100, R = 4.80, 0.80, 2.40
t = th(R, R0, R100)
Q.append(mc(2,
    r'一個熱敏電阻在冰點的電阻為 4.80 k$\Omega$，在汽點的電阻為 0.80 k$\Omega$。假設電阻隨溫度線性改變，當電阻為 2.40 k$\Omega$ 時，溫度是多少？',
    r'A thermistor has a resistance of 4.80 k$\Omega$ at the ice point and 0.80 k$\Omega$ at the steam point. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 2.40 k$\Omega$?',
    f1(t) + ' °C', [f1((R - R100) / (R0 - R100) * 100) + ' °C', f1(R / R0 * 100) + ' °C', f1(-t) + ' °C'], 'A',
    r'$\theta=%s=\dfrac{-2.40}{-4.00}\times100=%s$ °C。B：把 $R_{100}$ 當作 $R_0$，求出的是 $100-\theta$；C：$\dfrac{2.40}{4.80}\times100$；D：負號處理錯誤。' % (fx('2.40', '4.80', '0.80'), f1(t)),
    r'$\theta=%s=\dfrac{-2.40}{-4.00}\times100=%s$ °C. B: $R_{100}$ taken as $R_0$, giving $100-\theta$; C: $\dfrac{2.40}{4.80}\times100$; D: sign error.' % (fx('2.40', '4.80', '0.80'), f1(t))))
assert abs(t - 60.0) < 1e-6

# MC11 中：定容氣體溫度計
p0, p100, p = 96.0, 131.2, 113.6
t = th(p, p0, p100)
Q.append(mc(2,
    r'一個定容氣體溫度計內氣體的壓強在冰點時為 96.0 kPa，在汽點時為 131.2 kPa。量度某杯水時，氣體壓強為 113.6 kPa。假設壓強隨溫度線性改變，水的溫度是多少？',
    r'In a constant-volume gas thermometer, the pressure of the gas is 96.0 kPa at the ice point and 131.2 kPa at the steam point. When it measures a cup of water, the gas pressure is 113.6 kPa. Assuming the pressure varies linearly with temperature, what is the temperature of the water?',
    f1(t) + ' °C', [f1(p / p100 * 100) + ' °C', f1((p - p0) / p100 * 100) + ' °C', f1(p / p0 * 100 - 100) + ' °C'], 'B',
    r'$\theta=%s=\dfrac{17.6}{35.2}\times100=%s$ °C。A：$\dfrac{113.6}{131.2}\times100$；C：分母沒有減 $p_0$；D：$\dfrac{113.6}{96.0}\times100-100$，誤用 $p_0$ 作分母。' % (fx('113.6', '96.0', '131.2'), f1(t)),
    r'$\theta=%s=\dfrac{17.6}{35.2}\times100=%s$ °C. A: $\dfrac{113.6}{131.2}\times100$; C: $p_0$ not subtracted in the denominator; D: $\dfrac{113.6}{96.0}\times100-100$, with $p_0$ wrongly used as the denominator.' % (fx('113.6', '96.0', '131.2'), f1(t))))
assert abs(t - 50.0) < 1e-6

# MC12 易：熱電偶
e100, e = 4.10, 2.87
t = e / e100 * 100
Q.append(mc(1,
    r'一個熱電偶的電動勢在 0 °C 時為 0，在 100 °C 時為 4.10 mV。假設電動勢隨溫度線性改變，當電動勢為 2.87 mV 時，溫度是多少？',
    r'The e.m.f. of a thermocouple is zero at 0 °C and 4.10 mV at 100 °C. Assuming the e.m.f. varies linearly with temperature, what is the temperature when the e.m.f. is 2.87 mV?',
    f1(t) + ' °C', [f1(100 - t) + ' °C', '%d °C' % round(e100 / e * 100), f1(e * 10) + ' °C'], 'C',
    r'$\theta=\dfrac{2.87-0}{4.10-0}\times100=%s$ °C。A：求出的是 $100-\theta$；B：比例倒轉；D：誤把 mV 數值乘 10。' % f1(t),
    r'$\theta=\dfrac{2.87-0}{4.10-0}\times100=%s$ °C. A: gives $100-\theta$; B: ratio inverted; D: the mV value simply multiplied by 10.' % f1(t)))
assert abs(t - 70.0) < 1e-6

# MC13 難：由一個讀數反求 L0
L100, t, L = 20.0, 40, 11.0
L0 = (L - t / 100 * L100) / (1 - t / 100)
Q.append(mc(3,
    r'一支液體溫度計在汽點時液柱長 20.0 cm。在 40 °C 時液柱長 11.0 cm。假設液柱長度隨溫度線性改變，在冰點時液柱有多長？',
    r'The column of a liquid-in-glass thermometer is 20.0 cm long at the steam point and 11.0 cm long at 40 °C. Assuming the length varies linearly with temperature, how long is the column at the ice point?',
    f1(L0) + ' cm', [f1(L - t / 100 * L100) + ' cm', f1(L - t / 100 * (L100 - L)) + ' cm', f1(L100 - L) + ' cm'], 'D',
    r'$L=L_0+\dfrac{40}{100}(L_{100}-L_0)$：$11.0=L_0+0.4(20.0-L_0)=0.6L_0+8.0$，$L_0=%s$ cm。A：$11.0-0.4\times20.0$，誤以為 $L_0=0$ 時的比例；B：用了 $20.0-11.0$ 作總增量；C：$20.0-11.0$。' % f1(L0),
    r'$L=L_0+\dfrac{40}{100}(L_{100}-L_0)$: $11.0=L_0+0.4(20.0-L_0)=0.6L_0+8.0$, so $L_0=%s$ cm. A: $11.0-0.4\times20.0$, as if $L_0$ were zero in the ratio; B: $20.0-11.0$ used as the total increase; C: $20.0-11.0$.' % f1(L0)))
assert abs(L0 - 5.0) < 1e-6

# MC14 難：兩個非固定點，求 L0
t1, L1, t2, L2 = 20.0, 8.0, 70.0, 18.0
k = (L2 - L1) / (t2 - t1)
L0 = L1 - k * t1
Q.append(mc(3,
    r'一名學生沒有冰，於是用一支準確的溫度計作參考：在 20.0 °C 的水中，一支未有刻度的溫度計液柱長 8.0 cm；在 70.0 °C 的水中，液柱長 18.0 cm。假設液柱長度隨溫度線性改變，這支溫度計在冰點時液柱應有多長？',
    r'A student has no ice, so an accurate thermometer is used as a reference. In water at 20.0 °C, the column of an unmarked thermometer is 8.0 cm long; in water at 70.0 °C, the column is 18.0 cm long. Assuming the length varies linearly with temperature, how long should the column be at the ice point?',
    f1(L0) + ' cm', [f1(L1 - t1 / 100 * (L2 - L1)) + ' cm', f1(L1) + ' cm', '0 cm'], 'A',
    r'每 1 °C 增長 $\dfrac{18.0-8.0}{70.0-20.0}=0.20$ cm。由 20.0 °C 降至 0 °C 縮短 $20.0\times0.20=4.0$ cm，$L_0=8.0-4.0=%s$ cm。B：誤以為 18.0 cm 與 8.0 cm 相差 100 °C；C：把 20.0 °C 的讀數當作冰點；D：誤以為液柱長度與溫度成正比。' % f1(L0),
    r'Increase per °C $=\dfrac{18.0-8.0}{70.0-20.0}=0.20$ cm. Cooling from 20.0 °C to 0 °C shortens the column by $20.0\times0.20=4.0$ cm, so $L_0=8.0-4.0=%s$ cm. B: wrongly assumed 8.0 cm and 18.0 cm are 100 °C apart; C: the reading at 20.0 °C taken as the ice point; D: the length wrongly assumed to be proportional to the temperature.' % f1(L0)))
assert abs(L0 - 4.0) < 1e-6

# MC15 難：兩個非固定點，電阻求溫度
t1, R1, t2, R2, R = 25.0, 27.5, 75.0, 32.5, 30.6
k = (R2 - R1) / (t2 - t1)
t = t1 + (R - R1) / k
Q.append(mc(3,
    r'一個電阻溫度計在 25.0 °C 時的電阻為 27.5 $\Omega$，在 75.0 °C 時的電阻為 32.5 $\Omega$。假設電阻隨溫度線性改變，當電阻為 30.6 $\Omega$ 時，溫度是多少？',
    r'A resistance thermometer has a resistance of 27.5 $\Omega$ at 25.0 °C and 32.5 $\Omega$ at 75.0 °C. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 30.6 $\Omega$?',
    f1(t) + ' °C', [f1((R - R1) / k) + ' °C', f1((R - R1) / (R2 - R1) * 100) + ' °C', f1(R / R2 * 100) + ' °C'], 'B',
    r'每 1 °C 電阻增加 $\dfrac{32.5-27.5}{50.0}=0.10$ $\Omega$。由 25.0 °C 起，電阻再增加 $30.6-27.5=3.1$ $\Omega$，即升高 31.0 °C，$\theta=25.0+31.0=%s$ °C。A：漏加 25.0 °C；C：誤把 25.0 °C 和 75.0 °C 當作兩個固定點；D：$\dfrac{30.6}{32.5}\times100$。' % f1(t),
    r'Increase in resistance per °C $=\dfrac{32.5-27.5}{50.0}=0.10$ $\Omega$. Starting from 25.0 °C, the resistance rises by a further $30.6-27.5=3.1$ $\Omega$, i.e. 31.0 °C more, so $\theta=25.0+31.0=%s$ °C. A: 25.0 °C not added; C: 25.0 °C and 75.0 °C wrongly treated as the two fixed points; D: $\dfrac{30.6}{32.5}\times100$.' % f1(t)))
assert abs(t - 56.0) < 1e-6

# MC16 難：讀數有偏差的溫度計
a0, a100, r = 2.0, 97.0, 59.0
t = th(r, a0, a100)
Q.append(mc(3,
    r'一支刻度均勻但不準確的溫度計，放在熔化中的純冰時讀數為 2.0 °C，放在標準大氣壓下沸水上方的蒸汽中時讀數為 97.0 °C。用它量度一杯水時讀數為 59.0 °C。這杯水的實際溫度是多少？',
    r'A thermometer with a uniform scale is inaccurate. It reads 2.0 °C in pure melting ice and 97.0 °C in the steam above water boiling at standard atmospheric pressure. When it is used to measure a cup of water, it reads 59.0 °C. What is the actual temperature of the water?',
    f1(t) + ' °C', [f1(r - a0) + ' °C', f1(r / (a100 - a0) * 100) + ' °C', f1(r + a0) + ' °C'], 'C',
    r'刻度均勻，所以讀數隨實際溫度線性改變。實際 0 °C 至 100 °C 對應讀數 2.0 至 97.0（相差 95.0 格）。$\theta=%s=%s$ °C。A：只減去 2.0；B：分子沒有減 2.0；D：誤把 2.0 加上去。' % (fx('59.0', '2.0', '97.0'), f1(t)),
    r'The scale is uniform, so the reading varies linearly with the actual temperature. Actual 0 °C to 100 °C corresponds to readings 2.0 to 97.0 (95.0 divisions). $\theta=%s=%s$ °C. A: only 2.0 subtracted; B: 2.0 not subtracted in the numerator; D: 2.0 wrongly added.' % (fx('59.0', '2.0', '97.0'), f1(t))))
assert abs(t - 60.0) < 1e-6

# MC17 易：鎳線電阻反求
R0, R100, t = 60.0, 84.0, 65
R = inv(t, R0, R100)
Q.append(mc(1,
    r'一個鎳線電阻溫度計在冰點及汽點的電阻分別為 60.0 $\Omega$ 及 84.0 $\Omega$。假設電阻隨溫度線性改變，在 65 °C 時電阻是多少？',
    r'A nickel-wire resistance thermometer has resistances of 60.0 $\Omega$ and 84.0 $\Omega$ at the ice point and the steam point respectively. Assuming the resistance varies linearly with temperature, what is its resistance at 65 °C?',
    f1(R) + r' $\Omega$', [f1(t / 100 * (R100 - R0)) + r' $\Omega$', f1(t / 100 * R100) + r' $\Omega$', f1(R0 + t / 100 * R100) + r' $\Omega$'], 'D',
    r'$R=R_0+\dfrac{65}{100}(R_{100}-R_0)=60.0+0.65\times24.0=%s$ $\Omega$。A：漏加 $R_0$；B：$0.65\times84.0$；C：$60.0+0.65\times84.0$。' % f1(R),
    r'$R=R_0+\dfrac{65}{100}(R_{100}-R_0)=60.0+0.65\times24.0=%s$ $\Omega$. A: $R_0$ not added; B: $0.65\times84.0$; C: $60.0+0.65\times84.0$.' % f1(R)))
assert abs(R - 75.6) < 1e-6

# MC18 中：兩個溫度之間液柱增長
L0, L100, ta, tb = 12, 252, 18, 43
k = (L100 - L0) / 100
dL = (tb - ta) * k
Q.append(mc(2,
    r'一支溫度計在冰點時液柱長 12 mm，在汽點時液柱長 252 mm。一杯水由 18 °C 加熱至 43 °C，液柱增長多少？（假設液柱長度隨溫度線性改變）',
    r'A thermometer has a column length of 12 mm at the ice point and 252 mm at the steam point. A cup of water is heated from 18 °C to 43 °C. By how much does the column lengthen? (Assume the length varies linearly with temperature.)',
    '%d mm' % round(dL), ['%.1f mm' % (tb * k), '%d mm' % round(dL + L0), '%d mm' % round((tb - ta) * L100 / 100)], 'A',
    r'每 1 °C 增長 $\dfrac{252-12}{100}=2.4$ mm。溫度升高 $43-18=25$ °C，液柱增長 $25\times2.4=%d$ mm。B：用了 43 °C 而非溫度變化；C：誤加 $L_0$；D：用 $\dfrac{252}{100}$ 作每度增長。' % round(dL),
    r'Increase per °C $=\dfrac{252-12}{100}=2.4$ mm. The temperature rises by $43-18=25$ °C, so the column lengthens by $25\times2.4=%d$ mm. B: used 43 °C instead of the change in temperature; C: $L_0$ wrongly added; D: used $\dfrac{252}{100}$ as the increase per °C.' % round(dL)))
assert round(dL) == 60

# MC19 中：量度液柱長度（判斷）
Q.append(mc(2,
    r'一名學生用比例法為一支未有刻度的溫度計定標。下列哪些做法正確？\\(1) 在冰點、汽點及量度未知溫度時，液柱長度都要由同一個參考點量起。\\(2) 在冰點時液柱長度不一定是零。\\(3) 只要冰點及汽點的讀數準確，量度未知溫度時液柱仍在上升也沒有關係。',
    r'A student calibrates an unmarked thermometer by the ratio method. Which of the following practices are correct?\\(1) The column length is measured from the same reference point at the ice point, at the steam point and when measuring an unknown temperature.\\(2) The column length at the ice point need not be zero.\\(3) As long as the readings at the ice point and the steam point are accurate, it does not matter if the column is still rising when an unknown temperature is measured.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：比例法用的是長度的差，三個長度必須由同一點量起。(2) 對：$L_0$ 通常不是零，所以公式要減 $L_0$。(3) 錯：液柱仍在上升，表示溫度計未與液體達至熱平衡，讀數會偏低。',
    r'(1) Correct: the method uses differences of lengths, so all three lengths must be measured from the same point. (2) Correct: $L_0$ is usually not zero, which is why it is subtracted. (3) Wrong: a rising column means the thermometer has not reached thermal equilibrium with the liquid, so the reading would be too low.'))

# MC20 難：下固定點在鹽冰中定錯
tl = -5.0
ttrue = 30.0
rd = (ttrue - tl) / (100 - tl) * 100
Q.append(mc(3,
    r'一名學生為溫度計定標時，誤把玻璃泡放在加了鹽的冰水混合物（實際溫度為 $-5.0$ °C）中，並把該處的液柱位置標記為 0 °C；汽點則正確標記為 100 °C，兩個記號之間分成 100 等分。用這支溫度計量度實際溫度為 30.0 °C 的水時，讀數是多少？（假設液柱長度隨溫度線性改變）',
    r'When calibrating a thermometer, a student wrongly places the bulb in a mixture of ice, water and salt (actual temperature $-5.0$ °C) and marks the column position there as 0 °C. The steam point is correctly marked as 100 °C, and the length between the two marks is divided into 100 equal parts. What is the reading of this thermometer when it measures water at an actual temperature of 30.0 °C? (Assume the length varies linearly with temperature.)',
    f1(rd) + ' °C', [f1(ttrue) + ' °C', f1((ttrue + tl) / 100 * 100) + ' °C', f1(ttrue - tl) + ' °C'], 'D',
    r'記號 0 至 100 之間實際相差 $100-(-5.0)=105$ °C。由 0 記號至 30.0 °C 實際升高 35.0 °C，讀數 $=\dfrac{35.0}{105}\times100=%s$ °C（偏高）。A：誤以為讀數正確；B：$30.0-5.0$；C：$30.0+5.0$，忘了每格的大小也改變了。' % f1(rd),
    r'The marks 0 and 100 are actually $100-(-5.0)=105$ °C apart. From the 0 mark to 30.0 °C, the actual rise is 35.0 °C, so the reading $=\dfrac{35.0}{105}\times100=%s$ °C (too high). A: reading assumed correct; B: $30.0-5.0$; C: $30.0+5.0$, ignoring that the size of each division has also changed.' % f1(rd)))
assert abs(rd - 33.3) < 0.05

# MC21 難：上固定點在高山上定錯
tb, rd = 96.0, 50.0
ttrue = rd / 100 * tb
Q.append(mc(3,
    r'一名學生在高山上為一支溫度計定標。那裏的水在 96.0 °C 沸騰，但他把沸水上方蒸汽中的液柱位置標記為 100 °C；冰點則正確標記為 0 °C，兩個記號之間分成 100 等分。其後在標準大氣壓下，這支溫度計的讀數為 50.0 °C。實際溫度是多少？（假設液柱長度隨溫度線性改變）',
    r'A student calibrates a thermometer on a high mountain, where water boils at 96.0 °C, but marks the column position in the steam above the boiling water as 100 °C. The ice point is correctly marked as 0 °C, and the length between the two marks is divided into 100 equal parts. Later, at standard atmospheric pressure, the thermometer reads 50.0 °C. What is the actual temperature? (Assume the length varies linearly with temperature.)',
    f1(ttrue) + ' °C', [f1(rd) + ' °C', f1(rd / tb * 100) + ' °C', f1(rd - (100 - tb)) + ' °C'], 'C',
    r'標記為 100 的位置實際是 96.0 °C，所以每一格實際代表 0.960 °C。讀數 50.0 °C 的實際溫度 $=50.0\times0.960=%s$ °C（讀數偏高）。A：誤以為讀數正確；B：比例倒轉；D：只減去 4.0 °C，忘了偏差隨溫度按比例增加。' % f1(ttrue),
    r'The mark labelled 100 is actually at 96.0 °C, so each division actually represents 0.960 °C. A reading of 50.0 °C corresponds to $50.0\times0.960=%s$ °C (the reading is too high). A: reading assumed correct; B: ratio inverted; D: 4.0 °C simply subtracted, ignoring that the error grows in proportion to the temperature.' % f1(ttrue)))
assert abs(ttrue - 48.0) < 1e-6

# MC22 中：比較兩支溫度計每度的增長
Q.append(mc(2,
    r'溫度計 X 在冰點及汽點的液柱長度分別為 10 mm 及 110 mm；溫度計 Y 的則分別為 25 mm 及 275 mm。溫度上升 1 °C 時，Y 的液柱增長是 X 的多少倍？（假設兩者的液柱長度都隨溫度線性改變）',
    r'Thermometer X has column lengths of 10 mm and 110 mm at the ice point and the steam point respectively, while those of thermometer Y are 25 mm and 275 mm. For a 1 °C rise in temperature, how many times the increase in the column length of X is that of Y? (Assume the column lengths of both vary linearly with temperature.)',
    '%.1f' % (250 / 100), ['%.1f' % (100 / 250), '%.1f' % (2.5 - 1.0), '%.1f' % (250 / 120)], 'A',
    r'X：每 1 °C 增長 $\dfrac{110-10}{100}=1.0$ mm；Y：每 1 °C 增長 $\dfrac{275-25}{100}=2.5$ mm。所以是 2.5 倍。B：比例倒轉；C：$2.5-1.0=1.5$ mm 是每度增長之差，不是倍數；D：$\dfrac{275-25}{110+10}\approx2.1$，分母誤把 $L_0$ 加上。',
    r'X: increase per °C $=\dfrac{110-10}{100}=1.0$ mm; Y: increase per °C $=\dfrac{275-25}{100}=2.5$ mm. So the ratio is 2.5. B: ratio inverted; C: $2.5-1.0=1.5$ mm is the difference in the increases per °C, not the ratio; D: $\dfrac{275-25}{110+10}\approx2.1$, with $L_0$ wrongly added in the denominator.'))

# MC23 易：液柱頂位於兩記號之間的比例
Q.append(mc(1,
    r'一支溫度計上只標了冰點及汽點兩個記號。把它放進一杯水中時，液柱頂恰好位於由冰點記號往汽點記號方向 $\dfrac{3}{8}$ 的位置。假設液柱長度隨溫度線性改變，水的溫度是多少？',
    r'Only the ice-point mark and the steam-point mark are marked on a thermometer. When it is put into a cup of water, the top of the column is exactly $\dfrac{3}{8}$ of the way from the ice-point mark towards the steam-point mark. Assuming the length varies linearly with temperature, what is the temperature of the water?',
    '%.1f °C' % (3 / 8 * 100), ['%.1f °C' % (5 / 8 * 100), '%.1f °C' % (3 / 5 * 100), '%.1f °C' % (100 / 8 * 1)], 'B',
    r'由冰點至汽點代表 100 °C，液柱頂在 $\dfrac{3}{8}$ 處，所以 $\theta=\dfrac{3}{8}\times100=37.5$ °C。A：$\dfrac{5}{8}$ 是由汽點記號量起；C：把兩段長度之比 3 : 5 誤當作 $\dfrac{3}{5}$；D：只算了 $\dfrac{1}{8}$。',
    r'The ice-point mark to the steam-point mark represents 100 °C; the column top is $\dfrac{3}{8}$ of the way, so $\theta=\dfrac{3}{8}\times100=37.5$ °C. A: $\dfrac{5}{8}$ is measured from the steam-point mark; C: the ratio of the two parts 3 : 5 wrongly taken as $\dfrac{3}{5}$; D: only $\dfrac{1}{8}$ counted.'))

# MC24 中：由 L0 及一個讀數求 L100
L0, t, L = 2.4, 60.0, 14.4
L100 = L0 + (L - L0) * 100 / t
Q.append(mc(2,
    r'一支液體溫度計在冰點時液柱長 2.4 cm，在 60.0 °C 時液柱長 14.4 cm。假設液柱長度隨溫度線性改變，在汽點時液柱有多長？',
    r'The column of a liquid-in-glass thermometer is 2.4 cm long at the ice point and 14.4 cm long at 60.0 °C. Assuming the length varies linearly with temperature, how long is the column at the steam point?',
    f1(L100) + ' cm', [f1(L * 100 / t) + ' cm', f1((L - L0) * 100 / t) + ' cm', f1(L0 + L * 100 / t) + ' cm'], 'C',
    r'由 0 °C 至 60.0 °C 增長 $14.4-2.4=12.0$ cm，即每 1 °C 增長 0.20 cm。$L_{100}=2.4+100\times0.20=%s$ cm。A：$\dfrac{14.4}{0.6}$，沒有減 $L_0$；B：漏加 $L_0$；D：$2.4+\dfrac{14.4}{0.6}$，按比例放大時沒有先減去 $L_0$。' % f1(L100),
    r'From 0 °C to 60.0 °C the column grows by $14.4-2.4=12.0$ cm, i.e. 0.20 cm per °C. $L_{100}=2.4+100\times0.20=%s$ cm. A: $\dfrac{14.4}{0.6}$ without subtracting $L_0$; B: $L_0$ not added; D: $2.4+\dfrac{14.4}{0.6}$, $L_0$ not subtracted before scaling up.' % f1(L100)))
assert abs(L100 - 22.4) < 1e-6

# MC25 易：空氣柱長度
L0, L100, L = 15.0, 20.5, 17.2
t = th(L, L0, L100)
Q.append(mc(1,
    r'一條一端封閉的幼玻璃管內，一段水銀柱困住了一段空氣（如圖）。在大氣壓強不變下，空氣柱的長度在冰點時為 15.0 cm，在汽點時為 20.5 cm。把玻璃管放進一盆水中，空氣柱長 17.2 cm。假設空氣柱長度隨溫度線性改變，水的溫度是多少？',
    r'In a narrow glass tube sealed at one end, a thread of mercury traps a column of air (see the figure). At constant atmospheric pressure, the length of the air column is 15.0 cm at the ice point and 20.5 cm at the steam point. When the tube is put into a basin of water, the air column is 17.2 cm long. Assuming the length varies linearly with temperature, what is the temperature of the water?',
    f1(t) + ' °C', [f1(L / L100 * 100) + ' °C', f1((L - L0) / L100 * 100) + ' °C', f1(100 - t) + ' °C'], 'D',
    r'$\theta=%s=\dfrac{2.2}{5.5}\times100=%s$ °C。A：$\dfrac{17.2}{20.5}\times100$；B：分母沒有減 $L_0$；C：求出的是 $100-\theta$。' % (fx('17.2', '15.0', '20.5'), f1(t)),
    r'$\theta=%s=\dfrac{2.2}{5.5}\times100=%s$ °C. A: $\dfrac{17.2}{20.5}\times100$; B: $L_0$ not subtracted in the denominator; C: gives $100-\theta$.' % (fx('17.2', '15.0', '20.5'), f1(t)),
    **figs(aircol, '$L$')))
assert abs(t - 40.0) < 1e-6

# MC26 易：指針角度
a0, a100, a = 12, 72, 33
t = th(a, a0, a100)
Q.append(mc(1,
    r'一個雙金屬片溫度計的指針在冰點時指着 12°，在汽點時指着 72°。假設指針的角度隨溫度線性改變，當指針指着 33° 時，溫度是多少？',
    r'The pointer of a bimetallic-strip thermometer points at 12° at the ice point and 72° at the steam point. Assuming the angle of the pointer varies linearly with temperature, what is the temperature when the pointer points at 33°?',
    f1(t) + ' °C', [f1(a / a100 * 100) + ' °C', f1(a / (a100 - a0) * 100) + ' °C', f1((a - a0) / a100 * 100) + ' °C'], 'A',
    r'$\theta=%s=\dfrac{21}{60}\times100=%s$ °C。B：$\dfrac{33}{72}\times100$；C：分子沒有減 12；D：分母沒有減 12。' % (fx(33, 12, 72), f1(t)),
    r'$\theta=%s=\dfrac{21}{60}\times100=%s$ °C. B: $\dfrac{33}{72}\times100$; C: 12 not subtracted in the numerator; D: 12 not subtracted in the denominator.' % (fx(33, 12, 72), f1(t))))
assert abs(t - 35.0) < 1e-6

# MC27 易：均勻分格
d0, d100, dv = 8, 88, 50
t = th(dv, d0, d100)
Q.append(mc(1,
    r'一支溫度計的管上刻有均勻的分格，但沒有寫上溫度。冰點時液柱頂在第 8 格，汽點時在第 88 格。量度某液體時，液柱頂在第 50 格。液體的溫度是多少？',
    r'A thermometer tube has uniform divisions but no temperature values. The top of the column is at division 8 at the ice point and at division 88 at the steam point. When measuring a liquid, the top of the column is at division 50. What is the temperature of the liquid?',
    f1(t) + ' °C', [f1(dv) + ' °C', f1(dv / d100 * 100) + ' °C', f1(dv / (d100 - d0) * 100) + ' °C'], 'B',
    r'冰點至汽點共 $88-8=80$ 格，代表 100 °C。$\theta=%s=%s$ °C。A：直接把格數當作溫度；C：$\dfrac{50}{88}\times100$；D：分子沒有減 8。' % (fx(50, 8, 88), f1(t)),
    r'There are $88-8=80$ divisions between the ice point and the steam point, representing 100 °C. $\theta=%s=%s$ °C. A: the division number taken as the temperature; C: $\dfrac{50}{88}\times100$; D: 8 not subtracted in the numerator.' % (fx(50, 8, 88), f1(t))))
assert abs(t - 52.5) < 1e-6

# MC28 中：kΩ，答案以 K 表示
R0, R100, R = 2.00, 2.78, 2.30
t = th(R, R0, R100)
Q.append(mc(2,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 2.00 k$\Omega$ 及 2.78 k$\Omega$。量度一個房間的氣溫時電阻為 2.30 k$\Omega$。假設電阻隨溫度線性改變，以開爾文溫標表示，氣溫是多少？',
    r'A resistance thermometer has resistances of 2.00 k$\Omega$ and 2.78 k$\Omega$ at the ice point and the steam point respectively. When measuring the air temperature in a room, its resistance is 2.30 k$\Omega$. Assuming the resistance varies linearly with temperature, what is the air temperature on the Kelvin scale?',
    sf(t + 273) + ' K', [sf(t) + ' K', sf(273 - t) + ' K', sf(R / R100 * 100 + 273) + ' K'], 'C',
    r'$\theta=%s=%s$ °C，$T=%s+273=%s$ K。A：沒有加 273；B：誤用 $273-\theta$；D：沒有減 $R_0$（$\dfrac{2.30}{2.78}\times100$）。' % (fx('2.30', '2.00', '2.78'), sf(t), sf(t, 4), sf(t + 273)),
    r'$\theta=%s=%s$ °C, $T=%s+273=%s$ K. A: 273 not added; B: $273-\theta$ wrongly used; D: $R_0$ not subtracted ($\dfrac{2.30}{2.78}\times100$).' % (fx('2.30', '2.00', '2.78'), sf(t), sf(t, 4), sf(t + 273))))

# MC29 難：忘了減 L0 的系統誤差
L0, L100 = 20, 180
err = L0 / (L100 - L0) * 100
Q.append(mc(3,
    r'一支溫度計在冰點及汽點的液柱長度分別為 20 mm 及 180 mm。一名學生每次都用 $\theta=\dfrac{L}{L_{100}-L_0}\times100$ °C 計算溫度（$L$ 為液柱長度）。他算出的溫度與正確的溫度相比怎樣？',
    r'A thermometer has column lengths of 20 mm and 180 mm at the ice point and the steam point respectively. A student always calculates the temperature using $\theta=\dfrac{L}{L_{100}-L_0}\times100$ °C, where $L$ is the column length. How do his calculated temperatures compare with the correct values?',
    ('每次都高出 %s °C' % f1(err), 'always %s °C too high' % f1(err)),
    [('每次都高出 %s °C' % f1(L0 / L100 * 100), 'always %s °C too high' % f1(L0 / L100 * 100)),
     ('每次都低了 %s °C' % f1(err), 'always %s °C too low' % f1(err)),
     ('誤差隨溫度升高而增加', 'the error increases as the temperature rises')], 'D',
    r'正確：$\theta=\dfrac{L-20}{160}\times100$；學生：$\dfrac{L}{160}\times100$。兩者之差 $=\dfrac{20}{160}\times100=%s$ °C，是一個常數，而且學生的數值較大。A：用了 $\dfrac{20}{180}$；B：方向錯；C：差值與 $L$ 無關，不會隨溫度改變。' % f1(err),
    r'Correct: $\theta=\dfrac{L-20}{160}\times100$; student: $\dfrac{L}{160}\times100$. The difference is $\dfrac{20}{160}\times100=%s$ °C, a constant, and the student’s value is larger. A: used $\dfrac{20}{180}$; B: wrong direction; C: the difference does not depend on $L$, so it does not change with temperature.' % f1(err)))
assert abs(err - 12.5) < 1e-6

# MC30 易：體溫探頭
R0, dR, t = 72.0, 18.0, 37.0
R = R0 + dR * t / 100
Q.append(mc(1,
    r'一個體溫探頭內有一個電阻溫度計。它在 0 °C 時的電阻為 72.0 $\Omega$，由 0 °C 升至 100 °C 時電阻增加 18.0 $\Omega$。假設電阻隨溫度線性改變，探頭在 37.0 °C 時的電阻是多少？',
    r'A body-temperature probe contains a resistance thermometer. Its resistance is 72.0 $\Omega$ at 0 °C and increases by 18.0 $\Omega$ from 0 °C to 100 °C. Assuming the resistance varies linearly with temperature, what is the resistance of the probe at 37.0 °C?',
    f1(R) + r' $\Omega$', [f1(dR * t / 100) + r' $\Omega$', f1(R0 + (R0 + dR) * t / 100) + r' $\Omega$', f1(R0 + t / 18.0) + r' $\Omega$'], 'D',
    r'每 1 °C 電阻增加 0.180 $\Omega$。$R=72.0+37.0\times0.180=%s$ $\Omega$。A：漏加 $R_0$；B：把汽點的電阻 90.0 $\Omega$ 當作由 0 °C 至 100 °C 的增加（$72.0+0.37\times90.0$）；C：比例倒轉。' % f1(R),
    r'The resistance increases by 0.180 $\Omega$ per °C. $R=72.0+37.0\times0.180=%s$ $\Omega$. A: $R_0$ not added; B: the resistance at the steam point, 90.0 $\Omega$, wrongly used as the increase ($72.0+0.37\times90.0$); C: ratio inverted.' % f1(R)))
assert abs(R - 78.66) < 1e-6

# MC31 中：已知一個溫度的讀數，求另一個溫度
L0, t1, L1, L2 = 3.0, 30.0, 9.0, 15.0
k = (L1 - L0) / t1
t2 = (L2 - L0) / k
Q.append(mc(2,
    r'一支溫度計在冰點時液柱長 3.0 cm。放在 30.0 °C 的水中時液柱長 9.0 cm；放在另一杯熱水中時液柱長 15.0 cm。假設液柱長度隨溫度線性改變，熱水的溫度是多少？',
    r'The column of a thermometer is 3.0 cm long at the ice point. In water at 30.0 °C the column is 9.0 cm long; in another cup of hot water it is 15.0 cm long. Assuming the length varies linearly with temperature, what is the temperature of the hot water?',
    f1(t2) + ' °C', [f1(L2 / L1 * t1) + ' °C', f1((L2 - L1) / k) + ' °C', f1(L2 / k) + ' °C'], 'A',
    r'每 1 °C 增長 $\dfrac{9.0-3.0}{30.0}=0.20$ cm。$\theta=\dfrac{15.0-3.0}{0.20}=%s$ °C。B：誤用 $L\propto\theta$（$\dfrac{15.0}{9.0}\times30.0$）；C：只計由 30.0 °C 起的升幅，忘了加 30.0 °C；D：沒有減 $L_0$。' % f1(t2),
    r'Increase per °C $=\dfrac{9.0-3.0}{30.0}=0.20$ cm. $\theta=\dfrac{15.0-3.0}{0.20}=%s$ °C. B: wrongly assumed $L\propto\theta$ ($\dfrac{15.0}{9.0}\times30.0$); C: only the rise above 30.0 °C, without adding 30.0 °C; D: $L_0$ not subtracted.' % f1(t2)))
assert abs(t2 - 60.0) < 1e-6

# MC32 中：溫度差以 K 表示
L0, L100, La, Lb = 8, 208, 58, 128
ta, tb = th(La, L0, L100), th(Lb, L0, L100)
Q.append(mc(2,
    r'一支溫度計在冰點及汽點的液柱長度分別為 8 mm 及 208 mm。一杯水加熱前後，液柱長度由 58 mm 增至 128 mm。以開爾文表示，水的溫度上升了多少？（假設液柱長度隨溫度線性改變）',
    r'A thermometer has column lengths of 8 mm and 208 mm at the ice point and the steam point respectively. When a cup of water is heated, the column length increases from 58 mm to 128 mm. What is the rise in temperature of the water in kelvins? (Assume the length varies linearly with temperature.)',
    '%d K' % round(tb - ta), ['%d K' % round(tb - ta + 273), '%d K' % (Lb - La), '%d K' % round(tb + 273)], 'B',
    r'每 1 °C 增長 2.0 mm。$\theta_1=\dfrac{58-8}{2.0}=%d$ °C，$\theta_2=\dfrac{128-8}{2.0}=%d$ °C。溫度上升 %d °C，而溫度差在兩個溫標的數值相同，即 %d K。A：溫度差也加了 273；C：把長度差 70 mm 當作溫度差；D：把末溫轉為 K。' % (ta, tb, tb - ta, tb - ta),
    r'Increase per °C $=2.0$ mm. $\theta_1=\dfrac{58-8}{2.0}=%d$ °C and $\theta_2=\dfrac{128-8}{2.0}=%d$ °C. The rise is %d °C, and a temperature difference has the same value on both scales, i.e. %d K. A: 273 wrongly added to a temperature difference; C: the length change 70 mm taken as the temperature change; D: the final temperature converted to K.' % (ta, tb, tb - ta, tb - ta)))
assert round(tb - ta) == 35

# MC33 中：比例法的假設（判斷）
Q.append(mc(2,
    r'用比例法 $\theta=\dfrac{X_\theta-X_0}{X_{100}-X_0}\times100$ °C 由測溫性質 $X$ 求溫度時，下列哪些敘述正確？\\(1) 兩個固定點必須是容易準確重現的溫度。\\(2) 這方法假設 $X$ 隨溫度線性改變。\\(3) 只要兩個固定點準確，任何測溫性質求得的 50 °C 讀數都必定與實際溫度相同。',
    r'When the temperature is found from a thermometric property $X$ using the ratio method $\theta=\dfrac{X_\theta-X_0}{X_{100}-X_0}\times100$ °C, which of the following statements are correct?\\(1) The two fixed points must be temperatures that can be reproduced easily and accurately.\\(2) The method assumes that $X$ varies linearly with temperature.\\(3) As long as the two fixed points are accurate, a reading of 50 °C obtained from any thermometric property must equal the actual temperature.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'(1) 對：固定點要容易重現，不同溫度計才可以一致。(2) 對：在兩點之間按比例分配溫度，即假設線性。(3) 錯：若 $X$ 不是線性改變，兩個固定點的讀數雖然準確，中間溫度的讀數仍會與實際溫度不同。',
    r'(1) Correct: fixed points must be reproducible so that different thermometers agree. (2) Correct: sharing the temperature in proportion between the two points assumes linearity. (3) Wrong: if $X$ does not vary linearly, readings between the fixed points can differ from the actual temperature even though the fixed points are accurate.'))

# MC34 易：已知每度電阻增加
R0, k, R = 100.0, 0.39, 119.5
t = (R - R0) / k
Q.append(mc(1,
    r'一個鉑電阻溫度計在 0 °C 時的電阻為 100.0 $\Omega$，溫度每上升 1 °C 電阻增加 0.39 $\Omega$。當電阻為 119.5 $\Omega$ 時，溫度是多少？',
    r'A platinum resistance thermometer has a resistance of 100.0 $\Omega$ at 0 °C, and its resistance increases by 0.39 $\Omega$ for each 1 °C rise in temperature. What is the temperature when the resistance is 119.5 $\Omega$?',
    f1(t) + ' °C', ['19.5 °C', '%d °C' % round(R / k), f1((R - R0) * k) + ' °C'], 'D',
    r'電阻增加 $119.5-100.0=19.5$ $\Omega$，$\theta=\dfrac{19.5}{0.39}=%s$ °C。A：把電阻增加的數值當作溫度；B：$\dfrac{119.5}{0.39}$，沒有減 $R_0$；C：誤把 19.5 乘以 0.39。' % f1(t),
    r'The resistance increases by $119.5-100.0=19.5$ $\Omega$, so $\theta=\dfrac{19.5}{0.39}=%s$ °C. A: the increase in resistance taken as the temperature; B: $\dfrac{119.5}{0.39}$ without subtracting $R_0$; C: 19.5 wrongly multiplied by 0.39.' % f1(t)))
assert abs(t - 50.0) < 1e-6

# MC35 難：液柱長度（mm）的數值等於攝氏溫度
L0, L100 = 18, 168
k = (L100 - L0) / 100
t = L0 / (1 - k)
Q.append(mc(3,
    r'一支溫度計在冰點及汽點的液柱長度分別為 18 mm 及 168 mm。假設液柱長度隨溫度線性改變，在甚麼溫度時，以 mm 為單位的液柱長度數值等於以 °C 為單位的溫度數值？',
    r'A thermometer has column lengths of 18 mm and 168 mm at the ice point and the steam point respectively. Assuming the length varies linearly with temperature, at what temperature is the numerical value of the column length in mm equal to the numerical value of the temperature in °C?',
    f1(t) + ' °C', [f1(-t) + ' °C', f1(-L0) + ' °C', f1(-L0 / k) + ' °C'], 'A',
    r'$L=18+1.5\theta$。設 $L=\theta$：$\theta=18+1.5\theta$，$\theta=\dfrac{18}{1-1.5}=%s$ °C。B：負號錯；C：$-L_0$，忽略了液柱每 1 °C 增長 1.5 mm；D：$-\dfrac{18}{1.5}$ 是液柱長度為零時的溫度，不是所求。' % f1(t),
    r'$L=18+1.5\theta$. Setting $L=\theta$: $\theta=18+1.5\theta$, so $\theta=\dfrac{18}{1-1.5}=%s$ °C. B: sign error; C: $-L_0$, ignoring that the column grows by 1.5 mm per °C; D: $-\dfrac{18}{1.5}$ is the temperature at which the column length would be zero, not the required one.' % f1(t)))
assert abs(t + 36.0) < 1e-6

# MC36 易：三支溫度計圖
L0, L100, L = 16, 176, 124
t = th(L, L0, L100)
Q.append(mc(1,
    r'下圖顯示同一支未有刻度的溫度計在熔化中的純冰、標準大氣壓下沸水上方的蒸汽及一杯糖水中的液柱長度（由玻璃泡頂量起）。假設液柱長度隨溫度線性改變，糖水的溫度是多少？',
    r'The figure shows the column lengths (measured from the top of the bulb) of the same unmarked thermometer in pure melting ice, in the steam above water boiling at standard atmospheric pressure, and in a cup of sugar solution. Assuming the length varies linearly with temperature, what is the temperature of the sugar solution?',
    f1(t) + ' °C', [f1(L / L100 * 100) + ' °C', f1(L / (L100 - L0) * 100) + ' °C', f1(100 - t) + ' °C'], 'B',
    r'$\theta=%s=\dfrac{108}{160}\times100=%s$ °C。A：$\dfrac{124}{176}\times100$；C：分子沒有減 16；D：求出的是 $100-\theta$。' % (fx(124, 16, 176), f1(t)),
    r'$\theta=%s=\dfrac{108}{160}\times100=%s$ °C. A: $\dfrac{124}{176}\times100$; C: 16 not subtracted in the numerator; D: gives $100-\theta$.' % (fx(124, 16, 176), f1(t)),
    fig_zh=thermos([('熔化中的純冰', 0.08, '16 mm'), ('蒸汽', 0.88, '176 mm'), ('糖水', 0.62, '124 mm')]),
    fig_en=thermos([('melting ice', 0.08, '16 mm'), ('steam', 0.88, '176 mm'), ('sugar solution', 0.62, '124 mm')])))
assert abs(t - 67.5) < 1e-6

# MC37 中：數據表求平均
ice = [2.52, 2.48, 2.50]
stm = [22.46, 22.54, 22.50]
L = 11.30
L0, L100 = sum(ice) / 3, sum(stm) / 3
t = th(L, L0, L100)
rows_zh = [['', '第 1 次', '第 2 次', '第 3 次'], ['冰點時 $L$ / cm'] + ['%.2f' % v for v in ice], ['汽點時 $L$ / cm'] + ['%.2f' % v for v in stm]]
rows_en = [['', 'Trial 1', 'Trial 2', 'Trial 3'], ['$L$ at ice point / cm'] + ['%.2f' % v for v in ice], ['$L$ at steam point / cm'] + ['%.2f' % v for v in stm]]
Q.append(mc(2,
    r'一名學生把一支溫度計分別放在冰點及汽點各三次，量得液柱長度如下表。其後把它放進一杯溫水中，液柱長 11.30 cm。用平均值計算，溫水的溫度是多少？（假設液柱長度隨溫度線性改變）',
    r'A student puts a thermometer at the ice point and at the steam point three times each, and measures the column lengths shown in the table. The thermometer is then put into a cup of warm water and the column is 11.30 cm long. Using the mean values, what is the temperature of the warm water? (Assume the length varies linearly with temperature.)',
    f1(t) + ' °C', [f1(L / L100 * 100) + ' °C', f1((L - L0) / L100 * 100) + ' °C', f1(L / (L100 - L0) * 100) + ' °C'], 'C',
    r'$L_0=\dfrac{2.52+2.48+2.50}{3}=2.50$ cm，$L_{100}=\dfrac{22.46+22.54+22.50}{3}=22.50$ cm。$\theta=%s=%s$ °C。A：沒有減 $L_0$；B：分母沒有減 $L_0$；D：分子沒有減 $L_0$。' % (fx('11.30', '2.50', '22.50'), f1(t)),
    r'$L_0=\dfrac{2.52+2.48+2.50}{3}=2.50$ cm, $L_{100}=\dfrac{22.46+22.54+22.50}{3}=22.50$ cm. $\theta=%s=%s$ °C. A: $L_0$ not subtracted; B: $L_0$ not subtracted in the denominator; D: $L_0$ not subtracted in the numerator.' % (fx('11.30', '2.50', '22.50'), f1(t)),
    fig_zh=tab(rows_zh), fig_en=tab(rows_en)))
assert abs(t - 44.0) < 1e-6

# MC38 難：讀數的不確定度
L0, L100, u = 5, 125, 1
ut = u / ((L100 - L0) / 100)
Q.append(mc(3,
    r'一支溫度計在冰點及汽點的液柱長度分別為 5 mm 及 125 mm。量度液柱長度時，讀數可能有 $\pm1$ mm 的誤差。由此求得的溫度可能有多大的誤差？（假設液柱長度隨溫度線性改變）',
    r'A thermometer has column lengths of 5 mm and 125 mm at the ice point and the steam point respectively. When the column length is measured, the reading may be in error by $\pm1$ mm. How large may the resulting error in the temperature be? (Assume the length varies linearly with temperature.)',
    r'$\pm%s$ °C' % sf(ut, 2), [r'$\pm1.0$ °C', r'$\pm%s$ °C' % sf(100 / 125, 2), r'$\pm%s$ °C' % sf((L100 - L0) / 100, 2)], 'D',
    r'每 1 °C 液柱增長 $\dfrac{125-5}{100}=1.2$ mm，所以 1 mm 相當於 $\dfrac{1}{1.2}=%s$ °C。A：誤以為 1 mm 對應 1 °C；B：$\dfrac{100}{125}$，沒有減 $L_0$；C：把 1.2 mm 每度誤當作溫度誤差。' % sf(ut, 2),
    r'The column grows by $\dfrac{125-5}{100}=1.2$ mm per °C, so 1 mm corresponds to $\dfrac{1}{1.2}=%s$ °C. A: 1 mm wrongly taken as 1 °C; B: $\dfrac{100}{125}$ without subtracting $L_0$; C: 1.2 mm per °C wrongly taken as the temperature error.' % sf(ut, 2)))

# MC39 中：液柱是冰點時的三倍
L0, L100 = 12, 72
L = 3 * L0
t = th(L, L0, L100)
Q.append(mc(2,
    r'一支溫度計在冰點及汽點的液柱長度分別為 12 mm 及 72 mm。在甚麼溫度時，液柱長度是冰點時的三倍？（假設液柱長度隨溫度線性改變）',
    r'A thermometer has column lengths of 12 mm and 72 mm at the ice point and the steam point respectively. At what temperature is the column length three times that at the ice point? (Assume the length varies linearly with temperature.)',
    f1(t) + ' °C', [f1(L / (L100 - L0) * 100) + ' °C', f1(L / L100 * 100) + ' °C', '300 °C'], 'A',
    r'$L=3\times12=36$ mm。$\theta=%s=%s$ °C。B：分子沒有減 12；C：$\dfrac{36}{72}\times100$；D：誤以為溫度也是三倍（$3\times100$）。' % (fx(36, 12, 72), f1(t)),
    r'$L=3\times12=36$ mm. $\theta=%s=%s$ °C. B: 12 not subtracted in the numerator; C: $\dfrac{36}{72}\times100$; D: wrongly assumed the temperature also triples ($3\times100$).' % (fx(36, 12, 72), f1(t))))
assert abs(t - 40.0) < 1e-6

# MC40 中：熱電偶外推
e100, tt = 5.27, 250
e = e100 * tt / 100
Q.append(mc(2,
    r'一個熱電偶的電動勢在冰點時為 0，在汽點時為 5.27 mV。假設電動勢隨溫度線性改變，在 250 °C 時電動勢是多少？',
    r'The e.m.f. of a thermocouple is zero at the ice point and 5.27 mV at the steam point. Assuming the e.m.f. varies linearly with temperature, what is the e.m.f. at 250 °C?',
    sf(e) + ' mV', [sf(e100 / 2.5) + ' mV', sf(e100 * 2) + ' mV', sf(e100 * 1.5) + ' mV'], 'B',
    r'每 1 °C 增加 0.0527 mV，$\varepsilon=250\times0.0527=%s$ mV。A：比例倒轉（除以 2.5）；C：$5.27\times2$，誤以為 250 °C 是 100 °C 的兩倍；D：$5.27\times1.5$，只計了 100 °C 以上的 150 °C。' % sf(e),
    r'The e.m.f. increases by 0.0527 mV per °C, so $\varepsilon=250\times0.0527=%s$ mV. A: ratio inverted (divided by 2.5); C: $5.27\times2$, wrongly taking 250 °C as twice 100 °C; D: $5.27\times1.5$, counting only the 150 °C above 100 °C.' % sf(e)))

# MC41 中：液柱頂在冰點記號上方
d, x = 160, 52
t = x / d * 100
Q.append(mc(2,
    r'一支溫度計上冰點記號與汽點記號相距 160 mm。量度某液體時，液柱頂在冰點記號上方 52 mm。假設液柱長度隨溫度線性改變，液體的溫度是多少？',
    r'On a thermometer, the ice-point mark and the steam-point mark are 160 mm apart. When measuring a liquid, the top of the column is 52 mm above the ice-point mark. Assuming the length varies linearly with temperature, what is the temperature of the liquid?',
    f1(t) + ' °C', [f1(100 - t) + ' °C', '52.0 °C', f1(x / (d + x) * 100) + ' °C'], 'C',
    r'由冰點記號量起，長度已是 $L-L_0=52$ mm，所以 $\theta=\dfrac{52}{160}\times100=%s$ °C。A：求出的是 $100-\theta$；B：誤以為 1 mm 代表 1 °C；D：$\dfrac{52}{212}$，把 52 mm 再加到分母。' % f1(t),
    r'Measured from the ice-point mark, the length is already $L-L_0=52$ mm, so $\theta=\dfrac{52}{160}\times100=%s$ °C. A: gives $100-\theta$; B: 1 mm wrongly taken as 1 °C; D: $\dfrac{52}{212}$, with 52 mm wrongly added to the denominator.' % f1(t)))
assert abs(t - 32.5) < 1e-6

# MC42 中：由開爾文溫度反求液柱長度
L0, L100, TK = 4.0, 24.0, 318
t = TK - 273
L = inv(t, L0, L100)
Q.append(mc(2,
    r'一支溫度計在冰點及汽點的液柱長度分別為 4.0 cm 及 24.0 cm。假設液柱長度隨溫度線性改變，在 318 K 時液柱有多長？',
    r'A thermometer has column lengths of 4.0 cm and 24.0 cm at the ice point and the steam point respectively. Assuming the length varies linearly with temperature, how long is the column at 318 K?',
    f1(L) + ' cm', [f1(L0 + TK / 100 * (L100 - L0)) + ' cm', f1(t / 100 * (L100 - L0)) + ' cm', f1(t / 100 * L100) + ' cm'], 'D',
    r'$318$ K $=318-273=45$ °C。$L=4.0+0.45\times(24.0-4.0)=%s$ cm。A：沒有把 K 轉為 °C；B：漏加 $L_0$；C：$0.45\times24.0$。' % f1(L),
    r'$318$ K $=318-273=45$ °C. $L=4.0+0.45\times(24.0-4.0)=%s$ cm. A: K not converted to °C; B: $L_0$ not added; C: $0.45\times24.0$.' % f1(L)))
assert abs(L - 13.0) < 1e-6

# MC43 中：負溫度反求電阻
R0, R100, t = 50.0, 69.5, -20.0
R = inv(t, R0, R100)
Q.append(mc(2,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 50.0 $\Omega$ 及 69.5 $\Omega$。假設電阻隨溫度線性改變，在 $-20.0$ °C 時電阻是多少？',
    r'A resistance thermometer has resistances of 50.0 $\Omega$ and 69.5 $\Omega$ at the ice point and the steam point respectively. Assuming the resistance varies linearly with temperature, what is its resistance at $-20.0$ °C?',
    f1(R) + r' $\Omega$', [f1(R0 - t / 100 * (R100 - R0)) + r' $\Omega$', f1(R0 + t / 100 * R100) + r' $\Omega$', f1(R100 + t / 100 * (R100 - R0)) + r' $\Omega$'], 'A',
    r'每 1 °C 改變 $\dfrac{69.5-50.0}{100}=0.195$ $\Omega$。$R=50.0+(-20.0)(0.195)=%s$ $\Omega$。B：負號錯，電阻反而增加；C：$50.0-0.20\times69.5$；D：由 $R_{100}$ 起計算。' % f1(R),
    r'Change per °C $=\dfrac{69.5-50.0}{100}=0.195$ $\Omega$. $R=50.0+(-20.0)(0.195)=%s$ $\Omega$. B: sign error, the resistance wrongly increases; C: $50.0-0.20\times69.5$; D: calculated from $R_{100}$.' % f1(R)))

# MC44 難：氣體壓強外推至零
p0, p100 = 100.0, 136.6
t = (0 - p0) / (p100 - p0) * 100
Q.append(mc(3,
    r'一個定容氣體溫度計內氣體的壓強在冰點時為 100.0 kPa，在汽點時為 136.6 kPa。假設壓強隨溫度線性改變，把關係外推，在甚麼溫度時氣體壓強會變為零？',
    r'In a constant-volume gas thermometer, the gas pressure is 100.0 kPa at the ice point and 136.6 kPa at the steam point. Assuming the pressure varies linearly with temperature, at what temperature would the gas pressure become zero if the relation is extrapolated?',
    '%d °C' % round(t), ['%d °C' % round(-p0), '%d °C' % round(-p100), '%d °C' % round(t - 100)], 'B',
    r'每 1 °C 壓強改變 $\dfrac{136.6-100.0}{100}=0.366$ kPa。$\theta=\dfrac{0-100.0}{0.366}=%d$ °C（即絕對零度）。A：誤以為每 1 °C 改變 1 kPa；C：用了 $p_{100}$；D：多減了 100。' % round(t),
    r'Change per °C $=\dfrac{136.6-100.0}{100}=0.366$ kPa. $\theta=\dfrac{0-100.0}{0.366}=%d$ °C (absolute zero). A: wrongly assumed 1 kPa per °C; C: used $p_{100}$; D: 100 wrongly subtracted again.' % round(t)))
assert round(t) == -273

# MC45 中：每 2 °C 一格的間距
dL, step = 19.2, 2
sp = dL / 100 * step * 10
Q.append(mc(2,
    r'一支溫度計的冰點記號與汽點記號相距 19.2 cm。若要在兩個記號之間每隔 2 °C 刻一條刻度線，相鄰兩條刻度線相距多少？（假設液柱長度隨溫度線性改變）',
    r'On a thermometer, the ice-point mark and the steam-point mark are 19.2 cm apart. If a scale line is to be marked every 2 °C between the two marks, what is the distance between two adjacent scale lines? (Assume the length varies linearly with temperature.)',
    '%.2f mm' % sp, ['%.2f mm' % (sp / 2), '%.1f mm' % (sp * 10), '%.3f mm' % (sp / 10)], 'C',
    r'每 1 °C 相距 $\dfrac{19.2}{100}=0.192$ cm $=1.92$ mm，每 2 °C 相距 $%.2f$ mm。A：只是 1 °C 的間距；B、D：cm 與 mm 換算錯誤。' % sp,
    r'Each 1 °C corresponds to $\dfrac{19.2}{100}=0.192$ cm $=1.92$ mm, so each 2 °C corresponds to $%.2f$ mm. A: the spacing for 1 °C only; B, D: errors converting cm to mm.' % sp))
assert abs(sp - 3.84) < 1e-6

# MC46 中：上固定點在鹽水中定錯
tb, rd = 102.0, 50.0
ttrue = rd / 100 * tb
Q.append(mc(2,
    r'一名學生為溫度計定標時，誤把玻璃泡放進沸騰的鹽水中（溫度為 102.0 °C），並把該處標記為 100 °C；冰點則正確標記為 0 °C，兩個記號之間分成 100 等分。其後這支溫度計的讀數為 50.0 °C。實際溫度是多少？（假設液柱長度隨溫度線性改變）',
    r'When calibrating a thermometer, a student wrongly puts the bulb into boiling salt solution (temperature 102.0 °C) and marks that position as 100 °C. The ice point is correctly marked as 0 °C, and the length between the two marks is divided into 100 equal parts. Later the thermometer reads 50.0 °C. What is the actual temperature? (Assume the length varies linearly with temperature.)',
    f1(ttrue) + ' °C', [f1(rd) + ' °C', f1(rd / tb * 100) + ' °C', f1(rd + 2.0) + ' °C'], 'D',
    r'標記為 100 的位置實際是 102.0 °C，每一格實際代表 1.02 °C。讀數 50.0 °C 的實際溫度 $=50.0\times1.02=%s$ °C（讀數偏低）。A：誤以為讀數正確；B：比例倒轉；C：直接加 2.0 °C。' % f1(ttrue),
    r'The mark labelled 100 is actually at 102.0 °C, so each division represents 1.02 °C. A reading of 50.0 °C corresponds to $50.0\times1.02=%s$ °C (the reading is too low). A: reading assumed correct; B: ratio inverted; C: 2.0 °C simply added.' % f1(ttrue)))
assert abs(ttrue - 51.0) < 1e-6

# MC47 中：電子溫度感應器輸出電壓
V0, V100, t = 0.250, 1.250, 37.0
V = inv(t, V0, V100)
Q.append(mc(2,
    r'一個電子溫度感應器的輸出電壓在冰點時為 0.250 V，在汽點時為 1.250 V。假設輸出電壓隨溫度線性改變，在 37.0 °C 時輸出電壓是多少？',
    r'The output voltage of an electronic temperature sensor is 0.250 V at the ice point and 1.250 V at the steam point. Assuming the output voltage varies linearly with temperature, what is the output voltage at 37.0 °C?',
    '%.3f V' % V, ['%.3f V' % (t / 100 * V100), '%.3f V' % (t / 100 * (V100 - V0)), '%.3f V' % (V0 + t / 100 * V100)], 'A',
    r'每 1 °C 增加 $\dfrac{1.250-0.250}{100}=0.0100$ V。$V=0.250+37.0\times0.0100=%.3f$ V。B：$0.370\times1.250$；C：漏加 0.250 V；D：$0.250+0.370\times1.250$。' % V,
    r'Increase per °C $=\dfrac{1.250-0.250}{100}=0.0100$ V. $V=0.250+37.0\times0.0100=%.3f$ V. B: $0.370\times1.250$; C: 0.250 V not added; D: $0.250+0.370\times1.250$.' % V))
assert abs(V - 0.620) < 1e-6

# MC48 中：鎳線電阻量度熱茶
R0, R100, R = 120.0, 187.2, 168.4
t = th(R, R0, R100)
Q.append(mc(2,
    r'一個鎳線電阻溫度計在冰點及汽點的電阻分別為 120.0 $\Omega$ 及 187.2 $\Omega$。把它放進一杯熱茶中，電阻為 168.4 $\Omega$。假設電阻隨溫度線性改變，熱茶的溫度是多少？',
    r'A nickel-wire resistance thermometer has resistances of 120.0 $\Omega$ and 187.2 $\Omega$ at the ice point and the steam point respectively. When it is put into a cup of hot tea, its resistance is 168.4 $\Omega$. Assuming the resistance varies linearly with temperature, what is the temperature of the tea?',
    f1(t) + ' °C', [f1(R / R100 * 100) + ' °C', f1((R - R0) / R100 * 100) + ' °C', f1((R100 - R) / (R100 - R0) * 100) + ' °C'], 'B',
    r'$\theta=%s=\dfrac{48.4}{67.2}\times100=%s$ °C。A：$\dfrac{168.4}{187.2}\times100$；C：分母沒有減 $R_0$；D：求出的是 $100-\theta$。' % (fx('168.4', '120.0', '187.2'), f1(t)),
    r'$\theta=%s=\dfrac{48.4}{67.2}\times100=%s$ °C. A: $\dfrac{168.4}{187.2}\times100$; C: $R_0$ not subtracted in the denominator; D: gives $100-\theta$.' % (fx('168.4', '120.0', '187.2'), f1(t))))
assert abs(t - 72.0) < 0.05

# MC49 中：L0 記錄過大的影響（判斷）
Q.append(mc(2,
    r'一名學生為溫度計定下冰點時，液柱仍在下降便記錄了液柱長度，所以記錄的 $L_0$ 比真正的冰點長度大；$L_{100}$ 則記錄正確。其後他用 $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C 計算溫度。下列哪些敘述正確？\\(1) 實際溫度在 0 °C 與 100 °C 之間時，算出的溫度比實際溫度低。\\(2) 在汽點時，算出的溫度仍是 100 °C。\\(3) 在真正的冰點時，算出的溫度是 0 °C。',
    r'When fixing the ice point of a thermometer, a student records the column length while the column is still falling, so the recorded $L_0$ is larger than the true ice-point length. $L_{100}$ is recorded correctly. He then calculates temperatures using $\theta=\dfrac{L-L_0}{L_{100}-L_0}\times100$ °C. Which of the following statements are correct?\\(1) For actual temperatures between 0 °C and 100 °C, the calculated temperature is lower than the actual temperature.\\(2) At the steam point, the calculated temperature is still 100 °C.\\(3) At the true ice point, the calculated temperature is 0 °C.',
    st('12'), [st('1'), st('13'), st('23')], 'C',
    r'(2) 對：$L=L_{100}$ 時分子等於分母，結果是 100 °C。(3) 錯：真正冰點的液柱比記錄的 $L_0$ 短，算出負值。(1) 對：算出的溫度在 $L_0$ 處為 0、在 $L_{100}$ 處為 100，這兩點之間的直線比正確的直線低，所以讀數偏低。',
    r'(2) Correct: when $L=L_{100}$ the numerator equals the denominator, giving 100 °C. (3) Wrong: at the true ice point the column is shorter than the recorded $L_0$, giving a negative value. (1) Correct: the calculated value is 0 at the recorded $L_0$ and 100 at $L_{100}$; between them it lies below the correct value, so the readings are too low.'))

# MC50 中：氣體壓強反求
p0, p100, t = 101.0, 138.0, 25.0
p = inv(t, p0, p100)
Q.append(mc(2,
    r'一個定容氣體溫度計內氣體的壓強在冰點時為 101.0 kPa，在汽點時為 138.0 kPa。假設壓強隨溫度線性改變，在 25.0 °C 時氣體壓強是多少？',
    r'In a constant-volume gas thermometer, the gas pressure is 101.0 kPa at the ice point and 138.0 kPa at the steam point. Assuming the pressure varies linearly with temperature, what is the gas pressure at 25.0 °C?',
    sf(p, 4) + ' kPa', [sf(t / 100 * (p100 - p0), 3) + ' kPa', sf(p0 + t / 100 * p100, 4) + ' kPa', sf(t / 100 * p100, 3) + ' kPa'], 'D',
    r'每 1 °C 增加 $\dfrac{138.0-101.0}{100}=0.370$ kPa。$p=101.0+25.0\times0.370=%s$ kPa。A：漏加 $p_0$；B：$101.0+0.25\times138.0$；C：$0.25\times138.0$。' % sf(p, 4),
    r'Increase per °C $=\dfrac{138.0-101.0}{100}=0.370$ kPa. $p=101.0+25.0\times0.370=%s$ kPa. A: $p_0$ not added; B: $101.0+0.25\times138.0$; C: $0.25\times138.0$.' % sf(p, 4)))

# =====================================================================
# SQ（30 題）
# =====================================================================

# SQ1 易：三支溫度計圖，正反計算
L0, L100, L = 22, 202, 130
t = th(L, L0, L100)
t2 = 25
L2 = inv(t2, L0, L100)
Q.append(sq(1,
    r'下圖顯示一支未有刻度的溫度計在熔化中的純冰、標準大氣壓下沸水上方的蒸汽及一杯熱水中的液柱長度（由玻璃泡頂量起）。假設液柱長度隨溫度線性改變。',
    r'The figure shows the column lengths (measured from the top of the bulb) of an unmarked thermometer in pure melting ice, in the steam above water boiling at standard atmospheric pressure, and in a cup of hot water. Assume the length varies linearly with temperature.',
    [P(2, 3, r'求熱水的溫度。', r'Find the temperature of the hot water.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(130, 22, 202), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(130, 22, 202), f1(t)), '1M+1A'),
     P(2, 3, r'熱水冷卻至 25 °C 時，液柱有多長？', r'How long is the column when the hot water has cooled to 25 °C?',
       r'$L=22+\dfrac{25}{100}(202-22)$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(L2),
       r'$L=22+\dfrac{25}{100}(202-22)$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(L2), '1M+1A')],
    fig_zh=thermos([('熔化中的純冰', 0.08, '22 mm'), ('蒸汽', 0.9, '202 mm'), ('熱水', 0.6, '130 mm')]),
    fig_en=thermos([('melting ice', 0.08, '22 mm'), ('steam', 0.9, '202 mm'), ('hot water', 0.6, '130 mm')])))
assert abs(t - 60.0) < 1e-6

# SQ2 中：電阻線圈及電阻表
R0, R100, R = 30.0, 42.6, 37.56
t = th(R, R0, R100)
R80 = inv(80, R0, R100)
Q.append(sq(2,
    r'一名學生用下圖的裝置量度水溫。電阻線圈在冰點的電阻為 30.0 $\Omega$，在汽點的電阻為 42.6 $\Omega$。假設電阻隨溫度線性改變。',
    r'A student uses the set-up shown to measure the temperature of water. The resistance of the coil is 30.0 $\Omega$ at the ice point and 42.6 $\Omega$ at the steam point. Assume the resistance varies linearly with temperature.',
    [P(2, 3, r'電阻表的讀數為 37.56 $\Omega$。求水溫。', r'The ohmmeter reads 37.56 $\Omega$. Find the temperature of the water.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('37.56', '30.0', '42.6'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('37.56', '30.0', '42.6'), f1(t)), '1M+1A'),
     P(2, 3, r'水加熱至 80 °C 時，電阻表的讀數應是多少？', r'What should the ohmmeter read when the water is heated to 80 °C?',
       r'$R=30.0+0.80\times(42.6-30.0)$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R80, 3),
       r'$R=30.0+0.80\times(42.6-30.0)$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R80, 3), '1M+1A'),
     P(2, 3, r'解釋為何在讀取電阻表的讀數前，要先攪拌水並等待讀數穩定。', r'Explain why the water should be stirred and the reading allowed to become steady before the ohmmeter is read.',
       r'攪拌令各處水溫相同 \quad 1\\ 讀數穩定表示線圈已與水達至熱平衡，溫度與水溫相同 \quad 1',
       r'Stirring makes the water temperature uniform \quad 1\\ A steady reading shows the coil has reached thermal equilibrium with the water, i.e. it is at the water temperature \quad 1', '1+1')],
    **figs(coil_meter)))
assert abs(t - 60.0) < 1e-6

# SQ3 中：記錄表找出 L0
ts = [0, 1, 2, 3, 4, 5]
Ls = [62.0, 31.5, 18.2, 15.6, 15.6, 15.6]
L0, L100, L = 15.6, 195.6, 87.6
t = th(L, L0, L100)
rz = [['時間 / min'] + [str(v) for v in ts], ['$L$ / mm'] + ['%.1f' % v for v in Ls]]
re_ = [['time / min'] + [str(v) for v in ts], ['$L$ / mm'] + ['%.1f' % v for v in Ls]]
Q.append(sq(2,
    r'一名學生把一支原本在室溫的未有刻度溫度計放進一個盛有熔化中純冰的漏斗內，每分鐘記錄液柱長度 $L$（由玻璃泡頂量起），結果如下表。',
    r'A student puts an unmarked thermometer, initially at room temperature, into a funnel of pure melting ice and records the column length $L$ (measured from the top of the bulb) every minute. The results are shown in the table.',
    [P(2, 2, r'這支溫度計在冰點時的液柱長度 $L_0$ 是多少？解釋你的答案。', r'What is the column length $L_0$ of the thermometer at the ice point? Explain your answer.',
       r'$L_0=15.6$ mm \quad 1A\\ 讀數不再改變，表示溫度計已與熔化中的冰達至熱平衡 \quad 1',
       r'$L_0=15.6$ mm \quad 1A\\ The reading no longer changes, showing the thermometer has reached thermal equilibrium with the melting ice \quad 1', '1A+1'),
     P(2, 3, r'在汽點時液柱長 195.6 mm。把溫度計放進一杯溫水中，液柱長 87.6 mm。求溫水的溫度。（假設液柱長度隨溫度線性改變）', r'At the steam point the column is 195.6 mm long. When the thermometer is put into a cup of warm water, the column is 87.6 mm long. Find the temperature of the warm water. (Assume the length varies linearly with temperature.)',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('87.6', '15.6', '195.6'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('87.6', '15.6', '195.6'), f1(t)), '1M+1A'),
     P(1, 2, r'若學生在第 2 分鐘便記錄 $L_0$，(b) 中求得的溫度會偏高還是偏低？', r'If the student had recorded $L_0$ at the 2nd minute, would the temperature found in (b) be too high or too low?',
       r'偏低（$L_0$ 偏大，分子減得較多）\quad 1', r'Too low ($L_0$ too large, so more is subtracted in the numerator) \quad 1', '1')],
    fig_zh=tab(rz), fig_en=tab(re_)))
assert abs(t - 40.0) < 1e-6

# SQ4 難：讀數有偏差的溫度計
a0, a100, r = -1.5, 101.5, 30.4
t = th(r, a0, a100)
k = (a100 - a0) / 100
teq = a0 / (1 - k)
Q.append(sq(3,
    r'一支刻度均勻但不準確的溫度計，在熔化中的純冰中讀數為 $-1.5$ °C，在標準大氣壓下沸水上方的蒸汽中讀數為 101.5 °C。',
    r'A thermometer with a uniform scale is inaccurate. It reads $-1.5$ °C in pure melting ice and 101.5 °C in the steam above water boiling at standard atmospheric pressure.',
    [P(2, 3, r'用這支溫度計量度一杯水時讀數為 30.4 °C。求水的實際溫度。', r'When it measures a cup of water, it reads 30.4 °C. Find the actual temperature of the water.',
       r'$\theta=\dfrac{30.4-(-1.5)}{101.5-(-1.5)}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t),
       r'$\theta=\dfrac{30.4-(-1.5)}{101.5-(-1.5)}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), '1M+1A'),
     P(3, 4, r'在某一個溫度，這支溫度計的讀數恰好等於實際溫度。求這個溫度。', r'At a certain temperature, the reading of this thermometer is exactly equal to the actual temperature. Find this temperature.',
       r'讀數 $r=-1.5+1.03\theta$ \quad 1M\\ 設 $r=\theta$：$\theta=-1.5+1.03\theta$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % f1(teq),
       r'Reading $r=-1.5+1.03\theta$ \quad 1M\\ Setting $r=\theta$: $\theta=-1.5+1.03\theta$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % f1(teq), '1M+1M+1A')]))
assert f1(t) == '31.0' and abs(teq - 50.0) < 1e-6

# SQ5 中：自訂溫標
z0, z100 = 20, 220
c1 = 37
z1 = inv(c1, z0, z100)
z2 = 120
c2 = th(z2, z0, z100)
Q.append(sq(2,
    r'一名學生自訂了一個「Z 溫標」：冰點定為 20 °Z，汽點定為 220 °Z，兩點之間均勻分格。下圖比較攝氏溫標與 Z 溫標。',
    r'A student defines a "Z scale": the ice point is 20 °Z, the steam point is 220 °Z, and the interval between them is divided uniformly. The figure compares the Celsius scale with the Z scale.',
    [P(2, 3, r'人體溫度約為 37 °C。在 Z 溫標上這是多少？', r'Human body temperature is about 37 °C. What is this on the Z scale?',
       r'每 1 °C 相當於 $\dfrac{220-20}{100}=2$ °Z \quad 1M\\ $20+37\times2=%d$ °Z \quad 1A' % round(z1),
       r'1 °C corresponds to $\dfrac{220-20}{100}=2$ °Z \quad 1M\\ $20+37\times2=%d$ °Z \quad 1A' % round(z1), '1M+1A'),
     P(2, 3, r'某物體的溫度是 120 °Z。以攝氏溫標表示，這是多少？', r'The temperature of an object is 120 °Z. What is this on the Celsius scale?',
       r'$\theta=\dfrac{120-20}{220-20}\times100$ \quad 1M\\ $=%d$ °C \quad 1A' % round(c2),
       r'$\theta=\dfrac{120-20}{220-20}\times100$ \quad 1M\\ $=%d$ °C \quad 1A' % round(c2), '1M+1A'),
     P(1, 2, r'一杯水的溫度上升了 15 °C。在 Z 溫標上溫度上升了多少？', r'The temperature of a cup of water rises by 15 °C. What is the rise on the Z scale?',
       r'$15\times2=30$ °Z（溫度差不用加 20）\quad 1A', r'$15\times2=30$ °Z (no 20 is added to a temperature difference) \quad 1A', '1A')],
    fig_zh=scales('zh', '°C', '°Z', [(0.3, '0', '20'), (1.67, '37', '?'), (4.0, '100', '220')]),
    fig_en=scales('en', '°C', '°Z', [(0.3, '0', '20'), (1.67, '37', '?'), (4.0, '100', '220')])))
assert round(z1) == 94 and round(c2) == 50

# SQ6 中：高山上的汽點
L0, L93, tb = 12.0, 151.5, 93.0
L100 = L0 + (L93 - L0) * 100 / tb
Lx = 102.0
t = th(Lx, L0, L100)
twrong = th(Lx, L0, L93)
Q.append(sq(2,
    r'一名學生在高山營地為一支液體溫度計定標。那裏的氣壓低於標準大氣壓，水在 93.0 °C 沸騰。他量得冰點時液柱長 12.0 mm，在沸水上方的蒸汽中液柱長 151.5 mm。假設液柱長度隨溫度線性改變。',
    r'A student calibrates a liquid-in-glass thermometer at a mountain camp, where the air pressure is below standard atmospheric pressure and water boils at 93.0 °C. The column is 12.0 mm long at the ice point and 151.5 mm long in the steam above the boiling water. Assume the length varies linearly with temperature.',
    [P(1, 2, r'解釋為何不可把 151.5 mm 當作汽點（100 °C）的液柱長度。', r'Explain why 151.5 mm cannot be taken as the column length at the steam point (100 °C).',
       r'汽點是在標準大氣壓下定義的；氣壓較低時水的沸點低於 100 °C \quad 1',
       r'The steam point is defined at standard atmospheric pressure; at lower pressure water boils below 100 °C \quad 1', '1'),
     P(2, 3, r'求這支溫度計在汽點（100 °C）時的液柱長度。', r'Find the column length of this thermometer at the steam point (100 °C).',
       r'每 1 °C 增長 $\dfrac{151.5-12.0}{93.0}=1.50$ mm \quad 1M\\ $L_{100}=12.0+100\times1.50=%s$ mm \quad 1A' % f1(L100),
       r'Increase per °C $=\dfrac{151.5-12.0}{93.0}=1.50$ mm \quad 1M\\ $L_{100}=12.0+100\times1.50=%s$ mm \quad 1A' % f1(L100), '1M+1A'),
     P(2, 3, r'液柱長 102.0 mm 時，溫度是多少？若學生誤把 151.5 mm 當作 100 °C，他會得出甚麼溫度？', r'What is the temperature when the column is 102.0 mm long? What temperature would the student obtain if he wrongly took 151.5 mm as 100 °C?',
       r'$\theta=\dfrac{102.0-12.0}{1.50}=%s$ °C \quad 1A\\ 誤算：$\dfrac{102.0-12.0}{151.5-12.0}\times100=%s$ °C \quad 1A' % (f1(t), f1(twrong)),
       r'$\theta=\dfrac{102.0-12.0}{1.50}=%s$ °C \quad 1A\\ Wrong value: $\dfrac{102.0-12.0}{151.5-12.0}\times100=%s$ °C \quad 1A' % (f1(t), f1(twrong)), '1A+1A')]))
assert abs(L100 - 162.0) < 1e-6 and abs(t - 60.0) < 1e-6

# SQ7 易：熱敏電阻（電阻下降）
R0, R100, R = 7.20, 1.20, 3.90
t = th(R, R0, R100)
R30 = inv(30, R0, R100)
Q.append(sq(1,
    r'一個熱敏電阻在冰點的電阻為 7.20 k$\Omega$，在汽點的電阻為 1.20 k$\Omega$。假設電阻隨溫度線性改變。',
    r'A thermistor has a resistance of 7.20 k$\Omega$ at the ice point and 1.20 k$\Omega$ at the steam point. Assume the resistance varies linearly with temperature.',
    [P(2, 3, r'當電阻為 3.90 k$\Omega$ 時，溫度是多少？', r'What is the temperature when the resistance is 3.90 k$\Omega$?',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('3.90', '7.20', '1.20'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('3.90', '7.20', '1.20'), f1(t)), '1M+1A'),
     P(2, 3, r'在 30 °C 時電阻是多少？', r'What is the resistance at 30 °C?',
       r'$R=7.20+0.30\times(1.20-7.20)$ \quad 1M\\ $=%s$ k$\Omega$ \quad 1A' % ('%.2f' % R30),
       r'$R=7.20+0.30\times(1.20-7.20)$ \quad 1M\\ $=%s$ k$\Omega$ \quad 1A' % ('%.2f' % R30), '1M+1A'),
     P(1, 2, r'定下冰點時，為何熱敏電阻要完全被熔化中的冰包圍？', r'When the ice point is fixed, why must the thermistor be completely surrounded by melting ice?',
       r'確保熱敏電阻的溫度與熔化中的冰相同（0 °C），不受周圍空氣影響 \quad 1',
       r'To make sure the thermistor is at the temperature of the melting ice (0 °C), unaffected by the surrounding air \quad 1', '1')]))
assert abs(t - 55.0) < 1e-6 and abs(R30 - 5.40) < 1e-6

# SQ8 中：兩個非固定點（電阻）
t1, R1, t2, R2 = 20.0, 54.4, 60.0, 62.4
k = (R2 - R1) / (t2 - t1)
R0 = R1 - k * t1
R100 = R0 + 100 * k
Rx = 71.4
tx = (Rx - R0) / k
Q.append(sq(2,
    r'一名學生用一支準確的溫度計作參考，量得一個電阻溫度計在 20.0 °C 時電阻為 54.4 $\Omega$，在 60.0 °C 時電阻為 62.4 $\Omega$。假設電阻隨溫度線性改變。',
    r'Using an accurate thermometer as a reference, a student finds that a resistance thermometer has a resistance of 54.4 $\Omega$ at 20.0 °C and 62.4 $\Omega$ at 60.0 °C. Assume the resistance varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，電阻增加多少？', r'By how much does the resistance increase for each 1 °C rise in temperature?',
       r'$\dfrac{62.4-54.4}{60.0-20.0}=%s$ $\Omega$ \quad 1A' % sf(k, 2), r'$\dfrac{62.4-54.4}{60.0-20.0}=%s$ $\Omega$ \quad 1A' % sf(k, 2), '1A'),
     P(2, 3, r'求這個溫度計在冰點及汽點的電阻 $R_0$ 及 $R_{100}$。', r'Find the resistances $R_0$ and $R_{100}$ of the thermometer at the ice point and the steam point.',
       r'$R_0=54.4-20.0\times0.20=%s$ $\Omega$ \quad 1A\\ $R_{100}=%s+100\times0.20=%s$ $\Omega$ \quad 1A' % (f1(R0), f1(R0), f1(R100)),
       r'$R_0=54.4-20.0\times0.20=%s$ $\Omega$ \quad 1A\\ $R_{100}=%s+100\times0.20=%s$ $\Omega$ \quad 1A' % (f1(R0), f1(R0), f1(R100)), '1A+1A'),
     P(2, 3, r'把它放進一鍋熱湯中，電阻為 71.4 $\Omega$。求熱湯的溫度。', r'When it is put into a pot of hot soup, its resistance is 71.4 $\Omega$. Find the temperature of the soup.',
       r'$\theta=\dfrac{71.4-%s}{0.20}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(R0), f1(tx)),
       r'$\theta=\dfrac{71.4-%s}{0.20}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(R0), f1(tx)), '1M+1A')],
    fig_zh=tab([['參考溫度計讀數 / °C', '20.0', '60.0'], ['電阻 / $\\Omega$', '54.4', '62.4']]),
    fig_en=tab([['reference thermometer / °C', '20.0', '60.0'], ['resistance / $\\Omega$', '54.4', '62.4']])))
assert abs(R0 - 50.4) < 1e-6 and abs(tx - 105.0) < 1e-6

# SQ9 易：直尺讀數（圖）
r0, r100, rc = 4, 19, 10
t = th(rc, r0, r100)
Q.append(sq(1,
    r'一支未有刻度的溫度計旁邊放了一把直尺。圖中虛線分別是溫度計在冰點及汽點時液柱頂的位置；現在溫度計放在一杯水中，液柱頂的位置如圖所示。假設液柱長度隨溫度線性改變。',
    r'An unmarked thermometer is placed beside a ruler. The dashed lines show the positions of the top of the column at the ice point and at the steam point. The thermometer is now in a cup of water, and the top of the column is at the position shown. Assume the length varies linearly with temperature.',
    [P(1, 2, r'由圖讀出冰點記號與汽點記號之間的距離。', r'From the figure, read the distance between the ice-point mark and the steam-point mark.',
       r'$19-4=15$ cm \quad 1A', r'$19-4=15$ cm \quad 1A', '1A'),
     P(2, 3, r'求水的溫度。', r'Find the temperature of the water.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(10, 4, 19), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(10, 4, 19), f1(t)), '1M+1A'),
     P(1, 2, r'一名學生直接用 $\dfrac{10}{19}\times100$ °C 計算水溫。指出他的錯誤。', r'A student calculates the water temperature directly as $\dfrac{10}{19}\times100$ °C. Point out his mistake.',
       r'直尺的零點不在冰點記號，他沒有把讀數減去冰點的讀數 4 cm \quad 1',
       r'The zero of the ruler is not at the ice-point mark; he did not subtract the ice-point reading of 4 cm \quad 1', '1')],
    fig_zh=ruler_thermo('zh', [(4, '冰點時'), (19, '汽點時')], 10), fig_en=ruler_thermo('en', [(4, 'at ice point'), (19, 'at steam point')], 10)))
assert abs(t - 40.0) < 1e-6

# SQ10 中：定容氣體溫度計（冷凍庫）
p0, p100, p = 84.0, 114.8, 75.6
t = th(p, p0, p100)
p60 = inv(60, p0, p100)
Q.append(sq(2,
    r'一個定容氣體溫度計內氣體的壓強在冰點時為 84.0 kPa，在汽點時為 114.8 kPa。假設壓強隨溫度線性改變。',
    r'In a constant-volume gas thermometer, the gas pressure is 84.0 kPa at the ice point and 114.8 kPa at the steam point. Assume the pressure varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，氣體壓強增加多少？', r'By how much does the gas pressure increase for each 1 °C rise in temperature?',
       r'$\dfrac{114.8-84.0}{100}=0.308$ kPa \quad 1A', r'$\dfrac{114.8-84.0}{100}=0.308$ kPa \quad 1A', '1A'),
     P(2, 3, r'把它放進冷凍庫內，氣體壓強為 75.6 kPa。求冷凍庫內的溫度。', r'When it is put into a freezer, the gas pressure is 75.6 kPa. Find the temperature inside the freezer.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('75.6', '84.0', '114.8'), sf(t, 3)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('75.6', '84.0', '114.8'), sf(t, 3)), '1M+1A'),
     P(2, 3, r'在 60 °C 時氣體壓強是多少？', r'What is the gas pressure at 60 °C?',
       r'$p=84.0+60\times0.308$ \quad 1M\\ $=%s$ kPa \quad 1A' % sf(p60, 3),
       r'$p=84.0+60\times0.308$ \quad 1M\\ $=%s$ kPa \quad 1A' % sf(p60, 3), '1M+1A')]))

# SQ11 中：熱電偶外推
e100, e1, e2 = 4.28, 1.07, 25.68
t1, t2 = e1 / e100 * 100, e2 / e100 * 100
Q.append(sq(2,
    r'一個熱電偶溫度計的電動勢在冰點時為 0，在汽點時為 4.28 mV。一名學生假設電動勢隨溫度線性改變。',
    r'The e.m.f. of a thermocouple thermometer is zero at the ice point and 4.28 mV at the steam point. A student assumes that the e.m.f. varies linearly with temperature.',
    [P(2, 3, r'電動勢為 1.07 mV 時，溫度是多少？', r'What is the temperature when the e.m.f. is 1.07 mV?',
       r'$\theta=\dfrac{1.07}{4.28}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t1),
       r'$\theta=\dfrac{1.07}{4.28}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t1), '1M+1A'),
     P(2, 3, r'把熱電偶的接點放進焗爐，電動勢為 25.68 mV。用同一個假設求焗爐內的溫度。', r'The junction is put into an oven and the e.m.f. is 25.68 mV. Using the same assumption, find the temperature in the oven.',
       r'$\theta=\dfrac{25.68}{4.28}\times100$ \quad 1M\\ $=%d$ °C \quad 1A' % round(t2),
       r'$\theta=\dfrac{25.68}{4.28}\times100$ \quad 1M\\ $=%d$ °C \quad 1A' % round(t2), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的答案可能不可靠。', r'Explain why the answer to (b) may not be reliable.',
       r'定標只在 0 °C 至 100 °C 之間進行；在遠高於 100 °C 時，電動勢不一定仍隨溫度線性改變（外推）\quad 1',
       r'Calibration was done only between 0 °C and 100 °C; far above 100 °C the e.m.f. may no longer vary linearly with temperature (extrapolation) \quad 1', '1')]))
assert abs(t1 - 25.0) < 1e-6 and round(t2) == 600

# SQ12 中：漏斗碎冰，描述定標步驟並計算
L0, L100, L = 2.8, 20.8, 14.5
t = th(L, L0, L100)
Q.append(sq(2,
    r'下圖顯示一名學生為一支未有刻度的液體溫度計定下冰點的裝置。',
    r'The figure shows the set-up used by a student to fix the ice point of an unmarked liquid-in-glass thermometer.',
    [P(2, 3, r'描述他應怎樣得到冰點時的液柱長度 $L_0$。', r'Describe how he should obtain the column length $L_0$ at the ice point.',
       r'把玻璃泡完全埋在熔化中的碎純冰內 \quad 1\\ 待液柱長度不再改變才量度（由玻璃泡頂量起）\quad 1',
       r'Bury the bulb completely in the melting crushed pure ice \quad 1\\ Measure the length (from the top of the bulb) only when it stops changing \quad 1', '1+1'),
     P(2, 3, r'描述他應怎樣得到汽點時的液柱長度 $L_{100}$。', r'Describe how he should obtain the column length $L_{100}$ at the steam point.',
       r'把玻璃泡放在標準大氣壓下純水沸騰時水面上方的蒸汽中 \quad 1\\ 待液柱長度不再改變才量度 \quad 1',
       r'Place the bulb in the steam above pure water boiling at standard atmospheric pressure \quad 1\\ Measure the length only when it stops changing \quad 1', '1+1'),
     P(2, 3, r'他量得 $L_0=2.8$ cm，$L_{100}=20.8$ cm。量度一杯水時液柱長 14.5 cm。求水溫。（假設液柱長度隨溫度線性改變）', r'He finds $L_0=2.8$ cm and $L_{100}=20.8$ cm. When measuring a cup of water, the column is 14.5 cm long. Find the water temperature. (Assume the length varies linearly with temperature.)',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('14.5', '2.8', '20.8'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('14.5', '2.8', '20.8'), f1(t)), '1M+1A')],
    **figs(funnel)))
assert abs(t - 65.0) < 1e-6

# SQ13 中：焗爐溫度計指針角度
a0, a100 = 10, 46
k = (a100 - a0) / 100
a220 = a0 + 220 * k
ax = 118
tx = (ax - a0) / k
Q.append(sq(2,
    r'一個焗爐溫度計的指針在 0 °C 時指着刻度盤上 10° 的位置，在 100 °C 時指着 46° 的位置。假設指針轉過的角度與溫度的改變成正比。',
    r'The pointer of an oven thermometer points at 10° on the dial at 0 °C and at 46° at 100 °C. Assume the angle turned by the pointer is proportional to the change in temperature.',
    [P(1, 2, r'溫度每上升 1 °C，指針轉過多少度？', r'Through what angle does the pointer turn for each 1 °C rise in temperature?',
       r'$\dfrac{46-10}{100}=0.36^\circ$ \quad 1A', r'$\dfrac{46-10}{100}=0.36^\circ$ \quad 1A', '1A'),
     P(2, 3, r'焗爐預熱至 220 °C 時，指針指着哪個角度？', r'At what angle does the pointer point when the oven is preheated to 220 °C?',
       r'$10+220\times0.36$ \quad 1M\\ $=%s^\circ$ \quad 1A' % sf(a220, 3), r'$10+220\times0.36$ \quad 1M\\ $=%s^\circ$ \quad 1A' % sf(a220, 3), '1M+1A'),
     P(2, 3, r'指針指着 118° 時，焗爐內的溫度是多少？', r'What is the temperature in the oven when the pointer points at 118°?',
       r'$\theta=\dfrac{118-10}{0.36}$ \quad 1M\\ $=%d$ °C \quad 1A' % round(tx), r'$\theta=\dfrac{118-10}{0.36}$ \quad 1M\\ $=%d$ °C \quad 1A' % round(tx), '1M+1A')]))
assert round(tx) == 300 and abs(a220 - 89.2) < 1e-6

# SQ14 難：忘了減 L0 的錯誤分析
L0, L100, L = 1.6, 17.6, 9.6
tw = L / (L100 - L0) * 100
t = th(L, L0, L100)
off = L0 / (L100 - L0) * 100
Q.append(sq(3,
    r'一支溫度計在冰點及汽點的液柱長度分別為 1.6 cm 及 17.6 cm。量度一杯水時液柱長 9.6 cm。一名學生的計算如下：\\$\theta=\dfrac{9.6}{17.6-1.6}\times100=%s$ °C' % f1(tw),
    r'A thermometer has column lengths of 1.6 cm and 17.6 cm at the ice point and the steam point respectively. When measuring a cup of water, the column is 9.6 cm long. A student calculates as follows:\\$\theta=\dfrac{9.6}{17.6-1.6}\times100=%s$ °C' % f1(tw),
    [P(1, 2, r'指出這計算的錯誤。', r'Point out the mistake in this calculation.',
       r'分子沒有減去 $L_0$（應為 $9.6-1.6$）\quad 1', r'$L_0$ was not subtracted in the numerator (it should be $9.6-1.6$) \quad 1', '1'),
     P(2, 3, r'求水的正確溫度。（假設液柱長度隨溫度線性改變）', r'Find the correct temperature of the water. (Assume the length varies linearly with temperature.)',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('9.6', '1.6', '17.6'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('9.6', '1.6', '17.6'), f1(t)), '1M+1A'),
     P(2, 3, r'證明用這個錯誤方法算出的溫度，每次都比正確值高出同一個數值，並求這個數值。', r'Show that the temperature calculated by this wrong method is always higher than the correct value by the same amount, and find this amount.',
       r'錯誤值 $-$ 正確值 $=\dfrac{L}{L_{100}-L_0}\times100-\dfrac{L-L_0}{L_{100}-L_0}\times100=\dfrac{L_0}{L_{100}-L_0}\times100$，與 $L$ 無關 \quad 1\\ $=\dfrac{1.6}{16.0}\times100=%s$ °C \quad 1A' % f1(off),
       r'Wrong value $-$ correct value $=\dfrac{L}{L_{100}-L_0}\times100-\dfrac{L-L_0}{L_{100}-L_0}\times100=\dfrac{L_0}{L_{100}-L_0}\times100$, independent of $L$ \quad 1\\ $=\dfrac{1.6}{16.0}\times100=%s$ °C \quad 1A' % f1(off), '1+1A')]))
assert abs(t - 50.0) < 1e-6 and abs(off - 10.0) < 1e-6

# SQ15 中：銅線電阻溫度計
R0, R100 = 8.40, 12.04
k = (R100 - R0) / 100
R37 = inv(37.0, R0, R100)
Rx = 9.86
tx = th(Rx, R0, R100)
Q.append(sq(2,
    r'下圖的電阻線圈以銅線製成，它在冰點的電阻為 8.40 $\Omega$，在汽點的電阻為 12.04 $\Omega$。假設電阻隨溫度線性改變。',
    r'The coil in the figure is made of copper wire. Its resistance is 8.40 $\Omega$ at the ice point and 12.04 $\Omega$ at the steam point. Assume the resistance varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，電阻增加多少？', r'By how much does the resistance increase for each 1 °C rise in temperature?',
       r'$\dfrac{12.04-8.40}{100}=0.0364$ $\Omega$ \quad 1A', r'$\dfrac{12.04-8.40}{100}=0.0364$ $\Omega$ \quad 1A', '1A'),
     P(2, 3, r'水溫為 37.0 °C 時，電阻表的讀數是多少？', r'What does the ohmmeter read when the water is at 37.0 °C?',
       r'$R=8.40+37.0\times0.0364$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R37, 3),
       r'$R=8.40+37.0\times0.0364$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R37, 3), '1M+1A'),
     P(2, 3, r'電阻表的讀數為 9.86 $\Omega$ 時，水溫是多少？', r'What is the water temperature when the ohmmeter reads 9.86 $\Omega$?',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('9.86', '8.40', '12.04'), sf(tx, 3)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('9.86', '8.40', '12.04'), sf(tx, 3)), '1M+1A')],
    **figs(coil_meter)))

# SQ16 易：答案以 K 表示及溫度差
L0, L100, La, Lb = 14, 254, 74, 146
ta, tb = th(La, L0, L100), th(Lb, L0, L100)
Q.append(sq(1,
    r'一支溫度計在冰點及汽點的液柱長度分別為 14 mm 及 254 mm。假設液柱長度隨溫度線性改變。',
    r'A thermometer has column lengths of 14 mm and 254 mm at the ice point and the steam point respectively. Assume the length varies linearly with temperature.',
    [P(2, 3, r'液柱長 74 mm 時，溫度是多少 °C？', r'What is the temperature in °C when the column is 74 mm long?',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(74, 14, 254), f1(ta)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(74, 14, 254), f1(ta)), '1M+1A'),
     P(1, 1, r'以開爾文表示 (a) 的溫度。', r'Express the temperature in (a) in kelvins.',
       r'$%s+273=%s$ K \quad 1A' % (f1(ta), sf(ta + 273, 3)), r'$%s+273=%s$ K \quad 1A' % (f1(ta), sf(ta + 273, 3)), '1A'),
     P(2, 3, r'液柱由 74 mm 增至 146 mm。以開爾文表示，溫度上升了多少？', r'The column increases from 74 mm to 146 mm. What is the rise in temperature in kelvins?',
       r'$\Delta\theta=\dfrac{146-74}{2.4}=%s$ °C \quad 1M\\ 溫度差在兩個溫標的數值相同：%s K \quad 1A' % (f1(tb - ta), f1(tb - ta)),
       r'$\Delta\theta=\dfrac{146-74}{2.4}=%s$ °C \quad 1M\\ A temperature difference has the same value on both scales: %s K \quad 1A' % (f1(tb - ta), f1(tb - ta)), '1M+1A')],
    fig_zh=thermos([('冰點', 0.06, '14 mm'), ('汽點', 0.92, '254 mm')]),
    fig_en=thermos([('ice point', 0.06, '14 mm'), ('steam point', 0.92, '254 mm')])))
assert abs(ta - 25.0) < 1e-6 and abs(tb - ta - 30.0) < 1e-6

# SQ17 易：空氣柱
L0, L100, L = 12.5, 17.3, 14.9
t = th(L, L0, L100)
L75 = inv(75, L0, L100)
Q.append(sq(1,
    r'下圖中，一段水銀柱把空氣困在一條一端封閉的幼玻璃管內。在大氣壓強不變下，空氣柱的長度 $L$ 在冰點時為 12.5 cm，在汽點時為 17.3 cm。假設 $L$ 隨溫度線性改變。',
    r'In the figure, a thread of mercury traps air in a narrow glass tube sealed at one end. At constant atmospheric pressure, the length $L$ of the air column is 12.5 cm at the ice point and 17.3 cm at the steam point. Assume $L$ varies linearly with temperature.',
    [P(2, 3, r'把玻璃管放進一盆水中，$L=14.9$ cm。求水溫。', r'The tube is put into a basin of water and $L=14.9$ cm. Find the water temperature.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('14.9', '12.5', '17.3'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('14.9', '12.5', '17.3'), f1(t)), '1M+1A'),
     P(2, 3, r'在 75 °C 時 $L$ 是多少？', r'What is $L$ at 75 °C?',
       r'$L=12.5+0.75\times(17.3-12.5)$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L75),
       r'$L=12.5+0.75\times(17.3-12.5)$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L75), '1M+1A')],
    **figs(aircol, '$L$')))
assert abs(t - 50.0) < 1e-6 and abs(L75 - 16.1) < 1e-6

# SQ18 中：設計刻度
L0, L100, ext = 18, 198, 20
k = (L100 - L0) / 100
Q.append(sq(2,
    r'一支未有刻度的溫度計在冰點及汽點的液柱長度分別為 18 mm 及 198 mm。一名學生要在管上刻上溫度刻度。假設液柱長度隨溫度線性改變。',
    r'An unmarked thermometer has column lengths of 18 mm and 198 mm at the ice point and the steam point respectively. A student wants to mark a temperature scale on the tube. Assume the length varies linearly with temperature.',
    [P(1, 2, r'相鄰兩條 10 °C 刻度線相距多少？', r'How far apart are two adjacent 10 °C scale lines?',
       r'$\dfrac{198-18}{100}\times10=%d$ mm \quad 1A' % round(10 * k), r'$\dfrac{198-18}{100}\times10=%d$ mm \quad 1A' % round(10 * k), '1A'),
     P(2, 3, r'37 °C 的刻度線應在冰點記號上方多遠？', r'How far above the ice-point mark should the 37 °C line be?',
       r'$37\times1.8$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(37 * k), r'$37\times1.8$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(37 * k), '1M+1A'),
     P(2, 3, r'毛細管頂在汽點記號上方 20 mm。這支溫度計最高可量度多少度？', r'The top of the capillary tube is 20 mm above the steam-point mark. What is the highest temperature this thermometer can measure?',
       r'20 mm 相當於 $\dfrac{20}{1.8}=%s$ °C \quad 1M\\ 最高 $100+%s=%s$ °C \quad 1A' % (f1(ext / k), f1(ext / k), sf(100 + ext / k, 3)),
       r'20 mm corresponds to $\dfrac{20}{1.8}=%s$ °C \quad 1M\\ Highest $=100+%s=%s$ °C \quad 1A' % (f1(ext / k), f1(ext / k), sf(100 + ext / k, 3)), '1M+1A')]))

# SQ19 中：與水銀溫度計比較（數據表）
R0, R100 = 50.0, 70.0
tm = [20.0, 50.0, 80.0]
Rs = [53.6, 59.6, 66.2]
tr = [th(R, R0, R100) for R in Rs]
rz = [['水銀溫度計讀數 / °C'] + ['%.1f' % v for v in tm], ['電阻 $R$ / $\\Omega$'] + ['%.1f' % v for v in Rs], ['由 $R$ 求得的溫度 / °C', '', '', '']]
re_ = [['mercury thermometer / °C'] + ['%.1f' % v for v in tm], ['resistance $R$ / $\\Omega$'] + ['%.1f' % v for v in Rs], ['temperature from $R$ / °C', '', '', '']]
Q.append(sq(2,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 50.0 $\Omega$ 及 70.0 $\Omega$。一名學生把它和一支已定標的水銀溫度計一同放進一杯水中，在三個溫度量得以下數據。',
    r'A resistance thermometer has resistances of 50.0 $\Omega$ and 70.0 $\Omega$ at the ice point and the steam point respectively. A student puts it into a cup of water together with a calibrated mercury thermometer and records the following data at three temperatures.',
    [P(3, 3, r'假設電阻隨溫度線性改變，完成表中最後一行。', r'Assuming the resistance varies linearly with temperature, complete the last row of the table.',
       r'$\theta=\dfrac{R-50.0}{20.0}\times100$ \quad 1M\\ %s °C（每兩個正確 1A）\quad 1A+1A' % '、'.join(f1(v) for v in tr),
       r'$\theta=\dfrac{R-50.0}{20.0}\times100$ \quad 1M\\ %s °C (1A for every two correct) \quad 1A+1A' % ', '.join(f1(v) for v in tr), '1M+2A'),
     P(2, 3, r'兩支溫度計在冰點及汽點的讀數都相同，但在中間溫度的讀數不同。解釋原因。', r'The two thermometers agree at the ice point and the steam point, but not at the intermediate temperatures. Explain why.',
       r'兩支溫度計都用比例法定標，假設各自的測溫性質隨溫度線性改變 \quad 1\\ 實際上水銀的膨脹與電阻隨溫度的改變不是以同一方式（不一定都是線性）改變，所以在固定點以外讀數可以不同 \quad 1',
       r'Both are calibrated by the ratio method, assuming each thermometric property varies linearly with temperature \quad 1\\ In fact the expansion of mercury and the resistance do not change with temperature in the same way (not both linear), so readings can differ away from the fixed points \quad 1', '1+1')],
    fig_zh=tab(rz), fig_en=tab(re_)))
assert [f1(v) for v in tr] == ['18.0', '48.0', '81.0']

# SQ20 難：鹽冰混合物
L0, L100, Ls = 10.0, 130.0, 7.4
ts = th(Ls, L0, L100)
t40 = 40.0
L40 = inv(t40, L0, L100)
rd = th(L40, Ls, L100)
Q.append(sq(3,
    r'一支溫度計在冰點及汽點的液柱長度分別為 10.0 mm 及 130.0 mm。一名學生不小心用了加了鹽的冰來定冰點，量得液柱長 7.4 mm。假設液柱長度隨溫度線性改變。',
    r'A thermometer has column lengths of 10.0 mm and 130.0 mm at the ice point and the steam point respectively. A student accidentally uses ice with salt added to fix the ice point and measures a column length of 7.4 mm. Assume the length varies linearly with temperature.',
    [P(1, 2, r'為何加了鹽的冰不適合用來定冰點？', r'Why is ice with salt added unsuitable for fixing the ice point?',
       r'鹽令冰的熔點降至低於 0 °C \quad 1', r'Salt lowers the melting point of ice below 0 °C \quad 1', '1'),
     P(2, 3, r'求加了鹽的冰水混合物的溫度。', r'Find the temperature of the salty ice–water mixture.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('7.4', '10.0', '130.0'), sf(ts, 2)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('7.4', '10.0', '130.0'), sf(ts, 2)), '1M+1A'),
     P(3, 4, r'若學生把 7.4 mm 當作 $L_0$，用這支溫度計量度實際溫度為 40.0 °C 的水，他會得出甚麼溫度？', r'If the student takes 7.4 mm as $L_0$ and uses the thermometer to measure water at an actual temperature of 40.0 °C, what temperature would he obtain?',
       r'40.0 °C 時 $L=10.0+0.40\times120.0=%s$ mm \quad 1M\\ 學生計算：$\dfrac{%s-7.4}{130.0-7.4}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L40), f1(L40), f1(rd)),
       r'At 40.0 °C, $L=10.0+0.40\times120.0=%s$ mm \quad 1M\\ Student’s value: $\dfrac{%s-7.4}{130.0-7.4}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L40), f1(L40), f1(rd)), '1M+1M+1A')]))
assert sf(ts, 2) == '-2.2' and f1(rd) == '41.3'

# SQ21 中：加熱時的數據表
L0, L100 = 6.0, 206.0
tt = [0, 2, 4, 6]
Ls = [46.0, 70.0, 94.0, 118.0]
ths = [th(v, L0, L100) for v in Ls]
rate = (ths[-1] - ths[0]) / 6
rz = [['時間 / min'] + [str(v) for v in tt], ['$L$ / mm'] + ['%.1f' % v for v in Ls], ['溫度 / °C', '', '', '', '']]
re_ = [['time / min'] + [str(v) for v in tt], ['$L$ / mm'] + ['%.1f' % v for v in Ls], ['temperature / °C', '', '', '', '']]
Q.append(sq(2,
    r'一支溫度計在冰點及汽點的液柱長度分別為 6.0 mm 及 206.0 mm。一名學生用它量度一杯被加熱的水，每 2 分鐘記錄液柱長度 $L$，結果如下表。假設液柱長度隨溫度線性改變。',
    r'A thermometer has column lengths of 6.0 mm and 206.0 mm at the ice point and the steam point respectively. A student uses it to measure a cup of water being heated and records the column length $L$ every 2 minutes, as shown in the table. Assume the length varies linearly with temperature.',
    [P(2, 3, r'完成表中最後一行。', r'Complete the last row of the table.',
       r'每 1 °C 增長 2.0 mm，$\theta=\dfrac{L-6.0}{2.0}$ \quad 1M\\ %s °C \quad 1A' % '、'.join(f1(v) for v in ths),
       r'Increase per °C is 2.0 mm, $\theta=\dfrac{L-6.0}{2.0}$ \quad 1M\\ %s °C \quad 1A' % ', '.join(f1(v) for v in ths), '1M+1A'),
     P(2, 3, r'求水溫的平均上升率，單位為 °C min$^{-1}$。', r'Find the average rate of rise of the water temperature in °C min$^{-1}$.',
       r'$\dfrac{%s-%s}{6}$ \quad 1M\\ $=%s$ °C min$^{-1}$ \quad 1A' % (f1(ths[-1]), f1(ths[0]), f1(rate)),
       r'$\dfrac{%s-%s}{6}$ \quad 1M\\ $=%s$ °C min$^{-1}$ \quad 1A' % (f1(ths[-1]), f1(ths[0]), f1(rate)), '1M+1A')],
    fig_zh=tab(rz), fig_en=tab(re_)))
assert abs(rate - 6.0) < 1e-6

# SQ22 易：基本定標計算
L0, L100, L = 1.5, 26.5, 12.0
t = th(L, L0, L100)
L90 = inv(90, L0, L100)
Q.append(sq(1,
    r'一支液體溫度計在冰點時液柱長 1.5 cm，在汽點時液柱長 26.5 cm。假設液柱長度隨溫度線性改變。',
    r'The column of a liquid-in-glass thermometer is 1.5 cm long at the ice point and 26.5 cm long at the steam point. Assume the length varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，液柱增長多少？', r'By how much does the column lengthen for each 1 °C rise?',
       r'$\dfrac{26.5-1.5}{100}=0.25$ cm \quad 1A', r'$\dfrac{26.5-1.5}{100}=0.25$ cm \quad 1A', '1A'),
     P(2, 3, r'液柱長 12.0 cm 時，溫度是多少？', r'What is the temperature when the column is 12.0 cm long?',
       r'$\theta=\dfrac{12.0-1.5}{0.25}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), r'$\theta=\dfrac{12.0-1.5}{0.25}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), '1M+1A'),
     P(2, 3, r'在 90 °C 時液柱有多長？', r'How long is the column at 90 °C?',
       r'$L=1.5+90\times0.25$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L90), r'$L=1.5+90\times0.25$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L90), '1M+1A')]))
assert abs(t - 42.0) < 1e-6 and abs(L90 - 24.0) < 1e-6

# SQ23 難：體溫探頭的解像度
R0, R100 = 100.0, 139.0
k = (R100 - R0) / 100
R35, R42 = inv(35, R0, R100), inv(42, R0, R100)
res = 0.1
Q.append(sq(3,
    r'一個電子體溫計的探頭內有一個鉑電阻，它在冰點及汽點的電阻分別為 100.0 $\Omega$ 及 139.0 $\Omega$。假設電阻隨溫度線性改變。體溫計只需量度 35.0 °C 至 42.0 °C。',
    r'The probe of an electronic clinical thermometer contains a platinum resistor whose resistances at the ice point and the steam point are 100.0 $\Omega$ and 139.0 $\Omega$ respectively. Assume the resistance varies linearly with temperature. The thermometer only needs to measure from 35.0 °C to 42.0 °C.',
    [P(2, 3, r'求探頭在 35.0 °C 及 42.0 °C 時的電阻。', r'Find the resistance of the probe at 35.0 °C and at 42.0 °C.',
       r'$R=100.0+35.0\times0.390=%.2f$ $\Omega$ \quad 1A\\ $R=100.0+42.0\times0.390=%.2f$ $\Omega$ \quad 1A' % (R35, R42),
       r'$R=100.0+35.0\times0.390=%.2f$ $\Omega$ \quad 1A\\ $R=100.0+42.0\times0.390=%.2f$ $\Omega$ \quad 1A' % (R35, R42), '1A+1A'),
     P(1, 2, r'溫度改變 0.1 °C 時，電阻改變多少？', r'By how much does the resistance change for a 0.1 °C change in temperature?',
       r'$0.1\times0.390=0.039$ $\Omega$ \quad 1A', r'$0.1\times0.390=0.039$ $\Omega$ \quad 1A', '1A'),
     P(2, 3, r'體溫計內量度電阻的電路只能分辨 0.1 $\Omega$ 的改變。這支體溫計能否顯示 0.1 °C 的溫度改變？試加以解釋。', r'The circuit in the thermometer can only detect a change of resistance of 0.1 $\Omega$. Can the thermometer show a temperature change of 0.1 °C? Explain.',
       r'0.1 $\Omega$ 相當於 $\dfrac{0.1}{0.390}\approx%s$ °C \quad 1M\\ 大於 0.1 °C，所以不能 \quad 1A' % sf(res / k, 2),
       r'0.1 $\Omega$ corresponds to $\dfrac{0.1}{0.390}\approx%s$ °C \quad 1M\\ This is larger than 0.1 °C, so it cannot \quad 1A' % sf(res / k, 2), '1M+1A')]))
assert '%.2f' % R35 == '113.65' and '%.2f' % R42 == '116.38'

# SQ24 難：量度參考點不一致（圖）
L0, L100, hb, Lb = 12, 172, 8, 104
tw = th(Lb, L0, L100)
t = th(Lb - hb, L0, L100)
Q.append(sq(3,
    r'一名學生量度一支溫度計在冰點及汽點的液柱長度時，都由玻璃泡頂量起，得 $L_0=12$ mm，$L_{100}=172$ mm。其後量度一杯水時，他卻由玻璃泡底量起，量得 104 mm。玻璃泡的高度為 8 mm（見下圖，不按比例）。假設液柱長度隨溫度線性改變。',
    r'When measuring the column lengths of a thermometer at the ice point and the steam point, a student measures from the top of the bulb and obtains $L_0=12$ mm and $L_{100}=172$ mm. Later, when measuring a cup of water, he measures from the bottom of the bulb and obtains 104 mm. The height of the bulb is 8 mm (see the figure, not to scale). Assume the length varies linearly with temperature.',
    [P(1, 2, r'若學生直接用 104 mm 計算，他會得出甚麼溫度？', r'If the student uses 104 mm directly, what temperature would he obtain?',
       r'$%s=%s$ °C \quad 1A' % (fx(104, 12, 172), f1(tw)), r'$%s=%s$ °C \quad 1A' % (fx(104, 12, 172), f1(tw)), '1A'),
     P(2, 3, r'求水的正確溫度。', r'Find the correct temperature of the water.',
       r'由玻璃泡頂量起 $L=104-8=96$ mm \quad 1M\\ $\theta=%s=%s$ °C \quad 1A' % (fx(96, 12, 172), f1(t)),
       r'Measured from the top of the bulb, $L=104-8=96$ mm \quad 1M\\ $\theta=%s=%s$ °C \quad 1A' % (fx(96, 12, 172), f1(t)), '1M+1A'),
     P(1, 2, r'由此說明量度液柱長度時應注意甚麼。', r'Hence state what should be noted when measuring the column length.',
       r'每次都要由同一個參考點量起 \quad 1', r'It must always be measured from the same reference point \quad 1', '1')],
    fig_zh=bulb_dims('zh', '8 mm', '$L$'), fig_en=bulb_dims('en', '8 mm', '$L$')))
assert abs(tw - 57.5) < 1e-6 and abs(t - 52.5) < 1e-6

# SQ25 中：電子溫度感應器（mV）
V0, V100 = 545, 845
k = (V100 - V0) / 100
Vx = 662
tx = (Vx - V0) / k
Vf = V0 + (-18) * k
Q.append(sq(2,
    r'一個電子溫度感應器的輸出電壓在冰點時為 545 mV，在汽點時為 845 mV。假設輸出電壓隨溫度線性改變。',
    r'The output voltage of an electronic temperature sensor is 545 mV at the ice point and 845 mV at the steam point. Assume the output voltage varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，輸出電壓增加多少？', r'By how much does the output voltage increase for each 1 °C rise?',
       r'$\dfrac{845-545}{100}=3.00$ mV \quad 1A', r'$\dfrac{845-545}{100}=3.00$ mV \quad 1A', '1A'),
     P(2, 3, r'輸出電壓為 662 mV 時，溫度是多少？', r'What is the temperature when the output voltage is 662 mV?',
       r'$\theta=\dfrac{662-545}{3.00}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(tx), r'$\theta=\dfrac{662-545}{3.00}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(tx), '1M+1A'),
     P(2, 3, r'把感應器放進 $-18$ °C 的冷凍庫，輸出電壓是多少？', r'What is the output voltage when the sensor is put into a freezer at $-18$ °C?',
       r'$V=545+(-18)(3.00)$ \quad 1M\\ $=%d$ mV \quad 1A' % round(Vf), r'$V=545+(-18)(3.00)$ \quad 1M\\ $=%d$ mV \quad 1A' % round(Vf), '1M+1A')]))
assert abs(tx - 39.0) < 1e-6 and round(Vf) == 491

# SQ26 中：電阻讀數在冰中逐漸穩定
tt = [0, 1, 2, 3, 4, 5]
Rs = [112.6, 104.8, 101.3, 100.4, 100.4, 100.4]
R0, R100, R = 100.4, 139.2, 127.56
t = th(R, R0, R100)
tw = th(R, 101.3, R100)
rz = [['時間 / min'] + [str(v) for v in tt], ['$R$ / $\\Omega$'] + ['%.1f' % v for v in Rs]]
re_ = [['time / min'] + [str(v) for v in tt], ['$R$ / $\\Omega$'] + ['%.1f' % v for v in Rs]]
Q.append(sq(2,
    r'一名學生把一個原本在室溫的電阻溫度計放進熔化中的純冰內，每分鐘記錄電阻 $R$，結果如下表。溫度計在汽點的電阻為 139.2 $\Omega$。假設電阻隨溫度線性改變。',
    r'A student puts a resistance thermometer, initially at room temperature, into pure melting ice and records its resistance $R$ every minute, as shown in the table. The resistance at the steam point is 139.2 $\Omega$. Assume the resistance varies linearly with temperature.',
    [P(1, 2, r'溫度計在冰點的電阻 $R_0$ 是多少？', r'What is the resistance $R_0$ of the thermometer at the ice point?',
       r'$R_0=100.4$ $\Omega$（讀數已穩定）\quad 1A', r'$R_0=100.4$ $\Omega$ (reading has become steady) \quad 1A', '1A'),
     P(2, 3, r'把溫度計放進熱水中，電阻為 127.56 $\Omega$。求熱水的溫度。', r'When the thermometer is put into hot water, its resistance is 127.56 $\Omega$. Find the temperature of the hot water.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('127.56', '100.4', '139.2'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('127.56', '100.4', '139.2'), f1(t)), '1M+1A'),
     P(2, 3, r'另一名學生在第 2 分鐘便把 101.3 $\Omega$ 記作 $R_0$。他在 (b) 中會得出甚麼溫度？解釋為何讀數偏低。', r'Another student records 101.3 $\Omega$ at the 2nd minute as $R_0$. What temperature would he obtain in (b)? Explain why it is too low.',
       r'$\dfrac{127.56-101.3}{139.2-101.3}\times100=%s$ °C \quad 1A\\ $R_0$ 偏大，分子減得較多（而分母減少的比例較小），所以結果偏低 \quad 1' % f1(tw),
       r'$\dfrac{127.56-101.3}{139.2-101.3}\times100=%s$ °C \quad 1A\\ $R_0$ is too large, so more is subtracted from the numerator (proportionally more than from the denominator), giving a lower result \quad 1' % f1(tw), '1A+1')],
    fig_zh=tab(rz), fig_en=tab(re_)))
assert abs(t - 70.0) < 1e-6 and tw < t

# SQ27 難：由兩點求量程
t1, L1, t2, L2, Ltop = 20.0, 46.0, 50.0, 82.0, 250.0
k = (L2 - L1) / (t2 - t1)
L0 = L1 - k * t1
tmax = (Ltop - L0) / k
tmin = (0 - L0) / k
Q.append(sq(3,
    r'一支溫度計的毛細管頂在玻璃泡頂上方 250 mm。用準確的溫度計作參考，量得它在 20.0 °C 時液柱長 46.0 mm，在 50.0 °C 時液柱長 82.0 mm（由玻璃泡頂量起）。假設液柱長度隨溫度線性改變。',
    r'The top of the capillary tube of a thermometer is 250 mm above the top of the bulb. Using an accurate thermometer as a reference, its column is found to be 46.0 mm long at 20.0 °C and 82.0 mm long at 50.0 °C (measured from the top of the bulb). Assume the length varies linearly with temperature.',
    [P(1, 2, r'溫度每上升 1 °C，液柱增長多少？', r'By how much does the column lengthen for each 1 °C rise?',
       r'$\dfrac{82.0-46.0}{50.0-20.0}=%s$ mm \quad 1A' % sf(k, 2), r'$\dfrac{82.0-46.0}{50.0-20.0}=%s$ mm \quad 1A' % sf(k, 2), '1A'),
     P(1, 2, r'求冰點時的液柱長度 $L_0$。', r'Find the column length $L_0$ at the ice point.',
       r'$L_0=46.0-20.0\times1.2=%s$ mm \quad 1A' % f1(L0), r'$L_0=46.0-20.0\times1.2=%s$ mm \quad 1A' % f1(L0), '1A'),
     P(2, 3, r'這支溫度計最高可量度多少度？', r'What is the highest temperature this thermometer can measure?',
       r'$\theta=\dfrac{250-%s}{1.2}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L0), sf(tmax, 3)),
       r'$\theta=\dfrac{250-%s}{1.2}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L0), sf(tmax, 3)), '1M+1A'),
     P(2, 3, r'溫度降至多少時，液柱會縮回玻璃泡頂（$L=0$）？', r'At what temperature would the column shrink back to the top of the bulb ($L=0$)?',
       r'$\theta=\dfrac{0-%s}{1.2}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L0), sf(tmin, 3)),
       r'$\theta=\dfrac{0-%s}{1.2}$ \quad 1M\\ $=%s$ °C \quad 1A' % (f1(L0), sf(tmin, 3)), '1M+1A')],
    fig_zh=tab([['參考溫度 / °C', '20.0', '50.0'], ['液柱長度 / mm', '46.0', '82.0']]),
    fig_en=tab([['reference temperature / °C', '20.0', '50.0'], ['column length / mm', '46.0', '82.0']])))
assert abs(L0 - 22.0) < 1e-6 and abs(tmax - 190.0) < 1e-6

# SQ28 易：雙金屬片自由端沿毫米尺移動
x0, x100, x = 4.0, 34.0, 22.0
t = th(x, x0, x100)
x45 = inv(45, x0, x100)
Q.append(sq(1,
    r'一條雙金屬片的一端被夾緊，溫度上升時另一端沿一把毫米尺移動。在冰點時自由端位於 4.0 mm 的刻度，在汽點時位於 34.0 mm 的刻度。假設自由端的位置隨溫度線性改變。',
    r'A bimetallic strip is clamped at one end; as the temperature rises, the other end moves along a millimetre scale. The free end is at the 4.0 mm mark at the ice point and at the 34.0 mm mark at the steam point. Assume the position of the free end varies linearly with temperature.',
    [P(2, 3, r'自由端位於 22.0 mm 的刻度時，溫度是多少？', r'What is the temperature when the free end is at the 22.0 mm mark?',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('22.0', '4.0', '34.0'), f1(t)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('22.0', '4.0', '34.0'), f1(t)), '1M+1A'),
     P(2, 3, r'在 45 °C 時自由端位於哪個刻度？', r'At which mark is the free end at 45 °C?',
       r'$4.0+0.45\times(34.0-4.0)$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(x45), r'$4.0+0.45\times(34.0-4.0)$ \quad 1M\\ $=%s$ mm \quad 1A' % f1(x45), '1M+1A')]))
assert abs(t - 60.0) < 1e-6 and abs(x45 - 17.5) < 1e-6

# SQ29 中：冰箱及焗爐（負溫度及外推）
R0, R100, Rf, Ro = 25.0, 34.5, 23.1, 48.75
tf, to = th(Rf, R0, R100), th(Ro, R0, R100)
Q.append(sq(2,
    r'一個電阻溫度計在冰點及汽點的電阻分別為 25.0 $\Omega$ 及 34.5 $\Omega$。',
    r'A resistance thermometer has resistances of 25.0 $\Omega$ and 34.5 $\Omega$ at the ice point and the steam point respectively.',
    [P(2, 3, r'把它放進冰箱的冷凍格內，電阻為 23.1 $\Omega$。求冷凍格內的溫度。', r'When it is put into the freezer compartment of a refrigerator, its resistance is 23.1 $\Omega$. Find the temperature inside.',
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('23.1', '25.0', '34.5'), f1(tf)),
       r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('23.1', '25.0', '34.5'), f1(tf)), '1M+1A'),
     P(2, 3, r'把它放進焗爐內，電阻為 48.75 $\Omega$。求焗爐內的溫度。', r'When it is put into an oven, its resistance is 48.75 $\Omega$. Find the temperature in the oven.',
       r'$\theta=%s$ \quad 1M\\ $=%d$ °C \quad 1A' % (fx('48.75', '25.0', '34.5'), round(to)),
       r'$\theta=%s$ \quad 1M\\ $=%d$ °C \quad 1A' % (fx('48.75', '25.0', '34.5'), round(to)), '1M+1A'),
     P(1, 2, r'寫出 (a) 和 (b) 的計算所作的一個假設。', r'State one assumption made in the calculations in (a) and (b).',
       r'電阻隨溫度線性改變，即使在 0 °C 以下及 100 °C 以上亦然 \quad 1', r'The resistance varies linearly with temperature, even below 0 °C and above 100 °C \quad 1', '1')],
    fig_zh=tab([['', '冰點', '汽點', '冷凍格', '焗爐'], ['電阻 / $\\Omega$', '25.0', '34.5', '23.1', '48.75']]),
    fig_en=tab([['', 'ice point', 'steam point', 'freezer', 'oven'], ['resistance / $\\Omega$', '25.0', '34.5', '23.1', '48.75']])))
assert abs(tf + 20.0) < 1e-6 and round(to) == 250

# SQ30 難：讀數偏差的溫度計
a0, a100 = 3.0, 98.0
k = (a100 - a0) / 100
r1 = 41.0
t1 = th(r1, a0, a100)
r80 = a0 + 80 * k
t_err1 = (a0 - 2.0) / (1 - k)
Q.append(sq(3,
    r'一支刻度均勻但不準確的溫度計，在熔化中的純冰中讀數為 3.0 °C，在標準大氣壓下沸水上方的蒸汽中讀數為 98.0 °C。',
    r'A thermometer with a uniform scale is inaccurate. It reads 3.0 °C in pure melting ice and 98.0 °C in the steam above water boiling at standard atmospheric pressure.',
    [P(2, 3, r'讀數為 41.0 °C 時，實際溫度是多少？', r'What is the actual temperature when it reads 41.0 °C?',
       r'$\theta=\dfrac{41.0-3.0}{98.0-3.0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t1),
       r'$\theta=\dfrac{41.0-3.0}{98.0-3.0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t1), '1M+1A'),
     P(2, 3, r'實際溫度為 80.0 °C 時，讀數是多少？', r'What does it read when the actual temperature is 80.0 °C?',
       r'讀數 $=3.0+80.0\times0.95$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(r80),
       r'Reading $=3.0+80.0\times0.95$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(r80), '1M+1A'),
     P(3, 4, r'在甚麼實際溫度時，讀數比實際溫度高出 2.0 °C？', r'At what actual temperature is the reading 2.0 °C higher than the actual temperature?',
       r'讀數 $-\theta=(3.0+0.95\theta)-\theta=3.0-0.05\theta$ \quad 1M\\ $3.0-0.05\theta=2.0$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % f1(t_err1),
       r'Reading $-\theta=(3.0+0.95\theta)-\theta=3.0-0.05\theta$ \quad 1M\\ $3.0-0.05\theta=2.0$ \quad 1M\\ $\theta=%s$ °C \quad 1A' % f1(t_err1), '1M+1M+1A')]))
assert abs(t1 - 40.0) < 1e-6 and abs(r80 - 79.0) < 1e-6 and abs(t_err1 - 20.0) < 1e-6

# =====================================================================
# S 短計算（20 題）
# =====================================================================
def S2(diff, zh, en, steps_zh, steps_en, marks=2, lines=3, **kw):
    Q.append(s(diff, marks, lines, zh, en, steps_zh, steps_en, **kw))


# S1 易：mm 求溫度
L0, L100, L = 35, 215, 89
t = th(L, L0, L100)
S2(1, r'一支溫度計在冰點及汽點的液柱長度分別為 35 mm 及 215 mm。量度一杯水時液柱長 89 mm。假設液柱長度隨溫度線性改變，求水溫。',
   r'A thermometer has column lengths of 35 mm and 215 mm at the ice point and the steam point respectively. When measuring a cup of water, the column is 89 mm long. Assuming the length varies linearly with temperature, find the water temperature.',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(89, 35, 215), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(89, 35, 215), f1(t)))
assert abs(t - 30.0) < 1e-6

# S2 易：Ω 求溫度
R0, R100, R = 150.0, 207.0, 184.2
t = th(R, R0, R100)
S2(1, r'一個電阻溫度計在冰點及汽點的電阻分別為 150.0 $\Omega$ 及 207.0 $\Omega$。量度一個暖水袋時電阻為 184.2 $\Omega$。假設電阻隨溫度線性改變，求暖水袋的溫度。',
   r'A resistance thermometer has resistances of 150.0 $\Omega$ and 207.0 $\Omega$ at the ice point and the steam point respectively. When measuring a hot-water bottle, its resistance is 184.2 $\Omega$. Assuming the resistance varies linearly with temperature, find the temperature of the hot-water bottle.',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('184.2', '150.0', '207.0'), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('184.2', '150.0', '207.0'), f1(t)))
assert abs(t - 60.0) < 1e-6

# S3 易：cm 反求長度
L0, L100, tt = 2.2, 18.2, 15
L = inv(tt, L0, L100)
S2(1, r'一支液體溫度計在冰點及汽點的液柱長度分別為 2.2 cm 及 18.2 cm。假設液柱長度隨溫度線性改變，求在 15 °C 時的液柱長度。',
   r'A liquid-in-glass thermometer has column lengths of 2.2 cm and 18.2 cm at the ice point and the steam point respectively. Assuming the length varies linearly with temperature, find the column length at 15 °C.',
   r'$L=2.2+\dfrac{15}{100}(18.2-2.2)$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L), r'$L=2.2+\dfrac{15}{100}(18.2-2.2)$ \quad 1M\\ $=%s$ cm \quad 1A' % f1(L))
assert abs(L - 4.6) < 1e-6

# S4 易：Ω 反求電阻
R0, R100, tt = 18.0, 25.2, 85
R = inv(tt, R0, R100)
S2(1, r'一個電阻溫度計在冰點及汽點的電阻分別為 18.0 $\Omega$ 及 25.2 $\Omega$。假設電阻隨溫度線性改變，求在 85 °C 時的電阻。',
   r'A resistance thermometer has resistances of 18.0 $\Omega$ and 25.2 $\Omega$ at the ice point and the steam point respectively. Assuming the resistance varies linearly with temperature, find its resistance at 85 °C.',
   r'$R=18.0+0.85\times(25.2-18.0)$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R, 3), r'$R=18.0+0.85\times(25.2-18.0)$ \quad 1M\\ $=%s$ $\Omega$ \quad 1A' % sf(R, 3))

# S5 中：負溫度
L0, L100, L = 40, 200, 28
t = th(L, L0, L100)
S2(2, r'一支酒精溫度計在冰點及汽點的液柱長度分別為 40 mm 及 200 mm。在一個寒冷的晚上放在戶外，液柱長 28 mm。假設液柱長度隨溫度線性改變，求戶外的氣溫。',
   r'An alcohol thermometer has column lengths of 40 mm and 200 mm at the ice point and the steam point respectively. When it is left outdoors on a cold night, the column is 28 mm long. Assuming the length varies linearly with temperature, find the outdoor air temperature.',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(28, 40, 200), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx(28, 40, 200), f1(t)))
assert abs(t + 7.5) < 1e-6

# S6 中：高於 100 °C
R0, R100, R = 40.0, 55.6, 79.0
t = th(R, R0, R100)
S2(2, r'一個電阻溫度計在冰點及汽點的電阻分別為 40.0 $\Omega$ 及 55.6 $\Omega$。把它放進炸油中，電阻為 79.0 $\Omega$。假設電阻隨溫度線性改變，求炸油的溫度。',
   r'A resistance thermometer has resistances of 40.0 $\Omega$ and 55.6 $\Omega$ at the ice point and the steam point respectively. When it is put into frying oil, its resistance is 79.0 $\Omega$. Assuming the resistance varies linearly with temperature, find the temperature of the oil.',
   r'$\theta=%s$ \quad 1M\\ $=%d$ °C \quad 1A' % (fx('79.0', '40.0', '55.6'), round(t)), r'$\theta=%s$ \quad 1M\\ $=%d$ °C \quad 1A' % (fx('79.0', '40.0', '55.6'), round(t)))
assert round(t) == 250

# S7 中：熱敏電阻
R0, R100, R = 9.60, 2.40, 7.44
t = th(R, R0, R100)
S2(2, r'一個熱敏電阻在冰點的電阻為 9.60 k$\Omega$，在汽點的電阻為 2.40 k$\Omega$。假設電阻隨溫度線性改變，當電阻為 7.44 k$\Omega$ 時，溫度是多少？',
   r'A thermistor has a resistance of 9.60 k$\Omega$ at the ice point and 2.40 k$\Omega$ at the steam point. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 7.44 k$\Omega$?',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('7.44', '9.60', '2.40'), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('7.44', '9.60', '2.40'), f1(t)))
assert abs(t - 30.0) < 1e-6

# S8 易：每 1 °C 的增長
L0, L100 = 5.0, 22.0
k = (L100 - L0) / 100
S2(1, r'一支溫度計在冰點時液柱長 5.0 cm，在汽點時液柱長 22.0 cm。假設液柱長度隨溫度線性改變，溫度每上升 1 °C，液柱增長多少 mm？',
   r'The column of a thermometer is 5.0 cm long at the ice point and 22.0 cm long at the steam point. Assuming the length varies linearly with temperature, by how many mm does the column lengthen for each 1 °C rise?',
   r'$\dfrac{22.0-5.0}{100}=0.17$ cm \quad 1M\\ $=%s$ mm \quad 1A' % sf(k * 10, 2), r'$\dfrac{22.0-5.0}{100}=0.17$ cm \quad 1M\\ $=%s$ mm \quad 1A' % sf(k * 10, 2))

# S9 易：以 K 表示
p0, p100, p = 80.0, 109.2, 89.5
t = th(p, p0, p100)
S2(1, r'一個定容氣體溫度計內氣體的壓強在冰點及汽點分別為 80.0 kPa 及 109.2 kPa。量度室溫時壓強為 89.5 kPa。假設壓強隨溫度線性改變，以開爾文表示室溫。',
   r'In a constant-volume gas thermometer, the gas pressure is 80.0 kPa at the ice point and 109.2 kPa at the steam point. When measuring room temperature, the pressure is 89.5 kPa. Assuming the pressure varies linearly with temperature, express the room temperature in kelvins.',
   r'$\theta=%s=%s$ °C \quad 1M\\ $T=%s+273=%s$ K \quad 1A' % (fx('89.5', '80.0', '109.2'), sf(t, 3), sf(t, 3), sf(t + 273, 3)),
   r'$\theta=%s=%s$ °C \quad 1M\\ $T=%s+273=%s$ K \quad 1A' % (fx('89.5', '80.0', '109.2'), sf(t, 3), sf(t, 3), sf(t + 273, 3)))

# S10 中：求 L100
L0, tt, L = 3.0, 25.0, 7.5
L100 = L0 + (L - L0) * 100 / tt
S2(2, r'一支溫度計在冰點時液柱長 3.0 cm，在 25.0 °C 時液柱長 7.5 cm。假設液柱長度隨溫度線性改變，求汽點時的液柱長度。',
   r'The column of a thermometer is 3.0 cm long at the ice point and 7.5 cm long at 25.0 °C. Assuming the length varies linearly with temperature, find the column length at the steam point.',
   r'每 1 °C 增長 $\dfrac{7.5-3.0}{25.0}=0.18$ cm \quad 1M\\ $L_{100}=3.0+100\times0.18=%s$ cm \quad 1A' % f1(L100),
   r'Increase per °C $=\dfrac{7.5-3.0}{25.0}=0.18$ cm \quad 1M\\ $L_{100}=3.0+100\times0.18=%s$ cm \quad 1A' % f1(L100))
assert abs(L100 - 21.0) < 1e-6

# S11 難：求 L0
L100, tt, L = 210, 70, 150
L0 = (L - tt / 100 * L100) / (1 - tt / 100)
S2(3, r'一支溫度計在汽點時液柱長 210 mm，在 70 °C 時液柱長 150 mm。假設液柱長度隨溫度線性改變，求冰點時的液柱長度。',
   r'The column of a thermometer is 210 mm long at the steam point and 150 mm long at 70 °C. Assuming the length varies linearly with temperature, find the column length at the ice point.',
   r'由 70 °C 至 100 °C 增長 $210-150=60$ mm，即每 1 °C 增長 $\dfrac{60}{30}=2.0$ mm \quad 1M\\ $L_0=150-70\times2.0$ \quad 1M\\ $=%d$ mm \quad 1A' % round(L0),
   r'From 70 °C to 100 °C the column grows by $210-150=60$ mm, i.e. $\dfrac{60}{30}=2.0$ mm per °C \quad 1M\\ $L_0=150-70\times2.0$ \quad 1M\\ $=%d$ mm \quad 1A' % round(L0), marks=3, lines=4)
assert round(L0) == 10

# S12 中：氣體壓強反求
p0, p100, tt = 90.0, 122.4, 45.0
p = inv(tt, p0, p100)
S2(2, r'一個定容氣體溫度計內氣體的壓強在冰點及汽點分別為 90.0 kPa 及 122.4 kPa。假設壓強隨溫度線性改變，求在 45.0 °C 時的氣體壓強。',
   r'In a constant-volume gas thermometer, the gas pressure is 90.0 kPa at the ice point and 122.4 kPa at the steam point. Assuming the pressure varies linearly with temperature, find the gas pressure at 45.0 °C.',
   r'$p=90.0+0.450\times(122.4-90.0)$ \quad 1M\\ $=%s$ kPa \quad 1A' % sf(p, 4), r'$p=90.0+0.450\times(122.4-90.0)$ \quad 1M\\ $=%s$ kPa \quad 1A' % sf(p, 4))

# S13 易：熱電偶
e100, e = 3.95, 1.58
t = e / e100 * 100
S2(1, r'一個熱電偶的電動勢在冰點時為 0，在汽點時為 3.95 mV。假設電動勢隨溫度線性改變，當電動勢為 1.58 mV 時，溫度是多少？',
   r'The e.m.f. of a thermocouple is zero at the ice point and 3.95 mV at the steam point. Assuming the e.m.f. varies linearly with temperature, what is the temperature when the e.m.f. is 1.58 mV?',
   r'$\theta=\dfrac{1.58-0}{3.95-0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), r'$\theta=\dfrac{1.58-0}{3.95-0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t))
assert abs(t - 40.0) < 1e-6

# S14 難：不準確的溫度計
a0, a100, rd = -2.0, 103.0, 61.0
t = th(rd, a0, a100)
S2(3, r'一支刻度均勻但不準確的溫度計，在冰點時讀數為 $-2.0$ °C，在汽點時讀數為 103.0 °C。這支溫度計的讀數為 61.0 °C 時，實際溫度是多少？',
   r'A thermometer with a uniform scale is inaccurate. It reads $-2.0$ °C at the ice point and 103.0 °C at the steam point. What is the actual temperature when it reads 61.0 °C?',
   r'實際 100 °C 對應讀數相差 $103.0-(-2.0)=105.0$ \quad 1M\\ $\theta=\dfrac{61.0-(-2.0)}{105.0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t),
   r'An actual range of 100 °C corresponds to a reading range of $103.0-(-2.0)=105.0$ \quad 1M\\ $\theta=\dfrac{61.0-(-2.0)}{105.0}\times100$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), marks=3, lines=4)
assert abs(t - 60.0) < 1e-6

# S15 中：兩個溫度之間的長度變化
L0, L100, ta, tb = 6.0, 21.0, 22.0, 78.0
dL = (tb - ta) * (L100 - L0) / 100
S2(2, r'一支溫度計在冰點及汽點的液柱長度分別為 6.0 cm 及 21.0 cm。一杯水由 78.0 °C 冷卻至 22.0 °C，液柱縮短多少？（假設液柱長度隨溫度線性改變）',
   r'A thermometer has column lengths of 6.0 cm and 21.0 cm at the ice point and the steam point respectively. A cup of water cools from 78.0 °C to 22.0 °C. By how much does the column shorten? (Assume the length varies linearly with temperature.)',
   r'每 1 °C 改變 $\dfrac{21.0-6.0}{100}=0.15$ cm \quad 1M\\ 縮短 $(78.0-22.0)\times0.15=%s$ cm \quad 1A' % sf(dL, 3),
   r'Change per °C $=\dfrac{21.0-6.0}{100}=0.15$ cm \quad 1M\\ Shortening $=(78.0-22.0)\times0.15=%s$ cm \quad 1A' % sf(dL, 3))
assert abs(dL - 8.4) < 1e-6

# S16 中：自訂溫標
y0, y100, c = -10, 140, 64
yv = inv(c, y0, y100)
S2(2, r'某「Y 溫標」把冰點定為 $-10$ °Y，汽點定為 140 °Y，兩點之間均勻分格。把 64 °C 轉換為 Y 溫標的讀數。',
   r'A "Y scale" defines the ice point as $-10$ °Y and the steam point as 140 °Y, with uniform divisions between them. Convert 64 °C to a reading on the Y scale.',
   r'1 °C 相當於 $\dfrac{140-(-10)}{100}=1.5$ °Y \quad 1M\\ $-10+64\times1.5=%d$ °Y \quad 1A' % round(yv),
   r'1 °C corresponds to $\dfrac{140-(-10)}{100}=1.5$ °Y \quad 1M\\ $-10+64\times1.5=%d$ °Y \quad 1A' % round(yv))
assert round(yv) == 86

# S17 難：兩個非固定點
t1, R1, t2, R2, R = 10.0, 21.2, 40.0, 23.6, 27.2
k = (R2 - R1) / (t2 - t1)
t = t1 + (R - R1) / k
S2(3, r'一個電阻溫度計在 10.0 °C 時電阻為 21.2 $\Omega$，在 40.0 °C 時電阻為 23.6 $\Omega$。假設電阻隨溫度線性改變，當電阻為 27.2 $\Omega$ 時，溫度是多少？',
   r'A resistance thermometer has a resistance of 21.2 $\Omega$ at 10.0 °C and 23.6 $\Omega$ at 40.0 °C. Assuming the resistance varies linearly with temperature, what is the temperature when the resistance is 27.2 $\Omega$?',
   r'每 1 °C 增加 $\dfrac{23.6-21.2}{30.0}=0.080$ $\Omega$ \quad 1M\\ $\theta=10.0+\dfrac{27.2-21.2}{0.080}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t),
   r'Increase per °C $=\dfrac{23.6-21.2}{30.0}=0.080$ $\Omega$ \quad 1M\\ $\theta=10.0+\dfrac{27.2-21.2}{0.080}$ \quad 1M\\ $=%s$ °C \quad 1A' % f1(t), marks=3, lines=4)
assert abs(t - 85.0) < 1e-6

# S18 易：空氣柱
L0, L100, L = 20.0, 27.4, 25.18
t = th(L, L0, L100)
S2(1, r'一條幼玻璃管內被水銀柱困住的空氣柱，在大氣壓強不變下，長度在冰點時為 20.0 cm，在汽點時為 27.4 cm。當空氣柱長 25.18 cm 時，溫度是多少？（假設長度隨溫度線性改變）',
   r'At constant atmospheric pressure, an air column trapped by a mercury thread in a narrow glass tube is 20.0 cm long at the ice point and 27.4 cm long at the steam point. What is the temperature when the air column is 25.18 cm long? (Assume the length varies linearly with temperature.)',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('25.18', '20.0', '27.4'), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('25.18', '20.0', '27.4'), f1(t)))
assert abs(t - 70.0) < 1e-6

# S19 中：感應器電壓求溫度
V0, V100, V = 0.320, 0.820, 0.4325
t = th(V, V0, V100)
S2(2, r'一個溫度感應器的輸出電壓在冰點時為 0.320 V，在汽點時為 0.820 V。假設輸出電壓隨溫度線性改變，當輸出電壓為 0.4325 V 時，溫度是多少？',
   r'The output voltage of a temperature sensor is 0.320 V at the ice point and 0.820 V at the steam point. Assuming the output voltage varies linearly with temperature, what is the temperature when the output voltage is 0.4325 V?',
   r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('0.4325', '0.320', '0.820'), f1(t)), r'$\theta=%s$ \quad 1M\\ $=%s$ °C \quad 1A' % (fx('0.4325', '0.320', '0.820'), f1(t)))
assert abs(t - 22.5) < 1e-6

# S20 中：0.5 °C 刻度間距
d = 150
sp = d / 100 * 0.5
S2(2, r'一支溫度計的冰點記號與汽點記號相距 150 mm。若在兩個記號之間每隔 0.5 °C 刻一條刻度線，相鄰兩條刻度線相距多少？兩個記號之間共有多少條刻度線（不計兩個記號）？',
   r'On a thermometer, the ice-point mark and the steam-point mark are 150 mm apart. If a scale line is marked every 0.5 °C between them, how far apart are two adjacent lines? How many lines are there between the two marks (not counting the two marks)?',
   r'$\dfrac{150}{100}\times0.5=%s$ mm \quad 1A\\ $\dfrac{100}{0.5}-1=199$ 條 \quad 1A' % sf(sp, 2),
   r'$\dfrac{150}{100}\times0.5=%s$ mm \quad 1A\\ $\dfrac{100}{0.5}-1=199$ lines \quad 1A' % sf(sp, 2))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    n = {'MC': 0, 'SQ': 0, 'S': 0}
    dd = {1: 0, 2: 0, 3: 0}
    ans = {}
    for q in Q:
        n[q['kind']] += 1
        dd[q['diff']] += 1
        assert q['topic'] == T
        if q['kind'] == 'MC':
            ans[q['answer']] = ans.get(q['answer'], 0) + 1
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8, m
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    assert n == {'MC': 50, 'SQ': 30, 'S': 20}, n
    assert dd == {1: 30, 2: 50, 3: 20}, dd
    assert all(10 <= v <= 15 for v in ans.values()), ans
    return n, dd, ans


_selfcheck()
