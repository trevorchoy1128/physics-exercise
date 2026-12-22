# A1 新題（批次 A1-b1）：溫度的概念與溫標、測溫性質
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'temp': {'zh': '溫度的概念與溫標', 'en': 'Temperature and temperature scales'},
          'prop': {'zh': '測溫性質', 'en': 'Thermometric properties'}}
T = 'temp'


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


def g(x):
    """整數或簡單小數，負號用 −。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    if s in ('-0', ''):
        s = '0'
    return s.replace('-', '−')


def gm(x):
    """數式內用的數字（負號用 -）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s == '-0' else s


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
W = {'zh': {'water': '水', 'hotw': '熱水', 'ice': '冰水混合物', 'ohm': '電阻表', 'coil': '金屬線線圈',
            'cu': '銅線', 'fe': '鐵線', 'mv': '毫伏特計', 'gauge': '壓強計', 'air': '空氣', 'ins': '隔熱容器',
            'block': '金屬塊', 'brass': '黃銅', 'steel': '鋼', 'clamp': '夾緊', 'cold': '室溫時', 'hot': '加熱後',
            'tube': '玻璃管', 'A': '物體 A', 'B': '物體 B', 'pool': '泳池', 'cup': '茶杯', 'lag': '隔熱物料',
            'J1': '接點 P', 'J2': '接點 Q', 'heat': '加熱', 'flask': '燒瓶'},
     'en': {'water': 'water', 'hotw': 'hot water', 'ice': 'ice-water mixture', 'ohm': 'ohmmeter', 'coil': 'metal wire coil',
            'cu': 'copper wire', 'fe': 'iron wire', 'mv': 'millivoltmeter', 'gauge': 'pressure gauge', 'air': 'air',
            'ins': 'insulated container', 'block': 'metal block', 'brass': 'brass', 'steel': 'steel', 'clamp': 'clamped',
            'cold': 'at room temperature', 'hot': 'after heating', 'tube': 'glass tube', 'A': 'object A', 'B': 'object B',
            'pool': 'swimming pool', 'cup': 'cup of tea', 'lag': 'insulating material', 'J1': 'junction P',
            'J2': 'junction Q', 'heat': 'heat', 'flask': 'flask'}}


def beaker(x, y, w, h, lev, fill='gray!15'):
    """開口燒杯：左下角 (x,y)，闊 w、高 h，液面高 lev。"""
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def ice(x, y, w, n=5):
    s = ''
    rnd = random.Random(7)
    for i in range(n):
        xx = x + 0.15 + i * (w - 0.45) / max(n - 1, 1)
        yy = y + 0.15 + rnd.random() * 0.3
        s += r'\draw[fill=white,rotate around={%d:(%.2f,%.2f)}] (%.2f,%.2f) rectangle ++(0.26,0.26);' % (rnd.randint(-25, 25), xx + 0.13, yy + 0.13, xx, yy)
    return s


def fig_beaker_thermo(L, level=0.55, liquid='water', lab=None):
    """燒杯內的液體及溫度計。"""
    b = PIC + beaker(0, 0, 2.4, 2.0, 1.4)
    b += thermometer(1.2, 0.45, 3.0, level)
    b += r'\node[right] at (2.5,0.8) {%s};' % W[L][liquid]
    b += r'\draw[gray] (2.5,0.8) -- (2.1,0.8);'
    if lab:
        b += r'\node[right] at (1.4,2.9) {%s};' % lab
    return b + END


def table(rows, hw=2.4, cw=1.5, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=1.0, minor=5, labels=(), grid=True, xt=None, yt=None, ymin=0):
    """方格線圖：每個主刻度間距 u cm（兩軸相同），每主格分 minor 小格（正方形）。
    curves: [(點列 [(x,y)...], 選項)]；labels: [(x,y,文字,位置)] 數據坐標。"""
    nx, ny = round(xmax / xmaj), round((ymax - ymin) / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: (v - ymin) / ymaj * u
    b = PIC
    if grid:
        s = u / minor
        b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s, nx * u, ny * u)
        b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.5, ylab)
    for i in range(0 if ymin else 1, nx + 1):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u, (xt or g)(i * xmaj))
    for j in range(1, ny + 1):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u, (yt or g)(ymin + j * ymaj))
    b += r'\node[below left] at (0,0) {%s};' % ((yt or g)(ymin) if ymin else '0')
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, pos in labels:
        b += r'\node[%s] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def meter(x, y, t, r=0.32):
    return r'\draw[fill=white,line width=0.7pt] (%.3f,%.3f) circle (%.2f); \node at (%.3f,%.3f) {%s};' % (x, y, r, x, y, t)


def fig_resist(L, label='coil'):
    """電阻溫度計：玻璃管內的金屬線線圈浸在燒杯水中，接電阻表。"""
    b = PIC + beaker(0, 0, 2.6, 2.2, 1.5)
    b += r'\draw[line width=0.6pt] (0.95,0.3) rectangle (1.65,2.9);'
    zz = ' -- '.join('(%.3f,%.3f)' % (1.18 if i % 2 == 0 else 1.5, 0.45 + i * 0.1) for i in range(12))
    b += r'\draw[line width=0.6pt] (1.1,2.9) -- (1.1,0.38) -- %s -- (1.5,2.9);' % zz
    b += r'\draw[line width=0.6pt] (1.1,2.9) -- (1.1,3.5) -- (3.4,3.5) (1.5,2.9) -- (1.5,3.2) -- (3.4,3.2);'
    b += r'\draw[line width=0.6pt] (3.4,3.5) -- (3.9,3.5) -- (3.9,2.85) (3.4,3.2) -- (3.4,2.0) -- (3.9,2.0) -- (3.9,2.25);'
    b += meter(3.9, 2.55, r'$\Omega$', 0.3)
    b += r'\node[right] at (4.25,2.55) {%s};' % W[L]['ohm']
    b += r'\draw[gray] (1.55,0.9) -- (2.95,0.6) node[right,black] {%s};' % W[L][label]
    b += r'\draw[gray] (2.2,1.25) -- (2.95,1.25) node[right,black] {%s};' % W[L]['water']
    return b + END


def fig_tc(L, right='hotw'):
    """熱電偶：P 在冰水混合物，Q 在另一燒杯；中間接毫伏特計。"""
    b = PIC + beaker(0, 0, 1.9, 1.8, 1.3) + ice(0, 0, 1.9, 4)
    b += beaker(4.4, 0, 1.9, 1.8, 1.3)
    b += r'\draw[line width=0.9pt,dashed] (0.95,0.75) -- (0.95,2.3) -- (5.35,2.3) -- (5.35,0.75);'
    b += r'\draw[line width=0.9pt] (0.95,0.75) -- (0.75,0.75) -- (0.75,3.3) -- (2.7,3.3);'
    b += r'\draw[line width=0.9pt] (5.35,0.75) -- (5.55,0.75) -- (5.55,3.3) -- (3.6,3.3);'
    b += r'\fill (0.95,0.75) circle (1.8pt) (5.35,0.75) circle (1.8pt);'
    b += meter(3.15, 3.3, r'mV', 0.36)
    b += r'\node[above] at (3.15,3.66) {%s};' % W[L]['mv']
    b += r'\node[below] at (0.95,-0.05) {%s};' % W[L]['ice']
    b += r'\node[below] at (5.35,-0.05) {%s};' % W[L][right]
    b += r'\node[above] at (3.15,2.3) {%s};' % W[L]['fe']
    b += r'\node[left] at (0.72,2.9) {%s};' % W[L]['cu']
    b += r'\node[right] at (5.58,2.9) {%s};' % W[L]['cu']
    b += r'\node[right,inner sep=2pt] at (0.98,0.62) {\footnotesize P}; \node[left,inner sep=2pt] at (5.32,0.62) {\footnotesize Q};'
    return b + END


def fig_gas(L):
    """定容氣體溫度計：燒瓶浸在燒杯水中，接壓強計。"""
    b = PIC + beaker(0, 0, 2.8, 2.6, 1.9)
    b += r'\draw[line width=0.8pt,fill=white] (1.4,0.95) circle (0.65);'
    b += r'\fill[white] (1.3,1.5) rectangle (1.5,1.75);'
    b += r'\draw[line width=0.8pt] (1.3,1.55) -- (1.3,3.3) -- (3.6,3.3) (1.5,1.55) -- (1.5,3.1) -- (3.6,3.1);'
    b += r'\draw[line width=0.8pt,fill=white] (4.1,3.2) circle (0.5);'
    for a in range(-30, 211, 30):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (4.1 + 0.4 * c, 3.2 + 0.4 * s_, 4.1 + 0.5 * c, 3.2 + 0.5 * s_)
    b += r'\draw[line width=0.8pt,-{Stealth[length=1.6mm]}] (4.1,3.2) -- (4.32,3.45); \fill (4.1,3.2) circle (1.2pt);'
    b += r'\fill[white] (3.55,3.08) rectangle (3.62,3.32);'
    b += r'\node[right] at (4.65,3.2) {%s};' % W[L]['gauge']
    b += r'\node at (1.4,0.95) {%s};' % W[L]['air']
    b += r'\draw[gray] (2.4,1.6) -- (3.1,1.6) node[right,black] {%s};' % W[L]['water']
    return b + END


def fig_bimetal(L):
    """雙金屬片：左端夾緊，加熱後向上彎曲。"""
    b = PIC + r'\fill[gray!50] (-0.6,-0.6) rectangle (0,0.6); \draw (-0.6,-0.6) rectangle (0,0.6);'
    b += r'\node[left] at (-0.65,0) {%s};' % W[L]['clamp']
    b += r'\draw[dashed] (0,0.06) -- (4.5,0.06) (0,-0.06) -- (4.5,-0.06) (4.5,-0.06) -- (4.5,0.06);'
    b += r'\node[below] at (3.8,-0.12) {%s};' % W[L]['cold']
    R = 7.0
    th = 4.5 / R
    def arc(r):
        return ' -- '.join('(%.3f,%.3f)' % (r * math.sin(t * th / 20), R - r * math.cos(t * th / 20)) for t in range(21))
    b += r'\draw[line width=0.6pt,fill=gray!40] %s -- %s -- cycle;' % (arc(R + 0.07), ' -- '.join(reversed(arc(R).split(' -- '))))
    b += r'\draw[line width=0.6pt,fill=white] %s -- %s -- cycle;' % (arc(R), ' -- '.join(reversed(arc(R - 0.07).split(' -- '))))
    ex, ey = R * math.sin(th), R - R * math.cos(th)
    b += r'\node[above] at (%.3f,%.3f) {%s};' % (ex - 0.3, ey + 0.1, W[L]['hot'])
    b += r'\draw[gray] (2.0,%.3f) -- (2.0,1.25) node[above,black] {%s};' % (R - (R - 0.07) * math.cos(2.0 / R) + 0.02, W[L]['steel'])
    b += r'\draw[gray] (1.0,%.3f) -- (0.7,-0.6) node[below,black] {%s};' % (R - (R + 0.07) * math.cos(1.0 / R) - 0.03, W[L]['brass'])
    return b + END


def fig_two_blocks(L, ta, tb):
    b = PIC + r'\fill[gray!20] (-0.4,-0.4) rectangle (4.4,1.6); \fill[white] (0,0) rectangle (4,1.2);'
    b += r'\draw (-0.4,-0.4) rectangle (4.4,1.6);'
    b += r'\draw[line width=0.8pt,fill=gray!55] (0,0) rectangle (2,1.2); \draw[line width=0.8pt,fill=gray!10] (2,0) rectangle (4,1.2);'
    b += r'\node[align=center] at (1,0.6) {%s\\%s}; \node[align=center] at (3,0.6) {%s\\%s};' % (W[L]['A'], ta, W[L]['B'], tb)
    b += r'\draw[gray] (4.2,1.4) -- (4.9,1.9) node[right,black] {%s};' % W[L]['lag']
    return b + END


CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(2026)


def _pick():
    m = min(CNT.values())
    c = _rnd.choice([k for k in 'ABCD' if CNT[k] == m])
    return c


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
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


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    """判斷題：四個選項按 (1)…(1)(2)(3) 次序排列。"""
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def K(c):
    return c + 273


Q = []

# =====================================================================
# 課題 temp：溫度的概念與溫標
# =====================================================================
T = 'temp'
KF = r'$T=\theta+273$'

# ---------- MC（25） ----------
# T1 易
c = 37
Q.append(mc(1,
    r'一名學生的體溫是 37 °C。以開爾文溫標表示，這溫度是多少？',
    r"A student's body temperature is 37 °C. What is this temperature on the Kelvin scale?",
    '%d K' % K(c), ['%d K' % (273 - c), '%d K' % c, '273 K'],
    r'$T=\theta+273=37+273=%d$ K。@1：誤把 273 減去 37；@2：以為兩溫標數值相同；@3：只寫了 0 °C 對應的值。' % K(c),
    r'$T=\theta+273=37+273=%d$ K. @1: 37 wrongly subtracted from 273; @2: the two scales wrongly taken to have the same value; @3: only the value for 0 °C is given.' % K(c)))

# T2 易
Q.append(mc(1,
    r'在標準大氣壓下，液態氮的沸點是 77 K。以攝氏溫標表示，這溫度是多少？',
    r'At standard atmospheric pressure, the boiling point of liquid nitrogen is 77 K. What is this temperature on the Celsius scale?',
    '−196 °C', ['196 °C', '350 °C', '−77 °C'],
    r'$\theta=T-273=77-273=-196$ °C。@1：漏了負號（273 − 77）；@2：把 273 加上 77；@3：以為兩溫標數值相同，只加上負號。',
    r'$\theta=T-273=77-273=-196$ °C. @1: the negative sign is lost (273 − 77); @2: 273 is added to 77; @3: the value is kept the same with a minus sign added.'))

# T3 中：溫度差
c1, c2 = 15, 40
Q.append(mc(2,
    r'早上室外的溫度是 15 °C，中午升至 40 °C。以開爾文溫標表示，溫度上升了多少？',
    r'The outdoor temperature is 15 °C in the morning and rises to 40 °C at noon. What is the rise in temperature in kelvins?',
    '%d K' % (c2 - c1), ['%d K' % (c2 - c1 + 273), '%d K' % K(c2), '%s K' % g(c2 - c1 - 273)],
    r'兩溫標每一度的大小相同，所以溫度差的數值相同：$\Delta T=40-15=25$ K。@1：把溫度差也加上 273；@2：只把最終溫度換成 K；@3：把溫度差減去 273。',
    r'One degree has the same size on both scales, so a temperature difference has the same value: $\Delta T=40-15=25$ K. @1: 273 wrongly added to the difference; @2: only the final temperature converted to K; @3: 273 subtracted from the difference.'))

# T4 中：哪個最低
vals = [('−250 °C', -250 + 273), ('10 K', 10), ('20 K', 20), ('−265 °C', -265 + 273)]
Q.append(mc(2,
    r'下列哪一個溫度最低？',
    r'Which of the following temperatures is the lowest?',
    '−265 °C', ['−250 °C', '10 K', '20 K'],
    r'把各溫度換成 K：−250 °C = 23 K，−265 °C = 8 K。8 K 最低。誤選 10 K 是因為以為攝氏負數一定比開爾文溫度高。',
    r'Convert all to K: −250 °C = 23 K and −265 °C = 8 K. 8 K is the lowest. Choosing 10 K comes from assuming that negative Celsius values must be higher than kelvin values.'))
assert min(v for _, v in vals) == 8

# T5 中：溫度的意思
Q.append(mc(2,
    r'下列哪一項最能描述「溫度」？',
    r'Which of the following best describes "temperature"?',
    ('溫度表示物體的冷熱程度。', 'Temperature indicates the degree of hotness of an object.'),
    [('溫度是物體所含的熱的總量。', 'Temperature is the total amount of heat contained in an object.'),
     ('溫度是由熱的物體傳到冷的物體的能量。', 'Temperature is the energy transferred from a hot object to a cold object.'),
     ('物體越大，溫度便越高。', 'The larger an object, the higher its temperature.')],
    r'溫度只表示冷熱程度。@1、@2 描述的是能量（熱）而不是溫度；@3：溫度與物體大小無關，一大桶溫水的溫度可以比一小杯熱水低。',
    r'Temperature only indicates how hot an object is. @1 and @2 describe energy (heat), not temperature; @3: temperature does not depend on size — a large bucket of warm water can be at a lower temperature than a small cup of hot water.'))

# T6 易：絕對零度
Q.append(mc(1,
    r'0 K 等於攝氏溫標上的哪一個溫度？',
    r'0 K is equal to which temperature on the Celsius scale?',
    '−273 °C', ['0 °C', '273 °C', '−100 °C'],
    r'$\theta=T-273=0-273=-273$ °C。@1：以為兩溫標的零點相同；@2：漏了負號；@3：沒有根據。',
    r'$\theta=T-273=0-273=-273$ °C. @1: the two scales wrongly taken to have the same zero; @2: the minus sign is lost; @3: no basis.'))

