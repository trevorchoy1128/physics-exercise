# C2 新題批次 C2-b2：斯涅耳定律（snell）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math

TOPICS = {'snell': {'zh': '斯涅耳定律', 'en': "Snell's law"}}
CUR = 'snell'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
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


def S(x):
    return math.sin(math.radians(x))


def AS(x):
    assert -1 <= x <= 1, x
    return math.degrees(math.asin(x))


def ref(n1, t1, n2):
    """n1 sin t1 = n2 sin t2，回傳 t2（度）。"""
    return AS(n1 * S(t1) / n2)


def dg(x, n=3):
    return sf(x, n) + '°'


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'answer': letter,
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
    d = {'kind': 'SQ', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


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
M = {'zh': {'air': '空氣', 'water': '水', 'glass': '玻璃', 'oil': '油', 'liquid': '液體', 'perspex': '膠玻璃',
            'X': '介質 X', 'Y': '介質 Y', 'Z': '介質 Z', 'A': '介質 A', 'B': '介質 B', 'P': '介質 P', 'Q': '介質 Q',
            'diamond': '鑽石', 'ice': '冰', 'normal': '法線', 'ethanol': '乙醇', 'sea': '海水', 'gem': '寶石',
            'flint': '燧石玻璃', 'crown': '冕牌玻璃', 'syrup': '糖漿', 'plastic': '塑膠', 'quartz': '石英',
            'glycerol': '甘油', 'L1': '液體 1', 'L2': '液體 2', 'L3': '液體 3', 'resin': '樹脂', 'block': '玻璃塊',
            'lamp': '燈', 'screen': '屏幕'},
     'en': {'air': 'air', 'water': 'water', 'glass': 'glass', 'oil': 'oil', 'liquid': 'liquid', 'perspex': 'Perspex',
            'X': 'medium X', 'Y': 'medium Y', 'Z': 'medium Z', 'A': 'medium A', 'B': 'medium B', 'P': 'medium P', 'Q': 'medium Q',
            'diamond': 'diamond', 'ice': 'ice', 'normal': 'normal', 'ethanol': 'ethanol', 'sea': 'sea water', 'gem': 'gemstone',
            'flint': 'flint glass', 'crown': 'crown glass', 'syrup': 'syrup', 'plastic': 'plastic', 'quartz': 'quartz',
            'glycerol': 'glycerol', 'L1': 'liquid 1', 'L2': 'liquid 2', 'L3': 'liquid 3', 'resin': 'resin', 'block': 'glass block',
            'lamp': 'lamp', 'screen': 'screen'}}


def med(L, k):
    return M[L].get(k, k)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def rayf(x1, y1, x2, y2, f=0.5, opt='thick'):
    mx, my = x1 + f * (x2 - x1), y1 + f * (y2 - y1)
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def seg(x1, y1, x2, y2, opt='thick'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def arc(cx, cy, a1, a2, r, lab=None, lr=None, fs=''):
    """以 (cx,cy) 為圓心，由極角 a1 至 a2 的弧，標籤放在中間角。"""
    if a2 < a1:
        a1, a2 = a2, a1
    b = r'\draw (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)), a1, a2, r)
    if lab:
        lr = lr or r + 0.32
        am = math.radians((a1 + a2) / 2)
        b += r'\node[inner sep=1pt%s] at (%.3f,%.3f) {%s};' % (fs, cx + lr * math.cos(am), cy + lr * math.sin(am), lab)
    return b


def pol(r, a):
    return r * math.cos(math.radians(a)), r * math.sin(math.radians(a))


def angtxt(x):
    if isinstance(x, str):
        return x
    return r'$%s^\circ$' % sf(x, 3) if abs(x - round(x)) > 1e-9 else r'$%d^\circ$' % round(x)


def bnd(L, top, bot, t1, t2, up=False, l1=None, l2=None, surf1=False, surf2=False, refl=False, lr=None,
        fill='bot', R=2.2, W=2.8, ntop=None, nbot=None, lab_normal=False, rl=0.75):
    """單一水平界面（y=0）。光線由 top 射入 bot（up=True 時由 bot 射入 top）。
    t1 為入射角、t2 為折射角（由法線量起，度）。l1/l2：角度標籤（None 不標，True 用數值）。
    surf1/surf2：改為標示與界面的夾角。refl：畫部分反射光線。"""
    b = PIC
    if fill in ('bot', 'both'):
        b += r'\fill[gray!15] (%.2f,0) rectangle (%.2f,%.2f);' % (-W, W, -R * 0.95)
    if fill in ('top', 'both'):
        b += r'\fill[gray!15] (%.2f,0) rectangle (%.2f,%.2f);' % (-W, W, R * 0.95)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (-W, W)
    b += r'\draw[dashed] (0,%.2f) -- (0,%.2f);' % (-R * 0.95, R * 0.95)
    if lab_normal:
        b += r'\node[above,inner sep=1pt,font=\footnotesize] at (0,%.2f) {%s};' % (R * 0.95, med(L, 'normal'))
    b += r'\node[above left,inner sep=3pt] at (%.2f,0) {%s};' % (W, med(L, top))
    b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (W, med(L, bot))
    if ntop:
        b += r'\node[above right,inner sep=3pt,font=\footnotesize] at (%.2f,0) {%s};' % (-W, ntop)
    if nbot:
        b += r'\node[below right,inner sep=3pt,font=\footnotesize] at (%.2f,0) {%s};' % (-W, nbot)
    s1 = 1 if not up else -1   # 入射一方：+1 上方
    # 入射光線：在入射方，位於左邊
    a_in = 90 + t1 if s1 == 1 else 270 - t1
    a_out = 270 + t2 if s1 == 1 else 90 - t2
    x1, y1 = pol(R, a_in)
    x2, y2 = pol(R, a_out)
    b += rayf(x1, y1, 0, 0, 0.4) + rayf(0, 0, x2, y2, 0.62)
    if refl:
        a_r = 90 - t1 if s1 == 1 else 270 + t1
        x3, y3 = pol(R * 0.8, a_r)
        b += ray(0, 0, x3, y3, 'thick,gray')
    if l1:
        lab = angtxt(t1 if l1 is True else l1) if not surf1 else angtxt((90 - t1) if l1 is True else l1)
        if surf1:
            a0 = 180 if s1 == 1 else 180
            b += arc(0, 0, a_in, 180, rl, lab, lr)
        else:
            b += arc(0, 0, 90 if s1 == 1 else 270, a_in, rl, lab, lr)
    if l2:
        lab = angtxt(t2 if l2 is True else l2) if not surf2 else angtxt((90 - t2) if l2 is True else l2)
        if surf2:
            b += arc(0, 0, a_out, 360 if s1 == 1 else 0, rl, lab, lr)
        else:
            b += arc(0, 0, 270 if s1 == 1 else 90, a_out, rl, lab, lr)
    return b + END


def layers(L, media, angs, th=1.4, labs=None, fills=None, W=None, top_len=1.6, bot_len=1.6, nlab=None):
    """水平多層介質，光線由最上層向下射。media：各層名稱（上至下）；angs：各層中光線與法線的角度。
    labs：各層角度標籤（None 不標）。中間層厚 th。"""
    k = len(media)
    labs = labs or [None] * k
    fills = fills or [0] * k
    nlab = nlab or [None] * k
    # 界面 y：0, -th, -2th, ...（共 k-1 條）
    ys = [-i * th for i in range(k - 1)]
    # 光線點
    pts = []
    x = 0.0
    # 起點
    x0 = -top_len * math.tan(math.radians(angs[0]))
    pts.append((x0, top_len))
    pts.append((0.0, 0.0))
    for i in range(1, k - 1):
        x += th * math.tan(math.radians(angs[i]))
        pts.append((x, ys[i]))
    xe = x + bot_len * math.tan(math.radians(angs[-1]))
    pts.append((xe, ys[-1] - bot_len))
    xmin = min(p[0] for p in pts) - 0.6
    xmax = max(p[0] for p in pts) + 1.9
    if W:
        xmin, xmax = W
    b = PIC
    ylev = [top_len] + ys + [ys[-1] - bot_len]
    for i in range(k):
        if fills[i]:
            b += r'\fill[gray!%d] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (fills[i], xmin, ylev[i], xmax, ylev[i + 1])
    for y in ys:
        b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (xmin, y, xmax, y)
    for i in range(k):
        ym = (ylev[i] + ylev[i + 1]) / 2
        txt = med(L, media[i])
        if nlab[i]:
            txt += r'\\[-1pt]{\footnotesize %s}' % nlab[i]
        b += r'\node[left,align=right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (xmax, ym, txt)
    for i in range(len(pts) - 1):
        f = 0.4 if i == 0 else 0.72
        b += rayf(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], f)
    # 法線及角
    for j in range(k - 1):
        px, py = pts[j + 1]
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py + 0.85, px, py - 1.0)
        if labs[j] is not None and j == 0:
            b += arc(px, py, 90, 90 + angs[0], 0.6, angtxt(labs[0]), 0.95)
        if labs[j + 1] is not None:
            b += arc(px, py, 270, 270 + angs[j + 1], 0.7, angtxt(labs[j + 1]), 1.08)
    return b + END


def trace(poly, p, d, n_in, n_out=1.0, maxhit=4):
    """光線在凸多邊形內外的路徑。回傳點列及每次的 (入射角, 折射角)。"""
    pts = [p]
    info = []
    inside = False
    for _ in range(maxhit):
        best = None
        for i in range(len(poly)):
            a, c = poly[i], poly[(i + 1) % len(poly)]
            ex, ey = c[0] - a[0], c[1] - a[1]
            den = d[0] * (-ey) - d[1] * (-ex)
            if abs(den) < 1e-12:
                continue
            # p + t d = a + u e
            rx, ry = a[0] - p[0], a[1] - p[1]
            t = (rx * (-ey) - ry * (-ex)) / den
            u = (d[0] * ry - d[1] * rx) / den
            if t > 1e-7 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best[0]):
                best = (t, i)
        if best is None:
            break
        t, i = best
        q = (p[0] + t * d[0], p[1] + t * d[1])
        pts.append(q)
        a, c = poly[i], poly[(i + 1) % len(poly)]
        ex, ey = c[0] - a[0], c[1] - a[1]
        ln = math.hypot(ex, ey)
        nx, ny = ey / ln, -ex / ln   # 法向（任意方向）
        cosi = -(d[0] * nx + d[1] * ny)
        if cosi < 0:
            nx, ny, cosi = -nx, -ny, -cosi
        n1, n2 = (n_in, n_out) if inside else (n_out, n_in)
        eta = n1 / n2
        k = 1 - eta ** 2 * (1 - cosi ** 2)
        ti = math.degrees(math.acos(min(1, cosi)))
        if k < 0:
            info.append((ti, None))
            break
        ct = math.sqrt(k)
        d = (eta * d[0] + (eta * cosi - ct) * nx, eta * d[1] + (eta * cosi - ct) * ny)
        info.append((ti, math.degrees(math.acos(ct))))
        p = q
        inside = not inside
        if not inside:
            break
    return pts, d, info


def draw_path(pts, d_end, ext=1.6):
    b = ''
    for i in range(len(pts) - 1):
        b += ray(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
    e = pts[-1]
    b += ray(e[0], e[1], e[0] + ext * d_end[0], e[1] + ext * d_end[1])
    return b


def table(L, head, rows, colfmt=None):
    """簡單表格（tabular）。head、rows 為字串列表。"""
    n = len(head)
    colfmt = colfmt or ('|' + 'c|' * n)
    t = r'\begin{tabular}{%s}\hline ' % colfmt
    t += ' & '.join(head) + r' \\ \hline '
    for r in rows:
        t += ' & '.join(r) + r' \\ \hline '
    t += r'\end{tabular}'
    return PIC + r'\node[inner sep=0pt] at (0,0) {%s};' % t + END



def _ang(v):
    return math.degrees(math.atan2(v[1], v[0]))


def _arcv(p, u, v, r, lab, lr=None):
    """在點 p，由方向 u 到方向 v（取較小的夾角）畫弧。"""
    a1, a2 = _ang(u), _ang(v)
    while a2 - a1 > 180:
        a2 -= 360
    while a1 - a2 > 180:
        a2 += 360
    return arc(p[0], p[1], a1, a2, r, lab, lr)


def _unit(a):
    return (math.cos(math.radians(a)), math.sin(math.radians(a)))


def prism(L, n, i, li=True, lr1=None, lx=None, le=None, side=4.6, hfrac=0.5, mat='glass', ext=1.7):
    """等邊三稜鏡 ABC（A 在上）。光線由左方射到 AB 面（AB 高度比例 hfrac），入射角 i（由法線下方射入）。
    li/lr1/lx/le：入射角、AB 面折射角、AC 面入射角、射出角的標籤（None 不標；True 用數值）。"""
    h = side * math.sqrt(3) / 2
    A, B, C = (0, h), (-side / 2, 0), (side / 2, 0)
    pin = (B[0] + (A[0] - B[0]) * hfrac, B[1] + (A[1] - B[1]) * hfrac)
    d = _unit(-30 + i)
    start = (pin[0] - 2.0 * d[0], pin[1] - 2.0 * d[1])
    poly = [A, B, C]
    pts, dend, info = trace(poly, start, d, n)
    b = PIC + r'\fill[gray!15] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (A + B + C)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (A + B + C)
    b += r'\node[above] at (%.3f,%.3f) {A}; \node[below left] at (%.3f,%.3f) {B}; \node[below right] at (%.3f,%.3f) {C};' % (A + B + C)
    b += draw_path(pts, dend, ext)
    p1, p2 = pts[1], pts[2]
    nab, nac = _unit(150), _unit(30)
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1[0] + 1.0 * nab[0], p1[1] + 1.0 * nab[1], p1[0] - 1.0 * nab[0], p1[1] - 1.0 * nab[1])
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (p2[0] + 1.0 * nac[0], p2[1] + 1.0 * nac[1], p2[0] - 1.0 * nac[0], p2[1] - 1.0 * nac[1])
    din = (p2[0] - p1[0], p2[1] - p1[1])
    if li:
        b += _arcv(p1, nab, (-d[0], -d[1]), 0.5, angtxt(i if li is True else li), 0.85)
    if lr1:
        b += _arcv(p1, (-nab[0], -nab[1]), din, 0.65, angtxt(info[0][1] if lr1 is True else lr1), 1.0)
    if lx:
        b += _arcv(p2, (-nac[0], -nac[1]), (-din[0], -din[1]), 0.65, angtxt(info[1][0] if lx is True else lx), 1.0)
    if le and info[1][1] is not None:
        b += _arcv(p2, nac, dend, 0.5, angtxt(info[1][1] if le is True else le), 0.85)
    b += r'\node at (0,%.3f) {%s};' % (h * 0.28, med(L, mat))
    return b + END, info


def prism_fig(L, *a, **k):
    return prism(L, *a, **k)[0]


def block(L, n, i, T=1.8, Wd=4.4, x0=-0.9, li=True, lr=None, le=None, mat='glass', outside='air',
          dimT=None, dimX=None, shift=False, ext=1.4, top_len=1.6, PQ=False, exit=True, spot=None, li_surf=False):
    """長方玻璃塊（頂面 y=0，底面 y=-T）。光線由左上方以入射角 i 射到頂面 x0。"""
    r = AS(S(i) / n)
    xb = x0 + T * math.tan(math.radians(r))
    st_ = (x0 - top_len * math.sin(math.radians(i)), top_len * math.cos(math.radians(i)))
    en = (xb + ext * math.sin(math.radians(i)), -T - ext * math.cos(math.radians(i)))
    xl, xr = x0 - 1.9, x0 - 1.9 + Wd
    b = PIC + r'\fill[gray!15] (%.3f,0) rectangle (%.3f,%.3f); \draw[thick] (%.3f,0) rectangle (%.3f,%.3f);' % (xl, xr, -T, xl, xr, -T)
    b += ray(st_[0], st_[1], x0, 0) + ray(x0, 0, xb, -T)
    if exit:
        b += ray(xb, -T, en[0], en[1])
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xb, -T + 0.9, xb, -T - 0.9)
    b += r'\draw[dashed] (%.3f,0.9) -- (%.3f,-0.9);' % (x0, x0)
    if spot:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb, -T, xb, -T, spot)
    if li and li_surf:
        b += arc(x0, 0, 90 + i, 180, 0.55, angtxt(90 - i if li is True else li), 0.9)
    elif li:
        b += arc(x0, 0, 90, 90 + i, 0.55, angtxt(i if li is True else li), 0.9)
    if lr:
        b += arc(x0, 0, 270, 270 + r, 0.55, angtxt(r if lr is True else lr), 0.9)
    if le:
        b += arc(xb, -T, 270, 270 + i, 0.5, angtxt(i if le is True else le), 0.85)
    if shift:
        # 原方向延長線（虛線）
        b += r'\draw[gray,dashed] (%.3f,0) -- (%.3f,%.3f);' % (x0, x0 + (T + 1.0) * math.tan(math.radians(i)), -T - 1.0)
    if PQ:
        b += r'\fill (%.3f,0) circle (1.3pt);\node[above right,inner sep=2pt] at (%.3f,0) {P};' % (x0, x0)
    if PQ is True:
        b += r'\fill (%.3f,%.3f) circle (1.3pt);\node[below left,inner sep=2pt] at (%.3f,%.3f) {Q};' % (xb, -T, xb, -T)
    if dimT:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,0) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (xr + 0.25, xr + 0.25, -T, dimT)
    if dimX:
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, -T, x0, -T - 0.55)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt] {%s};' % (x0, -T - 0.45, xb, -T - 0.45, dimX)
    b += r'\node[below left,inner sep=3pt] at (%.3f,0) {%s};' % (xr, med(L, mat))
    b += r'\node[above left,inner sep=3pt] at (%.3f,0) {%s};' % (xr, med(L, outside))
    return b + END


def semi(L, a, b_, R=1.8, la=True, lb=True, mat='glass', into=False):
    """半圓形玻璃塊，平面在下方（y=0），圓心 O。光線沿半徑射向 O（玻璃中與法線成 a），
    再射入下方空氣（與法線成 b_）。into=True 時光線由下方空氣射向 O 進入玻璃（a 為空氣中的角）。"""
    b = PIC + r'\fill[gray!15] (%.3f,0) arc[start angle=0,end angle=180,radius=%.3f] -- cycle;' % (R, R)
    b += r'\draw[thick] (%.3f,0) arc[start angle=0,end angle=180,radius=%.3f] -- cycle;' % (R, R)
    b += r'\draw[dashed] (0,%.3f) -- (0,%.3f);' % (R + 0.3, -1.6)
    b += r'\fill (0,0) circle (1.3pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    if not into:
        p = pol(R + 1.0, 90 + a)
        q = pol(R, 90 + a)
        b += ray(p[0], p[1], q[0], q[1]) + ray(q[0], q[1], 0, 0)
        e = pol(1.7, 270 + b_)
        b += ray(0, 0, e[0], e[1])
        if la:
            b += arc(0, 0, 90, 90 + a, 0.75, angtxt(a if la is True else la), 1.12)
        if lb:
            b += arc(0, 0, 270, 270 + b_, 0.6, angtxt(b_ if lb is True else lb), 0.95)
    b += r'\node[inner sep=2pt] at (%.3f,%.3f) {%s};' % (R * 0.55, R * 0.35, med(L, mat))
    b += r'\node[below left,inner sep=2pt] at (%.3f,0) {%s};' % (R + 0.9, med(L, 'air'))
    b += r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (R, R + 0.9)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (-R - 0.6, -R)
    return b + END


def drop(L, n, i, R=1.6, la=True, lAOB=False, lb=False):
    """球形水點，圓心 O。光線以入射角 i 射到 A，折射到 B。"""
    O = (0, 0)
    # A 點在左上方，極角 150°
    aA = 160
    A = pol(R, aA)
    nA = _unit(aA)               # 向外法線
    # 入射方向：與向內法線成 i，偏向上方射入
    din = _unit(aA + 180 + i)
    r = AS(S(i) / n)
    dr = _unit(aA + 180 + r)
    # 求 B：A + t dr 在圓上
    t = 2 * R * math.cos(math.radians(r))
    Bp = (A[0] + t * dr[0], A[1] + t * dr[1])
    st_ = (A[0] - 1.8 * din[0], A[1] - 1.8 * din[1])
    b = PIC + r'\fill[gray!12] (0,0) circle (%.3f); \draw[thick] (0,0) circle (%.3f);' % (R, R)
    b += ray(st_[0], st_[1], A[0], A[1]) + ray(A[0], A[1], Bp[0], Bp[1])
    b += r'\draw[dashed] (%.3f,%.3f) -- (0,0) -- (%.3f,%.3f);' % (A[0] + 0.8 * nA[0], A[1] + 0.8 * nA[1], Bp[0], Bp[1])
    b += r'\fill (0,0) circle (1.3pt); \node[below,inner sep=3pt] at (0,0) {O};'
    b += r'\node[inner sep=1pt] at (%.3f,%.3f) {A};' % (A[0] + 0.3 * math.cos(math.radians(285)), A[1] + 0.3 * math.sin(math.radians(285)))
    nB = (Bp[0] / R, Bp[1] / R)
    b += r'\node[inner sep=1pt] at (%.3f,%.3f) {B};' % (Bp[0] + 0.3 * nB[0], Bp[1] + 0.3 * nB[1])
    if la:
        b += _arcv(A, nA, (-din[0], -din[1]), 0.5, angtxt(i if la is True else la), 0.85)
    if lb:
        b += _arcv(A, (-nA[0], -nA[1]), dr, 0.55, angtxt(r if lb is True else lb), 0.9)
    if lAOB:
        b += _arcv(O, A, Bp, 0.4, lAOB, 0.7)
    b += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (-R * 0.55, med(L, 'water'))
    return b + END



