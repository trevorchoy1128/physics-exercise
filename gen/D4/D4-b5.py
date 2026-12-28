# D4 新題（批次 D4-b5）：交流電（ac）
# focus：以交流電峰值與方均根值、熱效應比較計算為主。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'ac': {'zh': '交流電', 'en': 'Alternating current'}}
T = 'ac'
R2 = math.sqrt(2)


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
    if d < 0:
        return str(int(v))
    return '%.*f' % (d, v)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
CT = r'\ctikzset{bipoles/length=0.85cm}'


def _curve(shape, x0, W, ncyc, A, phase=0.0, n=60):
    """回傳 TikZ 路徑座標。shape: sin / sq / tri / half / full"""
    pts = []
    N = int(n * ncyc)
    for i in range(N + 1):
        u = i / n + phase  # 以周期計
        x = x0 + W * i / N
        fr = u - math.floor(u)
        if shape == 'sin':
            y = A * math.sin(2 * math.pi * u)
        elif shape == 'half':
            y = max(0.0, A * math.sin(2 * math.pi * u))
        elif shape == 'full':
            y = abs(A * math.sin(2 * math.pi * u))
        elif shape == 'tri':
            y = A * (4 * fr if fr < 0.25 else (2 - 4 * fr if fr < 0.75 else 4 * fr - 4))
        pts.append('(%.3f,%.3f)' % (x, y))
    return ' -- '.join(pts)


def wave(yname, yunit, amp_lab, xlabs, shape='sin', ncyc=2, A=1.1, W=6.0, tname='t', tunit='ms',
         neg=True, amp2=None, dc=None, sq_levels=None):
    """V–t 或 I–t 線圖。xlabs：每半周期刻度的數字（字串列表，長度 2*ncyc）。
    amp2：(y值(圖座標), 標籤) 另一個刻度；dc：(y, 標籤) 畫虛線直流。sq_levels：方波 [(由周期分數, 至分數, 高度)]。"""
    H = A + 0.5
    lo = -H - (0.5 if neg and shape not in ('half', 'full', 'dc') else 0) if neg else -0.3
    b = PIC
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.2f) -- (0,%.2f) node[above] {$%s$ / %s};' % (lo, H, yname, yunit)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {$%s$ / %s};' % (W + 0.6, tname, tunit)
    b += r'\node[below left,inner sep=2pt] at (0,0) {0};'
    if shape == 'sq':
        pts = []
        for c in range(ncyc):
            for (f0, f1, h) in sq_levels:
                x0, x1 = W * (c + f0) / ncyc, W * (c + f1) / ncyc
                pts.append('(%.3f,%.3f) -- (%.3f,%.3f)' % (x0, h, x1, h))
        b += r'\draw[thick] ' + ' -- '.join(pts) + ';'
    elif shape == 'dc':
        b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f);' % (A, W, A)
    else:
        b += r'\draw[thick] ' + _curve(shape, 0, W, ncyc, A) + ';'
    # y 刻度
    b += r'\draw (-0.08,%.3f) -- (0.08,%.3f); \node[left] at (-0.08,%.3f) {%s};' % (A, A, A, amp_lab)
    b += r'\draw[dashed,gray] (0,%.3f) -- (%.3f,%.3f);' % (A, W, A)
    if neg and shape not in ('half', 'full', 'dc'):
        b += r'\draw (-0.08,%.3f) -- (0.08,%.3f); \node[left] at (-0.08,%.3f) {$-$%s};' % (-A, -A, -A, amp_lab)
        b += r'\draw[dashed,gray] (0,%.3f) -- (%.3f,%.3f);' % (-A, W, -A)
    if amp2:
        y, lab = amp2
        b += r'\draw (-0.08,%.3f) -- (0.08,%.3f); \node[left] at (-0.08,%.3f) {%s};' % (y, y, y, lab)
    if dc:
        y, lab = dc
        b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f) node[right] {%s};' % (y, W, y, lab)
    # x 刻度
    for i, lab in enumerate(xlabs):
        x = W * (i + 1) / len(xlabs)
        b += r'\draw (%.3f,-0.08) -- (%.3f,0.08);' % (x, x)
        if lab:
            if neg and shape not in ('half', 'full', 'dc'):
                b += r'\draw[densely dotted,gray] (%.3f,0) -- (%.3f,%.3f);' % (x, x, -A - 0.2)
                b += r'\node[below,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x, -A - 0.2, lab)
            else:
                b += r'\node[below,inner sep=1.5pt] at (%.3f,-0.1) {%s};' % (x, lab)
    return b + END


def cro(amp, per, nx=10, ny=8, c=0.5, shape='sin', dc=None, phase=0.0, amp2=None, per2=None, labs=None):
    """示波器屏幕：nx×ny 方格（每格 c cm，正方形）。amp：峰值（格）；per：周期（格）。
    dc：直流水平線高度（格）。amp2/per2：第二條波形（虛線）。"""
    W, H = nx * c, ny * c
    b = PIC
    b += r'\draw[line width=1pt,rounded corners=3pt] (-0.15,-0.15) rectangle (%.2f,%.2f);' % (W + 0.15, H + 0.15)
    b += r'\draw[gray!70,line width=0.3pt,step=%.2f] (0,0) grid (%.2f,%.2f);' % (c, W, H)
    b += r'\draw[gray,line width=0.6pt] (0,%.2f) -- (%.2f,%.2f) (%.2f,0) -- (%.2f,%.2f);' % (H / 2, W, H / 2, W / 2, W / 2, H)
    for i in range(nx * 5 + 1):
        x = i * c / 5
        b += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, H / 2 - 0.05, x, H / 2 + 0.05)
    for i in range(ny * 5 + 1):
        y = i * c / 5
        b += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (W / 2 - 0.05, y, W / 2 + 0.05, y)
    b += r'\begin{scope}\clip (0,0) rectangle (%.2f,%.2f);' % (W, H)
    if shape == 'sin' and amp:
        ncyc = nx / per
        b += r'\begin{scope}[shift={(0,%.3f)}]\draw[line width=1.1pt] ' % (H / 2) + _curve('sin', 0, W, ncyc, amp * c, phase, n=80) + r';\end{scope}'
    if amp2:
        ncyc = nx / per2
        b += r'\begin{scope}[shift={(0,%.3f)}]\draw[line width=1.1pt,dashed] ' % (H / 2) + _curve('sin', 0, W, ncyc, amp2 * c, 0, n=80) + r';\end{scope}'
    if dc is not None:
        b += r'\draw[line width=1.1pt] (0,%.3f) -- (%.3f,%.3f);' % (H / 2 + dc * c, W, H / 2 + dc * c)
    b += r'\end{scope}'
    if labs:
        for (x, y, t) in labs:
            b += r'\node[right] at (%.2f,%.2f) {%s};' % (W / 2 + x * c, H / 2 + y * c, t)
    return b + END


LAB = {
    'zh': {'ac': '交流電源', 'dc': '直流電源', 'el': '發熱元件', 'water': '水', 'rh': '變阻器', 'th': '溫度計',
           'P': '燒杯 P', 'Q': '燒杯 Q', 'cro': '示波器', 'sg': '訊號產生器', 'box': '不透光盒', 'ls': '光感應器',
           'dl': '數據記錄器', 'heater': '電熱器'},
    'en': {'ac': 'a.c. supply', 'dc': 'd.c. supply', 'el': 'heating element', 'water': 'water', 'rh': 'rheostat',
           'th': 'thermometer', 'P': 'beaker P', 'Q': 'beaker Q', 'cro': 'CRO', 'sg': 'signal generator',
           'box': 'light-proof box', 'ls': 'light sensor', 'dl': 'data logger', 'heater': 'heater'},
}


def circ(L, load='R', rlab='$R$', meter=None, vm=False, src='ac', srclab=None, cro_=False, sw=False):
    """簡單電路：電源（左）、負載（上）、可選安培計（右）、跨負載伏特計（上方）或示波器。
    src: ac / dc（電池組）。load: R / lamp"""
    t = LAB[L]
    b = r'\begin{tikzpicture}[font=\small]' + CT
    W, H = 3.6, 2.0
    if src == 'ac':
        b += r'\draw (0,0) to[sV] (0,%.2f);' % H
    else:
        b += r'\draw (0,0) to[battery1] (0,%.2f);' % H
    b += r'\node[left,align=right] at (-0.45,%.2f) {%s};' % (H / 2, srclab or t[src])
    comp = 'lamp' if load == 'lamp' else 'R'
    b += r'\draw (0,%.2f) -- (0.9,%.2f) to[%s] (2.7,%.2f) -- (%.2f,%.2f);' % (H, H, comp, H, W, H)
    if rlab:
        b += r'\node[below] at (1.8,%.2f) {%s};' % (H - 0.3, rlab)
    if meter:
        b += r'\draw (%.2f,%.2f) to[rmeter,t=%s] (%.2f,0) -- (0,0);' % (W, H, meter, W)
    elif sw:
        b += r'\draw (%.2f,%.2f) to[nos] (%.2f,0) -- (0,0);' % (W, H, W)
    else:
        b += r'\draw (%.2f,%.2f) -- (%.2f,0) -- (0,0);' % (W, H, W)
    if vm:
        b += r'\draw (0.9,%.2f) -- (0.9,%.2f) to[rmeter,t=V] (2.7,%.2f) -- (2.7,%.2f);' % (H, H + 1.0, H + 1.0, H)
        b += r'\fill (0.9,%.2f) circle (1.4pt) (2.7,%.2f) circle (1.4pt);' % (H, H)
    if cro_:
        b += r'\draw (0.9,%.2f) -- (0.9,%.2f) -- (1.4,%.2f); \draw (2.7,%.2f) -- (2.7,%.2f) -- (2.2,%.2f);' % (H, H + 0.9, H + 0.9, H, H + 0.9, H + 0.9)
        b += r'\draw[thick] (1.4,%.2f) rectangle (2.2,%.2f); \node at (1.8,%.2f) {\scriptsize %s};' % (H + 0.6, H + 1.2, H + 0.9, 'CRO')
        b += r'\fill (0.9,%.2f) circle (1.4pt) (2.7,%.2f) circle (1.4pt);' % (H, H)
    return b + END


def circ2(L, load='R', rlab='$R$', dclab=None, aclab=None, meter=True):
    """雙向開關 S：S 接 X 時負載接交流電源，接 Y 時接直流電源（電池組＋變阻器）。"""
    t = LAB[L]
    b = r'\begin{tikzpicture}[font=\small]' + CT
    comp = 'lamp' if load == 'lamp' else 'R'
    # 負載在右邊，豎直
    b += r'\draw (4.6,2.4) to[%s] (4.6,0);' % comp
    if rlab:
        b += r'\node[right] at (4.95,1.2) {%s};' % rlab
    # 開關公共點
    b += r'\draw (3.2,2.4) -- (4.6,2.4); \fill (3.2,2.4) circle (1.6pt); \draw[thick] (3.2,2.4) -- (2.45,2.62);'
    b += r'\node[above] at (3.0,2.65) {S};'
    b += r'\fill (2.4,2.9) circle (1.4pt) (2.4,1.9) circle (1.4pt);'
    b += r'\node[above] at (2.4,2.95) {X}; \node[below] at (2.4,1.85) {Y};'
    # X 路：交流電源
    b += r'\draw (2.4,2.9) -- (0,2.9) to[sV] (0,4.2) -- (5.6,4.2) -- (5.6,0) -- (4.6,0);'
    b += r'\node[left] at (-0.45,3.55) {%s};' % (aclab or t['ac'])
    # Y 路：電池組 + 變阻器 + 安培計
    b += r'\draw (2.4,1.9) -- (0,1.9) to[battery1] (0,0) -- (0.3,0) to[vR] (1.7,0) -- (2.1,0);'
    if meter:
        b += r'\draw (2.1,0) to[rmeter,t=A] (3.5,0) -- (4.6,0);'
    else:
        b += r'\draw (2.1,0) -- (4.6,0);'
    b += r'\node[left] at (-0.45,0.95) {%s};' % (dclab or t['dc'])
    b += r'\node[below] at (1.0,-0.35) {%s};' % t['rh']
    return b + END


def beakers(L, labP=None, labQ=None):
    """兩個相同燒杯（等量水），各有發熱元件及溫度計；P 接交流電源，Q 接直流電路。"""
    t = LAB[L]
    b = PIC + CT
    for i, (x0, nm, sup) in enumerate([(0, t['P'], labP or t['ac']), (4.2, t['Q'], labQ or t['dc'])]):
        b += r'\fill[gray!15] (%.2f,0) rectangle (%.2f,1.6);' % (x0, x0 + 2.0)
        b += r'\draw[thick] (%.2f,2.3) -- (%.2f,0) -- (%.2f,0) -- (%.2f,2.3);' % (x0, x0, x0 + 2.0, x0 + 2.0)
        b += r'\draw (%.2f,1.6) -- (%.2f,1.6);' % (x0, x0 + 2.0)
        # 發熱線圈
        zz = ' -- '.join('(%.3f,%.3f)' % (x0 + 0.45 + 0.7 * k / 8, 0.62 + (0.13 if k % 2 else -0.13) * (0 < k < 8)) for k in range(9))
        b += r'\draw[thick] (%.2f,3.0) -- (%.2f,0.62) -- %s -- (%.2f,3.0);' % (x0 + 0.45, x0 + 0.45, zz, x0 + 1.15)
        b += thermometer(x0 + 1.55, 0.45, length=2.5, level=0.3)
        b += r'\node[below] at (%.2f,-0.1) {%s};' % (x0 + 1.0, nm)
        b += r'\draw[thick] (%.2f,3.0) rectangle (%.2f,3.7); \node at (%.2f,3.35) {\footnotesize %s};' % (x0 - 0.1, x0 + 1.9, x0 + 0.8, sup)
    return b + END



