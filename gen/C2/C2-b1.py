# C2 新題 批次 C2-b1：折射現象（basic）、折射率與光速（index）
# focus：判斷偏折方向、速率／波長／頻率的改變
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401  (本批次不用，保留慣例)

TOPICS = {'basic': {'zh': '折射現象', 'en': 'Refraction'},
          'index': {'zh': '折射率與光速', 'en': 'Refractive index and speed of light'}}

c = 3.00e8
CS = r'$3.00\times10^{8}$ m s$^{-1}$'


# ---------------- 數字格式（四捨五入） ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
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


def dp(x, n=1):
    x = float('%.12g' % x)
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def sci(x, n=3):
    """科學記數法，回傳 LaTeX（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return m + r'\times10^{%d}' % e


def S_(x, n=3):
    return '$' + sci(x, n) + '$'


R = math.radians
D = math.degrees
sn = lambda a: math.sin(R(a))
cs = lambda a: math.cos(R(a))
tn = lambda a: math.tan(R(a))


def refr(n1, i, n2):
    """斯涅耳定律：n1 sin i = n2 sin r，回傳 r（度）。"""
    return D(math.asin(n1 * sn(i) / n2))


def A1(x):
    """角度取一位小數。"""
    return dp(x, 1)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def rayp(x, y, phi, L, opt='thick', out=True):
    """由 (x,y) 沿方向 phi 畫長 L 的光線（out=True：光線離開該點；False：光線射向該點）。"""
    ex, ey = x + L * cs(phi), y + L * sn(phi)
    return ray(x, y, ex, ey, opt) if out else ray(ex, ey, x, y, opt)


def P_(x, y, phi, L):
    return x + L * cs(phi), y + L * sn(phi)


def arc(cx, cy, a1, a2, r, lab=None, lr=None, opt='thin'):
    dlt = (a2 - a1) % 360
    if dlt > 180:
        a1, dlt = a2, 360 - dlt
    s = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        opt, cx + r * cs(a1), cy + r * sn(a1), a1, a1 + dlt, r)
    if lab:
        am = a1 + dlt / 2
        rr = lr if lr else r + 0.33 + max(0.0, 40 - dlt) * 0.012
        s += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (cx + rr * cs(am), cy + rr * sn(am), lab)
    return s


def node(x, y, t, pos='', opt=''):
    return r'\node[%s] at (%.3f,%.3f) {%s};' % (','.join(z for z in (pos, opt, 'inner sep=2pt') if z), x, y, t)


def dashl(x1, y1, x2, y2, opt='dashed'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (1.3pt);' % (x, y)


def shade(x1, y1, x2, y2, k=8):
    return r'\fill[black!%d] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (k, x1, y1, x2, y2)


def hline(x1, x2, y, opt='thick'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y, x2, y)


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab))


def eye(x, y, flip=False):
    k = -1 if flip else 1
    s = (r'\draw[line width=0.6pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
         r'.. controls (%.3f,%.3f) and (%.3f,%.3f) .. cycle;') % (
        x - 0.42 * k, y, x - 0.3 * k, y + 0.2, x - 0.05 * k, y + 0.18, x + 0.06 * k, y,
        x - 0.05 * k, y - 0.18, x - 0.3 * k, y - 0.2)
    s += r'\fill (%.3f,%.3f) circle (0.06);' % (x - 0.03 * k, y)
    return s


def tab(rows):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{|' + 'c|' * len(rows[0]) + r'}\hline '
    for r_ in rows:
        s += ' & '.join(r_) + r'\\\hline '
    return s + r'\end{tabular}}'


def L2(zh, en, lang):
    return zh if lang == 'zh' else en


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def two_media(lang, top, bot, shade_bot=True, w=3.0, h=2.4, kb=9, kt=0):
    """水平界面 y=0；上下兩介質，法線（虛線）經 O。"""
    b = ''
    if shade_bot and kb:
        b += shade(-w, -h, w, 0, kb)
    if kt:
        b += shade(-w, 0, w, h, kt)
    b += hline(-w, w, 0)
    b += dashl(0, -h + 0.2, 0, h - 0.2)
    b += node(w - 0.1, h - 0.35, L2(top[0], top[1], lang), 'left')
    b += node(-w + 0.1, -h + 0.35, L2(bot[0], bot[1], lang), 'right')
    return b


# --- b4：液體 → 空氣，候選折射光線 ---
def fig_b4(lang, i, cands):
    b = PIC + two_media(lang, ('空氣', 'air'), ('液體', 'liquid'))
    b += rayp(0, 0, 270 - i, 2.3, out=False)
    b += arc(0, 0, 270, 270 - i, 0.75, '$%d^\\circ$' % i, 1.08)
    for lab, a in cands:
        x, y = P_(0, 0, 90 - a, 2.0)
        b += dashl(0, 0, x, y, 'densely dotted,thick')
        b += node(*P_(0, 0, 90 - a, 2.28), lab)
    b += dot(0, 0) + node(0.05, -0.05, 'O', 'below right')
    return b + END


# --- b5：水 → 玻璃，候選折射光線 ---
def fig_b5(lang, i, cands):
    b = PIC + two_media(lang, ('水', 'water'), ('玻璃', 'glass'), kt=4, kb=14)
    b += rayp(0, 0, 90 + i, 2.3, out=False)
    b += arc(0, 0, 90, 90 + i, 0.75, '$%d^\\circ$' % i, 1.08)
    for lab, a in cands:
        x, y = P_(0, 0, -90 + a, 2.25)
        b += dashl(0, 0, x, y, 'densely dotted,thick')
        b += node(*P_(0, 0, -90 + a, 2.53), lab)
    b += dot(0, 0) + node(0.05, 0.05, 'O', 'above right')
    return b + END


# --- b7：水中的玻璃片，候選出射光線 ---
def fig_b7(lang, i, rg, cands):
    t = 1.1
    b = PIC + shade(-3.2, -3.0, 3.2, 2.0, 4) + shade(-3.2, -t, 3.2, 0, 16)
    b += hline(-3.2, 3.2, 0) + hline(-3.2, 3.2, -t)
    b += node(3.1, 1.7, L2('水', 'water', lang), 'left') + node(3.1, -2.7, L2('水', 'water', lang), 'left')
    b += node(-3.1, -t / 2, L2('玻璃片', 'glass plate', lang), 'right')
    x0 = -0.9
    b += dashl(x0, -0.7, x0, 1.6)
    b += rayp(x0, 0, 90 + i, 2.0, out=False)
    b += arc(x0, 0, 90, 90 + i, 0.7, '$%d^\\circ$' % i, 1.02)
    x1 = x0 + t * tn(rg)
    b += ray(x0, 0, x1, -t)
    b += dashl(x1, -t - 1.7, x1, -t + 0.6)
    b += dot(x0, 0) + dot(x1, -t)
    b += node(x0, 0, 'P', 'above right', 'xshift=1pt') + node(x1, -t, 'Q', 'above right', 'xshift=1pt')
    for lab, a in cands:
        x, y = P_(x1, -t, -90 + a, 1.7)
        b += dashl(x1, -t, x, y, 'densely dotted,thick')
        b += node(*P_(x1, -t, -90 + a, 1.95), lab)
    return b + END


# --- b8 / layers：三層介質 ---
def fig_layers(lang, names, angs, h=1.6, w=4.6, labs=None):
    b = PIC
    ks = [5, 14, 9]
    n = len(names)
    for k in range(n):
        b += shade(0, -k * h, w, -(k + 1) * h, ks[k % 3])
        b += node(w + 0.05, -(k + 0.5) * h, names[k], 'right')
    for k in range(n + 1):
        b += hline(0, w, -k * h, 'thick' if 0 < k < n else 'thin')
    x = 0.6
    pts = [(x, 0)]
    for k in range(n):
        x += h * tn(angs[k])
        pts.append((x, -(k + 1) * h))
    for k in range(n):
        b += ray(pts[k][0], pts[k][1], pts[k + 1][0], pts[k + 1][1])
    px, py = pts[1]
    b += dashl(px, py - 1.1, px, py + 1.1)
    b += arc(px, py, 90, 90 + angs[0], 0.7, r'{\footnotesize $%s^\circ$}' % (labs[0] if labs else angs[0]), 1.15)
    for k in range(1, n):
        px, py = pts[k]
        if k > 1:
            b += dashl(px, py - 1.1, px, py + 1.1)
        b += arc(px, py, 270, 270 + angs[k], 0.7)
        b += node(px - 0.06, py - 0.62, r'$%s^\circ$' % (labs[k] if labs else angs[k]), 'left')
    return b + END


# --- b21：角度由界面量起 ---
def fig_b21(lang, a1, a2):
    b = PIC + two_media(lang, ('介質 1', 'medium 1'), ('介質 2', 'medium 2'))
    i, r = 90 - a1, 90 - a2
    b += rayp(0, 0, 90 + i, 2.4, out=False) + rayp(0, 0, -90 + r, 2.4)
    b += arc(0, 0, 180, 90 + i, 1.0, '$%d^\\circ$' % a1, 1.35)
    b += arc(0, 0, 0, -90 + r, 0.8, '$%d^\\circ$' % a2, 1.12)
    b += dot(0, 0) + node(0.05, 0.05, 'O', 'above right')
    return b + END


# --- 三稜鏡 ---
def prism_pts(s=3.4):
    hgt = s * math.sqrt(3) / 2
    return (0, hgt), (-s / 2, 0), (s / 2, 0)


def fig_prism(lang, i, cands=None, labels=True):
    A, B, C = prism_pts()
    b = PIC + r'\fill[black!10] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (A + B + C)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (A + B + C)
    Px, Py = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
    nin = -30  # AB 面向內的法線方向
    b += dashl(*P_(Px, Py, nin + 180, 1.3), *P_(Px, Py, nin, 1.0))
    b += rayp(Px, Py, nin + 180 + i, 2.0, out=False)
    b += arc(Px, Py, nin + 180, nin + 180 + i, 0.6, '$%d^\\circ$' % i, 0.95)
    if cands:
        for lab, phi in cands:
            x, y = P_(Px, Py, phi, 0.95)
            b += dashl(Px, Py, x, y, 'densely dotted,thick')
            b += node(*P_(Px, Py, phi, 1.17), lab)
    b += dot(Px, Py) + node(*P_(Px, Py, 100, 0.3), 'P')
    if labels:
        b += node(*A, 'A', 'above') + node(*B, 'B', 'below left') + node(*C, 'C', 'below right')
    b += node(0, -0.3, L2('玻璃', 'glass', lang), 'below')
    return b + END


# --- b31：辨認折射角 ---
def fig_b31(lang, i, r):
    b = PIC + two_media(lang, ('空氣', 'air'), ('玻璃', 'glass'), kb=12)
    b += rayp(0, 0, 270 - i, 2.3, out=False) + rayp(0, 0, 90 - r, 2.3)
    b += arc(0, 0, 270, 270 - i, 0.65, '$w$', 0.92)
    b += arc(0, 0, 180, 270 - i, 1.15, '$x$', 1.42)
    b += arc(0, 0, 90, 90 - r, 0.65, '$y$', 0.92)
    b += arc(0, 0, 0, 90 - r, 1.15, '$z$', 1.42)
    b += dot(0, 0) + node(0.05, -0.05, 'O', 'below right')
    return b + END


# --- 平面波陣面（方格紙，正方形格） ---
def fig_wf_v(lang, sq, segs, H=8):
    """波陣面垂直，波向右傳播；segs = [(名稱, 每個波長的格數, 波長數, 灰度)]。"""
    b = PIC
    x = 0.0
    xs = []
    for name, nsq, nw, k in segs:
        wd = nsq * nw
        b += shade(x, 0, x + wd * sq, H * sq, k)
        xs.append((x, x + wd * sq, name))
        x += wd * sq
    b += r'\draw[gray!55,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (sq, x, H * sq)
    x = 0.0
    for name, nsq, nw, k in segs:
        for j in range(nw + 1):
            if j == 0 and x > 0:
                continue
            xx = x + j * nsq * sq
            b += r'\draw[line width=1.2pt] (%.3f,0) -- (%.3f,%.3f);' % (xx, xx, H * sq)
        x += nsq * nw * sq
    for x0, x1, name in xs:
        b += node((x0 + x1) / 2, H * sq, name, 'above')
    for x0, x1, name in xs[1:]:
        b += r'\draw[thick,dashed] (%.3f,-0.25) -- (%.3f,%.3f);' % (x0, x0, H * sq + 0.05)
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,-0.45) -- (%.3f,-0.45);' % (0.2, 1.4)
    b += node(1.45, -0.45, L2('傳播方向', 'direction of travel', lang), 'right')
    return b + END


def fig_wf_h(lang, sq, nx, ny, W=10, nwx=3, nwy=3):
    """波陣面水平，波向下傳播，由 X 進入 Y。"""
    hx, hy = nx * nwx, ny * nwy
    b = PIC + shade(0, 0, W * sq, hx * sq, 5) + shade(0, -hy * sq, W * sq, 0, 15)
    b += r'\draw[gray!55,very thin,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (sq, -hy * sq, W * sq, hx * sq)
    b += hline(-0.3, W * sq + 0.3, 0, 'thick,dashed')
    for j in range(1, nwx + 1):
        y = j * nx * sq
        b += r'\draw[line width=1.2pt] (0,%.3f) -- (%.3f,%.3f);' % (y, W * sq, y)
    for j in range(1, nwy + 1):
        y = -j * ny * sq
        b += r'\draw[line width=1.2pt] (0,%.3f) -- (%.3f,%.3f);' % (y, W * sq, y)
    b += r'\draw[line width=1.2pt] (0,0) -- (%.3f,0);' % (W * sq)
    b += node(W * sq + 0.35, hx * sq / 2, L2('介質 X', 'medium X', lang), 'right')
    b += node(W * sq + 0.35, -hy * sq / 2, L2('介質 Y', 'medium Y', lang), 'right')
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (-0.5,%.3f) -- (-0.5,%.3f);' % (hx * sq - 0.3, hx * sq - 1.5)
    b += node(-0.55, hx * sq - 0.9, L2('傳播方向', 'direction', lang), 'left')
    return b + END


# --- SQ 用圖 ---
def fig_air_water(lang, a_surf, O='O', bot=('水', 'water')):
    """BS1：空氣 → 水；入射光線與水面成 a_surf。"""
    b = PIC + two_media(lang, ('空氣', 'air'), bot)
    b = b.replace(dashl(0, -2.4 + 0.2, 0, 2.4 - 0.2), '')
    i = 90 - a_surf
    b += rayp(0, 0, 90 + i, 2.5, out=False)
    b += arc(0, 0, 180, 90 + i, 1.0, '$%d^\\circ$' % a_surf, 1.35)
    b += dot(0, 0) + node(0, 0, O, 'below', 'yshift=-1pt')
    return b + END


def fig_tank_wall(lang, i):
    """BS2：魚缸壁（頂視）：水 | 玻璃 | 空氣，光線由水射向 P。"""
    t = 0.9
    b = PIC + shade(-3.2, -2.0, 0, 2.0, 5) + shade(0, -2.0, t, 2.0, 16)
    b += r'\draw[thick] (0,-2.0) -- (0,2.0); \draw[thick] (%.3f,-2.0) -- (%.3f,2.0);' % (t, t)
    b += node(-1.6, -1.75, L2('水', 'water', lang)) + node(t / 2, -2.0, L2('玻璃', 'glass', lang), 'below')
    b += node(t + 1.4, -1.75, L2('空氣', 'air', lang))
    b += dashl(-1.6, 0, t + 1.6, 0)
    b += rayp(0, 0, 180 + i, 2.6, out=False)
    b += arc(0, 0, 180, 180 + i, 0.8, '$%d^\\circ$' % i, 1.12)
    b += dot(0, 0) + node(0, 0, 'P', 'above right', 'xshift=1pt')
    b += dashl(t, -1.3, t, 1.3, 'draw=none')
    return b + END


def fig_oil_water(lang, i, ro, rw):
    """BS3：燒杯內油浮在水面，光線由空氣射入。"""
    ho, hw = 2.0, 2.0
    b = PIC + shade(-2.8, -ho, 2.8, 0, 12) + shade(-2.8, -ho - hw, 2.8, -ho, 6)
    b += hline(-2.8, 2.8, 0) + hline(-2.8, 2.8, -ho)
    b += r'\draw[very thick] (-2.8,1.3) -- (-2.8,%.3f) -- (2.8,%.3f) -- (2.8,1.3);' % (-ho - hw, -ho - hw)
    b += node(2.7, 0.75, L2('空氣', 'air', lang), 'left') + node(2.7, -ho / 2, L2('油', 'oil', lang), 'left')
    b += node(2.7, -ho - hw / 2, L2('水', 'water', lang), 'left')
    x0 = -1.4
    b += dashl(x0, -1.5, x0, 1.6)
    b += rayp(x0, 0, 90 + i, 1.75, out=False)
    b += arc(x0, 0, 90, 90 + i, 0.6, '$%d^\\circ$' % i, 0.9)
    x1 = x0 + ho * tn(ro)
    b += ray(x0, 0, x1, -ho)
    b += arc(x0, 0, 270, 270 + ro, 0.75) + node(x0 - 0.06, -0.65, r'$%s^\circ$' % A1(ro), 'left')
    x2 = x1 + (hw - 0.1) * tn(rw)
    b += ray(x1, -ho, x2, -ho - hw + 0.1)
    b += dashl(x1, -ho - 1.5, x1, -ho + 0.6)
    b += arc(x1, -ho, 270, 270 + rw, 0.75) + node(x1 - 0.06, -ho - 0.65, r'$%s^\circ$' % A1(rw), 'left')
    return b + END


def fig_block_top(lang, i, rg):
    """BS4：長方形玻璃塊（頂視），光線穿過 P、Q。"""
    W, H = 4.6, 1.8
    b = PIC + shade(-W / 2, -H, W / 2, 0, 12) + r'\draw[thick] (%.3f,%.3f) rectangle (%.3f,0);' % (-W / 2, -H, W / 2)
    x0 = -1.1
    x1 = x0 + H * tn(rg)
    b += dashl(x0, -0.8, x0, 1.0) + dashl(x1, -H - 1.0, x1, -H + 0.8)
    b += rayp(x0, 0, 90 + i, 2.0, out=False) + ray(x0, 0, x1, -H) + rayp(x1, -H, -90 + i, 1.8)
    b += arc(x0, 0, 90, 90 + i, 0.6, '$%d^\\circ$' % i, 0.92)
    b += dot(x0, 0) + dot(x1, -H) + node(x0, 0, 'P', 'above right', 'xshift=1pt') + node(x1, -H, 'Q', 'below left', 'xshift=-1pt')
    b += node(W / 2 - 0.1, -H + 0.3, L2('玻璃', 'glass', lang), 'left')
    b += node(W / 2 - 0.1, 0.4, L2('空氣', 'air', lang), 'left')
    return b + END


def fig_sugar(lang):
    """BS7：糖溶液水缸，激光水平射入後向下彎曲。"""
    W, H = 6.0, 2.6
    b = PIC
    for k in range(10):
        b += shade(0, H - (k + 1) * H / 10, W, H - k * H / 10, 2 + 2 * k)
    b += r'\draw[very thick] (0,%.3f) -- (0,0) -- (%.3f,0) -- (%.3f,%.3f);' % (H + 0.3, W, W, H + 0.3)
    b += hline(0, W, H, 'thin')
    b += r'\draw[thick] (-1.5,1.75) rectangle (-0.55,2.05); \fill (-0.55,1.83) rectangle (-0.45,1.97);'
    b += node(-1.0, 1.75, L2('激光筆', 'laser', lang), 'below')
    pts = [(-0.45 + t * (W + 0.45) / 20, 1.9 - 0.0 if t == 0 else 1.9) for t in range(21)]
    pts = []
    for t in range(21):
        x = -0.45 + t * (W - 0.05 + 0.45) / 20
        y = 1.9 if x <= 0 else 1.9 - 0.045 * x * x
        pts.append((x, y))
    half = pts[:11]
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in half)
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % p for p in pts[10:])
    b += node(W + 0.1, H - 0.2, L2('上層：較稀', 'top: dilute', lang), 'right')
    b += node(W + 0.1, 0.25, L2('底層：較濃', 'bottom: concentrated', lang), 'right')
    return b + END


def fig_torch(lang, i):
    """BS9：水中電筒射向水面的 X 點。"""
    b = PIC + two_media(lang, ('空氣', 'air'), ('水', 'water'))
    x, y = P_(0, 0, 270 - i, 2.2)
    b += ray(x, y, 0, 0)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=white] (-0.55,-0.14) rectangle (0,0.14); \draw[thick,fill=white] (0,-0.2) -- (0.18,-0.24) -- (0.18,0.24) -- (0,0.2) -- cycle;\end{scope}' % (
        *P_(0, 0, 270 - i, 2.45), 90 - i)
    b += arc(0, 0, 270, 270 - i, 0.9, '$%d^\\circ$' % i, 1.5)
    b += dot(0, 0) + node(0, 0, 'X', 'above left', 'xshift=-1pt')
    return b + END


def fig_double(lang, i):
    """BS11：雙層玻璃窗（截面）。"""
    t, gap = 0.5, 1.0
    b = PIC
    xs = [0, t, t + gap, 2 * t + gap]
    b += shade(xs[0], -2.0, xs[1], 2.0, 16) + shade(xs[2], -2.0, xs[3], 2.0, 16)
    for xx in xs:
        b += r'\draw[thick] (%.3f,-2.0) -- (%.3f,2.0);' % (xx, xx)
    b += node(-1.6, -1.8, L2('空氣（室外）', 'air (outside)', lang))
    b += node(xs[1] + gap / 2, -2.0, L2('空氣', 'air', lang), 'below')
    b += node(xs[3] + 1.5, -1.8, L2('空氣（室內）', 'air (inside)', lang))
    b += node(t / 2, 2.0, L2('玻璃', 'glass', lang), 'above') + node(xs[2] + t / 2, 2.0, L2('玻璃', 'glass', lang), 'above')
    b += dashl(-1.5, 0, 0.6, 0)
    b += rayp(0, 0, 180 + i, 2.6, out=False)
    b += arc(0, 0, 180, 180 + i, 0.8, '$%d^\\circ$' % i, 1.12)
    b += dot(0, 0) + node(0, 0, 'P', 'above right', 'xshift=1pt')
    return b + END


def fig_tank_top(lang, i):
    """BS14：長方形水缸（頂視），激光射向左壁的 O。"""
    W, H = 4.0, 2.8
    b = PIC + shade(0, 0, W, H, 7) + r'\draw[thick] (0,0) rectangle (%.3f,%.3f);' % (W, H)
    y0 = 1.9
    b += dashl(-1.2, y0, 1.4, y0)
    x, y = P_(0, y0, 180 + i, 2.0)
    b += ray(x, y, 0, y0)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick] (-0.75,-0.13) rectangle (0,0.13); \fill (0,-0.06) rectangle (0.08,0.06);\end{scope}' % (
        *P_(0, y0, 180 + i, 2.12), i)
    b += arc(0, y0, 180, 180 + i, 0.7, '$%d^\\circ$' % i, 1.0)
    b += dot(0, y0) + node(0, y0, 'O', 'above right', 'xshift=1pt')
    b += node(W / 2, 0.45, L2('水', 'water', lang)) + node(W / 2, H, L2('（頂視圖）', '(top view)', lang), 'above')
    b += node(*P_(0, y0, 180 + i, 2.45), L2('激光筆', 'laser pen', lang), 'left', 'xshift=-8pt')
    return b + END


def fig_cup(lang):
    """BS15：空杯中的硬幣被杯邊擋住。"""
    W, H = 2.6, 2.2
    b = PIC + r'\draw[very thick] (0,%.3f) -- (0,0) -- (%.3f,0) -- (%.3f,%.3f);' % (H, W, W, H)
    b += r'\fill[black!45] (1.3,0.06) ellipse (0.35 and 0.06);'
    b += node(1.3, 0.12, L2('硬幣', 'coin', lang), 'above')
    ex, ey = -2.6, 2.75
    b += eye(ex + 0.42, ey) if False else eye(ex, ey)
    # 視線經過杯邊 (0,H)
    sl = (ey - H) / (0 - ex)
    xe = W
    ye = H - sl * W
    b += dashl(ex + 0.1, ey, xe, ye, 'densely dashed')
    b += node(ex, ey, L2('眼睛', 'eye', lang), 'above', 'yshift=2pt')
    return b + END


def fig_refl_refr(lang, i):
    """BS16：光線射到水面，部分反射、部分折射。"""
    b = PIC + two_media(lang, ('空氣', 'air'), ('水', 'water'))
    r = refr(1, i, 1.33)
    b += rayp(0, 0, 90 + i, 2.4, out=False) + rayp(0, 0, 90 - i, 2.4) + rayp(0, 0, -90 + r, 2.4)
    b += arc(0, 0, 90, 90 + i, 0.7, '$%d^\\circ$' % i, 1.02)
    b += node(*P_(0, 0, 90 + i, 2.4), L2('入射光線', 'incident ray', lang), 'left')
    b += node(*P_(0, 0, 90 - i, 2.4), L2('反射光線', 'reflected ray', lang), 'right')
    b += node(*P_(0, 0, -90 + r, 2.4), L2('折射光線', 'refracted ray', lang), 'right')
    b += dot(0, 0) + node(0, 0, 'O', 'below left', 'xshift=-1pt')
    b = b.replace(node(-3.0 + 0.1, -2.4 + 0.35, L2('水', 'water', lang), 'right'), node(-2.9, -2.05, L2('水', 'water', lang), 'right'))
    return b + END


def fig_glass_on_water(lang, i):
    """BS20：玻璃塊下表面與水接觸。"""
    b = PIC + shade(-3.0, 0, 3.0, 2.2, 16) + shade(-3.0, -1.8, 3.0, 0, 5) + hline(-3.0, 3.0, 0)
    b += node(2.9, 1.9, L2('玻璃', 'glass', lang), 'left') + node(2.9, -1.5, L2('水', 'water', lang), 'left')
    b += dashl(0, -1.5, 0, 1.9)
    b += rayp(0, 0, 90 + i, 2.2, out=False)
    b += arc(0, 0, 90, 90 + i, 0.9, '$%d^\\circ$' % i, 1.55)
    b += dot(0, 0) + node(0, 0, 'Y', 'below right', 'xshift=1pt')
    return b + END


def fig_tube(lang, Lm):
    """XS5：光脈衝穿過一條注滿液體的長管。"""
    b = PIC + shade(0, 0, 6.0, 0.8, 10) + r'\draw[thick] (0,0) rectangle (6.0,0.8);'
    b += r'\draw[thick] (-2.0,0.25) rectangle (-1.1,0.55); \fill (-1.1,0.33) rectangle (-1.0,0.47);'
    b += node(-1.55, 0.25, L2('脈衝激光', 'pulsed laser', lang), 'below')
    b += r'\draw[thick] (-0.35,0.15) rectangle (-0.1,0.65); \draw[thick] (6.1,0.15) rectangle (6.35,0.65);'
    b += node(-0.22, 0.65, L2('探測器 1', 'detector 1', lang), 'above', 'yshift=6pt')
    b += node(6.22, 0.65, L2('探測器 2', 'detector 2', lang), 'above', 'yshift=6pt')
    b += ray(0.05, 0.4, 5.95, 0.4)
    b += node(3.0, 0.8, L2('液體', 'liquid', lang), 'above')
    b += dimh(0, 6.0, -0.35, '%s m' % Lm)
    return b + END


def fig_slab(lang, i, rg, tcm):
    """XS9：玻璃片，光線由空氣射入，在玻璃內行走。"""
    H = 1.6
    b = PIC + shade(-3.0, -H, 3.0, 0, 14) + hline(-3.0, 3.0, 0) + hline(-3.0, 3.0, -H)
    x0 = -1.0
    x1 = x0 + H * tn(rg)
    b += dashl(x0, -0.6, x0, 1.6) + rayp(x0, 0, 90 + i, 2.0, out=False) + ray(x0, 0, x1, -H)
    b += arc(x0, 0, 90, 90 + i, 0.6, '$%s^\\circ$' % (A1(i) if abs(i - round(i)) > 1e-9 else '%d' % i), 1.15)
    b += dot(x0, 0) + dot(x1, -H) + node(x0, 0, 'A', 'above right', 'xshift=1pt') + node(x1, -H, 'B', 'below')
    b += dimv(2.3, -H, 0, '%s cm' % tcm)
    b += node(-2.9, -H + 0.3, L2('玻璃', 'glass', lang), 'right') + node(2.9, 0.4, L2('空氣', 'air', lang), 'left')
    return b + END


# ---------------- 題目 helper ----------------
Q = []
CHECK = []
_cnt = {L: 0 for L in 'ABCD'}
_rng = random.Random(2026)


def _pick():
    m = min(_cnt.values())
    c_ = [L for L in 'ABCD' if _cnt[L] == m]
    return _rng.choice(c_)


def _sub(s, letters):
    for k, v in letters.items():
        s = s.replace(k, v)
    return s


def M(diff, topic, zh, en, ok, wrong, why_zh, why_en, letter=None, **kw):
    """自動決定正確答案的位置。why 內 @K 代表正確選項字母，@0 @1 @2 代表三個錯誤選項的字母。"""
    letter = letter or _pick()
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, ok)
    wl = [L for L in 'ABCD' if L != letter]
    lm = {'@K': letter, '@0': wl[0] if False else 'ABCD'[[j for j in range(4) if j != pos][0]],
          '@1': 'ABCD'[[j for j in range(4) if j != pos][1]], '@2': 'ABCD'[[j for j in range(4) if j != pos][2]]}
    # 錯誤選項按原次序放入其餘位置
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': _sub(why_zh, lm), 'why_en': _sub(why_en, lm)}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], ok[0] if isinstance(ok, tuple) else ok, letter))
        CHECK.append((d['opts_en'], ok[1] if isinstance(ok, tuple) else ok, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, ok, letter))
    d.update(kw)
    _cnt[letter] += 1
    Q.append(d)
    return d


def MF(diff, topic, zh, en, opts_zh, opts_en, letter, why_zh, why_en, **kw):
    """選項次序固定（判斷題、圖中標籤）。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if opts_en is None:
        d['opts'] = list(opts_zh)
    else:
        d['opts_zh'], d['opts_en'] = list(opts_zh), list(opts_en)
    d.update(kw)
    _cnt[letter] += 1
    Q.append(d)
    return d


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def SS(diff, topic, marks, lines, zh, en, ans_zh, ans_en):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    Q.append(d)
    return d