def fibre(L, i, r, li=True, lr=None, lt=None):
    """光纖一端（側視）：光線由空氣以入射角 i 射到纖芯端面中心，在纖芯內與軸成 r，射到纖芯–包層界面。"""
    zh = L == 'zh'
    h, c, Lx = 0.6, 0.25, 6.4
    xw = h / math.tan(math.radians(r))
    b = PIC + r'\fill[gray!30] (0,%.2f) rectangle (%.2f,%.2f) (0,%.2f) rectangle (%.2f,%.2f);' % (h, Lx, h + c, -h, Lx, -h - c)
    b += r'\fill[gray!10] (0,%.2f) rectangle (%.2f,%.2f);' % (-h, Lx, h)
    b += r'\draw[thick] (0,%.2f) rectangle (%.2f,%.2f); \draw (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (-h - c, Lx, h + c, h, Lx, h, -h, Lx, -h)
    p0 = (-2.0 * math.cos(math.radians(i)), -2.0 * math.sin(math.radians(i)))
    b += ray(p0[0], p0[1], 0, 0) + ray(0, 0, xw, h)
    b += r'\draw[dashed] (-1.3,0) -- (1.2,0);'
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xw, h + 0.5, xw, -0.35)
    if li:
        b += arc(0, 0, 180, 180 + i, 0.75, angtxt(i if li is True else li), 1.1)
    if lr:
        b += arc(0, 0, 0, r, 0.9, angtxt(r if lr is True else lr), 1.25)
    if lt:
        b += arc(xw, h, 270 - (90 - r), 270, 0.4, angtxt(lt), 0.72)
    b += r'\node[font=\footnotesize] at (%.2f,0) {%s};' % (Lx - 0.8, '纖芯' if zh else 'core')
    b += r'\node[font=\footnotesize,above] at (%.2f,%.2f) {%s};' % (Lx - 0.8, h + c, '包層' if zh else 'cladding')
    b += r'\node[font=\footnotesize] at (-1.0,0.9) {%s};' % ('空氣' if zh else 'air')
    return b + END


# =====================================================================
Q = []
SN = r'$n_1\sin\theta_1=n_2\sin\theta_2$'

# ---------- MC1 易：空氣→膠玻璃求 r ----------
n, i = 1.49, 35
r = AS(S(i) / n)
w1 = i / n                       # 用角代替 sin
w2 = 90 - AS(S(90 - i) / n)      # 角由界面量起，再答與界面夾角
w3 = 90 - r                      # 答了與界面的夾角
Q.append(mc(1,
    r'一條光線由空氣以入射角 35° 射到一塊膠玻璃的表面。膠玻璃的折射率為 1.49。折射角是多少？',
    r'A ray of light travels from air to the surface of a Perspex block at an angle of incidence of 35°. The refractive index of Perspex is 1.49. What is the angle of refraction?',
    dg(r), [dg(w1), dg(w2), dg(w3)], 'A',
    r'$1\times\sin35^\circ=1.49\sin r$，$\sin r=%s$，$r=%s$。B：$\dfrac{35^\circ}{1.49}$，直接把角度相除；C：把角度當作由界面量起（用了 55°）；D：$90^\circ-%s$，是折射光線與界面的夾角。' % (sf(S(i) / n, 3), dg(r), dg(r)),
    r'$1\times\sin35^\circ=1.49\sin r$, $\sin r=%s$, $r=%s$. B: $\dfrac{35^\circ}{1.49}$ divides the angle itself; C: treats the angle as measured from the surface (uses 55°); D: $90^\circ-%s$ is the angle between the refracted ray and the surface.' % (sf(S(i) / n, 3), dg(r), dg(r))))
assert len({sf(r), sf(w1), sf(w2), sf(w3)}) == 4

# ---------- MC2 易：角度由法線量起 ----------
Q.append(mc(1,
    r'應用斯涅耳定律 $n_1\sin\theta_1=n_2\sin\theta_2$ 時，$\theta_1$ 和 $\theta_2$ 是指甚麼角？',
    r'In Snell’s law $n_1\sin\theta_1=n_2\sin\theta_2$, what are the angles $\theta_1$ and $\theta_2$?',
    ('兩介質中的光線各自與法線所成的角', 'The angles between the rays and the normal in the two media'),
    [('兩介質中的光線各自與界面所成的角', 'The angles between the rays and the boundary in the two media'),
     ('入射光線與折射光線之間的夾角', 'The angle between the incident ray and the refracted ray'),
     ('入射光線與反射光線之間的夾角', 'The angle between the incident ray and the reflected ray')], 'C',
    r'斯涅耳定律中的角都是光線與法線（垂直於界面的直線）所成的角。由界面量起是常見錯誤；入射光線與折射光線的夾角是偏向角的補角，不是定律中的角；入射與反射光線的夾角是 $2i$。',
    r'All angles in Snell’s law are measured between the ray and the normal (the line perpendicular to the boundary). Measuring from the boundary is a common mistake. The angle between the incident and refracted rays is related to the deviation, not used in the law. The angle between the incident and reflected rays is $2i$.'))

# ---------- MC3 易：空氣→冰 ----------
n, i = 1.31, 60
r = AS(S(i) / n)
Q.append(mc(1,
    r'一條光線由空氣以入射角 60° 射入一塊冰。冰的折射率為 1.31。冰中光線的折射角是多少？',
    r'A ray of light passes from air into a block of ice at an angle of incidence of 60°. The refractive index of ice is 1.31. What is the angle of refraction in the ice?',
    dg(r), [dg(i / n), dg(90 - r), dg(AS(S(90 - i) / n))], 'B',
    r'$\sin r=\dfrac{\sin60^\circ}{1.31}=%s$，$r=%s$。A：$\dfrac{60^\circ}{1.31}$；C：$90^\circ-r$，是光線與冰面的夾角；D：誤把 60° 當作與冰面的夾角（用了 30°）。' % (sf(S(i) / n), dg(r)),
    r'$\sin r=\dfrac{\sin60^\circ}{1.31}=%s$, $r=%s$. A: $\dfrac{60^\circ}{1.31}$; C: $90^\circ-r$, the angle with the ice surface; D: treats 60° as the angle with the surface (uses 30°).' % (sf(S(i) / n), dg(r))))
Q[-1]['opts'] = [dg(i / n), dg(r), dg(90 - r), dg(AS(S(90 - i) / n))]
CHECK[-1] = (Q[-1]['opts'], dg(r), 'B')

# ---------- MC4 易：由 i、r 求 n ----------
i, r = 45, 32
n = S(i) / S(r)
Q.append(mc(1,
    r'一條激光由空氣以入射角 45° 射入一缸液體，在液體中的折射角為 32°。液體的折射率是多少？',
    r'A laser beam passes from air into a tank of liquid at an angle of incidence of 45°. The angle of refraction in the liquid is 32°. What is the refractive index of the liquid?',
    sf(n), [sf(i / r), sf(S(r) / S(i)), sf(math.cos(math.radians(r)) / math.cos(math.radians(i)))], 'A',
    r'$n=\dfrac{\sin45^\circ}{\sin32^\circ}=%s$。B：$\dfrac{45}{32}$，用了角度而非正弦；C：上下倒轉；D：用了角度的餘弦（相當於角由液面量起）。' % sf(n),
    r'$n=\dfrac{\sin45^\circ}{\sin32^\circ}=%s$. B: $\dfrac{45}{32}$ uses the angles, not their sines; C: the ratio is upside down; D: uses cosines (equivalent to measuring from the surface).' % sf(n)))

# ---------- MC5 易：水→空氣 ----------
n, i = 1.33, 25
r = AS(n * S(i))
Q.append(mc(1,
    r'水中一條光線以入射角 25° 射到水面，然後進入空氣。水的折射率為 1.33。光線在空氣中的折射角是多少？',
    r'A ray of light in water strikes the water surface at an angle of incidence of 25° and passes into air. The refractive index of water is 1.33. What is the angle of refraction in air?',
    dg(r), [dg(AS(S(i) / n)), dg(i * n), dg(90 - r)], 'D',
    r'$1.33\sin25^\circ=1\times\sin r$，$\sin r=%s$，$r=%s$。A：誤把 1.33 放在另一邊，得出比 25° 小的角（光由水射入空氣應偏離法線）；B：$25^\circ\times1.33$；C：與水面的夾角。' % (sf(n * S(i)), dg(r)),
    r'$1.33\sin25^\circ=1\times\sin r$, $\sin r=%s$, $r=%s$. A: puts 1.33 on the wrong side, giving an angle smaller than 25° (light from water to air bends away from the normal); B: $25^\circ\times1.33$; C: the angle with the water surface.' % (sf(n * S(i)), dg(r))))
Q[-1]['opts'] = [dg(AS(S(i) / n)), dg(i * n), dg(90 - r), dg(r)]
CHECK[-1] = (Q[-1]['opts'], dg(r), 'D')

# ---------- MC6 易：看圖求 n ----------
i, r = 60, 36
n = S(i) / S(r)
Q.append(mc(1,
    r'一條光線由空氣射入一塊玻璃，如圖所示。玻璃的折射率是多少？',
    r'A ray of light passes from air into a glass block as shown. What is the refractive index of the glass?',
    sf(n), [sf(S(r) / S(i)), sf(i / r), sf(S(90 - r) / S(90 - i))], 'C',
    r'圖中兩個角都由法線量起。$n=\dfrac{\sin60^\circ}{\sin36^\circ}=%s$。A：上下倒轉；B：$\dfrac{60}{36}$；D：當作由界面量起，用了 $\dfrac{\sin54^\circ}{\sin30^\circ}$。' % sf(n),
    r'Both angles are measured from the normal. $n=\dfrac{\sin60^\circ}{\sin36^\circ}=%s$. A: upside down; B: $\dfrac{60}{36}$; D: treats them as angles from the surface, $\dfrac{\sin54^\circ}{\sin30^\circ}$.' % sf(n),
    **figs(bnd, 'air', 'glass', i, r, l1=True, l2=True)))
Q[-1]['opts'] = [sf(S(r) / S(i)), sf(i / r), sf(n), sf(S(90 - r) / S(90 - i))]
CHECK[-1] = (Q[-1]['opts'], sf(n), 'C')

# ---------- MC7 易：由 r 求 i ----------
n, r = 1.65, 20
i = AS(n * S(r))
Q.append(mc(1,
    r'一條光線由空氣射入燧石玻璃，在玻璃中的折射角為 20°。燧石玻璃的折射率為 1.65。入射角是多少？',
    r'A ray of light passes from air into flint glass. The angle of refraction in the glass is 20°. The refractive index of flint glass is 1.65. What is the angle of incidence?',
    dg(i), [dg(AS(S(r) / n)), dg(r * n), dg(90 - i)], 'B',
    r'$\sin i=1.65\sin20^\circ=%s$，$i=%s$。A：$\sin i=\dfrac{\sin20^\circ}{1.65}$，把 $n$ 放錯位置（入射角應大於折射角）；C：$20^\circ\times1.65$；D：與玻璃表面的夾角。' % (sf(n * S(r)), dg(i)),
    r'$\sin i=1.65\sin20^\circ=%s$, $i=%s$. A: $\sin i=\dfrac{\sin20^\circ}{1.65}$ puts $n$ on the wrong side (the angle in air must be larger); C: $20^\circ\times1.65$; D: the angle with the glass surface.' % (sf(n * S(r)), dg(i))))
Q[-1]['opts'] = [dg(AS(S(r) / n)), dg(i), dg(r * n), dg(90 - i)]
CHECK[-1] = (Q[-1]['opts'], dg(i), 'B')

# ---------- MC8 易：判斷題 sin i / sin r 常數 ----------
Q.append(mc(1,
    r'一束單色光由空氣射入某種玻璃，入射角 $i$ 由 20° 逐漸增至 70°，$r$ 為折射角。以下哪些陳述是正確的？\par (1) $\dfrac{\sin i}{\sin r}$ 的值保持不變。\par (2) $\dfrac{i}{r}$ 的值保持不變。\par (3) 每一個入射角下，$r$ 都小於 $i$。',
    r'A beam of monochromatic light passes from air into a type of glass. The angle of incidence $i$ increases gradually from 20° to 70°, and $r$ is the angle of refraction. Which of the following statements are correct?\par (1) The value of $\dfrac{\sin i}{\sin r}$ stays constant.\par (2) The value of $\dfrac{i}{r}$ stays constant.\par (3) At every angle of incidence, $r$ is smaller than $i$.',
    st('13'), [st('12'), st('23'), st('123')], 'B',
    r'(1) 對：$\dfrac{\sin i}{\sin r}=n$，對同一玻璃及同一顏色的光是常數。(2) 錯：$\sin$ 與角度不成正比，$\dfrac{i}{r}$ 會改變（例如 $n=1.5$ 時 $i=20^\circ$ 得 $r=13.2^\circ$，比值 1.52；$i=70^\circ$ 得 $r=38.8^\circ$，比值 1.80）。(3) 對：光進入光密介質，偏向法線。',
    r'(1) Correct: $\dfrac{\sin i}{\sin r}=n$, a constant for the same glass and colour. (2) Wrong: sine is not proportional to the angle, so $\dfrac{i}{r}$ changes (e.g. for $n=1.5$, $i=20^\circ$ gives $r=13.2^\circ$, ratio 1.52; $i=70^\circ$ gives $r=38.8^\circ$, ratio 1.80). (3) Correct: light enters a denser medium and bends towards the normal.'))
Q[-1]['opts_zh'] = [st('12')[0], st('13')[0], st('23')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('12')[1], st('13')[1], st('23')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'B'); CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'B')
assert near(AS(S(20) / 1.5), 13.18, 1e-3) or abs(AS(S(20) / 1.5) - 13.2) < 0.05
assert abs(AS(S(70) / 1.5) - 38.8) < 0.05 and abs(20 / AS(S(20) / 1.5) - 1.52) < 0.005 and abs(70 / AS(S(70) / 1.5) - 1.80) < 0.005

# ---------- MC9 易：角由界面量起的圖 ----------
i, r = 60, 35
n = S(i) / S(r)
Q.append(mc(1,
    r'一條光線由空氣射入某種玻璃。圖中所示的角度都是光線與玻璃\textbf{表面}的夾角。玻璃的折射率是多少？',
    r'A ray of light passes from air into a type of glass. The angles shown are the angles between the rays and the glass \textbf{surface}. What is the refractive index of the glass?',
    sf(n), [sf(S(90 - i) / S(90 - r)), sf(S(90 - r) / S(90 - i)), sf((90 - r) / (90 - i))], 'D',
    r'入射角 $=90^\circ-30^\circ=60^\circ$，折射角 $=90^\circ-55^\circ=35^\circ$。$n=\dfrac{\sin60^\circ}{\sin35^\circ}=%s$。A：直接用圖中的角 $\dfrac{\sin30^\circ}{\sin55^\circ}$；B：$\dfrac{\sin55^\circ}{\sin30^\circ}$，仍是由表面量起；C：$\dfrac{55}{30}$。' % sf(n),
    r'Angle of incidence $=90^\circ-30^\circ=60^\circ$, angle of refraction $=90^\circ-55^\circ=35^\circ$. $n=\dfrac{\sin60^\circ}{\sin35^\circ}=%s$. A: uses the shown angles, $\dfrac{\sin30^\circ}{\sin55^\circ}$; B: $\dfrac{\sin55^\circ}{\sin30^\circ}$, still measured from the surface; C: $\dfrac{55}{30}$.' % sf(n),
    **figs(bnd, 'air', 'glass', i, r, l1=True, l2=True, surf1=True, surf2=True)))

# ---------- MC10 易：玻璃→空氣，由空氣中角求玻璃中角 ----------
n, r = 1.50, 40
i = AS(S(r) / n)
Q.append(mc(1,
    r'玻璃中一條光線射到玻璃–空氣界面，射出後在空氣中的折射角為 40°。玻璃的折射率為 1.50。光線在玻璃中的入射角是多少？',
    r'A ray of light in glass strikes a glass–air boundary and emerges into air with an angle of refraction of 40°. The refractive index of glass is 1.50. What is the angle of incidence in the glass?',
    dg(i), [dg(r / n), dg(90 - i), dg(AS(S(90 - r) / n))], 'A',
    r'$1.50\sin i=\sin40^\circ$，$\sin i=%s$，$i=%s$。B：$\dfrac{40^\circ}{1.50}$；C：與界面的夾角；D：誤把 40° 當作與界面的夾角。' % (sf(S(r) / n), dg(i)),
    r'$1.50\sin i=\sin40^\circ$, $\sin i=%s$, $i=%s$. B: $\dfrac{40^\circ}{1.50}$; C: the angle with the boundary; D: treats 40° as the angle with the boundary.' % (sf(S(r) / n), dg(i))))

# ---------- MC11 易：鑽石 ----------
n, i = 2.42, 60
r = AS(S(i) / n)
Q.append(mc(1,
    r'一條光線由空氣以入射角 60° 射到一顆鑽石的表面。鑽石的折射率為 2.42。光線在鑽石中的折射角是多少？',
    r'A ray of light travels from air to the surface of a diamond at an angle of incidence of 60°. The refractive index of diamond is 2.42. What is the angle of refraction in the diamond?',
    dg(r), [dg(i / n), dg(90 - r), dg(AS(S(90 - i) / n))], 'C',
    r'$\sin r=\dfrac{\sin60^\circ}{2.42}=%s$，$r=%s$。A：$\dfrac{60^\circ}{2.42}$；B：與鑽石表面的夾角；D：把 60° 當作與表面的夾角。' % (sf(S(i) / n), dg(r)),
    r'$\sin r=\dfrac{\sin60^\circ}{2.42}=%s$, $r=%s$. A: $\dfrac{60^\circ}{2.42}$; B: the angle with the surface; D: treats 60° as the angle with the surface.' % (sf(S(i) / n), dg(r))))
Q[-1]['opts'] = [dg(i / n), dg(90 - r), dg(r), dg(AS(S(90 - i) / n))]
CHECK[-1] = (Q[-1]['opts'], dg(r), 'C')

# ---------- MC12 易：水→玻璃 ----------
n1, n2, i = 1.33, 1.50, 40
r = ref(n1, i, n2)
Q.append(mc(1,
    r'水中一條光線以入射角 40° 射到水與玻璃的界面，然後進入玻璃。水和玻璃的折射率分別為 1.33 和 1.50。玻璃中的折射角是多少？',
    r'A ray of light in water strikes a water–glass boundary at an angle of incidence of 40° and enters the glass. The refractive indices of water and glass are 1.33 and 1.50 respectively. What is the angle of refraction in the glass?',
    dg(r), [dg(AS(S(i) / n2)), dg(i * n1 / n2), dg(AS(S(i) / n1))], 'D',
    r'$1.33\sin40^\circ=1.50\sin r$，$\sin r=%s$，$r=%s$。A：漏了水的折射率，當作由空氣射入玻璃；B：$40^\circ\times\dfrac{1.33}{1.50}$，用角度代替正弦；C：當作由空氣射入水。' % (sf(n1 * S(i) / n2), dg(r)),
    r'$1.33\sin40^\circ=1.50\sin r$, $\sin r=%s$, $r=%s$. A: leaves out the refractive index of water, as if from air into glass; B: $40^\circ\times\dfrac{1.33}{1.50}$ uses angles instead of sines; C: as if from air into water.' % (sf(n1 * S(i) / n2), dg(r))))
Q[-1]['opts'] = [dg(AS(S(i) / n2)), dg(i * n1 / n2), dg(AS(S(i) / n1)), dg(r)]
CHECK[-1] = (Q[-1]['opts'], dg(r), 'D')

# ---------- MC13 易：看圖選 n 的表達式（玻璃→空氣） ----------
Q.append(mc(1,
    r'一條光線由玻璃射入空氣，如圖所示。$a$ 和 $b$ 分別是玻璃中和空氣中的光線與法線的夾角。下列哪一項表示玻璃的折射率？',
    r'A ray of light passes from glass into air as shown. $a$ and $b$ are the angles between the normal and the rays in glass and in air respectively. Which of the following gives the refractive index of the glass?',
    r'$\dfrac{\sin b}{\sin a}$', [r'$\dfrac{\sin a}{\sin b}$', r'$\dfrac{b}{a}$', r'$\dfrac{\cos b}{\cos a}$'], 'B',
    r'$n_\text{玻璃}\sin a=1\times\sin b$，所以 $n_\text{玻璃}=\dfrac{\sin b}{\sin a}$（空氣中的角的正弦放在分子）。A：上下倒轉，數值小於 1；C：用角度而非正弦；D：相當於把角由界面量起。',
    r'$n_\text{glass}\sin a=1\times\sin b$, so $n_\text{glass}=\dfrac{\sin b}{\sin a}$ (the sine of the angle in air goes on top). A: upside down, giving a value less than 1; C: uses the angles instead of their sines; D: equivalent to measuring from the boundary.',
    **figs(bnd, 'glass', 'air', 30, 48.6, up=True, l1='$a$', l2='$b$', fill='bot')))
# 注：up=True 時光線由下方（bot）射入上方（top），這裏 bot='air' 標籤要對調
Q[-1]['fig_zh'] = bnd('zh', 'air', 'glass', 30, AS(1.5 * S(30)), up=True, l1='$a$', l2='$b$', fill='bot')
Q[-1]['fig_en'] = bnd('en', 'air', 'glass', 30, AS(1.5 * S(30)), up=True, l1='$a$', l2='$b$', fill='bot')
Q[-1]['opts'] = [r'$\dfrac{\sin a}{\sin b}$', r'$\dfrac{\sin b}{\sin a}$', r'$\dfrac{b}{a}$', r'$\dfrac{\cos b}{\cos a}$']
CHECK[-1] = (Q[-1]['opts'], r'$\dfrac{\sin b}{\sin a}$', 'B')

