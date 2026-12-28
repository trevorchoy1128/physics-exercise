# D4 新題：批次 D4-b6（多個電器同一插座、電能與電費）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批未用溫度計／燈泡圖）

TOPICS = {'sockets': {'zh': '多個電器同一插座', 'en': 'Multiple appliances on one socket'},
          'cost': {'zh': '電能與電費', 'en': 'Electrical energy and cost'}}
V = 220


# ---------------- 數字格式 ----------------
def _q(x, d):
    return Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    ex = math.floor(math.log10(abs(float('%.12g' % x))))
    d = n - 1 - ex
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (ex + 1):
        d -= 1
        v = _q(x, d)
    if d < 0:
        return '%d' % int(v)
    return '%.*f' % (d, v)


def dp(x, d=2):
    return '%.*f' % (d, _q(x, d))


def M(x):
    """金額（兩位小數）。"""
    return r'\$' + dp(x, 2)


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = _q(x / 10 ** e, n - 1)
    if abs(m) >= 10:
        e += 1
        m = _q(x / 10 ** e, n - 1)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def W(*pts):
    return r'\draw ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)


def mains(loads, lang, fuse=None, sw=False, step=2.2, H=2.6):
    """220 V 市電（交流電源符號）並聯數件電器（方框）。loads: [(標籤, 小字)]。fuse: 主保險絲標籤。"""
    zh = lang == 'zh'
    n = len(loads)
    xs = [2.6 + i * step for i in range(n)]
    xr = xs[-1]
    b = PIC
    b += r'\draw (0,0) to[sV] (0,%.3f);' % H
    b += r'\node[left,inner sep=6pt,align=right,font=\footnotesize] at (-0.3,%.3f) {%s};' % (H / 2, '220 V\\\\' + ('市電' if zh else 'mains'))
    if fuse:
        b += r'\draw (0,%.3f) to[fuse] (1.7,%.3f);' % (H, H)
        b += r'\node[above,inner sep=4pt] at (0.85,%.3f) {%s};' % (H + 0.15, fuse)
        b += W((1.7, H), (xr, H))
    else:
        b += W((0, H), (xr, H))
    b += W((0, 0), (xr, 0))
    for i, (x, (lab, sub)) in enumerate(zip(xs, loads)):
        if sw:
            b += r'\draw (%.3f,%.3f) to[nos] (%.3f,%.3f) to[generic] (%.3f,0);' % (x, H, x, H * 0.62, x)
            b += r'\node[left,inner sep=6pt,font=\footnotesize] at (%.3f,%.3f) {S$_{%s}$};' % (x - 0.1, H * 0.81, lab)
        else:
            b += r'\draw (%.3f,%.3f) to[generic] (%.3f,0);' % (x, H, x)
        yy = H * 0.31 if sw else H / 2
        b += r'\node[right,inner sep=5pt,align=left,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x + 0.18, yy, lab + ('\\\\' + sub if sub else ''))
        if i < n - 1:
            b += dot(x, H) + dot(x, 0)
    return b + END


def strip(apps, lang, n_sock=None, rating=None, fuse=None, w=1.6, name=None):
    """拖板正面：n_sock 個插座，apps=[(名稱, 額定值) 或 None]。"""
    zh = lang == 'zh'
    n = n_sock or len(apps)
    L = 0.6 + n * w
    b = PIC
    b += r'\draw[thick,rounded corners=4pt,fill=gray!8] (0,0) rectangle (%.3f,1.1);' % L
    for i in range(n):
        cx = 0.3 + (i + 0.5) * w
        b += r'\draw[fill=white,rounded corners=2pt] (%.3f,0.2) rectangle (%.3f,0.9);' % (cx - 0.38, cx + 0.38)
        b += r'\fill (%.3f,0.66) rectangle (%.3f,0.78);' % (cx - 0.05, cx + 0.05)
        b += r'\fill (%.3f,0.32) rectangle (%.3f,0.44) (%.3f,0.32) rectangle (%.3f,0.44);' % (cx - 0.22, cx - 0.12, cx + 0.12, cx + 0.22)
        a = apps[i] if i < len(apps) else None
        if a:
            nm, rt = a
            b += r'\draw (%.3f,0.9) -- (%.3f,1.5);' % (cx, cx)
            b += r'\node[above,align=center,font=\footnotesize,inner sep=2pt] at (%.3f,1.5) {%s\\%s};' % (cx, nm, rt)
    b += r'\draw[thick] (0,0.55) .. controls (-0.8,0.55) and (-0.8,-0.5) .. (-1.4,-0.5);'
    b += r'\draw[thick,fill=white,rounded corners=2pt] (-2.3,-0.85) rectangle (-1.4,-0.15);'
    b += r'\node[font=\scriptsize] at (-1.85,-0.5) {%s};' % ('插頭' if zh else 'plug')
    if fuse:
        b += r'\node[below,font=\footnotesize,align=center] at (-1.85,-0.9) {%s};' % (('內有 %s\\\\保險絲' % fuse) if zh else ('%s fuse\\\\inside' % fuse))
    if rating:
        b += r'\node[below,font=\footnotesize] at (%.3f,-0.05) {%s};' % (L / 2, ('拖板標示：' if zh else 'Marked on the strip: ') + rating)
    if name:
        b += r'\node[right,font=\footnotesize] at (%.3f,0.55) {%s};' % (L + 0.1, name)
    return b + END