# T7 中：熱平衡（圖）
Q.append(mc(2,
    r'把一塊 90 °C 的金屬塊放進隔熱容器內 20 °C 的水中，如圖所示。經過很長時間後，下列哪一項正確？',
    r'A metal block at 90 °C is put into water at 20 °C in an insulated container, as shown. Which of the following is correct after a long time?',
    ('金屬塊和水的溫度相同。', 'The metal block and the water are at the same temperature.'),
    [('金屬塊的溫度仍比水的高，因為金屬較易傳熱。', 'The metal block is still hotter than the water because metal conducts heat well.'),
     ('水的溫度必定是 55 °C。', 'The temperature of the water must be 55 °C.'),
     ('金屬塊的溫度降至 20 °C，水的溫度不變。', 'The temperature of the block falls to 20 °C while that of the water is unchanged.')],
    r'能量由較熱的金屬塊傳到較冷的水，直至兩者溫度相同（達至熱平衡）才停止。@2：最終溫度取決於兩者的質量和物料，不一定是平均值；@3：水吸收能量，溫度會上升。',
    r'Energy flows from the hotter block to the colder water until both reach the same temperature (thermal equilibrium). @2: the final temperature depends on the masses and materials and need not be the average; @3: the water gains energy and its temperature rises.',
    fig_zh=PIC + r'\draw[line width=0.8pt] (-0.25,2.1) -- (-0.25,-0.25) -- (3.25,-0.25) -- (3.25,2.1); \draw[line width=0.8pt] (0,2.1) -- (0,0) -- (3,0) -- (3,2.1);'
    r'\fill[gray!25] (-0.25,-0.25) rectangle (0,2.1) (3,-0.25) rectangle (3.25,2.1) (0,-0.25) rectangle (3,0);' + beaker(0, 0, 3, 2.1, 1.5).replace(r'\draw[line width=0.8pt]', r'\draw[line width=0pt,draw=none]') +
    r'\draw[fill=gray!60] (1.0,0) rectangle (2.0,0.7); \node[right] at (3.35,1.2) {水，20 °C}; \draw[gray] (2.6,1.2) -- (3.35,1.2);'
    r'\node[right] at (3.35,0.35) {金屬塊，90 °C}; \draw[gray] (1.9,0.35) -- (3.35,0.35); \node[right] at (3.35,2.0) {隔熱容器}; \draw[gray] (3.15,1.9) -- (3.35,2.0);' + END,
    fig_en=PIC + r'\draw[line width=0.8pt] (-0.25,2.1) -- (-0.25,-0.25) -- (3.25,-0.25) -- (3.25,2.1); \draw[line width=0.8pt] (0,2.1) -- (0,0) -- (3,0) -- (3,2.1);'
    r'\fill[gray!25] (-0.25,-0.25) rectangle (0,2.1) (3,-0.25) rectangle (3.25,2.1) (0,-0.25) rectangle (3,0);' + beaker(0, 0, 3, 2.1, 1.5).replace(r'\draw[line width=0.8pt]', r'\draw[line width=0pt,draw=none]') +
    r'\draw[fill=gray!60] (1.0,0) rectangle (2.0,0.7); \node[right] at (3.35,1.2) {water, 20 °C}; \draw[gray] (2.6,1.2) -- (3.35,1.2);'
    r'\node[right] at (3.35,0.35) {metal block, 90 °C}; \draw[gray] (1.9,0.35) -- (3.35,0.35); \node[right] at (3.35,2.0) {insulated container}; \draw[gray] (3.15,1.9) -- (3.35,2.0);' + END))

# T8 易：開爾文溫標敘述
Q.append(mcs(1,
    r'下列有關開爾文溫標的敘述，哪些正確？\\(1) 溫度改變 1 K 與改變 1 °C 相同。\\(2) 開爾文溫度不會是負數。\\(3) 0 K 等於 0 °C。',
    r'Which of the following statements about the Kelvin scale is/are correct?\\(1) A change of 1 K is the same as a change of 1 °C.\\(2) A Kelvin temperature cannot be negative.\\(3) 0 K is equal to 0 °C.',
    '12', ['1', '13', '123'],
    r'(1) 正確：兩溫標每度大小相同。(2) 正確：0 K 是最低的溫度。(3) 錯誤：0 K = −273 °C。',
    r'(1) Correct: one degree has the same size on both scales. (2) Correct: 0 K is the lowest possible temperature. (3) Wrong: 0 K = −273 °C.'))

# T9 中：熱與溫度用語
Q.append(mc(2,
    r'下列哪一句正確地使用「溫度」一詞？',
    r'Which of the following sentences uses the word "temperature" correctly?',
    ('把湯加熱後，湯的溫度上升了。', 'After the soup is heated, the temperature of the soup rises.'),
    [('這鍋湯含有很多溫度。', 'This pot of soup contains a lot of temperature.'),
     ('冷水把溫度傳給雪糕，令雪糕熔化。', 'The cold water gives temperature to the ice-cream and melts it.'),
     ('一大桶溫水的溫度一定比一杯熱水的高，因為水較多。', 'A large bucket of warm water must have a higher temperature than a cup of hot water because it has more water.')],
    r'溫度表示冷熱程度，不是物體「含有」或「傳遞」的東西。@1、@2 把溫度當作能量；@3：溫度與水量無關。',
    r'Temperature indicates hotness; it is not something an object "contains" or "gives". @1 and @2 treat temperature as energy; @3: temperature does not depend on the amount of water.'))

# T10 中：300 K 與 30 °C
Q.append(mc(2,
    r'杯 X 盛有 300 K 的水，杯 Y 盛有 30 °C 的水。下列哪一項正確？',
    r'Cup X contains water at 300 K and cup Y contains water at 30 °C. Which of the following is correct?',
    ('Y 的水較熱。', 'The water in Y is hotter.'),
    [('X 的水較熱。', 'The water in X is hotter.'),
     ('兩杯水的溫度相同。', 'The water in both cups is at the same temperature.'),
     ('兩者用了不同的溫標，不能比較。', 'They use different scales and cannot be compared.')],
    r'30 °C = 30 + 273 = 303 K $>$ 300 K，所以 Y 的水較熱。@1：只比較數字 300 和 30；@3：換成同一溫標便可以比較。',
    r'30 °C = 30 + 273 = 303 K $>$ 300 K, so the water in Y is hotter. @1: only the numbers 300 and 30 are compared; @3: they can be compared after converting to the same scale.'))

# T11 中：開爾文溫度倍數
c1, c2 = 27, 327
Q.append(mc(2,
    r'一些氣體的溫度由 27 °C 升至 327 °C。氣體的開爾文溫度變為原來的多少倍？',
    r'The temperature of some gas rises from 27 °C to 327 °C. By what factor does the Kelvin temperature of the gas increase?',
    '%s' % g(K(c2) / K(c1)), ['%s' % sf(c2 / c1, 3), '%s' % g(c2 - c1), '%s' % g(K(c1) / K(c2))],
    r'$T_1=300$ K，$T_2=600$ K，$\dfrac{600}{300}=2$。@1：直接用攝氏數值相除；@2：計算了溫度差；@3：把比例倒轉。',
    r'$T_1=300$ K and $T_2=600$ K, so $\dfrac{600}{300}=2$. @1: the Celsius values are divided directly; @2: the temperature difference is found; @3: the ratio is inverted.'))

# T12 易
Q.append(mc(1,
    r'在一個冬天的早上，一塊冰的溫度是 250 K。以攝氏溫標表示，這溫度是多少？',
    r'On a winter morning, the temperature of a block of ice is 250 K. What is this temperature on the Celsius scale?',
    '−23 °C', ['23 °C', '523 °C', '−250 °C'],
    r'$\theta=250-273=-23$ °C。@1：漏了負號；@2：誤把 273 加上；@3：以為兩溫標數值相同。',
    r'$\theta=250-273=-23$ °C. @1: the minus sign is lost; @2: 273 wrongly added; @3: the two scales wrongly taken to have the same value.'))

# T13 中：降低 18 K
Q.append(mc(2,
    r'一杯飲品的溫度是 5 °C。把它放進冷凍庫後，溫度下降了 18 K。飲品最後的溫度是多少？',
    r'A drink is at 5 °C. After it is put into a freezer, its temperature falls by 18 K. What is the final temperature of the drink?',
    '−13 °C', ['23 °C', '−255 °C', '260 °C'],
    r'溫度下降 18 K 即下降 18 °C：$5-18=-13$ °C。@1：誤把溫度加上 18；@2：把「18 K」換成 −255 °C 當作溫度；@3：算出 $278-18=260$ K 後誤寫成 °C。',
    r'A fall of 18 K is a fall of 18 °C: $5-18=-13$ °C. @1: 18 is added instead of subtracted; @2: "18 K" is converted to −255 °C as if it were a temperature; @3: $278-18=260$ K is found but written in °C.'))

# T14 易：相同溫度的一對
Q.append(mc(1,
    r'下列哪一對讀數代表相同的溫度？',
    r'Which pair of readings represents the same temperature?',
    ('100 °C 和 373 K', '100 °C and 373 K'),
    [('0 °C 和 0 K', '0 °C and 0 K'), ('0 °C 和 −273 K', '0 °C and −273 K'), ('300 K 和 573 °C', '300 K and 573 °C')],
    r'$T=\theta+273$：100 °C = 373 K。@1：0 °C = 273 K；@2：開爾文溫度不會是負數；@3：300 K = 27 °C。',
    r'$T=\theta+273$: 100 °C = 373 K. @1: 0 °C = 273 K; @2: Kelvin temperatures cannot be negative; @3: 300 K = 27 °C.'))

# T15 中：溫度計為何量到水溫（圖）
Q.append(mc(2,
    r'把一支溫度計放進一杯水中，如圖所示。等待一會兒後，溫度計的讀數便是水的溫度。這是因為',
    r'A thermometer is put into a cup of water as shown. After waiting for a while, the reading of the thermometer gives the temperature of the water. This is because',
    ('溫度計與水達至熱平衡，兩者溫度相同。', 'the thermometer reaches thermal equilibrium with the water, so both are at the same temperature.'),
    [('溫度計把水的熱全部吸走。', 'the thermometer absorbs all the heat from the water.'),
     ('溫度計的液柱長度與水的深度相同。', 'the length of the liquid column equals the depth of the water.'),
     ('溫度計所含的能量與水所含的能量相同。', 'the energy contained in the thermometer equals the energy contained in the water.')],
    r'能量在溫度計與水之間轉移，直至兩者溫度相同（熱平衡），此時溫度計的讀數便等於水溫。@1：溫度計只吸收少量能量；@3：兩者溫度相同，但所含能量不一定相同。',
    r'Energy is transferred between the thermometer and the water until they are at the same temperature (thermal equilibrium); the reading then equals the water temperature. @1: the thermometer absorbs only a little energy; @3: they have the same temperature but not necessarily the same energy.',
    fig_zh=fig_beaker_thermo('zh', 0.5), fig_en=fig_beaker_thermo('en', 0.5)))

# T16 中：0 K 敘述
Q.append(mcs(2,
    r'下列有關 0 K 的敘述，哪些正確？\\(1) 0 K 是理論上最低的溫度。\\(2) 0 K 等於 −273 °C。\\(3) 由 0 K 升至 10 K，溫度上升了 10 °C。',
    r'Which of the following statements about 0 K is/are correct?\\(1) 0 K is the lowest possible temperature in theory.\\(2) 0 K is equal to −273 °C.\\(3) When the temperature rises from 0 K to 10 K, it rises by 10 °C.',
    '123', ['12', '13', '23'],
    r'(1)、(2) 正確。(3) 正確：溫度差在兩溫標的數值相同，上升 10 K 即上升 10 °C。',
    r'(1) and (2) are correct. (3) is correct: a temperature difference has the same value on both scales, so a rise of 10 K is a rise of 10 °C.'))

# T17 易：接近體溫
Q.append(mc(1,
    r'下列哪一個溫度最接近健康成年人的體溫？',
    r"Which of the following temperatures is closest to a healthy adult's body temperature?",
    '310 K', ['37 K', '98 K', '373 K'],
    r'體溫約 37 °C = 37 + 273 = 310 K。@1：沒有換算；@2：98 K 約為 −175 °C；@3：373 K 是水的沸點。',
    r'Body temperature is about 37 °C = 37 + 273 = 310 K. @1: no conversion; @2: 98 K is about −175 °C; @3: 373 K is the boiling point of water.'))

# T18 難：百分率
c1, c2 = 20, 40
pc = (c2 - c1) / K(c1) * 100
Q.append(mc(3,
    r'一杯水的溫度由 20 °C 升至 40 °C。一名學生說：「水的溫度增加了 100\%。」以開爾文溫度計算，水的溫度實際增加了約百分之幾？',
    r'The temperature of a cup of water rises from 20 °C to 40 °C. A student says, "The temperature of the water has increased by 100\%." Based on Kelvin temperatures, by about what percentage has the temperature actually increased?',
    sf(pc, 2) + r'\%', [sf((c2 - c1) / K(c2) * 100, 2) + r'\%', '20\\%', '50\\%'],
    r'$\dfrac{313-293}{293}\times100\%%=%s\%%$。@1：除以最終溫度 313 K；@2：把溫度差 20 當作百分率；@3：用了 $\dfrac{20}{40}$。攝氏溫標的零點不是最低溫度，所以不能用攝氏數值計算倍數或百分率。' % sf(pc, 3),
    r'$\dfrac{313-293}{293}\times100\%%=%s\%%$. @1: divided by the final temperature 313 K; @2: the difference 20 is taken as a percentage; @3: $\dfrac{20}{40}$ is used. The zero of the Celsius scale is not the lowest temperature, so Celsius values cannot be used for ratios or percentages.' % sf(pc, 3)))

# T19 易：沸水
Q.append(mc(1,
    r'在標準大氣壓下，純水的沸點以開爾文溫標表示是多少？',
    r'At standard atmospheric pressure, what is the boiling point of pure water on the Kelvin scale?',
    '373 K', ['100 K', '273 K', '173 K'],
    r'100 °C = 100 + 273 = 373 K。@1：沒有換算；@2：273 K 是冰點；@3：誤把 100 減去 273 再取正值。',
    r'100 °C = 100 + 273 = 373 K. @1: no conversion; @2: 273 K is the ice point; @3: 100 − 273 taken and the sign dropped.'))

# T20 難：K 為 °C 的 3 倍
th = 273 / 2
Q.append(mc(3,
    r'某物體的溫度以開爾文溫標表示的數值，是以攝氏溫標表示的數值的 3 倍。物體的溫度是多少？',
    r'The value of the temperature of an object on the Kelvin scale is 3 times its value on the Celsius scale. What is the temperature of the object?',
    sf(th, 3) + ' °C', [sf(273 / 3, 3) + ' °C', sf(3 * th, 3) + ' °C', sf(273 / 4, 3) + ' °C'],
    r'$\theta+273=3\theta\Rightarrow2\theta=273\Rightarrow\theta=136.5\approx%s$ °C。@1：把 273 除以 3；@2：算出的是開爾文數值 409.5（K）；@3：把方程寫成 $\theta+273=-3\theta$ 後取正值。' % sf(th, 3),
    r'$\theta+273=3\theta\Rightarrow2\theta=273\Rightarrow\theta=136.5\approx%s$ °C. @1: 273 divided by 3; @2: this is the Kelvin value 409.5 (K); @3: from wrongly writing $\theta+273=-3\theta$ and taking the positive value.' % sf(th, 3)))

# T21 難：不可能的冷卻
Q.append(mc(3,
    r'一名學生聲稱把一個 20 °C 的樣本冷卻，令它的溫度下降了 300 K。下列哪一項正確？',
    r'A student claims to have cooled a sample at 20 °C so that its temperature fell by 300 K. Which of the following is correct?',
    ('不可能，因為最終溫度會是 −7 K，低於 0 K。', 'This is impossible because the final temperature would be −7 K, below 0 K.'),
    [('可能，最終溫度是 −280 °C。', 'This is possible; the final temperature is −280 °C.'),
     ('可能，最終溫度是 −7 °C。', 'This is possible; the final temperature is −7 °C.'),
     ('可能，最終溫度是 27 K。', 'This is possible; the final temperature is 27 K.')],
    r'20 °C = 293 K，$293-300=-7$ K（即 −280 °C），低於絕對零度，所以不可能。@1：沒有察覺 −280 °C 低於 −273 °C；@2：把 −7 K 誤寫成 −7 °C；@3：沒有根據。',
    r'20 °C = 293 K and $293-300=-7$ K (i.e. −280 °C), which is below absolute zero, so it is impossible. @1: fails to notice that −280 °C is below −273 °C; @2: −7 K wrongly written as −7 °C; @3: no basis.'))

# T22 中：能量流向（圖）
Q.append(mc(2,
    r'物體 A 和 B 接觸並以隔熱物料包圍，它們的溫度如圖所示。下列哪一項正確？',
    r'Objects A and B are in contact and surrounded by insulating material. Their temperatures are shown in the figure. Which of the following is correct?',
    ('能量由 A 傳到 B。', 'Energy flows from A to B.'),
    [('能量由 B 傳到 A，因為 320 比 50 大。', 'Energy flows from B to A because 320 is larger than 50.'),
     ('沒有能量轉移，因為兩者用不同溫標。', 'No energy flows because the temperatures are on different scales.'),
     ('能量在兩者之間來回流動，淨轉移為零。', 'Energy flows back and forth with zero net transfer.')],
    r'320 K = 320 − 273 = 47 °C，比 A 的 50 °C 低，所以能量由較熱的 A 傳到較冷的 B。@1：只比較數字；@2：換成同一溫標便可比較；@3：只有在兩者溫度相同時淨轉移才是零。',
    r'320 K = 320 − 273 = 47 °C, which is lower than 50 °C, so energy flows from the hotter A to the colder B. @1: only the numbers are compared; @2: convert to the same scale to compare; @3: the net transfer is zero only when the temperatures are equal.',
    fig_zh=fig_two_blocks('zh', '50 °C', '320 K'), fig_en=fig_two_blocks('en', '50 °C', '320 K')))

# T23 中：冷卻溫度差
T1_, c2 = 360, 25
Q.append(mc(2,
    r'一杯咖啡的溫度是 360 K，放在 25 °C 的房間內冷卻，最後與室溫相同。咖啡的溫度下降了多少？',
    r'A cup of coffee at 360 K cools in a room at 25 °C until it reaches room temperature. By how much does the temperature of the coffee fall?',
    '%d °C' % (T1_ - K(c2)), ['%d °C' % (T1_ - c2), '%d °C' % (T1_ - 273), '%d °C' % (T1_ - 273 + c2)],
    r'360 K = 87 °C，下降 $87-25=62$ °C（即 62 K）。@1：直接用 $360-25$，混合了兩種溫標；@2：只把 360 K 換算成 °C；@3：把 87 與 25 相加。',
    r'360 K = 87 °C, so the fall is $87-25=62$ °C (i.e. 62 K). @1: $360-25$ mixes the two scales; @2: only 360 K is converted to °C; @3: 87 and 25 are added.'))