# ---------- MC14 易：i 加倍，r 怎樣 ----------
n = 1.33
r30, r60 = AS(S(30) / n), AS(S(60) / n)
Q.append(mc(1,
    r'一條光線由空氣射入水中（水的折射率為 1.33）。若入射角由 30° 增至 60°，折射角會怎樣改變？',
    r'A ray of light passes from air into water (refractive index of water = 1.33). If the angle of incidence increases from 30° to 60°, how does the angle of refraction change?',
    ('增大，但少於原來的兩倍', 'It increases, but to less than twice its original value'),
    [('增大至剛好原來的兩倍', 'It increases to exactly twice its original value'),
     ('增大至多於原來的兩倍', 'It increases to more than twice its original value'),
     ('保持不變', 'It stays the same')], 'A',
    r'$i=30^\circ$：$r=%s$；$i=60^\circ$：$r=%s$，只是原來的 %s 倍。$\sin r=\dfrac{\sin i}{n}$，正弦與角度不成正比，所以折射角不會隨入射角按比例增大。' % (dg(r30), dg(r60), sf(r60 / r30)),
    r'$i=30^\circ$: $r=%s$; $i=60^\circ$: $r=%s$, only %s times as large. $\sin r=\dfrac{\sin i}{n}$ and sine is not proportional to the angle, so $r$ does not increase in proportion to $i$.' % (dg(r30), dg(r60), sf(r60 / r30))))
assert r60 / r30 < 2

# ---------- MC15 易：液體 1.40 ----------
n, i = 1.40, 30
r = AS(S(i) / n)
Q.append(mc(1,
    r'一條光線由空氣以入射角 30° 射入折射率為 1.40 的液體。液體中的折射角是多少？',
    r'A ray of light passes from air into a liquid of refractive index 1.40 at an angle of incidence of 30°. What is the angle of refraction in the liquid?',
    dg(r), [dg(i / n), dg(AS(min(1, n * S(i)))), dg(90 - r)], 'C',
    r'$\sin r=\dfrac{\sin30^\circ}{1.40}=%s$，$r=%s$。A：$\dfrac{30^\circ}{1.40}$；B：$\sin r=1.40\sin30^\circ$，把 $n$ 放錯位置，得出偏離法線的光線；D：與液面的夾角。' % (sf(S(i) / n), dg(r)),
    r'$\sin r=\dfrac{\sin30^\circ}{1.40}=%s$, $r=%s$. A: $\dfrac{30^\circ}{1.40}$; B: $\sin r=1.40\sin30^\circ$ puts $n$ on the wrong side, giving a ray bending away from the normal; D: the angle with the liquid surface.' % (sf(S(i) / n), dg(r))))
Q[-1]['opts'] = [dg(i / n), dg(AS(n * S(i))), dg(r), dg(90 - r)]
CHECK[-1] = (Q[-1]['opts'], dg(r), 'C')

# ---------- MC16 中：油→水 ----------
n1, n2, i = 1.47, 1.33, 50
r = ref(n1, i, n2)
Q.append(mc(2,
    r'一層油浮在水面上。油中一條光線以入射角 50° 射到油–水界面，然後進入水中。油和水的折射率分別為 1.47 和 1.33。水中的折射角是多少？',
    r'A layer of oil floats on water. A ray of light in the oil strikes the oil–water boundary at an angle of incidence of 50° and enters the water. The refractive indices of oil and water are 1.47 and 1.33 respectively. What is the angle of refraction in the water?',
    dg(r), [dg(ref(n2, i, n1)), dg(i * n1 / n2), dg(AS(S(i) / n2))], 'B',
    r'$1.47\sin50^\circ=1.33\sin r$，$\sin r=%s$，$r=%s$（由較光密的油進入水，偏離法線）。A：把兩個折射率對調；C：$50^\circ\times\dfrac{1.47}{1.33}$；D：漏了油的折射率，當作由空氣射入水。' % (sf(n1 * S(i) / n2), dg(r)),
    r'$1.47\sin50^\circ=1.33\sin r$, $\sin r=%s$, $r=%s$ (from the denser oil into water, the ray bends away from the normal). A: swaps the two refractive indices; C: $50^\circ\times\dfrac{1.47}{1.33}$; D: leaves out the oil, as if from air into water.' % (sf(n1 * S(i) / n2), dg(r)),
    **figs(bnd, 'oil', 'water', i, r, l1=True, l2='$r$', fill='both')))

# ---------- MC17 中：空氣→玻璃片→水，水中角度與玻璃無關 ----------
ng, nw, i = 1.52, 1.33, 40
rg = AS(S(i) / ng)
rw = AS(S(i) / nw)
Q.append(mc(2,
    r'一塊兩面平行的玻璃片平放在水面上，玻璃片下面緊貼着水。空氣中一條光線以入射角 40° 射到玻璃片，穿過玻璃片後進入水中，如圖所示。玻璃和水的折射率分別為 1.52 和 1.33。光線在水中與法線所成的角 $\theta$ 是多少？',
    r'A parallel-sided glass plate lies on water, with its lower face in contact with the water. A ray of light in air strikes the plate at an angle of incidence of 40°, passes through the plate and enters the water, as shown. The refractive indices of glass and water are 1.52 and 1.33 respectively. What is the angle $\theta$ between the ray in the water and the normal?',
    dg(rw), [dg(rg), dg(AS(S(rg) / nw)), dg(i)], 'C',
    r'$1\times\sin40^\circ=1.52\sin r_g=1.33\sin\theta$，所以 $\sin\theta=\dfrac{\sin40^\circ}{1.33}$，$\theta=%s$，與玻璃的折射率無關。A：玻璃中的角 %s；B：在玻璃–水界面漏了玻璃的折射率（用 $\sin\theta=\dfrac{\sin%s}{1.33}$）；D：以為穿過平行玻璃片後方向不變，但光最後進入的是水而不是空氣。' % (dg(rw), dg(rg), dg(rg)),
    r'$1\times\sin40^\circ=1.52\sin r_g=1.33\sin\theta$, so $\sin\theta=\dfrac{\sin40^\circ}{1.33}$ and $\theta=%s$, independent of the glass. A: the angle in glass, %s; B: leaves out the glass index at the glass–water boundary ($\sin\theta=\dfrac{\sin%s}{1.33}$); D: assumes the direction is unchanged after a parallel plate, but the light ends up in water, not air.' % (dg(rw), dg(rg), dg(rg)),
    **figs(layers, ['air', 'glass', 'water'], [i, rg, rw], labs=[i, None, r'$\theta$'], fills=[0, 30, 12])))
assert len({dg(rw), dg(rg), dg(AS(S(rg) / nw)), dg(i)}) == 4

# ---------- MC18 中：平行玻璃塊射出角 ----------
n, i = 1.52, 62
r = AS(S(i) / n)
Q.append(mc(2,
    r'空氣中一條光線以入射角 62° 射到一塊長方玻璃塊的頂面，穿過玻璃塊後由底面射出到空氣中。玻璃的折射率為 1.52。光線由底面射出時的折射角是多少？',
    r'A ray of light in air strikes the top face of a rectangular glass block at an angle of incidence of 62°. It passes through the block and emerges from the bottom face into air. The refractive index of glass is 1.52. What is the angle of refraction as the ray emerges from the bottom face?',
    dg(i), [dg(r), dg(90 - r), dg(AS(S(r) / n))], 'A',
    r'頂面：$\sin r=\dfrac{\sin62^\circ}{1.52}$，$r=%s$。兩面平行，光線在底面的入射角也是 $r$；$1.52\sin r=\sin e$，所以 $e=62^\circ$，射出光線與入射光線平行。B：玻璃中的角；C：$90^\circ-r$；D：在底面再除一次 1.52，但光由玻璃射入空氣應偏離法線。' % dg(r),
    r'Top face: $\sin r=\dfrac{\sin62^\circ}{1.52}$, $r=%s$. The faces are parallel, so the angle of incidence at the bottom face is also $r$; $1.52\sin r=\sin e$ gives $e=62^\circ$: the emergent ray is parallel to the incident ray. B: the angle in glass; C: $90^\circ-r$; D: divides by 1.52 again, but light from glass to air bends away from the normal.' % dg(r)))

# ---------- MC19 中：由已知 n1 求 n2 ----------
n1, i, r = 1.36, 42, 37
n2 = n1 * S(i) / S(r)
Q.append(mc(2,
    r'一條光線由乙醇（折射率 1.36）射入一塊透明塑膠，入射角為 42°，折射角為 37°。塑膠的折射率是多少？',
    r'A ray of light passes from ethanol (refractive index 1.36) into a transparent plastic. The angle of incidence is 42° and the angle of refraction is 37°. What is the refractive index of the plastic?',
    sf(n2), [sf(S(i) / S(r)), sf(n1 * S(r) / S(i)), sf(n1 * i / r)], 'D',
    r'$1.36\sin42^\circ=n\sin37^\circ$，$n=\dfrac{1.36\sin42^\circ}{\sin37^\circ}=%s$。A：漏了乙醇的折射率，當作由空氣射入；B：兩個角的正弦對調；C：用角度代替正弦。' % sf(n2),
    r'$1.36\sin42^\circ=n\sin37^\circ$, $n=\dfrac{1.36\sin42^\circ}{\sin37^\circ}=%s$. A: leaves out the ethanol, as if from air; B: the sines are swapped; C: uses the angles instead of their sines.' % sf(n2)))

# ---------- MC20 中：反射光線與折射光線的夾角 ----------
n, i = 1.50, 55
r = AS(S(i) / n)
ang = 180 - i - r
Q.append(mc(2,
    r'空氣中一條光線以入射角 55° 射到一塊玻璃的表面，部分光被反射，部分光折射進入玻璃。玻璃的折射率為 1.50。反射光線與折射光線之間的夾角是多少？',
    r'A ray of light in air strikes a glass surface at an angle of incidence of 55°. Part of the light is reflected and part is refracted into the glass. The refractive index of glass is 1.50. What is the angle between the reflected ray and the refracted ray?',
    dg(ang), [dg(180 - 2 * i), dg(i + r), dg(180 - r)], 'B',
    r'折射角 $r$：$\sin r=\dfrac{\sin55^\circ}{1.50}$，$r=%s$。反射光線與界面成 $90^\circ-55^\circ=35^\circ$，折射光線與界面成 $90^\circ-r$。夾角 $=35^\circ+(90^\circ-r)=180^\circ-55^\circ-r=%s$。A：$180^\circ-2\times55^\circ$，是反射光線與入射光線延長線以外的角；C：$i+r$；D：$180^\circ-r$，漏了反射光線與法線的角。' % (dg(r), dg(ang)),
    r'Angle of refraction: $\sin r=\dfrac{\sin55^\circ}{1.50}$, $r=%s$. The reflected ray makes $90^\circ-55^\circ=35^\circ$ with the surface and the refracted ray makes $90^\circ-r$. The angle between them $=35^\circ+(90^\circ-r)=180^\circ-55^\circ-r=%s$. A: $180^\circ-2\times55^\circ$; C: $i+r$; D: $180^\circ-r$, leaving out the angle of the reflected ray.' % (dg(r), dg(ang)),
    **figs(bnd, 'air', 'glass', i, r, l1=True, refl=True)))

# ---------- MC21 中：偏向角 ----------
n, i = 1.60, 50
r = AS(S(i) / n)
dev = i - r
Q.append(mc(2,
    r'一條光線由空氣以入射角 50° 射入折射率為 1.60 的玻璃。光線進入玻璃時偏離原來方向多少度（即偏向角）？',
    r'A ray of light passes from air into glass of refractive index 1.60 at an angle of incidence of 50°. Through what angle is the ray deviated from its original direction on entering the glass?',
    dg(dev), [dg(r), dg(i + r), dg(90 - r)], 'A',
    r'$\sin r=\dfrac{\sin50^\circ}{1.60}$，$r=%s$。偏向角 $=i-r=50^\circ-%s=%s$。B：只答折射角；C：$i+r$；D：$90^\circ-r$，是折射光線與界面的夾角。' % (dg(r), dg(r), dg(dev)),
    r'$\sin r=\dfrac{\sin50^\circ}{1.60}$, $r=%s$. Deviation $=i-r=50^\circ-%s=%s$. B: gives only the angle of refraction; C: $i+r$; D: $90^\circ-r$, the angle with the surface.' % (dg(r), dg(r), dg(dev))))

# ---------- MC22 中：判斷題 P→Q ----------
a, b = 30, 45
q3 = AS(S(40) * S(b) / S(a))
Q.append(mc(2,
    r'一條光線由介質 P 射入介質 Q。光線在 P 中與法線成 30°，在 Q 中與法線成 45°。以下哪些陳述是正確的？\par (1) P 的折射率比 Q 的大。\par (2) $\dfrac{n_\text{P}}{n_\text{Q}}=\dfrac{\sin45^\circ}{\sin30^\circ}$\par (3) 若光線在 P 中的入射角增至 40°，則它在 Q 中的折射角為 60°。',
    r'A ray of light passes from medium P into medium Q. The ray makes 30° with the normal in P and 45° with the normal in Q. Which of the following statements are correct?\par (1) The refractive index of P is greater than that of Q.\par (2) $\dfrac{n_\text{P}}{n_\text{Q}}=\dfrac{\sin45^\circ}{\sin30^\circ}$\par (3) If the angle of incidence in P increases to 40°, the angle of refraction in Q is 60°.',
    st('12'), [st('13'), st('23'), st('123')], 'A',
    r'(1) 對：光由 P 進入 Q 偏離法線，P 較光密。(2) 對：$n_\text{P}\sin30^\circ=n_\text{Q}\sin45^\circ$。(3) 錯：$\sin\theta=\dfrac{\sin45^\circ}{\sin30^\circ}\sin40^\circ=%s$，$\theta=%s$，不是按比例的 60°。' % (sf(S(40) * S(b) / S(a)), dg(q3)),
    r'(1) Correct: the ray bends away from the normal entering Q, so P is denser. (2) Correct: $n_\text{P}\sin30^\circ=n_\text{Q}\sin45^\circ$. (3) Wrong: $\sin\theta=\dfrac{\sin45^\circ}{\sin30^\circ}\sin40^\circ=%s$, $\theta=%s$, not the proportional value 60°.' % (sf(S(40) * S(b) / S(a)), dg(q3))))

# ---------- MC23 中：哪組數據屬同一玻璃 ----------
n = S(30) / S(19.5)
r60 = AS(S(60) / n)
Q.append(mc(2,
    r'一名學生量得一條光線由空氣以入射角 30° 射入某玻璃塊時，折射角為 19.5°。用同一玻璃塊及同一光源，入射角改為 60° 時，折射角最接近下列哪一個數值？',
    r'A student finds that when a ray of light passes from air into a glass block at an angle of incidence of 30°, the angle of refraction is 19.5°. Using the same block and the same light source, what is the angle of refraction closest to when the angle of incidence is changed to 60°?',
    dg(r60), ['39.0°', dg(AS(2 * S(19.5))), '60.0°'], 'C',
    r'$n=\dfrac{\sin30^\circ}{\sin19.5^\circ}=%s$；$\sin r=\dfrac{\sin60^\circ}{%s}$，$r=%s$。A：$19.5^\circ\times2$，以為折射角與入射角成正比；B：以為 $\sin r$ 加倍（$\sin r=2\sin19.5^\circ$），但加倍的應是 $\sin i$ 而 $\sin60^\circ\ne2\sin30^\circ$；D：以為角度不變。' % (sf(n), sf(n), dg(r60)),
    r'$n=\dfrac{\sin30^\circ}{\sin19.5^\circ}=%s$; $\sin r=\dfrac{\sin60^\circ}{%s}$, $r=%s$. A: $19.5^\circ\times2$, assuming $r$ is proportional to $i$; B: doubles $\sin r$ ($\sin r=2\sin19.5^\circ$), but $\sin60^\circ\ne2\sin30^\circ$; D: assumes the angle is unchanged.' % (sf(n), sf(n), dg(r60))))
Q[-1]['opts'] = ['39.0°', dg(AS(2 * S(19.5))), dg(r60), '60.0°']
CHECK[-1] = (Q[-1]['opts'], dg(r60), 'C')

# ---------- MC24 中：先求 n 再求 r ----------
i1, r1, i2 = 70, 38, 30
n = S(i1) / S(r1)
r2 = AS(S(i2) / n)
Q.append(mc(2,
    r'一條光線由空氣以入射角 70° 射入某液體，折射角為 38°。若入射角改為 30°，折射角是多少？',
    r'A ray of light passes from air into a liquid at an angle of incidence of 70°, and the angle of refraction is 38°. If the angle of incidence is changed to 30°, what is the angle of refraction?',
    dg(r2), [dg(38 * 30 / 70), dg(AS(S(30) / (70 / 38))), dg(AS(S(i2) * n))], 'D',
    r'$n=\dfrac{\sin70^\circ}{\sin38^\circ}=%s$；$\sin r=\dfrac{\sin30^\circ}{%s}$，$r=%s$。A：$38^\circ\times\dfrac{30}{70}$，按比例縮小角度；B：用 $\dfrac{70}{38}$ 作折射率；C：$\sin r=%s\sin30^\circ$，把 $n$ 放錯位置。' % (sf(n), sf(n), dg(r2), sf(n)),
    r'$n=\dfrac{\sin70^\circ}{\sin38^\circ}=%s$; $\sin r=\dfrac{\sin30^\circ}{%s}$, $r=%s$. A: $38^\circ\times\dfrac{30}{70}$ scales the angle; B: uses $\dfrac{70}{38}$ as the refractive index; C: $\sin r=%s\sin30^\circ$ puts $n$ on the wrong side.' % (sf(n), sf(n), dg(r2), sf(n))))
Q[-1]['opts'] = [dg(38 * 30 / 70), dg(AS(S(30) / (70 / 38))), dg(AS(S(i2) * n)), dg(r2)]
CHECK[-1] = (Q[-1]['opts'], dg(r2), 'D')

# ---------- MC25 中：等邊三稜鏡（光在稜鏡內與第二面法線的角）----------
n, i = 1.50, 45
r1 = AS(S(i) / n)
r2 = 60 - r1
Q.append(mc(2,
    r'一條單色光線由空氣以入射角 45° 射到一個等邊玻璃三稜鏡 ABC 的 AB 面，折射後射到 AC 面，如圖所示。玻璃的折射率為 1.50。光線在 AC 面上的入射角 $x$ 是多少？',
    r'A ray of monochromatic light in air strikes face AB of an equilateral glass prism ABC at an angle of incidence of 45°. After refraction it reaches face AC, as shown. The refractive index of glass is 1.50. What is the angle of incidence $x$ at face AC?',
    dg(r2), [dg(r1), dg(90 - r1), dg(60 - 45)], 'B',
    r'AB 面：$\sin r_1=\dfrac{\sin45^\circ}{1.50}$，$r_1=%s$。等邊三稜鏡中 $r_1+x=60^\circ$（兩條法線與光線組成的三角形），所以 $x=60^\circ-%s=%s$。A：以為 $x=r_1$；C：$90^\circ-r_1$，是光線與 AB 面的夾角；D：$60^\circ-45^\circ$，用了入射角而非折射角。' % (dg(r1), dg(r1), dg(r2)),
    r'Face AB: $\sin r_1=\dfrac{\sin45^\circ}{1.50}$, $r_1=%s$. In an equilateral prism $r_1+x=60^\circ$ (from the triangle formed by the two normals and the ray), so $x=60^\circ-%s=%s$. A: assumes $x=r_1$; C: $90^\circ-r_1$, the angle with face AB; D: $60^\circ-45^\circ$ uses the angle of incidence instead of the angle of refraction.' % (dg(r1), dg(r1), dg(r2))))
Q[-1].update(figs(prism_fig, 1.50, 45, lx='$x$'))

# ---------- MC26 中：半圓形塊 ----------
n, a = 1.45, 30
b_ = AS(n * S(a))
Q.append(mc(2,
    r'一條光線沿半徑射向一塊半圓形膠玻璃塊的圓心 O，然後由平面射入空氣，如圖所示。光線在膠玻璃中與法線成 30°。膠玻璃的折射率為 1.45。光線射入空氣後與法線所成的角 $\theta$ 是多少？',
    r'A ray of light travels along a radius towards the centre O of a semicircular Perspex block and then passes through the flat face into air, as shown. The ray makes 30° with the normal in the Perspex. The refractive index of Perspex is 1.45. What is the angle $\theta$ between the emergent ray and the normal?',
    dg(b_), [dg(AS(S(a) / n)), dg(a * n), '30.0°'], 'D',
    r'光線沿半徑射入弧面時與弧面垂直，方向不變。在 O 點：$1.45\sin30^\circ=\sin\theta$，$\sin\theta=%s$，$\theta=%s$。A：把 1.45 放錯位置；B：$30^\circ\times1.45$；C：以為光線在 O 點也不偏折。' % (sf(n * S(a)), dg(b_)),
    r'Along a radius, the ray meets the curved surface normally and is undeviated. At O: $1.45\sin30^\circ=\sin\theta$, $\sin\theta=%s$, $\theta=%s$. A: puts 1.45 on the wrong side; B: $30^\circ\times1.45$; C: assumes the ray is not bent at O either.' % (sf(n * S(a)), dg(b_)),
    **figs(semi, a, b_, la=True, lb=r'$\theta$', mat='perspex')))

# ---------- MC27 中：魚缸（玻璃壁）水→空氣 ----------
nw, ng, a = 1.33, 1.50, 35
e = AS(nw * S(a))
rg = ref(nw, a, ng)
Q.append(mc(2,
    r'魚缸中的一條光線在水中以 35° 的入射角射向魚缸的玻璃壁，穿過兩面平行的玻璃壁後射入空氣。水和玻璃的折射率分別為 1.33 和 1.50。光線在空氣中的折射角是多少？',
    r'In a fish tank, a ray of light in water strikes the glass wall at an angle of incidence of 35°. It passes through the parallel-sided glass wall into air. The refractive indices of water and glass are 1.33 and 1.50 respectively. What is the angle of refraction in air?',
    dg(e), [dg(rg), dg(AS(ng * S(a))), dg(a * nw)], 'A',
    r'$1.33\sin35^\circ=1.50\sin\theta_g=1\times\sin\theta_a$，所以 $\sin\theta_a=1.33\sin35^\circ=%s$，$\theta_a=%s$，與玻璃的折射率無關。B：玻璃中的角 %s；C：誤用玻璃的折射率，$\sin\theta_a=1.50\sin35^\circ$；D：$35^\circ\times1.33$，用角度代替正弦。' % (sf(nw * S(a)), dg(e), dg(rg)),
    r'$1.33\sin35^\circ=1.50\sin\theta_g=1\times\sin\theta_a$, so $\sin\theta_a=1.33\sin35^\circ=%s$, $\theta_a=%s$, independent of the glass. B: the angle in the glass, %s; C: wrongly uses the glass index, $\sin\theta_a=1.50\sin35^\circ$; D: $35^\circ\times1.33$ uses angles instead of sines.' % (sf(nw * S(a)), dg(e), dg(rg))))