def table(rows, cw=1.5, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格（橫向）。"""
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


def V(x, n=3):
    return sf(x, n) + ' V'


def A_(x, n=3):
    return sf(x, n) + ' A'


def W_(x, n=3):
    return sf(x, n) + ' W'


OM = r'\ \Omega'
Q = []

# @@QUESTIONS@@
# =====================================================================
# MC（50 題）
# =====================================================================
# MC1 易：日本市電峰值
v = 100
Q.append(mc(1,
    r'日本部分地區的市電電壓為 100 V（方均根值）。該市電電壓的峰值是多少？',
    r'In some parts of Japan, the mains voltage is 100 V (r.m.s. value). What is the peak value of this mains voltage?',
    V(v * R2), [V(v / R2), V(v), V(2 * v)], 'B',
    r'$V_0=\sqrt{2}\,V_\text{rms}=\sqrt{2}\times100=%s$ V。A：誤把方均根值除以 $\sqrt{2}$；C：誤以為峰值等於方均根值；D：乘以 2（峰對峰值的概念混淆）。' % sf(v * R2),
    r'$V_0=\sqrt{2}\,V_\text{rms}=\sqrt{2}\times100=%s$ V. A: r.m.s. value wrongly divided by $\sqrt{2}$; C: peak wrongly taken as equal to the r.m.s. value; D: multiplied by 2 (confused with the peak-to-peak value).' % sf(v * R2)))

# MC2 易：魚缸電熱棒峰值電流 → rms
i0 = 4.2
Q.append(mc(1,
    r'流過一支魚缸電熱棒的正弦交流電的峰值為 4.2 A。電流的方均根值是多少？',
    r'The sinusoidal alternating current through an aquarium heater has a peak value of 4.2 A. What is the r.m.s. value of the current?',
    A_(i0 / R2), [A_(i0 * R2), A_(i0, 2), A_(i0 / 2, 2)], 'A',
    r'$I_\text{rms}=\dfrac{I_0}{\sqrt{2}}=\dfrac{4.2}{\sqrt{2}}=%s$ A。B：乘以 $\sqrt{2}$；C：當作峰值；D：除以 2。' % sf(i0 / R2),
    r'$I_\text{rms}=\dfrac{I_0}{\sqrt{2}}=\dfrac{4.2}{\sqrt{2}}=%s$ A. B: multiplied by $\sqrt{2}$; C: taken as the peak value; D: divided by 2.' % sf(i0 / R2)))

# MC3 易：由 V–t 圖讀頻率
Q.append(mc(1,
    r'下圖顯示一個正弦交流電壓 $V$ 怎樣隨時間 $t$ 改變。該電壓的頻率是多少？',
    r'The graph shows how a sinusoidal alternating voltage $V$ varies with time $t$. What is the frequency of the voltage?',
    '125 Hz', ['62.5 Hz', '250 Hz', '0.125 Hz'], 'C',
    r'由圖可見，每 4 ms 是半個周期，周期 $T=8$ ms $=0.008$ s，$f=\dfrac{1}{T}=\dfrac{1}{0.008}=125$ Hz。A：把 16 ms（兩個周期）當作一個周期；B：把半個周期 4 ms 當作周期；D：$T$ 未由 ms 轉為 s。',
    r'From the graph, every 4 ms is half a period, so $T=8$ ms $=0.008$ s and $f=\dfrac{1}{T}=\dfrac{1}{0.008}=125$ Hz. A: 16 ms (two periods) taken as one period; B: the half period 4 ms taken as the period; D: $T$ not converted from ms to s.',
    fig=wave('V', 'V', '15', ['4', '8', '12', '16'])))

# MC4 易：額定值標籤上的電壓
Q.append(mc(1,
    r'一個電熱水壺的額定值標籤寫上「230 V ~ 50 Hz」。標籤上的「230 V」指的是甚麼？',
    r'The rating label of an electric kettle reads ‘230 V ~ 50 Hz’. What does ‘230 V’ on the label refer to?',
    ('市電電壓的方均根值', 'the r.m.s. value of the mains voltage'),
    [('市電電壓的峰值', 'the peak value of the mains voltage'),
     ('市電電壓在一個周期內的平均值', 'the average value of the mains voltage over one cycle'),
     ('市電電壓的峰對峰值', 'the peak-to-peak value of the mains voltage')], 'A',
    r'電器標籤及交流電錶顯示的都是方均根值。峰值為 $230\sqrt{2}\approx325$ V；正弦電壓在一個周期內的平均值是零，所以 B、C、D 都不對。',
    r'Ratings of appliances and readings of a.c. meters are r.m.s. values. The peak is $230\sqrt{2}\approx325$ V, and the average of a sinusoidal voltage over a cycle is zero, so B, C and D are wrong.'))

# MC5 易：方均根值的定義
Q.append(mc(1,
    r'下列哪一項是交流電的方均根電流的正確描述？',
    r'Which of the following correctly describes the r.m.s. current of an alternating current?',
    ('在同一電阻器中，以相同平均速率產生熱的穩定直流電流', 'the steady direct current that produces heat at the same average rate in the same resistor'),
    [('電流在一個周期內的平均值', 'the average value of the current over one cycle'),
     ('電流的最大值', 'the maximum value of the current'),
     ('電流的最大值與最小值之差的一半', 'half the difference between the maximum and minimum values of the current')], 'D',
    r'方均根值是以熱效應定義的：它等於在同一電阻器中以相同平均速率產生熱的穩定直流值。A：正弦交流電一個周期內平均值為零；B、C：都是峰值，不是方均根值。',
    r'The r.m.s. value is defined by the heating effect: it equals the steady d.c. value that produces heat at the same average rate in the same resistor. A: the average of a sinusoidal current over a cycle is zero; B, C: both are the peak value, not the r.m.s. value.'))

# MC6 易：60 Hz 每秒改變方向次數
Q.append(mc(1,
    r'某國家的市電頻率為 60 Hz。市電電流每秒改變方向多少次？',
    r'The mains frequency in a country is 60 Hz. How many times per second does the mains current change direction?',
    '120', ['30', '60', '240'], 'C',
    r'每個周期內電流改變方向 2 次，所以每秒改變方向 $2\times60=120$ 次。A：除以 2；B：誤以為每周期只改變方向 1 次；D：乘以 4。',
    r'The current changes direction twice in each cycle, so it changes direction $2\times60=120$ times per second. A: divided by 2; B: only one reversal per cycle assumed; D: multiplied by 4.'))

# MC7 易：示波器讀峰值
amp, yg = 3.0, 2.0
Q.append(mc(1,
    r'把一個正弦交流電壓接到示波器，屏幕上的波形如下圖所示。示波器的 Y 增益設定為每格 2 V。該電壓的峰值是多少？',
    r'A sinusoidal alternating voltage is connected to a CRO. The trace on the screen is shown below. The Y-gain of the CRO is set at 2 V per division. What is the peak value of the voltage?',
    V(amp * yg, 2), [V(amp, 2), V(2 * amp * yg, 2), V(amp * yg / R2)], 'B',
    r'波峰離中線 3.0 格，峰值 $=3.0\times2=6.0$ V。A：只讀了格數，未乘 Y 增益；C：讀了波峰至波谷的 6 格（峰對峰值）；D：計算了方均根值。',
    r'The crest is 3.0 divisions above the centre line, so peak $=3.0\times2=6.0$ V. A: number of divisions read without multiplying by the Y-gain; C: 6 divisions from crest to trough read (peak-to-peak value); D: the r.m.s. value calculated.',
    fig=cro(3.0, 4)))

# MC8 易：rms 電壓求平均功率
v, r = 20, 25
Q.append(mc(1,
    r'一個 25 $\Omega$ 的電阻器接到方均根電壓為 20 V 的正弦交流電源。電阻器的平均功率是多少？',
    r'A 25 $\Omega$ resistor is connected to a sinusoidal a.c. supply of r.m.s. voltage 20 V. What is the average power of the resistor?',
    W_(v ** 2 / r, 2), [W_(2 * v ** 2 / r, 2), W_(v ** 2 / (2 * r), 2), W_(v / r, 2)], 'A',
    r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{20^2}{25}=16$ W。B：把 20 V 當作方均根值再乘 $\sqrt{2}$ 作峰值代入 $\dfrac{V^2}{R}$；C：把 20 V 當作峰值；D：計算了 $\dfrac{V}{R}$（電流）。',
    r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{20^2}{25}=16$ W. B: the peak $20\sqrt{2}$ V substituted into $\dfrac{V^2}{R}$; C: 20 V taken as the peak value; D: $\dfrac{V}{R}$ (the current) calculated.'))

# MC9 中：方波的方均根值
Q.append(mc(2,
    r'一部訊號產生器輸出方波電壓：在每個周期中，電壓在半個周期內是 $+9.0$ V，另外半個周期內是 $-9.0$ V，如下圖所示。電壓接到一個電阻器。該方波電壓的方均根值是多少？',
    r'A signal generator gives a square-wave voltage: in each cycle the voltage is $+9.0$ V for half a period and $-9.0$ V for the other half, as shown below. The voltage is connected to a resistor. What is the r.m.s. value of this square-wave voltage?',
    '9.0 V', [V(9 / R2), '4.5 V', V(9 * R2)], 'D',
    r'無論電流向哪個方向流，電阻器兩端電壓的大小一直是 9.0 V，功率一直是 $\dfrac{9.0^2}{R}$，與 9.0 V 直流電相同，所以方均根值是 9.0 V。A：誤用正弦交流電的 $\dfrac{V_0}{\sqrt{2}}$；B：取了一半；C：乘以 $\sqrt{2}$。',
    r'Whichever way the current flows, the voltage across the resistor always has magnitude 9.0 V, so the power is always $\dfrac{9.0^2}{R}$, the same as with a 9.0 V d.c. supply. Hence the r.m.s. value is 9.0 V. A: $\dfrac{V_0}{\sqrt{2}}$ for sinusoidal a.c. wrongly used; B: halved; C: multiplied by $\sqrt{2}$.',
    fig=wave('V', 'V', '9.0', ['5', '10', '15', '20'], shape='sq', sq_levels=[(0, 0.5, 1.1), (0.5, 1, -1.1)])))

# MC10 中：電暖爐峰值電流
v, p = 230, 1150
irms = p / v
Q.append(mc(2,
    r'一部標有「230 V, 1150 W」的電暖爐接到 230 V 的交流市電，並以額定功率運作。流過電暖爐的電流的峰值是多少？',
    r'A heater marked ‘230 V, 1150 W’ is connected to the 230 V a.c. mains and works at its rated power. What is the peak value of the current through the heater?',
    A_(irms * R2), [A_(irms), A_(irms / R2), A_(2 * irms)], 'C',
    r'$I_\text{rms}=\dfrac{P}{V_\text{rms}}=\dfrac{1150}{230}=5.00$ A，$I_0=\sqrt{2}\times5.00=%s$ A。A：方均根值；B：除以 $\sqrt{2}$；D：乘以 2。' % sf(irms * R2),
    r'$I_\text{rms}=\dfrac{P}{V_\text{rms}}=\dfrac{1150}{230}=5.00$ A, $I_0=\sqrt{2}\times5.00=%s$ A. A: the r.m.s. value; B: divided by $\sqrt{2}$; D: multiplied by 2.' % sf(irms * R2)))

# MC11 中：直流 9 V 功率 P，交流峰值 9 V
Q.append(mc(2,
    r'一個電阻器接到 9.0 V 的穩定直流電源時，功率為 $P$。若改接到峰值為 9.0 V 的正弦交流電源，電阻器的平均功率是多少？假設電阻不變。',
    r'A resistor connected to a steady 9.0 V d.c. supply has power $P$. If it is connected instead to a sinusoidal a.c. supply of peak value 9.0 V, what is the average power of the resistor? Assume the resistance is constant.',
    r'$\dfrac{P}{2}$', [r'$\dfrac{P}{\sqrt{2}}$', r'$P$', r'$2P$'], 'A',
    r'$V_\text{rms}=\dfrac{9.0}{\sqrt{2}}$ V，$P_\text{av}=\dfrac{V_\text{rms}^2}{R}=\dfrac{1}{2}\cdot\dfrac{9.0^2}{R}=\dfrac{P}{2}$。B：功率只除以 $\sqrt{2}$（忘記平方）；C：把峰值當作方均根值；D：比例倒轉。',
    r'$V_\text{rms}=\dfrac{9.0}{\sqrt{2}}$ V, $P_\text{av}=\dfrac{V_\text{rms}^2}{R}=\dfrac{1}{2}\cdot\dfrac{9.0^2}{R}=\dfrac{P}{2}$. B: power divided by $\sqrt{2}$ only (squaring forgotten); C: peak taken as the r.m.s. value; D: ratio inverted.'))

# MC12 中：示波器讀方均根值及頻率
amp, yg, per, tb = 2.5, 2.0, 5, 2.0
v0 = amp * yg
f = 1 / (per * tb * 1e-3)
Q.append(mc(2,
    r'把一個正弦交流電壓接到示波器，屏幕上的波形如下圖所示。Y 增益設定為每格 2 V，時基設定為每格 2 ms。該電壓的方均根值和頻率是多少？',
    r'A sinusoidal alternating voltage is connected to a CRO. The trace is shown below. The Y-gain is set at 2 V per division and the time base at 2 ms per division. What are the r.m.s. value and the frequency of the voltage?',
    ('%s V，%s Hz' % (sf(v0 / R2), sf(f)), '%s V, %s Hz' % (sf(v0 / R2), sf(f))),
    [('%s V，%s Hz' % (sf(v0, 2), sf(f)), '%s V, %s Hz' % (sf(v0, 2), sf(f))),
     ('%s V，%s Hz' % (sf(v0 / R2), sf(f / 2)), '%s V, %s Hz' % (sf(v0 / R2), sf(f / 2))),
     ('%s V，%s Hz' % (sf(2 * v0 / R2), sf(2 * f)), '%s V, %s Hz' % (sf(2 * v0 / R2), sf(2 * f)))], 'B',
    r'峰值 $=2.5\times2=5.0$ V，$V_\text{rms}=\dfrac{5.0}{\sqrt{2}}=%s$ V；一個周期佔 5 格，$T=5\times2=10$ ms，$f=%s$ Hz。A：峰值；C：把兩個周期（10 格）當作一個周期；D：用了峰對峰值，又把半個周期當作周期。' % (sf(v0 / R2), sf(f)),
    r'Peak $=2.5\times2=5.0$ V, $V_\text{rms}=\dfrac{5.0}{\sqrt{2}}=%s$ V; one cycle occupies 5 divisions, $T=5\times2=10$ ms, $f=%s$ Hz. A: the peak value; C: two cycles (10 divisions) taken as one period; D: peak-to-peak value used and half a period taken as the period.' % (sf(v0 / R2), sf(f)),
    fig=cro(2.5, 5)))

# MC13 中：電水煲最大瞬時功率
pav = 2200
Q.append(mc(2,
    r'一個電水煲接到正弦交流市電，平均功率為 2200 W。假設電阻不變。在任何時刻，電水煲產生熱的最大速率是多少？',
    r'An electric kettle connected to the sinusoidal a.c. mains has an average power of 2200 W. Assume its resistance is constant. What is the maximum rate at which the kettle produces heat at any instant?',
    W_(2 * pav), [W_(pav), W_(pav * R2), W_(pav / 2)], 'D',
    r'瞬時功率最大值 $=\dfrac{V_0^2}{R}=\dfrac{(\sqrt{2}V_\text{rms})^2}{R}=2\times\dfrac{V_\text{rms}^2}{R}=2\times2200=4400$ W。A：平均功率；B：只乘 $\sqrt{2}$；C：除以 2。',
    r'Maximum instantaneous power $=\dfrac{V_0^2}{R}=\dfrac{(\sqrt{2}V_\text{rms})^2}{R}=2\times\dfrac{V_\text{rms}^2}{R}=2\times2200=4400$ W. A: the average power; B: multiplied by $\sqrt{2}$ only; C: divided by 2.'))

# MC14 中：令燈泡同樣亮的交流峰值
Q.append(mc(2,
    r'一盞電筒燈泡接到 6.0 V 的穩定直流電源時正常發光。若改用正弦交流電源，要令燈泡同樣光亮，交流電壓的峰值應是多少？假設燈泡的電阻不變。',
    r'A torch bulb lights normally when connected to a steady 6.0 V d.c. supply. If a sinusoidal a.c. supply is used instead, what should the peak value of the a.c. voltage be for the bulb to be equally bright? Assume the resistance of the bulb is constant.',
    V(6 * R2), [V(6 / R2), '6.0 V', '12 V'], 'B',
    r'亮度相同即平均功率相同，所以 $V_\text{rms}=6.0$ V，$V_0=\sqrt{2}\times6.0=%s$ V。A：除以 $\sqrt{2}$；C：把峰值當作方均根值；D：乘以 2。' % sf(6 * R2),
    r'Equal brightness means equal average power, so $V_\text{rms}=6.0$ V and $V_0=\sqrt{2}\times6.0=%s$ V. A: divided by $\sqrt{2}$; C: peak taken as the r.m.s. value; D: multiplied by 2.' % sf(6 * R2)))

# MC15 難：5 分鐘內產生的熱
v0, r, t = 34, 40, 300
pav = v0 ** 2 / (2 * r)
Q.append(mc(3,
    r'一個 40 $\Omega$ 的發熱元件接到峰值為 34 V 的正弦交流電源，通電 5 分鐘。假設電阻不變。發熱元件在這段時間內產生多少熱？',
    r'A 40 $\Omega$ heating element is connected to a sinusoidal a.c. supply of peak value 34 V for 5 minutes. Assume the resistance is constant. How much heat does the element produce in this time?',
    sf(pav * t) + ' J', [sf(2 * pav * t) + ' J', sf(pav * t * R2) + ' J', sf(pav * 5) + ' J'], 'A',
    r'$P_\text{av}=\dfrac{V_0^2}{2R}=\dfrac{34^2}{2\times40}=%s$ W，$E=Pt=%s\times300=%s$ J。B：把峰值當作方均根值；C：只把功率乘以 $\sqrt{2}$；D：時間未由分鐘轉為秒（$%s\times5$）。' % (sf(pav, 4), sf(pav, 4), sf(pav * t), sf(pav, 4)),
    r'$P_\text{av}=\dfrac{V_0^2}{2R}=\dfrac{34^2}{2\times40}=%s$ W, $E=Pt=%s\times300=%s$ J. B: peak taken as the r.m.s. value; C: power multiplied by $\sqrt{2}$; D: time not converted from minutes to seconds ($%s\times5$).' % (sf(pav, 4), sf(pav, 4), sf(pav * t), sf(pav, 4))))

# MC16 中：50 Hz 市電判斷
Q.append(mc(2,
    r'香港市電是 220 V（方均根值）、50 Hz 的正弦交流電。下列哪些敘述正確？\par (1) 市電電壓每秒有 100 次等於零。\par (2) 市電電壓每秒有 50 次達到約 $+311$ V。\par (3) 市電電壓在一個周期內的平均值是 220 V。',
    r'The mains in Hong Kong is a sinusoidal a.c. of 220 V (r.m.s.) and 50 Hz. Which of the following statements are correct?\par (1) The mains voltage is zero 100 times per second.\par (2) The mains voltage reaches about $+311$ V 50 times per second.\par (3) The average value of the mains voltage over one cycle is 220 V.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1) 每個周期電壓有 2 次為零，每秒 $2\times50=100$ 次，正確。(2) 每個周期只有 1 個正峰值 $220\sqrt{2}\approx311$ V，每秒 50 次，正確。(3) 錯：正負半周互相抵消，平均值是零；220 V 是方均根值。',
    r'(1) The voltage is zero twice per cycle, i.e. $2\times50=100$ times per second: correct. (2) There is one positive peak of $220\sqrt{2}\approx311$ V per cycle, i.e. 50 times per second: correct. (3) Wrong: the positive and negative halves cancel, so the average is zero; 220 V is the r.m.s. value.'))

# MC17 中：燒杯比較 → 峰值電流
ia = 1.6
Q.append(mc(2,
    r'兩個相同的發熱元件分別放在燒杯 P 和 Q 內，杯內盛有質量相等、初溫相同的水，如下圖所示。P 內的元件接到正弦交流電源，Q 內的元件接到直流電源（由電池組、變阻器和安培計組成）。調節變阻器，直至兩杯水以相同的速率升溫，這時安培計的讀數是 1.6 A。流過 P 內元件的交流電的峰值是多少？',
    r'Two identical heating elements are placed in beakers P and Q, which contain equal masses of water at the same initial temperature, as shown. The element in P is connected to a sinusoidal a.c. supply; the element in Q is connected to a d.c. supply (consisting of a battery, a rheostat and an ammeter). The rheostat is adjusted until the water in both beakers warms up at the same rate. The ammeter then reads 1.6 A. What is the peak value of the alternating current through the element in P?',
    A_(ia * R2), [A_(ia, 2), A_(ia / R2), A_(2 * ia, 2)], 'D',
    r'兩杯水升溫速率相同，即兩個元件的平均功率相同，所以交流電的方均根值等於直流電流 1.6 A。$I_0=\sqrt{2}\times1.6=%s$ A。A：方均根值；B：除以 $\sqrt{2}$；C：乘以 2。' % sf(ia * R2),
    r'Equal rates of temperature rise mean equal average power, so the r.m.s. value of the a.c. equals the d.c. 1.6 A. $I_0=\sqrt{2}\times1.6=%s$ A. A: the r.m.s. value; B: divided by $\sqrt{2}$; C: multiplied by 2.' % sf(ia * R2),
    **figs(beakers)))

# MC18 中：交流峰值 V0 與直流 V0/2 功率比
Q.append(mc(2,
    r'電阻器 X 接到峰值為 $V_0$ 的正弦交流電源，相同的電阻器 Y 接到 $\dfrac{V_0}{2}$ 的穩定直流電源。X 的平均功率與 Y 的功率之比是多少？',
    r'Resistor X is connected to a sinusoidal a.c. supply of peak value $V_0$, and an identical resistor Y is connected to a steady d.c. supply of $\dfrac{V_0}{2}$. What is the ratio of the average power of X to the power of Y?',
    '2 : 1', ['1 : 1', r'$\sqrt{2}$ : 1', '1 : 2'], 'A',
    r'$P_X=\dfrac{V_0^2}{2R}$，$P_Y=\dfrac{(V_0/2)^2}{R}=\dfrac{V_0^2}{4R}$，所以 $P_X:P_Y=2:1$。B：誤以為 $\dfrac{V_0}{2}$ 就是方均根值；C：忘記平方；D：比例倒轉。',
    r'$P_X=\dfrac{V_0^2}{2R}$ and $P_Y=\dfrac{(V_0/2)^2}{R}=\dfrac{V_0^2}{4R}$, so $P_X:P_Y=2:1$. B: $\dfrac{V_0}{2}$ wrongly taken as the r.m.s. value; C: squaring forgotten; D: ratio inverted.'))

# MC19 中：I–t 圖求平均功率
i0, r = 0.50, 120
Q.append(mc(2,
    r'一個 120 $\Omega$ 的電阻器接到正弦交流電源。下圖顯示通過電阻器的電流 $I$ 怎樣隨時間 $t$ 改變。電阻器的平均功率是多少？',
    r'A 120 $\Omega$ resistor is connected to a sinusoidal a.c. supply. The graph shows how the current $I$ through the resistor varies with time $t$. What is the average power of the resistor?',
    W_(i0 ** 2 * r / 2, 2), [W_(i0 ** 2 * r, 2), W_(2 * i0 ** 2 * r, 2), W_(i0 ** 2 * r / 4)], 'B',
    r'$P=I_\text{rms}^2R=\left(\dfrac{0.50}{\sqrt{2}}\right)^2\times120=15$ W。A：用了峰值；C：誤用 $2I_0^2R$；D：把 $I_\text{rms}$ 當作 $\dfrac{I_0}{2}$。',
    r'$P=I_\text{rms}^2R=\left(\dfrac{0.50}{\sqrt{2}}\right)^2\times120=15$ W. A: the peak value used; C: $2I_0^2R$ wrongly used; D: $I_\text{rms}$ taken as $\dfrac{I_0}{2}$.',
    fig=wave('I', 'A', '0.50', ['10', '20', '30', '40'])))

# MC20 中：峰對峰值求方均根值
vpp = 24
Q.append(mc(2,
    r'一個正弦交流電壓的 $V$–$t$ 線圖中，波峰與波谷之間的電壓差為 24 V，如下圖所示。該電壓的方均根值是多少？',
    r'In the $V$–$t$ graph of a sinusoidal alternating voltage, the voltage difference between a crest and a trough is 24 V, as shown. What is the r.m.s. value of the voltage?',
    V(vpp / 2 / R2), [V(vpp / R2), '12 V', '6.0 V'], 'C',
    r'峰值 $V_0=\dfrac{24}{2}=12$ V，$V_\text{rms}=\dfrac{12}{\sqrt{2}}=%s$ V。A：把 24 V 當作峰值；B：峰值；D：除以 4。' % sf(vpp / 2 / R2),
    r'Peak $V_0=\dfrac{24}{2}=12$ V, $V_\text{rms}=\dfrac{12}{\sqrt{2}}=%s$ V. A: 24 V taken as the peak; B: the peak value; D: divided by 4.' % sf(vpp / 2 / R2),
    fig=PIC + r'\draw[-{Stealth[length=2mm]}] (0,-1.6) -- (0,1.6) node[above] {$V$ / V};\draw[-{Stealth[length=2mm]}] (0,0) -- (7.6,0) node[right] {$t$};'
        + r'\draw[thick] ' + _curve('sin', 0, 6.0, 2, 1.1) + r';\draw[dashed,gray] (3.75,1.1) -- (6.75,1.1) (5.25,-1.1) -- (6.75,-1.1);'
        + r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (6.6,1.1) -- (6.6,-1.1);\node[right,fill=white,inner sep=1pt] at (6.65,0.55) {24 V};\node[below left] at (0,0) {0};' + END))

# MC21 中：頻率加倍，峰值不變
Q.append(mc(2,
    r'一個電阻器接到正弦交流電源。若把電源的頻率加倍，而峰值電壓不變，電阻器的平均功率會怎樣？假設電阻不變。',
    r'A resistor is connected to a sinusoidal a.c. supply. If the frequency of the supply is doubled while the peak voltage is unchanged, what happens to the average power of the resistor? Assume the resistance is constant.',
    ('不變', 'It remains unchanged.'),
    [('變為原來的 2 倍', 'It becomes 2 times the original.'),
     ('變為原來的一半', 'It becomes half the original.'),
     ('變為原來的 4 倍', 'It becomes 4 times the original.')], 'A',
    r'$P_\text{av}=\dfrac{V_0^2}{2R}$，與頻率無關；峰值不變，方均根值也不變，所以平均功率不變。B、C、D：誤以為功率與頻率有關。',
    r'$P_\text{av}=\dfrac{V_0^2}{2R}$ does not depend on frequency. With the same peak, the r.m.s. value is unchanged, so the average power is unchanged. B, C, D: power wrongly taken to depend on frequency.'))

# MC22 中：110 V 550 W 接到峰值 110 V 的交流電源
v, p = 110, 550
r = v ** 2 / p
Q.append(mc(2,
    r'一個標有「110 V, 550 W」的電熱器接到峰值為 110 V 的正弦交流電源。假設電阻不變。電熱器的平均功率是多少？',
    r'A heater marked ‘110 V, 550 W’ is connected to a sinusoidal a.c. supply of peak value 110 V. Assume the resistance is constant. What is the average power of the heater?',
    W_(p / 2), [W_(p / R2), W_(p), W_(p / 4)], 'D',
    r'$R=\dfrac{110^2}{550}=%s\ \Omega$，$P=\dfrac{V_0^2}{2R}=\dfrac{110^2}{2\times%s}=%s$ W（即額定功率的一半）。A：只除以 $\sqrt{2}$；B：把峰值當作方均根值；C：除以 4。' % (sf(r), sf(r), sf(p / 2)),
    r'$R=\dfrac{110^2}{550}=%s\ \Omega$, $P=\dfrac{V_0^2}{2R}=\dfrac{110^2}{2\times%s}=%s$ W (half the rated power). A: divided by $\sqrt{2}$ only; B: peak taken as the r.m.s. value; C: divided by 4.' % (sf(r), sf(r), sf(p / 2))))

# MC23 難：串聯二極管
p = 1000
Q.append(mc(3,
    r'一部電暖器接到交流市電時的平均功率為 1000 W。現把一個二極管與電暖器串聯後接到同一市電，令電流只能在每個周期的其中半個周期內流動，電暖器兩端的電壓如下圖所示。假設電暖器的電阻不變，二極管的電阻可略。電暖器的平均功率變為多少？',
    r'A heater has an average power of 1000 W when connected to the a.c. mains. A diode is now connected in series with the heater to the same mains, so that current can flow only during one half of each cycle. The voltage across the heater is shown below. Assume the resistance of the heater is constant and the resistance of the diode is negligible. What does the average power of the heater become?',
    W_(p / 2), [W_(p / R2), W_(p / 4), W_(p)], 'A',
    r'有電流的半個周期內，電暖器的情況與原來完全一樣；另外半個周期沒有電流、不產生熱。所以平均功率是原來的一半，即 500 W。B：功率只除以 $\sqrt{2}$；C：誤以為方均根電壓減半，功率變為 $\frac{1}{4}$；D：忽略了二極管的作用。',
    r'During the half cycle when current flows, the heater behaves exactly as before; during the other half there is no current and no heat. So the average power is half the original, i.e. 500 W. B: power divided by $\sqrt{2}$ only; C: r.m.s. voltage wrongly taken to be halved, giving $\frac{1}{4}$ of the power; D: the effect of the diode ignored.',
    fig=wave('V', 'V', '311', ['10', '20', '30', '40'], shape='half', neg=False)))

# MC24 中：判斷題
Q.append(mc(2,
    r'下列有關交流電的敘述，哪些正確？\par (1) $V_\text{rms}=\dfrac{V_0}{\sqrt{2}}$ 只適用於正弦交流電。\par (2) 把交流電壓表接到香港市電插座，讀數約為 311 V。\par (3) 同一電阻器接到 220 V 的直流電源或方均根值為 220 V 的交流電源時，產生熱的平均速率相同。',
    r'Which of the following statements about alternating current are correct?\par (1) $V_\text{rms}=\dfrac{V_0}{\sqrt{2}}$ applies only to sinusoidal a.c.\par (2) An a.c. voltmeter connected to a Hong Kong mains socket reads about 311 V.\par (3) The same resistor produces heat at the same average rate when connected to a 220 V d.c. supply or to an a.c. supply of r.m.s. value 220 V.',
    st('13'), [st('12'), st('3'), st('123')], 'A',
    r'(1) 正確：例如方波的方均根值等於峰值，不是 $\dfrac{V_0}{\sqrt{2}}$。(2) 錯：交流電壓表顯示方均根值，讀數約 220 V；311 V 是峰值。(3) 正確：這正是方均根值的定義。',
    r'(1) Correct: e.g. the r.m.s. value of a square wave equals its peak, not $\dfrac{V_0}{\sqrt{2}}$. (2) Wrong: an a.c. voltmeter shows the r.m.s. value, about 220 V; 311 V is the peak. (3) Correct: this is the definition of the r.m.s. value.'))

# MC25 難：示波器兩條波形比較
Q.append(mc(3,
    r'兩個交流電壓 X（實線）和 Y（虛線）分別接到兩個相同的電阻器，並用同一台示波器（相同的 Y 增益及時基設定）顯示，波形如下圖所示。接 X 的電阻器的平均功率與接 Y 的電阻器的平均功率之比是多少？X 的頻率與 Y 的頻率之比又是多少？',
    r'Two alternating voltages X (solid line) and Y (dashed line) are connected to two identical resistors and displayed on the same CRO (same Y-gain and time-base settings), as shown below. What is the ratio of the average power of the resistor connected to X to that of the resistor connected to Y? What is the ratio of the frequency of X to that of Y?',
    ('功率比 4 : 1；頻率比 1 : 2', 'power ratio 4 : 1; frequency ratio 1 : 2'),
    [('功率比 2 : 1；頻率比 1 : 2', 'power ratio 2 : 1; frequency ratio 1 : 2'),
     ('功率比 4 : 1；頻率比 2 : 1', 'power ratio 4 : 1; frequency ratio 2 : 1'),
     ('功率比 2 : 1；頻率比 2 : 1', 'power ratio 2 : 1; frequency ratio 2 : 1')], 'B',
    r'X 的峰值 3 格，Y 的峰值 1.5 格，峰值比 2 : 1；$P\propto V_0^2$，功率比 4 : 1。X 的周期 4 格，Y 的周期 2 格，$f=\dfrac{1}{T}$，頻率比 1 : 2。A、D：忘記功率與電壓的平方成正比；C、D：把周期比當作頻率比。',
    r'Peak of X is 3 divisions and of Y is 1.5 divisions, ratio 2 : 1; $P\propto V_0^2$ gives a power ratio of 4 : 1. Period of X is 4 divisions and of Y is 2 divisions; $f=\dfrac{1}{T}$ gives a frequency ratio of 1 : 2. A, D: power wrongly taken as proportional to voltage; C, D: ratio of periods taken as ratio of frequencies.',
    fig=cro(3, 4, amp2=1.5, per2=2)))

# MC26 難：升溫所需時間
t_dc = 5.0
Q.append(mc(3,
    r'一個發熱元件放在一杯水中。元件接到 12 V 的穩定直流電源時，水溫在 5.0 分鐘內上升 8.0 °C。若把同一元件改接到峰值為 12 V 的正弦交流電源，要令同一杯水（相同初溫）上升 8.0 °C 需時多久？假設元件的電阻不變，熱散失可略。',
    r'A heating element is placed in a cup of water. When the element is connected to a steady 12 V d.c. supply, the water temperature rises by 8.0 °C in 5.0 minutes. If the same element is connected instead to a sinusoidal a.c. supply of peak value 12 V, how long does it take to raise the temperature of the same water (same initial temperature) by 8.0 °C? Assume the resistance of the element is constant and heat loss is negligible.',
    '10 min', [sf(t_dc * R2) + ' min', '5.0 min', '2.5 min'], 'C',
    r'交流電的平均功率 $=\dfrac{(12/\sqrt{2})^2}{R}=\dfrac{1}{2}\cdot\dfrac{12^2}{R}$，是直流時的一半。所需熱量相同，時間加倍：$2\times5.0=10$ min。A：功率只除以 $\sqrt{2}$；B：把峰值當作方均根值；D：比例倒轉。',
    r'The average a.c. power $=\dfrac{(12/\sqrt{2})^2}{R}=\dfrac{1}{2}\cdot\dfrac{12^2}{R}$, half the d.c. power. The same heat is needed, so the time is doubled: $2\times5.0=10$ min. A: power divided by $\sqrt{2}$ only; B: peak taken as the r.m.s. value; D: ratio inverted.'))

# MC27 中：電線絕緣層要承受的最高電壓
v = 230
Q.append(mc(2,
    r'某地的市電是 230 V（方均根值）的正弦交流電。接到市電的電線，其絕緣層要承受的最高電壓最少是多少？',
    r'The mains in a place is a sinusoidal a.c. of 230 V (r.m.s.). What is the minimum value of the maximum voltage that the insulation of a cable connected to the mains must withstand?',
    V(v * R2), [V(v), V(v / R2), V(2 * v)], 'B',
    r'電壓的大小最大時等於峰值 $230\sqrt{2}=%s$ V，絕緣層最少要承受這個電壓。A：方均根值；C：除以 $\sqrt{2}$；D：乘以 2。' % sf(v * R2),
    r'The largest magnitude of the voltage is the peak, $230\sqrt{2}=%s$ V, so the insulation must withstand at least this voltage. A: the r.m.s. value; C: divided by $\sqrt{2}$; D: multiplied by 2.' % sf(v * R2)))

# MC28 難：0 / +12 V 方波
Q.append(mc(3,
    r'一個電阻器兩端的電壓如下圖所示：在每個周期中，電壓在半個周期內是 12 V，另外半個周期內是零。多少伏特的穩定直流電壓可在同一電阻器中以相同的平均速率產生熱？',
    r'The voltage across a resistor is shown below: in each cycle the voltage is 12 V for half a period and zero for the other half. What steady d.c. voltage would produce heat in the same resistor at the same average rate?',
    V(12 / R2), ['6.0 V', '12 V', V(12 / R2 / 2)], 'D',
    r'平均功率 $=\dfrac{1}{2}\cdot\dfrac{12^2}{R}$。令 $\dfrac{V^2}{R}=\dfrac{12^2}{2R}$，$V=\dfrac{12}{\sqrt{2}}=%s$ V。A：取了電壓的平均值 6.0 V（熱效應與 $V^2$ 有關，不是與 $V$ 成正比）；B：忽略了沒有電壓的半個周期；C：再多除以 2。' % sf(12 / R2),
    r'Average power $=\dfrac{1}{2}\cdot\dfrac{12^2}{R}$. Setting $\dfrac{V^2}{R}=\dfrac{12^2}{2R}$ gives $V=\dfrac{12}{\sqrt{2}}=%s$ V. A: the average voltage 6.0 V taken (heating depends on $V^2$, not on $V$); B: the half period with zero voltage ignored; C: divided by 2 again.' % sf(12 / R2),
    fig=wave('V', 'V', '12', ['5', '10', '15', '20'], shape='sq', sq_levels=[(0, 0.5, 1.1), (0.5, 1, 0)], neg=False)))

# MC29 易：交流安培計讀數 → 峰值
ia = 1.5
Q.append(mc(1,
    r'一個交流安培計與一個焗爐的發熱元件串聯，讀數為 1.5 A。流過發熱元件的電流的峰值是多少？',
    r'An a.c. ammeter in series with the heating element of an oven reads 1.5 A. What is the peak value of the current through the element?',
    A_(ia * R2), [A_(ia / R2), A_(ia, 2), A_(2 * ia, 2)], 'C',
    r'交流安培計顯示方均根值，$I_0=\sqrt{2}\times1.5=%s$ A。A：除以 $\sqrt{2}$；B：誤以為讀數是峰值；D：乘以 2。' % sf(ia * R2),
    r'An a.c. ammeter shows the r.m.s. value, so $I_0=\sqrt{2}\times1.5=%s$ A. A: divided by $\sqrt{2}$; B: reading wrongly taken as the peak value; D: multiplied by 2.' % sf(ia * R2)))

# MC30 易：60 Hz 周期
Q.append(mc(1,
    r'某國家的市電頻率是 60 Hz。市電的周期是多少？',
    r'The mains frequency in a country is 60 Hz. What is the period of the mains?',
    sf(1000 / 60) + ' ms', [sf(1000 / 120) + ' ms', '60 ms', sf(2000 / 60) + ' ms'], 'B',
    r'$T=\dfrac{1}{f}=\dfrac{1}{60}=%s$ s $=%s$ ms。A：半個周期；C：誤以為 $T=f$；D：兩個周期。' % (sf(1 / 60), sf(1000 / 60)),
    r'$T=\dfrac{1}{f}=\dfrac{1}{60}=%s$ s $=%s$ ms. A: half a period; C: $T=f$ wrongly assumed; D: two periods.' % (sf(1 / 60), sf(1000 / 60))))

# MC31 中：燈泡峰值電流
v, p = 220, 60
irms = p / v
Q.append(mc(2,
    r'一盞標有「220 V, 60 W」的燈泡接到 220 V 的交流市電，正常發光。流過燈泡的電流的峰值是多少？',
    r'A lamp marked ‘220 V, 60 W’ is connected to the 220 V a.c. mains and lights normally. What is the peak value of the current through the lamp?',
    A_(irms * R2), [A_(irms), A_(irms / R2), A_(2 * irms)], 'D',
    r'$I_\text{rms}=\dfrac{60}{220}=%s$ A，$I_0=\sqrt{2}\times%s=%s$ A。A：方均根值；B：除以 $\sqrt{2}$；C：乘以 2。' % (sf(irms), sf(irms), sf(irms * R2)),
    r'$I_\text{rms}=\dfrac{60}{220}=%s$ A, $I_0=\sqrt{2}\times%s=%s$ A. A: the r.m.s. value; B: divided by $\sqrt{2}$; C: multiplied by 2.' % (sf(irms), sf(irms), sf(irms * R2))))

# MC32 易：由電錶讀數求電阻
vr, ir = 12.0, 0.80
Q.append(mc(1,
    r'在下圖的電路中，交流伏特計的讀數為 12.0 V，交流安培計的讀數為 0.80 A。電阻器 $R$ 的電阻是多少？',
    r'In the circuit shown, the a.c. voltmeter reads 12.0 V and the a.c. ammeter reads 0.80 A. What is the resistance of resistor $R$?',
    sf(vr / ir) + r' $\Omega$', [sf(vr / ir * R2) + r' $\Omega$', sf(vr / ir / R2) + r' $\Omega$', sf(vr / ir * 2) + r' $\Omega$'], 'C',
    r'兩個電錶都顯示方均根值，$R=\dfrac{V_\text{rms}}{I_\text{rms}}=\dfrac{12.0}{0.80}=15.0\ \Omega$（用峰值相除也得到相同結果）。A：只把電壓換成峰值；B：只把電流換成峰值；D：乘以 2。',
    r'Both meters show r.m.s. values: $R=\dfrac{V_\text{rms}}{I_\text{rms}}=\dfrac{12.0}{0.80}=15.0\ \Omega$ (the ratio of the peak values gives the same result). A: only the voltage converted to its peak; B: only the current converted to its peak; D: multiplied by 2.',
    **figs(circ, meter='A', vm=True)))

# MC33 中：平均功率的表達式
Q.append(mc(2,
    r'一個電阻器接到正弦交流電源，$V_0$ 和 $I_0$ 分別是電壓和電流的峰值，$V_\text{rms}$ 和 $I_\text{rms}$ 分別是電壓和電流的方均根值。下列哪些式子等於電阻器的平均功率？\par (1) $V_\text{rms}I_\text{rms}$\par (2) $\dfrac{1}{2}V_0I_0$\par (3) $\dfrac{V_0I_0}{\sqrt{2}}$',
    r'A resistor is connected to a sinusoidal a.c. supply. $V_0$ and $I_0$ are the peak values of the voltage and current, and $V_\text{rms}$ and $I_\text{rms}$ are their r.m.s. values. Which of the following expressions equal the average power of the resistor?\par (1) $V_\text{rms}I_\text{rms}$\par (2) $\dfrac{1}{2}V_0I_0$\par (3) $\dfrac{V_0I_0}{\sqrt{2}}$',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'$P=V_\text{rms}I_\text{rms}=\dfrac{V_0}{\sqrt{2}}\cdot\dfrac{I_0}{\sqrt{2}}=\dfrac{1}{2}V_0I_0$，所以 (1)、(2) 正確。(3) 錯：只除了一次 $\sqrt{2}$。',
    r'$P=V_\text{rms}I_\text{rms}=\dfrac{V_0}{\sqrt{2}}\cdot\dfrac{I_0}{\sqrt{2}}=\dfrac{1}{2}V_0I_0$, so (1) and (2) are correct. (3) is wrong: $\sqrt{2}$ is divided only once.'))

# MC34 中：喇叭峰值電流
vr, r = 4.0, 8.0
Q.append(mc(2,
    r'一部訊號產生器把正弦交流電壓加在一個 8.0 $\Omega$ 的喇叭兩端，電壓的方均根值為 4.0 V。把喇叭當作一個電阻器。流過喇叭的電流的峰值是多少？',
    r'A signal generator applies a sinusoidal alternating voltage of r.m.s. value 4.0 V across an 8.0 $\Omega$ loudspeaker. Treat the loudspeaker as a resistor. What is the peak value of the current through the loudspeaker?',
    A_(vr / r * R2), ['0.50 A', A_(vr / r / R2), '1.0 A'], 'B',
    r'$I_\text{rms}=\dfrac{4.0}{8.0}=0.50$ A，$I_0=\sqrt{2}\times0.50=%s$ A。A：方均根值；C：除以 $\sqrt{2}$；D：乘以 2。' % sf(vr / r * R2),
    r'$I_\text{rms}=\dfrac{4.0}{8.0}=0.50$ A, $I_0=\sqrt{2}\times0.50=%s$ A. A: the r.m.s. value; C: divided by $\sqrt{2}$; D: multiplied by 2.' % sf(vr / r * R2)))

# MC35 難：兩個電阻器串聯接交流電
v0, r1, r2 = 200, 40, 60
irms = v0 / R2 / (r1 + r2)
p2 = irms ** 2 * r2
Q.append(mc(3,
    r'一個 40 $\Omega$ 和一個 60 $\Omega$ 的電阻器串聯，接到峰值為 200 V 的正弦交流電源。60 $\Omega$ 電阻器的平均功率是多少？',
    r'A 40 $\Omega$ resistor and a 60 $\Omega$ resistor are connected in series to a sinusoidal a.c. supply of peak value 200 V. What is the average power of the 60 $\Omega$ resistor?',
    W_(p2), [W_(2 * p2), W_(irms ** 2 * r1), W_((v0 / R2) ** 2 / r2)], 'D',
    r'$I_\text{rms}=\dfrac{200/\sqrt{2}}{40+60}=%s$ A，$P=I_\text{rms}^2R=(%s)^2\times60=%s$ W。A：把峰值當作方均根值；B：計算了 40 $\Omega$ 電阻器的功率；C：誤以為整個電源電壓都在 60 $\Omega$ 電阻器兩端。' % (sf(irms), sf(irms), sf(p2)),
    r'$I_\text{rms}=\dfrac{200/\sqrt{2}}{40+60}=%s$ A, $P=I_\text{rms}^2R=(%s)^2\times60=%s$ W. A: peak taken as the r.m.s. value; B: power of the 40 $\Omega$ resistor calculated; C: the whole supply voltage wrongly taken to be across the 60 $\Omega$ resistor.' % (sf(irms), sf(irms), sf(p2))))

# MC36 中：由 V–t 圖求方均根電流
v0, r = 30, 50
Q.append(mc(2,
    r'下圖顯示一個 50 $\Omega$ 電阻器兩端的正弦交流電壓 $V$ 怎樣隨時間 $t$ 改變。流過電阻器的電流的方均根值是多少？',
    r'The graph shows how the sinusoidal alternating voltage $V$ across a 50 $\Omega$ resistor varies with time $t$. What is the r.m.s. value of the current through the resistor?',
    A_(v0 / r / R2), [A_(v0 / r), A_(v0 / r / 2), A_(v0 / r * R2)], 'C',
    r'$V_0=30$ V，$I_0=\dfrac{30}{50}=0.600$ A，$I_\text{rms}=\dfrac{0.600}{\sqrt{2}}=%s$ A。A：峰值電流；B：除以 2；D：乘以 $\sqrt{2}$。' % sf(v0 / r / R2),
    r'$V_0=30$ V, $I_0=\dfrac{30}{50}=0.600$ A, $I_\text{rms}=\dfrac{0.600}{\sqrt{2}}=%s$ A. A: the peak current; B: divided by 2; D: multiplied by $\sqrt{2}$.' % sf(v0 / r / R2),
    fig=wave('V', 'V', '30', ['5', '10', '15', '20'])))

# MC37 中：燈泡亮度比較
Q.append(mc(2,
    r'兩盞相同的燈泡 L$_1$ 和 L$_2$，L$_1$ 接到 6.0 V 的穩定直流電源，L$_2$ 接到峰值為 8.5 V 的正弦交流電源。假設燈泡的電阻不變。下列哪一項最能描述兩盞燈泡的亮度？',
    r'Two identical lamps L$_1$ and L$_2$: L$_1$ is connected to a steady 6.0 V d.c. supply and L$_2$ to a sinusoidal a.c. supply of peak value 8.5 V. Assume the resistance of the lamps is constant. Which of the following best describes the brightness of the two lamps?',
    ('兩盞燈泡差不多一樣亮', 'The two lamps are about equally bright.'),
    [('L$_2$ 較亮，因為它的峰值電壓較高', 'L$_2$ is brighter because its peak voltage is higher.'),
     ('L$_1$ 較亮，因為交流電的平均電流是零', 'L$_1$ is brighter because the average alternating current is zero.'),
     ('L$_2$ 較暗，因為它的電壓有時是零', 'L$_2$ is dimmer because its voltage is sometimes zero.')], 'B',
    r'$V_\text{rms}=\dfrac{8.5}{\sqrt{2}}=%s$ V，約等於 6.0 V，所以兩盞燈泡的平均功率差不多，亮度差不多。A：亮度由方均根值決定，不是峰值；C：電流的平均值雖為零，但熱效應與 $I^2$ 有關；D：已由方均根值計及電壓的變化。' % sf(8.5 / R2),
    r'$V_\text{rms}=\dfrac{8.5}{\sqrt{2}}=%s$ V, about 6.0 V, so the average powers and hence the brightness are about the same. A: brightness depends on the r.m.s. value, not the peak; C: the average current is zero but heating depends on $I^2$; D: the variation of the voltage is already taken into account by the r.m.s. value.' % sf(8.5 / R2)))

# MC38 易：電水煲平均功率
v, r = 220, 24.2
Q.append(mc(1,
    r'一個電水煲的發熱元件的電阻是 24.2 $\Omega$，接到 220 V 的交流市電。假設電阻不變。電水煲的平均功率是多少？',
    r'The heating element of an electric kettle has a resistance of 24.2 $\Omega$ and is connected to the 220 V a.c. mains. Assume the resistance is constant. What is the average power of the kettle?',
    W_(v ** 2 / r), [W_(2 * v ** 2 / r), W_(v / r), W_(v ** 2 / r / R2)], 'D',
    r'220 V 是方均根值，$P=\dfrac{220^2}{24.2}=%s$ W。A：把峰值 311 V 代入 $\dfrac{V^2}{R}$；B：計算了電流 $\dfrac{V}{R}$；C：除以 $\sqrt{2}$。' % sf(v ** 2 / r),
    r'220 V is the r.m.s. value, $P=\dfrac{220^2}{24.2}=%s$ W. A: the peak 311 V substituted into $\dfrac{V^2}{R}$; B: current $\dfrac{V}{R}$ calculated; C: divided by $\sqrt{2}$.' % sf(v ** 2 / r)))

# MC39 難：電費
v0, r, hrs, rate = 311, 48.4, 3, 1.1
pav = (v0 / R2) ** 2 / r
cost = pav / 1000 * hrs * rate
Q.append(mc(3,
    r'一部電暖器的發熱元件電阻為 48.4 $\Omega$，接到峰值為 311 V 的正弦交流市電，連續使用 3 小時。每 kW h 電能的電費是 \$1.1。假設電阻不變。所需電費約是多少？',
    r'The heating element of a heater has a resistance of 48.4 $\Omega$. It is connected to the sinusoidal a.c. mains of peak value 311 V and used for 3 hours. Electrical energy costs \$1.1 per kW h. Assume the resistance is constant. What is the cost, approximately?',
    r'\$' + sf(cost), [r'\$' + sf(2 * cost), r'\$' + sf(cost * 60), r'\$' + sf(cost / 3)], 'C',
    r'$V_\text{rms}=\dfrac{311}{\sqrt{2}}\approx220$ V，$P=\dfrac{220^2}{48.4}\approx1000$ W $=1.00$ kW；$E=1.00\times3=3.00$ kW h；電費 $=3.00\times1.1\approx$ \$%s。A：把峰值代入 $\dfrac{V^2}{R}$；B：時間用了分鐘；D：漏乘時間。' % sf(cost),
    r'$V_\text{rms}=\dfrac{311}{\sqrt{2}}\approx220$ V, $P=\dfrac{220^2}{48.4}\approx1000$ W $=1.00$ kW; $E=1.00\times3=3.00$ kW h; cost $=3.00\times1.1\approx$ \$%s. A: peak substituted into $\dfrac{V^2}{R}$; B: time in minutes used; D: time not multiplied.' % sf(cost)))

# MC40 易：rms → 峰對峰值
ir = 3.5
Q.append(mc(1,
    r'一個交流電流的方均根值為 3.5 A。該電流的最大值與最小值相差多少？',
    r'An alternating current has an r.m.s. value of 3.5 A. What is the difference between the maximum and the minimum values of the current?',
    A_(2 * ir * R2), [A_(ir * R2), '7.0 A', A_(ir / R2)], 'A',
    r'$I_0=\sqrt{2}\times3.5=%s$ A；最大值 $+I_0$，最小值 $-I_0$，相差 $2I_0=%s$ A。B：只求了峰值；C：用 $2I_\text{rms}$；D：方均根值除以 $\sqrt{2}$。' % (sf(ir * R2), sf(2 * ir * R2)),
    r'$I_0=\sqrt{2}\times3.5=%s$ A; the maximum is $+I_0$ and the minimum is $-I_0$, so the difference is $2I_0=%s$ A. B: only the peak found; C: $2I_\text{rms}$ used; D: r.m.s. value divided by $\sqrt{2}$.' % (sf(ir * R2), sf(2 * ir * R2))))

# MC41 易：交流電的特點
Q.append(mc(1,
    r'下列哪一項是交流電與直流電的主要分別？',
    r'Which of the following is the main difference between alternating current and direct current?',
    ('交流電的方向不斷周期性地反轉，直流電的方向不變', 'The direction of a.c. reverses periodically while the direction of d.c. does not change.'),
    [('交流電只可以由電池提供', 'A.c. can only be provided by batteries.'),
     ('交流電不能令電阻器發熱', 'A.c. cannot heat up a resistor.'),
     ('交流電的電流大小一定比直流電的大', 'The size of an alternating current must be larger than that of a direct current.')], 'D',
    r'交流電的方向周期性地反轉。A：電池提供的是直流電；B：交流電一樣有熱效應；C：電流大小與是否交流無關。',
    r'The direction of a.c. reverses periodically. A: batteries provide d.c.; B: a.c. also has a heating effect; C: the size of a current has nothing to do with whether it is a.c.'))

# MC42 中：I–t 圖（時間以 s 計）求頻率
Q.append(mc(2,
    r'下圖顯示一個交流電流 $I$ 怎樣隨時間 $t$ 改變。該電流的頻率是多少？',
    r'The graph shows how an alternating current $I$ varies with time $t$. What is the frequency of the current?',
    '25 Hz', ['50 Hz', '12.5 Hz', '0.040 Hz'], 'B',
    r'由圖可見，0.02 s 是半個周期，$T=0.04$ s，$f=\dfrac{1}{0.04}=25$ Hz。A：把半個周期當作周期；C：把兩個周期當作一個周期；D：誤以為 $f=T$。',
    r'From the graph, 0.02 s is half a period, so $T=0.04$ s and $f=\dfrac{1}{0.04}=25$ Hz. A: half a period taken as the period; C: two periods taken as one period; D: $f=T$ wrongly assumed.',
    fig=wave('I', 'A', '2.0', ['', '0.04', '', '0.08'], tunit='s')))

# MC43 易：同樣發熱的直流電流
i0 = 5.0
Q.append(mc(1,
    r'流過一支電烙鐵的正弦交流電的峰值為 5.0 A。多大的穩定直流電流過同一電烙鐵時，會以相同的平均速率產生熱？',
    r'The sinusoidal alternating current through a soldering iron has a peak value of 5.0 A. What steady direct current through the same soldering iron would produce heat at the same average rate?',
    A_(i0 / R2), ['5.0 A', '2.5 A', A_(i0 * R2)], 'C',
    r'所求的直流電流即方均根值：$\dfrac{5.0}{\sqrt{2}}=%s$ A。A：峰值；B：除以 2；D：乘以 $\sqrt{2}$。' % sf(i0 / R2),
    r'The required direct current is the r.m.s. value: $\dfrac{5.0}{\sqrt{2}}=%s$ A. A: the peak value; B: divided by 2; D: multiplied by $\sqrt{2}$.' % sf(i0 / R2)))

# MC44 難：哪些改變令平均功率變為 4 倍
Q.append(mc(3,
    r'一個電阻器 $R$ 接到一部訊號產生器，訊號產生器輸出正弦交流電壓，峰值為 $V_0$，頻率為 $f$，內阻可略。下列哪些改變會令電路的總平均功率變為原來的 4 倍？\par (1) 把 $V_0$ 加倍，$f$ 不變\par (2) 把 $V_0$ 和 $f$ 都加倍\par (3) 把另一個與 $R$ 相同的電阻器跟 $R$ 串聯，並把 $V_0$ 加倍',
    r'A resistor $R$ is connected to a signal generator that gives a sinusoidal alternating voltage of peak value $V_0$ and frequency $f$, with negligible internal resistance. Which of the following changes would make the total average power of the circuit 4 times the original?\par (1) doubling $V_0$ with $f$ unchanged\par (2) doubling both $V_0$ and $f$\par (3) connecting another resistor identical to $R$ in series with $R$ and doubling $V_0$',
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'$P=\dfrac{V_0^2}{2R_\text{總}}$。(1) $V_0$ 加倍，$P$ 變為 4 倍，正確。(2) 頻率不影響平均功率，同 (1)，正確。(3) 總電阻變為 $2R$，$P=\dfrac{(2V_0)^2}{2(2R)}=2\times\dfrac{V_0^2}{2R}$，只是 2 倍，錯。',
    r'$P=\dfrac{V_0^2}{2R_\text{total}}$. (1) Doubling $V_0$ makes $P$ 4 times: correct. (2) Frequency does not affect the average power, so same as (1): correct. (3) Total resistance becomes $2R$, $P=\dfrac{(2V_0)^2}{2(2R)}=2\times\dfrac{V_0^2}{2R}$, only 2 times: wrong.'))

# MC45 難：由伏特計讀數求 Y 增益
vr, amp = 7.07, 2.5
v0 = vr * R2
Q.append(mc(3,
    r'一個正弦交流電壓接到示波器及一個交流伏特計。伏特計的讀數為 7.07 V，示波器屏幕上的波形如下圖所示。示波器的 Y 增益設定是多少？',
    r'A sinusoidal alternating voltage is connected to a CRO and an a.c. voltmeter. The voltmeter reads 7.07 V and the trace on the CRO screen is shown below. What is the Y-gain setting of the CRO?',
    ('每格 %s V' % sf(v0 / amp, 2), '%s V per division' % sf(v0 / amp, 2)),
    [('每格 %s V' % sf(vr / amp), '%s V per division' % sf(vr / amp)),
     ('每格 %s V' % sf(v0 / (2 * amp), 2), '%s V per division' % sf(v0 / (2 * amp), 2)),
     ('每格 %s V' % sf(vr * 2 / amp), '%s V per division' % sf(vr * 2 / amp))], 'B',
    r'伏特計讀數是方均根值，$V_0=\sqrt{2}\times7.07=10.0$ V；波峰離中線 2.5 格，Y 增益 $=\dfrac{10.0}{2.5}=4.0$ V/格。A：把方均根值當作峰值；C：用了波峰至波谷的 5 格；D：乘以 2 而不是 $\sqrt{2}$。',
    r'The voltmeter reading is the r.m.s. value, $V_0=\sqrt{2}\times7.07=10.0$ V; the crest is 2.5 divisions above the centre line, so Y-gain $=\dfrac{10.0}{2.5}=4.0$ V per division. A: r.m.s. value taken as the peak; C: the 5 divisions from crest to trough used; D: multiplied by 2 instead of $\sqrt{2}$.',
    fig=cro(2.5, 4)))

# MC46 中：示波器上的交流與直流
Q.append(mc(2,
    r'一個交流電壓 X 和一個直流電壓 Y 分別接到兩個相同的電阻器，並用同一台示波器（相同的 Y 增益設定）顯示，如下圖所示。接 X 的電阻器的平均功率與接 Y 的電阻器的功率之比是多少？',
    r'An alternating voltage X and a direct voltage Y are connected to two identical resistors and displayed on the same CRO (same Y-gain setting), as shown below. What is the ratio of the average power of the resistor connected to X to the power of the resistor connected to Y?',
    '1 : 2', ['1 : 1', r'1 : $\sqrt{2}$', '2 : 1'], 'C',
    r'X 的峰值與 Y 的電壓同為 2 格（設為 $V$）。X 的方均根值為 $\dfrac{V}{\sqrt{2}}$，平均功率 $\dfrac{V^2}{2R}$；Y 的功率 $\dfrac{V^2}{R}$。所以比為 1 : 2。A：把峰值當作方均根值；B：忘記平方；D：比例倒轉。',
    r'The peak of X and the voltage of Y are both 2 divisions (call it $V$). The r.m.s. value of X is $\dfrac{V}{\sqrt{2}}$, so its average power is $\dfrac{V^2}{2R}$; the power with Y is $\dfrac{V^2}{R}$. The ratio is 1 : 2. A: peak taken as the r.m.s. value; B: squaring forgotten; D: ratio inverted.',
    fig=cro(2, 5, dc=2, labs=[(-4.9, 2.35, 'Y'), (-1.55, -2.55, 'X')])))

# MC47 難：瞬時功率判斷
Q.append(mc(3,
    r'一部電暖器接到 220 V（方均根值）、50 Hz 的正弦交流市電。假設電阻不變。下列哪些敘述正確？\par (1) 電暖器產生熱的最大速率是平均功率的 2 倍。\par (2) 電暖器產生熱的速率每秒有 100 次為零。\par (3) 雖然電流不斷改變方向，電暖器產生熱的速率從不會是負值。',
    r'A heater is connected to the sinusoidal a.c. mains of 220 V (r.m.s.) and 50 Hz. Assume the resistance is constant. Which of the following statements are correct?\par (1) The maximum rate of heat production of the heater is 2 times its average power.\par (2) The rate of heat production of the heater is zero 100 times per second.\par (3) Although the current keeps changing direction, the rate of heat production of the heater is never negative.',
    st('123'), [st('12'), st('13'), st('23')], 'A',
    r'(1) 最大瞬時功率 $=\dfrac{V_0^2}{R}=\dfrac{2V_\text{rms}^2}{R}$，是平均功率的 2 倍。(2) 電壓每個周期有 2 次為零，每秒 100 次，這些時刻功率為零。(3) 功率 $=\dfrac{V^2}{R}$，無論 $V$ 是正或負，都不會是負值。三句都正確。',
    r'(1) Maximum instantaneous power $=\dfrac{V_0^2}{R}=\dfrac{2V_\text{rms}^2}{R}$, twice the average power. (2) The voltage is zero twice per cycle, i.e. 100 times per second, and the power is zero at those instants. (3) Power $=\dfrac{V^2}{R}$ is never negative whether $V$ is positive or negative. All three are correct.'))

# MC48 中：電熱毯 kW h
vr, r, hrs = 24, 32, 8
p = vr ** 2 / r
e = p / 1000 * hrs
Q.append(mc(2,
    r'一張電熱毯的控制器向電熱線供應方均根值為 24 V 的交流電壓。電熱線的電阻是 32 $\Omega$，可當作不變。電熱毯使用了 8 小時，消耗了多少電能？',
    r'The controller of an electric blanket supplies an alternating voltage of r.m.s. value 24 V to the heating wire. The resistance of the heating wire is 32 $\Omega$ and can be taken as constant. The blanket is used for 8 hours. How much electrical energy is consumed?',
    sf(e) + ' kW h', [sf(2 * e) + ' kW h', sf(p / 1000) + ' kW h', sf(e * 1000) + ' kW h'], 'D',
    r'$P=\dfrac{24^2}{32}=18$ W $=0.018$ kW，$E=0.018\times8=%s$ kW h。A：把 24 V 當作峰值再乘 $\sqrt{2}$ 代入；B：漏乘時間；C：功率未由 W 轉為 kW。' % sf(e),
    r'$P=\dfrac{24^2}{32}=18$ W $=0.018$ kW, $E=0.018\times8=%s$ kW h. A: the peak $24\sqrt{2}$ V substituted; B: time not multiplied; C: power not converted from W to kW.' % sf(e)))

# MC49 中：由平均功率求峰值電壓
r, p = 60, 240
Q.append(mc(2,
    r'一個 60 $\Omega$ 的發熱元件接到正弦交流電源時，平均功率為 240 W。假設電阻不變。電源電壓的峰值是多少？',
    r'A 60 $\Omega$ heating element connected to a sinusoidal a.c. supply has an average power of 240 W. Assume the resistance is constant. What is the peak value of the supply voltage?',
    V(math.sqrt(2 * p * r)), [V(math.sqrt(p * r)), V(math.sqrt(p * r) * 2), V(math.sqrt(p * r) / R2)], 'B',
    r'$V_\text{rms}=\sqrt{PR}=\sqrt{240\times60}=120$ V，$V_0=\sqrt{2}\times120=%s$ V。A：方均根值；C：乘以 2；D：除以 $\sqrt{2}$。' % sf(math.sqrt(2 * p * r)),
    r'$V_\text{rms}=\sqrt{PR}=\sqrt{240\times60}=120$ V, $V_0=\sqrt{2}\times120=%s$ V. A: the r.m.s. value; C: multiplied by 2; D: divided by $\sqrt{2}$.' % sf(math.sqrt(2 * p * r))))

# MC50 中：每秒達到最大發熱速率的次數
Q.append(mc(2,
    r'一盞燈絲燈泡接到 50 Hz 的正弦交流市電。燈絲產生熱的速率每秒有多少次達到最大值？',
    r'A filament lamp is connected to the 50 Hz sinusoidal a.c. mains. How many times per second does the rate of heat production in the filament reach its maximum?',
    '100', ['50', '25', '200'], 'C',
    r'功率 $=\dfrac{V^2}{R}$，電壓在正峰值和負峰值時功率都是最大。每個周期有 1 個正峰值和 1 個負峰值，每秒 $2\times50=100$ 次。A：只計正峰值；B：除以 2；D：乘以 4。',
    r'Power $=\dfrac{V^2}{R}$ is maximum at both the positive and negative peaks of the voltage. Each cycle has one positive and one negative peak, so it happens $2\times50=100$ times per second. A: only positive peaks counted; B: divided by 2; D: multiplied by 4.'))

# =====================================================================
# SQ（30 題）
# =====================================================================
# SQ1 易：日本市電
v, f = 100, 60
Q.append(sq(1,
    r'日本西部的市電是方均根值 100 V、頻率 60 Hz 的正弦交流電。',
    r'The mains in western Japan is a sinusoidal a.c. of r.m.s. value 100 V and frequency 60 Hz.',
    [P(1, 2, r'求市電電壓的峰值。', r'Find the peak value of the mains voltage.',
       r'$V_0=\sqrt{2}\times100=%s$ V \quad 1A' % sf(v * R2), r'$V_0=\sqrt{2}\times100=%s$ V \quad 1A' % sf(v * R2), '1A'),
     P(2, 2, r'求市電的周期，以及電流每秒改變方向的次數。', r'Find the period of the mains and the number of times per second the current changes direction.',
       r'$T=\dfrac{1}{60}=%s$ s \quad 1A；每秒改變方向 $2\times60=120$ 次 \quad 1A' % sf(1 / f),
       r'$T=\dfrac{1}{60}=%s$ s \quad 1A; it changes direction $2\times60=120$ times per second \quad 1A' % sf(1 / f), '1A+1A'),
     P(2, 3, r'一個在香港購買、標有「220 V, 1100 W」的電熱水壺在日本西部使用。假設電阻不變，求它在當地的平均功率。', r'An electric kettle bought in Hong Kong and marked ‘220 V, 1100 W’ is used in western Japan. Assuming the resistance is constant, find its average power there.',
       r'$R=\dfrac{220^2}{1100}=44\ \Omega$ \quad 1M；$P=\dfrac{100^2}{44}=%s$ W \quad 1A' % sf(v ** 2 / 44),
       r'$R=\dfrac{220^2}{1100}=44\ \Omega$ \quad 1M; $P=\dfrac{100^2}{44}=%s$ W \quad 1A' % sf(v ** 2 / 44), '1M+1A')]))

# SQ2 易：示波器讀數
amp, per, yg, tb = 3.5, 4, 0.5, 5
v0 = amp * yg
Q.append(sq(1,
    r'一部訊號產生器的輸出接到示波器，屏幕上的波形如下圖所示。Y 增益設定為每格 0.5 V，時基設定為每格 5 ms。',
    r'The output of a signal generator is connected to a CRO. The trace on the screen is shown below. The Y-gain is set at 0.5 V per division and the time base at 5 ms per division.',
    [P(1, 2, r'求輸出電壓的峰值。', r'Find the peak value of the output voltage.',
       r'$V_0=3.5\times0.5=%s$ V \quad 1A' % sf(v0), r'$V_0=3.5\times0.5=%s$ V \quad 1A' % sf(v0), '1A'),
     P(1, 2, r'求輸出電壓的方均根值。', r'Find the r.m.s. value of the output voltage.',
       r'$V_\text{rms}=\dfrac{%s}{\sqrt{2}}=%s$ V \quad 1A' % (sf(v0), sf(v0 / R2)), r'$V_\text{rms}=\dfrac{%s}{\sqrt{2}}=%s$ V \quad 1A' % (sf(v0), sf(v0 / R2)), '1A'),
     P(2, 2, r'求輸出電壓的頻率。', r'Find the frequency of the output voltage.',
       r'$T=4\times5=20$ ms \quad 1M；$f=\dfrac{1}{0.020}=50$ Hz \quad 1A', r'$T=4\times5=20$ ms \quad 1M; $f=\dfrac{1}{0.020}=50$ Hz \quad 1A', '1M+1A')],
    fig=cro(3.5, 4)))

# SQ3 中：電錶讀數
vr, ir = 36.0, 1.20
r = vr / ir
Q.append(sq(2,
    r'下圖中，一個發熱元件 $R$ 接到正弦交流電源。交流伏特計的讀數為 36.0 V，交流安培計的讀數為 1.20 A。',
    r'In the figure, a heating element $R$ is connected to a sinusoidal a.c. supply. The a.c. voltmeter reads 36.0 V and the a.c. ammeter reads 1.20 A.',
    [P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       r'$R=\dfrac{36.0}{1.20}=%s\ \Omega$ \quad 1A' % sf(r), r'$R=\dfrac{36.0}{1.20}=%s\ \Omega$ \quad 1A' % sf(r), '1A'),
     P(1, 2, r'求發熱元件的平均功率。', r'Find the average power of the heating element.',
       r'$P=36.0\times1.20=%s$ W \quad 1A' % sf(vr * ir), r'$P=36.0\times1.20=%s$ W \quad 1A' % sf(vr * ir), '1A'),
     P(2, 3, r'求流過元件的電流的峰值，以及元件產生熱的最大瞬時速率。', r'Find the peak value of the current through the element and the maximum instantaneous rate of heat production of the element.',
       r'$I_0=\sqrt{2}\times1.20=%s$ A \quad 1A；最大速率 $=I_0^2R=2P=%s$ W \quad 1A' % (sf(ir * R2), sf(2 * vr * ir)),
       r'$I_0=\sqrt{2}\times1.20=%s$ A \quad 1A; maximum rate $=I_0^2R=2P=%s$ W \quad 1A' % (sf(ir * R2), sf(2 * vr * ir)), '1A+1A')],
    **figs(circ, meter='A', vm=True)))

# SQ4 中：燒杯實驗
ia = 2.4
Q.append(sq(2,
    r'一名學生用下圖的裝置比較交流電和直流電的熱效應。兩個相同的發熱元件分別放在燒杯 P 和 Q 內。P 內的元件接到正弦交流電源；Q 內的元件接到直流電路，電路中有電池組、變阻器和安培計。',
    r'A student uses the set-up shown to compare the heating effects of a.c. and d.c. Two identical heating elements are placed in beakers P and Q. The element in P is connected to a sinusoidal a.c. supply; the element in Q is connected to a d.c. circuit with a battery, a rheostat and an ammeter.',
    [P(2, 3, r'寫出兩個需要保持相同的因素，使比較公平。', r'State two factors that must be kept the same so that the comparison is fair.',
       r'任何兩項：兩杯水的質量相同 / 兩杯水的初溫相同 / 燒杯相同（或同樣隔熱） \quad 1+1',
       r'Any two: same mass of water in the beakers / same initial temperature of water / identical beakers (or same insulation) \quad 1+1', '1+1'),
     P(2, 3, r'該學生調節變阻器，直至兩杯水的溫度以相同速率上升。她應怎樣判斷升溫速率是否相同？', r'The student adjusts the rheostat until the temperatures of the water in both beakers rise at the same rate. How should she judge whether the rates are the same?',
       r'攪拌兩杯水 \quad 1；在相同時間間隔內讀取兩支溫度計，溫度升幅相同 \quad 1',
       r'Stir the water in both beakers \quad 1; read both thermometers at equal time intervals and check that the temperature rises are equal \quad 1', '1+1'),
     P(2, 3, r'升溫速率相同時，安培計的讀數為 2.4 A。求流過 P 內元件的交流電的峰值。', r'When the rates are the same, the ammeter reads 2.4 A. Find the peak value of the alternating current through the element in P.',
       r'升溫速率相同 ⇒ 平均功率相同 ⇒ $I_\text{rms}=2.4$ A \quad 1M；$I_0=\sqrt{2}\times2.4=%s$ A \quad 1A' % sf(ia * R2),
       r'Same rate ⇒ same average power ⇒ $I_\text{rms}=2.4$ A \quad 1M; $I_0=\sqrt{2}\times2.4=%s$ A \quad 1A' % sf(ia * R2), '1M+1A')],
    **figs(beakers)))

# SQ5 中：用燈泡亮度求交流電源的方均根值
vdc = 5.0
Q.append(sq(2,
    r'下圖的電路用來求一個正弦交流電源的方均根電壓。雙向開關 S 接到 X 時，燈泡 L 接到交流電源；S 接到 Y 時，L 接到由電池組、變阻器及安培計組成的直流電路。一部光感應器放在 L 旁邊，量度燈泡的亮度。',
    r'The circuit shown is used to find the r.m.s. voltage of a sinusoidal a.c. supply. When the two-way switch S is connected to X, lamp L is connected to the a.c. supply; when S is connected to Y, L is connected to a d.c. circuit consisting of a battery, a rheostat and an ammeter. A light sensor is placed next to L to measure the brightness of the lamp.',
    [P(3, 4, r'描述怎樣利用這個裝置求交流電源的方均根電壓。（可加入適當的儀器。）', r'Describe how to use this set-up to find the r.m.s. voltage of the a.c. supply. (Suitable apparatus may be added.)',
       r'把 S 接到 X，記錄光感應器的讀數 \quad 1；把 S 接到 Y，調節變阻器直至光感應器讀數相同 \quad 1；用直流伏特計量度這時 L 兩端的電壓，即為交流電源的方均根電壓 \quad 1',
       r'Connect S to X and record the light sensor reading \quad 1; connect S to Y and adjust the rheostat until the light sensor reading is the same \quad 1; measure the voltage across L with a d.c. voltmeter: this equals the r.m.s. voltage of the a.c. supply \quad 1', '1+1+1'),
     P(2, 2, r'亮度相同時，L 兩端的直流電壓為 5.0 V。求交流電源電壓的峰值。', r'When the brightness is the same, the d.c. voltage across L is 5.0 V. Find the peak value of the a.c. supply voltage.',
       r'$V_\text{rms}=5.0$ V \quad 1M；$V_0=\sqrt{2}\times5.0=%s$ V \quad 1A' % sf(vdc * R2), r'$V_\text{rms}=5.0$ V \quad 1M; $V_0=\sqrt{2}\times5.0=%s$ V \quad 1A' % sf(vdc * R2), '1M+1A'),
     P(1, 2, r'用光感應器而不用肉眼比較亮度，有甚麼好處？', r'What is the advantage of using a light sensor instead of the naked eye to compare the brightness?',
       r'肉眼難以準確判斷兩次亮度是否相同；光感應器給出客觀的數值，較準確 \quad 1', r'It is difficult to judge accurately by eye whether two brightnesses are equal; the light sensor gives objective readings, which is more accurate \quad 1', '1')],
    **figs(circ2, load='lamp', rlab='L')))

# SQ6 難：方波與正弦波
v0, r = 6.0, 12
Q.append(sq(3,
    r'一部訊號產生器可以輸出方波或正弦波電壓，峰值都是 6.0 V。方波電壓在每個周期中，半個周期內是 $+6.0$ V，另外半個周期內是 $-6.0$ V，如下圖所示。輸出接到一個 12 $\Omega$ 的電阻器。假設電阻不變。',
    r'A signal generator can give a square-wave or a sinusoidal voltage, both of peak value 6.0 V. In each cycle the square-wave voltage is $+6.0$ V for half a period and $-6.0$ V for the other half, as shown below. The output is connected to a 12 $\Omega$ resistor. Assume the resistance is constant.',
    [P(2, 3, r'求輸出為方波時，電阻器的平均功率。', r'Find the average power of the resistor when the output is the square wave.',
       r'任何時刻 $|V|=6.0$ V，功率一直是 $\dfrac{6.0^2}{12}$ \quad 1M；$P=%s$ W \quad 1A' % sf(v0 ** 2 / r),
       r'At any instant $|V|=6.0$ V, so the power is always $\dfrac{6.0^2}{12}$ \quad 1M; $P=%s$ W \quad 1A' % sf(v0 ** 2 / r), '1M+1A'),
     P(1, 2, r'寫出方波電壓的方均根值。', r'Write down the r.m.s. value of the square-wave voltage.',
       r'6.0 V \quad 1A', r'6.0 V \quad 1A', '1A'),
     P(2, 3, r'求輸出為正弦波時，電阻器的平均功率。', r'Find the average power of the resistor when the output is the sinusoidal wave.',
       r'$V_\text{rms}=\dfrac{6.0}{\sqrt{2}}$ V \quad 1M；$P=\dfrac{(6.0/\sqrt{2})^2}{12}=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r),
       r'$V_\text{rms}=\dfrac{6.0}{\sqrt{2}}$ V \quad 1M; $P=\dfrac{(6.0/\sqrt{2})^2}{12}=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r), '1M+1A'),
     P(2, 3, r'解釋為何峰值相同，方波令電阻器發熱較快。', r'Explain why, for the same peak value, the square wave heats the resistor faster.',
       r'方波電壓的大小一直保持峰值 \quad 1；正弦波電壓大部分時間都小於峰值，平均功率較小 \quad 1',
       r'The magnitude of the square-wave voltage stays at the peak all the time \quad 1; the sinusoidal voltage is below its peak most of the time, so its average power is smaller \quad 1', '1+1')],
    fig=wave('V', 'V', '6.0', ['2', '4', '6', '8'], shape='sq', sq_levels=[(0, 0.5, 1.1), (0.5, 1, -1.1)])))

# SQ7 中：在 110 V 地區使用 220 V 吹風機
v1, p1, v2 = 220, 1100, 110
r = v1 ** 2 / p1
p2 = v2 ** 2 / r
Q.append(sq(2,
    r'一部標有「220 V, 1100 W」的吹風機（只有發熱元件）被帶到一個市電為 110 V（方均根值）的地方使用。假設發熱元件的電阻不變。',
    r'A hair dryer marked ‘220 V, 1100 W’ (consisting of a heating element only) is taken to a place where the mains is 110 V (r.m.s.). Assume the resistance of the heating element is constant.',
    [P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       r'$R=\dfrac{220^2}{1100}=%s\ \Omega$ \quad 1A' % sf(r), r'$R=\dfrac{220^2}{1100}=%s\ \Omega$ \quad 1A' % sf(r), '1A'),
     P(2, 2, r'求吹風機在當地的平均功率。', r'Find the average power of the hair dryer there.',
       r'$P=\dfrac{110^2}{%s}$ \quad 1M $=%s$ W \quad 1A' % (sf(r), sf(p2)), r'$P=\dfrac{110^2}{%s}$ \quad 1M $=%s$ W \quad 1A' % (sf(r), sf(p2)), '1M+1A'),
     P(2, 3, r'一名學生說：「當地電壓只是一半，所以功率也只是一半。」評論這個說法。', r'A student says, ‘The voltage there is only half, so the power is also only half.’ Comment on this statement.',
       r'說法錯誤 \quad 1；$P=\dfrac{V^2}{R}$，電壓減半，功率變為 $\dfrac{1}{4}$（275 W） \quad 1',
       r'The statement is wrong \quad 1; $P=\dfrac{V^2}{R}$, so halving the voltage makes the power $\dfrac{1}{4}$ (275 W) \quad 1', '1+1')]))

# SQ8 易：V–t 圖
v0, r = 17, 20
Q.append(sq(1,
    r'下圖顯示一個 20 $\Omega$ 電阻器兩端的正弦交流電壓 $V$ 怎樣隨時間 $t$ 改變。',
    r'The graph shows how the sinusoidal alternating voltage $V$ across a 20 $\Omega$ resistor varies with time $t$.',
    [P(2, 2, r'寫出電壓的峰值，並求其頻率。', r'Write down the peak value of the voltage and find its frequency.',
       r'$V_0=17$ V \quad 1A；$T=0.020$ s，$f=50$ Hz \quad 1A', r'$V_0=17$ V \quad 1A; $T=0.020$ s, $f=50$ Hz \quad 1A', '1A+1A'),
     P(1, 2, r'求電壓的方均根值。', r'Find the r.m.s. value of the voltage.',
       r'$V_\text{rms}=\dfrac{17}{\sqrt{2}}=%s$ V \quad 1A' % sf(v0 / R2), r'$V_\text{rms}=\dfrac{17}{\sqrt{2}}=%s$ V \quad 1A' % sf(v0 / R2), '1A'),
     P(2, 2, r'求電阻器的平均功率。', r'Find the average power of the resistor.',
       r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{(17/\sqrt{2})^2}{20}$ \quad 1M $=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r),
       r'$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{(17/\sqrt{2})^2}{20}$ \quad 1M $=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r), '1M+1A')],
    fig=wave('V', 'V', '17', ['0.010', '0.020', '0.030', '0.040'], tunit='s')))

# SQ9 難：半波
v0, r, t = 24, 16, 600
Q.append(sq(3,
    r'一個二極管與一個 16 $\Omega$ 的發熱元件串聯，接到峰值為 24 V 的正弦交流電源。電流只能在每個周期的其中半個周期內流動，元件兩端的電壓如下圖所示。假設元件的電阻不變，二極管的電阻可略。',
    r'A diode is connected in series with a 16 $\Omega$ heating element to a sinusoidal a.c. supply of peak value 24 V. Current can flow only during one half of each cycle, and the voltage across the element is shown below. Assume the resistance of the element is constant and that of the diode is negligible.',
    [P(2, 2, r'若沒有二極管，求元件的平均功率。', r'Find the average power of the element if there were no diode.',
       r'$P=\dfrac{V_0^2}{2R}=\dfrac{24^2}{2\times16}$ \quad 1M $=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r),
       r'$P=\dfrac{V_0^2}{2R}=\dfrac{24^2}{2\times16}$ \quad 1M $=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r), '1M+1A'),
     P(2, 3, r'解釋為何接上二極管後，元件的平均功率是 (a) 的一半。', r'Explain why the average power of the element with the diode is half that in (a).',
       r'有電流的半個周期內，元件的功率與沒有二極管時相同 \quad 1；另外半個周期沒有電流、不產生熱，所以平均功率減半 \quad 1',
       r'In the half cycle with current, the power is the same as without the diode \quad 1; in the other half there is no current and no heat, so the average power is halved \quad 1', '1+1'),
     P(2, 3, r'求多少伏特的穩定直流電壓可令元件以相同平均速率產生熱。', r'Find the steady d.c. voltage that would make the element produce heat at the same average rate.',
       r'$\dfrac{V^2}{16}=%s$ \quad 1M；$V=%s$ V \quad 1A' % (sf(v0 ** 2 / 4 / r), sf(math.sqrt(v0 ** 2 / 4))),
       r'$\dfrac{V^2}{16}=%s$ \quad 1M; $V=%s$ V \quad 1A' % (sf(v0 ** 2 / 4 / r), sf(math.sqrt(v0 ** 2 / 4))), '1M+1A'),
     P(1, 2, r'求接上二極管後，元件在 10 分鐘內產生的熱。', r'Find the heat produced by the element in 10 minutes with the diode connected.',
       r'$E=%s\times600=%s$ J \quad 1A' % (sf(v0 ** 2 / 4 / r), sf(v0 ** 2 / 4 / r * t)), r'$E=%s\times600=%s$ J \quad 1A' % (sf(v0 ** 2 / 4 / r), sf(v0 ** 2 / 4 / r * t)), '1A')],
    fig=wave('V', 'V', '24', ['10', '20', '30', '40'], shape='half', neg=False)))

# SQ10 易：方均根值的意義
Q.append(sq(1,
    r'一個多士爐的標籤寫上「220 V ~ 50 Hz　880 W」。',
    r'The label of a toaster reads ‘220 V ~ 50 Hz　880 W’.',
    [P(1, 2, r'標籤上的「220 V」是峰值還是方均根值？', r'Is ‘220 V’ on the label a peak value or an r.m.s. value?',
       r'方均根值 \quad 1', r'r.m.s. value \quad 1', '1'),
     P(2, 3, r'解釋交流電壓的「方均根值」是甚麼意思。', r'Explain what is meant by the ‘r.m.s. value’ of an alternating voltage.',
       r'它等於一個穩定直流電壓的數值 \quad 1；該直流電壓在同一電阻器中以相同平均速率產生熱 \quad 1',
       r'It equals the value of a steady d.c. voltage \quad 1 that produces heat at the same average rate in the same resistor \quad 1', '1+1'),
     P(2, 2, r'求多士爐正常運作時，電流的方均根值及峰值。', r'Find the r.m.s. value and the peak value of the current when the toaster works normally.',
       r'$I_\text{rms}=\dfrac{880}{220}=4.0$ A \quad 1A；$I_0=\sqrt{2}\times4.0=%s$ A \quad 1A' % sf(4 * R2),
       r'$I_\text{rms}=\dfrac{880}{220}=4.0$ A \quad 1A; $I_0=\sqrt{2}\times4.0=%s$ A \quad 1A' % sf(4 * R2), '1A+1A')]))

# SQ11 易：育苗發熱墊
amp, yg, r = 3.4, 10, 48
v0 = amp * yg
vr = v0 / R2
p = vr ** 2 / r
Q.append(sq(1,
    r'一塊育苗用的發熱墊由一個控制器供應正弦交流電壓。把示波器接到發熱墊的電熱線兩端，屏幕上的波形如下圖所示，Y 增益設定為每格 10 V。電熱線的電阻是 48 $\Omega$，可當作不變。',
    r'A seedling heat mat is supplied with a sinusoidal alternating voltage by a controller. A CRO is connected across the heating wire of the mat; the trace is shown below, with the Y-gain set at 10 V per division. The resistance of the heating wire is 48 $\Omega$ and can be taken as constant.',
    [P(1, 2, r'求電熱線兩端電壓的峰值。', r'Find the peak value of the voltage across the heating wire.',
       r'$V_0=3.4\times10=34$ V \quad 1A', r'$V_0=3.4\times10=34$ V \quad 1A', '1A'),
     P(1, 2, r'求電壓的方均根值。', r'Find the r.m.s. value of the voltage.',
       r'$V_\text{rms}=\dfrac{34}{\sqrt{2}}=%s$ V \quad 1A' % sf(vr), r'$V_\text{rms}=\dfrac{34}{\sqrt{2}}=%s$ V \quad 1A' % sf(vr), '1A'),
     P(1, 2, r'求發熱墊的平均功率。', r'Find the average power of the heat mat.',
       r'$P=\dfrac{%s^2}{48}=%s$ W \quad 1A' % (sf(vr), sf(p)), r'$P=\dfrac{%s^2}{48}=%s$ W \quad 1A' % (sf(vr), sf(p)), '1A'),
     P(2, 2, r'發熱墊每天連續使用 24 小時。求它每天消耗的電能，以 kW h 表示。', r'The heat mat is used continuously for 24 hours a day. Find the electrical energy it consumes per day in kW h.',
       r'$E=%s\times10^{-3}\times24$ \quad 1M $=%s$ kW h \quad 1A' % (sf(p, 4), sf(p * 24 / 1000)), r'$E=%s\times10^{-3}\times24$ \quad 1M $=%s$ kW h \quad 1A' % (sf(p, 4), sf(p * 24 / 1000)), '1M+1A')],
    fig=cro(3.4, 5)))

# SQ12 中：數據表——交流峰值與相同亮度的直流電壓
V0s = [2.0, 4.0, 6.0, 8.0]
Vds = [1.4, 2.8, 4.3, 5.7]
rat = [a / b for a, b in zip(V0s, Vds)]
Q.append(sq(2,
    r'一名學生把一盞小燈泡輪流接到正弦交流電源和可調的直流電源。每次先用示波器量度交流電壓的峰值 $V_0$，再調節直流電壓 $V_\text{dc}$，直至燈泡的亮度（由光感應器量度）與接交流電時相同。結果如下表所示。',
    r'A student connects a small lamp alternately to a sinusoidal a.c. supply and an adjustable d.c. supply. Each time, the peak value $V_0$ of the a.c. voltage is measured with a CRO, and then the d.c. voltage $V_\text{dc}$ is adjusted until the brightness of the lamp (measured by a light sensor) is the same as with a.c. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $\dfrac{V_0}{V_\text{dc}}$。', r'Calculate $\dfrac{V_0}{V_\text{dc}}$ for each set of data.',
       r'%s \quad 1+1（全對 2 分，兩個或以上錯 0 分）' % '，'.join(sf(x) for x in rat), r'%s \quad 1+1 (all correct: 2 marks; two or more wrong: 0)' % ', '.join(sf(x) for x in rat), '1+1'),
     P(1, 2, r'由 (a) 的結果，寫出 $V_\text{dc}$ 與 $V_0$ 的關係。', r'From the results in (a), state the relationship between $V_\text{dc}$ and $V_0$.',
       r'$V_\text{dc}\approx\dfrac{V_0}{\sqrt{2}}$（即交流電壓的方均根值） \quad 1', r'$V_\text{dc}\approx\dfrac{V_0}{\sqrt{2}}$ (the r.m.s. value of the a.c. voltage) \quad 1', '1'),
     P(1, 2, r'預測 $V_0=10.0$ V 時的 $V_\text{dc}$。', r'Predict $V_\text{dc}$ when $V_0=10.0$ V.',
       r'$V_\text{dc}=\dfrac{10.0}{\sqrt{2}}=%s$ V \quad 1A' % sf(10 / R2), r'$V_\text{dc}=\dfrac{10.0}{\sqrt{2}}=%s$ V \quad 1A' % sf(10 / R2), '1A'),
     P(2, 3, r'燈絲的電阻隨溫度改變。解釋為何這並不影響上述實驗的結論。', r'The resistance of the filament changes with temperature. Explain why this does not affect the conclusion of the experiment.',
       r'每次比較時，兩種情況下燈泡亮度相同，燈絲溫度相同 \quad 1；所以燈絲電阻相同，比較的是同一電阻下的平均功率 \quad 1',
       r'In each comparison the brightness, and hence the filament temperature, is the same in both cases \quad 1; so the filament resistance is the same and the average powers are compared at the same resistance \quad 1', '1+1')],
    fig=table([(r'$V_0$ / V', [sf(x, 2) for x in V0s]), (r'$V_\text{dc}$ / V', [sf(x, 2) for x in Vds])])))

# SQ13 中：魚缸電熱棒
v, p, m, c = 220, 100, 30, 4200
ir = p / v
Q.append(sq(2,
    r'一支標有「220 V, 100 W」的魚缸電熱棒接到 220 V 的交流市電，並以額定功率運作。魚缸內有 30 kg 的水。（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
    r'An aquarium heater marked ‘220 V, 100 W’ is connected to the 220 V a.c. mains and works at its rated power. The tank contains 30 kg of water. (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    [P(1, 2, r'求流過電熱棒的電流的方均根值。', r'Find the r.m.s. value of the current through the heater.',
       r'$I_\text{rms}=\dfrac{100}{220}=%s$ A \quad 1A' % sf(ir), r'$I_\text{rms}=\dfrac{100}{220}=%s$ A \quad 1A' % sf(ir), '1A'),
     P(1, 2, r'求電流的峰值。', r'Find the peak value of the current.',
       r'$I_0=\sqrt{2}\times%s=%s$ A \quad 1A' % (sf(ir), sf(ir * R2)), r'$I_0=\sqrt{2}\times%s=%s$ A \quad 1A' % (sf(ir), sf(ir * R2)), '1A'),
     P(3, 3, r'電熱棒運作 1 小時。假設所有熱都被水吸收，求水溫的升幅。', r'The heater works for 1 hour. Assuming all the heat is absorbed by the water, find the rise in water temperature.',
       r'$E=100\times3600=3.6\times10^{5}$ J \quad 1M；$\Delta T=\dfrac{3.6\times10^{5}}{30\times4200}$ \quad 1M $=%s$ °C \quad 1A' % sf(p * 3600 / (m * c)),
       r'$E=100\times3600=3.6\times10^{5}$ J \quad 1M; $\Delta T=\dfrac{3.6\times10^{5}}{30\times4200}$ \quad 1M $=%s$ °C \quad 1A' % sf(p * 3600 / (m * c)), '1M+1M+1A'),
     P(1, 2, r'實際的升幅比 (c) 的答案小。提出一個原因。', r'The actual temperature rise is smaller than the answer in (c). Suggest one reason.',
       r'有熱散失到四周（如經魚缸壁或水面蒸發） \quad 1', r'Heat is lost to the surroundings (e.g. through the tank walls or by evaporation from the water surface) \quad 1', '1')]))

# SQ14 難：示波器上交流與直流
ax, ay, yg, r = 3, 1.5, 2, 10
vx0, vy = ax * yg, ay * yg
px, py = vx0 ** 2 / 2 / r, vy ** 2 / r
Q.append(sq(3,
    r'一個正弦交流電壓 X 和一個直流電壓 Y 分別接到兩個 10 $\Omega$ 的電阻器，並用同一台示波器顯示，Y 增益都設定為每格 2 V。屏幕上的波形如下圖所示（Y 為水平直線）。',
    r'A sinusoidal alternating voltage X and a direct voltage Y are connected to two 10 $\Omega$ resistors and displayed on the same CRO, both with the Y-gain set at 2 V per division. The traces are shown below (Y is the horizontal line).',
    [P(2, 2, r'寫出 X 的峰值及 Y 的電壓。', r'Write down the peak value of X and the voltage of Y.',
       r'X：$3\times2=6.0$ V \quad 1A；Y：$1.5\times2=3.0$ V \quad 1A', r'X: $3\times2=6.0$ V \quad 1A; Y: $1.5\times2=3.0$ V \quad 1A', '1A+1A'),
     P(2, 3, r'求兩個電阻器的平均功率。', r'Find the average power of each resistor.',
       r'$P_X=\dfrac{6.0^2}{2\times10}=%s$ W \quad 1A；$P_Y=\dfrac{3.0^2}{10}=%s$ W \quad 1A' % (sf(px), sf(py)),
       r'$P_X=\dfrac{6.0^2}{2\times10}=%s$ W \quad 1A; $P_Y=\dfrac{3.0^2}{10}=%s$ W \quad 1A' % (sf(px), sf(py)), '1A+1A'),
     P(2, 3, r'一名學生說：「X 的峰值是 Y 的 2 倍，所以接 X 的電阻器的功率是接 Y 的 4 倍。」指出這個說法的錯處。', r'A student says, ‘The peak of X is 2 times Y, so the power of the resistor connected to X is 4 times that connected to Y.’ Point out the mistake in this statement.',
       r'產生熱的快慢由方均根值決定，不是峰值 \quad 1；X 的方均根值是 $\dfrac{6.0}{\sqrt{2}}=%s$ V，功率只是 Y 的 2 倍 \quad 1' % sf(vx0 / R2),
       r'The rate of heating depends on the r.m.s. value, not the peak \quad 1; the r.m.s. value of X is $\dfrac{6.0}{\sqrt{2}}=%s$ V, so the power is only 2 times that with Y \quad 1' % sf(vx0 / R2), '1+1'),
     P(2, 2, r'要令兩個電阻器的功率相同，應把 Y 調到屏幕上中線以上多少格？', r'To make the powers of the two resistors equal, how many divisions above the centre line should Y be adjusted to?',
       r'$V_Y=\dfrac{6.0}{\sqrt{2}}=%s$ V \quad 1M；$\dfrac{%s}{2}=%s$ 格 \quad 1A' % (sf(vx0 / R2), sf(vx0 / R2), sf(vx0 / R2 / 2)),
       r'$V_Y=\dfrac{6.0}{\sqrt{2}}=%s$ V \quad 1M; $\dfrac{%s}{2}=%s$ divisions \quad 1A' % (sf(vx0 / R2), sf(vx0 / R2), sf(vx0 / R2 / 2)), '1M+1A')],
    fig=cro(3, 5, dc=1.5, labs=[(3.6, 1.85, 'Y'), (-1.55, -3.5, 'X')])))

# SQ15 易：香港市電
Q.append(sq(1,
    r'香港的市電是方均根值 220 V、頻率 50 Hz 的正弦交流電。',
    r'The mains in Hong Kong is a sinusoidal a.c. of r.m.s. value 220 V and frequency 50 Hz.',
    [P(1, 2, r'求市電電壓的峰值。', r'Find the peak value of the mains voltage.',
       r'$V_0=\sqrt{2}\times220=%s$ V \quad 1A' % sf(220 * R2), r'$V_0=\sqrt{2}\times220=%s$ V \quad 1A' % sf(220 * R2), '1A'),
     P(1, 2, r'求市電的周期。', r'Find the period of the mains.',
       r'$T=\dfrac{1}{50}=0.020$ s \quad 1A', r'$T=\dfrac{1}{50}=0.020$ s \quad 1A', '1A'),
     P(2, 2, r'市電電壓的大小每秒有多少次達到 (a) 的數值？解釋你的答案。', r'How many times per second does the magnitude of the mains voltage reach the value in (a)? Explain your answer.',
       r'每個周期有一個正峰值和一個負峰值 \quad 1；每秒 $2\times50=100$ 次 \quad 1', r'Each cycle has one positive and one negative peak \quad 1; so $2\times50=100$ times per second \quad 1', '1+1')]))

# SQ16 中：喇叭
amp, yg, per, tb, r = 3.2, 2, 4, 0.5, 8.0
v0 = amp * yg
ir = v0 / R2 / r
Q.append(sq(2,
    r'一部擴音機把正弦交流訊號輸送到一個 8.0 $\Omega$ 的喇叭。示波器接在喇叭兩端，屏幕上的波形如下圖所示。Y 增益設定為每格 2 V，時基設定為每格 0.5 ms。把喇叭當作一個電阻器。',
    r'An amplifier delivers a sinusoidal a.c. signal to an 8.0 $\Omega$ loudspeaker. A CRO is connected across the loudspeaker and the trace is shown below. The Y-gain is set at 2 V per division and the time base at 0.5 ms per division. Treat the loudspeaker as a resistor.',
    [P(1, 2, r'求喇叭兩端電壓的峰值。', r'Find the peak value of the voltage across the loudspeaker.',
       r'$V_0=3.2\times2=%s$ V \quad 1A' % sf(v0, 2), r'$V_0=3.2\times2=%s$ V \quad 1A' % sf(v0, 2), '1A'),
     P(2, 2, r'求流過喇叭的電流的方均根值。', r'Find the r.m.s. value of the current through the loudspeaker.',
       r'$V_\text{rms}=\dfrac{%s}{\sqrt{2}}=%s$ V \quad 1M；$I_\text{rms}=\dfrac{%s}{8.0}=%s$ A \quad 1A' % (sf(v0, 2), sf(v0 / R2), sf(v0 / R2), sf(ir)),
       r'$V_\text{rms}=\dfrac{%s}{\sqrt{2}}=%s$ V \quad 1M; $I_\text{rms}=\dfrac{%s}{8.0}=%s$ A \quad 1A' % (sf(v0, 2), sf(v0 / R2), sf(v0 / R2), sf(ir)), '1M+1A'),
     P(1, 2, r'求喇叭的平均功率。', r'Find the average power of the loudspeaker.',
       r'$P=I_\text{rms}^2R=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r), r'$P=I_\text{rms}^2R=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r), '1A'),
     P(2, 2, r'求訊號的頻率。', r'Find the frequency of the signal.',
       r'$T=4\times0.5=2.0$ ms \quad 1M；$f=\dfrac{1}{2.0\times10^{-3}}=500$ Hz \quad 1A', r'$T=4\times0.5=2.0$ ms \quad 1M; $f=\dfrac{1}{2.0\times10^{-3}}=500$ Hz \quad 1A', '1M+1A')],
    fig=cro(3.2, 4)))

# SQ17 中：熨斗
v, p = 220, 1000
r = v ** 2 / p
Q.append(sq(2,
    r'一個標有「220 V, 1000 W」的電熨斗接到 220 V 的正弦交流市電。假設發熱元件的電阻不變。',
    r'An electric iron marked ‘220 V, 1000 W’ is connected to the 220 V sinusoidal a.c. mains. Assume the resistance of the heating element is constant.',
    [P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       r'$R=\dfrac{220^2}{1000}=%s\ \Omega$ \quad 1A' % sf(r), r'$R=\dfrac{220^2}{1000}=%s\ \Omega$ \quad 1A' % sf(r), '1A'),
     P(2, 2, r'求流過發熱元件的電流的峰值。', r'Find the peak value of the current through the heating element.',
       r'$I_\text{rms}=\dfrac{1000}{220}=%s$ A \quad 1M；$I_0=%s$ A \quad 1A' % (sf(p / v), sf(p / v * R2)), r'$I_\text{rms}=\dfrac{1000}{220}=%s$ A \quad 1M; $I_0=%s$ A \quad 1A' % (sf(p / v), sf(p / v * R2)), '1M+1A'),
     P(2, 3, r'一個周期內，交流電的平均值是零。解釋為何交流電仍然可以令熨斗發熱。', r'The average value of an alternating current over one cycle is zero. Explain why the a.c. can still heat up the iron.',
       r'產生熱的速率 $=I^2R$ \quad 1；無論電流向哪個方向流，$I^2$ 都是正值，所以兩個半周期都產生熱 \quad 1',
       r'Rate of heat production $=I^2R$ \quad 1; $I^2$ is positive whichever way the current flows, so heat is produced in both half cycles \quad 1', '1+1')]))

# SQ18 難：燈泡閃動
v, p, f = 220, 40, 50
Q.append(sq(3,
    r'一盞標有「220 V, 40 W」的燈絲燈泡接到 220 V、50 Hz 的正弦交流市電，正常發光。假設燈絲的電阻不變。',
    r'A filament lamp marked ‘220 V, 40 W’ is connected to the 220 V, 50 Hz sinusoidal a.c. mains and lights normally. Assume the resistance of the filament is constant.',
    [P(2, 2, r'求燈泡的最大瞬時功率。', r'Find the maximum instantaneous power of the lamp.',
       r'$P_\text{max}=\dfrac{V_0^2}{R}=2\times40$ \quad 1M $=80$ W \quad 1A', r'$P_\text{max}=\dfrac{V_0^2}{R}=2\times40$ \quad 1M $=80$ W \quad 1A', '1M+1A'),
     P(1, 2, r'燈泡的瞬時功率每秒有多少次為零？', r'How many times per second is the instantaneous power of the lamp zero?',
       r'100 次 \quad 1A', r'100 times \quad 1A', '1A'),
     P(2, 3, r'解釋為何我們看不到燈泡閃動。', r'Explain why we do not see the lamp flicker.',
       r'功率每秒變化 100 次，每次為零的時間極短 \quad 1；燈絲在這麼短的時間內來不及冷卻，仍保持高溫發光（而且眼睛也分辨不到這麼快的變化） \quad 1',
       r'The power varies 100 times per second and is zero only for an extremely short time \quad 1; the filament has no time to cool down and stays hot and glowing (and the eye cannot follow such fast changes) \quad 1', '1+1'),
     P(2, 3, r'若燈泡改接到方均根值相同但頻率只有 2 Hz 的正弦交流電源，預測會看到甚麼，並解釋。', r'If the lamp is connected instead to a sinusoidal a.c. supply of the same r.m.s. value but a frequency of only 2 Hz, predict what would be seen and explain.',
       r'燈泡會明顯地忽明忽暗（每秒 4 次） \quad 1；功率每秒只有 4 次為零，每次間隔較長，燈絲有足夠時間冷卻 \quad 1',
       r'The lamp would visibly brighten and dim (4 times per second) \quad 1; the power is zero only 4 times per second with long intervals, so the filament has time to cool down \quad 1', '1+1')]))

# SQ19 易：電烙鐵
v, p = 24, 30
r = v ** 2 / p
Q.append(sq(1,
    r'一支電烙鐵接到方均根值為 24 V 的交流電源時，平均功率為 30 W。假設電阻不變。',
    r'A soldering iron connected to an a.c. supply of r.m.s. value 24 V has an average power of 30 W. Assume the resistance is constant.',
    [P(1, 2, r'求電烙鐵的電阻。', r'Find the resistance of the soldering iron.',
       r'$R=\dfrac{24^2}{30}=%s\ \Omega$ \quad 1A' % sf(r), r'$R=\dfrac{24^2}{30}=%s\ \Omega$ \quad 1A' % sf(r), '1A'),
     P(1, 2, r'求電流的方均根值。', r'Find the r.m.s. value of the current.',
       r'$I_\text{rms}=\dfrac{30}{24}=1.25$ A \quad 1A', r'$I_\text{rms}=\dfrac{30}{24}=1.25$ A \quad 1A', '1A'),
     P(1, 2, r'求電流的峰值。', r'Find the peak value of the current.',
       r'$I_0=\sqrt{2}\times1.25=%s$ A \quad 1A' % sf(1.25 * R2), r'$I_0=\sqrt{2}\times1.25=%s$ A \quad 1A' % sf(1.25 * R2), '1A')]))

# SQ20 中：低壓交流電源與示波器設定
vr = 6.0
v0 = vr * R2
Q.append(sq(2,
    r'實驗室一個低壓交流電源的旋鈕設定在 6 V（正弦輸出電壓的方均根值），頻率為 50 Hz。把輸出接到示波器，示波器屏幕橫向有 10 格，縱向有 8 格（中線上下各 4 格）。',
    r'The knob of a low-voltage a.c. supply in the laboratory is set at 6 V (the r.m.s. value of the sinusoidal output), and the frequency is 50 Hz. The output is connected to a CRO whose screen has 10 divisions horizontally and 8 divisions vertically (4 divisions above and below the centre line).',
    [P(2, 2, r'Y 增益設定為每格 2 V。求波形的波峰離中線多少格。', r'The Y-gain is set at 2 V per division. Find how many divisions the crest of the trace is above the centre line.',
       r'$V_0=\sqrt{2}\times6=%s$ V \quad 1M；$\dfrac{%s}{2}=%s$ 格 \quad 1A' % (sf(v0), sf(v0), sf(v0 / 2)),
       r'$V_0=\sqrt{2}\times6=%s$ V \quad 1M; $\dfrac{%s}{2}=%s$ divisions \quad 1A' % (sf(v0), sf(v0), sf(v0 / 2)), '1M+1A'),
     P(2, 2, r'時基設定為每格 5 ms。屏幕上顯示多少個完整周期？', r'The time base is set at 5 ms per division. How many complete cycles are shown on the screen?',
       r'$T=20$ ms，即每個周期 4 格 \quad 1M；$\dfrac{10}{4}=2.5$，即 2 個完整周期 \quad 1A',
       r'$T=20$ ms, i.e. 4 divisions per cycle \quad 1M; $\dfrac{10}{4}=2.5$, i.e. 2 complete cycles \quad 1A', '1M+1A'),
     P(2, 3, r'若把 Y 增益改為每格 1 V，會出現甚麼問題？解釋你的答案。', r'If the Y-gain is changed to 1 V per division, what problem would occur? Explain your answer.',
       r'波峰離中線 $%s$ 格 \quad 1；大於 4 格，波形的上下部分會超出屏幕 \quad 1' % sf(v0),
       r'The crest would be $%s$ divisions above the centre line \quad 1; this exceeds 4 divisions, so the top and bottom of the trace go off the screen \quad 1' % sf(v0), '1+1')]))

# SQ21 中：兩個交流電壓比較
yg, tb, r = 5, 2, 25
aP, tP, aQ, tQ = 3, 5, 2, 2.5
vP, vQ = aP * yg, aQ * yg
fP, fQ = 1 / (tP * tb * 1e-3), 1 / (tQ * tb * 1e-3)
pP, pQ = vP ** 2 / 2 / r, vQ ** 2 / 2 / r
Q.append(sq(2,
    r'兩部訊號產生器 P 和 Q 的正弦輸出電壓用同一台示波器顯示，Y 增益設定為每格 5 V，時基設定為每格 2 ms。下圖中，實線是 P 的波形，虛線是 Q 的波形。',
    r'The sinusoidal output voltages of two signal generators P and Q are displayed on the same CRO, with the Y-gain set at 5 V per division and the time base at 2 ms per division. In the figure, the solid line is the trace of P and the dashed line is that of Q.',
    [P(2, 2, r'求 P 和 Q 的峰值電壓。', r'Find the peak voltages of P and Q.',
       r'P：$3\times5=15$ V \quad 1A；Q：$2\times5=10$ V \quad 1A', r'P: $3\times5=15$ V \quad 1A; Q: $2\times5=10$ V \quad 1A', '1A+1A'),
     P(2, 3, r'求 P 和 Q 的頻率。', r'Find the frequencies of P and Q.',
       r'P：$T=5\times2=10$ ms，$f=%s$ Hz \quad 1A；Q：$T=2.5\times2=5$ ms，$f=%s$ Hz \quad 1A' % (sf(fP), sf(fQ)),
       r'P: $T=5\times2=10$ ms, $f=%s$ Hz \quad 1A; Q: $T=2.5\times2=5$ ms, $f=%s$ Hz \quad 1A' % (sf(fP), sf(fQ)), '1A+1A'),
     P(3, 3, r'P 和 Q 分別接到兩個 25 $\Omega$ 的電阻器。求兩個電阻器的平均功率，並指出頻率不同對結果有沒有影響。', r'P and Q are connected to two 25 $\Omega$ resistors respectively. Find the average power of each resistor, and state whether the different frequencies affect the results.',
       r'$P_P=\dfrac{15^2}{2\times25}=%s$ W \quad 1A；$P_Q=\dfrac{10^2}{2\times25}=%s$ W \quad 1A；沒有影響，平均功率只由方均根值（峰值）決定 \quad 1' % (sf(pP), sf(pQ)),
       r'$P_P=\dfrac{15^2}{2\times25}=%s$ W \quad 1A; $P_Q=\dfrac{10^2}{2\times25}=%s$ W \quad 1A; no effect: the average power depends only on the r.m.s. (peak) value \quad 1' % (sf(pP), sf(pQ)), '1A+1A+1')],
    fig=cro(3, 5, amp2=2, per2=2.5)))

# SQ22 中：電暖爐電費
v, r, hrs, days, rate = 220, 40.0, 6, 30, 1.2
p = v ** 2 / r
e = p / 1000 * hrs * days
Q.append(sq(2,
    r'一部電暖爐的發熱元件電阻為 40.0 $\Omega$，接到 220 V 的交流市電。假設電阻不變。冬天時，電暖爐每天使用 6 小時，共使用 30 天。每 kW h 電能的電費為 \$1.2。',
    r'The heating element of a heater has a resistance of 40.0 $\Omega$ and is connected to the 220 V a.c. mains. Assume the resistance is constant. In winter, the heater is used for 6 hours a day for 30 days. Electrical energy costs \$1.2 per kW h.',
    [P(1, 2, r'求電暖爐的平均功率。', r'Find the average power of the heater.',
       r'$P=\dfrac{220^2}{40.0}=%s$ W \quad 1A' % sf(p), r'$P=\dfrac{220^2}{40.0}=%s$ W \quad 1A' % sf(p), '1A'),
     P(2, 2, r'求流過發熱元件的電流的峰值。', r'Find the peak value of the current through the heating element.',
       r'$I_\text{rms}=\dfrac{220}{40.0}=5.50$ A \quad 1M；$I_0=%s$ A \quad 1A' % sf(5.5 * R2), r'$I_\text{rms}=\dfrac{220}{40.0}=5.50$ A \quad 1M; $I_0=%s$ A \quad 1A' % sf(5.5 * R2), '1M+1A'),
     P(2, 3, r'求這 30 天的電費。', r'Find the cost of electricity for these 30 days.',
       r'$E=%s\times6\times30=%s$ kW h \quad 1M；電費 $=%s\times1.2=$ \$%s \quad 1A' % (sf(p / 1000), sf(e, 4), sf(e, 4), sf(e * rate)),
       r'$E=%s\times6\times30=%s$ kW h \quad 1M; cost $=%s\times1.2=$ \$%s \quad 1A' % (sf(p / 1000), sf(e, 4), sf(e, 4), sf(e * rate)), '1M+1A')]))

# SQ23 易：電飯煲
v, p = 220, 660
Q.append(sq(1,
    r'一個標有「220 V, 660 W」的電飯煲接到 220 V 的交流市電，並以額定功率運作。',
    r'A rice cooker marked ‘220 V, 660 W’ is connected to the 220 V a.c. mains and works at its rated power.',
    [P(1, 2, r'求電流的方均根值。', r'Find the r.m.s. value of the current.',
       r'$I_\text{rms}=\dfrac{660}{220}=3.0$ A \quad 1A', r'$I_\text{rms}=\dfrac{660}{220}=3.0$ A \quad 1A', '1A'),
     P(1, 2, r'求發熱元件的電阻。', r'Find the resistance of the heating element.',
       r'$R=\dfrac{220}{3.0}=%s\ \Omega$ \quad 1A' % sf(220 / 3), r'$R=\dfrac{220}{3.0}=%s\ \Omega$ \quad 1A' % sf(220 / 3), '1A'),
     P(2, 2, r'求電流的峰值，以及市電電壓的峰值。', r'Find the peak value of the current and the peak value of the mains voltage.',
       r'$I_0=\sqrt{2}\times3.0=%s$ A \quad 1A；$V_0=\sqrt{2}\times220=%s$ V \quad 1A' % (sf(3 * R2), sf(220 * R2)),
       r'$I_0=\sqrt{2}\times3.0=%s$ A \quad 1A; $V_0=\sqrt{2}\times220=%s$ V \quad 1A' % (sf(3 * R2), sf(220 * R2)), '1A+1A')]))

# SQ24 中：數據表——示波器峰對峰格數
sets = [2, 4, 6, 8, 10]
ppd = ['1.1', '2.3', '3.4', '5.0', '5.7']
yg = 5
Q.append(sq(2,
    r'一名學生把一個低壓交流電源（輸出為正弦電壓）的旋鈕設定在不同的方均根值 $V_\text{rms}$，每次用示波器（Y 增益為每格 5 V）量度波峰至波谷的垂直距離 $h$（以格計），結果如下表。',
    r'A student sets the knob of a low-voltage a.c. supply (sinusoidal output) at different r.m.s. values $V_\text{rms}$ and each time measures the vertical distance $h$ (in divisions) from crest to trough on a CRO (Y-gain 5 V per division). The results are shown in the table.',
    [P(2, 3, r'求 $V_\text{rms}=6$ V 時 $h$ 的理論值。', r'Find the theoretical value of $h$ when $V_\text{rms}=6$ V.',
       r'$V_0=\sqrt{2}\times6=%s$ V，峰對峰 $=%s$ V \quad 1M；$h=\dfrac{%s}{5}=%s$ 格 \quad 1A' % (sf(6 * R2), sf(12 * R2, 4), sf(12 * R2, 4), sf(12 * R2 / yg)),
       r'$V_0=\sqrt{2}\times6=%s$ V, peak-to-peak $=%s$ V \quad 1M; $h=\dfrac{%s}{5}=%s$ divisions \quad 1A' % (sf(6 * R2), sf(12 * R2, 4), sf(12 * R2, 4), sf(12 * R2 / yg)), '1M+1A'),
     P(2, 3, r'哪一個讀數可能有誤？解釋你的答案。', r'Which reading is likely to be wrong? Explain your answer.',
       r'$V_\text{rms}=8$ V 的讀數 5.0 格 \quad 1；理論值應為 $\dfrac{2\sqrt{2}\times8}{5}=%s$ 格（$h$ 應與 $V_\text{rms}$ 成正比） \quad 1' % sf(16 * R2 / yg),
       r'The reading 5.0 divisions at $V_\text{rms}=8$ V \quad 1; the theoretical value is $\dfrac{2\sqrt{2}\times8}{5}=%s$ divisions ($h$ should be proportional to $V_\text{rms}$) \quad 1' % sf(16 * R2 / yg), '1+1'),
     P(1, 2, r'為何量度波峰至波谷的距離，比只量度波峰至中線的距離好？', r'Why is it better to measure the distance from crest to trough rather than only from crest to the centre line?',
       r'距離較大，百分誤差較小（也不用準確找出中線位置） \quad 1', r'The distance is larger, so the percentage error is smaller (and the exact centre line need not be located) \quad 1', '1')],
    fig=table([(r'$V_\text{rms}$ / V', [str(x) for x in sets]), (r'$h$ / div', ppd)], cw=1.2, hw=2.0)))
assert sf(8 * 2 * R2 / yg, 2) != '5.0'

# SQ25 難：用水溫升幅求方均根電壓
k = 0.05
Vd = [4, 6, 8, 10, 12]
dT = [k * x ** 2 for x in Vd]
dTac, v0 = 4.0, 12.8
veq = math.sqrt(dTac / k)
Q.append(sq(3,
    r'一名學生把一個發熱元件放在一杯水中，接到不同的穩定直流電壓 $V$，每次都用質量相同、初溫相同的水，並量度 3 分鐘內水溫的升幅 $\Delta T$，結果如下表。然後把同一元件接到一個正弦交流電源，在相同條件下，3 分鐘內水溫上升 4.0 °C。示波器顯示交流電壓的峰值為 12.8 V。假設元件的電阻不變，熱散失可略。',
    r'A student places a heating element in a cup of water and connects it to different steady d.c. voltages $V$. Each time the same mass of water at the same initial temperature is used, and the temperature rise $\Delta T$ in 3 minutes is measured. The results are shown in the table. The same element is then connected to a sinusoidal a.c. supply; under the same conditions, the water temperature rises by 4.0 °C in 3 minutes. A CRO shows that the peak value of the a.c. voltage is 12.8 V. Assume the resistance of the element is constant and heat loss is negligible.',
    [P(2, 3, r'用表中數據說明 $\Delta T$ 與 $V^2$ 成正比，並解釋原因。', r'Use the data in the table to show that $\Delta T$ is proportional to $V^2$, and explain why.',
       r'每組 $\dfrac{\Delta T}{V^2}=0.050$ °C V$^{-2}$（常數） \quad 1；功率 $=\dfrac{V^2}{R}$，時間及水的質量相同，所以 $\Delta T\propto V^2$ \quad 1',
       r'$\dfrac{\Delta T}{V^2}=0.050$ °C V$^{-2}$ for every set (constant) \quad 1; power $=\dfrac{V^2}{R}$ and the time and mass of water are the same, so $\Delta T\propto V^2$ \quad 1', '1+1'),
     P(2, 3, r'求在元件中以相同平均速率產生熱的直流電壓。', r'Find the d.c. voltage that produces heat in the element at the same average rate as the a.c. supply.',
       r'$V^2=\dfrac{4.0}{0.050}=80$ \quad 1M；$V=%s$ V \quad 1A' % sf(veq), r'$V^2=\dfrac{4.0}{0.050}=80$ \quad 1M; $V=%s$ V \quad 1A' % sf(veq), '1M+1A'),
     P(2, 3, r'由示波器的讀數計算交流電壓的方均根值，並與 (b) 的結果比較。', r'Calculate the r.m.s. value of the a.c. voltage from the CRO reading and compare it with the result in (b).',
       r'$V_\text{rms}=\dfrac{12.8}{\sqrt{2}}=%s$ V \quad 1A；與 (b) 的 %s V 非常接近，證實方均根值就是產生相同熱效應的直流值 \quad 1' % (sf(v0 / R2), sf(veq)),
       r'$V_\text{rms}=\dfrac{12.8}{\sqrt{2}}=%s$ V \quad 1A; very close to %s V in (b), confirming that the r.m.s. value is the d.c. value with the same heating effect \quad 1' % (sf(v0 / R2), sf(veq)), '1A+1'),
     P(1, 2, r'寫出實驗中的一項預防措施。', r'State one precaution in the experiment.',
       r'量度溫度前攪拌水 / 元件要完全浸在水中 / 每次用新的、同溫的水 / 用蓋或隔熱物料減少熱散失（任何一項） \quad 1',
       r'Stir the water before reading the temperature / keep the element fully immersed / use fresh water at the same temperature each time / use a lid or insulation to reduce heat loss (any one) \quad 1', '1')],
    fig=table([(r'$V$ / V', [str(x) for x in Vd]), (r'$\Delta T$ / °C', [sf(x, 2) for x in dT])], cw=1.2, hw=2.0)))

# SQ26 中：汽車頭燈接交流電
v, p = 12, 55
r = v ** 2 / p
Q.append(sq(2,
    r'一盞標有「12 V, 55 W」的汽車頭燈接到峰值為 12 V 的正弦交流電源。假設燈絲的電阻不變。',
    r'A car headlamp marked ‘12 V, 55 W’ is connected to a sinusoidal a.c. supply of peak value 12 V. Assume the resistance of the filament is constant.',
    [P(1, 2, r'求燈絲的電阻。', r'Find the resistance of the filament.',
       r'$R=\dfrac{12^2}{55}=%s\ \Omega$ \quad 1A' % sf(r), r'$R=\dfrac{12^2}{55}=%s\ \Omega$ \quad 1A' % sf(r), '1A'),
     P(2, 2, r'求頭燈的平均功率。', r'Find the average power of the headlamp.',
       r'$V_\text{rms}=\dfrac{12}{\sqrt{2}}$ V \quad 1M；$P=\dfrac{(12/\sqrt{2})^2}{%s}=%s$ W \quad 1A' % (sf(r), sf(p / 2)),
       r'$V_\text{rms}=\dfrac{12}{\sqrt{2}}$ V \quad 1M; $P=\dfrac{(12/\sqrt{2})^2}{%s}=%s$ W \quad 1A' % (sf(r), sf(p / 2)), '1M+1A'),
     P(2, 2, r'要令頭燈正常發光，交流電源的峰值應是多少？', r'What should the peak value of the a.c. supply be for the headlamp to light normally?',
       r'$V_\text{rms}=12$ V \quad 1M；$V_0=\sqrt{2}\times12=%s$ V \quad 1A' % sf(12 * R2), r'$V_\text{rms}=12$ V \quad 1M; $V_0=\sqrt{2}\times12=%s$ V \quad 1A' % sf(12 * R2), '1M+1A')]))

# SQ27 易：I–t 圖
i0, r = 1.5, 15
Q.append(sq(1,
    r'下圖顯示流過一個 15 $\Omega$ 電阻器的正弦交流電 $I$ 怎樣隨時間 $t$ 改變。',
    r'The graph shows how the sinusoidal alternating current $I$ through a 15 $\Omega$ resistor varies with time $t$.',
    [P(1, 2, r'求電流的頻率。', r'Find the frequency of the current.',
       r'$T=40$ ms，$f=\dfrac{1}{0.040}=25$ Hz \quad 1A', r'$T=40$ ms, $f=\dfrac{1}{0.040}=25$ Hz \quad 1A', '1A'),
     P(1, 2, r'求電流的方均根值。', r'Find the r.m.s. value of the current.',
       r'$I_\text{rms}=\dfrac{1.5}{\sqrt{2}}=%s$ A \quad 1A' % sf(i0 / R2), r'$I_\text{rms}=\dfrac{1.5}{\sqrt{2}}=%s$ A \quad 1A' % sf(i0 / R2), '1A'),
     P(2, 2, r'求電阻器的平均功率。', r'Find the average power of the resistor.',
       r'$P=I_\text{rms}^2R=\left(\dfrac{1.5}{\sqrt{2}}\right)^2\times15$ \quad 1M $=%s$ W \quad 1A' % sf(i0 ** 2 / 2 * r),
       r'$P=I_\text{rms}^2R=\left(\dfrac{1.5}{\sqrt{2}}\right)^2\times15$ \quad 1M $=%s$ W \quad 1A' % sf(i0 ** 2 / 2 * r), '1M+1A')],
    fig=wave('I', 'A', '1.5', ['20', '40', '60', '80'])))

# SQ28 中：每個周期的能量
v0, r, f = 20, 10, 50
pav = v0 ** 2 / 2 / r
Q.append(sq(2,
    r'一個 10 $\Omega$ 的電阻器接到峰值為 20 V、頻率為 50 Hz 的正弦交流電源。假設電阻不變。',
    r'A 10 $\Omega$ resistor is connected to a sinusoidal a.c. supply of peak value 20 V and frequency 50 Hz. Assume the resistance is constant.',
    [P(2, 2, r'求電阻器的平均功率。', r'Find the average power of the resistor.',
       r'$P=\dfrac{V_0^2}{2R}=\dfrac{20^2}{2\times10}$ \quad 1M $=%s$ W \quad 1A' % sf(pav), r'$P=\dfrac{V_0^2}{2R}=\dfrac{20^2}{2\times10}$ \quad 1M $=%s$ W \quad 1A' % sf(pav), '1M+1A'),
     P(2, 2, r'求電阻器在每個周期內產生的熱。', r'Find the heat produced by the resistor in each cycle.',
       r'$T=0.020$ s \quad 1M；$E=%s\times0.020=%s$ J \quad 1A' % (sf(pav), sf(pav * 0.02)), r'$T=0.020$ s \quad 1M; $E=%s\times0.020=%s$ J \quad 1A' % (sf(pav), sf(pav * 0.02)), '1M+1A'),
     P(2, 2, r'電阻器要多少時間才產生 1.0 kJ 的熱？這段時間內有多少個周期？', r'How long does it take the resistor to produce 1.0 kJ of heat? How many cycles are there in this time?',
       r'$t=\dfrac{1000}{%s}=%s$ s \quad 1A；周期數 $=%s\times50=%s$ \quad 1A' % (sf(pav), sf(1000 / pav), sf(1000 / pav), sf(1000 / pav * f)),
       r'$t=\dfrac{1000}{%s}=%s$ s \quad 1A; number of cycles $=%s\times50=%s$ \quad 1A' % (sf(pav), sf(1000 / pav), sf(1000 / pav), sf(1000 / pav * f)), '1A+1A')]))

# SQ29 中：絕緣層耐壓
vmax = 300
Q.append(sq(2,
    r'一條拖板電線的絕緣層最多只能承受 300 V 的瞬時電壓。某人想把它接到 220 V（方均根值）的正弦交流市電。',
    r'The insulation of an extension cable can withstand an instantaneous voltage of at most 300 V. A person wants to connect it to the 220 V (r.m.s.) sinusoidal a.c. mains.',
    [P(1, 2, r'求市電電壓的峰值。', r'Find the peak value of the mains voltage.',
       r'$V_0=\sqrt{2}\times220=%s$ V \quad 1A' % sf(220 * R2), r'$V_0=\sqrt{2}\times220=%s$ V \quad 1A' % sf(220 * R2), '1A'),
     P(2, 3, r'這人說：「220 V 小於 300 V，所以這條電線可以安全使用。」評論這個說法。', r'The person says, ‘220 V is less than 300 V, so the cable can be used safely.’ Comment on this statement.',
       r'說法錯誤 \quad 1；220 V 只是方均根值，電壓在每個周期內兩次達到約 311 V，超過 300 V，絕緣層可能被擊穿 \quad 1',
       r'The statement is wrong \quad 1; 220 V is only the r.m.s. value; the voltage reaches about 311 V twice in each cycle, exceeding 300 V, so the insulation may break down \quad 1', '1+1'),
     P(2, 2, r'這條電線可安全使用的正弦交流電壓，方均根值最大是多少？', r'What is the maximum r.m.s. value of a sinusoidal alternating voltage with which this cable can be used safely?',
       r'$V_\text{rms}=\dfrac{300}{\sqrt{2}}$ \quad 1M $=%s$ V \quad 1A' % sf(vmax / R2), r'$V_\text{rms}=\dfrac{300}{\sqrt{2}}$ \quad 1M $=%s$ V \quad 1A' % sf(vmax / R2), '1M+1A')]))

# SQ30 難：周期控制器
v, r = 220, 48.4
pf = v ** 2 / r
pav = pf * 3 / 5
Q.append(sq(3,
    r'一部電熱水器的發熱元件電阻為 48.4 $\Omega$，接到 220 V、50 Hz 的交流市電。它的控制器在每 5 個完整周期中，只讓電流流過 3 個完整周期，其餘 2 個周期截斷電流。假設電阻不變。',
    r'The heating element of a water heater has a resistance of 48.4 $\Omega$ and is connected to the 220 V, 50 Hz a.c. mains. In every 5 complete cycles, its controller lets current flow for only 3 complete cycles and cuts off the current for the other 2 cycles. Assume the resistance is constant.',
    [P(1, 2, r'若沒有控制器，求元件的平均功率。', r'Find the average power of the element without the controller.',
       r'$P=\dfrac{220^2}{48.4}=%s$ W \quad 1A' % sf(pf), r'$P=\dfrac{220^2}{48.4}=%s$ W \quad 1A' % sf(pf), '1A'),
     P(2, 2, r'求有控制器時元件的平均功率。', r'Find the average power of the element with the controller.',
       r'有電流的時間佔 $\dfrac{3}{5}$ \quad 1M；$P=\dfrac{3}{5}\times%s=%s$ W \quad 1A' % (sf(pf), sf(pav)),
       r'Current flows for $\dfrac{3}{5}$ of the time \quad 1M; $P=\dfrac{3}{5}\times%s=%s$ W \quad 1A' % (sf(pf), sf(pav)), '1M+1A'),
     P(2, 3, r'求有控制器時，元件兩端電壓的方均根值。', r'Find the r.m.s. value of the voltage across the element with the controller.',
       r'$\dfrac{V_\text{rms}^2}{48.4}=%s$ \quad 1M；$V_\text{rms}=%s$ V \quad 1A' % (sf(pav), sf(math.sqrt(pav * r))),
       r'$\dfrac{V_\text{rms}^2}{48.4}=%s$ \quad 1M; $V_\text{rms}=%s$ V \quad 1A' % (sf(pav), sf(math.sqrt(pav * r))), '1M+1A'),
     P(2, 3, r'雖然電流時通時斷，水溫仍然平穩上升。解釋原因。', r'Although the current is switched on and off, the water temperature still rises smoothly. Explain why.',
       r'每 5 個周期只需 $5\times0.02=0.1$ s \quad 1；這段時間遠短於水溫明顯改變所需的時間（水的熱容量大），所以水溫平穩上升 \quad 1',
       r'Every 5 cycles take only $5\times0.02=0.1$ s \quad 1; this is much shorter than the time needed for a noticeable change in water temperature (the water has a large heat capacity), so the temperature rises smoothly \quad 1', '1+1')]))

# =====================================================================
# S 短計算（20 題）
# =====================================================================
# S1 易
Q.append(s(1, 2, 2,
    r'歐洲很多國家的市電是 230 V（方均根值）的正弦交流電。求市電電壓的峰值。',
    r'The mains in many European countries is a sinusoidal a.c. of 230 V (r.m.s.). Find the peak value of the mains voltage.',
    r'$V_0=\sqrt{2}\,V_\text{rms}$ \quad 1M；$=\sqrt{2}\times230=%s$ V \quad 1A' % sf(230 * R2),
    r'$V_0=\sqrt{2}\,V_\text{rms}$ \quad 1M; $=\sqrt{2}\times230=%s$ V \quad 1A' % sf(230 * R2)))

# S2 易
Q.append(s(1, 2, 2,
    r'流過一部暖風機的正弦交流電的峰值為 6.0 A。求電流的方均根值。',
    r'The sinusoidal alternating current through a fan heater has a peak value of 6.0 A. Find the r.m.s. value of the current.',
    r'$I_\text{rms}=\dfrac{I_0}{\sqrt{2}}$ \quad 1M；$=\dfrac{6.0}{\sqrt{2}}=%s$ A \quad 1A' % sf(6 / R2),
    r'$I_\text{rms}=\dfrac{I_0}{\sqrt{2}}$ \quad 1M; $=\dfrac{6.0}{\sqrt{2}}=%s$ A \quad 1A' % sf(6 / R2)))

# S3 易
Q.append(s(1, 2, 2,
    r'一部訊號產生器輸出頻率為 400 Hz 的正弦交流電壓。求電壓的周期，以 ms 表示。',
    r'A signal generator gives a sinusoidal alternating voltage of frequency 400 Hz. Find the period of the voltage in ms.',
    r'$T=\dfrac{1}{f}=\dfrac{1}{400}$ \quad 1M $=2.5\times10^{-3}$ s $=2.5$ ms \quad 1A',
    r'$T=\dfrac{1}{f}=\dfrac{1}{400}$ \quad 1M $=2.5\times10^{-3}$ s $=2.5$ ms \quad 1A'))

# S4 易
ir, r = 0.25, 400
Q.append(s(1, 2, 2,
    r'一盞燈泡接到交流市電，與它串聯的交流安培計讀數為 0.25 A。燈泡工作時的電阻為 400 $\Omega$。求燈泡的平均功率。',
    r'A lamp is connected to the a.c. mains, and an a.c. ammeter in series with it reads 0.25 A. The resistance of the working lamp is 400 $\Omega$. Find the average power of the lamp.',
    r'安培計讀數為方均根值，$P=I_\text{rms}^2R$ \quad 1M $=0.25^2\times400=%s$ W \quad 1A' % sf(ir ** 2 * r),
    r'The ammeter reading is the r.m.s. value: $P=I_\text{rms}^2R$ \quad 1M $=0.25^2\times400=%s$ W \quad 1A' % sf(ir ** 2 * r)))

# S5 易
amp, yg = 3.5, 5
Q.append(s(1, 2, 3,
    r'一個正弦交流電壓接到示波器，波形如下圖所示。Y 增益設定為每格 5 V。求該電壓的方均根值。',
    r'A sinusoidal alternating voltage is connected to a CRO and the trace is shown below. The Y-gain is set at 5 V per division. Find the r.m.s. value of the voltage.',
    r'$V_0=3.5\times5=17.5$ V \quad 1M；$V_\text{rms}=\dfrac{17.5}{\sqrt{2}}=%s$ V \quad 1A' % sf(17.5 / R2),
    r'$V_0=3.5\times5=17.5$ V \quad 1M; $V_\text{rms}=\dfrac{17.5}{\sqrt{2}}=%s$ V \quad 1A' % sf(17.5 / R2),
    fig=cro(3.5, 2.5)))

# S6 易
v0, r = 60, 30
Q.append(s(1, 2, 2,
    r'一個 30 $\Omega$ 的發熱元件接到峰值為 60 V 的正弦交流電源。假設電阻不變。求元件的平均功率。',
    r'A 30 $\Omega$ heating element is connected to a sinusoidal a.c. supply of peak value 60 V. Assume the resistance is constant. Find the average power of the element.',
    r'$V_\text{rms}=\dfrac{60}{\sqrt{2}}$ V \quad 1M；$P=\dfrac{V_\text{rms}^2}{R}=\dfrac{60^2}{2\times30}=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r),
    r'$V_\text{rms}=\dfrac{60}{\sqrt{2}}$ V \quad 1M; $P=\dfrac{V_\text{rms}^2}{R}=\dfrac{60^2}{2\times30}=%s$ W \quad 1A' % sf(v0 ** 2 / 2 / r)))

# S7 中
Q.append(s(2, 2, 3,
    r'一個電阻器接到 15 V 的穩定直流電源時，功率為 45 W。若改接到峰值為 15 V 的正弦交流電源，求電阻器的平均功率。假設電阻不變。',
    r'A resistor connected to a steady 15 V d.c. supply has a power of 45 W. If it is connected instead to a sinusoidal a.c. supply of peak value 15 V, find the average power of the resistor. Assume the resistance is constant.',
    r'$V_\text{rms}=\dfrac{15}{\sqrt{2}}$ V，$P\propto V^2$ \quad 1M；$P=\dfrac{45}{2}=22.5$ W \quad 1A',
    r'$V_\text{rms}=\dfrac{15}{\sqrt{2}}$ V and $P\propto V^2$ \quad 1M; $P=\dfrac{45}{2}=22.5$ W \quad 1A'))

# S8 中：兩個電阻器並聯接交流電源的總平均功率
v08, r8a, r8b = 24, 20, 30
vr8sq = v08 ** 2 / 2
p8 = vr8sq / r8a + vr8sq / r8b
assert abs(p8 - 24.0) < 1e-9
Q.append(s(2, 2, 3,
    r'一個 20 $\Omega$ 和一個 30 $\Omega$ 的電阻器並聯，接到峰值為 24 V 的正弦交流電源。假設電阻不變。求兩個電阻器的總平均功率。',
    r'A 20 $\Omega$ resistor and a 30 $\Omega$ resistor are connected in parallel to a sinusoidal a.c. supply of peak value 24 V. Assume the resistances are constant. Find the total average power of the two resistors.',
    r'$V_\text{rms}^2=\dfrac{24^2}{2}=%d$ V$^2$，每個電阻器兩端的電壓相同 \quad 1M\\$P=\dfrac{%d}{20}+\dfrac{%d}{30}=%s+%s=%s$ W \quad 1A' % (vr8sq, vr8sq, vr8sq, sf(vr8sq / r8a), sf(vr8sq / r8b), sf(p8)),
    r'$V_\text{rms}^2=\dfrac{24^2}{2}=%d$ V$^2$, the same across each resistor \quad 1M\\$P=\dfrac{%d}{20}+\dfrac{%d}{30}=%s+%s=%s$ W \quad 1A' % (vr8sq, vr8sq, vr8sq, sf(vr8sq / r8a), sf(vr8sq / r8b), sf(p8))))

# S9 中
i0, r, t = 1.2, 50, 120
pav = i0 ** 2 / 2 * r
Q.append(s(2, 3, 3,
    r'一個 50 $\Omega$ 的電阻器中的正弦交流電峰值為 1.2 A。求電阻器在 2 分鐘內產生的熱。',
    r'The sinusoidal alternating current in a 50 $\Omega$ resistor has a peak value of 1.2 A. Find the heat produced by the resistor in 2 minutes.',
    r'$I_\text{rms}=\dfrac{1.2}{\sqrt{2}}$ A \quad 1M；$P=I_\text{rms}^2R=%s$ W \quad 1M；$E=%s\times120=%s$ J \quad 1A' % (sf(pav), sf(pav), sf(pav * t)),
    r'$I_\text{rms}=\dfrac{1.2}{\sqrt{2}}$ A \quad 1M; $P=I_\text{rms}^2R=%s$ W \quad 1M; $E=%s\times120=%s$ J \quad 1A' % (sf(pav), sf(pav), sf(pav * t))))

# S10 中
Q.append(s(2, 2, 3,
    r'示波器的時基設定為每格 0.5 ms。屏幕上一個正弦波形的一個完整周期佔 8 格。求該訊號的頻率。',
    r'The time base of a CRO is set at 0.5 ms per division. One complete cycle of a sinusoidal trace occupies 8 divisions on the screen. Find the frequency of the signal.',
    r'$T=8\times0.5=4.0$ ms \quad 1M；$f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz \quad 1A',
    r'$T=8\times0.5=4.0$ ms \quad 1M; $f=\dfrac{1}{4.0\times10^{-3}}=250$ Hz \quad 1A'))

# S11 中
v, p = 220, 1500
Q.append(s(2, 2, 3,
    r'一部標有「220 V, 1500 W」的電磁爐（可當作電阻器）接到 220 V 的交流市電，以額定功率運作。求流過它的電流的峰值。',
    r'An appliance marked ‘220 V, 1500 W’ (which can be treated as a resistor) is connected to the 220 V a.c. mains and works at its rated power. Find the peak value of the current through it.',
    r'$I_\text{rms}=\dfrac{1500}{220}=%s$ A \quad 1M；$I_0=\sqrt{2}\times%s=%s$ A \quad 1A' % (sf(p / v), sf(p / v), sf(p / v * R2)),
    r'$I_\text{rms}=\dfrac{1500}{220}=%s$ A \quad 1M; $I_0=\sqrt{2}\times%s=%s$ A \quad 1A' % (sf(p / v), sf(p / v), sf(p / v * R2))))

# S12 中
pav, r = 800, 60.5
Q.append(s(2, 3, 3,
    r'一部電暖器接到正弦交流電源，平均功率為 800 W，發熱元件的電阻為 60.5 $\Omega$（可當作不變）。求元件產生熱的最大瞬時速率，以及電源電壓的峰值。',
    r'A heater connected to a sinusoidal a.c. supply has an average power of 800 W. The resistance of its heating element is 60.5 $\Omega$ (taken as constant). Find the maximum instantaneous rate of heat production of the element and the peak value of the supply voltage.',
    r'最大速率 $=2P_\text{av}=1600$ W \quad 1A；$\dfrac{V_0^2}{R}=1600$ \quad 1M；$V_0=\sqrt{1600\times60.5}=%s$ V \quad 1A' % sf(math.sqrt(1600 * r)),
    r'Maximum rate $=2P_\text{av}=1600$ W \quad 1A; $\dfrac{V_0^2}{R}=1600$ \quad 1M; $V_0=\sqrt{1600\times60.5}=%s$ V \quad 1A' % sf(math.sqrt(1600 * r))))

# S13 中
v0, ir = 34, 0.60
Q.append(s(2, 2, 3,
    r'一個電阻器兩端的正弦交流電壓峰值為 34 V，與它串聯的交流安培計讀數為 0.60 A。求電阻器的電阻。',
    r'The sinusoidal alternating voltage across a resistor has a peak value of 34 V, and an a.c. ammeter in series with it reads 0.60 A. Find the resistance of the resistor.',
    r'$V_\text{rms}=\dfrac{34}{\sqrt{2}}=%s$ V \quad 1M；$R=\dfrac{%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(v0 / R2, 4), sf(v0 / R2, 4), sf(v0 / R2 / ir)),
    r'$V_\text{rms}=\dfrac{34}{\sqrt{2}}=%s$ V \quad 1M; $R=\dfrac{%s}{0.60}=%s\ \Omega$ \quad 1A' % (sf(v0 / R2, 4), sf(v0 / R2, 4), sf(v0 / R2 / ir))))

# S14 中
i0, r, mins, rate = 12.7, 13.6, 45, 1.2
pav = i0 ** 2 / 2 * r
e = pav / 1000 * mins / 60
Q.append(s(2, 3, 4,
    r'一個焗爐的發熱元件電阻為 13.6 $\Omega$，接到交流市電時，電流的峰值為 12.7 A。焗爐使用了 45 分鐘。每 kW h 電能的電費為 \$1.2。假設電阻不變。求所需電費。',
    r'The heating element of an oven has a resistance of 13.6 $\Omega$. When connected to the a.c. mains, the peak value of the current is 12.7 A. The oven is used for 45 minutes. Electrical energy costs \$1.2 per kW h. Assume the resistance is constant. Find the cost.',
    r'$P=\dfrac{I_0^2R}{2}=\dfrac{12.7^2\times13.6}{2}=%s$ W \quad 1M；$E=%s\times0.75=%s$ kW h \quad 1M；電費 = \$%s \quad 1A' % (sf(pav, 4), sf(pav / 1000, 4), sf(e), sf(e * rate)),
    r'$P=\dfrac{I_0^2R}{2}=\dfrac{12.7^2\times13.6}{2}=%s$ W \quad 1M; $E=%s\times0.75=%s$ kW h \quad 1M; cost = \$%s \quad 1A' % (sf(pav, 4), sf(pav / 1000, 4), sf(e), sf(e * rate))))

# S15 中
vr, r = 36, 27
Q.append(s(2, 2, 2,
    r'一張電熱毯的控制器向電熱線供應方均根值為 36 V 的交流電壓，電熱線的電阻為 27 $\Omega$（可當作不變）。求電熱線的平均功率及最大瞬時功率。',
    r'The controller of an electric blanket supplies an alternating voltage of r.m.s. value 36 V to the heating wire, whose resistance is 27 $\Omega$ (taken as constant). Find the average power and the maximum instantaneous power of the heating wire.',
    r'$P_\text{av}=\dfrac{36^2}{27}=%s$ W \quad 1A；$P_\text{max}=2P_\text{av}=%s$ W \quad 1A' % (sf(vr ** 2 / r), sf(2 * vr ** 2 / r)),
    r'$P_\text{av}=\dfrac{36^2}{27}=%s$ W \quad 1A; $P_\text{max}=2P_\text{av}=%s$ W \quad 1A' % (sf(vr ** 2 / r), sf(2 * vr ** 2 / r))))

# S16 中：V–t 圖
Q.append(s(2, 3, 3,
    r'下圖顯示一個正弦交流電壓 $V$ 怎樣隨時間 $t$ 改變。求該電壓的頻率及方均根值。',
    r'The graph shows how a sinusoidal alternating voltage $V$ varies with time $t$. Find the frequency and the r.m.s. value of the voltage.',
    r'$T=2.5$ ms \quad 1M；$f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A；$V_\text{rms}=\dfrac{4.0}{\sqrt{2}}=%s$ V \quad 1A' % sf(4 / R2),
    r'$T=2.5$ ms \quad 1M; $f=\dfrac{1}{2.5\times10^{-3}}=400$ Hz \quad 1A; $V_\text{rms}=\dfrac{4.0}{\sqrt{2}}=%s$ V \quad 1A' % sf(4 / R2),
    fig=wave('V', 'V', '4.0', ['', '2.5', '', '5.0', '', '7.5'], ncyc=3)))

# S17 難：燈泡與電阻器串聯接交流電源
v017, vl17, pl17 = 12, 6.0, 3.0
vs17 = v017 / R2
il17 = pl17 / vl17
r17 = (vs17 - vl17) / il17
assert abs(il17 - 0.5) < 1e-12
Q.append(s(3, 3, 4,
    r'一盞標有「6.0 V, 3.0 W」的燈泡與一個電阻器 $R$ 串聯，接到峰值為 12 V 的正弦交流電源，燈泡正常發光。假設燈泡和電阻器都是純電阻，電阻不變。求 $R$ 的電阻。',
    r'A lamp marked ‘6.0 V, 3.0 W’ is connected in series with a resistor $R$ to a sinusoidal a.c. supply of peak value 12 V, and the lamp lights normally. Assume the lamp and the resistor are purely resistive with constant resistances. Find the resistance of $R$.',
    r'電源 $V_\text{rms}=\dfrac{12}{\sqrt{2}}=%s$ V \quad 1M\\燈泡正常發光：$I_\text{rms}=\dfrac{3.0}{6.0}=0.50$ A，燈泡兩端 $V_\text{rms}=6.0$ V \quad 1M\\$R=\dfrac{\frac{12}{\sqrt{2}}-6.0}{0.50}=%s\ \Omega$ \quad 1A' % (sf(vs17), sf(r17)),
    r'Supply $V_\text{rms}=\dfrac{12}{\sqrt{2}}=%s$ V \quad 1M\\The lamp lights normally: $I_\text{rms}=\dfrac{3.0}{6.0}=0.50$ A and $V_\text{rms}=6.0$ V across the lamp \quad 1M\\$R=\dfrac{\frac{12}{\sqrt{2}}-6.0}{0.50}=%s\ \Omega$ \quad 1A' % (sf(vs17), sf(r17))))

# S18 難：方波與正弦波所需時間
Q.append(s(3, 3, 4,
    r'一個發熱元件接到峰值為 $V_0$ 的正弦交流電源時，需要 10 分鐘才能把一杯水加熱至沸騰。若改接到峰值同為 $V_0$ 的方波電源（電壓在每半個周期內保持 $+V_0$ 或 $-V_0$），需時多久？假設元件的電阻不變，熱散失可略。',
    r'A heating element connected to a sinusoidal a.c. supply of peak value $V_0$ takes 10 minutes to heat a cup of water to boiling. How long would it take if the element is connected instead to a square-wave supply of the same peak value $V_0$ (the voltage stays at $+V_0$ or $-V_0$ in each half cycle)? Assume the resistance of the element is constant and heat loss is negligible.',
    r'正弦波：$P_1=\dfrac{V_0^2}{2R}$；方波：$P_2=\dfrac{V_0^2}{R}$ \quad 1M；$P_2=2P_1$，所需熱量相同 \quad 1M；$t=\dfrac{10}{2}=5.0$ 分鐘 \quad 1A',
    r'Sine wave: $P_1=\dfrac{V_0^2}{2R}$; square wave: $P_2=\dfrac{V_0^2}{R}$ \quad 1M; $P_2=2P_1$ and the same heat is needed \quad 1M; $t=\dfrac{10}{2}=5.0$ minutes \quad 1A'))

# S19 難：加熱水
m, c, dT, v0, r = 0.50, 4200, 20, 34, 12
pav = v0 ** 2 / 2 / r
E = m * c * dT
Q.append(s(3, 3, 4,
    r'一個 12 $\Omega$ 的發熱元件接到峰值為 34 V 的正弦交流電源，用來加熱 0.50 kg 的水。求令水溫上升 20 °C 所需的時間。假設元件的電阻不變，熱散失可略。（水的比熱容 $=4200$ J kg$^{-1}$ °C$^{-1}$）',
    r'A 12 $\Omega$ heating element is connected to a sinusoidal a.c. supply of peak value 34 V to heat 0.50 kg of water. Find the time needed to raise the water temperature by 20 °C. Assume the resistance of the element is constant and heat loss is negligible. (Specific heat capacity of water $=4200$ J kg$^{-1}$ °C$^{-1}$)',
    r'$E=mc\Delta T=0.50\times4200\times20=%s$ J \quad 1M；$P=\dfrac{34^2}{2\times12}=%s$ W \quad 1M；$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(E), sf(pav, 4), sf(E), sf(pav, 4), sf(E / pav)),
    r'$E=mc\Delta T=0.50\times4200\times20=%s$ J \quad 1M; $P=\dfrac{34^2}{2\times12}=%s$ W \quad 1M; $t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(E), sf(pav, 4), sf(E), sf(pav, 4), sf(E / pav))))

# S20 難：由升溫速率求交流峰值
vd, ratio = 9.0, 0.64
vr = vd * math.sqrt(ratio)
Q.append(s(3, 3, 4,
    r'一個發熱元件接到 9.0 V 的穩定直流電源時，令一杯水以某速率升溫。把同一元件改接到一個正弦交流電源，在相同條件下，水的升溫速率只是原來的 0.64 倍。求交流電壓的峰值。假設元件的電阻不變。',
    r'A heating element connected to a steady 9.0 V d.c. supply warms a cup of water at a certain rate. When the same element is connected instead to a sinusoidal a.c. supply under the same conditions, the rate of temperature rise is only 0.64 times the original. Find the peak value of the a.c. voltage. Assume the resistance of the element is constant.',
    r'升溫速率 $\propto P\propto V^2$ \quad 1M；$V_\text{rms}=9.0\times\sqrt{0.64}=%s$ V \quad 1M；$V_0=\sqrt{2}\times%s=%s$ V \quad 1A' % (sf(vr), sf(vr), sf(vr * R2)),
    r'Rate of temperature rise $\propto P\propto V^2$ \quad 1M; $V_\text{rms}=9.0\times\sqrt{0.64}=%s$ V \quad 1M; $V_0=\sqrt{2}\times%s=%s$ V \quad 1A' % (sf(vr), sf(vr), sf(vr * R2))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    import re
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for opts, cor, let in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for q in Q:
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nfig = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') for p in q.get('parts', [])))
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert 0.25 <= d[1] / len(Q) <= 0.35 and 0.45 <= d[2] / len(Q) <= 0.55 and 0.15 <= d[3] / len(Q) <= 0.25, d
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    print('kinds', dict(kinds), 'diff', dict(sorted(d.items())), 'MC ans', dict(sorted(ans.items())), 'figs', nfig, 'SQ figs', sqfig)
    for kd in ('MC', 'SQ', 'S'):
        print(kd, dict(sorted(Counter(q['diff'] for q in Q if q['kind'] == kd).items())))


_selfcheck()