# T24 難：判斷攝氏 / 開爾文倍數敘述
x24 = 47; TX24 = x24 + 273; TY24 = 2 * TX24; y24 = TY24 - 273
assert (TX24, TY24, y24) == (320, 640, 367)
Q.append(mcs(3,
    r'物體 X 的溫度是 %d °C，物體 Y 的溫度是 %d °C。下列哪些敘述正確？\\(1) Y 的開爾文溫度是 X 的 2 倍。\\(2) Y 的攝氏溫度是 X 的 2 倍。\\(3) 兩者的溫度相差 %d K。' % (x24, y24, y24 - x24),
    r'Object X is at %d °C and object Y is at %d °C. Which of the following statements is/are correct?\\(1) The Kelvin temperature of Y is 2 times that of X.\\(2) The Celsius temperature of Y is 2 times that of X.\\(3) The temperature difference between them is %d K.' % (x24, y24, y24 - x24),
    '13', ['1', '12', '123'],
    r'(1) 正確：$T_X=%d$ K，$T_Y=%d$ K，$\dfrac{%d}{%d}=2$。(2) 錯誤：$\dfrac{%d}{%d}\approx%.1f$。(3) 正確：溫度差 $%d-%d=%d$ °C $=%d$ K。' % (TX24, TY24, TY24, TX24, y24, x24, y24 / x24, y24, x24, y24 - x24, y24 - x24),
    r'(1) Correct: $T_X=%d$ K and $T_Y=%d$ K, so $\dfrac{%d}{%d}=2$. (2) Wrong: $\dfrac{%d}{%d}\approx%.1f$. (3) Correct: the difference is $%d-%d=%d$ °C $=%d$ K.' % (TX24, TY24, TY24, TX24, y24, x24, y24 / x24, y24, x24, y24 - x24, y24 - x24)))

# T25 難：開爾文溫度減半
T0 = 400
Q.append(mc(3,
    r'一些氣體的溫度是 400 K。若氣體的開爾文溫度減半，氣體最後的溫度以攝氏溫標表示是多少？',
    r'Some gas is at 400 K. If the Kelvin temperature of the gas is halved, what is the final temperature of the gas on the Celsius scale?',
    '%s °C' % g(T0 / 2 - 273), ['%s °C' % g((T0 - 273) / 2), '%s °C' % g(T0 / 2), '%s °C' % g(-273 / 2)],
    r'$T=\dfrac{400}{2}=200$ K，$\theta=200-273=-73$ °C。@1：先把 400 K 換成 127 °C 再減半；@2：沒有換算成 °C；@3：把 −273 減半。',
    r'$T=\dfrac{400}{2}=200$ K, $\theta=200-273=-73$ °C. @1: 400 K converted to 127 °C first and then halved; @2: not converted to °C; @3: −273 halved.'))

# ---------- SQ（15） ----------
# TS1 易：表格換算
Q.append(sq(1,
    r'下表列出四個溫度，部分以攝氏溫標表示，部分以開爾文溫標表示。',
    r'The table lists four temperatures, some on the Celsius scale and some on the Kelvin scale.',
    [P(3, 3, r'寫出表中 (i)、(ii) 和 (iii) 的數值。', r'Write down the values of (i), (ii) and (iii) in the table.',
       r'(i) $-18+273=255$ K \quad 1\\(ii) $350-273=77$ °C \quad 1\\(iii) $60+273=333$ K \quad 1',
       r'(i) $-18+273=255$ K \quad 1\\(ii) $350-273=77$ °C \quad 1\\(iii) $60+273=333$ K \quad 1', '1+1+1'),
     P(1, 1, r'表中哪一樣東西的溫度最高？', r'Which item in the table has the highest temperature?',
       r'熱湯（350 K = 77 °C） \quad 1A', r'the hot soup (350 K = 77 °C) \quad 1A', '1A')],
    fig_zh=table([('物件', ['冷凍肉', '熱湯', '熱水袋', '室內空氣']), (r'$\theta$ / °C', ['−18', '(ii)', '60', '22']), (r'$T$ / K', ['(i)', '350', '(iii)', '295'])], hw=1.6, cw=1.7),
    fig_en=table([('item', ['frozen meat', 'hot soup', 'hot-water bag', 'room air']), (r'$\theta$ / °C', ['−18', '(ii)', '60', '22']), (r'$T$ / K', ['(i)', '350', '(iii)', '295'])], hw=1.6, cw=2.3)))

# TS2 易：溫度計在燒杯（圖）
Q.append(sq(1,
    r'一名學生用溫度計量度燒杯內的水溫，如圖所示。溫度計的讀數是 45 °C。',
    r'A student measures the temperature of the water in a beaker with a thermometer, as shown. The reading of the thermometer is 45 °C.',
    [P(1, 2, r'溫度表示甚麼？', r'What does temperature indicate?',
       r'物體的冷熱程度 \quad 1A', r'the degree of hotness (how hot or cold) of an object \quad 1A', '1A'),
     P(1, 1, r'以開爾文溫標表示水溫。', r'Express the water temperature on the Kelvin scale.',
       r'$45+273=318$ K \quad 1A', r'$45+273=318$ K \quad 1A', '1A'),
     P(2, 3, r'水被加熱至 352 K。水溫上升了多少？分別以 K 和 °C 表示。', r'The water is heated to 352 K. By how much has the water temperature risen? Give the answer in K and in °C.',
       r'$352-318=34$ K \quad 1A\\上升 34 °C（溫度差數值相同） \quad 1A', r'$352-318=34$ K \quad 1A\\a rise of 34 °C (the same value for a difference) \quad 1A', '1A+1A')],
    fig_zh=fig_beaker_thermo('zh', 0.45), fig_en=fig_beaker_thermo('en', 0.45)))

# TS3 易：泳池與茶杯
def fig_pool(L):
    b = PIC + beaker(0, 0, 4.2, 1.6, 1.2) + thermometer(3.4, 0.35, 2.4, 0.3)
    b += beaker(5.4, 0, 1.0, 1.3, 1.0) + thermometer(5.9, 0.3, 2.4, 0.75)
    b += r'\node[below] at (2.1,-0.05) {%s，28 °C}; \node[below] at (5.9,-0.05) {%s，75 °C};' % (W[L]['pool'], W[L]['cup']) if L == 'zh' else \
        r'\node[below] at (2.1,-0.05) {%s, 28 °C}; \node[below] at (5.9,-0.05) {%s, 75 °C};' % (W[L]['pool'], W[L]['cup'])
    return b + END
Q.append(sq(1,
    r'圖中顯示一個 28 °C 的泳池（示意）和一杯 75 °C 的茶。',
    r'The figure shows a swimming pool at 28 °C (schematic) and a cup of tea at 75 °C.',
    [P(1, 1, r'哪一樣較熱？', r'Which one is hotter?', r'茶 \quad 1A', r'the tea \quad 1A', '1A'),
     P(2, 3, r'一名學生說：「泳池的水多得多，所以泳池的溫度較高。」解釋為何這說法錯誤。',
       r'A student says, "The pool has much more water, so its temperature is higher." Explain why this statement is wrong.',
       r'溫度只表示冷熱程度，與物體的大小或水量無關 \quad 1\\泳池含有的內能可以較多，但溫度（28 °C）比茶（75 °C）低 \quad 1',
       r'Temperature only indicates hotness and does not depend on the size or amount of water \quad 1\\The pool may contain more internal energy, but its temperature (28 °C) is lower than that of the tea (75 °C) \quad 1', '1+1'),
     P(1, 1, r'把茶的溫度以開爾文溫標表示。', r'Express the temperature of the tea on the Kelvin scale.', r'$75+273=348$ K \quad 1A', r'$75+273=348$ K \quad 1A', '1A')],
    fig_zh=fig_pool('zh'), fig_en=fig_pool('en')))

# TS4 易：熱平衡
Q.append(sq(1,
    r'把一塊 80 °C 的銅塊放進隔熱杯內 15 °C 的水中，並蓋上杯蓋。',
    r'A copper block at 80 °C is put into water at 15 °C in an insulated cup, and the lid is closed.',
    [P(1, 1, r'能量會向哪個方向轉移？', r'In which direction is energy transferred?', r'由銅塊傳到水 \quad 1A', r'from the copper block to the water \quad 1A', '1A'),
     P(1, 2, r'能量轉移在甚麼時候停止？', r'When does the energy transfer stop?', r'當銅塊和水的溫度相同（達至熱平衡）時 \quad 1A',
       r'when the block and the water reach the same temperature (thermal equilibrium) \quad 1A', '1A'),
     P(1, 2, r'一名學生量得最後水溫是 22 °C。銅塊最後的溫度是多少？以開爾文溫標表示。',
       r'A student finds that the final water temperature is 22 °C. What is the final temperature of the block on the Kelvin scale?',
       r'與水相同：$22+273=295$ K \quad 1A', r'the same as the water: $22+273=295$ K \quad 1A', '1A')]))

# TS5 中：城市溫度表
cities = [('A', 31, 24), ('B', 12, -3), ('C', 38, 19)]
rng = {c: hi - lo for c, hi, lo in cities}
cmax = max(rng, key=rng.get)
Q.append(sq(2,
    r'下表列出某一天三個城市的最高和最低氣溫。',
    r'The table shows the highest and lowest air temperatures of three cities on a certain day.',
    [P(1, 1, r'把城市 B 的最低氣溫以開爾文溫標表示。', r'Express the lowest temperature of city B on the Kelvin scale.',
       r'$-3+273=270$ K \quad 1A', r'$-3+273=270$ K \quad 1A', '1A'),
     P(2, 2, r'哪一個城市當天的溫度變化最大？以開爾文表示這個溫度變化。', r'Which city has the largest temperature change on that day? Express this change in kelvins.',
       r'城市 %s \quad 1A\\$38-19=%d$ K \quad 1A' % (cmax, rng[cmax]), r'city %s \quad 1A\\$38-19=%d$ K \quad 1A' % (cmax, rng[cmax]), '1A+1A'),
     P(2, 3, r'解釋為何溫度變化以 °C 或 K 表示時數值相同。', r'Explain why a temperature change has the same value in °C and in K.',
       r'$T=\theta+273$，兩溫標只是零點不同 \quad 1\\兩溫標每一度的大小相同，相減時 273 互相抵消 \quad 1',
       r'$T=\theta+273$: the two scales differ only in their zero points \quad 1\\One degree has the same size on both scales, so the 273 cancels on subtraction \quad 1', '1+1')],
    fig_zh=table([('城市', ['A', 'B', 'C']), ('最高氣溫 / °C', ['31', '12', '38']), ('最低氣溫 / °C', ['24', '−3', '19'])], hw=3.2),
    fig_en=table([('city', ['A', 'B', 'C']), ('highest / °C', ['31', '12', '38']), ('lowest / °C', ['24', '−3', '19'])], hw=3.0)))
assert rng[cmax] == 19 and cmax == 'C'

# TS6 中：液態氣體
Q.append(sq(2,
    r'下表列出氦、氮和氧在標準大氣壓下的沸點，以及氮和氧的熔點。',
    r'The table shows the boiling points of helium, nitrogen and oxygen at standard atmospheric pressure, and the melting points of nitrogen and oxygen.',
    [P(2, 2, r'把氮和氧的沸點以攝氏溫標表示。', r'Express the boiling points of nitrogen and oxygen on the Celsius scale.',
       r'氮：$77-273=-196$ °C \quad 1A\\氧：$90-273=-183$ °C \quad 1A', r'nitrogen: $77-273=-196$ °C \quad 1A\\oxygen: $90-273=-183$ °C \quad 1A', '1A+1A'),
     P(1, 1, r'哪一種物質的沸點最低？', r'Which substance has the lowest boiling point?', r'氦 \quad 1A', r'helium \quad 1A', '1A'),
     P(2, 3, r'一個容器內的溫度保持在 −190 °C。在這溫度下，三種物質之中哪一種是液體？試加以說明。',
       r'The temperature inside a container is kept at −190 °C. Which of the three substances is a liquid at this temperature? Explain.',
       r'$-190$ °C $=83$ K \quad 1\\83 K 高於氧的熔點（54 K）但低於它的沸點（90 K），所以氧是液體；氦和氮已沸騰成氣體 \quad 1',
       r'$-190$ °C $=83$ K \quad 1\\83 K is above the melting point (54 K) but below the boiling point (90 K) of oxygen, so oxygen is a liquid; helium and nitrogen are gases \quad 1', '1+1')],
    fig_zh=table([('物質', ['氦', '氮', '氧']), ('熔點 / K', ['—', '63', '54']), ('沸點 / K', ['4.2', '77', '90'])], hw=2.4),
    fig_en=table([('substance', ['helium', 'nitrogen', 'oxygen']), ('melting point / K', ['—', '63', '54']), ('boiling point / K', ['4.2', '77', '90'])], hw=3.2, cw=1.7)))

# TS7 中：觸覺不可靠
Q.append(sq(2,
    r'一間浴室放置了一整晚，地上一部分鋪了瓷磚，另一部分鋪了地毯。早上，一名學生赤腳踏在兩者上，覺得瓷磚比地毯冷得多。',
    r'A bathroom has been left overnight. Part of its floor is covered with tiles and part with a carpet. In the morning, a student walks barefoot on both and feels that the tiles are much colder than the carpet.',
    [P(1, 2, r'瓷磚和地毯的溫度有何關係？', r'How are the temperatures of the tiles and the carpet related?',
       r'相同（都與室內空氣達至熱平衡） \quad 1A', r'the same (both are in thermal equilibrium with the room air) \quad 1A', '1A'),
     P(2, 3, r'解釋為何瓷磚摸起來較冷。', r'Explain why the tiles feel colder.',
       r'瓷磚是較好的熱導體 \quad 1\\能量較快由腳傳到瓷磚，所以感覺較冷 \quad 1',
       r'Tiles are better conductors of heat \quad 1\\Energy is transferred from the feet to the tiles more quickly, so they feel colder \quad 1', '1+1'),
     P(1, 2, r'建議一個可靠的方法比較兩者的溫度。', r'Suggest a reliable way to compare their temperatures.',
       r'用（同一支）溫度計分別量度兩者的溫度 \quad 1A', r'measure the temperature of each with (the same) thermometer \quad 1A', '1A')]))

# TS8 中：茶冷卻線圖
f_tea = lambda t: 25 + 60 * 0.5 ** (t / 10)
gtea = graph(60, 10, 100, 20, r'$t$ / min', r'$\theta$ / °C', [([(t, f_tea(t)) for t in range(0, 61)], 'thick')])
Q.append(sq(2,
    r'一杯熱茶放在房間內冷卻。下圖顯示茶的溫度 $\theta$ 怎樣隨時間 $t$ 改變。',
    r'A cup of hot tea is left to cool in a room. The graph shows how the temperature $\theta$ of the tea varies with time $t$.',
    [P(1, 1, r'以開爾文溫標表示茶最初的溫度。', r'Express the initial temperature of the tea on the Kelvin scale.',
       r'$85+273=358$ K \quad 1A', r'$85+273=358$ K \quad 1A', '1A'),
     P(2, 2, r'求首 10 分鐘內茶的溫度下降了多少開爾文。', r'Find the fall in temperature of the tea, in kelvins, during the first 10 minutes.',
       r'$t=10$ min 時 $\theta=55$ °C \quad 1M\\下降 $85-55=30$ K \quad 1A', r'At $t=10$ min, $\theta=55$ °C \quad 1M\\Fall $=85-55=30$ K \quad 1A', '1M+1A'),
     P(2, 3, r'估計室溫，並解釋你的答案。', r'Estimate the room temperature and explain your answer.',
       r'約 25 °C \quad 1A\\茶最終與房間的空氣達至熱平衡，溫度不再下降，曲線趨向室溫 \quad 1',
       r'about 25 °C \quad 1A\\The tea finally reaches thermal equilibrium with the room air, so its temperature stops falling and the curve levels off at room temperature \quad 1', '1A+1')],
    fig=gtea))
assert abs(f_tea(0) - 85) < 1e-9 and abs(f_tea(10) - 55) < 1e-9

# TS9 中：絕對零度及倍數
c1, c2 = 10, 20
Q.append(sq(2,
    r'一名學生說：「把水由 10 °C 加熱至 20 °C，水的溫度便加倍了。」',
    r'A student says, "When water is heated from 10 °C to 20 °C, its temperature is doubled."',
    [P(1, 1, r'寫出以攝氏溫標表示的絕對零度。', r'Write down absolute zero on the Celsius scale.', r'−273 °C \quad 1A', r'−273 °C \quad 1A', '1A'),
     P(2, 2, r'把兩個溫度以開爾文溫標表示，並求後者與前者之比。', r'Express the two temperatures on the Kelvin scale and find the ratio of the latter to the former.',
       r'283 K 和 293 K \quad 1A\\$\dfrac{293}{283}=%s$ \quad 1A' % sf(K(c2) / K(c1), 3),
       r'283 K and 293 K \quad 1A\\$\dfrac{293}{283}=%s$ \quad 1A' % sf(K(c2) / K(c1), 3), '1A+1A'),
     P(1, 2, r'由此評論該學生的說法。', r"Hence comment on the student's statement.",
       r'錯誤；攝氏溫標的零點不是最低溫度，開爾文溫度只增加了約 3.5\%，並沒有加倍 \quad 1',
       r'It is wrong; the zero of the Celsius scale is not the lowest temperature. The Kelvin temperature increases by only about 3.5\%, not doubled \quad 1', '1')]))

# TS10 中：加熱數據表
tt = [0, 2, 4, 6, 8, 10]
th_ = [25, 40, 55, 70, 85, 100]
Q.append(sq(2,
    r'把一燒杯水放在電熱板上加熱，下表記錄水溫 $\theta$ 隨時間 $t$ 的變化。實驗在標準大氣壓下進行。',
    r'A beaker of water is heated on a hot plate. The table records the water temperature $\theta$ at different times $t$. The experiment is done at standard atmospheric pressure.',
    [P(1, 1, r'以開爾文溫標表示 $t=10$ min 時的水溫。', r'Express the water temperature at $t=10$ min on the Kelvin scale.',
       r'$100+273=373$ K \quad 1A', r'$100+273=373$ K \quad 1A', '1A'),
     P(2, 2, r'求首 10 分鐘內水溫平均每分鐘上升多少開爾文。', r'Find the average rise in water temperature per minute, in kelvins, during the first 10 minutes.',
       r'$\dfrac{100-25}{10}$ \quad 1M\\$=7.5$ K min$^{-1}$ \quad 1A', r'$\dfrac{100-25}{10}$ \quad 1M\\$=7.5$ K min$^{-1}$ \quad 1A', '1M+1A'),
     P(1, 2, r'預測繼續加熱 3 分鐘後溫度計的讀數，並說明原因。', r'Predict the thermometer reading after heating for 3 more minutes and give a reason.',
       r'100 °C（373 K）；水在沸騰，溫度保持在沸點不變 \quad 1', r'100 °C (373 K); the water is boiling and its temperature stays at the boiling point \quad 1', '1')],
    fig=table([(r'$t$ / min', [str(x) for x in tt]), (r'$\theta$ / °C', [str(x) for x in th_])], hw=1.6, cw=1.1)))

