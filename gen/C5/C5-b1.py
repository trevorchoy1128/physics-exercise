# C5 新題：批次 C5-b1（波的反射、波的折射；以波陣面作圖為主）
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'refl': {'zh': '波的反射', 'en': 'Reflection of waves'},
          'refr': {'zh': '波的折射', 'en': 'Refraction of waves'}}
T = 'refl'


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


def r1(x):
    """取至整數（度）。"""
    return str(int(Decimal(repr(float('%.12g' % x))).quantize(Decimal(1), rounding=ROUND_HALF_UP)))


D2R = math.pi / 180
sind = lambda a: math.sin(a * D2R)
cosd = lambda a: math.cos(a * D2R)
tand = lambda a: math.tan(a * D2R)
asind = lambda x: math.asin(x) / D2R
DEG = r'$^\circ$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'


def ray(x1, y1, x2, y2, opt='thick'):
    """箭咀在中間的線。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def rayd(x, y, ang, L, opt='thick'):
    """由 (x,y) 沿 ang 度方向長 L 的箭咀線。"""
    return ray(x, y, x + L * cosd(ang), y + L * sind(ang), opt)


def barrier(x1, x2, y=0.0, side=-1, h=0.18, step=0.22):
    """水平直障礙物（粗線，side 一邊加斜線）。"""
    s = r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1 + 0.05
    while x < x2 - 0.05:
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.13, y + side * h)
        x += step
    return s


def lines(dx, dy, cs, L=30, opt='thick'):
    """直線族 {p : p·d = c}（d 為單位向量）。"""
    s = ''
    for c in cs:
        px, py = c * dx, c * dy
        ux, uy = -dy, dx
        s += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, px - L * ux, py - L * uy, px + L * ux, py + L * uy)
    return s


def clip(x0, y0, x1, y1, body):
    return r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);%s\end{scope}' % (x0, y0, x1, y1, body)


def clippoly(pts, body):
    return r'\begin{scope}\clip %s -- cycle;%s\end{scope}' % (' -- '.join('(%.3f,%.3f)' % p for p in pts), body)


def dimline(x1, y1, x2, y2, lab, pos='above', sep=2):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=%dpt,fill=white] {%s};'
            % (x1, y1, x2, y2, pos, sep, lab))


def angarc(x, y, a0, a1, r, lab=None, labr=None, opt='thin'):
    """以 (x,y) 為圓心、由 a0 至 a1 度的角弧。"""
    s = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        opt, x + r * cosd(a0), y + r * sind(a0), a0, a1, r)
    if lab:
        am = (a0 + a1) / 2
        rr = labr or r + 0.3
        s += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + rr * cosd(am), y + rr * sind(am), lab)
    return s


def strip_poly(ang, w, L, x0=0.0, y0=0.0, back=3.0):
    """由 (x0,y0) 沿 ang 度方向、闊 w、長 L 的長方形（四點）；起點向後延 back。"""
    ux, uy = cosd(ang), sind(ang)
    x0, y0 = x0 - back * ux, y0 - back * uy
    nx, ny = -uy, ux
    a = (x0 + nx * w / 2, y0 + ny * w / 2)
    b = (x0 - nx * w / 2, y0 - ny * w / 2)
    return [b, a, (a[0] + L * ux, a[1] + L * uy), (b[0] + L * ux, b[1] + L * uy)]


def refl_scene(i, lam, xs, W=3.0, H=2.4, inc=True, ref=False, ref_i=None, ref_lam=None, ref_style='thick,dashed',
               rot=0, extra='', beam=None, bx=0.0, ref_dir=1, arrows=False, normal=False, inc_style='thick', front=None):
    """平面波斜射直障礙物（障礙物在 y=0，水在 y>0）。入射波向右下前進（傳播方向與法線夾角 i）。
    xs：各波峰與障礙物接觸點（或延長線交點）的 x 坐標。beam=w：只畫闊 w 的波束（中心線經 (bx,0)）。
    ref=True 畫反射波陣面；ref_i / ref_lam / ref_dir 可故意改錯（選項用）。front：只畫接觸點 x <= front 的反射波峰。"""
    s = r'\begin{scope}[rotate=%g]' % rot
    Lb = 12
    inc_body = ''
    if inc:
        if i == 0:
            inc_body = lines(0, -1, [-x for x in xs], opt=inc_style)
        else:
            inc_body = lines(sind(i), -cosd(i), [x * sind(i) for x in xs], opt=inc_style)
        if beam:
            inc_body = clippoly(strip_poly(90 + i, beam, Lb, bx, 0), inc_body)
    ref_body = ''
    ri = i if ref_i is None else ref_i
    if ref:
        rx = [x for x in xs if front is None or x <= front + 1e-9]
        if ref_lam is not None:
            k0 = max(rx)
            cs = [k0 * sind(ri) - k * ref_lam for k in range(len(rx) + 30)]
        else:
            cs = [x * sind(ri) for x in rx]
        if ri == 0:
            ref_body = lines(0, 1, rx if ref_lam is None else [rx[0] + k * ref_lam for k in range(len(rx) + 30)], opt=ref_style)
        elif ref_dir == 1:      # 正確：向右上
            ref_body = lines(sind(ri), cosd(ri), cs, opt=ref_style)
        else:                   # 錯：反射波陣面與入射波陣面平行
            ref_body = lines(sind(i), -cosd(i), [k * lam for k in range(-40, 40)], opt=ref_style)
        if beam:
            ref_body = clippoly(strip_poly(90 - ri, beam, Lb, bx, 0), ref_body)
    s += clip(-W, 0, W, H, inc_body + ref_body)
    if normal:
        s += r'\draw[dashed,thin] (%.3f,0) -- (%.3f,%.3f);' % (bx, bx, H * 0.95)
    if arrows:
        L = min(H / cosd(i) * 0.85, 2.2)
        s += ray(bx - L * sind(i), L * cosd(i), bx, 0)
        if ref:
            s += ray(bx, 0, bx + L * sind(ri), L * cosd(ri))
    s += barrier(-W, W)
    s += extra
    s += r'\end{scope}'
    return s


def circ_scene(d, radii, W=3.0, H=3.0, ref=True, inc=True, S='S', I=None, ref_c=None, ref_style='thick,dashed',
               inc_style='thick', extra='', rot=0, rmin_ref=None, ycut=None):
    """點波源 S 在直障礙物（y=0）前 d 處，畫半徑 radii 的入射波峰；ref=True 畫以像 I(0,-d) 為圓心的反射波峰。
    ref_c 可改反射波圓心（選項用）；ycut：只畫 y<ycut 的部分。"""
    s = r'\begin{scope}[rotate=%g]' % rot
    body = ''
    if inc:
        for r in radii:
            body += r'\draw[%s] (0,%.3f) circle (%.3f);' % (inc_style, d, r)
    if ref:
        cy = -d if ref_c is None else ref_c
        for r in radii:
            if r > d - 1e-9 or ref_c is not None:
                body += r'\draw[%s] (0,%.3f) circle (%.3f);' % (ref_style, cy, r)
    s += clip(-W, 0, W, H if ycut is None else ycut, body)
    s += barrier(-W, W)
    if S:
        s += r'\fill (0,%.3f) circle (1.8pt); \node[above left,inner sep=1.5pt] at (0,%.3f) {%s};' % (d, d, S)
    if I:
        s += r'\fill (0,%.3f) circle (1.8pt); \node[below right,inner sep=1.5pt] at (0,%.3f) {%s};' % (-d, -d, I)
    s += extra + r'\end{scope}'
    return s


def phase_lines(dx, dy, lam, c, box, opt='thick', off=0.0):
    """畫 p·d + off = lam*(k+c) 的波陣面（k 為整數），只畫與 box 相交的。"""
    x0, y0, x1, y1 = box
    vals = [x * dx + y * dy + off for x in (x0, x1) for y in (y0, y1)]
    kmin = math.floor(min(vals) / lam - c) - 1
    kmax = math.ceil(max(vals) / lam - c) + 1
    cs = [lam * (k + c) - off for k in range(kmin, kmax + 1)]
    return clip(x0, y0, x1, y1, lines(dx, dy, cs, opt=opt))


def refr_scene(i, lam1, lam2, W=3.0, H1=2.0, H2=2.0, c=0.0, r=None, band=None, rot=0, shade=True,
               lab1=None, lab2=None, show1=True, show2=True, arrows=False, ax=0.0, extra='', bstyle='thick,dashed',
               opt1='thick', opt2='thick', normal=False, lab3=None, r3=None, lam3=None):
    """俯視圖：交界在 y=0；區域 1（y>0）、區域 2（y<0，淺水，灰色）。波向下前進，傳播方向與法線夾角 i。
    band=h：區域 2 只闊 h，之下（y<-h）回到與區域 1 相同的水深。r：可故意指定折射角（選項用）。"""
    if r is None:
        r = asind(sind(i) * lam2 / lam1)
    d1 = (sind(i), -cosd(i))
    d2 = (sind(r), -cosd(r))
    s = r'\begin{scope}[rotate=%g]' % rot
    lo2 = -H2 if band is None else -band
    if shade == 'out':
        s += r'\fill[gray!18] (%.3f,0) rectangle (%.3f,%.3f);' % (-W, W, H1)
        if band is not None:
            s += r'\fill[gray!18] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-W, -H2, W, -band)
    elif shade:
        s += r'\fill[gray!18] (%.3f,%.3f) rectangle (%.3f,0);' % (-W, lo2, W)
    if show1:
        s += phase_lines(d1[0], d1[1], lam1, c, (-W, 0, W, H1), opt=opt1)
    if show2:
        s += phase_lines(d2[0], d2[1], lam2, c, (-W, lo2, W, 0), opt=opt2)
    if band is not None:
        h = band
        dl = lam1 * h * cosd(r) / lam2 - h * cosd(i)
        if show2 and r3 is None:
            s += phase_lines(d1[0], d1[1], lam1, c, (-W, -H2, W, -h), opt=opt1, off=dl)
        elif show2:
            l3 = lam1 if lam3 is None else lam3
            d3 = (sind(r3), -cosd(r3))
            off3 = l3 * (h * cosd(r) / lam2) - h * cosd(r3)
            s += phase_lines(d3[0], d3[1], l3, c, (-W, -H2, W, -h), opt=opt1, off=off3)
        s += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (bstyle, -W, -h, W, -h)
    s += r'\draw[%s] (%.3f,0) -- (%.3f,0);' % (bstyle, -W, W)
    if normal:
        s += r'\draw[thin,densely dotted] (%.3f,%.3f) -- (%.3f,%.3f);' % (ax, H1 * 0.9, ax, -H2 * 0.9 if band is None else -band)
    if arrows:
        L1 = min(H1 * 0.8 / cosd(i), 2.0)
        s += ray(ax - L1 * sind(i), L1 * cosd(i), ax, 0)
        if show2:
            L2 = min((H2 if band is None else band) * 0.85 / cosd(r), 2.0)
            s += ray(ax, 0, ax + L2 * sind(r), -L2 * cosd(r))
    if lab1:
        s += r'\node[fill=white,inner sep=1.5pt,anchor=north east] at (%.3f,%.3f) {%s};' % (W - 0.05, H1 - 0.05, lab1)
    if lab2:
        s += r'\node[fill=%s,inner sep=1.5pt,anchor=south east] at (%.3f,%.3f) {%s};' % ('gray!18' if shade is True else 'white', W - 0.05, lo2 + 0.05, lab2)
    if lab3:
        s += r'\node[fill=white,inner sep=1.5pt,anchor=south east] at (%.3f,%.3f) {%s};' % (W - 0.05, -H2 + 0.05, lab3)
    s += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-W, -H2, W, H1)
    s += extra + r'\end{scope}'
    return s


def panels(figs, gap=0.6, cols=2, w=None, h=None, lab_dy=0.0):
    """把多個 (寬, 高, tikz 片段[原點在左下]) 排成 A–D 選項圖。"""
    s = ''
    W = max(f[0] for f in figs)
    Hh = max(f[1] for f in figs)
    for n, (fw, fh, body) in enumerate(figs):
        cx = (n % cols) * (W + gap + 0.4)
        cy = -(n // cols) * (Hh + gap + 0.2)
        s += r'\begin{scope}[shift={(%.3f,%.3f)}]%s\end{scope}' % (cx + 0.4, cy, body)
        s += r'\node[font=\bfseries\sffamily] at (%.3f,%.3f) {%s};' % (cx, cy + fh - 0.15 + lab_dy, 'ABCD'[n])
    return s


# ---------------- 題目 helper ----------------
import random as _random
_LET = list('ABCD' * 13)[:50]
_random.Random(20261228).shuffle(_LET)
CHECK = []
Q = []


def _next_letter():
    return _LET.pop(0)


def st(n):
    """判斷題選項 (中, 英)。"""
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """wrong：[(選項, 成因中, 成因英) 或 選項]；正確選項放在預設的字母位置，解說自動加上錯誤選項成因。"""
    letter = _next_letter()
    pos = 'ABCD'.index(letter)
    wv = [w[0] if (isinstance(w, tuple) and len(w) == 3) else w for w in wrong]
    wr = [w[1:] if (isinstance(w, tuple) and len(w) == 3) else None for w in wrong]
    opts = list(wv)
    opts.insert(pos, correct)
    reasons = list(wr)
    reasons.insert(pos, None)
    assert len(opts) == 4
    rz = '；'.join('%s：%s' % ('ABCD'[k], reasons[k][0]) for k in range(4) if reasons[k])
    re_ = '; '.join('%s: %s' % ('ABCD'[k], reasons[k][1]) for k in range(4) if reasons[k])
    if rz:
        why_zh = why_zh + '\\\\' + rz + '。'
        why_en = why_en + '\\\\' + re_ + '.'
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        cz = correct[0] if isinstance(correct, tuple) else correct
        ce = correct[1] if isinstance(correct, tuple) else correct
        CHECK.append((d['opts_zh'], cz, letter))
        CHECK.append((d['opts_en'], ce, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    Q.append(d)
    return d


def mcfig(diff, zh, en, correct, wrong, why_zh, why_en, fw, fh, cols=2, gap=0.6, lab_dy=0.0, head_zh='', head_en=''):
    """選圖題：correct=(panel_body, 說明中, 說明英)；wrong=[(panel_body, 錯處中, 錯處英)]。"""
    letter = _next_letter()
    pos = 'ABCD'.index(letter)
    items = list(wrong)
    items.insert(pos, correct)
    pans = [(fw, fh, it[0]) for it in items]
    body = panels(pans, gap=gap, cols=cols, lab_dy=lab_dy)
    rz = '；'.join('%s：%s' % ('ABCD'[k], items[k][1]) for k in range(4) if k != pos)
    re_ = '; '.join('%s: %s' % ('ABCD'[k], items[k][2]) for k in range(4) if k != pos)
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'opts': list('ABCD'),
         'optfig': True, 'why_zh': why_zh + '\\\\' + rz + '。', 'why_en': why_en + '\\\\' + re_ + '.'}
    if isinstance(head_zh, str) and head_zh == '':
        d['fig'] = PIC + body + END
    else:
        d['fig_zh'] = PIC + head_zh + body + END
        d['fig_en'] = PIC + head_en + body + END
    Q.append(d)
    return d


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines_, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines_, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines_, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines_, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def figs(fn):
    """fn(L) -> tikz；回傳 fig_zh / fig_en。"""
    return {'fig_zh': fn('zh'), 'fig_en': fn('en')}


def tr(L, zh, en):
    return zh if L == 'zh' else en

# =====================================================================
# 波的反射：MC（33 題）
# =====================================================================
T = 'refl'
WAVE_ZH, WAVE_EN = '水波槽俯視圖', 'top view of ripple tank'


def xs_of(i, lam, shift=0.0, n=30):
    sp = lam / sind(i)
    return [shift + k * sp for k in range(-n, n)]


def inc_fig(i, lam, W=3.0, H=2.2, ang_lab=None, arrow=True, normal=False, extra='', ref=False, shift=0.0, ax=None,
            arr_at=None, beam=None, ref_style='thick,dashed', ang_at=None):
    """入射平面波（可加反射）；ang_lab：在某接觸點標示波陣面與障礙物的夾角。"""
    xs = xs_of(i, lam, shift)
    b = refl_scene(i, lam, xs, W=W, H=H, ref=ref, beam=beam, ref_style=ref_style, normal=normal)
    if ang_lab:
        px = ang_at if ang_at is not None else min(xs, key=lambda x: abs(x - 0.35 * W))
        b += angarc(px, 0, 0, i, 0.45, ang_lab, labr=0.8)
    if arrow:
        x0, y0 = arr_at if arr_at else (-W + 0.35, H - 0.3)
        b += rayd(x0, y0, -90 + i, 1.3, 'very thick')
    return PIC + b + extra + END


# ---- 易 ----
i0 = 40
mc(1, r'下圖是水波槽的俯視圖。平面水波射向一塊直障礙物，入射波陣面與障礙物的夾角為 40$^\circ$。反射角是多少？',
   r'The figure is a top view of a ripple tank. Plane water waves travel towards a straight barrier. The incident wavefronts make an angle of 40$^\circ$ with the barrier. What is the angle of reflection?',
   r'40$^\circ$', [(r'50$^\circ$', '把波陣面與障礙物的夾角當作傳播方向與障礙物的夾角，再取餘角', 'the angle between the wavefronts and the barrier is taken as the angle between the direction of travel and the barrier, and its complement is used'),
                  (r'80$^\circ$', '把入射角與反射角相加', 'the angles of incidence and reflection are added'),
                  (r'100$^\circ$', '以 180$^\\circ$ 減去兩倍夾角', 'the deviation 180$^\\circ$ minus twice the angle is used')],
   r'傳播方向與波陣面垂直，法線與障礙物垂直，所以波陣面與障礙物的夾角等於傳播方向與法線的夾角，即入射角 = 40$^\circ$。反射角 = 入射角 = 40$^\circ$。',
   r'The direction of travel is perpendicular to the wavefronts and the normal is perpendicular to the barrier, so the angle between the wavefronts and the barrier equals the angle between the direction of travel and the normal, i.e. the angle of incidence = 40$^\circ$. Angle of reflection = angle of incidence = 40$^\circ$.',
   fig=inc_fig(i0, 0.42, ang_lab=r'40$^\circ$', W=2.8, H=2.0))

mc(1, r'平面水波被一塊直障礙物反射。與入射波比較，反射波的哪一項必定改變了？',
   r'Plane water waves are reflected by a straight barrier. Compared with the incident waves, which of the following of the reflected waves must have changed?',
   ('傳播方向', 'direction of travel'),
   [(('頻率', 'frequency'), '頻率由波源決定，反射後不變', 'the frequency is set by the source and is unchanged'),
    (('波長', 'wavelength'), '同一水深波速不變，頻率不變，所以波長不變', 'speed and frequency are unchanged in water of the same depth, so the wavelength is unchanged'),
    (('波速', 'wave speed'), '波速只取決於水深，反射前後水深相同', 'the speed depends only on the depth, which is the same before and after reflection')],
   r'反射時只有傳播方向改變（除非正射，否則波陣面方向亦改變）；頻率、波速、波長都不變。',
   r'On reflection only the direction of travel changes; frequency, speed and wavelength stay the same.')

d0 = 3.5
mc(1, r'在水波槽中，點波源 S 與一塊直障礙物相距 3.5 cm。S 產生的圓形水波被障礙物反射。反射波陣面的圓心與 S 相距多遠？',
   r'In a ripple tank, a point source S is 3.5 cm from a straight barrier. The circular water waves produced by S are reflected by the barrier. How far is the centre of the reflected wavefronts from S?',
   sf(2 * d0, 2) + ' cm', [(sf(d0, 2) + ' cm', '只計 S 至障礙物的距離，即把圓心當作在障礙物上', 'only the distance from S to the barrier is used, i.e. the centre is taken to be on the barrier'),
                          (sf(d0 / 2, 3) + ' cm', '把圓心誤當作在 S 與障礙物之間的中點', 'the centre is wrongly taken as the mid-point between S and the barrier'),
                          (sf(4 * d0, 2) + ' cm', '把像與障礙物的距離再加倍', 'the image distance from the barrier is doubled again')],
   r'反射波好像由 S 在障礙物後的「像」I 發出，I 與障礙物相距 3.5 cm，所以 SI $=2\times3.5=7.0$ cm。',
   r'The reflected waves appear to come from the image I of S behind the barrier, 3.5 cm from the barrier, so SI $=2\times3.5=7.0$ cm.')

lr, fr = 1.2, 15
mc(1, r'在水波槽實驗中，振動器以 15 Hz 的頻率產生平面水波，水波被一塊直障礙物反射。用頻閃燈「凝住」圖樣後，量得相鄰兩個反射波峰相距 1.2 cm。入射波的波速是多少？',
   r'In a ripple tank experiment, a vibrator produces plane water waves of frequency 15 Hz, which are reflected by a straight barrier. With the pattern "frozen" by a stroboscope, adjacent reflected crests are found to be 1.2 cm apart. What is the speed of the incident waves?',
   sf(fr * lr, 2) + r' cm s$^{-1}$', [(sf(fr / lr, 3) + r' cm s$^{-1}$', '用 $f/\\lambda$ 計算', '$f/\\lambda$ is used'),
                                      (sf(2 * fr * lr, 2) + r' cm s$^{-1}$', '誤把相鄰波峰距離當作半個波長', 'the crest separation is wrongly taken as half a wavelength'),
                                      (sf(fr * lr / 2, 2) + r' cm s$^{-1}$', '誤以為反射波的波長是入射波的兩倍', 'the reflected wavelength is wrongly taken to be twice the incident wavelength')],
   r'反射後波長不變，入射波的波長 = 1.2 cm。$v=f\lambda=15\times1.2=18$ cm s$^{-1}$。',
   r'The wavelength is unchanged on reflection, so the incident wavelength = 1.2 cm. $v=f\lambda=15\times1.2=18$ cm s$^{-1}$.')

# 易：哪一個箭咀是反射方向
def fig_arrows(L):
    i = 35
    b = r'\draw[dashed,thin] (0,0) -- (0,2.3); \node[above,font=\footnotesize,inner sep=1pt] at (0,2.3) {%s};' % tr(L, '法線', 'normal')
    b += ray(-2.0 * sind(i), 2.0 * cosd(i), 0, 0, 'very thick')
    b += r'\node[left] at (%.3f,%.3f) {%s};' % (-2.0 * sind(i), 2.0 * cosd(i), tr(L, '入射方向', 'incident direction'))
    for lab, ang in (('P', 90 - 35), ('Q', 90 - 70), ('R', 90 + 15), ('S', 90 - 15)):
        x, y = 2.0 * cosd(ang), 2.0 * sind(ang)
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,%.3f); \node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, y, x * 1.12, y * 1.12, lab)
    b += barrier(-2.6, 2.6)
    return PIC + b + END


mc(1, r'下圖顯示一列平面水波射向一塊直障礙物的傳播方向。P、Q、R、S 四個箭咀中，哪一個最能表示反射波的傳播方向？',
   r'The figure shows the direction of travel of plane water waves approaching a straight barrier. Which of the arrows P, Q, R and S best shows the direction of travel of the reflected waves?',
   'P', [('Q', '反射角大於入射角', 'the angle of reflection is larger than the angle of incidence'),
         ('R', '反射方向與入射方向在法線同一邊', 'the reflected direction is on the same side of the normal as the incident direction'),
         ('S', '反射角小於入射角', 'the angle of reflection is smaller than the angle of incidence')],
   r'反射角等於入射角，反射方向與入射方向分處法線兩旁。P 與法線的夾角等於入射方向與法線的夾角。',
   r'The angle of reflection equals the angle of incidence, with the reflected direction on the other side of the normal. P makes the same angle with the normal as the incident direction.',
   **figs(fig_arrows))

mc(1, r'平面水波沿法線方向射向一塊直障礙物（波陣面與障礙物平行）。下列哪些描述是正確的？\\(1) 反射波沿原路返回。\\(2) 反射波陣面與障礙物平行。\\(3) 反射波的波長較入射波短。',
   r'Plane water waves travel along the normal towards a straight barrier (the wavefronts are parallel to the barrier). Which of the following descriptions are correct?\\(1) The reflected waves travel back along the original path.\\(2) The reflected wavefronts are parallel to the barrier.\\(3) The wavelength of the reflected waves is shorter than that of the incident waves.',
   st('12'), [st('1'), st('13'), st('123')],
   r'入射角 = 0$^\circ$，所以反射角 = 0$^\circ$，反射波沿原路返回，波陣面仍與障礙物平行。反射不改變波長，(3) 錯。',
   r'The angle of incidence is 0$^\circ$, so the angle of reflection is 0$^\circ$: the reflected waves travel back along the same path with wavefronts still parallel to the barrier. Reflection does not change the wavelength, so (3) is wrong.')

mc(1, r'週期為 6.0 s 的海浪斜射向一道筆直的海堤，然後被反射。下列哪些陳述是正確的？\\(1) 反射海浪的週期是 6.0 s。\\(2) 反射波陣面與海堤的夾角等於入射波陣面與海堤的夾角。\\(3) 由於部分能量被海堤吸收，反射海浪的速率較入射海浪的低。',
   r'Sea waves of period 6.0 s travel obliquely towards a straight sea wall and are reflected. Which of the following statements are correct?\\(1) The period of the reflected waves is 6.0 s.\\(2) The angle between the reflected wavefronts and the sea wall equals that between the incident wavefronts and the sea wall.\\(3) Since some energy is absorbed by the sea wall, the reflected waves travel more slowly than the incident waves.',
   st('12'), [st('2'), st('13'), st('123')],
   r'(1) 反射不改變頻率及週期。(2) 反射角 = 入射角，所以兩組波陣面與海堤的夾角相等。(3) 波速只取決於水深；能量損失只令振幅減少，不令波速減少。',
   r'(1) Reflection does not change the frequency or the period. (2) Angle of reflection = angle of incidence, so both sets of wavefronts make the same angle with the wall. (3) The speed depends only on the depth; loss of energy reduces the amplitude, not the speed.')

mc(1, r'在水深均勻的水波槽中，水波被一塊直障礙物反射。下列哪些陳述是正確的？\\(1) 平面波被反射後仍是平面波。\\(2) 圓形波被反射後變成平面波。\\(3) 圓形波被反射後仍是圓形波。',
   r'In a ripple tank of uniform depth, water waves are reflected by a straight barrier. Which of the following statements are correct?\\(1) Plane waves remain plane after reflection.\\(2) Circular waves become plane waves after reflection.\\(3) Circular waves remain circular after reflection.',
   st('13'), [st('1'), st('3'), st('12')],
   r'直障礙物好像平面鏡：平面波反射後仍是平面波；圓形波反射後仍是圓形波，好像由障礙物後的像發出。所以 (2) 錯。',
   r'A straight barrier acts like a plane mirror: plane waves remain plane, and circular waves remain circular, appearing to come from an image behind the barrier. So (2) is wrong.')

mc(1, r'平面水波正射向一塊直障礙物。若把振動器的頻率加倍，而水深不變，反射波的波長會怎樣改變？',
   r'Plane water waves strike a straight barrier normally. If the frequency of the vibrator is doubled while the water depth is unchanged, how does the wavelength of the reflected waves change?',
   ('減半', 'It is halved.'),
   [(('加倍', 'It is doubled.'), '誤以為波長與頻率成正比', 'the wavelength is wrongly taken to be proportional to the frequency'),
    (('不變', 'It is unchanged.'), '把「反射不改變波長」誤用於波源頻率改變的情況', '"reflection does not change the wavelength" is wrongly applied when the source frequency changes'),
    (('變為原來的 $\\frac{1}{4}$', 'It becomes $\\frac{1}{4}$ of the original.'), '誤以為 $\\lambda\\propto\\frac{1}{f^2}$', '$\\lambda\\propto\\frac{1}{f^2}$ is wrongly assumed')],
   r'水深不變，波速不變。$\lambda=\dfrac{v}{f}$，$f$ 加倍則入射波的波長減半；反射不改變波長，所以反射波的波長也減半。',
   r'The depth is unchanged, so the speed is unchanged. $\lambda=\dfrac{v}{f}$: doubling $f$ halves the incident wavelength. Reflection does not change the wavelength, so the reflected wavelength is also halved.')

mc(1, r'在研究水波反射的水波槽實驗中，下列哪一件器材用來「凝住」水波的圖樣，以便觀察及量度？',
   r'In a ripple tank experiment to study the reflection of water waves, which of the following is used to "freeze" the wave pattern for observation and measurement?',
   ('頻閃燈', 'a stroboscope'),
   [(('較高功率的燈泡', 'a lamp of higher power'), '燈泡較光只令圖樣較清楚，不能凝住圖樣', 'a brighter lamp only makes the pattern clearer and cannot freeze it'),
    (('水波槽四邊的海綿', 'sponge along the edges of the tank'), '海綿用來吸收水波，減少槽邊的反射', 'the sponge absorbs waves to reduce reflections from the edges'),
    (('頻率較高的振動器', 'a vibrator of higher frequency'), '提高振動器頻率只改變波長，圖樣仍在移動', 'a higher vibrator frequency only changes the wavelength; the pattern still moves')],
   r'頻閃燈的閃光頻率等於（或為整數分之一）水波頻率時，每次閃光時水波都在相同位置，圖樣看似靜止。',
   r'When the flashing frequency of the stroboscope equals the wave frequency (or the wave frequency divided by a whole number), the waves are at the same positions at every flash, so the pattern appears stationary.')

# ---- 中 ----
sp, ang = 2.5, 30
lam = sp * sind(ang)
mc(2, r'平面水波斜射向一塊直障礙物，入射波陣面與障礙物的夾角為 30$^\circ$。沿障礙物量度，相鄰兩個入射波峰與障礙物接觸的位置相距 2.5 cm。水波的波長是多少？',
   r'Plane water waves strike a straight barrier obliquely. The incident wavefronts make an angle of 30$^\circ$ with the barrier. Measured along the barrier, the points where two adjacent incident crests touch the barrier are 2.5 cm apart. What is the wavelength of the water waves?',
   sf(lam, 3) + ' cm', [(sf(sp / sind(ang), 2) + ' cm', '除以 $\\sin30^\\circ$ 而不是乘以', 'divided by $\\sin30^\\circ$ instead of multiplying'),
                        (sf(sp * cosd(ang), 3) + ' cm', '用了 $\\cos30^\\circ$', '$\\cos30^\\circ$ is used'),
                        (sf(sp * tand(ang), 3) + ' cm', '用了 $\\tan30^\\circ$', '$\\tan30^\\circ$ is used')],
   r'波長是相鄰波峰之間的垂直距離。沿障礙物的距離 2.5 cm 是斜邊：$\lambda=2.5\sin30^\circ=%s$ cm。' % sf(lam, 3),
   r'The wavelength is the perpendicular distance between adjacent crests. The 2.5 cm along the barrier is the hypotenuse: $\lambda=2.5\sin30^\circ=%s$ cm.' % sf(lam, 3))
assert sf(lam, 3) == '1.25'

# 中：選圖（平面波反射）
def pan_refl(L, i=50, lam=0.3, **kw):
    W, H = 1.35, 1.75
    xs = xs_of(i, lam)
    b = refl_scene(i, lam, xs, W=W, H=H, ref=True, beam=1.0, arrows=False, **kw)
    b += rayd(-1.25, 1.62, -90 + i, 0.95, 'thick')
    return r'\begin{scope}[shift={(%.3f,0.25)}]%s\end{scope}' % (W, b)


mcfig(2, r'平面水波射向一塊直障礙物（俯視圖，箭咀表示入射方向）。各圖中，實線表示入射波陣面，虛線表示反射波陣面。哪一幅圖正確顯示反射波陣面？',
      r'Plane water waves travel towards a straight barrier (top view; the arrow shows the incident direction). In each diagram the solid lines are incident wavefronts and the dashed lines are reflected wavefronts. Which diagram correctly shows the reflected wavefronts?',
      (pan_refl('zh'), '', ''),
      [(pan_refl('zh', ref_lam=0.18), '反射波陣面的間距（波長）變短了', 'the spacing (wavelength) of the reflected wavefronts is shorter'),
       (pan_refl('zh', ref_i=25), '反射角小於入射角', 'the angle of reflection is smaller than the angle of incidence'),
       (pan_refl('zh', ref_dir=-1), '反射波陣面仍與入射波陣面平行，沒有與反射方向垂直', 'the reflected wavefronts are still parallel to the incident wavefronts and are not perpendicular to the reflected direction')],
      r'反射波：反射角 = 入射角、波長不變，波陣面與反射方向垂直。',
      r'Reflected waves: angle of reflection = angle of incidence, wavelength unchanged, wavefronts perpendicular to the reflected direction.',
      3.0, 2.25)

mc(2, r'海浪向正北方傳播，射向一道沿東北—西南方向的筆直海堤。反射海浪向哪一個方向傳播？',
   r'Sea waves travel due north towards a straight sea wall lying along the north-east–south-west direction. In which direction do the reflected waves travel?',
   ('正東', 'due east'), [(('正西', 'due west'), '把反射方向放錯在法線的另一邊', 'the reflected direction is put on the wrong side of the normal'),
                         (('正南', 'due south'), '當作正射，沿原路返回', 'treated as normal incidence, returning along the original path'),
                         (('東南', 'south-east'), '只沿法線方向離開海堤', 'the waves are taken to leave along the normal')],
   r'海堤與正北方成 45$^\circ$，所以入射角 = 45$^\circ$，反射角 = 45$^\circ$，傳播方向轉了 $180^\circ-2\times45^\circ=90^\circ$。海浪留在海堤東南面，所以反射海浪向正東傳播。',
   r'The wall makes 45$^\circ$ with due north, so the angle of incidence is 45$^\circ$ and the angle of reflection is 45$^\circ$; the direction turns through $180^\circ-2\times45^\circ=90^\circ$. The waves stay on the south-east side of the wall, so the reflected waves travel due east.')

mc(2, r'平面水波被一塊直障礙物反射。反射波的傳播方向與障礙物的夾角為 35$^\circ$。入射波陣面與障礙物的夾角是多少？',
   r'Plane water waves are reflected by a straight barrier. The direction of travel of the reflected waves makes an angle of 35$^\circ$ with the barrier. What is the angle between the incident wavefronts and the barrier?',
   r'55$^\circ$', [(r'35$^\circ$', '把傳播方向與障礙物的夾角當作波陣面與障礙物的夾角', 'the angle between the direction of travel and the barrier is taken as that between the wavefronts and the barrier'),
                  (r'70$^\circ$', '把兩倍的 35$^\\circ$ 當作答案', 'twice 35$^\\circ$ is taken'),
                  (r'110$^\circ$', '以 180$^\\circ$ 減去 70$^\\circ$', '180$^\\circ$ minus 70$^\\circ$ is taken')],
   r'反射方向與障礙物成 35$^\circ$，所以反射角 = 90$^\circ-35^\circ=55^\circ$ = 入射角。入射波陣面與障礙物的夾角等於入射角 = 55$^\circ$。',
   r'The reflected direction makes 35$^\circ$ with the barrier, so the angle of reflection = 90$^\circ-35^\circ=55^\circ$ = angle of incidence. The angle between the incident wavefronts and the barrier equals the angle of incidence = 55$^\circ$.')

# 中：方格圖量波長
def fig_grid(L):
    b = r'\draw[step=0.5,gray!45,very thin] (-2.5,0) grid (2.5,2.5);'
    body = lines(sind(45), -cosd(45), [k * 1.0 * sind(45) for k in range(-12, 12)], opt='thick')
    b += clip(-2.5, 0, 2.5, 2.5, body)
    b += barrier(-2.5, 2.5)
    b += rayd(-2.3, 2.25, -45, 1.0, 'very thick')
    b += r'\node[below,font=\footnotesize] at (0,-0.3) {%s};' % tr(L, '每小格邊長 1.0 cm', 'side of each small square = 1.0 cm')
    return PIC + b + END


lam = 2 * sind(45)
v = 10 * lam
mc(2, r'下圖顯示頻率為 10 Hz 的平面水波射向一塊直障礙物（俯視圖），實線表示波峰。圖中每小格邊長為 1.0 cm。反射波的波速是多少？',
   r'The figure shows plane water waves of frequency 10 Hz travelling towards a straight barrier (top view). The solid lines are crests. Each small square has sides of 1.0 cm. What is the speed of the reflected waves?',
   sf(v, 3) + r' cm s$^{-1}$', [(sf(20, 3) + r' cm s$^{-1}$', '把沿障礙物的距離 2.0 cm 當作波長', 'the distance 2.0 cm along the barrier is taken as the wavelength'),
                               (sf(10 * 2 / sind(45), 3) + r' cm s$^{-1}$', '把 2.0 cm 除以 $\\sin45^\\circ$', '2.0 cm is divided by $\\sin45^\\circ$'),
                               (sf(10 * 1.0, 3) + r' cm s$^{-1}$', '把一小格的邊長當作波長', 'the side of one small square is taken as the wavelength')],
   r'波峰與障礙物成 45$^\circ$，相鄰波峰與障礙物的接觸點相距 2 格 = 2.0 cm。波長（垂直距離）$\lambda=2.0\sin45^\circ=%s$ cm。反射不改變波速：$v=f\lambda=10\times%s=%s$ cm s$^{-1}$。' % (sf(lam, 3), sf(lam, 3), sf(v, 3)),
   r'The crests make 45$^\circ$ with the barrier; adjacent crests touch the barrier 2 squares = 2.0 cm apart. Wavelength (perpendicular distance) $\lambda=2.0\sin45^\circ=%s$ cm. Reflection does not change the speed: $v=f\lambda=10\times%s=%s$ cm s$^{-1}$.' % (sf(lam, 3), sf(lam, 3), sf(v, 3)),
   **figs(fig_grid))

mc(2, r'水波槽的一角由兩塊互相垂直的直障礙物 X 和 Y 圍成。平面水波以入射角 30$^\circ$ 射向 X，被 X 反射後再射向 Y。水波在 Y 的入射角是多少？',
   r'A corner of a ripple tank is formed by two straight barriers X and Y perpendicular to each other. Plane water waves strike X at an angle of incidence of 30$^\circ$. After reflection by X, the waves travel towards Y. What is the angle of incidence at Y?',
   r'60$^\circ$', [(r'30$^\circ$', '誤以為在 Y 的入射角與在 X 的相同', 'the angle of incidence at Y is wrongly taken to be the same as at X'),
                  (r'90$^\circ$', '把兩個角相加', 'the two angles are added'),
                  (r'45$^\circ$', '誤以為角落令入射角變為 45$^\\circ$', 'the corner is wrongly assumed to give 45$^\\circ$')],
   r'在 X 的反射角 = 30$^\circ$，所以反射方向與 X 成 60$^\circ$。Y 與 X 垂直，所以 Y 的法線與 X 平行，反射方向與 Y 的法線成 60$^\circ$，入射角 = 60$^\circ$。',
   r'The angle of reflection at X is 30$^\circ$, so the reflected direction makes 60$^\circ$ with X. Y is perpendicular to X, so the normal to Y is parallel to X; the direction makes 60$^\circ$ with this normal, so the angle of incidence at Y is 60$^\circ$.')

mc(2, r'點波源 S 放在水波槽一角附近，該角由兩塊互相垂直的直障礙物圍成。水波可能被其中一塊障礙物反射一次，或先後被兩塊各反射一次。這些反射波好像由多少個不同的點發出？',
   r'A point source S is placed near a corner of a ripple tank formed by two straight barriers perpendicular to each other. The water waves may be reflected once by either barrier, or once by each barrier in turn. From how many different points do these reflected waves appear to come?',
   '3', [('2', '漏了先後被兩塊障礙物反射的波', 'the waves reflected by both barriers in turn are missed'),
         ('4', '把「先 X 後 Y」及「先 Y 後 X」的兩個像當作不同的點', 'the images for "X then Y" and "Y then X" are wrongly counted as different points'),
         ('1', '以為所有反射波都好像由同一點發出', 'all reflected waves are wrongly taken to come from one point')],
   r'被 X 反射一次：像 I$_1$；被 Y 反射一次：像 I$_2$；先後被兩塊反射：I$_1$ 及 I$_2$ 再反射後的像重疊在同一點（與 S 相對於角落成中心對稱）。共 3 個點。',
   r'Reflected once by X: image I$_1$; once by Y: image I$_2$; by both in turn: the further images of I$_1$ and I$_2$ coincide at one point (S reflected through the corner). Total: 3 points.')

dS, x, v = 4.0, 6.0, 16.0
IP = math.hypot(x, 2 * dS)
t = IP / v
mc(2, r'在水波槽中，點波源 S 與一塊直障礙物相距 4.0 cm。P 點與障礙物也相距 4.0 cm，與 S 相距 6.0 cm。水波的波速為 16 cm s$^{-1}$。S 產生一個圓形脈衝，經障礙物反射的脈衝要多久才到達 P？',
   r'In a ripple tank, a point source S is 4.0 cm from a straight barrier. Point P is also 4.0 cm from the barrier and is 6.0 cm from S. The speed of the water waves is 16 cm s$^{-1}$. S produces a circular pulse. How long does the pulse reflected by the barrier take to reach P?',
   sf(t, 2) + ' s', [(sf(x / v, 2) + ' s', '計了由 S 直接到 P 的脈衝', 'the pulse travelling directly from S to P is used'),
                    (sf(2 * dS / v, 2) + ' s', '只計 S 到障礙物再返回的距離 8.0 cm', 'only the distance 8.0 cm from S to the barrier and back is used'),
                    (sf((x + 2 * dS) / v, 2) + ' s', '把 6.0 cm 與 8.0 cm 直接相加', '6.0 cm and 8.0 cm are simply added')],
   r'反射脈衝好像由像 I 發出，I 在障礙物後 4.0 cm。IP $=\sqrt{6.0^2+8.0^2}=10.0$ cm，$t=\dfrac{10.0}{16}=%s$ s。' % sf(t, 2),
   r'The reflected pulse appears to come from the image I, 4.0 cm behind the barrier. IP $=\sqrt{6.0^2+8.0^2}=10.0$ cm, $t=\dfrac{10.0}{16}=%s$ s.' % sf(t, 2))
assert sf(t, 2) == '0.63'

# 中：由反射波峰找波源位置
def fig_find_source(L):
    d = 1.2
    b = clip(-2.8, 0, 2.8, 3.0, ''.join(r'\draw[thick,dashed] (0,%.3f) circle (%.3f);' % (-d, r) for r in (1.6, 2.2, 2.8, 3.4, 4.0)))
    b += barrier(-2.8, 2.8)
    for lab, y in (('W', -d), ('X', d), ('Y', 2 * d), ('Z', 0)):
        b += r'\fill (0,%.3f) circle (1.8pt); \node[right,inner sep=3pt,fill=white] at (0.05,%.3f) {%s};' % (y, y + (0.2 if lab == 'Z' else 0), lab)
    b += r'\draw[densely dotted] (0,%.3f) -- (0,%.3f);' % (-d, 2 * d)
    return PIC + b + END


mc(2, r'在水波槽中，一個點波源產生的圓形水波被一塊直障礙物反射。下圖只畫出某一時刻的反射波峰（虛線），沒有畫出入射波峰。點波源最可能在哪一點？（W、X、Y、Z 在同一條與障礙物垂直的直線上，Z 在障礙物上，WZ = ZX = XY。）',
   r'In a ripple tank, circular water waves from a point source are reflected by a straight barrier. The figure shows only the reflected crests (dashed lines) at a certain instant; the incident crests are not shown. At which point is the point source most likely located? (W, X, Y and Z lie on a line perpendicular to the barrier, Z is on the barrier, and WZ = ZX = XY.)',
   'X', [('W', 'W 是反射波峰的圓心，即像的位置，不是波源', 'W is the centre of the reflected crests, i.e. the image, not the source'),
         ('Y', '把波源放在像距的兩倍處', 'the source is put at twice the image distance'),
         ('Z', '以為波源在障礙物上', 'the source is wrongly taken to be on the barrier')],
   r'反射波峰是以像 W 為圓心的圓弧。波源與像對障礙物對稱，所以波源在障礙物前與 W 相同距離的 X 點。',
   r'The reflected crests are arcs centred on the image W. The source and its image are symmetrical about the barrier, so the source is at X, the same distance in front of the barrier.',
   **figs(fig_find_source))

mc(2, r'平面水波被一塊直障礙物反射，部分能量被障礙物吸收。與入射波比較，反射波的振幅和波長有何不同？',
   r'Plane water waves are reflected by a straight barrier and some energy is absorbed by the barrier. Compared with the incident waves, how do the amplitude and the wavelength of the reflected waves differ?',
   ('振幅較小，波長相同', 'smaller amplitude, same wavelength'),
   [(('振幅相同，波長較短', 'same amplitude, shorter wavelength'), '以為能量損失令波長縮短', 'loss of energy is wrongly taken to shorten the wavelength'),
    (('振幅較小，波長較短', 'smaller amplitude, shorter wavelength'), '以為能量損失同時令波長縮短', 'loss of energy is wrongly taken to shorten the wavelength as well'),
    (('振幅較小，波長較長', 'smaller amplitude, longer wavelength'), '以為波減慢後波長變長', 'the wave is wrongly taken to slow down and have a longer wavelength')],
   r'能量較少，所以振幅較小；但頻率由波源決定、波速由水深決定，兩者都不變，所以波長 $\lambda=\dfrac{v}{f}$ 不變。',
   r'Less energy means a smaller amplitude. The frequency (set by the source) and the speed (set by the depth) are both unchanged, so the wavelength $\lambda=\dfrac{v}{f}$ is unchanged.')

mc(2, r'在研究反射的水波槽實驗中，入射射線（表示入射方向的直線）與反射射線由同一點畫出，兩者的夾角為 80$^\circ$。入射波陣面與障礙物的夾角是多少？',
   r'In a ripple tank experiment on reflection, the incident ray (a line showing the incident direction) and the reflected ray are drawn from the same point, and the angle between them is 80$^\circ$. What is the angle between the incident wavefronts and the barrier?',
   r'40$^\circ$', [(r'50$^\circ$', '取了 40$^\\circ$ 的餘角', 'the complement of 40$^\\circ$ is taken'),
                  (r'80$^\circ$', '把射線之間的夾角當作入射角', 'the angle between the rays is taken as the angle of incidence'),
                  (r'20$^\circ$', '把 80$^\\circ$ 除以 4', '80$^\\circ$ is divided by 4')],
   r'法線平分兩射線的夾角：入射角 = 反射角 = $\dfrac{80^\circ}{2}=40^\circ$。波陣面與障礙物的夾角等於入射角 = 40$^\circ$。',
   r'The normal bisects the angle between the rays: angle of incidence = angle of reflection = $\dfrac{80^\circ}{2}=40^\circ$. The angle between the wavefronts and the barrier equals the angle of incidence = 40$^\circ$.')

# 中：反射波陣面圖上量度
fq = 8.0
def fig_refl_dim(L):
    i, lam = 35, 0.5
    xs = xs_of(i, lam, 0.0)
    b = refl_scene(i, lam, xs, W=3.2, H=2.8, ref=True, beam=2.0, ref_style='thick,dashed', normal=False)
    # 量度：沿反射方向，跨 4 條相鄰反射波峰（波束外右下方，加延線）
    dx, dy = sind(i), cosd(i)
    nx, ny = cosd(i), -sind(i)
    P_ = lambda t, s_: (t * dx + s_ * nx, t * dy + s_ * ny)
    t1, t2 = 3 * lam, 6 * lam
    for t in (t1, t2):
        a_, b2 = P_(t, 1.0), P_(t, 1.32)
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (a_[0], a_[1], b2[0], b2[1])
    p1, p2 = P_(t1, 1.22), P_(t2, 1.22)
    b += dimline(p1[0], p1[1], p2[0], p2[1], '6.0 cm', pos='below right', sep=1)
    b += rayd(-2.2, 2.5, -90 + i, 1.2, 'very thick')
    return PIC + b + END


lam = 6.0 / 3
v = fq * lam
mc(2, r'頻率為 8.0 Hz 的平面水波被一塊直障礙物反射。下圖（不按比例）的實線表示入射波峰，虛線表示反射波峰。圖中標示了垂直於反射波峰量度、跨越四個相鄰反射波峰的距離。入射波的波速是多少？',
   r'Plane water waves of frequency 8.0 Hz are reflected by a straight barrier. In the figure (not to scale), the solid lines are incident crests and the dashed lines are reflected crests. The distance across four adjacent reflected crests, measured perpendicular to them, is marked. What is the speed of the incident waves?',
   sf(v, 2) + r' cm s$^{-1}$', [(sf(fq * 6.0 / 4, 2) + r' cm s$^{-1}$', '以為四個波峰有四個波長', 'four crests are wrongly taken to span four wavelengths'),
                               (sf(fq * 6.0, 2) + r' cm s$^{-1}$', '把 6.0 cm 當作一個波長', '6.0 cm is taken as one wavelength'),
                               (sf(fq * 6.0 / 3 / 2, 2) + r' cm s$^{-1}$', '以為反射波的波長是入射波的兩倍', 'the reflected wavelength is wrongly taken as twice the incident one')],
   r'四個相鄰波峰之間有三個波長：$\lambda=\dfrac{6.0}{3}=2.0$ cm。反射不改變波長及波速：$v=f\lambda=8.0\times2.0=16$ cm s$^{-1}$。',
   r'Four adjacent crests span three wavelengths: $\lambda=\dfrac{6.0}{3}=2.0$ cm. Reflection does not change the wavelength or speed: $v=f\lambda=8.0\times2.0=16$ cm s$^{-1}$.',
   fig=fig_refl_dim('zh'))

mc(2, r'在水深均勻的水波槽中，平面水波斜射向一塊直障礙物。若只把振動器的頻率提高，下列哪些陳述是正確的？\\(1) 反射角不變。\\(2) 反射波的波長減少。\\(3) 反射波的波速減少。',
   r'In a ripple tank of uniform depth, plane water waves strike a straight barrier obliquely. If only the frequency of the vibrator is increased, which of the following statements are correct?\\(1) The angle of reflection is unchanged.\\(2) The wavelength of the reflected waves decreases.\\(3) The speed of the reflected waves decreases.',
   st('12'), [st('1'), st('2'), st('123')],
   r'(1) 入射方向不變，反射角 = 入射角，不受頻率影響。(2) 波速不變，$\lambda=\dfrac{v}{f}$ 隨 $f$ 增加而減少。(3) 波速只取決於水深，不變。',
   r'(1) The incident direction is unchanged and the angle of reflection = angle of incidence, independent of frequency. (2) The speed is unchanged, so $\lambda=\dfrac{v}{f}$ decreases as $f$ increases. (3) The speed depends only on the depth and is unchanged.')

d0, r0 = 2.5, 6.5
mc(2, r'點波源 S 與一塊直障礙物相距 2.5 cm。S 發出的某一個波峰的半徑為 6.5 cm，部分已被反射。考慮通過 S 並與障礙物垂直的直線，在 S 背向障礙物的一邊，這個波峰的入射部分與反射部分在這直線上相距多遠？',
   r'A point source S is 2.5 cm from a straight barrier. A crest from S has a radius of 6.5 cm and part of it has been reflected. Consider the line through S perpendicular to the barrier. On the side of S away from the barrier, how far apart are the incident part and the reflected part of this crest on this line?',
   sf(2 * d0, 2) + ' cm', [(sf(d0, 2) + ' cm', '只計 S 至障礙物的距離', 'only the distance from S to the barrier is used'),
                          (sf(r0, 2) + ' cm', '把波峰半徑當作答案', 'the radius of the crest is taken'),
                          (sf(r0 - d0, 2) + ' cm', '計了反射部分與障礙物的距離', 'the distance of the reflected part from the barrier is found instead')],
   r'以障礙物為參考：入射部分在 $2.5+6.5=9.0$ cm 處；反射部分以像（障礙物後 2.5 cm）為圓心，在 $6.5-2.5=4.0$ cm 處。兩者相距 $9.0-4.0=5.0$ cm（即 SI 的長度）。',
   r'Measured from the barrier: the incident part is at $2.5+6.5=9.0$ cm; the reflected part is centred on the image (2.5 cm behind the barrier) and is at $6.5-2.5=4.0$ cm. They are $9.0-4.0=5.0$ cm apart (equal to SI).')

# 中：選圖（圓形波反射）
def pan_circ(cy=None, rad=None, straight=False):
    d = 0.55
    W, H = 1.35, 1.75
    radii = [0.35, 0.75, 1.15, 1.55, 1.95]
    b = clip(-W, 0, W, H, ''.join(r'\draw[thick] (0,%.3f) circle (%.3f);' % (d, r) for r in radii))
    if straight:
        body = ''.join(r'\draw[thick,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (-W, r - d, W, r - d) for r in radii if r > d)
    else:
        c = -d if cy is None else cy
        rr = radii if rad is None else rad
        body = ''.join(r'\draw[thick,dashed] (0,%.3f) circle (%.3f);' % (c, r) for r in rr if r > abs(c) - 1e-9 or True)
    b += clip(-W, 0, W, H, body)
    b += barrier(-W, W)
    b += r'\fill (0,%.3f) circle (1.5pt); \node[right,inner sep=2pt,font=\footnotesize] at (0.05,%.3f) {S};' % (d, d + 0.05)
    return r'\begin{scope}[shift={(%.3f,0.25)}]%s\end{scope}' % (W, b)


mcfig(2, r'點波源 S 在一塊直障礙物前，產生連續的圓形水波（俯視圖）。各圖中，實線表示入射波峰，虛線表示反射波峰。哪一幅圖最能顯示反射波峰？',
      r'A point source S in front of a straight barrier produces continuous circular water waves (top view). In each diagram the solid lines are incident crests and the dashed lines are reflected crests. Which diagram best shows the reflected crests?',
      (pan_circ(), '', ''),
      [(pan_circ(cy=0.55, rad=[0.95, 1.35, 1.75, 2.15]), '反射波峰以 S 為圓心，即沒有以像為圓心', 'the reflected crests are centred on S instead of on the image'),
       (pan_circ(straight=True), '反射波峰畫成直線；圓形波反射後仍是圓形波', 'the reflected crests are drawn as straight lines; circular waves remain circular after reflection'),
       (pan_circ(cy=-1.1), '反射波峰的圓心離障礙物太遠，與入射部分在障礙物上接不上', 'the centre of the reflected crests is too far behind the barrier, so they do not meet the incident parts at the barrier')],
      r'反射波峰是以像（在障礙物後、與 S 距離障礙物相同）為圓心的圓弧，每個反射波峰與同一波峰的入射部分在障礙物上相接。',
      r'The reflected crests are arcs centred on the image (behind the barrier, at the same distance as S) and each meets the incident part of the same crest at the barrier.',
      3.0, 2.25)

lam, i = 2.0, 30
sp = lam / cosd(i)
mc(2, r'波長為 2.0 cm 的平面水波以入射角 30$^\circ$ 射向一塊直障礙物。考慮一條與障礙物垂直的直線，在任一時刻，相鄰兩個反射波峰與這條直線的交點相距多遠？',
   r'Plane water waves of wavelength 2.0 cm strike a straight barrier at an angle of incidence of 30$^\circ$. Consider a straight line perpendicular to the barrier. At any instant, how far apart are the points where two adjacent reflected crests cross this line?',
   sf(sp, 3) + ' cm', [(sf(lam, 2) + ' cm', '把波長直接當作答案', 'the wavelength itself is taken'),
                      (sf(lam / sind(i), 2) + ' cm', '用了 $\\sin30^\\circ$（那是沿障礙物的間距）', '$\\sin30^\\circ$ is used (that gives the spacing along the barrier)'),
                      (sf(lam * cosd(i), 3) + ' cm', '乘以 $\\cos30^\\circ$ 而不是除以', 'multiplied by $\\cos30^\\circ$ instead of dividing')],
   r'反射方向與法線成 30$^\circ$。垂直於障礙物的直線與反射方向的夾角為 30$^\circ$，所以沿這直線的間距 $=\dfrac{\lambda}{\cos30^\circ}=\dfrac{2.0}{\cos30^\circ}=%s$ cm。' % sf(sp, 3),
   r'The reflected direction makes 30$^\circ$ with the normal. A line perpendicular to the barrier makes 30$^\circ$ with the reflected direction, so the spacing along it is $\dfrac{\lambda}{\cos30^\circ}=\dfrac{2.0}{\cos30^\circ}=%s$ cm.' % sf(sp, 3))

# ---- 難 ----
v, ang = 15.0, 30
u = v / sind(ang)
mc(3, r'波速為 15 cm s$^{-1}$ 的平面水波斜射向一塊直障礙物，入射波陣面與障礙物的夾角為 30$^\circ$。某一個波峰與障礙物的接觸點沿障礙物移動。這個接觸點的移動速率是多少？',
   r'Plane water waves of speed 15 cm s$^{-1}$ strike a straight barrier obliquely. The incident wavefronts make an angle of 30$^\circ$ with the barrier. The point where a particular crest touches the barrier moves along the barrier. What is the speed of this point?',
   sf(u, 2) + r' cm s$^{-1}$', [(sf(v, 2) + r' cm s$^{-1}$', '以為接觸點與波以相同速率移動', 'the point is wrongly assumed to move at the wave speed'),
                               (sf(v / cosd(ang), 3) + r' cm s$^{-1}$', '用了 $\\cos30^\\circ$', '$\\cos30^\\circ$ is used'),
                               (sf(v * sind(ang), 2) + r' cm s$^{-1}$', '乘以 $\\sin30^\\circ$ 而不是除以', 'multiplied by $\\sin30^\\circ$ instead of dividing')],
   r'在時間 $t$ 內，波峰沿傳播方向前進 $vt$；接觸點沿障礙物移動 $\dfrac{vt}{\sin30^\circ}$（波陣面與障礙物成 30$^\circ$）。所以速率 $=\dfrac{15}{\sin30^\circ}=30$ cm s$^{-1}$，比波速大。',
   r'In time $t$ the crest advances $vt$ along the direction of travel; the contact point moves $\dfrac{vt}{\sin30^\circ}$ along the barrier (the wavefronts make 30$^\circ$ with it). Speed $=\dfrac{15}{\sin30^\circ}=30$ cm s$^{-1}$, larger than the wave speed.')

a, b_ = 3.0, 5.0
dd = 2 * (a + b_)
mc(3, r'點波源 S 放在兩塊互相平行的直障礙物 X 和 Y 之間，與 X 相距 3.0 cm，與 Y 相距 5.0 cm。有些水波先被 X 反射，再被 Y 反射。這些反射波好像由一點發出，這點與 S 相距多遠？',
   r'A point source S is placed between two parallel straight barriers X and Y. S is 3.0 cm from X and 5.0 cm from Y. Some water waves are reflected first by X and then by Y. These reflected waves appear to come from a point. How far is this point from S?',
   sf(dd, 2) + ' cm', [(sf(2 * a, 2) + ' cm', '只考慮被 X 反射一次的像', 'only the image formed by one reflection at X is considered'),
                      (sf(2 * b_, 2) + ' cm', '只考慮被 Y 反射一次的像', 'only the image formed by one reflection at Y is considered'),
                      (sf(a + b_, 2) + ' cm', '把兩個距離直接相加', 'the two distances are simply added')],
   r'被 X 反射：像 I$_1$ 在 X 後 3.0 cm，即與 Y 相距 $3.0+3.0+5.0=11.0$ cm。再被 Y 反射：I$_1$ 的像在 Y 後 11.0 cm，與 S 相距 $11.0+5.0=16$ cm。',
   r'Reflection at X: image I$_1$ is 3.0 cm behind X, i.e. $3.0+3.0+5.0=11.0$ cm from Y. Reflection at Y: the image of I$_1$ is 11.0 cm behind Y, i.e. $11.0+5.0=16$ cm from S.')

alpha = 70
mc(3, r'兩塊直障礙物的夾角為 70$^\circ$。平面水波先被第一塊障礙物反射，再被第二塊障礙物反射。水波最後的傳播方向與最初的傳播方向的夾角是多少？',
   r'Two straight barriers make an angle of 70$^\circ$ with each other. Plane water waves are reflected first by one barrier and then by the other. What is the angle between the final direction of travel and the original direction of travel?',
   r'140$^\circ$', [(r'70$^\circ$', '以為方向只轉了兩塊障礙物的夾角', 'the direction is wrongly taken to turn through the angle between the barriers'),
                   (r'40$^\circ$', '以 180$^\\circ$ 減去 140$^\\circ$', '180$^\\circ$ minus 140$^\\circ$ is taken'),
                   (r'110$^\circ$', '以 180$^\\circ$ 減去 70$^\\circ$', '180$^\\circ$ minus 70$^\\circ$ is taken')],
   r'每次反射，傳播方向等於對障礙物作鏡像。連續對兩條夾角為 70$^\circ$ 的直線作鏡像，等於把方向轉動 $2\times70^\circ=140^\circ$，所以夾角為 140$^\circ$（與入射角無關）。',
   r'Each reflection mirrors the direction of travel in the barrier. Two successive mirror reflections in lines at 70$^\circ$ rotate the direction by $2\times70^\circ=140^\circ$, independent of the angle of incidence.')

dS, dP, x, v = 4.0, 2.0, 9.0, 20.0
direct = math.hypot(x, dS - dP)
refl = math.hypot(x, dS + dP)
dt = (refl - direct) / v
mc(3, r'點波源 S 與一塊直障礙物相距 4.0 cm。P 點與障礙物相距 2.0 cm，P 與 S 在障礙物同一邊，沿障礙物方向量度相距 9.0 cm。水波的波速為 20 cm s$^{-1}$。S 產生一個脈衝，直接到達 P 的脈衝與經障礙物反射到達 P 的脈衝相隔多少時間？',
   r'A point source S is 4.0 cm from a straight barrier. Point P, on the same side of the barrier, is 2.0 cm from the barrier and 9.0 cm from S measured parallel to the barrier. The speed of the water waves is 20 cm s$^{-1}$. S produces a pulse. What is the time interval between the arrival at P of the direct pulse and that of the pulse reflected by the barrier?',
   sf(dt, 2) + ' s', [(sf(refl / v, 2) + ' s', '只計反射脈衝到達 P 的時間', 'only the travel time of the reflected pulse is found'),
                     (sf((2 * dS) / v, 2) + ' s', '把程差當作 2 × 4.0 cm', 'the path difference is taken as 2 × 4.0 cm'),
                     (sf((2 * dP) / v, 2) + ' s', '把程差當作 2 × 2.0 cm', 'the path difference is taken as 2 × 2.0 cm')],
   r'直接：SP $=\sqrt{9.0^2+2.0^2}=%s$ cm；反射：像 I 在障礙物後 4.0 cm，IP $=\sqrt{9.0^2+6.0^2}=%s$ cm。$\Delta t=\dfrac{%s-%s}{20}=%s$ s。' % (sf(direct, 3), sf(refl, 3), sf(refl, 3), sf(direct, 3), sf(dt, 2)),
   r'Direct: SP $=\sqrt{9.0^2+2.0^2}=%s$ cm; reflected: the image I is 4.0 cm behind the barrier, IP $=\sqrt{9.0^2+6.0^2}=%s$ cm. $\Delta t=\dfrac{%s-%s}{20}=%s$ s.' % (sf(direct, 3), sf(refl, 3), sf(refl, 3), sf(direct, 3), sf(dt, 2)))
assert sf(dt, 2) == '0.080'

d0, v, rr = 3.0, 15.0, 6.0
ch = 2 * math.sqrt(rr ** 2 - d0 ** 2)
mc(3, r'點波源 S 與一塊直障礙物相距 3.0 cm，水波的波速為 15 cm s$^{-1}$。S 產生一個圓形脈衝。當脈衝的反射部分剛好回到 S 時，脈衝與障礙物相交的兩點相距多遠？',
   r'A point source S is 3.0 cm from a straight barrier and the speed of the water waves is 15 cm s$^{-1}$. S produces a circular pulse. When the reflected part of the pulse just returns to S, how far apart are the two points where the pulse meets the barrier?',
   sf(ch, 3) + ' cm', [(sf(2 * rr, 3) + ' cm', '把相交兩點的距離當作脈衝的直徑', 'the distance is taken as the diameter of the pulse'),
                      (sf(2 * math.sqrt(rr ** 2 + d0 ** 2), 3) + ' cm', '畢氏定理用錯，把兩個平方相加', 'Pythagoras' + "’" + ' theorem misused: the squares are added'),
                      (sf(math.sqrt(rr ** 2 - d0 ** 2), 3) + ' cm', '只計了半弦長', 'only half of the chord is found')],
   r'反射部分好像由像 I 發出，I 與 S 相距 6.0 cm，所以脈衝半徑 = 6.0 cm。相交兩點相距 $2\sqrt{6.0^2-3.0^2}=%s$ cm。' % sf(ch, 3),
   r'The reflected part appears to come from the image I, 6.0 cm from S, so the radius of the pulse is 6.0 cm. The two points are $2\sqrt{6.0^2-3.0^2}=%s$ cm apart.' % sf(ch, 3))

mc(3, r'平面水波斜射向一塊直障礙物（入射角大於 0$^\circ$）。下列哪些陳述是正確的？\\(1) 某一個波峰與障礙物的接觸點沿障礙物移動的速率大於波速。\\(2) 相鄰反射波峰之間的垂直距離等於相鄰入射波峰之間的垂直距離。\\(3) 沿障礙物量度，相鄰波峰接觸點的距離大於波長。',
   r'Plane water waves strike a straight barrier obliquely (angle of incidence greater than 0$^\circ$). Which of the following statements are correct?\\(1) The point where a particular crest touches the barrier moves along the barrier at a speed greater than the wave speed.\\(2) The perpendicular distance between adjacent reflected crests equals that between adjacent incident crests.\\(3) Measured along the barrier, the distance between the contact points of adjacent crests is greater than the wavelength.',
   st('123'), [st('2'), st('12'), st('23')],
   r'設入射角為 $i$。(1) 接觸點速率 $=\dfrac{v}{\sin i}>v$。(2) 反射不改變波長。(3) 沿障礙物的距離 $=\dfrac{\lambda}{\sin i}>\lambda$。三句都正確。',
   r'Let the angle of incidence be $i$. (1) Speed of the contact point $=\dfrac{v}{\sin i}>v$. (2) Reflection does not change the wavelength. (3) Distance along the barrier $=\dfrac{\lambda}{\sin i}>\lambda$. All three are correct.')

dw, i = 6.0, 30
adv = 2 * dw * tand(i)
mc(3, r'一條水道兩邊是兩道互相平行的筆直石壆，相距 6.0 m。平面水波在水道內以入射角 30$^\circ$ 射向其中一道石壆，之後在兩道石壆之間來回反射。水波先後兩次在同一道石壆反射時，反射位置沿水道方向相距多遠？（只考慮水波傳播方向的中心線。）',
   r'A channel is bounded by two parallel straight walls 6.0 m apart. Plane water waves in the channel strike one wall at an angle of incidence of 30$^\circ$ and are then reflected back and forth between the walls. How far apart along the channel are two successive points of reflection on the same wall? (Consider only the central line of the direction of travel.)',
   sf(adv, 3) + ' m', [(sf(dw * tand(i), 3) + ' m', '只計了由一道石壆到另一道的距離', 'only the distance from one wall to the other is found'),
                      (sf(2 * dw / tand(i), 3) + ' m', '用了 $\\tan$ 的倒數（以為角是與石壆的夾角）', 'the reciprocal of $\\tan$ is used (the angle taken as that with the wall)'),
                      (sf(2 * dw * sind(i), 3) + ' m', '用了 $\\sin30^\\circ$', '$\\sin30^\\circ$ is used')],
   r'傳播方向與法線（垂直於石壆）成 30$^\circ$。橫越水道一次，沿水道前進 $6.0\tan30^\circ$；回到同一道石壆要橫越兩次：$2\times6.0\tan30^\circ=%s$ m。' % sf(adv, 3),
   r'The direction makes 30$^\circ$ with the normal (perpendicular to the walls). Each crossing advances $6.0\tan30^\circ$ along the channel; returning to the same wall takes two crossings: $2\times6.0\tan30^\circ=%s$ m.' % sf(adv, 3))

# =====================================================================
# 波的反射：SQ（20 題）
# =====================================================================
T = 'refl'

# SQ1 易
sq(1, r'下圖是水波槽的俯視圖。平面水波射向一塊直障礙物，入射波陣面與障礙物的夾角為 35$^\circ$。圖中只畫出入射波陣面。',
   r'The figure is a top view of a ripple tank. Plane water waves travel towards a straight barrier. The incident wavefronts make an angle of 35$^\circ$ with the barrier. Only the incident wavefronts are shown.',
   [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?',
      r'35$^\circ$（波陣面與障礙物的夾角 = 傳播方向與法線的夾角）', r'35$^\circ$ (angle between wavefronts and barrier = angle between direction of travel and normal)', '1A'),
    P(2, 0, r'在圖上畫出三個反射波陣面，並用箭咀標示反射波的傳播方向。', r'On the figure, draw three reflected wavefronts and mark the direction of travel of the reflected waves with an arrow.',
      r'反射波陣面與障礙物成 35$^\circ$（與入射波陣面向相反方向傾斜），由入射波陣面與障礙物的接觸點開始畫 \quad 1\\間距與入射波陣面相同，箭咀與反射波陣面垂直、向離開障礙物方向 \quad 1',
      r'Reflected wavefronts make 35$^\circ$ with the barrier (tilted the opposite way to the incident ones), starting from the points where the incident wavefronts touch the barrier \quad 1\\Same spacing as the incident wavefronts; arrow perpendicular to them, pointing away from the barrier \quad 1', '1+1'),
    P(1, 1, r'反射波的波長和頻率與入射波比較有何不同？', r'How do the wavelength and frequency of the reflected waves compare with those of the incident waves?',
      r'兩者都相同（不變）。', r'Both are the same (unchanged).', '1A')],
   fig=inc_fig(35, 0.45, ang_lab=r'35$^\circ$', W=3.0, H=2.2))

# SQ2 易
sq(1, r'一名學生用水波槽研究水波的反射。',
   r'A student uses a ripple tank to study the reflection of water waves.',
   [P(1, 1, r'怎樣才能產生平面（直線）水波？', r'How can plane (straight) water waves be produced?',
      r'用振動器帶動一條直棒（橫桿），令直棒的邊緣接觸水面振動。', r'Use the vibrator to drive a straight bar so that the edge of the bar vibrates on the water surface.', '1A'),
    P(1, 1, r'水波槽四邊放了海綿（或傾斜的邊）。說明其作用。', r'Sponge (or sloping edges) is placed along the sides of the tank. State its purpose.',
      r'吸收射到槽邊的水波，減少槽邊反射的水波干擾觀察。', r'To absorb the waves reaching the sides and reduce unwanted reflections that would disturb the observation.', '1A'),
    P(2, 2, r'解釋頻閃燈怎樣令水波的圖樣看似靜止。', r'Explain how a stroboscope makes the wave pattern appear stationary.',
      r'頻閃燈的閃光頻率調至等於水波的頻率（或其整數分之一）\quad 1\\每次閃光時，波峰都剛好移到上次閃光時另一個波峰的位置，所以圖樣看似靜止 \quad 1',
      r'The flashing frequency is adjusted to equal the wave frequency (or the wave frequency divided by a whole number) \quad 1\\At each flash every crest has just moved to the position of another crest at the previous flash, so the pattern appears stationary \quad 1', '1+1')])

# SQ3 中：點波源反射作圖
def fig_sq3(L):
    k = 0.5
    d = 2.0 * k
    b = circ_scene(d, [r * k for r in (1.0, 2.0, 3.0, 4.0)], W=2.8, H=3.1, ref=False, S='S')
    b += r'\fill (0,%.3f) circle (1.8pt); \node[right,inner sep=2pt] at (0.05,%.3f) {P};' % (5.5 * k, 5.5 * k)
    b += r'\draw[gray] (0,%.3f) -- (2.75,%.3f);' % (d, d)
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (2.6,0) -- (2.6,%.3f) node[midway,right,inner sep=2pt,font=\footnotesize] {2.0 cm};' % d
    return PIC + b + END


rP = 5.5 + 2.0
sq(2, r'下圖是水波槽的俯視圖（不按比例）。點波源 S 與一塊直障礙物相距 2.0 cm，產生的圓形水波以 14 cm s$^{-1}$ 的速率傳播。圖中畫出半徑為 1.0 cm、2.0 cm、3.0 cm 和 4.0 cm 的波峰的入射部分。P 點在通過 S 並垂直於障礙物的直線上，與障礙物相距 5.5 cm。',
   r'The figure is a top view of a ripple tank (not to scale). A point source S is 2.0 cm from a straight barrier and produces circular water waves travelling at 14 cm s$^{-1}$. The incident parts of the crests of radii 1.0 cm, 2.0 cm, 3.0 cm and 4.0 cm are shown. Point P lies on the line through S perpendicular to the barrier and is 5.5 cm from the barrier.',
   [P(1, 1, r'在圖上標示反射波看似發出的點 I。I 與障礙物相距多遠？', r'On the figure, mark the point I from which the reflected waves appear to come. How far is I from the barrier?',
      r'I 在障礙物後、在 S 與障礙物的垂直線上，與障礙物相距 2.0 cm。', r'I is behind the barrier on the perpendicular line through S, 2.0 cm from the barrier.', '1A'),
    P(2, 0, r'在圖上畫出半徑 3.0 cm 和 4.0 cm 兩個波峰的反射部分。', r'On the figure, draw the reflected parts of the crests of radii 3.0 cm and 4.0 cm.',
      r'以 I 為圓心、半徑 3.0 cm 及 4.0 cm 的圓弧，只畫在障礙物前 \quad 1\\每條圓弧與同一波峰的入射部分在障礙物上相接 \quad 1',
      r'Arcs centred on I with radii 3.0 cm and 4.0 cm, drawn only in front of the barrier \quad 1\\Each arc meets the incident part of the same crest at the barrier \quad 1', '1+1'),
    P(2, 2, r'求哪一個波峰的反射部分剛好到達 P，寫出該波峰的半徑。', r'Find the radius of the crest whose reflected part just reaches P.',
      r'IP $=2.0+5.5$ \quad 1M\\半徑 $=7.5$ cm \quad 1A', r'IP $=2.0+5.5$ \quad 1M\\Radius $=7.5$ cm \quad 1A', '1M+1A'),
    P(1, 1, r'S 發出該波峰後，經過多少時間它的反射部分到達 P？', r'How long after S emits this crest does its reflected part reach P?',
      r'$t=\dfrac{7.5}{14}=%s$ s' % sf(rP / 14, 2), r'$t=\dfrac{7.5}{14}=%s$ s' % sf(rP / 14, 2), '1A')],
   **figs(fig_sq3))

# SQ4 中：海堤
def fig_sq4(L):
    b = r'\fill[gray!25] (-3,0) rectangle (3,-0.35); \draw[line width=1.4pt] (-3,0) -- (3,0);'
    b += r'\node[font=\footnotesize] at (1.8,-0.18) {%s};' % tr(L, '海堤', 'sea wall')
    ang = 35
    x0, y0 = -0.2 - 2.2 * cosd(ang), 2.2 * sind(ang)
    b += ray(x0, y0, -0.2, 0, 'very thick')
    b += angarc(-0.2, 0, 180 - ang, 180, 0.7, r'35$^\circ$', labr=1.0)
    b += r'\node[above,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x0, y0, tr(L, '海浪傳播方向', 'direction of waves'))
    return PIC + b + END


T_, lam = 5.0, 20.0
v = lam / T_
sq(2, r'週期為 5.0 s、波長為 20 m 的平面海浪射向一道筆直的海堤（俯視圖如下）。海浪的傳播方向與海堤成 35$^\circ$。',
   r'Plane sea waves of period 5.0 s and wavelength 20 m travel towards a straight sea wall (top view below). The direction of travel makes an angle of 35$^\circ$ with the wall.',
   [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?', r'$90^\circ-35^\circ=55^\circ$', r'$90^\circ-35^\circ=55^\circ$', '1A'),
    P(1, 1, r'反射海浪的傳播方向與海堤成多少度？', r'What angle does the direction of travel of the reflected waves make with the wall?',
      r'35$^\circ$（反射角 = 入射角 = 55$^\circ$）', r'35$^\circ$ (angle of reflection = angle of incidence = 55$^\circ$)', '1A'),
    P(2, 2, r'求反射海浪的速率。', r'Find the speed of the reflected waves.',
      r'$v=\dfrac{\lambda}{T}=\dfrac{20}{5.0}$ \quad 1M\\$=4.0$ m s$^{-1}$（反射不改變波速）\quad 1A', r'$v=\dfrac{\lambda}{T}=\dfrac{20}{5.0}$ \quad 1M\\$=4.0$ m s$^{-1}$ (reflection does not change the speed) \quad 1A', '1M+1A'),
    P(1, 1, r'海堤附近一個浮標隨反射海浪上下擺動。浮標擺動的頻率是多少？', r'A buoy near the wall moves up and down with the reflected waves. What is the frequency of its motion?',
      r'$f=\dfrac{1}{5.0}=0.20$ Hz', r'$f=\dfrac{1}{5.0}=0.20$ Hz', '1A')],
   **figs(fig_sq4))

# SQ5 中：方格作圖
def fig_sq5(L):
    g = 0.5
    sp = 3 * g
    i = 45
    b = r'\draw[step=%.2f,gray!45,very thin] (-3,0) grid (3,3);' % g
    b += clip(-3, 0, 3, 3, lines(sind(i), -cosd(i), [(k * sp + 0.0) * sind(i) for k in range(-6, 3)], opt='thick'))
    b += barrier(-3, 3)
    b += rayd(-2.75, 2.75, -45, 1.0, 'very thick')
    b += r'\node[below,font=\footnotesize] at (0,-0.3) {%s};' % tr(L, '每小格邊長 0.50 cm', 'side of each small square = 0.50 cm')
    return PIC + b + END


lam = 1.5 * sind(45)
v = 12 * lam
sq(2, r'下圖是水波槽的俯視圖，畫在方格上。平面水波向右下方傳播，射向一塊直障礙物，實線表示入射波峰（只畫到碰到障礙物為止）。每小格的邊長代表 0.50 cm。振動器的頻率為 12 Hz。',
   r'The figure is a top view of a ripple tank drawn on a square grid. Plane water waves travel towards the lower right and strike a straight barrier. The solid lines are incident crests (drawn only up to the barrier). The side of each small square represents 0.50 cm. The frequency of the vibrator is 12 Hz.',
   [P(2, 2, r'由圖求水波的波長。', r'Find the wavelength of the water waves from the figure.',
      r'相鄰波峰沿障礙物相距 3 格 = 1.50 cm，波峰與障礙物成 45$^\circ$ \quad 1M\\$\lambda=1.50\sin45^\circ=%s$ cm \quad 1A' % sf(lam, 3),
      r'Adjacent crests are 3 squares = 1.50 cm apart along the barrier, making 45$^\circ$ with it \quad 1M\\$\lambda=1.50\sin45^\circ=%s$ cm \quad 1A' % sf(lam, 3), '1M+1A'),
    P(2, 0, r'在圖上畫出反射波峰，並標示反射波的傳播方向。', r'On the figure, draw the reflected crests and mark the direction of travel of the reflected waves.',
      r'反射波峰與障礙物成 45$^\circ$、向另一方向傾斜（即與入射波峰垂直），由入射波峰的接觸點畫起 \quad 1\\間距相同（沿障礙物 3 格），箭咀指向右上方 \quad 1',
      r'Reflected crests at 45$^\circ$ to the barrier tilted the other way (i.e. perpendicular to the incident crests), starting from the contact points \quad 1\\Same spacing (3 squares along the barrier); arrow pointing to the upper right \quad 1', '1+1'),
    P(1, 1, r'求反射波的速率。', r'Find the speed of the reflected waves.',
      r'$v=f\lambda=12\times%s=%s$ cm s$^{-1}$' % (sf(lam, 3), sf(v, 3)), r'$v=f\lambda=12\times%s=%s$ cm s$^{-1}$' % (sf(lam, 3), sf(v, 3)), '1A')],
   **figs(fig_sq5))

# SQ6 中：數據表
def fig_tab6(L):
    rows = [(tr(L, '入射角', 'Angle of incidence'), ['20$^\\circ$', '35$^\\circ$', '50$^\\circ$', '65$^\\circ$']),
            (tr(L, '反射角', 'Angle of reflection'), ['21$^\\circ$', '34$^\\circ$', '51$^\\circ$', '64$^\\circ$'])]
    cw, hw, rh = 1.3, 2.9, 0.6
    W = hw + 4 * cw
    b = r'\draw (0,0) rectangle (%.2f,%.2f); \draw (0,%.2f) -- (%.2f,%.2f);' % (W, -2 * rh, -rh, W, -rh)
    for c in range(4):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (hw + c * cw, hw + c * cw, -2 * rh)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v_ in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v_)
    return PIC + b + END


sq(2, r'一名學生在水波槽中把平面水波以不同入射角射向一塊直障礙物，並由「凝住」的圖樣量度反射角，結果如下表。',
   r'A student sends plane water waves at different angles of incidence towards a straight barrier in a ripple tank and measures the angles of reflection from the "frozen" pattern. The results are shown in the table.',
   [P(1, 1, r'由數據可得出甚麼結論？', r'What conclusion can be drawn from the data?',
      r'反射角等於入射角（差異在實驗誤差之內）。', r'The angle of reflection equals the angle of incidence (within experimental error).', '1A'),
    P(2, 2, r'學生只能看見波陣面，看不見「射線」。說明怎樣由凝住的圖樣量度入射角。', r'The student can see only the wavefronts, not "rays". Describe how the angle of incidence can be measured from the frozen pattern.',
      r'量度入射波陣面與障礙物之間的夾角 \quad 1\\因為傳播方向垂直於波陣面、法線垂直於障礙物，這夾角等於入射角 \quad 1',
      r'Measure the angle between the incident wavefronts and the barrier \quad 1\\Since the direction of travel is perpendicular to the wavefronts and the normal is perpendicular to the barrier, this angle equals the angle of incidence \quad 1', '1+1'),
    P(1, 1, r'提出一個改善量度準確度的方法。', r'Suggest one way to improve the accuracy of the measurement.',
      r'例如：在屏幕上描下凝住的波陣面後用量角器量度；或用較長的障礙物及較多波陣面，取平均值。（任何一項合理方法）', r'E.g. trace the frozen wavefronts on paper on the screen and measure with a protractor; or use more wavefronts and take an average. (any reasonable method)', '1A')],
   **figs(fig_tab6))

# SQ7 中：直角角落
def fig_sq7(L):
    i = 40
    W, H = 4.0, 3.0
    body = lines(sind(i), -cosd(i), [k * 0.45 for k in range(-20, 20)], opt='thick')
    poly = strip_poly(90 + i, 1.3, 12, 1.4, 0)
    b = r'\begin{scope}\clip (0,0) rectangle (%.2f,%.2f);%s\end{scope}' % (W, H, clippoly(poly, body))
    b += r'\draw[line width=1.6pt] (0,0) -- (%.2f,0) -- (%.2f,%.2f);' % (W, W, H)
    x = 0.1
    while x < W:
        b += r'\draw[line width=0.4pt] (%.3f,0) -- (%.3f,-0.18);' % (x, x - 0.13)
        x += 0.22
    y = 0.1
    while y < H:
        b += r'\draw[line width=0.4pt] (%.2f,%.3f) -- (%.2f,%.3f);' % (W, y, W + 0.18, y - 0.13)
        y += 0.22
    b += r'\node[below] at (%.2f,-0.2) {X}; \node[right] at (%.2f,%.2f) {Y};' % (W / 2, W + 0.2, H / 2)
    b += rayd(0.25, 2.2, -90 + i, 1.0, 'very thick')
    return PIC + b + END


sq(2, r'水波槽的一角由兩塊互相垂直的直障礙物 X 和 Y 圍成（俯視圖如下）。平面水波射向 X，入射波陣面與 X 的夾角為 40$^\circ$。水波被 X 反射後再射向 Y。',
   r'A corner of a ripple tank is formed by two straight barriers X and Y perpendicular to each other (top view below). Plane water waves travel towards X, with the incident wavefronts making an angle of 40$^\circ$ with X. After reflection by X, the waves travel towards Y.',
   [P(1, 1, r'水波在 X 的反射角是多少？', r'What is the angle of reflection at X?', r'40$^\circ$', r'40$^\circ$', '1A'),
    P(1, 1, r'水波在 Y 的入射角是多少？', r'What is the angle of incidence at Y?',
      r'$90^\circ-40^\circ=50^\circ$', r'$90^\circ-40^\circ=50^\circ$', '1A'),
    P(2, 2, r'比較水波被 Y 反射後的傳播方向與最初射向 X 時的傳播方向，並加以解釋。', r'Compare the direction of travel after reflection by Y with the original direction towards X. Explain your answer.',
      r'兩者互相平行而方向相反（水波沿與原來相反的方向離開）\quad 1\\每次反射，與該障礙物垂直的速度分量反向；兩塊障礙物互相垂直，兩個分量都反向 \quad 1',
      r'They are parallel but opposite (the waves leave in the reverse direction) \quad 1\\Each reflection reverses the velocity component perpendicular to that barrier; the barriers are perpendicular, so both components are reversed \quad 1', '1+1')],
   **figs(fig_sq7))

# SQ8 難：兩平行障礙物
def fig_sq8(L):
    k = 0.4
    a, b_ = 2.0 * k, 4.5 * k
    b = r'\draw[line width=1.6pt] (-2.6,%.3f) -- (2.6,%.3f); \draw[line width=1.6pt] (-2.6,%.3f) -- (2.6,%.3f);' % (a, a, -b_, -b_)
    x = -2.55
    while x < 2.6:
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, a, x + 0.13, a + 0.18, x, -b_, x - 0.13, -b_ - 0.18)
        x += 0.22
    b += r'\node[right] at (2.6,%.3f) {X}; \node[right] at (2.6,%.3f) {Y};' % (a, -b_)
    b += r'\fill (0,0) circle (1.8pt); \node[left,inner sep=3pt] at (0,0) {S};'
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (0.6,0) -- (0.6,%.3f) node[midway,right,font=\footnotesize] {2.0 cm};' % a
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (0.6,0) -- (0.6,%.3f) node[midway,right,font=\footnotesize] {4.5 cm};' % (-b_)
    b += r'\draw[gray] (0,0) -- (0.75,0);'
    return PIC + b + END


a, b_, v = 2.0, 4.5, 20.0
d2 = 2 * (a + b_)
sq(3, r'在水波槽中，點波源 S 放在兩塊互相平行的直障礙物 X 和 Y 之間，與 X 相距 2.0 cm，與 Y 相距 4.5 cm（俯視圖，不按比例）。水波的波速為 20 cm s$^{-1}$。S 產生一個圓形脈衝。',
   r'In a ripple tank, a point source S is placed between two parallel straight barriers X and Y. S is 2.0 cm from X and 4.5 cm from Y (top view, not to scale). The speed of the water waves is 20 cm s$^{-1}$. S produces a circular pulse.',
   [P(2, 2, r'被 X 反射一次的脈衝及被 Y 反射一次的脈衝，分別好像由哪一點發出？寫出這兩點與 S 的距離。', r'The pulse reflected once by X and the pulse reflected once by Y appear to come from two points. State the distance of each point from S.',
      r'X 的像 I$_X$：在 X 後 2.0 cm，與 S 相距 4.0 cm \quad 1\\Y 的像 I$_Y$：在 Y 後 4.5 cm，與 S 相距 9.0 cm \quad 1',
      r'Image in X, I$_X$: 2.0 cm behind X, 4.0 cm from S \quad 1\\Image in Y, I$_Y$: 4.5 cm behind Y, 9.0 cm from S \quad 1', '1+1'),
    P(2, 2, r'部分脈衝先被 X 反射，再被 Y 反射。求這部分脈衝看似發出的點與 S 的距離。', r'Part of the pulse is reflected first by X and then by Y. Find the distance from S of the point from which this part appears to come.',
      r'I$_X$ 與 Y 相距 $4.0+4.5=8.5$ cm，它在 Y 的像在 Y 後 8.5 cm \quad 1M\\與 S 相距 $8.5+4.5=%s$ cm \quad 1A' % sf(d2, 2),
      r'I$_X$ is $4.0+4.5=8.5$ cm from Y; its image in Y is 8.5 cm behind Y \quad 1M\\Distance from S $=8.5+4.5=%s$ cm \quad 1A' % sf(d2, 2), '1M+1A'),
    P(1, 1, r'(b) 中的脈衝在發出後多久回到 S？', r'How long after emission does the pulse in (b) return to S?',
      r'$t=\dfrac{%s}{20}=%s$ s' % (sf(d2, 2), sf(d2 / v, 2)), r'$t=\dfrac{%s}{20}=%s$ s' % (sf(d2, 2), sf(d2 / v, 2)), '1A'),
    P(1, 1, r'在 S 放一塊小軟木。解釋為何發出一個脈衝後，軟木會在不同時刻上下擺動多次。', r'A small cork is placed at S. Explain why, after one pulse is emitted, the cork moves up and down several times at different instants.',
      r'脈衝在兩塊障礙物之間多次反射，不同的反射脈衝（像與 S 的距離不同）在不同時刻回到 S。', r'The pulse is reflected many times between the barriers; reflected pulses from different images (at different distances from S) return to S at different times.', '1A')],
   **figs(fig_sq8))

# SQ9 易：正射
f, lam = 9.0, 1.6
sq(1, r'在水深均勻的水波槽中，頻率為 9.0 Hz、波長為 1.6 cm 的平面水波沿法線方向射向一塊直障礙物。',
   r'In a ripple tank of uniform depth, plane water waves of frequency 9.0 Hz and wavelength 1.6 cm travel along the normal towards a straight barrier.',
   [P(1, 1, r'描述反射波的傳播方向。', r'Describe the direction of travel of the reflected waves.',
      r'沿法線離開障礙物，即沿原路返回（與入射方向相反）。', r'Along the normal away from the barrier, i.e. back along the original path (opposite to the incident direction).', '1A'),
    P(2, 2, r'求反射波的速率。', r'Find the speed of the reflected waves.',
      r'反射波的波長及頻率不變，$v=f\lambda=9.0\times1.6$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(f * lam, 3),
      r'Wavelength and frequency unchanged: $v=f\lambda=9.0\times1.6$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(f * lam, 3), '1M+1A'),
    P(1, 1, r'若把振動器的頻率增至 18 Hz，反射波的波長變為多少？', r'If the frequency of the vibrator is increased to 18 Hz, what will the wavelength of the reflected waves become?',
      r'波速不變，$\lambda=\dfrac{%s}{18}=0.80$ cm' % sf(f * lam, 3), r'Speed unchanged: $\lambda=\dfrac{%s}{18}=0.80$ cm' % sf(f * lam, 3), '1A')])

# SQ10 中：直線脈衝
def fig_sq10(L):
    i = 30
    Lp = 6.0 * 0.5
    x0 = -1.0
    x1, y1 = x0 + Lp * cosd(i), Lp * sind(i)
    b = barrier(-2.2, 2.8)
    b += r'\draw[line width=1.4pt] (%.3f,0) -- (%.3f,%.3f) node[pos=0.62,below right,inner sep=2pt] {6.0 cm};' % (x0, x1, y1)
    b += angarc(x0, 0, 0, i, 0.6, r'30$^\circ$', labr=0.9)
    mx, my = x0 + 0.6 * (x1 - x0), 0.6 * y1
    b += ray(mx - 1.1 * sind(i), my + 1.1 * cosd(i), mx - 0.1 * sind(i), my + 0.1 * cosd(i), 'very thick')
    return PIC + b + END


v, Lp, i = 10.0, 6.0, 30
h = Lp * sind(i)
tt = h / (v * cosd(i))
sq(2, r'在水波槽中，一個直線脈衝以 10 cm s$^{-1}$ 的速率射向一塊直障礙物（俯視圖，不按比例）。脈衝長 6.0 cm，與障礙物成 30$^\circ$。在圖示時刻，脈衝的一端剛碰到障礙物。',
   r'In a ripple tank, a straight pulse travels at 10 cm s$^{-1}$ towards a straight barrier (top view, not to scale). The pulse is 6.0 cm long and makes 30$^\circ$ with the barrier. At the instant shown, one end of the pulse has just touched the barrier.',
   [P(1, 1, r'脈衝完全被反射後，與障礙物成多少度？', r'After the pulse is completely reflected, what angle does it make with the barrier?',
      r'30$^\circ$（向另一方向傾斜）', r'30$^\circ$ (tilted the other way)', '1A'),
    P(2, 2, r'求脈衝由圖示時刻至完全被反射所需的時間。', r'Find the time from the instant shown until the pulse is completely reflected.',
      r'另一端與障礙物相距 $6.0\sin30^\circ=3.0$ cm；傳播方向與法線成 30$^\circ$，所以要前進 $\dfrac{3.0}{\cos30^\circ}=%s$ cm \quad 1M\\$t=\dfrac{%s}{10}=%s$ s \quad 1A' % (sf(h / cosd(i), 3), sf(h / cosd(i), 3), sf(tt, 2)),
      r'The far end is $6.0\sin30^\circ=3.0$ cm from the barrier; the direction makes 30$^\circ$ with the normal, so it must travel $\dfrac{3.0}{\cos30^\circ}=%s$ cm \quad 1M\\$t=\dfrac{%s}{10}=%s$ s \quad 1A' % (sf(h / cosd(i), 3), sf(h / cosd(i), 3), sf(tt, 2)), '1M+1A'),
    P(2, 0, r'在圖上畫出脈衝剛好有一半被反射時的形狀。', r'On the figure, sketch the shape of the pulse when exactly half of it has been reflected.',
      r'呈「V」形：入射部分（3.0 cm）與反射部分（3.0 cm）在障礙物上相接 \quad 1\\兩部分與障礙物各成 30$^\circ$，對法線對稱 \quad 1',
      r'A "V" shape: incident part (3.0 cm) and reflected part (3.0 cm) meet at the barrier \quad 1\\Each part makes 30$^\circ$ with the barrier, symmetrical about the normal \quad 1', '1+1')],
   **figs(fig_sq10))
assert sf(tt, 2) == '0.35'

# SQ11 難：直接與反射脈衝的時間差
def fig_sq11(L):
    k = 0.4
    dS, dP, x = 5.0 * k, 3.0 * k, 6.0 * k
    b = barrier(-1.0, 3.4)
    b += r'\fill (0,%.3f) circle (1.8pt) node[above left,inner sep=2pt] {S}; \fill (%.3f,%.3f) circle (1.8pt) node[above right,inner sep=2pt] {P};' % (dS, x, dP)
    b += r'\draw[gray] (0,0) -- (0,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (dS, x, x, dP)
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (-0.35,0) -- (-0.35,%.3f) node[midway,left,font=\footnotesize] {5.0 cm};' % dS
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (%.3f,0) -- (%.3f,%.3f) node[midway,right,font=\footnotesize] {3.0 cm};' % (x + 0.3, x + 0.3, dP)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, dP, x + 0.4, dP)
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (0,%.3f) -- (%.3f,%.3f) node[midway,above,font=\footnotesize] {6.0 cm};' % (dS + 0.45, x, dS + 0.45)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (0,%.3f);' % (x, dP, x, dS + 0.55, dS, dS + 0.55)
    return PIC + b + END


dS, dP, x, v = 5.0, 3.0, 6.0, 25.0
SP = math.hypot(x, dS - dP)
IP = math.hypot(x, dS + dP)
dt = (IP - SP) / v
xr = x * dS / (dS + dP)
sq(3, r'點波源 S 與一塊直障礙物相距 5.0 cm。P 點與 S 在障礙物同一邊，與障礙物相距 3.0 cm，沿障礙物方向與 S 相距 6.0 cm（俯視圖，不按比例）。水波的波速為 25 cm s$^{-1}$。S 產生一個圓形脈衝。',
   r'A point source S is 5.0 cm from a straight barrier. Point P, on the same side of the barrier, is 3.0 cm from the barrier and 6.0 cm from S measured parallel to the barrier (top view, not to scale). The speed of the water waves is 25 cm s$^{-1}$. S produces a circular pulse.',
   [P(2, 3, r'求脈衝分別直接由 S 到達 P 及經障礙物反射到達 P 所走的路程。', r'Find the distances travelled by the pulse reaching P directly from S and by the pulse reaching P after reflection by the barrier.',
      r'直接：SP $=\sqrt{6.0^2+2.0^2}=%s$ cm \quad 1A\\反射：路程 = IP，I 在障礙物後 5.0 cm，IP $=\sqrt{6.0^2+8.0^2}=%s$ cm \quad 1A' % (sf(SP, 3), sf(IP, 3)),
      r'Direct: SP $=\sqrt{6.0^2+2.0^2}=%s$ cm \quad 1A\\Reflected: path = IP with I 5.0 cm behind the barrier, IP $=\sqrt{6.0^2+8.0^2}=%s$ cm \quad 1A' % (sf(SP, 3), sf(IP, 3)), '1A+1A'),
    P(1, 2, r'求兩個脈衝到達 P 的時間差。', r'Find the time interval between the arrivals of the two pulses at P.',
      r'$\Delta t=\dfrac{%s-%s}{25}=%s$ s' % (sf(IP, 3), sf(SP, 3), sf(dt, 2)), r'$\Delta t=\dfrac{%s-%s}{25}=%s$ s' % (sf(IP, 3), sf(SP, 3), sf(dt, 2)), '1A'),
    P(2, 2, r'反射到達 P 的那部分脈衝在障礙物上哪一點反射？求這點與 S 在障礙物上的垂足相距多遠。', r'At which point on the barrier is the part of the pulse reaching P reflected? Find its distance from the foot of the perpendicular from S to the barrier.',
      r'反射點是 IP 與障礙物的交點 \quad 1M\\由相似三角形：$x=6.0\times\dfrac{5.0}{5.0+3.0}=%s$ cm \quad 1A' % sf(xr, 3),
      r'The point is where IP crosses the barrier \quad 1M\\Similar triangles: $x=6.0\times\dfrac{5.0}{5.0+3.0}=%s$ cm \quad 1A' % sf(xr, 3), '1M+1A')],
   **figs(fig_sq11))

# SQ12 中：脈衝與障礙物相交
def fig_sq12(L):
    k = 0.45
    d = 4.0 * k
    b = barrier(-3.0, 3.0)
    b += r'\fill (0,%.3f) circle (1.8pt) node[above,inner sep=3pt] {S};' % d
    b += r'\draw[gray] (0,0) -- (0,%.3f);' % d
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (0.35,0) -- (0.35,%.3f) node[midway,right,font=\footnotesize] {4.0 cm};' % d
    b += r'\draw[gray] (0,%.3f) -- (0.45,%.3f);' % (d, d)
    return PIC + b + END


d0, v, t = 4.0, 16.0, 0.40
r_ = v * t
ch = 2 * math.sqrt(r_ ** 2 - d0 ** 2)
sq(2, r'在水波槽中，點波源 S 與一塊直障礙物相距 4.0 cm（俯視圖，不按比例）。S 在 $t=0$ 時產生一個圓形脈衝，脈衝以 16 cm s$^{-1}$ 的速率傳播。',
   r'In a ripple tank, a point source S is 4.0 cm from a straight barrier (top view, not to scale). S produces a circular pulse at $t=0$, which travels at 16 cm s$^{-1}$.',
   [P(1, 1, r'求 $t=0.40$ s 時脈衝的半徑。', r'Find the radius of the pulse at $t=0.40$ s.',
      r'$r=16\times0.40=%s$ cm' % sf(r_, 2), r'$r=16\times0.40=%s$ cm' % sf(r_, 2), '1A'),
    P(2, 2, r'求 $t=0.40$ s 時，脈衝與障礙物相交的兩點相距多遠。', r'Find the distance between the two points where the pulse meets the barrier at $t=0.40$ s.',
      r'半弦長 $=\sqrt{%s^2-4.0^2}=%s$ cm \quad 1M\\距離 $=%s$ cm \quad 1A' % (sf(r_, 2), sf(ch / 2, 3), sf(ch, 3)),
      r'Half-chord $=\sqrt{%s^2-4.0^2}=%s$ cm \quad 1M\\Distance $=%s$ cm \quad 1A' % (sf(r_, 2), sf(ch / 2, 3), sf(ch, 3)), '1M+1A'),
    P(2, 0, r'在圖上畫出 $t=0.40$ s 時脈衝的形狀（包括反射部分）。', r'On the figure, sketch the pulse at $t=0.40$ s, including the reflected part.',
      r'入射部分：以 S 為圓心、半徑 6.4 cm 的圓弧（障礙物前）\quad 1\\反射部分：以 I（障礙物後 4.0 cm）為圓心、半徑 6.4 cm 的圓弧，與入射部分在障礙物上相接 \quad 1',
      r'Incident part: arc centred on S with radius 6.4 cm (in front of the barrier) \quad 1\\Reflected part: arc centred on I (4.0 cm behind the barrier) with radius 6.4 cm, meeting the incident part at the barrier \quad 1', '1+1')],
   **figs(fig_sq12))

# SQ13 易：斜放障礙物
def fig_sq13(L):
    i, lam = 25, 0.42
    xs = xs_of(i, lam)
    ex = angarc(min(xs, key=lambda x: abs(x - 1.2)), 0, 0, i, 0.6, r'25$^\circ$', labr=0.95)
    ex += rayd(-2.4, 2.0, -90 + i, 1.1, 'very thick')
    b = refl_scene(i, lam, xs, W=3.0, H=2.3, rot=-15, extra=ex)
    return PIC + b + END


sq(1, r'下圖是水波槽的俯視圖。平面水波射向一塊斜放的直障礙物，入射波陣面與障礙物的夾角為 25$^\circ$。',
   r'The figure is a top view of a ripple tank. Plane water waves travel towards a straight barrier placed at an angle. The incident wavefronts make an angle of 25$^\circ$ with the barrier.',
   [P(1, 0, r'在圖上畫出障礙物在某一點的法線，並標示入射角 $i$。', r'On the figure, draw the normal to the barrier at a point and mark the angle of incidence $i$.',
      r'法線垂直於障礙物；$i$ 是箭咀（傳播方向）與法線的夾角。', r'The normal is perpendicular to the barrier; $i$ is the angle between the arrow (direction of travel) and the normal.', '1A'),
    P(1, 1, r'反射角是多少？', r'What is the angle of reflection?', r'25$^\circ$', r'25$^\circ$', '1A'),
    P(1, 0, r'在圖上用箭咀畫出反射波的傳播方向。', r'On the figure, draw an arrow showing the direction of travel of the reflected waves.',
      r'箭咀在法線另一邊，與法線成 25$^\circ$，指向離開障礙物。', r'Arrow on the other side of the normal, at 25$^\circ$ to it, pointing away from the barrier.', '1A')],
   fig=fig_sq13('zh'))

# SQ14 中：接觸點
f, sp, ang = 8.0, 3.0, 40
lam = sp * sind(ang)
v = f * lam
u = v / sind(ang)
sq(2, r'在水波槽中，頻率為 8.0 Hz 的平面水波斜射向一塊直障礙物，入射波陣面與障礙物的夾角為 40$^\circ$。沿障礙物量度，相鄰兩個入射波峰與障礙物接觸的位置相距 3.0 cm。',
   r'In a ripple tank, plane water waves of frequency 8.0 Hz strike a straight barrier obliquely. The incident wavefronts make 40$^\circ$ with the barrier. Measured along the barrier, the points where adjacent incident crests touch it are 3.0 cm apart.',
   [P(2, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
      r'$\lambda=3.0\sin40^\circ$ \quad 1M\\$=%s$ cm \quad 1A' % sf(lam, 3), r'$\lambda=3.0\sin40^\circ$ \quad 1M\\$=%s$ cm \quad 1A' % sf(lam, 3), '1M+1A'),
    P(1, 1, r'求水波的速率。', r'Find the speed of the water waves.',
      r'$v=f\lambda=8.0\times%s=%s$ cm s$^{-1}$' % (sf(lam, 3), sf(v, 3)), r'$v=f\lambda=8.0\times%s=%s$ cm s$^{-1}$' % (sf(lam, 3), sf(v, 3)), '1A'),
    P(2, 2, r'某一個波峰與障礙物的接觸點沿障礙物移動。求它的速率，並解釋為何這速率可以大於水波的速率。', r'The point where a particular crest touches the barrier moves along the barrier. Find its speed and explain why it can be greater than the wave speed.',
      r'每個週期接觸點移動 3.0 cm：速率 $=3.0\times8.0=%s$ cm s$^{-1}$ \quad 1A\\接觸點不是一個實際移動的物體／不傳遞能量，只是波峰與障礙物的交點，所以可比波速大 \quad 1' % sf(sp * f, 2),
      r'The point moves 3.0 cm each period: speed $=3.0\times8.0=%s$ cm s$^{-1}$ \quad 1A\\The contact point is not a moving object and carries no energy; it is only the intersection of the crest and the barrier, so it can move faster than the wave \quad 1' % sf(sp * f, 2), '1A+1')])

# SQ15 易：能量損失
sq(1, r'一名學生說：「水波被障礙物反射時，部分能量被障礙物吸收，所以反射波的波長較短。」',
   r'A student says, "When water waves are reflected by a barrier, some energy is absorbed by the barrier, so the reflected waves have a shorter wavelength."',
   [P(1, 1, r'能量損失令反射波的哪一個量減少？', r'Which quantity of the reflected waves is reduced by the loss of energy?',
      r'振幅。', r'The amplitude.', '1A'),
    P(2, 2, r'解釋為何反射波的波長不變。', r'Explain why the wavelength of the reflected waves is unchanged.',
      r'頻率由波源決定，反射後不變；水深相同，波速不變 \quad 1\\$\lambda=\dfrac{v}{f}$，所以波長不變；學生的說法錯誤 \quad 1',
      r'The frequency is set by the source and is unchanged; the depth is the same so the speed is unchanged \quad 1\\$\lambda=\dfrac{v}{f}$, so the wavelength is unchanged; the student is wrong \quad 1', '1+1')])

# SQ16 難：轉動障礙物
sq(3, r'平面水波沿固定方向傳播，射向一塊可以繞垂直軸轉動的直障礙物。起初，入射角為 25$^\circ$。之後把障礙物轉動 15$^\circ$，令入射角增大。',
   r'Plane water waves travel in a fixed direction towards a straight barrier that can be rotated about a vertical axis. Initially, the angle of incidence is 25$^\circ$. The barrier is then rotated through 15$^\circ$ so that the angle of incidence increases.',
   [P(1, 1, r'轉動後反射角是多少？', r'What is the angle of reflection after the rotation?', r'$25^\circ+15^\circ=40^\circ$', r'$25^\circ+15^\circ=40^\circ$', '1A'),
    P(2, 2, r'反射波的傳播方向轉動了多少度？', r'Through what angle does the direction of travel of the reflected waves turn?',
      r'原來入射與反射方向之間的偏轉角 $=180^\circ-2\times25^\circ=130^\circ$；之後 $=180^\circ-2\times40^\circ=100^\circ$ \quad 1M\\反射方向轉動了 $130^\circ-100^\circ=30^\circ$ \quad 1A',
      r'Deviation before $=180^\circ-2\times25^\circ=130^\circ$; after $=180^\circ-2\times40^\circ=100^\circ$ \quad 1M\\The reflected direction turns through $130^\circ-100^\circ=30^\circ$ \quad 1A', '1M+1A'),
    P(1, 1, r'若障礙物以每秒 5.0$^\circ$ 的穩定速率轉動，反射方向以甚麼速率轉動？', r'If the barrier rotates steadily at 5.0$^\circ$ per second, at what rate does the reflected direction turn?',
      r'每秒 10$^\circ$（為障礙物轉速的兩倍）', r'10$^\circ$ per second (twice the rate of the barrier)', '1A'),
    P(1, 1, r'轉動障礙物期間，反射波的波長有否改變？', r'Does the wavelength of the reflected waves change while the barrier is rotated?',
      r'不變（頻率及波速不變）。', r'No (frequency and speed are unchanged).', '1A')])

# SQ17 中：海浪與海堤
lam, T_, i = 40.0, 8.0, 60
v = lam / T_
spw = lam / sind(i)
sq(2, r'颱風吹襲時，波長 40 m、週期 8.0 s 的平面海浪以入射角 60$^\circ$ 射向一道筆直的海堤。',
   r'During a typhoon, plane sea waves of wavelength 40 m and period 8.0 s strike a straight sea wall at an angle of incidence of 60$^\circ$.',
   [P(1, 1, r'求海浪的速率。', r'Find the speed of the waves.', r'$v=\dfrac{40}{8.0}=5.0$ m s$^{-1}$', r'$v=\dfrac{40}{8.0}=5.0$ m s$^{-1}$', '1A'),
    P(2, 2, r'沿海堤量度，相鄰兩個波峰撞到海堤的位置相距多遠？', r'Measured along the wall, how far apart are the points where adjacent crests hit the wall?',
      r'波峰與海堤成 60$^\circ$，$d=\dfrac{\lambda}{\sin60^\circ}$ \quad 1M\\$=%s$ m \quad 1A' % sf(spw, 3), r'The crests make 60$^\circ$ with the wall, $d=\dfrac{\lambda}{\sin60^\circ}$ \quad 1M\\$=%s$ m \quad 1A' % sf(spw, 3), '1M+1A'),
    P(1, 1, r'站在海堤某一點的人，每隔多久看見一個入射波峰撞到身前的海堤？', r'A person standing at a point on the wall sees an incident crest hit the wall in front of him. How often does this happen?',
      r'每 8.0 s 一次（等於週期）。', r'Once every 8.0 s (equal to the period).', '1A')])

# SQ19 中：改錯
def fig_sq19(L):
    i, lam = 40, 0.5
    xs = xs_of(i, lam)
    b = refl_scene(i, lam, xs, W=3.2, H=2.5, ref=True, ref_i=20, ref_lam=0.32, beam=1.8, ref_style='thick,dashed')
    b += rayd(-2.6, 2.25, -90 + i, 1.1, 'very thick')
    return PIC + b + END


sq(2, r'平面水波射向一塊直障礙物，入射波陣面與障礙物的夾角為 40$^\circ$，波長為 1.5 cm。一名學生在下圖畫出入射波陣面（實線）及他認為的反射波陣面（虛線）。',
   r'Plane water waves of wavelength 1.5 cm strike a straight barrier, with the incident wavefronts making 40$^\circ$ with the barrier. A student draws the incident wavefronts (solid lines) and what he thinks are the reflected wavefronts (dashed lines) in the figure.',
   [P(2, 2, r'指出學生所畫的反射波陣面的兩處錯誤。', r'Point out two mistakes in the reflected wavefronts drawn by the student.',
      r'反射波陣面與障礙物的夾角不等於 40$^\circ$（反射角小於入射角）\quad 1\\反射波陣面的間距（波長）比入射波陣面的小 \quad 1',
      r'The reflected wavefronts do not make 40$^\circ$ with the barrier (angle of reflection smaller than angle of incidence) \quad 1\\The spacing (wavelength) of the reflected wavefronts is smaller than that of the incident ones \quad 1', '1+1'),
    P(2, 2, r'描述正確的反射波陣面。', r'Describe the correct reflected wavefronts.',
      r'與障礙物成 40$^\circ$（與入射波陣面向相反方向傾斜），由入射波陣面的接觸點畫起 \quad 1\\相鄰反射波陣面的垂直距離為 1.5 cm \quad 1',
      r'At 40$^\circ$ to the barrier (tilted the opposite way to the incident ones), starting from the contact points of the incident wavefronts \quad 1\\Perpendicular spacing 1.5 cm \quad 1', '1+1')],
   fig=fig_sq19('zh'))

# SQ18 易：圓形波
def fig_sq18(L):
    d = 0.9
    b = circ_scene(d, [0.4, 0.8, 1.2, 1.6, 2.0, 2.4], W=2.8, H=2.9, ref=False, S='S')
    b += r'\draw[gray] (0,0) -- (0,%.3f);' % d
    return PIC + b + END


sq(1, r'在水波槽中，點波源 S 與一塊直障礙物相距 1.5 cm，產生頻率為 12 Hz 的圓形水波。下圖顯示入射波峰（只畫到碰到障礙物為止），相鄰波峰相距 0.80 cm。',
   r'In a ripple tank, a point source S is 1.5 cm from a straight barrier and produces circular water waves of frequency 12 Hz. The figure shows the incident crests (drawn only up to the barrier); adjacent crests are 0.80 cm apart.',
   [P(1, 1, r'反射波好像由哪裏發出？', r'Where do the reflected waves appear to come from?',
      r'由障礙物後、與障礙物相距 1.5 cm 的一點（S 的像）發出，該點在 S 與障礙物的垂直線上。', r'From a point 1.5 cm behind the barrier (the image of S), on the perpendicular line from S to the barrier.', '1A'),
    P(1, 1, r'相鄰兩個反射波峰相距多遠？', r'How far apart are adjacent reflected crests?', r'0.80 cm', r'0.80 cm', '1A'),
    P(1, 1, r'求反射波的速率。', r'Find the speed of the reflected waves.', r'$v=12\times0.80=9.6$ cm s$^{-1}$', r'$v=12\times0.80=9.6$ cm s$^{-1}$', '1A')],
   fig=fig_sq18('zh'))

# SQ20 難：脈衝回聲量波速
def fig_sq20(L):
    D = 3.0
    b = r'\draw[fill=gray!40] (-2.2,0) rectangle (2.2,0.18); \node[below,font=\footnotesize] at (0,-0.05) {%s};' % tr(L, '直棒（振動器）', 'straight bar (vibrator)')
    b += r'\draw[line width=1.6pt] (-2.6,%.2f) -- (2.6,%.2f);' % (D, D)
    x = -2.55
    while x < 2.6:
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, D, x + 0.13, D + 0.18)
        x += 0.22
    b += r'\node[above,font=\footnotesize] at (0,%.2f) {%s};' % (D + 0.2, tr(L, '直障礙物', 'straight barrier'))
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.4,0.18) -- (2.4,%.2f) node[midway,right,font=\footnotesize] {30.0 cm};' % D
    return PIC + b + END


D, t = 30.0, 3.0
v = 2 * D / t
sq(3, r'一名學生想量度水波槽中水波的速率。他用一條直棒產生一個直線脈衝，直棒與一塊直障礙物平行，兩者相距 30.0 cm（俯視圖如下）。脈衝被障礙物反射，在發出後 3.0 s 回到直棒。',
   r'A student wants to measure the speed of water waves in a ripple tank. He uses a straight bar to produce a straight pulse. The bar is parallel to a straight barrier, 30.0 cm away (top view below). The pulse is reflected by the barrier and returns to the bar 3.0 s after it is produced.',
   [P(2, 2, r'求水波的速率。', r'Find the speed of the water waves.',
      r'脈衝來回共走 $2\times30.0=60.0$ cm \quad 1M\\$v=\dfrac{60.0}{3.0}=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2), r'The pulse travels $2\times30.0=60.0$ cm in total \quad 1M\\$v=\dfrac{60.0}{3.0}=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
    P(2, 2, r'若把障礙物轉動 20$^\circ$，反射脈衝的傳播方向與原來的反射方向相差多少度？說明脈衝回到直棒時有何不同。', r'If the barrier is rotated through 20$^\circ$, by how much does the direction of the reflected pulse differ from the original reflected direction? State how the pulse is different when it returns to the bar.',
      r'入射角變為 20$^\circ$，反射方向相差 40$^\circ$ \quad 1A\\反射脈衝與直棒不再平行（成 40$^\circ$），不會同時回到直棒各點 \quad 1',
      r'The angle of incidence becomes 20$^\circ$, so the reflected direction differs by 40$^\circ$ \quad 1A\\The reflected pulse is no longer parallel to the bar (it makes 40$^\circ$ with it) and does not reach all points of the bar at the same time \quad 1', '1A+1'),
    P(1, 1, r'把直棒改為以 8.0 Hz 連續振動（障礙物轉回原來位置），求反射波的波長。', r'The bar now vibrates continuously at 8.0 Hz (with the barrier back in its original position). Find the wavelength of the reflected waves.',
      r'$\lambda=\dfrac{%s}{8.0}=%s$ cm' % (sf(v, 2), sf(v / 8.0, 2)), r'$\lambda=\dfrac{%s}{8.0}=%s$ cm' % (sf(v, 2), sf(v / 8.0, 2)), '1A')],
   **figs(fig_sq20))

# =====================================================================
# 波的反射：短計算 S（13 題）
# =====================================================================
T = 'refl'

s(1, 2, 3, r'在水波槽中，頻率為 6.0 Hz 的平面水波被一塊直障礙物反射。量得反射波的波長為 2.5 cm。求入射波的速率。',
  r'In a ripple tank, plane water waves of frequency 6.0 Hz are reflected by a straight barrier. The wavelength of the reflected waves is found to be 2.5 cm. Find the speed of the incident waves.',
  r'反射不改變波長，入射波的波長 = 2.5 cm \quad 1M\\$v=f\lambda=6.0\times2.5=15$ cm s$^{-1}$ \quad 1A',
  r'Reflection does not change the wavelength, so the incident wavelength = 2.5 cm \quad 1M\\$v=f\lambda=6.0\times2.5=15$ cm s$^{-1}$ \quad 1A')

s(1, 2, 3, r'平面水波射向一塊直障礙物，入射波陣面與障礙物的夾角為 28$^\circ$。求反射波的傳播方向與障礙物的夾角。',
  r'Plane water waves travel towards a straight barrier. The incident wavefronts make an angle of 28$^\circ$ with the barrier. Find the angle between the direction of travel of the reflected waves and the barrier.',
  r'入射角 = 28$^\circ$ = 反射角 \quad 1M\\所求夾角 $=90^\circ-28^\circ=62^\circ$ \quad 1A',
  r'Angle of incidence = 28$^\circ$ = angle of reflection \quad 1M\\Required angle $=90^\circ-28^\circ=62^\circ$ \quad 1A')

d0, v = 6.0, 15.0
s(2, 2, 3, r'在水波槽中，點波源 S 與一塊直障礙物相距 6.0 cm。S 產生一個圓形脈衝，脈衝以 15 cm s$^{-1}$ 的速率傳播。求反射脈衝回到 S 所需的時間。',
  r'In a ripple tank, a point source S is 6.0 cm from a straight barrier. S produces a circular pulse that travels at 15 cm s$^{-1}$. Find the time taken for the reflected pulse to return to S.',
  r'反射脈衝好像由像 I 發出，SI $=2\times6.0=12$ cm \quad 1M\\$t=\dfrac{12}{15}=0.80$ s \quad 1A',
  r'The reflected pulse appears to come from the image I, SI $=2\times6.0=12$ cm \quad 1M\\$t=\dfrac{12}{15}=0.80$ s \quad 1A')

s(1, 2, 3, r'波長 8.0 m 的海浪以 2.0 m s$^{-1}$ 的速率射向一道筆直的防波堤，然後被反射。求反射海浪的週期。',
  r'Sea waves of wavelength 8.0 m travel at 2.0 m s$^{-1}$ towards a straight breakwater and are reflected. Find the period of the reflected waves.',
  r'$T=\dfrac{\lambda}{v}=\dfrac{8.0}{2.0}$ \quad 1M\\$=4.0$ s（反射不改變週期）\quad 1A',
  r'$T=\dfrac{\lambda}{v}=\dfrac{8.0}{2.0}$ \quad 1M\\$=4.0$ s (reflection does not change the period) \quad 1A')

s(1, 2, 3, r'平面水波以入射角 25$^\circ$ 射向一塊直障礙物。求水波的傳播方向在反射時轉了多少度。',
  r'Plane water waves strike a straight barrier at an angle of incidence of 25$^\circ$. Find the angle through which the direction of travel turns on reflection.',
  r'反射角 = 25$^\circ$ \quad 1M\\轉了 $180^\circ-2\times25^\circ=130^\circ$ \quad 1A',
  r'Angle of reflection = 25$^\circ$ \quad 1M\\The direction turns through $180^\circ-2\times25^\circ=130^\circ$ \quad 1A')

lam, i = 1.8, 35
spc = lam / sind(i)
s(2, 2, 3, r'波長為 1.8 cm 的平面水波以入射角 35$^\circ$ 射向一塊直障礙物。求沿障礙物量度，相鄰兩個波峰與障礙物接觸的位置之間的距離。',
  r'Plane water waves of wavelength 1.8 cm strike a straight barrier at an angle of incidence of 35$^\circ$. Find the distance, measured along the barrier, between the points where adjacent crests touch the barrier.',
  r'波峰與障礙物成 35$^\circ$，$d=\dfrac{\lambda}{\sin35^\circ}=\dfrac{1.8}{\sin35^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(spc, 3),
  r'The crests make 35$^\circ$ with the barrier, $d=\dfrac{\lambda}{\sin35^\circ}=\dfrac{1.8}{\sin35^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(spc, 3))

v, a = 14.0, 40
u = v / sind(a)
s(2, 2, 3, r'波速為 14 cm s$^{-1}$ 的平面水波斜射向一塊直障礙物，入射波陣面與障礙物的夾角為 40$^\circ$。求某一個波峰與障礙物的接觸點沿障礙物移動的速率。',
  r'Plane water waves of speed 14 cm s$^{-1}$ strike a straight barrier obliquely, with the incident wavefronts making 40$^\circ$ with the barrier. Find the speed at which the point where a particular crest touches the barrier moves along the barrier.',
  r'$u=\dfrac{v}{\sin40^\circ}=\dfrac{14}{\sin40^\circ}$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(u, 3),
  r'$u=\dfrac{v}{\sin40^\circ}=\dfrac{14}{\sin40^\circ}$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(u, 3))

s(2, 2, 3, r'水波槽一角由兩塊互相垂直的直障礙物 X 和 Y 圍成。平面水波以入射角 25$^\circ$ 射向 X，反射後射向 Y。求水波在 Y 的反射角，並描述被 Y 反射後的傳播方向。',
  r'A corner of a ripple tank is formed by two straight barriers X and Y perpendicular to each other. Plane water waves strike X at an angle of incidence of 25$^\circ$ and then travel towards Y. Find the angle of reflection at Y and describe the direction of travel after reflection by Y.',
  r'在 Y 的入射角 $=90^\circ-25^\circ=65^\circ$ = 反射角 \quad 1A\\被 Y 反射後，傳播方向與最初方向平行而相反 \quad 1A',
  r'Angle of incidence at Y $=90^\circ-25^\circ=65^\circ$ = angle of reflection \quad 1A\\After reflection by Y the waves travel parallel but opposite to the original direction \quad 1A')

dS, dP, v = 3.0, 7.0, 25.0
t_d = (dP - dS) / v
t_r = (dP + dS) / v
s(2, 3, 4, r'點波源 S 與一塊直障礙物相距 3.0 cm。P 點在通過 S 並垂直於障礙物的直線上，在 S 背向障礙物的一邊，與障礙物相距 7.0 cm。水波的速率為 25 cm s$^{-1}$。S 產生一個脈衝，求直接到達 P 的脈衝與反射後到達 P 的脈衝的時間差。',
  r'A point source S is 3.0 cm from a straight barrier. Point P lies on the line through S perpendicular to the barrier, on the side of S away from the barrier, 7.0 cm from the barrier. The speed of the water waves is 25 cm s$^{-1}$. S produces a pulse. Find the time interval between the arrival at P of the direct pulse and that of the reflected pulse.',
  r'直接路程 $=7.0-3.0=4.0$ cm；反射路程 = IP $=3.0+7.0=10.0$ cm \quad 1M\\時間：$\dfrac{4.0}{25}=0.16$ s，$\dfrac{10.0}{25}=0.40$ s \quad 1M\\時間差 $=%s$ s \quad 1A' % sf(t_r - t_d, 2),
  r'Direct path $=7.0-3.0=4.0$ cm; reflected path = IP $=3.0+7.0=10.0$ cm \quad 1M\\Times: $\dfrac{4.0}{25}=0.16$ s, $\dfrac{10.0}{25}=0.40$ s \quad 1M\\Interval $=%s$ s \quad 1A' % sf(t_r - t_d, 2))

lam, i = 1.5, 40
spn = lam / cosd(i)
s(2, 2, 3, r'波長為 1.5 cm 的平面水波以入射角 40$^\circ$ 射向一塊直障礙物。在任一時刻，相鄰兩個反射波峰與一條垂直於障礙物的直線相交，求兩交點之間的距離。',
  r'Plane water waves of wavelength 1.5 cm strike a straight barrier at an angle of incidence of 40$^\circ$. At any instant, two adjacent reflected crests cross a line perpendicular to the barrier. Find the distance between the two crossing points.',
  r'反射方向與這直線成 40$^\circ$：$d=\dfrac{\lambda}{\cos40^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(spn, 3),
  r'The reflected direction makes 40$^\circ$ with this line: $d=\dfrac{\lambda}{\cos40^\circ}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(spn, 3))

a, b_, v = 3.5, 1.5, 12.5
d2 = 2 * (a + b_)
s(3, 3, 4, r'點波源 S 在兩塊互相平行的直障礙物 X 和 Y 之間，與 X 相距 3.5 cm，與 Y 相距 1.5 cm。水波的速率為 12.5 cm s$^{-1}$。S 產生一個脈衝，部分脈衝先被 X 反射，再被 Y 反射。求這部分脈衝經過 S 所需的時間。',
  r'A point source S is between two parallel straight barriers X and Y, 3.5 cm from X and 1.5 cm from Y. The speed of the water waves is 12.5 cm s$^{-1}$. S produces a pulse. Part of the pulse is reflected first by X and then by Y. Find the time taken for this part to pass through S.',
  r'X 的像在 X 後 3.5 cm，與 Y 相距 $3.5+3.5+1.5=8.5$ cm；它在 Y 的像在 Y 後 8.5 cm \quad 1M\\這像與 S 相距 $8.5+1.5=%s$ cm \quad 1A\\$t=\dfrac{%s}{12.5}=%s$ s \quad 1A' % (sf(d2, 2), sf(d2, 2), sf(d2 / v, 2)),
  r'The image in X is 3.5 cm behind X, i.e. $3.5+3.5+1.5=8.5$ cm from Y; its image in Y is 8.5 cm behind Y \quad 1M\\This image is $8.5+1.5=%s$ cm from S \quad 1A\\$t=\dfrac{%s}{12.5}=%s$ s \quad 1A' % (sf(d2, 2), sf(d2, 2), sf(d2 / v, 2)))

d0, v, t = 2.5, 12.0, 0.50
r_ = v * t
ch = 2 * math.sqrt(r_ ** 2 - d0 ** 2)
s(3, 3, 4, r'點波源 S 與一塊直障礙物相距 2.5 cm。S 在 $t=0$ 時產生一個圓形脈衝，速率為 12 cm s$^{-1}$。求 $t=0.50$ s 時，脈衝的入射部分與反射部分在障礙物上的兩個相接點之間的距離。',
  r'A point source S is 2.5 cm from a straight barrier. S produces a circular pulse at $t=0$, travelling at 12 cm s$^{-1}$. Find the distance between the two points on the barrier where the incident and reflected parts of the pulse meet at $t=0.50$ s.',
  r'$r=12\times0.50=6.0$ cm \quad 1A\\半弦長 $=\sqrt{6.0^2-2.5^2}=%s$ cm \quad 1M\\距離 $=%s$ cm \quad 1A' % (sf(ch / 2, 3), sf(ch, 3)),
  r'$r=12\times0.50=6.0$ cm \quad 1A\\Half-chord $=\sqrt{6.0^2-2.5^2}=%s$ cm \quad 1M\\Distance $=%s$ cm \quad 1A' % (sf(ch / 2, 3), sf(ch, 3)))

dw, i = 4.0, 50
adv = dw * tand(i)
s(3, 2, 3, r'一條水道兩邊是兩道相距 4.0 m 的平行筆直牆壁。平面水波以入射角 50$^\circ$ 射向其中一道牆，之後在兩道牆之間來回反射。求先後兩次反射（一次在每道牆）的反射位置沿水道方向相距多遠。（只考慮水波傳播方向的中心線。）',
  r'A channel is bounded by two parallel straight walls 4.0 m apart. Plane water waves strike one wall at an angle of incidence of 50$^\circ$ and are then reflected back and forth. Find the distance along the channel between two successive points of reflection (one on each wall). (Consider only the central line of the direction of travel.)',
  r'傳播方向與法線成 50$^\circ$，橫越 4.0 m 時沿水道前進 $4.0\tan50^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(adv, 3),
  r'The direction makes 50$^\circ$ with the normal; crossing 4.0 m it advances $4.0\tan50^\circ$ along the channel \quad 1M\\$=%s$ m \quad 1A' % sf(adv, 3))

# =====================================================================
# 波的折射（MC 17、SQ 10、S 7）
# =====================================================================
T = 'refr'


def labs(L):
    return tr(L, '深水', 'deep'), tr(L, '淺水', 'shallow')


# ---------------- MC 易 ----------------
def fig_r1(L):
    a, b = labs(L)
    return PIC + refr_scene(0, 0.6, 0.38, W=2.6, H1=1.6, H2=1.6, c=0.25, arrows=True, ax=-1.2, lab1=a, lab2=b) + END


mc(1, r'下圖是水波槽的俯視圖。平面水波沿垂直於交界的方向由深水區傳入淺水區。下列哪一個量在兩個區域中相同？',
   r'The figure is a top view of a ripple tank. Plane water waves travel from a deep region into a shallow region perpendicular to the boundary. Which of the following quantities is the same in both regions?',
   ('頻率', 'frequency'), [(('波長', 'wavelength'), '淺水區的波長較短', 'the wavelength is shorter in the shallow region'),
                          (('波速', 'wave speed'), '淺水區的波速較低', 'the speed is lower in the shallow region'),
                          (('相鄰波陣面的距離', 'distance between adjacent wavefronts'), '相鄰波陣面的距離即波長，淺水區較短', 'this is the wavelength, which is shorter in the shallow region')],
   r'頻率由振動器決定，水波進入淺水區時頻率不變；波速減少，所以波長減少。',
   r'The frequency is set by the vibrator and does not change when the waves enter the shallow region; the speed decreases, so the wavelength decreases.',
   **figs(fig_r1))


def fig_r2(L):
    b = refr_scene(30, 0.62, 0.4, W=2.8, H1=1.7, H2=1.7, arrows=True, ax=-0.6, shade=False, lab1='X', lab2='Y')
    return PIC + b + END


mc(1, r'下圖是水波槽的俯視圖，平面水波由區域 X 傳入區域 Y。兩個區域的水深不同。下列哪一項是正確的？',
   r'The figure is a top view of a ripple tank. Plane water waves travel from region X into region Y. The two regions have different depths. Which of the following is correct?',
   ('區域 Y 的水較淺。', 'Region Y is shallower.'),
   [(('水波在區域 Y 的波速較高。', 'The waves travel faster in region Y.'), 'Y 的波長較短，頻率相同，所以波速較低', 'Y has a shorter wavelength at the same frequency, so the speed is lower'),
    (('水波在區域 Y 的頻率較低。', 'The frequency of the waves is lower in region Y.'), '頻率不變', 'the frequency is unchanged'),
    (('水波進入 Y 時偏離法線。', 'The waves bend away from the normal on entering Y.'), '由圖可見傳播方向偏向法線', 'the figure shows the waves bending towards the normal')],
   r'Y 的波陣面較密，波長較短。頻率不變，$v=f\lambda$，所以 Y 的波速較低，即 Y 的水較淺；水波偏向法線。',
   r'The wavefronts in Y are closer together, so the wavelength is shorter. The frequency is unchanged and $v=f\lambda$, so the speed in Y is lower, i.e. Y is shallower; the waves bend towards the normal.',
   fig=fig_r2('zh'))

f, l2 = 7.5, 1.6
mc(1, r'在水波槽中，振動器以 7.5 Hz 的頻率產生平面水波，水波由深水區傳入淺水區。淺水區的波長為 1.6 cm。水波在淺水區的速率是多少？',
   r'In a ripple tank, a vibrator produces plane water waves of frequency 7.5 Hz, which travel from a deep region into a shallow region. The wavelength in the shallow region is 1.6 cm. What is the speed of the waves in the shallow region?',
   sf(f * l2, 2) + r' cm s$^{-1}$', [(sf(f / l2, 3) + r' cm s$^{-1}$', '用 $f/\\lambda$ 計算', '$f/\\lambda$ is used'),
                                    (sf(l2 / f, 2) + r' cm s$^{-1}$', '用 $\\lambda/f$ 計算', '$\\lambda/f$ is used'),
                                    (sf(f * l2 * 1.5, 2) + r' cm s$^{-1}$', '誤以為進入淺水區後頻率增加', 'the frequency is wrongly assumed to increase in the shallow region')],
   r'頻率不變：$v=f\lambda=7.5\times1.6=12$ cm s$^{-1}$。', r'The frequency is unchanged: $v=f\lambda=7.5\times1.6=12$ cm s$^{-1}$.')

mc(1, r'平面水波斜射向深水區與淺水區的交界。為何水波的傳播方向在交界改變？',
   r'Plane water waves strike the boundary between a deep region and a shallow region obliquely. Why does the direction of travel change at the boundary?',
   ('同一波陣面上先進入淺水區的部分先減慢，令波陣面轉向', 'The part of a wavefront entering the shallow region first slows down first, so the wavefront turns.'),
   [(('水波的頻率在淺水區減少', 'The frequency of the waves decreases in the shallow region.'), '頻率不變', 'the frequency does not change'),
    (('水波被交界反射', 'The waves are reflected by the boundary.'), '反射不會令水波進入淺水區後轉向', 'reflection does not explain the turning of waves that enter the shallow region'),
    (('水波在淺水區的振幅較大', 'The amplitude of the waves is larger in the shallow region.'), '振幅與傳播方向無關', 'the amplitude does not affect the direction of travel')],
   r'斜射時，波陣面的一端先到達淺水區並先減慢，另一端仍以較高速率前進，所以波陣面轉向，傳播方向偏向法線。',
   r'With oblique incidence one end of a wavefront reaches the shallow region and slows down first while the other end still moves faster, so the wavefront turns and the direction bends towards the normal.')

mc(1, r'平面水波以斜角由淺水區傳入深水區。下列哪些陳述是正確的？\\(1) 水波偏離法線。\\(2) 水波的波長增加。\\(3) 水波的速率減少。',
   r'Plane water waves travel obliquely from a shallow region into a deep region. Which of the following statements are correct?\\(1) The waves bend away from the normal.\\(2) The wavelength of the waves increases.\\(3) The speed of the waves decreases.',
   st('12'), [st('1'), st('2'), st('123')],
   r'深水區波速較高，所以 (3) 錯；頻率不變，波長增加；波速增加時水波偏離法線。',
   r'Waves travel faster in deep water, so (3) is wrong; the frequency is unchanged, so the wavelength increases; with a higher speed the waves bend away from the normal.')

# ---------------- MC 中 ----------------
i1, r1_ = 55, 35
l1 = 1.8
l2 = l1 * sind(r1_) / sind(i1)


def fig_r6(L):
    a, b = labs(L)
    lam1, lam2 = 0.6, 0.6 * sind(r1_) / sind(i1)
    W = 3.0
    sc = refr_scene(i1, lam1, lam2, W=W, H1=1.8, H2=1.8, c=0.0, lab1=a, lab2=b)
    # 在某接觸點標示角度
    x0 = min([k * lam1 / sind(i1) for k in range(-10, 10)], key=lambda x: abs(x - 0.45))
    sc += angarc(x0, 0, 0, i1, 0.55, r'55$^\circ$', labr=0.85)
    sc += angarc(x0, 0, 180, 180 + r1_, 0.55, r'35$^\circ$', labr=0.9)
    return PIC + sc + END


mc(2, r'下圖是水波槽的俯視圖，平面水波由深水區傳入淺水區（圖中只畫出波陣面）。深水區的波陣面與交界成 55$^\circ$，淺水區的波陣面與交界成 35$^\circ$。深水區的波長為 1.8 cm。淺水區的波長是多少？',
   r'The figure is a top view of a ripple tank. Plane water waves travel from a deep region into a shallow region (only the wavefronts are shown). In the deep region the wavefronts make 55$^\circ$ with the boundary; in the shallow region they make 35$^\circ$. The wavelength in the deep region is 1.8 cm. What is the wavelength in the shallow region?',
   sf(l2, 3) + ' cm', [(sf(l1 * sind(i1) / sind(r1_), 3) + ' cm', '比例倒轉', 'the ratio is inverted'),
                       (sf(l1 * r1_ / i1, 3) + ' cm', '用角度之比代替正弦之比', 'the ratio of the angles is used instead of the ratio of their sines'),
                       (sf(l1 * tand(r1_) / tand(i1), 3) + ' cm', '用了正切之比', 'the ratio of tangents is used')],
   r'波陣面與交界的夾角等於傳播方向與法線的夾角。$\dfrac{\lambda_2}{\lambda_1}=\dfrac{\sin35^\circ}{\sin55^\circ}$，$\lambda_2=1.8\times\dfrac{\sin35^\circ}{\sin55^\circ}=%s$ cm。' % sf(l2, 3),
   r'The angle between a wavefront and the boundary equals the angle between the direction of travel and the normal. $\dfrac{\lambda_2}{\lambda_1}=\dfrac{\sin35^\circ}{\sin55^\circ}$, $\lambda_2=1.8\times\dfrac{\sin35^\circ}{\sin55^\circ}=%s$ cm.' % sf(l2, 3),
   **figs(fig_r6))


def pan_band(lam2=0.45, **kw):
    W = 1.35
    b = refr_scene(30, 0.3, lam2, W=W, H1=0.75, H2=1.55, band=0.6, shade='out', **kw)
    b += rayd(-1.25, 0.68, -60, 0.55, 'thick')
    return r'\begin{scope}[shift={(%.3f,1.55)}]%s\end{scope}' % (W, b)


mcfig(2, r'在水波槽的底部放了兩塊玻璃片，令兩塊玻璃片上方的水較淺，中間留下一條深水帶（灰色部分為淺水區）。平面水波由上方的淺水區斜射入深水帶，再進入下方的淺水區（俯視圖，箭咀表示入射方向）。哪一幅圖最能顯示水波槽內的波陣面？',
      r'Two glass plates are placed on the bottom of a ripple tank so that the water above them is shallow, leaving a deep strip between them (grey: shallow regions). Plane water waves travel obliquely from the upper shallow region into the deep strip and then into the lower shallow region (top view; the arrow shows the incident direction). Which diagram best shows the wavefronts in the tank?',
      (pan_band(), '', ''),
      [(pan_band(lam2=0.2), '在深水帶中波長應較長，並偏離法線；圖中波長變短並偏向法線', 'in the deep strip the wavelength should be longer with the waves bending away from the normal; here it is shorter and bends towards the normal'),
       (pan_band(lam2=0.3), '深水帶中波速較高，波長應較長並偏離法線；圖中水波在深水帶中的波長及傳播方向都沒有改變', 'the speed is higher in the deep strip, so the wavelength should be longer and the waves should bend away from the normal; here neither the wavelength nor the direction changes in the strip'),
       (pan_band(r3=asind(sind(30) * 0.45 / 0.3), lam3=0.45), '再進入淺水區後，波速減少，波長應變回原來的較短值，傳播方向應回復與原來相同；圖中水波保持深水帶的波長及方向', 'on entering the lower shallow region the speed decreases, so the wavelength should return to the original shorter value and the direction to the original one; here the waves keep the wavelength and direction of the deep strip')],
      r'進入深水帶：波速增加，波長增加，偏離法線；再進入淺水區：回到原來的波長及原來的傳播方向。',
      r'Entering the deep strip: speed and wavelength increase and the waves bend away from the normal; entering the lower shallow region: the original wavelength and the original direction are restored.',
      3.0, 2.5)

l1, l2, i = 2.0, 1.4, 40
r_ = asind(sind(i) * l2 / l1)
mc(2, r'波長為 2.0 cm 的平面水波以入射角 40$^\circ$ 由深水區射入淺水區，淺水區的波長為 1.4 cm。折射角是多少？',
   r'Plane water waves of wavelength 2.0 cm travel from a deep region into a shallow region at an angle of incidence of 40$^\circ$. The wavelength in the shallow region is 1.4 cm. What is the angle of refraction?',
   r1(r_) + r'$^\circ$', [(r1(asind(sind(i) * l1 / l2)) + r'$^\circ$', '比例倒轉', 'the ratio is inverted'),
                          (r1(i * l2 / l1) + r'$^\circ$', '把角度直接乘以波長之比', 'the angle itself is multiplied by the ratio of wavelengths'),
                          (r1(90 - r_) + r'$^\circ$', '求得的是折射波陣面與法線的夾角', 'the angle between the refracted wavefronts and the normal is found')],
   r'$\dfrac{\sin r}{\sin40^\circ}=\dfrac{\lambda_2}{\lambda_1}=\dfrac{1.4}{2.0}$，$\sin r=0.7\sin40^\circ$，$r=%s^\circ$。' % r1(r_),
   r'$\dfrac{\sin r}{\sin40^\circ}=\dfrac{\lambda_2}{\lambda_1}=\dfrac{1.4}{2.0}$, $\sin r=0.7\sin40^\circ$, $r=%s^\circ$.' % r1(r_))

mc(2, r'在水波槽中，平面水波以斜角由深水區傳入淺水區。若把振動器的頻率提高（水深不變），下列哪些陳述是正確的？\\(1) 兩個區域的波長都減少。\\(2) 深水區波長與淺水區波長之比不變。\\(3) 折射角不變。',
   r'In a ripple tank, plane water waves travel obliquely from a deep region into a shallow region. If the frequency of the vibrator is increased (depths unchanged), which of the following statements are correct?\\(1) The wavelengths in both regions decrease.\\(2) The ratio of the wavelength in the deep region to that in the shallow region is unchanged.\\(3) The angle of refraction is unchanged.',
   st('123'), [st('1'), st('12'), st('13')],
   r'波速只取決於水深，不變。(1) $\lambda=\dfrac{v}{f}$，兩區波長都減少。(2) $\dfrac{\lambda_1}{\lambda_2}=\dfrac{v_1}{v_2}$ 不變。(3) $\dfrac{\sin i}{\sin r}=\dfrac{v_1}{v_2}$ 不變，入射角不變，所以折射角不變。',
   r'The speeds depend only on the depths and are unchanged. (1) $\lambda=\dfrac{v}{f}$ decreases in both regions. (2) $\dfrac{\lambda_1}{\lambda_2}=\dfrac{v_1}{v_2}$ is unchanged. (3) $\dfrac{\sin i}{\sin r}=\dfrac{v_1}{v_2}$ is unchanged, so with the same angle of incidence the angle of refraction is unchanged.')


def fig_r_grid(L):
    a, b = labs(L)
    g = 0.4
    s_ = r'\fill[gray!18] (-2.4,-2.8) rectangle (2.4,0);'
    s_ += r'\draw[step=%.2f,gray!45,very thin] (-2.4,-2.8) grid (2.4,3.6);' % g
    for y in (0.0, 1.6, 3.2, -1.2, -2.4):
        s_ += r'\draw[thick] (-2.4,%.2f) -- (2.4,%.2f);' % (y, y)
    s_ += r'\draw (-2.4,-2.8) rectangle (2.4,3.6);'
    s_ += rayd(-1.6, 3.5, -90, 0.95, 'very thick')
    s_ += r'\node[fill=white,inner sep=1.5pt,anchor=north east] at (2.35,3.55) {%s};' % a
    s_ += r'\node[fill=gray!18,inner sep=1.5pt,anchor=south east] at (2.35,-2.75) {%s};' % b
    s_ += r'\node[left,font=\footnotesize] at (-2.45,0) {%s};' % tr(L, '交界', 'boundary')
    s_ += r'\node[below,font=\footnotesize] at (0,-2.85) {%s};' % tr(L, '每小格邊長 0.50 cm', 'side of each small square = 0.50 cm')
    return PIC + s_ + END


f = 10.0
l2 = 3 * 0.5
mc(2, r'下圖是水波槽的俯視圖，畫在方格上。頻率為 10 Hz 的平面水波由深水區垂直於交界傳入淺水區，實線表示波峰。每小格的邊長代表 0.50 cm。水波在淺水區的速率是多少？',
   r'The figure is a top view of a ripple tank drawn on a square grid. Plane water waves of frequency 10 Hz travel from a deep region into a shallow region perpendicular to the boundary. The solid lines are crests. The side of each small square represents 0.50 cm. What is the speed of the waves in the shallow region?',
   sf(f * l2, 2) + r' cm s$^{-1}$', [(sf(f * 4 * 0.5, 2) + r' cm s$^{-1}$', '用了深水區的波長（4 格）', 'the wavelength in the deep region (4 squares) is used'),
                                    (sf(f * 3, 2) + r' cm s$^{-1}$', '把 3 小格當作 3 cm', '3 squares are taken as 3 cm'),
                                    (sf(f * 0.5, 2) + r' cm s$^{-1}$', '把一小格當作波長', 'one square is taken as the wavelength')],
   r'淺水區相鄰波峰相距 3 格 $=3\times0.50=1.5$ cm。$v=f\lambda=10\times1.5=15$ cm s$^{-1}$。',
   r'In the shallow region adjacent crests are 3 squares $=3\times0.50=1.5$ cm apart. $v=f\lambda=10\times1.5=15$ cm s$^{-1}$.',
   **figs(fig_r_grid))

mc(2, r'海浪在遠離岸邊的深水處斜向傳向一段平直的沙灘。接近沙灘時，海浪的波峰變得差不多與岸線平行。下列哪一項是最佳的解釋？',
   r'Far from the shore, sea waves travel obliquely towards a straight beach. Near the beach the crests become almost parallel to the shoreline. Which of the following is the best explanation?',
   ('海水愈近岸愈淺，海浪減慢，傳播方向逐漸偏向法線', 'The water becomes shallower towards the shore, so the waves slow down and bend gradually towards the normal.'),
   [(('海浪被沙灘反射', 'The waves are reflected by the beach.'), '反射令海浪離開沙灘，不會令波峰變得與岸線平行', 'reflection sends waves away from the beach and does not make the crests parallel to it'),
    (('海浪近岸時頻率減少', 'The frequency of the waves decreases near the shore.'), '頻率不變', 'the frequency does not change'),
    (('風令近岸的海浪轉向', 'The wind turns the waves near the shore.'), '與風無關；這是折射現象', 'this is refraction, not an effect of wind')],
   r'近岸水深逐漸減少，海浪波速減少，傳播方向不斷偏向法線（即垂直於岸線），所以波峰轉至差不多與岸線平行。',
   r'Near the shore the depth decreases gradually, the speed decreases and the direction keeps bending towards the normal (perpendicular to the shore), so the crests turn almost parallel to the shoreline.')

mc(2, r'在水波槽中，槽底的一部分放了一塊玻璃片，形成淺水區。平面水波以斜角由深水區傳入淺水區。若在水波槽中加入更多水，令兩區的水都更深（玻璃片仍在水下），水波在交界的傳播方向改變會怎樣？',
   r'In a ripple tank, a glass plate on part of the bottom forms a shallow region. Plane water waves travel obliquely from the deep region into the shallow region. If more water is added so that both regions become deeper (the plate remains under water), how does the change in direction of the waves at the boundary change?',
   ('變小', 'It becomes smaller.'),
   [(('變大', 'It becomes larger.'), '兩區水深的差別相對變小，波速之比更接近 1', 'the depths become relatively more alike, so the ratio of speeds is closer to 1'),
    (('不變', 'It is unchanged.'), '波速之比改變了', 'the ratio of speeds has changed'),
    (('水波會被交界完全反射', 'The waves are totally reflected at the boundary.'), '由深水入淺水不會發生全反射', 'waves going from deep into shallow water cannot be totally reflected')],
   r'加水後兩區水深都增加，玻璃片的厚度相對水深變小，兩區波速的差別減少，$\dfrac{v_1}{v_2}$ 更接近 1，所以折射角更接近入射角，方向改變變小。',
   r'After adding water both depths increase and the thickness of the plate becomes relatively smaller, so the speeds in the two regions become more alike. $\dfrac{v_1}{v_2}$ is closer to 1, the angle of refraction is closer to the angle of incidence, and the change in direction is smaller.')

f, l2, w = 10.0, 2.0, 6.0
v2 = f * l2
mc(2, r'頻率為 10 Hz 的平面水波垂直於交界進入一條闊 6.0 cm 的淺水帶，淺水帶內的波長為 2.0 cm。一個波峰橫越淺水帶需時多少？',
   r'Plane water waves of frequency 10 Hz enter a shallow strip 6.0 cm wide perpendicular to its boundary. The wavelength in the strip is 2.0 cm. How long does a crest take to cross the strip?',
   sf(w / v2, 2) + ' s', [(sf(w / (f / l2), 2) + ' s', '把波速算成 $f/\\lambda$', 'the speed is taken as $f/\\lambda$'),
                         (sf(w / l2, 2) + ' s', '把波長數目當作時間', 'the number of wavelengths is taken as the time'),
                         (sf(w / v2 / 2, 2) + ' s', '以為波峰走了一半距離', 'only half the width is used')],
   r'$v=f\lambda=10\times2.0=20$ cm s$^{-1}$，$t=\dfrac{6.0}{20}=0.30$ s（相等於 3 個週期）。',
   r'$v=f\lambda=10\times2.0=20$ cm s$^{-1}$, $t=\dfrac{6.0}{20}=0.30$ s (equal to 3 periods).')

# ---------------- MC 難 ----------------
ls, ld = 1.2, 1.8
ic = asind(ls / ld)
mc(3, r'在水波槽中，平面水波由淺水區斜射向深水區。淺水區的波長為 1.2 cm，深水區的波長為 1.8 cm。入射角最大可以是多少，水波仍能進入深水區？',
   r'In a ripple tank, plane water waves travel obliquely from a shallow region towards a deep region. The wavelength is 1.2 cm in the shallow region and 1.8 cm in the deep region. What is the largest angle of incidence for which the waves can still enter the deep region?',
   r1(ic) + r'$^\circ$', [(r1(90 - ic) + r'$^\circ$', '取了臨界角的餘角', 'the complement of the critical angle is taken'),
                          (r1(math.degrees(math.atan(ls / ld))) + r'$^\circ$', '用了 $\\tan$', '$\\tan$ is used'),
                          (r1(90 * ls / ld) + r'$^\circ$', '把 90$^\\circ$ 乘以波長之比', '90$^\\circ$ is multiplied by the ratio of wavelengths')],
   r'折射角達 90$^\circ$ 時：$\sin i_c=\dfrac{\lambda_\text{淺}}{\lambda_\text{深}}=\dfrac{1.2}{1.8}$，$i_c=%s^\circ$。入射角大於此值時，水波在交界全部反射。' % r1(ic),
   r'When the angle of refraction reaches 90$^\circ$: $\sin i_c=\dfrac{\lambda_\text{shallow}}{\lambda_\text{deep}}=\dfrac{1.2}{1.8}$, $i_c=%s^\circ$. For larger angles of incidence the waves are totally reflected at the boundary.' % r1(ic))


def fig_r_h2(L):
    b = refr_scene(35, 0.62, 0.42, W=2.8, H1=1.6, H2=1.6, arrows=False, shade=False, lab1='X', lab2='Y')
    return PIC + b + END


mc(3, r'下圖是水波槽某處的俯視圖，顯示平面水波在兩個水深不同的區域 X 和 Y 的波陣面（沒有標示傳播方向）。下列哪些陳述必定正確？\\(1) Y 的水較淺。\\(2) 水波由 X 傳向 Y。\\(3) 水波在 X 和 Y 的頻率相同。',
   r'The figure is a top view of part of a ripple tank, showing the wavefronts of plane water waves in two regions X and Y of different depths (the direction of travel is not shown). Which of the following statements must be correct?\\(1) Y is shallower.\\(2) The waves travel from X to Y.\\(3) The waves have the same frequency in X and Y.',
   st('13'), [st('1'), st('12'), st('123')],
   r'(1) Y 的波長較短，頻率相同，所以波速較低，水較淺。(3) 頻率在兩區相同。(2) 單憑波陣面不能判斷傳播方向：水波由 Y 傳向 X 也會得出相同的波陣面圖樣。',
   r'(1) Y has the shorter wavelength at the same frequency, so the speed is lower and Y is shallower. (3) The frequency is the same in both regions. (2) The wavefronts alone cannot show the direction: waves travelling from Y to X would give the same pattern.',
   fig=fig_r_h2('zh'))

f, i, r_, l2 = 5.0, 30, 20, 2.0
l1 = l2 * sind(i) / sind(r_)
v1 = f * l1
mc(3, r'頻率為 5.0 Hz 的平面水波以入射角 30$^\circ$ 由深水區射入淺水區，折射角為 20$^\circ$。淺水區的波長為 2.0 cm。水波在深水區的速率是多少？',
   r'Plane water waves of frequency 5.0 Hz travel from a deep region into a shallow region at an angle of incidence of 30$^\circ$. The angle of refraction is 20$^\circ$. The wavelength in the shallow region is 2.0 cm. What is the speed of the waves in the deep region?',
   sf(v1, 3) + r' cm s$^{-1}$', [(sf(f * l2, 3) + r' cm s$^{-1}$', '求得的是淺水區的速率', 'the speed in the shallow region is found'),
                                (sf(f * l2 * sind(r_) / sind(i), 3) + r' cm s$^{-1}$', '正弦之比倒轉', 'the ratio of sines is inverted'),
                                (sf(f * l2 * 30 / 20, 3) + r' cm s$^{-1}$', '用角度之比代替正弦之比', 'the ratio of angles is used instead of the ratio of sines')],
   r'$\lambda_1=\lambda_2\dfrac{\sin30^\circ}{\sin20^\circ}=2.0\times\dfrac{\sin30^\circ}{\sin20^\circ}=%s$ cm；$v_1=f\lambda_1=5.0\times%s=%s$ cm s$^{-1}$。' % (sf(l1, 3), sf(l1, 3), sf(v1, 3)),
   r'$\lambda_1=\lambda_2\dfrac{\sin30^\circ}{\sin20^\circ}=2.0\times\dfrac{\sin30^\circ}{\sin20^\circ}=%s$ cm; $v_1=f\lambda_1=5.0\times%s=%s$ cm s$^{-1}$.' % (sf(l1, 3), sf(l1, 3), sf(v1, 3)))

i, k = 60, 0.6
r_ = asind(k * sind(i))
dev = i - r_
mc(3, r'平面水波以入射角 60$^\circ$ 由深水區射入淺水區，淺水區的波長是深水區的 0.60 倍。水波的傳播方向在交界轉了多少度？',
   r'Plane water waves travel from a deep region into a shallow region at an angle of incidence of 60$^\circ$. The wavelength in the shallow region is 0.60 times that in the deep region. Through what angle does the direction of travel turn at the boundary?',
   r1(dev) + r'$^\circ$', [(r1(r_) + r'$^\circ$', '求得的是折射角', 'the angle of refraction is found instead'),
                           (r1(60 * 0.4) + r'$^\circ$', '把 60$^\\circ$ 乘以 0.40', '60$^\\circ$ is multiplied by 0.40'),
                           (r1(90 - r_) + r'$^\circ$', '求得的是折射方向與交界的夾角', 'the angle between the refracted direction and the boundary is found')],
   r'$\sin r=0.60\sin60^\circ$，$r=%s^\circ$。方向轉了 $60^\circ-%s^\circ=%s^\circ$。' % (sf(r_, 3), sf(r_, 3), r1(dev)),
   r'$\sin r=0.60\sin60^\circ$, $r=%s^\circ$. The direction turns through $60^\circ-%s^\circ=%s^\circ$.' % (sf(r_, 3), sf(r_, 3), r1(dev)))

# ---------------- 折射 SQ（10 題） ----------------
T = 'refr'


def fig_rsq1(L):
    a, b = labs(L)
    g = 0.4
    s_ = r'\fill[gray!18] (-2.4,-2.4) rectangle (2.4,0);'
    s_ += r'\draw[step=%.2f,gray!45,very thin] (-2.4,-2.4) grid (2.4,2.4);' % g
    for y in (0.4, 2.0):
        s_ += r'\draw[thick] (-2.4,%.2f) -- (2.4,%.2f);' % (y, y)
    s_ += r'\draw[thick,dashed] (-2.4,0) -- (2.4,0);'
    s_ += r'\draw (-2.4,-2.4) rectangle (2.4,2.4);'
    s_ += rayd(-1.6, 2.3, -90, 0.95, 'very thick')
    s_ += r'\node[fill=white,inner sep=1.5pt,anchor=north east] at (2.35,2.35) {%s};' % a
    s_ += r'\node[fill=gray!18,inner sep=1.5pt,anchor=south east] at (2.35,-2.35) {%s};' % b
    s_ += r'\node[below,font=\footnotesize] at (0,-2.45) {%s};' % tr(L, '每小格邊長 0.50 cm', 'side of each small square = 0.50 cm')
    return PIC + s_ + END


f = 8.0
l1 = 4 * 0.5
l2 = 0.6 * l1
sq(1, r'下圖是水波槽的俯視圖，畫在方格上。頻率為 8.0 Hz 的平面水波由深水區垂直於交界（虛線）傳向淺水區，實線表示深水區的波峰。每小格的邊長代表 0.50 cm。水波在淺水區的波長是深水區的 0.60 倍。',
   r'The figure is a top view of a ripple tank drawn on a square grid. Plane water waves of frequency 8.0 Hz travel from a deep region towards a shallow region perpendicular to the boundary (dashed line). The solid lines are crests in the deep region. The side of each small square represents 0.50 cm. The wavelength in the shallow region is 0.60 times that in the deep region.',
   [P(2, 1, r'求淺水區的波長，並在圖上畫出淺水區的三個波峰。', r'Find the wavelength in the shallow region and draw three crests in the shallow region on the figure.',
      r'深水區 $\lambda=4\times0.50=2.0$ cm，淺水區 $\lambda=0.60\times2.0=%s$ cm（2.4 格）\quad 1A\\波峰與交界平行，間距 2.4 格；第一個波峰在交界下 $0.75\times2.4=1.8$ 格（深水區最低的波峰在交界上 1 格，即四分一個波長；交界下最近的波峰已越過交界四分三個週期）\quad 1' % sf(l2, 2),
      r'Deep: $\lambda=4\times0.50=2.0$ cm; shallow: $\lambda=0.60\times2.0=%s$ cm (2.4 squares) \quad 1A\\Crests parallel to the boundary, 2.4 squares apart; the first one $0.75\times2.4=1.8$ squares below the boundary (the lowest deep crest is 1 square, a quarter wavelength, above it; the nearest crest below crossed the boundary three quarters of a period ago) \quad 1' % sf(l2, 2), '1A+1'),
    P(1, 1, r'解釋為何水波在淺水區的頻率與深水區的相同。', r'Explain why the frequency in the shallow region is the same as in the deep region.',
      r'頻率由振動器決定；交界每秒接收多少個波峰便要送出多少個波峰，所以頻率不變。', r'The frequency is set by the vibrator; as many crests leave the boundary each second as arrive at it, so the frequency is unchanged.', '1'),
    P(1, 1, r'求水波在淺水區的速率。', r'Find the speed of the waves in the shallow region.',
      r'$v=8.0\times%s=%s$ cm s$^{-1}$' % (sf(l2, 2), sf(f * l2, 3)), r'$v=8.0\times%s=%s$ cm s$^{-1}$' % (sf(l2, 2), sf(f * l2, 3)), '1A')],
   **figs(fig_rsq1))


def fig_rsq2(L):
    a, b = labs(L)
    i, lam1 = 40, 0.6
    sc = refr_scene(i, lam1, lam1 * 2 / 3, W=3.0, H1=1.9, H2=1.9, show2=False, lab1=a, lab2=b)
    x0 = min([k * lam1 / sind(i) for k in range(-10, 10)], key=lambda x: abs(x - 0.5))
    sc += angarc(x0, 0, 0, i, 0.55, r'40$^\circ$', labr=0.85)
    sc += rayd(-2.6, 1.75, -90 + i, 1.1, 'very thick')
    return PIC + sc + END


i, l1, l2 = 40, 1.5, 1.0
r_ = asind(sind(i) * l2 / l1)
sq(2, r'下圖是水波槽的俯視圖。平面水波由深水區斜射入淺水區，深水區的波陣面與交界（虛線）成 40$^\circ$，圖中只畫出深水區的波陣面。深水區的波長為 1.5 cm，淺水區的波長為 1.0 cm。',
   r'The figure is a top view of a ripple tank. Plane water waves travel obliquely from a deep region into a shallow region. In the deep region the wavefronts make 40$^\circ$ with the boundary (dashed line); only the wavefronts in the deep region are shown. The wavelength is 1.5 cm in the deep region and 1.0 cm in the shallow region.',
   [P(2, 2, r'求折射角。', r'Find the angle of refraction.',
      r'$\dfrac{\sin r}{\sin40^\circ}=\dfrac{1.0}{1.5}$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), r'$\dfrac{\sin r}{\sin40^\circ}=\dfrac{1.0}{1.5}$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), '1M+1A'),
    P(2, 0, r'在圖上畫出淺水區的三個波陣面，並用箭咀標示水波在淺水區的傳播方向。', r'On the figure, draw three wavefronts in the shallow region and mark the direction of travel in the shallow region with an arrow.',
      r'波陣面與交界成約 %s$^\circ$，與深水區的波陣面在交界上相接 \quad 1\\間距較小（1.0 cm）；箭咀垂直於波陣面，比入射方向更接近法線 \quad 1' % r1(r_),
      r'Wavefronts at about %s$^\circ$ to the boundary, joining the deep-region wavefronts at the boundary \quad 1\\Smaller spacing (1.0 cm); arrow perpendicular to them, closer to the normal than the incident direction \quad 1' % r1(r_), '1+1'),
    P(2, 2, r'解釋為何水波在交界改變傳播方向。', r'Explain why the waves change direction at the boundary.',
      r'水波在淺水區的速率較低 \quad 1\\每個波陣面的一端先進入淺水區並先減慢，另一端仍以較高速率前進，所以波陣面轉向 \quad 1',
      r'The waves travel more slowly in the shallow region \quad 1\\One end of each wavefront enters the shallow region and slows down first while the other end still moves faster, so the wavefront turns \quad 1', '1+1')],
   **figs(fig_rsq2))


def fig_rtab(L):
    rows = [(tr(L, '區域', 'Region'), [tr(L, '深水', 'deep'), tr(L, '淺水', 'shallow')]),
            (tr(L, '6 個相鄰波峰的總距離', 'distance across 6 adjacent crests'), ['7.5 cm', '5.0 cm'])]
    cw, hw, rh = 2.0, 5.4, 0.6
    W = hw + 2 * cw
    b = r'\draw (0,0) rectangle (%.2f,%.2f); \draw (0,%.2f) -- (%.2f,%.2f);' % (W, -2 * rh, -rh, W, -rh)
    for c in range(2):
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (hw + c * cw, hw + c * cw, -2 * rh)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v_ in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v_)
    return PIC + b + END


f = 10.0
ld, ls = 7.5 / 5, 5.0 / 5
sq(2, r'一名學生用頻率為 10 Hz 的振動器在水波槽中產生平面水波，水波由深水區垂直於交界傳入淺水區。他用頻閃燈凝住圖樣，量度兩個區域中 6 個相鄰波峰之間的總距離，結果如下表。',
   r'A student uses a vibrator of frequency 10 Hz to produce plane water waves in a ripple tank. The waves travel from a deep region into a shallow region perpendicular to the boundary. With the pattern frozen by a stroboscope, he measures the distance across 6 adjacent crests in each region. The results are shown in the table.',
   [P(2, 2, r'求水波在兩個區域的波長。', r'Find the wavelength in each region.',
      r'6 個波峰有 5 個波長 \quad 1M\\深水：$\dfrac{7.5}{5}=1.5$ cm；淺水：$\dfrac{5.0}{5}=1.0$ cm \quad 1A',
      r'6 crests span 5 wavelengths \quad 1M\\Deep: $\dfrac{7.5}{5}=1.5$ cm; shallow: $\dfrac{5.0}{5}=1.0$ cm \quad 1A', '1M+1A'),
    P(1, 1, r'求水波在兩個區域的速率。', r'Find the speed of the waves in each region.',
      r'深水 $10\times1.5=15$ cm s$^{-1}$；淺水 $10\times1.0=10$ cm s$^{-1}$', r'Deep $10\times1.5=15$ cm s$^{-1}$; shallow $10\times1.0=10$ cm s$^{-1}$', '1A'),
    P(1, 1, r'為何量度 6 個波峰的總距離，而不是只量度兩個相鄰波峰之間的距離？', r'Why does he measure across 6 crests instead of between two adjacent crests only?',
      r'量度較長的距離可減少百分誤差（得出較準確的平均波長）。', r'Measuring a longer distance reduces the percentage error (gives a more accurate average wavelength).', '1')],
   **figs(fig_rtab))

sq(1, r'在水波槽中，平面水波由深水區傳入淺水區。',
   r'In a ripple tank, plane water waves travel from a deep region into a shallow region.',
   [P(1, 1, r'水波的哪一個量在兩區中保持不變？', r'Which quantity of the waves stays the same in both regions?', r'頻率', r'Frequency', '1A'),
    P(1, 1, r'水波在淺水區的速率比在深水區的高還是低？', r'Is the speed of the waves in the shallow region higher or lower than in the deep region?', r'較低', r'Lower', '1A'),
    P(1, 1, r'若水波沿垂直於交界的方向傳播，進入淺水區後傳播方向會否改變？', r'If the waves travel perpendicular to the boundary, does their direction change on entering the shallow region?',
      r'不會改變（但波長變短）。', r'No (but the wavelength becomes shorter).', '1A')])


def fig_rsq5(L):
    a, b = labs(L)
    sc = refr_scene(35, 0.55, 0.36, W=3.0, H1=1.6, H2=3.0, band=1.3, show2=False, lab1=a, lab2=b, lab3=a)
    sc += rayd(-2.6, 1.45, -55, 1.0, 'very thick')
    return PIC + sc + END


sq(2, r'下圖是水波槽的俯視圖。槽底中間放了一塊長方形玻璃片，形成一條淺水帶（灰色），兩旁是水深相同的深水區。平面水波由上方的深水區斜射入淺水帶。圖中只畫出上方深水區的波陣面。水波在淺水帶的波長是深水區的 0.65 倍。',
   r'The figure is a top view of a ripple tank. A rectangular glass plate in the middle forms a shallow strip (grey), with deep regions of the same depth on both sides. Plane water waves travel obliquely from the upper deep region into the shallow strip. Only the wavefronts in the upper deep region are shown. The wavelength in the strip is 0.65 times that in the deep regions.',
   [P(2, 0, r'在圖上畫出淺水帶內及下方深水區的波陣面。', r'On the figure, draw the wavefronts in the shallow strip and in the lower deep region.',
      r'淺水帶：波陣面間距較小（0.65 倍），偏向法線，與上方的波陣面在交界相接 \quad 1\\下方深水區：間距與上方相同，方向與上方波陣面平行 \quad 1',
      r'Strip: smaller spacing (0.65 times), bent towards the normal, joining the upper wavefronts at the boundary \quad 1\\Lower deep region: same spacing as the upper region, parallel to the upper wavefronts \quad 1', '1+1'),
    P(1, 1, r'比較水波離開淺水帶後的傳播方向與射入前的傳播方向。', r'Compare the direction of travel after the waves leave the strip with that before they enter it.',
      r'互相平行（方向相同），但路線向旁移了。', r'Parallel (the same direction), but the path is shifted sideways.', '1A'),
    P(1, 1, r'解釋為何下方深水區的波長與上方深水區的相同。', r'Explain why the wavelength in the lower deep region is the same as in the upper deep region.',
      r'兩區水深相同，波速相同；頻率不變，所以 $\lambda=\dfrac{v}{f}$ 相同。', r'Both regions have the same depth, so the same speed; the frequency is unchanged, so $\lambda=\dfrac{v}{f}$ is the same.', '1')],
   **figs(fig_rsq5))

T_, vd, vs, i = 10.0, 15.0, 6.0, 40
r_ = asind(sind(i) * vs / vd)
sq(3, r'週期為 10 s 的平面海浪在深海中以 15 m s$^{-1}$ 的速率傳向一段平直的海岸。在近岸的淺水區，海浪的速率減至 6.0 m s$^{-1}$。假設深水與淺水之間有一條與海岸平行的清楚交界。',
   r'Plane sea waves of period 10 s travel at 15 m s$^{-1}$ in deep water towards a straight coast. In the shallow water near the coast the speed drops to 6.0 m s$^{-1}$. Assume there is a sharp boundary parallel to the coast between the deep and shallow water.',
   [P(2, 2, r'求海浪在深水及淺水中的波長。', r'Find the wavelength of the waves in deep and in shallow water.',
      r'$\lambda=vT$ \quad 1M\\深水 $15\times10=150$ m；淺水 $6.0\times10=60$ m \quad 1A', r'$\lambda=vT$ \quad 1M\\Deep $15\times10=150$ m; shallow $6.0\times10=60$ m \quad 1A', '1M+1A'),
    P(2, 2, r'海浪在深水中的傳播方向與交界的法線成 40$^\circ$。求海浪在淺水中的傳播方向與法線的夾角。', r'In deep water the direction of travel makes 40$^\circ$ with the normal to the boundary. Find the angle between the direction of travel in shallow water and the normal.',
      r'$\sin r=\dfrac{6.0}{15}\sin40^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), r'$\sin r=\dfrac{6.0}{15}\sin40^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), '1M+1A'),
    P(2, 2, r'實際上海水愈近岸愈淺。解釋為何海浪到達岸邊時，波峰差不多與海岸平行。', r'In reality the water becomes gradually shallower towards the coast. Explain why the crests are almost parallel to the coast when the waves reach it.',
      r'愈近岸水愈淺，海浪的速率不斷減少 \quad 1\\傳播方向不斷偏向法線（垂直於海岸），所以波峰轉至差不多與海岸平行 \quad 1',
      r'The water gets shallower towards the coast, so the speed keeps decreasing \quad 1\\The direction keeps bending towards the normal (perpendicular to the coast), so the crests turn almost parallel to it \quad 1', '1+1')])


def fig_rsq7(L):
    a, b = labs(L)
    sc = refr_scene(35, 0.6, 0.38, r=55, W=3.0, H1=1.8, H2=1.8, arrows=True, ax=-0.3, lab1=a, lab2=b)
    return PIC + sc + END


sq(2, r'平面水波由深水區斜射入淺水區。一名學生畫出下圖表示兩區的波陣面及傳播方向。',
   r'Plane water waves travel obliquely from a deep region into a shallow region. A student draws the figure below to show the wavefronts and directions of travel in the two regions.',
   [P(2, 2, r'指出圖中兩處錯誤。', r'Point out two mistakes in the figure.',
      r'淺水區的傳播方向偏離法線，應偏向法線 \quad 1\\淺水區的波陣面與深水區的波陣面在交界上接不上（應在交界相接）\quad 1',
      r'In the shallow region the direction bends away from the normal; it should bend towards it \quad 1\\The wavefronts in the shallow region do not join those in the deep region at the boundary (they should meet there) \quad 1', '1+1'),
    P(1, 1, r'圖中哪一個特徵是正確的？', r'Which feature of the figure is correct?',
      r'淺水區的波長（波陣面間距）較深水區的短。', r'The wavelength (wavefront spacing) in the shallow region is shorter than in the deep region.', '1A')],
   **figs(fig_rsq7))

sq(1, r'在水波槽實驗中，老師在槽底一側放了一塊玻璃片，然後在槽上方用燈照射，把水波的圖樣投射到槽下的白紙上。',
   r'In a ripple tank experiment, a teacher places a glass plate on one side of the bottom of the tank. A lamp above the tank projects the wave pattern onto white paper below.',
   [P(1, 1, r'放玻璃片的作用是甚麼？', r'What is the purpose of the glass plate?',
      r'令玻璃片上方的水變淺，形成淺水區。', r'To make the water above it shallower, forming a shallow region.', '1A'),
    P(1, 1, r'白紙上看見玻璃片上方的亮紋之間的距離比其他地方的大還是小？', r'On the paper, is the distance between bright lines above the glass plate larger or smaller than elsewhere?',
      r'較小（淺水區波長較短）。', r'Smaller (shorter wavelength in the shallow region).', '1A'),
    P(1, 1, r'為何波峰在白紙上呈現為亮紋？', r'Why do the crests appear as bright lines on the paper?',
      r'波峰像凸透鏡，把光會聚到白紙上。', r'Each crest acts like a convex lens and converges the light onto the paper.', '1A')])

ls, ld, i = 1.2, 2.0, 25
r_ = asind(sind(i) * ld / ls)
ic = asind(ls / ld)
sq(2, r'在水波槽中，平面水波由淺水區斜射入深水區。淺水區的波長為 1.2 cm，深水區的波長為 2.0 cm。',
   r'In a ripple tank, plane water waves travel obliquely from a shallow region into a deep region. The wavelength is 1.2 cm in the shallow region and 2.0 cm in the deep region.',
   [P(1, 1, r'水波進入深水區時偏向還是偏離法線？', r'Do the waves bend towards or away from the normal on entering the deep region?', r'偏離法線', r'Away from the normal', '1A'),
    P(2, 2, r'若入射角為 25$^\circ$，求折射角。', r'If the angle of incidence is 25$^\circ$, find the angle of refraction.',
      r'$\sin r=\dfrac{2.0}{1.2}\sin25^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), r'$\sin r=\dfrac{2.0}{1.2}\sin25^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3), '1M+1A'),
    P(2, 2, r'入射角最大可以是多少，水波仍能進入深水區？', r'What is the largest angle of incidence for which the waves can still enter the deep region?',
      r'折射角 = 90$^\circ$：$\sin i_c=\dfrac{1.2}{2.0}$ \quad 1M\\$i_c=%s^\circ$ \quad 1A' % sf(ic, 3), r'Angle of refraction = 90$^\circ$: $\sin i_c=\dfrac{1.2}{2.0}$ \quad 1M\\$i_c=%s^\circ$ \quad 1A' % sf(ic, 3), '1M+1A')])


def fig_rsq10(L):
    i, r_ = 50, 30
    lam1 = 0.62
    lam2 = lam1 * sind(r_) / sind(i)
    sc = refr_scene(i, lam1, lam2, W=3.0, H1=1.8, H2=1.8, shade=False, lab1='X', lab2='Y')
    x0 = min([k * lam1 / sind(i) for k in range(-10, 10)], key=lambda x: abs(x - 0.4))
    sc += angarc(x0, 0, 0, i, 0.55, r'50$^\circ$', labr=0.85)
    sc += angarc(x0, 0, 180, 180 + r_, 0.55, r'30$^\circ$', labr=0.9)
    sc += rayd(-2.6, 1.6, -90 + i, 1.0, 'very thick')
    return PIC + sc + END


f, lx = 12.0, 1.8
ratio = sind(50) / sind(30)
ly = lx / ratio
vy = f * ly
sq(3, r'下圖是水波槽某處的俯視圖。頻率為 12 Hz 的平面水波由區域 X 傳入區域 Y（箭咀表示在 X 的傳播方向）。在 X 中，波陣面與交界成 50$^\circ$；在 Y 中，波陣面與交界成 30$^\circ$。X 的波長為 1.8 cm。',
   r'The figure is a top view of part of a ripple tank. Plane water waves of frequency 12 Hz travel from region X into region Y (the arrow shows the direction in X). In X the wavefronts make 50$^\circ$ with the boundary; in Y they make 30$^\circ$. The wavelength in X is 1.8 cm.',
   [P(1, 1, r'哪一個區域的水較淺？說明理由。', r'Which region is shallower? Give a reason.',
      r'Y；水波在 Y 偏向法線（波陣面間距較小），即波速較低。', r'Y; the waves bend towards the normal in Y (smaller spacing), i.e. lower speed.', '1A'),
    P(2, 2, r'求水波在 X 和 Y 的速率之比 $v_X : v_Y$。', r'Find the ratio of speeds $v_X : v_Y$.',
      r'$\dfrac{v_X}{v_Y}=\dfrac{\sin50^\circ}{\sin30^\circ}$ \quad 1M\\$=%s$（即 %s : 1）\quad 1A' % (sf(ratio, 3), sf(ratio, 3)), r'$\dfrac{v_X}{v_Y}=\dfrac{\sin50^\circ}{\sin30^\circ}$ \quad 1M\\$=%s$ (i.e. %s : 1) \quad 1A' % (sf(ratio, 3), sf(ratio, 3)), '1M+1A'),
    P(2, 2, r'求水波在 Y 的速率。', r'Find the speed of the waves in Y.',
      r'$v_X=12\times1.8=21.6$ cm s$^{-1}$ \quad 1M\\$v_Y=\dfrac{21.6}{%s}=%s$ cm s$^{-1}$ \quad 1A' % (sf(ratio, 3), sf(vy, 3)), r'$v_X=12\times1.8=21.6$ cm s$^{-1}$ \quad 1M\\$v_Y=\dfrac{21.6}{%s}=%s$ cm s$^{-1}$ \quad 1A' % (sf(ratio, 3), sf(vy, 3)), '1M+1A')],
   **figs(fig_rsq10))

# ---------------- 折射 S（7 題） ----------------
s(1, 2, 3, r'在水波槽中，頻率為 12 Hz 的平面水波進入淺水區，淺水區的波長為 1.25 cm。求水波在淺水區的速率。',
  r'In a ripple tank, plane water waves of frequency 12 Hz enter a shallow region, where the wavelength is 1.25 cm. Find the speed of the waves in the shallow region.',
  r'$v=f\lambda=12\times1.25$ \quad 1M\\$=15$ cm s$^{-1}$ \quad 1A', r'$v=f\lambda=12\times1.25$ \quad 1M\\$=15$ cm s$^{-1}$ \quad 1A')

s(1, 2, 3, r'水波在深水區的速率為 24 cm s$^{-1}$、波長為 2.7 cm；在淺水區的速率為 16 cm s$^{-1}$。求水波在淺水區的波長。',
  r'Water waves have a speed of 24 cm s$^{-1}$ and a wavelength of 2.7 cm in a deep region, and a speed of 16 cm s$^{-1}$ in a shallow region. Find the wavelength in the shallow region.',
  r'頻率不變：$\dfrac{\lambda_2}{\lambda_1}=\dfrac{v_2}{v_1}$，$\lambda_2=2.7\times\dfrac{16}{24}$ \quad 1M\\$=1.8$ cm \quad 1A',
  r'The frequency is unchanged: $\dfrac{\lambda_2}{\lambda_1}=\dfrac{v_2}{v_1}$, $\lambda_2=2.7\times\dfrac{16}{24}$ \quad 1M\\$=1.8$ cm \quad 1A')

i, l1, l2 = 45, 2.0, 1.3
r_ = asind(sind(i) * l2 / l1)
s(2, 2, 3, r'波長為 2.0 cm 的平面水波以入射角 45$^\circ$ 由深水區射入淺水區，淺水區的波長為 1.3 cm。求折射角。',
  r'Plane water waves of wavelength 2.0 cm travel from a deep region into a shallow region at an angle of incidence of 45$^\circ$. The wavelength in the shallow region is 1.3 cm. Find the angle of refraction.',
  r'$\dfrac{\sin r}{\sin45^\circ}=\dfrac{1.3}{2.0}$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3),
  r'$\dfrac{\sin r}{\sin45^\circ}=\dfrac{1.3}{2.0}$ \quad 1M\\$r=%s^\circ$ \quad 1A' % sf(r_, 3))

v1 = 18.0
v2 = v1 * sind(40) / sind(60)
s(2, 2, 3, r'平面水波由區域 P 傳入區域 Q。在 P 中波陣面與交界成 60$^\circ$，在 Q 中波陣面與交界成 40$^\circ$。水波在 P 的速率為 18 cm s$^{-1}$，求水波在 Q 的速率。',
  r'Plane water waves travel from region P into region Q. The wavefronts make 60$^\circ$ with the boundary in P and 40$^\circ$ in Q. The speed in P is 18 cm s$^{-1}$. Find the speed in Q.',
  r'$\dfrac{v_Q}{v_P}=\dfrac{\sin40^\circ}{\sin60^\circ}$ \quad 1M\\$v_Q=%s$ cm s$^{-1}$ \quad 1A' % sf(v2, 3),
  r'$\dfrac{v_Q}{v_P}=\dfrac{\sin40^\circ}{\sin60^\circ}$ \quad 1M\\$v_Q=%s$ cm s$^{-1}$ \quad 1A' % sf(v2, 3))

f, l2, w = 8.0, 1.5, 4.5
t = w / (f * l2)
s(2, 2, 3, r'頻率為 8.0 Hz 的平面水波垂直於交界進入一條闊 4.5 cm 的淺水帶，淺水帶內的波長為 1.5 cm。求一個波峰橫越淺水帶所需的時間。',
  r'Plane water waves of frequency 8.0 Hz enter a shallow strip 4.5 cm wide perpendicular to its boundary. The wavelength in the strip is 1.5 cm. Find the time for a crest to cross the strip.',
  r'$v=8.0\times1.5=12$ cm s$^{-1}$ \quad 1M\\$t=\dfrac{4.5}{12}=%s$ s \quad 1A' % sf(t, 2),
  r'$v=8.0\times1.5=12$ cm s$^{-1}$ \quad 1M\\$t=\dfrac{4.5}{12}=%s$ s \quad 1A' % sf(t, 2))

ls, ld = 1.5, 2.4
ic = asind(ls / ld)
s(3, 2, 3, r'平面水波由淺水區斜射向深水區。淺水區的波長為 1.5 cm，深水區的波長為 2.4 cm。求入射角的最大值，令水波仍能進入深水區。',
  r'Plane water waves travel obliquely from a shallow region towards a deep region. The wavelength is 1.5 cm in the shallow region and 2.4 cm in the deep region. Find the largest angle of incidence for which the waves can still enter the deep region.',
  r'折射角 = 90$^\circ$：$\sin i_c=\dfrac{1.5}{2.4}$ \quad 1M\\$i_c=%s^\circ$ \quad 1A' % sf(ic, 3),
  r'Angle of refraction = 90$^\circ$: $\sin i_c=\dfrac{1.5}{2.4}$ \quad 1M\\$i_c=%s^\circ$ \quad 1A' % sf(ic, 3))

i, k = 50, 0.70
r_ = asind(k * sind(i))
s(3, 3, 4, r'平面水波以入射角 50$^\circ$ 由深水區射入淺水區，水波在淺水區的速率是深水區的 0.70 倍。求水波的傳播方向在交界轉了多少度。',
  r'Plane water waves travel from a deep region into a shallow region at an angle of incidence of 50$^\circ$. The speed in the shallow region is 0.70 times that in the deep region. Find the angle through which the direction of travel turns at the boundary.',
  r'$\sin r=0.70\sin50^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A\\轉了 $50^\circ-%s^\circ=%s^\circ$ \quad 1A' % (sf(r_, 3), sf(r_, 3), sf(i - r_, 3)),
  r'$\sin r=0.70\sin50^\circ$ \quad 1M\\$r=%s^\circ$ \quad 1A\\Turns through $50^\circ-%s^\circ=%s^\circ$ \quad 1A' % (sf(r_, 3), sf(r_, 3), sf(i - r_, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, q['zh'][:30]
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '上題' not in q[k]
    n = {}
    for q in Q:
        n[(q['topic'], q['kind'])] = n.get((q['topic'], q['kind']), 0) + 1
    assert n == {('refl', 'MC'): 33, ('refl', 'SQ'): 20, ('refl', 'S'): 13,
                 ('refr', 'MC'): 17, ('refr', 'SQ'): 10, ('refr', 'S'): 7}, n
    dd = [q['diff'] for q in Q]
    assert len(Q) == 100
    assert 25 <= dd.count(1) <= 35 and 45 <= dd.count(2) <= 55 and 15 <= dd.count(3) <= 25, (dd.count(1), dd.count(2), dd.count(3))
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(10 <= let.count(c) <= 15 for c in 'ABCD'), [let.count(c) for c in 'ABCD']


_selfcheck()
