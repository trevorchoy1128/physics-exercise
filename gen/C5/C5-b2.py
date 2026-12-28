# C5 新題批次 C5-b2：波的折射（refr）及波的衍射（diff）—— 以折射計算（v、λ 改變）及衍射條件為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math

TOPICS = {'refr': {'zh': '波的折射', 'en': 'Refraction of waves'},
          'diff': {'zh': '波的衍射', 'en': 'Diffraction of waves'}}
CUR = 'refr'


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


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


SIN = lambda d: math.sin(math.radians(d))
COS = lambda d: math.cos(math.radians(d))
TAN = lambda d: math.tan(math.radians(d))
ASIN = lambda x: math.degrees(math.asin(x))
CMS = r'cm s$^{-1}$'
MS = r'm s$^{-1}$'
DEG = r'$^\circ$'
SNELL = r'$\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}=\dfrac{\lambda_1}{\lambda_2}$'

# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('CADBBDACDBACABDCDACBBDCAADBCACBDDBACCADBBACDDABCAB')
_li = [0]


def mc(diff, zh, en, correct, wrongs, why_zh, why_en, **kw):
    """wrongs：[(選項, 錯因中, 錯因英) 或 選項]；答案字母由 _LET 預排，錯因自動加上字母。"""
    letter = _LET[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    ws = [w if (isinstance(w, tuple) and len(w) == 3) else (w, '', '') for w in wrongs]
    opts = [w[0] for w in ws]
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = [c for c in 'ABCD' if c != letter]
    rz = '；'.join('%s：%s' % (l, w[1]) for l, w in zip(lets, ws) if w[1])
    re_ = '; '.join('%s: %s' % (l, w[2]) for l, w in zip(lets, ws) if w[2])
    wz = why_zh + ('。' + rz + '。' if rz else '')
    we = why_en + ('. ' + re_ + '.' if re_ else '')
    wz = wz.replace('。。', '。')
    we = we.replace('..', '.')
    d = {'kind': 'MC', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': wz, 'why_en': we}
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
    d = {'kind': 'SQ', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': CUR, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'{Stealth[length=1.8mm]}'
W = {'zh': {'deep': '深水區', 'shallow': '淺水區', 'dir': '傳播方向', 'dir2': r'傳播\\方向', 'bd': '交界', 'barrier': '障礙物',
            'glass': '玻璃片', 'dipper': '起波器', 'water': '水', 'tank': '水波槽（側視）', 'top': '俯視圖',
            'X': '小島 X', 'Y': '島 Y', 'gap': '缺口'},
     'en': {'deep': 'deep region', 'shallow': 'shallow region', 'dir': 'direction of travel', 'dir2': r'direction\\of travel', 'bd': 'boundary',
            'barrier': 'barrier', 'glass': 'glass plate', 'dipper': 'dipper', 'water': 'water',
            'tank': 'ripple tank (side view)', 'top': 'top view', 'X': 'islet X', 'Y': 'island Y', 'gap': 'gap'}}


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def hdim(x1, x2, y, lab, ytop, pos='below'):
    """水平尺寸：灰色延線由 ytop 至 y，雙箭咀，標籤在下。"""
    b = r'\draw[gray,thin] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x1, ytop, x1, y - 0.12, x2, ytop, x2, y - 0.12)
    b += r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (AR, AR, x1, y, x2, y, pos, lab)
    return b


def normal(L, g1=0.9, g2=0.6, n1=4, n2=5, d1=None, d2=None, first='deep', strip=None):
    """俯視：直線水波垂直射向交界。d1/d2=(i,j,標籤) 為該區第 i 至第 j 條波陣面的尺寸。
    strip=(n3, 標籤)：淺水帶之後回到深水（三區），標籤為淺水帶闊度。"""
    t = W[L]
    second = 'shallow' if first == 'deep' else 'deep'
    x0 = 0.6
    xs1 = [x0 + i * g1 for i in range(n1)]
    xb = xs1[-1] + g1 * 0.5
    xs2 = [xb + g2 * 0.5 + i * g2 for i in range(n2)]
    xb2 = xs2[-1] + g2 * 0.5
    xs3 = []
    if strip:
        xs3 = [xb2 + g1 * 0.5 + i * g1 for i in range(strip[0])]
        R = xs3[-1] + 0.5
    else:
        R = xs2[-1] + 0.5
    b = PIC
    if first == 'deep':
        b += r'\fill[gray!15] (%.3f,-1.2) rectangle (%.3f,1.2);' % (xb, xb2 if strip else R)
    else:
        b += r'\fill[gray!15] (0,-1.2) rectangle (%.3f,1.2);' % xb
    b += r'\draw (0,-1.2) rectangle (%.3f,1.2); \draw[dashed] (%.3f,-1.2) -- (%.3f,1.2);' % (R, xb, xb)
    if strip:
        b += r'\draw[dashed] (%.3f,-1.2) -- (%.3f,1.2);' % (xb2, xb2)
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,1.2) {%s};' % (xb / 2, t[first])
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,1.2) {%s};' % ((xb + (xb2 if strip else R)) / 2, t[second])
    if strip:
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,1.2) {%s};' % ((xb2 + R) / 2, t[first])
    for x in xs1 + xs2 + xs3:
        b += r'\draw[line width=1.1pt] (%.3f,-1.0) -- (%.3f,1.0);' % (x, x)
    b += r'\draw[-%s,thick] (-1.1,0) -- (-0.2,0) node[midway,above,inner sep=3pt,font=\footnotesize,align=center] {%s};' % (AR, t['dir2'])
    if d1:
        i, j, lab = d1
        b += hdim(xs1[i], xs1[j], -1.55, lab, -1.0)
    if d2:
        i, j, lab = d2
        b += hdim(xs2[i], xs2[j], -1.55, lab, -1.0)
    if strip and strip[1]:
        b += hdim(xb, xb2, -1.55, strip[1], -1.2)
    return b + END


def oblique(L, th1, th2, lam1=0.85, first='deep', lab1=None, lab2=None, arrows=True):
    """俯視：直線水波斜射向交界（交界為直線 x=0）。th1、th2：波陣面與交界的夾角（度）。"""
    t = W[L]
    second = 'shallow' if first == 'deep' else 'deep'
    Wd, H = 3.3, 1.9
    s1, s2 = SIN(th1), SIN(th2)
    lam2 = lam1 * s2 / s1
    sp = lam1 / s1  # 交界上相鄰交點距離
    b = PIC
    sh = (0, Wd) if first == 'deep' else (-Wd, 0)
    b += r'\fill[gray!15] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (sh[0], -H, sh[1], H)
    for (xa, xb_, th) in ((-Wd, 0, th1), (0, Wd, th2)):
        u = (-SIN(th), COS(th))
        b += r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xa, -H + 0.15, xb_, H - 0.15)
        for k in range(-14, 15):
            y = k * sp
            b += r'\draw[line width=1.0pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-8 * u[0], y - 8 * u[1], 8 * u[0], y + 8 * u[1])
        b += r'\end{scope}'
    b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-Wd, -H, Wd, H)
    b += r'\draw[line width=1.4pt] (0,%.3f) -- (0,%.3f);' % (-H, H)
    b += r'\node[below,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (-H, t['bd'])
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (-Wd / 2, H, t[first])
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (Wd / 2, H, t[second])
    # 角度標示：取最接近 y = 0.4 的交點
    ya = round(0.4 / sp) * sp
    r = 0.6
    if lab1:
        b += r'\draw (0,%.3f) ++(90:%.2f) arc[start angle=90,end angle=%.2f,radius=%.2f];' % (ya, r, 90 + th1, r)
        b += r'\node[inner sep=1pt,font=\footnotesize] at ($(0,%.3f)+(%.2f:%.2f)$) {%s};' % (ya, 90 + th1 / 2, r + 0.3, lab1)
    if lab2:
        r2 = 0.6 if th2 >= 36 else 0.9
        b += r'\draw (0,%.3f) ++(270:%.2f) arc[start angle=270,end angle=%.2f,radius=%.2f];' % (ya, r2, 270 + th2, r2)
        b += r'\node[inner sep=1pt,font=\footnotesize] at ($(0,%.3f)+(%.2f:%.2f)$) {%s};' % (ya, 270 + th2 / 2, r2 + 0.33, lab2)
    if arrows:
        # 兩區各畫一支傳播方向箭咀（垂直於波陣面），放在下方遠離交界
        for cx, th in ((-1.95, th1), (1.95, th2)):
            dx, dy = 0.55 * COS(th), 0.55 * SIN(th)
            b += ray(cx - dx, -1.1 - dy, cx + dx, -1.1 + dy, 'very thick')
    return b + END


def stripfig(L, th1, lam1=0.7, ws=1.6, lab1=None):
    """俯視：深水區—淺水帶—深水區（交界為 x=0 及 x=ws），只畫第一個深水區的波陣面。"""
    t = W[L]
    st_ = '淺水帶' if L == 'zh' else 'shallow strip'
    Wd, H = 2.6, 1.9
    sp = lam1 / SIN(th1)
    b = PIC
    b += r'\fill[gray!15] (0,%.3f) rectangle (%.3f,%.3f);' % (-H, ws, H)
    u = (-SIN(th1), COS(th1))
    b += r'\begin{scope}\clip (%.3f,%.3f) rectangle (0,%.3f);' % (-Wd, -H + 0.15, H - 0.15)
    for k in range(-14, 15):
        y = k * sp
        b += r'\draw[line width=1.0pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-8 * u[0], y - 8 * u[1], 8 * u[0], y + 8 * u[1])
    b += r'\end{scope}'
    b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-Wd, -H, ws + Wd, H)
    b += r'\draw[line width=1.4pt] (0,%.3f) -- (0,%.3f);' % (-H, H)
    b += r'\draw[line width=1.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ws, -H, ws, H)
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (-Wd / 2, H, t['deep'])
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (ws / 2, H, st_)
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (ws + Wd / 2, H, t['deep'])
    ya = round(0.4 / sp) * sp
    r = 0.6
    if lab1:
        b += r'\draw (0,%.3f) ++(90:%.2f) arc[start angle=90,end angle=%.2f,radius=%.2f];' % (ya, r, 90 + th1, r)
        b += r'\node[inner sep=1pt,font=\footnotesize] at ($(0,%.3f)+(%.2f:%.2f)$) {%s};' % (ya, 90 + th1 / 2, r + 0.3, lab1)
    cx = -1.5
    dx, dy = 0.55 * COS(th1), 0.55 * SIN(th1)
    b += ray(cx - dx, -1.1 - dy, cx + dx, -1.1 + dy, 'very thick')
    return b + END


def gapfig(L, lam=0.8, n_in=4, n_out=5, w=0.7, mode='narrow', lam_out=None, dim_in=None, dim_out=None):
    """俯視：直線水波射向有缺口的障礙物。mode='narrow'（圓形衍射波）或 'wide'（中間直、兩邊彎）。"""
    t = W[L]
    lo = lam_out or lam
    xl = -(0.35 + (n_in - 1) * lam) - 0.6
    R = 0.45 + (n_out - 1) * lo + 0.6
    b = PIC
    b += r'\draw[line width=2.2pt] (0,-1.9) -- (0,%.3f) (0,%.3f) -- (0,1.9);' % (-w / 2, w / 2)
    b += r'\node[below,inner sep=2pt,font=\footnotesize] at (0,-1.9) {%s};' % t['barrier']
    for k in range(n_in):
        x = -(0.35 + k * lam)
        b += r'\draw[line width=1.0pt] (%.3f,-1.75) -- (%.3f,1.75);' % (x, x)
    b += r'\draw[-%s,thick] (%.3f,2.15) -- ++(1.0,0) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (AR, xl, t['dir'])
    b += r'\begin{scope}\clip (0.05,-1.9) rectangle (%.3f,1.9);' % R
    for k in range(n_out):
        r = 0.45 + k * lo
        if mode == 'narrow':
            b += r'\draw[line width=1.0pt] (0,0) ++(-75:%.3f) arc[start angle=-75,end angle=75,radius=%.3f];' % (r, r)
        else:
            b += r'\draw[line width=1.0pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (r, -w / 2, r, w / 2)
            b += r'\draw[line width=1.0pt] (%.3f,%.3f) arc[start angle=0,end angle=55,radius=%.3f];' % (r, w / 2, r)
            b += r'\draw[line width=1.0pt] (%.3f,%.3f) arc[start angle=0,end angle=-55,radius=%.3f];' % (r, -w / 2, r)
    b += r'\end{scope}'
    if dim_in:
        x1, x2 = -(0.35 + lam), -0.35
        b += hdim(x1, x2, -2.15, dim_in, -1.75)
    if dim_out:
        i, j, lab = dim_out
        x1, x2 = 0.45 + i * lo, 0.45 + j * lo
        b += r'\draw[%s-%s,thick] (%.3f,-0.0) -- (%.3f,0.0) node[midway,fill=white,inner sep=1pt,font=\footnotesize] {%s};' % (AR, AR, x1, x2, lab)
    return b + END


def sideview(L):
    t = W[L]
    b = PIC
    b += r'\fill[gray!10] (0,-1.1) rectangle (8,0);'
    b += r'\fill[pattern=north east lines] (4.2,-1.1) rectangle (8,-0.65); \draw (4.2,-1.1) rectangle (8,-0.65);'
    b += r'\draw[thick] (0,0.3) -- (0,-1.1) -- (8,-1.1) -- (8,0.3);'
    b += r'\draw (0,0) -- (8,0);'
    b += r'\draw[thick,fill=gray!60] (0.45,-0.12) rectangle (0.75,0.55); \node[above,inner sep=2pt,font=\footnotesize] at (0.6,0.55) {%s};' % t['dipper']
    b += r'\node[font=\footnotesize] at (2.4,-0.5) {%s};' % t['deep']
    b += r'\node[font=\footnotesize] at (6.1,-0.33) {%s};' % t['shallow']
    b += r'\node[fill=white,inner sep=1pt,font=\footnotesize] at (6.1,-0.88) {%s};' % t['glass']
    b += r'\node[below,inner sep=3pt,font=\footnotesize] at (4,-1.1) {%s};' % t['tank']
    return b + END


def regions3(L, gs=(0.9, 0.5, 0.7), ns=(3, 5, 4)):
    """俯視：直線水波依次通過 P、Q、R 三區（垂直入射）。"""
    b = PIC
    x = 0.3
    bounds = [0.0]
    xsall = []
    for g, n in zip(gs, ns):
        xs = [x + g * 0.5 + i * g for i in range(n)]
        xsall += xs
        x = xs[-1] + g * 0.5
        bounds.append(x)
    R = bounds[-1] + 0.3
    bounds[-1] = R
    b += r'\draw (0,-1.2) rectangle (%.3f,1.2);' % R
    for xb in bounds[1:-1]:
        b += r'\draw[dashed] (%.3f,-1.2) -- (%.3f,1.2);' % (xb, xb)
    for xx in xsall:
        b += r'\draw[line width=1.1pt] (%.3f,-1.0) -- (%.3f,1.0);' % (xx, xx)
    for i, lab in enumerate('PQR'):
        b += r'\node[above,inner sep=2pt] at (%.3f,1.2) {%s};' % ((bounds[i] + bounds[i + 1]) / 2, lab)
    b += r'\draw[-%s,thick] (-1.1,0) -- (-0.2,0) node[midway,above,inner sep=3pt,font=\footnotesize,align=center] {%s};' % (AR, W[L]['dir2'])
    return b + END


def islands(L):
    t = W[L]
    b = PIC
    for k in range(5):
        x = 0.4 + k * 0.6
        b += r'\draw[line width=1.0pt] (%.3f,-2.2) -- (%.3f,2.2);' % (x, x)
    b += r'\draw[-%s,thick] (0.4,2.55) -- ++(1.1,0) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (AR, t['dir'])
    b += r'\fill[gray!50] (4.6,1.2) circle (0.25); \draw (4.6,1.2) circle (0.25);'
    b += r'\node[right,inner sep=4pt,font=\footnotesize] at (4.85,1.2) {%s};' % t['X']
    b += r'\fill[gray!50] (4.9,-1.2) ellipse (0.55 and 0.95); \draw (4.9,-1.2) ellipse (0.55 and 0.95);'
    b += r'\node[right,inner sep=4pt,font=\footnotesize] at (5.45,-1.2) {%s};' % t['Y']
    b += r'\node[below,inner sep=2pt,font=\footnotesize] at (3.5,-2.3) {%s};' % t['top']
    return b + END


def table(L, rows, hw=2.8, cw=1.45, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        hdt = hd[L] if isinstance(hd, dict) else hd
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hdt)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def tfig(rows, **k):
    return {'fig_zh': table('zh', rows, **k), 'fig_en': table('en', rows, **k)}


Q = []

# =====================================================================
# 波的折射 MC（33）
# =====================================================================
CUR = 'refr'

# R1 易：由圖中淺水區波長及頻率求波速
f, l1, l2 = 8.0, 3.0, 2.1
v2 = f * l2
Q.append(mc(1,
    r'下圖是水波槽的俯視圖。頻率為 8.0 Hz 的直線水波由深水區垂直射向淺水區，圖中標示了兩區相鄰波陣面的距離。水波在淺水區的波速是多少？',
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 8.0 Hz travel from the deep region into the shallow region at normal incidence. The separations of adjacent wavefronts in the two regions are marked. What is the speed of the waves in the shallow region?',
    sf(v2) + ' ' + CMS,
    [(sf(f * l1) + ' ' + CMS, '用了深水區的波長', 'the wavelength in the deep region was used'),
     (sf(l2 / f) + ' ' + CMS, '把波長除以頻率', 'the wavelength was divided by the frequency'),
     (sf(f / l2) + ' ' + CMS, '把頻率除以波長', 'the frequency was divided by the wavelength')],
    r'頻率不變；$v=f\lambda=(8.0)(2.1)=%s$ %s' % (sf(v2), CMS),
    r'The frequency is unchanged; $v=f\lambda=(8.0)(2.1)=%s$ %s' % (sf(v2), CMS),
    **figs(normal, 1.05, 0.74, 4, 5, d1=(0, 1, '3.0 cm'), d2=(1, 2, '2.1 cm'))))

# R2 易：頻率不變的原因
Q.append(mc(1,
    r'直線水波由深水區進入淺水區時，波的頻率保持不變。下列哪一項是最適當的解釋？',
    r'When straight water waves travel from a deep region into a shallow region, the frequency of the waves remains unchanged. Which of the following is the best explanation?',
    ('波的頻率只由波源（起波器）決定', 'The frequency is determined only by the source (the dipper)'),
    [(('水深不會影響波長', 'The water depth does not affect the wavelength'), '錯：淺水區波長較短', 'wrong: the wavelength is shorter in the shallow region'),
     (('水波在兩區的波速相同', 'The wave speeds in the two regions are the same'), '錯：淺水區波速較慢', 'wrong: the speed is lower in shallow water'),
     (('波的能量在交界保持不變', 'The energy of the waves is unchanged at the boundary'), '能量與頻率不變沒有直接關係', 'energy is not the reason the frequency stays the same')],
    r'每秒到達交界的波峰數目等於每秒離開交界的波峰數目，即等於起波器每秒產生的波峰數目，所以頻率只由波源決定',
    r'The number of crests reaching the boundary per second equals the number leaving it per second, which equals the number produced by the dipper per second. So the frequency is fixed by the source'))

# R3 易：由波速求淺水區波長
v1, v2, l1 = 27.0, 18.0, 1.8
l2 = l1 * v2 / v1
Q.append(mc(1,
    r'水波在深水區的波速為 27 %s，波長為 1.8 cm。水波進入淺水區後，波速變為 18 %s。水波在淺水區的波長是多少？' % (CMS, CMS),
    r'Water waves have a speed of 27 %s and a wavelength of 1.8 cm in a deep region. After entering a shallow region, the speed becomes 18 %s. What is the wavelength in the shallow region?' % (CMS, CMS),
    sf(l2) + ' cm',
    [(sf(l1 * v1 / v2) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(l1) + ' cm', '誤以為波長不變', 'wavelength wrongly assumed unchanged'),
     (sf(l1 * (v2 / v1) ** 2) + ' cm', '比例用了兩次', 'ratio applied twice')],
    r'頻率不變，$\lambda\propto v$：$\lambda_2=1.8\times\dfrac{18}{27}=%s$ cm' % sf(l2),
    r'The frequency is unchanged, so $\lambda\propto v$: $\lambda_2=1.8\times\dfrac{18}{27}=%s$ cm' % sf(l2)))