# TS11 中：發燒
c1, c2 = 36.8, 39.3
Q.append(sq(2,
    r'一名病人早上的體溫是 36.8 °C，晚上升至 39.3 °C。醫生用體溫計量度病人的體溫，每次都把體溫計放在病人口中約三分鐘才讀數。',
    r"A patient's body temperature is 36.8 °C in the morning and rises to 39.3 °C at night. The doctor uses a clinical thermometer and each time keeps it in the patient's mouth for about three minutes before reading it.",
    [P(1, 1, r'體溫上升了多少開爾文？', r'By how many kelvins has the body temperature risen?', r'$39.3-36.8=2.5$ K \quad 1A', r'$39.3-36.8=2.5$ K \quad 1A', '1A'),
     P(1, 1, r'以開爾文溫標表示晚上的體溫。', r'Express the body temperature at night on the Kelvin scale.', r'$39.3+273=312.3$ K \quad 1A', r'$39.3+273=312.3$ K \quad 1A', '1A'),
     P(2, 3, r'解釋為何要把體溫計放在口中約三分鐘才讀數。', r"Explain why the thermometer is kept in the mouth for about three minutes before it is read.",
       r'能量需要時間由口腔傳到體溫計 \quad 1\\體溫計要與口腔達至熱平衡（溫度相同），讀數才代表體溫 \quad 1',
       r'Energy takes time to be transferred from the mouth to the thermometer \quad 1\\The thermometer must reach thermal equilibrium (the same temperature) with the mouth before its reading gives the body temperature \quad 1', '1+1')]))
assert abs(c2 - c1 - 2.5) < 1e-9

# TS12 中：冷凍食物
c0, Tf = 25, 255
Q.append(sq(2,
    r'把一盒 25 °C 的食物放進冷凍庫，食物最後的溫度是 255 K。',
    r'A box of food at 25 °C is put into a freezer. The final temperature of the food is 255 K.',
    [P(1, 1, r'以攝氏溫標表示食物最後的溫度。', r'Express the final temperature of the food on the Celsius scale.', r'$255-273=-18$ °C \quad 1A', r'$255-273=-18$ °C \quad 1A', '1A'),
     P(1, 1, r'食物的溫度下降了多少？以開爾文表示。', r'By how much does the temperature of the food fall? Give the answer in kelvins.', r'$25-(-18)=43$ K \quad 1A', r'$25-(-18)=43$ K \quad 1A', '1A'),
     P(2, 3, r'另一名學生寫：「溫度下降 $=255-25=230$ K。」指出這計算的錯誤。', r'Another student writes, "Fall in temperature $=255-25=230$ K." Point out the mistake in this calculation.',
       r'255 以開爾文表示，25 以攝氏表示，不能直接相減 \quad 1\\應先把兩者換成同一溫標（25 °C = 298 K，$298-255=43$ K） \quad 1',
       r'255 is in kelvins and 25 is in °C, so they cannot be subtracted directly \quad 1\\Both should first be on the same scale (25 °C = 298 K, $298-255=43$ K) \quad 1', '1+1')]))

# TS13 難：方程
# θY + 273 = 1.5(θX + 273), θY = 3θX
tx = 273 * 0.5 / 1.5
ty = 3 * tx
Q.append(sq(3,
    r'物體 X 和 Y 的溫度都高於 0 °C。Y 的開爾文溫度是 X 的 1.5 倍，而 Y 的攝氏溫度是 X 的 3 倍。設 X 的溫度為 $\theta_X$（°C）。',
    r'Objects X and Y are both above 0 °C. The Kelvin temperature of Y is 1.5 times that of X, and the Celsius temperature of Y is 3 times that of X. Let the temperature of X be $\theta_X$ (in °C).',
    [P(1, 2, r'以 $\theta_X$ 寫出一條方程。', r'Write down an equation in $\theta_X$.',
       r'$3\theta_X+273=1.5(\theta_X+273)$ \quad 1M', r'$3\theta_X+273=1.5(\theta_X+273)$ \quad 1M', '1M'),
     P(2, 3, r'求 X 和 Y 的攝氏溫度。', r'Find the Celsius temperatures of X and Y.',
       r'$1.5\theta_X=136.5$，$\theta_X=%s$ °C \quad 1A\\$\theta_Y=%s$ °C \quad 1A' % (g(tx), g(ty)),
       r'$1.5\theta_X=136.5$, $\theta_X=%s$ °C \quad 1A\\$\theta_Y=%s$ °C \quad 1A' % (g(tx), g(ty)), '1A+1A'),
     P(1, 1, r'以開爾文溫標表示 Y 的溫度，並驗證它是 X 的 1.5 倍。', r'Express the temperature of Y on the Kelvin scale and verify that it is 1.5 times that of X.',
       r'$T_Y=%s$ K，$T_X=%s$ K，$\dfrac{%s}{%s}=1.5$ \quad 1A' % (g(K(ty)), g(K(tx)), g(K(ty)), g(K(tx))),
       r'$T_Y=%s$ K, $T_X=%s$ K, $\dfrac{%s}{%s}=1.5$ \quad 1A' % (g(K(ty)), g(K(tx)), g(K(ty)), g(K(tx))), '1A')]))
assert abs(tx - 91) < 1e-9 and abs(K(ty) / K(tx) - 1.5) < 1e-12

# TS14 難：平均溫度
Q.append(sq(3,
    r'把質量相同的兩份水混合：一份是 20 °C，另一份是 353 K。假設沒有能量散失到四周，混合後的溫度是兩者溫度的平均值。',
    r'Two equal masses of water are mixed: one at 20 °C and the other at 353 K. Assume that no energy is lost to the surroundings and the final temperature is the average of the two temperatures.',
    [P(1, 1, r'以攝氏溫標表示 353 K。', r'Express 353 K on the Celsius scale.', r'$353-273=80$ °C \quad 1A', r'$353-273=80$ °C \quad 1A', '1A'),
     P(2, 2, r'求混合後的溫度，分別以 °C 和 K 表示。', r'Find the final temperature in °C and in K.',
       r'$\dfrac{20+80}{2}=50$ °C \quad 1A\\$50+273=323$ K \quad 1A', r'$\dfrac{20+80}{2}=50$ °C \quad 1A\\$50+273=323$ K \quad 1A', '1A+1A'),
     P(2, 3, r'一名學生計算 $\dfrac{20+353}{2}=186.5$，得出混合後的溫度是 186.5 °C。指出他的錯誤，並說明他的答案為何明顯不合理。',
       r'A student calculates $\dfrac{20+353}{2}=186.5$ and concludes that the final temperature is 186.5 °C. Point out his mistake and explain why his answer is clearly unreasonable.',
       r'他把 °C 和 K 的數值直接相加，沒有先換成同一溫標 \quad 1\\混合後的溫度應介乎兩份水的溫度（20 °C 至 80 °C）之間，186.5 °C 比兩者都高 \quad 1',
       r'He adds a value in °C to a value in K without converting to the same scale \quad 1\\The final temperature must lie between the two initial temperatures (20 °C to 80 °C), but 186.5 °C is higher than both \quad 1', '1+1')]))

# TS15 難：雙溫標溫度計（圖）
def fig_dual(L):
    b = PIC
    # 橫放溫度計
    b += r'\draw[line width=0.6pt] (0.3,0.08) -- (7.2,0.08) arc[start angle=90,end angle=-90,radius=0.08] -- (0.3,-0.08);'
    b += r'\draw[line width=0.6pt] (0.3,0.08) arc[start angle=30,end angle=330,radius=0.16];'
    b += r'\fill (0.17,0) circle (0.12); \fill (0.17,-0.028) rectangle (3.6,0.028);'
    x0, x1 = 1.5, 6.5
    for x, lc, lk in ((x0, '0', '273'), (x1, '100', '373')):
        b += r'\draw (%.2f,0.08) -- (%.2f,0.4) node[above] {%s °C}; \draw (%.2f,-0.08) -- (%.2f,-0.4) node[below] {%s K};' % (x, x, lc, x, x, lk)
    b += r'\draw[gray] (1.5,0.9) -- (1.5,1.25) (6.5,0.9) -- (6.5,1.25);'
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (1.5,1.15) -- (6.5,1.15) node[midway,above] {15.0 cm};'
    return b + END
d0 = 15.0
per = d0 / 100
Q.append(sq(3,
    r'一支溫度計的毛細管管徑均勻，上面同時刻有攝氏刻度和開爾文刻度，如圖所示（不按比例）。0 °C 刻度與 100 °C 刻度相距 15.0 cm。',
    r'A thermometer with a uniform capillary tube is marked with both a Celsius scale and a Kelvin scale, as shown (not to scale). The 0 °C mark and the 100 °C mark are 15.0 cm apart.',
    [P(1, 2, r'解釋為何開爾文刻度上 273 K 與 373 K 的記號與兩個攝氏記號對齊。', r'Explain why the 273 K and 373 K marks are in line with the two Celsius marks.',
       r'0 °C = 273 K，100 °C = 373 K，它們是相同的溫度 \quad 1', r'0 °C = 273 K and 100 °C = 373 K; they are the same temperatures \quad 1', '1'),
     P(2, 2, r'求開爾文刻度上 250 K 與 300 K 兩個記號之間的距離。', r'Find the distance between the 250 K and 300 K marks on the Kelvin scale.',
       r'每 1 K 相距 $\dfrac{15.0}{100}=0.15$ cm \quad 1M\\$50\times0.15=%s$ cm \quad 1A' % sf(50 * per, 2),
       r'Each 1 K is $\dfrac{15.0}{100}=0.15$ cm \quad 1M\\$50\times0.15=%s$ cm \quad 1A' % sf(50 * per, 2), '1M+1A'),
     P(2, 3, r'若要在這溫度計上刻上 0 K 的記號，記號應在 0 °C 記號以下多遠？由此解釋為何實際上不會這樣做。',
       r'If a 0 K mark were to be made on this thermometer, how far from the 0 °C mark would it be? Hence explain why this is not done in practice.',
       r'$273\times0.15=%s$ cm（在 0 °C 記號的較冷一邊） \quad 1A\\溫度計會太長，而且液體早已凝固，不能量度這麼低的溫度 \quad 1' % sf(273 * per, 3),
       r'$273\times0.15=%s$ cm (on the colder side of the 0 °C mark) \quad 1A\\The thermometer would be far too long, and the liquid would have frozen long before reaching such low temperatures \quad 1' % sf(273 * per, 3), '1A+1')],
    fig=fig_dual('zh')))

# ---------- S（10） ----------
Q.append(s(1, 2, 2,
    r'把 −40 °C 和 500 K 分別換成開爾文溫標和攝氏溫標。',
    r'Convert −40 °C to the Kelvin scale and 500 K to the Celsius scale.',
    r'$-40+273=233$ K \quad 1A\\$500-273=227$ °C \quad 1A', r'$-40+273=233$ K \quad 1A\\$500-273=227$ °C \quad 1A'))

Q.append(s(1, 2, 2,
    r'焗爐的溫度由 180 °C 升至 220 °C。求溫度上升了多少開爾文，以及焗爐最後的開爾文溫度。',
    r'The temperature of an oven rises from 180 °C to 220 °C. Find the rise in temperature in kelvins and the final Kelvin temperature of the oven.',
    r'上升 $220-180=40$ K \quad 1A\\$220+273=493$ K \quad 1A', r'Rise $=220-180=40$ K \quad 1A\\$220+273=493$ K \quad 1A'))

Tfil, Tsun = 2800, 5800
Q.append(s(1, 2, 2,
    r'一盞鎢絲燈泡（如圖）亮着時，燈絲的溫度約為 2800 K；太陽表面的溫度約為 5800 K。以攝氏溫標表示燈絲的溫度，並求兩者的溫度相差多少攝氏度。',
    r'When a filament lamp (see the figure) is lit, the temperature of its filament is about 2800 K. The temperature of the surface of the Sun is about 5800 K. Express the filament temperature on the Celsius scale and find the difference between the two temperatures in degrees Celsius.',
    r'$2800-273=2527$ °C \quad 1A\\相差 $5800-2800=3000$ °C \quad 1A', r'$2800-273=2527$ °C \quad 1A\\Difference $=5800-2800=3000$ °C \quad 1A',
    fig=PIC + bulb(0, 0, 1.3, rays=True) + END))

Q.append(s(2, 2, 3,
    r'一鍋水的溫度由 368 K 冷卻至 21 °C。水的溫度下降了多少攝氏度？',
    r'A pot of water cools from 368 K to 21 °C. By how many degrees Celsius does its temperature fall?',
    r'$368-273=95$ °C \quad 1M\\$95-21=74$ °C \quad 1A', r'$368-273=95$ °C \quad 1M\\$95-21=74$ °C \quad 1A'))

c0 = 27
T1v = K(c0) * 1.2
Q.append(s(2, 2, 3,
    r'一些氣體的溫度原本是 27 °C。加熱後，它的開爾文溫度增加了 20\%。求氣體最後的攝氏溫度。',
    r'Some gas is initially at 27 °C. After heating, its Kelvin temperature increases by 20\%. Find the final Celsius temperature of the gas.',
    r'$T=1.2\times300=%s$ K \quad 1M\\$\theta=%s-273=%s$ °C \quad 1A' % (g(T1v), g(T1v), g(T1v - 273)),
    r'$T=1.2\times300=%s$ K \quad 1M\\$\theta=%s-273=%s$ °C \quad 1A' % (g(T1v), g(T1v), g(T1v - 273))))
assert abs(T1v - 360) < 1e-9

lo, hi = -89.2, 56.7
Q.append(s(2, 2, 3,
    r'地球上曾錄得的最低氣溫約為 −89.2 °C，最高氣溫約為 56.7 °C。以開爾文溫標表示最低氣溫，並求兩者相差多少開爾文。',
    r'The lowest air temperature ever recorded on Earth is about −89.2 °C and the highest is about 56.7 °C. Express the lowest temperature on the Kelvin scale and find the difference between them in kelvins.',
    r'$-89.2+273=%s$ K \quad 1A\\相差 $56.7-(-89.2)=%s$ K \quad 1A' % (sf(lo + 273, 4), sf(hi - lo, 4)),
    r'$-89.2+273=%s$ K \quad 1A\\Difference $=56.7-(-89.2)=%s$ K \quad 1A' % (sf(lo + 273, 4), sf(hi - lo, 4))))

mp, bp = 234, 630
Q.append(s(2, 2, 3,
    r'水銀的熔點是 234 K，沸點是 630 K。把兩者換成攝氏溫標，並求水銀保持液態的溫度範圍有多少攝氏度。',
    r'The melting point of mercury is 234 K and its boiling point is 630 K. Convert them to the Celsius scale and find the size of the temperature range, in degrees Celsius, over which mercury is a liquid.',
    r'熔點 $-39$ °C，沸點 $357$ °C \quad 1A\\範圍 $=357-(-39)=396$ °C \quad 1A', r'Melting point $-39$ °C, boiling point $357$ °C \quad 1A\\Range $=357-(-39)=396$ °C \quad 1A'))
assert mp - 273 == -39 and bp - 273 == 357

c0, rate, tm = 60, 0.40, 25
cf = c0 - rate * tm
Q.append(s(2, 2, 3,
    r'一杯液體的溫度是 60 °C，之後每分鐘下降 0.40 K。求 25 分鐘後液體的開爾文溫度。',
    r'A cup of liquid is at 60 °C and its temperature then falls by 0.40 K every minute. Find the Kelvin temperature of the liquid after 25 minutes.',
    r'下降 $0.40\times25=10$ K，$\theta=60-10=50$ °C \quad 1M\\$T=50+273=%s$ K \quad 1A' % g(K(cf)),
    r'Fall $=0.40\times25=10$ K, $\theta=60-10=50$ °C \quad 1M\\$T=50+273=%s$ K \quad 1A' % g(K(cf))))

th5 = 273 / 4
Q.append(s(3, 3, 4,
    r'某物體的溫度以開爾文溫標表示的數值，是以攝氏溫標表示的數值的 5 倍。求物體的攝氏溫度和開爾文溫度。',
    r'The value of the temperature of an object on the Kelvin scale is 5 times its value on the Celsius scale. Find its Celsius and Kelvin temperatures.',
    r'$\theta+273=5\theta$ \quad 1M\\$\theta=\dfrac{273}{4}=%s$ °C \quad 1A\\$T=5\times%s=%s$ K \quad 1A' % (sf(th5, 3), g(th5), sf(5 * th5, 3)),
    r'$\theta+273=5\theta$ \quad 1M\\$\theta=\dfrac{273}{4}=%s$ °C \quad 1A\\$T=5\times%s=%s$ K \quad 1A' % (sf(th5, 3), g(th5), sf(5 * th5, 3))))

cx = 77
Ty = 0.8 * K(cx)
Q.append(s(3, 3, 4,
    r'氣體 X 的溫度是 77 °C。氣體 Y 的開爾文溫度是 X 的 0.8 倍。求 Y 的攝氏溫度，並求 X 和 Y 的溫度相差多少攝氏度。',
    r'Gas X is at 77 °C. The Kelvin temperature of gas Y is 0.8 times that of X. Find the Celsius temperature of Y and the difference between the temperatures of X and Y in degrees Celsius.',
    r'$T_X=350$ K，$T_Y=0.8\times350=%s$ K \quad 1M\\$\theta_Y=%s-273=%s$ °C \quad 1A\\相差 $77-%s=%s$ °C \quad 1A' % (g(Ty), g(Ty), g(Ty - 273), g(Ty - 273), g(cx - (Ty - 273))),
    r'$T_X=350$ K, $T_Y=0.8\times350=%s$ K \quad 1M\\$\theta_Y=%s-273=%s$ °C \quad 1A\\Difference $=77-%s=%s$ °C \quad 1A' % (g(Ty), g(Ty), g(Ty - 273), g(Ty - 273), g(cx - (Ty - 273)))))
