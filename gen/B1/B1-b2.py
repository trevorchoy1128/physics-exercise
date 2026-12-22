# B1 新題（批次 B1-b2）：速率與速度（平均速率、平均速度、單位換算、多段行程）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math

TOPICS = {'speed': {'zh': '速率與速度', 'en': 'Speed and velocity'}}
T = 'speed'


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
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


MS = r'm s$^{-1}$'
KH = r'km h$^{-1}$'
MSm = r'\text{ m s}^{-1}'
KHm = r'\text{ km h}^{-1}'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'


def arrow_mid(x1, y1, x2, y2, opt='thick'):
    """直線，箭咀在中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15))


def road(pts, dims=(), trips=(), north=None, east=None, width=None):
    """直路：pts=[(x, 標籤)]；dims=[(x1,x2,文字)] 畫在路下；trips=[(x1,x2,層,文字)] 在路上方畫行程箭咀（箭咀在中間）。
    east=文字 → 右邊加「東」方向箭咀。"""
    xs = [p[0] for p in pts]
    x0, x1 = min(xs) - 0.6, max(xs) + 0.6
    b = PIC + r'\draw[line width=1pt] (%.2f,0) -- (%.2f,0);' % (x0, x1)
    for x, lab in pts:
        b += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,0.02) {%s};' % (x, x, lab)
    for x1_, x2_, lab in dims:
        b += dimh(x1_, x2_, -0.55, lab)
    for a1, a2, lev, lab in trips:
        y = 0.75 + 0.55 * lev
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (a1, y - 0.12, a1, y + 0.12)
        b += arrow_mid(a1, y, a2, y, 'semithick')
        if lab:
            b += r'\node[above,inner sep=4pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((a1 + a2) / 2, y, lab)
    if east:
        b += r'\draw[%s] (%.2f,-1.35) -- ++(0.8,0) node[right] {%s};' % (AR, x1 - 0.9, east)
    return b + END


def grid(nx, ny, path, labels, unit, s=0.7):
    """正方形方格，path=[(i,j)...] 粗線箭咀在每段中間；labels={(i,j):(文字,方位)}；unit 文字放下方。右上角畫 N 箭咀。"""
    b = PIC + r'\draw[gray!55,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, nx * s, ny * s)
    for (i1, j1), (i2, j2) in zip(path[:-1], path[1:]):
        b += arrow_mid(i1 * s, j1 * s, i2 * s, j2 * s, 'very thick')
    for (i, j), (lab, pos) in labels.items():
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2.5pt,fill=white] at (%.3f,%.3f) {%s};' % (i * s, j * s, pos, i * s, j * s, lab)
    b += r'\draw[%s,thick] (%.2f,%.2f) -- ++(0,0.8) node[above] {N};' % (AR, nx * s + 0.55, ny * s - 0.9)
    if unit:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.12) {%s};' % (nx * s / 2, unit)
    return b + END


def track(r, a0, a1, lab0, lab1=None, rlab=None, ccw=True, extra=None, arc=True):
    """圓形跑道（俯視），由角度 a0 走到 a1（度），弧上畫箭咀。rlab 標半徑。"""
    R = 1.6
    b = PIC + r'\draw[line width=0.9pt] (0,0) circle (%.2f); \fill (0,0) circle (1.3pt); \node[below left,inner sep=1pt] at (0,0) {O};' % R
    if arc:
        b += r'\draw[very thick] ([shift=(%d:%.2f)]0,0) arc (%d:%d:%.2f);' % (a0, R + 0.25, a0, a1, R + 0.25)
        am = (a0 + a1) / 2
        d = 1 if a1 > a0 else -1
        b += r'\draw[very thick,%s] ([shift=(%.1f:%.2f)]0,0) arc (%.1f:%.1f:%.2f);' % (AR, am - 4 * d, R + 0.25, am - 4 * d, am + 2 * d, R + 0.25)
    def pt(a, lab):
        x, y = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
        lx, ly = (R - 0.4) * math.cos(math.radians(a)), (R - 0.4) * math.sin(math.radians(a))
        return r'\fill (%.3f,%.3f) circle (1.9pt); \node at (%.3f,%.3f) {%s};' % (x, y, lx, ly, lab)
    b += pt(a0, lab0)
    if lab1:
        b += pt(a1, lab1)
    if rlab:
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f) node[midway,above,sloped,inner sep=1pt,font=\footnotesize] {%s};' % (R * math.cos(math.radians(rlab[1])), R * math.sin(math.radians(rlab[1])), rlab[0])
    if extra:
        b += extra
    return b + END



def poly(path, labels, sides, outline=None, north=True):
    """路線圖：path=[(x,y)] 粗線（箭咀在每段中間）；labels={(x,y):(文字,方位)}；sides=[(x,y,文字,方位)]；outline=[(x,y)] 虛線外框。"""
    b = PIC
    if outline:
        b += r'\draw[gray,dashed] ' + ' -- '.join('(%.3f,%.3f)' % p for p in outline) + ' -- cycle;'
    for (x1, y1), (x2, y2) in zip(path[:-1], path[1:]):
        b += arrow_mid(x1, y1, x2, y2, 'very thick')
    for (x, y), (lab, pos) in labels.items():
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    for x, y, lab, pos in sides:
        b += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    if north:
        xs = [p[0] for p in (outline or path)]; ys = [p[1] for p in (outline or path)]
        b += r'\draw[%s,thick] (%.2f,%.2f) -- ++(0,0.8) node[above] {N};' % (AR, max(xs) + 0.8, max(ys) - 0.8)
    return b + END


def lift(L, floors, h=4.2):
    """大廈側視：floors=[(高度比例 0–1, 標籤, 高度文字)]。"""
    t = {'zh': ('地面', '升降機槽'), 'en': ('ground', 'lift shaft')}[L]
    b = PIC + r'\draw[line width=1pt] (-1.2,0) -- (2.6,0); \node[below right,font=\footnotesize] at (1.0,0) {%s};' % t[0]
    b += r'\draw (0,0) rectangle (1.2,%.2f);' % h
    b += ''.join(r'\draw[gray] (%.2f,-0.22) -- (%.2f,0);' % (x / 10 - 1.2, x / 10 - 1.0) for x in range(0, 37, 3))
    b += r'\node[rotate=90,font=\footnotesize,gray] at (0.6,%.2f) {%s};' % (h * 0.5, t[1])
    for f, lab, ht in floors:
        y = f * h
        b += r'\draw[gray] (1.2,%.2f) -- (1.9,%.2f); \node[right,font=\footnotesize] at (1.9,%.2f) {%s};' % (y, y, y, lab)
        if ht:
            b += (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,left,font=\footnotesize] {%s};'
                  % (-0.4 - 0.5 * floors.index((f, lab, ht)), -0.4 - 0.5 * floors.index((f, lab, ht)), y, ht))
            b += r'\draw[gray,densely dotted] (%.2f,%.2f) -- (0,%.2f);' % (-0.55 - 0.5 * floors.index((f, lab, ht)), y, y)
    return b + END


def tunnel(L):
    t = {'zh': ('隧道', '火車', '行駛方向'), 'en': ('tunnel', 'train', 'direction of motion')}[L]
    b = PIC + r'\draw[line width=1pt] (-3.2,0) -- (8.9,0);'
    b += r'\fill[gray!25] (2.2,0) rectangle (8.2,1.1); \draw (2.2,0) -- (2.2,1.1) -- (8.2,1.1) -- (8.2,0);'
    b += r'\node at (5.2,0.7) {%s};' % t[0]
    b += r'\draw[thick,fill=white] (-2.6,0.08) rectangle (0.6,0.6); \node[font=\footnotesize] at (-1.0,0.34) {%s};' % t[1]
    b += r'\draw[%s,thick] (-2.6,1.0) -- (-1.8,1.0) node[right,font=\footnotesize] {%s};' % (AR, t[2])
    b += dimh(-2.6, 0.6, -0.55, '200 m') + dimh(2.2, 8.2, -0.55, '1.0 km')
    return b + END


def tab(rows, colfmt=None):
    n = len(rows[0])
    cf = colfmt or '|' + 'c|' * n
    body = r' \\ \hline '.join(' & '.join(r) for r in rows)
    return r'\begin{tabular}{%s}\hline %s \\ \hline\end{tabular}' % (cf, body)


def tabs(rz, re_):
    return {'fig_zh': tab(rz), 'fig_en': tab(re_)}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- helper ----------------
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


def u(v, unit):
    return '%s %s' % (v, unit)


def pair(a, b, unit):
    """平均速率、平均速度 選項 (中, 英)。"""
    return ('%s %s，%s %s' % (a, unit, b, unit), '%s %s, %s %s' % (a, unit, b, unit))


Q = []

# =====================================================================
# MC
# =====================================================================
# MC1 易：72 km/h → m/s
v = 72 / 3.6
Q.append(mc(1,
    r'一輛巴士以 72 %s 的速率行駛。這速率相等於' % KH,
    r'A bus travels at a speed of 72 %s. This speed is equal to' % KH,
    u(g(v), MS), [u(sf(72 * 3.6, 3), MS), u(g(72 / 60), MS), u(g(72000 / 60), MS)], 'B',
    r'$72\text{ km h}^{-1}=\dfrac{72\times1000\text{ m}}{3600\text{ s}}=%s%s$。A：誤乘 3.6；C：只除以 60；D：把 km 換成 m 後只除以 60（每分鐘的米數）。' % (g(v), MSm),
    r'$72\text{ km h}^{-1}=\dfrac{72\times1000\text{ m}}{3600\text{ s}}=%s%s$. A: multiplied by 3.6 by mistake; C: divided by 60 only; D: metres per minute, not per second.' % (g(v), MSm)))

# MC2 易：15 m/s → km/h
v = 15 * 3.6
Q.append(mc(1,
    r'一隻海豚以 15 %s 的速率游泳。以 %s 表示，這速率是多少？' % (MS, KH),
    r'A dolphin swims at a speed of 15 %s. What is this speed in %s?' % (MS, KH),
    u(g(v), KH), [u(sf(15 / 3.6, 3), KH), u(g(15 * 60 / 1000), KH), u(g(15 * 60), KH)], 'C',
    r'$15\text{ m s}^{-1}=15\times3.6=%s%s$。A：誤除以 3.6；B：只乘 60 再換成 km（每分鐘的千米數）；D：只乘 60。' % (g(v), KHm),
    r'$15\text{ m s}^{-1}=15\times3.6=%s%s$. A: divided by 3.6 by mistake; B: km per minute; D: multiplied by 60 only.' % (g(v), KHm)))

# MC3 易：1500 m 用 4 min 10 s
t = 4 * 60 + 10
Q.append(mc(1,
    r'一名學生用 4 分 10 秒跑完 1500 m。他的平均速率是多少？',
    r'A student runs 1500 m in 4 min 10 s. What is his average speed?',
    u(sf(1500 / t, 3), MS), [u(sf(1500 / 410, 3), MS), u(sf(1500 / 4.1 / 60, 3), MS), u(sf(1500 / 240, 3), MS)], 'D',
    r'$t=4\times60+10=%d$ s，平均速率 $=\dfrac{1500}{%d}=%s%s$。A：把 4 分 10 秒當作 410 s；B：把 4 分 10 秒當作 4.1 分鐘；C：漏了 10 s。' % (t, t, sf(1500 / t, 3), MSm),
    r'$t=4\times60+10=%d$ s, average speed $=\dfrac{1500}{%d}=%s%s$. A: 4 min 10 s taken as 410 s; B: taken as 4.1 min; C: the 10 s is ignored.' % (t, t, sf(1500 / t, 3), MSm)))

# MC4 易：判斷題
Q.append(mc(1,
    r'一個物體沿直線運動，而且運動方向沒有改變。下列哪些陳述必定正確？\\(1) 物體走過的距離等於其位移的大小。\\(2) 物體的平均速率等於其平均速度的大小。\\(3) 物體的速率保持不變。',
    r'An object moves along a straight line without changing its direction of motion. Which of the following statements must be correct?\\(1) The distance travelled equals the magnitude of its displacement.\\(2) Its average speed equals the magnitude of its average velocity.\\(3) Its speed remains unchanged.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'沒有轉向，距離 = 位移的大小，所以平均速率 = 平均速度的大小，(1)、(2) 正確。物體可以加快或減慢而不轉向，速率不一定不變，(3) 錯。',
    r'With no change of direction, distance = magnitude of displacement, so average speed = magnitude of average velocity: (1) and (2) are correct. The object may speed up or slow down without turning, so (3) is not necessarily true.'))

# MC5 易：升降機上落
Q.append(mc(1,
    r'一部升降機用 20 s 由地面上升 40 m，停留 10 s 後，再用 20 s 下降 40 m 返回地面。在這 50 s 內，升降機的平均速率和平均速度的大小分別是',
    r'A lift rises 40 m from the ground in 20 s, stops for 10 s, and then descends 40 m back to the ground in 20 s. In these 50 s, the average speed and the magnitude of the average velocity of the lift are respectively',
    pair('1.6', '0', MS), [pair('2.0', '0', MS), pair('1.6', '1.6', MS), pair('0', '1.6', MS)], 'A',
    r'距離 $=40+40=80$ m，位移 $=0$。平均速率 $=\dfrac{80}{50}=1.6%s$，平均速度 $=0$。A 以外：B 漏了停留的 10 s；C 把距離當位移；D 把兩者倒轉。' % MSm,
    r'Distance $=40+40=80$ m and displacement $=0$. Average speed $=\dfrac{80}{50}=1.6%s$; average velocity $=0$. B ignores the 10 s stop; C treats distance as displacement; D swaps the two.' % MSm))
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('A 以外：', '')

# MC6 中：90 km/h 行 15 km 需時
tm = 15 / 90 * 60
Q.append(mc(2,
    r'一列火車以 90 %s 的平均速率行駛了 15 km。所需時間是多少？' % KH,
    r'A train travels 15 km at an average speed of 90 %s. How long does it take?' % KH,
    '%s 分鐘' % g(tm), ['6.0 分鐘', '16.7 分鐘', '0.17 分鐘'], 'C',
    r'$t=\dfrac{15}{90}=0.1\dot{6}$ h $=0.1\dot{6}\times60=%s$ 分鐘。A：把 90 除以 15；B：把 0.167 h 誤讀成 16.7 分鐘；D：沒有把小時換成分鐘。' % g(tm),
    r'$t=\dfrac{15}{90}=0.1\dot{6}$ h $=0.1\dot{6}\times60=%s$ min. A: 90 divided by 15; B: 0.167 h misread as 16.7 min; D: hours not converted to minutes.' % g(tm)))
Q[-1]['opts_zh'] = ['%s 分鐘' % x for x in ('6.0', '16.7', '10', '0.17')]
Q[-1]['opts_en'] = ['%s min' % x for x in ('6.0', '16.7', '10', '0.17')]
Q[-1].pop('opts')
CHECK[-1] = (Q[-1]['opts_zh'], '10 分鐘', 'C')

# MC7 易：單車 5.0 m/s 3.0 min
d = 5.0 * 180
Q.append(mc(1,
    r'一名單車手以 5.0 %s 的平均速率踏單車 3.0 分鐘。他走過的距離是多少？' % MS,
    r'A cyclist rides at an average speed of 5.0 %s for 3.0 minutes. What distance does he travel?' % MS,
    u(g(d), 'm'), ['15 m', '54 m', '9000 m'], 'B',
    r'$d=vt=5.0\times(3.0\times60)=%s$ m。A：沒有把分鐘換成秒；C：誤把 5.0 %s 乘 3.6 當作 km 再乘 3；D：多乘了 10。' % (g(d), MS),
    r'$d=vt=5.0\times(3.0\times60)=%s$ m. A: minutes not converted to seconds; C: 5.0 multiplied by 3.6 and then by 3; D: a factor of 10 too large.' % g(d)))
# 修正選項次序：正確答案放 B
Q[-1]['opts'] = ['15 m', '900 m', '54 m', '9000 m']
CHECK[-1] = (Q[-1]['opts'], '900 m', 'B')
Q[-1]['why_zh'] = r'$d=vt=5.0\times(3.0\times60)=900$ m。A：沒有把分鐘換成秒；C：誤把 5.0 乘 3.6 再乘 3；D：多乘了 10。'
Q[-1]['why_en'] = r'$d=vt=5.0\times(3.0\times60)=900$ m. A: minutes not converted to seconds; C: 5.0 multiplied by 3.6 and then by 3; D: a factor of 10 too large.'

# MC8 易：蝸牛
d = 1.2e-3 * 3600
Q.append(mc(1,
    r'一隻蝸牛以 1.2 mm s$^{-1}$ 的平均速率爬行。牠在 1 小時內爬行的距離是多少？',
    r'A snail crawls at an average speed of 1.2 mm s$^{-1}$. How far does it crawl in 1 hour?',
    u(sf(d, 3), 'm'), ['0.0720 m', '0.333 m', '4320 m'], 'A',
    r'$d=(1.2\times10^{-3})\times3600=%s$ m。B：只乘 60（1 分鐘的距離）；C：誤除以 3.6；D：沒有把 mm 換成 m。' % sf(d, 3),
    r'$d=(1.2\times10^{-3})\times3600=%s$ m. B: multiplied by 60 only (distance in 1 minute); C: divided by 3.6; D: mm not converted to m.' % sf(d, 3)))

# MC9 易：比較速率
Q.append(mc(1,
    r'下列哪一個速率最大？',
    r'Which of the following speeds is the greatest?',
    r'1.6 km min$^{-1}$', [r'25 %s' % MS, r'80 %s' % KH, r'1500 m min$^{-1}$'], 'D',
    r'全部換成 %s：25；$80\div3.6=22.2$；$1500\div60=25$；$1.6\times1000\div60=26.7$。所以 1.6 km min$^{-1}$ 最大。' % MS,
    r'In %s: 25; $80\div3.6=22.2$; $1500\div60=25$; $1.6\times1000\div60=26.7$. So 1.6 km min$^{-1}$ is the greatest.' % MS))
Q[-1]['opts'] = [r'25 %s' % MS, r'80 %s' % KH, r'1500 m min$^{-1}$', r'1.6 km min$^{-1}$']
CHECK[-1] = (Q[-1]['opts'], r'1.6 km min$^{-1}$', 'D')

# MC10 易：小狗東西
dist, disp, t = 400 + 100, 400 - 100, (5 + 2) * 60
Q.append(mc(1,
    r'一隻小狗用 5 分鐘向東走 400 m，再用 2 分鐘向西走 100 m。小狗在這 7 分鐘內的平均速度是多少？',
    r'A dog walks 400 m east in 5 minutes and then 100 m west in 2 minutes. What is its average velocity in these 7 minutes?',
    ('%s %s 向東' % (sf(disp / t, 3), MS), '%s %s east' % (sf(disp / t, 3), MS)),
    [('%s %s 向東' % (sf(dist / t, 3), MS), '%s %s east' % (sf(dist / t, 3), MS)),
     ('%s %s 向西' % (sf(disp / t, 3), MS), '%s %s west' % (sf(disp / t, 3), MS)),
     ('%s %s 向東' % (sf(disp / 7, 3), MS), '%s %s east' % (sf(disp / 7, 3), MS))], 'A',
    r'位移 $=400-100=300$ m 向東，$t=7\times60=420$ s，平均速度 $=\dfrac{300}{420}=%s%s$ 向東。B：用了距離 500 m（平均速率）；C：方向錯；D：時間沒有換成秒。' % (sf(disp / t, 3), MSm),
    r'Displacement $=400-100=300$ m east, $t=7\times60=420$ s, average velocity $=\dfrac{300}{420}=%s%s$ east. B: distance 500 m used (average speed); C: wrong direction; D: time not converted to seconds.' % (sf(disp / t, 3), MSm)))

# MC11 易：泳池來回
d, t = 100, 64.0
Q.append(mc(1,
    r'一名泳手在 50 m 長的泳池由一端游到另一端，然後立即游回起點，共用了 64.0 s。他的平均速率和平均速度的大小分別是',
    r'A swimmer swims from one end of a 50 m pool to the other end and immediately swims back to the start, taking 64.0 s in total. His average speed and the magnitude of his average velocity are respectively',
    pair(sf(d / t, 3), '0', MS), [pair(sf(50 / t, 3), '0', MS), pair(sf(d / t, 3), sf(d / t, 3), MS), pair('0', sf(d / t, 3), MS)], 'C',
    r'距離 $=100$ m，位移 $=0$（回到起點）。平均速率 $=\dfrac{100}{64.0}=%s%s$，平均速度 $=0$。A：只用了單程 50 m；B：誤以為平均速度等於平均速率；D：倒轉。' % (sf(d / t, 3), MSm),
    r'Distance $=100$ m, displacement $=0$ (back to start). Average speed $=\dfrac{100}{64.0}=%s%s$, average velocity $=0$. A: one length 50 m only; B: velocity wrongly taken equal to speed; D: swapped.' % (sf(d / t, 3), MSm)))
# 正確答案移到 C
oz, oe = Q[-1]['opts_zh'], Q[-1]['opts_en']
assert Q[-1]['answer'] == 'C'

# MC12 易：小巴 18 km 24 分鐘
v = 18 / (24 / 60)
Q.append(mc(1,
    r'一輛小巴用 24 分鐘行駛了 18 km。小巴的平均速率是多少？',
    r'A minibus travels 18 km in 24 minutes. What is its average speed?',
    u(g(v), KH), [u(g(18 / 24), KH), u(g(18 / 2.4), KH), u(g(18 * 24), KH)], 'B',
    r'$t=\dfrac{24}{60}=0.4$ h，平均速率 $=\dfrac{18}{0.4}=%s%s$。A：沒有把分鐘換成小時（其實是 km min$^{-1}$）；C：把 24 分鐘當作 2.4 h；D：誤把距離乘時間。' % (g(v), KHm),
    r'$t=\dfrac{24}{60}=0.4$ h, average speed $=\dfrac{18}{0.4}=%s%s$. A: minutes not converted (this is km min$^{-1}$); C: 24 min taken as 2.4 h; D: distance multiplied by time.' % (g(v), KHm)))
Q[-1]['opts'] = [u(g(18 / 24), KH), u(g(v), KH), u(g(18 / 2.4), KH), u(g(18 * 24), KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(v), KH), 'B')

# MC13 易：直路圖 A B C
dAB, dBC = 1.8, 1.2
t = 15
v = (dAB + dBC) / (t / 60)
Q.append(mc(1,
    r'下圖顯示一條直路上的三個地點 A、B 和 C。一名學生由 A 經 B 跑到 C，共用了 15 分鐘。他的平均速率是多少？',
    r'The figure shows three places A, B and C on a straight road. A student runs from A through B to C, taking 15 minutes in total. What is his average speed?',
    u(g(v), KH), [u(g((dAB + dBC) / 15), KH), u(g(dAB / 0.25), KH), u(g((dAB + dBC) / 1.5), KH)], 'C',
    r'距離 $=1.8+1.2=3.0$ km，$t=15$ 分鐘 $=0.25$ h，平均速率 $=\dfrac{3.0}{0.25}=%s%s$。A：時間沒有換成小時；B：只用了 AB 段；D：把 15 分鐘當作 1.5 h。' % (g(v), KHm),
    r'Distance $=1.8+1.2=3.0$ km, $t=15$ min $=0.25$ h, average speed $=\dfrac{3.0}{0.25}=%s%s$. A: time not converted to hours; B: AB only; D: 15 min taken as 1.5 h.' % (g(v), KHm),
    fig=road([(0, 'A'), (4.2, 'B'), (7.0, 'C')], dims=[(0, 4.2, '1.8 km'), (4.2, 7.0, '1.2 km')])))
Q[-1]['opts'] = [u(sf((dAB + dBC) / 15, 2), KH), u(sf(dAB / 0.25, 2), KH), u(g(v), KH), u(sf((dAB + dBC) / 1.5, 2), KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(v), KH), 'C')

# MC14 易：扶手電梯 km/h
v = 30 / 40
Q.append(mc(1,
    r'一條扶手電梯用 40 s 把乘客沿電梯運送 30 m。以 %s 表示，扶手電梯的速率是多少？' % KH,
    r'An escalator carries a passenger 30 m along the escalator in 40 s. What is the speed of the escalator in %s?' % KH,
    u(sf(v * 3.6, 2), KH), [u(sf(v / 3.6, 2), KH), u(g(v * 60), KH), u(sf(40 / 30, 3), KH)], 'D',
    r'$v=\dfrac{30}{40}=0.75%s=0.75\times3.6=%s%s$。A：誤除以 3.6；B：只乘 60；C：把時間除以距離。' % (MSm, sf(v * 3.6, 2), KHm),
    r'$v=\dfrac{30}{40}=0.75%s=0.75\times3.6=%s%s$. A: divided by 3.6; B: multiplied by 60 only; C: time divided by distance.' % (MSm, sf(v * 3.6, 2), KHm)))
Q[-1]['opts'] = [u(sf(v / 3.6, 2), KH), u(g(v * 60), KH), u(sf(40 / 30, 3), KH), u(sf(v * 3.6, 2), KH)]
CHECK[-1] = (Q[-1]['opts'], u(sf(v * 3.6, 2), KH), 'D')

# MC15 易：回到起點判斷
Q.append(mc(1,
    r'一輛玩具車沿一條直軌道來回運動，最後停在出發點。下列哪些陳述必定正確？\\(1) 玩具車在整段運動的平均速度為零。\\(2) 玩具車在整段運動的平均速率為零。\\(3) 玩具車走過的距離等於它離出發點最遠距離的兩倍。',
    r'A toy car moves to and fro along a straight track and finally stops at its starting point. Which of the following statements must be correct?\\(1) Its average velocity for the whole motion is zero.\\(2) Its average speed for the whole motion is zero.\\(3) The distance it travelled equals twice its greatest distance from the starting point.',
    st('1'), [st('2'), st('13'), st('123')], 'A',
    r'回到起點，位移為零，所以平均速度為零，(1) 正確。玩具車走過的距離不為零，平均速率不為零，(2) 錯。若玩具車來回多於一次，距離會大於最遠距離的兩倍，所以 (3) 不一定正確。',
    r'It returns to the start, so the displacement and hence the average velocity are zero: (1) is correct. The distance travelled is not zero, so the average speed is not zero: (2) is wrong. If the car goes to and fro more than once, the distance exceeds twice the greatest distance, so (3) is not necessarily true.'))

# MC16 易：獵豹
v = 108 / 3.6
Q.append(mc(1,
    r'一隻獵豹以 108 %s 的速率奔跑。牠跑 150 m 需時多少？' % KH,
    r'A cheetah runs at a speed of 108 %s. How long does it take to run 150 m?' % KH,
    u(sf(150 / v, 2), 's'), [u(sf(150 / 108, 2), 's'), u(sf(v / 150, 2), 's'), u(g(150 * 3.6), 's')], 'B',
    r'$108\text{ km h}^{-1}=\dfrac{108}{3.6}=%s%s$，$t=\dfrac{150}{%s}=%s$ s。A：沒有換單位；C：把速率除以距離；D：誤把距離乘 3.6。' % (g(v), MSm, g(v), sf(150 / v, 2)),
    r'$108\text{ km h}^{-1}=\dfrac{108}{3.6}=%s%s$, $t=\dfrac{150}{%s}=%s$ s. A: units not converted; C: speed divided by distance; D: distance multiplied by 3.6.' % (g(v), MSm, g(v), sf(150 / v, 2))))
Q[-1]['opts'] = [u(sf(150 / 108, 2), 's'), u(sf(150 / v, 2), 's'), u(sf(v / 150, 2), 's'), u(g(150 * 3.6), 's')]
CHECK[-1] = (Q[-1]['opts'], u(sf(150 / v, 2), 's'), 'B')

# ---------------- 中 ----------------
# MC17 中：上山落山同一路
v1, v2 = 12, 36
va = 2 * v1 * v2 / (v1 + v2)
Q.append(mc(2,
    r'一名單車手以 12 %s 的速率沿一條斜路上山，然後沿同一條路以 36 %s 的速率落山返回起點。他在整段來回行程的平均速率是多少？' % (KH, KH),
    r'A cyclist rides up a slope at 12 %s and then rides down the same road back to the start at 36 %s. What is his average speed for the whole round trip?' % (KH, KH),
    u(g(va), KH), [u(g((v1 + v2) / 2), KH), u(g(v2 + v1), KH), '0'], 'C',
    r'設單程距離為 $d$：總時間 $=\dfrac{d}{12}+\dfrac{d}{36}=\dfrac{d}{9}$，平均速率 $=\dfrac{2d}{d/9}=%s%s$。A：直接把兩個速率平均（兩段所用時間不同，不可這樣做）；B：把兩個速率相加；D：零是平均速度，不是平均速率。' % (g(va), KHm),
    r'Let the one-way distance be $d$: total time $=\dfrac{d}{12}+\dfrac{d}{36}=\dfrac{d}{9}$, average speed $=\dfrac{2d}{d/9}=%s%s$. A: simple mean of the speeds (invalid since the times are different); B: speeds added; D: zero is the average velocity, not the average speed.' % (g(va), KHm)))
Q[-1]['opts'] = [u(g((v1 + v2) / 2), KH), u(g(v2 + v1), KH), u(g(va), KH), '0']
CHECK[-1] = (Q[-1]['opts'], u(g(va), KH), 'C')

# MC18 中：時間各半
va = (20 + 30) / 2
vh = 2 * 20 * 30 / 50
Q.append(mc(2,
    r'一輛汽車在一條直路上行駛，在首一半時間以 20 %s 行駛，在餘下一半時間以 30 %s 行駛。汽車在全程的平均速率是多少？' % (MS, MS),
    r'A car travels along a straight road at 20 %s for the first half of the time and at 30 %s for the remaining half of the time. What is its average speed for the whole journey?' % (MS, MS),
    u(g(va), MS), [u(g(vh), MS), u('50', MS), u('12', MS)], 'D',
    r'設每段時間為 $t$：平均速率 $=\dfrac{20t+30t}{2t}=%s%s$。時間各半時才可直接取平均。A：這是「距離各半」的答案；B：把兩個速率相加；C：$\dfrac{20\times30}{50}$，漏了因子 2。' % (g(va), MSm),
    r'Let each time be $t$: average speed $=\dfrac{20t+30t}{2t}=%s%s$. Only for equal times may the speeds be averaged directly. A: answer for equal distances; B: speeds added; C: $\dfrac{20\times30}{50}$, missing the factor 2.' % (g(va), MSm)))
Q[-1]['opts'] = [u(g(vh), MS), u('50', MS), u('12', MS), u(g(va), MS)]
CHECK[-1] = (Q[-1]['opts'], u(g(va), MS), 'D')

# MC19 中：送貨車連停站
t1, t2, t3 = 9 / 36, 6 / 60, 21 / 60
va = 30 / (t1 + t2 + t3)
Q.append(mc(2,
    r'一輛送貨車先以 36 %s 的平均速率行駛 9 km，在途中的店舖停留 6 分鐘，然後以 60 %s 的平均速率再行駛 21 km。送貨車在整段行程（包括停留時間）的平均速率是多少？' % (KH, KH),
    r'A delivery van travels 9 km at an average speed of 36 %s, stops at a shop for 6 minutes, and then travels another 21 km at an average speed of 60 %s. What is its average speed for the whole journey (including the stop)?' % (KH, KH),
    u(sf(va, 3), KH), [u(sf(30 / (t1 + t3), 3), KH), u(sf(48, 3), KH), u(sf(32, 3), KH)], 'A',
    r'時間：$\dfrac{9}{36}=0.25$ h、6 分鐘 $=0.1$ h、$\dfrac{21}{60}=0.35$ h，共 0.70 h。平均速率 $=\dfrac{30}{0.70}=%s%s$。B：漏了停留時間；C：直接平均兩個速率；D：把 36、0、60 平均。' % (sf(va, 3), KHm),
    r'Times: $\dfrac{9}{36}=0.25$ h, 6 min $=0.1$ h, $\dfrac{21}{60}=0.35$ h; total 0.70 h. Average speed $=\dfrac{30}{0.70}=%s%s$. B: stop ignored; C: simple mean of the two speeds; D: mean of 36, 0 and 60.' % (sf(va, 3), KHm)))

# MC20 中：四分一圓
r, t = 30, 15
dd, dp = math.pi * r / 2, math.sqrt(2) * r
Q.append(mc(2,
    r'一名學生沿一條半徑 30 m 的圓形小徑，用 15 s 由 P 點跑了四分一圈到達 Q 點，如圖所示。他由 P 至 Q 的平均速率和平均速度的大小分別是',
    r'A student runs a quarter of a circle along a circular path of radius 30 m, from P to Q in 15 s, as shown. His average speed and the magnitude of his average velocity from P to Q are respectively',
    pair(sf(dd / t, 3), sf(dp / t, 3), MS), [pair(sf(dd / t, 3), sf(r / t, 3), MS), pair(sf(dp / t, 3), sf(dd / t, 3), MS), pair(sf(2 * math.pi * r / t, 3), '0', MS)], 'B',
    r'距離 $=\dfrac{1}{4}(2\pi\times30)=%s$ m，平均速率 $=\dfrac{%s}{15}=%s%s$；位移 $=\sqrt{30^2+30^2}=%s$ m，平均速度 $=\dfrac{%s}{15}=%s%s$。A：把位移當作半徑；C：兩者倒轉；D：用了整個圓周。' % (sf(dd, 3), sf(dd, 3), sf(dd / t, 3), MSm, sf(dp, 3), sf(dp, 3), sf(dp / t, 3), MSm),
    r'Distance $=\dfrac{1}{4}(2\pi\times30)=%s$ m, average speed $=\dfrac{%s}{15}=%s%s$; displacement $=\sqrt{30^2+30^2}=%s$ m, average velocity $=\dfrac{%s}{15}=%s%s$. A: displacement taken as the radius; C: swapped; D: whole circumference used.' % (sf(dd, 3), sf(dd, 3), sf(dd / t, 3), MSm, sf(dp, 3), sf(dp, 3), sf(dp / t, 3), MSm),
    fig=track(30, 270, 360, 'P', 'Q', rlab=('30 m', 135))))
# MC21 中：火車過橋
L, B, v = 150, 450, 72 / 3.6
Q.append(mc(2,
    r'一列長 150 m 的火車以 72 %s 的恆定速率駛過一條長 450 m 的鐵路橋。由火車車頭駛上橋至車尾離開橋，需時多少？' % KH,
    r'A train 150 m long travels at a constant speed of 72 %s across a railway bridge 450 m long. How long does it take from the moment the front of the train reaches the bridge to the moment the rear leaves it?' % KH,
    u(g((L + B) / v), 's'), [u(sf(B / v, 3), 's'), u(sf((B - L) / v, 3), 's'), u(sf((L + B) / 72, 3), 's')], 'D',
    r'$v=\dfrac{72}{3.6}=20%s$。車頭要走過的距離 $=450+150=600$ m，$t=\dfrac{600}{20}=%s$ s。A：漏了火車長度；B：誤把兩個長度相減；C：沒有換單位。' % (MSm, g((L + B) / v)),
    r'$v=\dfrac{72}{3.6}=20%s$. The front must travel $450+150=600$ m, so $t=\dfrac{600}{20}=%s$ s. A: train length ignored; B: lengths subtracted; C: units not converted.' % (MSm, g((L + B) / v))))
Q[-1]['opts'] = [u(sf(B / v, 3), 's'), u(sf((B - L) / v, 3), 's'), u(sf((L + B) / 72, 3), 's'), u(g((L + B) / v), 's')]
CHECK[-1] = (Q[-1]['opts'], u(g((L + B) / v), 's'), 'D')

# MC22 中：車速限制
v = 100 / 6.5
Q.append(mc(2,
    r'某路段的車速限制為 50 %s。一輛汽車在該路段用 6.5 s 行駛了 100 m。下列哪一項正確？' % KH,
    r'The speed limit of a section of road is 50 %s. A car travels 100 m along this section in 6.5 s. Which of the following is correct?' % KH,
    ('平均速率約為 %s %s，超過車速限制' % (sf(v * 3.6, 2), KH), 'The average speed is about %s %s, exceeding the speed limit' % (sf(v * 3.6, 2), KH)),
    [('平均速率約為 %s %s，沒有超過車速限制' % (sf(v, 2), KH), 'The average speed is about %s %s, not exceeding the speed limit' % (sf(v, 2), KH)),
     ('平均速率約為 %s %s，沒有超過車速限制' % (sf(v / 3.6, 2), KH), 'The average speed is about %s %s, not exceeding the speed limit' % (sf(v / 3.6, 2), KH)),
     ('平均速率約為 %s %s，超過車速限制' % (sf(v * 60, 3), KH), 'The average speed is about %s %s, exceeding the speed limit' % (sf(v * 60, 3), KH))], 'A',
    r'$v=\dfrac{100}{6.5}=%s%s=%s\times3.6=%s%s>50%s$，超速。B：%s 沒有換成 %s；C：誤除以 3.6；D：誤乘 60。' % (sf(v, 3), MSm, sf(v, 3), sf(v * 3.6, 3), KHm, KHm, MS, KH),
    r'$v=\dfrac{100}{6.5}=%s%s=%s\times3.6=%s%s>50%s$: speeding. B: %s not converted to %s; C: divided by 3.6; D: multiplied by 60.' % (sf(v, 3), MSm, sf(v, 3), sf(v * 3.6, 3), KHm, KHm, MS, KH)))

# MC23 中：判斷
Q.append(mc(2,
    r'下列哪些陳述是正確的？\\(1) 兩輛汽車由同一地點出發，用相同時間到達同一目的地，它們的平均速度必定相同。\\(2) 若一個物體的平均速率等於其平均速度的大小，物體在該段時間內是沿直線運動且沒有折返。\\(3) 一輛以恆定速率繞迴旋處行駛的汽車，其速度保持不變。',
    r'Which of the following statements are correct?\\(1) Two cars start from the same place and arrive at the same destination in the same time. Their average velocities must be the same.\\(2) If the average speed of an object equals the magnitude of its average velocity, the object moves along a straight line without turning back during that time.\\(3) A car going round a roundabout at constant speed has a constant velocity.',
    st('12'), [st('1'), st('2'), st('23')], 'C',
    r'(1) 位移相同、時間相同，平均速度相同，正確（但路線不同時平均速率可以不同）。(2) 平均速率 = 平均速度的大小表示距離 = 位移的大小，只有沿直線不折返才成立，正確。(3) 繞圈時運動方向不斷改變，速度改變，錯。',
    r'(1) Same displacement and same time give the same average velocity: correct (average speeds may differ for different routes). (2) Equal values mean distance = magnitude of displacement, true only for straight-line motion without turning back: correct. (3) The direction of motion keeps changing, so the velocity changes: wrong.'))
Q[-1]['opts_zh'] = [st('1')[0], st('2')[0], st('12')[0], st('23')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('2')[1], st('12')[1], st('23')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('12')[0], 'C')
CHECK[-1] = (Q[-1]['opts_en'], st('12')[1], 'C')

# MC24 中：行山紀錄表
seg = [(2.4, 40), (1.6, 35), (3.0, 45)]
D = sum(x[0] for x in seg); tt = sum(x[1] for x in seg) + 20
va = D / (tt / 60)
Q.append(mc(2,
    r'一名行山人士把行程分成三段，紀錄如下表。他在第一段與第二段之間休息了 20 分鐘，其餘時間沒有停下。他在整段行程（包括休息時間）的平均速率是多少？',
    r'A hiker divides his hike into three sections, recorded in the table. He rested for 20 minutes between the first and the second sections and did not stop at other times. What is his average speed for the whole hike (including the rest)?',
    u(sf(va, 3), KH), [u(sf(D / ((tt - 20) / 60), 3), KH), u(sf(sum(a / (b / 60) for a, b in seg) / 3, 3), KH), u(sf(D / tt, 3), KH)], 'B',
    r'總距離 $=2.4+1.6+3.0=7.0$ km，總時間 $=40+35+45+20=140$ 分鐘 $=\dfrac{140}{60}$ h，平均速率 $=\dfrac{7.0}{140/60}=%s%s$。A：漏了休息時間；C：把三段的平均速率直接平均；D：時間沒有換成小時。' % (sf(va, 3), KHm),
    r'Total distance $=2.4+1.6+3.0=7.0$ km, total time $=40+35+45+20=140$ min $=\dfrac{140}{60}$ h, average speed $=\dfrac{7.0}{140/60}=%s%s$. A: rest ignored; C: mean of the three section speeds; D: time not converted to hours.' % (sf(va, 3), KHm),
    **tabs([['段', '距離 / km', '所用時間 / 分鐘'], ['第一段', '2.4', '40'], ['第二段', '1.6', '35'], ['第三段', '3.0', '45']],
           [['Section', 'Distance / km', 'Time taken / min'], ['1st', '2.4', '40'], ['2nd', '1.6', '35'], ['3rd', '3.0', '45']])))
Q[-1]['opts'] = [u(sf(D / ((tt - 20) / 60), 3), KH), u(sf(va, 3), KH), u(sf(sum(a / (b / 60) for a, b in seg) / 3, 3), KH), u(sf(D / tt, 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(sf(va, 3), KH), 'B')

# MC25 中：餘下路程所需速率
t1 = 6 / 8
vr = 4 / (1 - t1)
Q.append(mc(3,
    r'一名學生要在 1 小時內完成 10 km 的步行籌款。他首 6 km 的平均速率是 8 %s。若要剛好在 1 小時完成，餘下路程的平均速率應是多少？' % KH,
    r'A student has to finish a 10 km charity walk within 1 hour. His average speed for the first 6 km is 8 %s. To finish in exactly 1 hour, what should his average speed be for the rest of the walk?' % KH,
    u(g(vr), KH), [u('12', KH), u('4.0', KH), u(sf(4 / (1 - 6 / 10), 3), KH)], 'D',
    r'首 6 km 用時 $\dfrac{6}{8}=0.75$ h，餘下 4 km 只有 0.25 h，所需速率 $=\dfrac{4}{0.25}=%s%s$。A：以為兩段速率的平均要等於 10 %s；B：誤以為餘下 4 km 有 1 h；C：誤以為首 6 km 用了 0.6 h。' % (g(vr), KHm, KH),
    r'The first 6 km takes $\dfrac{6}{8}=0.75$ h, leaving 0.25 h for the remaining 4 km: speed $=\dfrac{4}{0.25}=%s%s$. A: assumes the mean of the two speeds is 10 %s; B: assumes 1 h for the last 4 km; C: assumes 0.6 h for the first 6 km.' % (g(vr), KHm, KH)))

# MC26 中：纜車來回
d, t = 5.7, (25 + 25 + 30) / 60
Q.append(mc(2,
    r'一輛纜車用 25 分鐘把遊客由山腳站送到相距 5.7 km 的山頂站。遊客在山頂逗留 30 分鐘後，乘纜車用 25 分鐘沿原路返回山腳站。由出發至返回山腳站，遊客的平均速率和平均速度的大小分別是',
    r'A cable car takes tourists from the lower station to the upper station 5.7 km away in 25 minutes. After staying at the top for 30 minutes, the tourists return along the same route to the lower station by cable car in 25 minutes. From departure to returning to the lower station, the average speed and the magnitude of the average velocity of the tourists are respectively',
    pair(sf(2 * d / t, 3), '0', KH), [pair(sf(2 * d / (50 / 60), 3), '0', KH), pair(sf(2 * d / t, 3), sf(2 * d / t, 3), KH), pair(sf(d / t, 3), '0', KH)], 'A',
    r'距離 $=2\times5.7=11.4$ km，時間 $=25+30+25=80$ 分鐘 $=\dfrac{4}{3}$ h，平均速率 $=\dfrac{11.4}{4/3}=%s%s$；回到起點，位移為零，平均速度為零。B：漏了逗留時間；C：把平均速度當作平均速率；D：只用了單程距離。' % (sf(2 * d / t, 3), KHm),
    r'Distance $=2\times5.7=11.4$ km, time $=25+30+25=80$ min $=\dfrac{4}{3}$ h, average speed $=\dfrac{11.4}{4/3}=%s%s$; back at the start, displacement and average velocity are zero. B: stay ignored; C: velocity taken as speed; D: one-way distance only.' % (sf(2 * d / t, 3), KHm)))

# MC27 中：100 m 9.80 s → km/h
v = 100 / 9.80
Q.append(mc(2,
    r'一名短跑運動員用 9.80 s 跑完 100 m。以 %s 表示，他的平均速率是多少？' % KH,
    r'A sprinter runs 100 m in 9.80 s. What is his average speed in %s?' % KH,
    u(sf(v * 3.6, 3), KH), [u(sf(v, 3), KH), u(sf(v / 3.6, 3), KH), u(sf(v * 60, 3), KH)], 'C',
    r'$v=\dfrac{100}{9.80}=%s%s$，$\times3.6=%s%s$。A：沒有換單位；B：誤除以 3.6；D：誤乘 60。' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm),
    r'$v=\dfrac{100}{9.80}=%s%s$, $\times3.6=%s%s$. A: not converted; B: divided by 3.6; D: multiplied by 60.' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm)))
Q[-1]['opts'] = [u(sf(v, 3), KH), u(sf(v / 3.6, 3), KH), u(sf(v * 3.6, 3), KH), u(sf(v * 60, 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(sf(v * 3.6, 3), KH), 'C')

# MC28 中：方格地圖
path = [(0, 0), (2, 0), (2, 3), (6, 3)]
dist = 2 + 3 + 4
disp = math.hypot(6, 3)
t = 45 / 60
Q.append(mc(2,
    r'一名送貨員騎單車由 O 出發，沿圖中的路線經 A、B 到達 C，共用了 45 分鐘。圖中每一小格代表 1 km × 1 km。送貨員由 O 至 C 的平均速度的大小是多少？',
    r'A courier rides a bicycle from O along the route shown, through A and B, to C, taking 45 minutes in total. Each small square in the figure represents 1 km × 1 km. What is the magnitude of the courier’s average velocity from O to C?',
    u(sf(disp / t, 3), KH), [u(sf(dist / t, 3), KH), u(sf(disp, 3), KH), u(sf(disp * t, 3), KH)], 'A',
    r'位移 $=\sqrt{6^2+3^2}=%s$ km（O 至 C 的直線距離），平均速度 $=\dfrac{%s}{0.75}=%s%s$。B：用了路程 9 km（平均速率）；C：只是位移的大小；D：誤把位移乘時間。' % (sf(disp, 3), sf(disp, 3), sf(disp / t, 3), KHm),
    r'Displacement $=\sqrt{6^2+3^2}=%s$ km (straight line OC), average velocity $=\dfrac{%s}{0.75}=%s%s$. B: path length 9 km used (average speed); C: displacement only; D: displacement multiplied by time.' % (sf(disp, 3), sf(disp, 3), sf(disp / t, 3), KHm),
    fig=grid(7, 4, path, {(0, 0): ('O', 'below left'), (2, 0): ('A', 'below right'), (2, 3): ('B', 'above left'), (6, 3): ('C', 'above right')}, '')))

# MC29 中：馬拉松
v = 42195 / (2 * 3600 + 10 * 60)
Q.append(mc(2,
    r'一名運動員用 2 小時 10 分鐘跑完 42.195 km 的馬拉松。他的平均速率最接近',
    r'An athlete finishes a 42.195 km marathon in 2 h 10 min. His average speed is closest to',
    u(sf(v, 3), MS), [u(sf(42195 / (2.1 * 3600), 3), MS), u(sf(42.195 / 2.1667, 3), MS), u(sf(42195 / 130, 3), MS)], 'B',
    r'$t=2\times3600+10\times60=7800$ s，$v=\dfrac{42195}{7800}=%s%s$。A：把 2 小時 10 分鐘當作 2.1 h；C：這是以 %s 計的答案（單位錯）；D：時間以分鐘計。' % (sf(v, 3), MSm, KH),
    r'$t=2\times3600+10\times60=7800$ s, $v=\dfrac{42195}{7800}=%s%s$. A: 2 h 10 min taken as 2.1 h; C: the value in %s (wrong unit); D: time in minutes.' % (sf(v, 3), MSm, KH)))
Q[-1]['opts'] = [u(sf(42195 / (2.1 * 3600), 3), MS), u(sf(v, 3), MS), u(sf(42.195 / 2.1667, 3), MS), u(sf(42195 / 130, 3), MS)]
CHECK[-1] = (Q[-1]['opts'], u(sf(v, 3), MS), 'B')

# MC30 中：巴士時間表
rows = [('總站 X', '0', '—', '07:50'), ('車站 Y', '6.0', '08:02', '08:05'), ('總站 Z', '15.0', '08:20', '—')]
v_all = 15 / (30 / 60)
Q.append(mc(2,
    r'下表顯示一輛巴士沿一條直路由總站 X 經車站 Y 駛往總站 Z 的時間表。巴士由 X 開出至到達 Z 的平均速率是多少？',
    r'The table shows the timetable of a bus travelling along a straight road from terminus X through stop Y to terminus Z. What is the average speed of the bus from leaving X to arriving at Z?',
    u(g(v_all), KH), [u(sf(15 / (27 / 60), 3), KH), u(sf((6 / 0.2 + 9 / 0.25) / 2, 3), KH), u(sf(9 / 0.25, 3), KH)], 'C',
    r'時間 07:50 至 08:20 共 30 分鐘 $=0.5$ h，距離 15.0 km，平均速率 $=\dfrac{15.0}{0.5}=%s%s$。A：扣除了在 Y 停站的 3 分鐘；B：把兩段的平均速率直接平均；D：只計 Y 至 Z 一段。' % (g(v_all), KHm),
    r'From 07:50 to 08:20 is 30 min $=0.5$ h for 15.0 km: average speed $=\dfrac{15.0}{0.5}=%s%s$. A: the 3-minute stop at Y excluded; B: mean of the two section speeds; D: Y to Z only.' % (g(v_all), KHm),
    **tabs([['站', '與 X 的距離 / km', '到達時間', '開出時間']] + [list(r) for r in rows],
           [['Stop', 'Distance from X / km', 'Arrives', 'Departs'], ['Terminus X', '0', '—', '07:50'], ['Stop Y', '6.0', '08:02', '08:05'], ['Terminus Z', '15.0', '08:20', '—']])))
Q[-1]['opts'] = [u(sf(15 / (27 / 60), 3), KH), u(sf((6 / 0.2 + 9 / 0.25) / 2, 3), KH), u(g(v_all), KH), u(sf(9 / 0.25, 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(v_all), KH), 'C')

# MC31 中：54 km/h 20 分鐘
d = 54 / 3.6 * 20 * 60
Q.append(mc(2,
    r'一輛電車以 54 %s 的平均速率行駛了 20 分鐘。電車走過的距離是多少？' % KH,
    r'A tram travels at an average speed of 54 %s for 20 minutes. What distance does it travel?' % KH,
    u(g(d / 1000), 'km'), [u(g(54 * 20), 'km'), u(sf(54 / 20, 2), 'km'), u(g(54 * 20 * 60 / 1000), 'km')], 'D',
    r'$d=vt=54\times\dfrac{20}{60}=%s$ km。A：時間沒有換成小時；B：把速率除以時間；C：把分鐘換成秒卻沒有把 %s 換成 %s。' % (g(d / 1000), KH, MS),
    r'$d=vt=54\times\dfrac{20}{60}=%s$ km. A: time not converted to hours; B: speed divided by time; C: minutes converted to seconds but %s not converted to %s.' % (g(d / 1000), KH, MS)))
Q[-1]['opts'] = [u(g(54 * 20), 'km'), u(sf(54 / 20, 2), 'km'), u(g(54 * 20 * 60 / 1000), 'km'), u(g(d / 1000), 'km')]
CHECK[-1] = (Q[-1]['opts'], u(g(d / 1000), 'km'), 'D')

# MC32 中：位置表找最快一段
tt = [0, 10, 25, 45]
xx = [0, 80, 230, 330]
vs = [(xx[i + 1] - xx[i]) / (tt[i + 1] - tt[i]) for i in range(3)]
assert vs == [8, 10, 5]
Q.append(mc(2,
    r'一輛單車沿直路向同一方向行駛。下表顯示單車在不同時刻與起點的距離。在哪一段時間內，單車的平均速率最大？',
    r'A bicycle moves in one direction along a straight road. The table shows its distance from the starting point at different times. In which time interval is its average speed the greatest?',
    ('10 s 至 25 s', '10 s to 25 s'), [('0 至 10 s', '0 to 10 s'), ('25 s 至 45 s', '25 s to 45 s'), ('三段時間的平均速率相同', 'The average speeds in the three intervals are the same')], 'B',
    r'0–10 s：$\dfrac{80}{10}=8%s$；10–25 s：$\dfrac{150}{15}=10%s$；25–45 s：$\dfrac{100}{20}=5%s$。所以 10 s 至 25 s 最大。C：只看距離的改變最小而忽略時間；A：只看哪一段最早。' % (MSm, MSm, MSm),
    r'0–10 s: $\dfrac{80}{10}=8%s$; 10–25 s: $\dfrac{150}{15}=10%s$; 25–45 s: $\dfrac{100}{20}=5%s$. So 10 s to 25 s is the greatest.' % (MSm, MSm, MSm),
    **tabs([['時間 / s'] + [str(x) for x in tt], ['與起點的距離 / m'] + [str(x) for x in xx]],
           [['Time / s'] + [str(x) for x in tt], ['Distance from start / m'] + [str(x) for x in xx]])))
Q[-1]['why_zh'] = r'0–10 s：$\dfrac{80}{10}=8%s$；10–25 s：$\dfrac{150}{15}=10%s$；25–45 s：$\dfrac{100}{20}=5%s$。所以 10 s 至 25 s 最大。最後一段的距離不是最小，但用時最長，所以平均速率最小。' % (MSm, MSm, MSm)

# MC33 中：南北路平均速度
disp = 2 + 3
v = disp / (10 / 60)
Q.append(mc(2,
    r'一條直路沿南北方向。一輛電單車由車站以北 2 km 的地方出發，10 分鐘後到達車站以南 3 km 的地方，途中沒有折返。電單車在這 10 分鐘內的平均速度是多少？',
    r'A straight road runs north–south. A motorcycle starts at a point 2 km north of a station and, without turning back, reaches a point 3 km south of the station 10 minutes later. What is its average velocity in these 10 minutes?',
    ('%s %s 向南' % (g(v), KH), '%s %s due south' % (g(v), KH)),
    [('%s %s 向北' % (g(v), KH), '%s %s due north' % (g(v), KH)),
     ('%s %s 向南' % (g(1 / (10 / 60)), KH), '%s %s due south' % (g(1 / (10 / 60)), KH)),
     ('%s %s 向南' % (g(0.5), KH), '%s %s due south' % (g(0.5), KH))], 'A',
    r'位移 $=2+3=5$ km 向南（由北面駛到南面），$t=\dfrac{10}{60}$ h，平均速度 $=\dfrac{5}{1/6}=%s%s$ 向南。B：方向錯；C：把 3 km 減 2 km 得 1 km；D：時間沒有換成小時（其實是 km min$^{-1}$）。' % (g(v), KHm),
    r'Displacement $=2+3=5$ km south, $t=\dfrac{10}{60}$ h, average velocity $=\dfrac{5}{1/6}=%s%s$ south. B: wrong direction; C: 3 km − 2 km = 1 km used; D: time not converted (km min$^{-1}$).' % (g(v), KHm)))
Q[-1]['opts_zh'][3] = '0.5 %s 向南' % KH
Q[-1]['opts_en'][3] = '0.5 %s due south' % KH
# 正確答案移到 D 以平衡
oz, oe = Q[-1]['opts_zh'], Q[-1]['opts_en']
Q[-1]['opts_zh'] = [oz[1], oz[2], oz[3], oz[0]]
Q[-1]['opts_en'] = [oe[1], oe[2], oe[3], oe[0]]
Q[-1]['answer'] = 'D'
CHECK[-2] = (Q[-1]['opts_zh'], '%s %s 向南' % (g(v), KH), 'D')
CHECK[-1] = (Q[-1]['opts_en'], '%s %s due south' % (g(v), KH), 'D')
Q[-1]['why_zh'] = r'位移 $=2+3=5$ km 向南（由北面駛到南面），$t=\dfrac{10}{60}$ h，平均速度 $=\dfrac{5}{1/6}=%s%s$ 向南。A：方向錯；B：把 3 km 減 2 km 得 1 km；C：時間沒有換成小時（其實是 km min$^{-1}$）。' % (g(v), KHm)
Q[-1]['why_en'] = r'Displacement $=2+3=5$ km south, $t=\dfrac{10}{60}$ h, average velocity $=\dfrac{5}{1/6}=%s%s$ south. A: wrong direction; B: 3 km − 2 km = 1 km used; C: time not converted (km min$^{-1}$).' % (g(v), KHm)

# MC34 中：輸送帶
n = 0.40 * 60 / 1.2
Q.append(mc(2,
    r'一條輸送帶以 0.40 %s 的恆定速率運送包裹，相鄰兩個包裹相距 1.2 m。每分鐘有多少個包裹經過輸送帶上的某一點？' % MS,
    r'A conveyor belt carries parcels at a constant speed of 0.40 %s. Adjacent parcels are 1.2 m apart. How many parcels pass a fixed point on the belt each minute?' % MS,
    g(n), ['3', '28.8', '0.33'], 'C',
    r'每分鐘輸送帶移動 $0.40\times60=24$ m，包裹數目 $=\dfrac{24}{1.2}=%s$。A：$\dfrac{1.2}{0.40}$ 是相隔時間（s），不是數目；B：$0.40\times60\times1.2$；D：$\dfrac{0.40\times60}{1.2}\times9$ 無意義——實為把 1.2 m 當作 0.133 m 的錯誤。' % g(n),
    r'Each minute the belt moves $0.40\times60=24$ m, so number of parcels $=\dfrac{24}{1.2}=%s$. A: $\dfrac{1.2}{0.40}$ is the time interval in s, not a number; B: $0.40\times60\times1.2$; D: a wrong conversion of the spacing.' % g(n)))
Q[-1]['why_zh'] = r'每分鐘輸送帶移動 $0.40\times60=24$ m，包裹數目 $=\dfrac{24}{1.2}=20$。A：$\dfrac{1.2}{0.40}=3$ 是相鄰包裹經過的相隔時間（s），不是數目；B：誤把 24 乘 1.2；D：$\dfrac{0.40}{1.2}=0.33$ 是每秒經過的包裹數目，忘了乘 60 化為每分鐘。'
Q[-1]['why_en'] = r'Each minute the belt moves $0.40\times60=24$ m, so number of parcels $=\dfrac{24}{1.2}=20$. A: $\dfrac{1.2}{0.40}=3$ is the time interval in s between parcels, not a number; B: 24 multiplied by 1.2; D: $\dfrac{0.40}{1.2}=0.33$ is the number of parcels per second; it has not been multiplied by 60 to give the number per minute.'
assert sf(0.40 / 1.2, 2) == '0.33'

# MC35 中：節省時間
t1, t2 = 120 / 80, 120 / 100
Q.append(mc(2,
    r'一名司機沿高速公路駕車 120 km。若他以 100 %s 而不是 80 %s 的平均速率駕駛，可以節省多少時間？' % (KH, KH),
    r'A driver drives 120 km along a highway. How much time is saved if he drives at an average speed of 100 %s instead of 80 %s?' % (KH, KH),
    '%s 分鐘' % g((t1 - t2) * 60), ['30 分鐘', '12 分鐘', '0.3 分鐘'], 'A',
    r'$t_1=\dfrac{120}{80}=1.5$ h，$t_2=\dfrac{120}{100}=1.2$ h，節省 $0.3$ h $=%s$ 分鐘。B：把 0.3 h 誤讀成 30 分鐘；C：誤用 $\dfrac{120}{100-80}$ 的倒數一類計法；D：沒有把小時換成分鐘。' % g((t1 - t2) * 60),
    r'$t_1=\dfrac{120}{80}=1.5$ h, $t_2=\dfrac{120}{100}=1.2$ h, time saved $=0.3$ h $=%s$ min. B: 0.3 h misread as 30 min; C: a wrong method using the speed difference; D: hours not converted to minutes.' % g((t1 - t2) * 60)))
Q[-1].pop('opts')
Q[-1]['opts_zh'] = ['%s 分鐘' % x for x in ('18', '30', '12', '0.3')]
Q[-1]['opts_en'] = ['%s min' % x for x in ('18', '30', '12', '0.3')]
CHECK[-1] = (Q[-1]['opts_zh'], '18 分鐘', 'A')
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace(r'C：誤用 $\dfrac{120}{100-80}$ 的倒數一類計法', r'C：誤以為每小時快 20 km，即 $\dfrac{20}{100}$ h')
Q[-1]['why_en'] = Q[-1]['why_en'].replace('C: a wrong method using the speed difference', r'C: wrongly taken as $\dfrac{20}{100}$ h')

# MC36 中：的士行車紀錄求位移
Q.append(mc(2,
    r'一輛的士行駛了 25 分鐘，平均速率為 36 %s，平均速度的大小為 21.6 %s。的士的位移的大小是多少？' % (KH, KH),
    r'A taxi travels for 25 minutes with an average speed of 36 %s and an average velocity of magnitude 21.6 %s. What is the magnitude of its displacement?' % (KH, KH),
    u(g(21.6 * 25 / 60), 'km'), [u(g(36 * 25 / 60), 'km'), u(g(21.6 * 25), 'km'), u(g(36 * 25 / 60 - 21.6 * 25 / 60), 'km')], 'B',
    r'位移 $=$ 平均速度 $\times$ 時間 $=21.6\times\dfrac{25}{60}=%s$ km。A：這是距離（平均速率 × 時間）；C：時間沒有換成小時；D：距離減位移，無意義。' % g(21.6 * 25 / 60),
    r'Displacement $=$ average velocity $\times$ time $=21.6\times\dfrac{25}{60}=%s$ km. A: this is the distance (average speed × time); C: time not converted; D: distance minus displacement, meaningless.' % g(21.6 * 25 / 60)))
Q[-1]['opts'] = [u(g(36 * 25 / 60), 'km'), u(g(21.6 * 25 / 60), 'km'), u(g(21.6 * 25), 'km'), u(g(36 * 25 / 60 - 21.6 * 25 / 60), 'km')]
CHECK[-1] = (Q[-1]['opts'], u(g(21.6 * 25 / 60), 'km'), 'B')

# MC37 中：區間測速
t = 3 * 60 + 15
v = 5000 / t
Q.append(mc(2,
    r'一條直路上裝有兩部相距 5.0 km 的測速攝影機。一輛汽車在 10:02:15 經過第一部攝影機，在 10:05:30 經過第二部攝影機。汽車在這段路的平均速率是多少？',
    r'Two speed cameras 5.0 km apart are installed on a straight road. A car passes the first camera at 10:02:15 and the second camera at 10:05:30. What is the average speed of the car over this section?',
    u(sf(v * 3.6, 3), KH), [u(sf(5000 / 315 * 3.6, 3), KH), u(sf(v, 3), KH), u(sf(5 / 3.25 * 3.6, 3), KH)], 'C',
    r'時間 $=3$ 分 15 秒 $=195$ s，$v=\dfrac{5000}{195}=%s%s=%s%s$。A：把 3 分 15 秒當作 315 s；B：單位應為 %s（這是 %s 的數值）；D：把時間當作 3.25 分鐘後誤乘 3.6。' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm, MS, KH),
    r'Time $=3$ min 15 s $=195$ s, $v=\dfrac{5000}{195}=%s%s=%s%s$. A: 3 min 15 s taken as 315 s; B: this is the value in %s; D: km per minute multiplied by 3.6.' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm, MS)))
Q[-1]['why_zh'] = r'時間 $=3$ 分 15 秒 $=195$ s，$v=\dfrac{5000}{195}=%s%s=%s%s$。A：把 3 分 15 秒當作 315 s；B：這是以 %s 計的數值；D：以 km min$^{-1}$ 計後誤乘 3.6。' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm, MS)
Q[-1]['opts'] = [u(sf(5000 / 315 * 3.6, 3), KH), u(sf(v, 3), KH), u(sf(v * 3.6, 3), KH), u(sf(5 / 3.25 * 3.6, 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(sf(v * 3.6, 3), KH), 'C')

# MC38 中：無人機上下
dist, disp, t = 120 + 80, 120 - 80, 30 + 10 + 20
Q.append(mc(2,
    r'一部無人機用 30 s 由地面豎直上升 120 m，懸停 10 s，再用 20 s 豎直下降 80 m。在這 60 s 內，無人機的平均速率和平均速度分別是',
    r'A drone rises vertically 120 m from the ground in 30 s, hovers for 10 s, and then descends vertically 80 m in 20 s. In these 60 s, the average speed and the average velocity of the drone are respectively',
    (r'%s %s，%s %s 向上' % (sf(dist / t, 3), MS, sf(disp / t, 3), MS), r'%s %s, %s %s upwards' % (sf(dist / t, 3), MS, sf(disp / t, 3), MS)),
    [(r'%s %s，%s %s 向上' % (sf(dist / 50, 3), MS, sf(disp / 50, 3), MS), r'%s %s, %s %s upwards' % (sf(dist / 50, 3), MS, sf(disp / 50, 3), MS)),
     (r'%s %s，%s %s 向下' % (sf(dist / t, 3), MS, sf(disp / t, 3), MS), r'%s %s, %s %s downwards' % (sf(dist / t, 3), MS, sf(disp / t, 3), MS)),
     (r'%s %s，%s %s 向上' % (sf(disp / t, 3), MS, sf(dist / t, 3), MS), r'%s %s, %s %s upwards' % (sf(disp / t, 3), MS, sf(dist / t, 3), MS))], 'D',
    r'距離 $=120+80=200$ m，位移 $=120-80=40$ m 向上（無人機最後在地面以上）。平均速率 $=\dfrac{200}{60}=%s%s$，平均速度 $=\dfrac{40}{60}=%s%s$ 向上。A：漏了懸停的 10 s；B：方向錯；C：兩者倒轉。' % (sf(dist / t, 3), MSm, sf(disp / t, 3), MSm),
    r'Distance $=120+80=200$ m, displacement $=120-80=40$ m upwards (the drone ends above the ground). Average speed $=\dfrac{200}{60}=%s%s$, average velocity $=\dfrac{40}{60}=%s%s$ upwards. A: hovering time ignored; B: wrong direction; C: swapped.' % (sf(dist / t, 3), MSm, sf(disp / t, 3), MSm)))

# MC39 中：里程錶
d = 12393.6 - 12345.6
v = d / (45 / 60)
Q.append(mc(2,
    r'一名司機記錄了汽車里程錶在行程開始及結束時的讀數，如下表所示。汽車在這段行程的平均速率是多少？',
    r'A driver records the odometer readings of a car at the start and the end of a journey, as shown in the table. What is the average speed of the car for this journey?',
    u(g(v), KH), [u(sf(d / 45, 3), KH), u(sf(d / 0.45, 3), KH), u(sf(12393.6 / 0.75, 3), KH)], 'A',
    r'距離 $=12393.6-12345.6=%s$ km，時間 08:40 至 09:25 $=45$ 分鐘 $=0.75$ h，平均速率 $=\dfrac{%s}{0.75}=%s%s$。B：時間沒有換成小時；C：把 45 分鐘當作 0.45 h；D：直接用了結束時的讀數。' % (g(d), g(d), g(v), KHm),
    r'Distance $=12393.6-12345.6=%s$ km, time from 08:40 to 09:25 $=45$ min $=0.75$ h, average speed $=\dfrac{%s}{0.75}=%s%s$. B: time not converted; C: 45 min taken as 0.45 h; D: the final reading used directly.' % (g(d), g(d), g(v), KHm),
    **tabs([['', '時間', '里程錶讀數 / km'], ['開始', '08:40', '12345.6'], ['結束', '09:25', '12393.6']],
           [['', 'Time', 'Odometer reading / km'], ['Start', '08:40', '12345.6'], ['End', '09:25', '12393.6']])))

# MC40 中：泳手逆向？——兩人沿直路相向
Q.append(mc(2,
    r'甲、乙兩名學生在一條直路上相距 600 m，同時以恆定速率相向而行。甲的速率是 1.8 %s，乙的速率是 1.2 %s。他們相遇時，甲走了多遠？' % (MS, MS),
    r'Students X and Y are 600 m apart on a straight road. They walk towards each other at the same time at constant speeds. X walks at 1.8 %s and Y at 1.2 %s. How far has X walked when they meet?' % (MS, MS),
    '360 m', ['240 m', '300 m', '1080 m'], 'B',
    r'兩人每秒共接近 $1.8+1.2=3.0$ m，相遇需時 $\dfrac{600}{3.0}=200$ s，甲走了 $1.8\times200=360$ m。A：乙走的距離；C：誤以為各走一半；D：$1.8\times600$ 無意義。',
    r'They close in at $1.8+1.2=3.0$ m each second; time to meet $=\dfrac{600}{3.0}=200$ s; X walks $1.8\times200=360$ m. A: distance walked by Y; C: assumes each walks half; D: $1.8\times600$ is meaningless.'))
Q[-1]['opts'] = ['240 m', '360 m', '300 m', '1080 m']
CHECK[-1] = (Q[-1]['opts'], '360 m', 'B')

# MC41 中：時間相差（兩車到達）
Q.append(mc(2,
    r'一輛汽車用 1.5 h 以平均速率 64 %s 由甲地駛到乙地。回程時司機想只用 1.2 h，回程的平均速率應是多少？（兩程路線相同）' % KH,
    r'A car takes 1.5 h to travel from town X to town Y at an average speed of 64 %s. On the way back (same route) the driver wants to take only 1.2 h. What should the average speed for the return trip be?' % KH,
    u(g(64 * 1.5 / 1.2), KH), [u(sf(64 * 1.2 / 1.5, 3), KH), u(g(64 + 64 * 0.3), KH), u(sf(64 / 1.2, 3), KH)], 'C',
    r'距離 $=64\times1.5=96$ km，回程速率 $=\dfrac{96}{1.2}=%s%s$。A：比例倒轉；B：誤以為時間少 0.3 h，速率便增加 0.3 倍；D：把速率除以時間。' % (g(64 * 1.5 / 1.2), KHm),
    r'Distance $=64\times1.5=96$ km, return speed $=\dfrac{96}{1.2}=%s%s$. A: ratio inverted; B: assumes 0.3 h less means 0.3 times faster; D: speed divided by time.' % (g(64 * 1.5 / 1.2), KHm)))
Q[-1]['opts'] = [u(sf(64 * 1.2 / 1.5, 3), KH), u(g(64 + 64 * 0.3), KH), u(g(64 * 1.5 / 1.2), KH), u(sf(64 / 1.2, 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(64 * 1.5 / 1.2), KH), 'C')

# ---------------- 難 ----------------
# MC42 難：雀鳥在兩單車之間
Q.append(mc(3,
    r'兩名單車手在一條直路上相距 24 km，同時以 10 %s 的速率相向而行。一隻雀鳥在兩人之間以 30 %s 的速率來回飛行，由兩人出發的一刻起一直飛到兩人相遇為止。雀鳥飛行的總距離是多少？' % (KH, KH),
    r'Two cyclists are 24 km apart on a straight road and ride towards each other at 10 %s each, starting at the same time. A bird flies to and fro between them at 30 %s from the moment they start until they meet. What is the total distance flown by the bird?' % (KH, KH),
    '36 km', ['24 km', '72 km', '12 km'], 'D',
    r'兩人相遇需時 $\dfrac{24}{10+10}=1.2$ h，雀鳥一直以 30 %s 飛行，總距離 $=30\times1.2=36$ km。A：誤以為雀鳥只飛兩人之間的距離；B：用了 $\dfrac{24}{10}=2.4$ h；C：用了相遇點至起點的距離。' % KH,
    r'The cyclists meet after $\dfrac{24}{10+10}=1.2$ h. The bird flies at 30 %s all the time, so distance $=30\times1.2=36$ km. A: the separation only; B: $\dfrac{24}{10}=2.4$ h used; C: distance from start to meeting point.' % KH))
Q[-1]['opts'] = ['24 km', '72 km', '12 km', '36 km']
CHECK[-1] = (Q[-1]['opts'], '36 km', 'D')

# MC43 難：三段等距離
va = 3 / (1 / 20 + 1 / 30 + 1 / 60)
Q.append(mc(3,
    r'一輛汽車把一段直路分成長度相等的三段，依次以 20 %s、30 %s 和 60 %s 的恆定速率行駛。汽車在全程的平均速率是多少？' % (KH, KH, KH),
    r'A car travels along a straight road divided into three sections of equal length, at constant speeds of 20 %s, 30 %s and 60 %s in turn. What is its average speed for the whole journey?' % (KH, KH, KH),
    u(g(va), KH), [u(sf(110 / 3, 3), KH), u('20', KH), u('40', KH)], 'A',
    r'設每段長 $d$：總時間 $=\dfrac{d}{20}+\dfrac{d}{30}+\dfrac{d}{60}=\dfrac{d}{10}$，平均速率 $=\dfrac{3d}{d/10}=%s%s$。B：直接平均三個速率（只適用於時間相等）；C：只取最慢的速率；D：$\dfrac{20+60}{2}$。' % (g(va), KHm),
    r'Let each section be $d$: total time $=\dfrac{d}{20}+\dfrac{d}{30}+\dfrac{d}{60}=\dfrac{d}{10}$, average speed $=\dfrac{3d}{d/10}=%s%s$. B: simple mean (valid only for equal times); C: slowest speed only; D: $\dfrac{20+60}{2}$.' % (g(va), KHm)))

# MC44 難：已知全程平均求後半速率
v2 = 1 / (2 / 48 - 1 / 40)
Q.append(mc(3,
    r'一輛汽車以 40 %s 的速率行駛全程的前一半距離。若汽車在全程的平均速率是 48 %s，它在後一半距離的速率是多少？' % (KH, KH),
    r'A car travels the first half of the distance of a journey at 40 %s. If its average speed for the whole journey is 48 %s, what is its speed for the second half of the distance?' % (KH, KH),
    u(g(v2), KH), [u('56', KH), u('48', KH), u('15', KH)], 'B',
    r'設每半程為 $d$：$\dfrac{2d}{48}=\dfrac{d}{40}+\dfrac{d}{v}$，$\dfrac{1}{v}=\dfrac{1}{24}-\dfrac{1}{40}=\dfrac{1}{60}$，$v=%s%s$。A：誤用 $\dfrac{40+v}{2}=48$；C：把全程的平均速率當作後半程的速率；D：移項時正負號錯，得 $\dfrac{1}{v}=\dfrac{1}{24}+\dfrac{1}{40}=\dfrac{1}{15}$。' % (g(v2), KHm),
    r'Let each half be $d$: $\dfrac{2d}{48}=\dfrac{d}{40}+\dfrac{d}{v}$, $\dfrac{1}{v}=\dfrac{1}{24}-\dfrac{1}{40}=\dfrac{1}{60}$, $v=%s%s$. A: wrongly uses $\dfrac{40+v}{2}=48$; C: takes the average speed for the whole journey as the speed for the second half; D: sign error when rearranging, giving $\dfrac{1}{v}=\dfrac{1}{24}+\dfrac{1}{40}=\dfrac{1}{15}$.' % (g(v2), KHm)))
Q[-1]['opts'] = [u('56', KH), u(g(v2), KH), u('48', KH), u('15', KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(v2), KH), 'B')

# MC45 難：鐘的分針
r, t = 0.12, 15 * 60
disp = math.sqrt(2) * r
Q.append(mc(3,
    r'一個掛牆鐘的分針長 12 cm。分針由指着「12」轉到指着「3」，分針尖端的平均速度的大小是多少？',
    r'The minute hand of a wall clock is 12 cm long. As the minute hand turns from pointing at "12" to pointing at "3", what is the magnitude of the average velocity of its tip?',
    u('$%s$' % sci(disp / t, 3), MS), [u('$%s$' % sci(math.pi * r / 2 / t, 3), MS), u('$%s$' % sci(r / t, 3), MS), u('$%s$' % sci(disp / 15, 3), MS)], 'C',
    r'需時 15 分鐘 $=900$ s；尖端的位移 $=\sqrt{0.12^2+0.12^2}=%s$ m，平均速度 $=\dfrac{%s}{900}=%s%s$。A：用了弧長（平均速率）；B：把位移當作分針長度；D：時間沒有換成秒。' % (sf(disp, 3), sf(disp, 3), sci(disp / t, 3), MSm),
    r'Time $=15$ min $=900$ s; displacement of the tip $=\sqrt{0.12^2+0.12^2}=%s$ m, average velocity $=\dfrac{%s}{900}=%s%s$. A: arc length used (average speed); B: displacement taken as the length of the hand; D: time not converted to seconds.' % (sf(disp, 3), sf(disp, 3), sci(disp / t, 3), MSm)))
Q[-1]['opts'] = [u('$%s$' % sci(math.pi * r / 2 / t, 3), MS), u('$%s$' % sci(r / t, 3), MS), u('$%s$' % sci(disp / t, 3), MS), u('$%s$' % sci(disp / 15, 3), MS)]
CHECK[-1] = (Q[-1]['opts'], u('$%s$' % sci(disp / t, 3), MS), 'C')

# MC46 難：圓形池 1.5 圈
r, t = 15, 50
d = 1.5 * 2 * math.pi * r
Q.append(mc(3,
    r'一名跑手由 P 點出發，沿一個半徑 15 m 的圓形水池邊跑了 1.5 圈，到達 P 的正對面 Q 點，共用了 50 s，如圖所示。他的平均速度的大小是多少？',
    r'A runner starts at point P and runs 1.5 laps around the edge of a circular pond of radius 15 m, reaching point Q directly opposite P, in 50 s, as shown. What is the magnitude of his average velocity?',
    u(sf(2 * r / t, 2), MS), [u(sf(d / t, 3), MS), u(sf(r / t, 2), MS), '0'], 'D',
    r'位移 = 直徑 $=2\times15=30$ m（與跑了多少圈無關），平均速度 $=\dfrac{30}{50}=%s%s$。A：用了距離 $1.5\times2\pi\times15=%s$ m（平均速率）；B：把位移當作半徑；C：誤以為跑了整數圈回到起點。' % (sf(2 * r / t, 2), MSm, sf(d, 3)),
    r'Displacement = diameter $=2\times15=30$ m (independent of the number of laps), average velocity $=\dfrac{30}{50}=%s%s$. A: distance $1.5\times2\pi\times15=%s$ m used (average speed); B: radius used; C: assumes he is back at the start.' % (sf(2 * r / t, 2), MSm, sf(d, 3)),
    fig=track(15, 0, 180, 'P', 'Q', rlab=('15 m', 300))))
Q[-1]['opts'] = [u(sf(d / t, 3), MS), u(sf(r / t, 2), MS), '0', u(sf(2 * r / t, 2), MS)]
CHECK[-1] = (Q[-1]['opts'], u(sf(2 * r / t, 2), MS), 'D')
# 圖：只畫起點 P（0°）及 Q（180°），弧線畫半圈，另加文字「1.5 圈」
Q[-1]['fig_zh'] = track(15, 0, 180, 'P', 'Q', rlab=('15 m', 300), extra=r'\node[font=\footnotesize] at (0,2.25) {由 P 跑 1.5 圈到 Q};')
Q[-1]['fig_en'] = track(15, 0, 180, 'P', 'Q', rlab=('15 m', 300), extra=r'\node[font=\footnotesize] at (0,2.25) {1.5 laps from P to Q};')
Q[-1].pop('fig')

# MC47 難：兩車比賽
tX = 150 / 75
tY = 150 / 100 + 20 / 60
Q.append(mc(3,
    r'汽車 X 和 Y 同時由甲地出發，駛往 150 km 外的乙地。X 一直以 75 %s 行駛；Y 以 100 %s 行駛，但途中停車 20 分鐘。下列哪一項正確？' % (KH, KH),
    r'Cars X and Y leave town P at the same time for town Q, 150 km away. X travels at 75 %s throughout; Y travels at 100 %s but stops for 20 minutes on the way. Which of the following is correct?' % (KH, KH),
    ('Y 先到達，比 X 早 %s 分鐘' % g(round((tX - tY) * 60)), 'Y arrives first, %s min earlier than X' % g(round((tX - tY) * 60))),
    [('X 先到達，比 Y 早 10 分鐘', 'X arrives first, 10 min earlier than Y'),
     ('Y 先到達，比 X 早 30 分鐘', 'Y arrives first, 30 min earlier than X'),
     ('兩車同時到達', 'Both arrive at the same time')], 'A',
    r'$t_X=\dfrac{150}{75}=2$ h；$t_Y=\dfrac{150}{100}+\dfrac{20}{60}=1.5+0.33=1.83$ h。Y 早 $0.1\dot{6}$ h $=10$ 分鐘到達。B：先後倒轉；C：漏了停車時間；D：誤以為停車時間剛好抵銷。',
    r'$t_X=\dfrac{150}{75}=2$ h; $t_Y=\dfrac{150}{100}+\dfrac{20}{60}=1.5+0.33=1.83$ h. Y arrives $0.1\dot{6}$ h $=10$ min earlier. B: order reversed; C: stop ignored; D: assumes the stop exactly cancels the gain.'))
assert round((tX - tY) * 60) == 10

# MC48 難：時間三分之一
va = 60 / 3 + 90 * 2 / 3
Q.append(mc(3,
    r'一列火車在首三分之一時間以 60 %s 行駛，在餘下的時間以 90 %s 行駛。火車在全程的平均速率是多少？' % (KH, KH),
    r'A train travels at 60 %s for the first one-third of the time and at 90 %s for the rest of the time. What is its average speed for the whole journey?' % (KH, KH),
    u(g(va), KH), [u('75', KH), u(sf(3 / (1 / 60 + 2 / 90), 3), KH), u(g(60 * 2 / 3 + 90 / 3), KH)], 'C',
    r'設總時間為 $3t$：距離 $=60t+90(2t)=240t$，平均速率 $=\dfrac{240t}{3t}=%s%s$。A：直接平均；B：誤把「時間」當作「距離」計算；D：把兩段的時間比例倒轉。' % (g(va), KHm),
    r'Let the total time be $3t$: distance $=60t+90(2t)=240t$, average speed $=\dfrac{240t}{3t}=%s%s$. A: simple mean; B: fractions of time treated as fractions of distance; D: time fractions swapped.' % (g(va), KHm)))
Q[-1]['opts'] = [u('75', KH), u(sf(3 / (1 / 60 + 2 / 90), 3), KH), u(g(va), KH), u(g(60 * 2 / 3 + 90 / 3), KH)]
CHECK[-1] = (Q[-1]['opts'], u(g(va), KH), 'C')

# MC49 難：二維 東後南
d1, d2, t = 2.4, 1.0, 15 / 60
disp = math.hypot(d1, d2)
ang = math.degrees(math.atan(d2 / d1))
Q.append(mc(3,
    r'一艘快艇用 6 分鐘向正東航行 2.4 km，再用 9 分鐘向正南航行 1.0 km。快艇在這 15 分鐘內的平均速度是多少？',
    r'A speedboat sails 2.4 km due east in 6 minutes and then 1.0 km due south in 9 minutes. What is its average velocity in these 15 minutes?',
    ('%s %s，方向為東偏南 %s°' % (sf(disp / t, 3), KH, sf(ang, 3)), '%s %s, in the direction %s° south of east' % (sf(disp / t, 3), KH, sf(ang, 3))),
    [('%s %s，方向為東偏南 %s°' % (sf((d1 + d2) / t, 3), KH, sf(ang, 3)), '%s %s, in the direction %s° south of east' % (sf((d1 + d2) / t, 3), KH, sf(ang, 3))),
     ('%s %s，方向為東偏南 %s°' % (sf(disp / t, 3), KH, sf(90 - ang, 3)), '%s %s, in the direction %s° south of east' % (sf(disp / t, 3), KH, sf(90 - ang, 3))),
     ('%s %s，方向為東偏北 %s°' % (sf(disp / t, 3), KH, sf(ang, 3)), '%s %s, in the direction %s° north of east' % (sf(disp / t, 3), KH, sf(ang, 3)))], 'B',
    r'位移 $=\sqrt{2.4^2+1.0^2}=%s$ km，$\tan\theta=\dfrac{1.0}{2.4}$，$\theta=%s^\circ$（東偏南）。平均速度 $=\dfrac{%s}{0.25}=%s%s$。A：用了距離 3.4 km；C：角度取了與南方的夾角；D：方向錯（應向南）。' % (sf(disp, 3), sf(ang, 3), sf(disp, 3), sf(disp / t, 3), KHm),
    r'Displacement $=\sqrt{2.4^2+1.0^2}=%s$ km, $\tan\theta=\dfrac{1.0}{2.4}$, $\theta=%s^\circ$ south of east. Average velocity $=\dfrac{%s}{0.25}=%s%s$. A: distance 3.4 km used; C: angle measured from south; D: wrong direction (should be south).' % (sf(disp, 3), sf(ang, 3), sf(disp, 3), sf(disp / t, 3), KHm)))

# MC50 難：來回擺動
Ppq, T0, n = 0.60, 2.0, 2.5
dist, t = n * 2 * Ppq, n * T0
Q.append(mc(3,
    r'一個小球在一條直軌道上的 P、Q 兩點之間來回滾動，PQ = 0.60 m。小球每次由 P 到 Q 再回到 P 需時 2.0 s。小球由 P 出發，完成 2.5 次來回後停在 Q。在這段時間內，小球的平均速率和平均速度的大小分別是',
    r'A small ball rolls to and fro between points P and Q on a straight track, where PQ = 0.60 m. Each trip from P to Q and back to P takes 2.0 s. The ball starts at P and stops at Q after 2.5 round trips. During this time, the average speed and the magnitude of the average velocity of the ball are respectively',
    pair(sf(dist / t, 2), sf(Ppq / t, 2), MS), [pair(sf(dist / t, 2), '0', MS), pair(sf(Ppq * n / t, 2), sf(Ppq / t, 2), MS), pair(sf(Ppq / t, 2), sf(dist / t, 2), MS)], 'D',
    r'時間 $=2.5\times2.0=5.0$ s；距離 $=2.5\times(2\times0.60)=3.0$ m；位移 = PQ $=0.60$ m。平均速率 $=\dfrac{3.0}{5.0}=%s%s$，平均速度 $=\dfrac{0.60}{5.0}=%s%s$。A：誤以為回到 P；B：每次來回只計 0.60 m；C：倒轉。' % (sf(dist / t, 2), MSm, sf(Ppq / t, 2), MSm),
    r'Time $=2.5\times2.0=5.0$ s; distance $=2.5\times(2\times0.60)=3.0$ m; displacement = PQ $=0.60$ m. Average speed $=\dfrac{3.0}{5.0}=%s%s$, average velocity $=\dfrac{0.60}{5.0}=%s%s$. A: assumes back at P; B: only 0.60 m per round trip; C: swapped.' % (sf(dist / t, 2), MSm, sf(Ppq / t, 2), MSm)))
oz, oe = Q[-1]['opts_zh'], Q[-1]['opts_en']
assert Q[-1]['answer'] == 'D'

# =====================================================================
# SQ
# =====================================================================
# SQ1 易：直路 家—商店—公園
d1, d2 = 0.9, 1.5
dist, disp, t = d1 + d2, d2 - d1, 32 / 60
Q.append(sq(1,
    r'下圖顯示一條東西方向的直路。公園 K 在家 H 以西 0.6 km，商店 M 在 H 以東 0.9 km。一名學生由 H 出發，用 12 分鐘向東走到 M，然後立即用 20 分鐘向西走到 K。',
    r'The figure shows a straight road running east–west. Park K is 0.6 km west of home H and shop M is 0.9 km east of H. A student leaves H and walks east to M in 12 minutes, then immediately walks west to K in 20 minutes.',
    [P(2, 3, r'求學生由 H 至 K 走過的距離及位移。', r'Find the distance travelled and the displacement of the student from H to K.',
       r'距離 $=0.9+1.5=2.4$ km \quad 1A\\位移 $=0.6$ km 向西 \quad 1A',
       r'Distance $=0.9+1.5=2.4$ km \quad 1A\\Displacement $=0.6$ km due west \quad 1A', '1A+1A'),
     P(2, 3, r'求學生在整段路程的平均速率（以 %s 表示）。' % KH, r'Find the average speed of the student for the whole walk (in %s).' % KH,
       r'$t=12+20=32$ 分鐘 $=\dfrac{32}{60}$ h \quad 1M\\平均速率 $=\dfrac{2.4}{32/60}=%s%s$ \quad 1A' % (sf(dist / t, 2), KHm),
       r'$t=12+20=32$ min $=\dfrac{32}{60}$ h \quad 1M\\Average speed $=\dfrac{2.4}{32/60}=%s%s$ \quad 1A' % (sf(dist / t, 2), KHm), '1M+1A'),
     P(2, 3, r'求學生在整段路程的平均速度。', r'Find the average velocity of the student for the whole walk.',
       r'平均速度 $=\dfrac{0.6}{32/60}=%s%s$ \quad 1A\\方向向西 \quad 1A' % (sf(disp / t, 3), KHm),
       r'Average velocity $=\dfrac{0.6}{32/60}=%s%s$ \quad 1A\\due west \quad 1A' % (sf(disp / t, 3), KHm), '1A+1A')],
    **{'fig_zh': road([(0, 'K'), (2.4, 'H'), (6.0, 'M')], dims=[(0, 2.4, '0.6 km'), (2.4, 6.0, '0.9 km')], trips=[(2.4, 6.0, 0, ''), (6.0, 0, 1, '')], east='東'),
       'fig_en': road([(0, 'K'), (2.4, 'H'), (6.0, 'M')], dims=[(0, 2.4, '0.6 km'), (2.4, 6.0, '0.9 km')], trips=[(2.4, 6.0, 0, ''), (6.0, 0, 1, '')], east='east')}))

# SQ2 易：車速限制換算
v = 28 * 3.6
Q.append(sq(1,
    r'一條高速公路的車速限制為 110 %s。一輛貨車以 28 %s 的恆定速率在這條公路上行駛。' % (KH, MS),
    r'The speed limit of a highway is 110 %s. A lorry travels along the highway at a constant speed of 28 %s.' % (KH, MS),
    [P(2, 2, r'把貨車的速率換算為 %s，並判斷貨車有沒有超速。' % KH, r'Convert the speed of the lorry to %s and decide whether the lorry is speeding.' % KH,
       r'$28\times3.6=%s%s$ \quad 1A\\低於 110 %s，沒有超速 \quad 1A' % (sf(v, 3), KHm, KH),
       r'$28\times3.6=%s%s$ \quad 1A\\below 110 %s, so it is not speeding \quad 1A' % (sf(v, 3), KHm, KH), '1A+1A'),
     P(2, 3, r'求貨車行駛 5.6 km 所需的時間，以分鐘表示。', r'Find the time taken by the lorry to travel 5.6 km, in minutes.',
       r'$t=\dfrac{5600}{28}=200$ s \quad 1M\\$=%s$ 分鐘 \quad 1A' % sf(200 / 60, 3),
       r'$t=\dfrac{5600}{28}=200$ s \quad 1M\\$=%s$ min \quad 1A' % sf(200 / 60, 3), '1M+1A')]))

# SQ3 易：泳池 200 m
t = 125.0
Q.append(sq(1,
    r'在一個長 25 m 的泳池舉行的 200 m 自由泳比賽中，一名泳手由泳池的一端出發，用 2 分 05.0 秒完成比賽。',
    r'In a 200 m freestyle race held in a 25 m pool, a swimmer starts from one end of the pool and finishes the race in 2 min 05.0 s.',
    [P(1, 1, r'泳手要游多少個池長？', r'How many lengths of the pool does the swimmer swim?',
       r'$\dfrac{200}{25}=8$ 個池長 \quad 1A', r'$\dfrac{200}{25}=8$ lengths \quad 1A', '1A'),
     P(2, 2, r'求泳手的平均速率。', r'Find the average speed of the swimmer.',
       r'$t=2\times60+5.0=125.0$ s \quad 1M\\平均速率 $=\dfrac{200}{125.0}=%s%s$ \quad 1A' % (sf(200 / t, 3), MSm),
       r'$t=2\times60+5.0=125.0$ s \quad 1M\\Average speed $=\dfrac{200}{125.0}=%s%s$ \quad 1A' % (sf(200 / t, 3), MSm), '1M+1A'),
     P(2, 3, r'解釋為何泳手在整場比賽的平均速度為零。', r'Explain why the average velocity of the swimmer for the whole race is zero.',
       r'8 是雙數，泳手最後回到出發的一端 \quad 1\\位移為零，所以平均速度（位移 ÷ 時間）為零 \quad 1',
       r'8 is an even number, so the swimmer finishes at the starting end \quad 1\\The displacement is zero, so the average velocity (displacement ÷ time) is zero \quad 1', '1+1')]))

# SQ4 易：巴士時間表
Q.append(sq(1,
    r'一輛巴士沿一條直路由車站 A 經車站 B 駛往車站 C。下表是巴士的時間表。',
    r'A bus travels along a straight road from stop A through stop B to stop C. The table shows its timetable.',
    [P(2, 2, r'求巴士由 A 至 B 的平均速率（以 %s 表示）。' % KH, r'Find the average speed of the bus from A to B (in %s).' % KH,
       r'$t=10$ 分鐘 $=\dfrac{1}{6}$ h \quad 1M\\$v=\dfrac{4.5}{1/6}=27%s$ \quad 1A' % KHm,
       r'$t=10$ min $=\dfrac{1}{6}$ h \quad 1M\\$v=\dfrac{4.5}{1/6}=27%s$ \quad 1A' % KHm, '1M+1A'),
     P(2, 2, r'求巴士由 B 至 C 的平均速率。', r'Find the average speed of the bus from B to C.',
       r'距離 $=12.0-4.5=7.5$ km，$t=15$ 分鐘 $=0.25$ h \quad 1M\\$v=\dfrac{7.5}{0.25}=30%s$ \quad 1A' % KHm,
       r'Distance $=12.0-4.5=7.5$ km, $t=15$ min $=0.25$ h \quad 1M\\$v=\dfrac{7.5}{0.25}=30%s$ \quad 1A' % KHm, '1M+1A'),
     P(2, 2, r'求巴士由 A 開出至到達 C 的平均速率。', r'Find the average speed of the bus from leaving A to arriving at C.',
       r'$t=27$ 分鐘 $=0.45$ h（包括在 B 停站的 2 分鐘） \quad 1M\\$v=\dfrac{12.0}{0.45}=%s%s$ \quad 1A' % (sf(12 / 0.45, 3), KHm),
       r'$t=27$ min $=0.45$ h (including the 2-minute stop at B) \quad 1M\\$v=\dfrac{12.0}{0.45}=%s%s$ \quad 1A' % (sf(12 / 0.45, 3), KHm), '1M+1A')],
    **tabs([['車站', '與 A 的距離 / km', '到達時間', '開出時間'], ['A', '0', '—', '09:00'], ['B', '4.5', '09:10', '09:12'], ['C', '12.0', '09:27', '—']],
           [['Stop', 'Distance from A / km', 'Arrives', 'Departs'], ['A', '0', '—', '09:00'], ['B', '4.5', '09:10', '09:12'], ['C', '12.0', '09:27', '—']])))

# SQ5 易：長方形球場
a_, b_, t = 120, 50, 68
disp = math.hypot(a_, b_); ang = math.degrees(math.atan(b_ / a_))
rect = [(0, 0), (4.8, 0), (4.8, 2.0), (0, 2.0)]
Q.append(sq(1,
    r'圖中所示為一個長方形運動場 PQRS 的俯視圖，PQ = 120 m（向正東），QR = 50 m（向正北）。一名學生由 P 出發，沿邊緣跑到 Q，再跑到 R，共用了 68 s。',
    r'The figure shows the top view of a rectangular sports ground PQRS, where PQ = 120 m (due east) and QR = 50 m (due north). A student starts from P and runs along the edge to Q and then to R, taking 68 s in total.',
    [P(1, 1, r'求學生走過的距離。', r'Find the distance travelled by the student.',
       r'$120+50=170$ m \quad 1A', r'$120+50=170$ m \quad 1A', '1A'),
     P(3, 4, r'求學生由 P 至 R 的位移（大小及方向）。', r'Find the displacement of the student from P to R (magnitude and direction).',
       r'大小 $=\sqrt{120^2+50^2}$ \quad 1M\\$=%s$ m \quad 1A\\$\tan\theta=\dfrac{50}{120}$，$\theta=%s^\circ$，方向為東偏北 $%s^\circ$ \quad 1A' % (g(disp), sf(ang, 3), sf(ang, 3)),
       r'Magnitude $=\sqrt{120^2+50^2}$ \quad 1M\\$=%s$ m \quad 1A\\$\tan\theta=\dfrac{50}{120}$, $\theta=%s^\circ$: $%s^\circ$ north of east \quad 1A' % (g(disp), sf(ang, 3), sf(ang, 3)), '1M+1A+1A'),
     P(2, 2, r'求學生的平均速率及平均速度的大小。', r'Find the average speed and the magnitude of the average velocity of the student.',
       r'平均速率 $=\dfrac{170}{68}=%s%s$ \quad 1A\\平均速度 $=\dfrac{130}{68}=%s%s$ \quad 1A' % (sf(170 / t, 3), MSm, sf(disp / t, 3), MSm),
       r'Average speed $=\dfrac{170}{68}=%s%s$ \quad 1A\\Average velocity $=\dfrac{130}{68}=%s%s$ \quad 1A' % (sf(170 / t, 3), MSm, sf(disp / t, 3), MSm), '1A+1A')],
    fig=poly([(0, 0), (4.8, 0), (4.8, 2.0)], {(0, 0): ('P', 'below left'), (4.8, 0): ('Q', 'below right'), (4.8, 2.0): ('R', 'above right'), (0, 2.0): ('S', 'above left')},
             [(2.4, 0, '120 m', 'below'), (4.8, 1.0, '50 m', 'right')], outline=rect)))
assert g(disp) == '130'

# SQ6 易：升降機
dist, disp, t = 60 + 36, 24, 24 + 6 + 16
Q.append(sq(1,
    r'圖中所示為一座大廈的側視圖。20 樓及 8 樓分別在地面以上 60 m 及 24 m。一部升降機用 24 s 由地面升到 20 樓，停留 6 s，再用 16 s 下降到 8 樓。取向上為正。',
    r'The figure shows the side view of a building. The 20th floor and the 8th floor are 60 m and 24 m above the ground respectively. A lift rises from the ground to the 20th floor in 24 s, stops for 6 s, and then descends to the 8th floor in 16 s. Take upwards as positive.',
    [P(1, 1, r'求升降機在這 46 s 內走過的距離。', r'Find the distance travelled by the lift in these 46 s.',
       r'$60+(60-24)=96$ m \quad 1A', r'$60+(60-24)=96$ m \quad 1A', '1A'),
     P(1, 1, r'求升降機在這 46 s 內的位移。', r'Find the displacement of the lift in these 46 s.',
       r'$+24$ m（即向上 24 m） \quad 1A', r'$+24$ m (i.e. 24 m upwards) \quad 1A', '1A'),
     P(2, 3, r'求升降機在這 46 s 內的平均速率及平均速度。', r'Find the average speed and the average velocity of the lift in these 46 s.',
       r'平均速率 $=\dfrac{96}{46}=%s%s$ \quad 1A\\平均速度 $=\dfrac{+24}{46}=+%s%s$（向上） \quad 1A' % (sf(dist / t, 3), MSm, sf(disp / t, 3), MSm),
       r'Average speed $=\dfrac{96}{46}=%s%s$ \quad 1A\\Average velocity $=\dfrac{+24}{46}=+%s%s$ (upwards) \quad 1A' % (sf(dist / t, 3), MSm, sf(disp / t, 3), MSm), '1A+1A'),
     P(1, 2, r'若升降機其後再用 16 s 由 8 樓下降到地面，整段運動（共 62 s）的平均速度是多少？', r'If the lift then descends from the 8th floor to the ground in another 16 s, what is the average velocity for the whole motion (62 s in total)?',
       r'回到地面，位移為零，平均速度 $=0$ \quad 1A', r'It is back on the ground, so the displacement is zero and the average velocity $=0$ \quad 1A', '1A')],
    fig_zh=lift('zh', [(1.0, '20 樓', '60 m'), (0.4, '8 樓', '24 m')]), fig_en=lift('en', [(1.0, '20/F', '60 m'), (0.4, '8/F', '24 m')])))

# SQ7 易：單車連休息
t1, t2 = 15 / 20, 10 / 15
tt = t1 + 0.25 + t2
va = 25 / tt
Q.append(sq(1,
    r'一名單車手先以 20 %s 的平均速率踏 15 km，休息 15 分鐘後，再以 15 %s 的平均速率踏 10 km。' % (KH, KH),
    r'A cyclist first rides 15 km at an average speed of 20 %s. After a 15-minute rest, he rides another 10 km at an average speed of 15 %s.' % (KH, KH),
    [P(2, 3, r'求兩段踏單車所用的時間。', r'Find the time taken for each of the two rides.',
       r'第一段：$\dfrac{15}{20}=0.75$ h（45 分鐘） \quad 1A\\第二段：$\dfrac{10}{15}=0.667$ h（40 分鐘） \quad 1A',
       r'First ride: $\dfrac{15}{20}=0.75$ h (45 min) \quad 1A\\Second ride: $\dfrac{10}{15}=0.667$ h (40 min) \quad 1A', '1A+1A'),
     P(2, 3, r'求單車手在整段行程（包括休息時間）的平均速率。', r'Find the average speed of the cyclist for the whole trip (including the rest).',
       r'總時間 $=45+15+40=100$ 分鐘 $=\dfrac{5}{3}$ h \quad 1M\\平均速率 $=\dfrac{25}{5/3}=%s%s$ \quad 1A' % (g(va), KHm),
       r'Total time $=45+15+40=100$ min $=\dfrac{5}{3}$ h \quad 1M\\Average speed $=\dfrac{25}{5/3}=%s%s$ \quad 1A' % (g(va), KHm), '1M+1A'),
     P(2, 3, r'一名同學說平均速率是 $\dfrac{20+15}{2}=17.5$ %s。指出他的兩個錯誤。' % KH, r'A classmate says that the average speed is $\dfrac{20+15}{2}=17.5$ %s. Point out his two mistakes.' % KH,
       r'兩段所用時間不同（距離也不同），不可以直接把速率平均 \quad 1\\他沒有計及休息的 15 分鐘 \quad 1',
       r'The two rides take different times (and cover different distances), so the speeds cannot simply be averaged \quad 1\\He ignored the 15-minute rest \quad 1', '1+1')]))
assert abs(va - 15) < 1e-9

# SQ8 易：10 km 跑步
v = 10000 / 3000
Q.append(sq(1,
    r'一名跑手用 50 分鐘跑完 10 km 的賽事。',
    r'A runner finishes a 10 km race in 50 minutes.',
    [P(2, 2, r'求跑手的平均速率，以 %s 表示。' % MS, r'Find the average speed of the runner in %s.' % MS,
       r'$t=50\times60=3000$ s \quad 1M\\$v=\dfrac{10000}{3000}=%s%s$ \quad 1A' % (sf(v, 3), MSm),
       r'$t=50\times60=3000$ s \quad 1M\\$v=\dfrac{10000}{3000}=%s%s$ \quad 1A' % (sf(v, 3), MSm), '1M+1A'),
     P(1, 1, r'把 (a) 的答案換算為 %s。' % KH, r'Convert the answer to (a) into %s.' % KH,
       r'$\dfrac{10}{3}\times3.6=12%s$ \quad 1A' % KHm, r'$\dfrac{10}{3}\times3.6=12%s$ \quad 1A' % KHm, '1A'),
     P(2, 2, r'若跑手以相同的平均速率跑 21.1 km 的半馬拉松，估計所需時間（以小時及分鐘表示）。', r'If the runner runs a 21.1 km half marathon at the same average speed, estimate the time needed (in hours and minutes).',
       r'$t=\dfrac{21.1}{12}=%s$ h \quad 1M\\$0.758\times60\approx45.5$ 分鐘，約 1 小時 46 分鐘（答 1 小時 45 分鐘亦可） \quad 1A' % sf(21.1 / 12, 3),
       r'$t=\dfrac{21.1}{12}=%s$ h \quad 1M\\$0.758\times60\approx45.5$ min, about 1 h 46 min (1 h 45 min also accepted) \quad 1A' % sf(21.1 / 12, 3), '1M+1A'),
     P(1, 2, r'跑手在比賽中每一刻的速率是否都等於 (a) 的答案？解釋你的答案。', r'Was the speed of the runner at every instant of the race equal to the answer to (a)? Explain your answer.',
       r'不一定；(a) 是平均速率（總距離 ÷ 總時間），跑手的瞬時速率可以時快時慢 \quad 1',
       r'Not necessarily; (a) is the average speed (total distance ÷ total time). The instantaneous speed may be higher or lower at different times \quad 1', '1')]))

# SQ9 易：手機地圖
t = 15 * 60
Q.append(sq(1,
    r'一名學生由家步行到港鐵站，用了 15 分鐘。手機地圖顯示他所走的路線長 1.2 km，而家與港鐵站的直線距離是 0.80 km。',
    r'A student walks from home to an MTR station in 15 minutes. A map app on his phone shows that the route he walked is 1.2 km long, while the straight-line distance between his home and the station is 0.80 km.',
    [P(2, 2, r'求學生的平均速率，以 %s 表示。' % MS, r'Find the average speed of the student in %s.' % MS,
       r'$t=15\times60=900$ s \quad 1M\\平均速率 $=\dfrac{1200}{900}=%s%s$ \quad 1A' % (sf(1200 / t, 3), MSm),
       r'$t=15\times60=900$ s \quad 1M\\Average speed $=\dfrac{1200}{900}=%s%s$ \quad 1A' % (sf(1200 / t, 3), MSm), '1M+1A'),
     P(1, 2, r'求學生的平均速度的大小。', r'Find the magnitude of the average velocity of the student.',
       r'$\dfrac{800}{900}=%s%s$ \quad 1A' % (sf(800 / t, 3), MSm), r'$\dfrac{800}{900}=%s%s$ \quad 1A' % (sf(800 / t, 3), MSm), '1A'),
     P(2, 3, r'解釋為何 (a) 和 (b) 的答案不同。要完整描述平均速度，還需要甚麼資料？', r'Explain why the answers to (a) and (b) are different. What further information is needed to describe the average velocity completely?',
       r'平均速率用路線的總長度（距離），平均速度用直線位移；路線不是直線，所以距離大於位移的大小 \quad 1\\還需要位移的方向（港鐵站相對家的方向） \quad 1',
       r'Average speed uses the length of the route (distance) while average velocity uses the straight-line displacement; the route is not straight, so the distance is larger \quad 1\\The direction of the displacement (direction of the station from home) is needed \quad 1', '1+1')]))

# ---------------- SQ 中 ----------------
# SQ10 中：火車過隧道
v = 90 / 3.6
Q.append(sq(2,
    r'一列長 200 m 的火車以 90 %s 的恆定速率駛向一條長 1.0 km 的直隧道，如圖所示。' % KH,
    r'A train 200 m long approaches a straight tunnel 1.0 km long at a constant speed of 90 %s, as shown.' % KH,
    [P(1, 1, r'把火車的速率換算為 %s。' % MS, r'Convert the speed of the train to %s.' % MS,
       r'$\dfrac{90}{3.6}=25%s$ \quad 1A' % MSm, r'$\dfrac{90}{3.6}=25%s$ \quad 1A' % MSm, '1A'),
     P(2, 3, r'求由火車車頭進入隧道至車尾離開隧道所需的時間。', r'Find the time from the moment the front of the train enters the tunnel to the moment its rear leaves.',
       r'車頭要走 $1000+200=1200$ m \quad 1M\\$t=\dfrac{1200}{25}=%s$ s \quad 1A' % g(1200 / v),
       r'The front travels $1000+200=1200$ m \quad 1M\\$t=\dfrac{1200}{25}=%s$ s \quad 1A' % g(1200 / v), '1M+1A'),
     P(2, 3, r'求整列火車完全在隧道內的時間。', r'Find the time for which the whole train is completely inside the tunnel.',
       r'由車尾進入至車頭離開，車頭走 $1000-200=800$ m \quad 1M\\$t=\dfrac{800}{25}=%s$ s \quad 1A' % g(800 / v),
       r'From the rear entering to the front leaving, the front travels $1000-200=800$ m \quad 1M\\$t=\dfrac{800}{25}=%s$ s \quad 1A' % g(800 / v), '1M+1A')],
    **figs(tunnel)))

# SQ11 中：上山落山
d = 3.6
t1, t2 = d / 4.0, d / 6.0
va = 2 * d / (t1 + t2)
Q.append(sq(2,
    r'一名行山人士沿一條長 3.6 km 的山徑以 4.0 %s 的平均速率上山，到達山頂後立即沿同一山徑以 6.0 %s 的平均速率落山。' % (KH, KH),
    r'A hiker walks up a 3.6 km trail at an average speed of 4.0 %s. On reaching the top, he immediately walks down the same trail at an average speed of 6.0 %s.' % (KH, KH),
    [P(2, 3, r'求整段來回行程所需的時間。', r'Find the time taken for the whole round trip.',
       r'上山 $\dfrac{3.6}{4.0}=0.9$ h，落山 $\dfrac{3.6}{6.0}=0.6$ h \quad 1M\\共 1.5 h \quad 1A',
       r'Up: $\dfrac{3.6}{4.0}=0.9$ h; down: $\dfrac{3.6}{6.0}=0.6$ h \quad 1M\\Total 1.5 h \quad 1A', '1M+1A'),
     P(2, 2, r'求行山人士在整段行程的平均速率。', r'Find the average speed of the hiker for the whole trip.',
       r'平均速率 $=\dfrac{2\times3.6}{1.5}$ \quad 1M\\$=%s%s$ \quad 1A' % (sf(va, 2), KHm),
       r'Average speed $=\dfrac{2\times3.6}{1.5}$ \quad 1M\\$=%s%s$ \quad 1A' % (sf(va, 2), KHm), '1M+1A'),
     P(2, 3, r'解釋為何 (b) 的答案小於 $\dfrac{4.0+6.0}{2}=5.0$ %s。' % KH, r'Explain why the answer to (b) is smaller than $\dfrac{4.0+6.0}{2}=5.0$ %s.' % KH,
       r'兩段距離相同，但以較慢速率上山所用的時間較長 \quad 1\\以較慢速率行走的時間佔總時間較多，所以平均速率偏向較慢的 4.0 %s \quad 1' % KH,
       r'The two parts have equal distances, but the slower uphill part takes a longer time \quad 1\\More of the total time is spent at the slower speed, so the average speed is closer to 4.0 %s \quad 1' % KH, '1+1')]))

# SQ12 中：方格地圖
path = [(0, 0), (0, 4), (5, 4), (5, 1)]
disp = math.hypot(5, 1); ang = math.degrees(math.atan(1 / 5))
Q.append(sq(2,
    r'一名定向越野參加者由 O 出發，依次到達檢查站 A、B 和 C，路線如圖所示。圖中每一小格代表 1 km × 1 km。他由 O 至 A 用了 20 分鐘，A 至 B 用了 25 分鐘，B 至 C 用了 15 分鐘。',
    r'An orienteering participant starts from O and reaches checkpoints A, B and C in turn along the route shown. Each small square represents 1 km × 1 km. He takes 20 minutes from O to A, 25 minutes from A to B and 15 minutes from B to C.',
    [P(1, 1, r'求他由 O 至 C 走過的距離。', r'Find the distance he travels from O to C.',
       r'$4+5+3=12$ km \quad 1A', r'$4+5+3=12$ km \quad 1A', '1A'),
     P(3, 4, r'求他由 O 至 C 的位移（大小及方向）。', r'Find his displacement from O to C (magnitude and direction).',
       r'C 在 O 以東 5 km、以北 1 km \quad 1M\\大小 $=\sqrt{5^2+1^2}=%s$ km \quad 1A\\$\tan\theta=\dfrac{1}{5}$，方向為東偏北 $%s^\circ$ \quad 1A' % (sf(disp, 3), sf(ang, 3)),
       r'C is 5 km east and 1 km north of O \quad 1M\\Magnitude $=\sqrt{5^2+1^2}=%s$ km \quad 1A\\$\tan\theta=\dfrac{1}{5}$: $%s^\circ$ north of east \quad 1A' % (sf(disp, 3), sf(ang, 3)), '1M+1A+1A'),
     P(1, 1, r'求他的平均速率。', r'Find his average speed.',
       r'總時間 60 分鐘 $=1$ h，平均速率 $=12%s$ \quad 1A' % KHm, r'Total time 60 min $=1$ h, average speed $=12%s$ \quad 1A' % KHm, '1A'),
     P(2, 2, r'求他的平均速度。', r'Find his average velocity.',
       r'$\dfrac{%s}{1}=%s%s$ \quad 1A\\方向為東偏北 $%s^\circ$ \quad 1A' % (sf(disp, 3), sf(disp, 3), KHm, sf(ang, 3)),
       r'$\dfrac{%s}{1}=%s%s$ \quad 1A\\$%s^\circ$ north of east \quad 1A' % (sf(disp, 3), sf(disp, 3), KHm, sf(ang, 3)), '1A+1A')],
    fig=grid(6, 5, path, {(0, 0): ('O', 'below left'), (0, 4): ('A', 'above left'), (5, 4): ('B', 'above right'), (5, 1): ('C', 'below right')}, '')))

# SQ13 中：區間測速
t = 2 * 60 + 45
v = 3600 / t
Q.append(sq(2,
    r'一條直路上裝有兩部相距 3.6 km 的測速攝影機 X 和 Y，用來量度汽車在 X、Y 之間的平均速率。該路段的車速限制為 70 %s。一輛汽車在 14:20:05 經過 X，在 14:22:50 經過 Y。' % KH,
    r'Two speed cameras X and Y, 3.6 km apart, are installed on a straight road to measure the average speed of cars between X and Y. The speed limit of this section is 70 %s. A car passes X at 14:20:05 and passes Y at 14:22:50.' % KH,
    [P(3, 3, r'求汽車在 X、Y 之間的平均速率，以 %s 表示。' % KH, r'Find the average speed of the car between X and Y in %s.' % KH,
       r'$t=2$ 分 45 秒 $=165$ s \quad 1A\\$v=\dfrac{3600}{165}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm),
       r'$t=2$ min 45 s $=165$ s \quad 1A\\$v=\dfrac{3600}{165}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (sf(v, 3), MSm, sf(v * 3.6, 3), KHm), '1A+1M+1A'),
     P(1, 1, r'這輛汽車有沒有超速？', r'Was this car speeding?', r'有，平均速率已超過 70 %s \quad 1A' % KH, r'Yes, its average speed exceeds 70 %s \quad 1A' % KH, '1A'),
     P(2, 3, r'另一輛汽車在 X、Y 之間的平均速率是 65 %s。一名學生說這輛汽車在 X、Y 之間必定沒有超速。你是否同意？解釋你的答案。' % KH,
       r'Another car has an average speed of 65 %s between X and Y. A student says that this car must not have been speeding between X and Y. Do you agree? Explain your answer.' % KH,
       r'不同意 \quad 1\\平均速率是總距離 ÷ 總時間；汽車可以在某段時間以高於 70 %s 行駛，在其他時間較慢，平均仍可低於 70 %s \quad 1' % (KH, KH),
       r'Disagree \quad 1\\Average speed is total distance ÷ total time; the car may travel above 70 %s for part of the time and slower at other times, giving an average below 70 %s \quad 1' % (KH, KH), '1+1')],
    fig_zh=road([(0, '攝影機 X'), (7.0, '攝影機 Y')], dims=[(0, 7.0, '3.6 km')], trips=[(0.6, 6.4, 0, '汽車行駛方向')]),
    fig_en=road([(0, 'camera X'), (7.0, 'camera Y')], dims=[(0, 7.0, '3.6 km')], trips=[(0.6, 6.4, 0, 'direction of the car')])))

# SQ14 中：圓形跑道 3/4 圈
r, t = 40, 45
dist = 0.75 * 2 * math.pi * r
disp = math.sqrt(2) * r
Q.append(sq(2,
    r'圖中所示為一條半徑 40 m 的圓形單車徑（俯視圖），O 為圓心，P 在 O 的正東，Q 在 O 的正南。一名單車手由 P 出發，沿逆時針方向踏了四分之三圈到達 Q，用了 45 s。',
    r'The figure shows the top view of a circular cycling track of radius 40 m with centre O. P is due east of O and Q is due south of O. A cyclist starts from P and rides anticlockwise for three-quarters of a lap to Q in 45 s.',
    [P(1, 2, r'求單車手走過的距離。', r'Find the distance travelled by the cyclist.',
       r'$\dfrac{3}{4}\times2\pi(40)=%s$ m \quad 1A' % sf(dist, 3), r'$\dfrac{3}{4}\times2\pi(40)=%s$ m \quad 1A' % sf(dist, 3), '1A'),
     P(2, 3, r'求單車手由 P 至 Q 的位移（大小及方向）。', r'Find the displacement of the cyclist from P to Q (magnitude and direction).',
       r'大小 $=\sqrt{40^2+40^2}=%s$ m \quad 1A\\方向為西南（南偏西 $45^\circ$） \quad 1A' % sf(disp, 3),
       r'Magnitude $=\sqrt{40^2+40^2}=%s$ m \quad 1A\\Direction: south-west (S45$^\circ$W) \quad 1A' % sf(disp, 3), '1A+1A'),
     P(3, 3, r'求單車手由 P 至 Q 的平均速率及平均速度的大小。由此說明為何兩者不相等。', r'Find the average speed and the magnitude of the average velocity of the cyclist from P to Q. Hence explain why they are not equal.',
       r'平均速率 $=\dfrac{%s}{45}=%s%s$ \quad 1A\\平均速度 $=\dfrac{%s}{45}=%s%s$ \quad 1A\\沿曲線運動時，距離大於位移的大小 \quad 1' % (sf(dist, 3), sf(dist / t, 3), MSm, sf(disp, 3), sf(disp / t, 3), MSm),
       r'Average speed $=\dfrac{%s}{45}=%s%s$ \quad 1A\\Average velocity $=\dfrac{%s}{45}=%s%s$ \quad 1A\\Along a curved path the distance is greater than the magnitude of the displacement \quad 1' % (sf(dist, 3), sf(dist / t, 3), MSm, sf(disp, 3), sf(disp / t, 3), MSm), '1A+1A+1')],
    fig=track(40, 0, 270, 'P', 'Q', rlab=('40 m', 145),
              extra=r'\draw[%s,thick] (2.5,0.9) -- ++(0,0.8) node[above] {N};' % AR)))

# SQ15 中：趕巴士
vs, D, delay, vb, wait = 1.5, 900, 360, 10, 20
ts = D / vs; tb = delay + D / vb
Q.append(sq(2,
    r'一名學生在時間 $t=0$ 由家 H 出發，以 1.5 %s 的恆定速率沿直路步行到 900 m 外的巴士站 S。在 $t=6.0$ 分鐘，一輛巴士以 10 %s 的恆定速率沿同一方向駛經 H，駛往 S。巴士到達 S 後停站 20 s 才開走。' % (MS, MS),
    r'At time $t=0$, a student leaves home H and walks along a straight road at a constant speed of 1.5 %s to bus stop S, 900 m away. At $t=6.0$ min, a bus passes H at a constant speed of 10 %s in the same direction, heading for S. The bus stops at S for 20 s before leaving.' % (MS, MS),
    [P(1, 1, r'學生在甚麼時間到達 S？', r'At what time does the student reach S?',
       r'$t=\dfrac{900}{1.5}=%s$ s（10 分鐘） \quad 1A' % g(ts), r'$t=\dfrac{900}{1.5}=%s$ s (10 min) \quad 1A' % g(ts), '1A'),
     P(2, 2, r'巴士在甚麼時間到達 S？', r'At what time does the bus reach S?',
       r'巴士由 H 到 S 需 $\dfrac{900}{10}=90$ s \quad 1M\\到達時間 $t=360+90=%s$ s \quad 1A' % g(tb),
       r'The bus takes $\dfrac{900}{10}=90$ s from H to S \quad 1M\\It arrives at $t=360+90=%s$ s \quad 1A' % g(tb), '1M+1A'),
     P(1, 2, r'學生能否趕上這班巴士？解釋你的答案。', r'Can the student catch this bus? Explain your answer.',
       r'不能；巴士在 $t=%s$ s 開走，學生在 $t=%s$ s 才到達 \quad 1A' % (g(tb + wait), g(ts)),
       r'No; the bus leaves at $t=%s$ s but the student arrives only at $t=%s$ s \quad 1A' % (g(tb + wait), g(ts)), '1A'),
     P(2, 2, r'學生最少要以多大的平均速率步行，才能趕上這班巴士？', r'What is the minimum average speed at which the student must walk to catch this bus?',
       r'要在 $t=%s$ s 或之前到達 \quad 1M\\$v=\dfrac{900}{%s}=%s%s$ \quad 1A' % (g(tb + wait), g(tb + wait), sf(D / (tb + wait), 3), MSm),
       r'He must arrive by $t=%s$ s \quad 1M\\$v=\dfrac{900}{%s}=%s%s$ \quad 1A' % (g(tb + wait), g(tb + wait), sf(D / (tb + wait), 3), MSm), '1M+1A')],
    fig_zh=road([(0, 'H'), (7.0, 'S')], dims=[(0, 7.0, '900 m')]),
    fig_en=road([(0, 'H'), (7.0, 'S')], dims=[(0, 7.0, '900 m')])))

# SQ16 中：位置表
tt = [0, 2, 4, 6, 8]
xx = [0, 1.6, 3.0, 2.0, -0.4]
Q.append(sq(2,
    r'一輛玩具車沿一條東西方向的直軌道運動，取向東為正。下表顯示玩具車在不同時刻相對起點 O 的位置（正值表示在 O 以東）。已知玩具車只在 $t=4$ s 時改變一次運動方向。',
    r'A toy car moves along a straight track running east–west. Take east as positive. The table shows the position of the car relative to the starting point O at different times (positive values mean east of O). The car changes its direction of motion only once, at $t=4$ s.',
    [P(2, 2, r'求玩具車在 0 至 4 s 內的平均速度。', r'Find the average velocity of the car from 0 to 4 s.',
       r'$\dfrac{3.0-0}{4}$ \quad 1M\\$=0.75%s$ 向東 \quad 1A' % MSm, r'$\dfrac{3.0-0}{4}$ \quad 1M\\$=0.75%s$ east \quad 1A' % MSm, '1M+1A'),
     P(2, 2, r'求玩具車在 4 s 至 8 s 內的平均速度。', r'Find the average velocity of the car from 4 s to 8 s.',
       r'$\dfrac{-0.4-3.0}{4}=-0.85%s$ \quad 1M\\即 $0.85%s$ 向西 \quad 1A' % (MSm, MSm), r'$\dfrac{-0.4-3.0}{4}=-0.85%s$ \quad 1M\\i.e. $0.85%s$ west \quad 1A' % (MSm, MSm), '1M+1A'),
     P(2, 3, r'求玩具車在 0 至 8 s 內走過的距離及平均速率。', r'Find the distance travelled and the average speed of the car from 0 to 8 s.',
       r'距離 $=3.0+3.4=6.4$ m \quad 1A\\平均速率 $=\dfrac{6.4}{8}=0.80%s$ \quad 1A' % MSm,
       r'Distance $=3.0+3.4=6.4$ m \quad 1A\\Average speed $=\dfrac{6.4}{8}=0.80%s$ \quad 1A' % MSm, '1A+1A'),
     P(1, 2, r'求玩具車在 0 至 8 s 內的平均速度。', r'Find the average velocity of the car from 0 to 8 s.',
       r'$\dfrac{-0.4}{8}=-0.05%s$，即 $0.05%s$ 向西 \quad 1A' % (MSm, MSm), r'$\dfrac{-0.4}{8}=-0.05%s$, i.e. $0.05%s$ west \quad 1A' % (MSm, MSm), '1A')],
    **tabs([['時間 $t$ / s'] + [str(x) for x in tt], ['位置 / m'] + ['0', '+1.6', '+3.0', '+2.0', '−0.4']],
           [['Time $t$ / s'] + [str(x) for x in tt], ['Position / m'] + ['0', '+1.6', '+3.0', '+2.0', '−0.4']])))

# SQ17 中：送貨計劃
t12 = (2.5 + 4.0) / 15 * 60
tleft = 45 - t12 - 10
Q.append(sq(2,
    r'一名速遞員要在 45 分鐘內騎單車完成三段送貨路程，各段距離如下表。他在第一個及第二個送貨點各停留 5 分鐘。首兩段路程的平均速率是 15 %s。' % KH,
    r'A courier has to complete three delivery legs by bicycle within 45 minutes. The distances are shown in the table. He stays 5 minutes at each of the first and second drop-off points. His average speed for the first two legs is 15 %s.' % KH,
    [P(2, 2, r'求首兩段路程所需的時間，以分鐘表示。', r'Find the time taken for the first two legs, in minutes.',
       r'$t=\dfrac{2.5+4.0}{15}=%s$ h \quad 1M\\$=%s$ 分鐘 \quad 1A' % (sf(6.5 / 15, 3), g(t12)),
       r'$t=\dfrac{2.5+4.0}{15}=%s$ h \quad 1M\\$=%s$ min \quad 1A' % (sf(6.5 / 15, 3), g(t12)), '1M+1A'),
     P(1, 1, r'第三段路程最多可用多少時間？', r'What is the maximum time available for the third leg?',
       r'$45-%s-2\times5=%s$ 分鐘 \quad 1A' % (g(t12), g(tleft)), r'$45-%s-2\times5=%s$ min \quad 1A' % (g(t12), g(tleft)), '1A'),
     P(2, 2, r'求第三段路程所需的最低平均速率。', r'Find the minimum average speed needed for the third leg.',
       r'$v=\dfrac{1.5}{%s/60}$ \quad 1M\\$=%s%s$ \quad 1A' % (g(tleft), g(1.5 / (tleft / 60)), KHm),
       r'$v=\dfrac{1.5}{%s/60}$ \quad 1M\\$=%s%s$ \quad 1A' % (g(tleft), g(1.5 / (tleft / 60)), KHm), '1M+1A')],
    **tabs([['路程', '第一段', '第二段', '第三段'], ['距離 / km', '2.5', '4.0', '1.5']],
           [['Leg', '1st', '2nd', '3rd'], ['Distance / km', '2.5', '4.0', '1.5']])))
assert g(t12) == '26' and g(tleft) == '9'

# SQ18 中：天台無人機
dist, disp, t = 50 + 75, 50 - 75, 20 + 15 + 25
Q.append(sq(2,
    r'一部無人機由大廈天台起飛，用 20 s 豎直上升 50 m，懸停 15 s，再用 25 s 豎直下降 75 m，停在天台以下的一個平台上。取向上為正。',
    r'A drone takes off from the rooftop of a building. It rises vertically 50 m in 20 s, hovers for 15 s, and then descends vertically 75 m in 25 s, stopping on a platform below the rooftop. Take upwards as positive.',
    [P(1, 1, r'求無人機在整段運動走過的距離。', r'Find the distance travelled by the drone in the whole motion.',
       r'$50+75=125$ m \quad 1A', r'$50+75=125$ m \quad 1A', '1A'),
     P(2, 2, r'求無人機在整段運動的位移，並說明其意義。', r'Find the displacement of the drone in the whole motion and state its meaning.',
       r'位移 $=+50+(-75)=-25$ m \quad 1A\\即無人機最後在天台以下 25 m \quad 1A',
       r'Displacement $=+50+(-75)=-25$ m \quad 1A\\i.e. the drone ends 25 m below the rooftop \quad 1A', '1A+1A'),
     P(1, 1, r'求無人機的平均速率。', r'Find the average speed of the drone.',
       r'$\dfrac{125}{60}=%s%s$ \quad 1A' % (sf(dist / t, 3), MSm), r'$\dfrac{125}{60}=%s%s$ \quad 1A' % (sf(dist / t, 3), MSm), '1A'),
     P(2, 2, r'求無人機的平均速度。', r'Find the average velocity of the drone.',
       r'$\dfrac{-25}{60}$ \quad 1M\\$=-%s%s$（即 %s %s 向下） \quad 1A' % (sf(-disp / t, 3), MSm, sf(-disp / t, 3), MS),
       r'$\dfrac{-25}{60}$ \quad 1M\\$=-%s%s$ (i.e. %s %s downwards) \quad 1A' % (sf(-disp / t, 3), MSm, sf(-disp / t, 3), MS), '1M+1A')]))

# SQ19 中：行山 N 後 E（方格每格 0.5 km）
disp = math.hypot(2.0, 1.5); ang = math.degrees(math.atan(1.5 / 2.0)); t = 50 / 60
Q.append(sq(2,
    r'一名行山人士由營地 O 出發，先向正北行 2.0 km 到 A，再向正東行 1.5 km 到 B，共用了 50 分鐘，路線如圖所示。圖中每一小格代表 0.5 km × 0.5 km。',
    r'A hiker leaves camp O and walks 2.0 km due north to A and then 1.5 km due east to B, taking 50 minutes in total, as shown. Each small square represents 0.5 km × 0.5 km.',
    [P(3, 4, r'求行山人士由 O 至 B 的位移（大小及方向）。', r'Find the displacement of the hiker from O to B (magnitude and direction).',
       r'大小 $=\sqrt{2.0^2+1.5^2}$ \quad 1M\\$=%s$ km \quad 1A\\$\tan\theta=\dfrac{1.5}{2.0}$，方向為北偏東 $%s^\circ$（N%s$^\circ$E） \quad 1A' % (sf(disp, 2), sf(ang, 3), sf(ang, 3)),
       r'Magnitude $=\sqrt{2.0^2+1.5^2}$ \quad 1M\\$=%s$ km \quad 1A\\$\tan\theta=\dfrac{1.5}{2.0}$: N%s$^\circ$E \quad 1A' % (sf(disp, 2), sf(ang, 3)), '1M+1A+1A'),
     P(1, 2, r'求行山人士的平均速率。', r'Find the average speed of the hiker.',
       r'$\dfrac{3.5}{50/60}=%s%s$ \quad 1A' % (sf(3.5 / t, 2), KHm), r'$\dfrac{3.5}{50/60}=%s%s$ \quad 1A' % (sf(3.5 / t, 2), KHm), '1A'),
     P(2, 2, r'求行山人士的平均速度。', r'Find the average velocity of the hiker.',
       r'$\dfrac{2.5}{50/60}=%s%s$ \quad 1A\\方向 N%s$^\circ$E \quad 1A' % (sf(disp / t, 2), KHm, sf(ang, 3)),
       r'$\dfrac{2.5}{50/60}=%s%s$ \quad 1A\\direction N%s$^\circ$E \quad 1A' % (sf(disp / t, 2), KHm, sf(ang, 3)), '1A+1A')],
    fig=grid(4, 5, [(0, 0), (0, 4), (3, 4)], {(0, 0): ('O', 'below left'), (0, 4): ('A', 'above left'), (3, 4): ('B', 'above right')}, '', s=0.6)))

# SQ20 中：400 m 分段時間
sp = [11.8, 11.2, 12.0, 13.0]
T4 = sum(sp)
Q.append(sq(2,
    r'一名運動員在一條 400 m 的跑道上跑了剛好一圈，起點與終點在同一位置。下表顯示他每 100 m 所用的時間。',
    r'An athlete runs exactly one lap of a 400 m track; the start and the finish are at the same position. The table shows the time he takes for each 100 m.',
    [P(2, 2, r'求他跑 400 m 的總時間及平均速率。', r'Find his total time for the 400 m and his average speed.',
       r'總時間 $=11.8+11.2+12.0+13.0=%s$ s \quad 1A\\平均速率 $=\dfrac{400}{%s}=%s%s$ \quad 1A' % (sf(T4, 3), sf(T4, 3), sf(400 / T4, 3), MSm),
       r'Total time $=11.8+11.2+12.0+13.0=%s$ s \quad 1A\\Average speed $=\dfrac{400}{%s}=%s%s$ \quad 1A' % (sf(T4, 3), sf(T4, 3), sf(400 / T4, 3), MSm), '1A+1A'),
     P(2, 2, r'哪一個 100 m 他跑得最快？求他在該 100 m 的平均速率。', r'In which 100 m does he run the fastest? Find his average speed in that 100 m.',
       r'第二個 100 m（用時最短） \quad 1A\\$\dfrac{100}{11.2}=%s%s$ \quad 1A' % (sf(100 / 11.2, 3), MSm),
       r'The second 100 m (shortest time) \quad 1A\\$\dfrac{100}{11.2}=%s%s$ \quad 1A' % (sf(100 / 11.2, 3), MSm), '1A+1A'),
     P(1, 1, r'他跑完 400 m 的平均速度是多少？', r'What is his average velocity for the 400 m?',
       r'零（終點即起點，位移為零） \quad 1A', r'Zero (he finishes where he started; displacement is zero) \quad 1A', '1A')],
    **tabs([['路段', '第 1 個 100 m', '第 2 個 100 m', '第 3 個 100 m', '第 4 個 100 m'], ['時間 / s'] + [sf(x, 3) for x in sp]],
           [['Section', '1st 100 m', '2nd 100 m', '3rd 100 m', '4th 100 m'], ['Time / s'] + [sf(x, 3) for x in sp]])))

# SQ21 中：單位換算表
vals = [5.4 / 3.6, 6.0, 0.30 * 1000 / 60, 45 / 60]
Q.append(sq(2,
    r'下表列出四種交通方式的典型速率，但所用的單位各不相同。',
    r'The table lists the typical speeds of four means of transport, but in different units.',
    [P(4, 4, r'把四個速率全部換算為 %s。' % MS, r'Convert all four speeds into %s.' % MS,
       r'步行：$\dfrac{5.4}{3.6}=1.5%s$ \quad 1A\\單車：$6.0%s$ \quad 1A\\電車：$\dfrac{0.30\times1000}{60}=5.0%s$ \quad 1A\\扶手電梯：$\dfrac{45}{60}=0.75%s$ \quad 1A' % (MSm, MSm, MSm, MSm),
       r'Walking: $\dfrac{5.4}{3.6}=1.5%s$ \quad 1A\\Cycling: $6.0%s$ \quad 1A\\Tram: $\dfrac{0.30\times1000}{60}=5.0%s$ \quad 1A\\Escalator: $\dfrac{45}{60}=0.75%s$ \quad 1A' % (MSm, MSm, MSm, MSm), '1A+1A+1A+1A'),
     P(1, 1, r'把四種交通方式按速率由大至小排列。', r'Arrange the four means of transport in descending order of speed.',
       r'單車 > 電車 > 步行 > 扶手電梯 \quad 1A', r'cycling > tram > walking > escalator \quad 1A', '1A'),
     P(2, 2, r'以單車的速率行駛 1.8 km 需時多少分鐘？', r'How many minutes does it take to travel 1.8 km at the cycling speed?',
       r'$t=\dfrac{1800}{6.0}=300$ s \quad 1M\\$=5.0$ 分鐘 \quad 1A', r'$t=\dfrac{1800}{6.0}=300$ s \quad 1M\\$=5.0$ min \quad 1A', '1M+1A')],
    **tabs([['交通方式', '速率'], ['步行', '5.4 %s' % KH], ['單車', '6.0 %s' % MS], ['電車', '0.30 km min$^{-1}$'], ['扶手電梯', '45 m min$^{-1}$']],
           [['Means of transport', 'Speed'], ['Walking', '5.4 %s' % KH], ['Cycling', '6.0 %s' % MS], ['Tram', '0.30 km min$^{-1}$'], ['Escalator', '45 m min$^{-1}$']])))

# SQ22 中：港鐵與巴士
tM = 600 / 1.2 + 180 + 9.0 / 54 * 3600
tB = 480 + 7.5 / 30 * 3600
Q.append(sq(2,
    r'一名學生由家前往學校，有兩個選擇：\\港鐵：先步行 600 m 到車站（步行速率 1.2 %s），候車 3 分鐘，再乘車 9.0 km（平均速率 54 %s），下車後即到學校。\\巴士：在家樓下候車 8 分鐘，再乘車 7.5 km（平均速率 30 %s），下車後即到學校。' % (MS, KH, KH),
    r'A student can travel from home to school in two ways:\\MTR: walk 600 m to the station (walking speed 1.2 %s), wait 3 minutes, then travel 9.0 km by train (average speed 54 %s); the school is right at the exit.\\Bus: wait 8 minutes at the stop below his home, then travel 7.5 km by bus (average speed 30 %s); the school is right at the bus stop.' % (MS, KH, KH),
    [P(2, 3, r'求乘港鐵所需的總時間（以分鐘表示）。', r'Find the total time by MTR (in minutes).',
       r'步行 $\dfrac{600}{1.2}=500$ s；乘車 $\dfrac{9.0}{54}$ h $=600$ s \quad 1M\\共 $500+180+600=1280$ s $=%s$ 分鐘 \quad 1A' % sf(tM / 60, 3),
       r'Walk $\dfrac{600}{1.2}=500$ s; train $\dfrac{9.0}{54}$ h $=600$ s \quad 1M\\Total $500+180+600=1280$ s $=%s$ min \quad 1A' % sf(tM / 60, 3), '1M+1A'),
     P(2, 2, r'求乘巴士所需的總時間（以分鐘表示）。', r'Find the total time by bus (in minutes).',
       r'乘車 $\dfrac{7.5}{30}=0.25$ h $=15$ 分鐘 \quad 1M\\共 $8+15=23$ 分鐘 \quad 1A', r'Bus ride $\dfrac{7.5}{30}=0.25$ h $=15$ min \quad 1M\\Total $8+15=23$ min \quad 1A', '1M+1A'),
     P(2, 2, r'哪一個選擇較快？求乘巴士整段行程（包括候車時間）的平均速率。', r'Which way is faster? Find the average speed for the whole bus journey (including the waiting time).',
       r'港鐵較快 \quad 1A\\$\dfrac{7.5}{23/60}=%s%s$ \quad 1A' % (sf(7.5 / (23 / 60), 3), KHm),
       r'The MTR is faster \quad 1A\\$\dfrac{7.5}{23/60}=%s%s$ \quad 1A' % (sf(7.5 / (23 / 60), 3), KHm), '1A+1A')]))
assert abs(tM - 1280) < 1e-9 and abs(tB - 1380) < 1e-9

# SQ23 中：機場接送
t1, tw, t3 = 36 / 72, 20 / 60, 36 / 48
va = 72 / (t1 + tw + t3)
tr = 72 / 54 - t1 - tw
Q.append(sq(2,
    r'一名司機由家沿同一條路線駕車往 36 km 外的機場接人，去程的平均速率是 72 %s。他在機場等候了 20 分鐘，然後以 48 %s 的平均速率沿原路駕車回家。' % (KH, KH),
    r'A driver drives from home to the airport 36 km away to pick someone up, at an average speed of 72 %s. He waits at the airport for 20 minutes and then drives home along the same route at an average speed of 48 %s.' % (KH, KH),
    [P(2, 2, r'求去程及回程所用的時間。', r'Find the times taken for the outward and return trips.',
       r'去程 $\dfrac{36}{72}=0.5$ h \quad 1A\\回程 $\dfrac{36}{48}=0.75$ h \quad 1A', r'Outward $\dfrac{36}{72}=0.5$ h \quad 1A\\Return $\dfrac{36}{48}=0.75$ h \quad 1A', '1A+1A'),
     P(2, 2, r'求整段行程（包括等候時間）的平均速率。', r'Find the average speed for the whole trip (including the waiting time).',
       r'總時間 $=0.5+\dfrac{1}{3}+0.75=\dfrac{19}{12}$ h（$=%s$ h） \quad 1M\\平均速率 $=\dfrac{72}{19/12}=%s%s$ \quad 1A' % (sf(t1 + tw + t3, 3), sf(va, 3), KHm),
       r'Total time $=0.5+\dfrac{1}{3}+0.75=\dfrac{19}{12}$ h ($=%s$ h) \quad 1M\\Average speed $=\dfrac{72}{19/12}=%s%s$ \quad 1A' % (sf(t1 + tw + t3, 3), sf(va, 3), KHm), '1M+1A'),
     P(3, 3, r'若要令整段行程（包括等候時間）的平均速率為 54 %s，回程的平均速率應是多少？' % KH, r'If the average speed for the whole trip (including the waiting time) is to be 54 %s, what should the average speed of the return trip be?' % KH,
       r'總時間 $=\dfrac{72}{54}=\dfrac{4}{3}$ h \quad 1M\\回程時間 $=\dfrac{4}{3}-0.5-\dfrac{1}{3}=0.5$ h \quad 1M\\回程速率 $=\dfrac{36}{0.5}=%s%s$ \quad 1A' % (g(36 / tr), KHm),
       r'Total time $=\dfrac{72}{54}=\dfrac{4}{3}$ h \quad 1M\\Return time $=\dfrac{4}{3}-0.5-\dfrac{1}{3}=0.5$ h \quad 1M\\Return speed $=\dfrac{36}{0.5}=%s%s$ \quad 1A' % (g(36 / tr), KHm), '1M+1M+1A')]))

# SQ24 中：直角三角形花園
AB, BC, v = 24, 10, 4.0
AC = math.hypot(AB, BC); ang = math.degrees(math.atan(BC / AB))
Q.append(sq(2,
    r'圖中所示為一個直角三角形花園 ABC 的俯視圖，AB = 24 m（向正東），BC = 10 m（向正北）。一隻小狗以 4.0 %s 的恆定速率由 A 沿 AB 跑到 B，再沿 BC 跑到 C。' % MS,
    r'The figure shows the top view of a right-angled triangular garden ABC, where AB = 24 m (due east) and BC = 10 m (due north). A dog runs at a constant speed of 4.0 %s from A along AB to B and then along BC to C.' % MS,
    [P(2, 2, r'求小狗由 A 跑到 C 所需的時間。', r'Find the time taken by the dog to run from A to C.',
       r'距離 $=24+10=34$ m \quad 1M\\$t=\dfrac{34}{4.0}=%s$ s \quad 1A' % sf(34 / v, 2), r'Distance $=24+10=34$ m \quad 1M\\$t=\dfrac{34}{4.0}=%s$ s \quad 1A' % sf(34 / v, 2), '1M+1A'),
     P(2, 3, r'求小狗由 A 至 C 的位移（大小及方向）。', r'Find the displacement of the dog from A to C (magnitude and direction).',
       r'$\sqrt{24^2+10^2}=%s$ m \quad 1A\\$\tan\theta=\dfrac{10}{24}$，東偏北 $%s^\circ$ \quad 1A' % (g(AC), sf(ang, 3)),
       r'$\sqrt{24^2+10^2}=%s$ m \quad 1A\\$\tan\theta=\dfrac{10}{24}$: $%s^\circ$ north of east \quad 1A' % (g(AC), sf(ang, 3)), '1A+1A'),
     P(1, 1, r'求小狗由 A 至 C 的平均速度的大小。', r'Find the magnitude of the average velocity of the dog from A to C.',
       r'$\dfrac{26}{8.5}=%s%s$ \quad 1A' % (sf(AC / 8.5, 3), MSm), r'$\dfrac{26}{8.5}=%s%s$ \quad 1A' % (sf(AC / 8.5, 3), MSm), '1A'),
     P(2, 3, r'小狗到達 C 後，以相同速率沿 CA 直接跑回 A。求小狗在整段 A→B→C→A 運動的平均速率及平均速度。', r'On reaching C, the dog runs straight back along CA to A at the same speed. Find the average speed and the average velocity of the dog for the whole motion A→B→C→A.',
       r'平均速率 $=\dfrac{24+10+26}{60/4.0}=4.0%s$（速率不變） \quad 1A\\回到 A，位移為零，平均速度 $=0$ \quad 1A' % MSm,
       r'Average speed $=\dfrac{24+10+26}{60/4.0}=4.0%s$ (constant speed) \quad 1A\\Back at A, displacement is zero, so average velocity $=0$ \quad 1A' % MSm, '1A+1A')],
    fig=poly([(0, 0), (4.8, 0), (4.8, 2.0)], {(0, 0): ('A', 'below left'), (4.8, 0): ('B', 'below right'), (4.8, 2.0): ('C', 'above right')},
             [(2.4, 0, '24 m', 'below'), (4.8, 1.0, '10 m', 'right')], outline=[(0, 0), (4.8, 0), (4.8, 2.0)])))
assert g(AC) == '26'

# ---------------- SQ 難 ----------------
# SQ25 難：小狗在兩人之間來回
D, va_, vb_, vd = 1200, 1.4, 1.6, 6.0
tm = D / (va_ + vb_)
Q.append(sq(3,
    r'甲、乙兩人在一條直路上相距 1.2 km，同時以恆定速率相向而行，甲的速率是 1.4 %s，乙的速率是 1.6 %s。甲的小狗與甲同時出發，以 6.0 %s 的恆定速率跑向乙，碰到乙後立即掉頭跑回甲，碰到甲後又立即跑向乙……如此來回，直至兩人相遇。（小狗掉頭所需時間可略去不計）' % (MS, MS, MS),
    r'X and Y are 1.2 km apart on a straight road and walk towards each other at constant speeds, starting at the same time. X walks at 1.4 %s and Y at 1.6 %s. X’s dog starts with X and runs towards Y at a constant speed of 6.0 %s; on reaching Y it immediately turns back to X, then back to Y, and so on, until the two people meet. (Neglect the time taken by the dog to turn.)' % (MS, MS, MS),
    [P(2, 2, r'求兩人相遇所需的時間。', r'Find the time taken for the two people to meet.',
       r'兩人每秒共接近 $1.4+1.6=3.0$ m \quad 1M\\$t=\dfrac{1200}{3.0}=%s$ s \quad 1A' % g(tm),
       r'They close in at $1.4+1.6=3.0$ m each second \quad 1M\\$t=\dfrac{1200}{3.0}=%s$ s \quad 1A' % g(tm), '1M+1A'),
     P(2, 2, r'求小狗跑過的總距離。', r'Find the total distance run by the dog.',
       r'小狗在整段時間都以 6.0 %s 跑 \quad 1M\\距離 $=6.0\times%s=%s$ m \quad 1A' % (MS, g(tm), g(vd * tm)),
       r'The dog runs at 6.0 %s for the whole time \quad 1M\\Distance $=6.0\times%s=%s$ m \quad 1A' % (MS, g(tm), g(vd * tm)), '1M+1A'),
     P(3, 3, r'求小狗由出發至兩人相遇時的位移的大小及平均速度的大小。解釋你的方法。', r'Find the magnitude of the displacement and of the average velocity of the dog from the start until the two people meet. Explain your method.',
       r'小狗由甲的起點出發，最後停在兩人相遇的位置，所以其位移等於甲的位移 \quad 1\\位移 $=1.4\times%s=%s$ m（向乙原來的方向） \quad 1A\\平均速度 $=\dfrac{%s}{%s}=1.4%s$ \quad 1A' % (g(tm), g(1.4 * tm), g(1.4 * tm), g(tm), MSm),
       r'The dog starts where X starts and ends at the meeting point, so its displacement equals that of X \quad 1\\Displacement $=1.4\times%s=%s$ m (towards Y’s starting point) \quad 1A\\Average velocity $=\dfrac{%s}{%s}=1.4%s$ \quad 1A' % (g(tm), g(1.4 * tm), g(1.4 * tm), g(tm), MSm), '1+1A+1A')]))

# SQ26 難：目標平均速率
Q.append(sq(3,
    r'一名司機要駕車走完 150 km 的路程，希望全程的平均速率是 50 %s。他首 60 km 的平均速率只有 40 %s。' % (KH, KH),
    r'A driver wants to complete a 150 km journey with an average speed of 50 %s for the whole journey. His average speed for the first 60 km is only 40 %s.' % (KH, KH),
    [P(2, 2, r'求全程應用的時間，以及首 60 km 所用的時間。', r'Find the time allowed for the whole journey and the time taken for the first 60 km.',
       r'全程 $\dfrac{150}{50}=3.0$ h \quad 1A\\首 60 km $\dfrac{60}{40}=1.5$ h \quad 1A', r'Whole journey $\dfrac{150}{50}=3.0$ h \quad 1A\\First 60 km $\dfrac{60}{40}=1.5$ h \quad 1A', '1A+1A'),
     P(2, 2, r'求餘下路程的平均速率要是多少。', r'Find the average speed required for the rest of the journey.',
       r'餘下 90 km，時間 1.5 h \quad 1M\\$v=\dfrac{90}{1.5}=60%s$ \quad 1A' % KHm, r'90 km remain with 1.5 h left \quad 1M\\$v=\dfrac{90}{1.5}=60%s$ \quad 1A' % KHm, '1M+1A'),
     P(2, 3, r'若司機首 60 km 的平均速率只有 20 %s，解釋為何無論餘下路程駕駛多快，全程的平均速率都不可能達到 50 %s。' % (KH, KH),
       r'If his average speed for the first 60 km were only 20 %s, explain why the average speed for the whole journey could not reach 50 %s however fast he drove for the rest.' % (KH, KH),
       r'首 60 km 已用 $\dfrac{60}{20}=3.0$ h \quad 1\\已用盡全程容許的 3.0 h，餘下 90 km 不可能在零時間內完成 \quad 1',
       r'The first 60 km would already take $\dfrac{60}{20}=3.0$ h \quad 1\\This uses up all of the 3.0 h allowed; the remaining 90 km cannot be covered in zero time \quad 1', '1+1')]))

# SQ27 難：圓形跑道相向
RUN2 = (r'\draw[thick,-{Stealth[length=2.2mm]}] ([shift=(250:1.95)]0,0) arc (250:215:1.95);'
        r'\node[font=\footnotesize] at (215:2.35) {%s};'
        r'\draw[thick,-{Stealth[length=2.2mm]}] ([shift=(290:1.95)]0,0) arc (290:325:1.95);'
        r'\node[font=\footnotesize] at (325:2.35) {%s};'
        r'\node[font=\footnotesize] at (0,2.3) {%s};')
L4, vx, vy = 400, 5.0, 3.0
t1 = L4 / (vx + vy)
Q.append(sq(3,
    r'甲、乙兩名跑手在一條周長 400 m 的圓形跑道上由同一點 S 同時出發，甲以 5.0 %s 沿順時針方向跑，乙以 3.0 %s 沿逆時針方向跑，兩人速率保持不變。' % (MS, MS),
    r'Runners X and Y start at the same time from the same point S on a circular track of circumference 400 m. X runs clockwise at 5.0 %s and Y runs anticlockwise at 3.0 %s; both keep constant speeds.' % (MS, MS),
    [P(2, 2, r'求兩人第一次相遇所需的時間。', r'Find the time taken for them to meet for the first time.',
       r'兩人合共跑完一圈時相遇：$(5.0+3.0)t=400$ \quad 1M\\$t=%s$ s \quad 1A' % g(t1),
       r'They meet when together they have covered one lap: $(5.0+3.0)t=400$ \quad 1M\\$t=%s$ s \quad 1A' % g(t1), '1M+1A'),
     P(1, 1, r'第一次相遇時，甲跑了多遠？', r'How far has X run when they first meet?',
       r'$5.0\times%s=%s$ m \quad 1A' % (g(t1), g(vx * t1)), r'$5.0\times%s=%s$ m \quad 1A' % (g(t1), g(vx * t1)), '1A'),
     P(2, 2, r'在首 5 分鐘內，兩人共相遇多少次？', r'How many times do they meet in the first 5 minutes?',
       r'每 %s s 相遇一次 \quad 1M\\$\dfrac{300}{%s}=%s$ 次 \quad 1A' % (g(t1), g(t1), g(300 / t1)),
       r'They meet once every %s s \quad 1M\\$\dfrac{300}{%s}=%s$ times \quad 1A' % (g(t1), g(t1), g(300 / t1)), '1M+1A'),
     P(2, 3, r'兩人出發後，最早在甚麼時間再次同時回到 S？此時甲的平均速度是多少？', r'After the start, at what earliest time are both runners back at S together? What is the average velocity of X up to this moment?',
       r'甲每圈 80 s，乙每圈 $\dfrac{400}{3}$ s；兩者的最小公倍數為 400 s \quad 1A\\回到 S，位移為零，平均速度為零 \quad 1A',
       r'X takes 80 s per lap and Y takes $\dfrac{400}{3}$ s per lap; the lowest common multiple is 400 s \quad 1A\\Back at S, displacement is zero, so the average velocity is zero \quad 1A', '1A+1A')],
    **{'fig_zh': track(64, 270, 270, 'S', None, arc=False, extra=RUN2 % ('甲', '乙', '周長 400 m')),
       'fig_en': track(64, 270, 270, 'S', None, arc=False, extra=RUN2 % ('X', 'Y', 'circumference 400 m'))}))
assert g(t1) == '50' and g(300 / t1) == '6'

# SQ28 難：船三段
legs = [(12, 0, 30), (0, 9, 30), (-4, 0, 20)]
dx = sum(l[0] for l in legs); dy = sum(l[1] for l in legs)
dist = sum(abs(l[0]) + abs(l[1]) for l in legs); tt = sum(l[2] for l in legs) / 60
disp = math.hypot(dx, dy); ang = math.degrees(math.atan(dx / dy))
Q.append(sq(3,
    r'一艘船由港口 O 出發，先用 30 分鐘向正東航行 12 km 到 A，再用 30 分鐘向正北航行 9 km 到 B，最後用 20 分鐘向正西航行 4 km 到 C，如圖所示。圖中每一小格代表 1 km × 1 km。',
    r'A ship leaves harbour O. It sails 12 km due east to A in 30 minutes, then 9 km due north to B in 30 minutes, and finally 4 km due west to C in 20 minutes, as shown. Each small square represents 1 km × 1 km.',
    [P(2, 2, r'求船走過的總距離及平均速率。', r'Find the total distance travelled and the average speed of the ship.',
       r'距離 $=12+9+4=25$ km \quad 1A\\平均速率 $=\dfrac{25}{80/60}=%s%s$ \quad 1A' % (sf(dist / tt, 3), KHm),
       r'Distance $=12+9+4=25$ km \quad 1A\\Average speed $=\dfrac{25}{80/60}=%s%s$ \quad 1A' % (sf(dist / tt, 3), KHm), '1A+1A'),
     P(3, 4, r'求船由 O 至 C 的位移（大小及方向，以北偏東若干度表示）。', r'Find the displacement of the ship from O to C (magnitude and direction, expressed as N $\theta$ E).',
       r'C 在 O 以東 $12-4=8$ km、以北 9 km \quad 1M\\大小 $=\sqrt{8^2+9^2}=%s$ km \quad 1A\\$\tan\theta=\dfrac{8}{9}$，方向 N%s$^\circ$E \quad 1A' % (sf(disp, 3), sf(ang, 3)),
       r'C is $12-4=8$ km east and 9 km north of O \quad 1M\\Magnitude $=\sqrt{8^2+9^2}=%s$ km \quad 1A\\$\tan\theta=\dfrac{8}{9}$: N%s$^\circ$E \quad 1A' % (sf(disp, 3), sf(ang, 3)), '1M+1A+1A'),
     P(2, 2, r'求船的平均速度。', r'Find the average velocity of the ship.',
       r'$\dfrac{%s}{80/60}=%s%s$ \quad 1A\\方向 N%s$^\circ$E \quad 1A' % (sf(disp, 3), sf(disp / tt, 3), KHm, sf(ang, 3)),
       r'$\dfrac{%s}{80/60}=%s%s$ \quad 1A\\direction N%s$^\circ$E \quad 1A' % (sf(disp, 3), sf(disp / tt, 3), KHm, sf(ang, 3)), '1A+1A')],
    fig=grid(13, 10, [(0, 0), (12, 0), (12, 9), (8, 9)], {(0, 0): ('O', 'below left'), (12, 0): ('A', 'below right'), (12, 9): ('B', 'above right'), (8, 9): ('C', 'above left')}, '', s=0.42)))

# SQ29 難：恆定速率圓周
r, v = 25, 10
tq = (math.pi * r / 2) / v
dq = math.sqrt(2) * r
Q.append(sq(3,
    r'一輛遙控車以恆定速率 $v$ 沿一條半徑為 $r$ 的圓形路徑行駛。',
    r'A remote-controlled car travels at a constant speed $v$ along a circular path of radius $r$.',
    [P(2, 3, r'證明遙控車行駛半圈時，平均速率與平均速度的大小之比是 $\dfrac{\pi}{2}$。', r'Show that for half a lap, the ratio of the average speed to the magnitude of the average velocity of the car is $\dfrac{\pi}{2}$.',
       r'距離 $=\pi r$，位移的大小 $=2r$（直徑） \quad 1M\\兩者所用時間相同，比 $=\dfrac{\pi r}{2r}=\dfrac{\pi}{2}$ \quad 1',
       r'Distance $=\pi r$, magnitude of displacement $=2r$ (a diameter) \quad 1M\\Same time for both, so ratio $=\dfrac{\pi r}{2r}=\dfrac{\pi}{2}$ \quad 1', '1M+1'),
     P(2, 2, r'遙控車的速率不變，但它的速度不斷改變。解釋原因。', r'The speed of the car is constant but its velocity keeps changing. Explain why.',
       r'速度是向量，有大小及方向 \quad 1\\遙控車沿圓形路徑運動，運動方向不斷改變，所以速度不斷改變 \quad 1',
       r'Velocity is a vector with both magnitude and direction \quad 1\\Along the circle the direction of motion keeps changing, so the velocity changes \quad 1', '1+1'),
     P(3, 3, r'已知 $r=25$ m、$v=10$ %s，求遙控車行駛四分之一圈的平均速度的大小。' % MS, r'Given $r=25$ m and $v=10$ %s, find the magnitude of the average velocity of the car for a quarter of a lap.' % MS,
       r'時間 $=\dfrac{\frac{1}{4}(2\pi\times25)}{10}=%s$ s \quad 1M\\位移 $=\sqrt{25^2+25^2}=%s$ m \quad 1M\\平均速度 $=\dfrac{%s}{%s}=%s%s$ \quad 1A' % (sf(tq, 3), sf(dq, 3), sf(dq, 3), sf(tq, 3), sf(dq / tq, 3), MSm),
       r'Time $=\dfrac{\frac{1}{4}(2\pi\times25)}{10}=%s$ s \quad 1M\\Displacement $=\sqrt{25^2+25^2}=%s$ m \quad 1M\\Average velocity $=\dfrac{%s}{%s}=%s%s$ \quad 1A' % (sf(tq, 3), sf(dq, 3), sf(dq, 3), sf(tq, 3), sf(dq / tq, 3), MSm), '1M+1M+1A')]))

# SQ30 難：鐵路停站
nseg, seg, vseg, stop = 8, 1500, 60 / 3.6, 40
tt = nseg * seg / vseg + (nseg - 1) * stop
vav = nseg * seg / tt
tnew = 12 / 48 * 3600
snew = (tnew - nseg * seg / vseg) / (nseg - 1)
Q.append(sq(3,
    r'一條長 12 km 的直線鐵路共有 9 個車站，相鄰車站相距 1.5 km。列車在每兩個相鄰車站之間的平均速率是 60 %s，並在中途的 7 個車站各停 40 s。' % KH,
    r'A straight railway line 12 km long has 9 stations, with adjacent stations 1.5 km apart. Between each pair of adjacent stations the average speed of a train is 60 %s, and the train stops for 40 s at each of the 7 intermediate stations.' % KH,
    [P(2, 3, r'求列車由第一個車站開出至到達最後一個車站所需的時間。', r'Find the time taken by the train from leaving the first station to arriving at the last station.',
       r'每段 $\dfrac{1500}{60/3.6}=90$ s；8 段共 720 s \quad 1M\\加停站 $7\times40=280$ s，共 %s s \quad 1A' % g(tt),
       r'Each section takes $\dfrac{1500}{60/3.6}=90$ s; 8 sections take 720 s \quad 1M\\Adding stops $7\times40=280$ s gives %s s \quad 1A' % g(tt), '1M+1A'),
     P(2, 2, r'求列車在全程的平均速率，以 %s 表示。' % KH, r'Find the average speed of the train for the whole line in %s.' % KH,
       r'$\dfrac{12000}{%s}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (g(tt), g(vav), MSm, sf(vav * 3.6, 3), KHm),
       r'$\dfrac{12000}{%s}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (g(tt), g(vav), MSm, sf(vav * 3.6, 3), KHm), '1M+1A'),
     P(3, 3, r'鐵路公司想把全程的平均速率提高到 48 %s，但列車在車站之間的平均速率不變。每個中途站最多可停多久？' % KH,
       r'The railway company wants to raise the average speed for the whole line to 48 %s, while keeping the average speed between stations unchanged. What is the maximum stopping time at each intermediate station?' % KH,
       r'所需總時間 $=\dfrac{12}{48}$ h $=%s$ s \quad 1M\\停站總時間 $=%s-720=%s$ s \quad 1M\\每站 $\dfrac{%s}{7}=%s$ s \quad 1A' % (g(tnew), g(tnew), g(tnew - 720), g(tnew - 720), sf(snew, 3)),
       r'Total time needed $=\dfrac{12}{48}$ h $=%s$ s \quad 1M\\Total stopping time $=%s-720=%s$ s \quad 1M\\Each stop $\dfrac{%s}{7}=%s$ s \quad 1A' % (g(tnew), g(tnew), g(tnew - 720), g(tnew - 720), sf(snew, 3)), '1M+1M+1A')]))
assert g(tt) == '1000'

# =====================================================================
# S 短計算
# =====================================================================
# 易
Q.append(s(1, 2, 2, r'一列火車以 90 %s 行駛。把這速率換算為 %s。' % (KH, MS), r'A train travels at 90 %s. Convert this speed into %s.' % (KH, MS),
    r'$90\text{ km h}^{-1}=\dfrac{90\times1000}{3600}$ \quad 1M\\$=25%s$ \quad 1A' % MSm, r'$90\text{ km h}^{-1}=\dfrac{90\times1000}{3600}$ \quad 1M\\$=25%s$ \quad 1A' % MSm))
Q.append(s(1, 2, 2, r'一列火車用 24 分鐘行駛了 36 km。求火車的平均速率，以 %s 表示。' % KH, r'A train travels 36 km in 24 minutes. Find its average speed in %s.' % KH,
    r'$t=\dfrac{24}{60}=0.4$ h \quad 1M\\$v=\dfrac{36}{0.4}=90%s$ \quad 1A' % KHm, r'$t=\dfrac{24}{60}=0.4$ h \quad 1M\\$v=\dfrac{36}{0.4}=90%s$ \quad 1A' % KHm))
Q.append(s(1, 2, 2, r'一名長者以 1.4 %s 的平均速率步行了 25 分鐘。他走了多少 km？' % MS, r'An elderly man walks at an average speed of 1.4 %s for 25 minutes. How many km does he walk?' % MS,
    r'$d=1.4\times(25\times60)$ \quad 1M\\$=2100$ m $=2.1$ km \quad 1A', r'$d=1.4\times(25\times60)$ \quad 1M\\$=2100$ m $=2.1$ km \quad 1A'))
Q.append(s(1, 2, 2, r'一艘渡輪以 25 %s 的平均速率航行 8.5 km。求所需時間，以分鐘表示。' % KH, r'A ferry sails 8.5 km at an average speed of 25 %s. Find the time taken in minutes.' % KH,
    r'$t=\dfrac{8.5}{25}=0.34$ h \quad 1M\\$=%s$ 分鐘 \quad 1A' % sf(0.34 * 60, 3), r'$t=\dfrac{8.5}{25}=0.34$ h \quad 1M\\$=%s$ min \quad 1A' % sf(0.34 * 60, 3)))
Q.append(s(1, 2, 2, r'一名運動員用 21.6 s 跑完 200 m。求他的平均速率，分別以 %s 及 %s 表示。' % (MS, KH), r'An athlete runs 200 m in 21.6 s. Find his average speed in %s and in %s.' % (MS, KH),
    r'$v=\dfrac{200}{21.6}=%s%s$ \quad 1A\\$=%s%s$ \quad 1A' % (sf(200 / 21.6, 3), MSm, sf(200 / 21.6 * 3.6, 3), KHm),
    r'$v=\dfrac{200}{21.6}=%s%s$ \quad 1A\\$=%s%s$ \quad 1A' % (sf(200 / 21.6, 3), MSm, sf(200 / 21.6 * 3.6, 3), KHm)))
Q.append(s(1, 2, 3, r'一個吊籃由地面豎直上升 45 m，然後豎直下降 45 m 返回地面，全程共用 50 s。求吊籃的平均速率及平均速度。', r'A gondola rises vertically 45 m from the ground and then descends vertically 45 m back to the ground, taking 50 s in total. Find its average speed and average velocity.',
    r'平均速率 $=\dfrac{90}{50}=1.8%s$ \quad 1A\\回到地面，位移為零，平均速度 $=0$ \quad 1A' % MSm,
    r'Average speed $=\dfrac{90}{50}=1.8%s$ \quad 1A\\Back on the ground, displacement is zero, so average velocity $=0$ \quad 1A' % MSm))
# 中
Q.append(s(2, 2, 3, r'一名跑手沿直路以 15 %s 跑完前一半距離，再以 10 %s 跑完後一半距離。求他在全程的平均速率。' % (KH, KH), r'A runner runs the first half of the distance of a straight road at 15 %s and the second half at 10 %s. Find his average speed for the whole distance.' % (KH, KH),
    r'設每半程 $d$：$t=\dfrac{d}{15}+\dfrac{d}{10}=\dfrac{d}{6}$ \quad 1M\\平均速率 $=\dfrac{2d}{d/6}=12%s$ \quad 1A' % KHm,
    r'Let each half be $d$: $t=\dfrac{d}{15}+\dfrac{d}{10}=\dfrac{d}{6}$ \quad 1M\\Average speed $=\dfrac{2d}{d/6}=12%s$ \quad 1A' % KHm))
Q.append(s(2, 2, 3, r'一輛旅遊巴用 30 分鐘行駛 24 km，在休息站停留 10 分鐘，再用 20 分鐘行駛 16 km。求旅遊巴在整段行程（包括停留時間）的平均速率。', r'A coach travels 24 km in 30 minutes, stops at a rest area for 10 minutes, and then travels 16 km in 20 minutes. Find the average speed of the coach for the whole trip (including the stop).',
    r'總時間 $=30+10+20=60$ 分鐘 $=1$ h \quad 1M\\平均速率 $=\dfrac{24+16}{1}=40%s$ \quad 1A' % KHm,
    r'Total time $=30+10+20=60$ min $=1$ h \quad 1M\\Average speed $=\dfrac{24+16}{1}=40%s$ \quad 1A' % KHm))
Q.append(s(2, 3, 3, r'一列長 180 m 的列車以 54 %s 的恆定速率行駛。求 (i) 列車經過一根路旁燈柱所需的時間；(ii) 列車完全駛過一條長 420 m 的橋所需的時間。' % KH,
    r'A train 180 m long travels at a constant speed of 54 %s. Find (i) the time it takes to pass a lamp post at the roadside; (ii) the time it takes to cross a bridge 420 m long completely.' % KH,
    r'$v=\dfrac{54}{3.6}=15%s$ \quad 1M\\(i) $\dfrac{180}{15}=12$ s \quad 1A\\(ii) $\dfrac{180+420}{15}=40$ s \quad 1A' % MSm,
    r'$v=\dfrac{54}{3.6}=15%s$ \quad 1M\\(i) $\dfrac{180}{15}=12$ s \quad 1A\\(ii) $\dfrac{180+420}{15}=40$ s \quad 1A' % MSm))
dd = math.hypot(1.2, 0.5)
Q.append(s(2, 3, 3, r'一名學生用 10 分鐘向正東走 1.2 km，再向正北走 0.5 km。求他的平均速度的大小，以 %s 表示。' % KH, r'A student walks 1.2 km due east and then 0.5 km due north in 10 minutes. Find the magnitude of his average velocity in %s.' % KH,
    r'位移 $=\sqrt{1.2^2+0.5^2}=%s$ km \quad 1M\\$t=\dfrac{10}{60}$ h \quad 1M\\平均速度 $=\dfrac{%s}{1/6}=%s%s$ \quad 1A' % (g(dd), g(dd), g(dd * 6), KHm),
    r'Displacement $=\sqrt{1.2^2+0.5^2}=%s$ km \quad 1M\\$t=\dfrac{10}{60}$ h \quad 1M\\Average velocity $=\dfrac{%s}{1/6}=%s%s$ \quad 1A' % (g(dd), g(dd), g(dd * 6), KHm)))
Q.append(s(2, 2, 3, r'一個小孩沿一條半徑 25 m 的半圓形小徑，用 20 s 由小徑的一端走到另一端。求小孩的平均速率及平均速度的大小。', r'A child walks along a semicircular path of radius 25 m from one end to the other in 20 s. Find the average speed and the magnitude of the average velocity of the child.',
    r'平均速率 $=\dfrac{\pi\times25}{20}=%s%s$ \quad 1A\\平均速度 $=\dfrac{2\times25}{20}=2.5%s$ \quad 1A' % (sf(math.pi * 25 / 20, 3), MSm, MSm),
    r'Average speed $=\dfrac{\pi\times25}{20}=%s%s$ \quad 1A\\Average velocity $=\dfrac{2\times25}{20}=2.5%s$ \quad 1A' % (sf(math.pi * 25 / 20, 3), MSm, MSm)))
Q.append(s(2, 3, 3, r'一名學生要在 40 分鐘內踏單車走完 20 km。他首 12 km 的平均速率是 24 %s。求餘下路程所需的平均速率。' % KH, r'A student must cycle 20 km within 40 minutes. His average speed for the first 12 km is 24 %s. Find the average speed required for the rest of the distance.' % KH,
    r'首 12 km 用 $\dfrac{12}{24}=0.5$ h $=30$ 分鐘 \quad 1M\\餘下 8 km 只有 10 分鐘 \quad 1M\\$v=\dfrac{8}{10/60}=48%s$ \quad 1A' % KHm,
    r'The first 12 km takes $\dfrac{12}{24}=0.5$ h $=30$ min \quad 1M\\8 km remain with 10 min left \quad 1M\\$v=\dfrac{8}{10/60}=48%s$ \quad 1A' % KHm))
v = 2400 / 96
Q.append(s(2, 2, 3, r'區間測速系統量得一輛汽車用 1 分 36 秒駛過 2.4 km 的路段。求汽車在這路段的平均速率，以 %s 表示。' % KH, r'A point-to-point speed system records that a car takes 1 min 36 s to travel along a 2.4 km section. Find the average speed of the car in this section in %s.' % KH,
    r'$t=96$ s，$v=\dfrac{2400}{96}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (g(v), MSm, g(v * 3.6), KHm),
    r'$t=96$ s, $v=\dfrac{2400}{96}=%s%s$ \quad 1M\\$=%s%s$ \quad 1A' % (g(v), MSm, g(v * 3.6), KHm)))
Q.append(s(2, 2, 3, r'一名學生用 75 s 在 400 m 的跑道上跑了 1.5 圈。求他的平均速率。', r'A student runs 1.5 laps of a 400 m track in 75 s. Find his average speed.',
    r'距離 $=1.5\times400=600$ m \quad 1M\\平均速率 $=\dfrac{600}{75}=8.0%s$ \quad 1A' % MSm, r'Distance $=1.5\times400=600$ m \quad 1M\\Average speed $=\dfrac{600}{75}=8.0%s$ \quad 1A' % MSm))
Q.append(s(2, 2, 3, r'一條直路沿東西方向。一輛單車在 $t=0$ 時位於路標 O 以西 350 m，在 $t=40$ s 時位於 O 以東 250 m。求單車在這 40 s 內的平均速度。', r'A straight road runs east–west. At $t=0$ a bicycle is 350 m west of signpost O, and at $t=40$ s it is 250 m east of O. Find the average velocity of the bicycle in these 40 s.',
    r'位移 $=250+350=600$ m 向東 \quad 1M\\平均速度 $=\dfrac{600}{40}=15%s$ 向東 \quad 1A' % MSm, r'Displacement $=250+350=600$ m east \quad 1M\\Average velocity $=\dfrac{600}{40}=15%s$ east \quad 1A' % MSm))
Q.append(s(2, 2, 3, r'一輛汽車的里程錶在 09:15 的讀數是 2468.3 km，在 09:45 的讀數是 2501.3 km。求汽車在這段時間的平均速率。', r'The odometer of a car reads 2468.3 km at 09:15 and 2501.3 km at 09:45. Find the average speed of the car during this time.',
    r'距離 $=2501.3-2468.3=33.0$ km，$t=0.5$ h \quad 1M\\平均速率 $=\dfrac{33.0}{0.5}=66.0%s$ \quad 1A' % KHm, r'Distance $=2501.3-2468.3=33.0$ km, $t=0.5$ h \quad 1M\\Average speed $=\dfrac{33.0}{0.5}=66.0%s$ \quad 1A' % KHm))
# 難
vr = 1 / (2 / 30 - 1 / 20)
Q.append(s(3, 3, 4, r'一名單車手沿同一條路來回，去程的平均速率是 20 %s，整段來回行程的平均速率是 30 %s。求回程的平均速率。' % (KH, KH), r'A cyclist rides along a road and back. His average speed is 20 %s on the way out and 30 %s for the whole round trip. Find his average speed on the way back.' % (KH, KH),
    r'設單程 $d$：$\dfrac{2d}{30}=\dfrac{d}{20}+\dfrac{d}{v}$ \quad 1M\\$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{20}=\dfrac{1}{60}$ \quad 1M\\$v=%s%s$ \quad 1A' % (g(vr), KHm),
    r'Let the one-way distance be $d$: $\dfrac{2d}{30}=\dfrac{d}{20}+\dfrac{d}{v}$ \quad 1M\\$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{20}=\dfrac{1}{60}$ \quad 1M\\$v=%s%s$ \quad 1A' % (g(vr), KHm)))
ve = (20 + 40 + 60) / 3
vd = 3 / (1 / 20 + 1 / 40 + 1 / 60)
Q.append(s(3, 3, 4, r'一輛車依次以 20 %s、40 %s 和 60 %s 行駛。求全程的平均速率：(i) 若三個速率各行駛相同的時間；(ii) 若三個速率各行駛相同的距離。' % (KH, KH, KH),
    r'A car travels at 20 %s, 40 %s and 60 %s in turn. Find its average speed for the whole journey (i) if it travels for equal times at the three speeds; (ii) if it travels equal distances at the three speeds.' % (KH, KH, KH),
    r'(i) $\dfrac{20t+40t+60t}{3t}=%s%s$ \quad 1A\\(ii) $t=\dfrac{d}{20}+\dfrac{d}{40}+\dfrac{d}{60}=\dfrac{11d}{120}$ \quad 1M\\$v=\dfrac{3d}{11d/120}=%s%s$ \quad 1A' % (g(ve), KHm, sf(vd, 3), KHm),
    r'(i) $\dfrac{20t+40t+60t}{3t}=%s%s$ \quad 1A\\(ii) $t=\dfrac{d}{20}+\dfrac{d}{40}+\dfrac{d}{60}=\dfrac{11d}{120}$ \quad 1M\\$v=\dfrac{3d}{11d/120}=%s%s$ \quad 1A' % (g(ve), KHm, sf(vd, 3), KHm)))
assert abs(vd - 360 / 11) < 1e-9
Q.append(s(3, 3, 4, r'一個鐘的秒針長 15 cm。秒針由指着「12」轉到指着「6」（需時 30 s）。求秒針尖端在這 30 s 內的平均速率及平均速度的大小。', r'The second hand of a clock is 15 cm long. It turns from pointing at "12" to pointing at "6" (taking 30 s). Find the average speed and the magnitude of the average velocity of the tip of the second hand in these 30 s.',
    r'平均速率 $=\dfrac{\pi\times0.15}{30}$ \quad 1M\\$=%s%s$ \quad 1A\\平均速度 $=\dfrac{2\times0.15}{30}=0.010%s$ \quad 1A' % (sci(math.pi * 0.15 / 30, 3), MSm, MSm),
    r'Average speed $=\dfrac{\pi\times0.15}{30}$ \quad 1M\\$=%s%s$ \quad 1A\\Average velocity $=\dfrac{2\times0.15}{30}=0.010%s$ \quad 1A' % (sci(math.pi * 0.15 / 30, 3), MSm, MSm)))
Q.append(s(3, 3, 4, r'汽車 X 和 Y 在一條直路上相距 90 km，同時相向而行，速率分別恆為 50 %s 和 40 %s。求兩車相遇所需的時間，以及相遇點與 X 出發點的距離。' % (KH, KH),
    r'Cars X and Y are 90 km apart on a straight road and travel towards each other at the same time, at constant speeds of 50 %s and 40 %s respectively. Find the time taken for them to meet and the distance of the meeting point from the starting point of X.' % (KH, KH),
    r'$(50+40)t=90$ \quad 1M\\$t=1.0$ h \quad 1A\\距離 $=50\times1.0=50$ km \quad 1A', r'$(50+40)t=90$ \quad 1M\\$t=1.0$ h \quad 1A\\Distance $=50\times1.0=50$ km \quad 1A'))


# =====================================================================
def _selfcheck():
    import collections
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '上題' not in q[k]
    c = collections.Counter(q['kind'] for q in Q)
    assert c == {'MC': 50, 'SQ': 30, 'S': 20}, c
    dd = collections.Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 45 <= dd[2] <= 55 and 17 <= dd[3] <= 23, dd


_selfcheck()