ABCD = ['A', 'B', 'C', 'D']
S3 = {'zh': {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
             '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'},
      'en': {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
             '23': '(2) and (3) only', '123': '(1), (2) and (3)'}}


def o3(*keys):
    return [S3['zh'][k] for k in keys], [S3['en'][k] for k in keys]


# ======================================================================
# 折射現象（basic）MC 33 題
# ======================================================================
T = 'basic'

M(1, T, r'一條光線由空氣斜射入水中。下列哪一項正確描述光線進入水後的情況？',
  r'A ray of light passes obliquely from air into water. Which of the following correctly describes the ray after it enters the water?',
  ('偏向法線，速率減少', 'It bends towards the normal and its speed decreases.'),
  [('偏離法線，速率減少', 'It bends away from the normal and its speed decreases.'),
   ('偏向法線，速率增加', 'It bends towards the normal and its speed increases.'),
   ('偏離法線，速率增加', 'It bends away from the normal and its speed increases.')],
  r'水是光密介質，光在水中較慢。光線斜射入光較慢的介質時偏向法線。@0 把偏折方向弄反了；@1 和 @2 誤以為光在水中較快。',
  r'Water is optically denser: light travels more slowly in it. A ray entering a medium in which light is slower bends towards the normal. @0 has the bending the wrong way round; @1 and @2 wrongly think light is faster in water.')

M(1, T, r'一條光線沿法線由玻璃射入空氣。下列哪一項正確描述光線進入空氣後的情況？',
  r'A ray of light travels along the normal from glass into air. Which of the following correctly describes the ray after it enters the air?',
  ('方向不變，速率增加', 'Its direction is unchanged and its speed increases.'),
  [('方向不變，速率不變', 'Its direction and its speed are both unchanged.'),
   ('偏離法線，速率增加', 'It bends away from the normal and its speed increases.'),
   ('偏向法線，速率減少', 'It bends towards the normal and its speed decreases.')],
  r'入射角為 0° 時折射角也是 0°，光線不偏折；但光由玻璃進入空氣，速率仍然增加。@0 誤以為方向不變即速率不變；@1 忘記沿法線射入不會偏折；@2 方向和速率都錯。',
  r'When the angle of incidence is 0°, the angle of refraction is also 0°, so the ray is not bent; but light going from glass into air still speeds up. @0 wrongly thinks that an unchanged direction means an unchanged speed; @1 forgets that a ray along the normal is not bent; @2 is wrong on both counts.')

M(1, T, r'一束單色光由水斜射入一顆鑽石。以下哪一個物理量保持不變？',
  r'A beam of monochromatic light passes obliquely from water into a diamond. Which of the following quantities remains unchanged?',
  ('頻率', 'frequency'),
  [('速率', 'speed'), ('波長', 'wavelength'), ('傳播方向', 'direction of travel')],
  r'光的頻率由光源決定，進入另一介質時不變。鑽石的折射率比水大，光的速率減少，波長也隨之變短（@0、@1 錯）；斜射時光線偏向法線，方向改變（@2 錯）。',
  r'The frequency of light is fixed by the source and does not change when the light enters another medium. Diamond has a higher refractive index than water, so the speed decreases and the wavelength becomes shorter (@0, @1 wrong); the oblique ray bends towards the normal, so its direction changes (@2 wrong).')

# b4（圖：液體 → 空氣）
_i4 = 35
_r4 = refr(1.40, _i4, 1.0)
MF(2, T, r'一條光線由某液體射向液面的 O 點，然後進入空氣，如圖所示。虛線 A、B、C 及 D 中，哪一條最能表示空氣中的折射光線？',
   r'A ray of light in a liquid strikes the surface at O and passes into the air, as shown. Which of the dashed lines A, B, C and D best represents the refracted ray in the air?',
   ABCD, None, 'B',
   r'光由液體（光密）進入空氣（光疏）時偏離法線，折射角大於入射角 35°，而且折射光線在法線的另一邊，所以是 B。C 沿原來方向直線前進（沒有偏折）；D 偏向法線；A 與入射光線在法線同一邊，不可能。',
   r'Light going from a liquid (optically denser) into air (optically less dense) bends away from the normal: the angle of refraction is greater than the angle of incidence 35°, and the refracted ray is on the other side of the normal. So it is B. C continues in the original direction (no bending); D bends towards the normal; A is on the same side of the normal as the incident ray, which is impossible.',
   **figs(fig_b4, _i4, [('A', -28), ('B', _r4), ('C', _i4), ('D', 16)]))

# b5（圖：水 → 玻璃）
_i5 = 70
_r5 = refr(1.33, _i5, 1.50)
_a5 = refr(1.00, _i5, 1.50)  # 誤當作由空氣射入玻璃
MF(2, T, r'水中一條光線射到水與玻璃的界面上的 O 點，如圖所示。水和玻璃的折射率分別為 1.33 和 1.50。虛線 A、B、C 及 D 中，哪一條最能表示玻璃內的折射光線？',
   r'A ray of light in water strikes the water–glass boundary at O, as shown. The refractive indices of water and glass are 1.33 and 1.50 respectively. Which of the dashed lines A, B, C and D best represents the refracted ray in the glass?',
   ABCD, None, 'D',
   r'玻璃的折射率比水的大，光線由水進入玻璃時偏向法線。由 $1.33\sin70^\circ=1.50\sin r$ 得 $r=%s^\circ$，所以是 D。C 沒有偏折；A 偏折過多（$%s^\circ$，誤當作光由空氣射入玻璃）；B 與入射光線在法線同一邊。' % (A1(_r5), A1(_a5)),
   r'Glass has a higher refractive index than water, so the ray bends towards the normal on entering the glass. From $1.33\sin70^\circ=1.50\sin r$, $r=%s^\circ$, so it is D. C is not bent; A bends too much ($%s^\circ$, as if the light entered the glass from air); B is on the same side of the normal as the incident ray.' % (A1(_r5), A1(_a5)),
   **figs(fig_b5, _i5, [('A', _a5), ('B', -30), ('C', _i5), ('D', _r5)]))

MF(2, T, r'光由透明介質 X 進入透明介質 Y 時速率減少。以下哪些陳述是正確的？\par (1) 光線斜射入 Y 時會偏向法線。\par (2) 光在 Y 中的波長比在 X 中的短。\par (3) 光在 Y 中的頻率比在 X 中的低。',
   r'Light slows down when it passes from transparent medium X into transparent medium Y. Which of the following statements is/are correct?\par (1) A ray entering Y obliquely bends towards the normal.\par (2) The wavelength of the light in Y is shorter than that in X.\par (3) The frequency of the light in Y is lower than that in X.',
   *o3('1', '2', '12', '123'), 'C',
   r'(1) 正確：Y 是光密介質，斜射的光線偏向法線。(2) 正確：頻率不變，波長與速率成正比，速率減少則波長變短。(3) 錯誤：頻率由光源決定，進入另一介質時不變。',
   r'(1) Correct: Y is optically denser, so an oblique ray bends towards the normal. (2) Correct: the frequency is unchanged, so the wavelength is proportional to the speed; a lower speed means a shorter wavelength. (3) Incorrect: the frequency is fixed by the source and does not change in a new medium.')

# b7（圖：水中玻璃片）
_i7 = 40
_r7 = refr(1.33, _i7, 1.50)
MF(2, T, r'一塊兩面平行的玻璃片水平地浸在一缸水中。水中一條光線在 P 點射入玻璃片，然後由下表面的 Q 點射出，如圖所示。虛線 A、B、C 及 D 中，哪一條最能表示由 Q 點射出的光線？',
   r'A parallel-sided glass plate is placed horizontally in a tank of water. A ray of light in the water enters the plate at P and leaves the lower surface at Q, as shown. Which of the dashed lines A, B, C and D best represents the ray leaving Q?',
   ABCD, None, 'A',
   r'光線在 P 點由水進入玻璃，偏向法線；在 Q 點由玻璃回到水中，偏離法線，偏折程度與在 P 點的相同而方向相反。因為兩個表面平行，射出的光線與入射光線平行，與法線成 40°，即 A。B 偏離得太多（像射入空氣）；C 沿法線；D 仍然偏向法線。',
   r'At P the ray goes from water into glass and bends towards the normal; at Q it goes from glass back into water and bends away from the normal by the same amount. As the two surfaces are parallel, the emergent ray is parallel to the incident ray, at 40° to the normal: A. B bends away too much (as if it entered air); C is along the normal; D is still bent towards the normal.',
   **figs(fig_b7, _i7, _r7, [('A', _i7), ('B', 62), ('C', 0), ('D', 22)]))

# b8（圖：三層）
_a8 = [40, 28, 35]
M(2, T, r'一條光線穿過三層互相平行的透明介質 X、Y 和 Z，光線在各層中與法線所成的角如圖所示。以下哪一項正確比較光在三種介質中的速率？',
  r'A ray of light passes through three parallel layers of transparent media X, Y and Z. The angles between the ray and the normal in the layers are shown. Which of the following correctly compares the speed of light in the three media?',
  ('X > Z > Y', 'X > Z > Y'),
  [('Y > Z > X', 'Y > Z > X'), ('X > Y > Z', 'X > Y > Z'), ('Z > X > Y', 'Z > X > Y')],
  r'各層界面平行，光線與法線所成的角越大，該介質的折射率越小，光在其中越快。角度：X 40°、Z 35°、Y 28°，所以速率 X > Z > Y。@0 把次序倒轉（以為角越大越慢）；@1 只按光線經過的次序排列；@2 把 X 和 Z 的次序弄錯。',
  r'The boundaries are parallel, so the larger the angle between the ray and the normal in a layer, the smaller the refractive index and the faster the light. Angles: X 40°, Z 35°, Y 28°, so the speeds are X > Z > Y. @0 reverses the order (thinks a larger angle means slower); @1 simply follows the order in which the ray passes; @2 mixes up X and Z.',
  **figs(lambda lang: fig_layers(lang, ['X', 'Y', 'Z'], _a8)))