# ---------- MC28 中：泳池燈 ----------
n, a = 1.33, 42
e = AS(n * S(a))
Q.append(mc(2,
    r'泳池底部的一盞燈發出一條光線，光線在水中以入射角 42° 射到水面，然後射入空氣。水的折射率為 1.33。光線在空氣中的折射角是多少？',
    r'A lamp at the bottom of a swimming pool sends out a ray of light. The ray strikes the water surface at an angle of incidence of 42° and passes into air. The refractive index of water is 1.33. What is the angle of refraction in air?',
    dg(e), [dg(AS(S(a) / n)), dg(a * n), dg(90 - e)], 'C',
    r'$1.33\sin42^\circ=\sin r$，$\sin r=%s$，$r=%s$。A：把 1.33 放錯位置；B：$42^\circ\times1.33$；D：與水面的夾角。' % (sf(n * S(a)), dg(e)),
    r'$1.33\sin42^\circ=\sin r$, $\sin r=%s$, $r=%s$. A: puts 1.33 on the wrong side; B: $42^\circ\times1.33$; D: the angle with the water surface.' % (sf(n * S(a)), dg(e))))

# ---------- MC29 中：X→Y 求 nY ----------
nx, a, b_ = 1.60, 30, 40
ny = nx * S(a) / S(b_)
Q.append(mc(2,
    r'一條光線由介質 X 射入介質 Y。X 的折射率為 1.60。光線在 X 中的入射角為 30°，在 Y 中的折射角為 40°。Y 的折射率是多少？',
    r'A ray of light passes from medium X into medium Y. The refractive index of X is 1.60. The angle of incidence in X is 30° and the angle of refraction in Y is 40°. What is the refractive index of Y?',
    sf(ny), [sf(S(a) / S(b_)), sf(nx * a / b_), sf(nx * S(b_) / S(a))], 'D',
    r'$1.60\sin30^\circ=n_\text{Y}\sin40^\circ$，$n_\text{Y}=%s$。A：漏了 $n_\text{X}$；B：用角度代替正弦；C：兩個角的正弦對調（光在 Y 中偏離法線，Y 的折射率應比 X 的小）。' % sf(ny),
    r'$1.60\sin30^\circ=n_\text{Y}\sin40^\circ$, $n_\text{Y}=%s$. A: leaves out $n_\text{X}$; B: uses angles instead of sines; C: the sines are swapped (the ray bends away from the normal in Y, so Y must have a smaller index than X).' % sf(ny)))

# ---------- MC30 中：由 r 求 i ----------
n, r = 1.55, 30
i = AS(n * S(r))
Q.append(mc(2,
    r'要令一條光線由空氣射入折射率為 1.55 的玻璃後，折射角為 30°，入射角應是多少？',
    r'A ray of light passes from air into glass of refractive index 1.55. What angle of incidence gives an angle of refraction of 30°?',
    dg(i), [dg(AS(S(r) / n)), dg(r * n), dg(90 - i)], 'B',
    r'$\sin i=1.55\sin30^\circ=%s$，$i=%s$。A：$\sin i=\dfrac{\sin30^\circ}{1.55}$；C：$30^\circ\times1.55$；D：$90^\circ-i$，是入射光線與玻璃表面的夾角。' % (sf(n * S(r)), dg(i)),
    r'$\sin i=1.55\sin30^\circ=%s$, $i=%s$. A: $\sin i=\dfrac{\sin30^\circ}{1.55}$; C: $30^\circ\times1.55$; D: $90^\circ-i$, the angle with the glass surface.' % (sf(n * S(r)), dg(i))))

# ---------- MC31 中：冕牌玻璃→燧石玻璃 ----------
n1, n2, a = 1.52, 1.65, 60
r = ref(n1, a, n2)
Q.append(mc(2,
    r'一塊冕牌玻璃（折射率 1.52）與一塊燧石玻璃（折射率 1.65）緊貼在一起。冕牌玻璃中的一條光線以入射角 60° 射到兩者的界面，然後進入燧石玻璃。燧石玻璃中的折射角是多少？',
    r'A piece of crown glass (refractive index 1.52) is in contact with a piece of flint glass (refractive index 1.65). A ray of light in the crown glass strikes the boundary at an angle of incidence of 60° and enters the flint glass. What is the angle of refraction in the flint glass?',
    dg(r), [dg(AS(S(a) / n2)), dg(ref(n2, a, n1)), dg(a * n1 / n2)], 'C',
    r'$1.52\sin60^\circ=1.65\sin r$，$\sin r=%s$，$r=%s$。A：漏了冕牌玻璃的折射率，當作由空氣射入；B：兩個折射率對調；D：$60^\circ\times\dfrac{1.52}{1.65}$。' % (sf(n1 * S(a) / n2), dg(r)),
    r'$1.52\sin60^\circ=1.65\sin r$, $\sin r=%s$, $r=%s$. A: leaves out the crown glass, as if from air; B: swaps the two indices; D: $60^\circ\times\dfrac{1.52}{1.65}$.' % (sf(n1 * S(a) / n2), dg(r))))

# ---------- MC32 中：兩介質折射率之比 ----------
i, rx, ry = 50, 30, 35
k = S(ry) / S(rx)
Q.append(mc(2,
    r'兩條光線由空氣以相同的入射角 50° 分別射入介質 X 和介質 Y，折射角分別為 30° 和 35°。$\dfrac{n_\text{X}}{n_\text{Y}}$ 是多少？',
    r'Two rays of light pass from air at the same angle of incidence of 50° into medium X and medium Y respectively. The angles of refraction are 30° and 35° respectively. What is $\dfrac{n_\text{X}}{n_\text{Y}}$?',
    sf(k), [sf(1 / k), sf(ry / rx), sf(S(i) / S(rx))], 'D',
    r'$\sin50^\circ=n_\text{X}\sin30^\circ=n_\text{Y}\sin35^\circ$，所以 $\dfrac{n_\text{X}}{n_\text{Y}}=\dfrac{\sin35^\circ}{\sin30^\circ}=%s$（X 的折射角較小，折射率較大）。A：上下倒轉；B：用角度之比；C：只是 $n_\text{X}$ 的值。' % sf(k),
    r'$\sin50^\circ=n_\text{X}\sin30^\circ=n_\text{Y}\sin35^\circ$, so $\dfrac{n_\text{X}}{n_\text{Y}}=\dfrac{\sin35^\circ}{\sin30^\circ}=%s$ (X has the smaller angle of refraction, so the larger index). A: upside down; B: the ratio of the angles; C: only the value of $n_\text{X}$.' % sf(k)))

# ---------- MC33 中：由數據認出物料 ----------
nn = S(45) / S(26)
Q.append(mc(2,
    r'一條光線由空氣以入射角 45° 射入一塊透明物料，折射角為 26.0°。根據下表，該物料最可能是甚麼？',
    r'A ray of light passes from air into a transparent material at an angle of incidence of 45°. The angle of refraction is 26.0°. Using the table below, what is the material most likely to be?',
    ('燧石玻璃', 'flint glass'), [('水', 'water'), ('膠玻璃', 'Perspex'), ('鑽石', 'diamond')], 'C',
    r'$n=\dfrac{\sin45^\circ}{\sin26.0^\circ}=%s$，最接近燧石玻璃的 1.61。若用角度之比 $\dfrac{45}{26.0}=1.73$，或上下倒轉得 0.620，都找不到相符的物料。' % sf(nn),
    r'$n=\dfrac{\sin45^\circ}{\sin26.0^\circ}=%s$, closest to flint glass, 1.61. Using the ratio of angles $\dfrac{45}{26.0}=1.73$, or the inverted ratio 0.620, matches no material.' % sf(nn),
    fig_zh=table('zh', ['物料', '水', '膠玻璃', '燧石玻璃', '鑽石'], [['折射率', '1.33', '1.49', '1.61', '2.42']]),
    fig_en=table('en', ['material', 'water', 'Perspex', 'flint glass', 'diamond'], [['refractive index', '1.33', '1.49', '1.61', '2.42']])))
assert sf(nn) == '1.61' and sf(45 / 26) == '1.73' and sf(S(26) / S(45)) == '0.620'

# ---------- MC34 中：折射光線與液面成 52° ----------
i, sa = 58, 52
r = 90 - sa
n = S(i) / S(r)
Q.append(mc(2,
    r'一條光線由空氣以入射角 58° 射入某液體。液體中的折射光線與液面成 52°。液體的折射率是多少？',
    r'A ray of light passes from air into a liquid at an angle of incidence of 58°. The refracted ray in the liquid makes an angle of 52° with the liquid surface. What is the refractive index of the liquid?',
    sf(n), [sf(S(i) / S(sa)), sf(i / r), sf(S(r) / S(i))], 'B',
    r'折射角 $=90^\circ-52^\circ=38^\circ$。$n=\dfrac{\sin58^\circ}{\sin38^\circ}=%s$。A：直接用 52°，沒有換成由法線量起的角；C：$\dfrac{58}{38}$；D：上下倒轉。' % sf(n),
    r'Angle of refraction $=90^\circ-52^\circ=38^\circ$. $n=\dfrac{\sin58^\circ}{\sin38^\circ}=%s$. A: uses 52° directly instead of the angle from the normal; C: $\dfrac{58}{38}$; D: upside down.' % sf(n)))
Q[-1]['opts'] = [sf(S(i) / S(sa)), sf(n), sf(i / r), sf(S(r) / S(i))]
CHECK[-1] = (Q[-1]['opts'], sf(n), 'B')

# ---------- MC35 中：水→玻璃底→空氣 ----------
nw, ng, a = 1.33, 1.50, 45
rg = ref(nw, a, ng)
ea = AS(nw * S(a))
Q.append(mc(2,
    r'一個魚缸的底部是一塊兩面平行的玻璃板，魚缸放在高架上，玻璃板下面是空氣。水中一條光線以入射角 45° 射到玻璃板，穿過玻璃板後射入下面的空氣，如圖所示。水和玻璃的折射率分別為 1.33 和 1.50。光線在空氣中與法線所成的角 $\theta$ 是多少？',
    r'The bottom of a fish tank is a parallel-sided glass plate. The tank stands on a raised frame, with air below the plate. A ray of light in the water strikes the plate at an angle of incidence of 45°, passes through it and enters the air below, as shown. The refractive indices of water and glass are 1.33 and 1.50 respectively. What is the angle $\theta$ between the ray in air and the normal?',
    dg(ea), [dg(rg), '45.0°', dg(a * nw)], 'D',
    r'$1.33\sin45^\circ=1.50\sin\theta_g=1\times\sin\theta$，$\sin\theta=1.33\sin45^\circ=%s$，$\theta=%s$。A：玻璃中的角 %s；B：以為光線穿過平行玻璃板後方向不變，但光由水射入空氣，前後介質不同；C：$45^\circ\times1.33$。' % (sf(nw * S(a)), dg(ea), dg(rg)),
    r'$1.33\sin45^\circ=1.50\sin\theta_g=1\times\sin\theta$, $\sin\theta=1.33\sin45^\circ=%s$, $\theta=%s$. A: the angle in glass, %s; B: assumes the direction is unchanged after a parallel plate, but the light starts in water and ends in air; C: $45^\circ\times1.33$.' % (sf(nw * S(a)), dg(ea), dg(rg)),
    **figs(layers, ['water', 'glass', 'air'], [a, rg, ea], labs=[a, None, r'$\theta$'], fills=[12, 30, 0], th=0.9)))

# ---------- MC36 中：由偏向角求 n ----------
i, dev = 40, 15
r = i - dev
n = S(i) / S(r)
Q.append(mc(2,
    r'一條光線由空氣以入射角 40° 射入某種玻璃，進入玻璃時光線的方向偏轉了 15°。玻璃的折射率是多少？',
    r'A ray of light passes from air into a type of glass at an angle of incidence of 40°. On entering the glass, the ray is deviated by 15°. What is the refractive index of the glass?',
    sf(n), [sf(S(i) / S(dev)), sf(S(i) / S(i + dev)), sf(i / r)], 'C',
    r'光進入玻璃偏向法線，折射角 $r=40^\circ-15^\circ=25^\circ$。$n=\dfrac{\sin40^\circ}{\sin25^\circ}=%s$。A：把偏向角當作折射角；B：以為折射角是 $40^\circ+15^\circ$（偏離法線），得出小於 1 的折射率；D：$\dfrac{40}{25}$。' % sf(n),
    r'Entering glass, the ray bends towards the normal, so $r=40^\circ-15^\circ=25^\circ$. $n=\dfrac{\sin40^\circ}{\sin25^\circ}=%s$. A: takes the deviation as the angle of refraction; B: takes $r=40^\circ+15^\circ$ (bending away), giving an index less than 1; D: $\dfrac{40}{25}$.' % sf(n)))

# ---------- MC37 中：三層液體 ----------
nA, nB, nC, a = 1.36, 1.47, 1.33, 35
tB = ref(nA, a, nB)
tC = ref(nA, a, nC)
Q.append(mc(2,
    r'一個量筒內有三種互不相溶的液體，分成三層，如圖所示。液體 1、2、3 的折射率分別為 1.36、1.47 和 1.33。液體 1 中的一條光線以 35° 的入射角射到液體 1 與液體 2 的界面，最後進入液體 3。光線在液體 3 中與法線所成的角 $\theta$ 是多少？',
    r'A measuring cylinder contains three immiscible liquids in three layers, as shown. The refractive indices of liquids 1, 2 and 3 are 1.36, 1.47 and 1.33 respectively. A ray of light in liquid 1 strikes the boundary between liquids 1 and 2 at an angle of incidence of 35° and finally enters liquid 3. What is the angle $\theta$ between the ray in liquid 3 and the normal?',
    dg(tC), [dg(tB), '35.0°', dg(ref(nB, a, nC))], 'B',
    r'界面互相平行，$n\sin\theta$ 在每層都相同：$1.36\sin35^\circ=1.33\sin\theta$，$\sin\theta=%s$，$\theta=%s$。A：液體 2 中的角；C：以為最後方向與起初相同，但液體 1 和液體 3 的折射率不同；D：用了液體 2 的折射率作起點，$1.47\sin35^\circ=1.33\sin\theta$。' % (sf(nA * S(a) / nC), dg(tC)),
    r'The boundaries are parallel, so $n\sin\theta$ is the same in every layer: $1.36\sin35^\circ=1.33\sin\theta$, $\sin\theta=%s$, $\theta=%s$. A: the angle in liquid 2; C: assumes the final direction equals the initial one, but liquids 1 and 3 have different indices; D: starts with the index of liquid 2, $1.47\sin35^\circ=1.33\sin\theta$.' % (sf(nA * S(a) / nC), dg(tC)),
    **figs(layers, ['L1', 'L2', 'L3'], [a, tB, tC], labs=[a, None, r'$\theta$'], fills=[8, 22, 14], th=1.0,
           nlab=['$n=1.36$', '$n=1.47$', '$n=1.33$'])))

# ---------- MC38 中：掠射入射，最大折射角 ----------
n = 1.50
rmax = AS(1 / n)
Q.append(mc(2,
    r'光由空氣射入折射率為 1.50 的玻璃。無論入射角多大，玻璃中的折射角都不會超過某個數值。這個最大的折射角最接近多少？',
    r'Light passes from air into glass of refractive index 1.50. However large the angle of incidence, the angle of refraction in the glass never exceeds a certain value. What is this maximum angle of refraction closest to?',
    dg(rmax), ['90.0°', '60.0°', dg(90 - rmax)], 'D',
    r'入射角最大接近 90°（光線幾乎沿表面射入）。$\sin r=\dfrac{\sin90^\circ}{1.50}=\dfrac{1}{1.50}$，$r=%s$。A：以為折射角可達 90°，但光進入玻璃必定偏向法線；B：$\dfrac{90^\circ}{1.50}$；C：$90^\circ-%s$。' % (dg(rmax), dg(rmax)),
    r'The largest angle of incidence is close to 90° (the ray almost grazes the surface). $\sin r=\dfrac{\sin90^\circ}{1.50}=\dfrac{1}{1.50}$, $r=%s$. A: assumes $r$ can reach 90°, but light entering glass always bends towards the normal; B: $\dfrac{90^\circ}{1.50}$; C: $90^\circ-%s$.' % (dg(rmax), dg(rmax))))

# ---------- MC39 中：玻璃→液體求 n ----------
ng, a, b_ = 1.50, 35, 40
nl = ng * S(a) / S(b_)
Q.append(mc(2,
    r'一塊玻璃（折射率 1.50）浸在某液體中。玻璃內的一條光線以入射角 35° 射到玻璃–液體界面，射入液體後的折射角為 40°。液體的折射率是多少？',
    r'A glass block (refractive index 1.50) is immersed in a liquid. A ray of light in the glass strikes the glass–liquid boundary at an angle of incidence of 35° and is refracted into the liquid at an angle of 40°. What is the refractive index of the liquid?',
    sf(nl), [sf(S(a) / S(b_)), sf(ng * S(b_) / S(a)), sf(ng * a / b_)], 'C',
    r'$1.50\sin35^\circ=n\sin40^\circ$，$n=%s$。A：漏了玻璃的折射率；B：兩個角的正弦對調（得出比玻璃還大的折射率，但光進入液體偏離法線，液體應較光疏）；D：$1.50\times\dfrac{35}{40}$。' % sf(nl),
    r'$1.50\sin35^\circ=n\sin40^\circ$, $n=%s$. A: leaves out the glass index; B: swaps the sines (giving an index larger than glass, but the ray bends away from the normal, so the liquid is less dense); D: $1.50\times\dfrac{35}{40}$.' % sf(nl)))
Q[-1]['opts'] = [sf(S(a) / S(b_)), sf(ng * S(b_) / S(a)), sf(nl), sf(ng * a / b_)]
CHECK[-1] = (Q[-1]['opts'], sf(nl), 'C')

# ---------- MC40 中：空氣→液體→玻璃，求 i ----------
nl, ng, rg = 1.36, 1.52, 25
i = AS(ng * S(rg))
Q.append(mc(2,
    r'一個水缸內盛着液體（折射率 1.36），缸底平放着一塊玻璃板（折射率 1.52）。空氣中一條光線射到液面，穿過液體後進入玻璃板。玻璃中的光線與法線成 25°。光線在空氣中的入射角是多少？',
    r'A tank contains a liquid (refractive index 1.36), and a glass plate (refractive index 1.52) lies flat on the bottom. A ray of light in air strikes the liquid surface, passes through the liquid and enters the glass plate. The ray in the glass makes 25° with the normal. What is the angle of incidence in air?',
    dg(i), [dg(AS(nl * S(rg))), dg(rg * ng), dg(ref(ng, rg, nl))], 'A',
    r'所有界面都是水平的，$1\times\sin i=1.36\sin\theta_l=1.52\sin25^\circ$，$\sin i=%s$，$i=%s$。B：用了液體的折射率；C：$25^\circ\times1.52$；D：液體中的角。' % (sf(ng * S(rg)), dg(i)),
    r'All the boundaries are horizontal, so $1\times\sin i=1.36\sin\theta_l=1.52\sin25^\circ$, $\sin i=%s$, $i=%s$. B: uses the index of the liquid; C: $25^\circ\times1.52$; D: the angle in the liquid.' % (sf(ng * S(rg)), dg(i))))

# ---------- MC41 難：玻璃立方體側面入射角 ----------
n, i = 1.50, 60
r = AS(S(i) / n)
Q.append(mc(3,
    r'空氣中一條光線以入射角 60° 射到一個玻璃立方體的頂面，折射後射到立方體的一個豎直側面。玻璃的折射率為 1.50。光線在該側面上的入射角是多少？',
    r'A ray of light in air strikes the top face of a glass cube at an angle of incidence of 60°. After refraction it reaches a vertical side face of the cube. The refractive index of glass is 1.50. What is the angle of incidence at the side face?',
    dg(90 - r), [dg(r), '60.0°', '30.0°'], 'B',
    r'頂面：$\sin r=\dfrac{\sin60^\circ}{1.50}$，$r=%s$（與豎直法線所成的角）。側面的法線是水平的，與頂面的法線互相垂直，所以側面上的入射角 $=90^\circ-%s=%s$。A：以為與頂面的折射角相同；C：以為等於頂面的入射角；D：$90^\circ-60^\circ$，用了空氣中的角。' % (dg(r), dg(r), dg(90 - r)),
    r'Top face: $\sin r=\dfrac{\sin60^\circ}{1.50}$, $r=%s$ (measured from the vertical normal). The normal to the side face is horizontal, perpendicular to the normal of the top face, so the angle of incidence at the side face $=90^\circ-%s=%s$. A: assumes it equals the angle of refraction at the top; C: assumes it equals the angle of incidence at the top; D: $90^\circ-60^\circ$ uses the angle in air.' % (dg(r), dg(r), dg(90 - r))))

# ---------- MC42 難：反射光線與折射光線互相垂直 ----------
n = 1.50
i = math.degrees(math.atan(n))
r = 90 - i
assert near(S(i), n * S(r), 1e-9)
Q.append(mc(3,
    r'空氣中一條光線射到一塊玻璃（折射率 1.50）的表面，部分光被反射，部分光折射進入玻璃。若反射光線與折射光線剛好互相垂直，入射角是多少？',
    r'A ray of light in air strikes the surface of a glass block (refractive index 1.50). Part of the light is reflected and part is refracted into the glass. If the reflected ray and the refracted ray are exactly perpendicular to each other, what is the angle of incidence?',
    dg(i), [dg(AS(1 / n)), dg(r), dg(90 - AS(1 / n))], 'D',
    r'反射光線與界面成 $90^\circ-i$，折射光線與界面成 $90^\circ-r$。互相垂直：$(90^\circ-i)+(90^\circ-r)=90^\circ$，即 $i+r=90^\circ$。$\sin i=1.50\sin(90^\circ-i)=1.50\cos i$，$\tan i=1.50$，$i=%s$。A：$\sin i=\dfrac{1}{1.50}$；B：這是折射角 $r=%s$；C：$90^\circ-%s$。' % (dg(i), dg(r), dg(AS(1 / n))),
    r'The reflected ray makes $90^\circ-i$ with the surface and the refracted ray makes $90^\circ-r$. Perpendicular: $(90^\circ-i)+(90^\circ-r)=90^\circ$, so $i+r=90^\circ$. $\sin i=1.50\sin(90^\circ-i)=1.50\cos i$, $\tan i=1.50$, $i=%s$. A: $\sin i=\dfrac{1}{1.50}$; B: this is the angle of refraction $r=%s$; C: $90^\circ-%s$.' % (dg(i), dg(r), dg(AS(1 / n)))))

