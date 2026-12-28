# C7 新題 批次 C7-b3：示波器讀數（cro）、音調、響度與音品（char）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'cro': {'zh': '示波器讀數', 'en': 'Reading a CRO'},
          'char': {'zh': '音調、響度與音品', 'en': 'Pitch, loudness and quality'}}
T = 'cro'
V_AIR = 340.0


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


def g(x, n=3):
    """有效數字，但整數值不加小數（例如 500、2.5）。"""
    if abs(x - round(x)) < 1e-9 and abs(x) >= 1:
        return '%d' % round(x)
    return sf(x, n)


def hzm(x, n=3):
    """頻率（用於數式內，不加 $）。"""
    s = g(x, n)
    if '.' not in s and len(s) > 4:
        s = s[:-3] + r'\,' + s[-3:]
    return s


def hz(x, n=3):
    """頻率：大於等於 10000 時加千位空格。"""
    s = g(x, n)
    if '.' not in s and len(s) > 4:
        s = s[:-3] + r'\,' + s[-3:]
        return '$' + s + '$'
    return s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {'zh': {'tb': '時基：%s', 'yg': 'Y 增益：%s', 'orig': '原來的波形', 'off': '（時基關掉）'},
       'en': {'tb': 'time base: %s', 'yg': 'Y-gain: %s', 'orig': 'original trace', 'off': '(time base off)'}}


def _norm(fn):
    m = max(abs(fn(2 * math.pi * i / 2000)) for i in range(2000))
    return lambda t: fn(t) / m


_C1 = _norm(lambda t: math.sin(t) + 0.45 * math.sin(2 * t) + 0.25 * math.sin(3 * t))
_C2 = _norm(lambda t: math.sin(t) + 0.4 * math.sin(3 * t + 0.6))
SHAPE = {'sin': math.sin,
         'tri': lambda t: 2 / math.pi * math.asin(math.sin(t)),
         'saw': lambda t: 2 * ((t / (2 * math.pi) + 0.5) % 1) - 1,
         'c1': _C1, 'c2': _C2}


def W(kind='sin', per=4.0, amp=2.0, st='thick', xa=0.0, xb=None, tau=None, per2=None, pulses=None, ph=0.0):
    return dict(kind=kind, per=per, amp=amp, st=st, xa=xa, xb=xb, tau=tau, per2=per2, pulses=pulses, ph=ph)


def _pts(w, nx):
    xa = w['xa']
    xb = nx if w['xb'] is None else w['xb']
    per, amp = w['per'], w['amp']
    if w['kind'] == 'sq':
        pts, half = [], per / 2
        k = 0
        x = xa
        while x < xb - 1e-9:
            y = amp if k % 2 == 0 else -amp
            x2 = min(x + half, xb)
            pts += [(x, y), (x2, y)]
            if x2 < xb - 1e-9:
                pts.append((x2, -y))
            x, k = x2, k + 1
        return [(xa, 0)] + pts
    if w['kind'] == 'pulse':
        pts = [(xa, 0)]
        for p in w['pulses']:
            pts += [(p - 0.05, 0)]
            for i in range(31):
                t = i / 30 * 0.9
                pts.append((p + t, amp * math.exp(-t / 0.3) * math.sin(2 * math.pi * t / 0.3)))
            pts.append((p + 0.95, 0))
        pts.append((xb, 0))
        return pts
    out, n = [], max(int((xb - xa) / 0.03), 10)
    for i in range(n + 1):
        x = xa + (xb - xa) * i / n
        if w['kind'] == 'chirp':
            p0, p1 = per, w['per2']
            k = (p1 - p0) / (xb - xa)
            ph = 2 * math.pi / k * math.log((p0 + k * (x - xa)) / p0)
            y = amp * math.sin(ph)
        else:
            y = amp * SHAPE[w['kind']](2 * math.pi * (x - xa) / per + w['ph'])
            if w['tau']:
                y *= math.exp(-(x - xa) / w['tau'])
        out.append((x, y))
    return out


def screen(L, waves, tb=None, yg=None, s=0.42, nx=10, ny=8, ox=0.0, oy=0.0, name=None, off=False):
    """示波器屏幕（正方形格）。waves：W(...) 的 list；oy 為屏幕底邊。"""
    W_, H_ = nx * s, ny * s
    b = ''
    for i in range(1, nx):
        b += r'\draw[gray!45,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ox + i * s, oy, ox + i * s, oy + H_)
    for j in range(1, ny):
        b += r'\draw[gray!45,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ox, oy + j * s, ox + W_, oy + j * s)
    b += r'\draw[gray!80,line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        ox, oy + H_ / 2, ox + W_, oy + H_ / 2, ox + W_ / 2, oy, ox + W_ / 2, oy + H_)
    for i in range(nx * 5 + 1):
        x = ox + i * s / 5
        b += r'\draw[gray!80,line width=0.3pt] (%.3f,%.3f) -- ++(0,%.3f);' % (x, oy + H_ / 2 - 0.05, 0.1)
    for j in range(ny * 5 + 1):
        y = oy + j * s / 5
        b += r'\draw[gray!80,line width=0.3pt] (%.3f,%.3f) -- ++(%.3f,0);' % (ox + W_ / 2 - 0.05, y, 0.1)
    b += r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ox, oy, ox + W_, oy + H_)
    for w in waves:
        if w['kind'] == 'vline':
            b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w['st'], ox + W_ / 2, oy + H_ / 2 - w['amp'] * s,
                                                            ox + W_ / 2, oy + H_ / 2 + w['amp'] * s)
            continue
        if w['kind'] == 'hline':
            b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w['st'], ox, oy + H_ / 2 + w['amp'] * s, ox + W_, oy + H_ / 2 + w['amp'] * s)
            continue
        pts = _pts(w, nx)
        b += r'\draw[%s] plot coordinates {%s};' % (w['st'], ' '.join('(%.3f,%.3f)' % (ox + x * s, oy + H_ / 2 + y * s) for x, y in pts))
    b += r'\end{scope}'
    b += r'\draw[thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ox, oy, ox + W_, oy + H_)
    if name:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ox + W_ / 2, oy + H_, name)
    lines = []
    if tb:
        lines.append(LAB[L]['tb'] % tb)
    if yg:
        lines.append(LAB[L]['yg'] % yg)
    if off:
        lines.append(LAB[L]['off'])
    if lines:
        b += r'\node[below,align=center,inner sep=3pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (ox + W_ / 2, oy, r'\\'.join(lines))
    return b


def fig1(L, waves, tb=None, yg=None, **k):
    return PIC + screen(L, waves, tb, yg, **k) + END


def fig2(L, scr, s=0.36, gap=1.2):
    """並排兩個（或三個）屏幕：scr = [(name, waves, tb, yg), ...]"""
    b, x = PIC, 0.0
    for name, waves, tb, yg in scr:
        b += screen(L, waves, tb, yg, s=s, ox=x, name=name)
        x += 10 * s + gap
    return b + END