M(1, T, r'把一枝鉛筆斜放入一杯水中，鉛筆看來在水面處「折曲」了。以下哪一項是最好的解釋？',
  r'A pencil is placed at a slant in a glass of water. The pencil appears to be "bent" at the water surface. Which of the following is the best explanation?',
  ('由鉛筆在水中部分發出的光離開水面時偏離法線。', 'Light from the part of the pencil under water bends away from the normal as it leaves the water surface.'),
  [('由鉛筆在水中部分發出的光離開水面時偏向法線。', 'Light from the part of the pencil under water bends towards the normal as it leaves the water surface.'),
   ('水把鉛筆放大了。', 'The water magnifies the pencil.'),
   ('水面把鉛筆的光反射到眼睛。', 'The water surface reflects light from the pencil into the eye.')],
  r'光由水進入空氣時偏離法線，眼睛沿進入眼睛的光線反方向看去，所以水中部分看來較高，鉛筆像在水面折曲。@0 把偏折方向弄反了；@1 不能解釋折曲；@2 反射形成的像在水面上方，不是令水中部分看似升高的原因。',
  r'Light going from water into air bends away from the normal. The eye traces the rays entering it back in straight lines, so the part under water appears raised and the pencil looks bent at the surface. @0 has the bending the wrong way; @1 does not explain the bend; @2: a reflected image appears above the surface and does not make the submerged part look raised.')

_i10, _r10 = 50, refr(1, 50, 1.50)
M(2, T, r'一條光線由空氣射入玻璃，入射角為 50°，折射角為 %s°。光線進入玻璃後，與原來的方向相差多少度？' % A1(_r10),
  r'A ray of light passes from air into glass. The angle of incidence is 50° and the angle of refraction is %s°. Through what angle is the ray turned from its original direction on entering the glass?' % A1(_r10),
  A1(_i10 - _r10) + '°', [A1(_i10 + _r10) + '°', A1(90 - _r10) + '°', '40.0°'],
  r'偏向角 $=i-r=50^\circ-%s^\circ=%s^\circ$。@0 把兩角相加；@1 用了 $90^\circ-r$（折射光線與界面的夾角）；@2 用了 $90^\circ-i$。' % (A1(_r10), A1(_i10 - _r10)),
  r'Angle of deviation $=i-r=50^\circ-%s^\circ=%s^\circ$. @0 adds the two angles; @1 uses $90^\circ-r$ (the angle between the refracted ray and the surface); @2 uses $90^\circ-i$.' % (A1(_r10), A1(_i10 - _r10)))

M(1, T, r'一條光線由玻璃斜射入空氣。比較折射角和入射角，以下哪一項正確？',
  r'A ray of light passes obliquely from glass into air. Which of the following correctly compares the angle of refraction with the angle of incidence?',
  ('折射角大於入射角', 'The angle of refraction is greater than the angle of incidence.'),
  [('折射角小於入射角', 'The angle of refraction is smaller than the angle of incidence.'),
   ('折射角等於入射角', 'The angle of refraction equals the angle of incidence.'),
   ('折射角必定是 90°', 'The angle of refraction must be 90°.')],
  r'光由光密介質（玻璃）斜射入光疏介質（空氣）時偏離法線，所以折射角大於入射角。@0 是光由空氣射入玻璃的情況；@1 只在沿法線射入時才成立（兩者都是 0°）；@2 只在入射角等於臨界角時才成立。',
  r'A ray passing obliquely from an optically denser medium (glass) into a less dense one (air) bends away from the normal, so the angle of refraction is greater. @0 describes light going from air into glass; @1 is true only along the normal (both 0°); @2 is true only when the angle of incidence equals the critical angle.')

MF(2, T, r'同一單色光分別在透明物質 P 和透明物質 Q 中以相同的入射角射向物質與空氣的界面，並進入空氣。由 P 射出的光線比由 Q 射出的光線偏離法線較多。以下哪些陳述是正確的？\par (1) P 的折射率比 Q 的大。\par (2) 光在 P 中的速率比在 Q 中的小。\par (3) 光在 P 中的波長比在 Q 中的長。',
   r'The same monochromatic light in transparent substance P and in transparent substance Q strikes the boundary with air at the same angle of incidence and passes into the air. The ray leaving P is bent further away from the normal than the ray leaving Q. Which of the following statements is/are correct?\par (1) P has a higher refractive index than Q.\par (2) Light travels more slowly in P than in Q.\par (3) The wavelength of the light in P is longer than that in Q.',
   *o3('12', '13', '23', '123'), 'A',
   r'由 P 射出時偏折較多，表示光由 P 進入空氣時速率改變較大，即光在 P 中較慢、P 的折射率較大，(1)、(2) 正確。(3) 錯誤：頻率相同，速率較小則波長較短，所以光在 P 中的波長較短。',
   r'The ray leaving P is bent more, so the change in speed from P to air is larger: light is slower in P and P has the higher refractive index, so (1) and (2) are correct. (3) is incorrect: the frequency is the same, so the smaller speed in P means a shorter wavelength in P.')

M(1, T, r'物理學中，「光密介質」是指',
  r'In physics, an "optically denser medium" is a medium',
  ('光在其中的速率較小的介質。', 'in which light travels more slowly.'),
  [('密度（每單位體積的質量）較大的介質。', 'that has a greater density (mass per unit volume).'),
   ('光在其中的頻率較高的介質。', 'in which light has a higher frequency.'),
   ('光在其中的波長較長的介質。', 'in which light has a longer wavelength.')],
  r'光密、光疏是比較光在兩介質中的速率：光在光密介質中較慢，折射率較大。@0 混淆了光密程度與質量密度（例如油的密度比水小，但油的折射率比水大）；@1 頻率不會改變；@2 光在光密介質中的波長較短。',
  r'"Optically denser" compares the speed of light in two media: light is slower in the optically denser one, which has the larger refractive index. @0 confuses optical density with mass density (e.g. oil is less dense than water but has a higher refractive index); @1 the frequency does not change; @2 the wavelength is shorter in the optically denser medium.')

MF(2, T, r'一條單色光線沿法線由空氣射入水中。以下哪些陳述是正確的？\par (1) 光線的方向不變。\par (2) 光的速率減少。\par (3) 光的波長不變。',
   r'A ray of monochromatic light travels along the normal from air into water. Which of the following statements is/are correct?\par (1) The direction of the ray is unchanged.\par (2) The speed of the light decreases.\par (3) The wavelength of the light is unchanged.',
   *o3('1', '12', '13', '123'), 'B',
   r'(1) 正確：入射角為 0°，光線不偏折。(2) 正確：光在水中較慢，與入射方向無關。(3) 錯誤：頻率不變而速率減少，所以波長變短。',
   r'(1) Correct: the angle of incidence is 0°, so the ray is not bent. (2) Correct: light is slower in water whatever its direction. (3) Incorrect: the frequency is unchanged while the speed decreases, so the wavelength becomes shorter.')

M(2, T, r'一枚硬幣放在一個不透明的空杯底。小明的眼睛位置剛好看不見硬幣。他不移動眼睛，慢慢把水注入杯中，便看見了硬幣。以下哪一項是最好的解釋？',
  r'A coin lies at the bottom of an empty opaque cup. A student’s eye is placed so that he just cannot see the coin. Without moving his eye, he slowly pours water into the cup and the coin becomes visible. Which of the following is the best explanation?',
  ('由硬幣射向水面的光進入空氣時偏離法線，向杯邊彎折後越過杯邊進入眼睛。', 'Light from the coin bends away from the normal on leaving the water, so it bends over the rim of the cup into the eye.'),
  [('由硬幣射向水面的光進入空氣時偏向法線，然後進入眼睛。', 'Light from the coin bends towards the normal on leaving the water and then enters the eye.'),
   ('水把硬幣放大，所以看得見。', 'The water magnifies the coin, so it can be seen.'),
   ('由硬幣射出的光在水面發生全內反射，然後進入眼睛。', 'Light from the coin is totally internally reflected at the water surface and then enters the eye.')],
  r'光由水進入空氣時偏離法線，折射光線較貼近水面，因而能越過杯邊到達眼睛；眼睛沿這光線反方向看去，看見硬幣的像（像比硬幣高）。@0 把偏折方向弄反了；@1 不是主要原因；@2 全內反射的光不會離開水面。',
  r'Light going from water into air bends away from the normal, so the refracted ray is closer to the surface and can pass over the rim to the eye. Tracing this ray back, the eye sees an image of the coin (higher than the coin). @0 has the bending the wrong way; @1 is not the main reason; @2: totally internally reflected light does not leave the water.')

_r16 = refr(1, 48, 1.50)
M(2, T, r'空氣中的一條光線以入射角 48° 射到一塊長方形玻璃塊（折射率 1.50）的上表面，然後由下表面射出。射出的光線與下表面的法線所成的角是多少？',
  r'A ray of light in air strikes the upper surface of a rectangular glass block (refractive index 1.50) at an angle of incidence of 48° and leaves through the lower surface. What angle does the emergent ray make with the normal to the lower surface?',
  '48°', [A1(_r16) + '°', '42°', A1(90 - _r16) + '°'],
  r'上表面：$\sin r=\dfrac{\sin48^\circ}{1.50}$，$r=%s^\circ$。下表面的入射角也是 $%s^\circ$（兩表面平行），光線由玻璃回到空氣時偏離法線，折射角回復為 48°，射出的光線與入射光線平行。@0 是玻璃內的角；@1 是入射光線與表面的夾角；@2 是玻璃內光線與表面的夾角。' % (A1(_r16), A1(_r16)),
  r'Upper surface: $\sin r=\dfrac{\sin48^\circ}{1.50}$, $r=%s^\circ$. The angle of incidence at the lower surface is also $%s^\circ$ (parallel surfaces). Going from glass back into air, the ray bends away from the normal and the angle becomes 48° again: the emergent ray is parallel to the incident ray. @0 is the angle inside the glass; @1 is the angle between the incident ray and the surface; @2 is the angle between the ray in the glass and the surface.' % (A1(_r16), A1(_r16)))

_g17 = refr(1, 40, 1.50)
_w17 = refr(1, 40, 1.33)
_e17 = refr(1.33, 40, 1.50)
M(3, T, r'一個玻璃缸的底部是一塊水平的厚玻璃（折射率 1.50），缸內盛有水（折射率 1.33）。空氣中的一條光線以入射角 40° 射到水面，穿過水後進入缸底的玻璃。光線在玻璃中與法線所成的角是多少？',
  r'A tank has a thick horizontal glass base (refractive index 1.50) and contains water (refractive index 1.33). A ray of light in air strikes the water surface at an angle of incidence of 40°, passes through the water and enters the glass base. What angle does the ray make with the normal in the glass?',
  A1(_g17) + '°', [A1(_w17) + '°', '40.0°', A1(_e17) + '°'],
  r'各界面平行，$n\sin\theta$ 在各層相同：$1.00\sin40^\circ=1.33\sin\theta_w=1.50\sin\theta_g$，所以 $\sin\theta_g=\dfrac{\sin40^\circ}{1.50}$，$\theta_g=%s^\circ$，與中間的水層無關。@0 是水中的角；@1 以為光線最後不偏折；@2 把 40° 當作水中的角，直接用 $1.33\sin40^\circ=1.50\sin\theta$，忽略了光線由空氣進入水時已經偏折。' % A1(_g17),
  r'The boundaries are parallel, so $n\sin\theta$ is the same in every layer: $1.00\sin40^\circ=1.33\sin\theta_w=1.50\sin\theta_g$. Hence $\sin\theta_g=\dfrac{\sin40^\circ}{1.50}$ and $\theta_g=%s^\circ$, whatever the water layer. @0 is the angle in the water; @1 assumes the ray is not bent overall; @2 treats 40° as the angle in the water and uses $1.33\sin40^\circ=1.50\sin\theta$ directly, ignoring the bending as the ray enters the water from air.' % A1(_g17))

M(2, T, r'光線箱射出的一條光線射向一塊半圓形玻璃塊弧面上的一點，並沿半徑射向平面的圓心。光線進入弧面時沒有偏折，原因是',
  r'A ray from a ray box is directed at a point on the curved surface of a semicircular glass block, travelling along a radius towards the centre of the flat face. The ray is not bent as it enters the curved surface because',
  ('光線沿法線射入弧面。', 'the ray enters the curved surface along the normal.'),
  [('弧面的玻璃很薄。', 'the glass at the curved surface is very thin.'),
   ('光在弧面附近的速率不變。', 'the speed of light does not change near the curved surface.'),
   ('弧面把光線會聚到圓心。', 'the curved surface focuses the ray onto the centre.')],
  r'圓的半徑垂直於圓周的切線，所以沿半徑射入的光線就是沿法線射入，入射角為 0°，不偏折。光在玻璃中的速率仍然減少（@1 錯）；偏折與否與玻璃厚度無關（@0 錯）；@2 不是原因。',
  r'A radius is perpendicular to the tangent to the circle, so a ray along a radius enters along the normal: the angle of incidence is 0° and the ray is not bent. The light still slows down in the glass (@1 wrong); bending does not depend on the thickness (@0 wrong); @2 is not the reason.')

M(2, T, r'一條光線由玻璃（折射率 1.50）斜射入水（折射率 1.33）。光進入水後，以下哪一項正確？',
  r'A ray of light passes obliquely from glass (refractive index 1.50) into water (refractive index 1.33). Which of the following is correct after the light enters the water?',
  ('速率增加，波長增加，光線偏離法線', 'speed increases, wavelength increases, the ray bends away from the normal'),
  [('速率增加，波長不變，光線偏離法線', 'speed increases, wavelength unchanged, the ray bends away from the normal'),
   ('速率減少，波長減少，光線偏向法線', 'speed decreases, wavelength decreases, the ray bends towards the normal'),
   ('速率增加，波長增加，光線偏向法線', 'speed increases, wavelength increases, the ray bends towards the normal')],
  r'水的折射率較小，光在水中較快；頻率不變，所以波長隨速率增加；光線進入光疏介質，偏離法線。@0 誤以為波長不變（不變的是頻率）；@1 以為水是光密介質；@2 偏折方向錯。',
  r'Water has the smaller refractive index, so light is faster in water; the frequency is unchanged, so the wavelength increases with the speed; the ray enters a less dense medium and bends away from the normal. @0 thinks the wavelength is unchanged (it is the frequency that is unchanged); @1 treats water as the denser medium; @2 has the wrong bending.')

MF(2, T, r'一條光線由空氣斜射到一塊玻璃的表面。以下哪些陳述是正確的？\par (1) 部分光在玻璃表面被反射。\par (2) 入射光線、折射光線和法線都在同一平面上。\par (3) 入射光線和折射光線在法線的同一邊。',
   r'A ray of light in air strikes a glass surface obliquely. Which of the following statements is/are correct?\par (1) Some of the light is reflected at the glass surface.\par (2) The incident ray, the refracted ray and the normal all lie in the same plane.\par (3) The incident ray and the refracted ray are on the same side of the normal.',
   *o3('1', '2', '12', '123'), 'C',
   r'(1) 正確：光射到兩介質的界面時，總有部分被反射（部分反射）。(2) 正確：這是折射定律的第一條。(3) 錯誤：入射光線和折射光線在法線的兩邊。',
   r'(1) Correct: at a boundary between two media some light is always reflected (partial reflection). (2) Correct: this is the first law of refraction. (3) Incorrect: the incident and refracted rays are on opposite sides of the normal.')

M(2, T, r'一條光線由介質 1 射入介質 2，圖中標示了光線與界面之間的夾角。以下哪一項正確？',
  r'A ray of light passes from medium 1 into medium 2. The figure shows the angles between the ray and the boundary. Which of the following is correct?',
  ('光線偏向法線；介質 2 的折射率較大。', 'The ray bends towards the normal; medium 2 has the larger refractive index.'),
  [('光線偏離法線；介質 1 的折射率較大。', 'The ray bends away from the normal; medium 1 has the larger refractive index.'),
   ('光線偏向法線；光在介質 2 中較快。', 'The ray bends towards the normal; light is faster in medium 2.'),
   ('光線偏離法線；光在介質 2 中較快。', 'The ray bends away from the normal; light is faster in medium 2.')],
  r'角要由法線量起：入射角 $=90^\circ-30^\circ=60^\circ$，折射角 $=90^\circ-50^\circ=40^\circ$。折射角較小，光線偏向法線，介質 2 是光密介質（折射率較大，光較慢）。@0 和 @2 直接比較圖中與界面的夾角（50° > 30°），誤以為偏離法線；@1 偏折方向對，但光在光密介質中較慢。',
  r'Angles must be measured from the normal: angle of incidence $=90^\circ-30^\circ=60^\circ$, angle of refraction $=90^\circ-50^\circ=40^\circ$. The angle of refraction is smaller, so the ray bends towards the normal and medium 2 is optically denser (larger refractive index, slower light). @0 and @2 compare the angles with the boundary directly (50° > 30°) and wrongly conclude the ray bends away; @1 has the right bending, but light is slower in the denser medium.',
  **figs(fig_b21, 30, 50))

M(3, T, r'一條光線由介質 A 斜射入介質 B 時偏離法線；它再由 B 斜射入介質 C 時偏向法線。所有界面互相平行。光線在 C 中與法線所成的角比在 A 中的小。以下哪一項正確排列三種介質的折射率？',
  r'A ray of light bends away from the normal when it passes obliquely from medium A into medium B. It then bends towards the normal when it passes from B into medium C. All boundaries are parallel. The angle between the ray and the normal in C is smaller than that in A. Which of the following correctly arranges the refractive indices of the three media?',
  ('$n_C>n_A>n_B$', '$n_C>n_A>n_B$'),
  [('$n_A>n_B>n_C$', '$n_A>n_B>n_C$'), ('$n_B>n_A>n_C$', '$n_B>n_A>n_C$'), ('$n_C>n_B>n_A$', '$n_C>n_B>n_A$')],
  r'A→B 偏離法線：$n_A>n_B$。B→C 偏向法線：$n_C>n_B$。界面平行，$n\sin\theta$ 不變；C 中的角比 A 中的小，所以 $n_C>n_A$。因此 $n_C>n_A>n_B$。@0 把偏折方向與折射率的關係弄反；@1 也弄反了；@2 忽略了「C 中的角比 A 中的小」。',
  r'A→B bends away: $n_A>n_B$. B→C bends towards: $n_C>n_B$. With parallel boundaries $n\sin\theta$ is constant; the angle in C is smaller than in A, so $n_C>n_A$. Hence $n_C>n_A>n_B$. @0 and @1 reverse the link between bending and refractive index; @2 ignores the fact that the angle in C is smaller than that in A.')

M(1, T, r'一名潛水員在水中把電筒的光束斜向上射向平靜的水面，入射角為 30°。光束進入空氣後與法線所成的角',
  r'A diver in water shines a torch beam obliquely upwards at the calm water surface. The angle of incidence is 30°. After entering the air, the angle between the beam and the normal is',
  ('大於 30°，但小於 90°。', 'greater than 30° but less than 90°.'),
  [('小於 30°。', 'less than 30°.'), ('等於 30°。', 'equal to 30°.'), ('等於 90°。', 'equal to 90°.')],
  r'光由水（光密）進入空氣（光疏）時偏離法線，折射角大於入射角 30°；30° 小於水的臨界角（約 49°），光束能射出，折射角小於 90°。@0 把偏折方向弄反了；@1 以為沒有偏折；@2 只在入射角等於臨界角時才發生。',
  r'Light going from water (denser) into air (less dense) bends away from the normal, so the angle of refraction is greater than 30°; 30° is smaller than the critical angle of water (about 49°), so the beam emerges with an angle of refraction less than 90°. @0 has the bending the wrong way; @1 assumes no bending; @2 happens only when the angle of incidence equals the critical angle.')