# R4 中：由圖中 5 條波峰的距離求淺水區波速
v1, s1, s2 = 21.0, 6.0, 4.4
l1, l2 = s1 / 4, s2 / 4
v2 = v1 * l2 / l1
Q.append(mc(2,
    r'下圖是水波槽的俯視圖，直線水波由深水區垂直射向淺水區。圖中標示了深水區及淺水區中第 1 條至第 5 條波峰的距離。若水波在深水區的波速為 21 %s，水波在淺水區的波速是多少？' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves travel from the deep region into the shallow region at normal incidence. The distances from the 1st to the 5th crest in each region are marked. If the wave speed in the deep region is 21 %s, what is the wave speed in the shallow region?' % CMS,
    sf(v2) + ' ' + CMS,
    [(sf(v1 * l1 / l2) + ' ' + CMS, '比例倒轉', 'ratio inverted'),
     (sf(v1) + ' ' + CMS, '誤以為波速不變', 'speed wrongly assumed unchanged'),
     (sf(v1 * (l2 / l1) ** 2) + ' ' + CMS, '比例用了兩次', 'ratio applied twice')],
    r'5 條波峰有 4 個波長：$\lambda_1=\dfrac{6.0}{4}=1.5$ cm，$\lambda_2=\dfrac{4.4}{4}=1.1$ cm。頻率不變，$v_2=21\times\dfrac{1.1}{1.5}=%s$ %s' % (sf(v2), CMS),
    r'5 crests span 4 wavelengths: $\lambda_1=\dfrac{6.0}{4}=1.5$ cm, $\lambda_2=\dfrac{4.4}{4}=1.1$ cm. The frequency is unchanged, so $v_2=21\times\dfrac{1.1}{1.5}=%s$ %s' % (sf(v2), CMS),
    **figs(normal, 0.62, 0.46, 5, 6, d1=(0, 4, '6.0 cm'), d2=(1, 5, '4.4 cm'))))
assert sf(v2) == '15.4'

# R5 中：波峰穿過淺水區所需時間
w, l2, f = 8.4, 1.4, 12.0
v2 = f * l2
tt = w / v2
Q.append(mc(2,
    r'水波槽中有一條闊 8.4 cm 的淺水帶。頻率為 12 Hz 的直線水波垂直射入淺水帶，在淺水帶中的波長為 1.4 cm。一個波峰穿過淺水帶需時多少？',
    r'A ripple tank has a shallow strip 8.4 cm wide. Straight water waves of frequency 12 Hz enter the strip at normal incidence and their wavelength in the strip is 1.4 cm. How long does a crest take to cross the strip?',
    sf(tt, 2) + ' s',
    [(sf(w / l2, 2) + ' s', '把波長當作波速', 'the wavelength was taken as the speed'),
     (sf(w / f, 2) + ' s', '把頻率當作波速', 'the frequency was taken as the speed'),
     (sf(v2 / w, 2) + ' s', '把距離與波速的比倒轉', 'the ratio of distance to speed was inverted')],
    r'$v=f\lambda=(12)(1.4)=%s$ %s；$t=\dfrac{8.4}{%s}=%s$ s' % (sf(v2), CMS, sf(v2), sf(tt, 2)),
    r'$v=f\lambda=(12)(1.4)=%s$ %s; $t=\dfrac{8.4}{%s}=%s$ s' % (sf(v2), CMS, sf(v2), sf(tt, 2))))

# R6 易：垂直由淺入深
Q.append(mc(1,
    r'直線水波的波陣面與交界平行，由淺水區進入深水區。下列哪一項正確描述水波進入深水區後的情況？',
    r'Straight water waves, with wavefronts parallel to the boundary, travel from a shallow region into a deep region. Which of the following correctly describes the waves in the deep region?',
    ('波長增大，傳播方向不變', 'The wavelength increases and the direction of travel is unchanged'),
    [(('波長增大，傳播方向偏離法線', 'The wavelength increases and the direction of travel bends away from the normal'), '垂直入射時方向不變', 'there is no bending at normal incidence'),
     (('波長減小，傳播方向不變', 'The wavelength decreases and the direction of travel is unchanged'), '深水區波速較快，波長較長', 'the speed and hence the wavelength are larger in deep water'),
     (('頻率增大，波長不變', 'The frequency increases and the wavelength is unchanged'), '頻率由波源決定，不會改變', 'the frequency is set by the source and does not change')],
    r'深水區波速較大，頻率不變，所以波長增大；波陣面與交界平行（入射角為零），整條波陣面同時改變速率，所以方向不變',
    r'The speed is larger in deep water and the frequency is unchanged, so the wavelength increases. The wavefronts are parallel to the boundary (zero angle of incidence), so the whole wavefront changes speed at the same time and the direction is unchanged'))

# R7 中：斜射，求淺水區波陣面與交界的夾角（圖）
th1, v1, v2 = 40.0, 20.0, 13.0
th2 = ASIN(v2 / v1 * SIN(th1))
Q.append(mc(2,
    r'下圖是水波槽的俯視圖。直線水波由深水區斜射向淺水區，深水區的波陣面與交界成 40%s。水波在深水區及淺水區的波速分別為 20 %s 及 13 %s。淺水區的波陣面與交界所成的角 $\theta$ 是多少？' % (DEG, CMS, CMS),
    r'The figure shows the top view of a ripple tank. Straight water waves travel obliquely from the deep region into the shallow region. The wavefronts in the deep region make 40%s with the boundary. The wave speeds in the deep and shallow regions are 20 %s and 13 %s respectively. What is the angle $\theta$ between the wavefronts in the shallow region and the boundary?' % (DEG, CMS, CMS),
    sf(th2) + DEG,
    [(sf(40 * 0.65) + DEG, '把角度直接乘以波速比', 'the angle itself was multiplied by the speed ratio'),
     (sf(ASIN(SIN(th1) * v1 / v2)) + DEG, '波速比倒轉', 'speed ratio inverted'),
     (sf(90 - th2) + DEG, '求出的是波陣面與法線的夾角', 'this is the angle between the wavefront and the normal')],
    r'波陣面與交界的夾角等於傳播方向與法線的夾角。$\dfrac{\sin40^\circ}{\sin\theta}=\dfrac{20}{13}$，$\sin\theta=0.65\sin40^\circ$，$\theta=%s^\circ$' % sf(th2),
    r'The angle between the wavefront and the boundary equals the angle between the direction of travel and the normal. $\dfrac{\sin40^\circ}{\sin\theta}=\dfrac{20}{13}$, $\sin\theta=0.65\sin40^\circ$, $\theta=%s^\circ$' % sf(th2),
    **figs(oblique, th1, th2, 0.85, lab1=r'40$^\circ$', lab2=r'$\theta$')))
assert sf(th2) == '24.7'

# R8 中：由角度求淺水區波長
a1, a2, l1 = 65.0, 40.0, 2.0
l2 = l1 * SIN(a2) / SIN(a1)
Q.append(mc(2,
    r'直線水波由深水區斜射入淺水區。深水區的波陣面與交界成 65%s，淺水區的波陣面與交界成 40%s。深水區的波長為 2.0 cm。淺水區的波長是多少？' % (DEG, DEG),
    r'Straight water waves travel obliquely from a deep region into a shallow region. The wavefronts make 65%s with the boundary in the deep region and 40%s in the shallow region. The wavelength in the deep region is 2.0 cm. What is the wavelength in the shallow region?' % (DEG, DEG),
    sf(l2) + ' cm',
    [(sf(l1 * SIN(a1) / SIN(a2)) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(l1 * a2 / a1) + ' cm', '用角度本身代替正弦', 'the angles were used instead of their sines'),
     (sf(l1 * TAN(a2) / TAN(a1)) + ' cm', '用了正切', 'tangents were used')],
    r'$\dfrac{\lambda_1}{\lambda_2}=\dfrac{\sin65^\circ}{\sin40^\circ}$，$\lambda_2=2.0\times\dfrac{\sin40^\circ}{\sin65^\circ}=%s$ cm' % sf(l2),
    r'$\dfrac{\lambda_1}{\lambda_2}=\dfrac{\sin65^\circ}{\sin40^\circ}$, $\lambda_2=2.0\times\dfrac{\sin40^\circ}{\sin65^\circ}=%s$ cm' % sf(l2)))

# R9 易：波陣面與交界的夾角
Q.append(mc(1,
    r'直線水波斜射向深水區與淺水區的交界。深水區的波陣面與交界所成的角，等於下列哪一個角？',
    r'Straight water waves strike the boundary between a deep region and a shallow region obliquely. The angle between the wavefronts in the deep region and the boundary is equal to which of the following angles?',
    ('傳播方向與交界法線的夾角', 'the angle between the direction of travel and the normal to the boundary'),
    [(('傳播方向與交界的夾角', 'the angle between the direction of travel and the boundary'), '這是它的餘角', 'this is its complement'),
     (('波陣面與交界法線的夾角', 'the angle between the wavefront and the normal to the boundary'), '這也是它的餘角', 'this is also its complement'),
     (('傳播方向與波陣面的夾角', 'the angle between the direction of travel and the wavefront'), '這個角永遠是 90$^\\circ$', 'this angle is always 90$^\\circ$')],
    r'傳播方向垂直於波陣面，交界法線垂直於交界；把兩條線同時轉 90%s，夾角不變，所以波陣面與交界的夾角等於傳播方向與法線的夾角（即入射角）' % DEG,
    r'The direction of travel is perpendicular to the wavefronts and the normal is perpendicular to the boundary. Rotating both lines by 90%s keeps the angle, so the angle between wavefront and boundary equals the angle between the direction of travel and the normal (the angle of incidence)' % DEG))

# R10 易：斜射由深入淺
Q.append(mc(1,
    r'直線水波以斜角由深水區進入淺水區。下列哪一項正確？',
    r'Straight water waves travel obliquely from a deep region into a shallow region. Which of the following is correct?',
    ('傳播方向偏向法線，波長變短', 'The direction of travel bends towards the normal and the wavelength becomes shorter'),
    [(('傳播方向偏離法線，波長變短', 'The direction of travel bends away from the normal and the wavelength becomes shorter'), '波速減小時偏向法線', 'waves bend towards the normal when they slow down'),
     (('傳播方向偏向法線，波長變長', 'The direction of travel bends towards the normal and the wavelength becomes longer'), '淺水區波速較小，波長較短', 'the speed and wavelength are smaller in shallow water'),
     (('傳播方向不變，波長變短', 'The direction of travel is unchanged and the wavelength becomes shorter'), '斜射時方向會改變', 'the direction changes at oblique incidence')],
    r'淺水區波速較小，頻率不變，所以波長變短；斜射時波陣面先到達交界的一端先減速，令波陣面轉向，傳播方向偏向法線',
    r'The speed is smaller in shallow water and the frequency is unchanged, so the wavelength is shorter. At oblique incidence the part of the wavefront reaching the boundary first slows down first, so the wavefront turns and the direction bends towards the normal'))

# R11 中：數據表（水深與波速）求波長
rows = [({'zh': '水深 / mm', 'en': 'depth / mm'}, ['2.0', '4.0', '6.0', '8.0']),
        ({'zh': r'波速 / %s' % CMS, 'en': r'speed / %s' % CMS}, ['14', '20', '24', '28'])]
l4 = 2.5
l8 = l4 * 28 / 20
Q.append(mc(2,
    r'下表顯示水波槽中水波的波速與水深的關係。水波在水深 4.0 mm 的區域中波長為 2.5 cm，然後進入水深 8.0 mm 的區域。水波在 8.0 mm 水深區域中的波長是多少？',
    r'The table shows how the speed of water waves in a ripple tank depends on the depth of water. The waves have a wavelength of 2.5 cm in a region of depth 4.0 mm and then enter a region of depth 8.0 mm. What is the wavelength in the 8.0 mm region?',
    sf(l8, 2) + ' cm',
    [(sf(l4 * 20 / 28) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(l4 * 2, 2) + ' cm', '誤以為波長與水深成正比', 'wavelength wrongly taken as proportional to depth'),
     (sf(l4, 2) + ' cm', '誤以為波長不變', 'wavelength wrongly assumed unchanged')],
    r'頻率不變，$\lambda\propto v$：$\lambda=2.5\times\dfrac{28}{20}=%s$ cm' % sf(l8, 2),
    r'The frequency is unchanged, so $\lambda\propto v$: $\lambda=2.5\times\dfrac{28}{20}=%s$ cm' % sf(l8, 2),
    **tfig(rows)))

# R12 中：屏幕影像放大
span, n, mag, f = 12.0, 6, 1.6, 9.0
lam = span / (n - 1) / mag
v = f * lam
Q.append(mc(2,
    r'在水波槽實驗中，燈把淺水區水波的影像投射到槽下的屏幕上，影像是實際大小的 1.6 倍。屏幕上 6 條相鄰亮線（波峰的影像）中第 1 條與第 6 條相距 12.0 cm。起波器的頻率為 9.0 Hz。水波在淺水區的波速是多少？',
    r'In a ripple tank experiment, a lamp projects an image of the waves in the shallow region onto a screen below the tank. The image is 1.6 times the actual size. On the screen, the 1st and the 6th of 6 adjacent bright lines (images of crests) are 12.0 cm apart. The frequency of the dipper is 9.0 Hz. What is the wave speed in the shallow region?',
    sf(v) + ' ' + CMS,
    [(sf(f * span / (n - 1)) + ' ' + CMS, '沒有除以放大倍數', 'not divided by the magnification'),
     (sf(f * span / n / mag) + ' ' + CMS, '把 6 條亮線當作 6 個波長', '6 lines taken as 6 wavelengths'),
     (sf(f * span / n) + ' ' + CMS, '除以 6 而且沒有除以放大倍數', 'divided by 6 and not by the magnification')],
    r'6 條亮線有 5 個波長：屏幕上 $\dfrac{12.0}{5}=2.4$ cm，實際 $\lambda=\dfrac{2.4}{1.6}=1.5$ cm；$v=f\lambda=(9.0)(1.5)=%s$ %s' % (sf(v), CMS),
    r'6 lines span 5 wavelengths: $\dfrac{12.0}{5}=2.4$ cm on the screen, actual $\lambda=\dfrac{2.4}{1.6}=1.5$ cm; $v=f\lambda=(9.0)(1.5)=%s$ %s' % (sf(v), CMS)))

# R13 中：判斷題（斜射由深入淺）
Q.append(mc(2,
    r'直線水波以斜角由深水區進入淺水區。下列哪些描述正確？\\(1) 波長減小。\\(2) 波陣面與交界的夾角減小。\\(3) 波速減小。',
    r'Straight water waves travel obliquely from a deep region into a shallow region. Which of the following statements are correct?\\(1) The wavelength decreases.\\(2) The angle between the wavefronts and the boundary decreases.\\(3) The wave speed decreases.',
    st('123'), [st('12'), st('13'), st('23')],
    r'(3) 淺水區波速較小；(1) 頻率不變，$\lambda=\dfrac{v}{f}$ 減小；(2) 傳播方向偏向法線，折射角較小，而波陣面與交界的夾角等於該角，所以亦減小',
    r'(3) The speed is smaller in shallow water; (1) the frequency is unchanged so $\lambda=\dfrac{v}{f}$ decreases; (2) the direction bends towards the normal, so the angle of refraction is smaller, and the angle between wavefront and boundary equals this angle'))

# R14 中：三個區域
lX, vX, vY, vZ = 2.5, 20.0, 12.0, 24.0
lZ = lX * vZ / vX
Q.append(mc(2,
    r'直線水波依次通過水深不同的 X、Y、Z 三個區域，波速分別為 20 %s、12 %s 及 24 %s。水波在 X 區的波長為 2.5 cm。水波在 Z 區的波長是多少？' % (CMS, CMS, CMS),
    r'Straight water waves pass successively through regions X, Y and Z of different depths, where the wave speeds are 20 %s, 12 %s and 24 %s respectively. The wavelength in region X is 2.5 cm. What is the wavelength in region Z?' % (CMS, CMS, CMS),
    sf(lZ, 2) + ' cm',
    [(sf(lX * vY / vX, 2) + ' cm', '求出的是 Y 區的波長', 'this is the wavelength in region Y'),
     (sf(lX * vX / vZ) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(lX * vZ / vY, 2) + ' cm', '把 X 區的波長配上 Y 區的波速', 'the wavelength of X was paired with the speed of Y')],
    r'三區頻率相同：$f=\dfrac{20}{2.5}=8.0$ Hz，$\lambda_Z=\dfrac{24}{8.0}=%s$ cm' % sf(lZ, 2),
    r'The frequency is the same in all regions: $f=\dfrac{20}{2.5}=8.0$ Hz, $\lambda_Z=\dfrac{24}{8.0}=%s$ cm' % sf(lZ, 2)))

# R15 易：海浪近岸
Q.append(mc(1,
    r'海浪以斜角向一個平直沙灘推進，沙灘外的海床愈近岸愈淺。海浪由較深的海面推進至岸邊的過程中，下列哪一項正確？',
    r'Sea waves approach a straight beach at an angle. The sea bed becomes shallower towards the shore. As the waves travel from deeper water to the shore, which of the following is correct?',
    ('波長逐漸減小，傳播方向逐漸轉至接近垂直於海岸', 'The wavelength decreases gradually and the direction of travel turns gradually until it is nearly perpendicular to the shore'),
    [(('波長逐漸減小，傳播方向逐漸轉至接近平行於海岸', 'The wavelength decreases gradually and the direction of travel turns gradually until it is nearly parallel to the shore'), '波速減小時傳播方向偏向法線，即轉向垂直於海岸的方向', 'as the speed decreases the waves bend towards the normal, i.e. towards the direction perpendicular to the shore'),
     (('頻率逐漸減小，波長不變', 'The frequency decreases gradually and the wavelength is unchanged'), '頻率由波源決定，不會改變；波速減小，所以波長減小', 'the frequency is set by the source and does not change; the speed decreases, so the wavelength decreases'),
     (('波速逐漸增大，波長逐漸增大', 'The wave speed and the wavelength increase gradually'), '近岸的水較淺，波速及波長都較小', 'the water near the shore is shallower, so the speed and the wavelength are smaller')],
    r'水深逐漸減少，波速逐漸減小；頻率不變，所以波長逐漸減小。波陣面較近岸的部分先減速，傳播方向不斷偏向法線，最後差不多垂直於海岸（波陣面差不多與海岸平行）',
    r'The depth decreases gradually, so the speed decreases gradually; the frequency is unchanged, so the wavelength decreases. The part of each wavefront nearer the shore slows first, so the direction of travel keeps bending towards the normal until it is nearly perpendicular to the shore (the wavefronts become nearly parallel to the shore)'))

# R16 易：海浪的波長
T_, lam_d, v_s = 9.0, 135.0, 5.0
l_s = v_s * T_
Q.append(mc(1,
    r'海浪的週期為 9.0 s，在深海的波長為 135 m。海浪到達淺水區後波速減至 5.0 %s。海浪在淺水區的波長是多少？' % MS,
    r'Sea waves have a period of 9.0 s and a wavelength of 135 m in deep sea. In a shallow region the wave speed falls to 5.0 %s. What is the wavelength in the shallow region?' % MS,
    sf(l_s) + ' m',
    [(sf(v_s / T_) + ' m', '用了 $\\lambda=\\dfrac{v}{T}$', '$\\lambda=\\dfrac{v}{T}$ was used'),
     (sf(lam_d / T_) + ' m', '把深海波長除以週期', 'the deep-sea wavelength was divided by the period'),
     (sf(lam_d / v_s) + ' m', '把深海波長除以波速', 'the deep-sea wavelength was divided by the speed')],
    r'週期不變；$\lambda=vT=(5.0)(9.0)=%s$ m' % sf(l_s),
    r'The period is unchanged; $\lambda=vT=(5.0)(9.0)=%s$ m' % sf(l_s)))