# ---------- MC43 難：A→B、A→C，求 B→C ----------
ans = AS(S(30) * S(35) / S(30))
assert near(ans, 35)
w1 = AS(S(30) * S(30) / S(35))
w3 = AS(S(40) * S(35) / S(30))
Q.append(mc(3,
    r'光由介質 A 以入射角 40° 射入介質 B 時，折射角為 30°；光由介質 A 以入射角 40° 射入介質 C 時，折射角為 35°。若光由介質 B 以入射角 30° 射入介質 C，折射角是多少？',
    r'When light passes from medium A into medium B at an angle of incidence of 40°, the angle of refraction is 30°. When light passes from medium A into medium C at an angle of incidence of 40°, the angle of refraction is 35°. If light passes from medium B into medium C at an angle of incidence of 30°, what is the angle of refraction?',
    '35.0°', [dg(w1), '40.0°', dg(w3)], 'C',
    r'$n_\text{A}\sin40^\circ=n_\text{B}\sin30^\circ=n_\text{C}\sin35^\circ$。B→C：$n_\text{B}\sin30^\circ=n_\text{C}\sin\theta$，而 $n_\text{B}\sin30^\circ=n_\text{C}\sin35^\circ$，所以 $\theta=35^\circ$（光路可逆，三者的 $n\sin\theta$ 相同）。A：把 $\dfrac{n_\text{B}}{n_\text{C}}$ 上下倒轉；B：以為光回到 A 中的方向；D：$\sin\theta=\dfrac{\sin35^\circ}{\sin30^\circ}\sin40^\circ$，混淆了各個角。',
    r'$n_\text{A}\sin40^\circ=n_\text{B}\sin30^\circ=n_\text{C}\sin35^\circ$. B to C: $n_\text{B}\sin30^\circ=n_\text{C}\sin\theta$, and $n_\text{B}\sin30^\circ=n_\text{C}\sin35^\circ$, so $\theta=35^\circ$ (the value of $n\sin\theta$ is the same for all three). A: inverts $\dfrac{n_\text{B}}{n_\text{C}}$; B: assumes the direction in A; D: $\sin\theta=\dfrac{\sin35^\circ}{\sin30^\circ}\sin40^\circ$ mixes up the angles.'))

# ---------- MC44 難：同一介質，由一組數據推另一組 ----------
n = S(30) / S(20)
r60 = AS(S(60) / n)
Q.append(mc(3,
    r'光由空氣以入射角 30° 射入某透明物料時，折射角為 20°。若入射角改為 60°，折射角是多少？',
    r'When light passes from air into a transparent material at an angle of incidence of 30°, the angle of refraction is 20°. If the angle of incidence is changed to 60°, what is the angle of refraction?',
    dg(r60), ['40.0°', dg(AS(2 * S(20))), dg(90 - r60)], 'A',
    r'$n=\dfrac{\sin30^\circ}{\sin20^\circ}=%s$；$\sin r=\dfrac{\sin60^\circ}{%s}=%s$，$r=%s$。B：$20^\circ\times2$，以為角度成正比；C：$\sin r=2\sin20^\circ$，以為 $\sin60^\circ=2\sin30^\circ$；D：$90^\circ-r$。' % (sf(n), sf(n), sf(S(60) / n), dg(r60)),
    r'$n=\dfrac{\sin30^\circ}{\sin20^\circ}=%s$; $\sin r=\dfrac{\sin60^\circ}{%s}=%s$, $r=%s$. B: $20^\circ\times2$, assuming the angles are proportional; C: $\sin r=2\sin20^\circ$, assuming $\sin60^\circ=2\sin30^\circ$; D: $90^\circ-r$.' % (sf(n), sf(n), sf(S(60) / n), dg(r60))))

# ---------- MC45 難：水點 AOB ----------
n, i = 1.33, 60
r = AS(S(i) / n)
aob = 180 - 2 * r
Q.append(mc(3,
    r'空氣中一條光線以入射角 60° 射到一顆球形水點上的 A 點，折射後射到水點另一邊的 B 點，如圖所示。O 為水點的圓心。水的折射率為 1.33。$\angle$AOB 是多少？',
    r'A ray of light in air strikes a spherical water drop at point A at an angle of incidence of 60°. After refraction it reaches point B on the other side of the drop, as shown. O is the centre of the drop. The refractive index of water is 1.33. What is $\angle$AOB?',
    dg(aob), [dg(2 * r), '60.0°', dg(180 - r)], 'B',
    r'$\sin r=\dfrac{\sin60^\circ}{1.33}$，$r=%s$。OA、OB 都是半徑，三角形 AOB 是等腰三角形，$\angle$OAB $=\angle$OBA $=r$，所以 $\angle$AOB $=180^\circ-2r=%s$。A：$2r$；C：$180^\circ-2\times60^\circ$，用了入射角；D：$180^\circ-r$，只減去一個底角。' % (dg(r), dg(aob)),
    r'$\sin r=\dfrac{\sin60^\circ}{1.33}$, $r=%s$. OA and OB are radii, so triangle AOB is isosceles with $\angle$OAB $=\angle$OBA $=r$, and $\angle$AOB $=180^\circ-2r=%s$. A: $2r$; C: $180^\circ-2\times60^\circ$ uses the angle of incidence; D: $180^\circ-r$ subtracts only one base angle.' % (dg(r), dg(aob)),
    **figs(drop, n, i, la=True, lAOB='?')))

# ---------- MC46 難：由玻璃塊幾何求 n ----------
T, X, i = 4.0, 2.0, 45
r = math.degrees(math.atan(X / T))
n = S(i) / S(r)
Q.append(mc(3,
    r'空氣中一條光線以入射角 45° 射到一塊厚 4.0 cm 的長方玻璃塊頂面，然後射到底面。光線在底面的射出點與入射點正下方的點相距 2.0 cm，如圖所示。玻璃的折射率是多少？',
    r'A ray of light in air strikes the top face of a rectangular glass block 4.0 cm thick at an angle of incidence of 45°, and then reaches the bottom face. The point where the ray reaches the bottom face is 2.0 cm from the point directly below the point of incidence, as shown. What is the refractive index of the glass?',
    sf(n), [sf(S(i) / S(math.degrees(math.atan(T / X)))), sf(i / r), sf(S(i) / (X / T))], 'D',
    r'$\tan r=\dfrac{2.0}{4.0}$，$r=%s$。$n=\dfrac{\sin45^\circ}{\sin%s}=%s$。A：$\tan r=\dfrac{4.0}{2.0}$，把兩邊對調；B：$\dfrac{45}{%s}$，用角度之比；C：誤以為 $\sin r=\dfrac{2.0}{4.0}$（4.0 cm 不是斜邊）。' % (dg(r), dg(r), sf(n), sf(r)),
    r'$\tan r=\dfrac{2.0}{4.0}$, $r=%s$. $n=\dfrac{\sin45^\circ}{\sin%s}=%s$. A: $\tan r=\dfrac{4.0}{2.0}$, the sides swapped; B: $\dfrac{45}{%s}$, the ratio of angles; C: takes $\sin r=\dfrac{2.0}{4.0}$ (4.0 cm is not the hypotenuse).' % (dg(r), dg(r), sf(n), sf(r)),
    **figs(block, n, i, T=2.2, li=True, dimT='4.0 cm', dimX='2.0 cm', ext=1.0)))

# ---------- MC47 難：判斷題，多層平行介質 ----------
Q.append(mc(3,
    r'一塊玻璃板（折射率 1.50）平放在一層水（折射率 1.33）上，水層的底部是一塊薄而兩面平行的透明塑膠片，塑膠片下面是空氣。空氣中一條光線斜射到玻璃板，依次穿過玻璃、水和塑膠片，最後射入下面的空氣。所有界面都是水平的。以下哪些陳述是正確的？\par (1) 最後射出的光線與最初的入射光線平行。\par (2) 光線在水中與法線所成的角與玻璃的折射率無關。\par (3) 光線在玻璃中與法線所成的角比在水中的大。',
    r'A glass plate (refractive index 1.50) lies flat on a layer of water (refractive index 1.33). The bottom of the water layer is a thin parallel-sided transparent plastic sheet with air below it. A ray of light in air strikes the glass plate obliquely and passes through the glass, the water and the plastic sheet in turn, finally emerging into the air below. All the boundaries are horizontal. Which of the following statements are correct?\par (1) The final emergent ray is parallel to the original incident ray.\par (2) The angle between the ray in the water and the normal does not depend on the refractive index of the glass.\par (3) The angle between the ray and the normal is larger in the glass than in the water.',
    st('12'), [st('13'), st('23'), st('123')], 'C',
    r'所有界面平行，$n\sin\theta$ 在每一層都相同。(1) 對：光線最後回到空氣，$\sin\theta$ 與最初相同，所以射出光線與入射光線平行。(2) 對：$\sin\theta_\text{水}=\dfrac{\sin i}{1.33}$，只與空氣中的入射角及水的折射率有關。(3) 錯：玻璃的折射率較大，$\sin\theta$ 較小，所以玻璃中的角較小。',
    r'All boundaries are parallel, so $n\sin\theta$ is the same in every layer. (1) Correct: the ray ends up in air again with the same $\sin\theta$, so it is parallel to the incident ray. (2) Correct: $\sin\theta_\text{water}=\dfrac{\sin i}{1.33}$ depends only on the angle of incidence in air and the index of water. (3) Wrong: glass has the larger index, so $\sin\theta$ and the angle are smaller in glass.'))
Q[-1]['opts_zh'] = [st('13')[0], st('23')[0], st('12')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('13')[1], st('23')[1], st('12')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('12')[0], 'C'); CHECK[-1] = (Q[-1]['opts_en'], st('12')[1], 'C')

# ---------- MC48 難：等邊三稜鏡射出角 ----------
n, i = 1.60, 50
_, info = prism('zh', n, i)
r1, x, e = info[0][1], info[1][0], info[1][1]
assert near(r1 + x, 60, 1e-6)
Q.append(mc(3,
    r'空氣中一條單色光線以入射角 50° 射到一個等邊玻璃三稜鏡 ABC 的 AB 面，折射後由 AC 面射出，如圖所示。玻璃的折射率為 1.60。光線由 AC 面射出時的折射角 $e$ 是多少？',
    r'A ray of monochromatic light in air strikes face AB of an equilateral glass prism ABC at an angle of incidence of 50°. After refraction it emerges from face AC, as shown. The refractive index of glass is 1.60. What is the angle of refraction $e$ as the ray emerges from face AC?',
    dg(e), ['50.0°', dg(x), dg(r1)], 'A',
    r'AB 面：$\sin r_1=\dfrac{\sin50^\circ}{1.60}$，$r_1=%s$。AC 面上的入射角 $=60^\circ-%s=%s$。AC 面：$\sin e=1.60\sin%s=%s$，$e=%s$。B：以為光線對稱地穿過稜鏡，射出角等於入射角；C：只求出 AC 面上的入射角；D：以為射出角等於 AB 面的折射角。' % (dg(r1), dg(r1), dg(x), dg(x), sf(n * S(x)), dg(e)),
    r'Face AB: $\sin r_1=\dfrac{\sin50^\circ}{1.60}$, $r_1=%s$. Angle of incidence at AC $=60^\circ-%s=%s$. Face AC: $\sin e=1.60\sin%s=%s$, $e=%s$. B: assumes the ray passes symmetrically, so that $e$ equals the angle of incidence; C: gives only the angle of incidence at AC; D: assumes $e$ equals the angle of refraction at AB.' % (dg(r1), dg(r1), dg(x), dg(x), sf(n * S(x)), dg(e)),
    **figs(prism_fig, n, i, le='$e$', hfrac=0.45)))

# ---------- MC49 難：玻璃→液體求 n，再求液體→空氣 ----------
ng, a, b_, c = 1.50, 40, 46, 30
nl = ng * S(a) / S(b_)
ea = AS(nl * S(c))
Q.append(mc(3,
    r'一塊玻璃（折射率 1.50）浸在某液體中。玻璃中的一條光線以入射角 40° 射到玻璃–液體界面，在液體中的折射角為 46°。另一條光線在同一液體中以入射角 30° 射到液面，然後射入空氣。這條光線在空氣中的折射角是多少？',
    r'A glass block (refractive index 1.50) is immersed in a liquid. A ray of light in the glass strikes the glass–liquid boundary at an angle of incidence of 40°, and the angle of refraction in the liquid is 46°. Another ray in the same liquid strikes the liquid surface at an angle of incidence of 30° and passes into air. What is the angle of refraction of this ray in air?',
    dg(ea), [dg(AS(S(c) / nl)), dg(c * nl), dg(AS(ng * S(c)))], 'B',
    r'液體的折射率：$1.50\sin40^\circ=n\sin46^\circ$，$n=%s$。液體→空氣：$\sin r=%s\sin30^\circ=%s$，$r=%s$。A：把 $n$ 放錯位置；C：$30^\circ\times%s$；D：誤用玻璃的折射率。' % (sf(nl), sf(nl), sf(nl * S(c)), dg(ea), sf(nl)),
    r'Index of the liquid: $1.50\sin40^\circ=n\sin46^\circ$, $n=%s$. Liquid to air: $\sin r=%s\sin30^\circ=%s$, $r=%s$. A: puts $n$ on the wrong side; C: $30^\circ\times%s$; D: wrongly uses the index of glass.' % (sf(nl), sf(nl), sf(nl * S(c)), dg(ea), sf(nl))))

# ---------- MC50 難：折射角是入射角的一半 ----------
n = 1.60
h = math.degrees(math.acos(n / 2))
i = 2 * h
assert near(S(i), n * S(i / 2), 1e-9)
Q.append(mc(3,
    r'光由空氣射入折射率為 1.60 的玻璃。若折射角剛好是入射角的一半，入射角是多少？',
    r'Light passes from air into glass of refractive index 1.60. If the angle of refraction is exactly half the angle of incidence, what is the angle of incidence?',
    dg(i), ['60.0°', dg(h), dg(90 - h)], 'A',
    r'設 $r=\dfrac{i}{2}$。$\sin i=1.60\sin\dfrac{i}{2}$，$2\sin\dfrac{i}{2}\cos\dfrac{i}{2}=1.60\sin\dfrac{i}{2}$，$\cos\dfrac{i}{2}=0.80$，$\dfrac{i}{2}=%s$，$i=%s$。B：60° 並不符合（$i=60^\circ$ 時 $r=%s$，不是 30°）；C：這是折射角；D：$90^\circ-%s$。' % (dg(h), dg(i), dg(AS(S(60) / n)), dg(h)),
    r'Let $r=\dfrac{i}{2}$. $\sin i=1.60\sin\dfrac{i}{2}$, $2\sin\dfrac{i}{2}\cos\dfrac{i}{2}=1.60\sin\dfrac{i}{2}$, $\cos\dfrac{i}{2}=0.80$, $\dfrac{i}{2}=%s$, $i=%s$. B: 60° does not work ($i=60^\circ$ gives $r=%s$, not 30°); C: this is the angle of refraction; D: $90^\circ-%s$.' % (dg(h), dg(i), dg(AS(S(60) / n)), dg(h))))

# =====================================================================
# SQ
# =====================================================================

# ---------- SQ1 易：空氣→水 ----------
n, i = 1.33, 50
r = AS(S(i) / n)
Q.append(sq(1,
    r'一條光線由空氣以入射角 50° 射到水面，然後進入水中，如圖所示。水的折射率為 1.33。',
    r'A ray of light in air strikes a water surface at an angle of incidence of 50° and enters the water, as shown. The refractive index of water is 1.33.',
    [P(1, 2, r'光線進入水中時，會偏向還是偏離法線？試加以解釋。',
       r'Does the ray bend towards or away from the normal on entering the water? Explain.',
       r'偏向法線，因為水的折射率比空氣大（光由光疏介質進入光密介質）。',
       r'Towards the normal, because water has a larger refractive index than air (light passes from an optically less dense to a denser medium).', '1'),
     P(2, 3, r'計算水中的折射角 $r$。', r'Calculate the angle of refraction $r$ in water.',
       r'$1\times\sin50^\circ=1.33\sin r$（1M）；$\sin r=%s$，$r=%s$（1A）' % (sf(S(i) / n), dg(r)),
       r'$1\times\sin50^\circ=1.33\sin r$ (1M); $\sin r=%s$, $r=%s$ (1A)' % (sf(S(i) / n), dg(r)), '1M+1A')],
    **figs(bnd, 'air', 'water', i, r, l1=True, l2='$r$')))

# ---------- SQ2 易：玻璃→空氣 ----------
n, a = 1.52, 28
e = AS(n * S(a))
Q.append(sq(1,
    r'玻璃中的一條光線以入射角 28° 射到玻璃–空氣界面，然後射入空氣，如圖所示。玻璃的折射率為 1.52。',
    r'A ray of light in glass strikes a glass–air boundary at an angle of incidence of 28° and passes into air, as shown. The refractive index of glass is 1.52.',
    [P(2, 3, r'計算光線在空氣中的折射角 $\theta$。', r'Calculate the angle of refraction $\theta$ in air.',
       r'$1.52\sin28^\circ=1\times\sin\theta$（1M）；$\sin\theta=%s$，$\theta=%s$（1A）' % (sf(n * S(a)), dg(e)),
       r'$1.52\sin28^\circ=1\times\sin\theta$ (1M); $\sin\theta=%s$, $\theta=%s$ (1A)' % (sf(n * S(a)), dg(e)), '1M+1A'),
     P(1, 2, r'若玻璃中的入射角稍為增大，$\theta$ 會怎樣改變？', r'If the angle of incidence in the glass increases slightly, how does $\theta$ change?',
       r'$\theta$ 增大（$\sin\theta=1.52\sin i$，$i$ 增大則 $\sin\theta$ 增大）。',
       r'$\theta$ increases ($\sin\theta=1.52\sin i$; as $i$ increases, $\sin\theta$ increases).', '1')],
    **figs(bnd, 'air', 'glass', a, e, up=True, l1=True, l2=r'$\theta$', fill='bot')))

# ---------- SQ3 易：空氣→海水 ----------
n, i = 1.34, 65
r = AS(S(i) / n)
Q.append(sq(1,
    r'黃昏時，陽光以入射角 65° 射到平靜的海面，然後進入海水。海水的折射率為 1.34。',
    r'In the evening, sunlight strikes a calm sea surface at an angle of incidence of 65° and enters the sea water. The refractive index of sea water is 1.34.',
    [P(2, 3, r'計算海水中光線的折射角。', r'Calculate the angle of refraction of the light in the sea water.',
       r'$\sin65^\circ=1.34\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin65^\circ=1.34\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(1, 2, r'光線進入海水時偏離原來方向多少度？', r'Through what angle is the light deviated from its original direction on entering the sea water?',
       r'偏向角 $=65^\circ-%s=%s$' % (dg(r), dg(i - r)),
       r'Deviation $=65^\circ-%s=%s$' % (dg(r), dg(i - r)), '1A')]))

# ---------- SQ4 易：角由表面量起 ----------
sa, sb = 40, 58
i, r = 90 - sa, 90 - sb
n = S(i) / S(r)
Q.append(sq(1,
    r'一條光線由空氣射入一塊透明樹脂。圖中所示的角度都是光線與樹脂\textbf{表面}的夾角。',
    r'A ray of light passes from air into a block of transparent resin. The angles shown are the angles between the rays and the \textbf{surface} of the resin.',
    [P(1, 2, r'寫出入射角及折射角。', r'Write down the angle of incidence and the angle of refraction.',
       r'入射角 $=90^\circ-40^\circ=50^\circ$；折射角 $=90^\circ-58^\circ=32^\circ$（兩者皆對才給分）',
       r'Angle of incidence $=90^\circ-40^\circ=50^\circ$; angle of refraction $=90^\circ-58^\circ=32^\circ$ (both needed)', '1A'),
     P(2, 3, r'計算樹脂的折射率。', r'Calculate the refractive index of the resin.',
       r'$n=\dfrac{\sin50^\circ}{\sin32^\circ}$（1M）$=%s$（1A）' % sf(n),
       r'$n=\dfrac{\sin50^\circ}{\sin32^\circ}$ (1M) $=%s$ (1A)' % sf(n), '1M+1A')],
    **figs(bnd, 'air', 'resin', i, r, l1=True, l2=True, surf1=True, surf2=True)))

# ---------- SQ5 易：半圓形膠玻璃 ----------
n, a = 1.49, 25
e = AS(n * S(a))
Q.append(sq(1,
    r'一條光線沿半徑射向一塊半圓形膠玻璃塊的圓心 O，然後由平面射入空氣，如圖所示。光線在膠玻璃中與法線成 25°。膠玻璃的折射率為 1.49。',
    r'A ray of light travels along a radius towards the centre O of a semicircular Perspex block and then passes through the flat face into air, as shown. The ray makes 25° with the normal in the Perspex. The refractive index of Perspex is 1.49.',
    [P(1, 2, r'解釋為何光線射入弧面時沒有偏折。', r'Explain why the ray is not bent when it enters the curved surface.',
       r'光線沿半徑射入，與弧面垂直（入射角為 0°），所以不偏折。',
       r'The ray travels along a radius, so it meets the curved surface along the normal (angle of incidence 0°) and is not bent.', '1'),
     P(2, 3, r'計算光線射入空氣後與法線所成的角 $\theta$。', r'Calculate the angle $\theta$ between the ray in air and the normal.',
       r'$1.49\sin25^\circ=\sin\theta$（1M）；$\theta=%s$（1A）' % dg(e),
       r'$1.49\sin25^\circ=\sin\theta$ (1M); $\theta=%s$ (1A)' % dg(e), '1M+1A')],
    **figs(semi, a, e, la=True, lb=r'$\theta$', mat='perspex')))