# b24（圖：三稜鏡）
_r24 = refr(1, 40, 1.50)
MF(2, T, r'圖示一塊置於空氣中的玻璃三稜鏡 ABC。空氣中的一條光線射到 AB 面上的 P 點，入射角為 40°。虛線 A、B、C 及 D 中，哪一條最能表示光線在稜鏡內的路徑？'.replace('虛線 A、B、C 及 D', '虛線 1、2、3 及 4'),
   r'The figure shows a glass prism ABC in air. A ray of light in air strikes face AB at P with an angle of incidence of 40°. Which of the dashed lines 1, 2, 3 and 4 best represents the path of the ray inside the prism?',
   ['1', '2', '3', '4'], None, 'B',
   r'光線由空氣進入玻璃時偏向法線，折射角 $r$ 由 $\sin r=\dfrac{\sin40^\circ}{1.50}$ 得 $%s^\circ$，在法線的另一邊，光線轉向稜鏡的底邊 BC，即虛線 2。虛線 1 沒有偏折；虛線 3 偏離法線（轉向頂角 A）；虛線 4 與入射光線在法線同一邊。' % A1(_r24),
   r'Entering glass from air, the ray bends towards the normal: $\sin r=\dfrac{\sin40^\circ}{1.50}$ gives $r=%s^\circ$, on the other side of the normal. The ray turns towards the base BC: dashed line 2. Line 1 is not bent; line 3 bends away from the normal (towards apex A); line 4 is on the same side of the normal as the incident ray.' % A1(_r24),
   **figs(fig_prism, 40, [('1', -30 + 40), ('2', -30 + _r24), ('3', 32), ('4', -62)]))

M(2, T, r'一條光線由空氣射入一塊透明膠塊。入射角由 30° 增至 45° 時，折射角會',
  r'A ray of light passes from air into a block of clear plastic. When the angle of incidence is increased from 30° to 45°, the angle of refraction',
  ('增加，但仍然小於 45°。', 'increases but remains less than 45°.'),
  [('增加 15°。', 'increases by 15°.'), ('減少。', 'decreases.'), ('保持不變。', 'remains unchanged.')],
  r'入射角增加，折射角也增加；光線由空氣射入膠塊時總是偏向法線，所以折射角仍小於入射角 45°。由 $n=\dfrac{\sin i}{\sin r}$ 可知 $\sin i$ 與 $\sin r$ 成正比，但 $i$ 與 $r$ 不成正比，所以折射角增加的度數不是 15°（@0 錯）。@1、@2 錯在以為折射角不隨入射角增加。',
  r'As the angle of incidence increases, so does the angle of refraction; a ray entering plastic from air always bends towards the normal, so the angle of refraction stays below 45°. From $n=\dfrac{\sin i}{\sin r}$, $\sin i$ is proportional to $\sin r$, but $i$ is not proportional to $r$, so the increase is not 15° (@0 wrong). @1 and @2 wrongly think the angle of refraction does not increase with the angle of incidence.')

_r26 = refr(1.33, 32, 1.0)
M(2, T, r'水中的一條光線以入射角 32° 射到水面，進入空氣後的折射角為 %s°。若空氣中的一條光線以入射角 %s° 射到同一水面，它在水中的折射角是多少？' % (A1(_r26), A1(_r26)),
  r'A ray of light in water strikes the water surface at an angle of incidence of 32°; the angle of refraction in air is %s°. If a ray in air strikes the same water surface at an angle of incidence of %s°, what is its angle of refraction in the water?' % (A1(_r26), A1(_r26)),
  '32°', [A1(refr(1, 32, 1.33)) + '°', A1(_r26) + '°', '58°'],
  r'光路是可逆的：光線沿原路倒轉傳播時路徑相同，所以空氣中入射角 %s° 的光線在水中的折射角是 32°。@0 把 32° 當作空氣中的入射角再折射一次；@1 以為沒有偏折；@2 是 $90^\circ-32^\circ$。' % A1(_r26),
  r'Light paths are reversible: a ray travelling back along the same path follows it exactly, so a ray in air at %s° is refracted at 32° in water. @0 treats 32° as the angle of incidence in air and refracts it again; @1 assumes no bending; @2 is $90^\circ-32^\circ$.' % A1(_r26))

M(1, T, r'光由一種介質斜射入另一種介質時會改變方向，主要原因是',
  r'Light changes direction when it passes obliquely from one medium into another mainly because',
  ('光在兩種介質中的速率不同。', 'light travels at different speeds in the two media.'),
  [('光的頻率在界面改變了。', 'the frequency of the light changes at the boundary.'),
   ('部分光被界面吸收了。', 'some of the light is absorbed at the boundary.'),
   ('光的顏色在界面改變了。', 'the colour of the light changes at the boundary.')],
  r'折射是因為光在不同介質中的速率不同。頻率由光源決定，不會改變（@0 錯），所以顏色也不變（@2 錯）；吸收只會令光變暗，不會令光轉向（@1 錯）。',
  r'Refraction happens because light has different speeds in different media. The frequency is fixed by the source and does not change (@0 wrong), so neither does the colour (@2 wrong); absorption only makes the light dimmer and does not change its direction (@1 wrong).')

M(2, T, r'把一枝玻璃棒浸入某種液體中，玻璃棒浸在液體中的部分幾乎完全看不見。最可能的原因是',
  r'A glass rod is dipped into a certain liquid. The part of the rod in the liquid becomes almost invisible. The most likely reason is that',
  ('液體與玻璃的折射率相同，光在界面幾乎沒有折射或反射。', 'the liquid has the same refractive index as the glass, so light is hardly refracted or reflected at the boundary.'),
  [('液體的密度比玻璃大，把光擋住了。', 'the liquid is denser than glass and blocks the light.'),
   ('液體把玻璃棒溶解了。', 'the liquid dissolves the glass rod.'),
   ('玻璃把射到它的光全部吸收了。', 'the glass absorbs all the light falling on it.')],
  r'我們能看見透明物體的輪廓，是因為光在其表面發生折射和反射。若液體與玻璃的折射率相同，光在兩者中的速率相同，經過界面時不偏折、也幾乎不反射，所以看不見玻璃棒。@0 混淆了質量密度與光密程度；@1、@2 不合理。',
  r'We see the outline of a transparent object because light is refracted and reflected at its surface. If the liquid and glass have the same refractive index, light has the same speed in both, so it is not bent and hardly reflected at the boundary, and the rod cannot be seen. @0 confuses mass density with optical density; @1 and @2 are not reasonable.')

M(3, T, r'一個水缸盛有糖溶液，溶液越近缸底越濃，折射率也越大。一束激光由缸的側面水平地射入溶液。光束在溶液中的路徑會',
  r'A tank contains sugar solution which becomes more concentrated, and so has a higher refractive index, towards the bottom. A laser beam enters the solution horizontally through the side of the tank. The path of the beam in the solution will',
  ('逐漸向下彎曲。', 'curve gradually downwards.'),
  [('逐漸向上彎曲。', 'curve gradually upwards.'), ('保持水平直線。', 'remain a horizontal straight line.'), ('先向上彎，然後向下彎。', 'curve upwards first and then downwards.')],
  r'光束下方的溶液折射率較大，光在那裏較慢，所以光束（波陣面）的下緣比上緣走得慢，光束逐漸轉向折射率較大的一方，即向下彎曲。也可把溶液看成很多薄層，光線每次進入下面較光密的一層都偏向法線（垂直線），所以越來越向下。@0 方向相反；@1 忽略了折射率的變化；@2 沒有根據。',
  r'Below the beam the refractive index is higher and light is slower, so the lower edge of the beam (wavefront) moves more slowly than the upper edge and the beam gradually turns towards the higher refractive index, i.e. downwards. Alternatively, think of the solution as many thin layers: each time the ray enters a denser layer below it bends towards the (vertical) normal, so it turns more and more downwards. @0 is the wrong way; @1 ignores the change in refractive index; @2 has no basis.')

M(1, T, r'以下哪一個現象主要由光的折射引起？',
  r'Which of the following phenomena is mainly caused by the refraction of light?',
  ('泳池看起來比實際淺', 'A swimming pool looks shallower than it really is.'),
  [('在平面鏡中看見自己的像', 'Seeing your image in a plane mirror.'),
   ('陽光下物體形成影子', 'An object casts a shadow in sunlight.'),
   ('平靜湖面上看見山的倒影', 'An inverted image of a mountain is seen on a calm lake.')],
  r'池底發出的光由水進入空氣時偏離法線，令池底看來較高，泳池看似較淺，這是折射。@0 和 @2 是反射；@1 是光沿直線傳播。',
  r'Light from the bottom of the pool bends away from the normal as it passes from water into air, so the bottom looks higher and the pool looks shallower: refraction. @0 and @2 are reflection; @1 is the rectilinear propagation of light.')

# b31（圖：辨認折射角）
_r31 = refr(1.50, 35, 1)
MF(1, T, r'玻璃內的一條光線射到玻璃與空氣的界面上的 O 點，然後進入空氣，如圖所示。圖中哪一個角是折射角？',
   r'A ray of light in glass strikes the glass–air boundary at O and passes into the air, as shown. Which angle in the figure is the angle of refraction?',
   ['$w$', '$x$', '$y$', '$z$'], None, 'C',
   r'折射角是折射光線與法線之間的角，即空氣中的 $y$。$w$ 是入射角；$x$ 和 $z$ 是光線與界面之間的角，不是由法線量起。',
   r'The angle of refraction is the angle between the refracted ray and the normal: $y$ in the air. $w$ is the angle of incidence; $x$ and $z$ are measured from the boundary, not from the normal.',
   **figs(fig_b31, 35, _r31))

MF(3, T, r'一條光線在透明介質 X 中射到 X 與另一透明介質的界面，部分光被反射，部分光折射進入另一介質。已知折射角大於反射角。以下哪些陳述是正確的？\par (1) 光在 X 中的速率比在另一介質中的小。\par (2) X 是光密介質。\par (3) 若逐漸增大入射角，折射光線最終會沿界面射出。',
   r'A ray of light in transparent medium X strikes the boundary between X and another transparent medium. Some light is reflected and some is refracted into the other medium. The angle of refraction is greater than the angle of reflection. Which of the following statements is/are correct?\par (1) Light travels more slowly in X than in the other medium.\par (2) X is the optically denser medium.\par (3) If the angle of incidence is gradually increased, the refracted ray will eventually travel along the boundary.',
   *o3('12', '13', '23', '123'), 'D',
   r'反射角等於入射角，所以折射角大於入射角，光線偏離法線：X 是光密介質，光在 X 中較慢，(1)、(2) 正確。(3) 正確：光由光密介質射向光疏介質，入射角增至臨界角時折射角為 90°，折射光線沿界面射出。',
   r'The angle of reflection equals the angle of incidence, so the angle of refraction is greater than the angle of incidence and the ray bends away from the normal: X is optically denser and light is slower in X, so (1) and (2) are correct. (3) is correct: for light going from a denser to a less dense medium, when the angle of incidence reaches the critical angle the angle of refraction is 90° and the refracted ray runs along the boundary.')

_r33 = 40
_i33 = D(math.asin(1.33 * sn(_r33)))
M(2, T, r'空氣中的一條光線射到平靜的水面，進入水中後，折射光線與水面成 50° 角。水的折射率為 1.33。入射角是多少？',
  r'A ray of light in air strikes a calm water surface. In the water, the refracted ray makes an angle of 50° with the surface. The refractive index of water is 1.33. What is the angle of incidence?',
  A1(_i33) + '°', [A1(90 - _i33) + '°', A1(D(math.asin(sn(40) / 1.33))) + '°', '50.0°'],
  r'折射角 $r=90^\circ-50^\circ=40^\circ$。$\sin i=1.33\sin40^\circ$，$i=%s^\circ$。@0 是入射光線與水面的夾角；@1 誤把 1.33 除而不是乘（當作光由水射入空氣）；@2 以為入射角等於折射光線與水面的夾角。' % A1(_i33),
  r'Angle of refraction $r=90^\circ-50^\circ=40^\circ$. $\sin i=1.33\sin40^\circ$, so $i=%s^\circ$. @0 is the angle between the incident ray and the surface; @1 divides by 1.33 instead of multiplying (as if light went from water into air); @2 takes the angle of incidence to be the angle between the refracted ray and the surface.' % A1(_i33))


# ======================================================================
# 折射率與光速（index）MC 17 題
# ======================================================================
T = 'index'

_v1 = c / 1.46
M(1, T, r'石英的折射率為 1.46。光在石英中的速率是多少？（光在真空中的速率 $=%s）' % CS[1:],
  r'The refractive index of quartz is 1.46. What is the speed of light in quartz? (Speed of light in a vacuum $=%s)' % CS[1:],
  S_(_v1) + r' m s$^{-1}$', [S_(c * 1.46) + r' m s$^{-1}$', r'$3.00\times10^{8}$ m s$^{-1}$', r'$1.46\times10^{8}$ m s$^{-1}$'],
  r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.46}=%s$ m s$^{-1}$。@0 誤乘 $n$（光在物質中不會比真空中快）；@1 以為光速不變；@2 誤以為 $v$ 的數值等於 $n\times10^{8}$。' % sci(_v1),
  r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.46}=%s$ m s$^{-1}$. @0 multiplies by $n$ (light cannot be faster in a material than in a vacuum); @1 assumes the speed is unchanged; @2 wrongly takes $v$ to be $n\times10^{8}$.' % sci(_v1))