# R17 中：淺水帶內的波長數目
l1, ratio, w = 2.5, 0.6, 7.5
l2 = l1 * ratio
nw = w / l2
Q.append(mc(2,
    r'直線水波在深水區的波長為 2.5 cm，垂直射入一條闊 7.5 cm 的淺水帶，在淺水帶中的波速是深水區的 0.60 倍。淺水帶中共有多少個完整的波長？',
    r'Straight water waves of wavelength 2.5 cm in deep water enter a shallow strip 7.5 cm wide at normal incidence. The wave speed in the strip is 0.60 times that in deep water. How many complete wavelengths are there in the strip?',
    '%d' % round(nw),
    [('3', '用了深水區的波長', 'the deep-water wavelength was used'),
     ('6', '把波峰數目當作波長數目', 'the number of crests was taken as the number of wavelengths'),
     ('12.5', '把 0.60 cm 當作淺水區的波長', '0.60 cm was taken as the wavelength in the strip')],
    r'$\lambda_2=2.5\times0.60=1.5$ cm；$\dfrac{7.5}{1.5}=%d$' % round(nw),
    r'$\lambda_2=2.5\times0.60=1.5$ cm; $\dfrac{7.5}{1.5}=%d$' % round(nw)))
assert near(nw, 5)

# R18 難：偏向角
v1, v2, th1 = 24.0, 16.0, 30.0
th2 = ASIN(v2 / v1 * SIN(th1))
dev = th1 - th2
Q.append(mc(3,
    r'直線水波由深水區斜射入淺水區，深水區的波陣面與交界成 30%s。水波在深水區及淺水區的波速分別為 24 %s 及 16 %s。水波的傳播方向改變了多少度？' % (DEG, CMS, CMS),
    r'Straight water waves travel obliquely from a deep region into a shallow region. The wavefronts in the deep region make 30%s with the boundary. The wave speeds in the deep and shallow regions are 24 %s and 16 %s respectively. By how many degrees does the direction of travel change?' % (DEG, CMS, CMS),
    sf(dev) + DEG,
    [(sf(th2) + DEG, '求出的是折射角，不是方向改變', 'this is the angle of refraction, not the change in direction'),
     (sf(th1 - th1 * v2 / v1) + DEG, '把角度直接乘以波速比', 'the angle itself was multiplied by the speed ratio'),
     (sf(ASIN(v1 / v2 * SIN(th1)) - th1) + DEG, '波速比倒轉', 'speed ratio inverted')],
    r'入射角 $=30^\circ$。$\sin\theta_2=\dfrac{16}{24}\sin30^\circ$，$\theta_2=%s^\circ$；方向改變 $30^\circ-%s^\circ=%s^\circ$' % (sf(th2), sf(th2), sf(dev)),
    r'Angle of incidence $=30^\circ$. $\sin\theta_2=\dfrac{16}{24}\sin30^\circ$, $\theta_2=%s^\circ$; change in direction $=30^\circ-%s^\circ=%s^\circ$' % (sf(th2), sf(th2), sf(dev))))

# R19 易：由距離和時間求波長
d_, t_, f = 7.2, 0.60, 15.0
v = d_ / t_
lam = v / f
Q.append(mc(1,
    r'在淺水區中，一個波峰在 0.60 s 內前進了 7.2 cm。起波器的頻率為 15 Hz。水波在淺水區的波長是多少？',
    r'In a shallow region, a crest travels 7.2 cm in 0.60 s. The frequency of the dipper is 15 Hz. What is the wavelength in the shallow region?',
    sf(lam) + ' cm',
    [(sf(f / v) + ' cm', '用了 $\\dfrac{f}{v}$', '$\\dfrac{f}{v}$ was used'),
     (sf(d_ / f) + ' cm', '把距離除以頻率', 'the distance was divided by the frequency'),
     (sf(v * f) + ' cm', '把波速乘以頻率', 'the speed was multiplied by the frequency')],
    r'$v=\dfrac{7.2}{0.60}=12$ %s；$\lambda=\dfrac{v}{f}=\dfrac{12}{15}=%s$ cm' % (CMS, sf(lam)),
    r'$v=\dfrac{7.2}{0.60}=12$ %s; $\lambda=\dfrac{v}{f}=\dfrac{12}{15}=%s$ cm' % (CMS, sf(lam))))

# R20 難：交界上相鄰交點的距離
l1, th1, l2 = 2.0, 50.0, 1.4
sp = l1 / SIN(th1)
th2 = ASIN(l2 / sp)
Q.append(mc(3,
    r'直線水波由深水區斜射入淺水區。深水區的波長為 2.0 cm，波陣面與交界成 50%s；淺水區的波長為 1.4 cm。在淺水區中，相鄰兩條波陣面與交界的交點相距多遠？' % DEG,
    r'Straight water waves travel obliquely from a deep region into a shallow region. In the deep region the wavelength is 2.0 cm and the wavefronts make 50%s with the boundary; in the shallow region the wavelength is 1.4 cm. In the shallow region, how far apart are the points where two adjacent wavefronts meet the boundary?' % DEG,
    sf(sp) + ' cm',
    [(sf(l2) + ' cm', '把波長當作交點距離', 'the wavelength was taken as the separation along the boundary'),
     (sf(l2 * SIN(th1)) + ' cm', '用了 $\\lambda\\sin\\theta$', '$\\lambda\\sin\\theta$ was used'),
     (sf(l2 / SIN(th1)) + ' cm', '把淺水區波長配上深水區的角度', 'the shallow-water wavelength was paired with the deep-water angle')],
    r'每條深水區波陣面在交界上連接一條淺水區波陣面，所以兩區在交界上的交點距離相同：$\dfrac{\lambda_1}{\sin50^\circ}=\dfrac{2.0}{\sin50^\circ}=%s$ cm（亦等於 $\dfrac{1.4}{\sin\theta_2}$，$\theta_2=%s^\circ$）' % (sf(sp), sf(th2)),
    r'Each deep-water wavefront joins a shallow-water wavefront at the boundary, so the separation of the meeting points is the same on both sides: $\dfrac{\lambda_1}{\sin50^\circ}=\dfrac{2.0}{\sin50^\circ}=%s$ cm (also $\dfrac{1.4}{\sin\theta_2}$ with $\theta_2=%s^\circ$)' % (sf(sp), sf(th2))))

# R21 中：改變頻率
l_a, fa, fb = 1.2, 10.0, 15.0
l_b = l_a * fa / fb
Q.append(mc(2,
    r'起波器的頻率為 10 Hz 時，水波在淺水區的波長為 1.2 cm。若把起波器的頻率調至 15 Hz，水深不變，水波在淺水區的波長變為多少？',
    r'When the dipper frequency is 10 Hz, the wavelength of the water waves in the shallow region is 1.2 cm. If the dipper frequency is changed to 15 Hz with the depth unchanged, what will the wavelength in the shallow region be?',
    sf(l_b, 2) + ' cm',
    [(sf(l_a * fb / fa, 2) + ' cm', '誤以為波長與頻率成正比', 'wavelength wrongly taken as proportional to frequency'),
     (sf(l_a, 2) + ' cm', '誤以為波長只由水深決定', 'wavelength wrongly taken to depend on depth only'),
     (sf(l_a * (fa / fb) ** 2) + ' cm', '比例用了兩次', 'ratio applied twice')],
    r'水深不變，波速不變；$\lambda\propto\dfrac{1}{f}$：$\lambda=1.2\times\dfrac{10}{15}=%s$ cm' % sf(l_b, 2),
    r'The depth and hence the speed are unchanged; $\lambda\propto\dfrac{1}{f}$: $\lambda=1.2\times\dfrac{10}{15}=%s$ cm' % sf(l_b, 2)))

# R22 中：由圖中角度求淺水區波速
a1, a2, v1 = 50.0, 32.0, 25.0
v2 = v1 * SIN(a2) / SIN(a1)
Q.append(mc(2,
    r'下圖是水波槽的俯視圖。直線水波由深水區斜射入淺水區，圖中標示了兩區的波陣面與交界所成的角。水波在深水區的波速為 25 %s。水波在淺水區的波速是多少？' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves travel obliquely from the deep region into the shallow region. The angles between the wavefronts and the boundary in the two regions are marked. The wave speed in the deep region is 25 %s. What is the wave speed in the shallow region?' % CMS,
    sf(v2) + ' ' + CMS,
    [(sf(v1 * SIN(a1) / SIN(a2)) + ' ' + CMS, '比例倒轉', 'ratio inverted'),
     (sf(v1 * a2 / a1) + ' ' + CMS, '用角度本身代替正弦', 'the angles were used instead of their sines'),
     (sf(v1 * COS(a1) / COS(a2)) + ' ' + CMS, '用了餘弦', 'cosines were used')],
    r'$\dfrac{v_1}{v_2}=\dfrac{\sin50^\circ}{\sin32^\circ}$，$v_2=25\times\dfrac{\sin32^\circ}{\sin50^\circ}=%s$ %s' % (sf(v2), CMS),
    r'$\dfrac{v_1}{v_2}=\dfrac{\sin50^\circ}{\sin32^\circ}$, $v_2=25\times\dfrac{\sin32^\circ}{\sin50^\circ}=%s$ %s' % (sf(v2), CMS),
    **figs(oblique, a1, a2, 0.85, lab1=r'50$^\circ$', lab2=r'32$^\circ$')))

# R23 中：增大偏向的方法
Q.append(mc(2,
    r'直線水波以斜角由深水區進入淺水區，傳播方向發生改變。下列哪些改變會令傳播方向的改變增大？（入射角保持小於 90%s）\\(1) 令淺水區的水更淺\\(2) 提高起波器的頻率（假設波速只由水深決定）\\(3) 增大入射角' % DEG,
    r'Straight water waves travel obliquely from a deep region into a shallow region and change direction. Which of the following changes would increase the change in direction? (The angle of incidence stays below 90%s.)\\(1) making the shallow region shallower\\(2) increasing the frequency of the dipper (assume the speed depends only on depth)\\(3) increasing the angle of incidence' % DEG,
    st('13'), [st('1'), st('3'), st('123')],
    r'(1) 波速比 $\dfrac{v_2}{v_1}$ 減小，折射角更小，方向改變更大；(2) 兩區波速不變，波速比不變，所以方向改變不變；(3) 例如 $\dfrac{v_2}{v_1}=0.5$：入射角 30%s 時改變 %s%s，60%s 時改變 %s%s' % (
        DEG, sf(30 - ASIN(0.5 * SIN(30))), DEG, DEG, sf(60 - ASIN(0.5 * SIN(60))), DEG),
    r'(1) The speed ratio $\dfrac{v_2}{v_1}$ decreases, giving a smaller angle of refraction and a larger change; (2) the speeds and their ratio are unchanged, so the change is the same; (3) e.g. with $\dfrac{v_2}{v_1}=0.5$: incidence 30%s gives a change of %s%s, 60%s gives %s%s' % (
        DEG, sf(30 - ASIN(0.5 * SIN(30))), DEG, DEG, sf(60 - ASIN(0.5 * SIN(60))), DEG)))

# R24 易：三區中哪區最淺
Q.append(mc(1,
    r'下圖是水波槽的俯視圖。直線水波依次通過水深不同的 P、Q、R 三個區域。哪一個區域的水最淺？',
    r'The figure shows the top view of a ripple tank. Straight water waves pass successively through regions P, Q and R of different depths. In which region is the water shallowest?',
    'Q',
    [('P', '波長最長，水最深', 'longest wavelength, so deepest'),
     ('R', '波長居中', 'the wavelength is in between'),
     (('三個區域的水深相同', 'The depths of the three regions are the same'), '波長不同，所以水深不同', 'the wavelengths differ, so the depths differ')],
    r'頻率不變，波長愈短波速愈小，水愈淺；Q 區波陣面最密，所以最淺',
    r'The frequency is unchanged, so a shorter wavelength means a lower speed and shallower water. The wavefronts are closest in Q, so Q is shallowest',
    **figs(regions3)))

# R25 易：同一時間內前進的距離
dd, ds, ld = 10.0, 7.0, 2.0
ls = ld * ds / dd
Q.append(mc(1,
    r'在同一段時間內，深水區的一個波峰前進了 10.0 cm，淺水區的一個波峰前進了 7.0 cm。深水區的波長為 2.0 cm。淺水區的波長是多少？',
    r'In the same time interval, a crest in the deep region travels 10.0 cm while a crest in the shallow region travels 7.0 cm. The wavelength in the deep region is 2.0 cm. What is the wavelength in the shallow region?',
    sf(ls) + ' cm',
    [(sf(ld * dd / ds) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(ld) + ' cm', '誤以為波長不變', 'wavelength wrongly assumed unchanged'),
     (sf(ld * (ds / dd) ** 2) + ' cm', '比例用了兩次', 'ratio applied twice')],
    r'同一時間內的距離比等於波速比；$\lambda\propto v$：$\lambda=2.0\times\dfrac{7.0}{10.0}=%s$ cm' % sf(ls),
    r'Distances in the same time are in the ratio of the speeds; $\lambda\propto v$: $\lambda=2.0\times\dfrac{7.0}{10.0}=%s$ cm' % sf(ls)))

# R26 難：已知兩區波長求角度
f, l1, th1, l2 = 5.0, 4.0, 45.0, 2.4
th2 = ASIN(l2 / l1 * SIN(th1))
Q.append(mc(3,
    r'頻率為 5.0 Hz 的直線水波在深水區的波長為 4.0 cm，波陣面與交界成 45%s。水波進入淺水區後波長變為 2.4 cm。淺水區的波陣面與交界成多少度？' % DEG,
    r'Straight water waves of frequency 5.0 Hz have a wavelength of 4.0 cm in a deep region, with wavefronts making 45%s with the boundary. In the shallow region the wavelength becomes 2.4 cm. What angle do the wavefronts in the shallow region make with the boundary?' % DEG,
    sf(th2) + DEG,
    [(sf(45 * l2 / l1) + DEG, '把角度直接乘以波長比', 'the angle itself was multiplied by the wavelength ratio'),
     (sf(90 - th2) + DEG, '求出的是波陣面與法線的夾角', 'this is the angle between the wavefront and the normal'),
     (sf(ASIN(l2 / l1)) + DEG, '漏了 $\\sin45^\\circ$', '$\\sin45^\\circ$ was omitted')],
    r'$\dfrac{\sin45^\circ}{\sin\theta_2}=\dfrac{\lambda_1}{\lambda_2}=\dfrac{4.0}{2.4}$，$\sin\theta_2=0.60\sin45^\circ$，$\theta_2=%s^\circ$（頻率在此不需要用）' % sf(th2),
    r'$\dfrac{\sin45^\circ}{\sin\theta_2}=\dfrac{\lambda_1}{\lambda_2}=\dfrac{4.0}{2.4}$, $\sin\theta_2=0.60\sin45^\circ$, $\theta_2=%s^\circ$ (the frequency is not needed)' % sf(th2)))

# R27 難：波速與水深的平方根成正比
h1, h2, l1 = 8.0, 2.0, 3.0
l2 = l1 * math.sqrt(h2 / h1)
Q.append(mc(3,
    r'在水波槽中，假設水波的波速與水深的平方根成正比。直線水波在水深 8.0 mm 的區域中波長為 3.0 cm，然後進入水深 2.0 mm 的區域。水波在 2.0 mm 水深區域中的波長是多少？',
    r'In a ripple tank, assume that the wave speed is proportional to the square root of the water depth. Straight water waves have a wavelength of 3.0 cm in a region of depth 8.0 mm and then enter a region of depth 2.0 mm. What is the wavelength in the 2.0 mm region?',
    sf(l2) + ' cm',
    [(sf(l1 * h2 / h1) + ' cm', '誤以為波速與水深成正比', 'speed wrongly taken as proportional to depth'),
     (sf(l1 * math.sqrt(h1 / h2)) + ' cm', '比例倒轉', 'ratio inverted'),
     (sf(l1) + ' cm', '誤以為波長不變', 'wavelength wrongly assumed unchanged')],
    r'$\dfrac{v_2}{v_1}=\sqrt{\dfrac{2.0}{8.0}}=0.5$；頻率不變，$\lambda_2=3.0\times0.5=%s$ cm' % sf(l2),
    r'$\dfrac{v_2}{v_1}=\sqrt{\dfrac{2.0}{8.0}}=0.5$; the frequency is unchanged, so $\lambda_2=3.0\times0.5=%s$ cm' % sf(l2)))

# R28 中：由圖（淺入深）求深水區波速
f = 12.0
ls, sd = 1.0, 4.5
vd = f * sd / 3
Q.append(mc(2,
    r'下圖是水波槽的俯視圖，直線水波由淺水區垂直射入深水區。圖中標示了淺水區相鄰波陣面的距離，以及深水區中第 1 條至第 4 條波陣面的距離。起波器的頻率為 12 Hz。水波在深水區的波速是多少？',
    r'The figure shows the top view of a ripple tank. Straight water waves travel from the shallow region into the deep region at normal incidence. The separation of adjacent wavefronts in the shallow region and the distance from the 1st to the 4th wavefront in the deep region are marked. The dipper frequency is 12 Hz. What is the wave speed in the deep region?',
    sf(vd) + ' ' + CMS,
    [(sf(f * sd) + ' ' + CMS, '沒有把 4.5 cm 除以 3', '4.5 cm was not divided by 3'),
     (sf(f * ls) + ' ' + CMS, '求出的是淺水區的波速', 'this is the speed in the shallow region'),
     (sf(f * sd / 4) + ' ' + CMS, '把 4 條波陣面當作 4 個波長', '4 wavefronts taken as 4 wavelengths')],
    r'4 條波陣面有 3 個波長：$\lambda=\dfrac{4.5}{3}=1.5$ cm；$v=f\lambda=(12)(1.5)=%s$ %s' % (sf(vd), CMS),
    r'4 wavefronts span 3 wavelengths: $\lambda=\dfrac{4.5}{3}=1.5$ cm; $v=f\lambda=(12)(1.5)=%s$ %s' % (sf(vd), CMS),
    **figs(normal, 0.55, 0.85, 5, 4, d1=(1, 2, '1.0 cm'), d2=(0, 3, '4.5 cm'), first='shallow')))

# R29 易：兩區的頻率
vd_, ld_, vs_ = 15.0, 2.5, 9.0
f = vd_ / ld_
Q.append(mc(1,
    r'水波在深水區的波速為 15 %s，波長為 2.5 cm。水波進入淺水區後，波速變為 9.0 %s。水波在淺水區的頻率是多少？' % (CMS, CMS),
    r'Water waves in a deep region have a speed of 15 %s and a wavelength of 2.5 cm. After entering a shallow region the speed becomes 9.0 %s. What is the frequency of the waves in the shallow region?' % (CMS, CMS),
    sf(f, 2) + ' Hz',
    [(sf(vs_ / ld_, 2) + ' Hz', '把淺水區波速配上深水區波長', 'the shallow-water speed was paired with the deep-water wavelength'),
     (sf(vd_ * ld_) + ' Hz', '把波速乘以波長', 'the speed was multiplied by the wavelength'),
     (sf(ld_ / vd_) + ' Hz', '用了 $\\dfrac{\\lambda}{v}$', '$\\dfrac{\\lambda}{v}$ was used')],
    r'頻率不變：$f=\dfrac{v}{\lambda}=\dfrac{15}{2.5}=%s$ Hz' % sf(f, 2),
    r'The frequency is unchanged: $f=\dfrac{v}{\lambda}=\dfrac{15}{2.5}=%s$ Hz' % sf(f, 2)))

# R30 中：由淺水區數據求深水區波長
vd_, fs = 18.0, 12.0
ld_ = vd_ / fs
Q.append(mc(2,
    r'水波槽中，淺水區相鄰波峰相距 1.0 cm，每秒有 12 個波峰經過淺水區中某一點。水波在深水區的波速為 18 %s。水波在深水區的波長是多少？' % CMS,
    r'In a ripple tank, adjacent crests in the shallow region are 1.0 cm apart and 12 crests pass a point in the shallow region every second. The wave speed in the deep region is 18 %s. What is the wavelength in the deep region?' % CMS,
    sf(ld_) + ' cm',
    [(sf(1.0) + ' cm', '誤以為波長不變', 'wavelength wrongly assumed unchanged'),
     (sf(fs / vd_) + ' cm', '用了 $\\dfrac{f}{v}$', '$\\dfrac{f}{v}$ was used'),
     (sf(vd_ * fs) + ' cm', '把波速乘以頻率', 'the speed was multiplied by the frequency')],
    r'頻率 $f=12$ Hz，在兩區相同；$\lambda=\dfrac{18}{12}=%s$ cm' % sf(ld_),
    r'The frequency $f=12$ Hz is the same in both regions; $\lambda=\dfrac{18}{12}=%s$ cm' % sf(ld_)))

