# A4 新題（批次 A4-b2）：比潛熱；加熱及冷卻曲線
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'latent': {'zh': '比潛熱', 'en': 'Specific latent heat'},
          'curve': {'zh': '加熱及冷卻曲線', 'en': 'Heating and cooling curves'}}
T = 'latent'

LF, LV, CW, CI = 3.34e5, 2.26e6, 4200, 2100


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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def E(x, n=3, u='J'):
    """能量等數值：$a\\times10^{b}$ J。"""
    return r'$%s$ %s' % (sci(x, n), u) if u else r'$%s$' % sci(x, n)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def gt(x):
    """刻度數字（負號用 $-$）。"""
    s = g(x)
    return r'$-$' + s[1:] if s.startswith('-') else s


UC = r'J kg$^{-1}$ °C$^{-1}$'
UL = r'J kg$^{-1}$'
LFs = r'$3.34\times10^{5}$ J kg$^{-1}$'
LVs = r'$2.26\times10^{6}$ J kg$^{-1}$'
GLF = (r'冰的熔解比潛熱 = ' + LFs, r'specific latent heat of fusion of ice = ' + LFs)
GLV = (r'水的汽化比潛熱 = ' + LVs, r'specific latent heat of vaporization of water = ' + LVs)
GCW = (r'水的比熱容量 = 4200 ' + UC, r'specific heat capacity of water = 4200 ' + UC)


def given(*items):
    """題末「已知：…」。"""
    return ('\\par 已知：' + '；'.join(i[0] for i in items) + '。',
            '\\par Given: ' + '; '.join(i[1] for i in items) + '.')


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=0.6, minor=5, labels=(), ymin=0, xev=1, yev=1,
          guides=(), pts=(), xmin=0):
    """方格線圖：兩軸每主刻度間距同為 u cm（正方形方格），每主格分 minor 小格。
    xev / yev：每隔幾個主刻度標一次數字。guides：[(x, y)] 由點到兩軸畫虛線。"""
    nx, ny = round((xmax - xmin) / xmaj), round((ymax - ymin) / ymaj)
    X = lambda v: (v - xmin) / xmaj * u
    Y = lambda v: (v - ymin) / ymaj * u
    b = PIC
    st = u / minor
    b += r'\draw[gray!30,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (st, nx * u, ny * u)
    b += r'\draw[gray!65,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u, nx * u, ny * u)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * u + 0.45, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u + 0.45, ylab)
    for i in range(1, nx + 1):
        if i % xev == 0:
            b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,font=\footnotesize] {%s};' % (i * u, gt(xmin + i * xmaj))
    for j in range(1, ny + 1):
        if j % yev == 0:
            b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,font=\footnotesize] {%s};' % (j * u, gt(ymin + j * ymaj))
    if xmin == 0 and ymin == 0:
        b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    else:
        b += r'\node[below,font=\footnotesize] at (0,-0.02) {%s};' % g(xmin)
        b += r'\node[left,font=\footnotesize] at (-0.02,0) {%s};' % gt(ymin)
    for x, y in guides:
        b += r'\draw[dashed,line width=0.4pt] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(x), X(x), Y(y), Y(y))
    for pts_, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts_))
    for x, y in pts:
        b += r'\draw[line width=0.5pt] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % (
            (X(x), Y(y)) * 4)
    for x, y, t, pos in labels:
        b += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + END


def table(rows, hw=2.6, cw=1.5, rh=0.62, widths=None):
    """rows: [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1])
    ws = widths or [cw] * ncol
    Wd = hw + sum(ws)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    x = hw
    xs = []
    for c in range(ncol):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        xs.append(x + ws[c] / 2)
        x += ws[c]
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (xs[c], y, v)
    return b + END


def beaker(x, y, w, h, lev, fill='gray!15'):
    s = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + w, y + lev)
    s += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + h, x, y, x + w, y, x + w, y + h)
    s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + lev, x + w, y + lev)
    return s


def heater_rod(x, y0, y1, w=0.28):
    """浸沒式電熱器（直棒），兩條引線向上。"""
    s = r'\draw[line width=0.8pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y0, x + w / 2, y1)
    return s


WD = {'zh': {'water': '水', 'heater': '浸沒式電熱器', 'jm': '焦耳計', 'supply': '接電源', 'bal': '電子秤',
             'ice': '冰', 'box': '冷凍箱', 'food': '食物', 'choc': '朱古力', 'hot': '電熱板', 'bowl': '金屬碗',
             'flask': '燒瓶', 'cond': '冷凝管', 'dist': '蒸餾水', 'cold': '冷水', 'ln2': '液態氮', 'dewar': '真空保溫瓶',
             'steam': '蒸氣', 'lid': '蓋', 'pan': '電熱盤', 'solder': '焊錫', 'iron': '電烙鐵', 'liquid': '液體',
             'insul': '隔熱物料', 'reading': '讀數'},
      'en': {'water': 'water', 'heater': 'immersion heater', 'jm': 'joulemeter', 'supply': 'to power supply', 'bal': 'electronic balance',
             'ice': 'ice', 'box': 'cool box', 'food': 'food', 'choc': 'chocolate', 'hot': 'hot plate', 'bowl': 'metal bowl',
             'flask': 'flask', 'cond': 'condenser', 'dist': 'distilled water', 'cold': 'cold water', 'ln2': 'liquid nitrogen',
             'dewar': 'vacuum flask', 'steam': 'steam', 'lid': 'lid', 'pan': 'heating plate', 'solder': 'solder',
             'iron': 'soldering iron', 'liquid': 'liquid', 'insul': 'insulation', 'reading': 'reading'}}


def fig_balance(L, reading='', lab_liq='water'):
    """電子秤上的燒杯，浸沒式電熱器接焦耳計。"""
    t = WD[L]
    b = PIC
    b += r'\draw[line width=0.8pt,fill=gray!10] (-0.6,-0.7) rectangle (3.6,0); \draw[line width=0.6pt,fill=white] (2.2,-0.55) rectangle (3.4,-0.15);'
    if reading:
        b += r'\node[font=\footnotesize] at (2.8,-0.35) {%s};' % reading
    b += r'\node[left,font=\footnotesize] at (2.15,-0.35) {%s};' % t['bal']
    b += beaker(0.2, 0, 2.6, 2.0, 1.5)
    b += heater_rod(1.0, 0.3, 2.7)
    b += r'\draw[line width=0.6pt] (0.95,2.7) -- (0.95,3.4) -- (3.8,3.4) (1.05,2.7) -- (1.05,3.25) -- (3.8,3.25);'
    b += r'\draw[line width=0.8pt,fill=white] (3.8,3.0) rectangle (5.6,3.65); \node at (4.7,3.325) {%s};' % t['jm']
    b += r'\draw[line width=0.6pt] (5.6,3.4) -- (6.0,3.4) (5.6,3.25) -- (6.0,3.25); \node[right,font=\footnotesize] at (6.0,3.325) {%s};' % t['supply']
    b += r'\draw[gray] (0.86,2.3) -- (-0.4,2.7) node[left,black,font=\footnotesize] {%s};' % t['heater']
    b += r'\draw[gray] (2.2,1.0) -- (3.3,1.3) node[right,black,font=\footnotesize] {%s};' % t[lab_liq]
    for i, xx in enumerate((1.6, 2.1)):
        b += r'\draw[line width=0.5pt,gray] (%.2f,1.6) .. controls (%.2f,1.9) and (%.2f,2.0) .. (%.2f,2.3);' % (xx, xx - 0.15, xx + 0.15, xx)
    return b + END


def fig_choc(L):
    """電熱板上的金屬碗，碗內固態朱古力及溫度計。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt,fill=gray!30] (-0.2,-0.4) rectangle (3.2,0);'
    b += r'\node[right,font=\footnotesize] at (3.3,-0.2) {%s};' % t['hot']
    b += r'\draw[line width=0.8pt,fill=white] (0,1.4) .. controls (0,0.3) and (0.6,0) .. (1.5,0) .. controls (2.4,0) and (3.0,0.3) .. (3.0,1.4);'
    for (x, y) in ((0.6, 0.5), (1.0, 0.3), (1.5, 0.3), (2.45, 0.5), (0.95, 0.75), (1.45, 0.75)):
        b += r'\draw[fill=gray!60,line width=0.4pt] (%.2f,%.2f) rectangle ++(0.32,0.2);' % (x - 0.16, y - 0.1)
    b += thermometer(2.0, 0.4, 2.4, 0.45)
    b += r'\draw[gray] (2.6,0.9) -- (3.4,1.3) node[right,black,font=\footnotesize] {%s};' % t['choc']
    b += r'\draw[gray] (0.1,1.2) -- (-0.5,1.6) node[left,black,font=\footnotesize] {%s};' % t['bowl']
    return b + END


def fig_coolbox(L):
    """冷凍箱：底部冰，上方食物，壁有隔熱物料。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt,fill=gray!25] (0,0) rectangle (4.0,2.6); \fill[white] (0.25,0.25) rectangle (3.75,2.35);'
    b += r'\draw[line width=0.8pt,fill=gray!40] (-0.1,2.6) rectangle (4.1,2.85);'
    for i in range(6):
        b += r'\draw[fill=gray!8,line width=0.5pt] (%.2f,0.3) rectangle ++(0.5,0.45);' % (0.35 + i * 0.57)
    b += r'\draw[line width=0.6pt,fill=gray!50] (0.6,0.8) rectangle (1.8,1.5) (2.2,0.8) rectangle (3.3,1.7);'
    b += r'\node[right,font=\footnotesize] at (4.2,0.5) {%s};' % (t['ice'] + ' 0 °C')
    b += r'\draw[gray] (3.7,0.5) -- (4.2,0.5);'
    b += r'\draw[gray] (3.0,1.4) -- (4.3,1.6) node[right,black,font=\footnotesize] {%s};' % t['food']
    b += r'\draw[gray] (3.9,2.2) -- (4.3,2.3) node[right,black,font=\footnotesize] {%s};' % t['insul']
    b += r'\node[above] at (2.0,2.85) {%s};' % t['box']
    return b + END


def fig_distiller(L):
    """蒸餾器：電熱鍋內的水沸騰，蒸氣經冷凝管，蒸餾水滴入燒杯。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt,fill=white] (0,0) rectangle (2.2,1.9); \fill[gray!15] (0.03,0.03) rectangle (2.17,1.0); \draw[line width=0.4pt] (0,1.0) -- (2.2,1.0);'
    b += r'\draw[line width=0.8pt,fill=gray!40] (-0.1,1.9) rectangle (2.3,2.05);'
    b += r'\draw[line width=0.6pt] (0.3,0.25) -- (1.9,0.25);'
    for xx in (0.7, 1.1, 1.5):
        b += r'\draw[line width=0.5pt,gray] (%.2f,1.1) .. controls (%.2f,1.35) and (%.2f,1.45) .. (%.2f,1.7);' % (xx, xx - 0.12, xx + 0.12, xx)
    b += r'\draw[line width=0.8pt] (1.6,2.05) -- (1.6,2.6) -- (4.6,1.9) -- (4.6,1.2) (1.85,2.05) -- (1.85,2.45) -- (4.4,1.86) -- (4.4,1.2);'
    b += r'\draw[line width=0.6pt,fill=gray!10] (2.5,2.12) -- (3.9,1.79) -- (3.9,2.28) -- (2.5,2.61) -- cycle;'
    b += beaker(3.9, 0, 1.2, 1.1, 0.4)
    b += r'\fill[gray] (4.5,0.95) circle (0.05) (4.5,0.7) circle (0.05);'
    b += r'\node[below,font=\footnotesize] at (1.1,-0.05) {%s};' % t['pan']
    b += r'\draw[gray] (1.0,0.6) -- (-0.4,0.6) node[left,black,font=\footnotesize] {%s};' % t['water']
    b += r'\draw[gray] (3.2,2.45) -- (3.4,3.0) node[above,black,font=\footnotesize] {%s};' % t['cond']
    b += r'\node[below,font=\footnotesize] at (4.5,-0.05) {%s};' % t['dist']
    return b + END


def fig_dewar(L, reading=''):
    """電子秤上盛液態氮的真空保溫瓶（不加蓋）。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt,fill=gray!10] (-0.6,-0.7) rectangle (3.4,0); \draw[line width=0.6pt,fill=white] (2.0,-0.55) rectangle (3.2,-0.15);'
    if reading:
        b += r'\node[font=\footnotesize] at (2.6,-0.35) {%s};' % reading
    b += r'\node[left,font=\footnotesize] at (1.95,-0.35) {%s};' % t['bal']
    b += r'\draw[line width=0.8pt] (0.2,2.4) -- (0.2,0.0) -- (2.4,0.0) -- (2.4,2.4);'
    b += r'\draw[line width=0.6pt] (0.4,2.4) -- (0.4,0.2) -- (2.2,0.2) -- (2.2,2.4) (0.2,2.4) -- (0.4,2.4) (2.2,2.4) -- (2.4,2.4);'
    b += r'\fill[gray!15] (0.42,0.22) rectangle (2.18,1.6); \draw[line width=0.4pt] (0.4,1.6) -- (2.2,1.6);'
    for xx in (0.9, 1.3, 1.7):
        b += r'\draw[line width=0.5pt,gray] (%.2f,1.7) .. controls (%.2f,2.1) and (%.2f,2.3) .. (%.2f,2.8);' % (xx, xx - 0.15, xx + 0.15, xx)
    b += r'\draw[gray] (1.3,1.0) -- (2.9,1.3) node[right,black,font=\footnotesize] {%s};' % t['ln2']
    b += r'\draw[gray] (2.4,2.1) -- (2.9,2.3) node[right,black,font=\footnotesize] {%s};' % t['dewar']
    return b + END


def fig_iron(L):
    """電烙鐵頭熔化焊錫線。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt,fill=gray!30] (0,0.6) -- (1.2,0.75) -- (1.2,1.05) -- (0,1.2) -- cycle;'
    b += r'\draw[line width=0.8pt,fill=white] (1.2,0.7) rectangle (3.0,1.1); \draw[line width=0.8pt,fill=gray!60] (3.0,0.62) rectangle (5.2,1.18);'
    b += r'\draw[line width=1.6pt,gray] (-0.2,2.0) .. controls (0.1,1.6) .. (0.05,0.95);'
    b += r'\fill[gray!70] (0.05,0.62) ellipse (0.18 and 0.08);'
    b += r'\draw[line width=0.8pt] (-1.0,0.5) -- (1.6,0.5);'
    b += r'\node[above,font=\footnotesize] at (4.1,1.2) {%s};' % t['iron']
    b += r'\draw[gray] (-0.15,1.85) -- (-0.8,2.1) node[left,black,font=\footnotesize] {%s};' % t['solder']
    return b + END


def fig_steam(L):
    """蒸爐：鍋內沸水，蒸氣上升到放在架上的包點。"""
    t = WD[L]
    b = PIC + r'\draw[line width=0.8pt] (0,2.6) -- (0,0) -- (3.4,0) -- (3.4,2.6); \draw[line width=0.8pt,fill=gray!40] (-0.15,2.6) rectangle (3.55,2.78);'
    b += r'\fill[gray!15] (0.03,0.03) rectangle (3.37,0.7); \draw[line width=0.4pt] (0,0.7) -- (3.4,0.7);'
    b += r'\draw[line width=0.8pt] (0,1.3) -- (3.4,1.3);'
    for x in (0.4, 1.3, 2.2):
        b += r'\draw[line width=0.6pt,fill=white] (%.2f,1.3) arc[start angle=180,end angle=0,radius=0.38];' % x
    for xx in (0.7, 1.7, 2.7):
        b += r'\draw[line width=0.5pt,gray,-{Stealth[length=1.4mm]}] (%.2f,0.75) .. controls (%.2f,0.95) and (%.2f,1.05) .. (%.2f,1.25);' % (xx, xx - 0.1, xx + 0.1, xx)
    b += r'\draw[gray] (3.2,0.35) -- (3.9,0.35) node[right,black,font=\footnotesize] {%s};' % (t['water'] + ' 100 °C')
    b += r'\draw[gray] (2.85,1.0) -- (3.9,1.0) node[right,black,font=\footnotesize] {%s};' % (t['steam'] + ' 100 °C')
    return b + END


CHECK = []
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(4402)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


Q = []
NUM = {}   # 數值自檢：NUM[名] = (程式計算值, 人手核對值)

# =====================================================================
# 課題 latent：比潛熱
# =====================================================================
T = 'latent'
gz, ge = given(GLF)
vz, ve = given(GLV)

# ---------- MC（33）：易 10、中 16、難 7 ----------
# L1 易：熔解比潛熱定義
Q.append(mc(1,
    r'某物質的熔解比潛熱是指',
    r'The specific latent heat of fusion of a substance is',
    ('把 1 kg 該物質由固態變成液態而溫度不變所需的能量', 'the energy needed to change 1 kg of the substance from solid to liquid without a change in temperature'),
    [('把 1 kg 該物質的溫度升高 1 °C 所需的能量', 'the energy needed to raise the temperature of 1 kg of the substance by 1 °C'),
     ('把該物質全部由固態變成液態所需的能量', 'the energy needed to change all of the substance from solid to liquid'),
     ('把 1 kg 該物質由液態變成氣態而溫度不變所需的能量', 'the energy needed to change 1 kg of the substance from liquid to gas without a change in temperature')],
    r'熔解比潛熱：每 1 kg 物質在熔點由固態變成液態（溫度不變）所需的能量。@1 是比熱容量的定義；@2 沒有指明「每 1 kg」，那是潛熱而非比潛熱；@3 是汽化比潛熱。',
    r'Specific latent heat of fusion: the energy needed to change 1 kg of a substance from solid to liquid at its melting point without a change in temperature. @1 is the definition of specific heat capacity; @2 does not refer to 1 kg, so it is latent heat, not specific latent heat; @3 is the specific latent heat of vaporization.'))

# L2 易：單位
Q.append(mc(1,
    r'比潛熱的單位是',
    r'The unit of specific latent heat is',
    r'J kg$^{-1}$',
    [r'J kg$^{-1}$ °C$^{-1}$', r'J °C$^{-1}$', r'J kg'],
    r'由 $Q=ml$，$l=\dfrac{Q}{m}$，單位是 J kg$^{-1}$。@1 是比熱容量的單位；@2 是熱容量的單位；@3 把 J 乘以 kg，次序弄錯。',
    r'From $Q=ml$, $l=\dfrac{Q}{m}$, so the unit is J kg$^{-1}$. @1 is the unit of specific heat capacity; @2 is the unit of heat capacity; @3 multiplies by kg instead of dividing.'))

# L3 易：熔冰能量
m3 = 0.45
Q3 = m3 * LF
NUM['L3'] = (Q3, 150300)
Q.append(mc(1,
    r'冰格內有 0.45 kg、0 °C 的冰。把這些冰全部熔成 0 °C 的水，所需的能量是多少？' + gz,
    r'An ice tray contains 0.45 kg of ice at 0 °C. How much energy is needed to melt all the ice into water at 0 °C?' + ge,
    E(Q3), [E(450 * LF), E(LF / m3), E(m3 * LV)],
    r'$Q=ml=0.45\times3.34\times10^{5}=%s$ J。@1：把 0.45 kg 當作 450（g）；@2：錯用 $Q=\dfrac{l}{m}$；@3：錯用汽化比潛熱。' % sci(Q3),
    r'$Q=ml=0.45\times3.34\times10^{5}=%s$ J. @1: 450 (grams) used instead of 0.45 kg; @2: wrongly used $Q=\dfrac{l}{m}$; @3: the specific latent heat of vaporization was used.' % sci(Q3)))

# L4 易：汽化能量（g 轉 kg）
m4 = 0.080
Q4 = m4 * LV
NUM['L4'] = (Q4, 180800)
Q.append(mc(1,
    r'一個電熱水煲令水在 100 °C 沸騰，有 80 g 的水變成 100 °C 的蒸氣。這些水吸收了多少能量？' + vz,
    r'An electric kettle keeps water boiling at 100 °C, and 80 g of water changes into steam at 100 °C. How much energy is absorbed by this water?' + ve,
    E(Q4), [E(80 * LV), E(m4 * LF), E(LV / m4)],
    r'$Q=ml=0.080\times2.26\times10^{6}=%s$ J。@1：沒有把 80 g 轉為 0.080 kg；@2：錯用冰的熔解比潛熱；@3：錯用 $\dfrac{l}{m}$。' % sci(Q4),
    r'$Q=ml=0.080\times2.26\times10^{6}=%s$ J. @1: 80 g was not converted to 0.080 kg; @2: the specific latent heat of fusion of ice was used; @3: wrongly used $\dfrac{l}{m}$.' % sci(Q4)))

# L5 易：蒸氣凝結放出能量
m5 = 0.012
Q5 = m5 * LV
Q.append(mc(1,
    r'一部咖啡機把 12 g、100 °C 的蒸氣噴入牛奶中，蒸氣全部凝結成 100 °C 的水。蒸氣放出多少能量？' + vz,
    r'A coffee machine blows 12 g of steam at 100 °C into some milk. All the steam condenses into water at 100 °C. How much energy is released by the steam?' + ve,
    E(Q5), [E(m5 * LF), E(12 * LV), E(m5 * CW * 100)],
    r'凝結時放出的能量 $=ml=0.012\times2.26\times10^{6}=%s$ J。@1：錯用熔解比潛熱；@2：沒有把 g 轉為 kg；@3：錯用 $mc\Delta T$（凝結時溫度不變，不可用 $\Delta T$）。' % sci(Q5),
    r'Energy released on condensing $=ml=0.012\times2.26\times10^{6}=%s$ J. @1: the latent heat of fusion was used; @2: grams were not converted to kg; @3: wrongly used $mc\Delta T$ (the temperature does not change during condensation, so $\Delta T$ cannot be used).' % sci(Q5)))

# L6 易：鉛凝固
lPb, m6 = 2.5e4, 1.6
Q6 = m6 * lPb
Q.append(mc(1,
    r'把 1.6 kg、處於熔點的熔融鉛倒入模具，鉛全部凝固，溫度仍然是熔點。鉛放出多少能量？（鉛的熔解比潛熱 = $2.5\times10^{4}$ J kg$^{-1}$）',
    r'1.6 kg of molten lead at its melting point is poured into a mould. All the lead solidifies and its temperature remains at the melting point. How much energy is released by the lead? (Specific latent heat of fusion of lead = $2.5\times10^{4}$ J kg$^{-1}$)',
    E(Q6, 2), [E(lPb / m6, 3), E(1600 * lPb, 2), E(lPb, 2)],
    r'$Q=ml=1.6\times2.5\times10^{4}=%s$ J。@1：錯用 $\dfrac{l}{m}$；@2：把 1.6 kg 當作 1600；@3：只寫出 1 kg 鉛放出的能量，沒有乘以質量。' % sci(Q6, 2),
    r'$Q=ml=1.6\times2.5\times10^{4}=%s$ J. @1: wrongly used $\dfrac{l}{m}$; @2: 1.6 kg was taken as 1600; @3: this is the energy for 1 kg only; it was not multiplied by the mass.' % sci(Q6, 2)))