# ---------- SQ6 易：水→冰 ----------
n1, n2, a = 1.33, 1.31, 40
r = ref(n1, a, n2)
Q.append(sq(1,
    r'一塊冰浮在水中。水中的一條光線以入射角 40° 射到水–冰界面，然後進入冰。水和冰的折射率分別為 1.33 和 1.31。',
    r'A block of ice floats in water. A ray of light in the water strikes the water–ice boundary at an angle of incidence of 40° and enters the ice. The refractive indices of water and ice are 1.33 and 1.31 respectively.',
    [P(2, 3, r'計算冰中的折射角。', r'Calculate the angle of refraction in the ice.',
       r'$1.33\sin40^\circ=1.31\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$1.33\sin40^\circ=1.31\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(1, 2, r'一名學生說：「光線進入冰時差不多沒有偏折。」根據 (a) 的結果解釋這句話。',
       r'A student says, ‘The ray hardly bends on entering the ice.’ Explain this statement using the result of (a).',
       r'折射角 %s 與入射角 40° 十分接近，因為水和冰的折射率差不多。' % dg(r),
       r'The angle of refraction %s is very close to 40°, because the refractive indices of water and ice are almost the same.' % dg(r), '1')]))

# ---------- SQ7 易：三種物料 ----------
mats = [('水', 'water', 1.33), ('玻璃', 'glass', 1.50), ('鑽石', 'diamond', 2.42)]
rs = [AS(S(40) / m[2]) for m in mats]
Q.append(sq(1,
    r'光由空氣以入射角 40° 分別射入下表中的三種物料。',
    r'Light passes from air at an angle of incidence of 40° into each of the three materials in the table below.',
    [P(2, 4, r'計算光在每種物料中的折射角。', r'Calculate the angle of refraction in each material.',
       r'$\sin r=\dfrac{\sin40^\circ}{n}$（1M）；水 %s、玻璃 %s、鑽石 %s（1A，三個皆對）' % tuple(dg(x) for x in rs),
       r'$\sin r=\dfrac{\sin40^\circ}{n}$ (1M); water %s, glass %s, diamond %s (1A, all three)' % tuple(dg(x) for x in rs), '1M+1A'),
     P(1, 2, r'光線進入哪種物料時偏折得最多？試加以解釋。', r'In which material is the light bent the most? Explain.',
       r'鑽石。它的折射率最大，折射角最小，與原來方向相差最多。',
       r'Diamond. It has the largest refractive index, so the angle of refraction is the smallest and the ray deviates the most.', '1')],
    fig_zh=table('zh', ['物料', '水', '玻璃', '鑽石'], [['折射率', '1.33', '1.50', '2.42']]),
    fig_en=table('en', ['material', 'water', 'glass', 'diamond'], [['refractive index', '1.33', '1.50', '2.42']])))

# ---------- SQ8 易：由一組數據求 n，再預測 ----------
i1, r1, i2 = 55, 37, 30
n = S(i1) / S(r1)
r2 = AS(S(i2) / n)
Q.append(sq(1,
    r'一條光線由空氣以入射角 55° 射入某液體，折射角為 37°。',
    r'A ray of light passes from air into a liquid at an angle of incidence of 55°. The angle of refraction is 37°.',
    [P(2, 3, r'計算液體的折射率。', r'Calculate the refractive index of the liquid.',
       r'$n=\dfrac{\sin55^\circ}{\sin37^\circ}$（1M）$=%s$（1A）' % sf(n),
       r'$n=\dfrac{\sin55^\circ}{\sin37^\circ}$ (1M) $=%s$ (1A)' % sf(n), '1M+1A'),
     P(2, 3, r'若入射角改為 30°，折射角是多少？', r'If the angle of incidence is changed to 30°, what is the angle of refraction?',
       r'$\sin r=\dfrac{\sin30^\circ}{%s}$（1M）；$r=%s$（1A）' % (sf(n), dg(r2)),
       r'$\sin r=\dfrac{\sin30^\circ}{%s}$ (1M); $r=%s$ (1A)' % (sf(n), dg(r2)), '1M+1A')]))

# ---------- SQ9 易：部分反射 ----------
n, i = 1.50, 35
r = AS(S(i) / n)
Q.append(sq(1,
    r'空氣中一條光線以入射角 35° 射到一塊玻璃（折射率 1.50）的表面，部分光被反射，部分光折射進入玻璃，如圖所示。',
    r'A ray of light in air strikes the surface of a glass block (refractive index 1.50) at an angle of incidence of 35°. Part of the light is reflected and part is refracted into the glass, as shown.',
    [P(1, 1, r'寫出反射角。', r'Write down the angle of reflection.', r'35°', r'35°', '1A'),
     P(2, 3, r'計算折射角。', r'Calculate the angle of refraction.',
       r'$\sin35^\circ=1.50\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin35^\circ=1.50\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(1, 2, r'求反射光線與折射光線之間的夾角。', r'Find the angle between the reflected ray and the refracted ray.',
       r'$180^\circ-35^\circ-%s=%s$' % (dg(r), dg(180 - i - r)),
       r'$180^\circ-35^\circ-%s=%s$' % (dg(r), dg(180 - i - r)), '1A')],
    **figs(bnd, 'air', 'glass', i, r, l1=True, refl=True)))

# ---------- SQ10 中：空氣→油→水 ----------
no, nw, i = 1.47, 1.33, 60
ro = AS(S(i) / no)
rw = AS(S(i) / nw)
Q.append(sq(2,
    r'一層油浮在水面上。空氣中一條光線以入射角 60° 射到油面，穿過油層後進入水中，如圖所示。油和水的折射率分別為 1.47 和 1.33。',
    r'A layer of oil floats on water. A ray of light in air strikes the oil surface at an angle of incidence of 60°, passes through the oil and enters the water, as shown. The refractive indices of oil and water are 1.47 and 1.33 respectively.',
    [P(2, 3, r'計算光線在油中與法線所成的角 $\alpha$。', r'Calculate the angle $\alpha$ between the ray in the oil and the normal.',
       r'$\sin60^\circ=1.47\sin\alpha$（1M）；$\alpha=%s$（1A）' % dg(ro),
       r'$\sin60^\circ=1.47\sin\alpha$ (1M); $\alpha=%s$ (1A)' % dg(ro), '1M+1A'),
     P(2, 3, r'計算光線在水中與法線所成的角 $\beta$。', r'Calculate the angle $\beta$ between the ray in the water and the normal.',
       r'$1.47\sin%s=1.33\sin\beta$（1M）；$\beta=%s$（1A）' % (dg(ro), dg(rw)),
       r'$1.47\sin%s=1.33\sin\beta$ (1M); $\beta=%s$ (1A)' % (dg(ro), dg(rw)), '1M+1A'),
     P(1, 2, r'若把油層移走，光線以同一入射角直接射入水中，水中光線與法線所成的角會怎樣？試加以解釋。',
       r'If the oil layer is removed and the ray enters the water directly at the same angle of incidence, what is the angle between the ray in the water and the normal? Explain.',
       r'不變（仍是 %s），因為界面平行，$1\times\sin60^\circ=1.33\sin\beta$，與油的折射率無關。' % dg(rw),
       r'Unchanged (still %s), because the boundaries are parallel and $1\times\sin60^\circ=1.33\sin\beta$, independent of the oil.' % dg(rw), '1')],
    **figs(layers, ['air', 'oil', 'water'], [i, ro, rw], labs=[i, r'$\alpha$', r'$\beta$'], fills=[0, 25, 12], th=1.4)))

# ---------- SQ11 中：長方玻璃塊 ----------
n, i = 1.52, 55
r = AS(S(i) / n)
Q.append(sq(2,
    r'空氣中一條光線以入射角 55° 射到一塊長方玻璃塊的頂面，穿過玻璃塊後由底面射出，如圖所示。玻璃的折射率為 1.52。',
    r'A ray of light in air strikes the top face of a rectangular glass block at an angle of incidence of 55°. It passes through the block and emerges from the bottom face, as shown. The refractive index of glass is 1.52.',
    [P(2, 3, r'計算光線在頂面的折射角 $r$。', r'Calculate the angle of refraction $r$ at the top face.',
       r'$\sin55^\circ=1.52\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin55^\circ=1.52\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(2, 3, r'求光線由底面射出時的折射角 $e$，並寫出計算。', r'Find the angle of refraction $e$ as the ray emerges from the bottom face. Show your working.',
       r'底面的入射角 $=r=%s$（兩面平行）（1）；$1.52\sin%s=\sin e$，$e=55^\circ$（1A）' % (dg(r), dg(r)),
       r'Angle of incidence at the bottom $=r=%s$ (faces parallel) (1); $1.52\sin%s=\sin e$, $e=55^\circ$ (1A)' % (dg(r), dg(r)), '1+1A'),
     P(1, 2, r'射出光線與入射光線有甚麼關係？', r'How is the emergent ray related to the incident ray?',
       r'兩者互相平行（但有側向位移）。', r'They are parallel (but laterally displaced).', '1')],
    **figs(block, n, i, li=True, lr='$r$', le='$e$')))

# ---------- SQ12 中：等邊三稜鏡 ----------
n, i = 1.52, 35
_, info = prism('zh', n, i)
r1, x, e = info[0][1], info[1][0], info[1][1]
Q.append(sq(2,
    r'空氣中一條單色光線以入射角 35° 射到一個等邊玻璃三稜鏡 ABC 的 AB 面，折射後由 AC 面射出，如圖所示。玻璃的折射率為 1.52。',
    r'A ray of monochromatic light in air strikes face AB of an equilateral glass prism ABC at an angle of incidence of 35°. After refraction it emerges from face AC, as shown. The refractive index of glass is 1.52.',
    [P(2, 3, r'計算 AB 面上的折射角 $r_1$。', r'Calculate the angle of refraction $r_1$ at face AB.',
       r'$\sin35^\circ=1.52\sin r_1$（1M）；$r_1=%s$（1A）' % dg(r1),
       r'$\sin35^\circ=1.52\sin r_1$ (1M); $r_1=%s$ (1A)' % dg(r1), '1M+1A'),
     P(1, 2, r'已知 AC 面上的入射角 $x=60^\circ-r_1$。求 $x$。', r'Given that the angle of incidence $x$ at face AC is $60^\circ-r_1$, find $x$.',
       r'$x=60^\circ-%s=%s$' % (dg(r1), dg(x)), r'$x=60^\circ-%s=%s$' % (dg(r1), dg(x)), '1A'),
     P(2, 3, r'計算光線由 AC 面射出時的折射角 $e$。', r'Calculate the angle of refraction $e$ as the ray emerges from face AC.',
       r'$1.52\sin%s=\sin e$（1M）；$e=%s$（1A）' % (dg(x), dg(e)),
       r'$1.52\sin%s=\sin e$ (1M); $e=%s$ (1A)' % (dg(x), dg(e)), '1M+1A')],
    **figs(prism_fig, n, i, lr1='$r_1$', lx='$x$', le='$e$')))

# ---------- SQ13 中：玻璃底船 ----------
ng, ns, i = 1.50, 1.34, 40
rg = AS(S(i) / ng)
rs_ = AS(S(i) / ns)
Q.append(sq(2,
    r'一艘玻璃底船的船底是一塊兩面平行的水平玻璃板，下面是海水。船內的射燈向下照射，空氣中一條光線以入射角 40° 射到玻璃板，穿過玻璃板後進入海水，如圖所示。玻璃和海水的折射率分別為 1.50 和 1.34。',
    r'The bottom of a glass-bottomed boat is a horizontal parallel-sided glass plate with sea water below it. A spotlight inside the boat shines downwards. A ray of light in air strikes the glass plate at an angle of incidence of 40°, passes through the plate and enters the sea water, as shown. The refractive indices of glass and sea water are 1.50 and 1.34 respectively.',
    [P(2, 3, r'計算光線在玻璃中與法線所成的角 $\alpha$。', r'Calculate the angle $\alpha$ between the ray in the glass and the normal.',
       r'$\sin40^\circ=1.50\sin\alpha$（1M）；$\alpha=%s$（1A）' % dg(rg),
       r'$\sin40^\circ=1.50\sin\alpha$ (1M); $\alpha=%s$ (1A)' % dg(rg), '1M+1A'),
     P(2, 3, r'計算光線在海水中與法線所成的角 $\beta$。', r'Calculate the angle $\beta$ between the ray in the sea water and the normal.',
       r'$1.50\sin%s=1.34\sin\beta$（1M）；$\beta=%s$（1A）' % (dg(rg), dg(rs_)),
       r'$1.50\sin%s=1.34\sin\beta$ (1M); $\beta=%s$ (1A)' % (dg(rg), dg(rs_)), '1M+1A'),
     P(1, 2, r'解釋為何 $\beta$ 的數值與玻璃的折射率無關。', r'Explain why the value of $\beta$ does not depend on the refractive index of the glass.',
       r'界面互相平行，$n\sin\theta$ 在各層相同，$\sin40^\circ=1.34\sin\beta$，玻璃的折射率在計算中消去。',
       r'The boundaries are parallel, so $n\sin\theta$ is the same in every layer: $\sin40^\circ=1.34\sin\beta$. The index of glass cancels out.', '1')],
    **figs(layers, ['air', 'glass', 'sea'], [i, rg, rs_], labs=[i, r'$\alpha$', r'$\beta$'], fills=[0, 30, 12], th=1.4)))

# ---------- SQ14 中：X 的折射率，再到水 ----------
i, r, a = 50, 31, 40
nx = S(i) / S(r)
rw = ref(float(sf(nx)), a, 1.33)
Q.append(sq(2,
    r'光由空氣以入射角 50° 射入一塊透明物料 X，折射角為 31°。水的折射率為 1.33。',
    r'Light passes from air into a transparent material X at an angle of incidence of 50°. The angle of refraction is 31°. The refractive index of water is 1.33.',
    [P(2, 3, r'計算 X 的折射率。', r'Calculate the refractive index of X.',
       r'$n_\text{X}=\dfrac{\sin50^\circ}{\sin31^\circ}$（1M）$=%s$（1A）' % sf(nx),
       r'$n_\text{X}=\dfrac{\sin50^\circ}{\sin31^\circ}$ (1M) $=%s$ (1A)' % sf(nx), '1M+1A'),
     P(1, 2, r'把 X 浸在水中。X 內的一條光線以入射角 40° 射到 X–水界面。光線射入水中時會偏向還是偏離法線？試加以解釋。',
       r'X is immersed in water. A ray of light in X strikes the X–water boundary at an angle of incidence of 40°. Does the ray bend towards or away from the normal as it enters the water? Explain.',
       r'偏離法線，因為 X 的折射率（%s）比水的大。' % sf(nx),
       r'Away from the normal, because X has a larger refractive index (%s) than water.' % sf(nx), '1'),
     P(2, 3, r'計算光線在水中的折射角。', r'Calculate the angle of refraction in the water.',
       r'$%s\sin40^\circ=1.33\sin\theta$（1M）；$\theta=%s$（1A）（接受 46.0°–46.1°）' % (sf(nx), dg(rw)),
       r'$%s\sin40^\circ=1.33\sin\theta$ (1M); $\theta=%s$ (1A) (accept 46.0°–46.1°)' % (sf(nx), dg(rw)), '1M+1A')]))

# ---------- SQ15 中：玻璃塊內的水平距離 ----------
n, i, T = 1.50, 40, 3.0
r = AS(S(i) / n)
X = T * math.tan(math.radians(r))
Lp = T / math.cos(math.radians(r))
Q.append(sq(2,
    r'空氣中一條光線以入射角 40° 射到一塊厚 3.0 cm 的長方玻璃塊頂面上的 P 點，然後射到底面上的 Q 點，如圖所示。玻璃的折射率為 1.50。',
    r'A ray of light in air strikes point P on the top face of a rectangular glass block 3.0 cm thick at an angle of incidence of 40°, and then reaches point Q on the bottom face, as shown. The refractive index of glass is 1.50.',
    [P(2, 3, r'計算折射角 $r$。', r'Calculate the angle of refraction $r$.',
       r'$\sin40^\circ=1.50\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin40^\circ=1.50\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(2, 3, r'Q 點與 P 點正下方的點相距多遠？', r'How far is Q from the point directly below P?',
       r'距離 $=3.0\tan%s$（1M）$=%s$ cm（1A）' % (dg(r), sf(X)),
       r'Distance $=3.0\tan%s$ (1M) $=%s$ cm (1A)' % (dg(r), sf(X)), '1M+1A'),
     P(1, 2, r'求光線在玻璃塊內所走的路程 PQ。', r'Find the distance PQ travelled by the ray inside the block.',
       r'$\mathrm{PQ}=\dfrac{3.0}{\cos%s}=%s$ cm' % (dg(r), sf(Lp)),
       r'$\mathrm{PQ}=\dfrac{3.0}{\cos%s}=%s$ cm' % (dg(r), sf(Lp)), '1A')],
    **figs(block, n, i, T=2.0, li=True, lr='$r$', dimT='3.0 cm', ext=0.9, PQ=True)))

# ---------- SQ16 中：泳池燈，水平距離 ----------
n, e, D = 1.33, 58, 2.0
a = AS(S(e) / n)
X = D * math.tan(math.radians(a))
Q.append(sq(2,
    r'一盞燈裝在泳池水面下 2.0 m 深的池壁上。燈發出的一條光線射到水面上的 P 點後射入空氣，在空氣中與法線成 58°，如圖所示。水的折射率為 1.33。',
    r'A lamp is fixed on the wall of a swimming pool 2.0 m below the water surface. A ray from the lamp reaches point P on the water surface and passes into air, making 58° with the normal in air, as shown. The refractive index of water is 1.33.',
    [P(2, 3, r'計算光線在水中與法線所成的角 $\alpha$。', r'Calculate the angle $\alpha$ between the ray in water and the normal.',
       r'$1.33\sin\alpha=\sin58^\circ$（1M）；$\alpha=%s$（1A）' % dg(a),
       r'$1.33\sin\alpha=\sin58^\circ$ (1M); $\alpha=%s$ (1A)' % dg(a), '1M+1A'),
     P(2, 3, r'P 點與燈正上方水面上的點相距多遠？', r'How far is P from the point on the water surface directly above the lamp?',
       r'距離 $=2.0\tan%s$（1M）$=%s$ m（1A）（接受 1.65–1.66 m）' % (dg(a), sf(X)),
       r'Distance $=2.0\tan%s$ (1M) $=%s$ m (1A) (accept 1.65–1.66 m)' % (dg(a), sf(X)), '1M+1A')],
    **figs(bnd, 'air', 'water', a, e, up=True, l1=r'$\alpha$', l2=True, fill='bot')))

# ---------- SQ17 中：水點 ----------
n, i = 1.33, 50
r = AS(S(i) / n)
Q.append(sq(2,
    r'空氣中一條光線以入射角 50° 射到一顆球形水點上的 A 點，折射後射到水點另一邊的 B 點，如圖所示。O 為水點的圓心。水的折射率為 1.33。',
    r'A ray of light in air strikes a spherical water drop at point A at an angle of incidence of 50°. After refraction it reaches point B on the other side of the drop, as shown. O is the centre of the drop. The refractive index of water is 1.33.',
    [P(2, 3, r'計算 A 點的折射角 $r$。', r'Calculate the angle of refraction $r$ at A.',
       r'$\sin50^\circ=1.33\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin50^\circ=1.33\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(2, 3, r'光線在 B 點的入射角是多少？試加以解釋。', r'What is the angle of incidence of the ray at B? Explain.',
       r'OA 和 OB 都是半徑（即兩點的法線），三角形 OAB 是等腰三角形（1），所以 B 點的入射角 $=r=%s$（1A）' % dg(r),
       r'OA and OB are both radii (the normals at A and B), so triangle OAB is isosceles (1). The angle of incidence at B $=r=%s$ (1A)' % dg(r), '1+1A'),
     P(1, 2, r'光線若在 B 點射出水點，求射出時的折射角。', r'If the ray emerges from the drop at B, find the angle of refraction.',
       r'$1.33\sin%s=\sin e$，$e=50^\circ$' % dg(r), r'$1.33\sin%s=\sin e$, $e=50^\circ$' % dg(r), '1A')],
    **figs(drop, n, i, la=True, lb='$r$')))

# ---------- SQ18 中：半圓形玻璃塊實驗 ----------
a, b_ = 30, 48
n = S(b_) / S(a)
Q.append(sq(2,
    r'一名學生用光線箱、半圓形玻璃塊及量角器量度玻璃的折射率。她把玻璃塊的平面圓心 O 對準量角器的中心，令一條光線沿半徑射向 O，再量度光線射入空氣後的方向，如圖所示。',
    r'A student uses a ray box, a semicircular glass block and a protractor to measure the refractive index of glass. She places the centre O of the flat face of the block at the centre of the protractor, directs a ray along a radius towards O, and measures the direction of the ray after it passes into air, as shown.',
    [P(3, 5, r'描述她怎樣量度玻璃中及空氣中光線與法線所成的角。', r'Describe how she measures the angles between the rays and the normal in the glass and in air.',
       r'在紙上畫出平面的法線（通過 O）（1）；令光線沿半徑射向 O，在光線上（玻璃外的弧面一方及空氣一方）各標兩點（或直接在量角器上讀數）（1）；移走玻璃塊，連線，用量角器量度兩條光線與法線所成的角（1）',
       r'Draw the normal to the flat face through O on the paper (1); direct the ray along a radius to O and mark two points on the incident ray and two on the emergent ray (or read the protractor directly) (1); remove the block, join the points, and measure the angles between each ray and the normal with the protractor (1)', '1+1+1'),
     P(2, 3, r'她量得玻璃中的角為 30°，空氣中的角為 48°。計算玻璃的折射率。', r'She finds that the angle in the glass is 30° and the angle in air is 48°. Calculate the refractive index of the glass.',
       r'$n\sin30^\circ=\sin48^\circ$（1M）；$n=%s$（1A）' % sf(n),
       r'$n\sin30^\circ=\sin48^\circ$ (1M); $n=%s$ (1A)' % sf(n), '1M+1A')],
    **figs(semi, a, b_, la=True, lb=True)))