# R31 中：判斷題（學生的說法）
Q.append(mc(2,
    r'下列有關直線水波在水波槽中由深水區進入淺水區的描述，哪些正確？\\(1) 淺水區的波陣面較密，因為頻率增大了。\\(2) 水波的波速只由水深決定。\\(3) 若提高起波器的頻率，兩區的波長會以相同的比例減小。',
    r'Which of the following statements about straight water waves travelling from a deep region into a shallow region of a ripple tank are correct?\\(1) The wavefronts are closer together in the shallow region because the frequency increases.\\(2) The wave speed depends only on the depth of water.\\(3) If the dipper frequency is increased, the wavelengths in both regions decrease by the same factor.',
    st('23'), [st('1'), st('2'), st('123')],
    r'(1) 錯：頻率不變，波陣面較密是因為波速減小；(2) 對（在水波槽中可這樣假設）；(3) 對：兩區波速不變，$\lambda=\dfrac{v}{f}$，頻率增至 $k$ 倍時兩區波長都變為 $\dfrac{1}{k}$',
    r'(1) Wrong: the frequency is unchanged; the fronts are closer because the speed decreases; (2) correct (this can be assumed in a ripple tank); (3) correct: the speeds are unchanged and $\lambda=\dfrac{v}{f}$, so if $f$ becomes $k$ times both wavelengths become $\dfrac{1}{k}$'))

# R32 難：頻率加倍時折射角
Q.append(mc(3,
    r'直線水波由深水區斜射入淺水區。深水區的波陣面與交界成 60%s，淺水區的波陣面與交界成 35%s。若把起波器的頻率加倍，水深不變，淺水區的波陣面與交界成多少度？（假設波速只由水深決定）' % (DEG, DEG),
    r'Straight water waves travel obliquely from a deep region into a shallow region. The wavefronts make 60%s with the boundary in the deep region and 35%s in the shallow region. If the dipper frequency is doubled with the depths unchanged, what angle do the wavefronts in the shallow region make with the boundary? (Assume the speed depends only on depth.)' % (DEG, DEG),
    ('仍為 35%s' % DEG, 'still 35%s' % DEG),
    [(('17.5%s' % DEG, '17.5%s' % DEG), '誤以為角度與波長成正比', 'angle wrongly taken as proportional to wavelength'),
     (('小於 35%s，但不是 17.5%s' % (DEG, DEG), 'less than 35%s, but not 17.5%s' % (DEG, DEG)), '波長雖然減半，但波長比不變', 'the wavelengths halve but their ratio is unchanged'),
     (('大於 35%s' % DEG, 'greater than 35%s' % DEG), '波速比不變，角度不變', 'the speed ratio and hence the angle are unchanged')],
    r'$\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$；水深不變，兩區波速不變，波速比不變。入射角仍為 60%s，所以淺水區的角仍為 35%s。兩區波長都減半，比值不變' % (DEG, DEG),
    r'$\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$; with the depths unchanged the speeds and their ratio are unchanged. The angle of incidence is still 60%s, so the angle in the shallow region is still 35%s. Both wavelengths halve, keeping their ratio' % (DEG, DEG)))

# R33 中：由淺入深斜射
th1, v1, v2 = 30.0, 12.0, 18.0
th2 = ASIN(v2 / v1 * SIN(th1))
Q.append(mc(2,
    r'直線水波由淺水區斜射入深水區，淺水區的波陣面與交界成 30%s。水波在淺水區及深水區的波速分別為 12 %s 及 18 %s。深水區的波陣面與交界成多少度？' % (DEG, CMS, CMS),
    r'Straight water waves travel obliquely from a shallow region into a deep region. The wavefronts in the shallow region make 30%s with the boundary. The wave speeds in the shallow and deep regions are 12 %s and 18 %s respectively. What angle do the wavefronts in the deep region make with the boundary?' % (DEG, CMS, CMS),
    sf(th2) + DEG,
    [(sf(ASIN(v1 / v2 * SIN(th1))) + DEG, '波速比倒轉', 'speed ratio inverted'),
     (sf(30 * v2 / v1) + DEG, '把角度直接乘以波速比', 'the angle itself was multiplied by the speed ratio'),
     (sf(90 - th2) + DEG, '求出的是波陣面與法線的夾角', 'this is the angle between the wavefront and the normal')],
    r'$\dfrac{\sin30^\circ}{\sin\theta_2}=\dfrac{12}{18}$，$\sin\theta_2=1.5\sin30^\circ=0.75$，$\theta_2=%s^\circ$（由淺入深，偏離法線）' % sf(th2),
    r'$\dfrac{\sin30^\circ}{\sin\theta_2}=\dfrac{12}{18}$, $\sin\theta_2=1.5\sin30^\circ=0.75$, $\theta_2=%s^\circ$ (shallow to deep: bends away from the normal)' % sf(th2)))

# =====================================================================
# 波的衍射 MC（17）
# =====================================================================
CUR = 'diff'

# D1 易：衍射最不明顯
Q.append(mc(1,
    r'直線水波射向障礙物上的缺口。在下列哪一個情況中，衍射最不明顯？',
    r'Straight water waves are incident on a gap in a barrier. In which of the following cases is diffraction least significant?',
    ('缺口闊度 5.0 cm，波長 0.5 cm', 'gap width 5.0 cm, wavelength 0.5 cm'),
    [(('缺口闊度 1.0 cm，波長 1.0 cm', 'gap width 1.0 cm, wavelength 1.0 cm'), '缺口與波長相同，衍射明顯', 'gap equal to wavelength: significant'),
     (('缺口闊度 2.0 cm，波長 1.5 cm', 'gap width 2.0 cm, wavelength 1.5 cm'), '缺口與波長相近，衍射明顯', 'gap comparable to wavelength: significant'),
     (('缺口闊度 0.8 cm，波長 1.0 cm', 'gap width 0.8 cm, wavelength 1.0 cm'), '缺口比波長小，衍射明顯', 'gap smaller than wavelength: significant')],
    r'缺口闊度與波長相近或比波長小時，衍射明顯；缺口是波長的 10 倍時，波差不多直線穿過，衍射最不明顯',
    r'Diffraction is significant when the gap is comparable to or smaller than the wavelength. A gap 10 times the wavelength lets the waves pass almost straight through, so diffraction is least significant'))

# D2 中：衍射後波陣面距離
Q.append(mc(2,
    r'直線水波通過障礙物上的缺口後發生衍射，水深在缺口兩邊相同。與入射波比較，衍射波相鄰波陣面之間的距離有何改變？',
    r'Straight water waves diffract after passing through a gap in a barrier. The water depth is the same on both sides of the barrier. Compared with the incident waves, how does the separation of adjacent wavefronts of the diffracted waves change?',
    ('不變', 'It is unchanged'),
    [(('較大', 'It is larger'), '波速和頻率都不變', 'the speed and frequency are both unchanged'),
     (('較小', 'It is smaller'), '水深相同，波速不變', 'same depth means same speed'),
     (('視乎缺口闊度而定', 'It depends on the gap width'), '缺口闊度只影響衍射的程度', 'the gap width only affects how much the waves spread')],
    r'衍射時水深不變，波速不變；頻率由波源決定亦不變，所以波長（相鄰波陣面的距離）不變',
    r'The depth and hence the speed are unchanged, and the frequency is fixed by the source, so the wavelength (separation of adjacent wavefronts) is unchanged'))

# D3 中：無線電波繞過山
Q.append(mc(2,
    r'一間村屋位於一座山的後面。某中波電台發出波長約 300 m 的無線電波，某調頻電台發出波長約 3 m 的無線電波，兩種無線電波在空氣中的速率都是 $3.0\times10^{8}$ %s。村屋可以清楚接收中波電台但難以接收調頻電台。下列哪一項是最適當的解釋？' % MS,
    r'A village house is behind a hill. A medium-wave (AM) station broadcasts radio waves of wavelength about 300 m and an FM station broadcasts radio waves of wavelength about 3 m. Both travel at $3.0\times10^{8}$ %s in air. The house receives the AM station clearly but the FM station poorly. Which of the following is the best explanation?' % MS,
    ('中波的波長較長，較容易繞過山衍射', 'The AM waves have a longer wavelength and diffract round the hill more'),
    [(('中波的頻率較高，能量較大', 'The AM waves have a higher frequency and more energy'), '波速相同而中波的波長較長，所以中波的頻率較低', 'with the same speed and a longer wavelength, AM waves have a lower frequency'),
     (('中波的波速較大', 'The AM waves travel faster'), '題目已給出兩者在空氣中的波速相同', 'both travel at the same speed in air, as given'),
     (('調頻無線電波被山折射', 'The FM waves are refracted by the hill'), '這是衍射現象', 'this is a diffraction effect')],
    r'障礙物的大小與波長相近時衍射明顯；山的大小與 300 m 相若，中波明顯繞過山；3 m 的調頻波衍射不明顯，山後成為「陰影」',
    r'Diffraction is significant when the obstacle is comparable in size to the wavelength. The hill is comparable to 300 m, so AM waves bend round it; FM waves of 3 m diffract very little, leaving a shadow behind the hill'))

# D4 中：選缺口
v, f = 18.0, 12.0
lam = v / f
Q.append(mc(2,
    r'起波器以 12 Hz 的頻率產生直線水波，水波的波速為 18 %s。水波射向障礙物上的缺口。缺口闊度為下列哪一個數值時，衍射最明顯？' % CMS,
    r'A dipper produces straight water waves of frequency 12 Hz travelling at 18 %s. The waves are incident on a gap in a barrier. For which of the following gap widths is diffraction most significant?' % CMS,
    sf(lam, 2) + ' cm',
    [('3.0 cm', '缺口是波長的 2 倍', 'the gap is twice the wavelength'),
     ('6.0 cm', '缺口是波長的 4 倍', 'the gap is 4 times the wavelength'),
     ('12 cm', '誤把頻率數值當作波長', 'the frequency value was mistaken for the wavelength')],
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{12}=%s$ cm；缺口與波長相近時衍射最明顯' % sf(lam, 2),
    r'$\lambda=\dfrac{v}{f}=\dfrac{18}{12}=%s$ cm; diffraction is most significant when the gap is comparable to the wavelength' % sf(lam, 2)))

# D5 中：降低頻率
Q.append(mc(2,
    r'直線水波通過障礙物上的缺口後發生衍射。若降低起波器的頻率，水深及缺口不變，下列哪些描述正確？\\(1) 水波的波速不變。\\(2) 水波的波長增大。\\(3) 衍射變得更明顯。',
    r'Straight water waves diffract after passing through a gap in a barrier. If the dipper frequency is lowered, with the depth and the gap unchanged, which of the following statements are correct?\\(1) The wave speed is unchanged.\\(2) The wavelength increases.\\(3) Diffraction becomes more significant.',
    st('123'), [st('12'), st('2'), st('23')],
    r'(1) 波速由水深決定，不變；(2) $\lambda=\dfrac{v}{f}$，$f$ 減小則 $\lambda$ 增大；(3) 波長較接近（或大於）缺口闊度，衍射更明顯',
    r'(1) The speed depends on depth, so it is unchanged; (2) $\lambda=\dfrac{v}{f}$, so a lower $f$ gives a larger $\lambda$; (3) the wavelength becomes closer to (or larger than) the gap width, so diffraction is more significant'))

# D6 中：門口聲音的頻率
vs, dw = 340.0, 0.85
fd = vs / dw
Q.append(mc(2,
    r'一個門口闊 0.85 m。聲音在空氣中的速率為 340 %s。頻率約為多少的聲音，其波長與門口闊度相同？' % MS,
    r'A doorway is 0.85 m wide. The speed of sound in air is 340 %s. Sound of about what frequency has a wavelength equal to the width of the doorway?' % MS,
    sf(fd) + ' Hz',
    [(sf(vs * dw) + ' Hz', '把波速乘以闊度', 'the speed was multiplied by the width'),
     (sf(dw / vs) + ' Hz', '用了 $\\dfrac{\\lambda}{v}$', '$\\dfrac{\\lambda}{v}$ was used'),
     (sf(vs / dw / 2) + ' Hz', '誤把半個波長當作門口闊度', 'half a wavelength was taken as the width')],
    r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}=%s$ Hz' % sf(fd),
    r'$f=\dfrac{v}{\lambda}=\dfrac{340}{0.85}=%s$ Hz' % sf(fd)))

# D7 中：學生畫的衍射圖錯誤
Q.append(mc(2,
    r'一名學生畫出直線水波通過窄缺口後的衍射波，如下圖所示。缺口兩邊的水深相同。他的圖有甚麼錯誤？',
    r'A student draws the diffracted waves after straight water waves pass through a narrow gap, as shown in the figure. The depth of water is the same on both sides of the barrier. What is wrong with his drawing?',
    ('缺口後的波長應與入射波的波長相同', 'The wavelength after the gap should be the same as that of the incident waves'),
    [(('缺口後的波陣面應是直線', 'The wavefronts after the gap should be straight'), '窄缺口後的波陣面是圓弧', 'after a narrow gap the wavefronts are circular arcs'),
     (('缺口後的波陣面應較疏（波長較長）', 'The wavefronts after the gap should be farther apart (longer wavelength)'), '波長不變，不會變長', 'the wavelength is unchanged, not longer'),
     (('波不應穿過缺口', 'The waves should not pass through the gap'), '波可穿過缺口並散開', 'waves pass through and spread out')],
    r'圖中缺口後的波陣面比入射波密。衍射不改變波速和頻率，所以波長應不變；圓弧形的波陣面則是正確的',
    r'In the drawing the wavefronts after the gap are closer than the incident ones. Diffraction does not change the speed or frequency, so the wavelength should be unchanged; the circular wavefronts are correct',
    **figs(gapfig, 0.8, 4, 6, 0.55, 'narrow', lam_out=0.5)))

# D8 中：由衍射圖求波速
span, f = 6.0, 10.0
lam = span / 4
v = f * lam
Q.append(mc(2,
    r'下圖是水波槽的俯視圖。直線水波通過缺口後發生衍射，圖中標示了缺口後第 1 條至第 5 條波峰的距離。起波器的頻率為 10 Hz。水波的波速是多少？',
    r'The figure shows the top view of a ripple tank. Straight water waves diffract after passing through a gap. The distance from the 1st to the 5th crest after the gap is marked. The dipper frequency is 10 Hz. What is the speed of the waves?',
    sf(v) + ' ' + CMS,
    [(sf(f * span / 5) + ' ' + CMS, '把 5 條波峰當作 5 個波長', '5 crests taken as 5 wavelengths'),
     (sf(f * span) + ' ' + CMS, '沒有把 6.0 cm 除以 4', '6.0 cm was not divided by 4'),
     (sf(f / lam) + ' ' + CMS, '用了 $\\dfrac{f}{\\lambda}$', '$\\dfrac{f}{\\lambda}$ was used')],
    r'5 條波峰有 4 個波長：$\lambda=\dfrac{6.0}{4}=1.5$ cm；$v=f\lambda=(10)(1.5)=%s$ %s' % (sf(v), CMS),
    r'5 crests span 4 wavelengths: $\lambda=\dfrac{6.0}{4}=1.5$ cm; $v=f\lambda=(10)(1.5)=%s$ %s' % (sf(v), CMS),
    **figs(gapfig, 0.75, 4, 5, 0.6, 'narrow', dim_out=(0, 4, '6.0 cm'))))

# D9 易：衍射的定義
Q.append(mc(1,
    r'下列哪一項最能描述波的衍射？',
    r'Which of the following best describes diffraction of waves?',
    ('波通過缺口或繞過障礙物邊緣時散開', 'Waves spread out when they pass through a gap or round the edge of an obstacle'),
    [(('波由一種介質進入另一種介質時改變方向', 'Waves change direction when they pass from one medium into another'), '這是折射', 'this is refraction'),
     (('波遇到障礙物時被彈回', 'Waves bounce back when they meet an obstacle'), '這是反射', 'this is reflection'),
     (('兩列波相遇時互相疊加', 'Two waves superpose when they meet'), '這是疊加／干涉', 'this is superposition / interference')],
    r'衍射是波通過缺口或繞過障礙物邊緣後散開、傳到障礙物「陰影」區域的現象',
    r'Diffraction is the spreading of waves through a gap or round the edge of an obstacle into the region behind it'))

# D10 難：明顯衍射的最高頻率
gw, v = 3.0, 24.0
fmax = v / gw
Q.append(mc(3,
    r'水波在水波槽中的波速為 24 %s，射向一個闊 3.0 cm 的缺口。若要令水波的波長不小於缺口闊度，以得到明顯的衍射，起波器的頻率最高可以是多少？' % CMS,
    r'Water waves travel at 24 %s in a ripple tank towards a gap 3.0 cm wide. For the wavelength to be at least equal to the gap width, so that diffraction is significant, what is the highest frequency of the dipper?' % CMS,
    sf(fmax, 2) + ' Hz',
    [(sf(v * gw, 2) + ' Hz', '把波速乘以缺口闊度', 'the speed was multiplied by the gap width'),
     (sf(gw / v) + ' Hz', '用了 $\\dfrac{\\lambda}{v}$', '$\\dfrac{\\lambda}{v}$ was used'),
     (sf(v / gw * 2, 2) + ' Hz', '誤以為波長只需等於缺口闊度的一半', 'the wavelength was wrongly taken to need only half the gap width')],
    r'$\lambda=\dfrac{v}{f}\geq3.0$ cm，$f\leq\dfrac{24}{3.0}=%s$ Hz；頻率愈高波長愈短，所以最高頻率為 %s Hz' % (sf(fmax, 2), sf(fmax, 2)),
    r'$\lambda=\dfrac{v}{f}\geq3.0$ cm gives $f\leq\dfrac{24}{3.0}=%s$ Hz; a higher frequency means a shorter wavelength, so the maximum is %s Hz' % (sf(fmax, 2), sf(fmax, 2))))

# D11 中：防波堤
Q.append(mc(2,
    r'一道直的防波堤伸出海中，海浪經過防波堤的末端。在下列哪一種情況下，最多海浪會繞過末端到達防波堤後面的水域？',
    r'A straight breakwater extends into the sea and sea waves pass its end. In which of the following situations would the most wave motion bend round the end into the water behind the breakwater?',
    ('海浪的波長較長', 'The sea waves have a longer wavelength'),
    [(('海浪的振幅較大', 'The sea waves have a larger amplitude'), '振幅不影響衍射程度', 'amplitude does not affect the amount of diffraction'),
     (('海浪的頻率較高', 'The sea waves have a higher frequency'), '頻率較高，波長較短，衍射較少', 'higher frequency means shorter wavelength and less diffraction'),
     (('防波堤較長', 'The breakwater is longer'), '防波堤的長度不影響末端的衍射', 'the length of the breakwater does not affect diffraction at its end')],
    r'波繞過障礙物邊緣的程度取決於波長：波長愈長，衍射愈明顯，愈多波傳到防波堤後面',
    r'How much waves bend round an edge depends on the wavelength: the longer the wavelength, the more significant the diffraction and the more waves reach the water behind'))

# D12 中：缺口和頻率都減半
Q.append(mc(2,
    r'直線水波通過一個缺口後發生衍射。若把起波器的頻率減半，並把缺口闊度減半，水深不變，衍射的程度有何改變？',
    r'Straight water waves diffract after passing through a gap. If the dipper frequency is halved and the gap width is also halved, with the depth unchanged, how does the amount of diffraction change?',
    ('更明顯', 'It becomes more significant'),
    [(('較不明顯', 'It becomes less significant'), '波長增大，缺口減小，衍射應更明顯', 'longer wavelength and narrower gap both increase diffraction'),
     (('不變', 'It is unchanged'), '兩個改變的效果不會互相抵消', 'the two changes do not cancel'),
     (('衍射完全消失', 'Diffraction disappears completely'), '衍射一定會發生', 'diffraction always occurs')],
    r'波速不變，頻率減半，波長加倍；缺口減半，所以 $\dfrac{\lambda}{\text{缺口}}$ 增至 4 倍，衍射更明顯',
    r'The speed is unchanged, so halving the frequency doubles the wavelength; the gap is halved, so $\dfrac{\lambda}{\text{gap}}$ becomes 4 times as large and diffraction is more significant'))