# L7 易：凝固放出的能量來自哪裏
Q.append(mc(1,
    r'一些液態蠟在其凝固點凝固，期間溫度保持不變，並放出能量。這些能量主要來自',
    r'Some liquid wax solidifies at its freezing point. Its temperature stays constant and it releases energy. This energy mainly comes from',
    ('分子勢能的減少', 'a decrease in the potential energy of the molecules'),
    [('分子平均動能的減少', 'a decrease in the average kinetic energy of the molecules'),
     ('分子數目的減少', 'a decrease in the number of molecules'),
     ('分子勢能的增加', 'an increase in the potential energy of the molecules')],
    r'溫度不變，所以分子的平均動能不變；凝固時分子靠近並被吸引力束縛，分子勢能減少，減少的能量以潛熱放出。@1：溫度不變，平均動能不變；@2：分子數目不變；@3：勢能增加會吸收能量（熔解時才是這樣）。',
    r'The temperature is constant, so the average KE of the molecules does not change. On solidifying, the molecules come closer and are bound by attractive forces, so their PE decreases and this energy is released as latent heat. @1: constant temperature means constant average KE; @2: the number of molecules does not change; @3: an increase in PE would require absorbing energy (as in melting).'))

# L8 易：比潛熱與甚麼有關
Q.append(mc(1,
    r'下列哪一項會影響某物質的熔解比潛熱的數值？',
    r'Which of the following affects the value of the specific latent heat of fusion of a substance?',
    ('物質的種類', 'the kind of substance'),
    [('物質的質量', 'the mass of the substance'),
     ('加熱器的功率', 'the power of the heater'),
     ('物質熔化所需的時間', 'the time taken for the substance to melt')],
    r'比潛熱是物質的特性，只與物質的種類（及物態改變的種類）有關。質量愈大，所需的潛熱 $Q=ml$ 愈多，但 $l$ 不變（@1）；加熱器功率及熔化時間只影響熔化的快慢（@2、@3）。',
    r'Specific latent heat is a property of the substance; it depends only on the kind of substance (and the type of change of state). A larger mass needs more latent heat $Q=ml$, but $l$ is unchanged (@1); the heater power and the melting time only affect how fast it melts (@2, @3).'))

# L9 易：逆向求質量
Q9 = 5.01e4
m9 = Q9 / LF
NUM['L9'] = (m9, 0.15)
Q.append(mc(1,
    r'把 $5.01\times10^{4}$ J 的能量供給一大堆 0 °C 的冰，有多少冰會熔化？假設沒有能量損失。' + gz,
    r'$5.01\times10^{4}$ J of energy is supplied to a large pile of ice at 0 °C. What mass of ice melts? Assume no energy loss.' + ge,
    r'%s kg' % sf(m9, 3), [r'%s kg' % sf(m9 / 10, 3), r'%s kg' % sf(LF / Q9, 3), r'%s kg' % sf(Q9 / LV, 3)],
    r'$m=\dfrac{Q}{l}=\dfrac{5.01\times10^{4}}{3.34\times10^{5}}=%s$ kg。@1：數量級弄錯；@2：錯用 $\dfrac{l}{Q}$；@3：錯用汽化比潛熱。' % sf(m9, 3),
    r'$m=\dfrac{Q}{l}=\dfrac{5.01\times10^{4}}{3.34\times10^{5}}=%s$ kg. @1: wrong power of ten; @2: wrongly used $\dfrac{l}{Q}$; @3: the latent heat of vaporization was used.' % sf(m9, 3)))

# L10 易：水煲沸騰 2 分鐘
P10, t10 = 1200, 2.5 * 60
m10 = P10 * t10 / LV
Q.append(mc(1,
    r'一個 1200 W 的電熱水煲內的水已在 100 °C 沸騰。水煲再開動 2.5 分鐘，有多少水變成蒸氣？假設電熱器的能量全部被水吸收。' + vz,
    r'The water in a 1200 W electric kettle is already boiling at 100 °C. The kettle is left on for another 2.5 minutes. What mass of water changes into steam? Assume all the energy from the heater is absorbed by the water.' + ve,
    r'%s kg' % sf(m10, 3), [r'%s kg' % sf(P10 * 2.5 / LV, 3), r'%s kg' % sf(P10 * t10 / LF, 3), r'%s kg' % sf(LV / (P10 * t10), 3)],
    r'$Pt=ml$：$m=\dfrac{1200\times(2.5\times60)}{2.26\times10^{6}}=%s$ kg。@1：時間沒有換成秒；@2：錯用熔解比潛熱；@3：把式子倒轉了。' % sf(m10, 3),
    r'$Pt=ml$: $m=\dfrac{1200\times(2.5\times60)}{2.26\times10^{6}}=%s$ kg. @1: time not converted to seconds; @2: the latent heat of fusion was used; @3: the expression was inverted.' % sf(m10, 3)))

# ---- 中 16 ----
# L11 中：lv > lf 的原因
Q.append(mc(2,
    r'水的汽化比潛熱比冰的熔解比潛熱大得多。下列哪一項是主要原因？',
    r'The specific latent heat of vaporization of water is much larger than the specific latent heat of fusion of ice. Which of the following is the main reason?',
    ('汽化時分子要完全分開至相距很遠，須克服分子間的吸引力所做的功多得多', 'During vaporization the molecules must be separated far apart, so much more work must be done against the intermolecular attractive forces.'),
    [('沸騰時水的溫度比熔化時高，分子的平均動能增加較多', 'Water boils at a higher temperature than ice melts, so the average KE of the molecules increases more.'),
     ('水蒸氣的分子比水分子大', 'Molecules of steam are larger than molecules of water.'),
     ('冰熔化時分子之間的距離不變', 'The separation between the molecules does not change when ice melts.')],
    r'熔化時分子只是稍為鬆開，間距變化很小；汽化時分子要完全分開，勢能增加多得多（還要推開外面的大氣）。@1：物態改變時溫度不變，潛熱不是用來增加動能；@2：分子大小不變；@3：熔化時間距也有少許改變，而且這不是比較兩者的原因。',
    r'On melting the molecules are only loosened slightly; on vaporization they must be separated completely, so their PE increases much more (and work is also done pushing back the atmosphere). @1: the temperature is constant during a change of state, so latent heat does not increase KE; @2: the size of the molecules does not change; @3: the separation does change slightly on melting, and this does not explain the comparison.'))

# L12 中：冰格結冰時間
P12, m12 = 20, 0.15
t12 = m12 * LF / P12
NUM['L12'] = (t12 / 60, 41.75)
Q.append(mc(2,
    r'冰格內有 0.15 kg、0 °C 的水。雪櫃的冷凍格以 20 W 的恆定速率從水中移走能量。這些水要多久才全部結成冰？' + gz,
    r'An ice tray contains 0.15 kg of water at 0 °C. The freezer of a refrigerator removes energy from the water at a constant rate of 20 W. How long does it take for all the water to freeze?' + ge,
    r'%s min' % sf(t12 / 60, 3), [r'%s min' % sf(m12 * LV / P12 / 60, 3), r'%s min' % sf(t12, 3), r'%s min' % sf(150 * LF / P12 / 60, 3)],
    r'$t=\dfrac{ml}{P}=\dfrac{0.15\times3.34\times10^{5}}{20}=%s$ s $=%s$ min。@1：錯用汽化比潛熱；@2：求得的是秒，沒有換成分鐘；@3：質量用了 150（g）。' % (g(t12), sf(t12 / 60, 3)),
    r'$t=\dfrac{ml}{P}=\dfrac{0.15\times3.34\times10^{5}}{20}=%s$ s $=%s$ min. @1: the latent heat of vaporization was used; @2: the answer in seconds was not converted to minutes; @3: the mass was taken as 150 (grams).' % (g(t12), sf(t12 / 60, 3))))

# L13 中：哪一過程所需能量最多
opts13 = [(0.80 * LF, ('把 0.80 kg、0 °C 的冰熔成 0 °C 的水', 'melting 0.80 kg of ice at 0 °C into water at 0 °C')),
          (0.12 * LV, ('把 0.12 kg、100 °C 的水變成 100 °C 的蒸氣', 'changing 0.12 kg of water at 100 °C into steam at 100 °C')),
          (0.60 * CW * 100, ('把 0.60 kg 的水由 0 °C 加熱至 100 °C', 'heating 0.60 kg of water from 0 °C to 100 °C')),
          (1.5 * CI * 60, ('把 1.5 kg 的冰由 −60 °C 加熱至 0 °C', 'heating 1.5 kg of ice from −60 °C to 0 °C'))]
best13 = max(opts13)
NUM['L13'] = (best13[0], 0.12 * 2.26e6)
Q.append(mc(2,
    r'下列哪一個過程所需的能量最多？' + given(GLF, GLV, GCW, (r'冰的比熱容量 = 2100 ' + UC, r'specific heat capacity of ice = 2100 ' + UC))[0],
    r'Which of the following processes requires the most energy?' + given(GLF, GLV, GCW, (r'冰的比熱容量 = 2100 ' + UC, r'specific heat capacity of ice = 2100 ' + UC))[1],
    best13[1], [o[1] for o in opts13 if o is not best13],
    r'四個過程所需能量：熔冰 $0.80\times3.34\times10^{5}=%s$ J；汽化 $0.12\times2.26\times10^{6}=%s$ J；加熱水 $0.60\times4200\times100=%s$ J；加熱冰 $1.5\times2100\times60=%s$ J。汽化 0.12 kg 水所需的最多，雖然質量最小，因為水的汽化比潛熱很大。' % tuple(sci(o[0]) for o in opts13),
    r'Energy needed: melting $0.80\times3.34\times10^{5}=%s$ J; vaporizing $0.12\times2.26\times10^{6}=%s$ J; heating water $0.60\times4200\times100=%s$ J; heating ice $1.5\times2100\times60=%s$ J. Vaporizing 0.12 kg of water needs the most even though its mass is the smallest, because the latent heat of vaporization of water is very large.' % tuple(sci(o[0]) for o in opts13)))

# L14 中：瓦缸蒸發致冷速率
m14, l14 = 0.054, 2.43e6
P14 = m14 * l14 / 3600
NUM['L14'] = (P14, 36.45)
Q.append(mc(2,
    r'一個沒有上釉的瓦缸盛着水，水慢慢滲到缸的外表面並蒸發。每小時有 0.054 kg 的水蒸發。蒸發從瓦缸帶走能量的平均速率是多少？（水在 30 °C 時的汽化比潛熱 = $2.43\times10^{6}$ J kg$^{-1}$）',
    r'An unglazed clay pot contains water. The water seeps slowly to the outer surface of the pot and evaporates. 0.054 kg of water evaporates every hour. What is the average rate at which evaporation removes energy from the pot? (Specific latent heat of vaporization of water at 30 °C = $2.43\times10^{6}$ J kg$^{-1}$)',
    r'%s W' % sf(P14, 3), [r'%s W' % sf(m14 * l14 / 60, 3), r'%s W' % sf(m14 * LF / 3600, 3), r'%s W' % sf(m14 * l14, 3)],
    r'$P=\dfrac{ml}{t}=\dfrac{0.054\times2.43\times10^{6}}{3600}=%s$ W。@1：把 1 小時當作 60 s；@2：錯用冰的熔解比潛熱；@3：沒有除以時間，得出的是能量而非功率。' % sf(P14, 3),
    r'$P=\dfrac{ml}{t}=\dfrac{0.054\times2.43\times10^{6}}{3600}=%s$ W. @1: 1 hour was taken as 60 s; @2: the latent heat of fusion of ice was used; @3: not divided by time, so this is energy, not power.' % sf(P14, 3)))

# L15 中：功率及質量同時改變
t15 = 6.0 * (0.20 / 0.30) * (200 / 100)
NUM['L15'] = (t15, 8.0)
Q.append(mc(2,
    r'一個 200 W 的加熱器把 0.30 kg、處於熔點的固體 X 全部熔化，需時 6.0 min。改用一個 100 W 的加熱器熔化 0.20 kg、處於熔點的固體 X，需時多久？假設沒有能量損失。',
    r'A 200 W heater takes 6.0 min to melt completely 0.30 kg of solid X at its melting point. How long does a 100 W heater take to melt 0.20 kg of solid X at its melting point? Assume no energy loss.',
    r'%s min' % sf(t15, 2), [r'%s min' % sf(6.0 * (0.20 / 0.30) * (100 / 200), 2), r'%s min' % sf(6.0 * (0.30 / 0.20) * 2, 2), r'%s min' % sf(6.0 * (0.20 / 0.30), 2)],
    r'$Pt=ml$，所以 $t\propto\dfrac{m}{P}$：$t=6.0\times\dfrac{0.20}{0.30}\times\dfrac{200}{100}=%s$ min。@1：把功率的比倒轉了；@2：把質量的比倒轉了；@3：沒有考慮功率減半。' % sf(t15, 2),
    r'$Pt=ml$, so $t\propto\dfrac{m}{P}$: $t=6.0\times\dfrac{0.20}{0.30}\times\dfrac{200}{100}=%s$ min. @1: the power ratio was inverted; @2: the mass ratio was inverted; @3: the halving of the power was ignored.' % sf(t15, 2)))

# L16 中：兩物質，不同質量及功率求比潛熱之比
lP16 = 50 * 360 / 0.20
lQ16 = 120 * 300 / 0.30
NUM['L16'] = (lP16 / lQ16, 0.75)
Q.append(mc(2,
    r'一個 50 W 的加熱器把 0.20 kg、處於熔點的固體 P 全部熔化，需時 6.0 min；一個 120 W 的加熱器把 0.30 kg、處於熔點的固體 Q 全部熔化，需時 5.0 min。假設沒有能量損失。P 和 Q 的熔解比潛熱之比 $l_P : l_Q$ 是多少？',
    r'A 50 W heater takes 6.0 min to melt completely 0.20 kg of solid P at its melting point. A 120 W heater takes 5.0 min to melt completely 0.30 kg of solid Q at its melting point. Assume no energy loss. What is the ratio of the specific latent heats of fusion $l_P : l_Q$?',
    '3 : 4', ['6 : 5', '1 : 2', '9 : 5'],
    r'$l=\dfrac{Pt}{m}$：$l_P=\dfrac{50\times360}{0.20}=%s$ J kg$^{-1}$，$l_Q=\dfrac{120\times300}{0.30}=%s$ J kg$^{-1}$，比為 3 : 4。@1：只比較時間；@2：只比較 $Pt$，沒有除以質量；@3：沒有考慮功率（只比較 $t/m$）。' % (sci(lP16, 2), sci(lQ16, 2)),
    r'$l=\dfrac{Pt}{m}$: $l_P=\dfrac{50\times360}{0.20}=%s$ J kg$^{-1}$, $l_Q=\dfrac{120\times300}{0.30}=%s$ J kg$^{-1}$, ratio 3 : 4. @1: only the times were compared; @2: only $Pt$ was compared without dividing by mass; @3: the powers were ignored (only $t/m$ compared).' % (sci(lP16, 2), sci(lQ16, 2))))

# L17 中：蒸氣凝結後冷卻
m17 = 0.0050
Q17 = m17 * (LV + CW * 60)
NUM['L17'] = (Q17, 12560)
Q.append(mc(2,
    r'5.0 g、100 °C 的蒸氣落在一名廚師的手上，凝結成水後再冷卻至 40 °C。蒸氣放出的總能量是多少？' + given(GLV, GCW)[0],
    r'5.0 g of steam at 100 °C lands on a cook’s hand. It condenses into water and then cools to 40 °C. What is the total energy released by the steam?' + given(GLV, GCW)[1],
    E(Q17), [E(m17 * LV), E(m17 * (LV + CW * 100)), E(m17 * CW * 60)],
    r'$Q=ml_v+mc\Delta T=0.0050\times2.26\times10^{6}+0.0050\times4200\times(100-40)=%s$ J。@1：漏了凝結成的水冷卻時放出的能量；@2：溫度變化錯用 100 °C；@3：只計算水冷卻的部分，漏了潛熱。' % sci(Q17),
    r'$Q=ml_v+mc\Delta T=0.0050\times2.26\times10^{6}+0.0050\times4200\times(100-40)=%s$ J. @1: the energy released by the condensed water as it cools was omitted; @2: the temperature change was wrongly taken as 100 °C; @3: only the cooling of the water was included; the latent heat was omitted.' % sci(Q17)))

# L18 中：判斷題（概念）
Q.append(mcs(2,
    r'下列有關水的敍述，哪些是正確的？\par (1) 水在 100 °C 沸騰時，吸收的能量不會令水溫上升。\par (2) 1 kg、100 °C 的蒸氣的內能比 1 kg、100 °C 的水的內能多。\par (3) 把 2 kg 的水汽化所需的能量是汽化 1 kg 水的兩倍，所以 2 kg 水的汽化比潛熱是 1 kg 水的兩倍。',
    r'Which of the following statements about water is/are correct?\par (1) When water boils at 100 °C, the energy absorbed does not raise the temperature of the water.\par (2) 1 kg of steam at 100 °C has more internal energy than 1 kg of water at 100 °C.\par (3) Vaporizing 2 kg of water needs twice the energy for 1 kg, so the specific latent heat of vaporization of 2 kg of water is twice that of 1 kg.',
    '12', ['1', '13', '123'],
    r'(1) 正確：沸騰時溫度保持在沸點，能量用來增加分子勢能。(2) 正確：兩者溫度相同（分子平均動能相同），但蒸氣的分子勢能大得多，相差 $ml_v$。(3) 錯誤：所需能量 $Q=ml$ 與質量成正比，但比潛熱 $l$ 是物質的特性，與質量無關。',
    r'(1) Correct: during boiling the temperature stays at the boiling point; the energy increases the PE of the molecules. (2) Correct: same temperature (same average KE), but the PE of the molecules in steam is much greater, by $ml_v$. (3) Incorrect: the energy $Q=ml$ is proportional to mass, but the specific latent heat $l$ is a property of the substance and does not depend on mass.'))

# L19 中：未知液體的汽化比潛熱
P19, t19, m19 = 80, 300, 0.028
l19 = P19 * t19 / m19
NUM['L19'] = (l19, 857142.857)
Q.append(mc(2,
    r'一個 80 W 的浸沒式電熱器令某液體保持沸騰。在 5.0 min 內，液體的質量減少了 0.028 kg。假設電熱器的能量全部被液體吸收。該液體的汽化比潛熱是多少？',
    r'An 80 W immersion heater keeps a liquid boiling. In 5.0 min, the mass of the liquid decreases by 0.028 kg. Assume all the energy from the heater is absorbed by the liquid. What is the specific latent heat of vaporization of the liquid?',
    E(l19, 3, UL), [E(P19 * 5 / m19, 3, UL), E(P19 * t19 / 28, 3, UL), E(P19 * t19 * m19, 3, UL)],
    r'$l=\dfrac{Pt}{m}=\dfrac{80\times(5.0\times60)}{0.028}=%s$ J kg$^{-1}$。@1：時間沒有換成秒；@2：質量用了 28（g）；@3：把 $Pt$ 乘以 $m$。' % sci(l19),
    r'$l=\dfrac{Pt}{m}=\dfrac{80\times(5.0\times60)}{0.028}=%s$ J kg$^{-1}$. @1: time not converted to seconds; @2: mass taken as 28 (grams); @3: $Pt$ was multiplied by $m$.' % sci(l19)))

# L20 中：冷凍箱冰塊維持多久
P20, m20 = 12, 0.80
t20 = m20 * LF / P20
NUM['L20'] = (t20 / 3600, 6.185)
Q.append(mc(2,
    r'一個冷凍箱內有 0.80 kg、0 °C 的冰，如圖所示。能量從周圍以平均 12 W 的速率進入箱內，全部被冰吸收。估算冰要多久才全部熔化。' + gz,
    r'A cool box contains 0.80 kg of ice at 0 °C, as shown. Energy enters the box from the surroundings at an average rate of 12 W and is all absorbed by the ice. Estimate how long it takes for all the ice to melt.' + ge,
    r'%s h' % sf(t20 / 3600, 3), [r'%s h' % sf(m20 * LV / P20 / 3600, 3), r'%s h' % sf(t20 / 60, 3), r'%s h' % sf(t20, 3)],
    r'$t=\dfrac{ml}{P}=\dfrac{0.80\times3.34\times10^{5}}{12}=%s$ s $=%s$ h。@1：錯用汽化比潛熱；@2：秒只除以 60；@3：沒有把秒換成小時。' % (sf(t20, 3), sf(t20 / 3600, 3)),
    r'$t=\dfrac{ml}{P}=\dfrac{0.80\times3.34\times10^{5}}{12}=%s$ s $=%s$ h. @1: the latent heat of vaporization was used; @2: seconds were divided by 60 only; @3: seconds were not converted to hours.' % (sf(t20, 3), sf(t20 / 3600, 3)),
    **figs(fig_coolbox)))

# L21 中：鋁熔爐
P21, l21 = 15e3, 3.97e5
m21 = P21 * 60 / l21
NUM['L21'] = (m21, 2.267)
Q.append(mc(2,
    r'一個熔爐以 15 kW 的速率把能量供給處於熔點（660 °C）的固態鋁。每分鐘有多少鋁熔化？假設能量全部被鋁吸收。（鋁的熔解比潛熱 = $3.97\times10^{5}$ J kg$^{-1}$）',
    r'A furnace supplies energy at a rate of 15 kW to solid aluminium at its melting point (660 °C). What mass of aluminium melts every minute? Assume all the energy is absorbed by the aluminium. (Specific latent heat of fusion of aluminium = $3.97\times10^{5}$ J kg$^{-1}$)',
    r'%s kg' % sf(m21, 3), [r'%s kg' % sf(P21 / l21, 3), r'%s kg' % sf(P21 * 3600 / l21, 3), r'%s kg' % sf(l21 / (P21 * 60), 3)],
    r'$m=\dfrac{Pt}{l}=\dfrac{15\times10^{3}\times60}{3.97\times10^{5}}=%s$ kg。@1：時間用了 1 s；@2：時間用了 1 小時；@3：把式子倒轉了。' % sf(m21, 3),
    r'$m=\dfrac{Pt}{l}=\dfrac{15\times10^{3}\times60}{3.97\times10^{5}}=%s$ kg. @1: the time was taken as 1 s; @2: the time was taken as 1 hour; @3: the expression was inverted.' % sf(m21, 3)))

# L22 中：不同質量，同一加熱器，比較比潛熱
lw22 = 1.5e5
lY22 = lw22 * (6.0 / 4.0) * (0.10 / 0.25)
NUM['L22'] = (lY22, 9.0e4)
Q.append(mc(2,
    r'用同一個加熱器分別熔化 0.10 kg 的固態蠟和 0.25 kg 的固體 Y，兩者開始時都在熔點。蠟全部熔化需時 4.0 min，Y 全部熔化需時 6.0 min。蠟的熔解比潛熱是 $1.5\times10^{5}$ J kg$^{-1}$。Y 的熔解比潛熱是多少？假設沒有能量損失。',
    r'The same heater is used to melt 0.10 kg of solid wax and 0.25 kg of solid Y separately. Both are at their melting points at the start. The wax takes 4.0 min to melt completely and Y takes 6.0 min. The specific latent heat of fusion of wax is $1.5\times10^{5}$ J kg$^{-1}$. What is the specific latent heat of fusion of Y? Assume no energy loss.',
    E(lY22, 2, UL), [E(lw22 * 1.5, 3, UL), E(lw22 * 1.5 * 2.5, 3, UL), E(lw22 * (4 / 6) * 0.4, 2, UL)],
    r'同一加熱器，$ml\propto t$：$l_Y=l_{\text{蠟}}\times\dfrac{t_Y}{t_{\text{蠟}}}\times\dfrac{m_{\text{蠟}}}{m_Y}=1.5\times10^{5}\times\dfrac{6.0}{4.0}\times\dfrac{0.10}{0.25}=%s$ J kg$^{-1}$。@1：沒有考慮質量不同；@2：把質量的比倒轉了；@3：把時間的比倒轉了。' % sci(lY22, 2),
    r'Same heater, so $ml\propto t$: $l_Y=l_{\text{wax}}\times\dfrac{t_Y}{t_{\text{wax}}}\times\dfrac{m_{\text{wax}}}{m_Y}=1.5\times10^{5}\times\dfrac{6.0}{4.0}\times\dfrac{0.10}{0.25}=%s$ J kg$^{-1}$. @1: the different masses were ignored; @2: the mass ratio was inverted; @3: the time ratio was inverted.' % sci(lY22, 2)))