# ---------- SQ19 中：數據表 ----------
data = [(20, 15.0), (40, 29.0), (60, 40.5)]
ns = [S(x) / S(y) for x, y in data]
nm = sum(float(sf(v)) for v in ns) / 3
r75 = AS(S(75) / float(sf(nm)))
Q.append(sq(2,
    r'一名學生把一條光線由空氣射入一缸液體，記錄了三組入射角 $i$ 及折射角 $r$，如下表所示。',
    r'A student directs a ray of light from air into a tank of liquid and records three pairs of the angle of incidence $i$ and the angle of refraction $r$, as shown in the table.',
    [P(2, 3, r'為每組數據計算 $\dfrac{\sin i}{\sin r}$。', r'Calculate $\dfrac{\sin i}{\sin r}$ for each set of data.',
       r'%s、%s、%s（三個皆對 2A；兩個對 1A）' % tuple(sf(v) for v in ns), r'%s, %s, %s (all three correct 2A; two correct 1A)' % tuple(sf(v) for v in ns), '2A'),
     P(1, 2, r'求液體折射率的平均值。', r'Find the mean value of the refractive index of the liquid.',
       r'$\dfrac{%s+%s+%s}{3}=%s$' % (tuple(sf(v) for v in ns) + (sf(nm),)), r'$\dfrac{%s+%s+%s}{3}=%s$' % (tuple(sf(v) for v in ns) + (sf(nm),)), '1A'),
     P(2, 3, r'用 (b) 的結果預測入射角為 75° 時的折射角。', r'Use the result of (b) to predict the angle of refraction when the angle of incidence is 75°.',
       r'$\sin r=\dfrac{\sin75^\circ}{%s}$（1M）；$r=%s$（1A）' % (sf(nm), dg(r75)),
       r'$\sin r=\dfrac{\sin75^\circ}{%s}$ (1M); $r=%s$ (1A)' % (sf(nm), dg(r75)), '1M+1A')],
    fig_zh=table('zh', [r'$i$', '20°', '40°', '60°'], [[r'$r$', '15.0°', '29.0°', '40.5°']]),
    fig_en=table('en', [r'$i$', '20°', '40°', '60°'], [[r'$r$', '15.0°', '29.0°', '40.5°']])))

# ---------- SQ20 中：X、Y 兩介質 ----------
i, rx, ry, a = 45, 26, 31, 30
nx, ny = S(i) / S(rx), S(i) / S(ry)
t = AS(float(sf(nx)) * S(a) / float(sf(ny)))
Q.append(sq(2,
    r'兩條光線由空氣以相同的入射角 45° 分別射入介質 X 和介質 Y，折射角分別為 26° 和 31°。',
    r'Two rays of light pass from air at the same angle of incidence of 45° into medium X and medium Y. The angles of refraction are 26° and 31° respectively.',
    [P(2, 3, r'計算 X 和 Y 的折射率。', r'Calculate the refractive indices of X and Y.',
       r'$n_\text{X}=\dfrac{\sin45^\circ}{\sin26^\circ}=%s$（1A）；$n_\text{Y}=\dfrac{\sin45^\circ}{\sin31^\circ}=%s$（1A）' % (sf(nx), sf(ny)),
       r'$n_\text{X}=\dfrac{\sin45^\circ}{\sin26^\circ}=%s$ (1A); $n_\text{Y}=\dfrac{\sin45^\circ}{\sin31^\circ}=%s$ (1A)' % (sf(nx), sf(ny)), '1A+1A'),
     P(2, 3, r'把 X 和 Y 緊貼在一起。X 中的一條光線以入射角 30° 射到 X–Y 界面。計算 Y 中的折射角。', r'X and Y are placed in contact. A ray in X strikes the X–Y boundary at an angle of incidence of 30°. Calculate the angle of refraction in Y.',
       r'$%s\sin30^\circ=%s\sin\theta$（1M）；$\theta=%s$（1A）' % (sf(nx), sf(ny), dg(t)),
       r'$%s\sin30^\circ=%s\sin\theta$ (1M); $\theta=%s$ (1A)' % (sf(nx), sf(ny), dg(t)), '1M+1A'),
     P(1, 2, r'光線進入 Y 時偏向還是偏離法線？試加以解釋。', r'Does the ray bend towards or away from the normal on entering Y? Explain.',
       r'偏離法線，因為 $n_\text{X}>n_\text{Y}$（光由光密介質進入光疏介質）。', r'Away from the normal, because $n_\text{X}>n_\text{Y}$ (light passes from a denser to a less dense medium).', '1')]))
assert abs(AS(nx * S(a) / ny) - t) < 0.1

# ---------- SQ21 中：光纖端面 ----------
n, i = 1.48, 20
r = AS(S(i) / n)
Q.append(sq(2,
    r'圖中顯示一條直光纖的一端。空氣中一條光線以入射角 20° 射到纖芯端面的中心，折射後射到纖芯–包層界面。纖芯的折射率為 1.48。',
    r'The figure shows one end of a straight optical fibre. A ray of light in air strikes the centre of the end face of the core at an angle of incidence of 20°. After refraction it reaches the core–cladding boundary. The refractive index of the core is 1.48.',
    [P(2, 3, r'計算光線在端面的折射角 $r$。', r'Calculate the angle of refraction $r$ at the end face.',
       r'$\sin20^\circ=1.48\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin20^\circ=1.48\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(1, 2, r'求光線在纖芯–包層界面上的入射角 $\theta$。', r'Find the angle of incidence $\theta$ at the core–cladding boundary.',
       r'$\theta=90^\circ-%s=%s$' % (dg(r), dg(90 - r)), r'$\theta=90^\circ-%s=%s$' % (dg(r), dg(90 - r)), '1A'),
     P(1, 2, r'若端面的入射角增大，$\theta$ 會怎樣改變？', r'If the angle of incidence at the end face increases, how does $\theta$ change?',
       r'$r$ 增大，所以 $\theta$ 減小。', r'$r$ increases, so $\theta$ decreases.', '1')],
    **figs(fibre, i, r, li=True, lr='$r$', lt=r'$\theta$')))

# ---------- SQ22 中：由空氣及由水射入玻璃 ----------
ng, nw, i = 1.50, 1.33, 50
ra = AS(S(i) / ng)
rw = ref(nw, i, ng)
Q.append(sq(2,
    r'兩條光線都以入射角 50° 射到同一種玻璃（折射率 1.50）的表面：光線 P 由空氣射入玻璃，光線 Q 由水（折射率 1.33）射入玻璃。',
    r'Two rays of light strike the surface of the same type of glass (refractive index 1.50) at an angle of incidence of 50°: ray P passes from air into the glass, and ray Q passes from water (refractive index 1.33) into the glass.',
    [P(2, 3, r'計算光線 P 在玻璃中的折射角。', r'Calculate the angle of refraction of ray P in the glass.',
       r'$\sin50^\circ=1.50\sin r_\text{P}$（1M）；$r_\text{P}=%s$（1A）' % dg(ra),
       r'$\sin50^\circ=1.50\sin r_\text{P}$ (1M); $r_\text{P}=%s$ (1A)' % dg(ra), '1M+1A'),
     P(2, 3, r'計算光線 Q 在玻璃中的折射角。', r'Calculate the angle of refraction of ray Q in the glass.',
       r'$1.33\sin50^\circ=1.50\sin r_\text{Q}$（1M）；$r_\text{Q}=%s$（1A）' % dg(rw),
       r'$1.33\sin50^\circ=1.50\sin r_\text{Q}$ (1M); $r_\text{Q}=%s$ (1A)' % dg(rw), '1M+1A'),
     P(1, 2, r'哪一條光線進入玻璃時偏折得較少？試加以解釋。', r'Which ray is bent less on entering the glass? Explain.',
       r'光線 Q。水與玻璃的折射率相差較少（偏向角 %s，P 為 %s）。' % (dg(i - rw), dg(i - ra)),
       r'Ray Q. The refractive indices of water and glass differ less (deviation %s, compared with %s for P).' % (dg(i - rw), dg(i - ra)), '1')]))