# D13 易：哪一項是衍射
Q.append(mc(1,
    r'下列哪一項現象主要是由衍射造成的？',
    r'Which of the following phenomena is mainly caused by diffraction?',
    ('站在牆角後的人聽到牆另一邊的人說話', 'A person standing round a corner of a wall hears someone talking on the other side'),
    [(('在山谷中大叫後聽到回聲', 'An echo is heard after shouting in a valley'), '回聲是反射', 'an echo is reflection'),
     (('海浪接近岸邊時波陣面漸與岸平行', 'Sea waves become parallel to the shore as they approach it'), '這是折射', 'this is refraction'),
     (('水波由深水進入淺水時波長變短', 'Water waves become shorter in wavelength on entering shallow water'), '這是折射', 'this is refraction')],
    r'聲波的波長與牆角、門口等的大小相近，可繞過牆角傳到牆後',
    r'Sound waves have wavelengths comparable to corners and doorways, so they bend round the corner'))

# D14 難：判斷題（能量與振幅）
Q.append(mc(3,
    r'直線水波通過一個窄缺口後發生明顯衍射。下列哪些描述正確？\\(1) 離缺口愈遠，衍射波的振幅愈小。\\(2) 缺口愈窄，通過缺口的能量愈少，衍射波愈弱。\\(3) 衍射波的波速比入射波的小。',
    r'Straight water waves diffract significantly after passing through a narrow gap. Which of the following statements are correct?\\(1) The farther from the gap, the smaller the amplitude of the diffracted waves.\\(2) The narrower the gap, the less energy passes through and the weaker the diffracted waves.\\(3) The diffracted waves travel more slowly than the incident waves.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：能量散布在愈來愈長的圓弧上，振幅減小；(2) 對：缺口窄，衍射雖然明顯，但通過的能量少；(3) 錯：水深相同，波速不變',
    r'(1) Correct: the energy spreads over longer and longer arcs, so the amplitude decreases; (2) correct: a narrow gap gives significant diffraction but lets little energy through; (3) wrong: the depth is the same, so the speed is unchanged'))

# D15 難：缺口位於淺水區
vd_, f, vs_, gw = 24.0, 12.0, 12.0, 2.0
ld_, ls_ = vd_ / f, vs_ / f
Q.append(mc(3,
    r'頻率為 12 Hz 的直線水波在深水區的波速為 24 %s。一塊有 2.0 cm 闊缺口的障礙物原本放在深水區，後來移到淺水區（淺水區的波速為 12 %s）。與放在深水區時比較，水波在淺水區通過缺口後的衍射怎樣？' % (CMS, CMS),
    r'Straight water waves of frequency 12 Hz travel at 24 %s in a deep region. A barrier with a 2.0 cm gap is first placed in the deep region and then moved to a shallow region where the speed is 12 %s. Compared with the deep region, how does diffraction after the gap in the shallow region compare?' % (CMS, CMS),
    ('較不明顯，因為波長由 %s cm 減至 %s cm' % (sf(ld_, 2), sf(ls_, 2)), 'Less significant, because the wavelength decreases from %s cm to %s cm' % (sf(ld_, 2), sf(ls_, 2))),
    [(('更明顯，因為波速較小', 'More significant, because the speed is smaller'), '衍射取決於波長，不是波速', 'diffraction depends on wavelength, not speed'),
     (('不變，因為頻率不變', 'Unchanged, because the frequency is unchanged'), '頻率不變但波長改變了', 'the frequency is unchanged but the wavelength changes'),
     (('較不明顯，因為頻率減小', 'Less significant, because the frequency decreases'), '頻率不會改變', 'the frequency does not change')],
    r'深水區 $\lambda=\dfrac{24}{12}=%s$ cm，與缺口相同，衍射明顯；淺水區 $\lambda=\dfrac{12}{12}=%s$ cm，只是缺口的一半，衍射較不明顯' % (sf(ld_, 2), sf(ls_, 2)),
    r'Deep: $\lambda=\dfrac{24}{12}=%s$ cm, equal to the gap, so significant; shallow: $\lambda=\dfrac{12}{12}=%s$ cm, half the gap, so less significant' % (sf(ld_, 2), sf(ls_, 2))))

# D16 難：頻率加倍、缺口減半
Q.append(mc(3,
    r'直線水波通過一個缺口後發生衍射。若把起波器的頻率加倍，同時把缺口闊度減半，水深不變，下列哪一項正確？',
    r'Straight water waves diffract after passing through a gap. If the dipper frequency is doubled and the gap width is halved, with the depth unchanged, which of the following is correct?',
    ('波長減半，衍射的程度大致不變', 'The wavelength halves and the amount of diffraction is about the same'),
    [(('波長減半，衍射更明顯', 'The wavelength halves and diffraction becomes more significant'), '波長與缺口的比不變', 'the ratio of wavelength to gap is unchanged'),
     (('波長加倍，衍射更明顯', 'The wavelength doubles and diffraction becomes more significant'), '頻率加倍，波長減半', 'doubling the frequency halves the wavelength'),
     (('波長不變，衍射較不明顯', 'The wavelength is unchanged and diffraction becomes less significant'), '波長會改變', 'the wavelength does change')],
    r'波速不變，頻率加倍，波長減半；缺口亦減半，$\dfrac{\lambda}{\text{缺口}}$ 不變，所以衍射圖樣的形狀大致相同（只是按比例縮小）',
    r'The speed is unchanged, so doubling the frequency halves the wavelength; the gap is also halved, so $\dfrac{\lambda}{\text{gap}}$ is unchanged and the pattern has about the same shape (scaled down)'))

# D17 難：障礙物後是淺水區（判斷題）
Q.append(mc(3,
    r'直線水波在深水區中射向一個缺口，缺口與波長相近。障礙物後面的水比前面淺。下列哪些描述正確？\\(1) 障礙物後的波長比前面的短。\\(2) 與障礙物後面同為深水時比較，衍射較不明顯。\\(3) 障礙物後的頻率與前面的相同。',
    r'Straight water waves in a deep region are incident on a gap comparable to the wavelength. The water behind the barrier is shallower than in front of it. Which of the following statements are correct?\\(1) The wavelength behind the barrier is shorter than in front of it.\\(2) Compared with deep water behind the barrier, the diffraction is less significant.\\(3) The frequency behind the barrier is the same as in front of it.',
    st('123'), [st('13'), st('3'), st('12')],
    r'(1) 淺水波速較小，頻率不變，波長較短；(2) 波長較短，與缺口的比較小，衍射較不明顯；(3) 頻率由波源決定，不變',
    r'(1) The speed is smaller in shallow water and the frequency is unchanged, so the wavelength is shorter; (2) the shorter wavelength is smaller relative to the gap, so diffraction is less significant; (3) the frequency is set by the source'))

# =====================================================================
# 波的折射 SQ（20）
# =====================================================================
CUR = 'refr'