_n2 = c / 2.21e8
M(1, T, r'光在乙醇中的速率為 $2.21\times10^{8}$ m s$^{-1}$。乙醇的折射率是多少？（光在真空中的速率 $=%s）' % CS[1:],
  r'The speed of light in ethanol is $2.21\times10^{8}$ m s$^{-1}$. What is the refractive index of ethanol? (Speed of light in a vacuum $=%s)' % CS[1:],
  sf(_n2), [sf(2.21e8 / c), '2.21', sf((c - 2.21e8) / c)],
  r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{2.21\times10^{8}}=%s$。@0 把比例倒轉（折射率不可能小於 1）；@1 把速率的數值當作折射率；@2 是光速減少的比例。' % sf(_n2),
  r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{2.21\times10^{8}}=%s$. @0 inverts the ratio (a refractive index cannot be less than 1); @1 takes the number in the speed as the refractive index; @2 is the fractional decrease in speed.' % sf(_n2))

_vP, _vQ, _vR = 1.95e8, 2.25e8, 1.24e8
M(2, T, r'下表列出光在三種透明物質 P、Q 和 R 中的速率。在以下哪一個情況中，斜射的光線會偏離法線？',
  r'The table shows the speed of light in three transparent substances P, Q and R. In which of the following cases will an oblique ray bend away from the normal?',
  ('光由 P 射入 Q', 'light passing from P into Q'),
  [('光由 Q 射入 R', 'light passing from Q into R'), ('光由 P 射入 R', 'light passing from P into R'), ('光由 Q 射入 P', 'light passing from Q into P')],
  r'光線進入光速較大的物質時偏離法線。只有由 P（$1.95\times10^{8}$）射入 Q（$2.25\times10^{8}$）時速率增加。其餘三個情況中光都進入光速較小的物質，偏向法線。',
  r'A ray bends away from the normal when it enters a substance in which light is faster. Only from P ($1.95\times10^{8}$) into Q ($2.25\times10^{8}$) does the speed increase. In the other three cases the light enters a slower substance and bends towards the normal.',
  fig_zh=tab([['物質', 'P', 'Q', 'R'], [r'光速 / m s$^{-1}$', r'$1.95\times10^{8}$', r'$2.25\times10^{8}$', r'$1.24\times10^{8}$']]),
  fig_en=tab([['substance', 'P', 'Q', 'R'], [r'speed of light / m s$^{-1}$', r'$1.95\times10^{8}$', r'$2.25\times10^{8}$', r'$1.24\times10^{8}$']]))

_v4 = 1.33 * 2.26e8 / 1.52
M(2, T, r'水的折射率為 1.33，光在水中的速率為 $2.26\times10^{8}$ m s$^{-1}$。光在折射率為 1.52 的玻璃中的速率是多少？',
  r'The refractive index of water is 1.33 and the speed of light in water is $2.26\times10^{8}$ m s$^{-1}$. What is the speed of light in glass of refractive index 1.52?',
  S_(_v4) + r' m s$^{-1}$', [S_(1.52 * 2.26e8 / 1.33) + r' m s$^{-1}$', S_(2.26e8 / 1.52) + r' m s$^{-1}$', S_(1.52 * 2.26e8) + r' m s$^{-1}$'],
  r'$n_1v_1=n_2v_2$（都等於 $c$）：$v_g=\dfrac{1.33\times2.26\times10^{8}}{1.52}=%s$ m s$^{-1}$。@0 把比例倒轉；@1 誤把水中的速率當作真空中的光速；@2 誤乘玻璃的折射率。' % sci(_v4),
  r'$n_1v_1=n_2v_2$ (both equal $c$): $v_g=\dfrac{1.33\times2.26\times10^{8}}{1.52}=%s$ m s$^{-1}$. @0 inverts the ratio; @1 treats the speed in water as the speed in a vacuum; @2 multiplies by the refractive index of glass.' % sci(_v4))

_r5x = 1.33 / 2.42
M(2, T, r'同一單色光分別在鑽石（折射率 2.42）和水（折射率 1.33）中傳播。光在鑽石中的波長與在水中的波長之比是多少？',
  r'The same monochromatic light travels in diamond (refractive index 2.42) and in water (refractive index 1.33). What is the ratio of its wavelength in diamond to its wavelength in water?',
  sf(_r5x), [sf(2.42 / 1.33), sf(_r5x ** 2), '1.00'],
  r'頻率相同，波長與速率成正比，而速率與折射率成反比：$\dfrac{\lambda_d}{\lambda_w}=\dfrac{n_w}{n_d}=\dfrac{1.33}{2.42}=%s$。@0 把比例倒轉；@1 誤把比例平方；@2 以為波長不變（不變的是頻率）。' % sf(_r5x),
  r'The frequency is the same, so the wavelength is proportional to the speed, which is inversely proportional to the refractive index: $\dfrac{\lambda_d}{\lambda_w}=\dfrac{n_w}{n_d}=\dfrac{1.33}{2.42}=%s$. @0 inverts the ratio; @1 squares the ratio; @2 thinks the wavelength is unchanged (it is the frequency that is unchanged).' % sf(_r5x))

_t6 = 0.80 * 1.33 / c
M(2, T, r'一個魚缸闊 0.80 m，盛滿水（折射率 1.33），缸壁很薄。光沿法線橫越魚缸內的水需時多少？（光在真空中的速率 $=%s）' % CS[1:],
  r'A fish tank 0.80 m wide is full of water (refractive index 1.33); its walls are very thin. How long does light take to cross the water in the tank along the normal? (Speed of light in a vacuum $=%s)' % CS[1:],
  S_(_t6) + ' s', [S_(0.80 / c) + ' s', S_(0.80 / (1.33 * c)) + ' s', S_(80 * 1.33 / c) + ' s'],
  r'$v=\dfrac{c}{1.33}=%s$ m s$^{-1}$，$t=\dfrac{0.80}{v}=%s$ s。@0 用了真空中的光速；@1 誤把 $c$ 乘以 1.33；@2 把 0.80 m 當作 80 m。' % (sci(c / 1.33), sci(_t6)),
  r'$v=\dfrac{c}{1.33}=%s$ m s$^{-1}$, $t=\dfrac{0.80}{v}=%s$ s. @0 uses the speed in a vacuum; @1 multiplies $c$ by 1.33; @2 takes 0.80 m as 80 m.' % (sci(c / 1.33), sci(_t6)))

_tg7 = 2.0 * 1.50 / c
_tp7 = _tg7 + 0.60e-9
_n7 = c * _tp7 / 2.0
_n7b = c * (_tg7 - 0.60e-9) / 2.0
_n7c = c * (_tg7 + 6.0e-9) / 2.0
M(3, T, r'兩個光脈衝同時射入兩枝長 2.0 m 的直棒，一枝以玻璃（折射率 1.50）製成，另一枝以某種透明膠製成。光脈衝沿棒的軸傳播，經透明膠棒的脈衝比經玻璃棒的遲 0.60 ns 到達另一端。透明膠的折射率是多少？（1 ns $=10^{-9}$ s；光在真空中的速率 $=%s）' % CS[1:],
  r'Two light pulses enter two straight rods, each 2.0 m long, at the same time. One rod is made of glass (refractive index 1.50) and the other of a clear plastic. The pulses travel along the axes of the rods. The pulse in the plastic rod reaches the far end 0.60 ns later than the pulse in the glass rod. What is the refractive index of the plastic? (1 ns $=10^{-9}$ s; speed of light in a vacuum $=%s)' % CS[1:],
  sf(_n7), [sf(_n7b), '1.50', sf(_n7c)],
  r'玻璃棒：$t_g=\dfrac{2.0}{3.00\times10^{8}/1.50}=1.00\times10^{-8}$ s。膠棒：$t_p=1.00\times10^{-8}+0.60\times10^{-9}=%s$ s，$v_p=\dfrac{2.0}{t_p}$，$n=\dfrac{c}{v_p}=\dfrac{ct_p}{2.0}=%s$。@0 誤以為膠棒的脈衝較早到達；@1 以為兩者相同；@2 把 0.60 ns 當作 $6.0\times10^{-9}$ s。' % (sci(_tp7), sf(_n7)),
  r'Glass rod: $t_g=\dfrac{2.0}{3.00\times10^{8}/1.50}=1.00\times10^{-8}$ s. Plastic rod: $t_p=1.00\times10^{-8}+0.60\times10^{-9}=%s$ s, $v_p=\dfrac{2.0}{t_p}$, $n=\dfrac{c}{v_p}=\dfrac{ct_p}{2.0}=%s$. @0 assumes the plastic pulse arrives earlier; @1 assumes they are the same; @2 takes 0.60 ns as $6.0\times10^{-9}$ s.' % (sci(_tp7), sf(_n7)))

M(1, T, r'冰、水、玻璃和鑽石的折射率分別為 1.31、1.33、1.50 和 2.42。光在哪一種物質中傳播得最慢？',
  r'The refractive indices of ice, water, glass and diamond are 1.31, 1.33, 1.50 and 2.42 respectively. In which substance does light travel most slowly?',
  ('鑽石', 'diamond'), [('冰', 'ice'), ('水', 'water'), ('玻璃', 'glass')],
  r'$v=\dfrac{c}{n}$，折射率越大，光速越小。鑽石的折射率最大，光在其中最慢。冰的折射率最小，光在其中最快。',
  r'$v=\dfrac{c}{n}$: the larger the refractive index, the smaller the speed. Diamond has the largest refractive index, so light is slowest in it. Ice has the smallest, so light is fastest in it.')

_l9 = 650 / 1.46
M(2, T, r'一條光纖的纖芯以折射率 1.46 的玻璃製成。紅光在空氣中的波長為 650 nm。紅光在纖芯中的波長是多少？',
  r'The core of an optical fibre is made of glass of refractive index 1.46. Red light has a wavelength of 650 nm in air. What is its wavelength in the core?',
  sf(_l9) + ' nm', [sf(650 * 1.46) + ' nm', '650 nm', sf(650 / 1.46 ** 2) + ' nm'],
  r'頻率不變，波長與速率成正比：$\lambda=\dfrac{650}{1.46}=%s$ nm。@0 誤乘 $n$；@1 以為波長不變；@2 誤除了兩次 $n$。' % sf(_l9),
  r'The frequency is unchanged, so the wavelength is proportional to the speed: $\lambda=\dfrac{650}{1.46}=%s$ nm. @0 multiplies by $n$; @1 assumes the wavelength is unchanged; @2 divides by $n$ twice.' % sf(_l9))

_l10 = 400 * 1.50 / 1.33
M(2, T, r'某單色光在玻璃（折射率 1.50）中的波長為 400 nm。這光進入水（折射率 1.33）後的波長是多少？',
  r'A monochromatic light has a wavelength of 400 nm in glass (refractive index 1.50). What is its wavelength after it enters water (refractive index 1.33)?',
  sf(_l10) + ' nm', [sf(400 * 1.33 / 1.50) + ' nm', '600 nm', sf(400 * 1.33) + ' nm'],
  r'$n\lambda$ 對同一頻率的光是常數（都等於空氣中的波長）：$\lambda_w=\dfrac{1.50\times400}{1.33}=%s$ nm。光由玻璃進入水，速率增加，波長變長。@0 把比例倒轉；@1 是空氣中的波長；@2 以為 $\lambda_w=1.33\times400$ nm。' % sf(_l10),
  r'$n\lambda$ is constant for light of a given frequency (it equals the wavelength in air): $\lambda_w=\dfrac{1.50\times400}{1.33}=%s$ nm. From glass into water the light speeds up, so its wavelength becomes longer. @0 inverts the ratio; @1 is the wavelength in air; @2 takes $\lambda_w=1.33\times400$ nm.' % sf(_l10))

# x11（圖：波陣面方格）
M(3, T, r'圖示一列平面光波由介質 X 沿法線射入介質 Y，粗線表示波峰（波陣面）。圖中的方格都是正方形。$n_X$ 和 $n_Y$ 分別是 X 和 Y 的折射率。$n_X:n_Y$ 是多少？',
  r'The figure shows a plane light wave travelling along the normal from medium X into medium Y. The thick lines are wavefronts (crests). The grid is made of identical squares. $n_X$ and $n_Y$ are the refractive indices of X and Y. What is $n_X:n_Y$?',
  '5 : 4', ['4 : 5', '16 : 25', '1 : 1'],
  r'由圖數格：X 中相鄰波陣面相隔 4 格，Y 中相隔 5 格，即 $\lambda_X:\lambda_Y=4:5$。頻率不變，波長與速率成正比，而折射率與速率成反比，所以 $n_X:n_Y=\lambda_Y:\lambda_X=5:4$。@0 把比例倒轉；@1 把比例平方；@2 以為波長不影響折射率。',
  r'Counting squares: adjacent wavefronts are 4 squares apart in X and 5 squares apart in Y, so $\lambda_X:\lambda_Y=4:5$. The frequency is unchanged, so the wavelength is proportional to the speed, and the refractive index is inversely proportional to the speed. Hence $n_X:n_Y=\lambda_Y:\lambda_X=5:4$. @0 inverts the ratio; @1 squares it; @2 ignores the change in wavelength.',
  **figs(fig_wf_h, 0.25, 4, 5, W=12, nwx=3, nwy=2))

MF(2, T, r'光在介質 A 中的速率是在介質 B 中的 0.80 倍。以下哪些陳述是正確的？\par (1) A 的折射率是 B 的 1.25 倍。\par (2) 光線由 A 斜射入 B 時偏離法線。\par (3) 同一單色光在 A 中的波長是在 B 中的 0.80 倍。',
   r'The speed of light in medium A is 0.80 times that in medium B. Which of the following statements is/are correct?\par (1) The refractive index of A is 1.25 times that of B.\par (2) A ray passing obliquely from A into B bends away from the normal.\par (3) The wavelength of a monochromatic light in A is 0.80 times that in B.',
   *o3('12', '13', '23', '123'), 'D',
   r'(1) 正確：$n\propto\dfrac{1}{v}$，$\dfrac{n_A}{n_B}=\dfrac{v_B}{v_A}=\dfrac{1}{0.80}=1.25$。(2) 正確：光進入較快的 B，偏離法線。(3) 正確：頻率不變，波長與速率成正比。',
   r'(1) Correct: $n\propto\dfrac{1}{v}$, so $\dfrac{n_A}{n_B}=\dfrac{v_B}{v_A}=\dfrac{1}{0.80}=1.25$. (2) Correct: the light enters the faster medium B and bends away from the normal. (3) Correct: the frequency is unchanged, so the wavelength is proportional to the speed.')

_p13 = (1 - 1 / 1.33) * 100
M(2, T, r'光由空氣射入水（折射率 1.33）中。光的速率減少了百分之幾？',
  r'Light passes from air into water (refractive index 1.33). By what percentage does the speed of the light decrease?',
  sf(_p13) + '%', ['33.0%', sf(100 / 1.33) + '%', '133%'],
  r'$v=\dfrac{c}{1.33}=%s\,c$，減少了 $(1-%s)\times100\%%=%s\%%$。@0 誤用 $(n-1)\times100\%%$；@1 是水中光速佔原來光速的百分比，不是減少的百分比；@2 混淆了折射率與百分比。' % (sf(1 / 1.33), sf(1 / 1.33), sf(_p13)),
  r'$v=\dfrac{c}{1.33}=%s\,c$, a decrease of $(1-%s)\times100\%%=%s\%%$. @0 wrongly uses $(n-1)\times100\%%$; @1 is the speed in water as a percentage of the original speed, not the decrease; @2 confuses the refractive index with a percentage.' % (sf(1 / 1.33), sf(1 / 1.33), sf(_p13)))

M(1, T, r'所有透明物質的折射率都大於 1，原因是',
  r'The refractive index of every transparent material is greater than 1 because',
  ('光在任何物質中的速率都比在真空中小。', 'light travels more slowly in any material than in a vacuum.'),
  [('所有物質的密度都比空氣大。', 'every material is denser than air.'),
   ('光在物質中的頻率比在真空中低。', 'light has a lower frequency in a material than in a vacuum.'),
   ('光在物質中的波長比在真空中長。', 'light has a longer wavelength in a material than in a vacuum.')],
  r'$n=\dfrac{c}{v}$，光在真空中最快，所以任何物質的 $v<c$，$n>1$。@0 混淆了質量密度與光密程度；@1 頻率不變；@2 光在物質中的波長較短。',
  r'$n=\dfrac{c}{v}$. Light is fastest in a vacuum, so $v<c$ in any material and $n>1$. @0 confuses mass density with optical density; @1 the frequency is unchanged; @2 the wavelength in a material is shorter.')

_nQ15 = 1.60 * 420 / 480
_vQ15 = c / _nQ15
M(3, T, r'同一單色光在介質 P 中的波長為 420 nm，在介質 Q 中的波長為 480 nm。P 的折射率為 1.60。光在 Q 中的速率是多少？（光在真空中的速率 $=%s）' % CS[1:],
  r'A monochromatic light has a wavelength of 420 nm in medium P and 480 nm in medium Q. The refractive index of P is 1.60. What is the speed of light in Q? (Speed of light in a vacuum $=%s)' % CS[1:],
  S_(_vQ15) + r' m s$^{-1}$', [S_(c / (1.60 * 480 / 420)) + r' m s$^{-1}$', S_(c / 1.60) + r' m s$^{-1}$', S_(c * 420 / 480) + r' m s$^{-1}$'],
  r'$n_P\lambda_P=n_Q\lambda_Q$：$n_Q=\dfrac{1.60\times420}{480}=%s$，$v_Q=\dfrac{c}{n_Q}=%s$ m s$^{-1}$。（也可用 $v_Q=v_P\times\dfrac{480}{420}$。）@0 把波長比例倒轉；@1 是光在 P 中的速率；@2 誤以為 $v_Q=c\times\dfrac{420}{480}$。' % (sf(_nQ15), sci(_vQ15)),
  r'$n_P\lambda_P=n_Q\lambda_Q$: $n_Q=\dfrac{1.60\times420}{480}=%s$, $v_Q=\dfrac{c}{n_Q}=%s$ m s$^{-1}$. (Or $v_Q=v_P\times\dfrac{480}{420}$.) @0 inverts the wavelength ratio; @1 is the speed in P; @2 wrongly takes $v_Q=c\times\dfrac{420}{480}$.' % (sf(_nQ15), sci(_vQ15)))

M(2, T, r'光在玻璃（折射率 1.50）中走 1.00 m 所需的時間內，在真空中可走多遠？',
  r'In the time light takes to travel 1.00 m in glass (refractive index 1.50), how far could it travel in a vacuum?',
  '1.50 m', ['0.667 m', '1.00 m', '2.25 m'],
  r'時間相同，距離與速率成正比：$\dfrac{d}{1.00}=\dfrac{c}{v}=n=1.50$，所以 $d=1.50$ m。@0 把比例倒轉；@1 以為速率相同；@2 誤用 $n^2$。',
  r'For the same time the distance is proportional to the speed: $\dfrac{d}{1.00}=\dfrac{c}{v}=n=1.50$, so $d=1.50$ m. @0 inverts the ratio; @1 assumes the same speed; @2 wrongly uses $n^2$.')

_lg17 = 600 / 1.50
_N17 = 1.2e-3 / (_lg17 * 1e-9)
M(3, T, r'一塊玻璃片厚 1.2 mm，折射率為 1.50。某單色光在空氣中的波長為 600 nm。光沿法線穿過玻璃片時，玻璃片的厚度相當於多少個這光的波長？',
  r'A glass sheet is 1.2 mm thick and has a refractive index of 1.50. A monochromatic light has a wavelength of 600 nm in air. When the light passes through the sheet along the normal, how many wavelengths of the light fit into the thickness of the sheet?',
  '%d' % round(_N17), ['%d' % round(1.2e-3 / 600e-9), '%d' % round(1.2e-3 / 600e-9 * 1.50 ** 2), '%d' % round(1.2e-3 / 900e-9)],
  r'玻璃中的波長 $\lambda=\dfrac{600}{1.50}=%d$ nm，個數 $=\dfrac{1.2\times10^{-3}}{%d\times10^{-9}}=%d$。@0 用了空氣中的波長；@1 多乘了一次 1.50；@2 誤把玻璃中的波長算成 $600\times1.50=900$ nm。' % (round(_lg17), round(_lg17), round(_N17)),
  r'Wavelength in glass $\lambda=\dfrac{600}{1.50}=%d$ nm, number $=\dfrac{1.2\times10^{-3}}{%d\times10^{-9}}=%d$. @0 uses the wavelength in air; @1 multiplies by 1.50 once too often; @2 wrongly takes the wavelength in glass as $600\times1.50=900$ nm.' % (round(_lg17), round(_lg17), round(_N17)))


# ======================================================================
# 折射現象（basic）SQ 20 題
# ======================================================================
T = 'basic'

SQ(1, T, r'空氣中的一條光線射到平靜水面上的 O 點，光線與水面成 40° 角，如圖 1 所示。',
   r'A ray of light in air strikes a calm water surface at O. The ray makes an angle of 40° with the surface, as shown in Figure 1.',
   [P(1, 1, r'寫出入射角。', r'State the angle of incidence.',
      r'$90^\circ-40^\circ=50^\circ$ \quad 1', r'$90^\circ-40^\circ=50^\circ$ \quad 1', '1'),
    P(2, 3, r'光線進入水後偏向還是偏離法線？解釋你的答案。', r'Does the ray bend towards or away from the normal on entering the water? Explain your answer.',
      r'偏向法線。 \quad 1\\ 光在水中的速率比在空氣中小（水是光密介質）。 \quad 1',
      r'Towards the normal. \quad 1\\ Light travels more slowly in water than in air (water is optically denser). \quad 1', '1+1'),
    P(1, 2, r'折射角比 50° 大還是小？', r'Is the angle of refraction greater or smaller than 50°?',
      r'較小。 \quad 1', r'Smaller. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_air_water, 40))

_r2 = refr(1.33, 30, 1)
SQ(2, T, r'圖 1 是一個魚缸的玻璃壁的頂視圖。水中的一條光線以入射角 30° 射到水與玻璃界面上的 P 點。水和玻璃的折射率分別為 1.33 和 1.50。',
   r'Figure 1 is a top view of the glass wall of a fish tank. A ray of light in the water strikes the water–glass boundary at P with an angle of incidence of 30°. The refractive indices of water and glass are 1.33 and 1.50 respectively.',
   [P(1, 2, r'光線在 P 點進入玻璃時，偏向還是偏離法線？', r'When the ray enters the glass at P, does it bend towards or away from the normal?',
      r'偏向法線（玻璃的折射率較大）。 \quad 1', r'Towards the normal (glass has the larger refractive index). \quad 1', '1'),
    P(1, 2, r'光線由玻璃射入空氣時，偏向還是偏離法線？', r'When the ray passes from the glass into the air, does it bend towards or away from the normal?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(2, 3, r'求光線射入空氣後與法線所成的角。', r'Find the angle between the ray and the normal after it enters the air.',
      r'兩表面平行：$1.33\sin30^\circ=1.00\sin\theta$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % A1(_r2),
      r'The surfaces are parallel: $1.33\sin30^\circ=1.00\sin\theta$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % A1(_r2), '1M+1A'),
    P(1, 2, r'若玻璃壁較厚，(c) 的答案會否改變？', r'Would the answer to (c) change if the glass wall were thicker?',
      r'不會（厚度只影響光線的側向位移，不影響射出的方向）。 \quad 1', r'No (the thickness only affects the sideways shift of the ray, not its final direction). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_tank_wall, 30))

_ro3, _rw3 = refr(1, 50, 1.47), refr(1, 50, 1.33)
SQ(3, T, r'一個燒杯盛有水，水面上浮着一層油，各界面都是水平的。空氣中的一條光線以入射角 50° 射到油面，穿過油層後進入水中。光線在油中和在水中與法線所成的角如圖 1 所示。',
   r'A beaker contains water with a layer of oil floating on it; all the boundaries are horizontal. A ray of light in air strikes the oil surface at an angle of incidence of 50°, passes through the oil and enters the water. The angles between the ray and the normal in the oil and in the water are shown in Figure 1.',
   [P(2, 3, r'光在油中還是在水中傳播得較快？用圖 1 的資料解釋。', r'Does light travel faster in the oil or in the water? Explain using the information in Figure 1.',
      r'在水中較快。 \quad 1\\ 光線由油進入水時偏離法線（角由 %s° 增至 %s°）。 \quad 1' % (A1(_ro3), A1(_rw3)),
      r'Faster in the water. \quad 1\\ The ray bends away from the normal on going from oil into water (the angle increases from %s° to %s°). \quad 1' % (A1(_ro3), A1(_rw3)), '1+1'),
    P(1, 2, r'把油、水和空氣按光在其中的速率由小至大排列。', r'Arrange oil, water and air in order of increasing speed of light.',
      r'油、水、空氣 \quad 1', r'oil, water, air \quad 1', '1'),
    P(2, 3, r'小明說：「如果把油層移走，光線以同一入射角直接由空氣射入水中，水中的折射角會比 %s° 小。」你是否同意？解釋你的答案。' % A1(_rw3),
      r'A student says, "If the oil layer is removed and the ray goes directly from air into water at the same angle of incidence, the angle of refraction in the water will be smaller than %s°." Do you agree? Explain your answer.' % A1(_rw3),
      r'不同意，水中的角仍是 %s°。 \quad 1\\ 各界面平行，$n\sin\theta$ 在各層相同：$\sin50^\circ=1.33\sin\theta_w$，結果與油層無關。 \quad 1' % A1(_rw3),
      r'Disagree; the angle in the water is still %s°. \quad 1\\ The boundaries are parallel, so $n\sin\theta$ is the same in every layer: $\sin50^\circ=1.33\sin\theta_w$, which does not depend on the oil layer. \quad 1' % A1(_rw3), '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_oil_water, 50, _ro3, _rw3))

SQ(1, T, r'一名學生把一塊長方形玻璃塊放在白紙上，讓光線箱射出的一條光線在 P 點射入玻璃塊，再由 Q 點射出。圖 1 是紙上描下的光路（頂視圖）。',
   r'A student places a rectangular glass block on a sheet of white paper. A ray from a ray box enters the block at P and leaves at Q. Figure 1 shows the path traced on the paper (top view).',
   [P(1, 2, r'光線在 P 點偏向還是偏離法線？', r'At P, does the ray bend towards or away from the normal?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1'),
    P(1, 2, r'光線在 Q 點偏向還是偏離法線？', r'At Q, does the ray bend towards or away from the normal?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(2, 3, r'射出的光線與射入的光線有甚麼關係？解釋為何有這關係。', r'How is the emergent ray related to the incident ray? Explain why.',
      r'兩者互相平行（射出光線與法線成 40°）。 \quad 1\\ 玻璃塊的兩面平行，光線在 Q 點偏離法線的程度與在 P 點偏向法線的程度相同（光路可逆）。 \quad 1',
      r'They are parallel (the emergent ray is at 40° to the normal). \quad 1\\ The two faces are parallel, so the ray bends away from the normal at Q by the same amount as it bends towards the normal at P (reversibility of light). \quad 1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_block_top, 40, refr(1, 40, 1.50)))

SQ(2, T, r'把一枝直鉛筆斜放入一杯清水中，從旁邊望去，鉛筆好像在水面處折曲了。',
   r'A straight pencil is placed at a slant in a glass of clear water. Seen from the side, the pencil appears to be bent at the water surface.',
   [P(2, 3, r'解釋為何鉛筆浸在水中的部分看來比實際位置高。', r'Explain why the part of the pencil under water appears higher than its actual position.',
      r'由鉛筆水中部分發出的光離開水面時偏離法線。 \quad 1\\ 眼睛沿進入眼睛的光線反方向直線追溯，看到的像在實際位置之上。 \quad 1',
      r'Light from the part under water bends away from the normal as it leaves the water surface. \quad 1\\ The eye traces the rays it receives back in straight lines, so the image is above the actual position. \quad 1', '1+1'),
    P(1, 2, r'光由鉛筆射到眼睛的過程中，光在哪一種介質中傳播得較快？', r'On its way from the pencil to the eye, in which medium does the light travel faster?',
      r'空氣。 \quad 1', r'Air. \quad 1', '1'),
    P(2, 3, r'若把水換成折射率較大的透明液體，鉛筆看來折曲的程度會怎樣？解釋你的答案。', r'If the water is replaced by a clear liquid of higher refractive index, how will the apparent bending of the pencil change? Explain your answer.',
      r'鉛筆看來折曲得更厲害（水中部分看來更高）。 \quad 1\\ 光由液體進入空氣時速率改變較大，偏離法線較多。 \quad 1',
      r'The pencil appears more bent (the part in the liquid looks even higher). \quad 1\\ The change in speed from the liquid to air is larger, so the light bends away from the normal more. \quad 1', '1+1')])

_rX, _rY = 29.5, 33.6
SQ(2, T, r'一名學生讓空氣中的一條光線以入射角 45° 分別射入兩種透明液體 X 和 Y，量得的折射角如下表。',
   r'A student directs a ray of light in air at two transparent liquids X and Y in turn, each time at an angle of incidence of 45°. The angles of refraction measured are shown in the table.',
   [P(1, 2, r'哪一種液體令光線偏折較多？', r'Which liquid bends the ray more?',
      r'X \quad 1', r'X \quad 1', '1'),
    P(2, 3, r'哪一種液體是較光密的介質？光在哪一種液體中傳播得較快？', r'Which liquid is optically denser? In which liquid does light travel faster?',
      r'X 較光密。 \quad 1\\ 光在 Y 中較快。 \quad 1', r'X is optically denser. \quad 1\\ Light travels faster in Y. \quad 1', '1+1'),
    P(2, 3, r'把 Y 小心倒在 X 上面，兩者不相溶。Y 中的一條光線斜射入 X。光線偏向還是偏離法線？解釋你的答案。',
      r'Y is carefully poured on top of X; the two liquids do not mix. A ray in Y passes obliquely into X. Does the ray bend towards or away from the normal? Explain your answer.',
      r'偏向法線。 \quad 1\\ 光由 Y 進入 X 時速率減少（X 較光密）。 \quad 1', r'Towards the normal. \quad 1\\ Light slows down on going from Y into X (X is optically denser). \quad 1', '1+1')],
   fig_zh=tab([['液體', r'入射角', r'折射角'], ['X', '45°', '%s°' % _rX], ['Y', '45°', '%s°' % _rY]]),
   fig_en=tab([['liquid', 'angle of incidence', 'angle of refraction'], ['X', '45°', '%s°' % _rX], ['Y', '45°', '%s°' % _rY]]))

SQ(3, T, r'一個水缸盛有糖溶液，溶液越近缸底越濃，折射率也越大。一枝激光筆把光束由缸的側面水平地射入溶液，光束在溶液中逐漸向下彎曲，如圖 1 所示。',
   r'A tank contains sugar solution which becomes more concentrated, and so has a higher refractive index, towards the bottom. A laser pen directs a beam horizontally into the solution through the side of the tank. The beam curves gradually downwards in the solution, as shown in Figure 1.',
   [P(1, 2, r'光在缸內哪個位置傳播得最慢？', r'Where in the tank does light travel most slowly?',
      r'缸底（溶液最濃處）。 \quad 1', r'Near the bottom (where the solution is most concentrated). \quad 1', '1'),
    P(2, 3, r'解釋為何光束向下彎曲。', r'Explain why the beam curves downwards.',
      r'可把溶液看成很多水平薄層，越下的一層折射率越大。 \quad 1\\ 光線每次斜射入下面較光密的一層時都偏向法線（垂直線），所以越來越向下彎。 \quad 1\\（或：光束下緣處光速較小，下緣比上緣走得慢，光束轉向下方。）',
      r'Think of the solution as many thin horizontal layers, the lower ones having higher refractive indices. \quad 1\\ Each time the ray passes obliquely into a denser layer below, it bends towards the (vertical) normal, so it turns more and more downwards. \quad 1\\ (Or: light is slower at the lower edge of the beam, so the lower edge lags behind and the beam turns downwards.)', '1+1'),
    P(1, 2, r'數天後，糖在缸內均勻分佈。若重做這實驗，光束在溶液中的路徑會怎樣？', r'Some days later the sugar has spread evenly through the tank. If the experiment is repeated, what will the path of the beam in the solution be?',
      r'水平直線（折射率處處相同，光束不再彎曲）。 \quad 1', r'A horizontal straight line (the refractive index is the same everywhere, so the beam no longer bends). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_sugar))

_r8 = refr(1.50, 25, 1)
SQ(2, T, r'玻璃內的一條光線以入射角 25.0° 射到玻璃與空氣的界面，進入空氣後的折射角為 %s°。' % A1(_r8),
   r'A ray of light in glass strikes the glass–air boundary at an angle of incidence of 25.0°. The angle of refraction in the air is %s°.' % A1(_r8),
   [P(1, 2, r'光線進入空氣後偏向還是偏離法線？', r'Does the ray bend towards or away from the normal on entering the air?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(1, 2, r'空氣中的一條光線以入射角 %s° 射到同一玻璃表面。寫出它在玻璃中的折射角，並說明根據。' % A1(_r8),
      r'A ray in air strikes the same glass surface at an angle of incidence of %s°. State its angle of refraction in the glass, giving the principle used.' % A1(_r8),
      r'25.0°（光路可逆）。 \quad 1', r'25.0° (reversibility of light paths). \quad 1', '1'),
    P(2, 3, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
      r'$n=\dfrac{\sin%s^\circ}{\sin25.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % (A1(_r8), sf(sn(float(A1(_r8))) / sn(25))),
      r'$n=\dfrac{\sin%s^\circ}{\sin25.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % (A1(_r8), sf(sn(float(A1(_r8))) / sn(25))), '1M+1A')])

SQ(1, T, r'一名潛水員在水中把電筒的光束斜向上射向平靜的水面。光束以入射角 35° 射到水面上的 X 點，如圖 1 所示。',
   r'A diver in water shines a torch beam obliquely upwards at the calm water surface. The beam strikes the surface at X with an angle of incidence of 35°, as shown in Figure 1.',
   [P(1, 2, r'光束進入空氣時偏向還是偏離法線？', r'Does the beam bend towards or away from the normal as it enters the air?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(1, 2, r'光束在空氣中的折射角比 35° 大還是小？', r'Is the angle of refraction in the air greater or smaller than 35°?',
      r'較大。 \quad 1', r'Greater. \quad 1', '1'),
    P(1, 2, r'光束進入空氣時，光的速率有何改變？', r'How does the speed of the light change as the beam enters the air?',
      r'增加。 \quad 1', r'It increases. \quad 1', '1'),
    P(1, 2, r'光束進入空氣時，光的頻率有何改變？', r'How does the frequency of the light change as the beam enters the air?',
      r'不變。 \quad 1', r'It does not change. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_torch, 35))

SQ(2, T, r'把一枝玻璃棒浸入一杯某種液體中，玻璃棒浸在液體中的部分幾乎完全看不見。',
   r'A glass rod is dipped into a beaker of a certain liquid. The part of the rod in the liquid becomes almost invisible.',
   [P(2, 3, r'解釋為何玻璃棒在液體中看不見。', r'Explain why the rod cannot be seen in the liquid.',
      r'液體與玻璃的折射率相同。 \quad 1\\ 光經過兩者的界面時不偏折，也幾乎不反射，所以看不到玻璃棒的輪廓。 \quad 1',
      r'The liquid has the same refractive index as the glass. \quad 1\\ Light crossing the boundary is not bent and hardly reflected, so the outline of the rod cannot be seen. \quad 1', '1+1'),
    P(1, 2, r'比較光在這液體中和在玻璃中的速率。', r'Compare the speed of light in this liquid with that in the glass.',
      r'相同。 \quad 1', r'They are the same. \quad 1', '1'),
    P(2, 3, r'把液體稍為加熱後，液體的折射率稍為減少（玻璃的折射率不變）。預測玻璃棒會怎樣，並解釋。', r'When the liquid is warmed a little, its refractive index decreases slightly (that of the glass is unchanged). Predict what will be seen of the rod, and explain.',
      r'玻璃棒的輪廓變得隱約可見。 \quad 1\\ 兩者的折射率不再相同，光在界面發生折射（及反射）。 \quad 1',
      r'The outline of the rod becomes faintly visible. \quad 1\\ The refractive indices are no longer equal, so light is refracted (and reflected) at the boundary. \quad 1', '1+1')])

SQ(2, T, r'圖 1 是一扇雙層玻璃窗的截面，兩塊玻璃之間是空氣，所有表面互相平行。室外空氣中的一條光線以入射角 35° 射到第一塊玻璃上的 P 點。',
   r'Figure 1 shows a cross-section of a double-glazed window: there is air between the two panes and all the surfaces are parallel. A ray of light in the outside air strikes the first pane at P with an angle of incidence of 35°.',
   [P(1, 2, r'光線在 P 點進入玻璃時，偏向還是偏離法線？', r'At P, does the ray bend towards or away from the normal on entering the glass?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1'),
    P(2, 3, r'光線在兩塊玻璃之間的空氣中與法線成多少度？解釋你的答案。', r'What angle does the ray make with the normal in the air between the two panes? Explain your answer.',
      r'35°。 \quad 1\\ 第一塊玻璃兩面平行，光線離開玻璃時偏離法線的程度與進入時偏向法線的程度相同，所以與原來的光線平行。 \quad 1',
      r'35°. \quad 1\\ The faces of the first pane are parallel, so the ray bends away from the normal on leaving by the same amount as it bent towards it on entering; it is parallel to the original ray. \quad 1', '1+1'),
    P(1, 2, r'描述光線最後射入室內時的方向。', r'Describe the direction of the ray when it finally enters the room.',
      r'與原來的入射光線平行（與法線成 35°），只是側向移動了。 \quad 1', r'Parallel to the original incident ray (at 35° to the normal), only shifted sideways. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_double, 35))

_r12 = refr(1, 40, 1.50)
SQ(2, T, r'圖 1 是一塊置於空氣中的玻璃三稜鏡 ABC（折射率 1.50）。空氣中的一條單色光線以入射角 40° 射到 AB 面上的 P 點，進入稜鏡後射到 AC 面，並由 AC 面射出空氣。',
   r'Figure 1 shows a glass prism ABC (refractive index 1.50) in air. A ray of monochromatic light in air strikes face AB at P with an angle of incidence of 40°. It enters the prism, reaches face AC and leaves through AC into the air.',
   [P(2, 3, r'求光線在 P 點的折射角。', r'Find the angle of refraction at P.',
      r'$\sin r=\dfrac{\sin40^\circ}{1.50}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r12), r'$\sin r=\dfrac{\sin40^\circ}{1.50}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r12), '1M+1A'),
    P(1, 2, r'光線由 AC 面射出時，偏向還是偏離 AC 面的法線？', r'When the ray leaves through face AC, does it bend towards or away from the normal to AC?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(1, 2, r'整體而言，光線經過稜鏡後轉向頂角 A 還是底邊 BC？', r'Overall, is the ray turned towards the apex A or towards the base BC after passing through the prism?',
      r'轉向底邊 BC。 \quad 1', r'Towards the base BC. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_prism, 40))

SQ(1, T, r'一輛玩具車在光滑的地板上直線滾動，然後斜斜地駛上一塊地氈。在地氈上，車輪轉動得較慢。',
   r'A toy car rolls in a straight line on a smooth floor and then crosses obliquely onto a carpet. On the carpet the wheels roll more slowly.',
   [P(1, 2, r'車的兩個前輪中，哪一個先到達地氈？它到達地氈後有何改變？', r'Which of the two front wheels reaches the carpet first? What happens to it on reaching the carpet?',
      r'較接近地氈邊界的一個前輪先到達，它先慢下來。 \quad 1', r'The front wheel nearer the carpet edge arrives first and slows down first. \quad 1', '1'),
    P(1, 2, r'玩具車駛上地氈後，行駛方向偏向還是偏離地氈邊界的法線？', r'After crossing onto the carpet, does the car turn towards or away from the normal to the edge of the carpet?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1'),
    P(2, 3, r'用這個例子說明光由空氣斜射入玻璃時為何會偏向法線。', r'Use this example to explain why light bends towards the normal when it passes obliquely from air into glass.',
      r'光在玻璃中的速率比在空氣中小（如車在地氈上變慢）。 \quad 1\\ 光束先進入玻璃的一邊先慢下來，光束因而轉向法線。 \quad 1',
      r'Light travels more slowly in glass than in air (like the car on the carpet). \quad 1\\ The side of the beam that enters the glass first slows down first, so the beam turns towards the normal. \quad 1', '1+1')])

_r14 = refr(1, 55, 1.33)
SQ(2, T, r'圖 1 是一個長方形水缸的頂視圖，缸壁很薄。激光筆發出的光束以入射角 55° 射到左壁上的 O 點，進入水中。水的折射率為 1.33。',
   r'Figure 1 is a top view of a rectangular water tank with very thin walls. A beam from a laser pen strikes the left wall at O with an angle of incidence of 55° and enters the water. The refractive index of water is 1.33.',
   [P(2, 3, r'求光束在水中的折射角。', r'Find the angle of refraction of the beam in the water.',
      r'$\sin r=\dfrac{\sin55^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r14), r'$\sin r=\dfrac{\sin55^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r14), '1M+1A'),
    P(1, 2, r'光束由右壁射出空氣。射出的光束與射入的光束有甚麼關係？', r'The beam leaves through the right wall into the air. How is the emergent beam related to the incident beam?',
      r'互相平行。 \quad 1', r'They are parallel. \quad 1', '1'),
    P(2, 3, r'若把水換成折射率較大的鹽水，預測 (a) 的折射角及射出光束的方向有何改變。', r'If the water is replaced by salt water of higher refractive index, predict how the angle of refraction in (a) and the direction of the emergent beam will change.',
      r'折射角變小（光束更偏向法線）。 \quad 1\\ 射出光束的方向不變，仍與射入光束平行（只是側向位移不同）。 \quad 1',
      r'The angle of refraction becomes smaller (the beam bends more towards the normal). \quad 1\\ The direction of the emergent beam is unchanged; it is still parallel to the incident beam (only the sideways shift changes). \quad 1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_tank_top, 55))

SQ(2, T, r'一枚硬幣放在一個不透明的空杯底。小明的眼睛位置剛好看不見硬幣，如圖 1 所示。他不移動眼睛，把水慢慢注入杯中，便看見了硬幣。',
   r'A coin lies at the bottom of an empty opaque cup. A student’s eye is placed so that he just cannot see the coin, as shown in Figure 1. Without moving his eye, he slowly pours water into the cup and the coin becomes visible.',
   [P(2, 3, r'解釋為何注水後看得見硬幣。', r'Explain why the coin can be seen after the water is poured in.',
      r'由硬幣射到水面的光進入空氣時偏離法線（向水面方向彎折）。 \quad 1\\ 折射光線因而能越過杯邊進入眼睛。 \quad 1',
      r'Light from the coin bends away from the normal (towards the surface) as it passes from water into air. \quad 1\\ The refracted light can therefore pass over the rim of the cup into the eye. \quad 1', '1+1'),
    P(1, 2, r'小明看見的硬幣（像）比硬幣的實際位置高還是低？', r'Is the coin he sees (the image) higher or lower than the actual coin?',
      r'較高。 \quad 1', r'Higher. \quad 1', '1'),
    P(2, 3, r'若改用折射率比水大的透明液體，要看見硬幣所需倒入的液體會較多還是較少？解釋你的答案。', r'If a clear liquid of higher refractive index than water is used instead, will more or less liquid be needed before the coin can be seen? Explain your answer.',
      r'較少。 \quad 1\\ 光由液體進入空氣時偏折較多，液面較低時折射光線已能越過杯邊。 \quad 1',
      r'Less. \quad 1\\ The light is bent more on leaving the liquid, so the refracted light can pass over the rim even when the liquid level is lower. \quad 1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_cup))

_r16 = refr(1, 62, 1.33)
SQ(2, T, r'空氣中的一條光線以入射角 62° 射到平靜水面上的 O 點，部分光被反射，部分光折射進入水中，如圖 1 所示。水的折射率為 1.33。',
   r'A ray of light in air strikes a calm water surface at O with an angle of incidence of 62°. Some light is reflected and some is refracted into the water, as shown in Figure 1. The refractive index of water is 1.33.',
   [P(1, 1, r'寫出反射角。', r'State the angle of reflection.', r'62° \quad 1', r'62° \quad 1', '1'),
    P(2, 3, r'求折射角。', r'Find the angle of refraction.',
      r'$\sin r=\dfrac{\sin62^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r16), r'$\sin r=\dfrac{\sin62^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r16), '1M+1A'),
    P(1, 2, r'求反射光線與折射光線之間的夾角。', r'Find the angle between the reflected ray and the refracted ray.',
      r'$180^\circ-62^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r16), A1(180 - 62 - float(A1(_r16)))),
      r'$180^\circ-62^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r16), A1(180 - 62 - float(A1(_r16)))), '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_refl_refr, 62))

SQ(1, T, r'下表列出光在玻璃、水和冰中的速率。',
   r'The table shows the speed of light in glass, water and ice.',
   [P(1, 2, r'把三種物質按光密程度由小至大排列。', r'Arrange the three substances in order of increasing optical density.',
      r'冰、水、玻璃 \quad 1', r'ice, water, glass \quad 1', '1'),
    P(1, 2, r'冰中的一條光線斜射入玻璃，光線偏向還是偏離法線？', r'A ray in ice passes obliquely into glass. Does it bend towards or away from the normal?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1'),
    P(1, 2, r'比較光在玻璃中和在冰中的頻率。', r'Compare the frequency of the light in glass with that in ice.',
      r'相同。 \quad 1', r'The same. \quad 1', '1'),
    P(1, 2, r'比較同一單色光在玻璃中和在冰中的波長。', r'Compare the wavelength of the same monochromatic light in glass with that in ice.',
      r'在玻璃中較短。 \quad 1', r'Shorter in glass. \quad 1', '1')],
   fig_zh=tab([['物質', '玻璃', '水', '冰'], [r'光速 / m s$^{-1}$', r'$2.00\times10^{8}$', r'$2.25\times10^{8}$', r'$2.29\times10^{8}$']]),
   fig_en=tab([['substance', 'glass', 'water', 'ice'], [r'speed of light / m s$^{-1}$', r'$2.00\times10^{8}$', r'$2.25\times10^{8}$', r'$2.29\times10^{8}$']]))

_r18 = refr(1, 65, 1.33)
SQ(3, T, r'太陽在地平線上方 25°。一條陽光射到平靜的湖面，然後進入水中。水的折射率為 1.33。',
   r'The Sun is 25° above the horizon. A ray of sunlight strikes a calm lake surface and enters the water. The refractive index of water is 1.33.',
   [P(1, 1, r'寫出陽光在湖面的入射角。', r'State the angle of incidence of the sunlight at the lake surface.',
      r'$90^\circ-25^\circ=65^\circ$ \quad 1', r'$90^\circ-25^\circ=65^\circ$ \quad 1', '1'),
    P(2, 3, r'求水中的折射角。', r'Find the angle of refraction in the water.',
      r'$\sin r=\dfrac{\sin65^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r18), r'$\sin r=\dfrac{\sin65^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r18), '1M+1A'),
    P(2, 3, r'湖中的一名潛水員望向太陽。他看到的太陽在水平線上方多少度？由此說明太陽看來比實際高還是低。', r'A diver in the lake looks towards the Sun. At what angle above the horizontal does he see the Sun? Hence state whether the Sun appears higher or lower than it really is.',
      r'$90^\circ-%s^\circ=%s^\circ$ \quad 1\\ 太陽看來比實際高（%s° > 25°）。 \quad 1' % (A1(_r18), A1(90 - float(A1(_r18))), A1(90 - float(A1(_r18)))),
      r'$90^\circ-%s^\circ=%s^\circ$ \quad 1\\ The Sun appears higher than it really is (%s° > 25°). \quad 1' % (A1(_r18), A1(90 - float(A1(_r18))), A1(90 - float(A1(_r18)))), '1+1')])

SQ(2, T, r'老師提供一個光線箱、一塊長方形玻璃塊、一個量角器、一枝鉛筆和一張白紙，要求學生研究光線由空氣射入玻璃時的偏折方向。',
   r'A teacher provides a ray box, a rectangular glass block, a protractor, a pencil and a sheet of white paper. Students are asked to investigate the direction in which a ray bends when it passes from air into glass.',
   [P(3, 4, r'描述實驗步驟。', r'Describe the procedure.',
      r'把玻璃塊放在白紙上，用鉛筆描出玻璃塊的輪廓。 \quad 1\\ 讓光線箱的光線斜射入玻璃塊，在入射光線和射出光線上各畫兩點作記號。 \quad 1\\ 移走玻璃塊，連起各點畫出光路，在入射點畫法線，用量角器量度入射角和折射角並比較。 \quad 1',
      r'Place the block on the paper and draw round its outline in pencil. \quad 1\\ Direct a ray from the ray box obliquely into the block; mark two points on the incident ray and two on the emergent ray. \quad 1\\ Remove the block, join the points to draw the path, draw the normal at the point of incidence, and measure and compare the angles of incidence and refraction with the protractor. \quad 1', '1+1+1'),
    P(1, 2, r'預測當光線沿法線射入玻璃塊時的觀察結果。', r'Predict what will be observed when the ray enters the block along the normal.',
      r'光線不偏折，沿直線穿過玻璃塊。 \quad 1', r'The ray is not bent; it passes straight through the block. \quad 1', '1'),
    P(1, 2, r'寫出一個令量度更準確的方法。', r'Suggest one way to make the measurements more accurate.',
      r'任何一項：用很窄的光線；在光線上所作的兩點相距遠一些；在暗室中進行。 \quad 1', r'Any one: use a very narrow ray; mark the two points on each ray far apart; work in a darkened room. \quad 1', '1')])

_r20 = refr(1.50, 30, 1.33)
SQ(3, T, r'一塊玻璃塊（折射率 1.50）的下表面與水（折射率 1.33）接觸。玻璃內的一條光線以入射角 30° 射到下表面上的 Y 點，如圖 1 所示。',
   r'The lower surface of a glass block (refractive index 1.50) is in contact with water (refractive index 1.33). A ray of light in the glass strikes the lower surface at Y with an angle of incidence of 30°, as shown in Figure 1.',
   [P(1, 2, r'光線進入水中時偏向還是偏離法線？', r'Does the ray bend towards or away from the normal as it enters the water?',
      r'偏離法線。 \quad 1', r'Away from the normal. \quad 1', '1'),
    P(2, 3, r'求光線在水中的折射角。', r'Find the angle of refraction in the water.',
      r'$1.50\sin30^\circ=1.33\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r20), r'$1.50\sin30^\circ=1.33\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r20), '1M+1A'),
    P(2, 3, r'若把水移走，光線改為由玻璃射入空氣，折射角為 %s°。解釋為何光線射入水中時的偏折較少。' % A1(refr(1.50, 30, 1)),
      r'If the water is removed and the ray passes from the glass into air instead, the angle of refraction is %s°. Explain why the ray is bent less when it enters water.' % A1(refr(1.50, 30, 1)),
      r'水的折射率比空氣的大，較接近玻璃的折射率。 \quad 1\\ 光由玻璃進入水時速率的改變較小，所以偏折較少。 \quad 1',
      r'Water has a higher refractive index than air, closer to that of glass. \quad 1\\ The change in speed from glass to water is smaller, so the ray is bent less. \quad 1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_glass_on_water, 30))


# ======================================================================
# 折射率與光速（index）SQ 10 題
# ======================================================================
T = 'index'

_vp, _vs, _vg = c / 1.49, c / 1.77, c / 1.47
SQ(1, T, r'下表列出光在三種透明物料中的速率。（光在真空中的速率 $=%s）' % CS[1:],
   r'The table shows the speed of light in three transparent materials. (Speed of light in a vacuum $=%s)' % CS[1:],
   [P(2, 3, r'求藍寶石的折射率。', r'Find the refractive index of sapphire.',
      r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$（接受 1.77–1.78） \quad 1A' % (sci(_vs), sf(c / float(sf(_vs / 1e8)) / 1e8)),
      r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ (accept 1.77–1.78) \quad 1A' % (sci(_vs), sf(c / float(sf(_vs / 1e8)) / 1e8)), '1M+1A'),
    P(1, 2, r'哪一種物料的光密程度最大？', r'Which material is optically densest?', r'藍寶石 \quad 1', r'sapphire \quad 1', '1'),
    P(2, 3, r'一條光線由甘油斜射入有機玻璃。光線偏向還是偏離法線？用表中的資料解釋。', r'A ray passes obliquely from glycerol into perspex. Does it bend towards or away from the normal? Explain using the data in the table.',
      r'偏向法線。 \quad 1\\ 光在有機玻璃中的速率（$%s$ m s$^{-1}$）比在甘油中的（$%s$ m s$^{-1}$）小。 \quad 1' % (sci(_vp), sci(_vg)),
      r'Towards the normal. \quad 1\\ Light is slower in perspex ($%s$ m s$^{-1}$) than in glycerol ($%s$ m s$^{-1}$). \quad 1' % (sci(_vp), sci(_vg)), '1+1')],
   fig_zh=tab([['物料', '有機玻璃', '藍寶石', '甘油'], [r'光速 / m s$^{-1}$', '$%s$' % sci(_vp), '$%s$' % sci(_vs), '$%s$' % sci(_vg)]]),
   fig_en=tab([['material', 'perspex', 'sapphire', 'glycerol'], [r'speed of light / m s$^{-1}$', '$%s$' % sci(_vp), '$%s$' % sci(_vs), '$%s$' % sci(_vg)]]))

_vf2 = c / 1.47
_tf2 = 820e3 / float(sf(_vf2 / 1e8)) / 1e8
SQ(2, T, r'一條海底光纖電纜長 820 km，光纖纖芯的折射率為 1.47。（光在真空中的速率 $=%s；假設光沿纖芯的軸傳播）' % CS[1:],
   r'An undersea optical fibre cable is 820 km long. The refractive index of the fibre core is 1.47. (Speed of light in a vacuum $=%s; assume the light travels along the axis of the core.)' % CS[1:],
   [P(2, 3, r'求光在纖芯中的速率。', r'Find the speed of light in the core.',
      r'$v=\dfrac{3.00\times10^{8}}{1.47}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_vf2), r'$v=\dfrac{3.00\times10^{8}}{1.47}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_vf2), '1M+1A'),
    P(2, 3, r'求光訊號由電纜一端傳到另一端所需的時間。', r'Find the time taken for a light signal to travel from one end of the cable to the other.',
      r'$t=\dfrac{820\times10^{3}}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(_vf2), sci(_tf2)), r'$t=\dfrac{820\times10^{3}}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(_vf2), sci(_tf2)), '1M+1A'),
    P(1, 2, r'若訊號改用在空氣中直線傳播的微波傳送同一距離，所需時間會較長還是較短？為甚麼？', r'If the signal were sent the same distance by microwaves travelling in a straight line through air, would the time be longer or shorter? Why?',
      r'較短，因為電磁波在空氣中的速率（約 $3.00\times10^{8}$ m s$^{-1}$）比光在纖芯中的大。 \quad 1', r'Shorter, because electromagnetic waves travel faster in air (about $3.00\times10^{8}$ m s$^{-1}$) than light in the core. \quad 1', '1')])

SQ(2, T, r'圖 1 顯示一列單色平面光波由空氣沿法線射入玻璃，再進入水中。粗線表示波峰（波陣面）。方格紙的每一小格代表 100 nm。',
   r'Figure 1 shows a monochromatic plane light wave travelling along the normal from air into glass and then into water. The thick lines are wavefronts (crests). Each small square of the grid represents 100 nm.',
   [P(2, 3, r'由圖 1 讀出光在空氣、玻璃和水中的波長。', r'From Figure 1, read the wavelength of the light in air, in glass and in water.',
      r'空氣：600 nm；玻璃：400 nm \quad 1\\ 水：450 nm \quad 1', r'air: 600 nm; glass: 400 nm \quad 1\\ water: 450 nm \quad 1', '1+1'),
    P(2, 3, r'求玻璃和水的折射率。', r'Find the refractive indices of the glass and the water.',
      r'$n=\dfrac{\lambda_{\text{空氣}}}{\lambda}$：玻璃 $n=\dfrac{600}{400}=1.50$ \quad 1\\ 水 $n=\dfrac{600}{450}=%s$ \quad 1' % sf(600 / 450),
      r'$n=\dfrac{\lambda_{\text{air}}}{\lambda}$: glass $n=\dfrac{600}{400}=1.50$ \quad 1\\ water $n=\dfrac{600}{450}=%s$ \quad 1' % sf(600 / 450), '1+1'),
    P(1, 2, r'光在三種介質中的頻率是否相同？解釋你的答案。', r'Is the frequency of the light the same in all three media? Explain your answer.',
      r'相同。每秒到達界面的波峰數目等於每秒離開界面的波峰數目（頻率由光源決定）。 \quad 1', r'Yes. The number of crests reaching a boundary each second equals the number leaving it each second (the frequency is fixed by the source). \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1',
   fig_zh=fig_wf_v('zh', 0.25, [('空氣', 6, 2, 3), ('玻璃', 4, 2, 15), ('水', 4.5, 2, 8)]),
   fig_en=fig_wf_v('en', 0.25, [('air', 6, 2, 3), ('glass', 4, 2, 15), ('water', 4.5, 2, 8)]))

_lw4 = 532 / 1.33
_vg4 = c / 1.52
SQ(2, T, r'一枝綠色激光筆發出在空氣中波長為 532 nm 的光。光束沿法線射入一缸水（折射率 1.33），再沿法線射入缸底的玻璃（折射率 1.52）。（光在空氣中的速率 $=%s）' % CS[1:],
   r'A green laser pen emits light of wavelength 532 nm in air. The beam travels along the normal into a tank of water (refractive index 1.33) and then along the normal into the glass base of the tank (refractive index 1.52). (Speed of light in air $=%s)' % CS[1:],
   [P(2, 3, r'求光在水中的波長。', r'Find the wavelength of the light in the water.',
      r'$\lambda_w=\dfrac{532}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(_lw4), r'$\lambda_w=\dfrac{532}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(_lw4), '1M+1A'),
    P(2, 3, r'求光在玻璃中的速率。', r'Find the speed of light in the glass.',
      r'$v=\dfrac{3.00\times10^{8}}{1.52}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_vg4), r'$v=\dfrac{3.00\times10^{8}}{1.52}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_vg4), '1M+1A'),
    P(1, 2, r'若光束改為斜射入水中，光束進入水後偏向還是偏離法線？', r'If the beam entered the water obliquely instead, would it bend towards or away from the normal?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1'),
    P(1, 2, r'缸中的一名潛水員看見這光束。他看到光束是甚麼顏色？為甚麼？', r'A diver in the tank sees the beam. What colour does the beam appear to him? Why?',
      r'綠色，因為光的頻率不變（顏色由頻率決定）。 \quad 1', r'Green, because the frequency of the light is unchanged (colour depends on frequency). \quad 1', '1')])

_t5 = 1.36e-8
_v5 = 3.00 / _t5
_n5 = c / float(sf(_v5 / 1e8)) / 1e8
SQ(2, T, r'一名學生用圖 1 的裝置量度某液體中的光速。一個短暫的光脈衝沿一條長 3.00 m、注滿液體的管子的軸傳播。兩個探測器量得光脈衝穿過液體所需的時間為 $1.36\times10^{-8}$ s。（光在真空中的速率 $=%s）' % CS[1:],
   r'A student uses the apparatus in Figure 1 to measure the speed of light in a liquid. A short pulse of light travels along the axis of a 3.00 m tube filled with the liquid. Two detectors find that the pulse takes $1.36\times10^{-8}$ s to pass through the liquid. (Speed of light in a vacuum $=%s)' % CS[1:],
   [P(2, 3, r'求光在液體中的速率。', r'Find the speed of light in the liquid.',
      r'$v=\dfrac{3.00}{1.36\times10^{-8}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_v5), r'$v=\dfrac{3.00}{1.36\times10^{-8}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(_v5), '1M+1A'),
    P(2, 3, r'求液體的折射率。', r'Find the refractive index of the liquid.',
      r'$n=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sci(_v5), sf(_n5)), r'$n=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ \quad 1A' % (sci(_v5), sf(_n5)), '1M+1A'),
    P(1, 2, r'空氣中的一條光線斜射入這液體，光線偏向還是偏離法線？', r'A ray in air passes obliquely into this liquid. Does it bend towards or away from the normal?',
      r'偏向法線。 \quad 1', r'Towards the normal. \quad 1', '1')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_tube, '3.00'))

_vd6, _vz6 = 1.24e8, 1.38e8
_nd6, _nz6 = c / _vd6, c / _vz6
SQ(2, T, r'珠寶商比較鑽石和一種人造寶石（立方氧化鋯）。光在兩者中的速率如下表。（光在真空中的速率 $=%s）' % CS[1:],
   r'A jeweller compares diamond with an artificial gem (cubic zirconia). The speed of light in each is shown in the table. (Speed of light in a vacuum $=%s)' % CS[1:],
   [P(2, 3, r'求兩者的折射率。', r'Find the refractive index of each.',
      r'鑽石：$n=\dfrac{3.00\times10^{8}}{1.24\times10^{8}}=%s$ \quad 1\\ 立方氧化鋯：$n=\dfrac{3.00\times10^{8}}{1.38\times10^{8}}=%s$ \quad 1' % (sf(_nd6), sf(_nz6)),
      r'Diamond: $n=\dfrac{3.00\times10^{8}}{1.24\times10^{8}}=%s$ \quad 1\\ Cubic zirconia: $n=\dfrac{3.00\times10^{8}}{1.38\times10^{8}}=%s$ \quad 1' % (sf(_nd6), sf(_nz6)), '1+1'),
    P(1, 2, r'空氣中的光線以相同的入射角分別射入兩者。哪一種寶石內的折射角較小？', r'Rays in air enter the two gems at the same angle of incidence. In which gem is the angle of refraction smaller?',
      r'鑽石 \quad 1', r'diamond \quad 1', '1'),
    P(2, 3, r'求同一單色光在鑽石中的波長與在立方氧化鋯中的波長之比。', r'Find the ratio of the wavelength of a monochromatic light in diamond to its wavelength in cubic zirconia.',
      r'頻率相同，波長與速率成正比：$\dfrac{\lambda_d}{\lambda_z}=\dfrac{1.24}{1.38}$ \quad 1M\\ $=%s$ \quad 1A' % sf(1.24 / 1.38),
      r'Same frequency, so the wavelength is proportional to the speed: $\dfrac{\lambda_d}{\lambda_z}=\dfrac{1.24}{1.38}$ \quad 1M\\ $=%s$ \quad 1A' % sf(1.24 / 1.38), '1M+1A')],
   fig_zh=tab([['寶石', '鑽石', '立方氧化鋯'], [r'光速 / m s$^{-1}$', r'$1.24\times10^{8}$', r'$1.38\times10^{8}$']]),
   fig_en=tab([['gem', 'diamond', 'cubic zirconia'], [r'speed of light / m s$^{-1}$', r'$1.24\times10^{8}$', r'$1.38\times10^{8}$']]))

_nw7 = c / 2.25e8
_lo7 = 450 * _nw7 / 1.47
SQ(3, T, r'光在水中的速率為 $2.25\times10^{8}$ m s$^{-1}$。某單色光在水中的波長為 450 nm。一層油（折射率 1.47）浮在水面上。（光在真空中的速率 $=%s）' % CS[1:],
   r'The speed of light in water is $2.25\times10^{8}$ m s$^{-1}$. A monochromatic light has a wavelength of 450 nm in water. A layer of oil (refractive index 1.47) floats on the water. (Speed of light in a vacuum $=%s)' % CS[1:],
   [P(2, 3, r'求水的折射率。', r'Find the refractive index of water.',
      r'$n_w=\dfrac{3.00\times10^{8}}{2.25\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(_nw7), r'$n_w=\dfrac{3.00\times10^{8}}{2.25\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(_nw7), '1M+1A'),
    P(2, 3, r'求這光在油中的波長。', r'Find the wavelength of this light in the oil.',
      r'$n_w\lambda_w=n_o\lambda_o$：$\lambda_o=\dfrac{(3.00/2.25)\times450}{1.47}$ \quad 1M\\ $=%s$ nm（接受 407–408 nm） \quad 1A' % sf(_lo7),
      r'$n_w\lambda_w=n_o\lambda_o$: $\lambda_o=\dfrac{(3.00/2.25)\times450}{1.47}$ \quad 1M\\ $=%s$ nm (accept 407–408 nm) \quad 1A' % sf(_lo7), '1M+1A'),
    P(2, 3, r'水中的一條光線斜向上射入油層。光線偏向還是偏離法線？光的頻率有何改變？', r'A ray in the water passes obliquely upwards into the oil. Does it bend towards or away from the normal? How does the frequency of the light change?',
      r'偏向法線（油的折射率較大）。 \quad 1\\ 頻率不變。 \quad 1', r'Towards the normal (oil has the larger refractive index). \quad 1\\ The frequency is unchanged. \quad 1', '1+1')])

_v8d = c / 2.42
SQ(2, T, r'下表列出光在四種介質中的速率及各介質的折射率，其中一個數值未有列出。',
   r'The table shows the speed of light in four media and their refractive indices. One value is missing.',
   [P(2, 3, r'計算首三種介質的「折射率 × 光速」。你有甚麼發現？', r'Calculate "refractive index × speed of light" for the first three media. What do you find?',
      r'三者都約為 $3.00\times10^{8}$ m s$^{-1}$（$1.00\times3.00$、$1.33\times2.26$、$1.50\times2.00$，單位 $10^{8}$ m s$^{-1}$）。 \quad 1\\ 乘積是常數，等於真空中的光速，即 $nv=c$。 \quad 1',
      r'Each is about $3.00\times10^{8}$ m s$^{-1}$ ($1.00\times3.00$, $1.33\times2.26$, $1.50\times2.00$, in units of $10^{8}$ m s$^{-1}$). \quad 1\\ The product is constant and equals the speed of light in a vacuum: $nv=c$. \quad 1', '1+1'),
    P(1, 2, r'求光在鑽石中的速率。', r'Find the speed of light in diamond.',
      r'$v=\dfrac{3.00\times10^{8}}{2.42}=%s$ m s$^{-1}$ \quad 1' % sci(_v8d), r'$v=\dfrac{3.00\times10^{8}}{2.42}=%s$ m s$^{-1}$ \quad 1' % sci(_v8d), '1'),
    P(1, 2, r'空氣中的光線以相同的入射角分別射入水、玻璃和鑽石。光線在哪一種介質中偏折最多？', r'Rays in air enter water, glass and diamond at the same angle of incidence. In which medium is the ray bent the most?',
      r'鑽石 \quad 1', r'diamond \quad 1', '1')],
   fig_zh=tab([['介質', '空氣', '水', '玻璃', '鑽石'], ['折射率', '1.00', '1.33', '1.50', '2.42'], [r'光速 / $10^{8}$ m s$^{-1}$', '3.00', '2.26', '2.00', '？']]),
   fig_en=tab([['medium', 'air', 'water', 'glass', 'diamond'], ['refractive index', '1.00', '1.33', '1.50', '2.42'], [r'speed of light / $10^{8}$ m s$^{-1}$', '3.00', '2.26', '2.00', '?']]))

_i9 = D(math.asin(1.50 * sn(30)))
_L9 = 3.0 / cs(30)
_t9 = _L9 / 100 / (c / 1.50)
SQ(3, T, r'空氣中的一條光線以入射角 %s° 射到一塊厚 3.0 cm 的玻璃片（折射率 1.50）的上表面 A 點，在玻璃內射到下表面的 B 點，如圖 1 所示。（光在真空中的速率 $=%s）' % (A1(_i9), CS[1:]),
   r'A ray of light in air strikes the upper surface of a glass sheet 3.0 cm thick (refractive index 1.50) at A with an angle of incidence of %s°. Inside the glass it reaches the lower surface at B, as shown in Figure 1. (Speed of light in a vacuum $=%s)' % (A1(_i9), CS[1:]),
   [P(2, 3, r'求光線在 A 點的折射角。', r'Find the angle of refraction at A.',
      r'$\sin r=\dfrac{\sin%s^\circ}{1.50}$ \quad 1M\\ $r=30.0^\circ$ \quad 1A' % A1(_i9), r'$\sin r=\dfrac{\sin%s^\circ}{1.50}$ \quad 1M\\ $r=30.0^\circ$ \quad 1A' % A1(_i9), '1M+1A'),
    P(2, 3, r'求 AB 的長度。', r'Find the length of AB.',
      r'$AB=\dfrac{3.0}{\cos30.0^\circ}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(_L9), r'$AB=\dfrac{3.0}{\cos30.0^\circ}$ \quad 1M\\ $=%s$ cm \quad 1A' % sf(_L9), '1M+1A'),
    P(2, 3, r'求光由 A 走到 B 所需的時間。', r'Find the time taken by the light to travel from A to B.',
      r'$v=\dfrac{3.00\times10^{8}}{1.50}=2.00\times10^{8}$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{%s\times10^{-2}}{2.00\times10^{8}}=%s$ s \quad 1A' % (sf(_L9), sci(_t9)),
      r'$v=\dfrac{3.00\times10^{8}}{1.50}=2.00\times10^{8}$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{%s\times10^{-2}}{2.00\times10^{8}}=%s$ s \quad 1A' % (sf(_L9), sci(_t9)), '1M+1A')],
   cap_zh='圖 1', cap_en='Figure 1', **figs(fig_slab, _i9, 30, '3.0'))

_lg10 = 589 / 1.52
_N10 = 0.60e-3 / (_lg10 * 1e-9)
_Na10 = 0.60e-3 / 589e-9
SQ(3, T, r'一塊顯微鏡蓋玻片厚 0.60 mm，折射率為 1.52。鈉燈發出的黃光在空氣中的波長為 589 nm，光沿法線穿過蓋玻片。',
   r'A microscope cover slip is 0.60 mm thick and has a refractive index of 1.52. Yellow light from a sodium lamp, of wavelength 589 nm in air, passes through the cover slip along the normal.',
   [P(2, 3, r'求黃光在蓋玻片中的波長。', r'Find the wavelength of the yellow light in the cover slip.',
      r'$\lambda=\dfrac{589}{1.52}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(_lg10), r'$\lambda=\dfrac{589}{1.52}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(_lg10), '1M+1A'),
    P(2, 3, r'蓋玻片的厚度相當於多少個黃光在玻璃中的波長？', r'How many wavelengths of the yellow light in glass fit into the thickness of the cover slip?',
      r'$N=\dfrac{0.60\times10^{-3}}{%s\times10^{-9}}$ \quad 1M\\ $=%s$ \quad 1A' % (sf(_lg10), sf(_N10)), r'$N=\dfrac{0.60\times10^{-3}}{%s\times10^{-9}}$ \quad 1M\\ $=%s$ \quad 1A' % (sf(_lg10), sf(_N10)), '1M+1A'),
    P(1, 2, r'同一厚度的空氣層所容納的波長數目較多還是較少？', r'Would a layer of air of the same thickness hold more or fewer wavelengths?',
      r'較少（約 %s 個），因為光在空氣中的波長較長。 \quad 1' % sf(_Na10), r'Fewer (about %s), because the wavelength in air is longer. \quad 1' % sf(_Na10), '1')])


# ======================================================================
# 短計算 S 20 題（basic 13、index 7）
# ======================================================================
T = 'basic'

_r = refr(1, 40, 1.49)
SS(1, T, 2, 3, r'空氣中的一條光線以入射角 40.0° 射入一塊有機玻璃，折射角為 %s°。求光線進入有機玻璃後偏離原來方向的角度。' % A1(_r),
   r'A ray of light in air enters a perspex block at an angle of incidence of 40.0°. The angle of refraction is %s°. Find the angle through which the ray is turned from its original direction.' % A1(_r),
   r'偏向角 $=i-r=40.0^\circ-%s^\circ$ \quad 1M\\ $=%s^\circ$ \quad 1A' % (A1(_r), A1(40 - float(A1(_r)))),
   r'Angle of deviation $=i-r=40.0^\circ-%s^\circ$ \quad 1M\\ $=%s^\circ$ \quad 1A' % (A1(_r), A1(40 - float(A1(_r)))))

SS(1, T, 2, 3, r'空氣中的一條光線射到平靜的水面，光線與水面成 35° 角。寫出入射角，並說明折射角比入射角大還是小。',
   r'A ray of light in air strikes a calm water surface, making an angle of 35° with the surface. State the angle of incidence, and state whether the angle of refraction is greater or smaller than the angle of incidence.',
   r'入射角 $=90^\circ-35^\circ=55^\circ$ \quad 1\\ 折射角較小（光線偏向法線）。 \quad 1',
   r'Angle of incidence $=90^\circ-35^\circ=55^\circ$ \quad 1\\ The angle of refraction is smaller (the ray bends towards the normal). \quad 1')

SS(1, T, 2, 3, r'空氣中的一條光線射入一塊玻璃，玻璃內的折射光線與玻璃表面成 62° 角。求折射角，並說明入射角比折射角大還是小。',
   r'A ray of light in air enters a glass block. Inside the glass, the refracted ray makes an angle of 62° with the glass surface. Find the angle of refraction, and state whether the angle of incidence is greater or smaller than the angle of refraction.',
   r'折射角 $=90^\circ-62^\circ=28^\circ$ \quad 1\\ 入射角較大（光由空氣射入玻璃時偏向法線）。 \quad 1',
   r'Angle of refraction $=90^\circ-62^\circ=28^\circ$ \quad 1\\ The angle of incidence is greater (light bends towards the normal on entering glass from air). \quad 1')

_r = refr(1, 52, 1.52)
SS(2, T, 3, 4, r'空氣中的一條光線以入射角 52° 射到一塊長方形玻璃塊（折射率 1.52）的上表面，然後由平行的下表面射出。求光線在玻璃內的折射角，以及射出的光線與下表面法線所成的角。',
   r'A ray of light in air strikes the upper surface of a rectangular glass block (refractive index 1.52) at an angle of incidence of 52° and leaves through the parallel lower surface. Find the angle of refraction inside the glass and the angle between the emergent ray and the normal to the lower surface.',
   r'$\sin r=\dfrac{\sin52^\circ}{1.52}$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ 射出光線與法線成 52°（與入射光線平行）。 \quad 1' % A1(_r),
   r'$\sin r=\dfrac{\sin52^\circ}{1.52}$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ The emergent ray is at 52° to the normal (parallel to the incident ray). \quad 1' % A1(_r))

_r = refr(1.33, 40, 1)
SS(2, T, 3, 4, r'水中的一條光線以入射角 40° 射到水面，然後進入空氣。水的折射率為 1.33。求折射角，以及光線偏離原來方向的角度。',
   r'A ray of light in water strikes the water surface at an angle of incidence of 40° and passes into air. The refractive index of water is 1.33. Find the angle of refraction and the angle through which the ray is turned from its original direction.',
   r'$1.33\sin40^\circ=\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ 偏向角 $=%s^\circ-40^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(float(A1(_r)) - 40)),
   r'$1.33\sin40^\circ=\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ Deviation $=%s^\circ-40^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(float(A1(_r)) - 40)))

_r = refr(1, 45, 1.50)
SS(2, T, 3, 4, r'空氣中的一條光線以入射角 45° 射到一塊玻璃（折射率 1.50）的表面，部分光被反射，部分光折射進入玻璃。求反射光線與折射光線之間的夾角。',
   r'A ray of light in air strikes a glass surface (refractive index 1.50) at an angle of incidence of 45°. Some light is reflected and some is refracted into the glass. Find the angle between the reflected ray and the refracted ray.',
   r'$\sin r=\dfrac{\sin45^\circ}{1.50}$，$r=%s^\circ$ \quad 1M+1A\\ 夾角 $=180^\circ-45^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(135 - float(A1(_r)))),
   r'$\sin r=\dfrac{\sin45^\circ}{1.50}$, $r=%s^\circ$ \quad 1M+1A\\ Angle $=180^\circ-45^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(135 - float(A1(_r)))))

_r = refr(1, 48, 1.33)
SS(3, T, 3, 4, r'一層食油（折射率 1.47）浮在水（折射率 1.33）面上，各界面水平。空氣中的一條光線以入射角 48° 射到油面，穿過油層後進入水中。求光線在水中與法線所成的角。',
   r'A layer of cooking oil (refractive index 1.47) floats on water (refractive index 1.33); all boundaries are horizontal. A ray of light in air strikes the oil at an angle of incidence of 48°, passes through the oil and enters the water. Find the angle between the ray and the normal in the water.',
   r'界面平行，$n\sin\theta$ 不變：$1.00\sin48^\circ=1.47\sin\theta_o=1.33\sin\theta_w$ \quad 1M\\ $\sin\theta_w=\dfrac{\sin48^\circ}{1.33}$ \quad 1M\\ $\theta_w=%s^\circ$ \quad 1A' % A1(_r),
   r'The boundaries are parallel, so $n\sin\theta$ is constant: $1.00\sin48^\circ=1.47\sin\theta_o=1.33\sin\theta_w$ \quad 1M\\ $\sin\theta_w=\dfrac{\sin48^\circ}{1.33}$ \quad 1M\\ $\theta_w=%s^\circ$ \quad 1A' % A1(_r))

_r = refr(1, 50, 1.50)
_x = 4.0 * tn(float(A1(_r)))
SS(3, T, 3, 4, r'空氣中的一條光線以入射角 50° 射到一塊厚 4.0 cm 的玻璃塊（折射率 1.50）的上表面，然後射到下表面。求光線在玻璃內前進時的水平（沿表面方向）位移。',
   r'A ray of light in air strikes the upper surface of a glass block 4.0 cm thick (refractive index 1.50) at an angle of incidence of 50° and travels to the lower surface. Find the horizontal displacement (parallel to the surfaces) of the ray as it crosses the block.',
   r'$\sin r=\dfrac{\sin50^\circ}{1.50}$，$r=%s^\circ$ \quad 1M+1A\\ 水平位移 $=4.0\tan%s^\circ=%s$ cm \quad 1A' % (A1(_r), A1(_r), sf(_x, 2)),
   r'$\sin r=\dfrac{\sin50^\circ}{1.50}$, $r=%s^\circ$ \quad 1M+1A\\ Horizontal displacement $=4.0\tan%s^\circ=%s$ cm \quad 1A' % (A1(_r), A1(_r), sf(_x, 2)))

_r = refr(1, 50, 1.31)
SS(1, T, 2, 3, r'空氣中的一條光線以入射角 50.0° 射入一塊冰，折射角為 %s°。冰內的一條光線以入射角 %s° 射向同一表面，進入空氣後的折射角是多少？寫出你所根據的原理。' % (A1(_r), A1(_r)),
   r'A ray of light in air enters a block of ice at an angle of incidence of 50.0°; the angle of refraction is %s°. A ray inside the ice strikes the same surface at an angle of incidence of %s°. What is its angle of refraction in the air? State the principle you use.' % (A1(_r), A1(_r)),
   r'50.0° \quad 1\\ 光路可逆。 \quad 1', r'50.0° \quad 1\\ Reversibility of light paths. \quad 1')

_r = refr(1, 30, 1.33)
SS(1, T, 2, 3, r'陽光以入射角 30° 射到平靜的泳池水面。水的折射率為 1.33。求水中的折射角。',
   r'Sunlight strikes the calm surface of a swimming pool at an angle of incidence of 30°. The refractive index of water is 1.33. Find the angle of refraction in the water.',
   r'$\sin r=\dfrac{\sin30^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r), r'$\sin r=\dfrac{\sin30^\circ}{1.33}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r))

_r = refr(1.50, 35, 1)
SS(2, T, 3, 4, r'玻璃（折射率 1.50）內的一條光線以入射角 35° 射到玻璃與空氣的界面。求射出空氣的光線與玻璃表面之間的夾角。',
   r'A ray of light in glass (refractive index 1.50) strikes the glass–air boundary at an angle of incidence of 35°. Find the angle between the emergent ray in air and the glass surface.',
   r'$1.50\sin35^\circ=\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ 與表面的夾角 $=90^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(90 - float(A1(_r)))),
   r'$1.50\sin35^\circ=\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A\\ Angle with the surface $=90^\circ-%s^\circ=%s^\circ$ \quad 1' % (A1(_r), A1(_r), A1(90 - float(A1(_r)))))

_r = refr(1, 60, 1.33)
_dv = 60 - float(A1(_r))
SS(1, T, 2, 3, r'空氣中的一條光線以入射角 60.0° 射入水中，進入水後偏離原來方向 %s°。求折射角，並說明光線偏向還是偏離法線。' % A1(_dv),
   r'A ray of light in air enters water at an angle of incidence of 60.0° and is turned through %s° from its original direction. Find the angle of refraction, and state whether the ray bends towards or away from the normal.' % A1(_dv),
   r'$r=60.0^\circ-%s^\circ=%s^\circ$ \quad 1\\ 偏向法線。 \quad 1' % (A1(_dv), A1(_r)), r'$r=60.0^\circ-%s^\circ=%s^\circ$ \quad 1\\ Towards the normal. \quad 1' % (A1(_dv), A1(_r)))

_r = refr(1.33, 45, 1.50)
SS(2, T, 2, 3, r'水（折射率 1.33）中的一條光線以入射角 45° 射到水與玻璃（折射率 1.50）的界面。求玻璃內的折射角。',
   r'A ray of light in water (refractive index 1.33) strikes a water–glass boundary (glass refractive index 1.50) at an angle of incidence of 45°. Find the angle of refraction in the glass.',
   r'$1.33\sin45^\circ=1.50\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r), r'$1.33\sin45^\circ=1.50\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % A1(_r))

T = 'index'
SS(1, T, 2, 3, r'黃玉的折射率為 1.62。求光在黃玉中的速率。（光在真空中的速率 $=%s）' % CS[1:],
   r'The refractive index of topaz is 1.62. Find the speed of light in topaz. (Speed of light in a vacuum $=%s)' % CS[1:],
   r'$v=\dfrac{3.00\times10^{8}}{1.62}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.62), r'$v=\dfrac{3.00\times10^{8}}{1.62}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(c / 1.62))

SS(1, T, 2, 3, r'光在一種透明啫喱中的速率為 $2.05\times10^{8}$ m s$^{-1}$。求啫喱的折射率。（光在真空中的速率 $=%s）' % CS[1:],
   r'The speed of light in a clear jelly is $2.05\times10^{8}$ m s$^{-1}$. Find the refractive index of the jelly. (Speed of light in a vacuum $=%s)' % CS[1:],
   r'$n=\dfrac{3.00\times10^{8}}{2.05\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(3.00 / 2.05), r'$n=\dfrac{3.00\times10^{8}}{2.05\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(3.00 / 2.05))

SS(1, T, 2, 3, r'橙光在空氣中的波長為 610 nm。橙光射入甘油（折射率 1.47）後的波長是多少？',
   r'Orange light has a wavelength of 610 nm in air. What is its wavelength after it enters glycerol (refractive index 1.47)?',
   r'$\lambda=\dfrac{610}{1.47}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(610 / 1.47), r'$\lambda=\dfrac{610}{1.47}$ \quad 1M\\ $=%s$ nm \quad 1A' % sf(610 / 1.47))

_n = 670 / 465
SS(2, T, 3, 4, r'紅光在空氣中的波長為 670 nm，射入某透明物料後波長變為 465 nm。求這物料的折射率及光在其中的速率。（光在空氣中的速率 $=%s）' % CS[1:],
   r'Red light has a wavelength of 670 nm in air. After entering a transparent material its wavelength becomes 465 nm. Find the refractive index of the material and the speed of light in it. (Speed of light in air $=%s)' % CS[1:],
   r'$n=\dfrac{670}{465}$ \quad 1M\\ $=%s$ \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(_n), sf(_n), sci(c / float(sf(_n)))),
   r'$n=\dfrac{670}{465}$ \quad 1M\\ $=%s$ \quad 1A\\ $v=\dfrac{3.00\times10^{8}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(_n), sf(_n), sci(c / float(sf(_n)))))

_t = 25.0 * 1.48 / c
SS(2, T, 2, 3, r'一個光脈衝沿一條長 25.0 m 的筆直光纖的軸傳播，纖芯的折射率為 1.48。求光脈衝由光纖一端傳到另一端所需的時間。（光在真空中的速率 $=%s）' % CS[1:],
   r'A light pulse travels along the axis of a straight optical fibre 25.0 m long. The refractive index of the core is 1.48. Find the time taken for the pulse to travel from one end of the fibre to the other. (Speed of light in a vacuum $=%s)' % CS[1:],
   r'$v=\dfrac{3.00\times10^{8}}{1.48}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{25.0}{v}=%s$ s \quad 1A' % (sci(c / 1.48), sci(_t)),
   r'$v=\dfrac{3.00\times10^{8}}{1.48}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{25.0}{v}=%s$ s \quad 1A' % (sci(c / 1.48), sci(_t)))

_nB = 1.33 / 0.85
SS(3, T, 3, 4, r'光由水（折射率 1.33）射入透明物料 B 時，速率減少了 15.0%。求 B 的折射率。',
   r'When light passes from water (refractive index 1.33) into transparent material B, its speed decreases by 15.0%. Find the refractive index of B.',
   r'$v_B=0.850\,v_w$ \quad 1M\\ $n_Bv_B=n_wv_w$：$n_B=\dfrac{1.33}{0.850}$ \quad 1M\\ $=%s$ \quad 1A' % sf(_nB),
   r'$v_B=0.850\,v_w$ \quad 1M\\ $n_Bv_B=n_wv_w$: $n_B=\dfrac{1.33}{0.850}$ \quad 1M\\ $=%s$ \quad 1A' % sf(_nB))

_dt = 0.050 * (2.42 - 1.50) / c
SS(3, T, 3, 4, r'光沿法線分別穿過厚 5.0 cm 的鑽石（折射率 2.42）和厚 5.0 cm 的玻璃（折射率 1.50）。光穿過鑽石比穿過玻璃多用多少時間？（光在真空中的速率 $=%s）' % CS[1:],
   r'Light passes along the normal through 5.0 cm of diamond (refractive index 2.42) and, separately, through 5.0 cm of glass (refractive index 1.50). How much longer does the light take to pass through the diamond than through the glass? (Speed of light in a vacuum $=%s)' % CS[1:],
   r'$t=\dfrac{L}{v}=\dfrac{nL}{c}$ \quad 1M\\ $t_d=\dfrac{2.42\times0.050}{3.00\times10^{8}}=%s$ s，$t_g=\dfrac{1.50\times0.050}{3.00\times10^{8}}=%s$ s \quad 1M\\ 相差 $%s$ s \quad 1A' % (sci(2.42 * 0.05 / c), sci(1.5 * 0.05 / c), sci(_dt)),
   r'$t=\dfrac{L}{v}=\dfrac{nL}{c}$ \quad 1M\\ $t_d=\dfrac{2.42\times0.050}{3.00\times10^{8}}=%s$ s, $t_g=\dfrac{1.50\times0.050}{3.00\times10^{8}}=%s$ s \quad 1M\\ Difference $=%s$ s \quad 1A' % (sci(2.42 * 0.05 / c), sci(1.5 * 0.05 / c), sci(_dt)))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('basic', 'MC'): 33, ('basic', 'SQ'): 20, ('basic', 'S'): 13,
                           ('index', 'MC'): 17, ('index', 'SQ'): 10, ('index', 'S'): 7}), cnt
    for opts, ok, letter in CHECK:
        assert opts['ABCD'.index(letter)] == ok, (opts, ok, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
            for L in ('zh', 'en'):
                assert '@' not in q['why_' + L], i
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br' not in txt and 'round(' not in txt
    # 重算部分關鍵數值
    assert abs(refr(1, 40, 1.50) - 25.37) < 0.01 and abs(1.33 * 2.26e8 / 1.52 - 1.9775e8) < 1e5
    assert round(_N17) == 3000 and sf(_l9) == '445' and sf(_n7) == '1.59'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