# L23 中：液態氮
m23, l23, P23 = 0.50, 2.0e5, 25
t23 = m23 * l23 / P23
NUM['L23'] = (t23 / 60, 66.67)
Q.append(mc(2,
    r'一個沒有蓋的真空保溫瓶盛着 0.50 kg、處於沸點（−196 °C）的液態氮。液態氮從周圍以平均 25 W 的速率吸收能量。液態氮全部沸騰汽化需時多久？（氮的汽化比潛熱 = $2.0\times10^{5}$ J kg$^{-1}$）',
    r'An open vacuum flask contains 0.50 kg of liquid nitrogen at its boiling point (−196 °C). The liquid nitrogen absorbs energy from the surroundings at an average rate of 25 W. How long does it take for all the liquid nitrogen to boil away? (Specific latent heat of vaporization of nitrogen = $2.0\times10^{5}$ J kg$^{-1}$)',
    r'%s min' % sf(t23 / 60, 3), [r'%s min' % sf(t23, 3), r'%s min' % sf(l23 / (m23 * P23) / 60, 3), r'%s min' % sf(l23 / P23 / 60, 3)],
    r'$t=\dfrac{ml}{P}=\dfrac{0.50\times2.0\times10^{5}}{25}=%s$ s $=%s$ min。@1：沒有把秒換成分鐘；@2：錯用 $\dfrac{l}{mP}$；@3：漏了質量（只用 $\dfrac{l}{P}$）。（液態氮的溫度很低，但計算方法與水相同。）' % (g(t23), sf(t23 / 60, 3)),
    r'$t=\dfrac{ml}{P}=\dfrac{0.50\times2.0\times10^{5}}{25}=%s$ s $=%s$ min. @1: seconds not converted to minutes; @2: wrongly used $\dfrac{l}{mP}$; @3: the mass was left out (only $\dfrac{l}{P}$ used). (Liquid nitrogen is very cold, but the method is the same as for water.)' % (g(t23), sf(t23 / 60, 3))))

# L24 中：能量對質量線圖的斜率
Q.append(mc(2,
    r'一名學生用電熱器熔化 0 °C 的冰，記錄供給的能量 $E$ 及熔化了的冰的質量 $m$，然後以 $E$ 為縱軸、$m$ 為橫軸作圖，得出一條通過原點的直線。假設沒有能量損失。直線的斜率代表',
    r'A student uses an electric heater to melt ice at 0 °C. The energy supplied $E$ and the mass of ice melted $m$ are recorded. A graph of $E$ (vertical axis) against $m$ (horizontal axis) is a straight line through the origin. Assume no energy loss. The slope of the line represents',
    ('冰的熔解比潛熱', 'the specific latent heat of fusion of ice'),
    [('冰的熔解比潛熱的倒數', 'the reciprocal of the specific latent heat of fusion of ice'),
     ('電熱器的功率', 'the power of the heater'),
     ('冰的比熱容量', 'the specific heat capacity of ice')],
    r'$E=ml$，以 $E$ 對 $m$ 作圖，斜率 $=\dfrac{E}{m}=l$。@1：若以 $m$ 對 $E$ 作圖，斜率才是 $\dfrac{1}{l}$；@2：功率是能量對時間的斜率；@3：冰熔化時溫度不變，與比熱容量無關。',
    r'$E=ml$, so for $E$ against $m$ the slope $=\dfrac{E}{m}=l$. @1: this would be the slope of $m$ against $E$; @2: power is the slope of energy against time; @3: the temperature is constant while ice melts, so specific heat capacity is not involved.'))

# L25 中：自動開關失靈
P25, t25, eff25 = 2000, 180, 0.75
m25 = eff25 * P25 * t25 / LV
NUM['L25'] = (m25, 0.11947)
Q.append(mc(2,
    r'一個 2000 W 電熱水煲的自動開關失靈，水沸騰後水煲沒有關掉，再開動了 3.0 min。電熱器供給的能量只有 75\% 被水吸收。在這 3.0 min 內有多少水沸騰汽化？' + vz,
    r'The automatic switch of a 2000 W electric kettle fails, so the kettle stays on for another 3.0 min after the water boils. Only 75\% of the energy supplied by the heater is absorbed by the water. What mass of water boils away in these 3.0 min?' + ve,
    r'%s kg' % sf(m25, 3), [r'%s kg' % sf(P25 * t25 / LV, 3), r'%s kg' % sf(P25 * t25 / (eff25 * LV), 3), r'%s kg' % sf(eff25 * P25 * 3 / LV, 3)],
    r'$0.75Pt=ml$：$m=\dfrac{0.75\times2000\times180}{2.26\times10^{6}}=%s$ kg。@1：沒有考慮只有 75\%% 被吸收；@2：除以 0.75 而不是乘以 0.75；@3：時間沒有換成秒。' % sf(m25, 3),
    r'$0.75Pt=ml$: $m=\dfrac{0.75\times2000\times180}{2.26\times10^{6}}=%s$ kg. @1: the 75\%% efficiency was ignored; @2: divided by 0.75 instead of multiplying; @3: time not converted to seconds.' % sf(m25, 3)))

# L26 中：熔冰與汽化時間比
r26 = LV / LF
NUM['L26'] = (r26, 6.766)
Q.append(mc(2,
    r'用同一個功率恆定的加熱器，把 0.50 kg、0 °C 的冰全部熔成 0 °C 的水需時 $t_1$；把 0.50 kg、100 °C 的水全部變成 100 °C 的蒸氣需時 $t_2$。$\dfrac{t_2}{t_1}$ 約為多少？假設沒有能量損失。' + given(GLF, GLV)[0],
    r'Using the same heater of constant power, it takes time $t_1$ to melt 0.50 kg of ice at 0 °C completely into water at 0 °C, and time $t_2$ to change 0.50 kg of water at 100 °C completely into steam at 100 °C. What is $\dfrac{t_2}{t_1}$ approximately? Assume no energy loss.' + given(GLF, GLV)[1],
    sf(r26, 3), [sf(LF / LV, 3), sf((LV + CW * 100) / LF, 3), '1.00'],
    r'質量和功率相同，$t\propto l$：$\dfrac{t_2}{t_1}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$。@1：把比倒轉了；@2：多加了把水由 0 °C 加熱至 100 °C 的能量（題目沒有這一段）；@3：誤以為質量相同便需時相同。' % sf(r26, 3),
    r'Same mass and same power, so $t\propto l$: $\dfrac{t_2}{t_1}=\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$. @1: the ratio was inverted; @2: the energy to heat water from 0 °C to 100 °C was wrongly added (there is no such stage); @3: wrongly assumed that the same mass takes the same time.' % sf(r26, 3)))

# ---- 難 7 ----
# L27 難：有能量損失時的式子
Q.append(mc(3,
    r'一個功率為 $P$ 的電熱器令燒杯內的水保持沸騰，燒杯放在電子秤上。水同時以速率 $P_0$ 向周圍散失能量。電子秤的讀數以每秒 $k$ kg 的速率減少。水的汽化比潛熱是',
    r'An electric heater of power $P$ keeps the water in a beaker boiling. The beaker is placed on an electronic balance. Energy is also lost from the water to the surroundings at a rate $P_0$. The balance reading decreases at a rate of $k$ kg per second. The specific latent heat of vaporization of water is',
    r'$\dfrac{P-P_0}{k}$', [r'$\dfrac{P}{k}$', r'$\dfrac{P+P_0}{k}$', r'$\dfrac{k}{P-P_0}$'],
    r'每秒用來汽化水的能量 $=P-P_0$，每秒汽化的質量為 $k$，所以 $(P-P_0)=kl$，$l=\dfrac{P-P_0}{k}$。@1：沒有扣除散失的能量，會高估 $l$；@2：散失的能量應減去而不是加上；@3：把式子倒轉了。',
    r'Energy per second used to vaporize water $=P-P_0$; mass vaporized per second $=k$. So $(P-P_0)=kl$ and $l=\dfrac{P-P_0}{k}$. @1: the energy lost was not subtracted, which overestimates $l$; @2: the energy lost should be subtracted, not added; @3: the expression was inverted.'))

# L28 難：兩個功率消除損失
P1_, r1_ = 60, 1.20e-3 / 60
P2_, r2_ = 100, 2.95e-3 / 60
l28 = (P2_ - P1_) / (r2_ - r1_)
NUM['L28'] = (l28, 40 / (1.75e-3 / 60))
Q.append(mc(3,
    r'一名學生用一個浸沒式電熱器令某液體保持沸騰。電熱器功率為 60 W 時，液體的質量每分鐘減少 1.20 g；把功率調高至 100 W 時，質量每分鐘減少 2.95 g。假設兩次實驗中液體向周圍散失能量的速率相同。該液體的汽化比潛熱是多少？',
    r'A student uses an immersion heater to keep a liquid boiling. When the heater power is 60 W, the mass of the liquid decreases by 1.20 g per minute. When the power is raised to 100 W, the mass decreases by 2.95 g per minute. Assume the rate of energy loss to the surroundings is the same in both runs. What is the specific latent heat of vaporization of the liquid?',
    E(l28, 3, UL), [E(P2_ / r2_, 3, UL), E(P1_ / r1_, 3, UL), E((P2_ - P1_) / (r2_ - r1_) / 60, 3, UL)],
    r'設散失速率為 $h$：$60-h=(1.20\times10^{-3}/60)\,l$，$100-h=(2.95\times10^{-3}/60)\,l$。相減：$40=\dfrac{1.75\times10^{-3}}{60}\,l$，$l=%s$ J kg$^{-1}$。@1、@2：只用一組數據，沒有消去散失的能量；@3：質量的速率沒有換成每秒。' % sci(l28),
    r'Let the loss rate be $h$: $60-h=(1.20\times10^{-3}/60)\,l$, $100-h=(2.95\times10^{-3}/60)\,l$. Subtracting: $40=\dfrac{1.75\times10^{-3}}{60}\,l$, $l=%s$ J kg$^{-1}$. @1, @2: only one set of data was used, so the energy loss was not eliminated; @3: the rate of mass loss was not converted to per second.' % sci(l28)))

# L29 難：有 15% 損失求時間
P29, m29, eff29 = 500, 0.60, 0.85
t29 = m29 * LF / (eff29 * P29)
NUM['L29'] = (t29 / 60, 7.859)
Q.append(mc(3,
    r'一個 500 W 的電熱器放在一大桶 0 °C 的碎冰中。電熱器供給的能量有 15\% 散失到周圍，其餘全部用來熔冰。熔化 0.60 kg 的冰需時多久？' + gz,
    r'A 500 W heater is placed in a large container of crushed ice at 0 °C. 15\% of the energy supplied by the heater is lost to the surroundings and the rest is used to melt the ice. How long does it take to melt 0.60 kg of ice?' + ge,
    r'%s min' % sf(t29 / 60, 3), [r'%s min' % sf(m29 * LF / P29 / 60, 3), r'%s min' % sf(m29 * LF * 0.85 / P29 / 60, 3), r'%s min' % sf(m29 * LF / (0.15 * P29) / 60, 3)],
    r'用來熔冰的功率 $=0.85\times500=425$ W。$t=\dfrac{ml}{0.85P}=\dfrac{0.60\times3.34\times10^{5}}{425}=%s$ s $=%s$ min。@1：沒有考慮能量損失；@2：把 0.85 乘在能量上（應除以 0.85）；@3：誤以為只有 15\%% 用來熔冰。' % (sf(t29, 3), sf(t29 / 60, 3)),
    r'Power used to melt ice $=0.85\times500=425$ W. $t=\dfrac{ml}{0.85P}=\dfrac{0.60\times3.34\times10^{5}}{425}=%s$ s $=%s$ min. @1: the energy loss was ignored; @2: 0.85 was multiplied onto the energy (it should divide); @3: wrongly took only 15\%% as used for melting.' % (sf(t29, 3), sf(t29 / 60, 3))))

# L30 難：功率加倍的判斷題
Q.append(mcs(3,
    r'用一個加熱器把一塊處於熔點的固體熔化。若改用功率為原來兩倍的加熱器（其他條件不變，沒有能量損失），下列哪些敍述是正確的？\par (1) 固體全部熔化所需的時間減半。\par (2) 固體的熔解比潛熱不變。\par (3) 固體熔化時的溫度升高。',
    r'A heater is used to melt a solid at its melting point. If it is replaced by a heater of twice the power (other conditions unchanged, no energy loss), which of the following statements is/are correct?\par (1) The time taken for the solid to melt completely is halved.\par (2) The specific latent heat of fusion of the solid is unchanged.\par (3) The temperature of the solid while it melts becomes higher.',
    '12', ['1', '2', '123'],
    r'(1) 正確：所需能量 $ml$ 不變，$t=\dfrac{ml}{P}$，功率加倍時間減半。(2) 正確：$l$ 是物質的特性。(3) 錯誤：物質在熔點熔化，熔化期間溫度不變，熔點不受加熱器功率影響。',
    r'(1) Correct: the energy needed $ml$ is unchanged and $t=\dfrac{ml}{P}$, so doubling the power halves the time. (2) Correct: $l$ is a property of the substance. (3) Incorrect: the substance melts at its melting point and the temperature stays constant during melting; the melting point does not depend on the heater power.'))

# L31 難：蒸氣暖爐所需蒸氣（凝結後冷卻）
P31, t31 = 2000, 3600
m31 = P31 * t31 / (LV + CW * 20)
NUM['L31'] = (m31, 7.2e6 / 2.344e6)
Q.append(mc(3,
    r'一個暖氣片以 2.0 kW 的速率向房間放出能量。100 °C 的蒸氣流入暖氣片並全部凝結，凝成的水在 80 °C 時流出。每小時需要多少蒸氣流入暖氣片？' + given(GLV, GCW)[0],
    r'A radiator gives out energy to a room at a rate of 2.0 kW. Steam at 100 °C flows into the radiator and all of it condenses; the condensed water leaves at 80 °C. What mass of steam must flow into the radiator every hour?' + given(GLV, GCW)[1],
    r'%s kg' % sf(m31, 3), [r'%s kg' % sf(P31 * t31 / LV, 3), r'%s kg' % sf(P31 * t31 / (LV + CW * 80), 3), r'%s kg' % sf(P31 * 60 / (LV + CW * 20), 3)],
    r'每 kg 蒸氣放出 $l_v+c\Delta T=2.26\times10^{6}+4200\times20=%s$ J。$m=\dfrac{2000\times3600}{%s}=%s$ kg。@1：漏了凝成的水由 100 °C 冷卻至 80 °C 放出的能量；@2：溫度變化錯用 80 °C；@3：時間錯用 1 分鐘。' % (sci(LV + CW * 20, 4), sci(LV + CW * 20, 4), sf(m31, 3)),
    r'Each kg of steam releases $l_v+c\Delta T=2.26\times10^{6}+4200\times20=%s$ J. $m=\dfrac{2000\times3600}{%s}=%s$ kg. @1: the energy released as the condensed water cools from 100 °C to 80 °C was omitted; @2: the temperature change was wrongly taken as 80 °C; @3: the time was wrongly taken as 1 minute.' % (sci(LV + CW * 20, 4), sci(LV + CW * 20, 4), sf(m31, 3))))

# L32 難：冰袋與冷水袋吸收能量之比
ice32 = 0.10 * LF + 0.10 * CW * 10
wat32 = 0.10 * CW * 10
r32 = ice32 / wat32
NUM['L32'] = (r32, (33400 + 4200) / 4200)
Q.append(mc(3,
    r'一個冰袋盛着 0.10 kg、0 °C 的冰；另一個冷水袋盛着 0.10 kg、0 °C 的水。兩個袋都用來冷卻食物，袋內的物質最後都達到 10 °C。冰袋與冷水袋從食物吸收的能量之比約為多少？' + given(GLF, GCW)[0],
    r'An ice pack contains 0.10 kg of ice at 0 °C; a cold-water pack contains 0.10 kg of water at 0 °C. Both packs are used to cool food, and the contents of each pack finally reach 10 °C. What is the approximate ratio of the energy absorbed from the food by the ice pack to that absorbed by the cold-water pack?' + given(GLF, GCW)[1],
    sf(r32, 3), [sf(LF / wat32 * 0.10, 3), '1.00', sf(1 / r32, 3)],
    r'冰袋：$ml_f+mc\Delta T=0.10\times3.34\times10^{5}+0.10\times4200\times10=%s$ J；冷水袋：$0.10\times4200\times10=%s$ J。比 $=%s$。@1：忘記冰熔成的水還要由 0 °C 升溫至 10 °C；@2：誤以為質量和溫度變化相同便吸收相同能量；@3：把比倒轉了。' % (g(ice32), g(wat32), sf(r32, 3)),
    r'Ice pack: $ml_f+mc\Delta T=0.10\times3.34\times10^{5}+0.10\times4200\times10=%s$ J; cold-water pack: $0.10\times4200\times10=%s$ J. Ratio $=%s$. @1: forgot that the melted ice must also warm from 0 °C to 10 °C; @2: wrongly assumed the same mass and temperature change give the same energy; @3: the ratio was inverted.' % (g(ice32), g(wat32), sf(r32, 3))))

# L33 難：同一加熱器，不同液體不同時間
lX33 = 150 * 240 / 0.016
mY33 = 150 * 360 / (2 * lX33)
NUM['L33'] = (mY33, 0.012)
Q.append(mc(3,
    r'一個 150 W 的電熱器令液體 X 保持沸騰，4.0 min 內有 0.016 kg 的 X 汽化。用同一電熱器令液體 Y 保持沸騰 6.0 min。Y 的汽化比潛熱是 X 的兩倍。有多少 Y 汽化？假設沒有能量損失。',
    r'A 150 W heater keeps liquid X boiling, and 0.016 kg of X vaporizes in 4.0 min. The same heater keeps liquid Y boiling for 6.0 min. The specific latent heat of vaporization of Y is twice that of X. What mass of Y vaporizes? Assume no energy loss.',
    r'%s kg' % sf(mY33, 2), [r'%s kg' % sf(0.016 * 1.5 * 2, 2), r'%s kg' % sf(0.016 * 1.5, 2), r'%s kg' % sf(0.016 * (4 / 6) / 2, 3)],
    r'$m=\dfrac{Pt}{l}$，所以 $m\propto\dfrac{t}{l}$：$m_Y=0.016\times\dfrac{6.0}{4.0}\times\dfrac{1}{2}=%s$ kg。（亦可先求 $l_X=\dfrac{150\times240}{0.016}=%s$ J kg$^{-1}$。）@1：乘以 2 而不是除以 2；@2：沒有考慮比潛熱不同；@3：把時間的比倒轉了。' % (sf(mY33, 2), sci(lX33)),
    r'$m=\dfrac{Pt}{l}$, so $m\propto\dfrac{t}{l}$: $m_Y=0.016\times\dfrac{6.0}{4.0}\times\dfrac{1}{2}=%s$ kg. (Alternatively, $l_X=\dfrac{150\times240}{0.016}=%s$ J kg$^{-1}$ first.) @1: multiplied by 2 instead of dividing; @2: the different latent heats were ignored; @3: the time ratio was inverted.' % (sf(mY33, 2), sci(lX33))))

# ---------- SQ（20）：易 6、中 10、難 4 ----------
# LSQ1 易：蒸餾器
P_1, t_1 = 600, 10 * 60
E_1 = P_1 * t_1
m_1 = E_1 / LV
NUM['LSQ1'] = (m_1, 0.15929)
Q.append(sq(1,
    r'一部家用蒸餾器內的水由一個 600 W 的電熱盤加熱至沸騰。水沸騰後，蒸氣經冷凝管凝結成蒸餾水，滴入燒杯中，如圖所示。' + vz,
    r'In a home water distiller, water is heated to boiling by a 600 W heating plate. After the water boils, the steam condenses in a condenser and the distilled water drips into a beaker, as shown.' + ve,
    [P(2, 2, r'水沸騰後，計算電熱盤在 10 min 內供給的能量。', r'After the water boils, calculate the energy supplied by the heating plate in 10 min.',
       r'$E=Pt=600\times(10\times60)$（1M）$=%s$ J（1A）' % sci(E_1, 2), r'$E=Pt=600\times(10\times60)$ (1M) $=%s$ J (1A)' % sci(E_1, 2), '1M+1A'),
     P(2, 2, r'假設所有能量都用來把 100 °C 的水變成 100 °C 的蒸氣，估算 10 min 內收集到的蒸餾水的最大質量。', r'Assuming all the energy is used to change water at 100 °C into steam at 100 °C, estimate the maximum mass of distilled water collected in 10 min.',
       r'$m=\dfrac{E}{l_v}=\dfrac{%s}{2.26\times10^{6}}$（1M）$=%s$ kg（1A）' % (sci(E_1, 2), sf(m_1, 3)),
       r'$m=\dfrac{E}{l_v}=\dfrac{%s}{2.26\times10^{6}}$ (1M) $=%s$ kg (1A)' % (sci(E_1, 2), sf(m_1, 3)), '1M+1A'),
     P(1, 1, r'實際收集到的蒸餾水少於 (b) 的答案。提出一個原因。', r'The actual mass collected is less than the answer to (b). Suggest one reason.',
       r'部分能量散失到周圍空氣／被蒸餾器本身吸收；或部分蒸氣從縫隙逸出，沒有在冷凝管凝結。（任何一項）',
       r'Some energy is lost to the surrounding air / absorbed by the distiller itself; or some steam escapes without condensing in the condenser. (any one)', '1A')],
    **figs(fig_distiller)))