def table(rows, hw=2.6, cw=1.6, rh=0.62):
    """rows: [(標題, [值...]), ...]，每行一列。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def ctable(head, rows, widths, rh=0.62):
    """直行表格：head=[欄名...]，rows=[[值...]...]，widths=[每欄闊度]。"""
    Wd = sum(widths)
    nr = len(rows) + 1
    Ht = rh * nr
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, nr):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[thick]' if r == 1 else '', -r * rh, Wd, -r * rh)
    x = 0
    xs = []
    for w in widths:
        xs.append(x + w / 2)
        x += w
        if x < Wd - 1e-9:
            b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, row in enumerate([head] + rows):
        y = -(r + 0.5) * rh
        for cx, v in zip(xs, row):
            b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (cx, y, v)
    return b + END


def cards(items, w=2.8, gap=0.4):
    """電器額定值標籤：items=[(名稱, [行...]), ...]。"""
    b = PIC
    hmax = max(0.42 * len(l) + 0.8 for _, l in items)
    for i, (title, lines) in enumerate(items):
        x = i * (w + gap)
        b += r'\draw[thick,rounded corners=3pt] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + w, hmax)
        yy = hmax - 0.3
        b += r'\node[font=\footnotesize\bfseries] at (%.3f,%.3f) {%s};' % (x + w / 2, yy, title)
        yy -= 0.45
        for t in lines:
            b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x + w / 2, yy, t)
            yy -= 0.42
    return b + END


def meter(readings, labels):
    """千瓦小時計讀數；最後一位（灰底）代表十分之一 kW h。"""
    b = PIC
    for k, (r, lab) in enumerate(zip(readings, labels)):
        y = -k * 1.2
        for i, d in enumerate(r):
            x = 2.6 + i * 0.55
            fill = 'gray!30' if i == len(r) - 1 else 'white'
            b += r'\draw[fill=%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y, x + 0.55, y + 0.7)
            b += r'\node at (%.3f,%.3f) {\large %s};' % (x + 0.275, y + 0.35, d)
        b += r'\node[right,font=\small] at (%.3f,%.3f) {kW h};' % (2.6 + len(r) * 0.55 + 0.1, y + 0.35)
        b += r'\node[left,font=\small] at (2.5,%.3f) {%s};' % (y + 0.35, lab)
    return b + END


def _tick(v):
    s = ('%.4f' % v).rstrip('0').rstrip('.')
    return s


def sgraph(steps, xmax, ymax, nx, ny, xlab, ylab, W_=6.0, extra=''):
    """階梯圖（正方形格）：steps=[(x0, x1, y), ...]。"""
    H = W_ / nx * ny
    sx, sy = W_ / xmax, H / ymax
    t = PIC
    for i in range(nx * 2 + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (W_ * i / (nx * 2), W_ * i / (nx * 2), H)
    for j in range(ny * 2 + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / (ny * 2), W_, H * j / (ny * 2))
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (W_ * i / nx, W_ * i / nx, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (H * j / ny, W_, H * j / ny)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W_ + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    for i in range(1, nx + 1):
        t += r'\node[below] at (%.3f,0) {\footnotesize %s};' % (W_ * i / nx, _tick(xmax * i / nx))
    for j in range(1, ny + 1):
        t += r'\node[left] at (0,%.3f) {\footnotesize %s};' % (H * j / ny, _tick(ymax * j / ny))
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    path, prev = [], None
    for (a, c, p) in steps:
        if prev is not None and abs(prev - p) > 1e-9:
            path.append('(%.3f,%.3f)' % (a * sx, prev * sy))
        path.append('(%.3f,%.3f)' % (a * sx, p * sy))
        path.append('(%.3f,%.3f)' % (c * sx, p * sy))
        prev = p
    t += r'\draw[very thick] ' + ' -- '.join(path) + ';'
    return t + extra + END



def sock_icon(cx, cy):
    """插座孔（三個小方塊）。"""
    return (r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx - 0.05, cy + 0.12, cx + 0.05, cy + 0.24) +
            r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f) (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx - 0.22, cy - 0.2, cx - 0.12, cy - 0.08, cx + 0.12, cy - 0.2, cx + 0.22, cy - 0.08))


def chain(wall, nA, nB, appA, appsB):
    """拖板 B 插在拖板 A 上。appA=(名稱, 功率)；appsB=[(名稱, 功率), (名稱, 功率)]。"""
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    b += r'\draw[thick,rounded corners=2pt] (0,0) rectangle (1.0,1.0);' + sock_icon(0.5, 0.5)
    b += r'\node[below,font=\footnotesize] at (0.5,0) {%s};' % wall
    b += r'\draw[thick,rounded corners=3pt,fill=gray!8] (2.0,0.15) rectangle (5.6,0.85); \node at (4.4,0.5) {%s};' % nA
    b += r'\draw[thick] (1.0,0.5) -- (2.0,0.5); \fill (0.92,0.42) rectangle (1.08,0.58);'
    b += r'\draw (2.9,0.85) -- (2.9,1.5) node[above,align=center,font=\footnotesize] {%s\\%s};' % appA
    b += r'\draw[thick] (3.4,0.15) -- (3.4,-1.3) -- (6.4,-1.3); \fill (3.32,0.07) rectangle (3.48,0.23);'
    b += r'\draw[thick,rounded corners=3pt,fill=gray!8] (6.4,-1.65) rectangle (10.0,-0.95); \node at (8.2,-1.3) {%s};' % nB
    for x, a in zip((7.3, 9.1), appsB):
        b += r'\draw (%.2f,-0.95) -- (%.2f,-0.3) node[above,align=center,font=\footnotesize] {%s\\%s};' % ((x, x) + a)
    return b + r'\end{tikzpicture}'


def figs2(fz, fe):
    return {'fig_zh': fz, 'fig_en': fe}


# ---------------- MC / SQ / S ----------------
_LET = iter('CADBBDACDBCAADCBBCDAACBDDBACCDAB' 'BADCDCABACDBDBCA' * 3)


def mc(diff, topic, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or next(_LET)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = opts
        d['_chk'] = correct
    d.update(kw)
    return d


def mcf(diff, topic, zh, en, opts, ans, why_zh, why_en, **kw):
    """選項次序固定（例如保險絲由小至大）。ans 是正確選項（字串或 tuple）。"""
    i = opts.index(ans)
    return mc(diff, topic, zh, en, ans, opts[:i] + opts[i + 1:], why_zh, why_en, letter='ABCD'[i], **kw)


def st(k):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[k]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def I_(p):
    return p / V


Q = []
MZ = '市電電壓為 220 V。'
ME = 'The mains voltage is 220 V.'
SK = 'sockets'
CO = 'cost'

# ======================================================================
#  sockets — MC（33）
# ======================================================================
# 1 易：再插一部相同的電暖爐
I1 = 5.0
It1 = 2 * I1
Q.append(mc(1, SK,
    r'一部電暖爐插在拖板上運作時，流過拖板插頭的電流是 5.0 A。把另一部相同的電暖爐插在同一個拖板上，兩部同時運作。%s流過拖板插頭的總電流是多少？' % MZ,
    r'When a heater on an extension strip is working, the current through the plug of the strip is 5.0 A. An identical heater is plugged into the same strip and both work at the same time. %s What is the total current through the plug of the strip?' % ME,
    sf(It1) + ' A', [sf(I1) + ' A', sf(I1 / 2) + ' A', sf(I1 * 1.5) + ' A'],
    r'拖板上的插座並聯，每部電暖爐兩端都是 220 V，各自取用 5.0 A，總電流 $=5.0+5.0=%s$ A。%s A 是以為總電流不變；%s A 是誤以為兩部串聯而電流減半；%s A 是誤以為第二部只取用一半電流。' % (sf(It1), sf(I1), sf(I1 / 2), sf(I1 * 1.5)),
    r'The sockets are in parallel, so each heater has 220 V across it and draws 5.0 A; the total current $=5.0+5.0=%s$ A. %s A assumes the total does not change; %s A wrongly treats the heaters as in series and halves the current; %s A assumes the second heater draws only half the current.' % (sf(It1), sf(I1), sf(I1 / 2), sf(I1 * 1.5)), letter='A'))

# 2 易：開多一件電器，燈的電流及總電流
Q.append(mc(1, SK,
    r'一盞枱燈插在拖板上，並已亮着。小明把一部電暖爐插在同一拖板的另一個插座並開動。與開動電暖爐之前比較，流過枱燈的電流和流過拖板插頭的總電流有何改變？',
    r'A desk lamp is plugged into an extension strip and is switched on. A student then plugs an electric heater into another socket of the same strip and switches it on. Compared with before the heater is switched on, how do the current through the lamp and the total current through the plug of the strip change?',
    ('枱燈電流不變，總電流增加', 'current through lamp: unchanged; total current: increases'),
    [('枱燈電流減少，總電流不變', 'current through lamp: decreases; total current: unchanged'),
     ('枱燈電流減少，總電流增加', 'current through lamp: decreases; total current: increases'),
     ('枱燈電流不變，總電流不變', 'current through lamp: unchanged; total current: unchanged')],
    r'拖板上的插座互相並聯，每件電器兩端的電壓都是 220 V，所以枱燈的電流不變。總電流等於各支路電流之和，多了電暖爐的電流，故總電流增加。以為電流要「分給」電暖爐（枱燈電流減少）是常見錯誤。',
    r'The sockets of a strip are in parallel, so each appliance still has 220 V across it and the lamp current is unchanged. The total current is the sum of the branch currents, so it increases by the heater current. Thinking that the current is “shared out” so the lamp gets less is a common mistake.'))

# 3 易：三件小功率電器
p3 = [110, 150, 40]
It3 = sum(p3) / V
Q.append(mc(1, SK,
    r'一部電視機（110 W）、一部遊戲機（150 W）和一個條形音箱（40 W）經同一個拖板同時使用。%s流過拖板插頭的總電流是多少？' % MZ,
    r'A television (110 W), a game console (150 W) and a sound bar (40 W) are used at the same time through the same extension strip. %s What is the total current through the plug of the strip?' % ME,
    sf(It3) + ' A', [sf(V / sum(p3)) + ' A', sf(sum(p3) / 110) + ' A', sf(sum(p3) / V * 10) + ' A'],
    r'總功率 $=110+150+40=300$ W，$I=\dfrac{300}{220}=%s$ A。%s A 是把 $V\div P$ 倒轉計算；%s A 是誤用 110 V；%s A 是小數點錯了一位。' % (sf(It3), sf(V / sum(p3)), sf(sum(p3) / 110), sf(It3 * 10)),
    r'Total power $=110+150+40=300$ W, so $I=\dfrac{300}{220}=%s$ A. %s A comes from $V\div P$; %s A uses 110 V by mistake; %s A has the decimal point in the wrong place.' % (sf(It3), sf(V / sum(p3)), sf(sum(p3) / 110), sf(It3 * 10))))

# 4 易：拖板哪部分電流最大（圖）
f4 = lambda L: strip([('X', ''), ('Y', ''), ('Z', '')], L, n_sock=3, fuse=None)
Q.append(mc(1, SK,
    r'圖示三件電器 X、Y 和 Z 插在一個拖板上，並同時運作。拖板以下哪一部分的電流最大？',
    r'The figure shows three appliances X, Y and Z plugged into an extension strip and working at the same time. In which part of the strip is the current the largest?',
    ('連接插頭與拖板的電線', 'the cable joining the plug to the strip'),
    [('接到 X 的插座的電線', 'the wire to the socket of X'), ('接到 Z 的插座的電線', 'the wire to the socket of Z'),
     ('各部分的電流都相同', 'the current is the same everywhere')],
    r'各插座並聯，三件電器的電流都要經過插頭和拖板電線，所以這條電線的電流等於三個支路電流之和，是最大的。拖板電線因此最易過熱。',
    r'The sockets are in parallel and the currents of all three appliances pass through the plug and the strip cable. The current there is the sum of the branch currents, so it is the largest. This is why the strip cable is the part most likely to overheat.',
    **figs2(f4('zh'), f4('en'))))

# 5 易：拖板上兩件電器的電壓及電流比較
Q.append(mc(1, SK,
    r'一個 65 W 的手提電腦充電器和一個 1300 W 的電熨斗插在同一個拖板上同時使用，拖板接到 220 V 市電。下列哪一項正確？',
    r'A 65 W laptop charger and a 1300 W electric iron are plugged into the same extension strip and used at the same time. The strip is connected to the 220 V mains. Which of the following is correct?',
    ('兩者兩端的電壓相同，流過電熨斗的電流較大。', 'The voltages across them are the same, and the current through the iron is larger.'),
    [('兩者的電流相同，電熨斗兩端的電壓較大。', 'The currents through them are the same, and the voltage across the iron is larger.'),
     ('兩者兩端的電壓相同，流過兩者的電流也相同。', 'The voltages across them are the same, and the currents through them are also the same.'),
     ('充電器兩端的電壓較大，流過充電器的電流較小。', 'The voltage across the charger is larger, and the current through the charger is smaller.')],
    r'拖板上的插座並聯，兩件電器兩端的電壓都是 220 V。$I=\dfrac{P}{V}$，電壓相同時功率較大的電熨斗電流較大（$\dfrac{1300}{220}=%s$ A，充電器只有 $\dfrac{65}{220}=%s$ A）。「電流相同」是誤以為兩者串聯。' % (sf(1300 / V), sf(65 / V)),
    r'The sockets of a strip are in parallel, so both appliances have 220 V across them. Since $I=\dfrac{P}{V}$, at the same voltage the iron of larger power draws the larger current ($\dfrac{1300}{220}=%s$ A, while the charger draws only $\dfrac{65}{220}=%s$ A). ‘Same current’ wrongly treats them as being in series.' % (sf(1300 / V), sf(65 / V))))

# 6 易：由電流求總功率
I6 = 6.5
Q.append(mc(1, SK,
    r'一個接到 220 V 市電的拖板上有數件電器同時運作，流過拖板插頭的總電流是 %s A。這些電器的總功率是多少？' % sf(I6, 2),
    r'Several appliances on an extension strip connected to the 220 V mains are working at the same time. The total current through the plug of the strip is %s A. What is the total power of the appliances?' % sf(I6, 2),
    sf(V * I6) + ' W', [sf(V / I6) + ' W', sf(I6 ** 2 * 1.0) + ' W', sf(V * I6 / 1000) + ' W'],
    r'$P=VI=220\times%s=%s$ W。%s W 是 $V\div I$；%s W 是誤用 $I^2$；%s W 是把 W 當作 kW 再除以 1000。' % (sf(I6, 2), sf(V * I6), sf(V / I6), sf(I6 ** 2), sf(V * I6 / 1000)),
    r'$P=VI=220\times%s=%s$ W. %s W is $V\div I$; %s W uses $I^2$ by mistake; %s W wrongly divides by 1000.' % (sf(I6, 2), sf(V * I6), sf(V / I6), sf(I6 ** 2), sf(V * I6 / 1000))))

# 7 易（25）：兩件電器電流比
Q.append(mc(1, SK,
    r'一部 2000 W 的電暖爐和一部 500 W 的抽濕機插在同一個拖板上同時使用。流過電暖爐的電流與流過抽濕機的電流之比是多少？',
    r'A 2000 W electric heater and a 500 W dehumidifier are plugged into the same extension strip and used at the same time. What is the ratio of the current through the heater to the current through the dehumidifier?',
    '4 : 1', ['1 : 4', '2 : 1', '16 : 1'],
    r'兩者並聯，電壓相同，$I=\dfrac{P}{V}\propto P$，所以 $I_1:I_2=2000:500=4:1$。1 : 4 把比倒轉；2 : 1 誤用 $P\propto I^2$（只適用於同一電阻）；16 : 1 把比平方。',
    r'They are in parallel with the same voltage, so $I=\dfrac{P}{V}\propto P$ and $I_1:I_2=2000:500=4:1$. 1 : 4 is the inverse; 2 : 1 wrongly uses $P\propto I^2$ (true only for the same resistance); 16 : 1 squares the ratio.'))

# 8 中：加入哪件電器會燒斷保險絲
Pmax13 = 13 * V
base8 = 1500
o8 = [600, 900, 1200, 1500]
blow8 = [p for p in o8 if base8 + p > Pmax13]
assert blow8 == [1500]
Q.append(mcf(2, SK,
    r'一個裝有 13 A 保險絲的拖板接到 220 V 市電，拖板上一部 1500 W 的電暖爐正在運作。再把以下哪一件電器插在拖板上同時開動，會令保險絲燒斷？',
    r'An extension strip fitted with a 13 A fuse is connected to the 220 V mains. A 1500 W heater on the strip is working. Which of the following appliances, if also plugged into the strip and switched on, will blow the fuse?',
    [('600 W 攪拌機', '600 W blender'), ('900 W 多士爐', '900 W toaster'), ('1200 W 微波爐', '1200 W microwave oven'), ('1500 W 風筒', '1500 W hair dryer')],
    ('1500 W 風筒', '1500 W hair dryer'),
    r'保險絲容許的最大總功率 $=VI=220\times13=%d$ W。電暖爐已用 1500 W，餘下 %d W。只有 1500 W 風筒令總功率（3000 W）超過 %d W，即電流 $\dfrac{3000}{220}=%s$ A $>13$ A。' % (Pmax13, Pmax13 - base8, Pmax13, sf(3000 / V)),
    r'The greatest total power allowed by the fuse is $VI=220\times13=%d$ W. The heater uses 1500 W, leaving %d W. Only the 1500 W hair dryer makes the total (3000 W) exceed %d W, i.e. a current of $\dfrac{3000}{220}=%s$ A $>13$ A.' % (Pmax13, Pmax13 - base8, Pmax13, sf(3000 / V))))
# 9 中：最多可再加的功率
k9 = 2200
Q.append(mc(2, SK,
    r'一個拖板的插頭裝有 13 A 保險絲，拖板接到 220 V 市電。拖板上一個 2.2 kW 的電水煲正在運作。在保險絲不會燒斷的情況下，拖板上其他電器的總功率最大可以是多少？',
    r'The plug of an extension strip is fitted with a 13 A fuse and the strip is connected to the 220 V mains. A 2.2 kW kettle on the strip is working. Without blowing the fuse, what is the greatest total power of the other appliances on the strip?',
    '%d W' % (Pmax13 - k9), ['%d W' % Pmax13, '%d W' % (Pmax13 + k9), '%d W' % (Pmax13 // 2)],
    r'最大總功率 $=220\times13=%d$ W，減去電水煲的 2200 W，得 %d W。%d W 忘了減去電水煲；%d W 把兩者相加；%d W 是把最大功率平分。' % (Pmax13, Pmax13 - k9, Pmax13, Pmax13 + k9, Pmax13 // 2),
    r'Greatest total power $=220\times13=%d$ W. Subtracting the kettle’s 2200 W gives %d W. %d W forgets to subtract the kettle; %d W adds them; %d W halves the maximum.' % (Pmax13, Pmax13 - k9, Pmax13, Pmax13 + k9, Pmax13 // 2), letter='B'))

# 10 中：10 A 拖板最多幾部 450 W 暖爐
n10 = int(10 * V // 450)
Q.append(mc(2, SK,
    r'一個課室的拖板標有「220 V, 10 A」。在不超過拖板額定電流的情況下，最多可以有多少部 450 W 的小型暖風機同時插在這個拖板上使用？',
    r'An extension strip in a classroom is marked ‘220 V, 10 A’. Without exceeding the current rating of the strip, what is the greatest number of 450 W fan heaters that can be used on the strip at the same time?',
    str(n10), [str(n10 + 1), str(n10 - 1), str(int(10000 // 450))],
    r'最大總功率 $=220\times10=2200$ W，$\dfrac{2200}{450}=%s$，只可取 %d 部（不可進位）。%d 是四捨五入進位的錯誤；%d 是把 10 A 誤當作 10 kW（$10000\div450$）。' % (sf(2200 / 450), n10, n10 + 1, int(10000 // 450)),
    r'Greatest total power $=220\times10=2200$ W and $\dfrac{2200}{450}=%s$, so only %d heaters (do not round up). %d rounds up; %d wrongly takes 10 A as 10 kW ($10000\div450$).' % (sf(2200 / 450), n10, n10 + 1, int(10000 // 450))))

# 11 中：兩件電器的等效電阻
R11 = V ** 2 / 3300
Q.append(mc(2, SK,
    r'一個 2200 W 的電水煲和一個 1100 W 的多士爐插在同一個拖板上，接 220 V 市電同時運作。從拖板插頭看進去，兩件電器的總電阻是多少？',
    r'A 2200 W kettle and a 1100 W toaster are plugged into the same extension strip and work at the same time on the 220 V mains. What is the total resistance of the two appliances as seen from the plug of the strip?',
    sf(R11) + r' $\Omega$', [r'66.0 $\Omega$', r'22.0 $\Omega$', r'33.0 $\Omega$'],
    r'$R_1=\dfrac{220^2}{2200}=22\ \Omega$，$R_2=\dfrac{220^2}{1100}=44\ \Omega$。並聯：$R=\dfrac{22\times44}{22+44}=%s\ \Omega$（或 $R=\dfrac{V^2}{P_{\text{總}}}=\dfrac{220^2}{3300}$）。66.0 $\Omega$ 是誤當串聯；22.0 $\Omega$ 只計電水煲；33.0 $\Omega$ 是兩個電阻的平均值。' % sf(R11),
    r'$R_1=\dfrac{220^2}{2200}=22\ \Omega$ and $R_2=\dfrac{220^2}{1100}=44\ \Omega$. In parallel, $R=\dfrac{22\times44}{22+44}=%s\ \Omega$ (or $R=\dfrac{V^2}{P_{\text{total}}}=\dfrac{220^2}{3300}$). 66.0 $\Omega$ treats them as in series; 22.0 $\Omega$ is the kettle alone; 33.0 $\Omega$ is the average.' % sf(R11)))

# 12 中：哪件電器電流最大（不同電壓）
c12 = {'A': (220, 1500), 'B': (110, 900), 'C': (220, 2000), 'D': (12, 48)}
cur12 = {k: p / v for k, (v, p) in c12.items()}
best12 = max(cur12, key=cur12.get)
o12 = [('「%d V, %d W」' % c12[k], '‘%d V, %d W’' % c12[k]) for k in 'ABCD']
Q.append(mcf(2, SK,
    r'以下四件電器都在額定電壓下正常運作。哪一件的工作電流最大？',
    r'Each of the following four appliances works normally at its rated voltage. Which one draws the largest current?',
    o12, o12['ABCD'.index(best12)],
    r'$I=\dfrac{P}{V}$：A %s A，B %s A，C %s A，D %s A。C 最大。只看功率或只看電壓都不能判斷，要計 $P\div V$。' % tuple(sf(cur12[k]) for k in 'ABCD'),
    r'$I=\dfrac{P}{V}$: A %s A, B %s A, C %s A, D %s A. C is the largest. Neither the power nor the voltage alone decides it; calculate $P\div V$.' % tuple(sf(cur12[k]) for k in 'ABCD')))
# 13 中：拖板安全判斷
Q.append(mc(2, SK,
    r'以下有關使用拖板的陳述，哪些正確？\\(1) 若拖板上電器的總電流超過拖板電線的額定電流，電線可能過熱。\\(2) 把第二個拖板插在第一個拖板上，便可安全地使用更多大功率電器。\\(3) 拖板插頭內的保險絲可保護拖板的電線。',
    r'Which of the following statements about using an extension strip is/are correct?\\(1) If the total current of the appliances on the strip exceeds the current rating of the strip cable, the cable may overheat.\\(2) Plugging a second strip into the first strip allows more high-power appliances to be used safely.\\(3) The fuse in the plug of the strip protects the strip cable.',
    st('13'), [st('12'), st('23'), st('123')],
    r'(1) 正確：電流大，電線發熱多。(2) 錯誤：第二個拖板的電流全部經第一個拖板的電線和插頭，總電流更易超出額定值，更危險。(3) 正確：總電流過大時保險絲燒斷，截斷電路，電線不致過熱。',
    r'(1) Correct: a larger current produces more heating in the cable. (2) Incorrect: all the current of the second strip passes through the cable and plug of the first strip, so the total current is even more likely to exceed the rating. (3) Correct: when the total current is too large the fuse blows and breaks the circuit before the cable overheats.'))

# 14 中：選保險絲（髮型屋兩個風筒）
I14 = 2 * 1000 / V
Q.append(mcf(2, SK,
    r'髮型屋把兩個「220 V, 1000 W」的風筒插在同一個雙位插座上同時使用。可供選擇的保險絲有 3 A、5 A、10 A 和 13 A。雙位插座的插頭最適合裝上哪一個保險絲？',
    r'In a hair salon, two ‘220 V, 1000 W’ hair dryers are plugged into the same double adaptor and used at the same time. Fuses of 3 A, 5 A, 10 A and 13 A are available. Which fuse is the most suitable for the plug of the adaptor?',
    ['3 A', '5 A', '10 A', '13 A'], '10 A',
    r'總電流 $=\dfrac{2000}{220}=%s$ A。保險絲額定值要略大於正常電流，所以選 10 A。3 A、5 A 會在正常使用時燒斷；13 A 太大，過量電流時未必及時燒斷。' % sf(I14),
    r'Total current $=\dfrac{2000}{220}=%s$ A. The fuse rating should be slightly above the normal current, so 10 A. 3 A and 5 A would blow in normal use; 13 A is larger than needed and may not blow in time when the current is too large.' % sf(I14)))

# 15 中：聖誕燈串數目（3 A）
n15 = int(3 * V // 24)
Q.append(mc(2, SK,
    r'商場用一個裝有 3 A 保險絲的拖板為聖誕燈飾供電，拖板接到 220 V 市電。每串燈飾的功率為 24 W，各串燈飾並聯。在保險絲不會燒斷的情況下，最多可以接多少串燈飾？',
    r'A shopping mall uses an extension strip fitted with a 3 A fuse to supply Christmas light strings. The strip is connected to the 220 V mains. Each light string has a power of 24 W and the strings are in parallel. Without blowing the fuse, what is the greatest number of light strings that can be connected?',
    str(n15), [str(n15 + 1), '9', '13'],
    r'最大總功率 $=220\times3=660$ W，$\dfrac{660}{24}=27.5$，只可取 %d 串。%d 是進位的錯誤；9 是 $220\div24$（漏乘電流）；13 是誤用 110 V（$110\times3\div24$）。' % (n15, n15 + 1),
    r'Greatest total power $=220\times3=660$ W and $\dfrac{660}{24}=27.5$, so only %d strings. %d rounds up; 9 is $220\div24$ (forgetting the current); 13 uses 110 V by mistake ($110\times3\div24$).' % (n15, n15 + 1)))

# 16 中：平板充電車選保險絲
I16 = 32 * 24 / V
Q.append(mcf(2, SK,
    r'學校的平板電腦充電車上有 32 個充電器，每個充電器從市電取用 24 W。全部充電器同時使用時，充電車經一個插頭接到 220 V 市電。可供選擇的保險絲有 1 A、3 A、5 A 和 13 A。插頭最適合裝上哪一個保險絲？',
    r'A tablet charging cart in a school has 32 chargers, each taking 24 W from the mains. When all the chargers are in use, the cart is connected to the 220 V mains through one plug. Fuses of 1 A, 3 A, 5 A and 13 A are available. Which fuse is the most suitable for the plug?',
    ['1 A', '3 A', '5 A', '13 A'], '5 A',
    r'總功率 $=32\times24=768$ W，$I=\dfrac{768}{220}=%s$ A。要選略大於 %s A 的保險絲，即 5 A。只計一個充電器（0.109 A）會選 1 A；3 A 小於總電流，正常使用時會燒斷。' % (sf(I16), sf(I16)),
    r'Total power $=32\times24=768$ W, $I=\dfrac{768}{220}=%s$ A. Choose the fuse slightly above %s A, i.e. 5 A. Using one charger only (0.109 A) gives 1 A; 3 A is below the total current and would blow in normal use.' % (sf(I16), sf(I16))))

# 17 中：3D 打印機數目
n17 = int(13 * V // 250)
Q.append(mc(2, SK,
    r'STEM 室有一個裝有 13 A 保險絲的拖板，接 220 V 市電。每部 3D 打印機打印時的功率為 250 W。在保險絲不會燒斷的情況下，最多可以有多少部 3D 打印機經這個拖板同時打印？',
    r'A STEM room has an extension strip fitted with a 13 A fuse, connected to the 220 V mains. Each 3D printer has a power of 250 W when printing. Without blowing the fuse, what is the greatest number of 3D printers that can print at the same time through this strip?',
    str(n17), [str(n17 + 1), '13', '52'],
    r'$\dfrac{220\times13}{250}=%s$，取 %d 部。%d 是進位；13 是把保險絲的安培數當成部數；52 是把 13 A 誤當作 13 kW（$13\times1000\div250$）。' % (sf(13 * V / 250), n17, n17 + 1),
    r'$\dfrac{220\times13}{250}=%s$, so %d printers. %d rounds up; 13 takes the fuse rating as the number of printers; 52 comes from $13\times1000\div250$.' % (sf(13 * V / 250), n17, n17 + 1)))

# 18 中：由總電流求未知功率
I18, P18a = 12.5, 1500
P18 = I18 * V - P18a
Q.append(mc(2, SK,
    r'一個拖板接 220 V 市電，拖板上只有一部 1500 W 的電暖爐和一部未知功率的電器 X 同時運作。流過拖板插頭的總電流為 12.5 A。X 的功率是多少？',
    r'An extension strip on the 220 V mains has only a 1500 W heater and an appliance X of unknown power working at the same time. The total current through the plug of the strip is 12.5 A. What is the power of X?',
    '%d W' % P18, ['%d W' % (I18 * V), '%d W' % (I18 * V + P18a), sf((I18 - P18a / V) * V / 2) + ' W'],
    r'總功率 $=220\times12.5=2750$ W，$P_X=2750-1500=%d$ W。2750 W 忘了減去電暖爐；4250 W 把兩者相加；625 W 多除了 2。' % P18,
    r'Total power $=220\times12.5=2750$ W, so $P_X=2750-1500=%d$ W. 2750 W forgets the heater; 4250 W adds instead of subtracting; 625 W wrongly halves the answer.' % P18))

# 19 中：逐一開動電器，第幾件令保險絲燒斷
seq19 = [800, 1200, 600, 500]
cum19, k19 = 0, None
for i, p in enumerate(seq19):
    cum19 += p
    if cum19 > 13 * V and k19 is None:
        k19 = i
assert k19 == 3
Q.append(mcf(2, SK,
    r'小明把四件電器逐一插在一個裝有 13 A 保險絲的拖板上並開動，次序為 800 W、1200 W、600 W、500 W，已開動的電器一直運作。拖板接 220 V 市電。開動哪一件電器時，保險絲會燒斷？',
    r'A student plugs four appliances one by one into an extension strip fitted with a 13 A fuse and switches each on, in the order 800 W, 1200 W, 600 W, 500 W. Appliances already switched on keep working. The strip is on the 220 V mains. When which appliance is switched on will the fuse blow?',
    [('第二件（1200 W）', 'the 2nd (1200 W)'), ('第三件（600 W）', 'the 3rd (600 W)'), ('第四件（500 W）', 'the 4th (500 W)'), ('保險絲不會燒斷', 'the fuse does not blow')],
    ('第四件（500 W）', 'the 4th (500 W)'),
    r'最大功率 $=220\times13=2860$ W。累積功率：800 W、2000 W、2600 W、3100 W。開動第四件時總功率 3100 W，電流 $\dfrac{3100}{220}=%s$ A $>13$ A，保險絲燒斷。雖然 500 W 本身功率最小，但要看總功率。' % sf(3100 / V),
    r'Greatest power $=220\times13=2860$ W. The running totals are 800 W, 2000 W, 2600 W and 3100 W. When the 4th is switched on the total is 3100 W, a current of $\dfrac{3100}{220}=%s$ A $>13$ A, so the fuse blows. Although 500 W is the smallest appliance, it is the total power that matters.' % sf(3100 / V)))

# 20 中：電流–時間圖求第二件電器功率
st20 = [(0, 2, 4.0), (2, 5, 9.0), (5, 8, 5.0)]
P20 = (9.0 - 4.0) * V
g20 = lambda L: sgraph(st20, 8, 10, 8, 5, r'$t$ / min', r'$I$ / A', W_=6.4)
Q.append(mc(2, SK,
    r'一個拖板接 220 V 市電。圖示流過拖板插頭的電流 $I$ 隨時間 $t$ 的變化：在 $t=0$ 時開動電器 X，在 $t=2$ min 時開動電器 Y，在 $t=5$ min 時關掉其中一件電器。在 $t=5$ min 時被關掉的是哪一件電器？Y 的功率是多少？',
    r'An extension strip is connected to the 220 V mains. The graph shows how the current $I$ through the plug of the strip varies with time $t$. Appliance X is switched on at $t=0$, appliance Y at $t=2$ min, and one of them is switched off at $t=5$ min. Which appliance is switched off at $t=5$ min, and what is the power of Y?',
    ('關掉 X；Y 的功率 %d W' % P20, 'X is switched off; power of Y = %d W' % P20),
    [('關掉 Y；Y 的功率 %d W' % P20, 'Y is switched off; power of Y = %d W' % P20),
     ('關掉 X；Y 的功率 %d W' % (9.0 * V), 'X is switched off; power of Y = %d W' % (9.0 * V)),
     ('關掉 Y；Y 的功率 %d W' % (4.0 * V), 'Y is switched off; power of Y = %d W' % (4.0 * V))],
    r'X 的電流 4.0 A。開動 Y 後電流增至 9.0 A，故 Y 的電流 $=5.0$ A，$P_Y=220\times5.0=%d$ W。$t=5$ min 時電流減少 4.0 A，等於 X 的電流，所以關掉的是 X。1980 W 是兩件電器的總功率；880 W 是 X 的功率。' % P20,
    r'X draws 4.0 A. When Y is switched on the current rises to 9.0 A, so Y draws 5.0 A and $P_Y=220\times5.0=%d$ W. At $t=5$ min the current falls by 4.0 A, which is the current of X, so X is switched off. 1980 W is the total power of both; 880 W is the power of X.' % P20,
    **figs2(g20('zh'), g20('en'))))

# 21 中：30 A 斷路器，哪組電器可同時使用
ap21 = {'k': 2400, 'o': 2500, 'd': 1800, 'i': 2000}
lim21 = 30 * V
grp21 = {'A': 'koi', 'B': 'kodi', 'C': 'odi', 'D': 'kod'}
ok21 = [g for g, s in grp21.items() if sum(ap21[c] for c in s) <= lim21]
assert ok21 == ['C']
nm21 = {'k': ('電水煲', 'kettle'), 'o': ('焗爐', 'oven'), 'd': ('洗碗碟機', 'dishwasher'), 'i': ('電磁爐', 'induction cooker')}
opt21 = [('、'.join(nm21[c][0] for c in grp21[g]), ', '.join(nm21[c][1] for c in grp21[g])) for g in 'ABCD']
opt21[1] = ('全部四件電器', 'all four appliances')
Q.append(mcf(2, SK,
    r'廚房的插座電路接 220 V 市電，由一個 30 A 的斷路器保護。電路上的電器有：電水煲（2.4 kW）、焗爐（2.5 kW）、洗碗碟機（1.8 kW）和電磁爐（2.0 kW）。以下哪一組電器同時使用時，斷路器不會跳掣？',
    r'The socket circuit of a kitchen is on the 220 V mains and is protected by a 30 A circuit breaker. The appliances on the circuit are a kettle (2.4 kW), an oven (2.5 kW), a dishwasher (1.8 kW) and an induction cooker (2.0 kW). Which group of appliances can be used at the same time without tripping the circuit breaker?',
    opt21, opt21[2],
    r'最大總功率 $=220\times30=6600$ W。A：6900 W；B：8700 W；C：6300 W；D：6700 W。只有 C 不超過 6600 W（電流 $\dfrac{6300}{220}=%s$ A）。' % sf(6300 / V),
    r'Greatest total power $=220\times30=6600$ W. A: 6900 W; B: 8700 W; C: 6300 W; D: 6700 W. Only C does not exceed 6600 W (current $\dfrac{6300}{220}=%s$ A).' % sf(6300 / V)))

# 22 中：拖板電線額定 10 A，但裝 13 A 保險絲
Q.append(mc(2, SK,
    r'一個拖板的電線只可安全承受 10 A 的電流，但插頭內裝了 13 A 的保險絲。拖板接 220 V 市電，拖板上的電器總功率為 2530 W。以下哪一項最能描述這情況？',
    r'The cable of an extension strip can safely carry a current of only 10 A, but a 13 A fuse is fitted in its plug. The strip is on the 220 V mains and the total power of the appliances on it is 2530 W. Which of the following best describes the situation?',
    ('保險絲不會燒斷，但拖板電線可能過熱。', 'The fuse does not blow, but the strip cable may overheat.'),
    [('保險絲會燒斷，電器停止運作。', 'The fuse blows and the appliances stop working.'),
     ('保險絲不會燒斷，電線亦安全，因電流小於 13 A。', 'The fuse does not blow and the cable is safe because the current is below 13 A.'),
     ('電線的電阻令電流減至 10 A，所以安全。', 'The resistance of the cable reduces the current to 10 A, so it is safe.')],
    r'$I=\dfrac{2530}{220}=11.5$ A。11.5 A $<13$ A，保險絲不會燒斷；但 11.5 A 超過電線可承受的 10 A，電線會過熱，有起火危險。保險絲的額定值應配合電線可承受的電流。',
    r'$I=\dfrac{2530}{220}=11.5$ A. Since 11.5 A $<13$ A the fuse does not blow, but 11.5 A exceeds the 10 A the cable can carry, so the cable overheats and may cause a fire. The fuse rating should suit the current the cable can carry.'))

# 23 中：關掉一件電器後總電阻及總電流
Q.append(mc(2, SK,
    r'拖板上有三件電器同時運作。若關掉其中一件，從拖板插頭看進去的總電阻和流過插頭的總電流有何改變？',
    r'Three appliances on an extension strip are working at the same time. If one of them is switched off, how do the total resistance seen from the plug of the strip and the total current through the plug change?',
    ('總電阻增加，總電流減少', 'total resistance increases; total current decreases'),
    [('總電阻減少，總電流減少', 'total resistance decreases; total current decreases'),
     ('總電阻增加，總電流增加', 'total resistance increases; total current increases'),
     ('總電阻不變，總電流減少', 'total resistance unchanged; total current decreases')],
    r'並聯的支路越少，總電阻越大（並聯總電阻小於任何一個支路的電阻）。電壓不變，$I=\dfrac{V}{R}$，總電流減少，亦即少了那件電器的電流。',
    r'With fewer parallel branches the total resistance is larger (a parallel combination has less resistance than any one branch). The voltage is unchanged, so by $I=\dfrac{V}{R}$ the total current decreases — by exactly the current of the appliance switched off.'))

# 24 中：關掉一件電器後的總電流
I24, P24 = 9.0, 660
n24 = I24 - P24 / V
Q.append(mc(2, SK,
    r'STEM 室的一個拖板接 220 V 市電，拖板上插着數件電器。全部同時運作時，流過拖板插頭的電流是 9.0 A。現在只把其中一部 660 W 的多士爐關掉，其他電器照常運作。流過拖板插頭的電流變為多少？',
    r'An extension strip in the STEM room is on the 220 V mains and supplies several appliances. When they all work together, the current through the plug of the strip is 9.0 A. Only a 660 W toaster is now switched off, while the others keep working. What does the current through the plug of the strip become?',
    sf(n24) + ' A', ['9.00 A', sf(P24 / V) + ' A', sf(I24 + P24 / V) + ' A'],
    r'各電器並聯，其他電器的電流不變。多士爐的電流 $=\dfrac{660}{220}=%s$ A，所以總電流 $=9.0-%s=%s$ A。9.00 A 是以為總電流不變；%s A 是多士爐本身的電流；%s A 是把電流相加而不是相減。' % (sf(P24 / V), sf(P24 / V), sf(n24), sf(P24 / V), sf(I24 + P24 / V)),
    r'The appliances are in parallel, so the currents of the others do not change. The toaster draws $\dfrac{660}{220}=%s$ A, so the total current $=9.0-%s=%s$ A. 9.00 A assumes the total is unchanged; %s A is the current of the toaster itself; %s A adds the current instead of subtracting it.' % (sf(P24 / V), sf(P24 / V), sf(n24), sf(P24 / V), sf(I24 + P24 / V))))

# 25 中：判斷題（電阻）
Q.append(mc(2, SK,
    r'數件電器插在同一個拖板上同時運作。以下哪些陳述正確？\\(1) 從插頭看進去的總電阻小於任何一件電器的電阻。\\(2) 流過插頭的總電流等於流過各電器的電流之和。\\(3) 功率最大的電器，電阻也最大。',
    r'Several appliances plugged into the same extension strip are working at the same time. Which of the following statements is/are correct?\\(1) The total resistance seen from the plug is smaller than the resistance of any one appliance.\\(2) The total current through the plug equals the sum of the currents through the appliances.\\(3) The appliance with the greatest power has the greatest resistance.',
    st('12'), [st('13'), st('23'), st('123')],
    r'(1) 正確：並聯電阻越並越小。(2) 正確：並聯電路中總電流等於各支路電流之和。(3) 錯誤：電壓相同時 $P=\dfrac{V^2}{R}$，功率最大的電器電阻最小。',
    r'(1) Correct: adding parallel branches lowers the total resistance. (2) Correct: in a parallel circuit the total current is the sum of the branch currents. (3) Incorrect: at the same voltage $P=\dfrac{V^2}{R}$, so the most powerful appliance has the smallest resistance.'))

# 26 中：已有 1.5 kW，最多再加幾部 150 W
n26 = int((13 * V - 1500) // 150)
Q.append(mc(2, SK,
    r'一個裝有 13 A 保險絲的拖板接 220 V 市電。拖板上已有一部 1.5 kW 的電暖爐在運作。小明想再在拖板上（經多位插座）同時使用一些 150 W 的電腦顯示器。在保險絲不會燒斷的情況下，最多可以再用多少部顯示器？',
    r'An extension strip fitted with a 13 A fuse is on the 220 V mains. A 1.5 kW heater on the strip is already working. A student wants to use some 150 W computer monitors on the strip as well (through multi-way adaptors). Without blowing the fuse, what is the greatest number of monitors that can be added?',
    str(n26), [str(n26 + 1), '19', '29'],
    r'可再用的功率 $=2860-1500=1360$ W，$\dfrac{1360}{150}=%s$，取 %d 部。%d 是進位；19 忘了減去電暖爐（$2860\div150$）；29 是把電暖爐的功率加上而不是減去（$4360\div150$）。' % (sf(1360 / 150), n26, n26 + 1),
    r'Power still available $=2860-1500=1360$ W and $\dfrac{1360}{150}=%s$, so %d monitors. %d rounds up; 19 forgets the heater ($2860\div150$); 29 adds the heater’s power instead of subtracting it ($4360\div150$).' % (sf(1360 / 150), n26, n26 + 1), letter=(next(_LET), 'B')[1]))

# 27 中：微波爐輸入／輸出功率
Q.append(mc(2, SK,
    r'一部微波爐的標籤寫着「220 V；輸入功率 1500 W；微波輸出功率 900 W」。微波爐運作時，流過它的插頭的電流是多少？',
    r'The label of a microwave oven reads ‘220 V; input power 1500 W; microwave output power 900 W’. What is the current through its plug when the oven is working?',
    sf(1500 / V) + ' A', [sf(900 / V) + ' A', sf(2400 / V) + ' A', sf(600 / V) + ' A'],
    r'插頭的電流由微波爐從市電取用的功率（輸入功率）決定：$I=\dfrac{1500}{220}=%s$ A。用輸出功率得 %s A；把兩者相加得 %s A；用兩者之差得 %s A。' % (sf(1500 / V), sf(900 / V), sf(2400 / V), sf(600 / V)),
    r'The current in the plug depends on the power taken from the mains (the input power): $I=\dfrac{1500}{220}=%s$ A. The output power gives %s A; adding the two gives %s A; their difference gives %s A.' % (sf(1500 / V), sf(900 / V), sf(2400 / V), sf(600 / V))))

# 28 難：拖板串接拖板，哪個保險絲燒斷
f28z = chain('牆插座', '拖板 A', '拖板 B', ('熨斗', '1200 W'), [('電暖爐', '1000 W'), ('咖啡機', '800 W')])
f28e = chain('wall socket', 'strip A', 'strip B', ('iron', '1200 W'), [('heater', '1000 W'), ('coffee maker', '800 W')])
IA28, IB28 = 3000 / V, 1800 / V
Q.append(mc(3, SK,
    r'如圖所示，拖板 A 插在牆插座上，拖板 B 的插頭插在拖板 A 的一個插座上。兩個拖板的插頭各裝有一個 13 A 保險絲。熨斗（1200 W）插在 A 上，電暖爐（1000 W）和咖啡機（800 W）插在 B 上。三件電器同時運作時，哪個保險絲會燒斷？%s' % MZ,
    r'As shown, extension strip A is plugged into a wall socket and the plug of strip B is plugged into a socket of strip A. The plug of each strip is fitted with a 13 A fuse. An iron (1200 W) is plugged into A, and a heater (1000 W) and a coffee maker (800 W) are plugged into B. When all three appliances are working, which fuse(s) will blow? %s' % ME,
    ('只有 A 的保險絲', 'the fuse of A only'),
    [('只有 B 的保險絲', 'the fuse of B only'), ('兩個保險絲都會燒斷', 'both fuses'), ('兩個保險絲都不會燒斷', 'neither fuse')],
    r'B 的插頭只有 B 上電器的電流：$\dfrac{1800}{220}=%s$ A $<13$ A，不會燒斷。A 的插頭要承受全部三件電器的電流：$\dfrac{3000}{220}=%s$ A $>13$ A，會燒斷。只看每個拖板上直接插着的電器（A 只有 1200 W）是常見錯誤。' % (sf(IB28), sf(IA28)),
    r'The plug of B carries only the current of the appliances on B: $\dfrac{1800}{220}=%s$ A $<13$ A, so it does not blow. The plug of A carries the current of all three appliances: $\dfrac{3000}{220}=%s$ A $>13$ A, so it blows. Looking only at the appliance plugged directly into A (1200 W) is a common mistake.' % (sf(IB28), sf(IA28)),
    **figs2(f28z, f28e)))

# 29 難：兩段式暖爐與電水煲
lo29, hi29, k29 = 1000, 2000, 1800
s1 = (lo29 + k29) / V < 13
s2 = (hi29 + k29) / V > 13
s3 = hi29 / V < 13
assert s1 and s2 and s3
Q.append(mc(3, SK,
    r'一部電暖爐有兩個設定：「低」1000 W 和「高」2000 W。它和一個 1800 W 的電水煲插在同一個裝有 13 A 保險絲的拖板上，接 220 V 市電。以下哪些陳述正確？\\(1) 電暖爐用「低」並同時用電水煲，保險絲不會燒斷。\\(2) 電暖爐用「高」並同時用電水煲，保險絲會燒斷。\\(3) 只用電暖爐的「高」設定，保險絲不會燒斷。',
    r'An electric heater has two settings: ‘low’ 1000 W and ‘high’ 2000 W. It is plugged into the same extension strip as an 1800 W kettle. The strip is fitted with a 13 A fuse and is on the 220 V mains. Which of the following statements is/are correct?\\(1) With the heater on ‘low’ and the kettle on, the fuse does not blow.\\(2) With the heater on ‘high’ and the kettle on, the fuse blows.\\(3) With only the heater on ‘high’, the fuse does not blow.',
    st('123'), [st('12'), st('13'), st('2')],
    r'(1) $\dfrac{2800}{220}=%s$ A $<13$ A，不會燒斷。(2) $\dfrac{3800}{220}=%s$ A $>13$ A，會燒斷。(3) $\dfrac{2000}{220}=%s$ A $<13$ A，不會燒斷。三句都正確。' % (sf(2800 / V), sf(3800 / V), sf(2000 / V)),
    r'(1) $\dfrac{2800}{220}=%s$ A $<13$ A: does not blow. (2) $\dfrac{3800}{220}=%s$ A $>13$ A: blows. (3) $\dfrac{2000}{220}=%s$ A $<13$ A: does not blow. All three are correct.' % (sf(2800 / V), sf(3800 / V), sf(2000 / V))))

# 30 難：拖板電線發熱與電流平方
r30, i30a, i30b = 0.15, 6.0, 12.0
Pa30, Pb30 = i30a ** 2 * r30, i30b ** 2 * r30
Q.append(mc(3, SK,
    r'一個拖板的電線（火線和中線合計）電阻為 0.15 $\Omega$。起初拖板上的電器共取用 6.0 A，電線的發熱功率為 %s W。再開動更多電器後，總電流增至 12.0 A。電線的發熱功率變為多少？' % sf(Pa30, 2),
    r'The cable of an extension strip (live and neutral wires together) has a resistance of 0.15 $\Omega$. At first the appliances on the strip draw 6.0 A in total and the heating power in the cable is %s W. After more appliances are switched on, the total current rises to 12.0 A. What does the heating power in the cable become?' % sf(Pa30, 2),
    sf(Pb30) + ' W', [sf(Pa30 * 2) + ' W', sf(Pa30, 2) + ' W', sf(Pb30 * 2) + ' W'],
    r'電線的電阻不變，$P=I^2R=12.0^2\times0.15=%s$ W，即電流加倍，發熱功率變為 4 倍。%s W 誤以為與電流成正比；%s W 誤以為不變；%s W 是 8 倍。這說明拖板總電流過大時電線為何迅速過熱。' % (sf(Pb30), sf(Pa30 * 2), sf(Pa30, 2), sf(Pb30 * 2)),
    r'The cable resistance is unchanged, so $P=I^2R=12.0^2\times0.15=%s$ W: doubling the current makes the heating power 4 times as large. %s W assumes it is proportional to the current; %s W assumes no change; %s W is 8 times. This is why a strip cable overheats quickly when the total current is too large.' % (sf(Pb30), sf(Pa30 * 2), sf(Pa30, 2), sf(Pb30 * 2)), letter=(next(_LET), 'A')[1]))

# 31 難：由電流讀數求 Y 的電阻
R31 = V / (9.5 - 4.0)
Q.append(mc(3, SK,
    r'一個拖板接 220 V 市電。只開動電器 X 時，流過拖板插頭的電流為 4.0 A；X 和電器 Y 同時開動時，電流為 9.5 A。Y 在運作時的電阻是多少？',
    r'An extension strip is on the 220 V mains. With only appliance X switched on, the current through the plug of the strip is 4.0 A. With both X and appliance Y switched on, the current is 9.5 A. What is the resistance of Y when it is working?',
    sf(R31) + r' $\Omega$', [sf(V / 9.5) + r' $\Omega$', sf(V / 4.0) + r' $\Omega$', sf(V / 13.5) + r' $\Omega$'],
    r'Y 的電流 $=9.5-4.0=5.5$ A，$R_Y=\dfrac{220}{5.5}=%s\ \Omega$。%s $\Omega$ 是兩件電器的總電阻；%s $\Omega$ 是 X 的電阻；%s $\Omega$ 把兩個讀數相加。' % (sf(R31), sf(V / 9.5), sf(V / 4.0), sf(V / 13.5)),
    r'Current through Y $=9.5-4.0=5.5$ A, so $R_Y=\dfrac{220}{5.5}=%s\ \Omega$. %s $\Omega$ is the total resistance of both; %s $\Omega$ is the resistance of X; %s $\Omega$ adds the two readings.' % (sf(R31), sf(V / 9.5), sf(V / 4.0), sf(V / 13.5))))

# 32 難：電壓降至 200 V
Rt32 = V ** 2 / 3300
I32 = 200 / Rt32
Q.append(mc(3, SK,
    r'一個「220 V, 2200 W」的電水煲和一個「220 V, 1100 W」的電暖爐插在同一個拖板上同時運作。某次市電電壓下降至 200 V。假設兩者的電阻不變，此時流過拖板插頭的總電流是多少？',
    r'A ‘220 V, 2200 W’ kettle and a ‘220 V, 1100 W’ heater are plugged into the same extension strip and work at the same time. On one occasion the mains voltage drops to 200 V. Assuming their resistances do not change, what is the total current through the plug of the strip?',
    sf(I32) + ' A', [sf(3300 / V) + ' A', sf(3300 / 200) + ' A', sf(3300 / V * (200 / V) ** 2) + ' A'],
    r'總電阻 $R=\dfrac{220^2}{3300}=%s\ \Omega$，$I=\dfrac{200}{%s}=%s$ A。15.0 A 是在 220 V 下的電流；16.5 A 誤以為功率不變（$3300\div200$）；%s A 多乘了一次電壓比。' % (sf(Rt32), sf(Rt32), sf(I32), sf(3300 / V * (200 / V) ** 2)),
    r'Total resistance $R=\dfrac{220^2}{3300}=%s\ \Omega$, so $I=\dfrac{200}{%s}=%s$ A. 15.0 A is the current at 220 V; 16.5 A wrongly keeps the power constant ($3300\div200$); %s A multiplies by the voltage ratio once too often.' % (sf(Rt32), sf(Rt32), sf(I32), sf(3300 / V * (200 / V) ** 2))))

# 33 難：拖板電線中三條導線的電流
Q.append(mc(3, SK,
    r'數件電器插在一個拖板上正常運作，拖板插頭內裝有 13 A 保險絲。以下哪些陳述正確？\\(1) 拖板電線中的火線和中線的電流相等。\\(2) 拖板電線中的地線的電流等於各電器的電流之和。\\(3) 即使每件電器都正常運作，總電流超過 13 A 時保險絲仍會燒斷。',
    r'Several appliances plugged into an extension strip are working normally. The plug of the strip is fitted with a 13 A fuse. Which of the following statements is/are correct?\\(1) The live wire and the neutral wire of the strip cable carry equal currents.\\(2) The earth wire of the strip cable carries the sum of the currents of the appliances.\\(3) Even if every appliance works normally, the fuse blows when the total current exceeds 13 A.',
    st('13'), [st('12'), st('23'), st('1')],
    r'(1) 正確：電流由火線流入電器，再經中線流回，兩者相等。(2) 錯誤：正常運作時地線沒有電流，只在漏電時才有電流。(3) 正確：保險絲只按流過它的總電流反應，不理會個別電器是否正常；這正是拖板超載的危險。',
    r'(1) Correct: the current flows to the appliances in the live wire and returns in the neutral wire, so they are equal. (2) Incorrect: normally there is no current in the earth wire; it carries current only when there is a fault. (3) Correct: the fuse responds only to the total current through it, whether or not each appliance is normal — this is the danger of overloading a strip.'))

# ======================================================================
#  cost — MC（17）
# ======================================================================
# C1 易
Q.append(mc(1, CO,
    r'1 kW h 的電能等於多少焦耳？',
    r'How many joules are there in 1 kW h of electrical energy?',
    r'$3.6\times10^{6}$ J', [r'$3.6\times10^{3}$ J', '1000 J', r'$6.0\times10^{4}$ J'],
    r'$1\ \mathrm{kW\,h}=1000\ \mathrm{W}\times3600\ \mathrm{s}=3.6\times10^{6}$ J。$3.6\times10^{3}$ J 漏了 kW 的 1000；1000 J 漏了時間；$6.0\times10^{4}$ J 把 1 h 當作 60 s。',
    r'$1\ \mathrm{kW\,h}=1000\ \mathrm{W}\times3600\ \mathrm{s}=3.6\times10^{6}$ J. $3.6\times10^{3}$ J misses the 1000 in kW; 1000 J misses the time; $6.0\times10^{4}$ J takes 1 h as 60 s.', letter='A'))

# C2 易：電視機及遊戲機一個月電費
E2 = (120 + 180) / 1000 * 4 * 30
c2 = E2 * 1.4
Q.append(mc(1, CO,
    r'一部電視機（120 W）和一部遊戲機（180 W）插在同一個拖板上，每日同時使用 4 小時，共 30 日。每 kW h 電能的電費為 \$1.4。這 30 日的電費是多少？',
    r'A television (120 W) and a game console (180 W) are plugged into the same extension strip and used together for 4 hours a day for 30 days. Electrical energy costs \$1.4 per kW h. What is the cost of electricity for these 30 days?',
    M(c2), [M(0.3 * 4 * 1.4), M(0.3 * 30 * 1.4), M(300 * 4 * 30 * 1.4)],
    r'$E=Pt=0.30\times4\times30=%s$ kW h，電費 $=%s\times1.4=%s$。%s 只計一日；%s 漏了每日 4 小時；%s 是功率未轉 kW。' % (sf(E2), sf(E2), M(c2), M(0.3 * 4 * 1.4), M(0.3 * 30 * 1.4), M(300 * 4 * 30 * 1.4)),
    r'$E=Pt=0.30\times4\times30=%s$ kW h, so cost $=%s\times1.4=%s$. %s is for one day only; %s leaves out the 4 hours a day; %s does not convert W to kW.' % (sf(E2), sf(E2), M(c2), M(0.3 * 4 * 1.4), M(0.3 * 30 * 1.4), M(300 * 4 * 30 * 1.4))))

# C3 易：由一星期用電求功率
E_c3 = 2.8
P_c3 = E_c3 / (20 / 60 * 7)
Q.append(mc(1, CO,
    r'一個電熨斗每日使用 20 分鐘，一星期（7 日）共消耗 2.8 kW h 電能。電熨斗的功率是多少？',
    r'An electric iron is used for 20 minutes every day and uses 2.8 kW h of electrical energy in one week (7 days). What is the power of the iron?',
    sf(P_c3, 2) + ' kW', [sf(E_c3 / (20 / 60), 2) + ' kW', sf(E_c3 / (20 * 7), 2) + ' kW', sf(E_c3 / (3 * 7), 2) + ' kW'],
    r'$P=\dfrac{E}{t}=\dfrac{2.8}{\frac{20}{60}\times7}=%s$ kW。%s kW 漏乘 7 日；%s kW 是分鐘未轉小時；%s kW 是把 20 分鐘寫成 3 小時（$\dfrac{60}{20}$）。' % (sf(P_c3, 2), sf(E_c3 / (20 / 60), 2), sf(E_c3 / (20 * 7), 2), sf(E_c3 / (3 * 7), 2)),
    r'$P=\dfrac{E}{t}=\dfrac{2.8}{\frac{20}{60}\times7}=%s$ kW. %s kW forgets the 7 days; %s kW does not convert minutes to hours; %s kW takes 20 minutes as 3 hours ($\dfrac{60}{20}$).' % (sf(P_c3, 2), sf(E_c3 / (20 / 60), 2), sf(E_c3 / (20 * 7), 2), sf(E_c3 / (3 * 7), 2))))

# C4 中：3D 打印機一星期電費
E4 = 6 * 0.25 * 8 * 5
Q.append(mc(2, CO,
    r'STEM 室有 6 部 3D 打印機，經拖板接到市電。每部打印時的功率為 250 W。某星期每部打印機每日打印 8 小時，共 5 日。每 kW h 電能的電費為 \$1.3。這星期打印機的電費是多少？',
    r'A STEM room has six 3D printers connected to the mains through extension strips. Each has a power of 250 W when printing. In one week, each printer prints for 8 hours a day for 5 days. Electrical energy costs \$1.3 per kW h. What is the cost of electricity for the printers in this week?',
    M(E4 * 1.3), [M(6 * 0.25 * 8 * 1.3), M(0.25 * 8 * 5 * 1.3), M(6 * 250 * 8 * 5 * 1.3)],
    r'$E=6\times0.25\times8\times5=%s$ kW h，電費 $=%s\times1.3=%s$。%s 只計一日；%s 只計一部打印機；%s 是功率未轉 kW。' % (sf(E4, 2), sf(E4, 2), M(E4 * 1.3), M(6 * 0.25 * 8 * 1.3), M(0.25 * 8 * 5 * 1.3), M(6 * 250 * 8 * 5 * 1.3)),
    r'$E=6\times0.25\times8\times5=%s$ kW h and cost $=%s\times1.3=%s$. %s is one day only; %s is one printer only; %s does not convert W to kW.' % (sf(E4, 2), sf(E4, 2), M(E4 * 1.3), M(6 * 0.25 * 8 * 1.3), M(0.25 * 8 * 5 * 1.3), M(6 * 250 * 8 * 5 * 1.3))))

# C5 中：千瓦小時計讀數（圖）
r5a, r5b = '045126', '048931'
E5 = (int(r5b) - int(r5a)) / 10
c5 = E5 * 1.2
g5z = meter([r5a, r5b], ['3 月 1 日', '4 月 1 日'])
g5e = meter([r5a, r5b], ['1 March', '1 April'])
Q.append(mc(2, CO,
    r'圖示一個住宅單位的千瓦小時計在 3 月 1 日和 4 月 1 日的讀數，最後一位（灰底）代表十分之一 kW h。每 kW h 電能的電費為 \$1.2。這個月的電費是多少？',
    r'The figure shows the readings of the kilowatt-hour meter of a flat on 1 March and 1 April. The last digit (shaded) represents tenths of a kW h. Electrical energy costs \$1.2 per kW h. What is the cost of electricity for this month?',
    M(c5), [M(E5 * 10 * 1.2), M(E5), M(E5 / 1.2)],
    r'用電量 $=4893.1-4512.6=%s$ kW h，電費 $=%s\times1.2=%s$。%s 是忽略了灰底一位是小數；%s 漏乘電價；%s 是除以電價。' % (sf(E5, 4), sf(E5, 4), M(c5), M(E5 * 10 * 1.2), M(E5), M(E5 / 1.2)),
    r'Energy used $=4893.1-4512.6=%s$ kW h, so cost $=%s\times1.2=%s$. %s ignores that the shaded digit is a decimal place; %s forgets the price; %s divides by the price.' % (sf(E5, 4), sf(E5, 4), M(c5), M(E5 * 10 * 1.2), M(E5), M(E5 / 1.2)),
    **figs2(g5z, g5e)))

# C6 中：待機一年
E6 = 10 / 1000 * 16 * 365
Q.append(mc(2, CO,
    r'一部遊戲機每日有 16 小時處於待機狀態，待機功率為 10 W。每 kW h 電能的電費為 \$1.2。一年（365 日）待機的電費是多少？',
    r'A game console is on standby for 16 hours every day, with a standby power of 10 W. Electrical energy costs \$1.2 per kW h. What is the cost of the standby electricity for one year (365 days)?',
    M(E6 * 1.2), [M(0.01 * 16 * 30 * 1.2), M(0.01 * 16 * 1.2), M(10 * 16 * 365 * 1.2)],
    r'$E=0.010\times16\times365=%s$ kW h，電費 $=%s$。%s 只計 30 日；%s 只計一日；%s 是功率未轉 kW。' % (sf(E6, 3), M(E6 * 1.2), M(0.01 * 16 * 30 * 1.2), M(0.01 * 16 * 1.2), M(10 * 16 * 365 * 1.2)),
    r'$E=0.010\times16\times365=%s$ kW h, so cost $=%s$. %s is for 30 days only; %s is one day only; %s does not convert W to kW.' % (sf(E6, 3), M(E6 * 1.2), M(0.01 * 16 * 30 * 1.2), M(0.01 * 16 * 1.2), M(10 * 16 * 365 * 1.2))))

# C7 中：哪項消耗最多電能
e7 = {'A': 2.0 * 0.25, 'B': 0.060 * 10, 'C': 1.2 * 20 / 60, 'D': 0.009 * 50}
assert max(e7, key=e7.get) == 'B'
Q.append(mcf(2, CO,
    r'以下哪一項消耗的電能最多？',
    r'Which of the following uses the most electrical energy?',
    [('2.0 kW 的電水煲運作 15 分鐘', 'a 2.0 kW kettle working for 15 minutes'),
     ('60 W 的電風扇運作 10 小時', 'a 60 W electric fan working for 10 hours'),
     ('1.2 kW 的微波爐運作 20 分鐘', 'a 1.2 kW microwave oven working for 20 minutes'),
     ('9 W 的 LED 燈亮 50 小時', 'a 9 W LED lamp lit for 50 hours')],
    ('60 W 的電風扇運作 10 小時', 'a 60 W electric fan working for 10 hours'),
    r'$E=Pt$（kW $\times$ h）：A %s，B %s，C %s，D %s kW h。B 最多。功率最大的電器不一定用電最多，還要看使用時間。' % tuple(sf(e7[k], 2) for k in 'ABCD'),
    r'$E=Pt$ (kW $\times$ h): A %s, B %s, C %s, D %s kW h. B is the largest. The most powerful appliance does not necessarily use the most energy; the time also matters.' % tuple(sf(e7[k], 2) for k in 'ABCD')))

# C8 難：由電費求使用時間
t8 = 9.36 / 1.3 / 1.8
Q.append(mc(3, CO,
    r'一部 1.8 kW 的電暖爐連續運作一段時間，所需電費為 \$9.36。每 kW h 電能的電費為 \$1.3。電暖爐運作了多久？',
    r'A 1.8 kW heater works continuously for some time and the cost of electricity is \$9.36. Electrical energy costs \$1.3 per kW h. For how long does the heater work?',
    sf(t8, 2) + ' h', [sf(9.36 / 1.8, 2) + ' h', sf(9.36 * 1.3 / 1.8, 2) + ' h', '0.0040 h'],
    r'$E=\dfrac{9.36}{1.3}=7.2$ kW h，$t=\dfrac{E}{P}=\dfrac{7.2}{1.8}=%s$ h。%s h 漏了除以電價；%s h 是乘了電價；0.0040 h 是功率用了 1800 W。' % (sf(t8, 2), sf(9.36 / 1.8, 2), sf(9.36 * 1.3 / 1.8, 2)),
    r'$E=\dfrac{9.36}{1.3}=7.2$ kW h, so $t=\dfrac{E}{P}=\dfrac{7.2}{1.8}=%s$ h. %s h forgets to divide by the price; %s h multiplies by the price; 0.0040 h uses 1800 W for the power.' % (sf(t8, 2), sf(9.36 / 1.8, 2), sf(9.36 * 1.3 / 1.8, 2))))

# C9 中：判斷題
Q.append(mc(2, CO,
    r'以下哪些陳述正確？\\(1) kW h 是功率的單位。\\(2) 1 kW h $=3.6\times10^{6}$ J。\\(3) 千瓦小時計量度的是住戶消耗的電能。',
    r'Which of the following statements is/are correct?\\(1) The kW h is a unit of power.\\(2) 1 kW h $=3.6\times10^{6}$ J.\\(3) A kilowatt-hour meter measures the electrical energy used by a household.',
    st('23'), [st('12'), st('13'), st('123')],
    r'(1) 錯誤：kW h 是功率乘時間，是能量的單位。(2) 正確：$1000\times3600=3.6\times10^{6}$ J。(3) 正確：千瓦小時計記錄消耗的電能，電費按讀數計算。',
    r'(1) Incorrect: the kW h is power multiplied by time, a unit of energy. (2) Correct: $1000\times3600=3.6\times10^{6}$ J. (3) Correct: the meter records the energy used, and the bill is based on its readings.'))

# C10 難：功率–時間圖求電費（圖）
st10 = [(0, 2, 1.5), (2, 5, 0.5), (5, 6, 2.0)]
E10 = sum((b - a) * p for a, b, p in st10)
g10 = sgraph(st10, 6, 2.5, 6, 5, r'$t$ / h', r'$P$ / kW', W_=6.0)
Q.append(mc(3, CO,
    r'圖示一個拖板上所有電器的總功率 $P$ 在 6 小時內隨時間 $t$ 的變化。每 kW h 電能的電費為 \$1.2。這 6 小時的電費是多少？',
    r'The graph shows how the total power $P$ of all the appliances on an extension strip varies with time $t$ over 6 hours. Electrical energy costs \$1.2 per kW h. What is the cost of electricity for these 6 hours?',
    M(E10 * 1.2), [M(2.0 * 6 * 1.2), M(4.0 * 1.2), M(4.0 / 3 * 6 * 1.2)],
    r'電能 $=$ 圖下面積 $=1.5\times2+0.5\times3+2.0\times1=%s$ kW h，電費 $=%s\times1.2=%s$。%s 用了最大功率乘 6 h；%s 把三個功率直接相加；%s 把三個功率平均後乘 6 h（各段時間不同，不可直接平均）。' % (sf(E10, 2), sf(E10, 2), M(E10 * 1.2), M(14.4), M(4.8), M(9.6)),
    r'Energy $=$ area under the graph $=1.5\times2+0.5\times3+2.0\times1=%s$ kW h, so cost $=%s\times1.2=%s$. %s uses the maximum power for 6 h; %s just adds the three powers; %s averages the three powers and multiplies by 6 h (the time intervals differ, so a simple average is wrong).' % (sf(E10, 2), sf(E10, 2), M(E10 * 1.2), M(14.4), M(4.8), M(9.6)),
    fig=g10))

# C11 中：氣炸鍋與焗爐比較
Eo11, Ea11 = 2.4 * 0.5, 1.5 * 18 / 60
s11 = (Eo11 - Ea11) * 1.2
Q.append(mc(2, CO,
    r'焗一份雞翼，用 2.4 kW 的焗爐需時 30 分鐘，用 1.5 kW 的氣炸鍋需時 18 分鐘。每 kW h 電能的電費為 \$1.2。用氣炸鍋代替焗爐，每次可節省多少電費？',
    r'Cooking a tray of chicken wings takes 30 minutes in a 2.4 kW oven, or 18 minutes in a 1.5 kW air fryer. Electrical energy costs \$1.2 per kW h. How much is saved on electricity each time if the air fryer is used instead of the oven?',
    M(s11), [M(0.9 * 0.5 * 1.2), M((Eo11 + Ea11) * 1.2), M(0.9 * 1 * 1.2)],
    r'焗爐：$2.4\times0.5=%s$ kW h；氣炸鍋：$1.5\times0.3=%s$ kW h。節省 $=(%s-%s)\times1.2=%s$。%s 只用功率差乘 30 分鐘（忽略時間不同）；%s 把兩者相加；%s 用功率差乘 1 h。' % (sf(Eo11, 2), sf(Ea11, 2), sf(Eo11, 2), sf(Ea11, 2), M(s11), M(0.54), M((Eo11 + Ea11) * 1.2), M(1.08)),
    r'Oven: $2.4\times0.5=%s$ kW h; air fryer: $1.5\times0.3=%s$ kW h. Saving $=(%s-%s)\times1.2=%s$. %s uses the power difference for 30 minutes (ignoring the different times); %s adds the two; %s uses the power difference for 1 h.' % (sf(Eo11, 2), sf(Ea11, 2), sf(Eo11, 2), sf(Ea11, 2), M(s11), M(0.54), M((Eo11 + Ea11) * 1.2), M(1.08))))

# C12 難：分段收費
c12 = 250 * 0.95 + 180 * 1.35
Q.append(mc(3, CO,
    r'某地的電費分段收費：每月首 250 kW h 每 kW h 收 \$0.95，超出 250 kW h 的部分每 kW h 收 \$1.35。某住戶一個月用了 430 kW h 電能。這個月的電費是多少？',
    r'In a certain place electricity is charged in tiers: the first 250 kW h each month costs \$0.95 per kW h, and any energy above 250 kW h costs \$1.35 per kW h. A household uses 430 kW h in a month. What is the electricity charge for the month?',
    M(c12), [M(430 * 1.35), M(430 * 0.95), M(430 * 1.15)],
    r'電費 $=250\times0.95+(430-250)\times1.35=237.50+243=%s$。%s 把全部用電以 \$1.35 計；%s 全部以 \$0.95 計；%s 用兩個價錢的平均值。' % (M(c12), M(430 * 1.35), M(430 * 0.95), M(430 * 1.15)),
    r'Charge $=250\times0.95+(430-250)\times1.35=237.50+243=%s$. %s charges everything at \$1.35; %s charges everything at \$0.95; %s uses the average of the two prices.' % (M(c12), M(430 * 1.35), M(430 * 0.95), M(430 * 1.15))))

# C13 易
Q.append(mc(1, CO,
    r'住戶的千瓦小時計（電錶）記錄的是哪一個物理量？',
    r'Which physical quantity is recorded by the kilowatt-hour meter of a household?',
    ('電能', 'electrical energy'), [('電功率', 'electrical power'), ('電流', 'current'), ('電壓', 'voltage')],
    r'kW h 是功率 $\times$ 時間，即能量的單位，所以千瓦小時計記錄消耗的電能，電費按此計算。',
    r'The kW h is power $\times$ time, a unit of energy, so the meter records the electrical energy used, on which the bill is based.'))

# C14 中：由電流及時間求 kW h
E14 = V * 10 * 0.5 / 1000
Q.append(mc(2, CO,
    r'一個接 220 V 市電的拖板上的電器共取用 10 A 電流，持續 30 分鐘。這段時間拖板上的電器共消耗多少電能？',
    r'The appliances on an extension strip connected to the 220 V mains draw a total current of 10 A for 30 minutes. How much electrical energy do they use in this time?',
    sf(E14) + ' kW h', [sf(E14 * 2) + ' kW h', sf(2.2 * 30) + ' kW h', '%d kW h' % (2.2 * 1800)],
    r'$P=VI=2200$ W $=2.2$ kW，$E=2.2\times0.5=%s$ kW h。%s kW h 把時間當 1 h；%s kW h 時間用了分鐘；%d kW h 時間用了秒（其實這是 kJ 的數值）。' % (sf(E14), sf(E14 * 2), sf(66.0), 2.2 * 1800),
    r'$P=VI=2200$ W $=2.2$ kW, so $E=2.2\times0.5=%s$ kW h. %s kW h takes the time as 1 h; %s kW h uses minutes; %d kW h uses seconds (that number is really in kJ).' % (sf(E14), sf(E14 * 2), sf(66.0), 2.2 * 1800)))

# C15 中：總電流 9.0 A，2.5 h 電費
E15 = V * 9.0 * 2.5 / 1000
Q.append(mc(2, CO,
    r'一個接 220 V 市電的拖板上的電器共取用 9.0 A 電流，持續 2.5 小時。每 kW h 電能的電費為 \$1.2。這段時間的電費是多少？',
    r'The appliances on an extension strip connected to the 220 V mains draw a total current of 9.0 A for 2.5 hours. Electrical energy costs \$1.2 per kW h. What is the cost of electricity for this time?',
    M(E15 * 1.2), [M(1.98 * 1.2), M(1.98 * 150 * 1.2), M(1980 * 2.5 * 1.2)],
    r'$P=220\times9.0=1980$ W $=1.98$ kW，$E=1.98\times2.5=%s$ kW h，電費 $=%s$。%s 漏了時間；%s 時間用了 150 分鐘；%s 是功率未轉 kW。' % (sf(E15), M(E15 * 1.2), M(1.98 * 1.2), M(1.98 * 150 * 1.2), M(1980 * 2.5 * 1.2)),
    r'$P=220\times9.0=1980$ W $=1.98$ kW, $E=1.98\times2.5=%s$ kW h, so cost $=%s$. %s leaves out the time; %s uses 150 minutes; %s does not convert W to kW.' % (sf(E15), M(E15 * 1.2), M(1.98 * 1.2), M(1.98 * 150 * 1.2), M(1980 * 2.5 * 1.2)), letter='D'))

# C16 難：恆溫器
E16 = 2.0 * 0.4 * 6 * 30
Q.append(mc(3, CO,
    r'一部 2.0 kW 的電暖爐裝有恆溫器，每晚開 6 小時。在這 6 小時內，發熱元件只有 40\% 的時間通電（其餘時間自動斷電）。每 kW h 電能的電費為 \$1.3。30 晚的電費是多少？',
    r'A 2.0 kW heater with a thermostat is switched on for 6 hours every night. During these 6 hours the heating element is on for only 40\% of the time (it switches off automatically the rest of the time). Electrical energy costs \$1.3 per kW h. What is the cost of electricity for 30 nights?',
    M(E16 * 1.3), [M(2.0 * 6 * 30 * 1.3), M(2.0 * 0.6 * 6 * 30 * 1.3), M(2.0 * 0.4 * 6 * 1.3)],
    r'每晚通電時間 $=0.4\times6=2.4$ h，$E=2.0\times2.4\times30=%s$ kW h，電費 $=%s$。%s 忽略恆溫器；%s 用了斷電的 60\%% 時間；%s 只計一晚。' % (sf(E16), M(E16 * 1.3), M(2.0 * 6 * 30 * 1.3), M(2.0 * 0.6 * 6 * 30 * 1.3), M(2.0 * 0.4 * 6 * 1.3)),
    r'Time on each night $=0.4\times6=2.4$ h, $E=2.0\times2.4\times30=%s$ kW h, so cost $=%s$. %s ignores the thermostat; %s uses the 60\%% of the time it is off; %s is for one night only.' % (sf(E16), M(E16 * 1.3), M(2.0 * 6 * 30 * 1.3), M(2.0 * 0.6 * 6 * 30 * 1.3), M(2.0 * 0.4 * 6 * 1.3))))

# C17 易：電水煲一個月
E17 = 2.2 * 3 / 60 * 5 * 30
Q.append(mc(1, CO,
    r'一個 2200 W 的電水煲每次煲水 3 分鐘，每日煲 5 次。30 日內電水煲共消耗多少電能？',
    r'A 2200 W kettle takes 3 minutes each time it boils water, and it is used 5 times a day. How much electrical energy does the kettle use in 30 days?',
    sf(E17) + ' kW h', [sf(E17 / 30) + ' kW h', '%d kW h' % (2.2 * 3 * 5 * 30), '%d kW h' % (E17 * 1000)],
    r'$E=2.2\times\dfrac{3}{60}\times5\times30=%s$ kW h。%s kW h 只計一日；%d kW h 是分鐘未轉小時；%d kW h 是功率未轉 kW。' % (sf(E17), sf(E17 / 30), 2.2 * 3 * 5 * 30, E17 * 1000),
    r'$E=2.2\times\dfrac{3}{60}\times5\times30=%s$ kW h. %s kW h is one day only; %d kW h does not convert minutes to hours; %d kW h does not convert W to kW.' % (sf(E17), sf(E17 / 30), 2.2 * 3 * 5 * 30, E17 * 1000)))

# ======================================================================
#  sockets — SQ（20）
# ======================================================================
# SQ1 易：拖板三件電器（圖）
p_1 = [1500, 1200, 800]
Pt_1 = sum(p_1)
It_1 = Pt_1 / V
fz = strip([('氣炸鍋', '1500 W'), ('咖啡機', '1200 W'), ('多士爐', '800 W'), None], 'zh', rating='220 V, 13 A', fuse='13 A')
fe = strip([('air fryer', '1500 W'), ('coffee maker', '1200 W'), ('toaster', '800 W'), None], 'en', rating='220 V, 13 A', fuse='13 A')
Q.append(sq(1, SK,
    r'圖示一個四位拖板，插頭內裝有 13 A 保險絲。一個氣炸鍋、一部咖啡機和一個多士爐插在拖板上。%s' % MZ,
    r'The figure shows a four-way extension strip with a 13 A fuse in its plug. An air fryer, a coffee maker and a toaster are plugged into the strip. %s' % ME,
    [P(1, 1, r'三件電器同時使用時，總功率是多少？', r'What is the total power when the three appliances are used at the same time?',
       r'$P=1500+1200+800=%d$ W \quad 1A' % Pt_1, r'$P=1500+1200+800=%d$ W \quad 1A' % Pt_1, '1A'),
     P(2, 2, r'求此時流過拖板插頭的電流。', r'Find the current through the plug of the strip at this time.',
       r'$I=\dfrac{P}{V}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (Pt_1, sf(It_1)),
       r'$I=\dfrac{P}{V}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (Pt_1, sf(It_1)), '1M+1A'),
     P(2, 3, r'三件電器同時使用時，保險絲會有甚麼情況？解釋保險絲在這情況下的作用。', r'What happens to the fuse when the three appliances are used at the same time? Explain the function of the fuse in this situation.',
       r'電流 %s A 大於 13 A，保險絲會燒斷。\quad 1\\保險絲燒斷後截斷電路，避免拖板電線因電流過大而過熱（引致火警）。\quad 1' % sf(It_1),
       r'The current %s A is greater than 13 A, so the fuse blows. \quad 1\\This breaks the circuit and prevents the strip cable from overheating (and causing a fire) because of the large current. \quad 1' % sf(It_1), '1+1')],
    **figs2(fz, fe)))

# SQ2 中：三支路電路（圖）
pX, pY, pZ = 1200, 800, 2000
fz = mains([('X', '1.2 kW'), ('Y', '800 W'), ('Z', '2.0 kW')], 'zh', fuse='13 A', sw=True)
fe = mains([('X', '1.2 kW'), ('Y', '800 W'), ('Z', '2.0 kW')], 'en', fuse='13 A', sw=True)
Q.append(sq(2, SK,
    r'圖示三件電器 X（1.2 kW）、Y（800 W）和 Z（2.0 kW）經開關 S$_X$、S$_Y$ 和 S$_Z$ 並聯接到 220 V 市電，電路裝有一個 13 A 保險絲。',
    r'The figure shows three appliances X (1.2 kW), Y (800 W) and Z (2.0 kW) connected in parallel to the 220 V mains through switches S$_X$, S$_Y$ and S$_Z$. The circuit is fitted with a 13 A fuse.',
    [P(1, 2, r'寫出把電器並聯接到市電的一個好處。', r'State one advantage of connecting the appliances to the mains in parallel.',
       r'每件電器都得到 220 V 的額定電壓／每件電器可獨立開關，其中一件損壞不影響其他電器。（任何一項）\quad 1',
       r'Each appliance gets its rated voltage of 220 V / each can be switched on and off independently, and if one fails the others still work. (any one) \quad 1', '1'),
     P(2, 2, r'只閉合 S$_X$ 和 S$_Y$。求流過保險絲的電流。', r'Only S$_X$ and S$_Y$ are closed. Find the current through the fuse.',
       r'$I=\dfrac{1200+800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(2000 / V),
       r'$I=\dfrac{1200+800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(2000 / V), '1M+1A'),
     P(2, 2, r'再閉合 S$_Z$。證明保險絲會燒斷。', r'S$_Z$ is now also closed. Show that the fuse will blow.',
       r'$I=\dfrac{1200+800+2000}{220}=%s$ A \quad 1M\\$%s\ \mathrm{A}>13\ \mathrm{A}$，所以保險絲燒斷。\quad 1A' % (sf(4000 / V), sf(4000 / V)),
       r'$I=\dfrac{1200+800+2000}{220}=%s$ A \quad 1M\\$%s\ \mathrm{A}>13\ \mathrm{A}$, so the fuse blows. \quad 1A' % (sf(4000 / V), sf(4000 / V)), '1M+1A'),
     P(2, 3, r'哪兩件電器可以同時使用而保險絲不會燒斷？列出所有可能，並以計算支持。', r'Which pairs of appliances can be used at the same time without blowing the fuse? List all possibilities and support your answer with calculations.',
       r'X 和 Y：%s A；X 和 Z：%s A（燒斷）；Y 和 Z：%s A。\quad 1M\\可同時使用：X 和 Y；Y 和 Z。\quad 1A' % (sf(2000 / V), sf(3200 / V), sf(2800 / V)),
       r'X and Y: %s A; X and Z: %s A (blows); Y and Z: %s A. \quad 1M\\Pairs allowed: X and Y; Y and Z. \quad 1A' % (sf(2000 / V), sf(3200 / V), sf(2800 / V)), '1M+1A')],
    **figs2(fz, fe)))

# SQ3 中：電流–時間圖（圖）
st3 = [(0, 2, 3.0), (2, 6, 8.0), (6, 10, 12.0)]
g3 = sgraph(st3, 10, 14, 10, 7, r'$t$ / min', r'$I$ / A', W_=6.0)
Q.append(sq(2, SK,
    r'小明在一個接 220 V 市電的拖板上，在 $t=0$、$t=2$ min 和 $t=6$ min 時逐一開動三件電器 P、Q 和 R，已開動的電器一直運作。圖示流過拖板插頭的電流 $I$ 隨時間 $t$ 的變化。拖板插頭裝有 13 A 保險絲。',
    r'On an extension strip connected to the 220 V mains, a student switches on three appliances P, Q and R one by one at $t=0$, $t=2$ min and $t=6$ min. Appliances already switched on keep working. The graph shows how the current $I$ through the plug of the strip varies with time $t$. The plug is fitted with a 13 A fuse.',
    [P(2, 2, r'求 P 的功率。', r'Find the power of P.',
       r'$P=VI=220\times3.0$ \quad 1M\\$=660$ W \quad 1A', r'$P=VI=220\times3.0$ \quad 1M\\$=660$ W \quad 1A', '1M+1A'),
     P(2, 2, r'求 R 的功率。', r'Find the power of R.',
       r'R 的電流 $=12.0-8.0=4.0$ A \quad 1M\\$P=220\times4.0=880$ W \quad 1A', r'Current of R $=12.0-8.0=4.0$ A \quad 1M\\$P=220\times4.0=880$ W \quad 1A', '1M+1A'),
     P(2, 3, r'在 $t=8$ min 時，小明再開動一個 900 W 的電水煲。保險絲會否燒斷？以計算支持你的答案。', r'At $t=8$ min the student also switches on a 900 W kettle. Will the fuse blow? Support your answer with a calculation.',
       r'電水煲的電流 $=\dfrac{900}{220}=%s$ A，總電流 $=12.0+%s=%s$ A \quad 1M\\大於 13 A，保險絲會燒斷。\quad 1A' % (sf(900 / V), sf(900 / V), sf(12 + 900 / V)),
       r'Kettle current $=\dfrac{900}{220}=%s$ A, total $=12.0+%s=%s$ A \quad 1M\\This is greater than 13 A, so the fuse blows. \quad 1A' % (sf(900 / V), sf(900 / V), sf(12 + 900 / V)), '1M+1A')],
    fig=g3))

# SQ4 難：拖板串接（圖）
fz = chain('牆插座', '拖板 P', '拖板 Q', ('電飯煲', '700 W'), [('電水煲', '1800 W'), ('多士爐', '900 W')])
fe = chain('wall socket', 'strip P', 'strip Q', ('rice cooker', '700 W'), [('kettle', '1800 W'), ('toaster', '900 W')])
IQ4, IP4 = 2700 / V, 3400 / V
Q.append(sq(3, SK,
    r'如圖所示，拖板 P 插在牆插座上，拖板 Q 的插頭插在拖板 P 的一個插座上。每個拖板的插頭都裝有 13 A 保險絲。電飯煲（700 W）插在 P 上；電水煲（1800 W）和多士爐（900 W）插在 Q 上。三件電器同時運作。%s' % MZ,
    r'As shown, extension strip P is plugged into a wall socket and the plug of strip Q is plugged into a socket of P. The plug of each strip is fitted with a 13 A fuse. A rice cooker (700 W) is plugged into P; a kettle (1800 W) and a toaster (900 W) are plugged into Q. All three appliances are working. %s' % ME,
    [P(2, 2, r'求流過 Q 的插頭的電流。', r'Find the current through the plug of Q.',
       r'$I_Q=\dfrac{1800+900}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(IQ4), r'$I_Q=\dfrac{1800+900}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(IQ4), '1M+1A'),
     P(2, 2, r'求流過 P 的插頭的電流，並指出哪個保險絲會燒斷。', r'Find the current through the plug of P, and state which fuse will blow.',
       r'$I_P=\dfrac{700+1800+900}{220}=%s$ A \quad 1A\\P 的保險絲燒斷（Q 的不會）。\quad 1' % sf(IP4),
       r'$I_P=\dfrac{700+1800+900}{220}=%s$ A \quad 1A\\The fuse of P blows (that of Q does not). \quad 1' % sf(IP4), '1A+1'),
     P(2, 3, r'小明說：「每個拖板上只插了一至兩件電器，所以很安全。」解釋為何他的說法錯誤。', r'A student says, ‘Each strip has only one or two appliances, so it is safe.’ Explain why he is wrong.',
       r'Q 上所有電器的電流都要流經 P 的插頭和電線，\quad 1\\所以 P 承受的是全部電器的總電流，容易超出額定值而令電線過熱。\quad 1',
       r'All the current of the appliances on Q also flows through the plug and cable of P, \quad 1\\so P carries the total current of all the appliances, which can easily exceed its rating and overheat the cable. \quad 1', '1+1')],
    **figs2(fz, fe)))

# SQ5 易：酒店房間電器表
d5 = [('風筒', 'hair dryer', 1800), ('熨斗', 'iron', 1200), ('手機充電器', 'phone charger', 15), ('枱燈', 'desk lamp', 12)]
tot5 = sum(x[2] for x in d5)
fz = ctable(['電器', '功率 / W'], [[a, str(p)] for a, _, p in d5], [2.6, 2.0])
fe = ctable(['Appliance', 'Power / W'], [[b, str(p)] for _, b, p in d5], [2.6, 2.0])
Q.append(sq(1, SK,
    r'下表列出一間酒店房間內的電器。房間梳妝枱只有一個插座，旅客用一個裝有 13 A 保險絲的拖板接駁所有電器。%s' % MZ,
    r'The table lists the appliances in a hotel room. The dressing table has only one socket, and a guest connects all the appliances through an extension strip fitted with a 13 A fuse. %s' % ME,
    [P(1, 2, r'求風筒的工作電流。', r'Find the working current of the hair dryer.',
       r'$I=\dfrac{1800}{220}=%s$ A \quad 1A' % sf(1800 / V), r'$I=\dfrac{1800}{220}=%s$ A \quad 1A' % sf(1800 / V), '1A'),
     P(2, 2, r'求四件電器同時使用時流過拖板插頭的電流。', r'Find the current through the plug of the strip when all four appliances are used at the same time.',
       r'$I=\dfrac{1800+1200+15+12}{220}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (tot5, sf(tot5 / V)),
       r'$I=\dfrac{1800+1200+15+12}{220}=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (tot5, sf(tot5 / V)), '1M+1A'),
     P(2, 3, r'旅客想一邊用風筒，一邊讓同伴熨衣服。這樣做是否可行？以計算支持你的答案。', r'The guest wants to use the hair dryer while a companion irons clothes. Is this possible? Support your answer with a calculation.',
       r'風筒及熨斗：$\dfrac{1800+1200}{220}=%s$ A \quad 1M\\大於 13 A，保險絲會燒斷，所以不可行（應輪流使用）。\quad 1A' % sf(3000 / V),
       r'Hair dryer and iron: $\dfrac{1800+1200}{220}=%s$ A \quad 1M\\This exceeds 13 A, so the fuse blows; it is not possible (use them one at a time). \quad 1A' % sf(3000 / V), '1M+1A')],
    **figs2(fz, fe)))

# SQ6 中：拖板電線發熱
r6 = 0.12
Q.append(sq(2, SK,
    r'一個拖板的電線（火線和中線合計）電阻為 0.12 $\Omega$，電線可安全承受的最大電流為 13 A。拖板接 220 V 市電。',
    r'The cable of an extension strip (live and neutral wires together) has a resistance of 0.12 $\Omega$. The greatest current the cable can carry safely is 13 A. The strip is on the 220 V mains.',
    [P(2, 2, r'拖板上的電器共取用 5.0 A。求電線的發熱功率。', r'The appliances on the strip draw 5.0 A in total. Find the heating power in the cable.',
       r'$P=I^2R=5.0^2\times0.12$ \quad 1M\\$=%s$ W \quad 1A' % sf(25 * r6, 2), r'$P=I^2R=5.0^2\times0.12$ \quad 1M\\$=%s$ W \quad 1A' % sf(25 * r6, 2), '1M+1A'),
     P(1, 2, r'總電流增至 13 A 時，電線的發熱功率是多少？', r'What is the heating power in the cable when the total current rises to 13 A?',
       r'$P=13^2\times0.12=%s$ W \quad 1A' % sf(169 * r6), r'$P=13^2\times0.12=%s$ W \quad 1A' % sf(169 * r6), '1A'),
     P(2, 3, r'有人把拖板插頭內的 13 A 保險絲換成 30 A 保險絲。解釋這樣做為何危險。', r'Someone replaces the 13 A fuse in the plug of the strip with a 30 A fuse. Explain why this is dangerous.',
       r'總電流超過 13 A（但未到 30 A）時保險絲不會燒斷，\quad 1\\電線的發熱功率與 $I^2$ 成正比，電線會嚴重過熱而引致火警。\quad 1',
       r'When the total current exceeds 13 A (but is below 30 A) the fuse does not blow, \quad 1\\and since the heating power in the cable is proportional to $I^2$, the cable overheats badly and may cause a fire. \quad 1', '1+1')]))

# SQ7 中：家庭影院選保險絲（表）
d7 = [('電視機', 'television', 180), ('擴音器', 'amplifier', 350), ('低音喇叭', 'subwoofer', 150), ('藍光播放機', 'Blu-ray player', 20)]
t7 = sum(x[2] for x in d7)
fz = ctable(['電器', '功率 / W'], [[a, str(p)] for a, _, p in d7], [2.8, 2.0])
fe = ctable(['Appliance', 'Power / W'], [[b, str(p)] for _, b, p in d7], [2.8, 2.0])
Q.append(sq(2, SK,
    r'下表的家庭影院器材全部插在同一個拖板上同時使用，拖板接 220 V 市電。可供選擇的保險絲有 3 A、5 A 和 13 A。',
    r'The home theatre equipment in the table is all plugged into the same extension strip and used at the same time. The strip is on the 220 V mains. Fuses of 3 A, 5 A and 13 A are available.',
    [P(2, 2, r'求流過拖板插頭的電流。', r'Find the current through the plug of the strip.',
       r'總功率 $=%d$ W，$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t7, t7, sf(t7 / V)),
       r'Total power $=%d$ W, $I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t7, t7, sf(t7 / V)), '1M+1A'),
     P(2, 3, r'拖板插頭應裝上哪一個保險絲？解釋為何不選另外兩個。', r'Which fuse should be fitted in the plug of the strip? Explain why the other two are not chosen.',
       r'5 A。\quad 1\\3 A 小於正常電流 %s A，正常使用時會燒斷；13 A 遠大於正常電流，出現過大電流時未必燒斷，不能保護器材及電線。\quad 1' % sf(t7 / V),
       r'5 A. \quad 1\\3 A is below the normal current of %s A and would blow in normal use; 13 A is much larger than the normal current and may not blow when the current becomes too large, so it gives poor protection. \quad 1' % sf(t7 / V), '1+1')],
    **figs2(fz, fe)))

# SQ8 難：10 A 保險絲，電暖爐加裝飾燈
n8a = int((10 * V - 1200) // 80)
n8b = int((10 * V - 2000) // 80)
Q.append(sq(3, SK,
    r'一個裝有 10 A 保險絲的拖板接 220 V 市電。拖板上有一部 1200 W 的電暖爐，另外並聯了一些相同的裝飾燈，每盞燈的功率為 80 W。',
    r'An extension strip fitted with a 10 A fuse is on the 220 V mains. A 1200 W heater is on the strip, and a number of identical decorative lamps, each of power 80 W, are also connected in parallel.',
    [P(3, 3, r'電暖爐運作時，最多可以同時亮着多少盞裝飾燈而保險絲不會燒斷？', r'With the heater working, what is the greatest number of decorative lamps that can be lit at the same time without blowing the fuse?',
       r'最大總功率 $=220\times10=2200$ W \quad 1M\\燈可用的功率 $=2200-1200=1000$ W，$\dfrac{1000}{80}=12.5$ \quad 1M\\最多 %d 盞 \quad 1A' % n8a,
       r'Greatest total power $=220\times10=2200$ W \quad 1M\\Power left for the lamps $=2200-1200=1000$ W, $\dfrac{1000}{80}=12.5$ \quad 1M\\At most %d lamps \quad 1A' % n8a, '1M+1M+1A'),
     P(1, 2, r'解釋為何答案不可以四捨五入至 13 盞。', r'Explain why the answer cannot be rounded to 13 lamps.',
       r'13 盞時總功率 $=1200+1040=2240$ W，電流 $%s\ \mathrm{A}>10\ \mathrm{A}$，保險絲會燒斷。\quad 1' % sf(2240 / V),
       r'With 13 lamps the total power is $1200+1040=2240$ W, a current of $%s\ \mathrm{A}>10\ \mathrm{A}$, so the fuse would blow. \quad 1' % sf(2240 / V), '1'),
     P(2, 2, r'把電暖爐換成一部 2000 W 的電暖爐後，最多可以同時亮着多少盞裝飾燈？', r'If the heater is replaced by a 2000 W heater, what is the greatest number of lamps that can be lit at the same time?',
       r'$\dfrac{2200-2000}{80}=2.5$ \quad 1M\\最多 %d 盞 \quad 1A' % n8b, r'$\dfrac{2200-2000}{80}=2.5$ \quad 1M\\At most %d lamps \quad 1A' % n8b, '1M+1A')]))

# SQ9 中：平板充電車
I9 = 36 * 20 / V
n9 = int(5 * V // 20)
Q.append(sq(2, SK,
    r'學校的平板電腦充電車上有 36 個相同的充電器，每個充電器從市電取用 20 W。充電車經一個裝有 5 A 保險絲的插頭接到 220 V 市電。',
    r'A tablet charging cart in a school has 36 identical chargers, each taking 20 W from the mains. The cart is connected to the 220 V mains through a plug fitted with a 5 A fuse.',
    [P(2, 2, r'全部充電器同時使用時，求流過插頭的電流。', r'Find the current through the plug when all the chargers are in use.',
       r'$I=\dfrac{36\times20}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I9), r'$I=\dfrac{36\times20}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I9), '1M+1A'),
     P(2, 2, r'學校打算在充電車上加裝同款充電器。在保險絲不會燒斷的情況下，充電車最多可以有多少個充電器同時使用？', r'The school plans to add more chargers of the same kind to the cart. Without blowing the fuse, what is the greatest number of chargers that can be in use at the same time?',
       r'$N=\dfrac{220\times5}{20}$ \quad 1M\\$=%d$ 個 \quad 1A' % n9, r'$N=\dfrac{220\times5}{20}$ \quad 1M\\$=%d$ chargers \quad 1A' % n9, '1M+1A'),
     P(1, 2, r'一位老師建議改用 13 A 保險絲「以免經常燒斷」。評論這個建議。', r'A teacher suggests using a 13 A fuse instead ‘so that it will not blow so often’. Comment on this suggestion.',
       r'不恰當：13 A 遠大於正常電流，電流過大時保險絲未必燒斷，充電車的電線可能過熱。\quad 1',
       r'Not appropriate: 13 A is far above the normal current, so the fuse may not blow when the current is too large and the cart’s wiring may overheat. \quad 1', '1')]))

# SQ10 易：STEM 室電器表
d10 = [('3D 打印機', '3D printer', 250, 4), ('激光切割機', 'laser cutter', 1200, 1), ('焊接台', 'soldering station', 60, 5), ('熱熔膠槍', 'hot glue gun', 40, 3)]
t10 = sum(p * n for _, _, p, n in d10)
fz = ctable(['電器', '每件功率 / W', '數量'], [[a, str(p), str(n)] for a, _, p, n in d10], [2.6, 2.4, 1.4])
fe = ctable(['Appliance', 'Power each / W', 'Number'], [[b, str(p), str(n)] for _, b, p, n in d10], [2.8, 2.6, 1.6])
Q.append(sq(1, SK,
    r'下表列出 STEM 室一張工作枱上的電器。它們全部經同一個裝有 13 A 保險絲的拖板（及多位插座）接到 220 V 市電，並同時使用。',
    r'The table lists the appliances on a workbench in a STEM room. They are all connected to the 220 V mains through the same extension strip (and multi-way adaptors), which is fitted with a 13 A fuse, and are used at the same time.',
    [P(1, 2, r'求所有電器的總功率。', r'Find the total power of all the appliances.',
       r'$P=250\times4+1200+60\times5+40\times3=%d$ W \quad 1A' % t10, r'$P=250\times4+1200+60\times5+40\times3=%d$ W \quad 1A' % t10, '1A'),
     P(2, 2, r'求流過拖板插頭的電流。', r'Find the current through the plug of the strip.',
       r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t10, sf(t10 / V)), r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t10, sf(t10 / V)), '1M+1A'),
     P(1, 2, r'老師想再在同一拖板上開動一部 600 W 的暖風機。這樣做會否令保險絲燒斷？', r'The teacher wants to switch on a 600 W fan heater on the same strip as well. Will this blow the fuse?',
       r'$\dfrac{%d+600}{220}=%s\ \mathrm{A}>13\ \mathrm{A}$，會燒斷。\quad 1' % (t10, sf((t10 + 600) / V)),
       r'$\dfrac{%d+600}{220}=%s\ \mathrm{A}>13\ \mathrm{A}$, so yes, it will blow. \quad 1' % (t10, sf((t10 + 600) / V)), '1')],
    **figs2(fz, fe)))

# SQ11 中：髮型屋分支電路
n11 = int((20 * V - 500) // 1400)
Q.append(sq(2, SK,
    r'髮型屋的一個插座分支電路接 220 V 市電，由一個 20 A 斷路器保護。分支上有一個 500 W 的熱毛巾櫃一直開着，另有數個相同的 1400 W 風筒，各電器並聯。',
    r'A socket branch circuit in a hair salon is on the 220 V mains and is protected by a 20 A circuit breaker. A 500 W hot towel cabinet on the branch is always on, and there are several identical 1400 W hair dryers. All the appliances are in parallel.',
    [P(3, 3, r'在斷路器不會跳掣的情況下，最多可以有多少個風筒同時使用？', r'Without tripping the circuit breaker, what is the greatest number of hair dryers that can be used at the same time?',
       r'最大總功率 $=220\times20=4400$ W \quad 1M\\$\dfrac{4400-500}{1400}=%s$ \quad 1M\\最多 %d 個 \quad 1A' % (sf(3900 / 1400), n11),
       r'Greatest total power $=220\times20=4400$ W \quad 1M\\$\dfrac{4400-500}{1400}=%s$ \quad 1M\\At most %d dryers \quad 1A' % (sf(3900 / 1400), n11), '1M+1M+1A'),
     P(2, 2, r'若同時開動 3 個風筒，求分支的電流，並指出會發生甚麼事。', r'If 3 hair dryers are switched on at the same time, find the current in the branch and state what happens.',
       r'$I=\dfrac{3\times1400+500}{220}=%s$ A \quad 1A\\大於 20 A，斷路器跳掣，切斷電路。\quad 1' % sf(4700 / V),
       r'$I=\dfrac{3\times1400+500}{220}=%s$ A \quad 1A\\This exceeds 20 A, so the circuit breaker trips and cuts off the circuit. \quad 1' % sf(4700 / V), '1A+1')]))

# SQ12 難：電壓下降（額定值標籤）
pk12, ph12 = 1800, 1000
Rk12, Rh12 = V ** 2 / pk12, V ** 2 / ph12
P200 = 200 ** 2 / Rk12 + 200 ** 2 / Rh12
fz = cards([('電水煲', ['220 V $\\sim$ 50 Hz', '1800 W']), ('電暖爐', ['220 V $\\sim$ 50 Hz', '1000 W'])])
fe = cards([('kettle', ['220 V $\\sim$ 50 Hz', '1800 W']), ('heater', ['220 V $\\sim$ 50 Hz', '1000 W'])])
Q.append(sq(3, SK,
    r'圖示一個電水煲和一部電暖爐的額定值標籤。兩者插在同一個裝有 13 A 保險絲的拖板上同時使用。假設兩者的電阻不隨電壓改變。',
    r'The figure shows the rating labels of a kettle and a heater. They are plugged into the same extension strip, fitted with a 13 A fuse, and used at the same time. Assume that their resistances do not change with voltage.',
    [P(2, 2, r'求電水煲和電暖爐的電阻。', r'Find the resistances of the kettle and the heater.',
       r'$R=\dfrac{V^2}{P}$：電水煲 $\dfrac{220^2}{1800}=%s\ \Omega$ \quad 1A\\電暖爐 $\dfrac{220^2}{1000}=%s\ \Omega$ \quad 1A' % (sf(Rk12), sf(Rh12)),
       r'$R=\dfrac{V^2}{P}$: kettle $\dfrac{220^2}{1800}=%s\ \Omega$ \quad 1A\\heater $\dfrac{220^2}{1000}=%s\ \Omega$ \quad 1A' % (sf(Rk12), sf(Rh12)), '1A+1A'),
     P(1, 2, r'市電電壓為 220 V 時，求流過拖板插頭的電流。', r'Find the current through the plug of the strip when the mains voltage is 220 V.',
       r'$I=\dfrac{2800}{220}=%s$ A \quad 1A' % sf(2800 / V), r'$I=\dfrac{2800}{220}=%s$ A \quad 1A' % sf(2800 / V), '1A'),
     P(2, 3, r'某晚市電電壓下降至 200 V。求兩件電器的總功率。', r'One evening the mains voltage drops to 200 V. Find the total power of the two appliances.',
       r'$P=\dfrac{200^2}{%s}+\dfrac{200^2}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Rk12), sf(Rh12), sf(P200)),
       r'$P=\dfrac{200^2}{%s}+\dfrac{200^2}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Rk12), sf(Rh12), sf(P200)), '1M+1A'),
     P(1, 2, r'據此解釋為何這晚用電水煲煲同量的水需時較長。', r'Hence explain why it takes longer to boil the same amount of water with the kettle that evening.',
       r'電水煲的功率減少，每秒提供給水的能量較少，所以需時較長。\quad 1',
       r'The power of the kettle is lower, so less energy is supplied to the water each second and it takes longer. \quad 1', '1')],
    **figs2(fz, fe)))

# SQ13 中：電磁爐火力與電水煲（表）
lv13 = [500, 1000, 1500, 2000]
best13 = max(i + 1 for i, p in enumerate(lv13) if (p + 1800) <= 13 * V)
assert best13 == 2
fz = ctable(['電磁爐火力', '1', '2', '3', '4'], [['功率 / W'] + [str(p) for p in lv13]], [2.4, 1.2, 1.2, 1.2, 1.2])
fe = ctable(['Power level', '1', '2', '3', '4'], [['Power / W'] + [str(p) for p in lv13]], [2.4, 1.2, 1.2, 1.2, 1.2])
Q.append(sq(2, SK,
    r'下表列出一個電磁爐在不同火力的功率。電磁爐和一個 1800 W 的電水煲插在廚房同一個雙位插座上，雙位插座的插頭裝有 13 A 保險絲。%s' % MZ,
    r'The table shows the power of an induction cooker at different power levels. The cooker and an 1800 W kettle are plugged into the same double adaptor in a kitchen. The plug of the adaptor is fitted with a 13 A fuse. %s' % ME,
    [P(3, 3, r'電水煲運作時，電磁爐最高可以用哪一級火力而保險絲不會燒斷？以計算支持你的答案。', r'While the kettle is working, what is the highest power level of the cooker that can be used without blowing the fuse? Support your answer with calculations.',
       r'最大總功率 $=220\times13=2860$ W \quad 1M\\電磁爐最多可用 $2860-1800=1060$ W \quad 1M\\最高可用第 2 級（1000 W）\quad 1A',
       r'Greatest total power $=220\times13=2860$ W \quad 1M\\The cooker may use at most $2860-1800=1060$ W \quad 1M\\The highest level is level 2 (1000 W) \quad 1A', '1M+1M+1A'),
     P(2, 2, r'電磁爐用第 2 級火力而電水煲同時運作時，求流過雙位插座插頭的電流。', r'Find the current through the plug of the adaptor when the cooker is at level 2 and the kettle is working.',
       r'$I=\dfrac{1000+1800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(2800 / V), r'$I=\dfrac{1000+1800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(2800 / V), '1M+1A')],
    **figs2(fz, fe)))

# SQ14 中：用功率計驗證總功率（圖）
f14t = (r'\begin{tikzpicture}[font=\small]'
        r'\draw[thick] (-0.25,-0.05) rectangle (1.1,0.85); \node[align=center,font=\footnotesize] at (0.425,0.4) {%s};'
        r'\draw[thick,fill=gray!8,rounded corners=3pt] (1.8,-0.1) rectangle (3.6,0.9); \draw[fill=white] (2.0,0.3) rectangle (3.4,0.75); \node[font=\footnotesize] at (2.7,0.52) {1820 W};'
        r'\node[below,font=\footnotesize] at (2.7,-0.1) {%s};'
        r'\draw[thick] (1.1,0.4) -- (1.8,0.4); \draw[thick] (3.6,0.4) -- (4.4,0.4);'
        r'\draw[thick,rounded corners=3pt,fill=gray!8] (4.4,0.05) rectangle (7.8,0.75); \node at (6.1,0.4) {%s};'
        r'\draw (5.25,0.75) -- (5.25,1.4) node[above,font=\footnotesize] {X}; \draw (6.95,0.75) -- (6.95,1.4) node[above,font=\footnotesize] {Y};'
        r'\end{tikzpicture}')
fz = f14t % ('牆插座', '插座式功率計', '拖板')
fe = f14t % ('wall\\\\socket', 'plug-in power meter', 'extension strip')
Q.append(sq(2, SK,
    r'小明想驗證：拖板上多件電器同時運作時，總功率等於各電器功率之和。他把一個插座式功率計（可顯示經過它的電功率）接在牆插座和拖板之間，如圖所示。拖板上插着電器 X 和 Y。',
    r'A student wants to verify that when several appliances on an extension strip work at the same time, the total power equals the sum of their individual powers. He connects a plug-in power meter (which displays the electrical power passing through it) between the wall socket and the strip, as shown. Appliances X and Y are plugged into the strip.',
    [P(3, 4, r'描述小明應如何進行實驗。', r'Describe how the student should carry out the experiment.',
       r'只開動 X，記錄功率計讀數 $P_X$。\quad 1\\關掉 X、只開動 Y，記錄讀數 $P_Y$。\quad 1\\同時開動 X 和 Y，記錄讀數 $P$，比較 $P$ 與 $P_X+P_Y$。\quad 1',
       r'Switch on X only and record the meter reading $P_X$. \quad 1\\Switch off X, switch on Y only and record the reading $P_Y$. \quad 1\\Switch on both X and Y, record the reading $P$ and compare $P$ with $P_X+P_Y$. \quad 1', '1+1+1'),
     P(1, 2, r'寫出一項安全措施。', r'State one safety precaution.',
       r'選用總功率不會超出拖板／保險絲額定值的電器；或手要乾，不可觸摸插頭的金屬部分。（任何一項）\quad 1',
       r'Use appliances whose total power does not exceed the rating of the strip/fuse; or keep hands dry and do not touch the metal parts of the plugs. (any one) \quad 1', '1'),
     P(1, 2, r'小明得到 $P_X=1180$ W、$P_Y=640$ W，同時開動時讀數如圖所示。這結果是否支持他的想法？', r'The student obtains $P_X=1180$ W and $P_Y=640$ W, and the reading with both switched on is as shown. Does the result support his idea?',
       r'$1180+640=1820$ W，與讀數 1820 W 相同，支持。\quad 1', r'$1180+640=1820$ W, the same as the reading of 1820 W, so yes. \quad 1', '1')],
    **figs2(fz, fe)))

# SQ15 難：電流讀數表求電阻
d15 = [('A', 2.5), ('A、B', 7.0), ('A、B、C', 10.6)]
IB15, IC15 = 7.0 - 2.5, 10.6 - 7.0
fz = ctable(['開動的電器', '插頭電流 / A'], [[a, sf(i, 2) if i < 10 else sf(i, 3)] for a, i in d15], [2.8, 2.6])
fe = ctable(['Appliances on', 'Current in plug / A'], [[a.replace('、', ', '), sf(i, 2) if i < 10 else sf(i, 3)] for a, i in d15], [2.8, 3.0])
Q.append(sq(3, SK,
    r'三件電器 A、B 和 C 插在一個接 220 V 市電的拖板上。小明逐一開動它們，並用交流安培計量度流過拖板插頭的電流，結果如下表。',
    r'Three appliances A, B and C are plugged into an extension strip on the 220 V mains. A student switches them on one by one and measures the current through the plug of the strip with an a.c. ammeter. The results are shown in the table.',
    [P(2, 2, r'求流過 B 和 C 的電流。', r'Find the currents through B and C.',
       r'$I_B=7.0-2.5=%s$ A \quad 1A\\$I_C=10.6-7.0=%s$ A \quad 1A' % (sf(IB15, 2), sf(IC15, 2)),
       r'$I_B=7.0-2.5=%s$ A \quad 1A\\$I_C=10.6-7.0=%s$ A \quad 1A' % (sf(IB15, 2), sf(IC15, 2)), '1A+1A'),
     P(2, 2, r'求 B 運作時的電阻和 C 的功率。', r'Find the resistance of B when working and the power of C.',
       r'$R_B=\dfrac{220}{%s}=%s\ \Omega$ \quad 1A\\$P_C=220\times%s=%s$ W \quad 1A' % (sf(IB15, 2), sf(V / IB15), sf(IC15, 2), sf(V * IC15)),
       r'$R_B=\dfrac{220}{%s}=%s\ \Omega$ \quad 1A\\$P_C=220\times%s=%s$ W \quad 1A' % (sf(IB15, 2), sf(V / IB15), sf(IC15, 2), sf(V * IC15)), '1A+1A'),
     P(2, 3, r'解釋為何開動 B 後，流過 A 的電流維持不變。', r'Explain why the current through A stays the same after B is switched on.',
       r'A 和 B 並聯，A 兩端的電壓仍是 220 V，\quad 1\\A 的電阻不變，所以 $I=\dfrac{V}{R}$ 不變。\quad 1',
       r'A and B are in parallel, so the voltage across A is still 220 V, \quad 1\\and the resistance of A is unchanged, so $I=\dfrac{V}{R}$ is unchanged. \quad 1', '1+1')],
    **figs2(fz, fe)))

# SQ16 易：聖誕裝飾（表）
d16 = [('充氣公仔風扇', 'fan of inflatable figure', 120, 1), ('燈串', 'light string', 18, 10), ('投影燈', 'projector lamp', 50, 1)]
t16 = sum(p * n for _, _, p, n in d16)
fz = ctable(['電器', '每件功率 / W', '數量'], [[a, str(p), str(n)] for a, _, p, n in d16], [3.0, 2.4, 1.4])
fe = ctable(['Appliance', 'Power each / W', 'Number'], [[b, str(p), str(n)] for _, b, p, n in d16], [3.8, 2.6, 1.6])
Q.append(sq(1, SK,
    r'一間商店用一個拖板為下表的聖誕裝飾供電，全部並聯並同時使用。%s可供選擇的保險絲有 3 A、5 A 和 13 A。' % MZ,
    r'A shop uses an extension strip to supply the Christmas decorations in the table. They are all in parallel and used at the same time. %s Fuses of 3 A, 5 A and 13 A are available.' % ME,
    [P(1, 2, r'求總功率。', r'Find the total power.',
       r'$P=120+18\times10+50=%d$ W \quad 1A' % t16, r'$P=120+18\times10+50=%d$ W \quad 1A' % t16, '1A'),
     P(2, 2, r'求流過拖板插頭的電流。', r'Find the current through the plug of the strip.',
       r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t16, sf(t16 / V)), r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A' % (t16, sf(t16 / V)), '1M+1A'),
     P(1, 1, r'拖板插頭應裝上哪一個保險絲？', r'Which fuse should be fitted in the plug of the strip?',
       r'3 A（略大於 %s A）\quad 1' % sf(t16 / V), r'3 A (slightly above %s A) \quad 1' % sf(t16 / V), '1')],
    **figs2(fz, fe)))

# SQ17 中：辦公桌（額定值標籤）
s17 = 250 + 2 * 30 + 15
p17 = 250 + 2 * 30 + 1100
fz = cards([('電腦', ['220 V $\\sim$', '250 W']), ('顯示器（2 部）', ['220 V $\\sim$', '每部 30 W']), ('激光打印機', ['220 V $\\sim$', '打印 1100 W', '待機 15 W'])], w=3.0)
fe = cards([('computer', ['220 V $\\sim$', '250 W']), ('monitors (2)', ['220 V $\\sim$', '30 W each']), ('laser printer', ['220 V $\\sim$', 'printing 1100 W', 'standby 15 W'])], w=3.0)
Q.append(sq(2, SK,
    r'圖示一張辦公桌上的電器的額定值。它們全部插在同一個拖板上，拖板插頭錯誤地裝了 5 A 保險絲。電腦和兩部顯示器一直開着。',
    r'The figure shows the ratings of the appliances on an office desk. They are all plugged into the same extension strip, whose plug has wrongly been fitted with a 5 A fuse. The computer and both monitors are always on.',
    [P(2, 2, r'打印機待機時，求流過拖板插頭的電流。', r'Find the current through the plug of the strip when the printer is on standby.',
       r'$I=\dfrac{250+2\times30+15}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(s17 / V), r'$I=\dfrac{250+2\times30+15}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(s17 / V), '1M+1A'),
     P(2, 3, r'職員發現每次打印時保險絲便燒斷。以計算解釋原因。', r'The staff find that the fuse blows every time they print. Explain why with a calculation.',
       r'打印時 $I=\dfrac{250+60+1100}{220}=%s$ A \quad 1M\\大於 5 A，所以保險絲燒斷；待機時電流小於 5 A，保險絲不會燒斷。\quad 1' % sf(p17 / V),
       r'When printing, $I=\dfrac{250+60+1100}{220}=%s$ A \quad 1M\\This exceeds 5 A, so the fuse blows; on standby the current is below 5 A, so it does not. \quad 1' % sf(p17 / V), '1M+1'),
     P(1, 1, r'在 5 A 和 13 A 中，拖板插頭應改用哪一個保險絲？', r'Of 5 A and 13 A, which fuse should be used in the plug of the strip?',
       r'13 A \quad 1', r'13 A \quad 1', '1')],
    **figs2(fz, fe)))

# SQ18 中：課室器材（圖）
d18 = [('投影機', 'projector', 300), ('電腦', 'computer', 200), ('喇叭', 'speakers', 50), ('實物投影機', 'visualiser', 10)]
t18 = sum(x[2] for x in d18)
fz = strip([(a, '%d W' % p) for a, _, p in d18] + [None], 'zh', fuse='13 A', w=1.75)
fe = strip([(b, '%d W' % p) for _, b, p in d18] + [None], 'en', fuse='13 A', w=1.75)
Q.append(sq(2, SK,
    r'圖示課室內一個五位拖板，插頭內裝有 13 A 保險絲，拖板接 220 V 市電。四件器材同時使用。',
    r'The figure shows a five-way extension strip in a classroom. Its plug is fitted with a 13 A fuse and it is on the 220 V mains. The four devices are used at the same time.',
    [P(2, 2, r'求流過拖板插頭的電流。', r'Find the current through the plug of the strip.',
       r'$I=\dfrac{300+200+50+10}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(t18 / V), r'$I=\dfrac{300+200+50+10}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(t18 / V), '1M+1A'),
     P(1, 2, r'冬天時老師在餘下的插座插上一部 2000 W 的電暖爐。求此時插頭的電流。', r'In winter the teacher plugs a 2000 W heater into the remaining socket. Find the current through the plug now.',
       r'$I=\dfrac{%d+2000}{220}=%s$ A \quad 1A' % (t18, sf((t18 + 2000) / V)), r'$I=\dfrac{%d+2000}{220}=%s$ A \quad 1A' % (t18, sf((t18 + 2000) / V)), '1A'),
     P(2, 3, r'老師再用一個多位插座在拖板上加插一個 600 W 的電水煲。預測會發生甚麼事，並加以解釋。', r'The teacher then adds a 600 W kettle to the strip using a multi-way adaptor. Predict what will happen and explain.',
       r'總電流 $=\dfrac{%d}{220}=%s$ A，大於 13 A，\quad 1\\保險絲燒斷，所有器材停止運作。\quad 1' % (t18 + 2600, sf((t18 + 2600) / V)),
       r'Total current $=\dfrac{%d}{220}=%s$ A, which exceeds 13 A, \quad 1\\so the fuse blows and all the devices stop working. \quad 1' % (t18 + 2600, sf((t18 + 2600) / V)), '1+1')],
    **figs2(fz, fe)))

# SQ19 難：以電阻解釋總電流增加
p19 = [1000, 1500, 500]
R19 = [V ** 2 / p for p in p19]
Rt19 = V ** 2 / sum(p19)
Q.append(sq(3, SK,
    r'三件電器的功率分別為 1000 W、1500 W 和 500 W，它們插在同一個拖板上，接 220 V 市電同時運作。',
    r'Three appliances of power 1000 W, 1500 W and 500 W are plugged into the same extension strip and work at the same time on the 220 V mains.',
    [P(2, 2, r'求三件電器各自的電阻。', r'Find the resistance of each appliance.',
       r'$R=\dfrac{V^2}{P}$ \quad 1M\\%s $\Omega$、%s $\Omega$、%s $\Omega$ \quad 1A' % tuple(sf(r) for r in R19),
       r'$R=\dfrac{V^2}{P}$ \quad 1M\\%s $\Omega$, %s $\Omega$, %s $\Omega$ \quad 1A' % tuple(sf(r) for r in R19), '1M+1A'),
     P(2, 3, r'求從拖板插頭看進去的總電阻，並由此求流過插頭的電流。', r'Find the total resistance seen from the plug of the strip, and hence the current through the plug.',
       r'$\dfrac{1}{R}=\dfrac{1}{%s}+\dfrac{1}{%s}+\dfrac{1}{%s}$，$R=%s\ \Omega$ \quad 1A\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(R19[0]), sf(R19[1]), sf(R19[2]), sf(Rt19), sf(Rt19), sf(V / Rt19)),
       r'$\dfrac{1}{R}=\dfrac{1}{%s}+\dfrac{1}{%s}+\dfrac{1}{%s}$, $R=%s\ \Omega$ \quad 1A\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(R19[0]), sf(R19[1]), sf(R19[2]), sf(Rt19), sf(Rt19), sf(V / Rt19)), '1A+1A'),
     P(2, 3, r'用電阻的概念解釋為何在拖板上開動越多電器，流過插頭的電流越大。', r'Using the idea of resistance, explain why the more appliances are switched on on the strip, the larger the current through the plug.',
       r'電器並聯，每多開一件電器，總電阻便減少，\quad 1\\電壓維持 220 V，由 $I=\dfrac{V}{R}$，總電流增加。\quad 1',
       r'The appliances are in parallel, so each extra appliance lowers the total resistance; \quad 1\\the voltage stays at 220 V, so by $I=\dfrac{V}{R}$ the total current increases. \quad 1', '1+1')]))

# SQ20 易：雪櫃及電飯煲（電路圖）
fz = mains([('雪櫃', '150 W'), ('電飯煲', '750 W')], 'zh', step=2.6)
fe = mains([('fridge', '150 W'), ('rice cooker', '750 W')], 'en', step=2.6)
Q.append(sq(1, SK,
    r'一部雪櫃（150 W）和一個電飯煲（750 W）經一個雙位插座接到 220 V 市電，電路如圖所示。',
    r'A fridge (150 W) and a rice cooker (750 W) are connected to the 220 V mains through a double adaptor. The circuit is shown in the figure.',
    [P(1, 2, r'兩件電器兩端的電壓各是多少？', r'What is the voltage across each appliance?',
       r'兩者並聯，都是 220 V。\quad 1', r'They are in parallel, so each has 220 V. \quad 1', '1'),
     P(2, 2, r'求流過雪櫃和電飯煲的電流。', r'Find the currents through the fridge and the rice cooker.',
       r'雪櫃 $\dfrac{150}{220}=%s$ A \quad 1A\\電飯煲 $\dfrac{750}{220}=%s$ A \quad 1A' % (sf(150 / V), sf(750 / V)),
       r'Fridge $\dfrac{150}{220}=%s$ A \quad 1A\\Rice cooker $\dfrac{750}{220}=%s$ A \quad 1A' % (sf(150 / V), sf(750 / V)), '1A+1A'),
     P(1, 1, r'求流過雙位插座插頭的總電流。', r'Find the total current through the plug of the double adaptor.',
       r'$I=\dfrac{900}{220}=%s$ A \quad 1A' % sf(900 / V), r'$I=\dfrac{900}{220}=%s$ A \quad 1A' % sf(900 / V), '1A')],
    **figs2(fz, fe)))

# ======================================================================
#  cost — SQ（10）
# ======================================================================
# CSQ1 易：千瓦小時計（圖）
ra, rb = '072358', '075104'
E1c = (int(rb) - int(ra)) / 10
fz = meter([ra, rb], ['5 月 1 日', '6 月 1 日'])
fe = meter([ra, rb], ['1 May', '1 June'])
Q.append(sq(1, CO,
    r'圖示一個住宅單位的千瓦小時計在 5 月 1 日和 6 月 1 日的讀數，最後一位（灰底）代表十分之一 kW h。每 kW h 電能的電費為 \$1.3。',
    r'The figure shows the readings of the kilowatt-hour meter of a flat on 1 May and 1 June. The last digit (shaded) represents tenths of a kW h. Electrical energy costs \$1.3 per kW h.',
    [P(1, 1, r'求這個月消耗的電能（以 kW h 表示）。', r'Find the electrical energy used in this month in kW h.',
       r'$7510.4-7235.8=%s$ kW h \quad 1A' % sf(E1c, 4), r'$7510.4-7235.8=%s$ kW h \quad 1A' % sf(E1c, 4), '1A'),
     P(1, 1, r'求這個月的電費。', r'Find the cost of electricity for this month.',
       r'$%s\times1.3=%s$ \quad 1A' % (sf(E1c, 4), M(E1c * 1.3)), r'$%s\times1.3=%s$ \quad 1A' % (sf(E1c, 4), M(E1c * 1.3)), '1A'),
     P(2, 2, r'把 (a) 的答案以焦耳表示。', r'Express the answer to (a) in joules.',
       r'$%s\times3.6\times10^{6}$ \quad 1M\\$=%s$ J \quad 1A' % (sf(E1c, 4), sci(E1c * 3.6e6)), r'$%s\times3.6\times10^{6}$ \quad 1M\\$=%s$ J \quad 1A' % (sf(E1c, 4), sci(E1c * 3.6e6)), '1M+1A')],
    **figs2(fz, fe)))

# CSQ2 中：功率–時間圖（圖）
st2 = [(0, 3, 0.4), (3, 4, 1.6), (4, 8, 0.4), (8, 10, 0.1)]
E2c = sum((b - a) * p for a, b, p in st2)
g2 = sgraph(st2, 10, 2.0, 10, 10, r'$t$ / h', r'$P$ / kW', W_=6.0)
Q.append(sq(2, CO,
    r'在家工作的小明把電腦、顯示器、打印機及電熱水壺全部插在一個拖板上。圖示某日 10 小時內拖板上所有電器的總功率 $P$ 隨時間 $t$ 的變化。每 kW h 電能的電費為 \$1.3。',
    r'A student working from home plugs a computer, a monitor, a printer and an electric kettle into one extension strip. The graph shows how the total power $P$ of all the appliances on the strip varies with time $t$ over 10 hours on one day. Electrical energy costs \$1.3 per kW h.',
    [P(2, 3, r'求這 10 小時內拖板上的電器消耗的電能。', r'Find the electrical energy used by the appliances on the strip in these 10 hours.',
       r'$E=$ 圖下面積 $=0.4\times3+1.6\times1+0.4\times4+0.1\times2$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E2c, 2),
       r'$E=$ area under graph $=0.4\times3+1.6\times1+0.4\times4+0.1\times2$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E2c, 2), '1M+1A'),
     P(1, 1, r'求這日的電費。', r'Find the cost of electricity for this day.',
       r'$%s\times1.3=%s$ \quad 1A' % (sf(E2c, 2), M(E2c * 1.3)), r'$%s\times1.3=%s$ \quad 1A' % (sf(E2c, 2), M(E2c * 1.3)), '1A'),
     P(2, 2, r'小明說：「最大功率是 1.6 kW，所以 10 小時用了 16 kW h。」指出他的錯誤。', r'The student says, ‘The maximum power is 1.6 kW, so 16 kW h is used in 10 hours.’ Point out his mistake.',
       r'總功率只在 $t=3$ h 至 4 h 這 1 小時內是 1.6 kW，\quad 1\\其餘時間功率較小；電能應計算圖下面積，而不是用最大功率乘總時間。\quad 1',
       r'The total power is 1.6 kW only for the 1 hour from $t=3$ h to 4 h; \quad 1\\at other times it is smaller. The energy is the area under the graph, not the maximum power times the total time. \quad 1', '1+1')],
    fig=g2))

# CSQ3 中：焗爐與氣炸鍋（表）
Eo3, Ea3 = 2.2 * 40 / 60, 1.4 * 20 / 60
sav3 = (Eo3 - Ea3) * 4 * 52 * 1.2
fz = ctable(['', '功率 / kW', '每次所需時間 / min'], [['焗爐', '2.2', '40'], ['氣炸鍋', '1.4', '20']], [1.8, 2.0, 3.4])
fe = ctable(['', 'Power / kW', 'Time each use / min'], [['oven', '2.2', '40'], ['air fryer', '1.4', '20']], [1.8, 2.0, 3.4])
Q.append(sq(2, CO,
    r'一個家庭每星期焗食物 4 次。下表比較用焗爐和用氣炸鍋焗同一份食物的資料。每 kW h 電能的電費為 \$1.2。',
    r'A family bakes food 4 times a week. The table compares baking the same food in an oven and in an air fryer. Electrical energy costs \$1.2 per kW h.',
    [P(2, 2, r'求焗爐和氣炸鍋每次消耗的電能。', r'Find the electrical energy used each time by the oven and by the air fryer.',
       r'焗爐 $2.2\times\dfrac{40}{60}=%s$ kW h \quad 1A\\氣炸鍋 $1.4\times\dfrac{20}{60}=%s$ kW h \quad 1A' % (sf(Eo3), sf(Ea3)),
       r'Oven $2.2\times\dfrac{40}{60}=%s$ kW h \quad 1A\\Air fryer $1.4\times\dfrac{20}{60}=%s$ kW h \quad 1A' % (sf(Eo3), sf(Ea3)), '1A+1A'),
     P(2, 3, r'改用氣炸鍋，一年（52 星期）可節省多少電費？', r'How much is saved on electricity in one year (52 weeks) by using the air fryer instead?',
       r'節省 $=(%s-%s)\times4\times52\times1.2$ \quad 1M\\$=%s$ \quad 1A' % (sf(Eo3, 4), sf(Ea3), M(sav3)),
       r'Saving $=(%s-%s)\times4\times52\times1.2$ \quad 1M\\$=%s$ \quad 1A' % (sf(Eo3, 4), sf(Ea3), M(sav3)), '1M+1A')],
    **figs2(fz, fe)))

# CSQ4 難：分段收費（表）
def bill4(E):
    t = min(E, 300) * 1.05
    if E > 300:
        t += (min(E, 600) - 300) * 1.25
    if E > 600:
        t += (E - 600) * 1.55
    return t
b4a = bill4(680)
E4b = 680 - 2.0 * 2 * 30
b4b = bill4(E4b)
fz = ctable(['每月用電量', '每 kW h 收費'], [['首 300 kW h', r'\$1.05'], ['第 301 至 600 kW h', r'\$1.25'], ['600 kW h 以上', r'\$1.55']], [3.4, 2.4])
fe = ctable(['Monthly usage', 'Price per kW h'], [['first 300 kW h', r'\$1.05'], ['301st to 600th kW h', r'\$1.25'], ['above 600 kW h', r'\$1.55']], [3.6, 2.6])
Q.append(sq(3, CO,
    r'某電力公司按下表分段收取電費。',
    r'An electricity company charges in tiers as shown in the table.',
    [P(2, 3, r'某住戶七月用了 680 kW h 電能。求這個月的電費。', r'A household uses 680 kW h of electrical energy in July. Find the charge for this month.',
       r'$300\times1.05+300\times1.25+80\times1.55$ \quad 1M\\$=315+375+124=%s$ \quad 1A' % M(b4a),
       r'$300\times1.05+300\times1.25+80\times1.55$ \quad 1M\\$=315+375+124=%s$ \quad 1A' % M(b4a), '1M+1A'),
     P(3, 4, r'八月時，住戶把一部 2.0 kW 冷氣機的使用時間每日減少 2 小時（共 30 日），其他用電不變。求八月比七月節省的電費。', r'In August the household cuts the use of a 2.0 kW air conditioner by 2 hours a day (for 30 days); other usage is unchanged. Find the saving in August compared with July.',
       r'少用 $2.0\times2\times30=120$ kW h，八月用 %s kW h \quad 1M\\電費 $=315+260\times1.25=%s$ \quad 1A\\節省 $=%s-%s=%s$ \quad 1A' % (sf(E4b), M(b4b), M(b4a), M(b4b), M(b4a - b4b)),
       r'Saving $2.0\times2\times30=120$ kW h, so August usage is %s kW h \quad 1M\\Charge $=315+260\times1.25=%s$ \quad 1A\\Saving $=%s-%s=%s$ \quad 1A' % (sf(E4b), M(b4b), M(b4a), M(b4b), M(b4a - b4b)), '1M+1A+1A'),
     P(1, 2, r'有人以「節省了 120 kW h，乘以平均每 kW h \$1.20」來估算節省的電費。解釋為何實際節省的比這估算多。', r'Someone estimates the saving as ‘120 kW h saved, times an average of \$1.20 per kW h’. Explain why the actual saving is more than this estimate.',
       r'節省的 120 kW h 是最貴的部分（每 kW h \$1.55 及 \$1.25），價錢高於平均值。\quad 1',
       r'The 120 kW h saved comes from the most expensive tiers (\$1.55 and \$1.25 per kW h), which cost more than the average. \quad 1', '1')],
    **figs2(fz, fe)))

# CSQ5 易：電競設備（圖）
p5c = 450 + 2 * 30 + 20
E5c = p5c / 1000 * 4 * 30
fz = strip([('電腦', '450 W'), ('顯示器', '30 W'), ('顯示器', '30 W'), ('喇叭', '20 W')], 'zh')
fe = strip([('computer', '450 W'), ('monitor', '30 W'), ('monitor', '30 W'), ('speakers', '20 W')], 'en')
Q.append(sq(1, CO,
    r'圖示一套插在同一個拖板上的電腦設備。這套設備每日同時使用 4 小時。每 kW h 電能的電費為 \$1.4。',
    r'The figure shows a set of computer equipment plugged into the same extension strip. The equipment is used together for 4 hours every day. Electrical energy costs \$1.4 per kW h.',
    [P(1, 1, r'求這套設備的總功率。', r'Find the total power of the equipment.',
       r'$450+30+30+20=%d$ W \quad 1A' % p5c, r'$450+30+30+20=%d$ W \quad 1A' % p5c, '1A'),
     P(2, 2, r'求 30 日內消耗的電能（以 kW h 表示）。', r'Find the electrical energy used in 30 days in kW h.',
       r'$E=%s\times4\times30$ \quad 1M\\$=%s$ kW h \quad 1A' % (sf(p5c / 1000, 2), sf(E5c)), r'$E=%s\times4\times30$ \quad 1M\\$=%s$ kW h \quad 1A' % (sf(p5c / 1000, 2), sf(E5c)), '1M+1A'),
     P(1, 1, r'求 30 日的電費。', r'Find the cost of electricity for 30 days.',
       r'$%s\times1.4=%s$ \quad 1A' % (sf(E5c), M(E5c * 1.4)), r'$%s\times1.4=%s$ \quad 1A' % (sf(E5c), M(E5c * 1.4)), '1A')],
    **figs2(fz, fe)))

# CSQ6 中：待機耗電（表）
d6 = [('電視機', 'television', 1.5), ('機頂盒', 'set-top box', 8.0), ('遊戲機', 'game console', 10.0), ('條形音箱', 'sound bar', 3.5)]
t6 = sum(x[2] for x in d6)
E6c = t6 / 1000 * 18 * 365
fz = ctable(['電器', '待機功率 / W'], [[a, sf(p, 2)] for a, _, p in d6], [2.6, 2.4])
fe = ctable(['Appliance', 'Standby power / W'], [[b, sf(p, 2)] for _, b, p in d6], [2.6, 2.8])
Q.append(sq(2, CO,
    r'客廳的影音器材全部插在同一個拖板上。下表列出它們的待機功率。器材每日有 18 小時處於待機狀態。每 kW h 電能的電費為 \$1.2。',
    r'The audio-visual equipment in a living room is all plugged into the same extension strip. The table shows their standby powers. The equipment is on standby for 18 hours a day. Electrical energy costs \$1.2 per kW h.',
    [P(1, 1, r'求總待機功率。', r'Find the total standby power.',
       r'$1.5+8.0+10.0+3.5=%s$ W \quad 1A' % sf(t6), r'$1.5+8.0+10.0+3.5=%s$ W \quad 1A' % sf(t6), '1A'),
     P(2, 2, r'求一年（365 日）待機消耗的電能（以 kW h 表示）。', r'Find the electrical energy used on standby in one year (365 days) in kW h.',
       r'$E=0.023\times18\times365$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E6c), r'$E=0.023\times18\times365$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E6c), '1M+1A'),
     P(1, 1, r'求一年待機的電費。', r'Find the yearly cost of standby.',
       r'$%s\times1.2=%s$ \quad 1A' % (sf(E6c, 4), M(E6c * 1.2)), r'$%s\times1.2=%s$ \quad 1A' % (sf(E6c, 4), M(E6c * 1.2)), '1A'),
     P(1, 2, r'建議一個簡單方法減少這項開支，並解釋。', r'Suggest a simple way to reduce this cost and explain.',
       r'不用時關掉拖板（或插座）的開關，器材完全斷電，不再消耗待機電能。\quad 1',
       r'Switch off the strip (or the socket) when the equipment is not in use, so that no current flows and no standby energy is used. \quad 1', '1')],
    **figs2(fz, fe)))

# CSQ7 難：電水煲煲水（A3 的 E = mcΔT）
m7, c7, dT7, Pk7, eff7 = 1.5, 4200, 80, 2000, 0.90
Ew7 = m7 * c7 * dT7
Ee7 = Ew7 / eff7
t7 = Ee7 / Pk7
kwh7 = Ee7 / 3.6e6
Q.append(sq(3, CO,
    r'一個 2000 W 的電水煲把 1.5 kg 的水由 20 °C 加熱至 100 °C。水的比熱容為 4200 J kg$^{-1}$ °C$^{-1}$。電水煲消耗的電能中有 90\% 被水吸收。每 kW h 電能的電費為 \$1.2。',
    r'A 2000 W kettle heats 1.5 kg of water from 20 °C to 100 °C. The specific heat capacity of water is 4200 J kg$^{-1}$ °C$^{-1}$. 90\% of the electrical energy used by the kettle is absorbed by the water. Electrical energy costs \$1.2 per kW h.',
    [P(2, 2, r'求水吸收的能量。', r'Find the energy absorbed by the water.',
       r'$E=mc\Delta T=1.5\times4200\times80$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ew7), r'$E=mc\Delta T=1.5\times4200\times80$ \quad 1M\\$=%s$ J \quad 1A' % sci(Ew7), '1M+1A'),
     P(2, 2, r'求電水煲消耗的電能，以及所需時間。', r'Find the electrical energy used by the kettle and the time taken.',
       r'電能 $=\dfrac{%s}{0.90}=%s$ J \quad 1A\\$t=\dfrac{%s}{2000}=%s$ s \quad 1A' % (sci(Ew7), sci(Ee7), sci(Ee7), sf(t7)),
       r'Energy $=\dfrac{%s}{0.90}=%s$ J \quad 1A\\$t=\dfrac{%s}{2000}=%s$ s \quad 1A' % (sci(Ew7), sci(Ee7), sci(Ee7), sf(t7)), '1A+1A'),
     P(2, 2, r'求煲這壺水的電費。', r'Find the cost of electricity for boiling this water.',
       r'$\dfrac{%s}{3.6\times10^{6}}=%s$ kW h \quad 1M\\電費 $=%s\times1.2=%s$ \quad 1A' % (sci(Ee7), sf(kwh7), sf(kwh7), M(kwh7 * 1.2)),
       r'$\dfrac{%s}{3.6\times10^{6}}=%s$ kW h \quad 1M\\Cost $=%s\times1.2=%s$ \quad 1A' % (sci(Ee7), sf(kwh7), sf(kwh7), M(kwh7 * 1.2)), '1M+1A')]))

# CSQ8 中：智能插座讀數
E8, P8 = 1.26, 0.150
t8c = E8 / P8
Q.append(sq(2, CO,
    r'一個 150 W 的魚缸加熱器經智能插座接到市電。加熱器由恆溫器控制，只在需要時通電。智能插座的應用程式顯示加熱器某日消耗了 1.26 kW h 電能。每 kW h 電能的電費為 \$1.3。',
    r'A 150 W aquarium heater is connected to the mains through a smart plug. The heater is controlled by a thermostat and is on only when needed. The smart plug’s app shows that the heater used 1.26 kW h of electrical energy on one day. Electrical energy costs \$1.3 per kW h.',
    [P(1, 1, r'把 1.26 kW h 以焦耳表示。', r'Express 1.26 kW h in joules.',
       r'$1.26\times3.6\times10^{6}=%s$ J \quad 1A' % sci(E8 * 3.6e6), r'$1.26\times3.6\times10^{6}=%s$ J \quad 1A' % sci(E8 * 3.6e6), '1A'),
     P(2, 2, r'求加熱器這日通電的總時間。', r'Find the total time the heater was on during this day.',
       r'$t=\dfrac{E}{P}=\dfrac{1.26}{0.150}$ \quad 1M\\$=%s$ h \quad 1A' % sf(t8c, 2), r'$t=\dfrac{E}{P}=\dfrac{1.26}{0.150}$ \quad 1M\\$=%s$ h \quad 1A' % sf(t8c, 2), '1M+1A'),
     P(1, 1, r'假設每日用電相同，求 30 日的電費。', r'Assuming the same usage every day, find the cost of electricity for 30 days.',
       r'$1.26\times30\times1.3=%s$ \quad 1A' % M(E8 * 30 * 1.3), r'$1.26\times30\times1.3=%s$ \quad 1A' % M(E8 * 30 * 1.3), '1A')]))

# CSQ9 易：家庭用電表
d9 = [('電飯煲', 'rice cooker', 700, 0.5), ('洗衣機', 'washing machine', 500, 1.0), ('LED 燈（合計）', 'LED lamps (total)', 60, 6.0), ('電視機', 'television', 100, 4.0)]
E9 = sum(p / 1000 * h for _, _, p, h in d9)
fz = ctable(['電器', '功率 / W', '每日使用時間 / h'], [[a, str(p), sf(h, 2)] for a, _, p, h in d9], [3.0, 1.8, 3.2])
fe = ctable(['Appliance', 'Power / W', 'Use per day / h'], [[b, str(p), sf(h, 2)] for _, b, p, h in d9], [3.4, 1.8, 3.0])
Q.append(sq(1, CO,
    r'下表列出一個家庭某些電器的功率和每日使用時間。每 kW h 電能的電費為 \$1.3。',
    r'The table shows the power and daily time of use of some appliances in a home. Electrical energy costs \$1.3 per kW h.',
    [P(1, 1, r'求電飯煲每日消耗的電能（以 kW h 表示）。', r'Find the electrical energy used by the rice cooker each day in kW h.',
       r'$0.70\times0.5=0.35$ kW h \quad 1A', r'$0.70\times0.5=0.35$ kW h \quad 1A', '1A'),
     P(2, 2, r'求這四項電器每日共消耗的電能。', r'Find the total electrical energy used by these four items each day.',
       r'$0.35+0.50\times1.0+0.060\times6.0+0.10\times4.0$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E9), r'$0.35+0.50\times1.0+0.060\times6.0+0.10\times4.0$ \quad 1M\\$=%s$ kW h \quad 1A' % sf(E9), '1M+1A'),
     P(1, 1, r'求 30 日的電費。', r'Find the cost of electricity for 30 days.',
       r'$%s\times30\times1.3=%s$ \quad 1A' % (sf(E9), M(E9 * 30 * 1.3)), r'$%s\times30\times1.3=%s$ \quad 1A' % (sf(E9), M(E9 * 30 * 1.3)), '1A')],
    **figs2(fz, fe)))

# CSQ10 難：恆溫器功率–時間圖（圖）
st10c = []
for k in range(4):
    st10c += [(k * 30, k * 30 + 10, 2.0), (k * 30 + 10, k * 30 + 30, 0.0)]
E10c = 2.0 * 40 / 60
g10c = sgraph(st10c, 120, 2.5, 12, 5, r'$t$ / min', r'$P$ / kW', W_=8.4)
Q.append(sq(3, CO,
    r'一部電暖爐裝有恆溫器。圖示它在 2 小時內的功率 $P$ 隨時間 $t$ 的變化。每 kW h 電能的電費為 \$1.3。',
    r'An electric heater has a thermostat. The graph shows how its power $P$ varies with time $t$ over 2 hours. Electrical energy costs \$1.3 per kW h.',
    [P(2, 2, r'求電暖爐在這 2 小時內消耗的電能（以 kW h 表示）。', r'Find the electrical energy used by the heater in these 2 hours in kW h.',
       r'通電時間 $=4\times10=40$ min $=\dfrac{2}{3}$ h \quad 1M\\$E=2.0\times\dfrac{2}{3}=%s$ kW h \quad 1A' % sf(E10c),
       r'Time on $=4\times10=40$ min $=\dfrac{2}{3}$ h \quad 1M\\$E=2.0\times\dfrac{2}{3}=%s$ kW h \quad 1A' % sf(E10c), '1M+1A'),
     P(1, 1, r'求電暖爐在這 2 小時內的平均功率。', r'Find the average power of the heater in these 2 hours.',
       r'$\dfrac{%s}{2}=%s$ kW \quad 1A' % (sf(E10c, 4), sf(E10c / 2)), r'$\dfrac{%s}{2}=%s$ kW \quad 1A' % (sf(E10c, 4), sf(E10c / 2)), '1A'),
     P(1, 2, r'電暖爐每日照這樣運作 2 小時，求 30 日的電費。', r'The heater works like this for 2 hours every day. Find the cost of electricity for 30 days.',
       r'$%s\times30\times1.3=%s$ \quad 1A' % (sf(E10c, 4), M(E10c * 30 * 1.3)), r'$%s\times30\times1.3=%s$ \quad 1A' % (sf(E10c, 4), M(E10c * 30 * 1.3)), '1A'),
     P(1, 2, r'有人用「2.0 kW $\times$ 2 h」估算每日用電。解釋為何這估算偏高。', r'Someone estimates the daily usage as ‘2.0 kW $\times$ 2 h’. Explain why this overestimates it.',
       r'恆溫器令發熱元件只在部分時間（每 30 min 中的 10 min）通電，其餘時間功率為零。\quad 1',
       r'The thermostat switches the heating element on for only part of the time (10 min in every 30 min); the rest of the time the power is zero. \quad 1', '1')],
    fig=g10c))

# ======================================================================
#  sockets — S（13）
# ======================================================================
def s_calc(diff, topic, marks, lines, zh, en, az, ae, **kw):
    Q.append(S(diff, topic, marks, lines, zh, en, az, ae, **kw))


# S1 易
s_calc(1, SK, 2, 3,
    r'一部 400 W 的攪拌機和一部 300 W 的榨汁機插在同一個拖板上同時使用。%s求流過拖板插頭的電流。' % MZ,
    r'A 400 W blender and a 300 W juicer are plugged into the same extension strip and used at the same time. %s Find the current through the plug of the strip.' % ME,
    r'$I=\dfrac{400+300}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(700 / V),
    r'$I=\dfrac{400+300}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(700 / V))

# S2 易
s_calc(1, SK, 2, 3,
    r'一個接 220 V 市電的拖板上的電器同時運作時，流過拖板插頭的電流為 9.0 A。求這些電器的總功率。',
    r'When the appliances on an extension strip connected to the 220 V mains work at the same time, the current through the plug of the strip is 9.0 A. Find the total power of the appliances.',
    r'$P=VI=220\times9.0$ \quad 1M\\$=1980$ W \quad 1A', r'$P=VI=220\times9.0$ \quad 1M\\$=1980$ W \quad 1A')

# S3 易：兩件電器同用，保險絲會否燒斷
I_s3 = (1100 + 1650) / V
s_calc(1, SK, 2, 3,
    r'一個拖板的插頭裝有 13 A 保險絲，拖板接 220 V 市電。一部 1100 W 的電暖爐和一個 1650 W 的電熱水壺插在拖板上同時使用。求流過拖板插頭的電流，並判斷保險絲會否燒斷。',
    r'The plug of an extension strip is fitted with a 13 A fuse and the strip is on the 220 V mains. A 1100 W heater and a 1650 W electric kettle on the strip are used at the same time. Find the current through the plug of the strip and state whether the fuse will blow.',
    r'$I=\dfrac{1100+1650}{220}=%s$ A \quad 1M\\$%s$ A $<13$ A，保險絲不會燒斷 \quad 1A' % (sf(I_s3), sf(I_s3)),
    r'$I=\dfrac{1100+1650}{220}=%s$ A \quad 1M\\$%s$ A $<13$ A, so the fuse does not blow \quad 1A' % (sf(I_s3), sf(I_s3)))

# S4 易
s_calc(1, SK, 3, 3,
    r'一盞 60 W 的燈和一部 1000 W 的電暖爐插在同一個拖板上同時使用。%s求流過燈和電暖爐的電流，以及流過拖板插頭的總電流。' % MZ,
    r'A 60 W lamp and a 1000 W heater are plugged into the same extension strip and used at the same time. %s Find the currents through the lamp and the heater, and the total current through the plug of the strip.' % ME,
    r'燈 $\dfrac{60}{220}=%s$ A \quad 1A\\電暖爐 $\dfrac{1000}{220}=%s$ A \quad 1A\\總電流 $=%s$ A \quad 1A' % (sf(60 / V), sf(1000 / V), sf(1060 / V)),
    r'Lamp $\dfrac{60}{220}=%s$ A \quad 1A\\Heater $\dfrac{1000}{220}=%s$ A \quad 1A\\Total current $=%s$ A \quad 1A' % (sf(60 / V), sf(1000 / V), sf(1060 / V)))

# S5 易
n_s5 = int(3 * V // 40)
s_calc(1, SK, 2, 3,
    r'辦公室用一個裝有 3 A 保險絲的拖板為一些 40 W 的座枱風扇供電，拖板接 220 V 市電。求最多可以同時開動多少部風扇而保險絲不會燒斷。',
    r'An office uses an extension strip fitted with a 3 A fuse to supply some 40 W desk fans. The strip is on the 220 V mains. Find the greatest number of fans that can run at the same time without blowing the fuse.',
    r'$\dfrac{220\times3}{40}=16.5$ \quad 1M\\最多 %d 部 \quad 1A' % n_s5, r'$\dfrac{220\times3}{40}=16.5$ \quad 1M\\At most %d fans \quad 1A' % n_s5)

# S6 易
s_calc(1, SK, 2, 3,
    r'一個電飯煲在「煮飯」時的功率為 750 W，在「保溫」時的功率為 50 W。它插在接 220 V 市電的拖板上。求電飯煲在「煮飯」和「保溫」時的電流。',
    r'A rice cooker has a power of 750 W when ‘cooking’ and 50 W when ‘keeping warm’. It is plugged into an extension strip on the 220 V mains. Find the current through the rice cooker when cooking and when keeping warm.',
    r'煮飯 $\dfrac{750}{220}=%s$ A \quad 1A\\保溫 $\dfrac{50}{220}=%s$ A \quad 1A' % (sf(750 / V), sf(50 / V)),
    r'Cooking $\dfrac{750}{220}=%s$ A \quad 1A\\Keeping warm $\dfrac{50}{220}=%s$ A \quad 1A' % (sf(750 / V), sf(50 / V)))

# S7 中：由兩個發熱元件的電阻求插頭電流
Ra_s7, Rb_s7 = 44, 55
R_s7 = V / Ra_s7 + V / Rb_s7
s_calc(2, SK, 2, 3,
    r'兩部電暖爐插在同一個接 220 V 市電的拖板上同時運作，它們的發熱元件在運作時的電阻分別為 44 $\Omega$ 和 55 $\Omega$。求流過拖板插頭的總電流。',
    r'Two heaters are plugged into the same extension strip on the 220 V mains and work at the same time. The resistances of their heating elements when working are 44 $\Omega$ and 55 $\Omega$. Find the total current through the plug of the strip.',
    r'兩者並聯，各有 220 V：$I_1=\dfrac{220}{44}=%s$ A，$I_2=\dfrac{220}{55}=%s$ A \quad 1M\\總電流 $=%s$ A \quad 1A' % (sf(V / Ra_s7), sf(V / Rb_s7), sf(R_s7)),
    r'They are in parallel with 220 V each: $I_1=\dfrac{220}{44}=%s$ A, $I_2=\dfrac{220}{55}=%s$ A \quad 1M\\Total current $=%s$ A \quad 1A' % (sf(V / Ra_s7), sf(V / Rb_s7), sf(R_s7)))

# S8 中
Rt8 = V ** 2 / (900 + 1800 + 300)
s_calc(2, SK, 2, 3,
    r'一部 900 W 的多士爐、一個 1800 W 的電水煲和一部 300 W 的榨汁機插在同一個拖板上，接 220 V 市電同時運作。求從拖板插頭看進去的總電阻。',
    r'A 900 W toaster, an 1800 W kettle and a 300 W juicer are plugged into the same extension strip and work at the same time on the 220 V mains. Find the total resistance seen from the plug of the strip.',
    r'總功率 $=3000$ W，$R=\dfrac{V^2}{P}=\dfrac{220^2}{3000}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rt8),
    r'Total power $=3000$ W, $R=\dfrac{V^2}{P}=\dfrac{220^2}{3000}$ \quad 1M\\$=%s\ \Omega$ \quad 1A' % sf(Rt8))

# S9 中
t_s9 = 65 + 120 + 30 + 400
s_calc(2, SK, 3, 4,
    r'一個拖板上有手提電腦（65 W）、打印機（120 W）、路由器（30 W）和桌面風扇暖爐（400 W），全部同時使用。%s可供選擇的保險絲有 3 A、5 A 和 13 A。求流過拖板插頭的電流，並選出最適合的保險絲。' % MZ,
    r'An extension strip has a laptop (65 W), a printer (120 W), a router (30 W) and a desk fan heater (400 W), all used at the same time. %s Fuses of 3 A, 5 A and 13 A are available. Find the current through the plug of the strip and choose the most suitable fuse.' % ME,
    r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A\\選 3 A（略大於 %s A）\quad 1' % (t_s9, sf(t_s9 / V), sf(t_s9 / V)),
    r'$I=\dfrac{%d}{220}$ \quad 1M\\$=%s$ A \quad 1A\\Choose 3 A (slightly above %s A) \quad 1' % (t_s9, sf(t_s9 / V), sf(t_s9 / V)))

# S10 中
P_s10 = (11.2 - 6.4) * V
s_calc(2, SK, 2, 3,
    r'一個拖板接 220 V 市電。開動電器 Y 之前，流過拖板插頭的電流為 6.4 A；開動 Y 之後，電流為 11.2 A。求 Y 的功率。',
    r'An extension strip is on the 220 V mains. Before appliance Y is switched on, the current through the plug of the strip is 6.4 A; after Y is switched on, the current is 11.2 A. Find the power of Y.',
    r'$I_Y=11.2-6.4=4.8$ A \quad 1M\\$P=220\times4.8=%s$ W \quad 1A' % sf(P_s10),
    r'$I_Y=11.2-6.4=4.8$ A \quad 1M\\$P=220\times4.8=%s$ W \quad 1A' % sf(P_s10))

# S11 中
s_calc(2, SK, 2, 3,
    r'一個電線捲盤的電線（火線和中線合計）電阻為 0.40 $\Omega$。捲盤上的電器共取用 10 A。求電線的發熱功率。',
    r'The cable of a cable reel (live and neutral wires together) has a resistance of 0.40 $\Omega$. The appliances on the reel draw 10 A in total. Find the heating power in the cable.',
    r'$P=I^2R=10^2\times0.40$ \quad 1M\\$=40$ W \quad 1A', r'$P=I^2R=10^2\times0.40$ \quad 1M\\$=40$ W \quad 1A')

# S12 中
P_s12 = 2000 * (210 / V) ** 2
s_calc(2, SK, 2, 3,
    r'一部「220 V, 2000 W」的電暖爐插在拖板上。某時市電電壓只有 210 V。假設電暖爐的電阻不變，求此時電暖爐的功率。',
    r'A ‘220 V, 2000 W’ heater is plugged into an extension strip. At one time the mains voltage is only 210 V. Assuming the resistance of the heater is unchanged, find its power at this time.',
    r'$R=\dfrac{220^2}{2000}=24.2\ \Omega$ \quad 1M\\$P=\dfrac{210^2}{24.2}=%s$ W \quad 1A' % sf(P_s12),
    r'$R=\dfrac{220^2}{2000}=24.2\ \Omega$ \quad 1M\\$P=\dfrac{210^2}{24.2}=%s$ W \quad 1A' % sf(P_s12))

# S13 難
n_s13 = int((13 * V - 900 - 1100) // 180)
s_calc(3, SK, 3, 4,
    r'一個裝有 13 A 保險絲的拖板接 220 V 市電，拖板上已有一部 900 W 的電熱水壺和一部 1100 W 的微波爐在運作。辦公室想在同一拖板（經多位插座）再同時使用一些 180 W 的手提電腦充電座。求最多可以加多少個充電座而保險絲不會燒斷。',
    r'An extension strip fitted with a 13 A fuse is on the 220 V mains. A 900 W electric kettle and an 1100 W microwave oven on the strip are already working. The office wants to use some 180 W laptop docks on the same strip (through multi-way adaptors) at the same time. Find the greatest number of docks that can be added without blowing the fuse.',
    r'最大總功率 $=220\times13=2860$ W \quad 1M\\可用功率 $=2860-900-1100=860$ W，$\dfrac{860}{180}=%s$ \quad 1M\\最多 %d 個 \quad 1A' % (sf(860 / 180), n_s13),
    r'Greatest total power $=220\times13=2860$ W \quad 1M\\Power available $=2860-900-1100=860$ W, $\dfrac{860}{180}=%s$ \quad 1M\\At most %d docks \quad 1A' % (sf(860 / 180), n_s13))

# ======================================================================
#  cost — S（7）
# ======================================================================
# CS1 易
s_calc(1, CO, 2, 3,
    r'一部 1500 W 的風筒使用了 40 分鐘。求它消耗的電能（以 kW h 表示）。',
    r'A 1500 W hair dryer is used for 40 minutes. Find the electrical energy it uses in kW h.',
    r'$E=Pt=1.5\times\dfrac{40}{60}$ \quad 1M\\$=1.0$ kW h \quad 1A', r'$E=Pt=1.5\times\dfrac{40}{60}$ \quad 1M\\$=1.0$ kW h \quad 1A')

# CS2 易
s_calc(1, CO, 2, 2,
    r'把 $5.4\times10^{6}$ J 的電能以 kW h 表示。',
    r'Express $5.4\times10^{6}$ J of electrical energy in kW h.',
    r'$\dfrac{5.4\times10^{6}}{3.6\times10^{6}}$ \quad 1M\\$=1.5$ kW h \quad 1A', r'$\dfrac{5.4\times10^{6}}{3.6\times10^{6}}$ \quad 1M\\$=1.5$ kW h \quad 1A')

# CS3 易
s_calc(1, CO, 2, 3,
    r'一個拖板上的電器總功率為 1.8 kW，同時使用了 3 小時。每 kW h 電能的電費為 \$1.3。求所需電費。',
    r'The appliances on an extension strip have a total power of 1.8 kW and are used together for 3 hours. Electrical energy costs \$1.3 per kW h. Find the cost of electricity.',
    r'$E=1.8\times3=5.4$ kW h \quad 1M\\電費 $=5.4\times1.3=%s$ \quad 1A' % M(5.4 * 1.3),
    r'$E=1.8\times3=5.4$ kW h \quad 1M\\Cost $=5.4\times1.3=%s$ \quad 1A' % M(5.4 * 1.3))

# CS4 易：千瓦小時計（圖）
ra4, rb4 = '018437', '019652'
E_cs4 = (int(rb4) - int(ra4)) / 10
s_calc(1, CO, 2, 3,
    r'圖示一間小店的千瓦小時計在某星期開始和結束時的讀數，最後一位（灰底）代表十分之一 kW h。每 kW h 電能的電費為 \$1.4。求這星期的電費。',
    r'The figure shows the readings of the kilowatt-hour meter of a small shop at the start and end of a week. The last digit (shaded) represents tenths of a kW h. Electrical energy costs \$1.4 per kW h. Find the cost of electricity for this week.',
    r'$1965.2-1843.7=%s$ kW h \quad 1M\\電費 $=%s\times1.4=%s$ \quad 1A' % (sf(E_cs4, 4), sf(E_cs4, 4), M(E_cs4 * 1.4)),
    r'$1965.2-1843.7=%s$ kW h \quad 1M\\Cost $=%s\times1.4=%s$ \quad 1A' % (sf(E_cs4, 4), sf(E_cs4, 4), M(E_cs4 * 1.4)),
    **figs2(meter([ra4, rb4], ['星期一', '下星期一']), meter([ra4, rb4], ['Monday', 'next Monday'])))

# CS5 中
t_cs5 = 15.6 / 1.2 / 2.6
s_calc(2, CO, 2, 3,
    r'一部 2.6 kW 的冷氣機連續運作一段時間，電費為 \$15.6。每 kW h 電能的電費為 \$1.2。求冷氣機運作了多少小時。',
    r'A 2.6 kW air conditioner works continuously for some time and the cost of electricity is \$15.6. Electrical energy costs \$1.2 per kW h. Find how many hours the air conditioner works.',
    r'$E=\dfrac{15.6}{1.2}=13$ kW h \quad 1M\\$t=\dfrac{13}{2.6}=%s$ h \quad 1A' % sf(t_cs5, 2),
    r'$E=\dfrac{15.6}{1.2}=13$ kW h \quad 1M\\$t=\dfrac{13}{2.6}=%s$ h \quad 1A' % sf(t_cs5, 2))

# CS6 中
E_cs6 = V * 8.0 * 5 / 1000
s_calc(2, CO, 3, 4,
    r'一個接 220 V 市電的拖板上的電器共取用 8.0 A，持續 5 小時。每 kW h 電能的電費為 \$1.3。求這段時間的電費。',
    r'The appliances on an extension strip connected to the 220 V mains draw 8.0 A in total for 5 hours. Electrical energy costs \$1.3 per kW h. Find the cost of electricity for this time.',
    r'$P=220\times8.0=1760$ W $=1.76$ kW \quad 1M\\$E=1.76\times5=%s$ kW h \quad 1M\\電費 $=%s\times1.3=%s$ \quad 1A' % (sf(E_cs6), sf(E_cs6), M(E_cs6 * 1.3)),
    r'$P=220\times8.0=1760$ W $=1.76$ kW \quad 1M\\$E=1.76\times5=%s$ kW h \quad 1M\\Cost $=%s\times1.3=%s$ \quad 1A' % (sf(E_cs6), sf(E_cs6), M(E_cs6 * 1.3)))

# CS7 難：定時開關的回本日數
P_cs7, h_cs7, tar_cs7, cost_cs7 = 0.25, 6, 1.5, 360
sav_day_cs7 = P_cs7 * h_cs7 * tar_cs7
sav_cs7 = cost_cs7 / sav_day_cs7
s_calc(3, CO, 3, 4,
    r'一間文具店門外的燈箱功率為 250 W，以往在關門後仍整晚亮着。店主安裝一個售價 \$360 的定時開關，令燈箱每晚少亮 6 小時。每 kW h 電能的電費為 \$1.5。求最少要多少日，節省的電費才足以抵銷定時開關的售價。',
    r'The light box outside a stationery shop has a power of 250 W and used to stay on all night after closing. The owner installs a timer switch costing \$360 so that the light box is on for 6 hours less each night. Electrical energy costs \$1.5 per kW h. Find the least number of days needed for the saving on electricity to cover the price of the timer switch.',
    r'每日節省電能 $=0.25\times6=1.5$ kW h \quad 1M\\每日節省電費 $=1.5\times1.5=%s$ \quad 1M\\日數 $=\dfrac{360}{%s}=%d$ 日 \quad 1A' % (M(sav_day_cs7), dp(sav_day_cs7), round(sav_cs7)),
    r'Energy saved per day $=0.25\times6=1.5$ kW h \quad 1M\\Saving per day $=1.5\times1.5=%s$ \quad 1M\\Number of days $=\dfrac{360}{%s}=%d$ days \quad 1A' % (M(sav_day_cs7), dp(sav_day_cs7), round(sav_cs7)))

# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('sockets', 'MC'): 33, ('sockets', 'SQ'): 20, ('sockets', 'S'): 13,
                           ('cost', 'MC'): 17, ('cost', 'SQ'): 10, ('cost', 'S'): 7}), cnt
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
                assert q['opts_en'][idx] == q['_chk_en'], (i, q['opts_en'][idx])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert abs(It1 - 10.0) < 1e-9 and n10 == 4 and n15 == 27 and n17 == 11 and abs(n24 - 6.0) < 1e-9 and n26 == 9
    assert abs(P18 - 1250) < 1e-9 and abs(P20 - 1100) < 1e-9 and abs(R31 - 40.0) < 1e-9
    assert n8a == 12 and n8b == 2 and n9 == 55 and n11 == 2 and n_s5 == 16 and n_s13 == 4
    assert abs(E10 - 6.5) < 1e-9 and abs(c12 - 480.5) < 1e-9 and abs(b4a - 814) < 1e-9 and abs(b4b - 640) < 1e-9
    assert abs(E5 - 380.5) < 1e-9 and abs(t8 - 4.0) < 1e-9 and abs(sav_cs7 - 160) < 1e-9 and abs(P_c3 - 1.2) < 1e-9 and abs(I_s3 - 12.5) < 1e-9 and abs(R_s7 - 9.0) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