assert abs(Ty - 280) < 1e-9

# =====================================================================
# 課題 prop：測溫性質
# =====================================================================
T = 'prop'

# ---------- MC（25） ----------
# P1 易
Q.append(mc(1,
    r'下列哪一種溫度計利用電動勢作為測溫性質？',
    r'Which of the following thermometers uses an e.m.f. as its thermometric property?',
    ('熱電偶溫度計', 'thermocouple thermometer'),
    [('玻璃液體溫度計', 'liquid-in-glass thermometer'), ('電阻溫度計', 'resistance thermometer'), ('定容氣體溫度計', 'constant-volume gas thermometer')],
    r'熱電偶兩個接點的溫度不同時會產生電動勢，電動勢隨溫度差改變。@1 用液柱長度；@2 用電阻；@3 用氣體壓強。',
    r'A thermocouple produces an e.m.f. when its two junctions are at different temperatures. @1 uses the length of the liquid column; @2 uses resistance; @3 uses gas pressure.'))

# P2 易
Q.append(mc(1,
    r'鉑電阻溫度計的測溫性質是甚麼？',
    r'What is the thermometric property of a platinum resistance thermometer?',
    ('鉑線的電阻', 'the resistance of the platinum wire'),
    [('鉑線的長度', 'the length of the platinum wire'), ('鉑線的質量', 'the mass of the platinum wire'), ('通過鉑線的電荷量', 'the amount of charge passing through the platinum wire')],
    r'鉑線的電阻隨溫度上升而穩定地增加，由電阻表讀出。@1：長度只有極微小的改變，不是所用的物理量；@2：質量不隨溫度改變；@3：電荷量取決於通電時間，與溫度無直接關係。',
    r'The resistance of platinum increases steadily with temperature and is read by an ohmmeter. @1: the length changes only very slightly and is not what is measured; @2: mass does not change with temperature; @3: the amount of charge depends on the time of current flow.'))

# P3 易
Q.append(mc(1,
    r'玻璃液體溫度計的測溫性質是甚麼？',
    r'What is the thermometric property of a liquid-in-glass thermometer?',
    ('毛細管內液柱的長度', 'the length of the liquid column in the capillary tube'),
    [('液體的質量', 'the mass of the liquid'), ('液體的顏色', 'the colour of the liquid'), ('玻璃泡的厚度', 'the thickness of the glass bulb')],
    r'溫度上升時液體膨脹，毛細管內液柱變長。@1：質量不變；@2：液體只是染色以便觀察；@3：玻璃泡厚度只影響反應快慢。',
    r'When temperature rises, the liquid expands and the column in the capillary becomes longer. @1: the mass does not change; @2: the liquid is only dyed to make it visible; @3: the thickness of the bulb affects only the response time.'))

# P4 中：四個感應器（圖）
def fig_sensors(L):
    curves = [([(0, 0.6), (100, 4.6)], 'thick'), ([(0, 2.4), (100, 2.4)], 'thick'),
              ([(t, 1.5 + 2.5 * math.sin(math.pi * t / 100)) for t in range(0, 101, 4)], 'thick'), ([(0, 0.2), (100, 0.35)], 'thick')]
    lab = [(100, 4.6, 'P', 'right'), (100, 2.4, 'Q', 'right'), (100, 1.5, 'R', 'right'), (100, 0.35, 'S', 'right')]
    return graph(100, 20, 5, 1, r'$\theta$ / °C', r'%s / V' % ('輸出電壓' if L == 'zh' else 'output voltage'), curves, u=0.9, labels=lab, grid=False)
Q.append(mc(2,
    r'四個溫度感應器 P、Q、R 和 S 的輸出電壓隨溫度 $\theta$ 的變化如圖所示。哪一個感應器的輸出電壓最適合用來量度 0 °C 至 100 °C 的溫度？',
    r'The graph shows how the output voltages of four temperature sensors P, Q, R and S vary with temperature $\theta$. The output voltage of which sensor is the most suitable for measuring temperatures from 0 °C to 100 °C?',
    'P', ['Q', 'R', 'S'],
    r'P 的輸出電壓隨溫度連續、單調而明顯地改變。Q 不隨溫度改變；R 先升後降，同一讀數對應兩個溫度；S 的改變太小，難以準確量度。',
    r"P's output changes continuously, steadily in one direction and appreciably with temperature. Q does not change; R rises then falls, so one reading corresponds to two temperatures; S changes too little to be measured accurately.",
    fig_zh=fig_sensors('zh'), fig_en=fig_sensors('en')))

# P5 易：電阻溫度計優點
Q.append(mc(1,
    r'與玻璃液體溫度計比較，電阻溫度計的一個優點是甚麼？',
    r'What is an advantage of a resistance thermometer over a liquid-in-glass thermometer?',
    ('它的讀數可以經導線在遠處讀出。', 'Its reading can be taken at a distance through connecting wires.'),
    [('它不需要任何電錶。', 'It does not need any meter.'), ('它的讀數不需要定標。', 'Its readings need no calibration.'),
     ('它的電阻不隨溫度改變。', 'Its resistance does not change with temperature.')],
    r'電阻溫度計用導線接到電阻表，可以在遠處讀數。@1：要用電阻表；@2：所有溫度計都要定標；@3：若電阻不變便不能量度溫度。',
    r'A resistance thermometer is connected to an ohmmeter by wires, so it can be read at a distance. @1: an ohmmeter is needed; @2: every thermometer must be calibrated; @3: if the resistance did not change it could not measure temperature.'))

# P6 中：焊鐵
Q.append(mc(2,
    r'一名技術員要量度焊鐵尖端（約 350 °C，面積只有數平方毫米）的溫度。下列哪一種溫度計最合適？',
    r'A technician wants to measure the temperature of the tip of a soldering iron (about 350 °C, with an area of only a few square millimetres). Which of the following thermometers is the most suitable?',
    ('接點細小的熱電偶溫度計', 'a thermocouple thermometer with a small junction'),
    [('酒精溫度計', 'an alcohol thermometer'), ('體溫計', 'a clinical thermometer'), ('定容氣體溫度計', 'a constant-volume gas thermometer')],
    r'熱電偶接點細小，可與細小的物體良好接觸，反應快，而且量程很大。@1：酒精約 78 °C 沸騰；@2：體溫計量程只約 35 °C 至 42 °C；@3：玻璃泡太大，不能量度細小的物體。',
    r'A thermocouple junction is small, so it makes good contact with a small object, responds quickly and has a wide range. @1: alcohol boils at about 78 °C; @2: a clinical thermometer covers only about 35 °C to 42 °C; @3: its bulb is far too large for a small object.'))

# P7 易：定容氣體溫度計
Q.append(mc(1,
    r'定容氣體溫度計以一定質量的氣體的壓強作為測溫性質。量度時必須保持甚麼不變？',
    r'A constant-volume gas thermometer uses the pressure of a fixed mass of gas as its thermometric property. What must be kept constant during measurement?',
    ('氣體的體積', 'the volume of the gas'),
    [('氣體的壓強', 'the pressure of the gas'), ('氣體的溫度', 'the temperature of the gas'), ('大氣的溫度', 'the temperature of the atmosphere')],
    r'保持氣體的質量和體積不變，壓強便只隨溫度改變。@1：壓強正是要量度的物理量；@2：溫度正是要量度的量；@3：與量度無關。',
    r'With the mass and volume of the gas fixed, the pressure changes only with temperature. @1: pressure is the quantity being measured; @2: temperature is what is to be found; @3: irrelevant.'))

# P8 中：熱敏電阻遞減
Q.append(mc(2,
    r'熱敏電阻器的電阻隨溫度上升而減小。一名學生說：「熱敏電阻器的電阻不能作為測溫性質，因為它不是隨溫度上升而增加。」下列哪一項正確？',
    r'The resistance of a thermistor decreases as temperature rises. A student says, "The resistance of a thermistor cannot be a thermometric property because it does not increase with temperature." Which of the following is correct?',
    ('學生錯了；只要電阻隨溫度連續改變，而每個電阻值只對應一個溫度便可以。', 'The student is wrong; it is suitable as long as the resistance changes continuously with temperature and each value corresponds to only one temperature.'),
    [('學生對了；測溫性質必須隨溫度上升而增加。', 'The student is right; a thermometric property must increase with temperature.'),
     ('學生錯了；但只限電阻隨溫度線性改變才可以。', 'The student is wrong, but only if the resistance changes linearly with temperature.'),
     ('學生對了；電阻只可以量度電流，不能量度溫度。', 'The student is right; resistance can only be used to measure current, not temperature.')],
    r'測溫性質可以隨溫度增加或減小，只要連續、單調及改變明顯便可。@1：不需要增加；@2：不需要線性，可用校準曲線讀數；@3：沒有根據。',
    r'A thermometric property may increase or decrease with temperature, provided it changes continuously, in one direction and appreciably. @1: it need not increase; @2: it need not be linear, since a calibration curve can be used; @3: no basis.'))

# P9 中：非單調數據表
Q.append(mc(2,
    r'下表列出某物質的物理量 X 在不同溫度 $\theta$ 時的數值。下列哪一項正確？',
    r'The table shows the values of a physical quantity X of a substance at different temperatures $\theta$. Which of the following is correct?',
    ('X 可用來量度 0 °C 至 40 °C 的溫度，但不能用來量度 0 °C 至 100 °C 的溫度。', 'X can be used to measure temperatures from 0 °C to 40 °C but not from 0 °C to 100 °C.'),
    [('X 可用來量度 0 °C 至 100 °C 的溫度。', 'X can be used to measure temperatures from 0 °C to 100 °C.'),
     ('X 不能作為測溫性質，因為它在某些溫度範圍內會減小。', 'X cannot be a thermometric property because it decreases in some temperature range.'),
     ('X 只可用來量度 40 °C 至 100 °C 的溫度，因為測溫性質必須隨溫度上升而減小。', 'X can only be used from 40 °C to 100 °C because a thermometric property must decrease as temperature rises.')],
    r'0 °C 至 100 °C 之間，X 先升後降，例如 X = 3.6 可對應 20 °C 或約 64 °C（介乎 60 °C 與 80 °C 之間），不能分辨。在 0 °C 至 40 °C 內 X 單調上升，每個數值只對應一個溫度，所以可以使用。@2：在一段範圍內單調減小也可以；@3：測溫性質不一定要減小。',
    r'Between 0 °C and 100 °C, X first rises and then falls; e.g. X = 3.6 could mean 20 °C or about 64 °C (between 60 °C and 80 °C). From 0 °C to 40 °C X rises steadily, so each value corresponds to one temperature. @2: a property that decreases steadily over a range is also acceptable; @3: a property need not decrease.',
    fig=table([(r'$\theta$ / °C', ['0', '20', '40', '60', '80', '100']), ('X', ['3.0', '3.6', '4.0', '3.7', '3.2', '2.6'])], hw=1.6, cw=1.1)))

# P10 中：靈敏度
Q.append(mc(2,
    r'溫度每上升 1 °C，金屬線 A 的電阻增加 0.39 Ω，金屬線 B 的電阻增加 0.06 Ω。兩條線在 0 °C 時的電阻分別是 100 Ω 和 500 Ω。若要量度微小的溫度改變，哪一條較合適？',
    r'For every 1 °C rise in temperature, the resistance of wire A increases by 0.39 Ω and that of wire B increases by 0.06 Ω. At 0 °C their resistances are 100 Ω and 500 Ω respectively. Which wire is more suitable for detecting small changes in temperature?',
    ('A，因為每 1 °C 的電阻改變較大。', 'A, because the change in resistance per 1 °C is larger.'),
    [('B，因為它的電阻較大。', 'B, because its resistance is larger.'), ('B，因為它的電阻改變較小，讀數較穩定。', 'B, because its resistance changes less and the reading is more stable.'),
     ('兩者相同，因為兩者的電阻都隨溫度增加。', 'Both are equally suitable because both resistances increase with temperature.')],
    r'溫度改變時，測溫性質的改變越大，溫度計越靈敏。A 每 °C 改變 0.39 Ω，比 B 的 0.06 Ω 大。@1：電阻值的大小本身不決定靈敏度；@2：改變小反而難以察覺；@3：兩者的改變幅度不同。',
    r'The larger the change in the property per degree, the more sensitive the thermometer. A changes by 0.39 Ω per °C, more than 0.06 Ω for B. @1: the size of the resistance itself does not decide sensitivity; @2: a smaller change is harder to detect; @3: the sizes of the changes differ.'))

# P11 中：熱電偶缺點
Q.append(mc(2,
    r'與玻璃液體溫度計比較，熱電偶溫度計的一個缺點是甚麼？',
    r'What is a disadvantage of a thermocouple thermometer compared with a liquid-in-glass thermometer?',
    ('它的電動勢很小，需要靈敏的電錶才能讀數。', 'Its e.m.f. is very small, so a sensitive meter is needed to take readings.'),
    [('它的反應很慢。', 'It responds very slowly.'), ('它的量程很窄。', 'Its range is very narrow.'), ('它不能量度細小物體的溫度。', 'It cannot measure the temperature of small objects.')],
    r'熱電偶的電動勢通常只有數毫伏特，要用毫伏特計或其他靈敏電錶。@1、@2、@3 都是熱電偶的優點的反面：它接點細小、反應快、量程大。',
    r'The e.m.f. of a thermocouple is only a few millivolts, so a millivoltmeter or other sensitive meter is needed. @1, @2 and @3 are opposite to its advantages: a small junction, a quick response and a wide range.'))

# P12 易：遠距監察
Q.append(mc(1,
    r'工程師要在 20 m 外的控制室監察密封水箱內的水溫。下列哪一種溫度計最合適？',
    r'An engineer wants to monitor the water temperature inside a sealed tank from a control room 20 m away. Which of the following thermometers is the most suitable?',
    ('電阻溫度計', 'a resistance thermometer'),
    [('水銀溫度計', 'a mercury thermometer'), ('酒精溫度計', 'an alcohol thermometer'), ('體溫計', 'a clinical thermometer')],
    r'電阻溫度計的感應部分放在水箱內，可用長導線接到控制室的電錶讀數。其餘三種都是玻璃液體溫度計，必須在溫度計旁邊讀數。',
    r'The sensing part of a resistance thermometer can be placed in the tank and connected by long wires to a meter in the control room. The other three are liquid-in-glass thermometers, which must be read where they are.'))

# P13 中：氣體溫度計敘述
Q.append(mcs(2,
    r'下列有關定容氣體溫度計的敘述，哪些正確？\\(1) 它的玻璃泡很大，所以反應較慢。\\(2) 它不適合量度細小物體的溫度。\\(3) 它的測溫性質是氣體的壓強。',
    r'Which of the following statements about a constant-volume gas thermometer is/are correct?\\(1) Its bulb is large, so it responds slowly.\\(2) It is not suitable for measuring the temperature of small objects.\\(3) Its thermometric property is the pressure of the gas.',
    '123', ['12', '13', '23'],
    r'三句都正確：大玻璃泡需要較長時間達至熱平衡，也不能放進細小物體；量度時體積不變，壓強隨溫度改變。',
    r'All three are correct: the large bulb takes a long time to reach thermal equilibrium and cannot be used with small objects; the volume is fixed so the pressure changes with temperature.',
    fig_zh=fig_gas('zh'), fig_en=fig_gas('en')))

# P14 中：液柱為何上升
Q.append(mc(2,
    r'把玻璃液體溫度計放進熱水中，液柱會上升。這主要是因為',
    r'When a liquid-in-glass thermometer is put into hot water, the liquid column rises. This is mainly because',
    ('液體受熱膨脹，而且膨脹得比玻璃多。', 'the liquid expands on heating, and it expands more than the glass.'),
    [('玻璃受熱收縮，把液體擠上毛細管。', 'the glass contracts on heating and squeezes the liquid up the capillary.'),
     ('液體受熱後質量增加。', 'the mass of the liquid increases on heating.'), ('熱水把液體吸上毛細管。', 'the hot water sucks the liquid up the capillary.')],
    r'液體的膨脹比玻璃大得多，多出的體積只能進入幼窄的毛細管，令液柱上升。@1：玻璃受熱也是膨脹；@2：質量不變；@3：沒有根據。',
    r'The liquid expands much more than the glass, and the extra volume can only go into the narrow capillary, so the column rises. @1: glass also expands when heated; @2: the mass is unchanged; @3: no basis.'))

# P15 易：雙金屬片
Q.append(mc(1,
    r'一種焗爐溫度計內有一條雙金屬片，溫度改變時雙金屬片彎曲，帶動指針在刻度盤上轉動。這溫度計的測溫性質是甚麼？',
    r'An oven thermometer contains a bimetallic strip. When the temperature changes, the strip bends and turns a pointer over a dial. What is the thermometric property of this thermometer?',
    ('雙金屬片彎曲的程度', 'the amount of bending of the bimetallic strip'),
    [('雙金屬片的質量', 'the mass of the bimetallic strip'), ('焗爐內空氣的體積', 'the volume of the air in the oven'), ('雙金屬片的電阻', 'the resistance of the bimetallic strip')],
    r'兩種金屬膨脹程度不同，溫度改變時雙金屬片彎曲，彎曲程度隨溫度改變。@1：質量不變；@2：沒有量度空氣體積；@3：沒有量度電阻。',
    r'The two metals expand by different amounts, so the strip bends by an amount that depends on temperature. @1: the mass is unchanged; @2: the air volume is not measured; @3: the resistance is not measured.'))