# LSQ2 易：朱古力熔化
m_2, l_2, P_2 = 1.2, 1.6e5, 400
Q_2 = m_2 * l_2
t_2 = Q_2 / P_2
NUM['LSQ2'] = (t_2 / 60, 8.0)
Q.append(sq(1,
    r'一間朱古力工房把 1.2 kg 的固態朱古力放在電熱板上的金屬碗內加熱，如圖所示。朱古力在 34 °C 開始熔化，熔化期間溫度計的讀數保持在 34 °C。（朱古力的熔解比潛熱 = $1.6\times10^{5}$ J kg$^{-1}$）',
    r'In a chocolate workshop, 1.2 kg of solid chocolate is heated in a metal bowl on a hot plate, as shown. The chocolate starts to melt at 34 °C, and the thermometer reading stays at 34 °C while it melts. (Specific latent heat of fusion of chocolate = $1.6\times10^{5}$ J kg$^{-1}$)',
    [P(1, 2, r'「朱古力的熔解比潛熱是 $1.6\times10^{5}$ J kg$^{-1}$」是甚麼意思？', r'What is meant by "the specific latent heat of fusion of chocolate is $1.6\times10^{5}$ J kg$^{-1}$"?',
       r'把 1 kg 處於熔點的固態朱古力熔成液態（溫度不變），需要 $1.6\times10^{5}$ J 的能量。', r'$1.6\times10^{5}$ J of energy is needed to change 1 kg of solid chocolate at its melting point into liquid without a change in temperature.', '1A'),
     P(2, 2, r'計算把碗內的朱古力（已在 34 °C）全部熔化所需的能量。', r'Calculate the energy needed to melt all the chocolate in the bowl (already at 34 °C).',
       r'$Q=ml=1.2\times1.6\times10^{5}$（1M）$=%s$ J（1A）' % sci(Q_2, 3), r'$Q=ml=1.2\times1.6\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Q_2, 3), '1M+1A'),
     P(2, 2, r'電熱板以 400 W 的速率把能量傳給朱古力。估算朱古力全部熔化所需的時間，答案以分鐘表示。', r'The hot plate transfers energy to the chocolate at a rate of 400 W. Estimate the time needed for all the chocolate to melt, in minutes.',
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{400}=%s$ s（1M）$=%s$ min（1A）' % (sci(Q_2, 3), g(t_2), sf(t_2 / 60, 2)),
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{400}=%s$ s (1M) $=%s$ min (1A)' % (sci(Q_2, 3), g(t_2), sf(t_2 / 60, 2)), '1M+1A')],
    **figs(fig_choc)))

# LSQ3 易：冷凍箱
m_3 = 0.50
Q_3 = m_3 * LF
Q.append(sq(1,
    r'一個冷凍箱的底部放了 0.50 kg、0 °C 的冰，用來保持箱內食物清涼，如圖所示。' + gz,
    r'0.50 kg of ice at 0 °C is put at the bottom of a cool box to keep the food inside cool, as shown.' + ge,
    [P(2, 2, r'計算冰全部熔成 0 °C 的水時吸收的能量。', r'Calculate the energy absorbed by the ice when it all melts into water at 0 °C.',
       r'$Q=ml=0.50\times3.34\times10^{5}$（1M）$=%s$ J（1A）' % sci(Q_3), r'$Q=ml=0.50\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Q_3), '1M+1A'),
     P(1, 1, r'冰在熔化期間，冰的溫度有何變化？', r'How does the temperature of the ice change while it is melting?',
       r'保持在 0 °C 不變。', r'It stays constant at 0 °C.', '1A'),
     P(2, 2, r'為甚麼用 0 °C 的冰比用同質量、0 °C 的冷水更能令食物保持清涼？', r'Why does ice at 0 °C keep the food cool better than the same mass of cold water at 0 °C?',
       r'冰熔化時要從食物（及箱內空氣）吸收大量潛熱（1），而溫度仍保持在 0 °C；冷水只能靠溫度上升吸收能量，吸收同樣多能量時溫度會升高得多（1）。',
       r'When ice melts it absorbs a large amount of latent heat from the food (and the air in the box) (1) while staying at 0 °C; cold water absorbs energy only by rising in temperature, so it would warm up a lot for the same energy (1).', '1+1')],
    **figs(fig_coolbox)))

# LSQ4 易：比潛熱數據表
tab4 = [(('物質', 'substance'), ('水', 'water'), ('乙醇', 'ethanol'), ('鉛', 'lead'), ('鋁', 'aluminium')),
        (('熔解比潛熱 / J kg$^{-1}$', 'latent heat of fusion / J kg$^{-1}$'), r'$3.34\times10^{5}$', r'$1.08\times10^{5}$', r'$2.5\times10^{4}$', r'$3.97\times10^{5}$'),
        (('汽化比潛熱 / J kg$^{-1}$', 'latent heat of vaporization / J kg$^{-1}$'), r'$2.26\times10^{6}$', r'$8.5\times10^{5}$', r'$8.6\times10^{5}$', r'$1.05\times10^{7}$')]


def fig_tab4(L):
    k = 0 if L == 'zh' else 1
    rows = []
    for r in tab4:
        rows.append((r[0][k], [c[k] if isinstance(c, tuple) else c for c in r[1:]]))
    return table(rows, hw=4.4 if L == 'zh' else 5.4, cw=1.75 if L == 'zh' else 1.95)


Q_4 = 0.10 * 8.5e5
Q.append(sq(1,
    r'下表列出四種物質的熔解比潛熱及汽化比潛熱。',
    r'The table shows the specific latent heats of fusion and of vaporization of four substances.',
    [P(1, 1, r'表中哪一種物質，每 1 kg 在熔點熔化時所需的能量最少？', r'Which substance in the table needs the least energy per kg to melt at its melting point?',
       r'鉛。', r'Lead.', '1A'),
     P(2, 2, r'計算把 0.10 kg 處於沸點的乙醇全部汽化所需的能量。', r'Calculate the energy needed to vaporize completely 0.10 kg of ethanol at its boiling point.',
       r'$Q=ml=0.10\times8.5\times10^{5}$（1M）$=%s$ J（1A）' % sci(Q_4, 2), r'$Q=ml=0.10\times8.5\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Q_4, 2), '1M+1A'),
     P(2, 2, r'表中每種物質的汽化比潛熱都比其熔解比潛熱大。以分子運動論解釋原因。', r'For every substance in the table, the specific latent heat of vaporization is larger than that of fusion. Explain this using the kinetic theory.',
       r'熔解時分子只是稍為鬆開，分子間距離變化很小（1）；汽化時分子要完全分開至相距很遠，須克服分子間吸引力做更多功，分子勢能增加得多（1）。',
       r'On melting the molecules are only loosened and their separation changes little (1); on vaporization the molecules must be separated far apart, so much more work is done against the intermolecular attraction and the PE increases much more (1).', '1+1')],
    **figs(fig_tab4)))

# LSQ5 易：冰格結冰
m_5, P_5 = 0.20, 25
Q_5 = m_5 * LF
t_5 = Q_5 / P_5
NUM['LSQ5'] = (t_5, 2672)
Q.append(sq(1,
    r'把一個盛着 0.20 kg、0 °C 的水的冰格放入雪櫃的冷凍格內。冷凍格以 25 W 的恆定速率從水中移走能量。' + gz,
    r'An ice tray containing 0.20 kg of water at 0 °C is put into the freezer of a refrigerator. The freezer removes energy from the water at a constant rate of 25 W.' + ge,
    [P(2, 2, r'計算水全部凝固成 0 °C 的冰時須移走的能量。', r'Calculate the energy that must be removed for all the water to freeze into ice at 0 °C.',
       r'$Q=ml=0.20\times3.34\times10^{5}$（1M）$=%s$ J（1A）' % sci(Q_5), r'$Q=ml=0.20\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(Q_5), '1M+1A'),
     P(2, 2, r'求水全部凝固所需的時間。', r'Find the time needed for all the water to freeze.',
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{25}$（1M）$=%s$ s（約 %s min）（1A）' % (sci(Q_5), sf(t_5, 3), sf(t_5 / 60, 3)),
       r'$t=\dfrac{Q}{P}=\dfrac{%s}{25}$ (1M) $=%s$ s (about %s min) (1A)' % (sci(Q_5), sf(t_5, 3), sf(t_5 / 60, 3)), '1M+1A'),
     P(1, 1, r'水凝固時，水分子的勢能有何改變？', r'How does the potential energy of the water molecules change as the water freezes?',
       r'減少。', r'It decreases.', '1A')]))

# LSQ6 易：單車手出汗
m_6, l_6 = 0.60, 2.4e6
Q_6 = m_6 * l_6
P_6 = Q_6 / 3600
NUM['LSQ6'] = (P_6, 400)
Q.append(sq(1,
    r'一名單車手在 1.0 小時的練習中，有 0.60 kg 的汗水從皮膚蒸發。（汗水在皮膚溫度下的汽化比潛熱 = $2.4\times10^{6}$ J kg$^{-1}$）',
    r'During a 1.0-hour training session, 0.60 kg of sweat evaporates from the skin of a cyclist. (Specific latent heat of vaporization of sweat at skin temperature = $2.4\times10^{6}$ J kg$^{-1}$)',
    [P(2, 2, r'計算汗水蒸發時從身體帶走的能量。', r'Calculate the energy removed from the body by the evaporating sweat.',
       r'$Q=ml=0.60\times2.4\times10^{6}$（1M）$=%s$ J（1A）' % sci(Q_6, 3), r'$Q=ml=0.60\times2.4\times10^{6}$ (1M) $=%s$ J (1A)' % sci(Q_6, 3), '1M+1A'),
     P(1, 1, r'求汗水蒸發帶走能量的平均速率。', r'Find the average rate at which evaporation of sweat removes energy.',
       r'$P=\dfrac{%s}{3600}=%s$ W' % (sci(Q_6, 3), g(P_6)), r'$P=\dfrac{%s}{3600}=%s$ W' % (sci(Q_6, 3), g(P_6)), '1A'),
     P(2, 2, r'在潮濕的日子，單車手覺得出汗後身體仍然很熱。解釋原因。', r'On a humid day, the cyclist still feels very hot after sweating. Explain why.',
       r'空氣濕度高，汗水蒸發得較慢（1）；蒸發帶走的潛熱較少，散熱效果較差（汗水多從皮膚滴下）（1）。',
       r'The air is humid, so sweat evaporates more slowly (1); less latent heat is removed by evaporation, so cooling is less effective (more sweat just drips off) (1).', '1+1')]))

# ---- 中 10 ----
# LSQ7 中：電子秤數據表求 lv
P_7 = 250
tt7 = [0, 2, 4, 6, 8]
mm7 = [412.6, 400.1, 387.6, 375.1, 362.6]
rate7 = (mm7[0] - mm7[-1]) / 1000 / (8 * 60)
l7 = P_7 / rate7
NUM['LSQ7'] = (l7, 2.40e6)
tabrows7 = lambda L: table([((r'時間 / min' if L == 'zh' else r'time / min'), [str(x) for x in tt7]),
                            ((r'電子秤讀數 / g' if L == 'zh' else r'balance reading / g'), ['%.1f' % x for x in mm7])],
                           hw=3.0 if L == 'zh' else 3.6, cw=1.2)


def fig_lsq7(L):
    a = fig_balance(L)
    return a


Q.append(sq(2,
    r'一名學生用圖 1 的裝置量度水的汽化比潛熱。燒杯內的水由一個 250 W 的浸沒式電熱器加熱至沸騰。水沸騰一段時間後，學生開始計時，每隔 2 min 記錄電子秤的讀數，結果列於 (b) 的表中。',
    r'A student uses the set-up in Figure 1 to measure the specific latent heat of vaporization of water. The water in the beaker is heated to boiling by a 250 W immersion heater. After the water has been boiling for a while, the student starts timing and records the balance reading every 2 min. The results are given in the table in (b).',
    [P(1, 2, r'為甚麼學生要在水沸騰一段時間後才開始記錄？', r'Why does the student start recording only after the water has been boiling for a while?',
       r'確保水已在沸點，供給的能量全部用來把水汽化，而不是令水升溫。', r'To make sure the water is at its boiling point, so that the energy supplied is all used to vaporize water rather than to raise its temperature.', '1A'),
     P(3, 3, r'利用下表的數據，求水的汽化比潛熱。', r'Using the data in the table below, find the specific latent heat of vaporization of water.',
       r'8 min 內汽化的質量 $=%s-%s=%s$ g（1M）；$Pt=ml$：$250\times(8\times60)=%s\,l$（1M）；$l=%s$ J kg$^{-1}$（1A）' % ('%.1f' % mm7[0], '%.1f' % mm7[-1], '%.1f' % (mm7[0] - mm7[-1]), sf((mm7[0] - mm7[-1]) / 1000, 3), sci(l7)),
       r'Mass vaporized in 8 min $=%s-%s=%s$ g (1M); $Pt=ml$: $250\times(8\times60)=%s\,l$ (1M); $l=%s$ J kg$^{-1}$ (1A)' % ('%.1f' % mm7[0], '%.1f' % mm7[-1], '%.1f' % (mm7[0] - mm7[-1]), sf((mm7[0] - mm7[-1]) / 1000, 3), sci(l7)), '1M+1M+1A'),
     P(2, 2, r'所得結果比公認值 $2.26\times10^{6}$ J kg$^{-1}$ 大。提出一個原因，並說明它如何令結果偏大。', r'The result is larger than the accepted value $2.26\times10^{6}$ J kg$^{-1}$. Suggest one reason and explain how it makes the result too large.',
       r'部分能量散失到周圍（1），所以實際用來汽化水的能量少於 $Pt$；以 $Pt$ 計算時，每 kg 水所需的能量被高估（1）。',
       r'Some energy is lost to the surroundings (1), so the energy actually used to vaporize water is less than $Pt$; using $Pt$ overestimates the energy per kg (1).', '1+1')],
    fig_zh=fig_balance('zh'), fig_en=fig_balance('en'), cap_zh='圖 1', cap_en='Figure 1'))
# 表 1 放在第二分題的圖
Q[-1]['parts'][1]['fig_zh'] = tabrows7('zh')
Q[-1]['parts'][1]['fig_en'] = tabrows7('en')

# LSQ8 中：未知固體 X
P_8, t_8, m_8 = 120, 5.0 * 60, 0.15
l_8 = P_8 * t_8 / m_8
t8b = 0.30 * l_8 / 180
NUM['LSQ8'] = (t8b / 60, 6.667)
Q.append(sq(2,
    r'一塊 0.15 kg 的固體 X 已在其熔點。用一個 120 W 的電熱器加熱，X 在 5.0 min 內剛好全部熔化。假設沒有能量損失。',
    r'A 0.15 kg block of solid X is already at its melting point. It is heated by a 120 W heater and just melts completely in 5.0 min. Assume no energy loss.',
    [P(2, 2, r'求 X 的熔解比潛熱。', r'Find the specific latent heat of fusion of X.',
       r'$l=\dfrac{Pt}{m}=\dfrac{120\times(5.0\times60)}{0.15}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(l_8, 2),
       r'$l=\dfrac{Pt}{m}=\dfrac{120\times(5.0\times60)}{0.15}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(l_8, 2), '1M+1A'),
     P(2, 2, r'改用一個 180 W 的電熱器熔化 0.30 kg、處於熔點的 X。預測所需的時間。', r'A 180 W heater is now used to melt 0.30 kg of X at its melting point. Predict the time needed.',
       r'$t=\dfrac{ml}{P}=\dfrac{0.30\times%s}{180}$（1M）$=%s$ s $=%s$ min（1A）' % (sci(l_8, 2), g(round(t8b)), sf(t8b / 60, 2)),
       r'$t=\dfrac{ml}{P}=\dfrac{0.30\times%s}{180}$ (1M) $=%s$ s $=%s$ min (1A)' % (sci(l_8, 2), g(round(t8b)), sf(t8b / 60, 2)), '1M+1A'),
     P(1, 2, r'實際上 (b) 所需的時間較預測的長。提出一個原因。', r'In practice, the time in (b) is longer than predicted. Suggest one reason.',
       r'部分能量散失到周圍／被容器吸收，用來熔化 X 的功率少於 180 W。', r'Some energy is lost to the surroundings / absorbed by the container, so the power used to melt X is less than 180 W.', '1A')]))

# LSQ9 中：蒸爐
r_9 = 0.012 / 60
P_9 = r_9 * LV
P_9b = r_9 * (LV + CW * 30)
NUM['LSQ9'] = (P_9, 452)
Q.append(sq(2,
    r'一個蒸爐內的水在 100 °C 沸騰，蒸氣上升到架上的包點，如圖所示。每分鐘有 0.012 kg 的蒸氣在包點表面凝結。' + given(GLV, GCW)[0],
    r'In a steamer, water boils at 100 °C and the steam rises to the buns on a rack, as shown. 0.012 kg of steam condenses on the surfaces of the buns every minute.' + given(GLV, GCW)[1],
    [P(2, 2, r'計算蒸氣凝結時向包點放出能量的速率。', r'Calculate the rate at which energy is released to the buns as the steam condenses.',
       r'$P=\dfrac{ml}{t}=\dfrac{0.012\times2.26\times10^{6}}{60}$（1M）$=%s$ W（1A）' % sf(P_9, 3),
       r'$P=\dfrac{ml}{t}=\dfrac{0.012\times2.26\times10^{6}}{60}$ (1M) $=%s$ W (1A)' % sf(P_9, 3), '1M+1A'),
     P(2, 2, r'凝成的水在包點表面由 100 °C 冷卻至 70 °C。連同這部分，計算包點獲得能量的總速率。', r'The condensed water cools from 100 °C to 70 °C on the surfaces of the buns. Including this, calculate the total rate at which the buns gain energy.',
       r'$P=\dfrac{0.012\times(2.26\times10^{6}+4200\times30)}{60}$（1M）$=%s$ W（1A）' % sf(P_9b, 3),
       r'$P=\dfrac{0.012\times(2.26\times10^{6}+4200\times30)}{60}$ (1M) $=%s$ W (1A)' % sf(P_9b, 3), '1M+1A'),
     P(2, 2, r'一名學生說：「蒸包點時，100 °C 的蒸氣和 100 °C 的沸水溫度相同，所以兩者的加熱效果一樣。」你是否同意？解釋你的答案。', r'A student says, "Steam at 100 °C and boiling water at 100 °C are at the same temperature, so they heat the buns equally well." Do you agree? Explain your answer.',
       r'不同意（1）。蒸氣在包點表面凝結時會放出大量潛熱（每 kg $2.26\times10^{6}$ J），同質量的沸水則沒有這部分能量，所以蒸氣傳給包點的能量多得多（1）。',
       r'Disagree (1). When steam condenses on the buns it releases a large amount of latent heat ($2.26\times10^{6}$ J per kg), which the same mass of boiling water does not have, so steam transfers much more energy to the buns (1).', '1+1')],
    **figs(fig_steam)))

# LSQ10 中：液態氮（電子秤）
dm_10, dt_10, l_10 = 0.090, 20 * 60, 2.0e5
P_10 = dm_10 * l_10 / dt_10
NUM['LSQ10'] = (P_10, 15)
Q.append(sq(2,
    r'把一個盛着液態氮的真空保溫瓶放在電子秤上，如圖所示。液態氮在 −196 °C 沸騰。20 min 內，電子秤的讀數減少了 90 g。（氮的汽化比潛熱 = $2.0\times10^{5}$ J kg$^{-1}$）',
    r'A vacuum flask containing liquid nitrogen is placed on an electronic balance, as shown. The liquid nitrogen boils at −196 °C. In 20 min, the balance reading decreases by 90 g. (Specific latent heat of vaporization of nitrogen = $2.0\times10^{5}$ J kg$^{-1}$)',
    [P(1, 2, r'電子秤的讀數為甚麼會減少？', r'Why does the balance reading decrease?',
       r'液態氮從周圍吸收能量而沸騰，變成氮氣逸出保溫瓶。', r'The liquid nitrogen absorbs energy from the surroundings and boils; the nitrogen gas escapes from the flask.', '1A'),
     P(3, 3, r'估算液態氮從周圍吸收能量的平均速率。', r'Estimate the average rate at which the liquid nitrogen absorbs energy from the surroundings.',
       r'$Q=ml=0.090\times2.0\times10^{5}=%s$ J（1M+1A）；$P=\dfrac{%s}{20\times60}=%s$ W（1A）' % (sci(dm_10 * l_10, 2), sci(dm_10 * l_10, 2), g(P_10)),
       r'$Q=ml=0.090\times2.0\times10^{5}=%s$ J (1M+1A); $P=\dfrac{%s}{20\times60}=%s$ W (1A)' % (sci(dm_10 * l_10, 2), sci(dm_10 * l_10, 2), g(P_10)), '1M+1A+1A'),
     P(1, 1, r'若在瓶口加上一個寬鬆的發泡膠蓋，預測電子秤讀數減少的速率會怎樣改變。', r'If a loose polystyrene cap is put on the mouth of the flask, predict how the rate of decrease of the balance reading changes.',
       r'減少得較慢（因為由瓶口進入的能量減少）。', r'It decreases more slowly (less energy enters through the mouth of the flask).', '1A')],
    **figs(fig_dewar)))

# LSQ11 中：三種固體數據表（比較 l）
P_11 = 80
d11 = [('甲', 'A', 0.20, 5.0), ('乙', 'B', 0.10, 4.0), ('丙', 'C', 0.25, 7.5)]
l11 = [P_11 * t * 60 / m for _, _, m, t in d11]
NUM['LSQ11'] = (l11[1], 192000)


def fig_tab11(L):
    k = 0 if L == 'zh' else 1
    rows = [(('固體', 'solid')[k], [r[k] for r in d11]),
            (('質量 / kg', 'mass / kg')[k], ['%.2f' % r[2] for r in d11]),
            (('熔化所需時間 / min', 'time to melt / min')[k], ['%.1f' % r[3] for r in d11])]
    return table(rows, hw=3.6 if L == 'zh' else 3.8, cw=1.4)


order11 = sorted(range(3), key=lambda i: -l11[i])
Q.append(sq(2,
    r'用同一個 80 W 的電熱器分別熔化三種處於熔點的固體甲、乙、丙。下表列出它們的質量及全部熔化所需的時間。假設沒有能量損失。',
    r'The same 80 W heater is used to melt three solids A, B and C, each at its melting point. The table shows their masses and the times taken to melt completely. Assume no energy loss.',
    [P(1, 2, r'一名學生說：「丙熔化所需的時間最長，所以丙的熔解比潛熱最大。」為甚麼這個推論不一定正確？', r'A student says, "C takes the longest time to melt, so C has the largest specific latent heat of fusion." Why is this reasoning not necessarily correct?',
       r'三種固體的質量不同，熔化時間還取決於質量（$t=\dfrac{ml}{P}$）。', r'The masses of the solids are different; the melting time also depends on mass ($t=\dfrac{ml}{P}$).', '1A'),
     P(3, 3, r'計算三種固體的熔解比潛熱。', r'Calculate the specific latent heat of fusion of each solid.',
       r'$l=\dfrac{Pt}{m}$（1M）：甲 $=%s$，乙 $=%s$，丙 $=%s$ J kg$^{-1}$（全對 2A，兩個對 1A）' % tuple(sci(x, 2) for x in l11),
       r'$l=\dfrac{Pt}{m}$ (1M): A $=%s$, B $=%s$, C $=%s$ J kg$^{-1}$ (all correct 2A; two correct 1A)' % tuple(sci(x, 2) for x in l11), '1M+2A'),
     P(1, 1, r'按熔解比潛熱由大至小排列三種固體。', r'Arrange the three solids in descending order of specific latent heat of fusion.',
       '、'.join(d11[i][0] for i in order11), ', '.join(d11[i][1] for i in order11), '1A')],
    **figs(fig_tab11)))

# LSQ12 中：溜冰場結冰
m_12, P_12 = 2.0e4, 50e3
t_12 = m_12 * LF / P_12
NUM['LSQ12'] = (t_12 / 3600, 37.11)
Q.append(sq(2,
    r'一個室內溜冰場要把場地上 $2.0\times10^{4}$ kg、0 °C 的水結成冰。製冷系統以 50 kW 的恆定速率從水中移走能量。' + gz,
    r'An indoor ice rink needs to freeze $2.0\times10^{4}$ kg of water at 0 °C on its floor. The refrigeration system removes energy from the water at a constant rate of 50 kW.' + ge,
    [P(2, 2, r'計算水全部凝固時須移走的能量。', r'Calculate the energy that must be removed for all the water to freeze.',
       r'$Q=ml=2.0\times10^{4}\times3.34\times10^{5}$（1M）$=%s$ J（1A）' % sci(m_12 * LF), r'$Q=ml=2.0\times10^{4}\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(m_12 * LF), '1M+1A'),
     P(2, 2, r'求所需的時間，答案以小時表示。', r'Find the time needed, in hours.',
       r'$t=\dfrac{%s}{50\times10^{3}}=%s$ s（1M）$=%s$ h（1A）' % (sci(m_12 * LF), sci(t_12), sf(t_12 / 3600, 3)),
       r'$t=\dfrac{%s}{50\times10^{3}}=%s$ s (1M) $=%s$ h (1A)' % (sci(m_12 * LF), sci(t_12), sf(t_12 / 3600, 3)), '1M+1A'),
     P(1, 2, r'實際所需的時間比 (b) 的答案長。提出一個原因。', r'The actual time needed is longer than the answer to (b). Suggest one reason.',
       r'水同時從周圍空氣／地面吸收能量，所以製冷系統要移走更多能量。', r'The water also gains energy from the surrounding air / the ground, so the system must remove more energy.', '1A')]))

# LSQ13 中：停電的冷凍庫
m_13, P_13 = 3.0, 40
t_13 = m_13 * LF / P_13
NUM['LSQ13'] = (t_13 / 3600, 6.958)
Q.append(sq(2,
    r'一部冷凍櫃停電。櫃內有一批 3.0 kg、0 °C 的冰塊（已開始熔化）。能量從周圍以平均 40 W 的速率進入冷凍櫃，全部被冰吸收。' + gz,
    r'There is a power cut to a freezer. Inside is a batch of ice blocks of total mass 3.0 kg at 0 °C (just starting to melt). Energy enters the freezer from the surroundings at an average rate of 40 W and is all absorbed by the ice.' + ge,
    [P(2, 2, r'估算冰全部熔化所需的時間，答案以小時表示。', r'Estimate the time for all the ice to melt, in hours.',
       r'$t=\dfrac{ml}{P}=\dfrac{3.0\times3.34\times10^{5}}{40}$（1M）$=%s$ s $\approx%s$ h（1A）' % (sci(t_13), sf(t_13 / 3600, 3)),
       r'$t=\dfrac{ml}{P}=\dfrac{3.0\times3.34\times10^{5}}{40}$ (1M) $=%s$ s $\approx%s$ h (1A)' % (sci(t_13), sf(t_13 / 3600, 3)), '1M+1A'),
     P(2, 2, r'在冰全部熔化之前，冷凍櫃內的溫度大致保持在 0 °C。解釋原因。', r'Before all the ice has melted, the temperature inside the freezer stays at about 0 °C. Explain why.',
       r'進入的能量被冰吸收作熔解潛熱（1），用來增加分子勢能而不是動能，所以冰水的溫度保持在熔點 0 °C（1）。',
       r'The energy entering is absorbed by the ice as latent heat of fusion (1); it increases the PE of the molecules, not their KE, so the ice–water stays at the melting point 0 °C (1).', '1+1'),
     P(1, 2, r'若把冰換成同質量、−18 °C 的冰，冰全部熔化所需的時間會較長還是較短？簡單說明。', r'If the ice is replaced by the same mass of ice at −18 °C, will the time for all the ice to melt be longer or shorter? Explain briefly.',
       r'較長，因為冰要先吸收能量升溫至 0 °C，才開始熔化。', r'Longer, because the ice must first absorb energy to warm up to 0 °C before it starts to melt.', '1A')]))

# LSQ14 中：E 對 m 線圖求 lf
mm14 = [10, 20, 30, 40, 50]
lf14 = 3.4e5
EE14 = [3.6, 6.9, 10.1, 13.8, 17.0]   # kJ（實驗數據，略有偏差）
sl14 = (17.0 - 0) / 50 * 1e3 * 1e3   # 最佳直線取 (0,0)、(50, 17.0)


def fig_lsq14(L):
    return graph(60, 10, 20, 4, r'$m$ / g', r'$E$ / kJ', [([(0, 0), (58, 58 * 0.34)], 'thick')], u=1.0, minor=5,
                 pts=list(zip(mm14, EE14)))


NUM['LSQ14'] = (sl14, 3.4e5)
Q.append(sq(2,
    r'一名學生用電熱器熔化 0 °C 的碎冰，量度電熱器供給的能量 $E$ 及熔化了的冰的質量 $m$，並畫出 $E$ 對 $m$ 的線圖及最佳擬合直線，如圖所示。假設電熱器的能量全部用來熔冰。',
    r'A student uses an electric heater to melt crushed ice at 0 °C. The energy supplied $E$ and the mass of ice melted $m$ are measured, and a graph of $E$ against $m$ with the line of best fit is drawn, as shown. Assume all the energy from the heater is used to melt the ice.',
    [P(1, 1, r'直線通過原點。這表示 $E$ 和 $m$ 有甚麼關係？', r'The line passes through the origin. What does this show about the relationship between $E$ and $m$?',
       r'$E$ 與 $m$ 成正比。', r'$E$ is directly proportional to $m$.', '1A'),
     P(3, 3, r'由直線的斜率求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice from the slope of the line.',
       r'斜率 $=\dfrac{17.0\times10^{3}}{50\times10^{-3}}$（讀取直線上相距較遠的點，1M；單位換算正確，1M）$=%s$ J kg$^{-1}$（1A，$3.3\times10^{5}$ 至 $3.5\times10^{5}$ 均可）' % sci(sl14, 2),
       r'Slope $=\dfrac{17.0\times10^{3}}{50\times10^{-3}}$ (reading two far-apart points on the line, 1M; correct unit conversion, 1M) $=%s$ J kg$^{-1}$ (1A, accept $3.3\times10^{5}$ to $3.5\times10^{5}$)' % sci(sl14, 2), '1M+1M+1A'),
     P(1, 2, r'為甚麼用直線的斜率求 $l_f$，比只用一組數據計算好？', r'Why is using the slope of the line better than calculating $l_f$ from a single set of data?',
       r'斜率用了多組數據，可減少個別讀數的隨機誤差。', r'The slope uses many sets of data, which reduces the effect of random errors in individual readings.', '1A')],
    fig=fig_lsq14('zh')))

# LSQ15 中：電烙鐵熔焊錫
m_15, l_15, P_15, eff15 = 2.0e-3, 4.6e4, 30, 0.40
Q_15 = m_15 * l_15
t_15 = Q_15 / (eff15 * P_15)
NUM['LSQ15'] = (t_15, 7.667)
Q.append(sq(2,
    r'一名學生用一支 30 W 的電烙鐵熔化 2.0 g 的焊錫，如圖所示。焊錫已在熔點。（焊錫的熔解比潛熱 = $4.6\times10^{4}$ J kg$^{-1}$）',
    r'A student uses a 30 W soldering iron to melt 2.0 g of solder, as shown. The solder is already at its melting point. (Specific latent heat of fusion of solder = $4.6\times10^{4}$ J kg$^{-1}$)',
    [P(2, 2, r'計算熔化這些焊錫所需的能量。', r'Calculate the energy needed to melt this solder.',
       r'$Q=ml=2.0\times10^{-3}\times4.6\times10^{4}$（1M）$=%s$ J（1A）' % g(Q_15), r'$Q=ml=2.0\times10^{-3}\times4.6\times10^{4}$ (1M) $=%s$ J (1A)' % g(Q_15), '1M+1A'),
     P(2, 2, r'電烙鐵的能量只有 40\% 傳給焊錫。估算熔化這些焊錫所需的時間。', r'Only 40\% of the energy from the soldering iron goes to the solder. Estimate the time needed to melt this solder.',
       r'$t=\dfrac{Q}{0.40\times30}=\dfrac{%s}{12}$（1M）$=%s$ s（1A）' % (g(Q_15), sf(t_15, 2)), r'$t=\dfrac{Q}{0.40\times30}=\dfrac{%s}{12}$ (1M) $=%s$ s (1A)' % (g(Q_15), sf(t_15, 2)), '1M+1A'),
     P(1, 2, r'熔化期間電烙鐵一直供給能量，但焊錫的溫度保持不變。這些能量用來做甚麼？', r'The soldering iron keeps supplying energy during melting, but the temperature of the solder stays constant. What is this energy used for?',
       r'用來增加焊錫分子的勢能（克服分子間的吸引力），令它由固態變成液態。', r'To increase the potential energy of the solder molecules (overcoming intermolecular attraction) so that it changes from solid to liquid.', '1A')],
    **figs(fig_iron)))

# LSQ16 中：電熱鍋熔冰（功率及時間）
m_16, P_16 = 0.50, 750
t_16 = m_16 * LF / P_16
NUM['LSQ16'] = (t_16, 222.67)
Q.append(sq(2,
    r'一名學生想用一個 750 W 的電熱鍋把 0.50 kg、0 °C 的冰熔化，之後再把熔成的水煲沸。' + given(GLF, GCW)[0],
    r'A student wants to use a 750 W electric pan to melt 0.50 kg of ice at 0 °C and then boil the melted water.' + given(GLF, GCW)[1],
    [P(2, 2, r'假設沒有能量損失，求冰全部熔化所需的時間。', r'Assuming no energy loss, find the time needed for all the ice to melt.',
       r'$t=\dfrac{ml}{P}=\dfrac{0.50\times3.34\times10^{5}}{750}$（1M）$=%s$ s（1A）' % sf(t_16, 3), r'$t=\dfrac{ml}{P}=\dfrac{0.50\times3.34\times10^{5}}{750}$ (1M) $=%s$ s (1A)' % sf(t_16, 3), '1M+1A'),
     P(2, 2, r'求熔成的水由 0 °C 加熱至 100 °C 所需的時間。', r'Find the time needed to heat the melted water from 0 °C to 100 °C.',
       r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.50\times4200\times100}{750}$（1M）$=%s$ s（1A）' % g(0.5 * CW * 100 / P_16), r'$t=\dfrac{mc\Delta T}{P}=\dfrac{0.50\times4200\times100}{750}$ (1M) $=%s$ s (1A)' % g(0.5 * CW * 100 / P_16), '1M+1A'),
     P(1, 2, r'一名同學說：「冰熔化時溫度沒有上升，所以熔冰幾乎不用時間。」根據 (a) 及 (b) 的結果評論這句話。', r'A classmate says, "The temperature does not rise while the ice melts, so melting takes almost no time." Comment on this using your answers to (a) and (b).',
       r'不正確：熔冰所需的時間（約 %s s）與把水升溫 100 °C 所需的時間（%s s）相近，熔化時吸收的潛熱很多。' % (sf(t_16, 3), g(0.5 * CW * 100 / P_16)),
       r'Incorrect: the melting time (about %s s) is similar to the time to raise the water by 100 °C (%s s); a lot of latent heat is absorbed during melting.' % (sf(t_16, 3), g(0.5 * CW * 100 / P_16)), '1A')]))

# ---- 難 4 ----
# LSQ17 難：兩個功率數據表消除損失
runs17 = [(40, 6.0, 5.58), (90, 6.0, 13.5)]   # 功率 W，時間 min，質量 g
l17 = (90 - 40) * 360 / ((13.5 - 5.58) / 1000)
h17 = 40 - (5.58e-3 / 360) * l17
NUM['LSQ17'] = (l17, 50 * 360 / 0.00792)
assert 3 < h17 < 7, h17


def fig_tab17(L):
    k = 0 if L == 'zh' else 1
    rows = [(('', '')[k], [('第一次', 'Run 1')[k], ('第二次', 'Run 2')[k]]),
            (('電熱器功率 / W', 'heater power / W')[k], ['40', '90']),
            (('加熱時間 / min', 'heating time / min')[k], ['6.0', '6.0']),
            (('汽化的水的質量 / g', 'mass of water vaporized / g')[k], ['5.58', '13.5'])]
    return table(rows, hw=4.0 if L == 'zh' else 5.0, cw=1.6)


Q.append(sq(3,
    r'為減少能量散失對結果的影響，一名學生用同一裝置，以兩個不同的電熱器功率，令燒杯內的水保持沸騰，並量度汽化的水的質量。結果如下表所示。假設兩次實驗中，水向周圍散失能量的速率 $h$ 相同。',
    r'To reduce the effect of energy loss on the result, a student uses the same set-up with two different heater powers to keep the water in a beaker boiling, and measures the mass of water vaporized. The results are shown in the table. Assume the rate of energy loss $h$ from the water to the surroundings is the same in both runs.',
    [P(2, 3, r'寫出兩條方程，把 $h$、水的汽化比潛熱 $l$ 及表中的數據聯繫起來。', r'Write down two equations relating $h$, the specific latent heat of vaporization $l$ of water and the data in the table.',
       r'$(40-h)\times360=5.58\times10^{-3}\,l$（1）；$(90-h)\times360=13.5\times10^{-3}\,l$（1）',
       r'$(40-h)\times360=5.58\times10^{-3}\,l$ (1); $(90-h)\times360=13.5\times10^{-3}\,l$ (1)', '1+1'),
     P(2, 3, r'由此求 $l$。', r'Hence find $l$.',
       r'相減：$50\times360=7.92\times10^{-3}\,l$（1M）；$l=%s$ J kg$^{-1}$（1A）' % sci(l17), r'Subtracting: $50\times360=7.92\times10^{-3}\,l$ (1M); $l=%s$ J kg$^{-1}$ (1A)' % sci(l17), '1M+1A'),
     P(1, 2, r'求 $h$。', r'Find $h$.',
       r'$h=40-\dfrac{5.58\times10^{-3}\times%s}{360}=%s$ W' % (sci(l17), sf(h17, 2)), r'$h=40-\dfrac{5.58\times10^{-3}\times%s}{360}=%s$ W' % (sci(l17), sf(h17, 2)), '1A'),
     P(1, 2, r'若只用第一次的數據並忽略能量散失，求得的 $l$ 會偏大還是偏小？', r'If only the data of Run 1 are used and the energy loss is ignored, will the value of $l$ obtained be too large or too small?',
       r'偏大（$\dfrac{40\times360}{5.58\times10^{-3}}=%s$ J kg$^{-1}$，因為把散失的能量也當作用來汽化水）。' % sci(40 * 360 / 5.58e-3),
       r'Too large ($\dfrac{40\times360}{5.58\times10^{-3}}=%s$ J kg$^{-1}$, because the energy lost is also counted as used for vaporization).' % sci(40 * 360 / 5.58e-3), '1A')],
    **figs(fig_tab17)))

# LSQ18 難：冰漏斗兩條線（有電熱器及沒有電熱器）
P_18 = 40
sA18, sB18 = 7.6, 0.4   # g/min（實驗組、對照組）
l18 = P_18 * 60 / ((sA18 - sB18) / 1000)
NUM['LSQ18'] = (l18, 2400 / 0.0072)


def fig_lsq18(L):
    a = [(0, 0), (10, sA18 * 10)]
    b = [(0, 0), (10, sB18 * 10)]
    lab = ('X（電熱器接通）', 'Y（電熱器沒有接通）') if L == 'zh' else ('X (heater on)', 'Y (heater off)')
    return graph(10, 2, 80, 16, r'$t$ / min', r'$m$ / g', [(a, 'thick'), (b, 'thick')], u=1.0, minor=4,
                 labels=[(6.2, sA18 * 6.2, lab[0], 'above left'), (10, sB18 * 10 + 1, lab[1], 'above left')])


Q.append(sq(3,
    r'一名學生用兩個相同的漏斗 X 和 Y 量度冰的熔解比潛熱。兩個漏斗都盛滿 0 °C 的碎冰，各放有一個相同的 40 W 電熱器，但只有 X 內的電熱器接通。圖中顯示由兩個漏斗收集到的水的質量 $m$ 隨時間 $t$ 的變化。',
    r'A student uses two identical funnels X and Y to measure the specific latent heat of fusion of ice. Both funnels are filled with crushed ice at 0 °C and each contains an identical 40 W heater, but only the heater in X is switched on. The graph shows how the mass $m$ of water collected from each funnel varies with time $t$.',
    [P(1, 2, r'為甚麼 Y 也會收集到少量的水？', r'Why is a small amount of water also collected from Y?',
       r'Y 的冰從周圍空氣吸收能量而熔化。', r'The ice in Y absorbs energy from the surrounding air and melts.', '1A'),
     P(2, 2, r'由線圖求每分鐘因電熱器而熔化的冰的質量。', r'From the graph, find the mass of ice melted per minute due to the heater.',
       r'X 的斜率 $=%s$ g min$^{-1}$，Y 的斜率 $=%s$ g min$^{-1}$（1M）；差 $=%s$ g min$^{-1}$（1A）' % (g(sA18), g(sB18), g(sA18 - sB18)),
       r'Slope of X $=%s$ g min$^{-1}$, slope of Y $=%s$ g min$^{-1}$ (1M); difference $=%s$ g min$^{-1}$ (1A)' % (g(sA18), g(sB18), g(sA18 - sB18)), '1M+1A'),
     P(2, 2, r'求冰的熔解比潛熱。', r'Find the specific latent heat of fusion of ice.',
       r'$40\times60=%s\times10^{-3}\,l$（1M）；$l=%s$ J kg$^{-1}$（1A）' % (g(sA18 - sB18), sci(l18)), r'$40\times60=%s\times10^{-3}\,l$ (1M); $l=%s$ J kg$^{-1}$ (1A)' % (g(sA18 - sB18), sci(l18)), '1M+1A'),
     P(1, 2, r'若學生忘記扣除 Y 收集到的水，求得的熔解比潛熱會偏大還是偏小？', r'If the student forgets to subtract the water collected from Y, will the value obtained be too large or too small?',
       r'偏小（質量被高估，$l=\dfrac{Pt}{m}$ 變小）。', r'Too small (the mass is overestimated, so $l=\dfrac{Pt}{m}$ is smaller).', '1A')],
    fig_zh=fig_lsq18('zh'), fig_en=fig_lsq18('en')))

# LSQ19 難：蒸氣暖氣片與熱水暖氣片比較
P_19 = 3.0e3
ms19 = P_19 * 3600 / (LV + CW * 30)
mw19 = P_19 * 3600 / (CW * 30)
NUM['LSQ19'] = (mw19 / ms19, (2.26e6 + 126000) / 126000)
Q.append(sq(3,
    r'一幢舊建築物用暖氣片取暖。每個暖氣片要以 3.0 kW 的速率向房間放出能量。方案 1：通入 100 °C 的蒸氣，蒸氣全部在暖氣片內凝結，凝成的水在 70 °C 時流出。方案 2：通入 100 °C 的熱水，水在 70 °C 時流出。' + given(GLV, GCW)[0],
    r'An old building is heated by radiators. Each radiator must give out energy to the room at 3.0 kW. Option 1: steam at 100 °C is fed in; all of it condenses in the radiator and the condensed water leaves at 70 °C. Option 2: hot water at 100 °C is fed in and leaves at 70 °C.' + given(GLV, GCW)[1],
    [P(2, 2, r'方案 1 中，每 kg 蒸氣放出多少能量？', r'In Option 1, how much energy is released by each kg of steam?',
       r'$l_v+c\Delta T=2.26\times10^{6}+4200\times30$（1M）$=%s$ J（1A）' % sci(LV + CW * 30), r'$l_v+c\Delta T=2.26\times10^{6}+4200\times30$ (1M) $=%s$ J (1A)' % sci(LV + CW * 30), '1M+1A'),
     P(2, 2, r'求兩個方案中，每小時須通入暖氣片的蒸氣及熱水的質量。', r'Find the mass of steam and of hot water that must be fed into the radiator every hour in the two options.',
       r'蒸氣：$\dfrac{3.0\times10^{3}\times3600}{%s}=%s$ kg（1A）；熱水：$\dfrac{3.0\times10^{3}\times3600}{4200\times30}=%s$ kg（1A）' % (sci(LV + CW * 30), sf(ms19, 3), sf(mw19, 3)),
       r'Steam: $\dfrac{3.0\times10^{3}\times3600}{%s}=%s$ kg (1A); hot water: $\dfrac{3.0\times10^{3}\times3600}{4200\times30}=%s$ kg (1A)' % (sci(LV + CW * 30), sf(ms19, 3), sf(mw19, 3)), '1A+1A'),
     P(2, 2, r'參考 (b) 的結果，解釋為甚麼用蒸氣輸送能量所需的管道流量少得多。', r'With reference to (b), explain why far less flow is needed in the pipes when steam is used to carry the energy.',
       r'蒸氣凝結時放出大量潛熱（1），每 kg 蒸氣放出的能量約為每 kg 熱水的 %s 倍，所以輸送同樣能量只需少量蒸氣（1）。' % sf(mw19 / ms19, 2),
       r'Steam releases a large amount of latent heat on condensing (1); each kg of steam gives out about %s times as much energy as each kg of hot water, so only a small mass of steam is needed to deliver the same energy (1).' % sf(mw19 / ms19, 2), '1+1')]))

# LSQ20 難：水煲燒乾
m_20, P_20, eff20 = 1.2, 1800, 0.80
t20a = m_20 * CW * 75 / (eff20 * P_20)
t20b = m_20 * LV / (eff20 * P_20)
NUM['LSQ20'] = (t20b / 60, 1.2 * 2.26e6 / 1440 / 60)
Q.append(sq(3,
    r'一個 1800 W 的電熱水煲盛着 1.2 kg、25 °C 的水。水煲的自動開關失靈，水沸騰後水煲沒有關掉。電熱器供給的能量有 80\% 被水吸收。' + given(GLV, GCW)[0],
    r'A 1800 W electric kettle contains 1.2 kg of water at 25 °C. The automatic switch fails, so the kettle is not switched off after the water boils. 80\% of the energy supplied by the heater is absorbed by the water.' + given(GLV, GCW)[1],
    [P(2, 2, r'求把水加熱至 100 °C 所需的時間。', r'Find the time needed to heat the water to 100 °C.',
       r'$0.80\times1800\,t=1.2\times4200\times75$（1M）；$t=%s$ s（1A）' % sf(t20a, 3), r'$0.80\times1800\,t=1.2\times4200\times75$ (1M); $t=%s$ s (1A)' % sf(t20a, 3), '1M+1A'),
     P(2, 2, r'求水沸騰後至水煲燒乾所需的時間，答案以分鐘表示。', r'Find the time from when the water boils until the kettle boils dry, in minutes.',
       r'$0.80\times1800\,t=1.2\times2.26\times10^{6}$（1M）；$t=%s$ s $=%s$ min（1A）' % (sci(t20b), sf(t20b / 60, 3)),
       r'$0.80\times1800\,t=1.2\times2.26\times10^{6}$ (1M); $t=%s$ s $=%s$ min (1A)' % (sci(t20b), sf(t20b / 60, 3)), '1M+1A'),
     P(2, 2, r'(b) 的時間比 (a) 的長得多。解釋原因。', r'The time in (b) is much longer than that in (a). Explain why.',
       r'把水汽化所需的能量 $ml_v=%s$ J 遠大於把水升溫 75 °C 所需的 $mc\Delta T=%s$ J（1），因為水的汽化比潛熱很大，汽化時分子要完全分開（1）。' % (sci(m_20 * LV), sci(m_20 * CW * 75)),
       r'The energy to vaporize the water $ml_v=%s$ J is far greater than the $mc\Delta T=%s$ J needed to raise it by 75 °C (1), because the latent heat of vaporization of water is very large; the molecules must be separated completely (1).' % (sci(m_20 * LV), sci(m_20 * CW * 75)), '1+1')]))

# ---------- S（13）：易 4、中 7、難 2 ----------
def S(diff, marks, lines, zh, en, az, ae):
    Q.append(s(diff, marks, lines, zh, en, az, ae))


m = 0.75
S(1, 2, 3, r'計算把 0.75 kg、0 °C 的冰全部熔成 0 °C 的水所需的能量。' + gz, r'Calculate the energy needed to melt 0.75 kg of ice at 0 °C completely into water at 0 °C.' + ge,
  r'$Q=ml=0.75\times3.34\times10^{5}$（1M）$=%s$ J（1A）' % sci(m * LF), r'$Q=ml=0.75\times3.34\times10^{5}$ (1M) $=%s$ J (1A)' % sci(m * LF))
S(1, 2, 3, r'計算把 45 g、100 °C 的水全部變成 100 °C 的蒸氣所需的能量。' + vz, r'Calculate the energy needed to change 45 g of water at 100 °C completely into steam at 100 °C.' + ve,
  r'$Q=ml=0.045\times2.26\times10^{6}$（1M）$=%s$ J（1A）' % sci(0.045 * LV), r'$Q=ml=0.045\times2.26\times10^{6}$ (1M) $=%s$ J (1A)' % sci(0.045 * LV))
S(1, 2, 3, r'1.5 kg 處於熔點的熔融鋁在模具內全部凝固。計算鋁放出的能量。（鋁的熔解比潛熱 = $3.97\times10^{5}$ J kg$^{-1}$）',
  r'1.5 kg of molten aluminium at its melting point solidifies completely in a mould. Calculate the energy released by the aluminium. (Specific latent heat of fusion of aluminium = $3.97\times10^{5}$ J kg$^{-1}$)',
  r'$Q=ml=1.5\times3.97\times10^{5}$（1M）$=%s$ J（1A）' % sci(1.5 * 3.97e5), r'$Q=ml=1.5\times3.97\times10^{5}$ (1M) $=%s$ J (1A)' % sci(1.5 * 3.97e5))
S(1, 2, 3, r'把 $1.0\times10^{5}$ J 的能量供給 0 °C 的冰。假設沒有能量損失，計算有多少冰熔化。' + gz, r'$1.0\times10^{5}$ J of energy is supplied to ice at 0 °C. Assuming no energy loss, calculate the mass of ice that melts.' + ge,
  r'$m=\dfrac{Q}{l}=\dfrac{1.0\times10^{5}}{3.34\times10^{5}}$（1M）$=%s$ kg（1A）' % sf(1e5 / LF, 3), r'$m=\dfrac{Q}{l}=\dfrac{1.0\times10^{5}}{3.34\times10^{5}}$ (1M) $=%s$ kg (1A)' % sf(1e5 / LF, 3))
# 中 7
t = 0.20 * LV / 750
S(2, 2, 3, r'一個 750 W 的電熱器放在 100 °C 的沸水中。假設沒有能量損失，計算把 0.20 kg 的水沸騰汽化所需的時間，答案以分鐘表示。' + vz,
  r'A 750 W heater is placed in boiling water at 100 °C. Assuming no energy loss, calculate the time needed to boil away 0.20 kg of water, in minutes.' + ve,
  r'$t=\dfrac{ml}{P}=\dfrac{0.20\times2.26\times10^{6}}{750}$（1M）$=%s$ s $=%s$ min（1A）' % (sf(t, 3), sf(t / 60, 3)),
  r'$t=\dfrac{ml}{P}=\dfrac{0.20\times2.26\times10^{6}}{750}$ (1M) $=%s$ s $=%s$ min (1A)' % (sf(t, 3), sf(t / 60, 3)))
l = 45 * 8 * 60 / 0.12
S(2, 2, 3, r'一個 45 W 的電熱器把 0.12 kg、處於熔點的固態硫代硫酸鈉全部熔化，需時 8.0 min。假設沒有能量損失，求硫代硫酸鈉的熔解比潛熱。',
  r'A 45 W heater takes 8.0 min to melt completely 0.12 kg of solid sodium thiosulphate at its melting point. Assuming no energy loss, find the specific latent heat of fusion of sodium thiosulphate.',
  r'$l=\dfrac{Pt}{m}=\dfrac{45\times(8.0\times60)}{0.12}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(l, 2), r'$l=\dfrac{Pt}{m}=\dfrac{45\times(8.0\times60)}{0.12}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(l, 2))
NUM['LS6'] = (l, 1.8e5)
m = 5.0e3 / 8.5e5
S(2, 2, 3, r'在一次消毒過程中，皮膚上的酒精（乙醇）蒸發時從皮膚吸收了 $5.0\times10^{3}$ J 的能量。計算蒸發了的乙醇的質量，答案以 g 表示。（乙醇的汽化比潛熱 = $8.5\times10^{5}$ J kg$^{-1}$）',
  r'During disinfection, alcohol (ethanol) on the skin absorbs $5.0\times10^{3}$ J of energy from the skin as it evaporates. Calculate the mass of ethanol evaporated, in g. (Specific latent heat of vaporization of ethanol = $8.5\times10^{5}$ J kg$^{-1}$)',
  r'$m=\dfrac{Q}{l}=\dfrac{5.0\times10^{3}}{8.5\times10^{5}}$（1M）$=%s$ kg $=%s$ g（1A）' % (sci(m), sf(m * 1000, 2)),
  r'$m=\dfrac{Q}{l}=\dfrac{5.0\times10^{3}}{8.5\times10^{5}}$ (1M) $=%s$ kg $=%s$ g (1A)' % (sci(m), sf(m * 1000, 2)))
Pw = 0.36 * LF / (90 * 60)
S(2, 2, 3, r'一部製冰機在 90 min 內把 0.36 kg、0 °C 的水全部結成 0 °C 的冰。求製冰機從水中移走能量的平均速率。' + gz,
  r'An ice maker freezes 0.36 kg of water at 0 °C completely into ice at 0 °C in 90 min. Find the average rate at which the ice maker removes energy from the water.' + ge,
  r'$P=\dfrac{ml}{t}=\dfrac{0.36\times3.34\times10^{5}}{90\times60}$（1M）$=%s$ W（1A）' % sf(Pw, 3), r'$P=\dfrac{ml}{t}=\dfrac{0.36\times3.34\times10^{5}}{90\times60}$ (1M) $=%s$ W (1A)' % sf(Pw, 3))
NUM['LS8'] = (Pw, 22.27)
m = 300 * 3600 / 2.4e6
S(2, 2, 3, r'一名運動員在炎熱的天氣下跑步，身體須以 300 W 的速率散熱，假設全部靠汗水蒸發。每小時須蒸發多少汗水？（汗水的汽化比潛熱 = $2.4\times10^{6}$ J kg$^{-1}$）',
  r'An athlete running in hot weather must lose heat at a rate of 300 W, all by evaporation of sweat. What mass of sweat must evaporate every hour? (Specific latent heat of vaporization of sweat = $2.4\times10^{6}$ J kg$^{-1}$)',
  r'$m=\dfrac{Pt}{l}=\dfrac{300\times3600}{2.4\times10^{6}}$（1M）$=%s$ kg（1A）' % sf(m, 2), r'$m=\dfrac{Pt}{l}=\dfrac{300\times3600}{2.4\times10^{6}}$ (1M) $=%s$ kg (1A)' % sf(m, 2))
eff = 0.40 * LF / (1000 * 3 * 60)
S(2, 3, 4, r'一個 1000 W 的電熱器放在一大堆 0 °C 的碎冰中開動了 3.0 min，有 0.40 kg 的冰熔化。求電熱器的能量有多少百分比用來熔冰。' + gz,
  r'A 1000 W heater placed in a large pile of crushed ice at 0 °C is switched on for 3.0 min, and 0.40 kg of ice melts. Find the percentage of the heater’s energy that is used to melt the ice.' + ge,
  r'供給的能量 $=1000\times180=1.8\times10^{5}$ J（1M）；熔冰所需 $=0.40\times3.34\times10^{5}=%s$ J（1M）；百分比 $=%s\%%$（1A）' % (sci(0.4 * LF), sf(eff * 100, 3)),
  r'Energy supplied $=1000\times180=1.8\times10^{5}$ J (1M); energy to melt ice $=0.40\times3.34\times10^{5}=%s$ J (1M); percentage $=%s\%%$ (1A)' % (sci(0.4 * LF), sf(eff * 100, 3)))
NUM['LS10'] = (eff, 0.7422)
m = 0.025
S(2, 2, 3, r'比較 25 g、100 °C 的蒸氣凝結成 100 °C 的水，與 25 g、100 °C 的水冷卻至 40 °C，哪一個放出較多能量？列出計算。' + given(GLV, GCW)[0],
  r'Compare 25 g of steam at 100 °C condensing into water at 100 °C with 25 g of water at 100 °C cooling to 40 °C. Which releases more energy? Show your calculation.' + given(GLV, GCW)[1],
  r'蒸氣凝結：$0.025\times2.26\times10^{6}=%s$ J；水冷卻：$0.025\times4200\times60=%s$ J（1M）。蒸氣凝結放出較多能量（1A）。' % (sci(m * LV), g(m * CW * 60)),
  r'Steam condensing: $0.025\times2.26\times10^{6}=%s$ J; water cooling: $0.025\times4200\times60=%s$ J (1M). Condensing steam releases more energy (1A).' % (sci(m * LV), g(m * CW * 60)))
# 難 2
l = (60 - 8) * 10 * 60 / 0.0138
S(3, 3, 4, r'一個 60 W 的電熱器令某液體保持沸騰，液體同時以 8.0 W 的速率向周圍散失能量。10 min 內有 13.8 g 的液體汽化。求該液體的汽化比潛熱。',
  r'A 60 W heater keeps a liquid boiling, while the liquid loses energy to the surroundings at a rate of 8.0 W. 13.8 g of the liquid vaporizes in 10 min. Find the specific latent heat of vaporization of the liquid.',
  r'用來汽化的功率 $=60-8.0=52$ W（1M）；$l=\dfrac{52\times600}{0.0138}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(l),
  r'Power used for vaporization $=60-8.0=52$ W (1M); $l=\dfrac{52\times600}{0.0138}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(l))
NUM['LS12'] = (l, 52 * 600 / 0.0138)
mm = 0.05 * LV / LF
S(3, 3, 4, r'把 0.050 kg、100 °C 的蒸氣通入大量 0 °C 的碎冰中，蒸氣全部凝結。若蒸氣只放出凝結時的潛熱（凝成的水立即流走，不再冷卻），最多可熔化多少冰？若凝成的水也冷卻至 0 °C，最多可熔化多少冰？' + given(GLF, GLV, GCW)[0],
  r'0.050 kg of steam at 100 °C is passed into a large amount of crushed ice at 0 °C and all of it condenses. If the steam gives out only its latent heat of condensation (the condensed water runs away at once without cooling), what is the maximum mass of ice melted? If the condensed water also cools to 0 °C, what is the maximum mass of ice melted?' + given(GLF, GLV, GCW)[1],
  r'只計潛熱：$m=\dfrac{0.050\times2.26\times10^{6}}{3.34\times10^{5}}=%s$ kg（1M+1A）；連冷卻：$m=\dfrac{0.050\times(2.26\times10^{6}+4200\times100)}{3.34\times10^{5}}=%s$ kg（1A）' % (sf(mm, 3), sf(0.05 * (LV + CW * 100) / LF, 3)),
  r'Latent heat only: $m=\dfrac{0.050\times2.26\times10^{6}}{3.34\times10^{5}}=%s$ kg (1M+1A); including cooling: $m=\dfrac{0.050\times(2.26\times10^{6}+4200\times100)}{3.34\times10^{5}}=%s$ kg (1A)' % (sf(mm, 3), sf(0.05 * (LV + CW * 100) / LF, 3)))

# =====================================================================
# 課題 curve：加熱及冷卻曲線
# =====================================================================
T = 'curve'
TH = r'$\theta$ / °C'
TM = r'$t$ / min'


def hc(pts, xmax, xmaj, ymin, ymax, ymaj, letters=None, u=0.5, minor=5, xlab=TM, ylab=TH, xev=1, yev=1,
       extra=(), labels=(), guides=()):
    """加熱／冷卻曲線（折線）。letters：與 pts 對應的字母（None 表示不標）。"""
    curves = [(pts, 'thick')] + list(extra)
    labs = list(labels)
    if letters:
        n = len(pts)
        for i, ((x, y), L) in enumerate(zip(pts, letters)):
            if not L:
                continue
            if i == 0:
                pos = 'below right' if pts[1][1] > y else 'above right'
            elif i == n - 1:
                pos = 'right'
            else:
                din, dout = y - pts[i - 1][1], pts[i + 1][1] - y
                if dout == 0:
                    pos = 'above left' if din > 0 else 'below left'
                elif din == 0:
                    pos = 'below right' if dout > 0 else 'above right'
                else:
                    pos = 'above left'
            labs.append((x, y, L, pos))
    return graph(xmax, xmaj, ymax, ymaj, xlab, ylab, curves, u=u, minor=minor, labels=labs, ymin=ymin,
                 xev=xev, yev=yev, guides=guides)


# ---------- MC（17）：易 5、中 9、難 3 ----------
# C1 易：哪些段用 Q = ml
pts1 = [(0, 20), (3, 60), (7, 60), (11, 140), (21, 140), (23, 170)]
fig1 = hc(pts1, 24, 2, 0, 180, 20, list('ABCDEF'), u=0.5, yev=2)
Q.append(mc(1,
    r'一些固體以功率恆定的加熱器加熱，其溫度–時間線圖如圖所示。在哪些段，應以 $Q=ml$ 計算物質吸收的能量？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. In which section(s) should the energy absorbed by the substance be calculated using $Q=ml$?',
    ('BC 和 DE', 'BC and DE'),
    [('只有 BC', 'BC only'), ('AB、CD 和 EF', 'AB, CD and EF'), ('只有 DE', 'DE only')],
    r'BC（熔化）及 DE（沸騰）是平線，物態改變而溫度不變，用 $Q=ml$（BC 用 $l_f$，DE 用 $l_v$）。AB、CD、EF 溫度上升，用 $Q=mc\Delta T$（@2）。@1、@3 只選了其中一段平線。',
    r'BC (melting) and DE (boiling) are flat: the state changes at constant temperature, so $Q=ml$ is used ($l_f$ for BC, $l_v$ for DE). In AB, CD and EF the temperature rises, so $Q=mc\Delta T$ is used (@2). @1 and @3 include only one of the flat sections.',
    fig=fig1))

# C2 易：由平線長短求 lv/lf
pts2 = [(0, 10), (2, 50), (6, 50), (10, 110), (22, 110), (24, 130)]
r2 = (22 - 10) / (6 - 2)
NUM['C2'] = (r2, 3.0)
Q.append(mc(1,
    r'一些固體以功率恆定的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。該物質的汽化比潛熱是其熔解比潛熱的多少倍？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. Assume no energy loss. The specific latent heat of vaporization of the substance is how many times its specific latent heat of fusion?',
    sf(r2, 2), [sf(1 / r2, 2), sf(110 / 50, 2), '12'],
    r'同一質量、同一功率，$l\propto$ 平線的時間。熔化平線 $6-2=4$ min，沸騰平線 $22-10=12$ min，比 $=\dfrac{12}{4}=%s$。@1：把比倒轉了；@2：錯用沸點與熔點之比；@3：只讀了沸騰平線的長度。' % sf(r2, 2),
    r'Same mass and same power, so $l\propto$ duration of the flat section. Melting: $6-2=4$ min; boiling: $22-10=12$ min; ratio $=\dfrac{12}{4}=%s$. @1: the ratio was inverted; @2: the ratio of boiling point to melting point was used; @3: only the length of the boiling section was read.' % sf(r2, 2),
    fig=hc(pts2, 24, 2, 0, 140, 20, list('PQRSTU'), u=0.5, yev=1)))

# C3 易：平線較長的意義
Q.append(mc(1,
    r'用兩個相同的加熱器分別加熱質量相同的固體 P 和 Q。在兩者的加熱曲線中，P 熔化的平線比 Q 熔化的平線長。假設沒有能量損失。由此可知',
    r'Two identical heaters are used to heat solids P and Q of the same mass. In their heating curves, the flat section for the melting of P is longer than that of Q. Assume no energy loss. It can be concluded that',
    ('P 的熔解比潛熱較大', 'P has a larger specific latent heat of fusion'),
    [('P 的熔點較高', 'P has a higher melting point'),
     ('P 的比熱容量較大', 'P has a larger specific heat capacity'),
     ('P 的溫度上升得較慢', 'the temperature of P rises more slowly')],
    r'平線的長短表示熔化所需的時間，同一功率下 $Pt=ml$，質量相同時 $t\propto l$，所以 P 的熔解比潛熱較大。@1：熔點由平線的高度（溫度）決定，不是長度；@2：比熱容量與斜線段的斜率有關；@3：熔化期間兩者溫度都不變，平線長短不能說明升溫快慢。',
    r'The length of the flat section is the melting time. With the same power, $Pt=ml$; for the same mass, $t\propto l$, so P has the larger latent heat of fusion. @1: the melting point is given by the height (temperature) of the flat section, not its length; @2: specific heat capacity is related to the slopes of the sloping sections; @3: neither temperature changes during melting, so the length says nothing about how fast the temperature rises.'))

# C4 易：質量加倍
Q.append(mc(1,
    r'用一個功率恆定的加熱器把一些處於熔點的固體熔化，加熱曲線的平線長 4 min。改用兩倍質量的同一固體重做，其他條件不變。新加熱曲線的平線會怎樣？',
    r'A heater of constant power melts some solid that is at its melting point. The flat section of the heating curve lasts 4 min. The experiment is repeated with twice the mass of the same solid, other conditions unchanged. How does the flat section of the new heating curve change?',
    ('長度加倍，所在的溫度不變', 'Its length doubles; its temperature is unchanged.'),
    [('長度不變，所在的溫度升高', 'Its length is unchanged; its temperature becomes higher.'),
     ('長度減半，所在的溫度不變', 'Its length is halved; its temperature is unchanged.'),
     ('長度加倍，所在的溫度升高', 'Its length doubles; its temperature becomes higher.')],
    r'$t=\dfrac{ml}{P}$，質量加倍，熔化時間加倍（平線長 8 min）。熔點是物質的特性，平線所在的溫度不變。@1、@3 錯在熔點會改變；@2 把時間的變化弄反了。',
    r'$t=\dfrac{ml}{P}$, so doubling the mass doubles the melting time (8 min). The melting point is a property of the substance, so the temperature of the flat section is unchanged. @1 and @3 wrongly change the melting point; @2 has the time change the wrong way round.'))

# C5 易：冷卻曲線平線
pts5 = [(0, 90), (3, 54), (11, 54), (15, 30)]
Q.append(mc(1,
    r'把一支盛着熔融物質的試管放在空氣中冷卻，其溫度–時間線圖如圖所示。在 XY 段，物質',
    r'A test tube containing a molten substance is left to cool in air. Its temperature–time graph is shown. During section XY, the substance',
    ('正在凝固，並放出潛熱', 'is solidifying and releasing latent heat'),
    [('沒有放出任何能量', 'is not releasing any energy'),
     ('正在熔化，並吸收潛熱', 'is melting and absorbing latent heat'),
     ('正在凝結，並放出潛熱', 'is condensing and releasing latent heat')],
    r'物質由液態冷卻，在 54 °C 時溫度保持不變，這是凝固點：物質一邊凝固一邊放出潛熱，放出的潛熱補償散失到空氣的能量，所以溫度不變。@1：物質一直向周圍放出能量；@2：冷卻時不是熔化；@3：凝結是氣態變液態，這裏開始時已是液態。',
    r'The liquid cools and its temperature stays at 54 °C: this is the freezing point. The substance solidifies and releases latent heat, which makes up for the energy lost to the air, so the temperature stays constant. @1: the substance keeps losing energy to the surroundings; @2: it is not melting while cooling; @3: condensation is gas to liquid, but the substance starts as a liquid.',
    fig=hc(pts5, 16, 2, 20, 100, 10, [None, 'X', 'Y', None], u=0.5)))

# ---- 中 9 ----
# C6 中：由平線求 lf
P6, m6c = 50, 0.20
pts6 = [(0, 20), (4, 70), (10, 70), (14, 110)]
l6 = P6 * 6 * 60 / m6c
NUM['C6'] = (l6, 9.0e4)
Q.append(mc(2,
    r'0.20 kg 的某固體以 50 W 的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。該物質的熔解比潛熱是多少？',
    r'0.20 kg of a solid is heated by a 50 W heater. Its temperature–time graph is shown. Assume no energy loss. What is the specific latent heat of fusion of the substance?',
    E(l6, 2, UL), [E(P6 * 600 / m6c, 2, UL), E(P6 * 6 / m6c, 2, UL), E(P6 * 360, 2, UL)],
    r'熔化平線由 4 min 至 10 min，歷時 6 min。$l=\dfrac{Pt}{m}=\dfrac{50\times(6\times60)}{0.20}=%s$ J kg$^{-1}$。@1：時間錯讀為 10 min（平線的終點）；@2：時間沒有換成秒；@3：沒有除以質量。' % sci(l6, 2),
    r'The melting section lasts from 4 min to 10 min, i.e. 6 min. $l=\dfrac{Pt}{m}=\dfrac{50\times(6\times60)}{0.20}=%s$ J kg$^{-1}$. @1: the time was wrongly read as 10 min (the end of the flat section); @2: time not converted to seconds; @3: not divided by the mass.' % sci(l6, 2),
    fig=hc(pts6, 14, 2, 0, 120, 20, None, u=0.6)))

# C7 中：溫度–能量線圖
pts7 = [(0, 10), (16, 50), (76, 50), (90, 80)]
l7c = (76 - 16) * 1e3 / 0.50
NUM['C7'] = (l7c, 1.2e5)
Q.append(mc(2,
    r'0.50 kg 的某固體以穩定的速率加熱。圖中顯示它的溫度 $\theta$ 與所供給的能量 $E$ 的關係。假設沒有能量損失。該物質的熔解比潛熱是多少？',
    r'0.50 kg of a solid is heated at a steady rate. The graph shows how its temperature $\theta$ varies with the energy supplied $E$. Assume no energy loss. What is the specific latent heat of fusion of the substance?',
    E(l7c, 2, UL), [E(76e3 / 0.50, 2, UL), E(60e3 * 0.50, 2, UL), E(60 / 0.50, 2, UL)],
    r'平線由 $E=16$ kJ 至 76 kJ，熔化吸收 $60$ kJ。$l=\dfrac{60\times10^{3}}{0.50}=%s$ J kg$^{-1}$。@1：錯用平線終點的 76 kJ；@2：乘以質量而不是除以質量；@3：沒有把 kJ 換成 J。' % sci(l7c, 2),
    r'The flat section runs from $E=16$ kJ to 76 kJ, so 60 kJ is absorbed during melting. $l=\dfrac{60\times10^{3}}{0.50}=%s$ J kg$^{-1}$. @1: the 76 kJ at the end of the flat section was used; @2: multiplied by the mass instead of dividing; @3: kJ not converted to J.' % sci(l7c, 2),
    fig=hc(pts7, 100, 10, 0, 90, 10, None, u=0.5, xlab=r'$E$ / kJ', xev=2)))

# C8 中：斜率比較比熱容量
pts8 = [(0, 20), (2, 60), (8, 60), (13, 100)]
r8 = (40 / 2) / (40 / 5)
NUM['C8'] = (r8, 2.5)
Q.append(mc(2,
    r'一些固體以功率恆定的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。該物質液態時的比熱容量 $c_\text{液}$ 與固態時的比熱容量 $c_\text{固}$ 之比 $c_\text{液}:c_\text{固}$ 是多少？',
    r'A solid is heated by a heater of constant power. Its temperature–time graph is shown. Assume no energy loss. What is the ratio of the specific heat capacity of the substance in the liquid state $c_\text{liquid}$ to that in the solid state $c_\text{solid}$?',
    '5 : 2', ['2 : 5', '1 : 1', '3 : 1'],
    r'$P=mc\dfrac{\Delta\theta}{\Delta t}$，同一功率和質量，$c\propto\dfrac{1}{\text{斜率}}$。固態：40 °C 用 2 min（20 °C min$^{-1}$）；液態：40 °C 用 5 min（8 °C min$^{-1}$）。$c_\text{液}:c_\text{固}=20:8=5:2$。@1：以為斜率大比熱容量便大；@2：只看溫度升幅相同；@3：錯用了平線的長度。',
    r'$P=mc\dfrac{\Delta\theta}{\Delta t}$; with the same power and mass, $c\propto\dfrac{1}{\text{slope}}$. Solid: 40 °C in 2 min (20 °C min$^{-1}$); liquid: 40 °C in 5 min (8 °C min$^{-1}$). $c_\text{liquid}:c_\text{solid}=20:8=5:2$. @1: wrongly assumed a steeper slope means a larger $c$; @2: only the equal temperature rises were considered; @3: the length of the flat section was wrongly used.',
    fig=hc(pts8, 14, 2, 0, 120, 20, None, u=0.6)))

# C9 中：兩條加熱曲線判斷題
ptsX = [(0, 20), (2.5, 70), (8.5, 70), (11, 100)]
ptsY = [(0, 20), (2, 40), (5, 40), (8, 100)]


def fig_c9(L):
    return hc(ptsX, 12, 2, 0, 120, 20, None, u=0.6, extra=[(ptsY, 'thick,dashed')],
              labels=[(11, 100, 'X', 'above'), (8, 100, 'Y', 'above')])


Q.append(mcs(2,
    r'質量相同的固體 X 和 Y 以兩個相同的加熱器加熱，它們的溫度–時間線圖如圖所示（實線為 X，虛線為 Y）。假設沒有能量損失。下列哪些敍述是正確的？\par (1) X 的熔解比潛熱是 Y 的兩倍。\par (2) X 的熔點比 Y 的高。\par (3) 在固態時，X 的比熱容量比 Y 的大。',
    r'Solids X and Y of the same mass are heated by two identical heaters. Their temperature–time graphs are shown (solid line: X; dashed line: Y). Assume no energy loss. Which of the following statements is/are correct?\par (1) The specific latent heat of fusion of X is twice that of Y.\par (2) The melting point of X is higher than that of Y.\par (3) In the solid state, the specific heat capacity of X is larger than that of Y.',
    '12', ['1', '2', '123'],
    r'(1) 正確：X 熔化歷時 $8.5-2.5=6$ min，Y 歷時 $5-2=3$ min，$l\propto t$，所以 $l_X=2l_Y$。(2) 正確：X 的平線在 70 °C，Y 的在 40 °C。(3) 錯誤：固態時 X 每分鐘升溫 20 °C，Y 每分鐘升溫 10 °C；斜率愈大，比熱容量愈小，所以 X 的比熱容量較小。',
    r'(1) Correct: X melts for $8.5-2.5=6$ min, Y for $5-2=3$ min; $l\propto t$, so $l_X=2l_Y$. (2) Correct: the flat section of X is at 70 °C and that of Y at 40 °C. (3) Incorrect: in the solid state X rises 20 °C per min and Y 10 °C per min; a steeper slope means a smaller specific heat capacity, so X has the smaller value.',
    **figs(fig_c9)))

# C10 中：冷卻曲線求 lf
P10c, m10c = 30, 0.15
pts10 = [(0, 95), (4, 65), (12, 65), (16, 40)]
l10c = P10c * 8 * 60 / m10c
NUM['C10'] = (l10c, 9.6e4)
Q.append(mc(2,
    r'0.15 kg 的某液體在冷卻時，以 30 W 的恆定速率向周圍放出能量。它的冷卻曲線如圖所示。該物質的熔解比潛熱是多少？',
    r'0.15 kg of a liquid loses energy to the surroundings at a constant rate of 30 W as it cools. Its cooling curve is shown. What is the specific latent heat of fusion of the substance?',
    E(l10c, 2, UL), [E(P10c * 12 * 60 / m10c, 2, UL), E(P10c * 4 * 60 / m10c, 2, UL), E(P10c * 8 * 60 * m10c, 2, UL)],
    r'平線（凝固）由 4 min 至 12 min，歷時 8 min。凝固時放出的能量 $=Pt=ml$：$l=\dfrac{30\times(8\times60)}{0.15}=%s$ J kg$^{-1}$。@1：錯用 12 min；@2：錯用 4 min（液體冷卻的時間）；@3：乘以質量而不是除以質量。' % sci(l10c, 2),
    r'The flat section (solidifying) lasts from 4 min to 12 min, i.e. 8 min. Energy released on solidifying $=Pt=ml$: $l=\dfrac{30\times(8\times60)}{0.15}=%s$ J kg$^{-1}$. @1: 12 min was used; @2: 4 min (the cooling time of the liquid) was used; @3: multiplied by the mass instead of dividing.' % sci(l10c, 2),
    fig=hc(pts10, 16, 2, 30, 100, 10, None, u=0.5)))

# C11 中：質量及功率同時改變
t11 = 5.0 * (0.25 / 0.10) / 1.5
NUM['C11'] = (t11, 8.333)
Q.append(mc(2,
    r'用一個加熱器加熱 0.10 kg 的某固體，其加熱曲線中熔化的平線歷時 5.0 min。改用功率為原來 1.5 倍的加熱器加熱 0.25 kg 的同一固體。新加熱曲線中熔化的平線歷時多久？假設沒有能量損失。',
    r'A heater heats 0.10 kg of a solid, and the flat (melting) section of its heating curve lasts 5.0 min. A heater of 1.5 times the power is then used to heat 0.25 kg of the same solid. How long does the flat (melting) section of the new heating curve last? Assume no energy loss.',
    r'%s min' % sf(t11, 2), [r'%s min' % sf(5.0 * 2.5 * 1.5, 3), r'%s min' % sf(5.0 * 2.5, 3), r'%s min' % sf(5.0 / 2.5 * 1.5, 2)],
    r'$t=\dfrac{ml}{P}$：$t=5.0\times\dfrac{0.25}{0.10}\times\dfrac{1}{1.5}=%s$ min。@1：功率增加應令時間縮短，不是加長；@2：沒有考慮功率改變；@3：把質量和功率的比都倒轉了。' % sf(t11, 2),
    r'$t=\dfrac{ml}{P}$: $t=5.0\times\dfrac{0.25}{0.10}\times\dfrac{1}{1.5}=%s$ min. @1: a larger power shortens the time, not lengthens it; @2: the change in power was ignored; @3: both the mass ratio and the power ratio were inverted.' % sf(t11, 2)))

# C12 中：由液態段斜率求 c
P12c, m12c = 80, 0.25
pts12 = [(0, 15), (3, 45), (9, 45), (15, 93)]
c12 = P12c * 6 * 60 / (m12c * 48)
NUM['C12'] = (c12, 2400)
Q.append(mc(2,
    r'0.25 kg 的某固體以 80 W 的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。該物質液態時的比熱容量是多少？',
    r'0.25 kg of a solid is heated by an 80 W heater. Its temperature–time graph is shown. Assume no energy loss. What is the specific heat capacity of the substance in the liquid state?',
    r'%s %s' % (g(c12), UC), [r'%s %s' % (g(P12c * 6 / (m12c * 48)), UC), r'%s %s' % (g(P12c * 360 / 48), UC), r'%s %s' % (g(P12c * 360 * m12c / 48), UC)],
    r'液態段由 9 min（45 °C）至 15 min（93 °C）：$Pt=mc\Delta T$，$c=\dfrac{80\times(6\times60)}{0.25\times48}=%s$ J kg$^{-1}$ °C$^{-1}$。@1：時間沒有換成秒；@2：沒有除以質量；@3：乘以質量而不是除以質量。' % g(c12),
    r'Liquid section from 9 min (45 °C) to 15 min (93 °C): $Pt=mc\Delta T$, $c=\dfrac{80\times(6\times60)}{0.25\times48}=%s$ J kg$^{-1}$ °C$^{-1}$. @1: time not converted to seconds; @2: not divided by the mass; @3: multiplied by the mass instead of dividing.' % g(c12),
    fig=hc(pts12, 16, 2, 0, 100, 10, None, u=0.5, yev=2)))

# C13 中：氣態冷卻至液態的總能量式子
Q.append(mc(2,
    r'質量為 $m$ 的某氣體由溫度 $\theta_1$ 冷卻至其沸點 $\theta_b$，全部凝結成液體後，再冷卻至 $\theta_2$。設 $c_g$ 和 $c_\ell$ 分別為該物質氣態和液態時的比熱容量，$l_v$ 為汽化比潛熱，$l_f$ 為熔解比潛熱。物質放出的總能量是',
    r'A gas of mass $m$ cools from temperature $\theta_1$ to its boiling point $\theta_b$, condenses completely into liquid, and then cools to $\theta_2$. Let $c_g$ and $c_\ell$ be the specific heat capacities of the gas and the liquid, $l_v$ the specific latent heat of vaporization and $l_f$ the specific latent heat of fusion. The total energy released is',
    r'$mc_g(\theta_1-\theta_b)+ml_v+mc_\ell(\theta_b-\theta_2)$',
    [r'$mc_g(\theta_1-\theta_b)+ml_f+mc_\ell(\theta_b-\theta_2)$',
     r'$mc_\ell(\theta_1-\theta_b)+ml_v+mc_g(\theta_b-\theta_2)$',
     r'$mc_g(\theta_1-\theta_2)+ml_v$'],
    r'冷卻曲線分三段：氣體降溫（用 $c_g$）、凝結（平線，用 $l_v$）、液體降溫（用 $c_\ell$）。@1：凝結對應汽化比潛熱，不是熔解比潛熱；@2：兩段的比熱容量對調了；@3：誤以為整段溫度變化都用氣態的比熱容量。',
    r'The cooling curve has three parts: the gas cools (use $c_g$), it condenses (flat part, use $l_v$), the liquid cools (use $c_\ell$). @1: condensation involves the latent heat of vaporization, not fusion; @2: the two specific heat capacities are swapped; @3: wrongly uses the gas’s specific heat capacity for the whole temperature change.'))

# C14 中：由平線辨認物質
P14c, m14c = 40, 0.12
l14c = P14c * 6 * 60 / m14c
NUM['C14'] = (l14c, 1.2e5)
let14 = _pick()
pos14 = 'ABCD'.index(let14)
low14, high14 = [6.0e4, 8.0e4, 1.0e5], [1.5e5, 2.0e5, 3.3e5]
vals14 = low14[3 - pos14:] + [l14c] + high14[:3 - pos14]
names14 = ['W', 'X', 'Y', 'Z']
pts14 = [(0, 25), (2, 55), (8, 55), (11, 85)]
Q.append(mc(2,
    r'0.12 kg 的某純固體以 40 W 的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。以下是四種物質的熔解比潛熱。該固體最可能是哪一種物質？\par ' +
    '；'.join(r'%s：$%s$ J kg$^{-1}$' % (n, sci(v, 2)) for n, v in zip(names14, vals14)),
    r'0.12 kg of a pure solid is heated by a 40 W heater. Its temperature–time graph is shown. Assume no energy loss. The specific latent heats of fusion of four substances are listed below. Which substance is the solid most likely to be?\par ' +
    '; '.join(r'%s: $%s$ J kg$^{-1}$' % (n, sci(v, 2)) for n, v in zip(names14, vals14)),
    names14[pos14], [n for n in names14 if n != names14[pos14]],
    r'熔化平線由 2 min 至 8 min，歷時 6 min。$l=\dfrac{40\times360}{0.12}=%s$ J kg$^{-1}$，與 %s 相符。' % (sci(l14c, 2), names14[pos14]),
    r'The melting section lasts from 2 min to 8 min, i.e. 6 min. $l=\dfrac{40\times360}{0.12}=%s$ J kg$^{-1}$, which matches %s.' % (sci(l14c, 2), names14[pos14]),
    letter=let14, fig=hc(pts14, 12, 2, 0, 100, 10, None, u=0.5, yev=2)))

# ---- 難 3 ----
# C15 難：能量損失對 lv/lf 估算的影響
Q.append(mc(3,
    r'一名學生用功率恆定的加熱器把一些冰加熱至全部變成蒸氣，並由加熱曲線中兩段平線的長度之比估算 $\dfrac{l_v}{l_f}$。實際上，水向周圍散失能量的速率隨水溫升高而增加。與真實值比較，學生估算的 $\dfrac{l_v}{l_f}$',
    r'A student heats some ice with a heater of constant power until it all becomes steam, and estimates $\dfrac{l_v}{l_f}$ from the ratio of the lengths of the two flat sections of the heating curve. In fact, the rate of energy loss from the water to the surroundings increases as the water temperature rises. Compared with the true value, the student’s estimate of $\dfrac{l_v}{l_f}$ is',
    ('偏大，因為沸騰時散失能量的速率較大，沸騰的平線被拉長較多', 'too large, because energy is lost faster during boiling, so the boiling section is lengthened more'),
    [('偏小，因為沸騰時散失能量的速率較大，沸騰的平線被縮短', 'too small, because energy is lost faster during boiling, so the boiling section is shortened'),
     ('準確，因為兩段平線都受能量損失影響，比值不變', 'accurate, because both flat sections are affected by energy loss, so the ratio is unchanged'),
     ('偏小，因為熔化時冰從周圍吸收能量，熔化的平線被拉長', 'too small, because the ice absorbs energy from the surroundings while melting, so the melting section is lengthened')],
    r'實際用來改變物態的功率 $=P-$（損失率）。沸騰時（100 °C）損失率大，有效功率小得多，沸騰平線被拉長較多；熔化時（0 °C）冰甚至可從周圍吸熱，熔化平線反而較短。所以時間之比偏大。@1：損失令時間延長，不會縮短；@2：兩段受影響的程度不同；@3：熔冰時從周圍吸熱會令熔化平線縮短，而且結果是偏大。',
    r'The power actually used for the change of state $=P-$ (loss rate). At 100 °C the loss rate is large, so the effective power is much smaller and the boiling section is lengthened more; at 0 °C the ice may even gain energy from the surroundings, so the melting section is, if anything, shorter. Hence the time ratio is too large. @1: energy loss lengthens the time, not shortens it; @2: the two sections are affected to different extents; @3: gaining energy while melting shortens the melting section, and the estimate is too large.'))

# C16 難：熔化期間改變功率
pts16 = [(0, 20), (4, 60), (8, 60), (11, 60), (14, 90)]
l16 = (30 * 4 * 60 + 60 * 3 * 60) / 0.060
NUM['C16'] = (l16, 3.0e5)


def fig_c16(L):
    a = hc(pts16, 14, 2, 0, 100, 10, None, u=0.5, yev=2,
           labels=[(5.7, 60, '30 W', 'above'), (9.8, 60, '60 W', 'above')])
    a = a.replace(END, r'\draw[dashed,line width=0.4pt] (%.3f,0) -- (%.3f,%.3f);' % (8 / 2 * 0.5, 8 / 2 * 0.5, 60 / 10 * 0.5) + END)
    return a


Q.append(mc(3,
    r'0.060 kg 的某固體以 30 W 的加熱器加熱。固體開始熔化 4.0 min 後（$t=8$ min），學生把加熱器的功率調高至 60 W，固體在 $t=11$ min 時剛好全部熔化。溫度–時間線圖如圖所示。假設沒有能量損失。該物質的熔解比潛熱是多少？',
    r'0.060 kg of a solid is heated by a 30 W heater. 4.0 min after the solid starts to melt ($t=8$ min), the student raises the heater power to 60 W, and the solid has just melted completely at $t=11$ min. The temperature–time graph is shown. Assume no energy loss. What is the specific latent heat of fusion of the substance?',
    E(l16, 2, UL), [E(30 * 7 * 60 / 0.060, 2, UL), E(60 * 7 * 60 / 0.060, 2, UL), E(45 * 7 * 60 / 0.060, 3, UL)],
    r'熔化吸收的能量 $=30\times(4\times60)+60\times(3\times60)=%s$ J；$l=\dfrac{%s}{0.060}=%s$ J kg$^{-1}$。@1：整段 7 min 都用 30 W；@2：整段都用 60 W；@3：用了兩個功率的平均值 45 W（兩段時間不同，不可直接平均）。' % (g(30 * 240 + 60 * 180), g(30 * 240 + 60 * 180), sci(l16, 2)),
    r'Energy absorbed while melting $=30\times(4\times60)+60\times(3\times60)=%s$ J; $l=\dfrac{%s}{0.060}=%s$ J kg$^{-1}$. @1: 30 W was used for the whole 7 min; @2: 60 W was used for the whole 7 min; @3: the average 45 W was used (the two time intervals are different, so the powers cannot simply be averaged).' % (g(30 * 240 + 60 * 180), g(30 * 240 + 60 * 180), sci(l16, 2)),
    **figs(fig_c16)))

# C17 難：冷卻曲線，由液態段斜率求 lf
c17 = 2000
pts17 = [(0, 90), (2, 70), (11, 70), (14, 40)]
k17 = 10   # °C per min
l17c = c17 * k17 * 9
NUM['C17'] = (l17c, 1.8e5)
Q.append(mc(3,
    r'某液體在空氣中冷卻，其冷卻曲線如圖所示。假設液體在冷卻及凝固期間，向周圍放出能量的速率恆定。該物質液態時的比熱容量是 2000 ' + UC + '。該物質的熔解比潛熱是多少？',
    r'A liquid cools in air. Its cooling curve is shown. Assume the substance loses energy to the surroundings at a constant rate while it cools and solidifies. The specific heat capacity of the liquid is 2000 ' + UC + '. What is the specific latent heat of fusion of the substance?',
    E(l17c, 2, UL), [E(c17 * k17, 2, UL), E(c17 * k17 * 9 * 60, 2, UL), E(c17 * 20 * 9, 2, UL)],
    r'液態段每分鐘降溫 $\dfrac{90-70}{2}=10$ °C。放熱率 $P=mc\times10$（每分鐘）。凝固平線歷時 $11-2=9$ min：$ml=P\times9=mc\times10\times9$，$l=2000\times10\times9=%s$ J kg$^{-1}$（質量消去）。@1：漏乘平線時間；@2：多乘了 60（單位不一致）；@3：降溫速率錯用 20 °C min$^{-1}$。' % sci(l17c, 2),
    r'The liquid cools at $\dfrac{90-70}{2}=10$ °C per min. Rate of energy loss $P=mc\times10$ (per min). The freezing section lasts $11-2=9$ min: $ml=P\times9=mc\times10\times9$, $l=2000\times10\times9=%s$ J kg$^{-1}$ (the mass cancels). @1: not multiplied by the time of the flat section; @2: an extra factor of 60 (inconsistent units); @3: the cooling rate was wrongly taken as 20 °C min$^{-1}$.' % sci(l17c, 2),
    fig=hc(pts17, 14, 2, 30, 100, 10, None, u=0.5)))

# ---------- SQ（10）：易 3、中 5、難 2 ----------
# CSQ1 易：蠟的加熱曲線，每段選公式
pts_1 = [(0, 25), (4, 55), (10, 55), (14, 95)]
Q.append(sq(1,
    r'一些固態蠟以功率恆定的加熱器加熱，其溫度–時間線圖如圖所示。',
    r'Some solid wax is heated by a heater of constant power. Its temperature–time graph is shown.',
    [P(1, 1, r'蠟的熔點是多少？', r'What is the melting point of the wax?', r'55 °C', r'55 °C', '1A'),
     P(2, 2, r'計算 AB、BC 和 CD 各段蠟吸收的能量時，應分別用 $Q=mc\Delta T$ 還是 $Q=ml$？', r'To calculate the energy absorbed by the wax in each of AB, BC and CD, should $Q=mc\Delta T$ or $Q=ml$ be used?',
       r'AB 和 CD：$Q=mc\Delta T$（1）；BC：$Q=ml$（1）', r'AB and CD: $Q=mc\Delta T$ (1); BC: $Q=ml$ (1)', '1+1'),
     P(2, 2, r'在 BC 段，加熱器一直供給能量，但蠟的溫度保持不變。解釋原因。', r'In BC, the heater keeps supplying energy but the temperature of the wax stays constant. Explain why.',
       r'蠟正在熔化（1）；吸收的能量用來增加分子勢能（克服分子間的吸引力），分子的平均動能不變，所以溫度不變（1）。',
       r'The wax is melting (1); the energy absorbed increases the PE of the molecules (overcoming intermolecular attraction) while their average KE is unchanged, so the temperature is constant (1).', '1+1')],
    fig=hc(pts_1, 14, 2, 0, 100, 10, list('ABCD'), u=0.5, yev=2)))

# CSQ2 易：冷卻曲線
pts_2 = [(0, 80), (3, 48), (10, 48), (14, 30)]
Q.append(sq(1,
    r'一支盛着熔融物質 Z 的試管放在空氣中冷卻，其冷卻曲線如圖所示。',
    r'A test tube containing molten substance Z is left to cool in air. Its cooling curve is shown.',
    [P(1, 1, r'Z 的凝固點是多少？', r'What is the freezing point of Z?', r'48 °C', r'48 °C', '1A'),
     P(1, 1, r'在 $t=6$ min 時，Z 處於甚麼物態？', r'What is the state of Z at $t=6$ min?',
       r'固態和液態並存。', r'A mixture of solid and liquid.', '1A'),
     P(2, 2, r'由 $t=3$ min 至 $t=10$ min，Z 一直向周圍空氣放出能量，但溫度保持不變。解釋原因。', r'From $t=3$ min to $t=10$ min, Z keeps losing energy to the surrounding air, but its temperature stays constant. Explain why.',
       r'Z 正在凝固，放出潛熱（1）；放出的潛熱來自分子勢能的減少，補償了散失到空氣的能量，分子的平均動能不變，所以溫度不變（1）。',
       r'Z is solidifying and releasing latent heat (1); this energy comes from a decrease in the PE of the molecules and makes up for the energy lost to the air, so the average KE and hence the temperature stay constant (1).', '1+1')],
    fig=hc(pts_2, 14, 2, 20, 90, 10, None, u=0.5)))

# CSQ3 易：溫度–能量線圖
pts_3 = [(0, 20), (12, 60), (48, 60), (60, 90)]
lf_3 = 36e3 / 0.40
cs_3 = 12e3 / (0.40 * 40)
NUM['CSQ3'] = (lf_3, 9.0e4)
Q.append(sq(1,
    r'0.40 kg 的某固體以穩定的速率加熱。圖中顯示它的溫度 $\theta$ 與所供給的能量 $E$ 的關係。假設沒有能量損失。',
    r'0.40 kg of a solid is heated at a steady rate. The graph shows how its temperature $\theta$ varies with the energy supplied $E$. Assume no energy loss.',
    [P(1, 1, r'物質熔化時吸收了多少能量？', r'How much energy is absorbed by the substance while it melts?',
       r'$48-12=36$ kJ', r'$48-12=36$ kJ', '1A'),
     P(2, 2, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'$l=\dfrac{Q}{m}=\dfrac{36\times10^{3}}{0.40}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(lf_3, 2), r'$l=\dfrac{Q}{m}=\dfrac{36\times10^{3}}{0.40}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lf_3, 2), '1M+1A'),
     P(2, 2, r'求該物質固態時的比熱容量。', r'Find the specific heat capacity of the substance in the solid state.',
       r'$c=\dfrac{Q}{m\Delta T}=\dfrac{12\times10^{3}}{0.40\times(60-20)}$（1M）$=%s$ %s（1A）' % (g(cs_3), UC), r'$c=\dfrac{Q}{m\Delta T}=\dfrac{12\times10^{3}}{0.40\times(60-20)}$ (1M) $=%s$ %s (1A)' % (g(cs_3), UC), '1M+1A')],
    fig=hc(pts_3, 60, 10, 0, 100, 10, None, u=0.6, xlab=r'$E$ / kJ', yev=2)))

# ---- 中 5 ----
# CSQ4 中：一條曲線求 lf 及 lv
P_4c, m_4c = 60, 0.10
pts_4 = [(0, 10), (2, 40), (5, 40), (9, 120), (27, 120)]
lf_4 = P_4c * 180 / m_4c
lv_4 = P_4c * 18 * 60 / m_4c
NUM['CSQ4'] = (lv_4 / lf_4, 6.0)
Q.append(sq(2,
    r'0.10 kg 的某固體以 60 W 的加熱器加熱，加熱器在 $t=27$ min 時關掉，當時物質剛好全部汽化。溫度–時間線圖如圖所示。假設沒有能量損失。',
    r'0.10 kg of a solid is heated by a 60 W heater. The heater is switched off at $t=27$ min, when the substance has just all vaporized. The temperature–time graph is shown. Assume no energy loss.',
    [P(2, 2, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'熔化歷時 3 min；$l_f=\dfrac{60\times(3\times60)}{0.10}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(lf_4), r'Melting lasts 3 min; $l_f=\dfrac{60\times(3\times60)}{0.10}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lf_4), '1M+1A'),
     P(2, 2, r'求該物質的汽化比潛熱。', r'Find the specific latent heat of vaporization of the substance.',
       r'沸騰歷時 $27-9=18$ min；$l_v=\dfrac{60\times(18\times60)}{0.10}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(lv_4), r'Boiling lasts $27-9=18$ min; $l_v=\dfrac{60\times(18\times60)}{0.10}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lv_4), '1M+1A'),
     P(2, 2, r'以分子運動論解釋為甚麼沸騰的平線比熔化的平線長得多。', r'Using the kinetic theory, explain why the flat section for boiling is much longer than that for melting.',
       r'沸騰時分子要完全分開至相距很遠，須克服分子間吸引力做的功比熔化時多得多（1），所需的潛熱較多，同一功率下需時較長（1）。',
       r'In boiling the molecules must be separated far apart, so much more work is done against intermolecular attraction than in melting (1); more latent heat is needed, so at the same power it takes longer (1).', '1+1')],
    fig=hc(pts_4, 28, 2, 0, 140, 20, None, u=0.45, xev=2)))

# CSQ5 中：兩物質 P、Q
ptsP = [(0, 20), (3, 80), (7, 80), (10, 110)]
ptsQ = [(0, 20), (2, 50), (10, 50), (12, 70)]
lQ_5 = 50 * 8 * 60 / 0.20
NUM['CSQ5'] = (lQ_5, 1.2e5)


def fig_csq5(L):
    return hc(ptsP, 12, 2, 0, 120, 20, None, u=0.6, extra=[(ptsQ, 'thick,dashed')],
              labels=[(10, 110, 'P', 'right'), (12, 70, 'Q', 'right')])


Q.append(sq(2,
    r'質量各為 0.20 kg 的固體 P 和 Q 分別以兩個相同的 50 W 加熱器加熱，它們的溫度–時間線圖如圖所示（實線為 P，虛線為 Q）。假設沒有能量損失。',
    r'Solids P and Q, each of mass 0.20 kg, are heated by two identical 50 W heaters. Their temperature–time graphs are shown (solid line: P; dashed line: Q). Assume no energy loss.',
    [P(1, 1, r'哪一種物質的熔點較高？', r'Which substance has the higher melting point?', r'P', r'P', '1A'),
     P(2, 2, r'哪一種物質的熔解比潛熱較大？解釋你的答案。', r'Which substance has the larger specific latent heat of fusion? Explain your answer.',
       r'Q（1）。兩者質量和加熱功率相同，Q 熔化所需的時間（8 min）比 P（4 min）長，所吸收的潛熱較多（1）。',
       r'Q (1). Same mass and same heating power; Q takes longer to melt (8 min) than P (4 min), so it absorbs more latent heat (1).', '1+1'),
     P(2, 2, r'求 Q 的熔解比潛熱。', r'Find the specific latent heat of fusion of Q.',
       r'$l=\dfrac{50\times(8\times60)}{0.20}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(lQ_5, 2), r'$l=\dfrac{50\times(8\times60)}{0.20}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lQ_5, 2), '1M+1A'),
     P(1, 2, r'在固態時，哪一種物質的比熱容量較大？簡單說明。', r'In the solid state, which substance has the larger specific heat capacity? Explain briefly.',
       r'Q；固態時 Q 每分鐘升溫 15 °C，比 P 的 20 °C 慢，$c\propto\dfrac{1}{\text{斜率}}$。', r'Q; in the solid state Q rises 15 °C per min, slower than P (20 °C per min), and $c\propto\dfrac{1}{\text{slope}}$.', '1A')],
    **figs(fig_csq5)))

# CSQ6 中：冷卻曲線求放熱率及 lf
m_6c, c_6c = 0.12, 1800
pts_6 = [(0, 85), (3, 61), (13, 61), (17, 35)]
P_6c = m_6c * c_6c * 24 / 180
lf_6 = P_6c * 600 / m_6c
NUM['CSQ6'] = (lf_6, 1.44e5)
Q.append(sq(2,
    r'0.12 kg 的某熔融物質在空氣中冷卻，其冷卻曲線如圖所示。該物質液態時的比熱容量是 1800 ' + UC + '。',
    r'0.12 kg of a molten substance cools in air. Its cooling curve is shown. The specific heat capacity of the substance in the liquid state is 1800 ' + UC + '.',
    [P(1, 1, r'寫出該物質的凝固點。', r'State the freezing point of the substance.', r'61 °C', r'61 °C', '1A'),
     P(2, 2, r'求首 3 min 內液體向周圍放出能量的平均速率。', r'Find the average rate at which the liquid loses energy to the surroundings in the first 3 min.',
       r'$P=\dfrac{mc\Delta T}{t}=\dfrac{0.12\times1800\times(85-61)}{3\times60}$（1M）$=%s$ W（1A）' % sf(P_6c, 3), r'$P=\dfrac{mc\Delta T}{t}=\dfrac{0.12\times1800\times(85-61)}{3\times60}$ (1M) $=%s$ W (1A)' % sf(P_6c, 3), '1M+1A'),
     P(2, 2, r'假設在凝固期間，物質放出能量的速率與 (b) 的相同，求該物質的熔解比潛熱。', r'Assuming the substance loses energy at the same rate as in (b) while it solidifies, find its specific latent heat of fusion.',
       r'凝固歷時 10 min；$l=\dfrac{%s\times600}{0.12}$（1M）$=%s$ J kg$^{-1}$（1A）' % (sf(P_6c, 3), sci(lf_6)), r'Solidifying lasts 10 min; $l=\dfrac{%s\times600}{0.12}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % (sf(P_6c, 3), sci(lf_6)), '1M+1A'),
     P(1, 2, r'實際上，物質冷卻時溫度愈低，放出能量的速率愈小。這會令 (c) 的答案偏大還是偏小？', r'In fact, the lower the temperature of the substance, the smaller its rate of energy loss. Will this make the answer to (c) too large or too small?',
       r'偏大（凝固時溫度較低，實際放熱率小於 (b) 的值）。', r'Too large (at the lower freezing temperature, the actual rate of energy loss is less than the value in (b)).', '1A')],
    fig=hc(pts_6, 18, 2, 30, 90, 10, None, u=0.5)))

# CSQ7 中：冰的加熱曲線，由平線求冰的質量
P_7c, m_7c = 250, 0.45
t_ice = m_7c * CI * 20 / P_7c / 60
t_melt = m_7c * LF / P_7c / 60
rate_w = P_7c / (m_7c * CW) * 60
t_end = 18
pts_7 = [(0, -20), (t_ice, 0), (t_ice + t_melt, 0), (t_end, rate_w * (t_end - t_ice - t_melt))]
m7_ans = P_7c * 600 / LF
NUM['CSQ7'] = (t_melt, 10.02)
Q.append(sq(2,
    r'一塊 −20 °C 的冰以 250 W 的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。' + gz,
    r'A block of ice at −20 °C is heated by a 250 W heater. Its temperature–time graph is shown. Assume no energy loss.' + ge,
    [P(1, 1, r'由線圖讀出冰熔化所需的時間。', r'From the graph, read the time taken for the ice to melt.',
       r'約 10.0 min（9.8 至 10.2 min 均可）', r'About 10.0 min (accept 9.8 to 10.2 min)', '1A'),
     P(2, 2, r'求冰的質量。', r'Find the mass of the ice.',
       r'$m=\dfrac{Pt}{l}=\dfrac{250\times(10.0\times60)}{3.34\times10^{5}}$（1M）$=%s$ kg（1A）' % sf(m7_ans, 2), r'$m=\dfrac{Pt}{l}=\dfrac{250\times(10.0\times60)}{3.34\times10^{5}}$ (1M) $=%s$ kg (1A)' % sf(m7_ans, 2), '1M+1A'),
     P(2, 2, r'冰升溫的一段比水升溫的一段斜得多。解釋原因。', r'The section where the ice warms up is much steeper than the section where the water warms up. Explain why.',
       r'兩段的質量和加熱功率相同（1）；冰的比熱容量（2100）比水的（4200）小，每秒升溫較多（1）。',
       r'The mass and heating power are the same for both sections (1); ice has a smaller specific heat capacity (2100) than water (4200), so its temperature rises faster (1).', '1+1')],
    fig=hc(pts_7, 18, 2, -20, 60, 10, None, u=0.5)))

# CSQ8 中：預測改變後的加熱曲線
pts_8 = [(0, 20), (2, 50), (6, 50), (9, 110)]
lf_8 = 100 * 240 / 0.20
NUM['CSQ8'] = (lf_8, 1.2e5)
Q.append(sq(2,
    r'0.20 kg 的某固體以 100 W 的加熱器加熱，其溫度–時間線圖如圖所示。假設沒有能量損失。',
    r'0.20 kg of a solid is heated by a 100 W heater. Its temperature–time graph is shown. Assume no energy loss.',
    [P(2, 2, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'$l=\dfrac{100\times(4\times60)}{0.20}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(lf_8, 2), r'$l=\dfrac{100\times(4\times60)}{0.20}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(lf_8, 2), '1M+1A'),
     P(2, 2, r'用同一加熱器加熱 0.40 kg 的同一固體（開始時溫度相同）。描述新加熱曲線的平線與原來的有何不同。', r'0.40 kg of the same solid (at the same starting temperature) is heated by the same heater. Describe how the flat section of the new heating curve differs from the original.',
       r'平線仍在 50 °C（1）；但長度加倍，歷時 8 min（1）。', r'The flat section is still at 50 °C (1), but its length doubles to 8 min (1).', '1+1'),
     P(1, 1, r'在 (b) 中，固態段的斜率有何改變？', r'In (b), how does the slope of the solid section change?',
       r'減半（每分鐘升溫 7.5 °C）。', r'It is halved (7.5 °C per min).', '1A'),
     P(1, 1, r'若改用 50 W 的加熱器加熱原來 0.20 kg 的固體，熔化需時多久？', r'If a 50 W heater is used to heat the original 0.20 kg of solid, how long does melting take?',
       r'8 min', r'8 min', '1A')],
    fig=hc(pts_8, 10, 2, 0, 120, 20, None, u=0.6)))

# ---- 難 2 ----
# CSQ9 難：熔化期間改變功率
m_9c = 0.12
pts_9 = [(0, 20), (3, 50), (10, 50), (14, 50), (17, 100)]
cs_9 = 40 * 180 / (m_9c * 30)
lf_9 = (40 * 7 * 60 + 80 * 4 * 60) / m_9c
cl_9 = 80 * 180 / (m_9c * 50)
NUM['CSQ9'] = (lf_9, 3.0e5)


def fig_csq9(L):
    a = hc(pts_9, 18, 2, 0, 120, 20, None, u=0.5, labels=[(6.5, 50, '40 W', 'above'), (12, 50, '80 W', 'above')])
    return a.replace(END, r'\draw[dashed,line width=0.4pt] (2.5,0) -- (2.5,1.25);' + END)


Q.append(sq(3,
    r'0.12 kg 的某固體以 40 W 的加熱器加熱。在 $t=10$ min 時（固體仍在熔化），學生把加熱器的功率調高至 80 W，之後保持不變。溫度–時間線圖如圖所示。假設沒有能量損失。',
    r'0.12 kg of a solid is heated by a 40 W heater. At $t=10$ min (while the solid is still melting), the student raises the heater power to 80 W and keeps it there. The temperature–time graph is shown. Assume no energy loss.',
    [P(2, 2, r'求該物質固態時的比熱容量。', r'Find the specific heat capacity of the substance in the solid state.',
       r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{40\times180}{0.12\times30}$（1M）$=%s$ %s（1A）' % (g(cs_9), UC), r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{40\times180}{0.12\times30}$ (1M) $=%s$ %s (1A)' % (g(cs_9), UC), '1M+1A'),
     P(3, 3, r'求該物質的熔解比潛熱。', r'Find the specific latent heat of fusion of the substance.',
       r'熔化吸收的能量 $=40\times(7\times60)+80\times(4\times60)$（1M）$=%s$ J（1A）；$l=\dfrac{%s}{0.12}=%s$ J kg$^{-1}$（1A）' % (g(40 * 420 + 80 * 240), g(40 * 420 + 80 * 240), sci(lf_9, 2)),
       r'Energy absorbed while melting $=40\times(7\times60)+80\times(4\times60)$ (1M) $=%s$ J (1A); $l=\dfrac{%s}{0.12}=%s$ J kg$^{-1}$ (1A)' % (g(40 * 420 + 80 * 240), g(40 * 420 + 80 * 240), sci(lf_9, 2)), '1M+1A+1A'),
     P(2, 2, r'求該物質液態時的比熱容量。', r'Find the specific heat capacity of the substance in the liquid state.',
       r'$c=\dfrac{80\times(3\times60)}{0.12\times(100-50)}$（1M）$=%s$ %s（1A）' % (g(cl_9), UC), r'$c=\dfrac{80\times(3\times60)}{0.12\times(100-50)}$ (1M) $=%s$ %s (1A)' % (g(cl_9), UC), '1M+1A')],
    **figs(fig_csq9)))

# CSQ10 難：能量損失令 lv/lf 偏大
pts_10 = [(0, 0), (2, 0), (4.4, 100), (19.6, 100)]
r_10 = (19.6 - 4.4) / 2.0
NUM['CSQ10'] = (r_10, 7.6)
Q.append(sq(3,
    r'一名學生把一些 0 °C 的冰放在燒杯內，用功率恆定的浸沒式電熱器加熱，直至水全部沸騰汽化。溫度–時間線圖如圖所示。' + given(GLF, GLV)[0],
    r'A student puts some ice at 0 °C in a beaker and heats it with an immersion heater of constant power until all the water has boiled away. The temperature–time graph is shown.' + given(GLF, GLV)[1],
    [P(1, 2, r'由線圖求兩段平線的長度之比（沸騰：熔化）。', r'From the graph, find the ratio of the lengths of the two flat sections (boiling : melting).',
       r'$\dfrac{19.6-4.4}{2.0}=%s$（7.4 至 7.8 均可）' % sf(r_10, 2), r'$\dfrac{19.6-4.4}{2.0}=%s$ (accept 7.4 to 7.8)' % sf(r_10, 2), '1A'),
     P(1, 1, r'按已知數據，若沒有能量損失，這個比應為多少？', r'From the given data, what should this ratio be if there were no energy loss?',
       r'$\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$' % sf(LV / LF, 3), r'$\dfrac{l_v}{l_f}=\dfrac{2.26\times10^{6}}{3.34\times10^{5}}=%s$' % sf(LV / LF, 3), '1A'),
     P(2, 2, r'解釋為甚麼 (a) 的比比 (b) 的大。', r'Explain why the ratio in (a) is larger than that in (b).',
       r'水在 100 °C 時與周圍的溫度差大，散失能量的速率比 0 °C 時大得多（1）；沸騰時用來汽化水的有效功率較小，沸騰的平線被拉長較多（熔化時冰甚至可從周圍吸熱），所以比值偏大（1）。',
       r'At 100 °C the temperature difference with the surroundings is large, so energy is lost much faster than at 0 °C (1); the effective power for vaporization is smaller and the boiling section is lengthened more (while melting, the ice may even gain energy from the surroundings), so the ratio is too large (1).', '1+1'),
     P(1, 2, r'提出一個改善方法，令 (a) 的比更接近 (b) 的值。', r'Suggest one improvement so that the ratio in (a) is closer to the value in (b).',
       r'把燒杯包上隔熱物料／加蓋（留小孔讓蒸氣逸出），減少沸騰時的能量損失。', r'Wrap the beaker with insulating material / cover it with a lid (with a small hole for steam to escape) to reduce energy loss during boiling.', '1A')],
    fig=hc(pts_10, 20, 2, -20, 120, 20, None, u=0.45)))

# ---------- S（7）：易 2、中 3、難 2 ----------
S(1, 2, 3, r'一個 80 W 的加熱器加熱 0.12 kg 的某固體。加熱曲線中熔化的平線歷時 5.0 min。假設沒有能量損失，求該物質的熔解比潛熱。',
  r'An 80 W heater heats 0.12 kg of a solid. The flat (melting) section of the heating curve lasts 5.0 min. Assuming no energy loss, find the specific latent heat of fusion of the substance.',
  r'$l=\dfrac{Pt}{m}=\dfrac{80\times(5.0\times60)}{0.12}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(80 * 300 / 0.12, 2), r'$l=\dfrac{Pt}{m}=\dfrac{80\times(5.0\times60)}{0.12}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(80 * 300 / 0.12, 2))
S(1, 2, 3, r'一個 100 W 的加熱器加熱 0.050 kg 的某液體。加熱曲線中沸騰的平線歷時 12 min，之後液體全部汽化。假設沒有能量損失，求該液體的汽化比潛熱。',
  r'A 100 W heater heats 0.050 kg of a liquid. The flat (boiling) section of the heating curve lasts 12 min, after which all the liquid has vaporized. Assuming no energy loss, find the specific latent heat of vaporization of the liquid.',
  r'$l=\dfrac{100\times(12\times60)}{0.050}$（1M）$=%s$ J kg$^{-1}$（1A）' % sci(100 * 720 / 0.05), r'$l=\dfrac{100\times(12\times60)}{0.050}$ (1M) $=%s$ J kg$^{-1}$ (1A)' % sci(100 * 720 / 0.05))
NUM['CS2'] = (100 * 720 / 0.05, 1.44e6)
# 中 3
lv = LF * 13.5 / 2.0
S(2, 2, 3, r'用功率恆定的加熱器把一些冰加熱，直至全部變成蒸氣。加熱曲線中熔化的平線歷時 2.0 min，沸騰的平線歷時 13.5 min。假設沒有能量損失，由此估算水的汽化比潛熱。' + gz,
  r'Some ice is heated by a heater of constant power until it all becomes steam. The flat section for melting lasts 2.0 min and that for boiling lasts 13.5 min. Assuming no energy loss, estimate the specific latent heat of vaporization of water.' + ge,
  r'同一質量和功率，$l\propto t$（1M）：$l_v=3.34\times10^{5}\times\dfrac{13.5}{2.0}=%s$ J kg$^{-1}$（1A）' % sci(lv), r'Same mass and power, so $l\propto t$ (1M): $l_v=3.34\times10^{5}\times\dfrac{13.5}{2.0}=%s$ J kg$^{-1}$ (1A)' % sci(lv))
c = 120 * 180 / (0.30 * 30)
S(2, 2, 3, r'0.30 kg 的某固體以 120 W 的加熱器加熱。在加熱曲線中，物質全部熔化後，溫度在 3.0 min 內上升了 30 °C。假設沒有能量損失，求該物質液態時的比熱容量。',
  r'0.30 kg of a solid is heated by a 120 W heater. On the heating curve, after the substance has all melted, its temperature rises by 30 °C in 3.0 min. Assuming no energy loss, find the specific heat capacity of the substance in the liquid state.',
  r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{120\times(3.0\times60)}{0.30\times30}$（1M）$=%s$ %s（1A）' % (g(c), UC), r'$c=\dfrac{Pt}{m\Delta T}=\dfrac{120\times(3.0\times60)}{0.30\times30}$ (1M) $=%s$ %s (1A)' % (g(c), UC))
NUM['CS4'] = (c, 2400)
S(2, 2, 3, r'0.40 kg 的某固體以穩定速率加熱。在它的「溫度–所供給能量」線圖中，平線由 24 kJ 開始至 60 kJ 結束。假設沒有能量損失，求該物質的熔解比潛熱。',
  r'0.40 kg of a solid is heated at a steady rate. On its graph of temperature against energy supplied, the flat section starts at 24 kJ and ends at 60 kJ. Assuming no energy loss, find the specific latent heat of fusion of the substance.',
  r'$Q=60-24=36$ kJ（1M）；$l=\dfrac{36\times10^{3}}{0.40}=%s$ J kg$^{-1}$（1A）' % sci(36e3 / 0.4, 2), r'$Q=60-24=36$ kJ (1M); $l=\dfrac{36\times10^{3}}{0.40}=%s$ J kg$^{-1}$ (1A)' % sci(36e3 / 0.4, 2))
# 難 2
l = (50 * 180 + 100 * 240) / 0.20
S(3, 3, 4, r'0.20 kg 的某固體在熔點開始熔化。首 3.0 min 以 50 W 的加熱器加熱，之後把功率調高至 100 W，再過 4.0 min 固體剛好全部熔化。假設沒有能量損失，求該物質的熔解比潛熱。',
  r'0.20 kg of a solid starts to melt at its melting point. It is heated by a 50 W heater for the first 3.0 min; the power is then raised to 100 W, and after another 4.0 min the solid has just melted completely. Assuming no energy loss, find the specific latent heat of fusion of the substance.',
  r'$Q=50\times180+100\times240=%s$ J（1M+1A）；$l=\dfrac{%s}{0.20}=%s$ J kg$^{-1}$（1A）' % (g(50 * 180 + 100 * 240), g(50 * 180 + 100 * 240), sci(l)),
  r'$Q=50\times180+100\times240=%s$ J (1M+1A); $l=\dfrac{%s}{0.20}=%s$ J kg$^{-1}$ (1A)' % (g(50 * 180 + 100 * 240), g(50 * 180 + 100 * 240), sci(l)))
NUM['CS6'] = (l, 1.65e5)
l = 2200 * 6.0 * 15
S(3, 3, 4, r'某熔融物質在空氣中冷卻，向周圍放出能量的速率恆定。在冷卻曲線上，液態時溫度每分鐘下降 6.0 °C，凝固的平線歷時 15 min。該物質液態時的比熱容量是 2200 ' + UC + '。求該物質的熔解比潛熱。',
  r'A molten substance cools in air, losing energy to the surroundings at a constant rate. On its cooling curve, the temperature of the liquid falls by 6.0 °C per minute, and the flat (freezing) section lasts 15 min. The specific heat capacity of the liquid is 2200 ' + UC + '. Find the specific latent heat of fusion of the substance.',
  r'設質量為 $m$：每分鐘放出能量 $=m\times2200\times6.0$（1M）；$ml=m\times2200\times6.0\times15$（1M）；$l=%s$ J kg$^{-1}$（1A）' % sci(l),
  r'Let the mass be $m$: energy lost per minute $=m\times2200\times6.0$ (1M); $ml=m\times2200\times6.0\times15$ (1M); $l=%s$ J kg$^{-1}$ (1A)' % sci(l))
NUM['CS7'] = (l, 1.98e5)


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, (i, q[k])
            assert '@' not in q['why_zh'] + q['why_en'], i
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, i
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
    for k, (v, ref) in NUM.items():
        assert abs(v - ref) <= 2e-3 * abs(ref) + 1e-9, (k, v, ref)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('latent', 'MC'): 33, ('latent', 'SQ'): 20, ('latent', 'S'): 13,
                           ('curve', 'MC'): 17, ('curve', 'SQ'): 10, ('curve', 'S'): 7}), cnt
    assert len(Q) == 100
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 46 <= dd[2] <= 54 and 17 <= dd[3] <= 23, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    hasfig = lambda q: bool(q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    nf = sum(1 for q in Q if hasfig(q))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and hasfig(q))
    return dict(diff=dict(sorted(dd.items())), ans=dict(sorted(ans.items())), figs=nf, sq_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