# SQ1 易
f, l1, v2 = 9.0, 2.0, 12.6
v1 = f * l1
l2 = v2 / f
Q.append(sq(1,
    r'下圖是水波槽的俯視圖。頻率為 9.0 Hz 的直線水波由深水區垂直射向淺水區，圖中標示了深水區相鄰波陣面的距離。水波在淺水區的波速為 12.6 %s。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 9.0 Hz travel from the deep region towards the shallow region at normal incidence. The separation of adjacent wavefronts in the deep region is marked. The wave speed in the shallow region is 12.6 %s.' % CMS,
    [P(2, 2, r'求水波在深水區的波速。', r'Find the wave speed in the deep region.',
       r'$v=f\lambda=(9.0)(2.0)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), CMS),
       r'$v=f\lambda=(9.0)(2.0)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v1), CMS), '1M+1A'),
     P(2, 2, r'求水波在淺水區的波長。', r'Find the wavelength in the shallow region.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{12.6}{9.0}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{12.6}{9.0}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2), '1M+1A'),
     P(1, 2, r'解釋為何水波進入淺水區後傳播方向不變。', r'Explain why the direction of travel does not change when the waves enter the shallow region.',
       r'波陣面與交界平行，整條波陣面同時到達交界、同時減速 \quad 1',
       r'The wavefronts are parallel to the boundary, so every part of a wavefront reaches the boundary and slows down at the same time \quad 1', '1')],
    **figs(normal, 1.0, 0.7, 4, 5, d1=(0, 1, '2.0 cm'))))

# SQ2 易：側視圖
Q.append(sq(1,
    r'下圖是一個水波槽的側視圖。槽底右半部放了一塊玻璃片。起波器在左邊產生直線水波，向右傳播。',
    r'The figure shows the side view of a ripple tank. A glass plate is placed on the bottom of the right half of the tank. The dipper on the left produces straight water waves travelling to the right.',
    [P(1, 1, r'水波在哪一區的波長較短？', r'In which region is the wavelength shorter?',
       r'淺水區（玻璃片上方） \quad 1', r'The shallow region (above the glass plate) \quad 1', '1'),
     P(2, 3, r'利用 $v=f\lambda$ 解釋 (a) 的答案。', r'Use $v=f\lambda$ to explain your answer to (a).',
       r'淺水區的波速較小 \quad 1\\頻率不變，所以 $\lambda=\dfrac{v}{f}$ 較小 \quad 1',
       r'The wave speed is smaller in the shallow region \quad 1\\The frequency is unchanged, so $\lambda=\dfrac{v}{f}$ is smaller \quad 1', '1+1'),
     P(2, 2, r'若改用一塊較厚的玻璃片，淺水區的波長會怎樣改變？試加以解釋。', r'If a thicker glass plate is used instead, how will the wavelength in the shallow region change? Explain.',
       r'波長更短 \quad 1\\玻璃片上方的水更淺，波速更小，頻率不變 \quad 1',
       r'It becomes even shorter \quad 1\\The water above the plate is shallower, so the speed is smaller while the frequency is unchanged \quad 1', '1+1')],
    **figs(sideview)))

# SQ3 中：斜射計算
th1, v1, v2, f = 45.0, 24.0, 15.0, 8.0
th2 = ASIN(v2 / v1 * SIN(th1))
l2 = v2 / f
Q.append(sq(2,
    r'下圖是水波槽的俯視圖。頻率為 8.0 Hz 的直線水波由深水區斜射入淺水區，深水區的波陣面與交界成 45%s。水波在深水區及淺水區的波速分別為 24 %s 及 15 %s。' % (DEG, CMS, CMS),
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 8.0 Hz travel obliquely from the deep region into the shallow region. The wavefronts in the deep region make 45%s with the boundary. The wave speeds in the deep and shallow regions are 24 %s and 15 %s respectively.' % (DEG, CMS, CMS),
    [P(2, 3, r'求淺水區的波陣面與交界所成的角 $\theta$。', r'Find the angle $\theta$ between the wavefronts in the shallow region and the boundary.',
       r'$\dfrac{\sin45^\circ}{\sin\theta}=\dfrac{24}{15}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2),
       r'$\dfrac{\sin45^\circ}{\sin\theta}=\dfrac{24}{15}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2), '1M+1A'),
     P(2, 2, r'求淺水區的波長。', r'Find the wavelength in the shallow region.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{15}{8.0}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{15}{8.0}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2), '1M+1A'),
     P(1, 1, r'水波的傳播方向偏向還是偏離法線？', r'Does the direction of travel bend towards or away from the normal?',
       r'偏向法線 \quad 1', r'Towards the normal \quad 1', '1')],
    **figs(oblique, th1, th2, 0.85, lab1=r'45$^\circ$', lab2=r'$\theta$')))
assert sf(th2) == '26.2'

# SQ4 中：頻閃燈量度
span, n, mag, f = 10.5, 8, 1.5, 14.0
lam = span / (n - 1) / mag
v = f * lam
Q.append(sq(2,
    r'一名學生用水波槽量度水波在淺水區的波速。水波槽上方的燈把水波的影像投射到槽下的白紙上，影像是實際大小的 1.5 倍。下圖是白紙上的影像。起波器的頻率為 14 Hz。',
    r'A student uses a ripple tank to measure the speed of water waves in a shallow region. A lamp above the tank projects an image of the waves onto white paper below the tank. The image is 1.5 times the actual size. The figure shows the image on the paper. The frequency of the dipper is 14 Hz.',
    [P(2, 3, r'描述如何利用手搖頻閃觀測器（或頻閃燈）使白紙上的波紋看似靜止。', r'Describe how a hand stroboscope (or a stroboscopic lamp) can be used to make the wave pattern on the paper appear stationary.',
       r'透過頻閃觀測器觀察波紋，調校轉速（閃光頻率） \quad 1\\直至波紋看似靜止，此時閃光頻率等於水波頻率（或其整數分之一） \quad 1',
       r'View the pattern through the stroboscope and adjust its rotation rate (flash frequency) \quad 1\\until the pattern appears stationary; the flash frequency then equals the wave frequency (or a whole-number fraction of it) \quad 1', '1+1'),
     P(2, 3, r'白紙上淺水區的影像中，8 條相鄰亮線中第 1 條與第 8 條相距 10.5 cm（如圖）。求淺水區的實際波長。', r'In the image of the shallow region on the paper, the 1st and the 8th of 8 adjacent bright lines are 10.5 cm apart (see the figure). Find the actual wavelength in the shallow region.',
       r'影像中 $\lambda=\dfrac{10.5}{7}=1.5$ cm \quad 1M\\實際 $\lambda=\dfrac{1.5}{1.5}=%s$ cm \quad 1A' % sf(lam, 2),
       r'On the image $\lambda=\dfrac{10.5}{7}=1.5$ cm \quad 1M\\Actual $\lambda=\dfrac{1.5}{1.5}=%s$ cm \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 2, r'求水波在淺水區的波速。', r'Find the wave speed in the shallow region.',
       r'$v=f\lambda=(14)(1.0)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), CMS),
       r'$v=f\lambda=(14)(1.0)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v, 2), CMS), '1M+1A')],
    **figs(normal, 0.95, 0.5, 3, 8, d2=(0, 7, '10.5 cm'))))

# SQ5 中：海灘
T_, ld_, vs_ = 8.0, 96.0, 4.0
f = 1 / T_
ls_ = vs_ * T_
Q.append(sq(2,
    r'海浪的週期為 8.0 s，在深海的波長為 96 m。海浪以斜角向一個平直的沙灘推進，近岸處的波速減至 4.0 %s。' % MS,
    r'Sea waves have a period of 8.0 s and a wavelength of 96 m in deep sea. They approach a straight beach at an angle. Near the shore the wave speed falls to 4.0 %s.' % MS,
    [P(1, 1, r'求海浪的頻率。', r'Find the frequency of the waves.',
       r'$f=\dfrac{1}{8.0}=%s$ Hz \quad 1A' % sf(f), r'$f=\dfrac{1}{8.0}=%s$ Hz \quad 1A' % sf(f), '1A'),
     P(2, 2, r'求海浪在近岸處的波長。', r'Find the wavelength near the shore.',
       r'$\lambda=vT=(4.0)(8.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(ls_, 2),
       r'$\lambda=vT=(4.0)(8.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(ls_, 2), '1M+1A'),
     P(2, 3, r'解釋為何海浪的波陣面接近岸邊時漸漸變得與海岸平行。', r'Explain why the wavefronts gradually become parallel to the shoreline as the waves approach the shore.',
       r'水深向岸邊逐漸減少，波速逐漸減小 \quad 1\\波陣面較近岸的部分先減速，傳播方向不斷偏向法線（垂直於海岸的方向） \quad 1',
       r'The depth decreases gradually towards the shore, so the speed decreases gradually \quad 1\\The part of each wavefront nearer the shore slows down first, so the direction keeps bending towards the normal (perpendicular to the shore) \quad 1', '1+1')]))

# SQ6 難：水深與波速數據表
rows = [({'zh': '水深 / mm', 'en': 'depth / mm'}, ['3.0', '6.0', '9.0', '12.0']),
        ({'zh': r'波速 / %s' % CMS, 'en': r'speed / %s' % CMS}, ['17', '24', '30', '34'])]
f = 10.0
Q.append(sq(3,
    r'一名學生量度水波在不同水深時的波速，結果如下表所示。起波器的頻率保持為 10 Hz。',
    r'A student measures the speed of water waves at different depths. The results are shown in the table. The frequency of the dipper is kept at 10 Hz.',
    [P(2, 2, r'求水波在水深 6.0 mm 及 12.0 mm 時的波長。', r'Find the wavelengths at depths of 6.0 mm and 12.0 mm.',
       r'$\lambda_6=\dfrac{24}{10}=%s$ cm \quad 1A\\$\lambda_{12}=\dfrac{34}{10}=%s$ cm \quad 1A' % (sf(2.4, 2), sf(3.4, 2)),
       r'$\lambda_6=\dfrac{24}{10}=%s$ cm \quad 1A\\$\lambda_{12}=\dfrac{34}{10}=%s$ cm \quad 1A' % (sf(2.4, 2), sf(3.4, 2)), '1A+1A'),
     P(2, 2, r'水波由水深 12.0 mm 的區域垂直進入水深 3.0 mm 的區域。求兩區波長的比 $\lambda_{3.0}:\lambda_{12.0}$。', r'The waves travel at normal incidence from a region of depth 12.0 mm into a region of depth 3.0 mm. Find the ratio of the wavelengths $\lambda_{3.0}:\lambda_{12.0}$.',
       r'頻率不變，$\lambda\propto v$ \quad 1M\\$\lambda_{3.0}:\lambda_{12.0}=17:34=1:2$ \quad 1A',
       r'The frequency is unchanged, so $\lambda\propto v$ \quad 1M\\$\lambda_{3.0}:\lambda_{12.0}=17:34=1:2$ \quad 1A', '1M+1A'),
     P(2, 3, r'該學生說：「波速與水深成正比。」利用表中數據評論他的說法。', r'The student says, "The wave speed is directly proportional to the depth." Comment on his statement using the data in the table.',
       r'說法錯誤 \quad 1\\水深由 3.0 mm 增至 12.0 mm（4 倍），波速只由 17 增至 34 %s（2 倍） \quad 1' % CMS,
       r'The statement is wrong \quad 1\\When the depth increases from 3.0 mm to 12.0 mm (4 times), the speed only increases from 17 to 34 %s (2 times) \quad 1' % CMS, '1+1')],
    **tfig(rows)))

# SQ7 難：淺水帶斜射
v1, v2, th1 = 22.0, 15.0, 50.0
th2 = ASIN(v2 / v1 * SIN(th1))
Q.append(sq(3,
    r'下圖是水波槽的俯視圖。水波槽中有一條兩邊平行的淺水帶（灰色），兩旁是水深相同的深水區。直線水波由左方的第一個深水區斜射入淺水帶，再進入右方的第二個深水區。圖中只畫出第一個深水區的波陣面，波陣面與交界成 50%s。水波在深水區及淺水帶的波速分別為 22 %s 及 15 %s。' % (DEG, CMS, CMS),
    r'The figure shows the top view of a ripple tank. The tank has a shallow strip (grey) with parallel edges, with deep regions of the same depth on both sides. Straight water waves travel obliquely from the first deep region on the left into the strip and then into the second deep region on the right. Only the wavefronts in the first deep region are drawn; they make 50%s with the boundary. The wave speeds in the deep regions and in the strip are 22 %s and 15 %s respectively.' % (DEG, CMS, CMS),
    [P(2, 3, r'求淺水帶中波陣面與交界所成的角。', r'Find the angle between the wavefronts in the strip and the boundary.',
       r'$\dfrac{\sin50^\circ}{\sin\theta}=\dfrac{22}{15}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2),
       r'$\dfrac{\sin50^\circ}{\sin\theta}=\dfrac{22}{15}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2), '1M+1A'),
     P(2, 3, r'求第二個深水區中波陣面與交界所成的角，並解釋你的答案。', r'Find the angle between the wavefronts and the boundary in the second deep region, and explain your answer.',
       r'50%s \quad 1\\兩邊交界平行，淺水帶內射到第二交界的角仍為 %s%s；第二個深水區的波速與第一個相同（22 %s），所以角度回復 50%s \quad 1' % (DEG, sf(th2), DEG, CMS, DEG),
       r'50%s \quad 1\\The edges are parallel, so the angle at the second boundary is still %s%s; the speed in the second deep region is the same as in the first (22 %s), so the angle returns to 50%s \quad 1' % (DEG, sf(th2), DEG, CMS, DEG), '1+1'),
     P(1, 2, r'比較水波離開淺水帶後與射入淺水帶前的傳播方向。', r'Compare the direction of travel after the waves leave the strip with that before they enter it.',
       r'兩個方向互相平行（只是側向移位了） \quad 1', r'The two directions are parallel (the path is only shifted sideways) \quad 1', '1')],
    **figs(stripfig, 50.0, lab1=r'50$^\circ$')))

# SQ8 中：淺水帶
ld_, f, vs_, w = 1.6, 10.0, 12.0, 4.8
ls_ = vs_ / f
Q.append(sq(2,
    r'下圖是水波槽的俯視圖。頻率為 10 Hz 的直線水波在深水區的波長為 1.6 cm，垂直射入一條闊 4.8 cm 的淺水帶，然後回到深水區。水波在淺水帶的波速為 12 %s。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 10 Hz have a wavelength of 1.6 cm in the deep region. They enter a shallow strip 4.8 cm wide at normal incidence and then return to deep water. The wave speed in the strip is 12 %s.' % CMS,
    [P(2, 2, r'求淺水帶中的波長。', r'Find the wavelength in the strip.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{12}{10}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ls_, 2),
       r'$\lambda=\dfrac{v}{f}=\dfrac{12}{10}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ls_, 2), '1M+1A'),
     P(1, 1, r'淺水帶中有多少個完整波長？', r'How many complete wavelengths are there in the strip?',
       r'$\dfrac{4.8}{1.2}=%d$ \quad 1A' % round(w / ls_), r'$\dfrac{4.8}{1.2}=%d$ \quad 1A' % round(w / ls_), '1A'),
     P(2, 2, r'求一個波峰穿過淺水帶所需的時間。', r'Find the time taken for a crest to cross the strip.',
       r'$t=\dfrac{4.8}{12}$ \quad 1M\\$=%s$ s \quad 1A' % sf(w / vs_, 2),
       r'$t=\dfrac{4.8}{12}$ \quad 1M\\$=%s$ s \quad 1A' % sf(w / vs_, 2), '1M+1A')],
    **figs(normal, 0.8, 0.6, 4, 4, strip=(3, '4.8 cm'))))

# SQ9 易：淺入深
ls_, vs_, vd_ = 1.2, 12.0, 18.0
f = vs_ / ls_
ld_ = vd_ / f
Q.append(sq(1,
    r'直線水波在淺水區的波長為 1.2 cm，波速為 12 %s。水波垂直進入深水區後波速變為 18 %s。' % (CMS, CMS),
    r'Straight water waves have a wavelength of 1.2 cm and a speed of 12 %s in a shallow region. After entering a deep region at normal incidence, the speed becomes 18 %s.' % (CMS, CMS),
    [P(2, 2, r'求水波的頻率。', r'Find the frequency of the waves.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{12}{1.2}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2),
       r'$f=\dfrac{v}{\lambda}=\dfrac{12}{1.2}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A'),
     P(2, 2, r'求水波在深水區的波長。', r'Find the wavelength in the deep region.',
       r'$\lambda=\dfrac{18}{10}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ld_, 2),
       r'$\lambda=\dfrac{18}{10}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ld_, 2), '1M+1A'),
     P(1, 2, r'一名學生說：「水波進入深水區後波速增大，所以頻率也增大。」他的說法是否正確？', r'A student says, "The waves speed up in the deep region, so the frequency also increases." Is he correct?',
       r'不正確；頻率由波源決定，不變，增大的是波長 \quad 1',
       r'No; the frequency is set by the source and is unchanged; it is the wavelength that increases \quad 1', '1')]))

# SQ10 中：糾正學生說法
f, ld_, ls_ = 8.0, 2.5, 1.75
vd_, vs_ = f * ld_, f * ls_
Q.append(sq(2,
    r'頻率為 8.0 Hz 的直線水波由深水區進入淺水區，深水區的波長為 2.5 cm，淺水區的波長為 1.75 cm。一名學生寫道：「淺水區的波長較短，是因為水波在淺水區的頻率較低。」',
    r'Straight water waves of frequency 8.0 Hz travel from a deep region into a shallow region. The wavelength is 2.5 cm in the deep region and 1.75 cm in the shallow region. A student writes, "The wavelength is shorter in the shallow region because the frequency there is lower."',
    [P(1, 2, r'指出該學生的錯誤。', r"Point out the student’s mistake.",
       r'頻率在兩區相同（由起波器決定）；波長較短是因為淺水區的波速較小 \quad 1',
       r'The frequency is the same in both regions (set by the dipper); the wavelength is shorter because the speed is smaller in shallow water \quad 1', '1'),
     P(2, 2, r'求水波在兩區的波速。', r'Find the wave speeds in the two regions.',
       r'深水：$v=(8.0)(2.5)=%s$ %s \quad 1A\\淺水：$v=(8.0)(1.75)=%s$ %s \quad 1A' % (sf(vd_), CMS, sf(vs_), CMS),
       r'Deep: $v=(8.0)(2.5)=%s$ %s \quad 1A\\Shallow: $v=(8.0)(1.75)=%s$ %s \quad 1A' % (sf(vd_), CMS, sf(vs_), CMS), '1A+1A'),
     P(1, 1, r'淺水區的波速是深水區的多少倍？', r'How many times the deep-water speed is the shallow-water speed?',
       r'$\dfrac{14.0}{20.0}=%s$ \quad 1A' % sf(vs_ / vd_, 2), r'$\dfrac{14.0}{20.0}=%s$ \quad 1A' % sf(vs_ / vd_, 2), '1A')]))

# SQ11 難：斜射圖，頻率加倍
a1, a2, v1, f = 55.0, 38.0, 22.0, 11.0
l1 = v1 / f
v2 = v1 * SIN(a2) / SIN(a1)
l2 = v2 / f
Q.append(sq(3,
    r'下圖是水波槽的俯視圖。頻率為 11 Hz 的直線水波由深水區斜射入淺水區，圖中標示了兩區的波陣面與交界所成的角。水波在深水區的波速為 22 %s。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 11 Hz travel obliquely from the deep region into the shallow region. The angles between the wavefronts and the boundary in the two regions are marked. The wave speed in the deep region is 22 %s.' % CMS,
    [P(1, 1, r'求深水區的波長。', r'Find the wavelength in the deep region.',
       r'$\lambda_1=\dfrac{22}{11}=%s$ cm \quad 1A' % sf(l1, 2), r'$\lambda_1=\dfrac{22}{11}=%s$ cm \quad 1A' % sf(l1, 2), '1A'),
     P(2, 3, r'求水波在淺水區的波速。', r'Find the wave speed in the shallow region.',
       r'$\dfrac{v_1}{v_2}=\dfrac{\sin55^\circ}{\sin38^\circ}$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v2), CMS),
       r'$\dfrac{v_1}{v_2}=\dfrac{\sin55^\circ}{\sin38^\circ}$ \quad 1M\\$v_2=%s$ %s \quad 1A' % (sf(v2), CMS), '1M+1A'),
     P(1, 1, r'求淺水區的波長。', r'Find the wavelength in the shallow region.',
       r'$\lambda_2=\dfrac{%s}{11}=%s$ cm \quad 1A' % (sf(v2), sf(l2)), r'$\lambda_2=\dfrac{%s}{11}=%s$ cm \quad 1A' % (sf(v2), sf(l2)), '1A'),
     P(2, 3, r'若把起波器的頻率加倍，淺水區的波陣面與交界所成的角會否改變？試加以解釋。', r'If the dipper frequency is doubled, will the angle between the wavefronts in the shallow region and the boundary change? Explain.',
       r'不會 \quad 1\\兩區波速只由水深決定，不變；$\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$ 不變（兩區波長都減半） \quad 1',
       r'No \quad 1\\The speeds depend only on depth and are unchanged, so $\dfrac{\sin\theta_1}{\sin\theta_2}=\dfrac{v_1}{v_2}$ is unchanged (both wavelengths halve) \quad 1', '1+1')],
    **figs(oblique, a1, a2, 0.85, lab1=r'55$^\circ$', lab2=r'38$^\circ$')))

# SQ12 中：頻率與波長數據表
fs_ = [5, 10, 15, 20]
ls_ = [3.0, 1.5, 1.0, 0.75]
rows = [({'zh': '頻率 / Hz', 'en': 'frequency / Hz'}, ['%d' % x for x in fs_]),
        ({'zh': '波長 / cm', 'en': 'wavelength / cm'}, ['3.0', '1.5', '1.0', '0.75'])]
vv = [a * b for a, b in zip(fs_, ls_)]
assert all(near(x, 15) for x in vv)
Q.append(sq(2,
    r'一名學生在水波槽的淺水區中，改變起波器的頻率，並量度水波的波長，結果如下表所示。水深保持不變。',
    r'In the shallow region of a ripple tank, a student changes the dipper frequency and measures the wavelength. The results are shown in the table. The depth is kept constant.',
    [P(2, 2, r'求每次量度中水波的波速。', r'Find the wave speed for each measurement.',
       r'$v=f\lambda$ \quad 1M\\四次都是 15 %s \quad 1A' % CMS,
       r'$v=f\lambda$ \quad 1M\\All four give 15 %s \quad 1A' % CMS, '1M+1A'),
     P(1, 2, r'從結果可得出甚麼結論？', r'What conclusion can be drawn from the results?',
       r'在相同水深下，水波的波速與頻率無關（波長與頻率成反比） \quad 1',
       r'At the same depth, the wave speed does not depend on the frequency (the wavelength is inversely proportional to the frequency) \quad 1', '1'),
     P(2, 2, r'預測頻率為 25 Hz 時的波長。', r'Predict the wavelength when the frequency is 25 Hz.',
       r'$\lambda=\dfrac{15}{25}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(15 / 25, 2),
       r'$\lambda=\dfrac{15}{25}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(15 / 25, 2), '1M+1A')],
    **tfig(rows, cw=1.3)))

# SQ13 易：概念
Q.append(sq(1,
    r'直線水波以斜角由深水區進入淺水區。',
    r'Straight water waves travel obliquely from a deep region into a shallow region.',
    [P(1, 2, r'甚麼是波的折射？', r'What is refraction of waves?',
       r'波由一種介質進入另一種介質（例如由深水進入淺水）時，因波速改變而改變傳播方向 \quad 1',
       r'The change in direction of waves when they pass from one medium into another (e.g. deep to shallow water) because their speed changes \quad 1', '1'),
     P(2, 2, r'頻率、波速及波長之中，哪些會改變？各怎樣改變？', r'Which of the frequency, wave speed and wavelength change, and how?',
       r'波速減小 \quad 1\\波長減小（頻率不變） \quad 1', r'The speed decreases \quad 1\\The wavelength decreases (the frequency is unchanged) \quad 1', '1+1'),
     P(1, 1, r'傳播方向偏向還是偏離法線？', r'Does the direction of travel bend towards or away from the normal?',
       r'偏向法線 \quad 1', r'Towards the normal \quad 1', '1')]))

# SQ14 中：水深逐漸變淺
Q.append(sq(2,
    r'一個海灣的海床由外海向岸邊逐漸升高，水深逐漸減少。直線海浪以斜角由外海向岸邊推進。',
    r'In a bay, the sea bed rises gradually from the open sea towards the shore, so the depth decreases gradually. Straight sea waves travel obliquely from the open sea towards the shore.',
    [P(1, 1, r'海浪接近岸邊時，波長怎樣改變？', r'How does the wavelength change as the waves approach the shore?',
       r'逐漸減小 \quad 1', r'It decreases gradually \quad 1', '1'),
     P(2, 2, r'描述海浪的傳播方向怎樣改變。', r'Describe how the direction of travel changes.',
       r'傳播方向逐漸（連續地）改變，不是在一條交界突然改變 \quad 1\\愈來愈接近垂直於海岸的方向 \quad 1',
       r'The direction changes gradually (continuously), not suddenly at a single boundary \quad 1\\It becomes closer and closer to the direction perpendicular to the shore \quad 1', '1+1'),
     P(2, 3, r'用波速解釋 (b) 的答案。', r'Explain your answer to (b) in terms of the wave speed.',
       r'水愈淺波速愈小 \quad 1\\每條波陣面較近岸（較淺）的部分走得較慢，所以波陣面不斷轉向，漸與岸平行 \quad 1',
       r'The shallower the water, the lower the speed \quad 1\\The part of each wavefront nearer the shore (shallower) moves more slowly, so the wavefront keeps turning until it is nearly parallel to the shore \quad 1', '1+1')]))

# SQ15 中：兩步計算
v1, th1, l1, th2 = 30.0, 40.0, 2.5, 25.0
f = v1 / l1
v2 = v1 * SIN(th2) / SIN(th1)
l2 = v2 / f
Q.append(sq(2,
    r'下圖是水波槽的俯視圖。直線水波由深水區斜射入淺水區。深水區的波速為 30 %s，波長為 2.5 cm；兩區的波陣面與交界所成的角如圖所示。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves travel obliquely from the deep region into the shallow region. In the deep region the speed is 30 %s and the wavelength is 2.5 cm. The angles between the wavefronts and the boundary in the two regions are shown.' % CMS,
    [P(1, 1, r'求水波的頻率。', r'Find the frequency of the waves.',
       r'$f=\dfrac{30}{2.5}=%s$ Hz \quad 1A' % sf(f, 2), r'$f=\dfrac{30}{2.5}=%s$ Hz \quad 1A' % sf(f, 2), '1A'),
     P(2, 3, r'求水波在淺水區的波速。', r'Find the wave speed in the shallow region.',
       r'$v_2=30\times\dfrac{\sin25^\circ}{\sin40^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v2), CMS),
       r'$v_2=30\times\dfrac{\sin25^\circ}{\sin40^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v2), CMS), '1M+1A'),
     P(2, 2, r'求淺水區的波長。', r'Find the wavelength in the shallow region.',
       r'$\lambda_2=\dfrac{v_2}{f}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(v2), sf(l2)),
       r'$\lambda_2=\dfrac{v_2}{f}=\dfrac{%s}{12}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(v2), sf(l2)), '1M+1A')],
    **figs(oblique, th1, th2, 0.85, lab1=r'40$^\circ$', lab2=r'25$^\circ$')))

# SQ16 易：由距離和時間求波速、波長
dd, ds, tt, f = 18.0, 12.0, 1.5, 8.0
vd_, vs_ = dd / tt, ds / tt
Q.append(sq(1,
    r'在水波槽中，深水區的一個波峰在 1.5 s 內前進 18 cm，淺水區的一個波峰在 1.5 s 內前進 12 cm。起波器的頻率為 8.0 Hz。',
    r'In a ripple tank, a crest in the deep region travels 18 cm in 1.5 s, and a crest in the shallow region travels 12 cm in 1.5 s. The frequency of the dipper is 8.0 Hz.',
    [P(2, 2, r'求水波在兩區的波速。', r'Find the wave speeds in the two regions.',
       r'深水：$\dfrac{18}{1.5}=%s$ %s \quad 1A\\淺水：$\dfrac{12}{1.5}=%s$ %s \quad 1A' % (sf(vd_, 2), CMS, sf(vs_, 2), CMS),
       r'Deep: $\dfrac{18}{1.5}=%s$ %s \quad 1A\\Shallow: $\dfrac{12}{1.5}=%s$ %s \quad 1A' % (sf(vd_, 2), CMS, sf(vs_, 2), CMS), '1A+1A'),
     P(2, 2, r'求水波在兩區的波長。', r'Find the wavelengths in the two regions.',
       r'深水：$\dfrac{12}{8.0}=%s$ cm \quad 1A\\淺水：$\dfrac{8.0}{8.0}=%s$ cm \quad 1A' % (sf(vd_ / f, 2), sf(vs_ / f, 2)),
       r'Deep: $\dfrac{12}{8.0}=%s$ cm \quad 1A\\Shallow: $\dfrac{8.0}{8.0}=%s$ cm \quad 1A' % (sf(vd_ / f, 2), sf(vs_ / f, 2)), '1A+1A')]))

# SQ17 中：設計實驗
Q.append(sq(2,
    r'一名學生想用水波槽研究水波的波速怎樣隨水深改變。他有一個水波槽、直起波器、頻閃燈、直尺及多塊厚度不同的玻璃片。',
    r'A student wants to use a ripple tank to investigate how the speed of water waves depends on the depth. He has a ripple tank, a straight dipper, a stroboscopic lamp, a ruler and several glass plates of different thicknesses.',
    [P(3, 4, r'描述實驗步驟。', r'Describe the procedure.',
       r'在槽底放玻璃片，量度玻璃片上方的水深 \quad 1\\用頻閃燈令波紋看似靜止，量度多個波長的總長，求波長 \quad 1\\用 $v=f\lambda$ 求波速；換不同厚度的玻璃片，重複實驗 \quad 1',
       r'Place a glass plate in the tank and measure the depth of water above it \quad 1\\Use the stroboscopic lamp to freeze the pattern; measure the length of several wavelengths to find the wavelength \quad 1\\Find the speed using $v=f\lambda$; repeat with plates of different thicknesses \quad 1', '1+1+1'),
     P(1, 1, r'寫出一個須保持不變的變量。', r'State one variable that should be kept constant.',
       r'起波器的頻率（或其他合理答案） \quad 1', r'The frequency of the dipper (or other reasonable answer) \quad 1', '1'),
     P(1, 1, r'預期結果是甚麼？', r'What is the expected result?',
       r'水愈淺，波長愈短，波速愈小 \quad 1', r'The shallower the water, the shorter the wavelength and the lower the speed \quad 1', '1')]))

# SQ18 難：由角度求波速比，再預測
a1, a2 = 45.0, 30.0
k = SIN(a2) / SIN(a1)
a3 = 60.0
a4 = ASIN(k * SIN(a3))
Q.append(sq(3,
    r'下圖是水波槽的俯視圖。直線水波由深水區斜射入淺水區，深水區的波陣面與交界成 45%s，淺水區的波陣面與交界成 30%s。' % (DEG, DEG),
    r'The figure shows the top view of a ripple tank. Straight water waves travel obliquely from the deep region into the shallow region. The wavefronts make 45%s with the boundary in the deep region and 30%s in the shallow region.' % (DEG, DEG),
    [P(2, 2, r'求淺水區波速與深水區波速的比 $\dfrac{v_2}{v_1}$。', r'Find the ratio of the speed in the shallow region to that in the deep region, $\dfrac{v_2}{v_1}$.',
       r'$\dfrac{v_2}{v_1}=\dfrac{\sin30^\circ}{\sin45^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(k),
       r'$\dfrac{v_2}{v_1}=\dfrac{\sin30^\circ}{\sin45^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(k), '1M+1A'),
     P(2, 3, r'若起波器轉向，令深水區的波陣面與交界成 60%s，求淺水區的波陣面與交界所成的角。' % DEG, r'If the dipper is turned so that the wavefronts in the deep region make 60%s with the boundary, find the angle between the wavefronts in the shallow region and the boundary.' % DEG,
       r'$\sin\theta=%s\sin60^\circ$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(k), sf(a4)),
       r'$\sin\theta=%s\sin60^\circ$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(k), sf(a4)), '1M+1A'),
     P(1, 1, r'淺水區波長與深水區波長的比是多少？', r'What is the ratio of the wavelength in the shallow region to that in the deep region?',
       r'$%s$（與波速比相同） \quad 1A' % sf(k), r'$%s$ (same as the speed ratio) \quad 1A' % sf(k), '1A')],
    **figs(oblique, a1, a2, 0.85, lab1=r'45$^\circ$', lab2=r'30$^\circ$')))

# SQ19 中：由圖（淺入深）求頻率
ls_, ld_, vd_ = 0.8, 1.2, 18.0
f = vd_ / ld_
vs_ = f * ls_
Q.append(sq(2,
    r'下圖是水波槽的俯視圖，直線水波由淺水區垂直射入深水區，圖中標示了兩區相鄰波陣面的距離。水波在深水區的波速為 18 %s。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves travel from the shallow region into the deep region at normal incidence. The separations of adjacent wavefronts in the two regions are marked. The wave speed in the deep region is 18 %s.' % CMS,
    [P(2, 2, r'求水波的頻率。', r'Find the frequency of the waves.',
       r'$f=\dfrac{18}{1.2}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), r'$f=\dfrac{18}{1.2}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A'),
     P(1, 1, r'求水波在淺水區的波速。', r'Find the wave speed in the shallow region.',
       r'$v=(15)(0.8)=%s$ %s \quad 1A' % (sf(vs_, 2), CMS), r'$v=(15)(0.8)=%s$ %s \quad 1A' % (sf(vs_, 2), CMS), '1A'),
     P(2, 2, r'若把起波器的頻率調至 10 Hz，求兩區的新波長。', r'If the dipper frequency is changed to 10 Hz, find the new wavelengths in the two regions.',
       r'淺水：$\dfrac{12}{10}=%s$ cm \quad 1A\\深水：$\dfrac{18}{10}=%s$ cm \quad 1A' % (sf(vs_ / 10, 2), sf(vd_ / 10, 2)),
       r'Shallow: $\dfrac{12}{10}=%s$ cm \quad 1A\\Deep: $\dfrac{18}{10}=%s$ cm \quad 1A' % (sf(vs_ / 10, 2), sf(vd_ / 10, 2)), '1A+1A')],
    **figs(normal, 0.6, 0.9, 5, 4, d1=(1, 2, '0.8 cm'), d2=(1, 2, '1.2 cm'), first='shallow')))

# SQ20 易：兩區波長求波速比及頻率
ld_, ls_, vd_ = 1.6, 1.2, 24.0
f = vd_ / ld_
Q.append(sq(1,
    r'下圖是水波槽的俯視圖，直線水波由深水區垂直射入淺水區，圖中標示了兩區相鄰波陣面的距離。',
    r'The figure shows the top view of a ripple tank. Straight water waves travel from the deep region into the shallow region at normal incidence. The separations of adjacent wavefronts in the two regions are marked.',
    [P(2, 2, r'求淺水區波速與深水區波速的比。', r'Find the ratio of the wave speed in the shallow region to that in the deep region.',
       r'頻率不變，$v\propto\lambda$ \quad 1M\\$\dfrac{v_s}{v_d}=\dfrac{1.2}{1.6}=%s$ \quad 1A' % sf(ls_ / ld_),
       r'The frequency is unchanged, so $v\propto\lambda$ \quad 1M\\$\dfrac{v_s}{v_d}=\dfrac{1.2}{1.6}=%s$ \quad 1A' % sf(ls_ / ld_), '1M+1A'),
     P(2, 2, r'若水波在深水區的波速為 24 %s，求水波的頻率。' % CMS, r'If the wave speed in the deep region is 24 %s, find the frequency.' % CMS,
       r'$f=\dfrac{24}{1.6}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), r'$f=\dfrac{24}{1.6}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A')],
    **figs(normal, 1.0, 0.75, 4, 5, d1=(1, 2, '1.6 cm'), d2=(1, 2, '1.2 cm'))))

# =====================================================================
# 波的衍射 SQ（10）
# =====================================================================
CUR = 'diff'

# DS1 易
v, f, gw = 18.0, 15.0, 1.0
lam = v / f
Q.append(sq(1,
    r'下圖是水波槽的俯視圖。直線水波射向障礙物上一個闊 1.0 cm 的缺口。水波的波速為 18 %s，頻率為 15 Hz。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves are incident on a gap 1.0 cm wide in a barrier. The wave speed is 18 %s and the frequency is 15 Hz.' % CMS,
    [P(1, 2, r'寫出令衍射明顯的條件。', r'State the condition for diffraction to be significant.',
       r'缺口闊度與波長相近或比波長小 \quad 1', r'The gap width is comparable to or smaller than the wavelength \quad 1', '1'),
     P(2, 2, r'求水波的波長，並判斷這缺口能否產生明顯的衍射。', r'Find the wavelength and decide whether this gap gives significant diffraction.',
       r'$\lambda=\dfrac{18}{15}=%s$ cm \quad 1A\\缺口（1.0 cm）與波長相近，衍射明顯 \quad 1' % sf(lam, 2),
       r'$\lambda=\dfrac{18}{15}=%s$ cm \quad 1A\\The gap (1.0 cm) is comparable to the wavelength, so diffraction is significant \quad 1' % sf(lam, 2), '1A+1'),
     P(1, 1, r'缺口後衍射波的波長是多少？', r'What is the wavelength of the diffracted waves after the gap?',
       r'%s cm（不變） \quad 1' % sf(lam, 2), r'%s cm (unchanged) \quad 1' % sf(lam, 2), '1')],
    **figs(gapfig, 0.85, 4, 5, 0.6, 'narrow')))

# DS2 中：設計實驗
Q.append(sq(2,
    r'一名學生想用水波槽研究缺口闊度對水波衍射的影響。',
    r'A student wants to use a ripple tank to investigate how the gap width affects the diffraction of water waves.',
    [P(3, 4, r'描述實驗步驟。', r'Describe the procedure.',
       r'用兩塊障礙物在槽中圍出一個缺口，用直起波器產生直線水波射向缺口 \quad 1\\觀察（或用頻閃燈凝住）缺口後的波紋 \quad 1\\逐步改變缺口闊度，每次觀察衍射波散開的程度 \quad 1',
       r'Use two barriers to form a gap and use a straight dipper to send straight waves towards it \quad 1\\Observe (or freeze with a stroboscopic lamp) the pattern after the gap \quad 1\\Change the gap width step by step and observe how much the waves spread each time \quad 1', '1+1+1'),
     P(1, 1, r'寫出一個須保持不變的變量。', r'State one variable that should be kept constant.',
       r'起波器的頻率（波長）或水深 \quad 1', r'The dipper frequency (wavelength) or the water depth \quad 1', '1'),
     P(1, 2, r'預期結果是甚麼？', r'What is the expected result?',
       r'缺口愈窄（愈接近波長），波散開得愈多，衍射愈明顯 \quad 1', r'The narrower the gap (the closer to the wavelength), the more the waves spread, i.e. the more significant the diffraction \quad 1', '1')]))

# DS3 中：港口
v, T_, gw = 10.0, 6.0, 50.0
lam = v * T_
Q.append(sq(2,
    r'一個港口的入口闊 50 m。港外海浪的波速為 10 %s，週期為 6.0 s。' % MS,
    r'The entrance of a harbour is 50 m wide. Outside the harbour the sea waves travel at 10 %s with a period of 6.0 s.' % MS,
    [P(2, 2, r'求海浪的波長。', r'Find the wavelength of the sea waves.',
       r'$\lambda=vT=(10)(6.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), r'$\lambda=vT=(10)(6.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(2, 2, r'海浪進入港口後會否明顯散開？試加以解釋。', r'Will the waves spread out significantly after entering the harbour? Explain.',
       r'會 \quad 1\\入口闊度（50 m）與波長（60 m）相近，衍射明顯 \quad 1',
       r'Yes \quad 1\\The entrance width (50 m) is comparable to the wavelength (60 m), so diffraction is significant \quad 1', '1+1'),
     P(1, 2, r'停泊在入口一邊防波堤正後方的小艇，雖然不在入口的正前方，仍會隨海浪搖晃。解釋原因。', r'A small boat moored directly behind the breakwater on one side of the entrance, not in line with the entrance, still rocks with the waves. Explain why.',
       r'海浪通過入口後衍射，散開到防波堤後面的水域 \quad 1', r'The waves diffract at the entrance and spread into the water behind the breakwater \quad 1', '1')]))

# DS4 中：門口與聲音
vs, f1, f2, dw = 340.0, 170.0, 3400.0, 0.90
l1, l2 = vs / f1, vs / f2
Q.append(sq(2,
    r'課室內的揚聲器播放音樂，門口闊 0.90 m。一名學生站在走廊上，從門口看不見揚聲器。聲音在空氣中的速率為 340 %s。' % MS,
    r'A loudspeaker in a classroom plays music. The doorway is 0.90 m wide. A student standing in the corridor cannot see the loudspeaker through the doorway. The speed of sound in air is 340 %s.' % MS,
    [P(2, 2, r'求頻率為 170 Hz 及 3400 Hz 的聲音的波長。', r'Find the wavelengths of sounds of frequencies 170 Hz and 3400 Hz.',
       r'$\lambda=\dfrac{340}{170}=%s$ m \quad 1A\\$\lambda=\dfrac{340}{3400}=%s$ m \quad 1A' % (sf(l1, 2), sf(l2, 2)),
       r'$\lambda=\dfrac{340}{170}=%s$ m \quad 1A\\$\lambda=\dfrac{340}{3400}=%s$ m \quad 1A' % (sf(l1, 2), sf(l2, 2)), '1A+1A'),
     P(2, 3, r'哪一個頻率的聲音在門口衍射較明顯？試加以解釋。', r'Sound of which frequency diffracts more significantly at the doorway? Explain.',
       r'170 Hz \quad 1\\其波長（2.0 m）與門口闊度相近（甚至較大），而 3400 Hz 的波長（0.10 m）比門口小得多 \quad 1',
       r'170 Hz \quad 1\\Its wavelength (2.0 m) is comparable to (even larger than) the doorway, while that of 3400 Hz (0.10 m) is much smaller \quad 1', '1+1'),
     P(1, 2, r'該學生聽到的音樂與課室內聽到的有何不同？', r'How does the music heard by the student differ from that heard inside the classroom?',
       r'低音（低頻）部分相對較清楚，高音（高頻）部分較弱 \quad 1', r'The bass (low-frequency) part is relatively clearer and the treble (high-frequency) part is weaker \quad 1', '1')]))

# DS5 難：無線電波與山
c = 3.0e8
fa, ff, ft = 900e3, 100e6, 600e6
la, lf, lt = c / fa, c / ff, c / ft
Q.append(sq(3,
    r'一個村莊位於一座小山後面，山與村莊相距數百米。附近有一個中波電台（頻率 900 kHz）和一個調頻電台（頻率 100 MHz）。無線電波的速率為 $3.0\times10^{8}$ %s。' % MS,
    r'A village lies behind a small hill a few hundred metres away. There is a medium-wave (AM) station of frequency 900 kHz and an FM station of frequency 100 MHz nearby. The speed of radio waves is $3.0\times10^{8}$ %s.' % MS,
    [P(2, 2, r'求兩個電台的無線電波波長。', r'Find the wavelengths of the radio waves from the two stations.',
       r'中波：$\dfrac{3.0\times10^{8}}{900\times10^{3}}=%s$ m \quad 1A\\調頻：$\dfrac{3.0\times10^{8}}{100\times10^{6}}=%s$ m \quad 1A' % (sf(la), sf(lf, 2)),
       r'AM: $\dfrac{3.0\times10^{8}}{900\times10^{3}}=%s$ m \quad 1A\\FM: $\dfrac{3.0\times10^{8}}{100\times10^{6}}=%s$ m \quad 1A' % (sf(la), sf(lf, 2)), '1A+1A'),
     P(2, 3, r'村民發現中波電台的接收比調頻電台好。用衍射解釋。', r'The villagers find that reception of the AM station is better than that of the FM station. Explain in terms of diffraction.',
       r'中波波長（約 %s m）與山的大小相近，可繞過山衍射到山後 \quad 1\\調頻波長只有 %s m，比山小得多，衍射不明顯，村莊處於「陰影」中 \quad 1' % (sf(la), sf(lf, 2)),
       r'The AM wavelength (about %s m) is comparable to the size of the hill, so the waves diffract round it \quad 1\\The FM wavelength is only %s m, much smaller than the hill, so diffraction is insignificant and the village is in the shadow \quad 1' % (sf(la), sf(lf, 2)), '1+1'),
     P(1, 2, r'電視訊號的頻率約為 600 MHz。解釋為何要在山上建中繼站，村莊才能接收電視訊號。', r'Television signals have a frequency of about 600 MHz. Explain why a relay station on the hill is needed for the village to receive them.',
       r'波長只有 %s m，幾乎不會繞過山衍射，須由山上的中繼站直接發射到村莊 \quad 1' % sf(lt, 2),
       r'The wavelength is only %s m, so the signals hardly diffract round the hill; a relay station on the hill must transmit directly to the village \quad 1' % sf(lt, 2), '1')]))

# DS6 易：概念
Q.append(sq(1,
    r'直線水波通過障礙物上一個窄缺口後發生衍射。缺口兩邊的水深相同。',
    r'Straight water waves diffract after passing through a narrow gap in a barrier. The depth is the same on both sides of the barrier.',
    [P(1, 2, r'甚麼是衍射？', r'What is diffraction?',
       r'波通過缺口或繞過障礙物邊緣時散開的現象 \quad 1', r'The spreading out of waves when they pass through a gap or round the edge of an obstacle \quad 1', '1'),
     P(2, 2, r'與入射波比較，衍射波的頻率、波速及波長中，哪些保持不變？', r'Compared with the incident waves, which of the frequency, speed and wavelength of the diffracted waves remain unchanged?',
       r'三者都不變 \quad 1\\頻率由波源決定；水深相同所以波速不變，因此波長亦不變 \quad 1',
       r'All three are unchanged \quad 1\\The frequency is set by the source; the depth is the same so the speed is unchanged, hence the wavelength is unchanged \quad 1', '1+1'),
     P(1, 2, r'解釋為何離缺口愈遠，衍射波的振幅愈小。', r'Explain why the amplitude of the diffracted waves decreases with distance from the gap.',
       r'波的能量散布在愈來愈長的圓弧形波陣面上 \quad 1', r'The energy of the waves spreads over longer and longer circular wavefronts \quad 1', '1')]))

# DS7 中：改變頻率
v, fa, fb, gw = 20.0, 10.0, 25.0, 2.0
la, lb = v / fa, v / fb
Q.append(sq(2,
    r'下圖是水波槽的俯視圖。頻率為 10 Hz 的直線水波通過一個闊 2.0 cm 的缺口，缺口後的波陣面差不多是圓弧形。水波的波速為 20 %s。' % CMS,
    r'The figure shows the top view of a ripple tank. Straight water waves of frequency 10 Hz pass through a gap 2.0 cm wide, and the wavefronts after the gap are almost circular. The wave speed is 20 %s.' % CMS,
    [P(2, 2, r'求頻率為 10 Hz 及 25 Hz 時水波的波長。', r'Find the wavelengths of the waves at frequencies 10 Hz and 25 Hz.',
       r'$\dfrac{20}{10}=%s$ cm \quad 1A\\$\dfrac{20}{25}=%s$ cm \quad 1A' % (sf(la, 2), sf(lb, 2)),
       r'$\dfrac{20}{10}=%s$ cm \quad 1A\\$\dfrac{20}{25}=%s$ cm \quad 1A' % (sf(la, 2), sf(lb, 2)), '1A+1A'),
     P(2, 3, r'若把起波器的頻率調至 25 Hz，缺口後的波紋會怎樣改變？試加以解釋。', r'If the dipper frequency is changed to 25 Hz, how will the pattern after the gap change? Explain.',
       r'波陣面較密，中間部分較直，散開較少（衍射較不明顯） \quad 1\\波長（0.80 cm）比缺口（2.0 cm）小得多 \quad 1',
       r'The wavefronts are closer together, straighter in the middle and spread less (less significant diffraction) \quad 1\\The wavelength (0.80 cm) is much smaller than the gap (2.0 cm) \quad 1', '1+1')],
    **figs(gapfig, 0.85, 4, 5, 0.75, 'narrow')))

# DS8 難：折射與衍射結合
vd_, f, vs_, gw = 30.0, 10.0, 15.0, 3.0
assert near(vd_ / f, gw) and near(vs_ / f, 1.5)
ld_, ls_ = vd_ / f, vs_ / f
fn = vs_ / gw
Q.append(sq(3,
    r'頻率為 10 Hz 的直線水波在深水區的波速為 30 %s。一塊有 3.0 cm 闊缺口的障礙物放在淺水區中，水波在淺水區的波速為 15 %s。' % (CMS, CMS),
    r'Straight water waves of frequency 10 Hz travel at 30 %s in a deep region. A barrier with a 3.0 cm gap is placed in a shallow region, where the wave speed is 15 %s.' % (CMS, CMS),
    [P(2, 2, r'求水波在深水區及淺水區的波長。', r'Find the wavelengths in the deep and shallow regions.',
       r'深水：$\dfrac{30}{10}=%s$ cm \quad 1A\\淺水：$\dfrac{15}{10}=%s$ cm \quad 1A' % (sf(ld_, 2), sf(ls_, 2)),
       r'Deep: $\dfrac{30}{10}=%s$ cm \quad 1A\\Shallow: $\dfrac{15}{10}=%s$ cm \quad 1A' % (sf(ld_, 2), sf(ls_, 2)), '1A+1A'),
     P(2, 3, r'與把障礙物放在深水區比較，水波在淺水區通過缺口後的衍射較明顯還是較不明顯？試加以解釋。', r'Compared with placing the barrier in the deep region, is diffraction after the gap more or less significant in the shallow region? Explain.',
       r'較不明顯 \quad 1\\淺水區波長（1.5 cm）只是缺口的一半，而深水區波長（3.0 cm）等於缺口 \quad 1',
       r'Less significant \quad 1\\The shallow-water wavelength (1.5 cm) is only half the gap, while the deep-water wavelength (3.0 cm) equals the gap \quad 1', '1+1'),
     P(2, 2, r'若要令淺水區中的波長等於缺口闊度，起波器的頻率應調至多少？', r'To make the wavelength in the shallow region equal to the gap width, what should the dipper frequency be?',
       r'$f=\dfrac{15}{3.0}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fn, 2), r'$f=\dfrac{15}{3.0}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fn, 2), '1M+1A')]))

# DS9 中：評論學生說法
v, f = 15.0, 10.0
lam = v / f
Q.append(sq(2,
    r'水波槽中水波的波速為 15 %s，頻率為 10 Hz。一名學生說：「缺口愈窄，衍射愈明顯，所以用 0.3 cm 的缺口觀察衍射一定比用 1.5 cm 的缺口好。」' % CMS,
    r'In a ripple tank the waves travel at 15 %s with frequency 10 Hz. A student says, "The narrower the gap, the more significant the diffraction, so a 0.3 cm gap is always better than a 1.5 cm gap for observing diffraction."' % CMS,
    [P(1, 1, r'求水波的波長。', r'Find the wavelength.',
       r'$\lambda=\dfrac{15}{10}=%s$ cm \quad 1A' % sf(lam, 2), r'$\lambda=\dfrac{15}{10}=%s$ cm \quad 1A' % sf(lam, 2), '1A'),
     P(2, 3, r'評論該學生的說法。', r"Comment on the student’s statement.",
       r'1.5 cm 的缺口與波長相同，已有明顯衍射 \quad 1\\0.3 cm 的缺口雖然令波散開，但通過的能量很少，衍射波很弱，難以觀察 \quad 1',
       r'The 1.5 cm gap equals the wavelength and already gives significant diffraction \quad 1\\The 0.3 cm gap spreads the waves, but very little energy passes through, so the diffracted waves are weak and hard to see \quad 1', '1+1')]))

# DS10 易：小島與大島
v, T_ = 8.0, 5.0
lam = v * T_
Q.append(sq(1,
    r'下圖是海面的俯視圖（不按比例）。直線海浪向右推進，前面有一個闊約 30 m 的小島 X 和一個闊約 2 km 的島 Y。海浪的波速為 8.0 %s，週期為 5.0 s。' % MS,
    r'The figure is a top view of the sea (not to scale). Straight sea waves travel to the right towards islet X, about 30 m across, and island Y, about 2 km across. The waves travel at 8.0 %s with a period of 5.0 s.' % MS,
    [P(2, 2, r'求海浪的波長。', r'Find the wavelength of the sea waves.',
       r'$\lambda=vT=(8.0)(5.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), r'$\lambda=vT=(8.0)(5.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(lam, 2), '1M+1A'),
     P(1, 1, r'哪一個島的正後方水面較平靜？', r'Behind which island is the water calmer?',
       r'島 Y \quad 1', r'Island Y \quad 1', '1'),
     P(2, 3, r'解釋 (b) 的答案。', r'Explain your answer to (b).',
       r'X 的大小與波長（40 m）相近，海浪繞過 X 衍射，到達其後方 \quad 1\\Y 比波長大得多，衍射只在邊緣附近發生，Y 後方大部分水域沒有海浪 \quad 1',
       r'X is comparable in size to the wavelength (40 m), so the waves diffract round X and reach the water behind it \quad 1\\Y is much larger than the wavelength, so diffraction only occurs near its edges and most of the water behind Y receives no waves \quad 1', '1+1')],
    **figs(islands)))

# =====================================================================
# 波的折射 S（13）
# =====================================================================
CUR = 'refr'

v1, v2, l1 = 25.0, 15.0, 2.0
l2 = l1 * v2 / v1
Q.append(s(1, 2, 3,
    r'直線水波在深水區的波速為 25 %s，波長為 2.0 cm。水波進入淺水區後波速變為 15 %s。求淺水區的波長。' % (CMS, CMS),
    r'Straight water waves have a speed of 25 %s and a wavelength of 2.0 cm in a deep region. In a shallow region the speed becomes 15 %s. Find the wavelength in the shallow region.' % (CMS, CMS),
    r'頻率不變，$\lambda_2=2.0\times\dfrac{15}{25}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2, 2),
    r'The frequency is unchanged, $\lambda_2=2.0\times\dfrac{15}{25}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l2, 2)))

l2, f = 0.90, 15.0
Q.append(s(1, 2, 3,
    r'頻率為 15 Hz 的直線水波在淺水區的波長為 0.90 cm。求水波在淺水區的波速。',
    r'Straight water waves of frequency 15 Hz have a wavelength of 0.90 cm in a shallow region. Find the wave speed in the shallow region.',
    r'$v=f\lambda=(15)(0.90)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(f * l2), CMS),
    r'$v=f\lambda=(15)(0.90)$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(f * l2), CMS)))

l1, k = 2.5, 0.80
Q.append(s(1, 2, 3,
    r'直線水波由深水區進入淺水區，淺水區的波速是深水區的 0.80 倍。深水區的波長為 2.5 cm。求淺水區的波長。',
    r'Straight water waves travel from a deep region into a shallow region, where the speed is 0.80 times that in the deep region. The wavelength in the deep region is 2.5 cm. Find the wavelength in the shallow region.',
    r'$\lambda\propto v$（頻率不變） \quad 1M\\$\lambda_2=2.5\times0.80=%s$ cm \quad 1A' % sf(l1 * k, 2),
    r'$\lambda\propto v$ (frequency unchanged) \quad 1M\\$\lambda_2=2.5\times0.80=%s$ cm \quad 1A' % sf(l1 * k, 2)))

vd_, ld_ = 21.0, 1.5
Q.append(s(1, 2, 3,
    r'直線水波在深水區的波速為 21 %s，波長為 1.5 cm。水波進入淺水區後，求水波在淺水區的頻率。' % CMS,
    r'Straight water waves have a speed of 21 %s and a wavelength of 1.5 cm in a deep region. Find the frequency of the waves after they enter a shallow region.' % CMS,
    r'$f=\dfrac{v}{\lambda}=\dfrac{21}{1.5}=%s$ Hz \quad 1M+1A\\頻率在淺水區不變，仍為 %s Hz' % (sf(vd_ / ld_, 2), sf(vd_ / ld_, 2)),
    r'$f=\dfrac{v}{\lambda}=\dfrac{21}{1.5}=%s$ Hz \quad 1M+1A\\The frequency is unchanged in the shallow region: %s Hz' % (sf(vd_ / ld_, 2), sf(vd_ / ld_, 2))))

T_, vd_, vs_ = 12.0, 15.0, 5.0
Q.append(s(2, 2, 3,
    r'海浪的週期為 12 s，在深海的波速為 15 %s。海浪到達近岸淺水處後波速減至 5.0 %s。求海浪在深海及淺水處的波長。' % (MS, MS),
    r'Sea waves have a period of 12 s and a speed of 15 %s in deep sea. Near the shore the speed falls to 5.0 %s. Find the wavelengths in deep sea and near the shore.' % (MS, MS),
    r'深海：$\lambda=vT=(15)(12)=%s$ m \quad 1A\\淺水：$\lambda=(5.0)(12)=%s$ m \quad 1A' % (sf(vd_ * T_, 3), sf(vs_ * T_, 2)),
    r'Deep sea: $\lambda=vT=(15)(12)=%s$ m \quad 1A\\Near shore: $\lambda=(5.0)(12)=%s$ m \quad 1A' % (sf(vd_ * T_, 3), sf(vs_ * T_, 2))))

l2, f, w = 1.5, 10.0, 9.0
v2 = l2 * f
Q.append(s(2, 2, 3,
    r'頻率為 10 Hz 的直線水波在一條闊 9.0 cm 的淺水帶中的波長為 1.5 cm。求一個波峰穿過淺水帶所需的時間。',
    r'Straight water waves of frequency 10 Hz have a wavelength of 1.5 cm in a shallow strip 9.0 cm wide. Find the time taken for a crest to cross the strip.',
    r'$v=f\lambda=(10)(1.5)=15$ %s \quad 1M\\$t=\dfrac{9.0}{15}=%s$ s \quad 1A' % (CMS, sf(w / v2, 2)),
    r'$v=f\lambda=(10)(1.5)=15$ %s \quad 1M\\$t=\dfrac{9.0}{15}=%s$ s \quad 1A' % (CMS, sf(w / v2, 2))))

th1, v1, v2 = 35.0, 20.0, 14.0
th2 = ASIN(v2 / v1 * SIN(th1))
Q.append(s(2, 2, 3,
    r'直線水波由深水區斜射入淺水區，深水區的波陣面與交界成 35%s。水波在深水區及淺水區的波速分別為 20 %s 及 14 %s。求淺水區的波陣面與交界所成的角。' % (DEG, CMS, CMS),
    r'Straight water waves travel obliquely from a deep region into a shallow region, with wavefronts making 35%s with the boundary in the deep region. The speeds in the deep and shallow regions are 20 %s and 14 %s. Find the angle between the wavefronts in the shallow region and the boundary.' % (DEG, CMS, CMS),
    r'$\dfrac{\sin35^\circ}{\sin\theta}=\dfrac{20}{14}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2),
    r'$\dfrac{\sin35^\circ}{\sin\theta}=\dfrac{20}{14}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th2)))

a1, a2, v1 = 70.0, 45.0, 26.0
v2 = v1 * SIN(a2) / SIN(a1)
Q.append(s(2, 2, 3,
    r'直線水波由深水區斜射入淺水區。兩區的波陣面與交界分別成 70%s 及 45%s。水波在深水區的波速為 26 %s。求水波在淺水區的波速。' % (DEG, DEG, CMS),
    r'Straight water waves travel obliquely from a deep region into a shallow region. The wavefronts make 70%s and 45%s with the boundary in the two regions respectively. The speed in the deep region is 26 %s. Find the speed in the shallow region.' % (DEG, DEG, CMS),
    r'$v_2=26\times\dfrac{\sin45^\circ}{\sin70^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v2), CMS),
    r'$v_2=26\times\dfrac{\sin45^\circ}{\sin70^\circ}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(v2), CMS)))

span, mag, f = 9.0, 2.0, 12.0
lam = span / 5 / mag
Q.append(s(2, 3, 4,
    r'水波槽中淺水區的水波影像投射到屏幕上，影像是實際大小的 2.0 倍。屏幕上 6 條相鄰亮線中第 1 條與第 6 條相距 9.0 cm。起波器的頻率為 12 Hz。求水波在淺水區的波速。',
    r'An image of the waves in the shallow region of a ripple tank is projected onto a screen at 2.0 times the actual size. On the screen, the 1st and the 6th of 6 adjacent bright lines are 9.0 cm apart. The dipper frequency is 12 Hz. Find the wave speed in the shallow region.',
    r'屏幕上 $\lambda=\dfrac{9.0}{5}=1.8$ cm \quad 1M\\實際 $\lambda=\dfrac{1.8}{2.0}=0.90$ cm \quad 1M\\$v=(12)(0.90)=%s$ %s \quad 1A' % (sf(f * lam), CMS),
    r'On the screen $\lambda=\dfrac{9.0}{5}=1.8$ cm \quad 1M\\Actual $\lambda=\dfrac{1.8}{2.0}=0.90$ cm \quad 1M\\$v=(12)(0.90)=%s$ %s \quad 1A' % (sf(f * lam), CMS)))

la_, fa, fb = 1.6, 9.0, 12.0
Q.append(s(2, 2, 3,
    r'起波器的頻率為 9.0 Hz 時，水波在淺水區的波長為 1.6 cm。若頻率改為 12 Hz，水深不變，求淺水區的新波長。',
    r'When the dipper frequency is 9.0 Hz, the wavelength in the shallow region is 1.6 cm. If the frequency is changed to 12 Hz with the depth unchanged, find the new wavelength in the shallow region.',
    r'波速不變：$v=(9.0)(1.6)=14.4$ %s \quad 1M\\$\lambda=\dfrac{14.4}{12}=%s$ cm \quad 1A' % (CMS, sf(la_ * fa / fb, 2)),
    r'The speed is unchanged: $v=(9.0)(1.6)=14.4$ %s \quad 1M\\$\lambda=\dfrac{14.4}{12}=%s$ cm \quad 1A' % (CMS, sf(la_ * fa / fb, 2))))

l1, th1 = 1.8, 40.0
sp = l1 / SIN(th1)
Q.append(s(3, 2, 3,
    r'直線水波在深水區的波長為 1.8 cm，以波陣面與交界成 40%s 射向淺水區。求交界上相鄰兩條波陣面的交點之間的距離。' % DEG,
    r'Straight water waves of wavelength 1.8 cm in a deep region strike the boundary with a shallow region, with wavefronts making 40%s with the boundary. Find the distance between the points where adjacent wavefronts meet the boundary.' % DEG,
    r'$\lambda=d\sin40^\circ$，其中 $d$ 為交點距離 \quad 1M\\$d=\dfrac{1.8}{\sin40^\circ}=%s$ cm \quad 1A' % sf(sp),
    r'$\lambda=d\sin40^\circ$, where $d$ is the separation of the meeting points \quad 1M\\$d=\dfrac{1.8}{\sin40^\circ}=%s$ cm \quad 1A' % sf(sp)))

v1, v2, th1 = 18.0, 12.0, 55.0
th2 = ASIN(v2 / v1 * SIN(th1))
Q.append(s(3, 3, 4,
    r'直線水波由深水區（波速 18 %s）斜射入淺水區（波速 12 %s），深水區的波陣面與交界成 55%s。求水波的傳播方向改變了多少度。' % (CMS, CMS, DEG),
    r'Straight water waves travel obliquely from a deep region (speed 18 %s) into a shallow region (speed 12 %s). The wavefronts in the deep region make 55%s with the boundary. Find the change in the direction of travel.' % (CMS, CMS, DEG),
    r'$\sin\theta_2=\dfrac{12}{18}\sin55^\circ$ \quad 1M\\$\theta_2=%s^\circ$ \quad 1A\\改變 $=55^\circ-%s^\circ=%s^\circ$ \quad 1A' % (sf(th2), sf(th2), sf(th1 - th2)),
    r'$\sin\theta_2=\dfrac{12}{18}\sin55^\circ$ \quad 1M\\$\theta_2=%s^\circ$ \quad 1A\\Change $=55^\circ-%s^\circ=%s^\circ$ \quad 1A' % (sf(th2), sf(th2), sf(th1 - th2))))

h1, h2, l1 = 9.0, 4.0, 2.4
l2 = l1 * math.sqrt(h2 / h1)
Q.append(s(3, 2, 3,
    r'在水波槽中，假設水波的波速與水深的平方根成正比。直線水波在水深 9.0 mm 處的波長為 2.4 cm，然後進入水深 4.0 mm 的區域。求水波在該區域的波長。',
    r'In a ripple tank, assume that the wave speed is proportional to the square root of the depth. Straight water waves have a wavelength of 2.4 cm where the depth is 9.0 mm and then enter a region of depth 4.0 mm. Find the wavelength there.',
    r'$\dfrac{v_2}{v_1}=\sqrt{\dfrac{4.0}{9.0}}=\dfrac{2}{3}$ \quad 1M\\$\lambda_2=2.4\times\dfrac{2}{3}=%s$ cm \quad 1A' % sf(l2, 2),
    r'$\dfrac{v_2}{v_1}=\sqrt{\dfrac{4.0}{9.0}}=\dfrac{2}{3}$ \quad 1M\\$\lambda_2=2.4\times\dfrac{2}{3}=%s$ cm \quad 1A' % sf(l2, 2)))

# =====================================================================
# 波的衍射 S（7）
# =====================================================================
CUR = 'diff'

v, f, gw = 16.0, 8.0, 2.0
Q.append(s(1, 2, 3,
    r'頻率為 8.0 Hz 的直線水波以 16 %s 的速率射向一個闊 2.0 cm 的缺口。求水波的波長，並判斷衍射是否明顯。' % CMS,
    r'Straight water waves of frequency 8.0 Hz travel at 16 %s towards a gap 2.0 cm wide. Find the wavelength and decide whether the diffraction is significant.' % CMS,
    r'$\lambda=\dfrac{16}{8.0}=%s$ cm \quad 1A\\缺口與波長相同，衍射明顯 \quad 1' % sf(v / f, 2),
    r'$\lambda=\dfrac{16}{8.0}=%s$ cm \quad 1A\\The gap equals the wavelength, so diffraction is significant \quad 1' % sf(v / f, 2)))

v, T_ = 9.0, 5.0
Q.append(s(1, 2, 3,
    r'海浪的波速為 9.0 %s，週期為 5.0 s，射向一個闊 40 m 的港口入口。求海浪的波長，並判斷海浪進入港口後會否明顯散開。' % MS,
    r'Sea waves of speed 9.0 %s and period 5.0 s reach a harbour entrance 40 m wide. Find the wavelength and decide whether the waves spread out significantly inside the harbour.' % MS,
    r'$\lambda=vT=(9.0)(5.0)=%s$ m \quad 1A\\入口與波長相近，會明顯散開 \quad 1' % sf(v * T_, 2),
    r'$\lambda=vT=(9.0)(5.0)=%s$ m \quad 1A\\The entrance is comparable to the wavelength, so they spread out significantly \quad 1' % sf(v * T_, 2)))

v, gw = 20.0, 2.5
Q.append(s(2, 2, 3,
    r'水波在水波槽中的波速為 20 %s，射向一個闊 2.5 cm 的缺口。若要令波長至少等於缺口闊度，起波器的頻率最高是多少？' % CMS,
    r'Water waves travel at 20 %s in a ripple tank towards a gap 2.5 cm wide. For the wavelength to be at least equal to the gap width, what is the maximum frequency of the dipper?' % CMS,
    r'$\lambda=\dfrac{v}{f}\geq2.5$ cm \quad 1M\\$f\leq\dfrac{20}{2.5}=%s$ Hz \quad 1A' % sf(v / gw, 2),
    r'$\lambda=\dfrac{v}{f}\geq2.5$ cm \quad 1M\\$f\leq\dfrac{20}{2.5}=%s$ Hz \quad 1A' % sf(v / gw, 2)))

vs, dw = 340.0, 0.80
Q.append(s(2, 2, 3,
    r'聲音在空氣中的速率為 340 %s。求波長等於 0.80 m（門口闊度）的聲音的頻率。這個頻率以下的聲音在門口的衍射是否較明顯？' % MS,
    r'The speed of sound in air is 340 %s. Find the frequency of sound whose wavelength equals 0.80 m (the width of a doorway). Does sound below this frequency diffract more significantly at the doorway?' % MS,
    r'$f=\dfrac{340}{0.80}=%s$ Hz \quad 1A\\是；頻率較低，波長較長，衍射較明顯 \quad 1' % sf(vs / dw),
    r'$f=\dfrac{340}{0.80}=%s$ Hz \quad 1A\\Yes; a lower frequency means a longer wavelength and more significant diffraction \quad 1' % sf(vs / dw)))

v, f1, g1 = 18.0, 12.0, 3.0
f2, g2 = 6.0, 1.5
r1, r2 = v / f1 / g1, v / f2 / g2
Q.append(s(2, 3, 4,
    r'波速為 18 %s 的直線水波射向缺口。起初頻率為 12 Hz、缺口闊 3.0 cm；後來把頻率改為 6.0 Hz、缺口改為 1.5 cm。求前後兩次「波長 ÷ 缺口闊度」的值，並指出哪一次衍射較明顯。' % CMS,
    r'Straight water waves of speed 18 %s are incident on a gap. At first the frequency is 12 Hz and the gap is 3.0 cm; then the frequency is changed to 6.0 Hz and the gap to 1.5 cm. Find the value of "wavelength ÷ gap width" in each case and state which case gives more significant diffraction.' % CMS,
    r'起初 $\lambda=1.5$ cm，$\dfrac{1.5}{3.0}=%s$ \quad 1A\\後來 $\lambda=3.0$ cm，$\dfrac{3.0}{1.5}=%s$ \quad 1A\\後來的衍射較明顯 \quad 1' % (sf(r1, 2), sf(r2, 2)),
    r'At first $\lambda=1.5$ cm, $\dfrac{1.5}{3.0}=%s$ \quad 1A\\Then $\lambda=3.0$ cm, $\dfrac{3.0}{1.5}=%s$ \quad 1A\\The second case gives more significant diffraction \quad 1' % (sf(r1, 2), sf(r2, 2))))

c, f = 3.0e8, 600e3
Q.append(s(2, 2, 3,
    r'某電台的無線電波頻率為 600 kHz，速率為 $3.0\times10^{8}$ %s。求無線電波的波長，並說明這些無線電波能否繞過大小約數百米的小山。' % MS,
    r'A radio station broadcasts at a frequency of 600 kHz, and the radio waves travel at $3.0\times10^{8}$ %s. Find the wavelength and state whether these waves can bend round a hill a few hundred metres across.' % MS,
    r'$\lambda=\dfrac{3.0\times10^{8}}{600\times10^{3}}=%s$ m \quad 1A\\可以；波長與山的大小相近，衍射明顯 \quad 1' % sf(c / f, 2),
    r'$\lambda=\dfrac{3.0\times10^{8}}{600\times10^{3}}=%s$ m \quad 1A\\Yes; the wavelength is comparable to the size of the hill, so diffraction is significant \quad 1' % sf(c / f, 2)))

ld_, vd_, vs_, gw = 1.8, 18.0, 12.0, 1.2
f = vd_ / ld_
ls_ = vs_ / f
Q.append(s(3, 3, 4,
    r'直線水波在深水區的波長為 1.8 cm，波速為 18 %s。水波進入淺水區（波速 12 %s）後，射向淺水區中一個闊 1.2 cm 的缺口。求淺水區的波長，並判斷衍射是否明顯。' % (CMS, CMS),
    r'Straight water waves have a wavelength of 1.8 cm and a speed of 18 %s in a deep region. They enter a shallow region (speed 12 %s) and are incident on a gap 1.2 cm wide there. Find the wavelength in the shallow region and decide whether the diffraction is significant.' % (CMS, CMS),
    r'$f=\dfrac{18}{1.8}=10$ Hz \quad 1M\\$\lambda=\dfrac{12}{10}=%s$ cm \quad 1A\\缺口與波長相同，衍射明顯 \quad 1' % sf(ls_, 2),
    r'$f=\dfrac{18}{1.8}=10$ Hz \quad 1M\\$\lambda=\dfrac{12}{10}=%s$ cm \quad 1A\\The gap equals the wavelength, so diffraction is significant \quad 1' % sf(ls_, 2)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    cnt = {}
    for q in Q:
        cnt[(q['topic'], q['kind'])] = cnt.get((q['topic'], q['kind']), 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        if q['kind'] == 'SQ':
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8, (m, q['zh'][:20])
            assert 2 <= len(q['parts']) <= 4
    assert cnt == {('refr', 'MC'): 33, ('refr', 'SQ'): 20, ('refr', 'S'): 13,
                   ('diff', 'MC'): 17, ('diff', 'SQ'): 10, ('diff', 'S'): 7}, cnt
    assert len(Q) == 100
    d = [q['diff'] for q in Q]
    assert 25 <= d.count(1) <= 35 and 45 <= d.count(2) <= 55 and 15 <= d.count(3) <= 25, (d.count(1), d.count(2), d.count(3))
    lets = [q['answer'] for q in Q if q['kind'] == 'MC']
    for c in 'ABCD':
        assert 11 <= lets.count(c) <= 14, (c, lets.count(c))


_selfcheck()

if __name__ == '__main__':
    d = [q['diff'] for q in Q]
    lets = [q['answer'] for q in Q if q['kind'] == 'MC']
    print('diff', d.count(1), d.count(2), d.count(3), 'ans', {c: lets.count(c) for c in 'ABCD'},
          'figs', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