# P16 中：熱敏電阻線圖敘述（圖）
f_th2 = lambda t: 0.5 + 4.5 * 2 ** (-t / 25)
gth2 = graph(100, 20, 5, 1, r'$\theta$ / °C', r'$R$ / k$\Omega$', [([(t, f_th2(t)) for t in range(0, 101, 2)], 'thick')], u=0.9)
Q.append(mcs(2,
    r'下圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。下列哪些敘述正確？\\(1) $R$ 可以作為 0 °C 至 100 °C 的測溫性質。\\(2) 這溫度計在低溫時比在高溫時靈敏。\\(3) 以 0 °C 和 100 °C 定標並假設 $R$ 隨溫度線性改變，在 50 °C 時溫度計的讀數是準確的。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. Which of the following statements is/are correct?\\(1) $R$ can be used as a thermometric property from 0 °C to 100 °C.\\(2) The thermometer is more sensitive at low temperatures than at high temperatures.\\(3) If it is calibrated at 0 °C and 100 °C assuming $R$ varies linearly with temperature, its reading at 50 °C is accurate.',
    '12', ['1', '2', '123'],
    r'(1) 正確：$R$ 隨溫度連續地減小。(2) 正確：低溫時曲線較陡，每 °C 的電阻改變較大。(3) 錯誤：曲線不是直線，50 °C 時的 $R$ 不在兩定點的中間值，讀數不準確。',
    r'(1) Correct: $R$ decreases continuously with temperature. (2) Correct: the curve is steeper at low temperatures, so $R$ changes more per °C. (3) Wrong: the graph is not a straight line, so at 50 °C $R$ is not midway between the two fixed-point values.',
    fig=gth2))

# P17 難：選擇高溫範圍的性質（圖）
fX = lambda t: 4.5 * (1 - math.exp(-t / 22))
fY = lambda t: 0.5 + 0.035 * t
def fig_xy(L):
    return graph(100, 20, 5, 1, r'$\theta$ / °C', r'%s' % ('物理量' if L == 'zh' else 'quantity'),
                 [([(t, fX(t)) for t in range(0, 101, 2)], 'thick'), ([(0, fY(0)), (100, fY(100))], 'thick,dashed')], u=0.9,
                 labels=[(100, fX(100), 'X', 'right'), (100, fY(100), 'Y', 'right')])
Q.append(mc(3,
    r'下圖顯示兩個物理量 X 和 Y 怎樣隨溫度 $\theta$ 改變。若要準確量度 60 °C 至 100 °C 之間的溫度，應選用哪一個物理量？為甚麼？',
    r'The graph shows how two physical quantities X and Y vary with temperature $\theta$. To measure temperatures between 60 °C and 100 °C accurately, which quantity should be used, and why?',
    ('Y，因為在這範圍內 Y 每 °C 的改變較大。', 'Y, because Y changes more per °C in this range.'),
    [('X，因為在這範圍內 X 的數值較大。', 'X, because the value of X is larger in this range.'),
     ('X，因為 X 在低溫時改變得較快。', 'X, because X changes faster at low temperatures.'),
     ('兩者都一樣，因為兩者都隨溫度上升而增加。', 'Either, because both increase with temperature.')],
    r'在 60 °C 至 100 °C 之間，X 的曲線幾乎水平（改變約 %s），Y 是直線，改變 %s，較明顯。測溫性質要改變得明顯，與數值大小無關。@1：數值大小不重要；@2：低溫的表現與這範圍無關；@3：兩者的改變幅度不同。' % (sf(fX(100) - fX(60), 2), sf(fY(100) - fY(60), 2)),
    r'From 60 °C to 100 °C, the curve of X is nearly flat (a change of about %s), while Y is a straight line changing by %s, which is more appreciable. What matters is the size of the change, not the value. @1: the value itself is unimportant; @2: the low-temperature behaviour is irrelevant here; @3: the sizes of the changes differ.' % (sf(fX(100) - fX(60), 2), sf(fY(100) - fY(60), 2)),
    fig_zh=fig_xy('zh'), fig_en=fig_xy('en')))
assert fX(100) - fX(60) < fY(100) - fY(60)

# P18 難：熱電偶最小可測溫度改變
e_per, res = 41e-6, 0.01e-3
dmin = res / e_per
Q.append(mc(3,
    r'一個熱電偶的電動勢隨兩個接點的溫度差線性改變，溫度差每 1 °C 改變 41 μV。接在熱電偶上的毫伏特計最小可讀出 0.01 mV 的改變。這溫度計可察覺的最小溫度改變約是多少？',
    r'The e.m.f. of a thermocouple varies linearly with the temperature difference between its junctions, changing by 41 μV for every 1 °C. The millivoltmeter connected to it can detect a change of 0.01 mV at the smallest. What is the smallest temperature change that this thermometer can detect?',
    sf(dmin, 2) + ' °C', [sf(e_per / res, 2) + ' °C', sf(dmin * 10, 2) + ' °C', sf(e_per / res / 10, 2) + ' °C'],
    r'$0.01$ mV $=10$ μV，$\dfrac{10}{41}=%s$ °C。@1：把比例倒轉（$\dfrac{41}{10}$）；@2：把 0.01 mV 誤換成 100 μV；@3：比例倒轉並有 10 倍換算錯誤。' % sf(dmin, 2),
    r'$0.01$ mV $=10$ μV, so $\dfrac{10}{41}=%s$ °C. @1: the ratio is inverted ($\dfrac{41}{10}$); @2: 0.01 mV wrongly taken as 100 μV; @3: inverted ratio with a factor-of-10 error.' % sf(dmin, 2)))
assert len({sf(dmin, 2), sf(e_per / res, 2), sf(dmin * 10, 2), sf(e_per / res / 10, 2)}) == 4

# P19 難：線長與靈敏度
Q.append(mcs(3,
    r'用一條銅線作電阻溫度計。銅的電阻每 °C 增加約 0.4\%。下列哪些敘述正確？\\(1) 改用同樣粗幼但較長的銅線，每 °C 的電阻改變會較大。\\(2) 改用較長的銅線，溫度計會較快達至穩定讀數。\\(3) 改用同樣長度但較粗的銅線，每 °C 的電阻改變會較大。',
    r'A copper wire is used as a resistance thermometer. The resistance of copper increases by about 0.4\% per °C. Which of the following statements is/are correct?\\(1) Using a longer copper wire of the same thickness gives a larger change in resistance per °C.\\(2) Using a longer copper wire makes the thermometer reach a steady reading more quickly.\\(3) Using a thicker copper wire of the same length gives a larger change in resistance per °C.',
    '1', ['12', '13', '123'],
    r'(1) 正確：較長的線電阻較大，同樣 0.4\% 的改變對應較大的電阻改變。(2) 錯誤：線較長，質量較大，需要更長時間達至熱平衡。(3) 錯誤：較粗的線電阻較小，每 °C 的電阻改變也較小。',
    r'(1) Correct: a longer wire has a larger resistance, so the same 0.4\% change is a larger change in ohms. (2) Wrong: a longer wire has more mass and takes longer to reach thermal equilibrium. (3) Wrong: a thicker wire has a smaller resistance, so its change per °C is also smaller.'))

# P20 中：配對
Q.append(mcs(2,
    r'下列哪些溫度計與它的測溫性質配對正確？\\(1) 體溫計 — 水銀的質量\\(2) 鉑電阻溫度計 — 鉑線的電阻\\(3) 熱電偶 — 通過接點的電流的方向',
    r'Which of the following thermometers is/are correctly matched with its thermometric property?\\(1) clinical thermometer — mass of mercury\\(2) platinum resistance thermometer — resistance of platinum wire\\(3) thermocouple — direction of current through the junctions',
    '2', ['1', '12', '23'],
    r'(1) 錯誤：體溫計用的是水銀柱的長度，質量不變。(2) 正確。(3) 錯誤：熱電偶用的是電動勢的大小。',
    r'(1) Wrong: a clinical thermometer uses the length of the mercury column; the mass does not change. (2) Correct. (3) Wrong: a thermocouple uses the size of its e.m.f.'))

# P21 易：紅外線溫度計
Q.append(mc(1,
    r'紅外線溫度計不需接觸物體便可量度它的溫度。它的測溫性質是甚麼？',
    r'An infrared thermometer can measure the temperature of an object without touching it. What is its thermometric property?',
    ('物體發出的紅外輻射的多少', 'the amount of infrared radiation emitted by the object'),
    [('物體的體積', 'the volume of the object'), ('物體與溫度計之間的距離', 'the distance between the object and the thermometer'), ('物體的顏色', 'the colour of the object')],
    r'物體越熱，發出的紅外輻射越多，溫度計量度所接收的輻射。其餘三項都不是這溫度計所量度的物理量。',
    r'The hotter an object, the more infrared radiation it emits; the thermometer measures the radiation received. The other three are not what the thermometer measures.'))

# P22 中：銅棒長度
L0r, alpha = 1.000, 1.7e-5
dL = L0r * alpha * 100 * 1000
Q.append(mc(2,
    r'一條 1.000 m 長的銅棒由 0 °C 加熱至 100 °C 時，長度只增加約 %s mm。為何銅棒的長度不適合直接用米尺量度來作為測溫性質？' % sf(dL, 2),
    r'When a copper rod 1.000 m long is heated from 0 °C to 100 °C, its length increases by only about %s mm. Why is the length of the rod, measured directly with a metre rule, not suitable as a thermometric property?' % sf(dL, 2),
    ('長度的改變太小，米尺難以準確量出 1 °C 的改變。', 'The change in length is too small; a metre rule cannot measure the change for 1 °C accurately.'),
    [('銅棒的長度不隨溫度改變。', 'The length of the rod does not change with temperature.'), ('銅棒受熱時長度先增後減。', 'The length increases and then decreases on heating.'),
     ('銅是電的良導體。', 'Copper is a good conductor of electricity.')],
    r'每 1 °C 只改變約 %s mm，遠小於米尺的最小刻度 1 mm，改變不明顯。@1：長度會改變，只是很少；@2：銅受熱時長度一直增加；@3：與測溫性質無關。' % sf(dL / 100, 2),
    r'Each 1 °C changes the length by only about %s mm, far less than the 1 mm smallest division of a metre rule, so the change is not appreciable. @1: it does change, just very slightly; @2: the length keeps increasing; @3: irrelevant.' % sf(dL / 100, 2)))

# P23 難：鉑與鎳
Q.append(mcs(3,
    r'鉑線和鎳線在 0 °C 時的電阻都是 100.0 Ω；在 100 °C 時，鉑線的電阻是 138.5 Ω，鎳線的電阻是 161.8 Ω。假設電阻隨溫度線性改變。下列哪些敘述正確？\\(1) 用鎳線製成的溫度計較靈敏。\\(2) 溫度每上升 1 °C，鉑線的電阻增加 0.385 Ω。\\(3) 若電阻表最小可讀出 0.1 Ω 的改變，鉑電阻溫度計可察覺約 0.26 °C 的溫度改變。',
    r'A platinum wire and a nickel wire both have a resistance of 100.0 Ω at 0 °C. At 100 °C, the platinum wire has a resistance of 138.5 Ω and the nickel wire 161.8 Ω. Assume the resistances vary linearly with temperature. Which of the following statements is/are correct?\\(1) A thermometer made of the nickel wire is more sensitive.\\(2) The resistance of the platinum wire increases by 0.385 Ω for every 1 °C rise.\\(3) If the ohmmeter can detect a change of 0.1 Ω at the smallest, the platinum thermometer can detect a temperature change of about 0.26 °C.',
    '123', ['12', '13', '23'],
    r'(1) 正確：鎳每 °C 改變 0.618 Ω，比鉑的大。(2) 正確：$\dfrac{138.5-100.0}{100}=0.385$ Ω。(3) 正確：$\dfrac{0.1}{0.385}=%s$ °C。' % sf(0.1 / 0.385, 2),
    r'(1) Correct: nickel changes by 0.618 Ω per °C, more than platinum. (2) Correct: $\dfrac{138.5-100.0}{100}=0.385$ Ω. (3) Correct: $\dfrac{0.1}{0.385}=%s$ °C.' % sf(0.1 / 0.385, 2)))
assert sf(0.1 / 0.385, 2) == '0.26'

# P24 中：熱電偶電動勢
Q.append(mc(2,
    r'熱電偶的一個接點放在冰水混合物中，另一個接點放在熱水中，如圖所示。下列哪一項改變會令毫伏特計的讀數增大？',
    r'One junction of a thermocouple is placed in an ice-water mixture and the other in hot water, as shown. Which of the following changes would increase the reading of the millivoltmeter?',
    ('把熱水加熱至更高溫度。', 'Heating the hot water to a higher temperature.'),
    [('把兩個接點都放進熱水中。', 'Putting both junctions into the hot water.'), ('用較長的銅線連接毫伏特計。', 'Using longer copper wires to connect the millivoltmeter.'),
     ('把冰水混合物換成溫水。', 'Replacing the ice-water mixture with warm water.')],
    r'熱電偶的電動勢取決於兩個接點的溫度差，溫度差越大，電動勢越大。@1：溫度差變為零，讀數為零；@2：導線長度不影響電動勢；@3：溫度差減小，讀數減小。',
    r'The e.m.f. depends on the temperature difference between the junctions; the larger the difference, the larger the e.m.f. @1: the difference becomes zero, so the reading becomes zero; @2: the length of the connecting wires does not affect the e.m.f.; @3: the difference becomes smaller, so the reading decreases.',
    fig_zh=fig_tc('zh'), fig_en=fig_tc('en')))

# P25 難：銅線與熱敏電阻數據
Q.append(mcs(3,
    r'把一個銅線線圈和一個熱敏電阻器放在同一燒杯水中加熱，下表記錄它們在不同溫度 $\theta$ 時的電阻。下列哪些敘述正確？\\(1) 在 20 °C 至 60 °C 之間，兩者的電阻都可以作為測溫性質。\\(2) 溫度每上升 10 °C，銅線的電阻都增加相同的數值。\\(3) 溫度每上升 10 °C，熱敏電阻器的電阻都減少相同的數值。',
    r'A copper coil and a thermistor are heated in the same beaker of water. The table records their resistances at different temperatures $\theta$. Which of the following statements is/are correct?\\(1) Between 20 °C and 60 °C, both resistances can be used as thermometric properties.\\(2) For every 10 °C rise, the resistance of the copper coil increases by the same amount.\\(3) For every 10 °C rise, the resistance of the thermistor decreases by the same amount.',
    '12', ['1', '13', '123'],
    r'(1) 正確：兩者的電阻都隨溫度單調而明顯地改變。(2) 正確：銅線每 10 °C 都增加 0.40 Ω。(3) 錯誤：熱敏電阻器每 10 °C 減少 4.5、2.7、1.7、1.1 kΩ，並不相同。',
    r'(1) Correct: both change steadily in one direction and appreciably. (2) Correct: the copper coil increases by 0.40 Ω every 10 °C. (3) Wrong: the thermistor decreases by 4.5, 2.7, 1.7 and 1.1 kΩ, which are not equal.',
    fig_zh=table([(r'$\theta$ / °C', ['20', '30', '40', '50', '60']), (r'銅線 / $\Omega$', ['10.00', '10.40', '10.80', '11.20', '11.60']), (r'熱敏電阻器 / k$\Omega$', ['12.5', '8.0', '5.3', '3.6', '2.5'])], hw=3.0, cw=1.2),
    fig_en=table([(r'$\theta$ / °C', ['20', '30', '40', '50', '60']), (r'copper coil / $\Omega$', ['10.00', '10.40', '10.80', '11.20', '11.60']), (r'thermistor / k$\Omega$', ['12.5', '8.0', '5.3', '3.6', '2.5'])], hw=3.2, cw=1.2)))
_th = [12.5, 8.0, 5.3, 3.6, 2.5]
assert [round(_th[i] - _th[i + 1], 1) for i in range(4)] == [4.5, 2.7, 1.7, 1.1]

# ---------- SQ（15） ----------
# PS1 易：表格
Q.append(sq(1,
    r'下表列出三種溫度計。',
    r'The table lists three types of thermometers.',
    [P(3, 3, r'寫出每種溫度計的測溫性質。', r'State the thermometric property of each thermometer.',
       r'X：液柱的長度 \quad 1\\Y：金屬線的電阻 \quad 1\\Z：電動勢 \quad 1', r'X: length of the liquid column \quad 1\\Y: resistance of the metal wire \quad 1\\Z: e.m.f. \quad 1', '1+1+1'),
     P(2, 3, r'寫出一個好的測溫性質須符合的兩個條件。', r'State two requirements of a good thermometric property.',
       r'隨溫度連續地改變；每個數值只對應一個溫度（單調）；隨溫度改變明顯（任答兩項） \quad 1+1',
       r'It changes continuously with temperature; each value corresponds to only one temperature (changes in one direction); it changes appreciably with temperature (any two) \quad 1+1', '1+1')],
    fig_zh=table([('溫度計', ['X', 'Y', 'Z']), ('種類', ['玻璃液體溫度計', '電阻溫度計', '熱電偶'])], hw=1.6, cw=2.6),
    fig_en=table([('thermometer', ['X', 'Y', 'Z']), ('type', ['liquid-in-glass', 'resistance', 'thermocouple'])], hw=2.2, cw=2.4)))

# PS2 易：電阻溫度計（圖）
Q.append(sq(1,
    r'圖中所示為一個電阻溫度計：玻璃管內的金屬線線圈浸在燒杯的水中，線圈接到電阻表。',
    r'The figure shows a resistance thermometer: a metal wire coil in a glass tube is placed in water in a beaker and connected to an ohmmeter.',
    [P(1, 1, r'這溫度計的測溫性質是甚麼？', r'What is the thermometric property of this thermometer?', r'線圈的電阻 \quad 1A', r'the resistance of the coil \quad 1A', '1A'),
     P(1, 2, r'加熱期間，電阻表的讀數由 108 Ω 增至 115 Ω。水溫是上升還是下降？已知金屬的電阻隨溫度上升而增加。',
       r'During heating, the ohmmeter reading increases from 108 Ω to 115 Ω. Is the water temperature rising or falling? The resistance of a metal increases with temperature.',
       r'上升 \quad 1A', r'rising \quad 1A', '1A'),
     P(2, 2, r'寫出電阻溫度計比玻璃液體溫度計優勝的兩個地方。', r'State two advantages of a resistance thermometer over a liquid-in-glass thermometer.',
       r'可在遠處讀數；量程較大；準確度高；可接上資料記錄器連續記錄（任答兩項） \quad 1+1',
       r'It can be read at a distance; it has a wider range; it is accurate; it can be connected to a data-logger for continuous recording (any two) \quad 1+1', '1+1')],
    fig_zh=fig_resist('zh'), fig_en=fig_resist('en')))