# ---------- SQ23 中：激光射入水缸 ----------
n, sa, D = 1.33, 30, 25
i = 90 - sa
r = AS(S(i) / n)
X = D * math.tan(math.radians(r))
Q.append(sq(2,
    r'一支激光筆的光束由空氣射到一個水缸的水面上的 P 點，光束與水面成 30°。水深 25 cm，光束在缸底形成一個光點 S，如圖所示（不按比例）。水的折射率為 1.33。',
    r'A laser beam in air strikes point P on the water surface of a tank, making 30° with the water surface. The water is 25 cm deep, and the beam forms a spot S on the bottom of the tank, as shown (not to scale). The refractive index of water is 1.33.',
    [P(2, 3, r'計算水中的折射角。', r'Calculate the angle of refraction in the water.',
       r'入射角 $=90^\circ-30^\circ=60^\circ$；$\sin60^\circ=1.33\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'Angle of incidence $=90^\circ-30^\circ=60^\circ$; $\sin60^\circ=1.33\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(2, 3, r'S 與 P 點正下方缸底的點相距多遠？', r'How far is S from the point on the bottom directly below P?',
       r'距離 $=25\tan%s$（1M）$=%s$ cm（1A）' % (dg(r), sf(X)),
       r'Distance $=25\tan%s$ (1M) $=%s$ cm (1A)' % (dg(r), sf(X)), '1M+1A'),
     P(2, 3, r'若把水換成同樣深度、折射率較大的鹽水，光束射入的方向不變，S 會移近還是移離 P 點正下方的點？試加以解釋。',
       r'If the water is replaced by the same depth of salt solution with a larger refractive index, and the incident beam is unchanged, does S move towards or away from the point directly below P? Explain.',
       r'折射率較大，$\sin r=\dfrac{\sin60^\circ}{n}$ 較小，折射角較小（1）；所以 S 移近 P 點正下方的點（1）',
       r'With a larger index, $\sin r=\dfrac{\sin60^\circ}{n}$ is smaller, so the angle of refraction is smaller (1); S moves towards the point directly below P (1)', '1+1')],
    **figs(block, n, i, T=1.9, Wd=4.6, x0=-0.6, li=True, li_surf=True, mat='water', exit=False, spot='S', dimT='25 cm', PQ='P')))

# ---------- SQ24 中：冕牌玻璃與燧石玻璃疊在一起 ----------
n1, n2, i = 1.52, 1.65, 50
t1 = AS(S(i) / n1)
t2 = AS(S(i) / n2)
Q.append(sq(2,
    r'一塊冕牌玻璃（折射率 1.52）疊在一塊燧石玻璃（折射率 1.65）上，兩塊都是兩面平行的玻璃板，下面是空氣。空氣中一條光線以入射角 50° 射到冕牌玻璃，依次穿過兩塊玻璃，如圖所示。',
    r'A crown glass plate (refractive index 1.52) lies on a flint glass plate (refractive index 1.65). Both are parallel-sided, with air below. A ray of light in air strikes the crown glass at an angle of incidence of 50° and passes through both plates in turn, as shown.',
    [P(2, 3, r'計算光線在冕牌玻璃中與法線所成的角 $\alpha$。', r'Calculate the angle $\alpha$ between the ray in the crown glass and the normal.',
       r'$\sin50^\circ=1.52\sin\alpha$（1M）；$\alpha=%s$（1A）' % dg(t1),
       r'$\sin50^\circ=1.52\sin\alpha$ (1M); $\alpha=%s$ (1A)' % dg(t1), '1M+1A'),
     P(2, 3, r'計算光線在燧石玻璃中與法線所成的角 $\beta$。', r'Calculate the angle $\beta$ between the ray in the flint glass and the normal.',
       r'$1.52\sin%s=1.65\sin\beta$（1M）；$\beta=%s$（1A）' % (dg(t1), dg(t2)),
       r'$1.52\sin%s=1.65\sin\beta$ (1M); $\beta=%s$ (1A)' % (dg(t1), dg(t2)), '1M+1A'),
     P(1, 2, r'寫出光線由燧石玻璃射入下面空氣時的折射角 $\gamma$。', r'Write down the angle of refraction $\gamma$ as the ray passes from the flint glass into the air below.',
       r'$\gamma=50^\circ$（$1.65\sin\beta=\sin50^\circ$）', r'$\gamma=50^\circ$ ($1.65\sin\beta=\sin50^\circ$)', '1A')],
    **figs(layers, ['air', 'crown', 'flint', 'air'], [i, t1, t2, i], labs=[i, r'$\alpha$', r'$\beta$', r'$\gamma$'], fills=[0, 18, 32, 0], th=1.4, top_len=1.4, bot_len=1.3)))

# ---------- SQ25 難：側向位移 ----------
n, i, T = 1.50, 60, 5.0
r = AS(S(i) / n)
def dgm(x):
    return sf(x, 3) + r'^\circ'
PQl = T / math.cos(math.radians(r))
d = PQl * S(i - r)
Q.append(sq(3,
    r'空氣中一條光線以入射角 $60^\circ$ 射到一塊厚 5.0 cm 的長方玻璃塊頂面上的 P 點，在底面上的 Q 點射出。虛線表示入射光線的延長線，如圖所示。玻璃的折射率為 1.50。',
    r'A ray of light in air strikes point P on the top face of a rectangular glass block 5.0 cm thick at an angle of incidence of $60^\circ$, and emerges at point Q on the bottom face. The dashed line shows the incident ray produced, as shown. The refractive index of glass is 1.50.',
    [P(2, 3, r'計算折射角 $r$。', r'Calculate the angle of refraction $r$.',
       r'$\sin60^\circ=1.50\sin r$（1M）；$r=%s$（1A）' % dgm(r),
       r'$\sin60^\circ=1.50\sin r$ (1M); $r=%s$ (1A)' % dgm(r), '1M+1A'),
     P(1, 2, r'計算光線在玻璃內所走的路程 PQ。', r'Calculate the distance PQ travelled by the ray in the glass.',
       r'$\mathrm{PQ}=\dfrac{5.0}{\cos%s}=%s$ cm' % (dgm(r), sf(PQl)), r'$\mathrm{PQ}=\dfrac{5.0}{\cos%s}=%s$ cm' % (dgm(r), sf(PQl)), '1A'),
     P(3, 4, r'射出光線與入射光線平行。計算兩者之間的垂直距離（側向位移）。', r'The emergent ray is parallel to the incident ray. Calculate the perpendicular distance between them (the lateral displacement).',
       r'PQ 與入射光線延長線的夾角 $=60^\circ-%s=%s$（1）；位移 $=\mathrm{PQ}\sin%s$（1M）$=%s$ cm（1A）' % (dgm(r), dgm(i - r), dgm(i - r), sf(d)),
       r'Angle between PQ and the incident ray produced $=60^\circ-%s=%s$ (1); displacement $=\mathrm{PQ}\sin%s$ (1M) $=%s$ cm (1A)' % (dgm(r), dgm(i - r), dgm(i - r), sf(d)), '1+1M+1A')],
    **figs(block, n, i, T=2.0, li=True, lr='$r$', dimT='5.0 cm', shift=True, PQ=True, ext=1.0)))

# ---------- SQ26 難：三稜鏡對稱穿過 ----------
n = 1.60
i = AS(n * S(30))
dev = 2 * i - 60
_, info = prism('zh', n, i)
assert near(info[0][1], 30, 1e-6) and near(info[1][1], i, 1e-6)
Q.append(sq(3,
    r'空氣中一條單色光線以入射角 $i$ 射到一個等邊玻璃三稜鏡 ABC 的 AB 面。光線在稜鏡內與底邊 BC 平行，然後由 AC 面射出，如圖所示。玻璃的折射率為 1.60。',
    r'A ray of monochromatic light in air strikes face AB of an equilateral glass prism ABC at an angle of incidence $i$. Inside the prism the ray is parallel to the base BC, and it then emerges from face AC, as shown. The refractive index of glass is 1.60.',
    [P(1, 2, r'證明 AB 面上的折射角為 30°。', r'Show that the angle of refraction at face AB is 30°.',
       r'光線與 BC 平行，所以與 AB 面成 60°（等邊三角形的內角），與法線成 $90^\circ-60^\circ=30^\circ$。',
       r'The ray is parallel to BC, so it makes 60° with AB (interior angle of the equilateral triangle) and $90^\circ-60^\circ=30^\circ$ with the normal.', '1'),
     P(2, 3, r'計算 $i$。', r'Calculate $i$.',
       r'$\sin i=1.60\sin30^\circ$（1M）$=0.80$，$i=%s$（1A）' % dg(i),
       r'$\sin i=1.60\sin30^\circ$ (1M) $=0.80$, $i=%s$ (1A)' % dg(i), '1M+1A'),
     P(2, 3, r'光線由 AC 面射出時的折射角也是 $i$。計算光線穿過稜鏡後的總偏向角。', r'The ray also emerges from face AC at an angle of refraction $i$. Calculate the total deviation of the ray after passing through the prism.',
       r'每個面偏轉 $i-30^\circ=%s$（1M）；總偏向角 $=2(i-30^\circ)=%s$（1A）（接受 46.2°–46.3°）' % (dg(i - 30), dg(dev)),
       r'Deviation at each face $=i-30^\circ=%s$ (1M); total deviation $=2(i-30^\circ)=%s$ (1A) (accept 46.2°–46.3°)' % (dg(i - 30), dg(dev)), '1M+1A')],
    **figs(prism_fig, n, i, li='$i$', le='$i$')))

# ---------- SQ27 難：反射光線與折射光線互相垂直（水） ----------
n = 1.33
i = math.degrees(math.atan(n))
r = 90 - i
Q.append(sq(3,
    r'空氣中一條光線射到平靜的水面上，部分光被反射，部分光折射進入水中。調校入射角 $i$，直至反射光線與折射光線剛好互相垂直。水的折射率為 1.33。',
    r'A ray of light in air strikes a calm water surface. Part of the light is reflected and part is refracted into the water. The angle of incidence $i$ is adjusted until the reflected ray and the refracted ray are exactly perpendicular. The refractive index of water is 1.33.',
    [P(2, 3, r'證明此時 $i+r=90^\circ$，其中 $r$ 為折射角。', r'Show that $i+r=90^\circ$ in this case, where $r$ is the angle of refraction.',
       r'反射光線與水面成 $90^\circ-i$，折射光線與水面成 $90^\circ-r$（1）；$(90^\circ-i)+90^\circ+(90^\circ-r)=180^\circ$，所以 $i+r=90^\circ$（1）',
       r'The reflected ray makes $90^\circ-i$ with the surface and the refracted ray makes $90^\circ-r$ (1); $(90^\circ-i)+90^\circ+(90^\circ-r)=180^\circ$, so $i+r=90^\circ$ (1)', '1+1'),
     P(2, 3, r'由此求 $i$。', r'Hence find $i$.',
       r'$\sin i=1.33\sin(90^\circ-i)=1.33\cos i$，$\tan i=1.33$（1M）；$i=%s$（1A）' % dg(i),
       r'$\sin i=1.33\sin(90^\circ-i)=1.33\cos i$, $\tan i=1.33$ (1M); $i=%s$ (1A)' % dg(i), '1M+1A'),
     P(1, 2, r'求折射角 $r$。', r'Find the angle of refraction $r$.',
       r'$r=90^\circ-%s=%s$' % (dg(i), dg(r)), r'$r=90^\circ-%s=%s$' % (dg(i), dg(r)), '1A')]))

# ---------- SQ28 難：液體加玻璃底，水平位移 ----------
nl, ng, i, Dl, Dg = 1.36, 1.52, 45, 12.0, 2.0
tl, tg = AS(S(i) / nl), AS(S(i) / ng)
xl, xg = Dl * math.tan(math.radians(tl)), Dg * math.tan(math.radians(tg))
Q.append(sq(3,
    r'一個水缸盛着深 12.0 cm 的液體（折射率 1.36），缸底是一塊厚 2.0 cm 的玻璃板（折射率 1.52）。空氣中一條激光以入射角 45° 射到液面，穿過液體及玻璃板，如圖所示（不按比例）。',
    r'A tank holds liquid (refractive index 1.36) 12.0 cm deep, and its bottom is a glass plate (refractive index 1.52) 2.0 cm thick. A laser beam in air strikes the liquid surface at an angle of incidence of 45° and passes through the liquid and the glass plate, as shown (not to scale).',
    [P(2, 3, r'計算光束在液體中及在玻璃中與法線所成的角 $\alpha$ 和 $\beta$。', r'Calculate the angles $\alpha$ and $\beta$ between the beam and the normal in the liquid and in the glass.',
       r'$\sin45^\circ=1.36\sin\alpha$，$\alpha=%s$（1A）；$\sin45^\circ=1.52\sin\beta$，$\beta=%s$（1A）' % (dg(tl), dg(tg)),
       r'$\sin45^\circ=1.36\sin\alpha$, $\alpha=%s$ (1A); $\sin45^\circ=1.52\sin\beta$, $\beta=%s$ (1A)' % (dg(tl), dg(tg)), '1A+1A'),
     P(3, 4, r'光束到達玻璃板底面時，與液面入射點正下方的點相距多遠？', r'When the beam reaches the bottom of the glass plate, how far is it from the point directly below the point of incidence on the liquid surface?',
       r'液體中：$12.0\tan%s=%s$ cm（1M）；玻璃中：$2.0\tan%s=%s$ cm（1M）；共 $%s$ cm（1A）（接受 8.35–8.36 cm）' % (dg(tl), sf(xl), dg(tg), sf(xg), sf(xl + xg)),
       r'In liquid: $12.0\tan%s=%s$ cm (1M); in glass: $2.0\tan%s=%s$ cm (1M); total $%s$ cm (1A) (accept 8.35–8.36 cm)' % (dg(tl), sf(xl), dg(tg), sf(xg), sf(xl + xg)), '1M+1M+1A')],
    **figs(layers, ['air', 'liquid', 'glass', 'air'], [i, tl, tg, i], labs=[i, r'$\alpha$', r'$\beta$', None], fills=[0, 12, 30, 0], th=1.4, top_len=1.4, bot_len=1.1)))

# ---------- SQ29 難：火石玻璃立方體側面 ----------
n, i = 1.55, 45
r = AS(S(i) / n)
c = 90 - r
def dgm(x):
    return sf(x, 3) + r'^\circ'
assert n * S(c) > 1
Q.append(sq(3,
    r'空氣中一條光線以入射角 $%d^\circ$ 射到一個火石玻璃立方體的頂面，折射後射到立方體的一個豎直側面。火石玻璃的折射率為 %s。' % (i, sf(n)),
    r'A ray of light in air strikes the top face of a flint glass cube at an angle of incidence of $%d^\circ$. After refraction it reaches a vertical side face of the cube. The refractive index of flint glass is %s.' % (i, sf(n)),
    [P(2, 3, r'計算頂面的折射角。', r'Calculate the angle of refraction at the top face.',
       r'$\sin%d^\circ=%s\sin r$（1M）；$r=%s$（1A）' % (i, sf(n), dgm(r)),
       r'$\sin%d^\circ=%s\sin r$ (1M); $r=%s$ (1A)' % (i, sf(n), dgm(r)), '1M+1A'),
     P(1, 2, r'求光線在側面上的入射角。', r'Find the angle of incidence at the side face.',
       r'$90^\circ-%s=%s$' % (dgm(r), dgm(c)), r'$90^\circ-%s=%s$' % (dgm(r), dgm(c)), '1A'),
     P(2, 3, r'用斯涅耳定律說明光線不能由側面折射進入空氣。', r'Use Snell’s law to show that the ray cannot be refracted out of the side face into air.',
       r'若能折射，$\sin\theta=%s\sin%s=%s$（1M）；正弦不能大於 1，所以沒有折射光線（1）' % (sf(n), dgm(c), sf(n * S(c))),
       r'If refracted, $\sin\theta=%s\sin%s=%s$ (1M); a sine cannot exceed 1, so there is no refracted ray (1)' % (sf(n), dgm(c), sf(n * S(c))), '1M+1')]))

# ---------- SQ30 難：雨點中光線（一次內反射）----------
n, i = 1.33, 59
r = AS(S(i) / n)
D = 180 + 2 * i - 4 * r
Q.append(sq(3,
    r'陽光以入射角 59° 射到空氣中一顆球形雨點的 A 點，折射進入雨點後，在雨點背面的 B 點反射一次，然後到達 C 點折射回空氣中。水的折射率為 1.33。',
    r'Sunlight strikes a spherical raindrop in air at point A at an angle of incidence of 59°. It is refracted into the drop, reflected once at point B at the back of the drop, and then reaches point C, where it is refracted back into air. The refractive index of water is 1.33.',
    [P(2, 3, r'計算 A 點的折射角 $r$。', r'Calculate the angle of refraction $r$ at A.',
       r'$\sin59^\circ=1.33\sin r$（1M）；$r=%s$（1A）' % dg(r),
       r'$\sin59^\circ=1.33\sin r$ (1M); $r=%s$ (1A)' % dg(r), '1M+1A'),
     P(1, 2, r'寫出 B 點的入射角及 C 點的入射角，並說明原因。', r'Write down the angles of incidence at B and at C, giving a reason.',
       r'都是 %s：連接圓心的半徑是法線，三角形 OAB 和 OBC 都是等腰三角形（且反射角等於入射角）。' % dg(r),
       r'Both are %s: the radii are the normals, and triangles OAB and OBC are isosceles (and the angle of reflection equals the angle of incidence).' % dg(r), '1'),
     P(1, 2, r'寫出光線在 C 點射出時的折射角。', r'Write down the angle of refraction as the ray emerges at C.',
       r'59°（$1.33\sin%s=\sin59^\circ$）' % dg(r), r'59° ($1.33\sin%s=\sin59^\circ$)' % dg(r), '1A'),
     P(2, 3, r'光線的總偏向角為 $180^\circ+2i-4r$。計算射出光線與入射陽光之間的夾角（即 $180^\circ$ 減總偏向角）。', r'The total deviation of the ray is $180^\circ+2i-4r$. Calculate the angle between the emergent ray and the incident sunlight (i.e. $180^\circ$ minus the total deviation).',
       r'總偏向角 $=180^\circ+118^\circ-4(%s)=%s$（1M）；夾角 $=180^\circ-%s=%s$（1A）' % (dg(r), sf(D, 4) + '°', sf(D, 4) + '°', dg(180 - D)),
       r'Total deviation $=180^\circ+118^\circ-4(%s)=%s$ (1M); angle $=180^\circ-%s=%s$ (1A)' % (dg(r), sf(D, 4) + '°', sf(D, 4) + '°', dg(180 - D)), '1M+1A')]))

# =====================================================================
# S 短計算
# =====================================================================
def s_ref(diff, n1, a, n2, zh, en, marks=2, lines=3, lab=('r', 'r')):
    t = ref(n1, a, n2)
    z = r'$%s\sin%d^\circ=%s\sin %s$（1M）；$\sin %s=%s$，$%s=%s$（1A）' % (sf(n1) if n1 != 1 else '1\\times', a, sf(n2) if n2 != 1 else '', lab[0], lab[0], sf(n1 * S(a) / n2), lab[0], dg(t))
    e = r'$%s\sin%d^\circ=%s\sin %s$ (1M); $\sin %s=%s$, $%s=%s$ (1A)' % (sf(n1) if n1 != 1 else '1\\times', a, sf(n2) if n2 != 1 else '', lab[1], lab[1], sf(n1 * S(a) / n2), lab[1], dg(t))
    return s(diff, marks, lines, zh, en, z, e)


# S1 易
Q.append(s_ref(1, 1, 55, 1.77,
    r'一條光線由空氣以入射角 55° 射入一塊藍寶石。藍寶石的折射率為 1.77。計算折射角。',
    r'A ray of light passes from air into a sapphire at an angle of incidence of 55°. The refractive index of sapphire is 1.77. Calculate the angle of refraction.'))
# S2 易
i, r = 38, 24
n = S(i) / S(r)
Q.append(s(1, 2, 3,
    r'一條光線由空氣以入射角 38° 射入一塊透明塑膠，折射角為 24°。計算塑膠的折射率。',
    r'A ray of light passes from air into a transparent plastic at an angle of incidence of 38°. The angle of refraction is 24°. Calculate the refractive index of the plastic.',
    r'$n=\dfrac{\sin38^\circ}{\sin24^\circ}$（1M）$=%s$（1A）' % sf(n), r'$n=\dfrac{\sin38^\circ}{\sin24^\circ}$ (1M) $=%s$ (1A)' % sf(n)))
# S3 易
Q.append(s_ref(1, 1.40, 20, 1,
    r'某液體的折射率為 1.40。液體中的一條光線以入射角 20° 射到液面，然後射入空氣。計算空氣中的折射角。',
    r'A liquid has a refractive index of 1.40. A ray of light in the liquid strikes the liquid surface at an angle of incidence of 20° and passes into air. Calculate the angle of refraction in air.'))
# S4 易
n, r = 1.46, 18
i = AS(n * S(r))
Q.append(s(1, 2, 3,
    r'一條光線由空氣射入一塊石英（折射率 1.46），在石英中的折射角為 18°。計算入射角。',
    r'A ray of light passes from air into a piece of quartz (refractive index 1.46). The angle of refraction in the quartz is 18°. Calculate the angle of incidence.',
    r'$\sin i=1.46\sin18^\circ$（1M）；$i=%s$（1A）' % dg(i), r'$\sin i=1.46\sin18^\circ$ (1M); $i=%s$ (1A)' % dg(i)))
# S5 易：與水面成 20°
n, sa = 1.33, 20
r = AS(S(90 - sa) / n)
Q.append(s(1, 2, 3,
    r'空氣中一條光線射到平靜的水面，光線與水面成 20°。水的折射率為 1.33。計算水中的折射角。',
    r'A ray of light in air strikes a calm water surface, making 20° with the surface. The refractive index of water is 1.33. Calculate the angle of refraction in the water.',
    r'入射角 $=90^\circ-20^\circ=70^\circ$；$\sin70^\circ=1.33\sin r$（1M）；$r=%s$（1A）' % dg(r),
    r'Angle of incidence $=90^\circ-20^\circ=70^\circ$; $\sin70^\circ=1.33\sin r$ (1M); $r=%s$ (1A)' % dg(r)))
# S6 易
Q.append(s_ref(1, 1.47, 30, 1,
    r'甘油的折射率為 1.47。甘油中的一條光線以入射角 30° 射到甘油–空氣界面。計算光線在空氣中的折射角。',
    r'The refractive index of glycerol is 1.47. A ray of light in glycerol strikes a glycerol–air boundary at an angle of incidence of 30°. Calculate the angle of refraction in air.'))
# S7 中
Q.append(s_ref(2, 1.36, 50, 1.52,
    r'乙醇中的一條光線以入射角 50° 射到乙醇與玻璃的界面，然後進入玻璃。乙醇和玻璃的折射率分別為 1.36 和 1.52。計算玻璃中的折射角。',
    r'A ray of light in ethanol strikes an ethanol–glass boundary at an angle of incidence of 50° and enters the glass. The refractive indices of ethanol and glass are 1.36 and 1.52 respectively. Calculate the angle of refraction in the glass.'))
# S8 中
Q.append(s_ref(2, 1.50, 45, 1.33,
    r'一塊玻璃（折射率 1.50）浸在水（折射率 1.33）中。玻璃中的一條光線以入射角 45° 射到玻璃–水界面。計算水中的折射角。',
    r'A glass block (refractive index 1.50) is immersed in water (refractive index 1.33). A ray of light in the glass strikes the glass–water boundary at an angle of incidence of 45°. Calculate the angle of refraction in the water.'))
# S9 中
n1, a, b_ = 1.33, 50, 40
n2 = n1 * S(a) / S(b_)
Q.append(s(2, 2, 3,
    r'水中的一條光線以入射角 50° 射到水與一塊透明物料的界面，在物料中的折射角為 40°。水的折射率為 1.33。計算物料的折射率。',
    r'A ray of light in water strikes the boundary between the water and a transparent material at an angle of incidence of 50°. The angle of refraction in the material is 40°. The refractive index of water is 1.33. Calculate the refractive index of the material.',
    r'$1.33\sin50^\circ=n\sin40^\circ$（1M）；$n=%s$（1A）' % sf(n2), r'$1.33\sin50^\circ=n\sin40^\circ$ (1M); $n=%s$ (1A)' % sf(n2)))
# S10 中：偏向角
n, i = 1.45, 60
r = AS(S(i) / n)
Q.append(s(2, 3, 4,
    r'一條光線由空氣以入射角 60° 射入折射率為 1.45 的玻璃。計算光線進入玻璃時的偏向角（偏離原來方向的角度）。',
    r'A ray of light passes from air into glass of refractive index 1.45 at an angle of incidence of 60°. Calculate the angle of deviation of the ray (the angle through which it turns from its original direction) on entering the glass.',
    r'$\sin60^\circ=1.45\sin r$（1M）；$r=%s$（1A）；偏向角 $=60^\circ-%s=%s$（1A）' % (dg(r), dg(r), dg(i - r)),
    r'$\sin60^\circ=1.45\sin r$ (1M); $r=%s$ (1A); deviation $=60^\circ-%s=%s$ (1A)' % (dg(r), dg(r), dg(i - r))))
# S11 中：由偏向角求 n
i, dv = 40, 12
r = i - dv
n = S(i) / S(r)
Q.append(s(2, 2, 3,
    r'一條光線由空氣以入射角 40° 射入某透明物料，進入物料時偏轉了 12°。計算物料的折射率。',
    r'A ray of light passes from air into a transparent material at an angle of incidence of 40° and is deviated by 12° on entering. Calculate the refractive index of the material.',
    r'$r=40^\circ-12^\circ=28^\circ$（1M）；$n=\dfrac{\sin40^\circ}{\sin28^\circ}=%s$（1A）' % sf(n),
    r'$r=40^\circ-12^\circ=28^\circ$ (1M); $n=\dfrac{\sin40^\circ}{\sin28^\circ}=%s$ (1A)' % sf(n)))
# S12 中：反射與折射夾角
n, i = 1.33, 40
r = AS(S(i) / n)
Q.append(s(2, 3, 4,
    r'空氣中一條光線以入射角 40° 射到水面（水的折射率為 1.33），部分光被反射，部分光折射進入水中。計算反射光線與折射光線之間的夾角。',
    r'A ray of light in air strikes a water surface (refractive index of water 1.33) at an angle of incidence of 40°. Part of the light is reflected and part is refracted into the water. Calculate the angle between the reflected ray and the refracted ray.',
    r'$\sin40^\circ=1.33\sin r$（1M）；$r=%s$（1A）；夾角 $=180^\circ-40^\circ-%s=%s$（1A）' % (dg(r), dg(r), dg(180 - i - r)),
    r'$\sin40^\circ=1.33\sin r$ (1M); $r=%s$ (1A); angle $=180^\circ-40^\circ-%s=%s$ (1A)' % (dg(r), dg(r), dg(180 - i - r))))
# S13 中：玻璃塊水平距離
n, i, T = 1.50, 30, 6.0
r = AS(S(i) / n)
X = T * math.tan(math.radians(r))
Q.append(s(2, 3, 4,
    r'空氣中一條光線以入射角 30° 射到一塊厚 6.0 cm 的長方玻璃塊（折射率 1.50）頂面。光線到達底面時，與入射點正下方的點相距多遠？',
    r'A ray of light in air strikes the top face of a rectangular glass block (refractive index 1.50) 6.0 cm thick at an angle of incidence of 30°. When the ray reaches the bottom face, how far is it from the point directly below the point of incidence?',
    r'$\sin30^\circ=1.50\sin r$，$r=%s$（1M+1A）；距離 $=6.0\tan%s=%s$ cm（1A）' % (dg(r), dg(r), sf(X)),
    r'$\sin30^\circ=1.50\sin r$, $r=%s$ (1M+1A); distance $=6.0\tan%s=%s$ cm (1A)' % (dg(r), dg(r), sf(X))))
# S14 中：同一入射角射入兩種物料
i, rx = 55, 33
nx = S(i) / S(rx)
ry = AS(S(i) / 1.40)
Q.append(s(2, 3, 4,
    r'光由空氣以入射角 55° 射入物料 X，折射角為 33°。若以同一入射角射入折射率為 1.40 的物料 Y，折射角是多少？哪一種物料的折射率較大？',
    r'Light passes from air into material X at an angle of incidence of 55°, and the angle of refraction is 33°. If light enters material Y (refractive index 1.40) at the same angle of incidence, what is the angle of refraction? Which material has the larger refractive index?',
    r'$n_\text{X}=\dfrac{\sin55^\circ}{\sin33^\circ}=%s$（1A）；Y：$\sin r=\dfrac{\sin55^\circ}{1.40}$，$r=%s$（1A）；X 的折射率較大（1）' % (sf(nx), dg(ry)),
    r'$n_\text{X}=\dfrac{\sin55^\circ}{\sin33^\circ}=%s$ (1A); Y: $\sin r=\dfrac{\sin55^\circ}{1.40}$, $r=%s$ (1A); X has the larger index (1)' % (sf(nx), dg(ry))))
# S15 中：空氣→水→玻璃底
nw, ng, i = 1.33, 1.52, 50
tg = AS(S(i) / ng)
Q.append(s(2, 2, 3,
    r'空氣中一條光線以入射角 50° 射到一個水缸的水面（水的折射率 1.33），穿過水後進入平放在缸底的玻璃板（折射率 1.52）。所有界面都是水平的。計算光線在玻璃中與法線所成的角。',
    r'A ray of light in air strikes the water surface of a tank (refractive index of water 1.33) at an angle of incidence of 50°. It passes through the water and enters a glass plate (refractive index 1.52) lying flat on the bottom. All boundaries are horizontal. Calculate the angle between the ray in the glass and the normal.',
    r'$1\times\sin50^\circ=1.33\sin\theta_w=1.52\sin\theta_g$（1M）；$\theta_g=%s$（1A）' % dg(tg),
    r'$1\times\sin50^\circ=1.33\sin\theta_w=1.52\sin\theta_g$ (1M); $\theta_g=%s$ (1A)' % dg(tg)))
# S16 中：半圓形塊，由空氣角求玻璃角
n, e = 1.52, 60
a = AS(S(e) / n)
Q.append(s(2, 2, 3,
    r'一條光線沿半徑射向一塊半圓形玻璃塊（折射率 1.52）平面上的圓心，然後射入空氣，在空氣中與法線成 60°。計算光線在玻璃中與法線所成的角。',
    r'A ray of light travels along a radius to the centre of the flat face of a semicircular glass block (refractive index 1.52) and then passes into air, making 60° with the normal in air. Calculate the angle between the ray in the glass and the normal.',
    r'$1.52\sin\theta=\sin60^\circ$（1M）；$\theta=%s$（1A）' % dg(a), r'$1.52\sin\theta=\sin60^\circ$ (1M); $\theta=%s$ (1A)' % dg(a)))

# S17：給入射角求偏向角，比較入射角加倍時偏向角的變化
n = 1.50
r30, r60 = AS(S(30) / n), AS(S(60) / n)
d30, d60 = 30 - r30, 60 - r60
Q.append(s(2, 3, 5,
    r'光由空氣射入折射率為 1.50 的玻璃。分別計算入射角為 30° 和 60° 時光線進入玻璃的偏向角（偏離原來方向的角度）。入射角加倍時，偏向角是否也加倍？',
    r'Light passes from air into glass of refractive index 1.50. Calculate the deviation of the ray on entering the glass (the angle through which it turns from its original direction) when the angle of incidence is 30° and when it is 60°. When the angle of incidence is doubled, is the deviation also doubled?',
    r'$\sin r=\dfrac{\sin30^\circ}{1.50}$，$r=%s$；$\sin r=\dfrac{\sin60^\circ}{1.50}$，$r=%s$（1M）；偏向角分別為 $30^\circ-%s=%s$ 及 $60^\circ-%s=%s$（1A）；不是，偏向角增至原來的 %s 倍，多於兩倍（1）' % (dg(r30), dg(r60), dg(r30), dg(d30), dg(r60), dg(d60), sf(d60 / d30)),
    r'$\sin r=\dfrac{\sin30^\circ}{1.50}$, $r=%s$; $\sin r=\dfrac{\sin60^\circ}{1.50}$, $r=%s$ (1M); deviations are $30^\circ-%s=%s$ and $60^\circ-%s=%s$ (1A); no, the deviation becomes %s times as large, more than double (1)' % (dg(r30), dg(r60), dg(r30), dg(d30), dg(r60), dg(d60), sf(d60 / d30))))
# S18 難：稜鏡對稱
n = 1.55
i = AS(n * S(30))
Q.append(s(3, 3, 4,
    r'一條單色光線射入一個等邊玻璃三稜鏡（折射率 1.55），在稜鏡內與底邊平行。計算光線在第一面上的入射角及穿過稜鏡後的總偏向角。',
    r'A ray of monochromatic light enters an equilateral glass prism (refractive index 1.55) and travels parallel to the base inside the prism. Calculate the angle of incidence at the first face and the total deviation after passing through the prism.',
    r'折射角 $=30^\circ$（1）；$\sin i=1.55\sin30^\circ$，$i=%s$（1A）；總偏向角 $=2(i-30^\circ)=%s$（1A）' % (dg(i), dg(2 * i - 60)),
    r'Angle of refraction $=30^\circ$ (1); $\sin i=1.55\sin30^\circ$, $i=%s$ (1A); total deviation $=2(i-30^\circ)=%s$ (1A)' % (dg(i), dg(2 * i - 60))))
# S19 難：反射與折射垂直，求 n
i = 54
n = math.tan(math.radians(i))
Q.append(s(3, 3, 4,
    r'空氣中一條光線以入射角 54° 射到某液體的表面。反射光線與折射光線剛好互相垂直。計算液體的折射率。',
    r'A ray of light in air strikes the surface of a liquid at an angle of incidence of 54°. The reflected ray and the refracted ray are exactly perpendicular. Calculate the refractive index of the liquid.',
    r'$r=90^\circ-54^\circ=36^\circ$（1M）；$n=\dfrac{\sin54^\circ}{\sin36^\circ}$（1M）$=%s$（1A）' % sf(n),
    r'$r=90^\circ-54^\circ=36^\circ$ (1M); $n=\dfrac{\sin54^\circ}{\sin36^\circ}$ (1M) $=%s$ (1A)' % sf(n)))
# S20 難：激光射入水缸
n, i, D, X = 1.33, None, 20.0, 15.0
r = math.degrees(math.atan(X / D))
i = AS(n * S(r))
Q.append(s(3, 3, 4,
    r'一條激光由空氣射入一個盛水的水缸（水深 20.0 cm，水的折射率 1.33）。光束在缸底的光點與水面入射點正下方的點相距 15.0 cm。計算光束在空氣中的入射角。',
    r'A laser beam passes from air into a tank of water (depth 20.0 cm, refractive index of water 1.33). The spot made by the beam on the bottom is 15.0 cm from the point directly below the point of incidence on the water surface. Calculate the angle of incidence of the beam in air.',
    r'$\tan r=\dfrac{15.0}{20.0}$，$r=%s$（1M）；$\sin i=1.33\sin%s$（1M）；$i=%s$（1A）' % (dg(r), dg(r), dg(i)),
    r'$\tan r=\dfrac{15.0}{20.0}$, $r=%s$ (1M); $\sin i=1.33\sin%s$ (1M); $i=%s$ (1A)' % (dg(r), dg(r), dg(i))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('snell', 'MC'): 50, ('snell', 'SQ'): 30, ('snell', 'S'): 20}, cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    return dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