def figopt(L, orig, opts, tb=None, yg=None, s=0.28, orig_lab=True):
    """上方原來的波形，下方 A–D 四個選項屏幕。"""
    b = PIC
    W_, H_ = 10 * s, 8 * s
    gx, gy = 0.9, 1.0
    tot = 2 * W_ + gx
    if orig is not None:
        top = 2 * H_ + gy + 0.55 + (0.75 if (tb or yg) else 0.0)
        b += screen(L, orig, tb, yg, s=s, ox=(tot - W_) / 2, oy=top, name=LAB[L]['orig'] if orig_lab else None)
    for k in range(4):
        cx = (k % 2) * (W_ + gx)
        cy = (1 - k // 2) * (H_ + gy)
        b += screen(L, opts[k], s=s, ox=cx, oy=cy)
        b += r'\node[font=\bfseries,left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (cx, cy + H_ - 0.15, 'ABCD'[k])
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def table(rows, cw=1.45, hw=2.6):
    """rows: [(標題, [值...]), ...]（中英相同）"""
    rh = 0.62
    ncol = len(rows[0][1])
    Wt = hw + ncol * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wt, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wt, -r * rh)
    for c in range(ncol):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (hw + c * cw, hw + c * cw, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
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


def mcg(diff, zh, en, letter, why_zh, why_en, **kw):
    """選圖題：選項 A–D 對應圖中四幅小屏幕。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'opts': ['A', 'B', 'C', 'D'],
         'optfig': True, 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    Q.append(d)
    return d


def place(correct, wrongs, letter):
    """選圖題用：把正確波形放在 letter 位置。"""
    o = list(wrongs)
    o.insert('ABCD'.index(letter), correct)
    return o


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


def blank(L, tb=None, yg=None):
    return fig1(L, [], tb, yg)


# =====================================================================
# cro  MC（33 題）
# =====================================================================
T = 'cro'
US = r'$\mu$s'

# MC1 易：由波形讀頻率
tb, per = 0.2e-3, 5
f1 = 1 / (per * tb)
mc(1, r'一個信號產生器接到示波器，屏幕上的波形如下圖所示。示波器的設定如圖所示。信號的頻率是多少？',
   r'A signal generator is connected to a CRO. The trace on the screen is shown below, together with the CRO settings. What is the frequency of the signal?',
   g(f1) + ' Hz', [g(1 / (per * 1e-3)) + ' Hz', g(2 * f1) + ' Hz', g(1 / tb) + ' Hz'], 'C',
   r'一個完整波佔 5 格，周期 $T=5\times0.2=1.0$ ms，$f=\dfrac{1}{T}=%s$ Hz。A：把時基當作 1 ms/div；B：把半個波當作一個周期；D：用 $\dfrac{1}{0.2\text{ ms}}$。' % g(f1),
   r'One complete wave occupies 5 div, so $T=5\times0.2=1.0$ ms and $f=\dfrac{1}{T}=%s$ Hz. A: taking the time base as 1 ms/div; B: taking half a wave as one period; D: using $\dfrac{1}{0.2\text{ ms}}$.' % g(f1),
   **figs(fig1, [W(per=5, amp=3)], '0.2 ms/div', '1 V/div'))

# MC2 易：峰值電壓
yg, amp = 0.5, 3
mc(1, r'下圖顯示示波器屏幕上的一個正弦波形，示波器的設定如圖所示。信號的峰值電壓是多少？',
   r'The figure shows a sinusoidal trace on a CRO screen. The CRO settings are shown. What is the peak voltage of the signal?',
   sf(amp * yg, 2) + ' V', [sf(2 * amp * yg, 2) + ' V', sf(amp / yg, 2) + ' V', sf(4 * yg, 2) + ' V'], 'A',
   r'波峰在中線上方 3 格：峰值電壓 $=3\times0.5=%s$ V。B：用了波峰至波谷的 6 格；C：用 $3\div0.5$；D：誤數了一個周期的 4 格。' % sf(amp * yg, 2),
   r'The crest is 3 div above the centre line: peak voltage $=3\times0.5=%s$ V. B: using the 6 div from crest to trough; C: calculating $3\div0.5$; D: wrongly using the 4 div of one period.' % sf(amp * yg, 2),
   **figs(fig1, [W(per=4, amp=amp)], '1 ms/div', '0.5 V/div'))

# MC3 易：完整波數目
f3, tb3 = 2000, 0.1e-3
n3 = 10 * tb3 * f3
mc(1, r'一個頻率為 2.0 kHz 的信號輸入示波器，時基設定為 0.1 ms/div。屏幕寬 10 格，屏幕上會顯示多少個完整波？',
   r'A signal of frequency 2.0 kHz is fed into a CRO with the time base set at 0.1 ms/div. The screen is 10 div wide. How many complete waves are shown on the screen?',
   g(n3), ['5', '20', g(2 * n3)], 'B',
   r'屏幕代表的時間 $=10\times0.1=1.0$ ms；周期 $T=\dfrac{1}{2000}=0.5$ ms；完整波數目 $=\dfrac{1.0}{0.5}=%s$。A：誤以為一個完整波佔 2 格（應為 5 格）；C：$2000\times0.01$，把 1.0 ms 當作 10 ms；D：把半個波當作一個完整波。' % g(n3),
   r'Time across the screen $=10\times0.1=1.0$ ms; period $T=\dfrac{1}{2000}=0.5$ ms; number of complete waves $=\dfrac{1.0}{0.5}=%s$. A: thinking one wave occupies 2 div (it is 5 div); C: $2000\times0.01$, taking 1.0 ms as 10 ms; D: counting half waves as complete waves.' % g(n3))
assert n3 == 2

# MC4 易：判斷哪些影響完整波數目
mc(1, r'一個正弦信號顯示在示波器上。下列哪些改變會令屏幕上顯示的完整波數目改變？\\(1) 改變信號的頻率\\(2) 改變時基的設定\\(3) 改變 Y 增益的設定',
   r'A sinusoidal signal is displayed on a CRO. Which of the following changes would change the number of complete waves shown on the screen?\\(1) changing the frequency of the signal\\(2) changing the time-base setting\\(3) changing the Y-gain setting',
   st('12'), [st('1'), st('2'), st('23')], 'D',
   r'完整波數目 $=\dfrac{\text{屏幕代表的時間}}{T}$，與信號頻率及時基有關。Y 增益只改變波形的高度，所以 (3) 錯。',
   r'Number of complete waves $=\dfrac{\text{time across the screen}}{T}$, which depends on the signal frequency and the time base. The Y-gain only changes the height of the trace, so (3) is wrong.')

# MC5 易：直流電
mc(1, r'把一個 4.5 V 的直流電源接到示波器，Y 增益設定為 1.5 V/div，時基開啟。屏幕上會顯示甚麼？',
   r'A 4.5 V d.c. supply is connected to a CRO. The Y-gain is set at 1.5 V/div and the time base is on. What is shown on the screen?',
   ('中線上方 3 格的一條水平線', 'a horizontal line 3 div above the centre line'),
   [('中線上方 3 格的一個光點', 'a bright spot 3 div above the centre line'),
    ('一條長 6 格的垂直線', 'a vertical line 6 div long'),
    ('沿中線的一條水平線', 'a horizontal line along the centre line')], 'C',
   r'直流電壓不隨時間改變，時基把光點橫掃，所以是一條水平線；高度 $=\dfrac{4.5}{1.5}=3$ 格。A：時基關掉時才是光點；B：交流電而時基關掉時才是垂直線；D：忽略了電壓的偏移。',
   r'A d.c. voltage does not change with time and the time base sweeps the spot across, so a horizontal line is seen; its height is $\dfrac{4.5}{1.5}=3$ div. A: a spot is seen only when the time base is off; B: a vertical line is seen for an a.c. signal with the time base off; D: ignores the deflection.')

# MC6 易：方波頻率
tb6, per6 = 5e-3, 4
f6 = 1 / (tb6 * per6)
mc(1, r'一個方波信號顯示在示波器上，如下圖所示。信號的頻率是多少？',
   r'A square-wave signal is displayed on a CRO as shown below. What is the frequency of the signal?',
   g(f6) + ' Hz', [g(1 / tb6) + ' Hz', g(2 * f6) + ' Hz', g(f6 / 2) + ' Hz'], 'B',
   r'一個完整波（高、低各一段）佔 4 格：$T=4\times5=20$ ms，$f=\dfrac{1}{0.020}=%s$ Hz。A：用 $\dfrac{1}{5\text{ ms}}$；C：只把「高」的一段當作一個周期；D：把兩個完整波當作一個周期。' % g(f6),
   r'One complete wave (one high and one low section) occupies 4 div: $T=4\times5=20$ ms, $f=\dfrac{1}{0.020}=%s$ Hz. A: using $\dfrac{1}{5\text{ ms}}$; C: taking only the high section as one period; D: taking two complete waves as one period.' % g(f6),
   **figs(fig1, [W('sq', per=4, amp=2.5)], '5 ms/div', '2 V/div'))

# MC7 易：振幅（無圖）
mc(1, r'一個正弦波形在示波器屏幕上，波峰在中線上方 2.5 格，波谷在中線下方 2.5 格。Y 增益設定為 20 mV/div。信號的峰值電壓是多少？',
   r'A sinusoidal trace on a CRO screen has its crests 2.5 div above and its troughs 2.5 div below the centre line. The Y-gain is set at 20 mV/div. What is the peak voltage of the signal?',
   g(2.5 * 20) + ' mV', [g(5 * 20) + ' mV', sf(20 / 2.5, 2) + ' mV', g(2.5 * 20 / 2) + ' mV'], 'A',
   r'峰值電壓 $=2.5\times20=%s$ mV。B：用了波峰至波谷的 5 格；C：$20\div2.5$；D：多除了 2。' % g(50),
   r'Peak voltage $=2.5\times20=%s$ mV. B: using the 5 div from crest to trough; C: $20\div2.5$; D: wrongly dividing by 2 again.' % g(50))

# MC8 易：µs 時基
tb8, per8 = 50e-6, 4
f8 = 1 / (tb8 * per8)
mc(1, r'一個高頻信號顯示在示波器上，如下圖所示，時基設定為 50 %s/div。信號的頻率是多少？' % US,
   r'A high-frequency signal is displayed on a CRO as shown below. The time base is set at 50 %s/div. What is the frequency of the signal?' % US,
   hz(f8) + ' Hz', [hz(1 / tb8) + ' Hz', hz(f8 / 2) + ' Hz', sf(1 / (per8 * 50e-3), 2) + ' Hz'], 'D',
   r'$T=4\times50=200$ %s $=2.0\times10^{-4}$ s，$f=\dfrac{1}{T}=%s$ Hz。A：用 $\dfrac{1}{50\ \mu\text{s}}$；B：把兩個完整波當作一個周期；C：把 %s 當作 ms。' % (US, hzm(f8), US),
   r'$T=4\times50=200$ %s $=2.0\times10^{-4}$ s, $f=\dfrac{1}{T}=%s$ Hz. A: using $\dfrac{1}{50\ \mu\text{s}}$; B: taking two complete waves as one period; C: treating %s as ms.' % (US, hzm(f8), US),
   **figs(fig1, [W(per=4, amp=2)], '50 ' + US + '/div', '0.1 V/div'))

# MC9 易：選圖，Y 增益加倍
o9 = place([W(per=4, amp=1)], [[W(per=4, amp=4)], [W(per=8, amp=2)], [W(per=2, amp=1)]], 'C')
mcg(1, r'一個信號顯示在示波器上，上方是原來的波形，Y 增益為 1 V/div。信號不變，只把 Y 增益調至 2 V/div。下列哪一個是新的波形？',
    r'A signal is displayed on a CRO. The original trace is shown at the top, with the Y-gain at 1 V/div. With the signal unchanged, only the Y-gain is changed to 2 V/div. Which of the following is the new trace?',
    'C',
    r'每格代表的電壓加倍，波峰高度減半（2 格 $\to$ 1 格）；時基不變，一個完整波仍佔 4 格。A：高度加倍；B：誤以為周期改變；D：周期和高度都改了。',
    r'Each division now represents twice the voltage, so the crest height is halved (2 div $\to$ 1 div). The time base is unchanged, so one wave still occupies 4 div. A: height doubled; B: wrongly changes the period; D: changes both period and height.',
    **figs(figopt, [W(per=4, amp=2)], o9, None, '1 V/div $\\to$ 2 V/div'))

# MC10 易：可直接讀出的量
mc(1, r'一個咪高峰把一個樂音輸入示波器，已知時基及 Y 增益的設定。只憑屏幕上的波形，可以求得下列哪些物理量？\\(1) 聲音的周期\\(2) 聲音的頻率\\(3) 聲音在空氣中的速率',
   r'A microphone feeds a musical note into a CRO. The time-base and Y-gain settings are known. Using only the trace on the screen, which of the following quantities can be found?\\(1) the period of the sound\\(2) the frequency of the sound\\(3) the speed of the sound in air',
   st('12'), [st('1'), st('3'), st('123')], 'A',
   r'由一個完整波佔的格數乘以時基得周期，再由 $f=\dfrac{1}{T}$ 得頻率。示波器不能顯示聲音傳播的距離，所以不能求速率（要另外知道波長或距離）。',
   r'The period is the number of divisions for one wave times the time base, and $f=\dfrac{1}{T}$ gives the frequency. The CRO gives no distance travelled by the sound, so the speed cannot be found without other data (e.g. wavelength).')

# MC11 中：改時基後的格數
per11 = 5 * 0.2 / 0.5
mc(2, r'一個信號顯示在示波器上，時基為 0.2 ms/div 時，一個完整波佔 5 格。信號不變，把時基調至 0.5 ms/div，一個完整波佔多少格？',
   r'A signal is displayed on a CRO. With the time base at 0.2 ms/div, one complete wave occupies 5 div. With the signal unchanged, the time base is changed to 0.5 ms/div. How many divisions does one complete wave now occupy?',
   g(per11) + ' 格' , [g(5 * 0.5 / 0.2) + ' 格', '5 格', '10 格'], 'B',
   r'周期 $T=5\times0.2=1.0$ ms 不變；新格數 $=\dfrac{1.0}{0.5}=%s$ 格。A：$5\times\dfrac{0.5}{0.2}$，比例倒轉了；C：誤以為格數不變；D：$5\times2$。' % g(per11),
   r'The period $T=5\times0.2=1.0$ ms is unchanged; new number of divisions $=\dfrac{1.0}{0.5}=%s$ div. A: $5\times\dfrac{0.5}{0.2}$, ratio inverted; C: thinks the number of divisions is unchanged; D: $5\times2$.' % g(per11))
Q[-1]['opts_zh'] = Q[-1].pop('opts')
Q[-1]['opts_en'] = [o.replace('格', 'div') for o in Q[-1]['opts_zh']]
CHECK[-1] = (Q[-1]['opts_zh'], g(per11) + ' 格', 'B')
CHECK.append((Q[-1]['opts_en'], g(per11) + ' div', 'B'))

# MC12 中：選時基
f12 = 800
T12 = 1 / f12
tb12 = 4 * T12 / 10
mc(2, r'一個 800 Hz 的信號輸入示波器。屏幕寬 10 格。要令屏幕剛好顯示 4 個完整波，時基應設定為多少？',
   r'An 800 Hz signal is fed into a CRO. The screen is 10 div wide. To show exactly 4 complete waves on the screen, what should the time base be set to?',
   sf(tb12 * 1e3, 2) + ' ms/div', [sf(T12 * 1e3, 3) + ' ms/div', sf(T12 / 10 * 1e3, 3) + ' ms/div', sf(10 / (4 * T12 * 1e3), 2) + ' ms/div'], 'D',
   r'$T=\dfrac{1}{800}=1.25$ ms；4 個完整波 $=5.0$ ms 分布在 10 格，時基 $=\dfrac{5.0}{10}=%s$ ms/div。A：把一個周期當作一格；B：把一個周期分在 10 格；C：$\dfrac{10}{5.0}$，倒轉了。' % sf(tb12 * 1e3, 2),
   r'$T=\dfrac{1}{800}=1.25$ ms; 4 complete waves $=5.0$ ms across 10 div, so time base $=\dfrac{5.0}{10}=%s$ ms/div. A: one period per division; B: one period across 10 div; C: $\dfrac{10}{5.0}$, inverted.' % sf(tb12 * 1e3, 2))

# MC13 中：最大波形而不出界
V13 = 6.0
ok13 = [y for y in (0.5, 1, 2, 5) if V13 / y <= 4]
mc(2, r'一個峰值電壓為 6.0 V 的正弦信號輸入示波器。屏幕的中線上方及下方各有 4 格。Y 增益可選 0.5 V/div、1 V/div、2 V/div 或 5 V/div。要令整個波形留在屏幕內而且盡量高，應選哪一個設定？',
   r'A sinusoidal signal of peak voltage 6.0 V is fed into a CRO. The screen has 4 div above and 4 div below the centre line. The Y-gain can be set at 0.5 V/div, 1 V/div, 2 V/div or 5 V/div. Which setting keeps the whole trace on the screen and makes it as tall as possible?',
   '2 V/div', ['0.5 V/div', '1 V/div', '5 V/div'], 'C',
   r'波峰高度 $=\dfrac{6.0}{\text{Y 增益}}$：0.5 V/div 為 12 格、1 V/div 為 6 格，都超出 4 格；2 V/div 為 3 格；5 V/div 為 1.2 格，雖在屏幕內但較矮。',
   r'Crest height $=\dfrac{6.0}{\text{Y-gain}}$: 12 div for 0.5 V/div and 6 div for 1 V/div, both exceeding 4 div; 3 div for 2 V/div; 1.2 div for 5 V/div, which fits but is shorter.')
assert min(ok13) == 2

# MC14 中：2.5 個波
tb14, per14 = 2e-3, 4
f14 = 1 / (tb14 * per14)
mc(2, r'下圖顯示示波器屏幕上的一個波形，時基設定為 2 ms/div。信號的頻率是多少？',
   r'The figure shows a trace on a CRO screen. The time base is set at 2 ms/div. What is the frequency of the signal?',
   g(f14) + ' Hz', [g(2 * f14) + ' Hz', g(1 / tb14) + ' Hz', sf(f14 / 2, 3) + ' Hz'], 'A',
   r'屏幕上有 2.5 個完整波，一個完整波佔 4 格：$T=4\times2=8$ ms，$f=\dfrac{1}{0.008}=%s$ Hz。B：把半個波當作一個周期；C：用 $\dfrac{1}{2\text{ ms}}$；D：把兩個波當作一個周期。' % g(f14),
   r'There are 2.5 complete waves; one wave occupies 4 div: $T=4\times2=8$ ms, $f=\dfrac{1}{0.008}=%s$ Hz. B: taking half a wave as one period; C: using $\dfrac{1}{2\text{ ms}}$; D: taking two waves as one period.' % g(f14),
   **figs(fig1, [W(per=4, amp=1.5)], '2 ms/div', '5 mV/div'))

# MC15 中：判斷題（讀數）
tb15, yg15, per15, a15 = 0.4e-3, 0.2, 2.5, 3.5
f15 = 1 / (tb15 * per15)
mc(2, r'下圖顯示示波器屏幕上的波形及示波器的設定。下列哪些是正確的？\\(1) 信號的頻率是 %s Hz。\\(2) 信號的峰值電壓是 %s V。\\(3) 若只把 Y 增益調至 0.1 V/div，波形會超出屏幕。' % (g(f15), sf(2 * a15 * yg15, 2)),
   r'The figure shows a trace on a CRO screen and the CRO settings. Which of the following are correct?\\(1) The frequency of the signal is %s Hz.\\(2) The peak voltage of the signal is %s V.\\(3) If only the Y-gain is changed to 0.1 V/div, the trace will go beyond the screen.' % (g(f15), sf(2 * a15 * yg15, 2)),
   st('13'), [st('1'), st('2'), st('123')], 'B',
   r'(1) $T=2.5\times0.4=1.0$ ms，$f=%s$ Hz，正確。(2) 峰值電壓 $=3.5\times0.2=%s$ V；%s V 是波峰至波谷的電壓，錯。(3) 0.1 V/div 時波峰高 $\dfrac{0.70}{0.1}=7$ 格，超出 4 格，正確。' % (g(f15), sf(a15 * yg15, 2), sf(2 * a15 * yg15, 2)),
   r'(1) $T=2.5\times0.4=1.0$ ms, $f=%s$ Hz: correct. (2) Peak voltage $=3.5\times0.2=%s$ V; %s V is the crest-to-trough voltage: wrong. (3) At 0.1 V/div the crest is $\dfrac{0.70}{0.1}=7$ div high, more than 4 div: correct.' % (g(f15), sf(a15 * yg15, 2), sf(2 * a15 * yg15, 2)),
   **figs(fig1, [W(per=per15, amp=a15)], '0.4 ms/div', '0.2 V/div'))

# MC16 中：不同時基比較頻率
TP, TQ = 6 * 0.1, 3 * 0.5
r16 = TQ / TP
mc(2, r'信號 P 以時基 0.1 ms/div 顯示時，一個完整波佔 6 格；信號 Q 以時基 0.5 ms/div 顯示時，一個完整波佔 3 格。P 的頻率與 Q 的頻率之比 $f_P:f_Q$ 是多少？',
   r'When signal P is displayed with the time base at 0.1 ms/div, one complete wave occupies 6 div. When signal Q is displayed with the time base at 0.5 ms/div, one complete wave occupies 3 div. What is the ratio of the frequency of P to that of Q, $f_P:f_Q$?',
   g(r16) + ' : 1', [sf(1 / r16, 2) + ' : 1', '1 : 2', '2 : 1'], 'D',
   r'$T_P=6\times0.1=0.6$ ms，$T_Q=3\times0.5=1.5$ ms；$\dfrac{f_P}{f_Q}=\dfrac{T_Q}{T_P}=%s$。A：用了 $\dfrac{T_P}{T_Q}$；B、C：只比較格數而忽略時基不同。' % g(r16),
   r'$T_P=6\times0.1=0.6$ ms, $T_Q=3\times0.5=1.5$ ms; $\dfrac{f_P}{f_Q}=\dfrac{T_Q}{T_P}=%s$. A: using $\dfrac{T_P}{T_Q}$; B, C: comparing divisions only and ignoring the different time bases.' % g(r16))
assert abs(r16 - 2.5) < 1e-9

# MC17 中：選圖，頻率減半 + Y 增益減半
o17 = place([W(per=4, amp=3)], [[W(per=1, amp=3)], [W(per=4, amp=0.75)], [W(per=1, amp=0.75)]], 'C')
mcg(2, r'上方是一個信號在示波器上原來的波形。其後信號的頻率減半（峰值電壓不變），同時把 Y 增益的數值由 1 V/div 調至 0.5 V/div，時基不變。下列哪一個是新的波形？',
    r'The original trace of a signal on a CRO is shown at the top. The frequency of the signal is then halved (peak voltage unchanged), and at the same time the Y-gain is changed from 1 V/div to 0.5 V/div. The time base is unchanged. Which of the following is the new trace?',
    'C',
    r'頻率減半，周期加倍：一個完整波由 2 格變為 4 格。每格代表的電壓減半，波峰由 1.5 格變為 3 格。A：周期變錯方向；B：高度變錯方向；D：兩者都錯。',
    r'Halving the frequency doubles the period: one wave goes from 2 div to 4 div. Each division now represents half the voltage, so the crest goes from 1.5 div to 3 div. A: period changed the wrong way; B: height changed the wrong way; D: both wrong.',
    **figs(figopt, [W(per=2, amp=1.5)], o17))

# MC18 中：時基關掉
mc(2, r'一個峰值電壓為 1.5 V 的正弦信號接到示波器，Y 增益設定為 0.5 V/div。若把時基關掉，屏幕上會顯示甚麼？',
   r'A sinusoidal signal of peak voltage 1.5 V is connected to a CRO with the Y-gain at 0.5 V/div. If the time base is switched off, what is shown on the screen?',
   ('一條以中線為中心、長 6 格的垂直線', 'a vertical line 6 div long, centred on the centre line'),
   [('一條以中線為中心、長 3 格的垂直線', 'a vertical line 3 div long, centred on the centre line'),
    ('中線上方 3 格的一條水平線', 'a horizontal line 3 div above the centre line'),
    ('屏幕中央的一個光點', 'a bright spot at the centre of the screen')], 'A',
   r'時基關掉後光點不再橫向移動，只隨電壓上下移動，由 $+3$ 格至 $-3$ 格（$\dfrac{1.5}{0.5}=3$），形成長 6 格的垂直線。B：只計了一邊；C：直流電才會是水平線；D：沒有信號時才是一點。',
   r'With the time base off, the spot no longer moves sideways; it only moves up and down with the voltage, from $+3$ div to $-3$ div ($\dfrac{1.5}{0.5}=3$), giving a vertical line 6 div long. B: counts only one side; C: a horizontal line is for d.c. with the time base on; D: a spot only when there is no signal.')

# MC19 中：由信號推波形
f19, V19, tb19, yg19 = 1250, 0.6, 0.2e-3, 0.2
n19, h19 = 1 / f19 / tb19, V19 / yg19
mc(2, r'一個頻率為 1250 Hz、峰值電壓為 0.6 V 的正弦信號輸入示波器，時基為 0.2 ms/div，Y 增益為 0.2 V/div。下列哪一項正確描述屏幕上的波形？',
   r'A sinusoidal signal of frequency 1250 Hz and peak voltage 0.6 V is fed into a CRO with the time base at 0.2 ms/div and the Y-gain at 0.2 V/div. Which of the following correctly describes the trace?',
   ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(n19), g(h19)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(n19), g(h19))),
   [('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(n19 / 2), g(h19)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(n19 / 2), g(h19))),
    ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(n19), g(h19 / 2)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(n19), g(h19 / 2))),
    ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(n19 / 2), g(2 * h19)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(n19 / 2), g(2 * h19)))], 'B',
   r'$T=\dfrac{1}{1250}=0.8$ ms，格數 $=\dfrac{0.8}{0.2}=%s$；波峰高 $=\dfrac{0.6}{0.2}=%s$ 格。' % (g(n19), g(h19)),
   r'$T=\dfrac{1}{1250}=0.8$ ms, divisions $=\dfrac{0.8}{0.2}=%s$; crest height $=\dfrac{0.6}{0.2}=%s$ div.' % (g(n19), g(h19)))

# MC20 中：第 1 至第 4 個波峰
d20, tb20 = 9.0, 0.2e-3
T20 = d20 / 3 * tb20
f20 = 1 / T20
mc(2, r'在示波器屏幕上，一個正弦波形的第 1 個波峰與第 4 個波峰相距 9.0 格，時基為 0.2 ms/div。信號的頻率約是多少？',
   r'On a CRO screen, the 1st crest and the 4th crest of a sinusoidal trace are 9.0 div apart. The time base is 0.2 ms/div. What is the frequency of the signal, approximately?',
   sf(f20, 3) + ' Hz', [sf(1 / (d20 / 4 * tb20), 3) + ' Hz', sf(1 / (d20 * tb20), 3) + ' Hz', sf(1 / (d20 / 3 * 0.2), 3) + ' Hz'], 'D',
   r'第 1 至第 4 個波峰之間有 3 個周期：$T=\dfrac{9.0}{3}\times0.2=0.6$ ms，$f=%s$ Hz。A：誤以為有 4 個周期；B：把 9.0 格當作一個周期；C：漏了 ms 換算成 s。' % sf(f20, 3),
   r'There are 3 periods between the 1st and 4th crests: $T=\dfrac{9.0}{3}\times0.2=0.6$ ms, $f=%s$ Hz. A: thinking there are 4 periods; B: taking 9.0 div as one period; C: not converting ms to s.' % sf(f20, 3))

# MC21 中：兩個波形比較（判斷題）
mc(2, r'兩個信號 X（實線）和 Y（虛線）以相同設定顯示在同一示波器上，如下圖所示。下列哪些是正確的？\\(1) $f_X:f_Y=5:3$\\(2) X 的峰值電壓與 Y 的峰值電壓之比為 5 : 4\\(3) 在 X 完成 3 個周期的時間內，Y 完成 5 個周期',
   r'Two signals X (solid line) and Y (dashed line) are displayed on the same CRO with the same settings, as shown below. Which of the following are correct?\\(1) $f_X:f_Y=5:3$\\(2) The ratio of the peak voltage of X to that of Y is 5 : 4\\(3) In the time X completes 3 cycles, Y completes 5 cycles',
   st('12'), [st('1'), st('3'), st('123')], 'C',
   r'X 一個完整波佔 3 格，Y 佔 5 格：$f_X:f_Y=\dfrac{1}{3}:\dfrac{1}{5}=5:3$，(1) 正確。峰高 2.5 格與 2 格，比為 5 : 4，(2) 正確。X 頻率較高，X 完成 5 個周期時 Y 才完成 3 個，(3) 錯。',
   r'One wave of X occupies 3 div and one of Y occupies 5 div: $f_X:f_Y=\dfrac{1}{3}:\dfrac{1}{5}=5:3$, so (1) is correct. Crest heights 2.5 div and 2 div give 5 : 4, so (2) is correct. X has the higher frequency; when X completes 5 cycles Y completes only 3, so (3) is wrong.',
   **figs(fig1, [W(per=3, amp=2.5), W(per=5, amp=2, st='thick,dashed')], '1 ms/div', '1 V/div'))

# MC22 中：由波形求波長
tb22, per22 = 0.4e-3, 2.5
f22 = 1 / (tb22 * per22)
lam22 = V_AIR / f22
mc(2, r'一個咪高峰把揚聲器發出的聲音輸入示波器，屏幕上的波形如下圖所示。聲音在空氣中的速率為 340 m s$^{-1}$。聲音在空氣中的波長是多少？',
   r'A microphone feeds the sound from a loudspeaker into a CRO. The trace is shown below. The speed of sound in air is 340 m s$^{-1}$. What is the wavelength of the sound in air?',
   sf(lam22, 2) + ' m', [sf(V_AIR * tb22, 2) + ' m', sf(f22 / V_AIR, 2) + ' m', sf(V_AIR * per22 * 1e-3, 2) + ' m'], 'A',
   r'$T=2.5\times0.4=1.0$ ms，$f=%s$ Hz，$\lambda=\dfrac{v}{f}=\dfrac{340}{%s}=%s$ m。B：用時基 0.4 ms 當作周期；C：$\dfrac{f}{v}$；D：把每格當作 1 ms。' % (g(f22), g(f22), sf(lam22, 2)),
   r'$T=2.5\times0.4=1.0$ ms, $f=%s$ Hz, $\lambda=\dfrac{v}{f}=\dfrac{340}{%s}=%s$ m. B: taking the time base 0.4 ms as the period; C: $\dfrac{f}{v}$; D: taking each division as 1 ms.' % (g(f22), g(f22), sf(lam22, 2)),
   **figs(fig1, [W(per=per22, amp=2)], '0.4 ms/div', '10 mV/div'))

# MC23 中：超聲波格數
f23, tb23 = 40e3, 10e-6
n23 = 1 / f23 / tb23
mc(2, r'一個接收器把 40 kHz 的超聲波信號輸入示波器，時基設定為 10 %s/div。一個完整波在屏幕上佔多少格？' % US,
   r'A receiver feeds a 40 kHz ultrasonic signal into a CRO with the time base at 10 %s/div. How many divisions does one complete wave occupy on the screen?' % US,
   g(n23) + ' 格', ['4 格', '0.25 格', '25 格'], 'B',
   r'$T=\dfrac{1}{40\times10^3}=25$ %s；格數 $=\dfrac{25}{10}=%s$。A：$\dfrac{40}{10}$；C：$\dfrac{10}{40}$；D：只計了周期 25 %s 的數值。' % (US, g(n23), US),
   r'$T=\dfrac{1}{40\times10^3}=25$ %s; divisions $=\dfrac{25}{10}=%s$. A: $\dfrac{40}{10}$; C: $\dfrac{10}{40}$; D: just the number 25 from the period in %s.' % (US, g(n23), US))
Q[-1]['opts_zh'] = Q[-1].pop('opts')
Q[-1]['opts_en'] = [o.replace('格', 'div') for o in Q[-1]['opts_zh']]
CHECK[-1] = (Q[-1]['opts_zh'], g(n23) + ' 格', 'B')
CHECK.append((Q[-1]['opts_en'], g(n23) + ' div', 'B'))

# MC24 中：最低頻率
tb24 = 0.5e-3
fmin = 1 / (10 * tb24)
mc(2, r'示波器的時基設定為 0.5 ms/div，屏幕寬 10 格。若要屏幕上最少顯示一個完整波，信號的頻率最低是多少？',
   r'The time base of a CRO is set at 0.5 ms/div and the screen is 10 div wide. If at least one complete wave is to be shown on the screen, what is the lowest frequency of the signal?',
   g(fmin) + ' Hz', [g(1 / tb24) + ' Hz', g(fmin / 10) + ' Hz', g(1 / tb24 / 4) + ' Hz'], 'D',
   r'屏幕代表的時間 $=10\times0.5=5$ ms；周期不可超過 5 ms，$f\ge\dfrac{1}{0.005}=%s$ Hz。A：一個周期只佔 1 格；B：用了 50 ms；C：一個周期佔 4 格。' % g(fmin),
   r'Time across the screen $=10\times0.5=5$ ms; the period must not exceed 5 ms, so $f\ge\dfrac{1}{0.005}=%s$ Hz. A: one period in 1 div; B: using 50 ms; C: one period in 4 div.' % g(fmin))

# MC25 中：調整設定
mc(2, r'示波器上的波形太高，超出了屏幕，而且波形太密，很難數格。在不改變信號的情況下，下列哪些調整可以改善？\\(1) 增大 Y 增益的數值（V/div）\\(2) 減小時基的數值（ms/div）\\(3) 關掉時基',
   r'The trace on a CRO is too tall and goes beyond the screen, and the waves are too crowded to count divisions easily. Without changing the signal, which of the following adjustments would help?\\(1) increasing the Y-gain value (V/div)\\(2) decreasing the time-base value (ms/div)\\(3) switching off the time base',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'(1) 每格代表較大電壓，波形變矮，正確。(2) 每格代表較短時間，一個完整波佔較多格，波形變疏，正確。(3) 關掉時基只得一條垂直線，不能讀周期，錯。',
   r'(1) Each division represents a larger voltage, so the trace becomes shorter: correct. (2) Each division represents a shorter time, so one wave occupies more divisions and the waves spread out: correct. (3) With the time base off only a vertical line is seen and the period cannot be read: wrong.')

# MC26 難：同時改信號及設定，波形不變
f0, V0, tb0, y0 = 600, 2.4, 0.5e-3, 0.8
f1_, V1, tb1, y1 = 1500, 1.2, 0.2e-3, 0.4
n0, h0 = 1 / f0 / tb0, V0 / y0
n1, h1 = 1 / f1_ / tb1, V1 / y1
mc(3, r'一個頻率為 600 Hz、峰值電壓為 2.4 V 的信號顯示在示波器上，時基為 0.5 ms/div，Y 增益為 0.8 V/div。其後信號改為頻率 1500 Hz、峰值電壓 1.2 V，同時把時基調至 0.2 ms/div、Y 增益調至 0.4 V/div。與原來比較，新的波形',
   r'A signal of frequency 600 Hz and peak voltage 2.4 V is displayed on a CRO with the time base at 0.5 ms/div and the Y-gain at 0.8 V/div. The signal is then changed to frequency 1500 Hz and peak voltage 1.2 V, and the time base is changed to 0.2 ms/div and the Y-gain to 0.4 V/div. Compared with the original, the new trace',
   ('看來完全一樣', 'looks exactly the same'),
   [('完整波較多，高度相同', 'has more complete waves, with the same height'),
    ('完整波較少，高度減半', 'has fewer complete waves, with half the height'),
    ('完整波數目相同，高度減半', 'has the same number of complete waves, with half the height')], 'A',
   r'原來：$T=\dfrac{1}{600}$ s，格數 $=\dfrac{1.667}{0.5}=%s$；峰高 $=\dfrac{2.4}{0.8}=%s$ 格。新：$T=\dfrac{1}{1500}$ s，格數 $=\dfrac{0.667}{0.2}=%s$；峰高 $=\dfrac{1.2}{0.4}=%s$ 格。兩者相同。B：只考慮頻率增加；C、D：只考慮峰值電壓減半。' % (sf(n0, 3), g(h0), sf(n1, 3), g(h1)),
   r'Original: $T=\dfrac{1}{600}$ s, divisions $=\dfrac{1.667}{0.5}=%s$; crest height $=\dfrac{2.4}{0.8}=%s$ div. New: $T=\dfrac{1}{1500}$ s, divisions $=\dfrac{0.667}{0.2}=%s$; crest height $=\dfrac{1.2}{0.4}=%s$ div. They are the same. B: considers only the increase in frequency; C, D: consider only the halved peak voltage.' % (sf(n0, 3), g(h0), sf(n1, 3), g(h1)))
assert abs(n0 - n1) < 1e-9 and abs(h0 - h1) < 1e-9

# MC27 難：由已知頻率推時基
f27, per27 = 2500, 2
tb27 = 1 / f27 / per27
mc(3, r'一個頻率為 2.5 kHz 的信號顯示在示波器上，如下圖所示。示波器的時基設定是多少？',
   r'A signal of frequency 2.5 kHz is displayed on a CRO as shown below. What is the time-base setting of the CRO?',
   sf(tb27 * 1e3, 2) + ' ms/div', [sf(1 / f27 * 1e3, 2) + ' ms/div', sf(2 / f27 * 1e3, 2) + ' ms/div', sf(1 / f27 / 4 * 1e3, 2) + ' ms/div'], 'D',
   r'$T=\dfrac{1}{2500}=0.40$ ms；一個完整波佔 2 格，時基 $=\dfrac{0.40}{2}=%s$ ms/div。A：把周期當作時基；B：$0.40\times2$；C：誤以為一個完整波佔 4 格。' % sf(tb27 * 1e3, 2),
   r'$T=\dfrac{1}{2500}=0.40$ ms; one wave occupies 2 div, so time base $=\dfrac{0.40}{2}=%s$ ms/div. A: taking the period as the time base; B: $0.40\times2$; C: thinking one wave occupies 4 div.' % sf(tb27 * 1e3, 2),
   **figs(fig1, [W(per=per27, amp=2.5)]))

# MC28 難：選圖，三項同時改變
o28 = place([W(per=1, amp=3)], [[W(per=4, amp=3)], [W(per=2, amp=3)], [W(per=1, amp=0.75)]], 'B')
mcg(3, r'上方是一個信號在示波器上原來的波形。其後信號的頻率加倍，峰值電壓不變；同時把時基的數值加倍，並把 Y 增益的數值減半。下列哪一個是新的波形？',
    r'The original trace of a signal on a CRO is shown at the top. The frequency of the signal is then doubled with the peak voltage unchanged; at the same time the time-base value is doubled and the Y-gain value is halved. Which of the following is the new trace?',
    'B',
    r'頻率加倍令周期減半；時基數值加倍令每格代表時間加倍，兩者合起來一個完整波由 4 格變為 1 格。Y 增益數值減半，波峰由 1.5 格變為 3 格。A：誤以為頻率與時基的效果抵銷；C：只計了其中一項；D：高度變錯方向。',
    r'Doubling the frequency halves the period, and doubling the time-base value doubles the time per division; together one wave goes from 4 div to 1 div. Halving the Y-gain value raises the crest from 1.5 div to 3 div. A: thinks the effects of frequency and time base cancel; C: takes only one of the two into account; D: height changed the wrong way.',
    **figs(figopt, [W(per=4, amp=1.5)], o28))

# MC29 難：判斷題（完整波數目及波長）
f29, tb29 = 425, 1e-3
n29 = 10 * tb29 * f29
lam29 = V_AIR / f29
mc(3, r'一個咪高峰把一個 425 Hz 的樂音輸入示波器，時基為 1 ms/div，屏幕寬 10 格。聲音在空氣中的速率為 340 m s$^{-1}$。下列哪些是正確的？\\(1) 屏幕上顯示 4 個完整波。\\(2) 聲音在空氣中的波長是 0.80 m。\\(3) 若樂音變得較響而音調不變，屏幕上的完整波數目會增加。',
   r'A microphone feeds a 425 Hz musical note into a CRO. The time base is 1 ms/div and the screen is 10 div wide. The speed of sound in air is 340 m s$^{-1}$. Which of the following are correct?\\(1) 4 complete waves are shown on the screen.\\(2) The wavelength of the sound in air is 0.80 m.\\(3) If the note becomes louder with the same pitch, the number of complete waves on the screen increases.',
   st('12'), [st('1'), st('2'), st('23')], 'C',
   r'(1) 屏幕代表 10 ms，$10\times10^{-3}\times425=%s$，即 4 個完整波（另加不完整的部分），正確。(2) $\lambda=\dfrac{340}{425}=%s$ m，正確。(3) 響度只改變振幅（波形高度），頻率不變，完整波數目不變，錯。' % (sf(n29, 3), sf(lam29, 2)),
   r'(1) The screen represents 10 ms; $10\times10^{-3}\times425=%s$, i.e. 4 complete waves (plus an incomplete part): correct. (2) $\lambda=\dfrac{340}{425}=%s$ m: correct. (3) Loudness only changes the amplitude (height); the frequency and the number of waves are unchanged: wrong.' % (sf(n29, 3), sf(lam29, 2)))
assert int(n29) == 4 and sf(lam29, 2) == '0.80'

# MC30 中：6 個完整波佔 9 格
nw, dv, tb30 = 6, 9.0, 0.1e-3
T30 = dv / nw * tb30
f30 = 1 / T30
mc(2, r'在示波器屏幕上，一個信號的 6 個完整波共佔 9.0 格，時基為 0.1 ms/div。信號的頻率約是多少？',
   r'On a CRO screen, 6 complete waves of a signal occupy 9.0 div altogether. The time base is 0.1 ms/div. What is the frequency of the signal, approximately?',
   sf(f30, 3) + ' Hz', [sf(1 / (dv / 5 * tb30), 3) + ' Hz', sf(1 / (dv * tb30), 3) + ' Hz', hz(1 / tb30) + ' Hz'], 'A',
   r'$T=\dfrac{9.0}{6}\times0.1=0.15$ ms，$f=\dfrac{1}{1.5\times10^{-4}}=%s$ Hz。B：除以 5（誤數了間隔）；C：把 9.0 格當作一個周期；D：用 $\dfrac{1}{0.1\text{ ms}}$。' % sf(f30, 3),
   r'$T=\dfrac{9.0}{6}\times0.1=0.15$ ms, $f=\dfrac{1}{1.5\times10^{-4}}=%s$ Hz. B: dividing by 5 (miscounting intervals); C: taking 9.0 div as one period; D: using $\dfrac{1}{0.1\text{ ms}}$.' % sf(f30, 3))

# MC31 難：同一信號，同時改時基及 Y 增益
p0, a0 = 2, 2
p1, a1 = p0 * 1 / 0.2, a0 * 0.5 / 2
mc(3, r'一個信號顯示在示波器上，時基為 1 ms/div，Y 增益為 0.5 V/div，一個完整波佔 2 格，波峰在中線上方 2 格。信號不變，把時基調至 0.2 ms/div，並把 Y 增益調至 2 V/div。下列哪一項正確描述新的波形？',
   r'A signal is displayed on a CRO with the time base at 1 ms/div and the Y-gain at 0.5 V/div. One complete wave occupies 2 div and the crests are 2 div above the centre line. With the signal unchanged, the time base is changed to 0.2 ms/div and the Y-gain to 2 V/div. Which of the following correctly describes the new trace?',
   ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(p1), g(a1)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(p1), g(a1))),
   [('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(p0 * 0.2), g(a0 * 4)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(p0 * 0.2), g(a0 * 4))),
    ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(p1), g(a0 * 4)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(p1), g(a0 * 4))),
    ('一個完整波佔 %s 格；波峰在中線上方 %s 格' % (g(p0 * 0.2), g(a1)), 'one complete wave occupies %s div; the crests are %s div above the centre line' % (g(p0 * 0.2), g(a1)))], 'D',
   r'周期 $T=2\times1=2$ ms，新格數 $=\dfrac{2}{0.2}=%s$；峰值電壓 $=2\times0.5=1$ V，新高度 $=\dfrac{1}{2}=%s$ 格。A、B、C：把兩個比例的方向弄錯。' % (g(p1), g(a1)),
   r'Period $T=2\times1=2$ ms, new divisions $=\dfrac{2}{0.2}=%s$; peak voltage $=2\times0.5=1$ V, new height $=\dfrac{1}{2}=%s$ div. A, B, C: one or both ratios applied the wrong way.' % (g(p1), g(a1)))

# MC32 難：選 Y 增益
V32 = 1.2
ok32 = [y for y in (0.2, 0.5, 1, 2) if 2 <= V32 / y <= 4]
mc(3, r'一個峰值電壓為 1.2 V 的信號輸入示波器。屏幕的中線上方及下方各有 4 格。一名學生要令波峰最少高 2 格，而整個波形仍在屏幕內。Y 增益可選 0.2 V/div、0.5 V/div、1 V/div 或 2 V/div。他應選哪一個？',
   r'A signal of peak voltage 1.2 V is fed into a CRO. The screen has 4 div above and 4 div below the centre line. A student wants the crests to be at least 2 div high while the whole trace stays on the screen. The Y-gain can be set at 0.2 V/div, 0.5 V/div, 1 V/div or 2 V/div. Which one should he choose?',
   '0.5 V/div', ['0.2 V/div', '1 V/div', '2 V/div'], 'B',
   r'波峰高度 $=\dfrac{1.2}{\text{Y 增益}}$：0.2 V/div 為 6 格（超出）；0.5 V/div 為 2.4 格（符合）；1 V/div 為 1.2 格、2 V/div 為 0.6 格（都不足 2 格）。',
   r'Crest height $=\dfrac{1.2}{\text{Y-gain}}$: 6 div for 0.2 V/div (off screen); 2.4 div for 0.5 V/div (suitable); 1.2 div for 1 V/div and 0.6 div for 2 V/div (both less than 2 div).')
assert ok32 == [0.5]

# MC33 易：兩個脈衝之間的時間
gap33, tb33 = 3.5, 2
mc(1, r'下圖顯示示波器屏幕上的兩個脈衝，時基為 2 ms/div。兩個脈衝相隔多少時間？',
   r'The figure shows two pulses on a CRO screen. The time base is 2 ms/div. What is the time interval between the two pulses?',
   sf(gap33 * tb33, 2) + ' ms', [sf(gap33 / tb33, 3) + ' ms', sf(gap33, 2) + ' ms', sf(2 * gap33 * tb33, 2) + ' ms'], 'C',
   r'兩個脈衝起點相距 3.5 格：時間 $=3.5\times2=%s$ ms。A：$3.5\div2$；B：只寫格數；D：多乘了 2（誤以為要計來回）。' % sf(gap33 * tb33, 2),
   r'The starts of the two pulses are 3.5 div apart: time $=3.5\times2=%s$ ms. A: $3.5\div2$; B: just the number of divisions; D: an extra factor of 2 (wrongly thinking of a round trip).' % sf(gap33 * tb33, 2),
   **figs(fig1, [W('pulse', amp=3, pulses=[1.5, 5.0])], '2 ms/div'))

# =====================================================================
# char  MC（17 題）
# =====================================================================
T = 'char'

# C-MC1 易
mc(1, r'一個樂音的音調由聲波的哪一個物理量決定？',
   r'The pitch of a musical note is determined by which physical quantity of the sound wave?',
   ('頻率', 'frequency'), [('振幅', 'amplitude'), ('波形', 'waveform'), ('波速', 'wave speed')], 'B',
   r'音調對應頻率；振幅決定響度，波形決定音品；聲速由介質決定，與音調無關。',
   r'Pitch corresponds to frequency; amplitude determines loudness and the waveform determines quality. The speed of sound depends on the medium, not on pitch.')

# C-MC2 易：兩個波形
mc(1, r'兩個樂音 X 和 Y 經同一個咪高峰在示波器上以相同設定顯示，波形如下圖所示。下列哪一項正確？',
   r'Two musical notes X and Y are displayed on a CRO through the same microphone with the same settings. The traces are shown below. Which of the following is correct?',
   ('Y 較響，兩者音調相同', 'Y is louder; both have the same pitch'),
   [('Y 的音調較高，兩者響度相同', 'Y has a higher pitch; both are equally loud'),
    ('X 較響，兩者音調相同', 'X is louder; both have the same pitch'),
    ('Y 較響，而且音調較高', 'Y is louder and has a higher pitch')], 'D',
   r'兩者一個完整波都佔 4 格，頻率相同，音調相同；Y 的振幅（3 格）比 X（1.5 格）大，所以 Y 較響。',
   r'One wave of each occupies 4 div, so the frequencies and hence the pitches are the same. Y has the larger amplitude (3 div against 1.5 div), so Y is louder.',
   **figs(fig2, [('X', [W(per=4, amp=1.5)], None, None), ('Y', [W(per=4, amp=3)], None, None)]))

# C-MC3 易：大力敲鼓
mc(1, r'一名鼓手較用力地敲擊同一個鼓。與之前比較，下列哪些會增加？\\(1) 聲波的振幅\\(2) 聲波的頻率\\(3) 聲波在空氣中的速率',
   r'A drummer hits the same drum harder. Compared with before, which of the following increase(s)?\\(1) the amplitude of the sound wave\\(2) the frequency of the sound wave\\(3) the speed of the sound wave in air',
   st('1'), [st('12'), st('13'), st('123')], 'A',
   r'用力敲擊令鼓皮振動幅度增大，聲音較響，即振幅增加。鼓的頻率由鼓本身決定，不變；聲速由空氣決定，也不變。',
   r'Hitting harder makes the drum skin vibrate with a larger amplitude, so the sound is louder. The frequency is set by the drum itself and is unchanged; the speed depends on the air and is also unchanged.')

# C-MC4 易：波形不同
mc(1, r'兩件不同的樂器發出的樂音經同一個咪高峰以相同設定在示波器上顯示，波形如下圖所示。假設振幅相同的聲音響度相同。下列哪一項正確描述這兩個樂音？',
   r'The notes from two different musical instruments are displayed on a CRO through the same microphone with the same settings, as shown below. Assume that sounds of the same amplitude are equally loud. Which of the following correctly describes the two notes?',
   ('音調和響度相同，音品不同', 'same pitch and loudness, different quality'),
   [('音調相同，響度和音品不同', 'same pitch, different loudness and quality'),
    ('響度相同，音調和音品不同', 'same loudness, different pitch and quality'),
    ('音調、響度和音品都相同', 'same pitch, loudness and quality')], 'C',
   r'兩個波形一個完整波都佔 5 格（音調相同），振幅都是 3 格（響度相同），但波形形狀不同，所以音品不同。',
   r'Both traces have one complete wave in 5 div (same pitch) and an amplitude of 3 div (same loudness), but the shapes differ, so the quality is different.',
   **figs(fig2, [('P', [W(per=5, amp=3)], None, None), ('Q', [W('c1', per=5, amp=3)], None, None)]))

# C-MC5 中：選圖，同一樂器較高較輕
o5 = place([W('c1', per=2, amp=1)], [[W('c1', per=8, amp=1)], [W('sin', per=2, amp=1)], [W('c1', per=2, amp=3)]], 'B')
mcg(2, r'上方是一支樂器發出的樂音在示波器上的波形。同一支樂器其後發出一個音調較高而較輕的樂音，示波器的設定不變。下列哪一個最可能是新的波形？',
    r'The trace at the top shows a note from a musical instrument on a CRO. The same instrument then plays a note of higher pitch that is softer. The CRO settings are unchanged. Which of the following is most likely the new trace?',
    'B',
    r'音調較高：周期較短，一個完整波佔較少格（4 格 $\to$ 2 格）；較輕：振幅較小；同一支樂器，波形形狀相同。A：音調變低；C：形狀變了（像另一件樂器或音叉）；D：振幅變大，較響。',
    r'Higher pitch: shorter period, so one wave occupies fewer divisions (4 div $\to$ 2 div); softer: smaller amplitude; same instrument, so the same shape. A: lower pitch; C: different shape (like another instrument or a tuning fork); D: larger amplitude, louder.',
    **figs(figopt, [W('c1', per=4, amp=2)], o5))

# C-MC6 中：衰減
mc(2, r'敲擊一個鑼後，咪高峰接收到的聲音在示波器上顯示如下圖。下列哪一項最能描述這段時間內的聲音？',
   r'After a gong is struck, the sound picked up by a microphone is displayed on a CRO as shown below. Which of the following best describes the sound during this time?',
   ('越來越輕，音調不變', 'it becomes softer and softer, with the pitch unchanged'),
   [('越來越輕，音調越來越低', 'it becomes softer and softer, and the pitch becomes lower'),
    ('響度不變，音調越來越低', 'its loudness is unchanged, and the pitch becomes lower'),
    ('越來越響，音調不變', 'it becomes louder and louder, with the pitch unchanged')], 'C',
   r'波形的振幅逐漸減小，聲音越來越輕；每個完整波佔的格數不變，頻率不變，音調不變。',
   r'The amplitude decreases gradually, so the sound becomes softer; each wave still occupies the same number of divisions, so the frequency and the pitch are unchanged.',
   **figs(fig1, [W(per=1.25, amp=3.5, tau=4.0)], '2 ms/div'))

# C-MC7 中：頻率漸增
mc(2, r'一個哨子發出的聲音經咪高峰在示波器上顯示如下圖。下列哪一項最能描述這段時間內的聲音？',
   r'The sound from a whistle is displayed on a CRO through a microphone as shown below. Which of the following best describes the sound during this time?',
   ('音調越來越高，響度不變', 'the pitch becomes higher and higher; the loudness is unchanged'),
   [('音調越來越低，響度不變', 'the pitch becomes lower and lower; the loudness is unchanged'),
    ('音調不變，越來越響', 'the pitch is unchanged; it becomes louder and louder'),
    ('音調越來越高，越來越響', 'the pitch becomes higher and higher; it becomes louder and louder')], 'A',
   r'由左至右，一個完整波佔的格數越來越少，周期減小，頻率增加，音調越來越高；振幅不變，響度不變。B：把波形看反了；C、D：振幅沒有改變。',
   r'From left to right, each wave occupies fewer and fewer divisions; the period decreases and the frequency increases, so the pitch rises. The amplitude is constant, so the loudness is unchanged. B: reads the trace the wrong way; C, D: the amplitude does not change.',
   **figs(fig1, [W('chirp', per=2.6, per2=0.8, amp=2.5)], '0.5 ms/div'))

# C-MC8 中：拉緊結他弦
mc(2, r'一名學生把結他的一條弦拉得較緊，再以相同力度撥動。與之前比較，下列哪些正確？\\(1) 聲音的頻率增加\\(2) 聲音的振幅必定增加\\(3) 聲音在空氣中的速率不變',
   r'A student tightens a guitar string and plucks it with the same force as before. Compared with before, which of the following are correct?\\(1) The frequency of the sound increases.\\(2) The amplitude of the sound must increase.\\(3) The speed of the sound in air is unchanged.',
   st('13'), [st('1'), st('12'), st('23')], 'D',
   r'弦拉得較緊，振動得較快，頻率增加，音調升高，(1) 正確。振幅由撥動的力度決定，不一定增加，(2) 錯。聲速由空氣決定，(3) 正確。',
   r'A tighter string vibrates faster, so the frequency (and pitch) increases: (1) correct. The amplitude depends on how hard it is plucked, so it need not increase: (2) wrong. The speed depends on the air: (3) correct.')

# C-MC9 中：不同時基
fX, fY = 1 / (4 * 1e-3), 1 / (4 * 0.5e-3)
mc(2, r'兩個樂音 X 和 Y 分別在示波器上顯示，波形如下圖所示，但時基的設定不同（見圖）。下列哪一項正確？',
   r'Two musical notes X and Y are displayed separately on a CRO, as shown below, but with different time-base settings (see figure). Which of the following is correct?',
   ('Y 的音調較高，$f_Y=2f_X$', 'Y has the higher pitch; $f_Y=2f_X$'),
   [('兩者音調相同，因為一個完整波都佔 4 格', 'same pitch, because one wave of each occupies 4 div'),
    ('X 的音調較高，$f_X=2f_Y$', 'X has the higher pitch; $f_X=2f_Y$'),
    ('不知道 Y 增益，所以不能比較音調', 'the pitches cannot be compared because the Y-gains are not known')], 'B',
   r'$T_X=4\times1=4$ ms，$f_X=%s$ Hz；$T_Y=4\times0.5=2$ ms，$f_Y=%s$ Hz。Y 的頻率較高，音調較高。A：忽略了時基不同；D：音調只與頻率有關，不用 Y 增益。' % (g(fX), g(fY)),
   r'$T_X=4\times1=4$ ms, $f_X=%s$ Hz; $T_Y=4\times0.5=2$ ms, $f_Y=%s$ Hz. Y has the higher frequency and pitch. A: ignores the different time bases; D: pitch depends only on frequency, so the Y-gain is not needed.' % (g(fX), g(fY)),
   **figs(fig2, [('X', [W(per=4, amp=2)], '1 ms/div', None), ('Y', [W(per=4, amp=2)], '0.5 ms/div', None)]))
assert fY == 2 * fX

# C-MC10 難：不同 Y 增益
VX, VY = 2 * 2, 3 * 1
mc(3, r'兩個樂音 X 和 Y 經同一個咪高峰（與聲源距離相同）分別在示波器上顯示，波形如下圖所示，兩者時基相同，但 Y 增益不同（見圖）。下列哪些正確？\\(1) X 較響。\\(2) Y 的音調較高。\\(3) Y 在空氣中的波長較長。',
   r'Two musical notes X and Y are displayed separately on a CRO through the same microphone (at the same distance from the source), as shown below. The time bases are the same but the Y-gains differ (see figure). Which of the following are correct?\\(1) X is louder.\\(2) Y has the higher pitch.\\(3) Y has the longer wavelength in air.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'峰值電壓：X $=2\times2=%d$ V，Y $=3\times1=%d$ V，X 的振幅較大，較響，(1) 正確（不能只比較格數）。Y 一個完整波佔 2 格，X 佔 4 格，Y 頻率較高，音調較高，(2) 正確。聲速相同，$\lambda=\dfrac{v}{f}$，Y 的波長較短，(3) 錯。' % (VX, VY),
   r'Peak voltages: X $=2\times2=%d$ V, Y $=3\times1=%d$ V, so X has the larger amplitude and is louder: (1) correct (do not just compare divisions). One wave of Y occupies 2 div against 4 div for X, so Y has the higher frequency and pitch: (2) correct. With the same speed, $\lambda=\dfrac{v}{f}$, so Y has the shorter wavelength: (3) wrong.' % (VX, VY),
   **figs(fig2, [('X', [W(per=4, amp=2)], '1 ms/div', '2 V/div'), ('Y', [W(per=2, amp=3)], '1 ms/div', '1 V/div')]))

# C-MC11 中：256 Hz 與 512 Hz
mc(2, r'在空氣中，音叉 P 發出 256 Hz 的聲音，音叉 Q 發出 512 Hz 的聲音，兩者響度相同。下列哪些正確？\\(1) Q 的音調較高。\\(2) Q 在空氣中的波長是 P 的一半。\\(3) Q 的聲音在空氣中傳播得較快。',
   r'In air, tuning fork P emits a sound of 256 Hz and tuning fork Q emits a sound of 512 Hz, equally loud. Which of the following are correct?\\(1) Q has the higher pitch.\\(2) The wavelength of Q in air is half that of P.\\(3) The sound of Q travels faster in air.',
   st('12'), [st('1'), st('13'), st('123')], 'A',
   r'頻率較高，音調較高，(1) 正確。聲速相同，$\lambda=\dfrac{v}{f}$，頻率加倍，波長減半，(2) 正確。聲速由空氣決定，與頻率無關，(3) 錯。',
   r'A higher frequency gives a higher pitch: (1) correct. With the same speed, $\lambda=\dfrac{v}{f}$, so doubling the frequency halves the wavelength: (2) correct. The speed depends on the air, not on frequency: (3) wrong.')

# C-MC12 易：選圖，音叉的純音
o12 = [[W('sq', per=4, amp=2)], [W('c1', per=4, amp=2)], [W('saw', per=4, amp=2)], [W('sin', per=4, amp=2)]]
mcg(1, r'敲擊一個音叉後，把音叉放近接到示波器的咪高峰。音叉發出的是單一頻率的純音。下列哪一個最可能是屏幕上的波形？',
    r'A tuning fork is struck and held near a microphone connected to a CRO. The tuning fork emits a pure tone of a single frequency. Which of the following is most likely the trace on the screen?',
    'D',
    r'音叉發出的純音是正弦波形（D）。方波（A）、複雜波形（B）及鋸齒波（C）都含有不同頻率的成分。',
    r'A pure tone from a tuning fork has a sinusoidal waveform (D). The square wave (A), the complex wave (B) and the sawtooth wave (C) all contain components of other frequencies.',
    **figs(figopt, None, o12))

# C-MC13 中：調較頻率旋鈕
mc(2, r'一個揚聲器接到信號產生器，咪高峰把聲音輸入示波器。只把信號產生器的頻率調高，音量不變，示波器設定不變。下列哪一項正確？',
   r'A loudspeaker is connected to a signal generator, and a microphone feeds the sound into a CRO. Only the frequency of the signal generator is turned up; the volume and the CRO settings are unchanged. Which of the following is correct?',
   ('聽到的音調升高；屏幕上的完整波較多，高度不變', 'the pitch heard rises; more complete waves are shown on the screen, with the same height'),
   [('聽到的音調升高；屏幕上的完整波較少，高度不變', 'the pitch heard rises; fewer complete waves are shown on the screen, with the same height'),
    ('聽到的聲音較響；屏幕上的完整波較多，波形較高', 'the sound heard is louder; more complete waves are shown, and the trace is taller'),
    ('聽到的音調不變；屏幕上的完整波較多，高度不變', 'the pitch heard is unchanged; more complete waves are shown, with the same height')], 'A',
   r'頻率增加，音調升高；周期縮短，一個完整波佔較少格，屏幕上完整波較多。音量不變，振幅不變，高度不變。',
   r'A higher frequency gives a higher pitch; the period is shorter, so each wave occupies fewer divisions and more complete waves are shown. The volume is unchanged, so the amplitude and height are unchanged.')

# C-MC14 中：比較音調
fX14 = 3 / (10 * 2e-3)
fY14 = 1 / (2.5 * 1e-3)
mc(2, r'樂音 X 以時基 2 ms/div 顯示時，10 格寬的屏幕上剛好有 3 個完整波。樂音 Y 以時基 1 ms/div 顯示時，一個完整波佔 2.5 格。下列哪一項正確？',
   r'When note X is displayed with the time base at 2 ms/div, exactly 3 complete waves are shown across the 10-div screen. When note Y is displayed with the time base at 1 ms/div, one complete wave occupies 2.5 div. Which of the following is correct?',
   ('Y 的音調較高，$f_Y=%s$ Hz' % g(fY14), 'Y has the higher pitch; $f_Y=%s$ Hz' % g(fY14)),
   [('X 的音調較高，$f_X=%s$ Hz' % g(1 / (10 / 3 * 1e-3)), 'X has the higher pitch; $f_X=%s$ Hz' % g(1 / (10 / 3 * 1e-3))),
    ('兩者音調相同', 'they have the same pitch'),
    ('Y 的音調較高，$f_Y=%s$ Hz' % g(1 / (2.5 * 2e-3)), 'Y has the higher pitch; $f_Y=%s$ Hz' % g(1 / (2.5 * 2e-3)))], 'C',
   r'X：3 個完整波佔 $10\times2=20$ ms，$f_X=\dfrac{3}{0.020}=%s$ Hz。Y：$T=2.5\times1=2.5$ ms，$f_Y=%s$ Hz。Y 的頻率較高，音調較高。A：X 用錯了時基（1 ms/div）；D：Y 用錯了時基（2 ms/div）。' % (g(fX14), g(fY14)),
   r'X: 3 waves take $10\times2=20$ ms, $f_X=\dfrac{3}{0.020}=%s$ Hz. Y: $T=2.5\times1=2.5$ ms, $f_Y=%s$ Hz. Y has the higher frequency and pitch. A: wrong time base (1 ms/div) for X; D: wrong time base (2 ms/div) for Y.' % (g(fX14), g(fY14)))

# C-MC15 難：選圖，頻率 1.5 倍、時基改變
p15 = 4 / 1.5 * 0.5 / 1
o15 = place([W(per=p15, amp=2)], [[W(per=2 * p15, amp=2)], [W(per=6, amp=2)], [W(per=p15, amp=3)]], 'A')
mcg(3, r'上方是樂音 X 在示波器上的波形，時基為 0.5 ms/div，Y 增益為 1 V/div。另一個樂音 Y 的頻率是 X 的 1.5 倍，響度與 X 相同（經同一個咪高峰）。若以時基 1 ms/div、Y 增益 1 V/div 顯示 Y，下列哪一個是 Y 的波形？',
    r'The trace at the top shows note X on a CRO with the time base at 0.5 ms/div and the Y-gain at 1 V/div. Another note Y has 1.5 times the frequency of X and the same loudness (through the same microphone). If Y is displayed with the time base at 1 ms/div and the Y-gain at 1 V/div, which of the following is the trace of Y?',
    'A',
    r'X：$T_X=4\times0.5=2$ ms。Y：$T_Y=\dfrac{2}{1.5}=1.33$ ms，在 1 ms/div 下佔 $\dfrac{1.33}{1}=1.33$ 格（屏幕約有 7.5 個完整波）。響度相同，Y 增益相同，波峰仍高 2 格。B：忘記時基改變了；C：把頻率當作周期處理；D：高度錯。',
    r'X: $T_X=4\times0.5=2$ ms. Y: $T_Y=\dfrac{2}{1.5}=1.33$ ms, which occupies $\dfrac{1.33}{1}=1.33$ div at 1 ms/div (about 7.5 waves on the screen). Same loudness and Y-gain, so the crests are still 2 div high. B: forgets the change of time base; C: treats the frequency as if it were the period; D: wrong height.',
    **figs(figopt, [W(per=4, amp=2)], o15, '0.5 ms/div', '1 V/div'))
assert abs(p15 - 4 / 3) < 1e-9

# C-MC16 中：判斷題（概念）
mc(2, r'下列有關樂音的描述，哪些正確？\\(1) 音品由聲波的波形決定。\\(2) 兩件不同樂器奏出同一個音符時，聲波的周期相同。\\(3) 較響的樂音音調必定較高。',
   r'Which of the following statements about musical notes are correct?\\(1) The quality of a note is determined by the waveform of the sound wave.\\(2) When two different instruments play the same musical note, the sound waves have the same period.\\(3) A louder note must have a higher pitch.',
   st('12'), [st('1'), st('2'), st('13')], 'D',
   r'(1) 正確。(2) 同一音符即同一頻率，周期相同，正確。(3) 響度與振幅有關，音調與頻率有關，兩者無必然關係，錯。',
   r'(1) Correct. (2) The same note means the same frequency, hence the same period: correct. (3) Loudness depends on amplitude and pitch on frequency; they are not linked: wrong.')

# C-MC17 難：三個樂音
mc(3, r'三個樂音 P、Q 和 R 經同一個咪高峰以相同設定在示波器上顯示，波形如下圖所示。假設振幅相同的聲音響度相同。下列哪些正確？\\(1) P 和 Q 的音調相同。\\(2) Q 和 R 的響度相同。\\(3) R 在空氣中的波長比 P 的長。',
   r'Three musical notes P, Q and R are displayed on a CRO through the same microphone with the same settings, as shown below. Assume that sounds of the same amplitude are equally loud. Which of the following are correct?\\(1) P and Q have the same pitch.\\(2) Q and R are equally loud.\\(3) R has a longer wavelength in air than P.',
   st('12'), [st('1'), st('23'), st('123')], 'B',
   r'P、Q 一個完整波都佔 4 格，頻率相同，(1) 正確。Q、R 振幅都是 1.5 格，響度相同，(2) 正確（波形不同只影響音品）。R 一個完整波佔 2 格，頻率是 P 的 2 倍，$\lambda=\dfrac{v}{f}$，R 的波長較短，(3) 錯。',
   r'One wave of P and of Q occupies 4 div, so they have the same frequency: (1) correct. Q and R both have an amplitude of 1.5 div, so they are equally loud: (2) correct (the different shape affects only quality). One wave of R occupies 2 div, twice the frequency of P; $\lambda=\dfrac{v}{f}$, so R has the shorter wavelength: (3) wrong.',
   **figs(fig2, [('P', [W(per=4, amp=2.5)], None, None), ('Q', [W('c2', per=4, amp=1.5)], None, None), ('R', [W(per=2, amp=1.5)], None, None)], s=0.3, gap=0.8))

# =====================================================================
# cro  SQ（20 題）
# =====================================================================
T = 'cro'

# SQ1 易
tb, yg, per, amp = 0.1e-3, 50, 5, 2
Tp = per * tb
f = 1 / Tp
sq(1, r'一個信號產生器接到示波器，屏幕上的波形及示波器的設定如下圖所示。',
   r'A signal generator is connected to a CRO. The trace and the CRO settings are shown below.',
   [P(2, 2, r'求信號的周期。', r'Find the period of the signal.',
      r'一個完整波佔 5 格 \quad 1M\\$T=5\times0.1=0.5$ ms \quad 1A', r'One complete wave occupies 5 div \quad 1M\\$T=5\times0.1=0.5$ ms \quad 1A', '1M+1A'),
    P(1, 2, r'求信號的頻率。', r'Find the frequency of the signal.',
      r'$f=\dfrac{1}{0.5\times10^{-3}}=%s$ Hz \quad 1A' % g(f), r'$f=\dfrac{1}{0.5\times10^{-3}}=%s$ Hz \quad 1A' % g(f), '1A'),
    P(1, 2, r'求信號的峰值電壓。', r'Find the peak voltage of the signal.',
      r'$2\times50=%s$ mV \quad 1A' % g(amp * yg), r'$2\times50=%s$ mV \quad 1A' % g(amp * yg), '1A')],
   **figs(fig1, [W(per=per, amp=amp)], '0.1 ms/div', '50 mV/div'))

# SQ2 易：方波
tb, yg, per, amp = 2e-3, 0.5, 2.5, 3
f = 1 / (per * tb)
sq(1, r'一個方波信號顯示在示波器上，波形及示波器的設定如下圖所示。',
   r'A square-wave signal is displayed on a CRO. The trace and the CRO settings are shown below.',
   [P(2, 3, r'求信號的頻率。', r'Find the frequency of the signal.',
      r'$T=2.5\times2=5$ ms \quad 1M\\$f=\dfrac{1}{0.005}=%s$ Hz \quad 1A' % g(f), r'$T=2.5\times2=5$ ms \quad 1M\\$f=\dfrac{1}{0.005}=%s$ Hz \quad 1A' % g(f), '1M+1A'),
    P(1, 2, r'求信號的峰值電壓。', r'Find the peak voltage of the signal.',
      r'$3\times0.5=%s$ V \quad 1A' % sf(amp * yg, 2), r'$3\times0.5=%s$ V \quad 1A' % sf(amp * yg, 2), '1A'),
    P(2, 2, r'信號不變，只把 Y 增益調至 1 V/div。描述新的波形。', r'With the signal unchanged, only the Y-gain is changed to 1 V/div. Describe the new trace.',
      r'一個完整波仍佔 2.5 格（周期不變） \quad 1\\高度減半：在中線上方及下方各 1.5 格 \quad 1',
      r'One complete wave still occupies 2.5 div (period unchanged) \quad 1\\The height is halved: 1.5 div above and below the centre line \quad 1', '1+1')],
   **figs(fig1, [W('sq', per=per, amp=amp)], '2 ms/div', '0.5 V/div'))

# SQ3 易：在方格畫波形
f, V, tb, yg = 400, 3.0, 0.5e-3, 1
n = 1 / f / tb
sq(1, r'一個頻率為 400 Hz、峰值電壓為 3.0 V 的正弦信號輸入示波器，時基設定為 0.5 ms/div，Y 增益設定為 1 V/div。下圖是示波器的屏幕（寬 10 格）。',
   r'A sinusoidal signal of frequency 400 Hz and peak voltage 3.0 V is fed into a CRO. The time base is set at 0.5 ms/div and the Y-gain at 1 V/div. The figure shows the CRO screen (10 div wide).',
   [P(2, 2, r'一個完整波在屏幕上佔多少格？', r'How many divisions does one complete wave occupy on the screen?',
      r'$T=\dfrac{1}{400}=2.5$ ms \quad 1M\\$\dfrac{2.5}{0.5}=%s$ 格 \quad 1A' % g(n), r'$T=\dfrac{1}{400}=2.5$ ms \quad 1M\\$\dfrac{2.5}{0.5}=%s$ div \quad 1A' % g(n), '1M+1A'),
    P(1, 1, r'波峰在中線上方多少格？', r'How many divisions above the centre line are the crests?',
      r'$\dfrac{3.0}{1}=3$ 格 \quad 1A', r'$\dfrac{3.0}{1}=3$ div \quad 1A', '1A'),
    P(2, 0, r'在屏幕上畫出波形（由屏幕左邊中線開始）。', r'Draw the trace on the screen (starting from the centre line at the left edge).',
      r'正弦波形，一個完整波佔 5 格（共 2 個完整波） \quad 1\\波峰和波谷在中線上下 3 格 \quad 1',
      r'A sine curve with one complete wave in 5 div (2 complete waves in total) \quad 1\\Crests and troughs 3 div above and below the centre line \quad 1', '1+1')],
   **figs(blank, '0.5 ms/div', '1 V/div'))

# SQ4 易：時基關掉
L4, yg4 = 5, 2
V4 = L4 / 2 * yg4
f4 = 250
sq(1, r'一個交流信號接到示波器，Y 增益為 2 V/div。把時基關掉，屏幕上顯示一條長 5 格的垂直線，如下圖所示。',
   r'An a.c. signal is connected to a CRO with the Y-gain at 2 V/div. With the time base switched off, a vertical line 5 div long is shown on the screen, as shown below.',
   [P(2, 2, r'求信號的峰值電壓。', r'Find the peak voltage of the signal.',
      r'峰值對應線長的一半，即 2.5 格 \quad 1M\\$2.5\times2=%s$ V \quad 1A' % g(V4), r'The peak corresponds to half the line, i.e. 2.5 div \quad 1M\\$2.5\times2=%s$ V \quad 1A' % g(V4), '1M+1A'),
    P(1, 2, r'解釋為何屏幕上只見一條垂直線。', r'Explain why only a vertical line is seen on the screen.',
      r'時基關掉，光點不會橫向移動，只隨電壓上下移動 \quad 1', r'With the time base off, the spot does not move sideways; it only moves up and down with the voltage \quad 1', '1'),
    P(2, 2, r'信號的頻率為 250 Hz。把時基開啟並設定為 1 ms/div，描述屏幕上的波形。', r'The frequency of the signal is 250 Hz. The time base is switched on and set at 1 ms/div. Describe the trace on the screen.',
      r'一個完整波佔 $\dfrac{4\text{ ms}}{1}=4$ 格（屏幕上有 2.5 個完整波） \quad 1\\波峰在中線上方 2.5 格 \quad 1',
      r'One complete wave occupies $\dfrac{4\text{ ms}}{1}=4$ div (2.5 waves on the screen) \quad 1\\Crests 2.5 div above the centre line \quad 1', '1+1')],
   **figs(fig1, [W('vline', amp=2.5)], None, '2 V/div', off=True))

# SQ5 易：兩個信號
tb, yg = 0.25e-3, 0.2
fP, fQ = 1 / (4 * tb), 1 / (2 * tb)
sq(1, r'兩個信號 P（實線）和 Q（虛線）以相同設定顯示在同一示波器上，如下圖所示。',
   r'Two signals P (solid line) and Q (dashed line) are displayed on the same CRO with the same settings, as shown below.',
   [P(3, 3, r'求 P 和 Q 的頻率。', r'Find the frequencies of P and Q.',
      r'$T_P=4\times0.25=1.0$ ms，$f_P=%s$ Hz \quad 1M+1A\\$T_Q=2\times0.25=0.5$ ms，$f_Q=%s$ Hz \quad 1A' % (g(fP), g(fQ)),
      r'$T_P=4\times0.25=1.0$ ms, $f_P=%s$ Hz \quad 1M+1A\\$T_Q=2\times0.25=0.5$ ms, $f_Q=%s$ Hz \quad 1A' % (g(fP), g(fQ)), '1M+1A+1A'),
    P(2, 2, r'求 P 和 Q 的峰值電壓。', r'Find the peak voltages of P and Q.',
      r'P：$3\times0.2=%s$ V \quad 1A\\Q：$1.5\times0.2=%s$ V \quad 1A' % (sf(0.6, 2), sf(0.3, 2)),
      r'P: $3\times0.2=%s$ V \quad 1A\\Q: $1.5\times0.2=%s$ V \quad 1A' % (sf(0.6, 2), sf(0.3, 2)), '1A+1A')],
   **figs(fig1, [W(per=4, amp=3), W(per=2, amp=1.5, st='thick,dashed')], '0.25 ms/div', '0.2 V/div'))

# SQ6 中：咪高峰聲音
tb, per = 0.5e-3, 3
Tp = per * tb
f = 1 / Tp
lam = V_AIR / f
sq(2, r'一個咪高峰把揚聲器發出的聲音輸入示波器，屏幕上的波形如下圖所示。聲音在空氣中的速率為 340 m s$^{-1}$。',
   r'A microphone feeds the sound from a loudspeaker into a CRO. The trace is shown below. The speed of sound in air is 340 m s$^{-1}$.',
   [P(2, 2, r'求聲音的頻率。', r'Find the frequency of the sound.',
      r'$T=3\times0.5=1.5$ ms \quad 1M\\$f=\dfrac{1}{1.5\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3), r'$T=3\times0.5=1.5$ ms \quad 1M\\$f=\dfrac{1}{1.5\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3), '1M+1A'),
    P(2, 2, r'求聲音在空氣中的波長。', r'Find the wavelength of the sound in air.',
      r'$\lambda=\dfrac{v}{f}=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(f, 3), sf(lam, 2)), r'$\lambda=\dfrac{v}{f}=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(f, 3), sf(lam, 2)), '1M+1A'),
    P(2, 2, r'揚聲器的聲音變得較響，但音調不變，示波器設定不變。描述波形的改變。', r'The sound from the loudspeaker becomes louder with the same pitch; the CRO settings are unchanged. Describe the change in the trace.',
      r'波形變高（振幅增大） \quad 1\\一個完整波仍佔 3 格 \quad 1', r'The trace becomes taller (larger amplitude) \quad 1\\One complete wave still occupies 3 div \quad 1', '1+1')],
   **figs(fig1, [W(per=per, amp=2)], '0.5 ms/div', '20 mV/div'))
assert sf(lam, 2) == '0.51'

# SQ7 中：選設定
f7, V7 = 2500, 0.35
T7 = 1 / f7
tbs, ygs = (0.05e-3, 0.1e-3, 0.2e-3, 0.5e-3), (0.05, 0.1, 0.2, 0.5)
waves = {t: 10 * t / T7 for t in tbs}
okt = [t for t in tbs if 2 <= waves[t] <= 4]
oky = [y for y in ygs if V7 / y <= 4]
sq(2, r'一名學生要用示波器顯示一個頻率為 2.5 kHz、峰值電壓為 0.35 V 的正弦信號。屏幕寬 10 格，中線上方及下方各有 4 格。可選的時基有 0.05、0.1、0.2 及 0.5 ms/div；可選的 Y 增益有 0.05、0.1、0.2 及 0.5 V/div。他希望屏幕上顯示 2 至 4 個完整波，而且整個波形在屏幕內並盡量高。',
   r'A student wants to display a sinusoidal signal of frequency 2.5 kHz and peak voltage 0.35 V on a CRO. The screen is 10 div wide with 4 div above and 4 div below the centre line. The available time bases are 0.05, 0.1, 0.2 and 0.5 ms/div; the available Y-gains are 0.05, 0.1, 0.2 and 0.5 V/div. He wants 2 to 4 complete waves on the screen, with the whole trace on the screen and as tall as possible.',
   [P(2, 3, r'他應選哪一個時基？試以計算支持答案。', r'Which time base should he choose? Support your answer with calculation.',
      r'$T=\dfrac{1}{2500}=0.4$ ms \quad 1M\\0.1 ms/div：屏幕代表 1.0 ms，有 2.5 個完整波（0.05 ms/div 只有 1.25 個，0.2 ms/div 有 5 個），所以選 0.1 ms/div \quad 1A',
      r'$T=\dfrac{1}{2500}=0.4$ ms \quad 1M\\0.1 ms/div: the screen covers 1.0 ms, giving 2.5 complete waves (0.05 ms/div gives only 1.25, 0.2 ms/div gives 5), so choose 0.1 ms/div \quad 1A', '1M+1A'),
    P(2, 3, r'他應選哪一個 Y 增益？試以計算支持答案。', r'Which Y-gain should he choose? Support your answer with calculation.',
      r'0.05 V/div：波峰高 $\dfrac{0.35}{0.05}=7$ 格，超出屏幕 \quad 1M\\0.1 V/div：3.5 格，在屏幕內而最高，所以選 0.1 V/div \quad 1A',
      r'0.05 V/div: crest height $\dfrac{0.35}{0.05}=7$ div, off the screen \quad 1M\\0.1 V/div: 3.5 div, on the screen and the tallest, so choose 0.1 V/div \quad 1A', '1M+1A')])
assert okt == [0.1e-3] and max(oky) == 0.5 and min(oky) == 0.1

# SQ8 中：由頻率推時基
f8, per8 = 1250, 4
tb8 = 1 / f8 / per8
sq(2, r'一個信號產生器設定為輸出 1250 Hz 的正弦信號，並接到示波器，屏幕上的波形如下圖所示，但時基的設定未知。',
   r'A signal generator is set to give a 1250 Hz sinusoidal signal and is connected to a CRO. The trace is shown below, but the time-base setting is unknown.',
   [P(2, 2, r'求時基的設定。', r'Find the time-base setting.',
      r'$T=\dfrac{1}{1250}=0.8$ ms \quad 1M\\一個完整波佔 4 格，時基 $=\dfrac{0.8}{4}=%s$ ms/div \quad 1A' % sf(tb8 * 1e3, 2),
      r'$T=\dfrac{1}{1250}=0.8$ ms \quad 1M\\One wave occupies 4 div, so time base $=\dfrac{0.8}{4}=%s$ ms/div \quad 1A' % sf(tb8 * 1e3, 2), '1M+1A'),
    P(2, 2, r'信號產生器的頻率改為 2500 Hz，示波器設定不變。一個完整波佔多少格？屏幕上有多少個完整波？', r'The frequency of the signal generator is changed to 2500 Hz with the CRO settings unchanged. How many divisions does one complete wave occupy? How many complete waves are shown?',
      r'$T=0.4$ ms，佔 $\dfrac{0.4}{0.2}=2$ 格 \quad 1A\\$\dfrac{10}{2}=5$ 個完整波 \quad 1A', r'$T=0.4$ ms, occupying $\dfrac{0.4}{0.2}=2$ div \quad 1A\\$\dfrac{10}{2}=5$ complete waves \quad 1A', '1A+1A'),
    P(1, 2, r'一名學生說：「把時基的數值調大，信號的頻率就會降低。」這說法是否正確？解釋。', r'A student says, "Increasing the time-base value lowers the frequency of the signal." Is this correct? Explain.',
      r'不正確：時基只改變每格代表的時間（波形在屏幕上的疏密），信號的頻率由信號產生器決定，不變 \quad 1',
      r'Incorrect: the time base only changes the time represented by each division (how spread out the trace looks); the frequency is set by the signal generator and is unchanged \quad 1', '1')],
   **figs(fig1, [W(per=per8, amp=2.5)], None, '1 V/div'))
assert abs(tb8 - 0.2e-3) < 1e-12

# SQ9 中：數據表
tb9 = 0.5e-3
fs9 = [200, 250, 400, 500]
ds9 = [1 / f / tb9 for f in fs9]
sq(2, r'一名學生把信號產生器接到示波器，時基固定為某一設定。他改變信號的頻率 $f$，並記錄一個完整波在屏幕上佔的格數 $n$，結果如下表。',
   r'A student connects a signal generator to a CRO with the time base fixed at a certain setting. He varies the frequency $f$ of the signal and records the number of divisions $n$ occupied by one complete wave. The results are shown in the table.',
   [P(2, 3, r'利用表中數據，證明 $n$ 與 $f$ 成反比。', r'Use the data in the table to show that $n$ is inversely proportional to $f$.',
      r'計算 $f\times n$：%s（Hz div） \quad 1\\乘積不變，所以 $n\propto\dfrac{1}{f}$ \quad 1' % '、'.join(g(f * d) for f, d in zip(fs9, ds9)),
      r'Calculate $f\times n$: %s (Hz div) \quad 1\\The product is constant, so $n\propto\dfrac{1}{f}$ \quad 1' % ', '.join(g(f * d) for f, d in zip(fs9, ds9)), '1+1'),
    P(2, 2, r'求時基的設定。', r'Find the time-base setting.',
      r'$n\times\text{時基}=T=\dfrac{1}{f}$，時基 $=\dfrac{1}{fn}=\dfrac{1}{2000}$ \quad 1M\\$=%s$ ms/div \quad 1A' % sf(tb9 * 1e3, 2),
      r'$n\times\text{time base}=T=\dfrac{1}{f}$, time base $=\dfrac{1}{fn}=\dfrac{1}{2000}$ \quad 1M\\$=%s$ ms/div \quad 1A' % sf(tb9 * 1e3, 2), '1M+1A'),
    P(1, 2, r'預測當 $f=800$ Hz 時的 $n$。', r'Predict $n$ when $f=800$ Hz.',
      r'$n=\dfrac{2000}{800}=%s$ \quad 1A' % g(2000 / 800), r'$n=\dfrac{2000}{800}=%s$ \quad 1A' % g(2000 / 800), '1A')],
   fig=table([(r'$f$ / Hz', [str(x) for x in fs9]), (r'$n$ / div', [g(x) for x in ds9])]))
assert all(abs(f * d - 2000) < 1e-9 for f, d in zip(fs9, ds9))

# SQ10 中：Y 增益太小
tb, yg, per, amp = 1e-3, 5, 2.5, 3.6
V = amp * yg
f = 1 / (per * tb)
sq(2, r'一個咪高峰把一個樂音輸入示波器，屏幕上的波形及設定如下圖所示。',
   r'A microphone feeds a musical note into a CRO. The trace and the settings are shown below.',
   [P(1, 2, r'求信號的峰值電壓。', r'Find the peak voltage of the signal.',
      r'$3.6\times5=%s$ mV \quad 1A' % g(V), r'$3.6\times5=%s$ mV \quad 1A' % g(V), '1A'),
    P(2, 2, r'求樂音的頻率。', r'Find the frequency of the note.',
      r'$T=2.5\times1=2.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), r'$T=2.5\times1=2.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), '1M+1A'),
    P(2, 3, r'一名學生想把波形放大，把 Y 增益調至 2 mV/div。解釋為何這樣做不適當。', r'A student wants to enlarge the trace and changes the Y-gain to 2 mV/div. Explain why this is not suitable.',
      r'波峰高度變為 $\dfrac{18}{2}=9$ 格 \quad 1\\超出屏幕（中線上方只有 4 格），波峰和波谷看不到，不能讀出振幅 \quad 1',
      r'The crest height becomes $\dfrac{18}{2}=9$ div \quad 1\\This exceeds the screen (only 4 div above the centre line), so the crests and troughs are cut off and the amplitude cannot be read \quad 1', '1+1')],
   **figs(fig1, [W(per=per, amp=amp)], '1 ms/div', '5 mV/div'))
assert g(V) == '18'

# SQ11 中：兩個屏幕推設定
tbA, ygA, pA, aA = 0.5e-3, 2, 4, 1.5
pB, aB = 8, 3
fA = 1 / (pA * tbA)
VA = aA * ygA
tbB = 1 / fA / pB
ygB = VA / aB
sq(2, r'同一個信號先後以兩組不同設定在示波器上顯示，得到屏幕 X 和屏幕 Y 的波形，如下圖所示。屏幕 X 的設定已在圖中標示。',
   r'The same signal is displayed on a CRO with two different sets of settings, giving the traces on screen X and screen Y shown below. The settings for screen X are marked.',
   [P(2, 2, r'求信號的頻率及峰值電壓。', r'Find the frequency and the peak voltage of the signal.',
      r'$T=4\times0.5=2$ ms，$f=%s$ Hz \quad 1A\\峰值電壓 $=1.5\times2=%s$ V \quad 1A' % (g(fA), g(VA)),
      r'$T=4\times0.5=2$ ms, $f=%s$ Hz \quad 1A\\Peak voltage $=1.5\times2=%s$ V \quad 1A' % (g(fA), g(VA)), '1A+1A'),
    P(2, 2, r'求屏幕 Y 的時基設定。', r'Find the time-base setting for screen Y.',
      r'一個完整波佔 8 格 \quad 1M\\時基 $=\dfrac{2}{8}=%s$ ms/div \quad 1A' % sf(tbB * 1e3, 2), r'One wave occupies 8 div \quad 1M\\time base $=\dfrac{2}{8}=%s$ ms/div \quad 1A' % sf(tbB * 1e3, 2), '1M+1A'),
    P(2, 2, r'求屏幕 Y 的 Y 增益設定。', r'Find the Y-gain setting for screen Y.',
      r'波峰高 3 格 \quad 1M\\Y 增益 $=\dfrac{3}{3}=%s$ V/div \quad 1A' % g(ygB), r'Crest height 3 div \quad 1M\\Y-gain $=\dfrac{3}{3}=%s$ V/div \quad 1A' % g(ygB), '1M+1A')],
   **figs(fig2, [('X', [W(per=pA, amp=aA)], '0.5 ms/div', '2 V/div'), ('Y', [W(per=pB, amp=aB)], None, None)]))

# SQ12 中：方波，頻率及時基同時改變
tb, yg, per, amp = 20e-3, 2, 5, 2.5
f = 1 / (per * tb)
sq(2, r'一個低頻方波信號顯示在示波器上，波形及設定如下圖所示。',
   r'A low-frequency square-wave signal is displayed on a CRO. The trace and the settings are shown below.',
   [P(2, 2, r'求信號的頻率。', r'Find the frequency of the signal.',
      r'$T=5\times20=100$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), r'$T=5\times20=100$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), '1M+1A'),
    P(1, 2, r'求信號的峰值電壓。', r'Find the peak voltage of the signal.',
      r'$2.5\times2=%s$ V \quad 1A' % sf(amp * yg, 2), r'$2.5\times2=%s$ V \quad 1A' % sf(amp * yg, 2), '1A'),
    P(2, 3, r'信號的頻率加倍至 20 Hz，同時把時基調至 10 ms/div。波形會怎樣改變？解釋。', r'The frequency of the signal is doubled to 20 Hz and the time base is changed to 10 ms/div at the same time. How does the trace change? Explain.',
      r'新周期 50 ms，佔 $\dfrac{50}{10}=5$ 格 \quad 1\\與原來相同，所以波形看來沒有改變 \quad 1',
      r'New period 50 ms, occupying $\dfrac{50}{10}=5$ div \quad 1\\This is the same as before, so the trace looks unchanged \quad 1', '1+1')],
   **figs(fig1, [W('sq', per=per, amp=amp)], '20 ms/div', '2 V/div'))

# SQ13 難：學生計波長的錯誤
tb, per = 0.2e-3, 4
f = 1 / (per * tb)
lam = V_AIR / f
lam_w = V_AIR * tb
f2 = V_AIR / 0.17
n2 = 1 / f2 / tb
sq(3, r'一名學生用咪高峰把揚聲器發出的聲音輸入示波器，屏幕上的波形如下圖所示。聲音在空氣中的速率為 340 m s$^{-1}$。他寫：「波長 $=340\times(0.2\times10^{-3})=0.068$ m」。',
   r'A student uses a microphone to feed the sound from a loudspeaker into a CRO. The trace is shown below. The speed of sound in air is 340 m s$^{-1}$. He writes: "wavelength $=340\times(0.2\times10^{-3})=0.068$ m".',
   [P(1, 2, r'指出學生的錯誤。', r'Point out the student’s mistake.',
      r'他把時基（每格的時間 0.2 ms）當作周期；周期應為一個完整波所佔的時間 \quad 1',
      r'He used the time base (0.2 ms per division) as the period; the period is the time for one complete wave \quad 1', '1'),
    P(2, 3, r'求聲音的正確波長。', r'Find the correct wavelength of the sound.',
      r'$T=4\times0.2=0.8$ ms，$f=%s$ Hz \quad 1M\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (g(f), g(f), sf(lam, 3)),
      r'$T=4\times0.2=0.8$ ms, $f=%s$ Hz \quad 1M\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (g(f), g(f), sf(lam, 3)), '1M+1A'),
    P(2, 3, r'揚聲器的頻率其後改變，令聲音在空氣中的波長變為 0.17 m。示波器設定不變，一個完整波佔多少格？', r'The frequency of the loudspeaker is then changed so that the wavelength in air becomes 0.17 m. With the CRO settings unchanged, how many divisions does one complete wave occupy?',
      r'$f=\dfrac{340}{0.17}=%s$ Hz，$T=0.5$ ms \quad 1M\\$\dfrac{0.5}{0.2}=%s$ 格 \quad 1A' % (g(f2), g(n2)),
      r'$f=\dfrac{340}{0.17}=%s$ Hz, $T=0.5$ ms \quad 1M\\$\dfrac{0.5}{0.2}=%s$ div \quad 1A' % (g(f2), g(n2)), '1M+1A')],
   **figs(fig1, [W(per=per, amp=2)], '0.2 ms/div', '10 mV/div'))
assert abs(lam_w - 0.068) < 1e-12 and abs(n2 - 2.5) < 1e-9

# SQ14 難：恢復原來外觀
f0, V0, tb0, y0 = 250, 1.0, 1e-3, 0.5
n0, h0 = 1 / f0 / tb0, V0 / y0
f1_, V1 = 500, 2.0
n1u, h1u = 1 / f1_ / tb0, V1 / y0
tb1, y1 = 1 / f1_ / n0, V1 / h0
sq(3, r'一個頻率為 250 Hz、峰值電壓為 1.0 V 的正弦信號顯示在示波器上，時基為 1 ms/div，Y 增益為 0.5 V/div。屏幕中線上方及下方各有 4 格。',
   r'A sinusoidal signal of frequency 250 Hz and peak voltage 1.0 V is displayed on a CRO with the time base at 1 ms/div and the Y-gain at 0.5 V/div. The screen has 4 div above and 4 div below the centre line.',
   [P(2, 2, r'一個完整波佔多少格？波峰在中線上方多少格？', r'How many divisions does one complete wave occupy? How many divisions above the centre line are the crests?',
      r'$T=4$ ms，佔 %s 格 \quad 1A\\$\dfrac{1.0}{0.5}=%s$ 格 \quad 1A' % (g(n0), g(h0)), r'$T=4$ ms, occupying %s div \quad 1A\\$\dfrac{1.0}{0.5}=%s$ div \quad 1A' % (g(n0), g(h0)), '1A+1A'),
    P(2, 3, r'信號改為 500 Hz、峰值電壓 2.0 V，示波器設定不變。描述新的波形。', r'The signal is changed to 500 Hz with peak voltage 2.0 V; the CRO settings are unchanged. Describe the new trace.',
      r'一個完整波佔 %s 格（屏幕上有 5 個完整波） \quad 1\\波峰高 %s 格，剛到達屏幕邊緣 \quad 1' % (g(n1u), g(h1u)),
      r'One wave occupies %s div (5 complete waves on the screen) \quad 1\\Crests %s div high, just reaching the edge of the screen \quad 1' % (g(n1u), g(h1u)), '1+1'),
    P(2, 3, r'要令 (b) 的波形看來與 (a) 的完全一樣，時基和 Y 增益應分別調至甚麼數值？', r'To make the trace in (b) look exactly the same as that in (a), what values should the time base and the Y-gain be changed to?',
      r'時基：$\dfrac{2\text{ ms}}{4}=%s$ ms/div \quad 1A\\Y 增益：$\dfrac{2.0}{2}=%s$ V/div \quad 1A' % (sf(tb1 * 1e3, 2), g(y1)),
      r'Time base: $\dfrac{2\text{ ms}}{4}=%s$ ms/div \quad 1A\\Y-gain: $\dfrac{2.0}{2}=%s$ V/div \quad 1A' % (sf(tb1 * 1e3, 2), g(y1)), '1A+1A')])
assert n0 == 4 and h0 == 2 and n1u == 2 and h1u == 4

# SQ15 難：頻率範圍
tb15 = 0.2e-3
span = 10 * tb15
fmin, fmax = 2 / span, 5 / span
f15 = 6000
T15 = 1 / f15
c15 = {t: 10 * t / T15 for t in (0.02e-3, 0.05e-3, 0.1e-3, 0.2e-3)}
ok15 = [t for t, n in c15.items() if 2 <= n <= 5]
sq(3, r'示波器的時基設定為 0.2 ms/div，屏幕寬 10 格。一名學生希望屏幕上顯示最少 2 個、最多 5 個完整波。',
   r'The time base of a CRO is set at 0.2 ms/div and the screen is 10 div wide. A student wants at least 2 and at most 5 complete waves to be shown on the screen.',
   [P(1, 1, r'屏幕由左至右代表多少時間？', r'What time does the screen represent from left to right?',
      r'$10\times0.2=2.0$ ms \quad 1A', r'$10\times0.2=2.0$ ms \quad 1A', '1A'),
    P(2, 3, r'求符合要求的信號頻率範圍。', r'Find the range of signal frequencies that meets the requirement.',
      r'2 個完整波：$T=1.0$ ms，$f=%s$ Hz；5 個完整波：$T=0.4$ ms，$f=%s$ Hz \quad 1M\\範圍：%s Hz 至 %s Hz \quad 1A' % (g(fmin), g(fmax), g(fmin), g(fmax)),
      r'2 waves: $T=1.0$ ms, $f=%s$ Hz; 5 waves: $T=0.4$ ms, $f=%s$ Hz \quad 1M\\Range: %s Hz to %s Hz \quad 1A' % (g(fmin), g(fmax), g(fmin), g(fmax)), '1M+1A'),
    P(2, 3, r'另一個信號的頻率為 6.0 kHz。在可選的時基 0.02、0.05、0.1 及 0.2 ms/div 中，選出一個合適的設定，令屏幕上同樣顯示 2 至 5 個完整波，並以計算支持答案。', r'Another signal has a frequency of 6.0 kHz. From the available time bases 0.02, 0.05, 0.1 and 0.2 ms/div, choose a suitable setting so that 2 to 5 complete waves are again shown on the screen, and support your answer with calculation.',
      r'$T=\dfrac{1}{6000}=%s$ ms；0.1 ms/div 時有 $\dfrac{1.0}{%s}\approx%s$ 個，太多；0.02 ms/div 時只有 $\dfrac{0.2}{%s}\approx%s$ 個，太少 \quad 1M\\0.05 ms/div：$\dfrac{0.5}{%s}\approx%s$ 個，符合 \quad 1A' % (sf(T15 * 1e3), sf(T15 * 1e3), g(c15[0.1e-3]), sf(T15 * 1e3), g(c15[0.02e-3], 2), sf(T15 * 1e3), g(c15[0.05e-3])),
      r'$T=\dfrac{1}{6000}=%s$ ms; at 0.1 ms/div there are $\dfrac{1.0}{%s}\approx%s$ waves, too many; at 0.02 ms/div there are only $\dfrac{0.2}{%s}\approx%s$ waves, too few \quad 1M\\0.05 ms/div: $\dfrac{0.5}{%s}\approx%s$ waves, suitable \quad 1A' % (sf(T15 * 1e3), sf(T15 * 1e3), g(c15[0.1e-3]), sf(T15 * 1e3), g(c15[0.02e-3], 2), sf(T15 * 1e3), g(c15[0.05e-3])), '1M+1A')])
assert fmin == 1000 and fmax == 2500 and ok15 == [0.05e-3] and g(c15[0.05e-3]) == '3' and g(c15[0.1e-3]) == '6' and g(c15[0.02e-3], 2) == '1.2' and sf(T15 * 1e3) == '0.167'

# SQ16 中：超聲波
tb, per = 10e-6, 4
f = 1 / (tb * per)
lam = V_AIR / f
sq(2, r'一個接收器把超聲波發射器發出的信號輸入示波器，屏幕上的波形如下圖所示。聲音在空氣中的速率為 340 m s$^{-1}$。',
   r'A receiver feeds the signal from an ultrasonic transmitter into a CRO. The trace is shown below. The speed of sound in air is 340 m s$^{-1}$.',
   [P(2, 2, r'求超聲波的頻率。', r'Find the frequency of the ultrasound.',
      r'$T=4\times10=40$ %s \quad 1M\\$f=\dfrac{1}{40\times10^{-6}}=%s$ Hz \quad 1A' % (US, hzm(f)), r'$T=4\times10=40$ %s \quad 1M\\$f=\dfrac{1}{40\times10^{-6}}=%s$ Hz \quad 1A' % (US, hzm(f)), '1M+1A'),
    P(2, 2, r'求超聲波在空氣中的波長。', r'Find the wavelength of the ultrasound in air.',
      r'$\lambda=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (hzm(f), sf(lam, 3), sf(lam * 1e3, 3)), r'$\lambda=\dfrac{340}{%s}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (hzm(f), sf(lam, 3), sf(lam * 1e3, 3)), '1M+1A'),
    P(2, 3, r'若錯誤地把時基設定為 1 ms/div，屏幕上會看到甚麼？解釋。', r'If the time base is wrongly set at 1 ms/div, what would be seen on the screen? Explain.',
      r'每格代表 1 ms，內有 25 個完整波（全屏 250 個） \quad 1\\波形擠在一起，只見一條光帶，不能分辨個別波 \quad 1',
      r'Each division represents 1 ms and contains 25 complete waves (250 across the screen) \quad 1\\The waves are crowded together and appear as a bright band; individual waves cannot be seen \quad 1', '1+1')],
   **figs(fig1, [W(per=per, amp=2.5)], '10 ' + US + '/div', '0.1 V/div'))
assert g(f) == '25000'

# SQ17 易：低壓交流電源
tb, yg, per, amp = 5e-3, 2, 4, 3
f = 1 / (per * tb)
sq(1, r'一個低壓交流電源接到示波器，屏幕上的波形及設定如下圖所示。',
   r'A low-voltage a.c. supply is connected to a CRO. The trace and the settings are shown below.',
   [P(2, 2, r'求交流電源的頻率。', r'Find the frequency of the a.c. supply.',
      r'$T=4\times5=20$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), r'$T=4\times5=20$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f), '1M+1A'),
    P(1, 1, r'求峰值電壓。', r'Find the peak voltage.',
      r'$3\times2=%s$ V \quad 1A' % g(amp * yg), r'$3\times2=%s$ V \quad 1A' % g(amp * yg), '1A'),
    P(1, 1, r'屏幕上共有多少個完整波？', r'How many complete waves are shown on the screen?',
      r'$\dfrac{10}{4}=2.5$，即 2 個完整波 \quad 1A', r'$\dfrac{10}{4}=2.5$, i.e. 2 complete waves \quad 1A', '1A')],
   **figs(fig1, [W(per=per, amp=amp)], '5 ms/div', '2 V/div'))

# SQ18 中：學生讀數錯誤
tb, yg, per, amp = 0.5e-3, 0.4, 4, 2.5
f = 1 / (per * tb)
sq(2, r'下圖顯示示波器上的一個波形及設定。一名學生寫：「周期 $=2\times0.5=1.0$ ms；峰值電壓 $=5\times0.4=2.0$ V。」',
   r'The figure shows a trace on a CRO and the settings. A student writes: "period $=2\times0.5=1.0$ ms; peak voltage $=5\times0.4=2.0$ V."',
   [P(2, 2, r'指出學生在兩個計算中各犯了甚麼錯誤。', r'Point out the mistake the student made in each calculation.',
      r'周期：他只計了半個波（2 格），一個完整波應佔 4 格 \quad 1\\峰值電壓：他用了波峰至波谷的 5 格，應用中線至波峰的 2.5 格 \quad 1',
      r'Period: he counted only half a wave (2 div); one complete wave occupies 4 div \quad 1\\Peak voltage: he used the 5 div from crest to trough instead of the 2.5 div from the centre line to a crest \quad 1', '1+1'),
    P(3, 3, r'求信號正確的周期、頻率及峰值電壓。', r'Find the correct period, frequency and peak voltage of the signal.',
      r'$T=4\times0.5=2.0$ ms \quad 1A\\$f=%s$ Hz \quad 1A\\峰值電壓 $=2.5\times0.4=%s$ V \quad 1A' % (g(f), sf(amp * yg, 2)),
      r'$T=4\times0.5=2.0$ ms \quad 1A\\$f=%s$ Hz \quad 1A\\Peak voltage $=2.5\times0.4=%s$ V \quad 1A' % (g(f), sf(amp * yg, 2)), '1A+1A+1A')],
   **figs(fig1, [W(per=per, amp=amp)], '0.5 ms/div', '0.4 V/div'))

# SQ19 難：兩組不同設定比較
tA, yA, pA, aA = 0.2e-3, 0.5, 5, 2
tB, yB, pB, aB = 0.5e-3, 0.2, 3, 3.5
fA, fB = 1 / (pA * tA), 1 / (pB * tB)
VA, VB = aA * yA, aB * yB
nB, hB = 1 / fB / tA, VB / yA
sq(3, r'信號 A 和信號 B 分別以不同設定在示波器上顯示，波形如下圖所示。',
   r'Signals A and B are displayed separately on a CRO with different settings, as shown below.',
   [P(2, 2, r'求 A 和 B 的頻率。', r'Find the frequencies of A and B.',
      r'$f_A=\dfrac{1}{5\times0.2\text{ ms}}=%s$ Hz \quad 1A\\$f_B=\dfrac{1}{3\times0.5\text{ ms}}=%s$ Hz \quad 1A' % (g(fA), sf(fB, 3)),
      r'$f_A=\dfrac{1}{5\times0.2\text{ ms}}=%s$ Hz \quad 1A\\$f_B=\dfrac{1}{3\times0.5\text{ ms}}=%s$ Hz \quad 1A' % (g(fA), sf(fB, 3)), '1A+1A'),
    P(2, 2, r'哪一個信號的峰值電壓較大？以計算支持答案。', r'Which signal has the larger peak voltage? Support your answer with calculation.',
      r'A：$2\times0.5=%s$ V；B：$3.5\times0.2=%s$ V \quad 1M\\A 的峰值電壓較大（雖然 B 的波形看來較高） \quad 1A' % (sf(VA, 2), sf(VB, 2)),
      r'A: $2\times0.5=%s$ V; B: $3.5\times0.2=%s$ V \quad 1M\\A has the larger peak voltage (although B looks taller) \quad 1A' % (sf(VA, 2), sf(VB, 2)), '1M+1A'),
    P(2, 3, r'若 B 以 A 的設定（0.2 ms/div、0.5 V/div）顯示，一個完整波佔多少格？波峰高多少格？', r'If B is displayed with the settings of A (0.2 ms/div, 0.5 V/div), how many divisions does one complete wave occupy? How high are the crests?',
      r'$T_B=1.5$ ms，$\dfrac{1.5}{0.2}=%s$ 格 \quad 1A\\$\dfrac{0.70}{0.5}=%s$ 格 \quad 1A' % (sf(nB, 2), sf(hB, 2)),
      r'$T_B=1.5$ ms, $\dfrac{1.5}{0.2}=%s$ div \quad 1A\\$\dfrac{0.70}{0.5}=%s$ div \quad 1A' % (sf(nB, 2), sf(hB, 2)), '1A+1A')],
   **figs(fig2, [('A', [W(per=pA, amp=aA)], '0.2 ms/div', '0.5 V/div'), ('B', [W(per=pB, amp=aB)], '0.5 ms/div', '0.2 V/div')]))

# SQ20 中：畫波形再改頻率
f20, V20, tb20, yg20 = 1600, 0.12, 0.25e-3, 0.04
n20, h20 = 1 / f20 / tb20, V20 / yg20
fnew = 2 / (10 * tb20)
sq(2, r'一個頻率為 1.6 kHz、峰值電壓為 120 mV 的正弦信號輸入示波器，時基為 0.25 ms/div，Y 增益為 40 mV/div。下圖是示波器的屏幕（寬 10 格）。',
   r'A sinusoidal signal of frequency 1.6 kHz and peak voltage 120 mV is fed into a CRO with the time base at 0.25 ms/div and the Y-gain at 40 mV/div. The figure shows the CRO screen (10 div wide).',
   [P(2, 3, r'求一個完整波所佔的格數及波峰的高度（格）。', r'Find the number of divisions occupied by one complete wave and the height of the crests (in div).',
      r'$T=\dfrac{1}{1600}=0.625$ ms，$\dfrac{0.625}{0.25}=%s$ 格 \quad 1A\\$\dfrac{120}{40}=%s$ 格 \quad 1A' % (g(n20), g(h20)),
      r'$T=\dfrac{1}{1600}=0.625$ ms, $\dfrac{0.625}{0.25}=%s$ div \quad 1A\\$\dfrac{120}{40}=%s$ div \quad 1A' % (g(n20), g(h20)), '1A+1A'),
    P(2, 0, r'在屏幕上畫出波形（由屏幕左邊中線開始）。', r'Draw the trace on the screen (starting from the centre line at the left edge).',
      r'正弦波形，一個完整波佔 2.5 格（共 4 個完整波） \quad 1\\振幅 3 格 \quad 1', r'A sine curve with one wave in 2.5 div (4 complete waves) \quad 1\\Amplitude 3 div \quad 1', '1+1'),
    P(2, 2, r'信號的頻率其後改變，令屏幕上剛好顯示 2 個完整波，示波器設定不變。求新的頻率。', r'The frequency of the signal is then changed so that exactly 2 complete waves are shown, with the CRO settings unchanged. Find the new frequency.',
      r'屏幕代表 $10\times0.25=2.5$ ms，$T=1.25$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(fnew), r'The screen represents $10\times0.25=2.5$ ms, so $T=1.25$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(fnew), '1M+1A')],
   **figs(blank, '0.25 ms/div', '40 mV/div'))
assert n20 == 2.5 and abs(h20 - 3) < 1e-9 and fnew == 800

# =====================================================================
# char  SQ（10 題）
# =====================================================================
T = 'char'

# C-SQ1 易
tb = 0.5e-3
fX, fY = 1 / (4 * tb), 1 / (2 * tb)
sq(1, r'兩個樂音 X 和 Y 經同一個咪高峰以相同設定在示波器上顯示，波形如下圖所示，時基為 0.5 ms/div。',
   r'Two musical notes X and Y are displayed on a CRO through the same microphone with the same settings, as shown below. The time base is 0.5 ms/div.',
   [P(2, 2, r'哪一個樂音的音調較高？解釋。', r'Which note has the higher pitch? Explain.',
      r'Y \quad 1\\Y 一個完整波佔的格數較少，周期較短，頻率較高 \quad 1', r'Y \quad 1\\One wave of Y occupies fewer divisions, so its period is shorter and its frequency higher \quad 1', '1+1'),
    P(2, 2, r'哪一個樂音較響？解釋。', r'Which note is louder? Explain.',
      r'Y \quad 1\\Y 的振幅較大 \quad 1', r'Y \quad 1\\Y has the larger amplitude \quad 1', '1+1'),
    P(2, 2, r'求兩個樂音的頻率。', r'Find the frequencies of the two notes.',
      r'$f_X=\dfrac{1}{4\times0.5\text{ ms}}=%s$ Hz \quad 1A\\$f_Y=\dfrac{1}{2\times0.5\text{ ms}}=%s$ Hz \quad 1A' % (g(fX), g(fY)),
      r'$f_X=\dfrac{1}{4\times0.5\text{ ms}}=%s$ Hz \quad 1A\\$f_Y=\dfrac{1}{2\times0.5\text{ ms}}=%s$ Hz \quad 1A' % (g(fX), g(fY)), '1A+1A')],
   **figs(fig2, [('X', [W(per=4, amp=2)], '0.5 ms/div', None), ('Y', [W(per=2, amp=3)], '0.5 ms/div', None)]))

# C-SQ2 中：小提琴與長笛
sq(2, r'一把小提琴和一支長笛奏出同一個音符，經同一個咪高峰以相同設定在示波器上顯示，波形如下圖所示（X 為小提琴，Y 為長笛）。',
   r'A violin and a flute play the same musical note. The sounds are displayed on a CRO through the same microphone with the same settings, as shown below (X: violin, Y: flute).',
   [P(1, 2, r'從波形可見兩個樂音的音調有甚麼關係？', r'What does the trace show about the pitches of the two notes?',
      r'音調相同（一個完整波都佔 5 格，頻率相同） \quad 1', r'Same pitch (one wave of each occupies 5 div; same frequency) \quad 1', '1'),
    P(2, 2, r'聽眾能分辨出哪個聲音來自小提琴，哪個來自長笛。解釋原因。', r'A listener can tell which sound comes from the violin and which from the flute. Explain why.',
      r'兩者的音品不同 \quad 1\\因為波形（形狀）不同 \quad 1', r'They have different quality \quad 1\\because the waveforms (shapes) are different \quad 1', '1+1'),
    P(2, 2, r'小提琴手其後以同一音符拉得較響。描述小提琴的波形有甚麼改變。', r'The violinist then plays the same note more loudly. Describe how the trace of the violin changes.',
      r'振幅增大（波形較高） \quad 1\\一個完整波仍佔 5 格，形狀大致不變 \quad 1', r'The amplitude increases (taller trace) \quad 1\\One wave still occupies 5 div and the shape stays about the same \quad 1', '1+1')],
   **figs(fig2, [('X', [W('c1', per=5, amp=2.5)], None, None), ('Y', [W('sin', per=5, amp=2.5)], None, None)]))

# C-SQ3 中：音叉聲音衰減
tb, per = 1e-3, 2.5
f3 = 1 / (tb * per)
sq(2, r'一名學生敲擊一個音叉，再把它放在接到示波器的咪高峰前。下圖顯示其後一段時間內屏幕上的波形，時基為 1 ms/div。',
   r'A student strikes a tuning fork and holds it in front of a microphone connected to a CRO. The figure shows the trace over a period of time afterwards. The time base is 1 ms/div.',
   [P(2, 2, r'描述這段時間內聲音的響度怎樣改變，並解釋。', r'Describe how the loudness of the sound changes during this time, and explain.',
      r'越來越輕 \quad 1\\振幅逐漸減小 \quad 1', r'It becomes softer and softer \quad 1\\The amplitude decreases gradually \quad 1', '1+1'),
    P(2, 2, r'這段時間內聲音的音調有沒有改變？解釋。', r'Does the pitch of the sound change during this time? Explain.',
      r'沒有改變 \quad 1\\每個完整波佔的格數（周期）不變，頻率不變 \quad 1', r'No \quad 1\\Each wave occupies the same number of divisions (same period), so the frequency is unchanged \quad 1', '1+1'),
    P(2, 2, r'求音叉的頻率。', r'Find the frequency of the tuning fork.',
      r'$T=2.5\times1=2.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f3), r'$T=2.5\times1=2.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f3), '1M+1A')],
   **figs(fig1, [W(per=per, amp=3.5, tau=5.0)], '1 ms/div'))

# C-SQ4 中：結他弦
p0 = 6
p1 = p0 / 1.5
sq(2, r'一名學生撥動結他的一條弦，咪高峰把聲音輸入示波器，一個完整波佔 6 格。',
   r'A student plucks a guitar string, and a microphone feeds the sound into a CRO. One complete wave occupies 6 div.',
   [P(2, 2, r'他較用力地撥動同一條弦。聲音的響度和波形的振幅有甚麼改變？', r'He plucks the same string harder. How do the loudness of the sound and the amplitude of the trace change?',
      r'聲音較響 \quad 1\\振幅增大 \quad 1', r'The sound is louder \quad 1\\The amplitude increases \quad 1', '1+1'),
    P(1, 2, r'他用手指按住弦，令弦的振動部分變短，再撥動。音調有甚麼改變？', r'He presses the string with a finger so that the vibrating part is shorter, and plucks it again. How does the pitch change?',
      r'音調升高（頻率增加） \quad 1', r'The pitch rises (frequency increases) \quad 1', '1'),
    P(2, 2, r'按弦後聲音的頻率變為原來的 1.5 倍。若示波器設定不變，一個完整波佔多少格？', r'After pressing, the frequency becomes 1.5 times the original. With the CRO settings unchanged, how many divisions does one complete wave occupy?',
      r'周期變為原來的 $\dfrac{1}{1.5}$ \quad 1M\\$\dfrac{6}{1.5}=%s$ 格 \quad 1A' % g(p1), r'The period becomes $\dfrac{1}{1.5}$ of the original \quad 1M\\$\dfrac{6}{1.5}=%s$ div \quad 1A' % g(p1), '1M+1A')])

# C-SQ5 難：頻率漸升的聲音
tb = 0.2e-3
fa, fb = 1 / (2.5 * tb), 1 / (1.25 * tb)
sq(3, r'一個警報器發出的聲音經咪高峰在示波器上顯示，下圖顯示一段時間內的波形，時基為 0.2 ms/div。屏幕上第一個完整波約佔 2.5 格，最後一個完整波約佔 1.25 格。',
   r'The sound from an alarm is displayed on a CRO through a microphone. The figure shows the trace over a period of time; the time base is 0.2 ms/div. The first complete wave on the screen occupies about 2.5 div and the last one about 1.25 div.',
   [P(2, 2, r'描述這段時間內聲音的音調和響度怎樣改變。', r'Describe how the pitch and the loudness of the sound change during this time.',
      r'音調越來越高 \quad 1\\響度不變（振幅不變） \quad 1', r'The pitch becomes higher and higher \quad 1\\The loudness is unchanged (constant amplitude) \quad 1', '1+1'),
    P(2, 3, r'估計聲音在開始時和結束時的頻率。', r'Estimate the frequency of the sound at the start and at the end.',
      r'開始：$\dfrac{1}{2.5\times0.2\text{ ms}}=%s$ Hz \quad 1A\\結束：$\dfrac{1}{1.25\times0.2\text{ ms}}=%s$ Hz \quad 1A' % (g(fa), g(fb)),
      r'Start: $\dfrac{1}{2.5\times0.2\text{ ms}}=%s$ Hz \quad 1A\\End: $\dfrac{1}{1.25\times0.2\text{ ms}}=%s$ Hz \quad 1A' % (g(fa), g(fb)), '1A+1A'),
    P(2, 3, r'聲音在空氣中的速率為 340 m s$^{-1}$。求聲音結束時在空氣中的波長，並說明開始時的波長較長還是較短。', r'The speed of sound in air is 340 m s$^{-1}$. Find the wavelength in air at the end, and state whether the wavelength at the start is longer or shorter.',
      r'$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A\\開始時頻率較低，波長較長 \quad 1' % (g(fb), sf(V_AIR / fb, 3)),
      r'$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A\\At the start the frequency is lower, so the wavelength is longer \quad 1' % (g(fb), sf(V_AIR / fb, 3)), '1A+1')],
   **figs(fig1, [W('chirp', per=2.72, per2=0.99, amp=2.5)], '0.2 ms/div'))

# C-SQ6 中：男女歌手
tb = 1e-3
fm, fw = 220, 440
nm, nw = 1 / fm / tb, 1 / fw / tb
sq(2, r'一名男歌手唱出頻率為 220 Hz 的音，一名女歌手唱出頻率為 440 Hz 的音。兩人的聲音分別經咪高峰輸入示波器，時基為 1 ms/div。聲音在空氣中的速率為 340 m s$^{-1}$。',
   r'A male singer sings a note of frequency 220 Hz and a female singer sings a note of frequency 440 Hz. Their voices are fed separately into a CRO through a microphone, with the time base at 1 ms/div. The speed of sound in air is 340 m s$^{-1}$.',
   [P(2, 2, r'求兩個聲音的一個完整波各佔多少格。', r'Find the number of divisions occupied by one complete wave for each voice.',
      r'男：$\dfrac{1}{220}=4.55$ ms，約 %s 格 \quad 1A\\女：約 %s 格 \quad 1A' % (sf(nm, 2), sf(nw, 2)),
      r'Male: $\dfrac{1}{220}=4.55$ ms, about %s div \quad 1A\\Female: about %s div \quad 1A' % (sf(nm, 2), sf(nw, 2)), '1A+1A'),
    P(2, 2, r'求兩個聲音在空氣中的波長。', r'Find the wavelengths of the two voices in air.',
      r'男：$\dfrac{340}{220}=%s$ m \quad 1A\\女：$\dfrac{340}{440}=%s$ m \quad 1A' % (sf(V_AIR / fm, 3), sf(V_AIR / fw, 3)),
      r'Male: $\dfrac{340}{220}=%s$ m \quad 1A\\Female: $\dfrac{340}{440}=%s$ m \quad 1A' % (sf(V_AIR / fm, 3), sf(V_AIR / fw, 3)), '1A+1A'),
    P(1, 2, r'另一名女歌手唱出同樣是 440 Hz 的音，聽眾仍能分辨出兩名女歌手。為甚麼？', r'Another female singer sings the same 440 Hz note, yet listeners can still tell the two female singers apart. Why?',
      r'兩人聲音的音品（波形）不同 \quad 1', r'Their voices have different quality (waveforms) \quad 1', '1')])

# C-SQ7 難：不同設定比較響度和音調
tX, yX, pX, aX = 0.5e-3, 2, 4, 3
tY, yY, pY, aY = 0.2e-3, 5, 6, 2
fX7, fY7 = 1 / (pX * tX), 1 / (pY * tY)
VX7, VY7 = aX * yX, aY * yY
sq(3, r'兩個樂音 X 和 Y 經同一個咪高峰（與聲源距離相同）分別在示波器上顯示，但設定不同，波形如下圖所示。',
   r'Two musical notes X and Y are displayed separately on a CRO through the same microphone (at the same distance from the source), but with different settings, as shown below.',
   [P(2, 2, r'求兩個樂音的頻率。', r'Find the frequencies of the two notes.',
      r'$f_X=\dfrac{1}{4\times0.5\text{ ms}}=%s$ Hz \quad 1A\\$f_Y=\dfrac{1}{6\times0.2\text{ ms}}=%s$ Hz \quad 1A' % (g(fX7), sf(fY7, 3)),
      r'$f_X=\dfrac{1}{4\times0.5\text{ ms}}=%s$ Hz \quad 1A\\$f_Y=\dfrac{1}{6\times0.2\text{ ms}}=%s$ Hz \quad 1A' % (g(fX7), sf(fY7, 3)), '1A+1A'),
    P(2, 2, r'求兩個信號的峰值電壓。', r'Find the peak voltages of the two signals.',
      r'X：$3\times2=%s$ mV \quad 1A\\Y：$2\times5=%s$ mV \quad 1A' % (g(VX7), g(VY7)), r'X: $3\times2=%s$ mV \quad 1A\\Y: $2\times5=%s$ mV \quad 1A' % (g(VX7), g(VY7)), '1A+1A'),
    P(2, 3, r'一名學生說：「X 的波形較高，所以 X 較響；Y 的波形較疏，所以 Y 的音調較低。」評論這說法。', r'A student says, "The trace of X is taller, so X is louder; the waves of Y are more spread out, so Y has a lower pitch." Comment on this statement.',
      r'兩者都錯：Y 的峰值電壓（振幅）較大，所以 Y 較響 \quad 1\\$f_Y>f_X$，Y 的音調較高；設定不同時不能只比較格數 \quad 1',
      r'Both are wrong: Y has the larger peak voltage (amplitude), so Y is louder \quad 1\\$f_Y>f_X$, so Y has the higher pitch; with different settings one cannot just compare divisions \quad 1', '1+1')],
   **figs(fig2, [('X', [W(per=pX, amp=aX)], '0.5 ms/div', '2 mV/div'), ('Y', [W(per=pY, amp=aY)], '0.2 ms/div', '5 mV/div')]))
assert VY7 > VX7 and fY7 > fX7

# C-SQ8 中：實驗
sq(2, r'一名學生想用信號產生器、揚聲器、咪高峰及示波器研究響度與振幅、音調與頻率的關係。',
   r'A student wants to use a signal generator, a loudspeaker, a microphone and a CRO to study how loudness is related to amplitude and how pitch is related to frequency.',
   [P(2, 3, r'描述如何安排儀器。', r'Describe how the apparatus is arranged.',
      r'揚聲器接到信號產生器 \quad 1\\咪高峰放在揚聲器前，並接到示波器 \quad 1',
      r'Connect the loudspeaker to the signal generator \quad 1\\Place the microphone in front of the loudspeaker and connect it to the CRO \quad 1', '1+1'),
    P(2, 3, r'描述如何研究響度與振幅的關係，並寫出預期的觀察結果。實驗中有哪些因素要保持不變？', r'Describe how to study the relation between loudness and amplitude, and state the expected observation. Which factors must be kept constant?',
      r'只調高信號產生器的音量（頻率、咪高峰位置及示波器設定不變） \quad 1\\聲音較響時波形較高（振幅較大），一個完整波的格數不變 \quad 1',
      r'Only turn up the volume of the signal generator (frequency, position of microphone and CRO settings unchanged) \quad 1\\A louder sound gives a taller trace (larger amplitude), with the same number of divisions per wave \quad 1', '1+1'),
    P(2, 3, r'描述如何研究音調與頻率的關係，並寫出預期的觀察結果。', r'Describe how to study the relation between pitch and frequency, and state the expected observation.',
      r'只調高信號產生器的頻率（音量不變） \quad 1\\音調升高時一個完整波佔較少格（屏幕上完整波較多） \quad 1',
      r'Only turn up the frequency of the signal generator (volume unchanged) \quad 1\\As the pitch rises, each wave occupies fewer divisions (more waves on the screen) \quad 1', '1+1')])

# C-SQ9 難：由波長比較兩個音
tb, pP = 0.2e-3, 5
fP = 1 / (pP * tb)
fQ = V_AIR / 0.17
nQ = 1 / fQ / tb
sq(3, r'樂音 P 經咪高峰在示波器上顯示，時基為 0.2 ms/div 時一個完整波佔 5 格。樂音 Q 在空氣中的波長為 0.17 m。聲音在空氣中的速率為 340 m s$^{-1}$。',
   r'Note P is displayed on a CRO through a microphone; with the time base at 0.2 ms/div one complete wave occupies 5 div. Note Q has a wavelength of 0.17 m in air. The speed of sound in air is 340 m s$^{-1}$.',
   [P(1, 2, r'求 P 的頻率。', r'Find the frequency of P.',
      r'$f_P=\dfrac{1}{5\times0.2\text{ ms}}=%s$ Hz \quad 1A' % g(fP), r'$f_P=\dfrac{1}{5\times0.2\text{ ms}}=%s$ Hz \quad 1A' % g(fP), '1A'),
    P(2, 2, r'求 Q 的頻率，並指出哪一個樂音的音調較高。', r'Find the frequency of Q and state which note has the higher pitch.',
      r'$f_Q=\dfrac{340}{0.17}=%s$ Hz \quad 1A\\Q 的音調較高 \quad 1' % g(fQ), r'$f_Q=\dfrac{340}{0.17}=%s$ Hz \quad 1A\\Q has the higher pitch \quad 1' % g(fQ), '1A+1'),
    P(1, 2, r'若以相同時基顯示 Q，一個完整波佔多少格？', r'If Q is displayed with the same time base, how many divisions does one complete wave occupy?',
      r'$\dfrac{0.5\text{ ms}}{0.2\text{ ms}}=%s$ 格 \quad 1A' % g(nQ), r'$\dfrac{0.5\text{ ms}}{0.2\text{ ms}}=%s$ div \quad 1A' % g(nQ), '1A'),
    P(2, 3, r'在 P 和 Q 的波形中，Q 的振幅較小。一名學生因此認為 Q 的波長較短。評論這說法。', r'On the traces, Q has the smaller amplitude. A student therefore thinks Q has the shorter wavelength. Comment on this.',
      r'結論碰巧正確，但理由錯：振幅只表示響度，與波長無關 \quad 1\\Q 波長較短是因為頻率較高（$\lambda=\dfrac{v}{f}$） \quad 1',
      r'The conclusion happens to be right but the reason is wrong: amplitude only indicates loudness and is unrelated to wavelength \quad 1\\Q has the shorter wavelength because its frequency is higher ($\lambda=\dfrac{v}{f}$) \quad 1', '1+1')])
assert fP == 1000 and abs(fQ - 2000) < 1e-9 and abs(nQ - 2.5) < 1e-9

# C-SQ10 易：三要素
sq(1, r'聲音的三個特性是音調、響度和音品。',
   r'Three characteristics of sound are pitch, loudness and quality.',
   [P(1, 1, r'音調由聲波的哪一個物理量決定？', r'Which physical quantity of the sound wave determines the pitch?',
      r'頻率 \quad 1', r'Frequency \quad 1', '1'),
    P(1, 1, r'響度主要由聲波的哪一個物理量決定？', r'Which physical quantity of the sound wave mainly determines the loudness?',
      r'振幅 \quad 1', r'Amplitude \quad 1', '1'),
    P(2, 2, r'一部鋼琴和一個音叉發出同一頻率、同樣響的聲音，經同一個咪高峰（與聲源距離相同）以相同設定在示波器上顯示。假設響度相同的聲音在示波器上的振幅相同。兩者的波形有甚麼相同、甚麼不同？', r'A piano and a tuning fork give sounds of the same frequency and loudness. The sounds are displayed on a CRO through the same microphone (at the same distance from the source) with the same settings. Assume that equally loud sounds give the same amplitude on the CRO. What is the same and what is different about their traces?',
      r'相同：周期（一個完整波佔的格數）及振幅 \quad 1\\不同：波形形狀（音叉為正弦波形，鋼琴較複雜），即音品不同 \quad 1',
      r'Same: period (divisions per wave) and amplitude \quad 1\\Different: the shape of the waveform (sinusoidal for the tuning fork, more complex for the piano), i.e. the quality \quad 1', '1+1')])

# =====================================================================
# cro  S（13 題）
# =====================================================================
T = 'cro'

f = 1 / (6 * 0.5e-3)
s(1, 2, 3, r'一個信號顯示在示波器上，時基為 0.5 ms/div，一個完整波佔 6 格。求信號的頻率。',
  r'A signal is displayed on a CRO with the time base at 0.5 ms/div. One complete wave occupies 6 div. Find the frequency of the signal.',
  r'$T=6\times0.5=3.0$ ms \quad 1M\\$f=\dfrac{1}{3.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3),
  r'$T=6\times0.5=3.0$ ms \quad 1M\\$f=\dfrac{1}{3.0\times10^{-3}}=%s$ Hz \quad 1A' % sf(f, 3))

s(1, 2, 2, r'示波器的 Y 增益為 0.2 V/div，一個正弦波形的波峰在中線上方 3.5 格。求信號的峰值電壓。',
  r'The Y-gain of a CRO is 0.2 V/div and the crests of a sinusoidal trace are 3.5 div above the centre line. Find the peak voltage of the signal.',
  r'峰值電壓 $=3.5\times0.2$ \quad 1M\\$=%s$ V \quad 1A' % sf(0.7, 2), r'Peak voltage $=3.5\times0.2$ \quad 1M\\$=%s$ V \quad 1A' % sf(0.7, 2))

n = 1 / 1250 / 0.1e-3
s(1, 2, 3, r'一個頻率為 1.25 kHz 的信號輸入示波器，時基為 0.1 ms/div。一個完整波佔多少格？',
  r'A signal of frequency 1.25 kHz is fed into a CRO with the time base at 0.1 ms/div. How many divisions does one complete wave occupy?',
  r'$T=\dfrac{1}{1250}=0.8$ ms \quad 1M\\格數 $=\dfrac{0.8}{0.1}=%s$ \quad 1A' % g(n), r'$T=\dfrac{1}{1250}=0.8$ ms \quad 1M\\Divisions $=\dfrac{0.8}{0.1}=%s$ \quad 1A' % g(n))
assert abs(n - 8) < 1e-9

f = 1 / (2 * 20e-6)
s(1, 2, 3, r'一個接收器把超聲波信號輸入示波器，屏幕上的波形如下圖所示，時基為 20 %s/div。求超聲波的頻率。' % US,
  r'A receiver feeds an ultrasonic signal into a CRO. The trace is shown below; the time base is 20 %s/div. Find the frequency of the ultrasound.' % US,
  r'$T=2\times20=40$ %s \quad 1M\\$f=\dfrac{1}{40\times10^{-6}}=%s$ Hz \quad 1A' % (US, hzm(f)),
  r'$T=2\times20=40$ %s \quad 1M\\$f=\dfrac{1}{40\times10^{-6}}=%s$ Hz \quad 1A' % (US, hzm(f)),
  **figs(fig1, [W(per=2, amp=2)], '20 ' + US + '/div'))

V = 7.2 / 2 * 0.5
s(1, 2, 2, r'一個交流信號接到示波器，時基關掉，Y 增益為 0.5 V/div。屏幕上顯示一條長 7.2 格的垂直線。求信號的峰值電壓。',
  r'An a.c. signal is connected to a CRO with the time base off and the Y-gain at 0.5 V/div. A vertical line 7.2 div long is shown on the screen. Find the peak voltage of the signal.',
  r'峰值對應 $\dfrac{7.2}{2}=3.6$ 格 \quad 1M\\峰值電壓 $=3.6\times0.5=%s$ V \quad 1A' % sf(V, 2),
  r'The peak corresponds to $\dfrac{7.2}{2}=3.6$ div \quad 1M\\Peak voltage $=3.6\times0.5=%s$ V \quad 1A' % sf(V, 2))

f = 4 / (10 * 0.2e-3)
s(2, 2, 3, r'示波器的時基為 0.2 ms/div，屏幕寬 10 格，屏幕上剛好有 4 個完整波。求信號的頻率。',
  r'The time base of a CRO is 0.2 ms/div and the screen is 10 div wide. Exactly 4 complete waves are shown on the screen. Find the frequency of the signal.',
  r'4 個完整波共 $10\times0.2=2.0$ ms，$T=0.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f),
  r'4 complete waves take $10\times0.2=2.0$ ms, so $T=0.5$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % g(f))

n7, h7 = 1 / 600 / 0.5e-3, 2.4 / 1
s(2, 2, 3, r'一個頻率為 600 Hz、峰值電壓為 2.4 V 的信號輸入示波器，時基為 0.5 ms/div，Y 增益為 1 V/div。求一個完整波所佔的格數及波峰的高度（格）。',
  r'A signal of frequency 600 Hz and peak voltage 2.4 V is fed into a CRO with the time base at 0.5 ms/div and the Y-gain at 1 V/div. Find the number of divisions occupied by one complete wave and the height of the crests (in div).',
  r'$T=\dfrac{1}{600}=1.67$ ms，格數 $=\dfrac{1.67}{0.5}=%s$ \quad 1A\\波峰高 $=\dfrac{2.4}{1}=%s$ 格 \quad 1A' % (sf(n7, 3), sf(h7, 2)),
  r'$T=\dfrac{1}{600}=1.67$ ms, divisions $=\dfrac{1.67}{0.5}=%s$ \quad 1A\\Crest height $=\dfrac{2.4}{1}=%s$ div \quad 1A' % (sf(n7, 3), sf(h7, 2)))

T8 = 2 * 1e-3
n8 = T8 / 0.2e-3
s(2, 3, 3, r'一個信號以時基 1 ms/div 顯示時，一個完整波佔 2 格。信號不變，把時基調至 0.2 ms/div。求信號的頻率及新的格數。',
  r'When a signal is displayed with the time base at 1 ms/div, one complete wave occupies 2 div. With the signal unchanged, the time base is changed to 0.2 ms/div. Find the frequency of the signal and the new number of divisions per wave.',
  r'$T=2\times1=2$ ms \quad 1M\\$f=%s$ Hz \quad 1A\\新格數 $=\dfrac{2}{0.2}=%s$ \quad 1A' % (g(1 / T8), g(n8)),
  r'$T=2\times1=2$ ms \quad 1M\\$f=%s$ Hz \quad 1A\\New divisions $=\dfrac{2}{0.2}=%s$ \quad 1A' % (g(1 / T8), g(n8)))

fX = 900
fY = fX * 3 / 4.5
s(2, 2, 3, r'兩個信號 X（實線）和 Y（虛線）以相同設定顯示在同一示波器上，如下圖所示。X 的頻率為 900 Hz，求 Y 的頻率。',
  r'Two signals X (solid line) and Y (dashed line) are displayed on the same CRO with the same settings, as shown below. The frequency of X is 900 Hz. Find the frequency of Y.',
  r'X 一個完整波佔 3 格，Y 佔 4.5 格；$f\propto\dfrac{1}{\text{格數}}$ \quad 1M\\$f_Y=900\times\dfrac{3}{4.5}=%s$ Hz \quad 1A' % g(fY),
  r'One wave of X occupies 3 div and one of Y 4.5 div; $f\propto\dfrac{1}{\text{divisions}}$ \quad 1M\\$f_Y=900\times\dfrac{3}{4.5}=%s$ Hz \quad 1A' % g(fY),
  **figs(fig1, [W(per=3, amp=2.5), W(per=4.5, amp=1.5, st='thick,dashed')]))
assert fY == 600

tb10 = 5 * (1 / 2500) / 10
s(2, 2, 3, r'一個頻率為 2.5 kHz 的信號輸入示波器，屏幕寬 10 格。要令屏幕剛好顯示 5 個完整波，時基應設定為多少？',
  r'A signal of frequency 2.5 kHz is fed into a CRO whose screen is 10 div wide. What should the time base be set to so that exactly 5 complete waves are shown?',
  r'$T=0.4$ ms，5 個完整波共 2.0 ms \quad 1M\\時基 $=\dfrac{2.0}{10}=%s$ ms/div \quad 1A' % sf(tb10 * 1e3, 2),
  r'$T=0.4$ ms; 5 waves take 2.0 ms \quad 1M\\Time base $=\dfrac{2.0}{10}=%s$ ms/div \quad 1A' % sf(tb10 * 1e3, 2))

s(2, 2, 2, r'一個峰值電壓為 2.0 V 的信號輸入示波器。要令波峰剛好在中線上方 4 格，Y 增益應設定為多少？',
  r'A signal of peak voltage 2.0 V is fed into a CRO. What should the Y-gain be set to so that the crests are exactly 4 div above the centre line?',
  r'Y 增益 $=\dfrac{2.0}{4}$ \quad 1M\\$=%s$ V/div \quad 1A' % sf(0.5, 2), r'Y-gain $=\dfrac{2.0}{4}$ \quad 1M\\$=%s$ V/div \quad 1A' % sf(0.5, 2))

f12 = 1 / (2.5 * 0.8e-3)
s(3, 3, 4, r'一個咪高峰把聲音輸入示波器，屏幕上的波形如下圖所示，時基為 0.8 ms/div。聲音在空氣中的速率為 340 m s$^{-1}$。求聲音在空氣中的波長。',
  r'A microphone feeds a sound into a CRO. The trace is shown below; the time base is 0.8 ms/div. The speed of sound in air is 340 m s$^{-1}$. Find the wavelength of the sound in air.',
  r'$T=2.5\times0.8=2.0$ ms \quad 1M\\$f=%s$ Hz \quad 1A\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (g(f12), g(f12), sf(V_AIR / f12, 2)),
  r'$T=2.5\times0.8=2.0$ ms \quad 1M\\$f=%s$ Hz \quad 1A\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (g(f12), g(f12), sf(V_AIR / f12, 2)),
  **figs(fig1, [W(per=2.5, amp=3)], '0.8 ms/div'))

T13 = 7.5 / 3 * 0.25e-3
f13 = 1 / T13
n13 = 10 * 0.25e-3 * 1200
s(3, 3, 4, r'一個信號以時基 0.25 ms/div 顯示時，3 個完整波共佔 7.5 格。求信號的頻率。若信號頻率其後改為 1200 Hz，示波器設定不變，寬 10 格的屏幕上有多少個完整波？',
  r'When a signal is displayed with the time base at 0.25 ms/div, 3 complete waves occupy 7.5 div. Find the frequency of the signal. If the frequency is then changed to 1200 Hz with the CRO settings unchanged, how many complete waves are shown on the 10-div screen?',
  r'$T=\dfrac{7.5}{3}\times0.25=0.625$ ms，$f=%s$ Hz \quad 1A\\屏幕代表 2.5 ms \quad 1M\\$2.5\times10^{-3}\times1200=%s$ 個完整波 \quad 1A' % (g(f13), g(n13)),
  r'$T=\dfrac{7.5}{3}\times0.25=0.625$ ms, $f=%s$ Hz \quad 1A\\The screen represents 2.5 ms \quad 1M\\$2.5\times10^{-3}\times1200=%s$ complete waves \quad 1A' % (g(f13), g(n13)))
assert f13 == 1600 and abs(n13 - 3) < 1e-9

# =====================================================================
# char  S（7 題）
# =====================================================================
T = 'char'

fX = 1 / (4 * 0.25e-3)
s(1, 2, 3, r'樂音 X 經咪高峰在示波器上顯示，時基為 0.25 ms/div，一個完整波佔 4 格。求 X 的頻率，並指出 X 的音調比一個 800 Hz 的樂音高還是低。',
  r'Note X is displayed on a CRO through a microphone with the time base at 0.25 ms/div; one complete wave occupies 4 div. Find the frequency of X and state whether X has a higher or lower pitch than an 800 Hz note.',
  r'$T=4\times0.25=1.0$ ms，$f=%s$ Hz \quad 1A\\頻率較高，所以音調較高 \quad 1' % g(fX),
  r'$T=4\times0.25=1.0$ ms, $f=%s$ Hz \quad 1A\\Its frequency is higher, so it has a higher pitch \quad 1' % g(fX))

s(1, 2, 2, r'一個音叉發出 512 Hz 的聲音。聲音在空氣中的速率為 340 m s$^{-1}$。求聲音在空氣中的波長。',
  r'A tuning fork emits a sound of 512 Hz. The speed of sound in air is 340 m s$^{-1}$. Find the wavelength of the sound in air.',
  r'$\lambda=\dfrac{v}{f}=\dfrac{340}{512}$ \quad 1M\\$=%s$ m \quad 1A' % sf(V_AIR / 512, 3), r'$\lambda=\dfrac{v}{f}=\dfrac{340}{512}$ \quad 1M\\$=%s$ m \quad 1A' % sf(V_AIR / 512, 3))

fY = 400 * 5 / 2
s(2, 3, 3, r'兩個樂音 X 和 Y 經同一個咪高峰以相同設定在示波器上顯示，如下圖所示。X 的頻率為 400 Hz。求 Y 的頻率，並指出哪一個樂音的音調較高。',
  r'Two notes X and Y are displayed on a CRO through the same microphone with the same settings, as shown below. The frequency of X is 400 Hz. Find the frequency of Y and state which note has the higher pitch.',
  r'X 一個完整波佔 5 格，Y 佔 2 格：$f_Y=400\times\dfrac{5}{2}=%s$ Hz \quad 1M+1A\\Y 的音調較高 \quad 1' % g(fY),
  r'One wave of X occupies 5 div and one of Y 2 div: $f_Y=400\times\dfrac{5}{2}=%s$ Hz \quad 1M+1A\\Y has the higher pitch \quad 1' % g(fY),
  **figs(fig2, [('X', [W(per=5, amp=2)], None, None), ('Y', [W(per=2, amp=2)], None, None)]))
assert fY == 1000

n1, n2 = 1 / 330 / 0.5e-3, 1 / 440 / 0.5e-3
s(2, 2, 3, r'一條結他弦發出 330 Hz 的音。把弦拉緊後，音的頻率升至 440 Hz。若示波器的時基為 0.5 ms/div，求拉緊前及拉緊後一個完整波各佔多少格。',
  r'A guitar string gives a note of 330 Hz. After the string is tightened, the frequency rises to 440 Hz. With the CRO time base at 0.5 ms/div, find the number of divisions occupied by one complete wave before and after tightening.',
  r'拉緊前：$\dfrac{1/330}{0.5\times10^{-3}}=%s$ 格 \quad 1A\\拉緊後：$\dfrac{1/440}{0.5\times10^{-3}}=%s$ 格 \quad 1A' % (sf(n1, 3), sf(n2, 3)),
  r'Before: $\dfrac{1/330}{0.5\times10^{-3}}=%s$ div \quad 1A\\After: $\dfrac{1/440}{0.5\times10^{-3}}=%s$ div \quad 1A' % (sf(n1, 3), sf(n2, 3)))

fa, fb = V_AIR / 1.36, V_AIR / 0.68
s(2, 3, 3, r'兩個樂音在空氣中的波長分別為 1.36 m 和 0.68 m。聲音在空氣中的速率為 340 m s$^{-1}$。求兩個樂音的頻率，並指出哪一個音調較高。',
  r'Two notes have wavelengths of 1.36 m and 0.68 m in air. The speed of sound in air is 340 m s$^{-1}$. Find the frequencies of the two notes and state which has the higher pitch.',
  r'$f=\dfrac{340}{1.36}=%s$ Hz \quad 1A\\$f=\dfrac{340}{0.68}=%s$ Hz \quad 1A\\波長 0.68 m 的音頻率較高，音調較高 \quad 1' % (g(fa), g(fb)),
  r'$f=\dfrac{340}{1.36}=%s$ Hz \quad 1A\\$f=\dfrac{340}{0.68}=%s$ Hz \quad 1A\\The 0.68 m note has the higher frequency and pitch \quad 1' % (g(fa), g(fb)))
assert abs(fa - 250) < 1e-9 and abs(fb - 500) < 1e-9

VP, VQ = 2.5 * 20, 3.0 * 10
s(2, 3, 3, r'樂音 P 和 Q 經同一個咪高峰（與聲源距離相同）分別在示波器上顯示。P 的波峰在中線上方 2.5 格，Y 增益為 20 mV/div；Q 的波峰在中線上方 3.0 格，Y 增益為 10 mV/div。哪一個樂音較響？以計算支持答案。',
  r'Notes P and Q are displayed separately on a CRO through the same microphone (at the same distance from the source). The crests of P are 2.5 div above the centre line with the Y-gain at 20 mV/div; the crests of Q are 3.0 div above the centre line with the Y-gain at 10 mV/div. Which note is louder? Support your answer with calculation.',
  r'P：$2.5\times20=%s$ mV \quad 1A\\Q：$3.0\times10=%s$ mV \quad 1A\\P 的振幅較大，所以 P 較響 \quad 1' % (g(VP), g(VQ)),
  r'P: $2.5\times20=%s$ mV \quad 1A\\Q: $3.0\times10=%s$ mV \quad 1A\\P has the larger amplitude, so P is louder \quad 1' % (g(VP), g(VQ)))

fp = 2.5 / (10 * 0.5e-3)
ff = V_AIR / 0.85
nf = 1 / ff / 0.5e-3
s(3, 3, 4, r'鋼琴奏出的一個音以時基 0.5 ms/div 顯示時，寬 10 格的屏幕上剛好有 2.5 個完整波。長笛奏出的另一個音在空氣中的波長為 0.85 m（聲速 340 m s$^{-1}$）。哪一個音的音調較高？若以相同時基顯示長笛的音，一個完整波佔多少格？',
  r'A note from a piano, displayed with the time base at 0.5 ms/div, shows exactly 2.5 complete waves across the 10-div screen. Another note from a flute has a wavelength of 0.85 m in air (speed of sound 340 m s$^{-1}$). Which note has the higher pitch? If the flute note is displayed with the same time base, how many divisions does one complete wave occupy?',
  r'鋼琴：$f=\dfrac{2.5}{5.0\times10^{-3}}=%s$ Hz；長笛：$f=\dfrac{340}{0.85}=%s$ Hz \quad 1M\\鋼琴的音調較高 \quad 1A\\長笛：$T=2.5$ ms，佔 $\dfrac{2.5}{0.5}=%s$ 格 \quad 1A' % (g(fp), g(ff), g(nf)),
  r'Piano: $f=\dfrac{2.5}{5.0\times10^{-3}}=%s$ Hz; flute: $f=\dfrac{340}{0.85}=%s$ Hz \quad 1M\\The piano note has the higher pitch \quad 1A\\Flute: $T=2.5$ ms, occupying $\dfrac{2.5}{0.5}=%s$ div \quad 1A' % (g(fp), g(ff), g(nf)))
assert fp == 500 and abs(ff - 400) < 1e-9 and abs(nf - 5) < 1e-9


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('cro', 'MC'): 33, ('cro', 'SQ'): 20, ('cro', 'S'): 13,
                           ('char', 'MC'): 17, ('char', 'SQ'): 10, ('char', 'S'): 7}), cnt
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        for k, v in q.items():
            if isinstance(v, str):
                assert '上題' not in v and "\\'" not in v, (i, k)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