# PS3 易：熱電偶（圖）
Q.append(sq(1,
    r'圖中所示為一個由銅線和鐵線組成的熱電偶。接點 P 放在冰水混合物中，接點 Q 放在熱水中，毫伏特計顯示一個讀數。',
    r'The figure shows a thermocouple made of copper and iron wires. Junction P is in an ice-water mixture and junction Q is in hot water. The millivoltmeter shows a reading.',
    [P(1, 1, r'這溫度計的測溫性質是甚麼？', r'What is the thermometric property of this thermometer?', r'熱電偶的電動勢 \quad 1A', r'the e.m.f. of the thermocouple \quad 1A', '1A'),
     P(1, 2, r'為何把接點 P 放在冰水混合物中？', r'Why is junction P placed in an ice-water mixture?', r'使 P 保持在固定的溫度（0 °C），作為參考 \quad 1',
       r'to keep P at a fixed temperature (0 °C) as a reference \quad 1', '1'),
     P(1, 2, r'若把 P 也放進同一燒杯熱水中，毫伏特計的讀數會怎樣？', r'If P is also put into the same beaker of hot water, what will the millivoltmeter reading be?',
       r'零，因為兩個接點的溫度相同 \quad 1A', r'zero, because the two junctions are at the same temperature \quad 1A', '1A')],
    fig_zh=fig_tc('zh'), fig_en=fig_tc('en')))

# PS4 易：氣體溫度計（圖）
Q.append(sq(1,
    r'圖中所示為一個簡單的定容氣體溫度計：燒瓶內有一定質量的空氣，燒瓶浸在燒杯的水中，並接到壓強計。',
    r'The figure shows a simple constant-volume gas thermometer: a flask containing a fixed mass of air is placed in water in a beaker and connected to a pressure gauge.',
    [P(1, 1, r'這溫度計的測溫性質是甚麼？', r'What is the thermometric property of this thermometer?', r'空氣的壓強 \quad 1A', r'the pressure of the air \quad 1A', '1A'),
     P(1, 1, r'水溫上升時，壓強計的讀數會怎樣？', r'How does the reading of the pressure gauge change when the water temperature rises?', r'增加 \quad 1A', r'It increases. \quad 1A', '1A'),
     P(2, 3, r'解釋為何這溫度計不適合量度一小滴液體的溫度。', r'Explain why this thermometer is not suitable for measuring the temperature of a small drop of liquid.',
       r'燒瓶很大，不能放進一小滴液體中 \quad 1\\而且燒瓶需要吸收較多能量才達至熱平衡，會令液滴的溫度改變／反應很慢 \quad 1',
       r'The flask is far too large to be placed in a small drop \quad 1\\It also needs to absorb a lot of energy to reach thermal equilibrium, which would change the temperature of the drop / it responds slowly \quad 1', '1+1')],
    fig_zh=fig_gas('zh'), fig_en=fig_gas('en')))

# PS5 中：三個感應器數據表
slopeQ = (1.90 - 0.50) / 100
thQ = (1.06 - 0.50) / slopeQ
Q.append(sq(2,
    r'下表列出三個溫度感應器 P、Q 和 R 在不同溫度 $\theta$ 時的輸出電壓。',
    r'The table shows the output voltages of three temperature sensors P, Q and R at different temperatures $\theta$.',
    [P(1, 2, r'解釋為何 P 不適合用來量度溫度。', r'Explain why P is not suitable for measuring temperature.',
       r'P 的輸出電壓幾乎不隨溫度改變（改變不明顯） \quad 1', r"P's output hardly changes with temperature (the change is not appreciable) \quad 1", '1'),
     P(2, 3, r'解釋為何 R 不能用來量度 0 °C 至 100 °C 的溫度。', r'Explain why R cannot be used to measure temperatures from 0 °C to 100 °C.',
       r'R 的輸出電壓先上升後下降 \quad 1\\同一讀數（例如 2.6 V）對應兩個溫度（25 °C 和 75 °C），不能分辨 \quad 1',
       r"R's output first rises and then falls \quad 1\\The same reading (e.g. 2.6 V) corresponds to two temperatures (25 °C and 75 °C), which cannot be told apart \quad 1", '1+1'),
     P(2, 3, r'Q 的輸出電壓隨溫度線性改變。當 Q 的輸出電壓是 1.06 V 時，溫度是多少？', r"Q's output varies linearly with temperature. What is the temperature when Q's output is 1.06 V?",
       r'每 °C 改變 $\dfrac{1.90-0.50}{100}=0.014$ V \quad 1M\\$\theta=\dfrac{1.06-0.50}{0.014}=%s$ °C \quad 1A' % g(round(thQ, 6)),
       r'Change per °C $=\dfrac{1.90-0.50}{100}=0.014$ V \quad 1M\\$\theta=\dfrac{1.06-0.50}{0.014}=%s$ °C \quad 1A' % g(round(thQ, 6)), '1M+1A')],
    fig_zh=table([(r'$\theta$ / °C', ['0', '25', '50', '75', '100']), ('P / V', ['1.20', '1.20', '1.21', '1.20', '1.21']), ('Q / V', ['0.50', '0.85', '1.20', '1.55', '1.90']), ('R / V', ['2.0', '2.6', '2.9', '2.6', '2.0'])], hw=1.6, cw=1.2),
    fig_en=table([(r'$\theta$ / °C', ['0', '25', '50', '75', '100']), ('P / V', ['1.20', '1.20', '1.21', '1.20', '1.21']), ('Q / V', ['0.50', '0.85', '1.20', '1.55', '1.90']), ('R / V', ['2.0', '2.6', '2.9', '2.6', '2.0'])], hw=1.6, cw=1.2)))
assert abs(thQ - 40) < 1e-9 and abs(0.50 + slopeQ * 25 - 0.85) < 1e-9

# PS6 中：熱敏電阻線圖
f_th = lambda t: 1 + 5 * 2 ** (-t / 20)
th2 = 20 * math.log2(5)
gth = graph(100, 20, 6, 1, r'$\theta$ / °C', r'$R$ / k$\Omega$', [([(t, f_th(t)) for t in range(0, 101, 2)], 'thick')], u=0.9)
Q.append(sq(2,
    r'下圖顯示一個熱敏電阻器的電阻 $R$ 怎樣隨溫度 $\theta$ 改變。這熱敏電阻器用作溫度計。',
    r'The graph shows how the resistance $R$ of a thermistor varies with temperature $\theta$. The thermistor is used as a thermometer.',
    [P(1, 1, r'由線圖讀出 20 °C 時的電阻。', r'Read from the graph the resistance at 20 °C.', r'3.5 k$\Omega$ \quad 1A', r'3.5 k$\Omega$ \quad 1A', '1A'),
     P(1, 1, r'某時電阻表的讀數是 2.0 k$\Omega$。溫度是多少？', r'At a certain moment the ohmmeter reads 2.0 k$\Omega$. What is the temperature?',
       r'約 %d °C（45 °C 至 48 °C） \quad 1A' % round(th2), r'about %d °C (45 °C to 48 °C) \quad 1A' % round(th2), '1A'),
     P(2, 3, r'這溫度計在 10 °C 附近還是 90 °C 附近較靈敏？試加以解釋。', r'Is this thermometer more sensitive near 10 °C or near 90 °C? Explain.',
       r'10 °C 附近 \quad 1A\\該處線圖較陡，溫度改變 1 °C 時電阻的改變較大 \quad 1',
       r'near 10 °C \quad 1A\\The graph is steeper there, so the resistance changes more for each 1 °C change in temperature \quad 1', '1A+1')],
    fig=gth))
assert abs(f_th(20) - 3.5) < 1e-9 and 45 <= th2 <= 48

# PS7 中：熱電偶線圖
fE = lambda t: 0.040 * t + 0.00002 * t * t
thE = (-0.040 + math.sqrt(0.040 ** 2 + 4 * 0.00002 * 6.0)) / (2 * 0.00002)
gE = graph(400, 100, 20, 5, r'$\theta$ / °C', r'$E$ / mV', [([(t, fE(t)) for t in range(0, 401, 5)], 'thick')], u=1.2)
Q.append(sq(2,
    r'一個熱電偶的冷接點保持在 0 °C。下圖顯示它的電動勢 $E$ 怎樣隨熱接點的溫度 $\theta$ 改變。',
    r'The cold junction of a thermocouple is kept at 0 °C. The graph shows how its e.m.f. $E$ varies with the temperature $\theta$ of the hot junction.',
    [P(1, 1, r'熱接點在 200 °C 時，$E$ 是多少？', r'What is $E$ when the hot junction is at 200 °C?', r'%s mV（8.7 mV 至 8.9 mV） \quad 1A' % sf(fE(200), 2), r'%s mV (8.7 mV to 8.9 mV) \quad 1A' % sf(fE(200), 2), '1A'),
     P(1, 1, r'當 $E$ 是 6.0 mV 時，熱接點的溫度是多少？', r'What is the temperature of the hot junction when $E$ is 6.0 mV?', r'約 %d °C（135 °C 至 145 °C） \quad 1A' % round(thE), r'about %d °C (135 °C to 145 °C) \quad 1A' % round(thE), '1A'),
     P(2, 3, r'一名學生要量度一隻小昆蟲身體表面的溫度。解釋為何熱電偶比玻璃液體溫度計合適。', r'A student wants to measure the surface temperature of a small insect. Explain why a thermocouple is more suitable than a liquid-in-glass thermometer.',
       r'熱電偶的接點很細小，能與昆蟲良好接觸 \quad 1\\接點吸收的能量很少，反應快，不會明顯改變昆蟲的溫度 \quad 1',
       r'The junction is very small, so it can make good contact with the insect \quad 1\\It absorbs very little energy and responds quickly, so it hardly changes the temperature of the insect \quad 1', '1+1')],
    fig=gE))
assert abs(fE(200) - 8.8) < 1e-9 and 135 <= thE <= 145

# PS8 中：鋼棒長度
L0b, ab = 50.0, 1.2e-5
dLb = L0b * ab * 100 * 10  # mm
Q.append(sq(2,
    r'一條 50.0 cm 長的鋼棒，溫度每上升 1 °C，長度增加 $6.0\times10^{-4}$ cm。一名學生想用鋼棒的長度作為測溫性質，並用米尺（最小刻度 1 mm）量度它的長度。',
    r'A steel rod is 50.0 cm long. For every 1 °C rise in temperature, its length increases by $6.0\times10^{-4}$ cm. A student wants to use the length of the rod as a thermometric property and measure it with a metre rule (smallest division 1 mm).',
    [P(1, 2, r'鋼棒由 0 °C 加熱至 100 °C，長度增加多少毫米？', r'By how many millimetres does the length increase when the rod is heated from 0 °C to 100 °C?',
       r'$6.0\times10^{-4}\times100=0.060$ cm $=%s$ mm \quad 1A' % sf(dLb, 2), r'$6.0\times10^{-4}\times100=0.060$ cm $=%s$ mm \quad 1A' % sf(dLb, 2), '1A'),
     P(2, 3, r'解釋為何這方法不適合量度溫度。', r'Explain why this method is not suitable for measuring temperature.',
       r'即使溫度改變 100 °C，長度的改變（0.6 mm）仍小於米尺的最小刻度 \quad 1\\改變不明顯，米尺無法分辨溫度的改變 \quad 1',
       r'Even for a change of 100 °C, the change in length (0.6 mm) is smaller than the smallest division of the metre rule \quad 1\\The change is not appreciable, so the metre rule cannot detect temperature changes \quad 1', '1+1'),
     P(1, 2, r'建議一個方法，令金屬受熱膨脹也可以用來量度溫度。', r'Suggest a way in which the thermal expansion of metals can still be used to measure temperature.',
       r'用雙金屬片／槓桿把微小的膨脹放大，帶動指針轉動 \quad 1', r'Use a bimetallic strip / lever to magnify the small expansion and move a pointer \quad 1', '1')]))
assert abs(dLb - 0.6) < 1e-9

# PS9 中：酒精液柱數據
thv = [0, 20, 40, 60, 80, 100]
Lv = [3.0, 5.6, 8.2, 10.8, 13.4, 16.0]
Q.append(sq(2,
    r'一名學生量度一支酒精溫度計在不同溫度 $\theta$ 時的液柱長度 $L$（由玻璃泡頂量起），結果如下表。',
    r'A student measures the length $L$ of the liquid column (measured from the top of the bulb) of an alcohol thermometer at different temperatures $\theta$. The results are shown in the table.',
    [P(2, 2, r'證明 $L$ 隨溫度均勻地改變。', r'Show that $L$ changes uniformly with temperature.',
       r'溫度每上升 20 °C，$L$ 都增加 2.6 cm \quad 1\\所以每 1 °C 的改變相同（0.13 cm） \quad 1',
       r'For every 20 °C rise, $L$ increases by 2.6 cm \quad 1\\so the change per 1 °C is the same (0.13 cm) \quad 1', '1+1'),
     P(1, 1, r'估計 50 °C 時的液柱長度。', r'Estimate the length of the column at 50 °C.', r'$3.0+0.13\times50=%s$ cm \quad 1A' % sf(3.0 + 0.13 * 50, 2), r'$3.0+0.13\times50=%s$ cm \quad 1A' % sf(3.0 + 0.13 * 50, 2), '1A'),
     P(1, 2, r'0 °C 時液柱長度不是零。這會否令液柱長度不適合作為測溫性質？說明原因。', r'The length of the column is not zero at 0 °C. Does this make the length unsuitable as a thermometric property? Explain.',
       r'不會；測溫性質只需隨溫度連續、單調而明顯地改變，在 0 °C 時的數值不需為零 \quad 1',
       r'No; a thermometric property only needs to change continuously, in one direction and appreciably with temperature; its value at 0 °C need not be zero \quad 1', '1')],
    fig=table([(r'$\theta$ / °C', [str(x) for x in thv]), (r'$L$ / cm', ['%.1f' % x for x in Lv])], hw=1.6, cw=1.1)))
assert all(abs(Lv[i + 1] - Lv[i] - 2.6) < 1e-9 for i in range(5))

# PS10 中：鉛筆芯實驗
Q.append(sq(2,
    r'一名學生想研究鉛筆芯的電阻能否作為測溫性質。她可以使用燒杯、水、電熱板、實驗室溫度計、電阻表及導線。',
    r'A student wants to find out whether the resistance of a pencil lead can be used as a thermometric property. She has a beaker, water, a hot plate, a laboratory thermometer, an ohmmeter and connecting wires.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the experimental procedure.',
       r'把鉛筆芯（以絕緣物料包好）和溫度計放進燒杯的水中，鉛筆芯兩端接到電阻表 \quad 1\\把水慢慢加熱並攪拌，每隔一段溫度（例如 10 °C）同時記錄溫度計讀數和電阻 \quad 1\\繪畫電阻對溫度的線圖，觀察電阻是否隨溫度連續、單調而明顯地改變 \quad 1',
       r'Put the pencil lead (insulated) and the thermometer into the water in the beaker, and connect the ends of the lead to the ohmmeter \quad 1\\Heat the water slowly with stirring, and record the thermometer reading and the resistance at regular intervals (e.g. every 10 °C) \quad 1\\Plot a graph of resistance against temperature and see whether it changes continuously, in one direction and appreciably \quad 1', '1+1+1'),
     P(2, 3, r'結果顯示電阻由 20 °C 時的 20.0 Ω 穩定地減至 80 °C 時的 19.4 Ω。評論鉛筆芯的電阻作為測溫性質是否合適。',
       r'The results show that the resistance decreases steadily from 20.0 Ω at 20 °C to 19.4 Ω at 80 °C. Comment on whether the resistance of the pencil lead is suitable as a thermometric property.',
       r'電阻隨溫度單調地減小，原則上可以作為測溫性質 \quad 1\\但每 °C 只改變 0.01 Ω，改變很小，要用非常靈敏的電阻表，溫度計不靈敏 \quad 1',
       r'The resistance decreases steadily with temperature, so in principle it can be used \quad 1\\But it changes by only 0.01 Ω per °C, which is very small; a very sensitive ohmmeter is needed and the thermometer is not sensitive \quad 1', '1+1')]))
assert abs((20.0 - 19.4) / 60 - 0.01) < 1e-9

# PS11 中：雙金屬片（圖）
Q.append(sq(2,
    r'一條由黃銅片和鋼片黏合而成的雙金屬片，一端被夾緊。加熱後，雙金屬片向上彎曲，如圖所示。',
    r'A bimetallic strip made of a brass strip and a steel strip joined together is clamped at one end. After heating, the strip bends upwards, as shown.',
    [P(1, 1, r'若用這雙金屬片製作溫度計，測溫性質是甚麼？', r'If this strip is used to make a thermometer, what is the thermometric property?',
       r'雙金屬片彎曲的程度（自由端的位置） \quad 1A', r'the amount of bending of the strip (position of the free end) \quad 1A', '1A'),
     P(2, 3, r'解釋為何加熱後雙金屬片向上彎曲。', r'Explain why the strip bends upwards after heating.',
       r'溫度上升相同時，黃銅膨脹得比鋼多 \quad 1\\黃銅在下方變得較長，所以雙金屬片向鋼（上方）一邊彎曲 \quad 1',
       r'For the same rise in temperature, brass expands more than steel \quad 1\\The brass on the lower side becomes longer, so the strip bends towards the steel (upper) side \quad 1', '1+1'),
     P(1, 2, r'寫出用雙金屬片製成的焗爐溫度計的一個優點。', r'State one advantage of an oven thermometer made with a bimetallic strip.',
       r'不需電源／堅固，沒有易碎的玻璃／可直接在刻度盤讀數（任答一項） \quad 1', r'It needs no power supply / it is robust with no fragile glass / it can be read directly from a dial (any one) \quad 1', '1')],
    fig_zh=fig_bimetal('zh'), fig_en=fig_bimetal('en')))

# PS12 中：紅外線溫度計
Q.append(sq(2,
    r'一間鋼廠用手提紅外線溫度計量度剛軋好的鋼板的溫度（約 1100 °C）。工人站在數米外，把溫度計對準鋼板便可讀數。',
    r'A steel mill uses a handheld infrared thermometer to measure the temperature of freshly rolled steel plates (about 1100 °C). A worker stands a few metres away and points the thermometer at the plate to take a reading.',
    [P(1, 1, r'這溫度計的測溫性質是甚麼？', r'What is the thermometric property of this thermometer?', r'鋼板發出的紅外輻射的多少 \quad 1A', r'the amount of infrared radiation emitted by the plate \quad 1A', '1A'),
     P(2, 3, r'解釋為何不能用水銀溫度計量度鋼板的溫度。', r'Explain why a mercury thermometer cannot be used to measure the temperature of the plate.',
       r'水銀在 357 °C 沸騰，遠低於 1100 °C \quad 1\\玻璃也會軟化／熔化；而且要接觸鋼板，十分危險 \quad 1',
       r'Mercury boils at 357 °C, far below 1100 °C \quad 1\\The glass would also soften/melt, and it would have to touch the plate, which is dangerous \quad 1', '1+1'),
     P(1, 2, r'寫出紅外線溫度計的另一個優點。', r'State another advantage of the infrared thermometer.', r'不需接觸物體／反應快／可量度移動中的物體（任答一項） \quad 1',
       r'No contact is needed / it responds quickly / it can measure moving objects (any one) \quad 1', '1')]))

# PS13 難：兩個感應器線圖
fA = lambda t: 2 + 0.06 * t
fB = lambda t: 8 * (1 - math.exp(-t / 30))
def fig_ab(L):
    return graph(100, 20, 10, 2, r'$\theta$ / °C', r'$V$ / V', [([(0, fA(0)), (100, fA(100))], 'thick,dashed'), ([(t, fB(t)) for t in range(0, 101, 2)], 'thick')],
                 u=0.9, labels=[(70, fA(70), 'X', 'below right'), (30, fB(30), 'Y', 'above left')])
Q.append(sq(3,
    r'兩個溫度感應器 X 和 Y 的輸出電壓 $V$ 隨溫度 $\theta$ 的變化如圖所示。',
    r'The graph shows how the output voltages $V$ of two temperature sensors X and Y vary with temperature $\theta$.',
    [P(1, 2, r'求 X 的輸出電壓每 °C 的改變。', r"Find the change in X's output per °C.", r'$\dfrac{8.0-2.0}{100}=0.060$ V per °C \quad 1A', r'$\dfrac{8.0-2.0}{100}=0.060$ V per °C \quad 1A', '1A'),
     P(2, 3, r'在 0 °C 至 20 °C 之間，哪一個感應器較靈敏？試用線圖的數據加以說明。', r'Between 0 °C and 20 °C, which sensor is more sensitive? Use data from the graph to support your answer.',
       r'Y \quad 1A\\Y 改變約 %s V，X 只改變 1.2 V \quad 1' % sf(fB(20), 2), r'Y \quad 1A\\Y changes by about %s V while X changes by only 1.2 V \quad 1' % sf(fB(20), 2), '1A+1'),
     P(2, 3, r'解釋為何 Y 不適合量度 80 °C 至 100 °C 的溫度。', r'Explain why Y is not suitable for measuring temperatures from 80 °C to 100 °C.',
       r'在這範圍內 Y 的線圖幾乎水平，輸出只改變約 %s V \quad 1\\改變不明顯，難以分辨細小的溫度改變（不靈敏） \quad 1' % sf(fB(100) - fB(80), 1),
       r'In this range the graph of Y is nearly flat; its output changes by only about %s V \quad 1\\The change is not appreciable, so small temperature changes cannot be distinguished (insensitive) \quad 1' % sf(fB(100) - fB(80), 1), '1+1')],
    fig_zh=fig_ab('zh'), fig_en=fig_ab('en')))
assert fB(20) > 1.2 and fB(100) - fB(80) < 0.06 * 20

# PS14 難：鉑電阻與熱電偶的分辨率
dRpt = (139.1 - 100.0) / 100
dEtc = 4.10 / 100
mpt, mtc = 0.1 / dRpt, 0.01 / dEtc
Q.append(sq(3,
    r'鉑電阻溫度計在 0 °C 和 100 °C 時的電阻分別是 100.0 Ω 和 139.1 Ω，所用電阻表最小可讀出 0.1 Ω 的改變。熱電偶的冷接點保持在 0 °C，熱接點在 100 °C 時的電動勢是 4.10 mV，所用毫伏特計最小可讀出 0.01 mV 的改變。假設兩者的測溫性質都隨溫度線性改變。',
    r'A platinum resistance thermometer has resistances of 100.0 Ω at 0 °C and 139.1 Ω at 100 °C; its ohmmeter can detect a change of 0.1 Ω at the smallest. A thermocouple with its cold junction at 0 °C has an e.m.f. of 4.10 mV when the hot junction is at 100 °C; its millivoltmeter can detect a change of 0.01 mV at the smallest. Assume both thermometric properties vary linearly with temperature.',
    [P(2, 2, r'求兩個溫度計的測溫性質每 °C 的改變。', r'Find the change in the thermometric property per °C for each thermometer.',
       r'鉑：$\dfrac{139.1-100.0}{100}=%s$ Ω \quad 1A\\熱電偶：$\dfrac{4.10}{100}=%s$ mV \quad 1A' % (sf(dRpt, 3), sf(dEtc, 3)),
       r'Platinum: $\dfrac{139.1-100.0}{100}=%s$ Ω \quad 1A\\Thermocouple: $\dfrac{4.10}{100}=%s$ mV \quad 1A' % (sf(dRpt, 3), sf(dEtc, 3)), '1A+1A'),
     P(2, 3, r'求兩個溫度計各自可察覺的最小溫度改變。', r'Find the smallest temperature change that each thermometer can detect.',
       r'鉑：$\dfrac{0.1}{%s}=%s$ °C \quad 1A\\熱電偶：$\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(dRpt, 3), sf(mpt, 2), sf(dEtc, 3), sf(mtc, 2)),
       r'Platinum: $\dfrac{0.1}{%s}=%s$ °C \quad 1A\\Thermocouple: $\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(dRpt, 3), sf(mpt, 2), sf(dEtc, 3), sf(mtc, 2)), '1A+1A'),
     P(1, 2, r'在這設置下，哪一個溫度計可以分辨較小的溫度改變？', r'With these meters, which thermometer can detect a smaller temperature change?',
       r'熱電偶（%s °C $<$ %s °C） \quad 1A' % (sf(mtc, 2), sf(mpt, 2)), r'the thermocouple (%s °C $<$ %s °C) \quad 1A' % (sf(mtc, 2), sf(mpt, 2)), '1A')]))
assert mtc < mpt and sf(mtc, 2) != sf(mpt, 2)

# PS15 難：銅線設計
R0c, pc = 2.00, 0.43
R100c = R0c * (1 + pc / 100 * 100)
dRc = R0c * pc / 100
mc_ = 0.01 / dRc
Q.append(sq(3,
    r'一條銅線在 0 °C 時的電阻是 2.00 Ω，溫度每上升 1 °C，電阻增加 0 °C 時電阻的 0.43\%。一名學生把它接到最小可讀出 0.01 Ω 改變的電阻表，用作溫度計。',
    r'A copper wire has a resistance of 2.00 Ω at 0 °C. For every 1 °C rise, its resistance increases by 0.43\% of its value at 0 °C. A student connects it to an ohmmeter that can detect a change of 0.01 Ω at the smallest and uses it as a thermometer.',
    [P(2, 2, r'求銅線在 100 °C 時的電阻。', r'Find the resistance of the wire at 100 °C.',
       r'每 °C 增加 $2.00\times0.43\%%=%s$ Ω \quad 1M\\$R=2.00+%s\times100=%s$ Ω \quad 1A' % (sf(dRc, 2), sf(dRc, 2), sf(R100c, 3)),
       r'Increase per °C $=2.00\times0.43\%%=%s$ Ω \quad 1M\\$R=2.00+%s\times100=%s$ Ω \quad 1A' % (sf(dRc, 2), sf(dRc, 2), sf(R100c, 3)), '1M+1A'),
     P(1, 2, r'求這溫度計可察覺的最小溫度改變。', r'Find the smallest temperature change that this thermometer can detect.',
       r'$\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(dRc, 2), sf(mc_, 2)), r'$\dfrac{0.01}{%s}=%s$ °C \quad 1A' % (sf(dRc, 2), sf(mc_, 2)), '1A'),
     P(2, 3, r'建議如何改用銅線令溫度計更靈敏，並加以解釋。', r'Suggest how the copper wire could be changed to make the thermometer more sensitive, and explain.',
       r'改用較長（及／或較幼）的銅線 \quad 1\\0 °C 時的電阻較大，同樣百分率的改變令每 °C 的電阻改變較大，電阻表較易察覺 \quad 1',
       r'Use a longer (and/or thinner) copper wire \quad 1\\Its resistance at 0 °C is larger, so the same percentage change gives a larger change in ohms per °C, which is easier for the ohmmeter to detect \quad 1', '1+1')]))
assert abs(R100c - 2.86) < 1e-9

# ---------- S（10） ----------
Q.append(s(1, 2, 2,
    r'一條銅線的電阻在 20 °C 時是 25.0 Ω，在 60 °C 時是 28.9 Ω。求溫度每上升 1 °C 銅線電阻的平均增加。',
    r'The resistance of a copper wire is 25.0 Ω at 20 °C and 28.9 Ω at 60 °C. Find the average increase in its resistance for every 1 °C rise.',
    r'$\dfrac{28.9-25.0}{60-20}$ \quad 1M\\$=%s$ Ω per °C \quad 1A' % sf(3.9 / 40, 3), r'$\dfrac{28.9-25.0}{60-20}$ \quad 1M\\$=%s$ Ω per °C \quad 1A' % sf(3.9 / 40, 3)))

Q.append(s(1, 2, 2,
    r'一個熱電偶的冷接點保持在 0 °C。熱接點的溫度每高 1 °C，電動勢便增加 0.041 mV。求熱接點在 250 °C 時的電動勢。',
    r'The cold junction of a thermocouple is kept at 0 °C. For every 1 °C rise in the temperature of the hot junction, the e.m.f. increases by 0.041 mV. Find the e.m.f. when the hot junction is at 250 °C.',
    r'$E=0.041\times(250-0)$ \quad 1M\\$=%s$ mV \quad 1A' % sf(0.041 * 250, 3), r'$E=0.041\times(250-0)$ \quad 1M\\$=%s$ mV \quad 1A' % sf(0.041 * 250, 3)))

Q.append(s(1, 2, 2,
    r'一支溫度計的液柱每 1 °C 上升 0.24 cm。當溫度由 18 °C 升至 33 °C 時，液柱上升了多少？',
    r'The liquid column of a thermometer rises by 0.24 cm for every 1 °C. By how much does the column rise when the temperature increases from 18 °C to 33 °C?',
    r'$0.24\times(33-18)$ \quad 1M\\$=%s$ cm \quad 1A' % sf(0.24 * 15, 2), r'$0.24\times(33-18)$ \quad 1M\\$=%s$ cm \quad 1A' % sf(0.24 * 15, 2)))

p45 = 80.0 + 0.293 * 45
Q.append(s(2, 2, 3,
    r'一個定容氣體溫度計內的氣體在 0 °C 時的壓強是 80.0 kPa，溫度每上升 1 °C，壓強增加 0.293 kPa。求 45 °C 時的壓強。',
    r'The gas in a constant-volume gas thermometer has a pressure of 80.0 kPa at 0 °C. For every 1 °C rise, the pressure increases by 0.293 kPa. Find the pressure at 45 °C.',
    r'$p=80.0+0.293\times45$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p45, 3), r'$p=80.0+0.293\times45$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p45, 3)))

Q.append(s(2, 2, 3,
    r'一個熱敏電阻器的電阻在 10 °C 時是 8.0 k$\Omega$，在 30 °C 時是 5.0 k$\Omega$。求這段溫度範圍內電阻每 °C 的平均改變，以及電阻改變的百分率。',
    r'The resistance of a thermistor is 8.0 k$\Omega$ at 10 °C and 5.0 k$\Omega$ at 30 °C. Find the average change in resistance per °C over this range and the percentage change in resistance.',
    r'$\dfrac{5.0-8.0}{30-10}=-0.15$ k$\Omega$ per °C（每 °C 減少 0.15 k$\Omega$） \quad 1A\\$\dfrac{8.0-5.0}{8.0}\times100\%%=%s\%%$（減少） \quad 1A' % sf(3 / 8 * 100, 3),
    r'$\dfrac{5.0-8.0}{30-10}=-0.15$ k$\Omega$ per °C (a decrease of 0.15 k$\Omega$ per °C) \quad 1A\\$\dfrac{8.0-5.0}{8.0}\times100\%%=%s\%%$ (decrease) \quad 1A' % sf(3 / 8 * 100, 3)))

Q.append(s(2, 2, 3,
    r'溫度由 0 °C 升至 100 °C 時，溫度計 A 的液柱增長 18.0 cm，溫度計 B 的液柱增長 12.0 cm。求兩者每 °C 的液柱增長，並說明哪一支較靈敏。',
    r'When the temperature rises from 0 °C to 100 °C, the liquid column of thermometer A lengthens by 18.0 cm and that of thermometer B by 12.0 cm. Find the increase in length per °C for each, and state which is more sensitive.',
    r'A：0.180 cm per °C；B：0.120 cm per °C \quad 1A\\A 較靈敏（每 °C 改變較大） \quad 1A', r'A: 0.180 cm per °C; B: 0.120 cm per °C \quad 1A\\A is more sensitive (larger change per °C) \quad 1A'))

Q.append(s(2, 2, 3,
    r'一支溫度計的液柱每 1 °C 上升 1.6 mm。若讀數時最小可分辨 0.5 mm 的液柱長度改變，這溫度計可分辨的最小溫度改變是多少？',
    r'The liquid column of a thermometer rises by 1.6 mm for every 1 °C. If a change in column length of 0.5 mm can just be detected, what is the smallest temperature change that this thermometer can detect?',
    r'$\dfrac{0.5}{1.6}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(0.5 / 1.6, 2), r'$\dfrac{0.5}{1.6}$ \quad 1M\\$=%s$ °C \quad 1A' % sf(0.5 / 1.6, 2)))

dth = 3.28 / 0.041
Q.append(s(2, 2, 3,
    r'一個熱電偶的電動勢與兩個接點的溫度差成正比，溫度差每 1 °C 產生 0.041 mV。冷接點的溫度是 20 °C，毫伏特計讀數是 3.28 mV。求熱接點的溫度。',
    r'The e.m.f. of a thermocouple is directly proportional to the temperature difference between its junctions, giving 0.041 mV per 1 °C. The cold junction is at 20 °C and the millivoltmeter reads 3.28 mV. Find the temperature of the hot junction.',
    r'溫度差 $=\dfrac{3.28}{0.041}=%s$ °C \quad 1M\\熱接點 $=20+%s=%s$ °C \quad 1A' % (g(round(dth, 6)), g(round(dth, 6)), g(round(20 + dth, 6))),
    r'Temperature difference $=\dfrac{3.28}{0.041}=%s$ °C \quad 1M\\Hot junction $=20+%s=%s$ °C \quad 1A' % (g(round(dth, 6)), g(round(dth, 6)), g(round(20 + dth, 6)))))
assert abs(dth - 80) < 1e-9

R300 = 100 * (1 + 0.00385 * 300)
Q.append(s(3, 3, 4,
    r'一個鉑電阻溫度計的電阻 $R$（單位：Ω）與溫度 $\theta$（單位：°C）的關係為 $R=100(1+0.00385\theta)$。求 300 °C 時的電阻；若電阻表最小可讀出 0.05 Ω 的改變，求可察覺的最小溫度改變。',
    r'The resistance $R$ (in Ω) of a platinum resistance thermometer is related to the temperature $\theta$ (in °C) by $R=100(1+0.00385\theta)$. Find the resistance at 300 °C. If the ohmmeter can detect a change of 0.05 Ω at the smallest, find the smallest temperature change that can be detected.',
    r'$R=100(1+0.00385\times300)=%s$ Ω \quad 1A\\每 °C 改變 $100\times0.00385=0.385$ Ω \quad 1M\\$\dfrac{0.05}{0.385}=%s$ °C \quad 1A' % (sf(R300, 4), sf(0.05 / 0.385, 2)),
    r'$R=100(1+0.00385\times300)=%s$ Ω \quad 1A\\Change per °C $=100\times0.00385=0.385$ Ω \quad 1M\\$\dfrac{0.05}{0.385}=%s$ °C \quad 1A' % (sf(R300, 4), sf(0.05 / 0.385, 2))))

p80 = 96.0 * K(80) / K(20)
Q.append(s(3, 3, 4,
    r'一個定容氣體溫度計內氣體的壓強與它的開爾文溫度成正比。在 20 °C 時氣體的壓強是 96.0 kPa。求 80 °C 時氣體的壓強。',
    r'The pressure of the gas in a constant-volume gas thermometer is directly proportional to its Kelvin temperature. At 20 °C the pressure is 96.0 kPa. Find the pressure at 80 °C.',
    r'$T_1=293$ K，$T_2=353$ K \quad 1M\\$p_2=96.0\times\dfrac{353}{293}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p80, 3),
    r'$T_1=293$ K, $T_2=353$ K \quad 1M\\$p_2=96.0\times\dfrac{353}{293}$ \quad 1M\\$=%s$ kPa \quad 1A' % sf(p80, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    for t in ('temp', 'prop'):
        assert (cnt[(t, 'MC')], cnt[(t, 'SQ')], cnt[(t, 'S')]) == (25, 15, 10), (t, cnt)
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    return dd, ans


_selfcheck()
