# C1 新題 批次 C1-b5：轉鏡與兩鏡（rot）、反射定律（law）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import re
from decimal import Decimal, ROUND_HALF_UP
from figlib import bulb

TOPICS = {'rot': {'zh': '轉鏡與兩鏡', 'en': 'Rotating mirrors and two mirrors'},
          'law': {'zh': '反射定律', 'en': 'Laws of reflection'}}


# ---------------- 數字格式（四捨五入） ----------------
def sf(x, n=3):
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


def dp(x, n=0):
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    return '%.*f' % (n, v)


def dg(x, n=0):
    """角度文字，例如 30°。"""
    return dp(x, n) + '°'


def tand(a):
    return math.tan(math.radians(a))


# ---------------- 圖 helper ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def U(a):
    return (math.cos(math.radians(a)), math.sin(math.radians(a)))


def ad(p, q, k=1.0):
    return (p[0] + k * q[0], p[1] + k * q[1])


def C(p):
    return '(%.3f,%.3f)' % p


def ray(p, q, opt='thick'):
    m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] %s -- %s;' % (opt, C(p), C(m)) +
            r'\draw[%s] %s -- %s;' % (opt, C(m), C(q)))


def rays(pts, opt='thick'):
    return ''.join(ray(pts[i], pts[i + 1], opt) for i in range(len(pts) - 1))


def seg(p, q, opt=''):
    return r'\draw[%s] %s -- %s;' % (opt, C(p), C(q))


def mirror(a, b, side=1, lab=None, lpos=None, dashed=False, hatch=True):
    """平面鏡 a→b；side=+1 時背面（斜線）在 a→b 的左邊。"""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    u = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    n = (-u[1] * side, u[0] * side)
    s = r'\draw[line width=1.5pt%s] %s -- %s;' % (',dash pattern=on 4pt off 2.5pt' if dashed else '', C(a), C(b))
    if hatch:
        h = (0.17 * (n[0] - u[0] * 0.75), 0.17 * (n[1] - u[1] * 0.75))
        k = int(L / 0.2)
        for i in range(k + 1):
            p = ad(a, u, 0.1 + i * (L - 0.1) / max(k, 1))
            if i * (L - 0.1) / max(k, 1) + 0.1 > L + 1e-6:
                continue
            s += r'\draw[%s] %s -- ++%s;' % ('gray,thin' if dashed else 'thin', C(p), C(h))
    if lab:
        p, pos = lpos if lpos else (b, 'right')
        s += r'\node[%s] at %s {%s};' % (pos, C(p), lab)
    return s


def normal(c, a, L1=1.3, L2=0.0, opt='dashed'):
    """法線：由 c 沿方向 a 畫 L1，反方向 L2。"""
    return seg(ad(c, U(a), -L2), ad(c, U(a), L1), opt)


def arc(c, r, a1, a2, lab='', lr=None, opt='', fs=''):
    """由角 a1 逆時針到 a2 的弧，標籤在中間。"""
    while a2 < a1:
        a2 += 360
    s = r'\draw[%s] %s arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (opt, C(ad(c, U(a1), r)), a1, a2, r)
    if lab:
        m = (a1 + a2) / 2
        s += r'\node[inner sep=0.5pt%s] at %s {%s};' % (fs, C(ad(c, U(m), lr if lr else r + 0.32)), lab)
    return s


def node(p, t, pos='', opt=''):
    return r'\node[%s%s] at %s {%s};' % (pos, (',' + opt) if opt and pos else opt, C(p), t)


def dot(p, lab=None, pos='below'):
    s = r'\fill %s circle (1.5pt);' % C(p)
    if lab:
        s += node(p, lab, pos)
    return s


def d0(a):
    return r'$%s^\circ$' % dp(a, 0 if abs(a - round(a)) < 1e-9 else 1)


def hit(p, d, a, b):
    """射線 p+t d 與線段 ab 的交點參數 t（無則 None）。"""
    ex, ey = b[0] - a[0], b[1] - a[1]
    den = d[0] * ey - d[1] * ex
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
    s = ((a[0] - p[0]) * d[1] - (a[1] - p[1]) * d[0]) / den
    if t > 1e-7 and -1e-9 <= s <= 1 + 1e-9:
        return t
    return None


def refl(d, a, b):
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L)
    k = d[0] * n[0] + d[1] * n[1]
    return (d[0] - 2 * k * n[0], d[1] - 2 * k * n[1])


def trace(p, ang, mirrors, nmax=10, tail=1.5):
    """光線由 p 沿 ang 方向，經 mirrors（[(a,b),...]）反射。回傳 (點列, 每次反射的鏡序號, 最後方向角)。"""
    d = U(ang)
    pts, idx = [p], []
    last = None
    for _ in range(nmax):
        best = None
        for i, (a, b) in enumerate(mirrors):
            if i == last:
                continue
            t = hit(p, d, a, b)
            if t is not None and (best is None or t < best[0]):
                best = (t, i)
        if best is None:
            break
        t, i = best
        p = ad(p, d, t)
        pts.append(p)
        idx.append(i)
        d = refl(d, *mirrors[i])
        last = i
    pts.append(ad(p, d, tail))
    return pts, idx, math.degrees(math.atan2(d[1], d[0]))


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


LB = {'zh': {'M': '平面鏡', 'wall': '牆', 'scale': '刻度尺', 'laser': '激光筆', 'N': '法線', 'eye': '眼睛',
             'sun': '陽光', 'old': '原來位置', 'new': '新位置', 'spot': '光點', 'ray': '光線'},
      'en': {'M': 'plane mirror', 'wall': 'wall', 'scale': 'scale', 'laser': 'laser pen', 'N': 'normal', 'eye': 'eye',
             'sun': 'sunlight', 'old': 'original position', 'new': 'new position', 'spot': 'light spot', 'ray': 'ray'}}
# =====================================================================
# 圖：單鏡、轉鏡
# =====================================================================
def one(L, phi=0, i=40, R=2.0, marks=('i',), lab_i=None, lab_m=None, N=True, back=-1, dash_new=None, mlen=2.4,
        Mlab=True, extra=''):
    """鏡過原點，方向角 phi；法線方向 phi+90。入射光線由 n+i 方向射入，反射光線沿 n-i。
    marks：'i'（入射角）、'r'（反射角）、'gi'（入射光線與鏡面）、'gr'（反射光線與鏡面）、'ir'（兩光線之間）。"""
    O = (0, 0)
    n = phi + 90
    A = ad(O, U(n + i), R)
    B = ad(O, U(n - i), R)
    b = PIC
    b += mirror(ad(O, U(phi), -mlen / 2), ad(O, U(phi), mlen / 2), side=back)
    if N:
        b += normal(O, n, 1.9)
    b += ray(A, O) + ray(O, B)
    for m in marks:
        t = lab_i if lab_i else ''
        if m == 'i':
            b += arc(O, 0.7, n, n + i, lab_i or '', lr=0.98)
        elif m == 'r':
            b += arc(O, 0.7, n - i, n, lab_m or '', lr=0.98)
        elif m == 'gi':
            b += arc(O, 0.55, n + i, phi + 180, lab_i or '', lr=0.85)
        elif m == 'gr':
            b += arc(O, 0.55, phi, n - i, lab_m or '', lr=0.85)
        elif m == 'ir':
            b += arc(O, 0.9, n - i, n + i, lab_i or '', lr=1.2)
    if Mlab:
        b += node(ad(O, U(phi), mlen / 2 + 0.1), LB[L]['M'], 'right' if abs(phi) < 60 else 'above')
    b += dot(O) + node(O, 'O', ('below=7pt' if back < 0 else 'above=7pt'))
    return b + extra + END


def turn(L, i=30, th=10, R=2.0, show_new_ref=True, labs=True, h=1.8):
    """水平鏡繞 O 逆時針轉 th（虛線為新位置），入射光線不變（由左上方射入，入射角 i）。"""
    O = (0, 0)
    A = ad(O, U(90 + i), R)
    B = ad(O, U(90 - i), R)
    b = PIC
    b += mirror((-h, 0), (h, 0), side=-1)
    b += mirror(ad(O, U(th), -h), ad(O, U(th), h), side=-1, dashed=True)
    b += seg((h, 0), (h + 0.75, 0), 'gray,thin') + seg(ad(O, U(th), h), ad(O, U(th), h + 0.75), 'gray,thin')
    b += normal(O, 90, 1.7)
    b += ray(A, O) + ray(O, B)
    if show_new_ref:
        Bn = ad(O, U(90 + 2 * th - i), R)
        b += ray(O, Bn, 'thick,dashed')
    if labs:
        b += arc(O, h + 0.6, 0, th, d0(th), lr=h + 1.0)
        b += arc(O, 0.6, 90, 90 + i, d0(i), lr=0.9)
    b += node((-h, 0), 'M$_1$', 'left') + node(ad(O, U(180 + th), h), 'M$_2$', 'below left')
    b += dot(O) + node((0, 0), 'O', 'below=7pt')
    return b + END


def wedge(L, alpha, beta, R1=3.2, R2=3.2, lab_beta=True, lab_alpha=True, ask=None, tail=1.6, start=2.2, Ml=('M$_1$', 'M$_2$'), ar=0.55, lin=1.8, m2lab=None):
    """兩鏡交於 V（原點）。M1 沿 0°，M2 沿 alpha。光線與 M1 鏡面成 beta 射到 M1 上距 V start 的點。"""
    V = (0, 0)
    M1 = (V, (R1, 0))
    M2 = (V, ad(V, U(alpha), R2))
    H1 = (start, 0)
    d_in = (-math.cos(math.radians(beta)), -math.sin(math.radians(beta)))
    p0 = ad(H1, d_in, -lin)
    pts, idx, last = trace(p0, math.degrees(math.atan2(d_in[1], d_in[0])), [M1, M2], nmax=6, tail=tail)
    b = PIC
    b += mirror(V, M1[1], side=-1) + mirror(V, M2[1], side=1)
    b += rays(pts)
    if lab_alpha:
        b += arc(V, ar, 0, alpha, d0(alpha), lr=ar + 0.3)
    if lab_beta:
        b += arc(H1, 0.5, 180 - beta, 180, '', lr=0.8)  # 光線與 M1 鏡面
        b += node(ad(H1, U(180 - beta / 2), 0.85), d0(beta))
    if m2lab is None:
        b += node(M1[1], Ml[0], 'right') + node(M2[1], Ml[1], 'above right' if alpha < 100 else 'above left')
    else:  # M2 標籤放在鏡的背面（斜線一邊），距 V 為 m2lab 倍鏡長
        b += node(M1[1], Ml[0], 'right') + node(ad(V, U(alpha), R2 * m2lab), Ml[1], 'left=5pt' if alpha < 100 else 'below left=4pt')
    if ask:
        b += ask(pts)
    return b + END, pts, idx, last


def laserbox(p, ang, L, w=0.9, h=0.32, lab=True):
    """激光筆：方向 ang，出口在 p。"""
    u, n = U(ang), U(ang + 90)
    q = ad(p, u, -w)
    c = [ad(ad(q, n, h / 2), u, 0), ad(ad(p, n, h / 2), u, 0), ad(ad(p, n, -h / 2), u, 0), ad(ad(q, n, -h / 2), u, 0)]
    s = r'\draw[thick,fill=white] %s -- %s -- %s -- %s -- cycle;' % tuple(C(x) for x in c)
    if lab:
        s += node(ad(ad(q, u, w / 2), n, -h / 2 - 0.05), LB[L]['laser'], 'below')
    return s


def wallspot(L, D=2.0, th=4, wall='wall', lab_d=None, lab_D=None, X=4.0, tilt=True):
    """激光筆由下向上射向 O 的平面鏡（與水平成 45°），反射光束水平垂直射到右邊的牆上 S0；鏡轉 th 後光點到 S。"""
    O = (0, 0)
    yy = X * tand(2 * th)
    top = max(yy + 0.5, 1.2)
    b = PIC
    b += laserbox((0, -1.4), 90, L, lab=False) + node((0.2, -1.95), LB[L]['laser'], 'right')
    b += ray((0, -1.4), O)
    b += mirror(ad(O, U(45), -0.75), ad(O, U(45), 0.75), side=1)
    if tilt:
        b += mirror(ad(O, U(45 + th), -0.75), ad(O, U(45 + th), 0.75), side=1, dashed=True, hatch=False)
    b += ray(O, (X, 0))
    b += ray(O, (X, yy), 'thick,dashed')
    b += r'\draw[line width=2pt] (%.2f,-1.0) -- (%.2f,%.2f);' % (X, X, top)
    k = int((top + 1.0) / 0.2)
    for j in range(k):
        b += r'\draw[thin] (%.2f,%.2f) -- ++(0.18,-0.12);' % (X, -0.95 + j * 0.2)
    b += node((X + 0.25, top), LB[L][wall], 'right')
    b += dot((X, 0), 'S$_0$', 'left') + dot((X, yy), 'S', 'left')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0.6,-0.55) -- (%.2f,-0.55) node[midway,below] {%s};' % (X, lab_D or '')
    if lab_d:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,right] {%s};' % (X + 0.45, X + 0.45, yy, lab_d)
    b += node((0.12, -0.15), 'O', 'below right')
    return b + END


# =====================================================================
# rot：MC
# =====================================================================
R = 'rot'

# MC1 易：鏡轉 18°
mc(R, 1,
   r'一名學生把一塊平面鏡放在轉盤上，並用激光筆向鏡射出一條光線。入射光線保持不變，她把轉盤轉動 18°。反射光線轉動了多少？',
   r'A student places a plane mirror on a turntable and directs a ray from a laser pen at the mirror. Keeping the incident ray unchanged, she turns the turntable through 18°. Through what angle does the reflected ray turn?',
   '36°', ['9°', '18°', '72°'], 'D',
   r'入射光線不變，鏡轉 $\theta$，反射光線轉 $2\theta=2\times18°=36°$。B：以為反射光線與鏡轉相同角度；A：把 18° 減半；C：乘了 4。',
   r'With the incident ray fixed, when the mirror turns through $\theta$ the reflected ray turns through $2\theta=2\times18°=36°$. B: assumes the reflected ray turns through the same angle as the mirror; A: halves 18°; C: multiplies by 4.')

# MC2 易：反射光束要轉 50°
mc(R, 1,
   r'在一個激光表演中，一束固定的激光射到一塊可轉動的平面鏡上。要令反射光束由觀眾席的一個位置掃到另一個位置，反射光束須轉動 50°。平面鏡要轉動多少？',
   r'In a laser show, a fixed laser beam strikes a plane mirror that can be rotated. To sweep the reflected beam from one position in the audience area to another, the reflected beam has to turn through 50°. Through what angle must the mirror be turned?',
   '25°', ['50°', '100°', '12.5°'], 'A',
   r'反射光線轉動的角是鏡轉動的兩倍，所以鏡要轉 $50°\div2=25°$。B：以為兩者相同；C：把 50° 乘 2；D：除了 4。',
   r'The reflected ray turns through twice the angle turned by the mirror, so the mirror turns $50°\div2=25°$. B: assumes they are equal; C: multiplies 50° by 2; D: divides by 4.')

# MC3 易：轉動方向
mc(R, 1,
   r'一條光線射到一塊平面鏡上。入射光線保持不變，把平面鏡按順時針方向轉動 $\theta$。反射光線怎樣轉動？',
   r'A ray of light strikes a plane mirror. Keeping the incident ray unchanged, the mirror is turned clockwise through $\theta$. How does the reflected ray turn?',
   ('按順時針方向轉動 $2\\theta$', 'clockwise through $2\\theta$'),
   [('按逆時針方向轉動 $2\\theta$', 'anticlockwise through $2\\theta$'),
    ('按順時針方向轉動 $\\theta$', 'clockwise through $\\theta$'),
    ('按逆時針方向轉動 $\\theta$', 'anticlockwise through $\\theta$')], 'C',
   r'鏡轉 $\theta$ 時法線也轉 $\theta$（同一方向），反射光線轉 $2\theta$，方向與鏡轉動的方向相同。A：方向錯；B、D：漏了「兩倍」。',
   r'When the mirror turns through $\theta$, the normal turns through $\theta$ in the same sense, and the reflected ray turns through $2\theta$ in the same sense as the mirror. A: wrong sense; B, D: the factor of 2 is missing.')

# MC4 易：入射光線轉動，鏡不動
fz = one('zh', phi=0, i=35, marks=())
fe = one('en', phi=0, i=35, marks=())
mc(R, 1,
   r'圖中一條光線射到一塊固定的平面鏡上的 O 點。若入射光線繞 O 點按順時針方向轉動 12°（仍射到 O 點），反射光線怎樣轉動？',
   r'In the figure, a ray strikes a fixed plane mirror at point O. If the incident ray is turned clockwise through 12° about O (still striking O), how does the reflected ray turn?',
   ('按逆時針方向轉動 12°', 'anticlockwise through 12°'),
   [('按順時針方向轉動 12°', 'clockwise through 12°'), ('按逆時針方向轉動 24°', 'anticlockwise through 24°'),
    ('按順時針方向轉動 24°', 'clockwise through 24°')], 'A',
   r'圖中入射光線由左上方射入；順時針轉 12° 令入射角減少 12°，反射角亦減少 12°，所以反射光線向法線靠近，即按逆時針方向轉 12°。鏡不動時沒有「兩倍」關係（C、D 錯）；B 方向錯。',
   r'The incident ray comes from the upper left; turning it clockwise by 12° reduces the angle of incidence by 12°, so the angle of reflection also falls by 12° and the reflected ray moves towards the normal, i.e. turns anticlockwise through 12°. With the mirror fixed there is no factor of 2 (C, D wrong); B has the wrong sense.',
   fig_zh=fz, fig_en=fe)

# MC5 易：兩塊互相垂直的鏡
a5, b5 = 90, 30
fz, pts5, idx5, last5 = wedge('zh', a5, b5, start=2.0, lab_beta=False)
fe = wedge('en', a5, b5, start=2.0, lab_beta=False)[0]
assert idx5 == [0, 1] and abs(((last5 - math.degrees(math.atan2(-math.sin(math.radians(b5)), -math.cos(math.radians(b5))))) % 360) - 180) < 1e-6
mc(R, 1,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直。一條光線先被 M$_1$ 反射，再被 M$_2$ 反射，如圖所示。最後的反射光線與原來的入射光線有甚麼關係？',
   r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other. A ray is reflected first by M$_1$ and then by M$_2$, as shown. How is the final reflected ray related to the original incident ray?',
   ('互相平行，方向相反', 'parallel to it but in the opposite direction'),
   [('互相平行，方向相同', 'parallel to it and in the same direction'),
    ('互相垂直', 'perpendicular to it'),
    ('沿原來的路徑返回', 'travelling back along the same path')], 'B',
   r'兩次反射的入射角之和為 90°，兩次偏轉合共 $(180°-2i_1)+(180°-2i_2)=360°-180°=180°$，所以最後光線與入射光線平行而方向相反。D 錯：兩條光線平行但不重合（有側向位移）。',
   r'The two angles of incidence add up to 90°, so the total deviation is $(180°-2i_1)+(180°-2i_2)=360°-180°=180°$: the final ray is parallel to the incident ray but opposite in direction. D is wrong: the two rays are parallel but displaced sideways, not on the same line.',
   fig_zh=fz, fig_en=fe)

# MC6 易：互相垂直，M1 入射角 40° → M2 入射角
i6 = 40
mc(R, 1,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直。一條光線以入射角 40° 射到 M$_1$ 上，反射後射到 M$_2$。光線在 M$_2$ 的入射角是多少？',
   r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other. A ray strikes M$_1$ at an angle of incidence of 40° and, after reflection, strikes M$_2$. What is the angle of incidence at M$_2$?',
   '50°', ['40°', '80°', '10°'], 'C',
   r'離開 M$_1$ 的光線與 M$_1$ 鏡面成 $90°-40°=50°$。兩鏡及光線組成直角三角形，光線與 M$_2$ 鏡面成 $180°-90°-50°=40°$，所以在 M$_2$ 的入射角 $=90°-40°=50°$。A：以為入射角不變；B：$2\times40°$；D：$50°-40°$。',
   r'The ray leaving M$_1$ makes $90°-40°=50°$ with the surface of M$_1$. The two mirrors and the ray form a right-angled triangle, so the ray makes $180°-90°-50°=40°$ with the surface of M$_2$, giving an angle of incidence of $90°-40°=50°$. A: assumes the angle stays the same; B: $2\times40°$; D: $50°-40°$.')

# MC7 易：反射光束 10 rev/s → 鏡
mc(R, 1,
   r'一塊平面鏡繞一條在鏡面上的豎直軸勻速轉動，一束固定的水平激光射到鏡的轉軸上。反射光束每秒轉 10 圈。平面鏡每秒轉多少圈？',
   r'A plane mirror rotates steadily about a vertical axis lying in its surface. A fixed horizontal laser beam strikes the mirror at the axis. The reflected beam makes 10 revolutions per second. How many revolutions per second does the mirror make?',
   '5', ['10', '20', '2.5'], 'A',
   r'鏡轉 $\theta$，反射光束轉 $2\theta$，所以反射光束轉動的速率是鏡的兩倍：鏡每秒轉 $10\div2=5$ 圈。B：以為相同；C：乘 2；D：除 4。',
   r'The mirror turns through $\theta$ while the beam turns through $2\theta$, so the beam rotates twice as fast as the mirror: $10\div2=5$ revolutions per second. B: assumes equal rates; C: multiplied by 2; D: divided by 4.')

# MC8 易：垂直入射後鏡轉 25°
mc(R, 1,
   r'一條光線沿法線射到一塊平面鏡上。入射光線保持不變，把平面鏡轉動 25°。現在的反射角是多少？',
   r'A ray of light strikes a plane mirror along the normal. Keeping the incident ray unchanged, the mirror is turned through 25°. What is the angle of reflection now?',
   '25°', ['0°', '50°', '65°'], 'B',
   r'鏡轉 25° 時法線也轉 25°，入射光線與新法線成 25°，即入射角 = 反射角 = 25°。C：50° 是入射光線與反射光線之間的角（也是反射光線轉過的角）；D：$90°-25°$ 是反射光線與鏡面的夾角；A：以為仍沿法線。',
   r'Turning the mirror through 25° turns the normal through 25°, so the incident ray now makes 25° with the new normal: angle of incidence = angle of reflection = 25°. C: 50° is the angle between the incident and reflected rays (also the angle turned by the reflected ray); D: $90°-25°$ is the angle between the reflected ray and the mirror; A: assumes the ray is still along the normal.')

# MC9 易：定日鏡
mc(R, 1,
   r'太陽在天空中的位置大約每小時改變 15°。一塊定日鏡（可轉動的平面鏡）把陽光反射到一個固定的接收器上。為了令反射光一直射到接收器，平面鏡每小時要轉動多少？（假設太陽的移動在入射面內。）',
   r'The position of the Sun in the sky changes by about 15° per hour. A heliostat (a plane mirror that can be turned) reflects sunlight onto a fixed receiver. Through what angle must the mirror turn each hour so that the reflected light always reaches the receiver? (Assume the Sun moves in the plane of incidence.)',
   '7.5°', ['15°', '30°', '3.75°'], 'D',
   r'反射光線方向固定，入射光線每小時轉 15°。法線必須平分入射光線與反射光線之間的角，所以法線（即平面鏡）每小時轉 $15°\div2=7.5°$。A：以為與太陽轉相同角度；B：誤用「轉 $2\theta$」把 15° 乘 2；C：除了 4。',
   r'The reflected ray is fixed while the incident ray turns 15° per hour. The normal must bisect the angle between the incident and reflected rays, so the normal (and hence the mirror) turns $15°\div2=7.5°$ per hour. A: turns the same as the Sun; B: wrongly doubles 15°; C: divides by 4.')

# MC10 易：兩塊平行鏡（潛望鏡）
mc(R, 1,
   r'一條光線先後被兩塊互相平行、反射面相向的平面鏡各反射一次（如潛望鏡內的兩塊鏡）。最後離開的光線與原來的入射光線有甚麼關係？',
   r'A ray is reflected once by each of two parallel plane mirrors whose reflecting surfaces face each other (as in a periscope). How is the emerging ray related to the original incident ray?',
   ('互相平行，方向相同', 'parallel to it and in the same direction'),
   [('互相平行，方向相反', 'parallel to it but in the opposite direction'),
    ('互相垂直', 'perpendicular to it'),
    ('與它成 2 倍入射角', 'at twice the angle of incidence to it')], 'A',
   r'兩鏡平行，兩次的入射角相等；第一次偏轉 $180°-2i$，第二次偏轉同樣大小但方向相反，所以最後光線與入射光線平行而同向（潛望鏡的原理）。B 是兩鏡互相垂直的情況。',
   r'With parallel mirrors the two angles of incidence are equal; the deviation $180°-2i$ at the first mirror is undone by an equal deviation in the opposite sense at the second, so the emerging ray is parallel to and in the same direction as the incident ray (the principle of a periscope). B is the case of perpendicular mirrors.')

# MC11 易：兩塊互相垂直的鏡成像數目
mc(R, 1,
   r'兩塊平面鏡豎直地放在桌上，互相垂直。一枝蠟燭放在兩鏡之間。望向兩鏡，最多可看見多少個蠟燭的像？',
   r'Two plane mirrors stand vertically on a table at right angles to each other. A candle is placed between the mirrors. Looking into the mirrors, what is the greatest number of images of the candle that can be seen?',
   '3', ['2', '4', ('無限多個', 'infinitely many')], 'B',
   r'每塊鏡各成一個像（共 2 個），另有一個像由先後被兩塊鏡各反射一次的光形成，共 3 個。A：漏了兩次反射所成的像；C：把兩次反射的像當作兩個；D：是兩鏡平行的情況。',
   r'Each mirror forms one image (2 in total), and one more image is formed by light reflected once by each mirror in turn, giving 3. A: misses the image formed by two reflections; C: counts the doubly reflected image twice; D: is the case of parallel mirrors.')
def inc(pts, idx, mirrors, k):
    """第 k 次反射的入射角。"""
    a, b = mirrors[idx[k]]
    d = (pts[k + 1][0] - pts[k][0], pts[k + 1][1] - pts[k][1])
    u = (b[0] - a[0], b[1] - a[1])
    c = abs(d[0] * u[0] + d[1] * u[1]) / math.hypot(*d) / math.hypot(*u)
    return 90 - math.degrees(math.acos(min(1, c)))


def wedge_m(alpha, R1=3.2, R2=3.2):
    return [((0, 0), (R1, 0)), ((0, 0), ad((0, 0), U(alpha), R2))]


def parallel(L, d=1.2, beta=30, Lm=6.0, labd=None, labb=True, n=None, tail=0.8):
    """兩塊水平平行鏡（下 M1 在 y=0，上 M2 在 y=d），光線由左端射入。"""
    M = [((0, 0), (Lm, 0)), ((0, d), (Lm, d))]
    start = (-1.0, d + 0.5)
    pts, idx, last = trace(start, -beta, M, nmax=n or 8, tail=tail)
    b = PIC
    b += mirror(*M[0], side=-1) + mirror(*M[1], side=1)
    b += rays(pts)
    b += node(M[0][1], 'M$_1$', 'right') + node(M[1][1], 'M$_2$', 'right')
    if labb:
        h = pts[1]
        b += arc(h, 0.55, 180 - beta, 180, '', lr=0.8) + node(ad(h, U(180 - beta / 2), 0.9), d0(beta))
    if labd:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,right] {%s};' % (Lm - 0.3, Lm - 0.3, d, labd)
    return b + END, pts, idx


# MC12 中：入射角 35°，鏡轉 12° 令入射角減少
i, t = 35, 12
mc(R, 2,
   r'一條光線以入射角 35° 射到一塊平面鏡上。入射光線保持不變，把平面鏡轉動 12°，使入射角減少。現在入射光線與反射光線之間的角是多少？',
   r'A ray strikes a plane mirror at an angle of incidence of 35°. Keeping the incident ray unchanged, the mirror is turned through 12° so that the angle of incidence decreases. What is now the angle between the incident ray and the reflected ray?',
   dg(2 * (i - t)), [dg(2 * (i + t)), dg(2 * i - t), dg(2 * i + t)], 'C',
   r'新入射角 $=35°-12°=23°$，入射光線與反射光線之間的角 $=2\times23°=%s$。（亦可：原來的角 70°，反射光線轉 $2\times12°=24°$ 向入射光線靠近，$70°-24°=46°$。）A：入射角當作增加；B：只減去 12°；D：加 12°。' % dg(2 * (i - t)),
   r'New angle of incidence $=35°-12°=23°$, so the angle between the rays is $2\times23°=%s$. (Or: the original angle is 70° and the reflected ray turns $2\times12°=24°$ towards the incident ray: $70°-24°=46°$.) A: treats the angle of incidence as increasing; B: subtracts only 12°; D: adds 12°.' % dg(2 * (i - t)))

# MC13 中：天花板光點
D, t = 2.4, 3
x = D * tand(2 * t)
mc(R, 2,
   r'一塊平面鏡平放在地上，一束激光射到鏡上後豎直向上反射，在 2.4 m 高的天花板上形成一個光點。入射光束不變，把平面鏡傾斜 3°。天花板上的光點移動了多遠？',
   r'A plane mirror lies flat on the floor. A laser beam is reflected by the mirror vertically upwards, forming a light spot on the ceiling 2.4 m above the mirror. Keeping the incident beam unchanged, the mirror is tilted through 3°. How far does the light spot on the ceiling move?',
   sf(x, 2) + ' m', [sf(D * tand(t), 2) + ' m', sf(D * tand(4 * t), 2) + ' m', sf(D * tand(t / 2), 2) + ' m'], 'D',
   r'鏡轉 3°，反射光束轉 6°。光點移動距離 $=2.4\tan6°=%s$ m。A：用了 3°（漏了兩倍）；B：用了 12°；C：用了 1.5°。' % sf(x, 2),
   r'The mirror turns 3°, so the reflected beam turns 6°. Distance moved $=2.4\tan6°=%s$ m. A: uses 3° (factor of 2 missing); B: uses 12°; C: uses 1.5°.' % sf(x, 2))

# MC14 中：光槓桿反求鏡轉角
D, y = 1.5, 0.12
th = math.degrees(math.atan(y / D)) / 2
mc(R, 2,
   r'在一個光槓桿中，一塊小平面鏡把光束反射到 1.5 m 外一把豎直的刻度尺上，起初反射光束與刻度尺垂直。平面鏡轉動一個小角度後，光點沿刻度尺移動了 12 cm。平面鏡轉動了多少？',
   r'In an optical lever, a small plane mirror reflects a light beam onto a vertical scale 1.5 m away. Initially the reflected beam is perpendicular to the scale. After the mirror turns through a small angle, the light spot moves 12 cm along the scale. Through what angle has the mirror turned?',
   dg(th, 1), [dg(2 * th, 1), dg(th / 2, 1), dg(4 * th, 1)], 'B',
   r'反射光束轉動的角 $2\theta=\tan^{-1}\dfrac{0.12}{1.5}=%s$，所以 $\theta=%s$。A：沒有除以 2；C：多除了一次 2；D：乘了 2 而不是除以 2。' % (dg(2 * th, 2), dg(th, 1)),
   r'The reflected beam turns through $2\theta=\tan^{-1}\dfrac{0.12}{1.5}=%s$, so $\theta=%s$. A: not divided by 2; C: divided by 2 twice; D: multiplied by 2 instead of dividing.' % (dg(2 * th, 2), dg(th, 1)))
assert dg(th, 1) == '2.3°'

# MC15 中：兩鏡成 70°，光線與 M1 鏡面成 30°
a, bt = 70, 30
fz, pts, idx, last = wedge('zh', a, bt, start=3.4, R1=4.6, R2=3.4, lin=2.4, tail=2.6, ar=0.6)
fe = wedge('en', a, bt, start=3.4, R1=4.6, R2=3.4, lin=2.4, tail=2.6, ar=0.6)[0]
i2 = inc(pts, idx, wedge_m(a, R1=4.6, R2=3.4), 1)
assert idx[:2] == [0, 1] and abs(i2 - 10) < 1e-6
mc(R, 2,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 70°。一條光線射到 M$_1$ 上，與 M$_1$ 的鏡面成 30°，反射後射到 M$_2$，如圖所示。光線在 M$_2$ 的入射角是多少？',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 70°. A ray strikes M$_1$ at 30° to the surface of M$_1$ and, after reflection, strikes M$_2$, as shown. What is the angle of incidence at M$_2$?',
   '10°', ['80°', '60°', '40°'], 'A',
   r'反射光線與 M$_1$ 鏡面亦成 30°。在兩鏡與光線組成的三角形中，光線與 M$_2$ 鏡面的夾角 $=180°-70°-30°=80°$，所以入射角 $=90°-80°=10°$。B：把光線與鏡面的夾角當作入射角；C：$90°-30°$ 是在 M$_1$ 的入射角；D：$70°-30°$。',
   r'The reflected ray also makes 30° with the surface of M$_1$. In the triangle formed by the two mirrors and the ray, the ray makes $180°-70°-30°=80°$ with the surface of M$_2$, so the angle of incidence is $90°-80°=10°$. B: takes the angle with the surface as the angle of incidence; C: $90°-30°$ is the angle of incidence at M$_1$; D: $70°-30°$.',
   fig_zh=fz, fig_en=fe)

# MC16 中：互相垂直兩鏡 判斷題
mc(R, 2,
   r'一條光線先後被兩塊互相垂直的平面鏡各反射一次。以下哪些陳述是正確的？\\(1) 不論光線在第一塊鏡的入射角是多少，最後的反射光線都與入射光線平行而方向相反。\\(2) 若把兩塊鏡一起繞兩鏡的交線轉動 10°（光線仍先後射到兩塊鏡上），最後反射光線的方向不變。\\(3) 最後的反射光線沿入射光線的路徑返回。',
   r'A ray is reflected once by each of two plane mirrors that are perpendicular to each other. Which of the following statements are correct?\\(1) Whatever the angle of incidence at the first mirror, the final reflected ray is parallel to the incident ray but opposite in direction.\\(2) If the two mirrors are turned together through 10° about their line of intersection (the ray still striking both mirrors in turn), the direction of the final reflected ray does not change.\\(3) The final reflected ray travels back along the path of the incident ray.',
   st('12'), [st('1'), st('13'), st('123')], 'D',
   r'兩次入射角之和必為 90°，總偏轉 $=360°-2(90°)=180°$，與入射角無關，所以 (1)、(2) 正確。(3) 錯：最後光線與入射光線平行，但有側向位移，不在同一直線上。',
   r'The two angles of incidence always add up to 90°, so the total deviation is $360°-2(90°)=180°$, independent of the angle of incidence: (1) and (2) are correct. (3) is wrong: the final ray is parallel to the incident ray but displaced sideways, not along the same line.')

# MC17 中：鏡要轉多少使光線沿原路返回
mc(R, 2,
   r'一束激光以入射角 28° 射到一塊平面鏡上。入射光束保持不變，平面鏡最少要轉動多少，反射光束才會沿入射光束的路徑返回？',
   r'A laser beam strikes a plane mirror at an angle of incidence of 28°. Keeping the incident beam unchanged, what is the smallest angle through which the mirror must be turned so that the reflected beam travels back along the incident beam?',
   '28°', ['56°', '14°', '62°'], 'B',
   r'光束沿原路返回時，入射角須為 0°，即法線要與入射光束重合。法線（及鏡）要轉 28°。A：以為反射光線轉的角就是鏡轉的角（反射光線確實轉了 $2\times28°=56°$）；C：把 28° 減半；D：$90°-28°$。',
   r'For the beam to return along its path the angle of incidence must be 0°, i.e. the normal must lie along the incident beam. The normal (and the mirror) must turn 28°. A: the reflected beam does turn $2\times28°=56°$, but this is not the mirror’s rotation; C: halves 28°; D: $90°-28°$.')

# MC18 中：裝在單擺上的平面鏡（反射光束掃過的角）
amp = 7
mc(R, 2,
   r'一個單擺的擺錘上固定了一塊小平面鏡，鏡隨擺線一起轉動。擺線由豎直位置向兩邊各擺到 %s。一束固定的激光射到鏡上，反射光束來回掃動。反射光束由一端掃到另一端，方向轉過的角是多少？' % dg(amp),
   r'A small plane mirror is fixed to the bob of a simple pendulum so that the mirror turns with the string. The string swings to %s on each side of the vertical. A fixed laser beam strikes the mirror and the reflected beam sweeps to and fro. Through what angle does the direction of the reflected beam turn from one end of its sweep to the other?' % dg(amp),
   dg(4 * amp), [dg(2 * amp), dg(amp), dg(8 * amp)], 'C',
   r'由一端擺到另一端，鏡共轉 $2\times%s=%s$；入射光束不變，反射光束轉 $2\times%s=%s$。A：%s 只是鏡轉過的角，漏了「兩倍」；B：只計一邊，又漏了兩倍；D：把「兩倍」用了兩次。' % (dg(amp), dg(2 * amp), dg(2 * amp), dg(4 * amp), dg(2 * amp)),
   r'From one end to the other the mirror turns $2\times%s=%s$; with the incident beam fixed, the reflected beam turns $2\times%s=%s$. A: %s is only the mirror’s rotation (the factor 2 is missing); B: one side only and no factor 2; D: applies the factor 2 twice.' % (dg(amp), dg(2 * amp), dg(2 * amp), dg(4 * amp), dg(2 * amp)))
assert dg(4 * amp) == '28°'

# MC19 中：原來與新反射光線的夾角
mc(R, 2,
   r'一條光線以入射角 40° 射到一塊平面鏡上。入射光線保持不變，把平面鏡轉動 15°，使入射角增大。原來的反射光線與新的反射光線之間的角是多少？',
   r'A ray strikes a plane mirror at an angle of incidence of 40°. Keeping the incident ray unchanged, the mirror is turned through 15° so that the angle of incidence increases. What is the angle between the original reflected ray and the new reflected ray?',
   '30°', ['15°', '55°', '110°'], 'A',
   r'鏡轉 15°，反射光線轉 $2\times15°=30°$，即兩條反射光線相差 30°。B：漏了兩倍；C：55° 是新的反射角；D：110° 是新入射光線與反射光線之間的角。',
   r'The mirror turns 15°, so the reflected ray turns $2\times15°=30°$: the two reflected rays differ by 30°. B: factor of 2 missing; C: 55° is the new angle of reflection; D: 110° is the new angle between the incident and reflected rays.')

# MC20 中：潛望鏡上鏡轉了 5°
mc(R, 2,
   r'一個潛望鏡內有兩塊互相平行的平面鏡，各與豎直鏡筒成 45°。一條來自遠處物體的水平光線射到上面的平面鏡。若上面的平面鏡鬆脫並轉動了 5°（下面的平面鏡不變），離開潛望鏡的光線與水平方向成多少度？',
   r'A periscope contains two parallel plane mirrors, each at 45° to the vertical tube. A horizontal ray from a distant object strikes the upper mirror. If the upper mirror becomes loose and turns through 5° (the lower mirror unchanged), what angle does the ray leaving the periscope make with the horizontal?',
   '10°', ['0°', '5°', '20°'], 'D',
   r'上鏡轉 5°，被它反射的光線轉 $2\times5°=10°$，不再豎直向下，而與豎直方向成 10°。下鏡仍成 45°，把這條光線反射後，偏離水平方向的角度不變，仍為 10°。A：以為兩鏡會互相抵消；B：漏了兩倍；C：以為兩塊鏡各令光線再轉兩倍。',
   r'The upper mirror turns 5°, so the ray it reflects turns $2\times10°/2=10°$ and is no longer vertical but at 10° to the vertical. The lower mirror is still at 45°, so the ray it reflects is still 10° from the horizontal. A: assumes the two mirrors cancel; B: factor of 2 missing; C: doubles again at the second mirror.')
Q[-1]['why_en'] = Q[-1]['why_en'].replace(r'$2\times10°/2=10°$', r'$2\times5°=10°$')

# MC21 中：牆上光點（較大角度）
D, t = 1.2, 15
x = D * tand(2 * t)
mc(R, 2,
   r'下圖中，激光筆的光束被平面鏡在 O 點反射，起初反射光束垂直射到 1.2 m 外的牆上 S$_0$ 點。入射光束不變，把平面鏡繞 O 轉動 15°，光點移到 S。S$_0$S 的距離是多少？',
   r'In the figure, the beam from a laser pen is reflected by a plane mirror at O. Initially the reflected beam strikes a wall 1.2 m away perpendicularly at S$_0$. Keeping the incident beam unchanged, the mirror is turned through 15° about O and the spot moves to S. What is the distance S$_0$S?',
   sf(x, 2) + ' m', [sf(D * tand(t), 2) + ' m', sf(D * math.sin(math.radians(2 * t)), 2) + ' m', sf(D * tand(90 - 2 * t), 2) + ' m'], 'C',
   r'反射光束轉 $2\times15°=30°$，$\mathrm{S_0S}=1.2\tan30°=%s$ m。A：用了 15°；B：用了 $\sin$；D：用了 $\tan60°$。' % sf(x, 2),
   r'The reflected beam turns $2\times15°=30°$, so $\mathrm{S_0S}=1.2\tan30°=%s$ m. A: uses 15°; B: uses $\sin$; D: uses $\tan60°$.' % sf(x, 2),
   **figs(wallspot, th=15, lab_D='1.2 m'))

# MC22 中：轉盤（入射角 20°，轉 35° 使入射角增大）
i, t = 20, 35
mc(R, 2,
   r'一條光線以入射角 20° 射到放在轉盤上的平面鏡。入射光線保持不變，把轉盤轉動 35°，使入射角增大。現在入射光線與反射光線之間的角是多少？',
   r'A ray strikes a plane mirror mounted on a turntable at an angle of incidence of 20°. Keeping the incident ray unchanged, the turntable is turned through 35° so that the angle of incidence increases. What is now the angle between the incident ray and the reflected ray?',
   dg(2 * (i + t)), [dg(2 * i + t), dg(i + t), dg(180 - 2 * (i + t))], 'B',
   r'新入射角 $=20°+35°=55°$，兩光線之間的角 $=2\times55°=110°$。A：$40°+35°$，漏了反射光線轉兩倍；C：55° 只是入射角；D：70° 是反射光線與鏡面之間的角的兩倍，不是所求的角。',
   r'New angle of incidence $=20°+35°=55°$, so the angle between the rays is $2\times55°=110°$. A: $40°+35°$, forgetting that the reflected ray turns twice as much; C: 55° is only the angle of incidence; D: $180°-110°$ is not the angle required.')
Q[-1]['why_zh'] = r'新入射角 $=20°+35°=55°$，兩光線之間的角 $=2\times55°=110°$。A：$40°+35°$，漏了反射光線轉兩倍；C：55° 只是入射角；D：$180°-110°$ 不是所求的角。'

# MC23 中：入射光線轉 8°（有圖）
i0, t = 30, 8
fz = one('zh', phi=0, i=i0, marks=('i',), lab_i=d0(i0))
fe = one('en', phi=0, i=i0, marks=('i',), lab_i=d0(i0))
mc(R, 2,
   r'圖中一條光線以入射角 30° 射到一塊固定的平面鏡上的 O 點。若入射光線繞 O 點按順時針方向轉動 8°，現在入射光線與反射光線之間的角是多少？',
   r'In the figure, a ray strikes a fixed plane mirror at O with an angle of incidence of 30°. If the incident ray is turned clockwise through 8° about O, what is now the angle between the incident ray and the reflected ray?',
   dg(2 * (i0 - t)), [dg(2 * (i0 + t)), dg(2 * i0 - t), dg(2 * i0 - 2 * t * 2)], 'A',
   r'圖中入射光線順時針轉 8° 會靠近法線，入射角變為 $30°-8°=22°$，兩光線之間的角 $=2\times22°=44°$。B：以為入射角增大；C：只減去 8°（反射光線也轉了 8°）；D：誤用「轉 $2\theta$」，以為反射光線轉 16°。',
   r'Turning the incident ray clockwise moves it towards the normal, so the angle of incidence becomes $30°-8°=22°$ and the angle between the rays is $2\times22°=44°$. B: assumes the angle of incidence increases; C: subtracts only 8° (the reflected ray also turns 8°); D: wrongly applies the "$2\theta$" rule, taking the reflected ray to turn 16°.',
   fig_zh=fz, fig_en=fe)
assert dg(2 * i0 - 4 * t) == '28°'

# MC24 中：兩鏡成 120°
a, i1 = 120, 70
fz, pts, idx, last = wedge('zh', a, 90 - i1, start=3.0, R1=3.6, R2=3.0, ar=0.35)
fe = wedge('en', a, 90 - i1, start=3.0, R1=3.6, R2=3.0, ar=0.35)[0]
i2 = inc(pts, idx, wedge_m(a, R1=3.6, R2=3.0), 1)
assert idx[:2] == [0, 1] and abs(i2 - (a - i1)) < 1e-6
mc(R, 2,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 120°。一條光線以入射角 70° 射到 M$_1$ 上，反射後射到 M$_2$，如圖所示（圖中標示了光線與 M$_1$ 鏡面的夾角）。光線在 M$_2$ 的入射角是多少？',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 120°. A ray strikes M$_1$ at an angle of incidence of 70° and, after reflection, strikes M$_2$, as shown (the angle between the ray and the surface of M$_1$ is marked). What is the angle of incidence at M$_2$?',
   dg(i2), ['40°', '70°', '20°'], 'D',
   r'光線與 M$_1$ 鏡面成 $90°-70°=20°$。三角形內角：光線與 M$_2$ 鏡面的夾角 $=180°-120°-20°=40°$，入射角 $=90°-40°=50°$。A：把 40° 當作入射角；B：以為入射角不變；C：20° 是光線與 M$_1$ 鏡面的夾角。',
   r'The ray makes $90°-70°=20°$ with the surface of M$_1$. From the angle sum of the triangle, the ray makes $180°-120°-20°=40°$ with the surface of M$_2$, so the angle of incidence is $90°-40°=50°$. A: takes 40° as the angle of incidence; B: assumes the angle is unchanged; C: 20° is the angle with the surface of M$_1$.',
   fig_zh=fz, fig_en=fe)

# MC25 中：太陽仰角改變
mc(R, 2,
   r'一塊平面鏡把陽光水平地反射入一條隧道。早上太陽的仰角（陽光與水平的夾角）是 50°，稍後變為 64°。為了令反射光仍然水平地射入隧道，平面鏡要轉動多少？（假設陽光與隧道在同一豎直平面內。）',
   r'A plane mirror reflects sunlight horizontally into a tunnel. In the morning the elevation of the Sun (the angle between the sunlight and the horizontal) is 50°; later it becomes 64°. Through what angle must the mirror be turned so that the reflected light still goes horizontally into the tunnel? (Assume the sunlight and the tunnel lie in the same vertical plane.)',
   '7°', ['14°', '28°', '3.5°'], 'C',
   r'反射光線方向不變，入射光線轉了 $64°-50°=14°$。法線須平分兩光線之間的角，故只轉 $14°\div2=7°$，鏡亦轉 7°。A：以為鏡轉的角與陽光相同；B：乘了 2；D：除了 4。',
   r'The reflected ray is fixed while the incident ray turns $64°-50°=14°$. The normal must bisect the angle between the rays, so it turns only $14°\div2=7°$; the mirror turns 7°. A: turns the same as the sunlight; B: multiplied by 2; D: divided by 4.')
Q[-1]['opts'] = ['14°', '28°', '7°', '3.5°']
CHECK[-1] = (Q[-1]['opts'], '7°', 'C')

# MC26 中：單車反光片
mc(R, 2,
   r'單車尾的反光片由許多組互相垂直的細小反射面組成。這樣設計的主要原因是甚麼？',
   r'A bicycle rear reflector is made up of many sets of small reflecting surfaces that are perpendicular to each other. What is the main reason for this design?',
   ('在很大的入射角範圍內，車頭燈的光都會被反射回汽車的方向', 'over a wide range of angles, light from a car’s headlamps is reflected back towards the car'),
   [('光被反射到四方八面，所以任何人都可以看見反光片', 'light is reflected in all directions so that everyone can see the reflector'),
    ('反射光比入射光更強', 'the reflected light is stronger than the incident light'),
    ('只有當光沿法線射到反光片時，光才會被反射回汽車', 'light is sent back to the car only when it strikes the reflector along the normal')], 'B',
   r'光先後被兩個互相垂直的反射面反射，總偏轉 180°，與入射角無關，所以光會沿平行的方向返回光源（司機）。A：不是漫反射；C：反射不會令光變強；D：兩鏡互相垂直時，任何入射角都會令光返回。',
   r'Light reflected by two perpendicular surfaces in turn is deviated by 180° whatever the angle of incidence, so it returns parallel to its original path towards the source (the driver). A: it is not diffuse reflection; C: reflection does not make light stronger; D: with perpendicular surfaces light returns for any angle of incidence.')

# MC27 中：調校側鏡 判斷題
mc(R, 2,
   r'一名司機的眼睛保持不動，從車旁的平面側鏡看見後方的景物。他把側鏡繞豎直軸向外轉動 5°。以下哪些陳述是正確的？\\(1) 由眼睛經側鏡反射出去的視線方向轉動了 10°。\\(2) 鏡中景物的像仍然是正立的。\\(3) 鏡中景物的像比轉動前小。',
   r'A driver, keeping his eye still, sees the scene behind him in a flat (plane) side mirror. He turns the side mirror outwards through 5° about a vertical axis. Which of the following statements are correct?\\(1) The line of sight from the eye, after reflection by the side mirror, turns through 10°.\\(2) The images in the mirror are still upright.\\(3) The images in the mirror are smaller than before the mirror was turned.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'(1) 眼睛不動，由眼睛射到鏡的視線方向不變（光路可逆，可當作固定的入射光線）；鏡轉 5°，反射後的視線轉 $2\times5°=10°$，正確。(2) 平面鏡的像正立，正確。(3) 平面鏡的像總與物體等大，與鏡的方向無關，錯誤。',
   r'(1) With the eye still, the line of sight from the eye to the mirror is fixed (light paths are reversible, so it acts as a fixed incident ray); the mirror turns 5°, so the reflected line of sight turns $2\times5°=10°$: correct. (2) A plane mirror forms an upright image: correct. (3) A plane mirror image is always the same size as the object, whatever the orientation of the mirror: wrong.')

# =========== 難 ===========
# MC28 難：入射光線及鏡同時轉動
mc(R, 3,
   r'一條光線射到一塊平面鏡上的 O 點。把入射光線繞 O 按順時針方向轉動 10°，同時把平面鏡繞 O 按順時針方向轉動 10°（光線仍射到鏡的反射面）。反射光線怎樣轉動？',
   r'A ray strikes a plane mirror at point O. The incident ray is turned clockwise through 10° about O and, at the same time, the mirror is turned clockwise through 10° about O (the ray still strikes the reflecting surface). How does the reflected ray turn?',
   ('按順時針方向轉動 10°', 'clockwise through 10°'),
   [('按順時針方向轉動 30°', 'clockwise through 30°'), ('按逆時針方向轉動 10°', 'anticlockwise through 10°'),
    ('不轉動', 'it does not turn')], 'A',
   r'只轉鏡：反射光線按順時針方向轉 $2\times10°=20°$。只轉入射光線：反射光線按相反方向（逆時針）轉 10°。合共：按順時針方向轉 $20°-10°=10°$。B：把兩個效果相加；C：方向錯；D：以為兩者互相抵消。',
   r'Turning the mirror alone turns the reflected ray clockwise through $2\times10°=20°$. Turning the incident ray alone turns the reflected ray through 10° in the opposite (anticlockwise) sense. Net: clockwise through $20°-10°=10°$. B: adds the two effects; C: wrong sense; D: assumes the effects cancel.')

# MC29 難：平行鏡，同一鏡上相鄰反射點距離
dd, bt = 3.0, 30
sep = 2 * dd / tand(bt)
fz, pts, idx = parallel('zh', d=1.2, beta=bt, Lm=8.0, labd='3.0 cm', n=3, tail=1.3)
fe = parallel('en', d=1.2, beta=bt, Lm=8.0, labd='3.0 cm', n=3, tail=1.3)[0]
mc(R, 3,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相平行，鏡面相向，相距 3.0 cm。一條光線射入兩鏡之間，與鏡面成 30°，然後在兩鏡之間來回反射，如圖所示（不按比例）。光線在 M$_1$ 上相鄰兩個反射點之間的距離是多少？',
   r'Two plane mirrors M$_1$ and M$_2$ are parallel with their reflecting surfaces facing each other, 3.0 cm apart. A ray enters the space between them at 30° to the mirror surfaces and is reflected back and forth, as shown (not to scale). What is the distance between two neighbouring points of reflection on M$_1$?',
   sf(sep, 3) + ' cm', [sf(sep / 2, 2) + ' cm', sf(2 * dd * tand(bt), 2) + ' cm', sf(dd * tand(bt), 2) + ' cm'], 'B',
   r'光線在兩鏡之間每走一次，與鏡面成 30°，水平移動 $\dfrac{3.0}{\tan30°}=%s$ cm。由 M$_1$ 到 M$_2$ 再回到 M$_1$ 要走兩次，距離 $=2\times%s=%s$ cm。A：只計一次；C、D：把 $\tan30°$ 乘而不是除。' % (sf(sep / 2, 3), sf(sep / 2, 3), sf(sep, 3)),
   r'Each crossing between the mirrors is at 30° to the surfaces, moving the ray $\dfrac{3.0}{\tan30°}=%s$ cm along the mirrors. From M$_1$ to M$_2$ and back to M$_1$ takes two crossings: $2\times%s=%s$ cm. A: one crossing only; C, D: multiply by $\tan30°$ instead of dividing.' % (sf(sep / 2, 3), sf(sep / 2, 3), sf(sep, 3)),
   fig_zh=fz, fig_en=fe)
Q[-1]['opts'] = [sf(sep / 2, 2) + ' cm', sf(sep, 3) + ' cm', sf(2 * dd * tand(bt), 2) + ' cm', sf(dd * tand(bt), 2) + ' cm']
CHECK[-1] = (Q[-1]['opts'], sf(sep, 3) + ' cm', 'B')

# MC30 難：兩鏡成 25°，光線沿原路返回
mc(R, 3,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 25°。一條光線射到 M$_1$ 上，反射後射到 M$_2$，然後沿原來的路徑返回。光線在 M$_1$ 的入射角是多少？',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 25°. A ray strikes M$_1$ and, after reflection, strikes M$_2$, and then travels back along its original path. What is the angle of incidence at M$_1$?',
   '25°', ['65°', '50°', '12.5°'], 'D',
   r'光線要沿原路返回，必須沿法線射到 M$_2$，即光線與 M$_2$ 鏡面成 90°。三角形中，光線與 M$_1$ 鏡面的夾角 $=180°-25°-90°=65°$，在 M$_1$ 的入射角 $=90°-65°=25°$。A：把 65° 當作入射角；C：$2\times25°$；D 前的 12.5°：把 25° 減半。',
   r'To travel back along its path, the ray must strike M$_2$ along the normal, i.e. at 90° to M$_2$. In the triangle, the ray makes $180°-25°-90°=65°$ with the surface of M$_1$, so the angle of incidence at M$_1$ is $90°-65°=25°$. A: takes 65° as the angle of incidence; C: $2\times25°$; 12.5°: halves 25°.')
Q[-1]['opts'] = ['65°', '50°', '12.5°', '25°']
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('D 前的 12.5°', 'C')
Q[-1]['why_zh'] = r'光線要沿原路返回，必須沿法線射到 M$_2$，即光線與 M$_2$ 鏡面成 90°。三角形中，光線與 M$_1$ 鏡面的夾角 $=180°-25°-90°=65°$，在 M$_1$ 的入射角 $=90°-65°=25°$。A：把 65° 當作入射角；B：$2\times25°$；C：把 25° 減半。'
Q[-1]['why_en'] = r'To travel back along its path, the ray must strike M$_2$ along the normal, i.e. at 90° to M$_2$. In the triangle, the ray makes $180°-25°-90°=65°$ with the surface of M$_1$, so the angle of incidence at M$_1$ is $90°-65°=25°$. A: takes 65° as the angle of incidence; B: $2\times25°$; C: halves 25°.'
CHECK[-1] = (Q[-1]['opts'], '25°', 'D')

# MC31 難：兩鏡成 50°，總偏轉
a, i1 = 50, 20
fz, pts, idx, last = wedge('zh', a, 90 - i1, start=3.4, R1=4.6, R2=4.8, lab_beta=False, tail=2.0, lin=1.7, ar=0.7, m2lab=0.5)
fe = wedge('en', a, 90 - i1, start=3.4, R1=4.6, R2=4.8, lab_beta=False, tail=2.0, lin=1.7, ar=0.7, m2lab=0.5)[0]
i2 = inc(pts, idx, wedge_m(a, R1=4.6, R2=4.8), 1)
dev = (180 - 2 * i1) + (180 - 2 * i2)
assert idx[:2] == [0, 1] and abs(i2 - 30) < 1e-6 and abs(dev - 260) < 1e-6
mc(R, 3,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 50°。一條光線以入射角 20° 射到 M$_1$ 上，反射後射到 M$_2$ 再被反射，如圖所示。經兩次反射後，光線的行進方向共偏轉了多少？（兩次偏轉都按同一轉動方向計算，由原來的行進方向量起。）',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 50°. A ray strikes M$_1$ at an angle of incidence of 20° and, after reflection, is reflected again by M$_2$, as shown. Through what total angle has the direction of travel of the ray been deviated after the two reflections? (Both deviations are measured in the same sense, starting from the original direction of travel.)',
   '260°', ['120°', '140°', '80°'], 'A',
   r'在 M$_1$：偏轉 $180°-2(20°)=140°$。光線與 M$_1$ 鏡面成 70°，與 M$_2$ 鏡面成 $180°-50°-70°=60°$，在 M$_2$ 的入射角 30°，偏轉 $180°-2(30°)=120°$。兩次偏轉方向相同，合共 $140°+120°=260°$（即 $360°-2\times50°$）。總偏轉大於 180°，表示光線按同一方向轉了超過半圈；最後的行進方向與原來方向之間的夾角是 $360°-260°=100°$，但題目問的是總偏轉角。B：只計第二次；C：只計第一次；D：$180°-2\times50°$。',
   r'At M$_1$: deviation $180°-2(20°)=140°$. The ray makes 70° with M$_1$ and hence $180°-50°-70°=60°$ with M$_2$, so the angle of incidence at M$_2$ is 30° and the deviation is $180°-2(30°)=120°$. Both deviations are in the same sense: total $140°+120°=260°$ (i.e. $360°-2\times50°$). A total deviation greater than 180° means the ray has turned more than half a turn in the same sense; the angle between the final and original directions of travel is $360°-260°=100°$, but the question asks for the total deviation. B: second reflection only; C: first reflection only; D: $180°-2\times50°$.',
   fig_zh=fz, fig_en=fe)

# MC32 難：圓形屏幕上的弧長
Rr, t = 0.80, 9
arcl = 2 * t / 360 * 2 * math.pi * Rr
mc(R, 3,
   r'一塊小平面鏡位於一個半徑 0.80 m 的半圓形屏幕的圓心，反射光束射到屏幕上形成光點。入射光束不變，把平面鏡繞圓心轉動 9°。光點沿屏幕移動的弧長是多少？',
   r'A small plane mirror is at the centre of a semicircular screen of radius 0.80 m, and the reflected beam forms a light spot on the screen. Keeping the incident beam unchanged, the mirror is turned through 9° about the centre. What is the length of the arc through which the spot moves along the screen?',
   sf(arcl, 3) + ' m', [sf(arcl / 2, 3) + ' m', sf(Rr * tand(2 * t), 3) + ' m', sf(arcl * 2, 3) + ' m'], 'C',
   r'反射光束轉 $2\times9°=18°$。弧長 $=\dfrac{18°}{360°}\times2\pi(0.80)=%s$ m。A：用了 9°；B：$0.80\tan18°$ 是平面屏幕上的位移，不是弧長；D：用了 36°。' % sf(arcl, 3),
   r'The reflected beam turns $2\times9°=18°$. Arc length $=\dfrac{18°}{360°}\times2\pi(0.80)=%s$ m. A: uses 9°; B: $0.80\tan18°$ is the displacement on a flat screen, not an arc length; D: uses 36°.' % sf(arcl, 3))

# MC33 難：兩鏡一起轉
mc(R, 3,
   r'兩塊平面鏡互成 60°，固定在一個支架上。一條固定的光線先後被兩塊鏡各反射一次。若把支架繞兩鏡的交線轉動 20°（光線仍先後射到兩塊鏡上），最後反射光線的方向改變多少？',
   r'Two plane mirrors at 60° to each other are fixed on a stand. A fixed ray is reflected once by each mirror in turn. If the stand is turned through 20° about the line of intersection of the mirrors (the ray still striking both mirrors in turn), by how much does the direction of the final reflected ray change?',
   '0°', ['20°', '40°', '80°'], 'B',
   r'兩次入射角之和等於兩鏡夾角 60°，總偏轉 $=360°-2(60°)=240°$，只與兩鏡夾角有關，與入射角無關。兩鏡一起轉動時夾角不變，所以最後光線方向不變。B：以為與支架轉相同角度；C：用了單鏡的「轉 $2\theta$」；D：把兩塊鏡各計 40°。',
   r'The two angles of incidence add up to the angle between the mirrors, 60°, so the total deviation is $360°-2(60°)=240°$, which depends only on the angle between the mirrors, not on the angle of incidence. Turning the pair together leaves this angle unchanged, so the final ray’s direction does not change. 20°: same as the stand; 40°: the single-mirror "$2\theta$" rule; 80°: 40° for each mirror.')
Q[-1]['opts'] = ['20°', '0°', '40°', '80°']
Q[-1]['why_zh'] = Q[-1]['why_zh'].replace('B：以為與支架轉相同角度', 'A：以為與支架轉相同角度')
CHECK[-1] = (Q[-1]['opts'], '0°', 'B')
# =====================================================================
# rot：SQ 的圖
# =====================================================================
def periscope(L, top=0.0, bot=0.0, labs=True):
    """潛望鏡側視圖。top、bot：上、下平面鏡由 45° 位置（逆時針為正）轉動的角度。"""
    W, Ht = 1.4, 5.0
    ct, cb = (0.7, 4.3), (0.7, 0.7)
    h = 0.7 * math.sqrt(2)
    Mt = (ad(ct, U(135 + top), h), ad(ct, U(-45 + top), h))
    Mb = (ad(cb, U(135 + bot), h), ad(cb, U(-45 + bot), h))
    b = PIC
    b += r'\draw[thick] (0,0) -- (0,3.5) (0,5) -- (1.4,5) -- (1.4,1.5) (1.4,0) -- (0,0);'
    b += mirror(*Mt, side=1) + mirror(*Mb, side=-1)
    pts, idx, last = trace((-1.6, 4.3), 0, [Mt, Mb], nmax=2, tail=2.2)
    b += rays(pts)
    b += node(ad(ct, U(45), 0.95), 'M$_1$', 'right') if False else node((1.45, 4.3), 'M$_1$', 'right')
    b += node((-0.05, 0.7), 'M$_2$', 'left')
    b += node(ad(pts[-1], (0, 0)), LB[L]['eye'], 'right')
    return b + END, pts, idx, last


def protractor(L, inc=140, ref=(40,), newm=None, Rr=2.6):
    """半圓量角器（0° 在右），平面鏡在圓心 O。inc：入射光線所在刻度；ref：反射光線刻度（第二條為虛線）。"""
    O = (0, 0)
    b = PIC
    b += r'\draw[gray] (%.2f,0) arc[start angle=0,end angle=180,radius=%.2f];' % (Rr, Rr)
    for k in range(0, 181, 10):
        p1, p2 = ad(O, U(k), Rr), ad(O, U(k), Rr - (0.22 if k % 30 == 0 else 0.12))
        b += seg(p1, p2, 'gray')
        if k % 30 == 0:
            b += node(ad(O, U(k), Rr + 0.3), r'\footnotesize %d' % k)
    b += mirror((-1.1, 0), (1.1, 0), side=-1)
    if newm is not None:
        b += mirror(ad(O, U(newm), -1.1), ad(O, U(newm), 1.1), side=-1, dashed=True, hatch=False)
    b += ray(ad(O, U(inc), Rr), O)
    for j, r in enumerate(ref):
        b += ray(O, ad(O, U(r), Rr), 'thick' if j == 0 else 'thick,dashed')
    b += dot(O) + node(O, 'O', 'below=7pt')
    return b + END


def sungeo(L, e=30):
    """陽光（仰角 e，由右上方射來）被 P 點的平面鏡水平反射向右，射入建築物的窗。"""
    P0 = (0, 1.3)
    m = e / 2 + 90
    lo = ad(P0, U(m), -1.1)
    b = PIC
    b += r'\draw[thick] (-1.5,0) -- (6.2,0);'
    for k in range(39):
        b += r'\draw[thin] (%.2f,0) -- ++(-0.15,-0.15);' % (-1.4 + k * 0.2)
    b += mirror(ad(P0, U(m), -1.1), ad(P0, U(m), 1.1), side=1)
    b += r'\draw[thick] %s -- (%.3f,0);' % (C(lo), lo[0])
    b += ray(ad(P0, U(e), 4.0), P0)
    b += ray(P0, (5.0, P0[1]))
    b += r'\draw[thick] (5.0,0) -- (5.0,1.0) (5.0,1.6) -- (5.0,3.3) -- (6.2,3.3);'
    b += node((5.6, 2.4), LB[L]['bld'])
    b += node((5.0, 1.3), LB[L]['win'], 'right')
    b += arc(P0, 1.3, 0, e, d0(e), lr=1.65)
    b += node(ad(P0, U(e), 4.0), LB[L]['sun'], 'above')
    b += dot(P0) + node(P0, 'P', 'left=5pt')
    return b + END


LB['zh'].update({'bld': '建築物', 'win': '窗', 'eye': '眼睛'})
LB['en'].update({'bld': 'building', 'win': 'window', 'eye': 'eye'})


def grid2(L, nx=12, d=3, y0=1.5, sz=0.45):
    """方格上的兩塊平行鏡（每格 sz cm），光線由左端 y0 格高處射入，斜率 -3/4（每 4 格降 3 格）。"""
    b = PIC
    b += r'\draw[step=%.2f,gray!45,very thin] (%.2f,%.2f) grid (%.2f,%.2f);' % (sz, -2 * sz, -1 * sz, (nx + 2) * sz, (d + 1) * sz)
    M = [((0, 0), (nx * sz, 0)), ((0, d * sz), (nx * sz, d * sz))]
    b += mirror(*M[0], side=-1) + mirror(*M[1], side=1)
    st_ = (-2 * sz, (y0 + 1.5) * sz)
    pts, idx, last = trace(st_, math.degrees(math.atan2(-3, 4)), M, nmax=10, tail=0)
    # 在 x = nx*sz 截斷
    q = pts[-2]
    dd = U(last)
    tcut = ((nx + 1.2) * sz - q[0]) / dd[0]
    pts[-1] = ad(q, dd, tcut)
    b += rays(pts)
    b += node(M[0][1], 'M$_1$', 'right') + node(M[1][1], 'M$_2$', 'right')
    return b + END, pts, idx


# =====================================================================
# rot：SQ
# =====================================================================
# RS1 易：轉盤，鏡轉 10° 使入射角減少
i, t = 25, 10
sq(R, 1,
   r'一條光線以入射角 25° 射到平面鏡上的 O 點。入射光線保持不變，把平面鏡繞 O 按逆時針方向由 M$_1$ 轉動 10° 到 M$_2$（虛線），如圖所示。圖中的虛線光線是新的反射光線。',
   r'A ray strikes a plane mirror at O with an angle of incidence of 25°. Keeping the incident ray unchanged, the mirror is turned anticlockwise through 10° about O from M$_1$ to M$_2$ (dashed), as shown. The dashed ray in the figure is the new reflected ray.',
   [P(1, 1, r'寫出平面鏡在 M$_1$ 時的反射角。', r'State the angle of reflection when the mirror is at M$_1$.',
      r'25°', r'25°', '1A'),
    P(2, 2, r'平面鏡在 M$_2$ 時，求入射角及入射光線與反射光線之間的角。', r'With the mirror at M$_2$, find the angle of incidence and the angle between the incident ray and the reflected ray.',
      r'法線亦轉 10°，靠近入射光線：入射角 $=25°-10°=15°$ \quad 1A\\兩光線之間的角 $=2\times15°=30°$ \quad 1A',
      r'The normal also turns 10° towards the incident ray: angle of incidence $=25°-10°=15°$ \quad 1A\\Angle between the rays $=2\times15°=30°$ \quad 1A', '1A+1A'),
    P(1, 2, r'反射光線轉動了多少？', r'Through what angle has the reflected ray turned?',
      r'$50°-30°=20°$（即 $2\times10°$）\quad 1A', r'$50°-30°=20°$ (i.e. $2\times10°$) \quad 1A', '1A')],
   **figs(lambda L: turn(L, i=25, th=10)))

# RS2 易：牆上光點
D, t = 1.8, 5
x = D * tand(2 * t)
sq(R, 1,
   r'激光筆的光束被平面鏡在 O 點反射，起初反射光束垂直射到 1.8 m 外的牆上 S$_0$ 點，如圖所示。入射光束保持不變。',
   r'The beam of a laser pen is reflected by a plane mirror at O. Initially the reflected beam strikes a wall 1.8 m away perpendicularly at S$_0$, as shown. The incident beam is kept unchanged.',
   [P(1, 1, r'平面鏡繞 O 轉動 5°。反射光束轉動了多少？', r'The mirror is turned through 5° about O. Through what angle does the reflected beam turn?',
      r'$2\times5°=10°$ \quad 1A', r'$2\times5°=10°$ \quad 1A', '1A'),
    P(2, 2, r'求光點由 S$_0$ 移到 S 的距離。', r'Find the distance moved by the spot from S$_0$ to S.',
      r'$\mathrm{S_0S}=1.8\tan10°$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2), r'$\mathrm{S_0S}=1.8\tan10°$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2), '1M+1A'),
    P(2, 2, r'要令光點移到 S$_0$ 上方 1.8 m 處，平面鏡須由原來位置轉動多少？', r'Through what angle must the mirror be turned from its original position to move the spot to 1.8 m above S$_0$?',
      r'反射光束須轉 $\tan^{-1}\dfrac{1.8}{1.8}=45°$ \quad 1M\\平面鏡轉 $45°\div2=22.5°$ \quad 1A', r'The beam must turn $\tan^{-1}\dfrac{1.8}{1.8}=45°$ \quad 1M\\The mirror turns $45°\div2=22.5°$ \quad 1A', '1M+1A')],
   **figs(wallspot, th=5, lab_D='1.8 m'))

# RS3 易：量角器讀數
sq(R, 1,
   r'一塊平面鏡豎立在一個半圓量角器的圓心 O，起初鏡面沿着 0°–180° 線。一條光線沿 140° 刻度線射向 O，反射光線沿 40° 刻度線離開。入射光線保持不變，把平面鏡繞 O 按逆時針方向轉動（虛線），新的反射光線（虛線）沿 64° 刻度線離開，如圖所示。',
   r'A plane mirror stands at the centre O of a semicircular protractor, its surface initially along the 0°–180° line. A ray travels towards O along the 140° line and the reflected ray leaves along the 40° line. Keeping the incident ray unchanged, the mirror is turned anticlockwise about O (dashed), and the new reflected ray (dashed) leaves along the 64° line, as shown.',
   [P(1, 1, r'反射光線轉動了多少？', r'Through what angle has the reflected ray turned?', r'$64°-40°=24°$ \quad 1A', r'$64°-40°=24°$ \quad 1A', '1A'),
    P(1, 1, r'平面鏡轉動了多少？', r'Through what angle has the mirror turned?', r'$24°\div2=12°$ \quad 1A', r'$24°\div2=12°$ \quad 1A', '1A'),
    P(2, 2, r'求平面鏡轉動後的入射角。', r'Find the angle of incidence after the mirror is turned.',
      r'新法線沿 $90°+12°=102°$ 刻度線 \quad 1M\\入射角 $=140°-102°=38°$ \quad 1A（或 $(140°-64°)\div2=38°$）',
      r'The new normal lies along the $90°+12°=102°$ line \quad 1M\\Angle of incidence $=140°-102°=38°$ \quad 1A (or $(140°-64°)\div2=38°$)', '1M+1A')],
   **figs(protractor, inc=140, ref=(40, 64), newm=12))
assert 2 * 102 - 140 == 64

# RS4 易：潛望鏡
fz = periscope('zh')[0]
fe = periscope('en')[0]
sq(R, 1,
   r'圖中所示為一個潛望鏡的側視圖。兩塊平面鏡 M$_1$ 和 M$_2$ 互相平行，各與豎直的鏡筒成 45°。一條來自遠處物體的水平光線射到 M$_1$ 上。',
   r'The figure shows the side view of a periscope. The two plane mirrors M$_1$ and M$_2$ are parallel, each at 45° to the vertical tube. A horizontal ray from a distant object strikes M$_1$.',
   [P(2, 2, r'求光線在 M$_1$ 的入射角，並由此說明光線被 M$_1$ 反射後沿豎直方向向下行進。', r'Find the angle of incidence of the ray at M$_1$ and hence explain why the ray travels vertically downwards after reflection by M$_1$.',
      r'入射角 $=45°$ \quad 1A\\入射光線與反射光線之間的角 $=2\times45°=90°$，所以反射光線豎直向下 \quad 1',
      r'Angle of incidence $=45°$ \quad 1A\\The angle between the incident and reflected rays is $2\times45°=90°$, so the reflected ray is vertical \quad 1', '1A+1'),
    P(2, 2, r'若 M$_1$ 鬆脫並轉動了 2°（M$_2$ 不變），離開潛望鏡的光線與水平方向成多少度？', r'If M$_1$ becomes loose and turns through 2° (M$_2$ unchanged), what angle does the ray leaving the periscope make with the horizontal?',
      r'被 M$_1$ 反射的光線轉 $2\times2°=4°$ \quad 1M\\離開的光線與水平成 4° \quad 1A', r'The ray reflected by M$_1$ turns $2\times2°=4°$ \quad 1M\\The emerging ray makes 4° with the horizontal \quad 1A', '1M+1A')],
   fig_zh=fz, fig_en=fe)
pz = periscope('zh', top=2)
assert abs(abs(pz[3]) - 4) < 1e-6

# RS5 易：定日鏡
sq(R, 1,
   r'在一個太陽能發電廠，定日鏡（可轉動的平面鏡）把陽光反射到塔頂一個固定的接收器上。太陽在天空中的位置每小時改變約 15°。假設太陽的移動在入射面內。',
   r'In a solar power plant, heliostats (plane mirrors that can be turned) reflect sunlight onto a fixed receiver at the top of a tower. The position of the Sun in the sky changes by about 15° per hour. Assume that the Sun moves in the plane of incidence.',
   [P(1, 1, r'在 3 小時內，陽光的入射方向改變了多少？', r'By how much does the direction of the incident sunlight change in 3 hours?',
      r'$15°\times3=45°$ \quad 1A', r'$15°\times3=45°$ \quad 1A', '1A'),
    P(2, 2, r'在這 3 小時內，定日鏡要轉動多少，反射光才一直射到接收器上？解釋你的答案。', r'Through what angle must a heliostat turn in these 3 hours to keep the reflected light on the receiver? Explain your answer.',
      r'反射光線方向不變，法線要平分入射光線與反射光線之間的角，法線只轉入射光線所轉的一半 \quad 1\\鏡轉 $45°\div2=22.5°$ \quad 1A',
      r'The reflected ray is fixed and the normal must bisect the angle between the incident and reflected rays, so the normal turns half as much as the incident ray \quad 1\\The mirror turns $45°\div2=22.5°$ \quad 1A', '1+1A'),
    P(2, 2, r'一名技術員錯誤地設定定日鏡在這 3 小時內與太陽轉動相同的角度（45°）。到第 3 小時完結時，反射光的方向偏離了接收器多少度？', r'A technician wrongly sets a heliostat to turn through the same angle as the Sun (45°) in these 3 hours. At the end of the 3 hours, by how many degrees is the reflected light off the direction of the receiver?',
      r'鏡多轉了 $45°-22.5°=22.5°$ \quad 1M\\反射光偏離 $2\times22.5°=45°$ \quad 1A', r'The mirror has turned an extra $45°-22.5°=22.5°$ \quad 1M\\The reflected light is off by $2\times22.5°=45°$ \quad 1A', '1M+1A')])

# RS6 易：數據表
rows6 = [('鏡轉動的角 $\\theta$', '0°', '5°', '10°', '15°', '20°'), ('反射光線轉動的角 $\\phi$', '0°', '10.5°', '19.5°', '30.5°', '40.0°')]
rows6e = [('Angle turned by mirror $\\theta$', '0°', '5°', '10°', '15°', '20°'), ('Angle turned by reflected ray $\\phi$', '0°', '10.5°', '19.5°', '30.5°', '40.0°')]
sq(R, 1,
   r'一名學生研究平面鏡轉動時反射光線的轉動。入射光線保持不變，她記錄鏡轉動的角 $\theta$ 及反射光線轉動的角 $\phi$，結果如下表。',
   r'A student investigates how the reflected ray turns when a plane mirror is turned. Keeping the incident ray unchanged, she records the angle $\theta$ turned by the mirror and the angle $\phi$ turned by the reflected ray. The results are shown in the table.',
   [P(1, 2, r'由數據寫出 $\phi$ 與 $\theta$ 的關係。', r'From the data, state the relationship between $\phi$ and $\theta$.',
      r'$\phi\approx2\theta$（反射光線轉動的角是鏡轉動的兩倍）\quad 1', r'$\phi\approx2\theta$ (the reflected ray turns through twice the angle turned by the mirror) \quad 1', '1'),
    P(1, 1, r'預測當 $\theta=32°$ 時 $\phi$ 的值。', r'Predict the value of $\phi$ when $\theta=32°$.', r'$\phi=64°$ \quad 1A', r'$\phi=64°$ \quad 1A', '1A'),
    P(1, 2, r'數據並非完全符合 (a) 的關係。寫出一個可能的原因。', r'The data do not fit the relationship in (a) exactly. Suggest one possible reason.',
      r'光線有一定闊度，難以準確判斷光線的中心位置／量角器讀數誤差（任何一個合理答案）\quad 1', r'The ray has a finite width so its centre is hard to locate / reading error of the protractor (any one reasonable answer) \quad 1', '1')],
   fig_zh=tab(rows6, '|l|c|c|c|c|c|'), fig_en=tab(rows6e, '|l|c|c|c|c|c|'))

# RS7 中：兩鏡成 60°
a, bt = 60, 40
fz, pts, idx, last = wedge('zh', a, bt, start=2.4)
fe = wedge('en', a, bt, start=2.4)[0]
i2 = inc(pts, idx, wedge_m(a), 1)
dev = (180 - 2 * (90 - bt)) + (180 - 2 * i2)
assert idx[:2] == [0, 1] and abs(i2 - 10) < 1e-6 and abs(dev - 240) < 1e-6
sq(R, 2,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 60°。一條光線射到 M$_1$ 上，與 M$_1$ 的鏡面成 40°，反射後射到 M$_2$ 再被反射，如圖所示。',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 60°. A ray strikes M$_1$ at 40° to its surface and, after reflection, strikes M$_2$ and is reflected again, as shown.',
   [P(1, 1, r'寫出光線在 M$_1$ 的入射角。', r'State the angle of incidence at M$_1$.', r'$90°-40°=50°$ \quad 1A', r'$90°-40°=50°$ \quad 1A', '1A'),
    P(2, 3, r'求光線在 M$_2$ 的入射角。', r'Find the angle of incidence at M$_2$.',
      r'光線與 M$_2$ 鏡面的夾角 $=180°-60°-40°=80°$ \quad 1M\\入射角 $=90°-80°=10°$ \quad 1A', r'Angle between the ray and the surface of M$_2$ $=180°-60°-40°=80°$ \quad 1M\\Angle of incidence $=90°-80°=10°$ \quad 1A', '1M+1A'),
    P(2, 3, r'求光線經兩次反射後行進方向共偏轉的角度（兩次偏轉按同一轉動方向相加）。', r'Find the total angle through which the direction of the ray is deviated by the two reflections (add the two deviations, which are in the same sense).',
      r'$(180°-2\times50°)+(180°-2\times10°)=80°+160°$ \quad 1M\\$=240°$ \quad 1A\\（總偏轉大於 180°：最後行進方向與原來方向之間的夾角為 $360°-240°=120°$。）', r'$(180°-2\times50°)+(180°-2\times10°)=80°+160°$ \quad 1M\\$=240°$ \quad 1A\\(The total deviation exceeds 180°: the angle between the final and original directions of travel is $360°-240°=120°$.)', '1M+1A')],
   fig_zh=fz, fig_en=fe)

# RS8 中：電流計光槓桿
D = 0.90
x8 = D * tand(3.0)
th8 = math.degrees(math.atan(0.063 / D)) / 2
sq(R, 2,
   r'某電流計的線圈上裝有一塊小平面鏡。一束固定的光射到鏡上，反射光束射到 0.90 m 外一把刻度尺上形成光點；起初反射光束與刻度尺垂直。線圈轉動時，平面鏡隨之轉動。',
   r'A small plane mirror is attached to the coil of a galvanometer. A fixed light beam strikes the mirror and the reflected beam forms a light spot on a scale 0.90 m away; initially the reflected beam is perpendicular to the scale. When the coil turns, the mirror turns with it.',
   [P(2, 2, r'線圈轉動了 1.5°。求光點在刻度尺上移動的距離。', r'The coil turns through 1.5°. Find the distance moved by the spot along the scale.',
      r'反射光束轉 3.0°，距離 $=0.90\tan3.0°$ \quad 1M\\$=%s$ m（%s cm）\quad 1A' % (sf(x8, 2), sf(x8 * 100, 2)), r'The beam turns 3.0°; distance $=0.90\tan3.0°$ \quad 1M\\$=%s$ m (%s cm) \quad 1A' % (sf(x8, 2), sf(x8 * 100, 2)), '1M+1A'),
    P(2, 2, r'另一次量度中，光點移動了 6.3 cm。求線圈轉動的角度。', r'In another measurement the spot moves 6.3 cm. Find the angle turned by the coil.',
      r'$2\theta=\tan^{-1}\dfrac{0.063}{0.90}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (dg(2 * th8, 1), dg(th8, 1)), r'$2\theta=\tan^{-1}\dfrac{0.063}{0.90}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (dg(2 * th8, 1), dg(th8, 1)), '1M+1A'),
    P(2, 3, r'寫出用反射光束代替一枝金屬指針的兩個好處。', r'State two advantages of using a reflected light beam instead of a metal pointer.',
      r'反射光束轉動的角是線圈的兩倍，令讀數更明顯 \quad 1\\光束沒有質量，可當作很長的「指針」而不影響線圈轉動 \quad 1',
      r'The beam turns through twice the angle of the coil, magnifying the reading \quad 1\\The beam has no mass, so it acts as a very long "pointer" without affecting the motion of the coil \quad 1', '1+1')])
assert dg(th8, 1) == '2.0°'

# RS9 中：激光表演，轉鏡每秒 4 圈
f = 4
tsweep = (30 / 360) / f
sq(R, 2,
   r'在一個激光表演中，一塊平面鏡以每秒 4 圈的速率繞一條在鏡面上的豎直軸勻速轉動。一束固定的水平激光射到鏡的轉軸上，反射光束在場館內水平地轉動。',
   r'In a laser show, a plane mirror rotates steadily at 4 revolutions per second about a vertical axis in its surface. A fixed horizontal laser beam strikes the mirror at the axis, and the reflected beam turns horizontally around the hall.',
   [P(1, 1, r'反射光束每秒轉多少圈？', r'How many revolutions per second does the reflected beam make?', r'8 \quad 1A', r'8 \quad 1A', '1A'),
    P(1, 1, r'求反射光束轉一圈所需的時間。', r'Find the time for the reflected beam to make one revolution.', r'$\dfrac{1}{8}=0.125$ s \quad 1A', r'$\dfrac{1}{8}=0.125$ s \quad 1A', '1A'),
    P(2, 3, r'由平面鏡看，舞台的兩端之間成 60°。求反射光束由舞台一端掃到另一端所需的時間。', r'Seen from the mirror, the two ends of the stage are 60° apart. Find the time taken for the reflected beam to sweep from one end of the stage to the other.',
      r'鏡要轉 $60°\div2=30°$，即 $\dfrac{30}{360}$ 圈 \quad 1M\\時間 $=\dfrac{30/360}{4}=%s$ s \quad 1A' % sf(tsweep, 2), r'The mirror turns $60°\div2=30°$, i.e. $\dfrac{30}{360}$ revolution \quad 1M\\Time $=\dfrac{30/360}{4}=%s$ s \quad 1A' % sf(tsweep, 2), '1M+1A')])

# RS10 中：十二面鏡鼓
n, f = 12, 25
sq(R, 2,
   r'一部條碼掃描器內有一個正十二邊形的轉鼓，十二個側面都是平面鏡，轉鼓以每秒 25 圈勻速轉動。一束固定的激光射到轉鼓上；轉鼓每轉過一面，反射光束便掃過條碼一次。',
   r'A barcode scanner contains a rotating drum in the shape of a regular 12-sided polygon, each side being a plane mirror. The drum rotates steadily at 25 revolutions per second. A fixed laser beam strikes the drum; each time the drum turns through one face, the reflected beam sweeps across the barcode once.',
   [P(1, 1, r'轉鼓轉過一面時轉動了多少？', r'Through what angle does the drum turn as one face passes?', r'$360°\div12=30°$ \quad 1A', r'$360°\div12=30°$ \quad 1A', '1A'),
    P(1, 1, r'反射光束每次掃過的角是多少？', r'Through what angle does the reflected beam sweep each time?', r'$2\times30°=60°$ \quad 1A', r'$2\times30°=60°$ \quad 1A', '1A'),
    P(2, 2, r'求反射光束每秒掃過的次數及每次掃描所需的時間。', r'Find the number of sweeps per second and the time for each sweep.',
      r'$12\times25=300$ 次 \quad 1A\\每次 $\dfrac{1}{300}=%s$ s \quad 1A' % sf(1 / 300, 2), r'$12\times25=300$ sweeps \quad 1A\\each takes $\dfrac{1}{300}=%s$ s \quad 1A' % sf(1 / 300, 2), '1A+1A'),
    P(1, 2, r'若改用正八邊形轉鼓，每次掃過的角會怎樣改變？', r'If a regular octagonal drum were used instead, how would the angle of each sweep change?',
      r'增大（每面轉 45°，掃過 90°）\quad 1', r'It increases (each face turns 45°, giving a sweep of 90°) \quad 1', '1')])

# RS11 中：方格上的平行鏡
fz, pts11, idx11 = grid2('zh')
fe = grid2('en')[0]
assert idx11 == [0, 1, 0]
i11 = 90 - math.degrees(math.atan(3 / 4))
sq(R, 2,
   r'圖中方格每格的邊長代表 1 cm。兩塊長 12 cm 的平面鏡 M$_1$ 和 M$_2$ 互相平行，鏡面相向，相距 3 cm。一條光線由兩鏡左端的中間射入，每向右行 4 cm 便向下（或向上）行 3 cm，在兩鏡之間來回反射。',
   r'Each square of the grid represents 1 cm. Two plane mirrors M$_1$ and M$_2$, each 12 cm long, are parallel with their reflecting surfaces facing each other, 3 cm apart. A ray enters midway between the left ends of the mirrors; for every 4 cm it travels to the right it moves 3 cm downwards (or upwards), being reflected back and forth between the mirrors.',
   [P(2, 2, r'求光線在 M$_1$ 的第一次反射的入射角。', r'Find the angle of incidence at the first reflection on M$_1$.',
      r'光線與鏡面的夾角 $=\tan^{-1}\dfrac{3}{4}=%s$ \quad 1M\\入射角 $=90°-%s=%s$ \quad 1A' % (dg(90 - i11, 1), dg(90 - i11, 1), dg(i11, 1)),
      r'Angle between the ray and the mirror $=\tan^{-1}\dfrac{3}{4}=%s$ \quad 1M\\Angle of incidence $=90°-%s=%s$ \quad 1A' % (dg(90 - i11, 1), dg(90 - i11, 1), dg(i11, 1)), '1M+1A'),
    P(1, 1, r'光線離開兩鏡之間的空間前，共被反射多少次？', r'How many reflections does the ray undergo before leaving the space between the mirrors?',
      r'3 次（在 2 cm、6 cm 及 10 cm 處）\quad 1A', r'3 (at 2 cm, 6 cm and 10 cm) \quad 1A', '1A'),
    P(2, 3, r'把 M$_2$ 移近，使兩鏡相距 1.5 cm，光線仍由兩鏡左端的中間以相同方向射入。光線現在共被反射多少次？解釋為何次數改變。', r'M$_2$ is moved so that the mirrors are 1.5 cm apart, and the ray again enters midway between the left ends in the same direction. How many reflections are there now? Explain why the number changes.',
      r'相鄰反射點只相距 2 cm（在 1、3、5、7、9、11 cm 處），共 6 次 \quad 1A\\光線方向不變，兩鏡距離減半，光線每次橫越兩鏡所走的水平距離亦減半，所以反射次數加倍 \quad 1',
      r'Neighbouring points of reflection are now only 2 cm apart (at 1, 3, 5, 7, 9, 11 cm): 6 reflections \quad 1A\\The direction is unchanged, so halving the separation halves the horizontal distance per crossing, doubling the number of reflections \quad 1', '1A+1')],
   fig_zh=fz, fig_en=fe)
# RS12 中：實驗驗證「鏡轉 θ，反射光線轉 2θ」
sq(R, 2,
   r'一名學生要用以下儀器驗證「入射光線不變時，平面鏡轉動 $\theta$，反射光線轉動 $2\theta$」：光線箱、一塊平面鏡、一個可轉動並有角度刻度的轉盤、白紙及鉛筆。',
   r'A student wants to verify that "with the incident ray unchanged, when a plane mirror turns through $\theta$, the reflected ray turns through $2\theta$", using a ray box, a plane mirror, a turntable that can be rotated and has an angular scale, white paper and a pencil.',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
      r'把平面鏡豎立在轉盤上，使鏡面通過轉盤的中心；把光線箱固定，令光線射到鏡面在轉盤中心的一點 \quad 1\\在白紙上標記反射光線的位置（例如在光線上點兩點再連線）\quad 1\\把轉盤轉動一個已知角度 $\theta$（例如 10°），再標記新的反射光線，量度兩條反射光線之間的角；改變 $\theta$ 重複 \quad 1',
      r'Stand the mirror on the turntable with its surface through the centre; fix the ray box so the ray strikes the mirror at the centre of the turntable \quad 1\\Mark the position of the reflected ray on the white paper (e.g. two dots joined by a line) \quad 1\\Turn the turntable through a known angle $\theta$ (e.g. 10°), mark the new reflected ray and measure the angle between the two reflected rays; repeat for other values of $\theta$ \quad 1', '1+1+1'),
    P(1, 2, r'為何光線要射到轉盤中心（即轉軸）上的一點？', r'Why should the ray strike the mirror at the centre of the turntable (i.e. on the axis of rotation)?',
      r'令鏡轉動時入射點不變，兩條反射光線都由同一點出發，方便量度它們之間的角 \quad 1', r'So that the point of incidence does not move when the mirror turns; both reflected rays start from the same point, making the angle between them easy to measure \quad 1', '1'),
    P(1, 2, r'學生把轉盤轉動 10° 時，量得反射光線轉動了 19°。寫出一個可能令結果不準確的原因。', r'When the student turned the turntable through 10°, the reflected ray was found to turn through 19°. Suggest one reason that may make the result inaccurate.',
      r'光線太闊，難以準確標記其中心／鏡面不在轉軸上／轉盤刻度讀數誤差（任何一個）\quad 1', r'The ray is too wide to mark its centre accurately / the mirror surface is not on the axis / reading error on the turntable scale (any one) \quad 1', '1')])

# RS13 中：與水平成 30° 的鏡，水平光線
fz = one('zh', phi=30, i=60, marks=(), N=True, extra=arc((0, 0), 0.85, 180, 210, d0(30), lr=1.2))
fe = one('en', phi=30, i=60, marks=(), N=True, extra=arc((0, 0), 0.85, 180, 210, d0(30), lr=1.2))
sq(R, 2,
   r'一塊平面鏡與水平成 30°。一條水平光線射到鏡上的 O 點，如圖所示（虛線為法線）。',
   r'A plane mirror is inclined at 30° to the horizontal. A horizontal ray strikes the mirror at O, as shown (the dashed line is the normal).',
   [P(1, 1, r'求入射角。', r'Find the angle of incidence.', r'$90°-30°=60°$ \quad 1A', r'$90°-30°=60°$ \quad 1A', '1A'),
    P(2, 2, r'求反射光線與水平方向的夾角。', r'Find the angle between the reflected ray and the horizontal.',
      r'反射光線與鏡面亦成 30° \quad 1M\\與水平的夾角 $=30°+30°=60°$ \quad 1A', r'The reflected ray also makes 30° with the mirror \quad 1M\\Angle with the horizontal $=30°+30°=60°$ \quad 1A', '1M+1A'),
    P(2, 2, r'入射光線保持不變。平面鏡要繞 O 按哪個方向轉動多少，反射光線才會豎直向上？', r'The incident ray is kept unchanged. In which sense and through what angle must the mirror be turned about O so that the reflected ray goes vertically upwards?',
      r'反射光線須由 60° 轉到 90°，即按逆時針方向轉 30° \quad 1M\\鏡按逆時針方向轉 15°（鏡變為與水平成 45°）\quad 1A', r'The reflected ray must turn from 60° to 90°, i.e. 30° anticlockwise \quad 1M\\The mirror turns 15° anticlockwise (to 45° to the horizontal) \quad 1A', '1M+1A')],
   fig_zh=fz, fig_en=fe)

# RS14 中：角反射器（互相垂直）
a, bt = 90, 40
fz, pts, idx, last = wedge('zh', a, bt, start=2.4)
fe = wedge('en', a, bt, start=2.4)[0]
i2 = inc(pts, idx, wedge_m(a), 1)
assert abs(i2 - 40) < 1e-6
sq(R, 2,
   r'單車反光片的每一組反射面可看作兩塊互相垂直的平面鏡 M$_1$ 和 M$_2$。一條來自汽車車頭燈的光線射到 M$_1$ 上，與 M$_1$ 的鏡面成 40°，反射後射到 M$_2$，如圖所示。',
   r'Each set of reflecting surfaces in a bicycle reflector can be regarded as two plane mirrors M$_1$ and M$_2$ perpendicular to each other. A ray from a car headlamp strikes M$_1$ at 40° to its surface and, after reflection, strikes M$_2$, as shown.',
   [P(2, 2, r'求光線在 M$_2$ 的入射角。', r'Find the angle of incidence at M$_2$.',
      r'光線與 M$_2$ 鏡面的夾角 $=180°-90°-40°=50°$ \quad 1M\\入射角 $=90°-50°=40°$ \quad 1A', r'Angle between the ray and M$_2$ $=180°-90°-40°=50°$ \quad 1M\\Angle of incidence $=90°-50°=40°$ \quad 1A', '1M+1A'),
    P(2, 3, r'計算光線經兩次反射後共偏轉的角度，並由此說明最後的反射光線的方向。', r'Calculate the total deviation of the ray after the two reflections and hence describe the direction of the final reflected ray.',
      r'$(180°-2\times50°)+(180°-2\times40°)=80°+100°=180°$ \quad 1M\\最後的光線與入射光線平行，方向相反（射回汽車）\quad 1A', r'$(180°-2\times50°)+(180°-2\times40°)=80°+100°=180°$ \quad 1M\\The final ray is parallel to the incident ray but opposite in direction (back towards the car) \quad 1A', '1M+1A'),
    P(2, 3, r'解釋為何不論車頭燈的光以甚麼角度射到反光片上，光都會被反射回汽車的方向。', r'Explain why light from the headlamps is reflected back towards the car whatever the angle at which it strikes the reflector.',
      r'兩次入射角之和必為 90°（三角形內角和）\quad 1\\總偏轉 $=360°-2\times90°=180°$，與入射角無關 \quad 1', r'The two angles of incidence always add up to 90° (angle sum of the triangle) \quad 1\\Total deviation $=360°-2\times90°=180°$, independent of the angle of incidence \quad 1', '1+1')],
   fig_zh=fz, fig_en=fe)

# RS15 中：激光對準
sq(R, 2,
   r'一束激光以入射角 32° 射到一塊平面鏡上。入射光束保持不變。',
   r'A laser beam strikes a plane mirror at an angle of incidence of 32°. The incident beam is kept unchanged.',
   [P(1, 1, r'平面鏡最少要轉動多少，反射光束才會沿入射光束返回？', r'What is the smallest angle through which the mirror must be turned so that the reflected beam returns along the incident beam?',
      r'32° \quad 1A', r'32° \quad 1A', '1A'),
    P(2, 2, r'平面鏡到達 (a) 的位置後，再向同一方向轉動 10°。求現在入射光束與反射光束之間的角。', r'After reaching the position in (a), the mirror is turned a further 10° in the same sense. Find the angle between the incident and reflected beams now.',
      r'入射角 $=10°$ \quad 1M\\兩光束之間的角 $=2\times10°=20°$ \quad 1A', r'Angle of incidence $=10°$ \quad 1M\\Angle between the beams $=2\times10°=20°$ \quad 1A', '1M+1A'),
    P(2, 2, r'由開始到現在，反射光束共轉動了多少？', r'From the start until now, through what total angle has the reflected beam turned?',
      r'鏡共轉 $32°+10°=42°$ \quad 1M\\反射光束轉 $2\times42°=84°$ \quad 1A', r'The mirror has turned $32°+10°=42°$ in total \quad 1M\\The reflected beam turns $2\times42°=84°$ \quad 1A', '1M+1A')])

# RS16 中：兩鏡成 120°
a, i1 = 120, 50
fz, pts, idx, last = wedge('zh', a, 90 - i1, start=2.0, R1=3.6, R2=4.15, ar=0.45, lin=2.2, tail=2.2, m2lab=0.45)
fe = wedge('en', a, 90 - i1, start=2.0, R1=3.6, R2=4.15, ar=0.45, lin=2.2, tail=2.2, m2lab=0.45)[0]
i2 = inc(pts, idx, wedge_m(a, R1=3.6, R2=4.15), 1)
assert idx[:2] == [0, 1] and abs(i2 - 70) < 1e-6
sq(R, 2,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 120°。一條光線以入射角 50° 射到 M$_1$ 上，反射後射到 M$_2$ 再被反射，如圖所示。',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is 120°. A ray strikes M$_1$ at an angle of incidence of 50° and, after reflection, strikes M$_2$ and is reflected again, as shown.',
   [P(1, 1, r'寫出被 M$_1$ 反射的光線與 M$_1$ 鏡面的夾角。', r'State the angle between the ray reflected by M$_1$ and the surface of M$_1$.', r'$90°-50°=40°$ \quad 1A', r'$90°-50°=40°$ \quad 1A', '1A'),
    P(2, 3, r'求光線在 M$_2$ 的入射角。', r'Find the angle of incidence at M$_2$.',
      r'光線與 M$_2$ 鏡面的夾角 $=180°-120°-40°=20°$ \quad 1M\\入射角 $=90°-20°=70°$ \quad 1A', r'Angle between the ray and M$_2$ $=180°-120°-40°=20°$ \quad 1M\\Angle of incidence $=90°-20°=70°$ \quad 1A', '1M+1A'),
    P(2, 3, r'求光線經兩次反射後共偏轉的角度。', r'Find the total deviation of the ray after the two reflections.',
      r'$(180°-2\times50°)+(180°-2\times70°)$ \quad 1M\\$=80°+40°=120°$ \quad 1A', r'$(180°-2\times50°)+(180°-2\times70°)$ \quad 1M\\$=80°+40°=120°$ \quad 1A', '1M+1A')],
   fig_zh=fz, fig_en=fe)

# =========== 難 ===========
# RS17 難：兩鏡成 40°，一般證明
a, i1 = 40, 12
fz, pts, idx, last = wedge('zh', a, 90 - i1, start=2.9, R1=3.6, R2=3.6, lab_beta=False, ar=0.7)
fe = wedge('en', a, 90 - i1, start=2.9, R1=3.6, R2=3.6, lab_beta=False, ar=0.7)[0]
i2 = inc(pts, idx, wedge_m(a, R1=3.6, R2=3.6), 1)
assert idx[:2] == [0, 1] and abs(i2 - 28) < 1e-6
sq(R, 3,
   r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 $\alpha=40°$。一條光線以入射角 $i_1=12°$ 射到 M$_1$ 上，反射後以入射角 $i_2$ 射到 M$_2$ 再被反射，如圖所示。',
   r'The angle between two plane mirrors M$_1$ and M$_2$ is $\alpha=40°$. A ray strikes M$_1$ at an angle of incidence $i_1=12°$ and, after reflection, strikes M$_2$ at an angle of incidence $i_2$ and is reflected again, as shown.',
   [P(2, 2, r'求 $i_2$。', r'Find $i_2$.',
      r'光線與 M$_2$ 鏡面的夾角 $=180°-40°-(90°-12°)=62°$ \quad 1M\\$i_2=90°-62°=28°$ \quad 1A', r'Angle between the ray and M$_2$ $=180°-40°-(90°-12°)=62°$ \quad 1M\\$i_2=90°-62°=28°$ \quad 1A', '1M+1A'),
    P(2, 3, r'證明對任何兩鏡夾角 $\alpha$，$i_1+i_2=\alpha$。', r'Show that $i_1+i_2=\alpha$ for any angle $\alpha$ between the mirrors.',
      r'三角形內角和：$\alpha+(90°-i_1)+(90°-i_2)=180°$ \quad 1M\\所以 $i_1+i_2=\alpha$ \quad 1', r'Angle sum of the triangle: $\alpha+(90°-i_1)+(90°-i_2)=180°$ \quad 1M\\Hence $i_1+i_2=\alpha$ \quad 1', '1M+1'),
    P(1, 2, r'由此求光線的總偏轉角（兩次偏轉按同一轉動方向相加）。', r'Hence find the total deviation of the ray (add the two deviations, which are in the same sense).',
      r'$(180°-2i_1)+(180°-2i_2)=360°-2\alpha=280°$ \quad 1A\\（即光線按同一方向轉了 280°；最後行進方向與原來方向之間的夾角為 $360°-280°=80°$。）', r'$(180°-2i_1)+(180°-2i_2)=360°-2\alpha=280°$ \quad 1A\\(i.e. the ray turns through 280° in one sense; the angle between the final and original directions of travel is $360°-280°=80°$.)', '1A'),
    P(2, 3, r'把兩塊鏡一起繞交線轉動 5°（光線仍先後射到兩塊鏡上），入射光線不變。最後反射光線的方向會否改變？解釋你的答案。', r'The two mirrors are turned together through 5° about their line of intersection (the ray still striking both mirrors in turn), with the incident ray unchanged. Does the direction of the final reflected ray change? Explain your answer.',
      r'不會 \quad 1\\總偏轉 $360°-2\alpha$ 只與兩鏡夾角有關，兩鏡一起轉動時 $\alpha$ 不變 \quad 1', r'No \quad 1\\The total deviation $360°-2\alpha$ depends only on the angle between the mirrors, which is unchanged when they turn together \quad 1', '1+1')],
   fig_zh=fz, fig_en=fe)

# RS18 難：光點移動不均勻
D = 2.0
ys = [D * tand(2 * t) for t in (5, 10, 15)]
sq(R, 3,
   r'激光筆的光束被平面鏡在 O 點反射，起初反射光束垂直射到 2.0 m 外的牆上 S$_0$ 點，如圖所示。入射光束保持不變，平面鏡每次多轉 5°。',
   r'The beam of a laser pen is reflected by a plane mirror at O. Initially the reflected beam strikes a wall 2.0 m away perpendicularly at S$_0$, as shown. Keeping the incident beam unchanged, the mirror is turned in steps of 5°.',
   [P(3, 4, r'求平面鏡由原來位置轉了 5°、10° 及 15° 時，光點與 S$_0$ 的距離。', r'Find the distance of the spot from S$_0$ when the mirror has turned 5°, 10° and 15° from its original position.',
      r'反射光束轉 10°、20°、30°，距離 $=2.0\tan2\theta$ \quad 1M\\$%s$ m、$%s$ m \quad 1A\\$%s$ m \quad 1A' % (sf(ys[0], 3), sf(ys[1], 3), sf(ys[2], 3)),
      r'The beam turns 10°, 20°, 30°; distance $=2.0\tan2\theta$ \quad 1M\\$%s$ m, $%s$ m \quad 1A\\$%s$ m \quad 1A' % (sf(ys[0], 3), sf(ys[1], 3), sf(ys[2], 3)), '1M+1A+1A'),
    P(2, 3, r'平面鏡每次轉動相同角度，但光點每次移動的距離不同。利用 (a) 的結果說明這點，並解釋原因。', r'The mirror turns through the same angle each time, but the spot moves a different distance each time. Use the results of (a) to show this and explain why.',
      r'每次移動 $%s$ m、$%s$ m、$%s$ m，越來越大 \quad 1\\距離與 $\tan2\theta$ 成正比，而 $\tan$ 隨角度增大得越來越快（光束越斜，射到牆上的位置變化越大）\quad 1' % (sf(ys[0], 3), sf(ys[1] - ys[0], 3), sf(ys[2] - ys[1], 3)),
      r'Steps of $%s$ m, $%s$ m, $%s$ m: increasing \quad 1\\The distance is proportional to $\tan2\theta$, which increases more and more rapidly with angle (the more oblique the beam, the more its spot moves along the wall) \quad 1' % (sf(ys[0], 3), sf(ys[1] - ys[0], 3), sf(ys[2] - ys[1], 3)), '1+1')],
   **figs(wallspot, th=15, lab_D='2.0 m'))

# RS19 難：潛望鏡下鏡鬆脫
fz, pts19, idx19, last19 = periscope('zh', bot=-3)
fe = periscope('en', bot=-3)[0]
assert idx19 == [0, 1] and abs(last19 + 6) < 1e-6
assert abs(periscope('zh', top=-3, bot=-3)[3]) < 1e-6
sq(R, 3,
   r'一個潛望鏡的豎直鏡筒內裝有兩塊平面鏡 M$_1$ 和 M$_2$，每塊本應與鏡筒成 45°。M$_1$ 仍與鏡筒成 45°，但 M$_2$ 鬆脫了，現時與鏡筒成 42°，如圖所示（不按比例）。一條來自遠處物體的水平光線射到 M$_1$ 上。',
   r'The vertical tube of a periscope holds two plane mirrors M$_1$ and M$_2$, each of which should be at 45° to the tube. M$_1$ is still at 45° to the tube, but M$_2$ has become loose and is now at 42° to the tube, as shown (not to scale). A horizontal ray from a distant object strikes M$_1$.',
   [P(1, 1, r'寫出光線被 M$_1$ 反射後的行進方向。', r'State the direction of the ray after reflection by M$_1$.', r'豎直向下 \quad 1A', r'Vertically downwards \quad 1A', '1A'),
    P(2, 2, r'求光線在 M$_2$ 的入射角。', r'Find the angle of incidence at M$_2$.',
      r'光線沿鏡筒方向，與 M$_2$ 鏡面成 42° \quad 1M\\入射角 $=90°-42°=48°$ \quad 1A', r'The ray is along the tube, at 42° to M$_2$ \quad 1M\\Angle of incidence $=90°-42°=48°$ \quad 1A', '1M+1A'),
    P(2, 3, r'求離開潛望鏡的光線與水平方向的夾角。', r'Find the angle between the ray leaving the periscope and the horizontal.',
      r'偏轉 $=180°-2\times48°=84°$，光線與豎直方向成 $180°-84°=96°$ \quad 1M\\與水平成 $96°-90°=6°$（向下傾斜）\quad 1A', r'Deviation $=180°-2\times48°=84°$, so the ray makes $180°-84°=96°$ with the downward vertical \quad 1M\\It makes $96°-90°=6°$ with the horizontal (sloping downwards) \quad 1A', '1M+1A'),
    P(2, 3, r'若不修理 M$_2$，可怎樣調整 M$_1$ 使離開的光線再次水平？解釋你的答案。', r'Without repairing M$_2$, how could M$_1$ be adjusted so that the emerging ray is horizontal again? Explain your answer.',
      r'把 M$_1$ 向同一方向轉 3°，使它也與鏡筒成 42°（與 M$_2$ 平行）\quad 1\\兩鏡平行時，兩次偏轉大小相等、方向相反，離開的光線與入射光線平行（水平）\quad 1',
      r'Turn M$_1$ through 3° in the same sense so that it is also at 42° to the tube (parallel to M$_2$) \quad 1\\With parallel mirrors the two deviations are equal and opposite, so the emerging ray is parallel to the incident ray (horizontal) \quad 1', '1+1')],
   fig_zh=fz, fig_en=fe)

# RS20 難：太陽仰角 30° → 50°，水平反射入窗
sq(R, 3,
   r'陽光以仰角 30°（陽光與水平的夾角）射到 P 點的一塊平面鏡上，被水平地反射入一幢建築物的窗，如圖所示。陽光、P 點及窗在同一豎直平面內。',
   r'Sunlight at an elevation of 30° (the angle between the sunlight and the horizontal) strikes a plane mirror at P and is reflected horizontally into the window of a building, as shown. The sunlight, P and the window lie in the same vertical plane.',
   [P(2, 2, r'求入射角。', r'Find the angle of incidence.',
      r'入射光線與反射光線之間的角 $=30°$ \quad 1M\\入射角 $=30°\div2=15°$ \quad 1A', r'Angle between the incident and reflected rays $=30°$ \quad 1M\\Angle of incidence $=30°\div2=15°$ \quad 1A', '1M+1A'),
    P(2, 2, r'求平面鏡與水平地面的夾角。', r'Find the angle between the mirror and the horizontal ground.',
      r'法線與水平成 15° \quad 1M\\鏡與法線垂直，與水平成 $90°-15°=75°$ \quad 1A', r'The normal is at 15° to the horizontal \quad 1M\\The mirror is perpendicular to the normal, at $90°-15°=75°$ to the horizontal \quad 1A', '1M+1A'),
    P(3, 4, r'稍後太陽的仰角變為 50°。求平面鏡現在與水平的夾角，並說明平面鏡轉動的角度與陽光方向改變的角度有甚麼關係。', r'Later the elevation of the Sun becomes 50°. Find the angle between the mirror and the horizontal now, and state how the angle turned by the mirror is related to the change in direction of the sunlight.',
      r'入射角 $=50°\div2=25°$，鏡與水平成 $90°-25°=65°$ \quad 1M+1A\\鏡轉了 $75°-65°=10°$，是陽光方向改變（20°）的一半 \quad 1',
      r'Angle of incidence $=50°\div2=25°$, so the mirror is at $90°-25°=65°$ to the horizontal \quad 1M+1A\\The mirror has turned $75°-65°=10°$, half the change in direction of the sunlight (20°) \quad 1', '1M+1A+1')],
   **figs(sungeo, e=30))
# =====================================================================
# rot：S（短計算）
# =====================================================================
s(R, 1, 2, 3,
  r'一條光線以入射角 20° 射到一塊平面鏡上。入射光線保持不變，把平面鏡轉動 14°，使入射角增大。求 (i) 反射光線轉動的角度；(ii) 新的入射角。',
  r'A ray strikes a plane mirror at an angle of incidence of 20°. Keeping the incident ray unchanged, the mirror is turned through 14° so that the angle of incidence increases. Find (i) the angle turned by the reflected ray; (ii) the new angle of incidence.',
  r'(i) $2\times14°=28°$ \quad 1A\\(ii) $20°+14°=34°$ \quad 1A',
  r'(i) $2\times14°=28°$ \quad 1A\\(ii) $20°+14°=34°$ \quad 1A')

s(R, 1, 2, 3,
  r'一條光線以入射角 50° 射到一塊平面鏡上。入射光線保持不變，轉動平面鏡後，反射光線轉動了 70°，而入射角減少了。求平面鏡轉動的角度及新的入射角。',
  r'A ray strikes a plane mirror at an angle of incidence of 50°. Keeping the incident ray unchanged, the mirror is turned so that the reflected ray turns through 70° and the angle of incidence decreases. Find the angle turned by the mirror and the new angle of incidence.',
  r'鏡轉 $70°\div2=35°$ \quad 1A\\新入射角 $=50°-35°=15°$ \quad 1A',
  r'The mirror turns $70°\div2=35°$ \quad 1A\\New angle of incidence $=50°-35°=15°$ \quad 1A')

s(R, 1, 2, 3,
  r'一塊平面鏡以每秒 2.5 圈的速率繞一條在鏡面上的軸勻速轉動，一束固定的激光射到轉軸上。求反射光束每秒轉動的圈數，及反射光束轉一圈所需的時間。',
  r'A plane mirror rotates steadily at 2.5 revolutions per second about an axis in its surface, and a fixed laser beam strikes the mirror at the axis. Find the number of revolutions per second made by the reflected beam and the time it takes to make one revolution.',
  r'$2\times2.5=5$ 圈每秒 \quad 1A\\時間 $=\dfrac{1}{5}=0.2$ s \quad 1A',
  r'$2\times2.5=5$ revolutions per second \quad 1A\\Time $=\dfrac{1}{5}=0.2$ s \quad 1A')

s(R, 1, 2, 3,
  r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直。一條光線以入射角 63° 射到 M$_1$ 上，反射後射到 M$_2$。求光線在 M$_2$ 的入射角。',
  r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other. A ray strikes M$_1$ at an angle of incidence of 63° and, after reflection, strikes M$_2$. Find the angle of incidence at M$_2$.',
  r'光線與 M$_1$ 鏡面成 $90°-63°=27°$，與 M$_2$ 鏡面成 $180°-90°-27°=63°$ \quad 1M\\入射角 $=90°-63°=27°$ \quad 1A',
  r'The ray makes $90°-63°=27°$ with M$_1$, hence $180°-90°-27°=63°$ with M$_2$ \quad 1M\\Angle of incidence $=90°-63°=27°$ \quad 1A')

D, t = 4.0, 3.5
x = D * tand(2 * t)
s(R, 2, 2, 3,
  r'一束激光被一塊平面鏡反射，起初垂直射到 4.0 m 外的牆上。入射光束不變，把平面鏡轉動 3.5°。求牆上光點移動的距離。',
  r'A laser beam is reflected by a plane mirror and initially strikes a wall 4.0 m away perpendicularly. Keeping the incident beam unchanged, the mirror is turned through 3.5°. Find the distance moved by the spot on the wall.',
  r'反射光束轉 $2\times3.5°=7.0°$ \quad 1M\\距離 $=4.0\tan7.0°=%s$ m \quad 1A' % sf(x, 2),
  r'The beam turns $2\times3.5°=7.0°$ \quad 1M\\Distance $=4.0\tan7.0°=%s$ m \quad 1A' % sf(x, 2))

D, y = 2.5, 0.087
th = math.degrees(math.atan(y / D)) / 2
s(R, 2, 2, 3,
  r'在一個光槓桿中，反射光束起初垂直射到 2.5 m 外的刻度尺上。平面鏡轉動一個小角度後，光點移動了 8.7 cm。求平面鏡轉動的角度。',
  r'In an optical lever, the reflected beam initially strikes a scale 2.5 m away perpendicularly. After the mirror turns through a small angle, the spot moves 8.7 cm. Find the angle turned by the mirror.',
  r'$2\theta=\tan^{-1}\dfrac{0.087}{2.5}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (dg(2 * th, 2), dg(th, 1)),
  r'$2\theta=\tan^{-1}\dfrac{0.087}{2.5}=%s$ \quad 1M\\$\theta=%s$ \quad 1A' % (dg(2 * th, 2), dg(th, 1)))
assert dg(th, 1) == '1.0°'

s(R, 2, 2, 3,
  r'兩塊平面鏡 M$_1$ 和 M$_2$ 之間的夾角為 80°。一條光線射到 M$_1$ 上，與 M$_1$ 的鏡面成 35°，反射後射到 M$_2$。求光線在 M$_2$ 的入射角。',
  r'The angle between two plane mirrors M$_1$ and M$_2$ is 80°. A ray strikes M$_1$ at 35° to its surface and, after reflection, strikes M$_2$. Find the angle of incidence at M$_2$.',
  r'光線與 M$_2$ 鏡面的夾角 $=180°-80°-35°=65°$ \quad 1M\\入射角 $=90°-65°=25°$ \quad 1A',
  r'Angle between the ray and M$_2$ $=180°-80°-35°=65°$ \quad 1M\\Angle of incidence $=90°-65°=25°$ \quad 1A')

s(R, 2, 2, 3,
  r'一條光線以入射角 50° 射到一塊平面鏡上。入射光線保持不變，把平面鏡轉動 18°，使入射角減少。求入射光線與新的反射光線之間的角。',
  r'A ray strikes a plane mirror at an angle of incidence of 50°. Keeping the incident ray unchanged, the mirror is turned through 18° so that the angle of incidence decreases. Find the angle between the incident ray and the new reflected ray.',
  r'新入射角 $=50°-18°=32°$ \quad 1M\\兩光線之間的角 $=2\times32°=64°$ \quad 1A',
  r'New angle of incidence $=50°-18°=32°$ \quad 1M\\Angle between the rays $=2\times32°=64°$ \quad 1A')

s(R, 2, 2, 3,
  r'一塊定日鏡把陽光反射到一個固定的接收器上。太陽在天空中的位置每小時改變約 15°（在入射面內）。由上午 9 時至下午 1 時，定日鏡要轉動多少？',
  r'A heliostat reflects sunlight onto a fixed receiver. The position of the Sun in the sky changes by about 15° per hour (in the plane of incidence). Through what angle must the heliostat turn from 9 a.m. to 1 p.m.?',
  r'陽光方向改變 $15°\times4=60°$ \quad 1M\\鏡轉 $60°\div2=30°$ \quad 1A',
  r'The sunlight changes direction by $15°\times4=60°$ \quad 1M\\The mirror turns $60°\div2=30°$ \quad 1A')

w9, t9 = 15, 2.0
ang9 = 2 * w9 * t9
tp9 = 45 / w9
s(R, 2, 3, 4,
  r'一塊平面鏡繞一條在鏡面上的軸勻速轉動，每秒轉 15°。一束固定的激光射到轉軸上。在 $t=0$ 時，激光沿法線射到鏡上。求 (i) $t=2.0$ s 時入射光束與反射光束之間的角；(ii) 反射光束首次與入射光束互相垂直的時刻。',
  r'A plane mirror rotates steadily at 15° per second about an axis in the mirror surface. A fixed laser beam strikes the mirror on the axis. At $t=0$ the beam strikes the mirror along the normal. Find (i) the angle between the incident and reflected beams at $t=2.0$ s; (ii) the time at which the reflected beam is first perpendicular to the incident beam.',
  r'(i) 鏡轉了 $15°\times2.0=30°$，入射角 $=30°$ \quad 1M\\兩光束之間的角 $=2\times30°=%s$ \quad 1A\\(ii) 互相垂直時 $2i=90°$，$i=45°$，$t=\dfrac{45°}{15°\ \mathrm{s^{-1}}}=%s$ s \quad 1A' % (dg(ang9), sf(tp9, 2)),
  r'(i) The mirror has turned $15°\times2.0=30°$, so the angle of incidence is 30° \quad 1M\\Angle between the beams $=2\times30°=%s$ \quad 1A\\(ii) Perpendicular when $2i=90°$, i.e. $i=45°$: $t=\dfrac{45°}{15°\ \mathrm{s^{-1}}}=%s$ s \quad 1A' % (dg(ang9), sf(tp9, 2)))
assert dg(ang9) == '60°' and sf(tp9, 2) == '3.0'

# 難
d11, bt, L11, x0 = 2.0, 20, 20.0, 1.0
step = d11 / tand(bt)
hits = []
x = x0
while x < L11:
    hits.append(x)
    x += step
assert len(hits) == 4 and abs(hits[-1] - (x0 + 3 * step)) < 1e-9 and hits[-1] < L11 - 1
s(R, 3, 3, 5,
  r'兩塊長 20.0 cm 的平面鏡互相平行，鏡面相向，相距 2.0 cm，兩鏡的兩端對齊。一條光線由左端射入，射到下面的鏡上距左端 1.0 cm 的一點，與鏡面成 20°，然後在兩鏡之間來回反射。光線離開兩鏡之間的空間前，共被反射多少次？',
  r'Two plane mirrors, each 20.0 cm long, are parallel with their reflecting surfaces facing each other, 2.0 cm apart, with their ends level. A ray enters at the left end and strikes the lower mirror 1.0 cm from the left end at 20° to the surface, and is then reflected back and forth between the mirrors. How many reflections does the ray undergo before leaving the space between the mirrors?',
  r'相鄰兩個反射點（分別在兩塊鏡上）的水平距離 $=\dfrac{2.0}{\tan20°}=%s$ cm \quad 1M\\反射點距左端 1.0、%s、%s、%s cm；下一點 %s cm 超過 20.0 cm \quad 1M\\共 4 次 \quad 1A' % (sf(step, 3), sf(hits[1], 3), sf(hits[2], 3), sf(hits[3], 3), sf(hits[3] + step, 3)),
  r'Horizontal distance between neighbouring points of reflection (on alternate mirrors) $=\dfrac{2.0}{\tan20°}=%s$ cm \quad 1M\\Points of reflection at 1.0, %s, %s, %s cm from the left end; the next would be at %s cm, beyond 20.0 cm \quad 1M\\4 reflections \quad 1A' % (sf(step, 3), sf(hits[1], 3), sf(hits[2], 3), sf(hits[3], 3), sf(hits[3] + step, 3)))

s(R, 3, 3, 4,
  r'一條光線射到一塊平面鏡上的 O 點。入射光線繞 O 按逆時針方向轉動 6°，同時平面鏡繞 O 按順時針方向轉動 15°（光線仍射到鏡的反射面）。反射光線按哪個方向轉動了多少？',
  r'A ray strikes a plane mirror at O. The incident ray is turned anticlockwise through 6° about O while, at the same time, the mirror is turned clockwise through 15° about O (the ray still striking the reflecting surface). In which sense and through what angle does the reflected ray turn?',
  r'只轉鏡：反射光線按順時針方向轉 $2\times15°=30°$ \quad 1M\\只轉入射光線：反射光線按相反方向（順時針）轉 6° \quad 1M\\合共按順時針方向轉 $30°+6°=36°$ \quad 1A',
  r'Mirror alone: reflected ray turns clockwise through $2\times15°=30°$ \quad 1M\\Incident ray alone: reflected ray turns 6° in the opposite sense (clockwise) \quad 1M\\Total: clockwise through $30°+6°=36°$ \quad 1A')

D, y1, y2 = 2.0, 0.50, 1.20
th = (math.degrees(math.atan(y2 / D)) - math.degrees(math.atan(y1 / D))) / 2
s(R, 3, 3, 4,
  r'一束激光被一塊平面鏡反射到 2.0 m 外的牆上。牆上的 F 點與鏡的距離最短。起初光點在 F 點上方 0.50 m，入射光束不變，把平面鏡轉動後，光點移到 F 點上方 1.20 m。求平面鏡轉動的角度。',
  r'A laser beam is reflected by a plane mirror onto a wall 2.0 m away. Point F on the wall is the point nearest to the mirror. Initially the spot is 0.50 m above F. Keeping the incident beam unchanged, the mirror is turned and the spot moves to 1.20 m above F. Find the angle turned by the mirror.',
  r'反射光束與「鏡至 F 的連線」的夾角：$\tan^{-1}\dfrac{0.50}{2.0}=%s$，$\tan^{-1}\dfrac{1.20}{2.0}=%s$ \quad 1M\\反射光束轉 $%s$ \quad 1M\\鏡轉 $%s$ \quad 1A' % (dg(math.degrees(math.atan(y1 / D)), 1), dg(math.degrees(math.atan(y2 / D)), 1), dg(2 * th, 1), dg(th, 1)),
  r'Angles between the beam and the line from the mirror to F: $\tan^{-1}\dfrac{0.50}{2.0}=%s$, $\tan^{-1}\dfrac{1.20}{2.0}=%s$ \quad 1M\\The beam turns $%s$ \quad 1M\\The mirror turns $%s$ \quad 1A' % (dg(math.degrees(math.atan(y1 / D)), 1), dg(math.degrees(math.atan(y2 / D)), 1), dg(2 * th, 1), dg(th, 1)))
assert dg(th, 1) == '8.5°'
# =====================================================================
# law：圖
# =====================================================================
LW = 'law'


def angles4(L, phi=15, i=35, R=2.2):
    O = (0, 0)
    n = phi + 90
    A, B = ad(O, U(n + i), R), ad(O, U(n - i), R)
    b = PIC + mirror(ad(O, U(phi), -1.9), ad(O, U(phi), 1.9), side=-1) + normal(O, n, 2.0)
    b += ray(A, O) + ray(O, B)
    b += arc(O, 0.55, n + i, phi + 180, '$p$', lr=0.8)
    b += arc(O, 0.95, n, n + i, '$q$', lr=1.2)
    b += arc(O, 0.95, n - i, n, '$r$', lr=1.2)
    b += arc(O, 0.55, phi, n - i, '$s$', lr=0.8)
    b += dot(O) + node(O, 'O', 'below=7pt') + node(ad(O, U(phi), 1.95), LB[L]['M'], 'right')
    return b + END


def gridpts(L, pa, pb, nx, ny=None, sz=0.5, labA='A', labB='B', top=None):
    """方格，平面鏡沿 y=0（0 至 nx 格），點 A、B（格座標）。"""
    ny = ny or max(pa[1], pb[1]) + 1
    b = PIC + r'\draw[step=%.2f,gray!45,very thin] (0,0) grid (%.2f,%.2f);' % (sz, nx * sz, ny * sz)
    b += mirror((0, 0), (nx * sz, 0), side=-1)
    for p, lab in ((pa, labA), (pb, labB)):
        b += dot((p[0] * sz, p[1] * sz), lab, 'above')
    b += node((nx * sz, 0), LB[L]['M'], 'right')
    return b + END


def slope16(L, phi=15, e=40):
    O = (0, 0)
    b = PIC + mirror(ad(O, U(phi), -2.0), ad(O, U(phi), 2.0), side=-1)
    b += seg((-2.4, 0), (2.4, 0), 'dashed')
    b += ray(ad(O, U(180 - e), 2.5), O)
    b += arc(O, 1.0, 180 - e, 180, d0(e), lr=1.32)
    b += arc(O, 1.6, 180, 180 + phi, d0(phi), lr=1.95)
    b += node((2.4, 0), LB[L]['hor'], 'right') + node(ad(O, U(phi), 2.0), LB[L]['M'], 'above right')
    b += dot(O) + node(O, 'O', 'below=7pt')
    return b + END


LB['zh'].update({'hor': '水平'})
LB['en'].update({'hor': 'horizontal'})

# =====================================================================
# law：MC
# =====================================================================
mc(LW, 1,
   r'一條光線被一塊平面鏡反射，入射光線與反射光線之間的角是 124°。反射光線與鏡面的夾角是多少？',
   r'A ray is reflected by a plane mirror. The angle between the incident ray and the reflected ray is 124°. What is the angle between the reflected ray and the mirror surface?',
   '28°', ['62°', '56°', '118°'], 'D',
   r'反射角 $=124°\div2=62°$（由法線量起），反射光線與鏡面的夾角 $=90°-62°=28°$。A：62° 是反射角；B：$180°-124°$ 是兩光線與鏡面夾角之和；C：$180°-62°$。',
   r'Angle of reflection $=124°\div2=62°$ (measured from the normal), so the angle with the mirror is $90°-62°=28°$. A: 62° is the angle of reflection; B: $180°-124°$ is the sum of the angles the two rays make with the mirror; C: $180°-62°$.')
Q[-1]['opts'] = ['62°', '56°', '118°', '28°']
CHECK[-1] = (Q[-1]['opts'], '28°', 'D')

mc(LW, 1,
   r'以下哪一項正確描述光的反射定律？',
   r'Which of the following correctly describes the laws of reflection?',
   ('入射光線、反射光線及法線在同一平面上，而且入射角等於反射角', 'the incident ray, the reflected ray and the normal lie in the same plane, and the angle of incidence equals the angle of reflection'),
   [('入射光線、反射光線及鏡面在同一平面上，而且入射角等於反射角', 'the incident ray, the reflected ray and the mirror surface lie in the same plane, and the angle of incidence equals the angle of reflection'),
    ('入射光線與鏡面的夾角等於反射光線與法線的夾角', 'the angle between the incident ray and the mirror equals the angle between the reflected ray and the normal'),
    ('入射光線與反射光線互相垂直', 'the incident ray and the reflected ray are perpendicular to each other')], 'A',
   r'反射定律：(1) 入射光線、反射光線及法線在同一平面上；(2) 入射角等於反射角（兩角都由法線量起）。B：應是法線而不是鏡面；C：兩角量法不同；D：只在入射角 45° 時才成立。',
   r'Laws of reflection: (1) the incident ray, the reflected ray and the normal lie in the same plane; (2) the angle of incidence equals the angle of reflection (both measured from the normal). B: it should be the normal, not the mirror surface; C: the angles are measured differently; D: true only when the angle of incidence is 45°.')

fz, fe = angles4('zh'), angles4('en')
mc(LW, 1,
   r'圖中一條光線被一塊平面鏡在 O 點反射，虛線為法線。$p$、$q$、$r$ 和 $s$ 是圖中標示的四個角。以下哪一項必定正確？',
   r'In the figure, a ray is reflected by a plane mirror at O and the dashed line is the normal. $p$, $q$, $r$ and $s$ are the four marked angles. Which of the following must be correct?',
   '$q=r$', ['$p=q$', '$q+r=90°$', '$p=r$'], 'C',
   r'$q$ 是入射角，$r$ 是反射角，所以 $q=r$。$p$ 和 $s$ 是光線與鏡面的夾角，$p=s=90°-q$。只有入射角 45° 時 $p=q$ 及 $p=r$ 才成立；$q+r$ 是兩光線之間的角，不一定是 90°。',
   r'$q$ is the angle of incidence and $r$ is the angle of reflection, so $q=r$. $p$ and $s$ are the angles between the rays and the mirror, $p=s=90°-q$. $p=q$ and $p=r$ hold only when the angle of incidence is 45°; $q+r$ is the angle between the two rays and need not be 90°.',
   fig_zh=fz, fig_en=fe)

mc(LW, 1,
   r'一條光線沿 AO 射到一塊平面鏡上的 O 點，並沿 OB 反射。若另一條光線沿 BO 射到 O 點，它會怎樣被反射？',
   r'A ray travels along AO to point O on a plane mirror and is reflected along OB. If another ray travels along BO to point O, how will it be reflected?',
   ('沿 OA 反射', 'along OA'),
   [('沿 OB 反射回去', 'back along OB'), ('沿法線反射', 'along the normal'), ('沿鏡面反射', 'along the mirror surface')], 'D',
   r'光沿 BO 射入時，入射角等於原來的反射角，反射角便等於原來的入射角，而且反射光線在法線的另一邊，所以沿 OA 反射（光路可逆）。A：只有沿法線射入時才會沿原路返回。',
   r'For light along BO the angle of incidence equals the original angle of reflection, so the angle of reflection equals the original angle of incidence, on the other side of the normal: the light is reflected along OA (light paths are reversible). A: light returns along its own path only if it travels along the normal.')
Q[-1]['opts_zh'] = ['沿 OB 反射回去', '沿法線反射', '沿鏡面反射', '沿 OA 反射']
Q[-1]['opts_en'] = ['back along OB', 'along the normal', 'along the mirror surface', 'along OA']
CHECK[-2] = (Q[-1]['opts_zh'], '沿 OA 反射', 'D')
CHECK[-1] = (Q[-1]['opts_en'], 'along OA', 'D')

mc(LW, 1,
   r'一條光線以入射角 26° 射到一塊平面鏡上。光線的行進方向被平面鏡偏轉了多少？',
   r'A ray strikes a plane mirror at an angle of incidence of 26°. Through what angle is the direction of travel of the ray deviated by the mirror?',
   '128°', ['52°', '154°', '64°'], 'B',
   r'偏轉角 $=180°-2i=180°-52°=128°$。A：$2\times26°$ 是入射光線與反射光線之間的角，不是偏轉角；C：$180°-26°$；D：$90°-26°$。',
   r'Deviation $=180°-2i=180°-52°=128°$. A: $2\times26°$ is the angle between the incident and reflected rays, not the deviation; C: $180°-26°$; D: $90°-26°$.')
Q[-1]['opts'] = ['52°', '128°', '154°', '64°']
CHECK[-1] = (Q[-1]['opts'], '128°', 'B')

# 中
vm = 35                         # 鏡與水平的夾角
vm_d = 2 * vm - (-90)           # 反射方向（入射方向 -90°）
vm_h = 180 - vm_d               # 反射光線與水平的夾角
assert vm_h == 90 - 2 * vm and vm_h == 20
mc(LW, 2,
   r'一條豎直向下的光線射到一塊與水平成 %d° 的平面鏡上。反射光線與水平方向的夾角是多少？' % vm,
   r'A vertically downward ray strikes a plane mirror inclined at %d° to the horizontal. What is the angle between the reflected ray and the horizontal?' % vm,
   '%d°' % vm_h, ['%d°' % (2 * vm), '%d°' % vm, '%d°' % (90 - vm)], 'C',
   r'法線與豎直成 %d°，入射角 $=%d°$。入射光線與反射光線之間的角 $=2\times%d°=%d°$，即反射光線與豎直（向上）成 %d°，與水平成 $90°-%d°=%d°$。A：%d° 是與豎直的夾角；B：%d° 是入射角；D：%d° 是入射光線與鏡面的夾角。' % (vm, vm, vm, 2 * vm, 2 * vm, 2 * vm, vm_h, 2 * vm, vm, 90 - vm),
   r'The normal is at %d° to the vertical, so the angle of incidence is %d°. The angle between the incident and reflected rays is $2\times%d°=%d°$, i.e. the reflected ray is at %d° to the (upward) vertical and $90°-%d°=%d°$ to the horizontal. A: %d° is the angle with the vertical; B: %d° is the angle of incidence; D: %d° is the angle between the incident ray and the mirror.' % (vm, vm, vm, 2 * vm, 2 * vm, 2 * vm, vm_h, 2 * vm, vm, 90 - vm))
Q[-1]['opts'] = ['%d°' % (2 * vm), '%d°' % vm, '%d°' % vm_h, '%d°' % (90 - vm)]
CHECK[-1] = (Q[-1]['opts'], '%d°' % vm_h, 'C')

mc(LW, 2,
   r'一條水平向右行進的光線射到一塊平面鏡上。反射後，光線要向左上方行進，與水平成 30°。平面鏡應與水平成多少度？',
   r'A ray travelling horizontally to the right strikes a plane mirror. After reflection the ray is to travel upwards to the left at 30° to the horizontal. At what angle to the horizontal should the mirror be placed?',
   '75°', ['15°', '30°', '60°'], 'D',
   r'入射光線（指向光源的方向）與反射光線之間的角 $=30°$，所以入射角 $=15°$，法線在水平之上 15°。平面鏡與法線垂直，與水平成 $90°-15°=75°$。A：15° 是入射角；B：30° 是兩光線之間的角；C：$90°-30°$。',
   r'The angle between the incident ray (pointing back to the source) and the reflected ray is 30°, so the angle of incidence is 15° and the normal is 15° above the horizontal. The mirror is perpendicular to the normal, at $90°-15°=75°$ to the horizontal. A: 15° is the angle of incidence; B: 30° is the angle between the rays; C: $90°-30°$.')
# 驗算：入射方向 0°，鏡線 75°，反射方向 2*75-0=150°（向左上，與水平成 30°）
assert 2 * 75 - 0 == 150

mc(LW, 2,
   r'一名學生驗證反射定律時，錯誤地由鏡面量度角度。他記錄的「入射角」是 20°、35° 和 50°，對應的「反射角」亦是 20°、35° 和 50°。以下哪些陳述是正確的？\\(1) 真正的入射角是 70°、55° 和 40°。\\(2) 雖然量度方法錯誤，他的數據仍顯示入射角等於反射角。\\(3) 他的結果證明反射定律不成立。',
   r'In verifying the laws of reflection, a student wrongly measures the angles from the mirror surface. His recorded "angles of incidence" are 20°, 35° and 50°, and the corresponding "angles of reflection" are also 20°, 35° and 50°. Which of the following statements are correct?\\(1) The true angles of incidence are 70°, 55° and 40°.\\(2) Although the method is wrong, his data still show that the angle of incidence equals the angle of reflection.\\(3) His results show that the laws of reflection do not hold.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'(1) 真正的入射角 $=90°-$ 量得的角：70°、55°、40°，正確。(2) 兩角都由鏡面量起，若相等，則由法線量起的角也相等，正確。(3) 錯：數據與反射定律一致，只是角度的定義錯了。',
   r'(1) True angle of incidence $=90°-$ measured angle: 70°, 55°, 40°: correct. (2) If the angles measured from the mirror are equal, the angles from the normal are also equal: correct. (3) Wrong: the data agree with the law; only the definition of the angles is wrong.')
Q[-1]['opts_zh'] = [st('1')[0], st('12')[0], st('2')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('12')[1], st('2')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('12')[0], 'B')
CHECK[-1] = (Q[-1]['opts_en'], st('12')[1], 'B')

rows9 = [('入射角 $i$', '20°', '30°', '40°', '50°', '60°'), ('反射角 $r$', '20°', '31°', '40°', '45°', '59°')]
rows9e = [('Angle of incidence $i$', '20°', '30°', '40°', '50°', '60°'), ('Angle of reflection $r$', '20°', '31°', '40°', '45°', '59°')]
mc(LW, 2,
   r'一名學生用光線箱及平面鏡研究反射，結果如下表。哪一組讀數最可能記錄錯誤？',
   r'A student investigates reflection using a ray box and a plane mirror. The results are shown in the table. Which pair of readings is most likely to have been recorded wrongly?',
   ('$i=50°$ 的一組', 'the pair with $i=50°$'),
   [('$i=30°$ 的一組', 'the pair with $i=30°$'), ('$i=60°$ 的一組', 'the pair with $i=60°$'), ('$i=20°$ 的一組', 'the pair with $i=20°$')], 'A',
   r'反射角應等於入射角。其他各組只差 0°–1°，屬量度誤差；$i=50°$ 時 $r=45°$，差 5°，明顯偏離，最可能記錄錯誤。',
   r'The angle of reflection should equal the angle of incidence. The other pairs differ by only 0°–1°, which is within measurement error; at $i=50°$, $r=45°$ differs by 5°, so it is most likely recorded wrongly.',
   fig_zh=tab(rows9, '|l|c|c|c|c|c|'), fig_en=tab(rows9e, '|l|c|c|c|c|c|'))

mc(LW, 2,
   r'一名學生改變光線射到平面鏡的入射角 $i$，並量度入射光線與反射光線之間的角 $\theta$。以 $\theta$ 為縱軸、$i$ 為橫軸作圖，所得的線圖是',
   r'A student varies the angle of incidence $i$ of a ray on a plane mirror and measures the angle $\theta$ between the incident ray and the reflected ray. A graph of $\theta$ (vertical axis) against $i$ (horizontal axis) is',
   ('一條通過原點、斜率為 2 的直線', 'a straight line through the origin with slope 2'),
   [('一條通過原點、斜率為 1 的直線', 'a straight line through the origin with slope 1'),
    ('一條斜率為 $-2$、在縱軸截距為 180° 的直線', 'a straight line of slope $-2$ with a vertical-axis intercept of 180°'),
    ('一條水平直線', 'a horizontal straight line')], 'D',
   r'$r=i$，所以 $\theta=i+r=2i$：通過原點、斜率 2 的直線。A：是 $r$ 對 $i$ 的線圖；B：是偏轉角 $180°-2i$ 對 $i$ 的線圖。',
   r'Since $r=i$, $\theta=i+r=2i$: a straight line through the origin with slope 2. A: is the graph of $r$ against $i$; B: is the graph of the deviation $180°-2i$ against $i$.')
Q[-1]['opts_zh'] = [Q[-1]['opts_zh'][i] for i in (0, 1, 2)] + [Q[-1]['opts_zh'][3]]
for k in ('opts_zh', 'opts_en'):
    o = Q[-1][k]
    Q[-1][k] = [o[0], o[1], o[2], o[3]]
# 重新排列：正確答案放 D
for k, j in (('opts_zh', 0), ('opts_en', 1)):
    o = Q[-1][k]
    cor = ('一條通過原點、斜率為 2 的直線', 'a straight line through the origin with slope 2')[j]
    w = [x for x in o if x != cor]
    Q[-1][k] = w + [cor]
Q[-1]['answer'] = 'D'
CHECK[-2] = (Q[-1]['opts_zh'], '一條通過原點、斜率為 2 的直線', 'D')
CHECK[-1] = (Q[-1]['opts_en'], 'a straight line through the origin with slope 2', 'D')
Q[-1]['why_zh'] = r'$r=i$，所以 $\theta=i+r=2i$：通過原點、斜率 2 的直線。A：是 $r$ 對 $i$ 的線圖；B：是偏轉角 $180°-2i$ 對 $i$ 的線圖；C：$\theta$ 會隨 $i$ 改變。'
Q[-1]['why_en'] = r'Since $r=i$, $\theta=i+r=2i$: a straight line through the origin with slope 2. A: is the graph of $r$ against $i$; B: is the graph of the deviation $180°-2i$ against $i$; C: $\theta$ does change with $i$.'

mc(LW, 2,
   r'一塊平面鏡平放在地上。一束激光射到鏡上，光束與地面成 64°。入射光束與反射光束之間的角是多少？',
   r'A plane mirror lies flat on the floor. A laser beam strikes the mirror at 64° to the floor. What is the angle between the incident beam and the reflected beam?',
   '52°', ['128°', '64°', '26°'], 'C',
   r'入射角 $=90°-64°=26°$，兩光束之間的角 $=2\times26°=52°$。A：$2\times64°$，把光束與鏡面的夾角當作入射角；B：64° 是光束與地面的夾角；D：26° 只是入射角。',
   r'Angle of incidence $=90°-64°=26°$, so the angle between the beams is $2\times26°=52°$. A: $2\times64°$, taking the angle with the mirror as the angle of incidence; B: 64° is the angle with the floor; D: 26° is only the angle of incidence.')
Q[-1]['opts'] = ['128°', '64°', '52°', '26°']
CHECK[-1] = (Q[-1]['opts'], '52°', 'C')

mc(LW, 2,
   r'一條光線射到一塊平面鏡上。以下哪些陳述是正確的？\\(1) 若入射角增大 10°，入射光線與反射光線之間的角增大 20°。\\(2) 反射光線與鏡面的夾角等於入射角。\\(3) 若光線沿法線射到鏡上，它會沿法線反射回去。',
   r'A ray strikes a plane mirror. Which of the following statements are correct?\\(1) If the angle of incidence increases by 10°, the angle between the incident and reflected rays increases by 20°.\\(2) The angle between the reflected ray and the mirror surface equals the angle of incidence.\\(3) If the ray strikes the mirror along the normal, it is reflected back along the normal.',
   st('13'), [st('12'), st('23'), st('123')], 'B',
   r'(1) 兩光線之間的角 $=2i$，$i$ 增 10° 則該角增 20°，正確。(2) 錯：反射光線與鏡面的夾角是 $90°-i$。(3) $i=0°$ 則 $r=0°$，光線沿法線返回，正確。',
   r'(1) The angle between the rays is $2i$, so it increases by 20° when $i$ increases by 10°: correct. (2) Wrong: the angle between the reflected ray and the mirror is $90°-i$. (3) $i=0°$ gives $r=0°$, so the ray returns along the normal: correct.')
Q[-1]['opts_zh'] = [st('12')[0], st('13')[0], st('23')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('12')[1], st('13')[1], st('23')[1], st('123')[1]]
CHECK[-2] = (Q[-1]['opts_zh'], st('13')[0], 'B')
CHECK[-1] = (Q[-1]['opts_en'], st('13')[1], 'B')

mc(LW, 2,
   r'用光線箱驗證反射定律時，學生在每條光線上點兩點，再把兩點連成直線以記錄光線的方向。為甚麼兩點應相距較遠？',
   r'When verifying the laws of reflection with a ray box, a student marks two dots on each ray and joins them with a straight line to record the direction of the ray. Why should the two dots be far apart?',
   ('令所畫光線方向的誤差較小', 'so that the error in the direction of the drawn ray is smaller'),
   [('令光線較光', 'so that the ray is brighter'), ('令入射角較大', 'so that the angle of incidence is larger'),
    ('令反射光線與入射光線在同一平面上', 'so that the reflected ray lies in the same plane as the incident ray')], 'D',
   r'點的位置總有少許誤差；兩點相距越遠，同樣的位置誤差造成的角度誤差越小，量得的角度越準確。其他選項與點的距離無關。',
   r'Each dot has a small position error; the farther apart the dots, the smaller the angular error caused by the same position error, so the measured angles are more accurate. The other options have nothing to do with the spacing of the dots.')
Q[-1]['opts_zh'] = ['令光線較光', '令入射角較大', '令反射光線與入射光線在同一平面上', '令所畫光線方向的誤差較小']
Q[-1]['opts_en'] = ['so that the ray is brighter', 'so that the angle of incidence is larger', 'so that the reflected ray lies in the same plane as the incident ray', 'so that the error in the direction of the drawn ray is smaller']
CHECK[-2] = (Q[-1]['opts_zh'], '令所畫光線方向的誤差較小', 'D')
CHECK[-1] = (Q[-1]['opts_en'], 'so that the error in the direction of the drawn ray is smaller', 'D')

# 難
xa = 3 * 8 / (3 + 1)
i14 = math.degrees(math.atan(xa / 3))
assert abs(xa - 6) < 1e-9
fz = gridpts('zh', (0, 3), (8, 1), 9, ny=4)
fe = gridpts('en', (0, 3), (8, 1), 9, ny=4)
mc(LW, 3,
   r'圖中方格每格的邊長代表 1 cm，平面鏡沿方格底線放置。由 A 點發出的一條光線被平面鏡反射後經過 B 點。光線在平面鏡的入射角是多少？',
   r'Each square of the grid represents 1 cm and the plane mirror lies along the bottom line of the grid. A ray from point A is reflected by the mirror and then passes through point B. What is the angle of incidence at the mirror?',
   dg(i14, 1), [dg(90 - i14, 1), dg(math.degrees(math.atan(4 / 3)), 1), dg(math.degrees(math.atan(4 / 1)), 1)], 'A',
   r'設反射點與 A 的水平距離為 $x$。$i=r$，兩個直角三角形相似：$\dfrac{x}{3}=\dfrac{8-x}{1}$，$x=6$ cm。$\tan i=\dfrac{6}{3}$，$i=%s$。B：是光線與鏡面的夾角；C、D：誤以為反射點在 A、B 正中（距 A 4 cm），再分別用 A 或 B 一邊的三角形計算。' % dg(i14, 1),
   r'Let the point of reflection be a horizontal distance $x$ from A. Since $i=r$ the two right-angled triangles are similar: $\dfrac{x}{3}=\dfrac{8-x}{1}$, giving $x=6$ cm. $\tan i=\dfrac{6}{3}$, $i=%s$. B: the angle between the ray and the mirror; C, D: wrongly assume the point is midway between A and B (4 cm from A), then use the triangle on the A side or the B side.' % dg(i14, 1),
   fig_zh=fz, fig_en=fe)

h15 = (1.0 * 1.0 + 1.6 * 1.5) / 2.5
assert abs(h15 - 1.36) < 1e-9
mc(LW, 3,
   r'一塊大平面鏡豎直地裝在牆上。一盞小燈與鏡相距 1.5 m，離地 1.0 m；一名學生的眼睛與鏡相距 1.0 m，離地 1.6 m。燈、眼睛及兩者射向鏡的光線在同一豎直平面內。學生從鏡中看見燈的光，該光線在鏡上的反射點離地多高？',
   r'A large plane mirror is fixed vertically on a wall. A small lamp is 1.5 m from the mirror and 1.0 m above the floor; a student’s eye is 1.0 m from the mirror and 1.6 m above the floor. The lamp, the eye and the light rays involved lie in the same vertical plane. The student sees light from the lamp in the mirror. How high above the floor is the point on the mirror where this light is reflected?',
   '1.36 m', ['1.24 m', '1.30 m', '0.96 m'], 'C',
   r'$i=r$，兩個直角三角形相似：$\dfrac{h-1.0}{1.5}=\dfrac{1.6-h}{1.0}$，$2.5h=3.4$，$h=1.36$ m。A：把兩個水平距離對調；B：取兩個高度的平均值；D：$\dfrac{1.6\times1.5}{2.5}$，漏了燈的高度。',
   r'Since $i=r$ the two right-angled triangles are similar: $\dfrac{h-1.0}{1.5}=\dfrac{1.6-h}{1.0}$, $2.5h=3.4$, $h=1.36$ m. A: the two horizontal distances interchanged; B: average of the two heights; D: $\dfrac{1.6\times1.5}{2.5}$, ignoring the height of the lamp.')
Q[-1]['opts'] = ['1.24 m', '1.30 m', '1.36 m', '0.96 m']
CHECK[-1] = (Q[-1]['opts'], '1.36 m', 'C')
assert abs((1.0 * 1.5 + 1.6 * 1.0) / 2.5 - 1.24) < 1e-9

fz, fe = slope16('zh'), slope16('en')
r16 = 2 * 15 - (-40)
assert r16 == 70
mc(LW, 3,
   r'一條光線以與水平成 40° 向下射到平面鏡上的 O 點。平面鏡與水平成 15°，如圖所示。反射光線與水平方向的夾角是多少？',
   r'A ray travelling downwards at 40° to the horizontal strikes a plane mirror at O. The mirror is inclined at 15° to the horizontal, as shown. What is the angle between the reflected ray and the horizontal?',
   '70°', ['40°', '55°', '10°'], 'B',
   r'入射光線與鏡面的夾角 $=40°+15°=55°$，反射光線與鏡面亦成 55°（在另一邊），所以與水平成 $55°+15°=70°$。A：當作鏡水平；C：55° 是光線與鏡面的夾角；D：$40°-2\times15°$，轉錯方向。',
   r'The incident ray makes $40°+15°=55°$ with the mirror, so the reflected ray also makes 55° with the mirror on the other side, i.e. $55°+15°=70°$ with the horizontal. A: treats the mirror as horizontal; C: 55° is the angle with the mirror; D: $40°-2\times15°$, the wrong sense.',
   fig_zh=fz, fig_en=fe)
Q[-1]['opts'] = ['40°', '70°', '55°', '10°']
CHECK[-1] = (Q[-1]['opts'], '70°', 'B')

mc(LW, 3,
   r'一名學生驗證反射定律，五組數據中的反射角都比入射角大約 2°。以下哪一項最可能是原因？',
   r'A student verifies the laws of reflection. In all five sets of data the angle of reflection is about 2° larger than the angle of incidence. Which of the following is the most likely reason?',
   ('所畫的法線與鏡面不垂直，偏了約 1°', 'the normal drawn is not perpendicular to the mirror but off by about 1°'),
   [('光線箱與鏡的距離太遠', 'the ray box is too far from the mirror'),
    ('量角器讀數時有時偏大、有時偏小', 'the protractor is sometimes read too high and sometimes too low'),
    ('光線太光', 'the ray is too bright')], 'D',
   r'所有讀數都偏向同一方向，是系統誤差。若法線偏了 $\delta$，量得的入射角少了 $\delta$，反射角多了 $\delta$，兩者相差 $2\delta=2°$，即 $\delta\approx1°$。B 是隨機誤差，不會令每組都偏同一方向；A、C 不會令兩角出現固定差距。',
   r'All readings are off in the same direction: a systematic error. If the normal is off by $\delta$, the measured angle of incidence is $\delta$ too small and the angle of reflection $\delta$ too large, a difference of $2\delta=2°$, i.e. $\delta\approx1°$. B is a random error, which would not shift every pair the same way; A and C do not produce a constant difference.')
Q[-1]['opts_zh'] = ['光線箱與鏡的距離太遠', '量角器讀數時有時偏大、有時偏小', '光線太光', '所畫的法線與鏡面不垂直，偏了約 1°']
Q[-1]['opts_en'] = ['the ray box is too far from the mirror', 'the protractor is sometimes read too high and sometimes too low', 'the ray is too bright', 'the normal drawn is not perpendicular to the mirror but off by about 1°']
CHECK[-2] = (Q[-1]['opts_zh'], Q[-1]['opts_zh'][3], 'D')
CHECK[-1] = (Q[-1]['opts_en'], Q[-1]['opts_en'][3], 'D')
# =====================================================================
# law：SQ
# =====================================================================
def lampeye(L, hl=2.4, he=1.5, X=3.0, sc=1.2):
    """天花板燈 L（高 hl）、地上平面鏡、眼睛 E（高 he），水平距離 X（m）；sc：每 m 的圖長。"""
    b = PIC
    b += mirror((-0.6, 0), (X * sc + 0.6, 0), side=-1)
    Lp, Ep = (0, hl * sc), (X * sc, he * sc)
    k = 0.45
    ceil = hl * sc + 0.97 * k
    b += r'\draw[thick] (-0.8,%.2f) -- (%.2f,%.2f);' % (ceil, X * sc + 0.8, ceil)
    b += r'\begin{scope}[rotate around={180:%s}]' % C(Lp) + bulb(Lp[0], Lp[1], k) + r'\end{scope}'
    b += node(Lp, 'L', 'right=6pt')
    b += dot(Ep) + node(Ep, 'E', 'left=2pt') + node(Ep, LB[L]['eye'], 'above=3pt')
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.45,0) -- (-0.45,%.2f) node[midway,left] {%s m};' % (hl * sc, sf(hl, 2))
    b += r'\draw[gray] (-0.6,%.2f) -- (-0.15,%.2f);' % (hl * sc, hl * sc)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,%.2f) node[midway,right] {%s m};' % (X * sc + 0.45, X * sc + 0.45, he * sc, sf(he, 2))
    b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (X * sc + 0.1, he * sc, X * sc + 0.6, he * sc)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.6) -- (%.2f,-0.6) node[midway,below] {%s m};' % (X * sc, sf(X, 2))
    b += r'\draw[gray] (0,-0.3) -- (0,-0.75) (%.2f,-0.3) -- (%.2f,-0.75);' % (X * sc, X * sc)
    return b + END


def vray(L, th=20):
    """豎直向下的光線射到與水平成 th 的平面鏡上的 O 點。"""
    O = (0, 0)
    b = PIC + mirror(ad(O, U(th), -2.0), ad(O, U(th), 2.0), side=-1)
    b += seg((-2.3, 0), (2.3, 0), 'dashed')
    b += ray((0, 2.4), O)
    b += arc(O, 1.4, 180, 180 + th, d0(th), lr=1.75)
    b += node((2.3, 0), LB[L]['hor'], 'right') + node(ad(O, U(th), 2.0), LB[L]['M'], 'above right')
    b += dot(O) + node(O, 'O', 'below right=4pt')
    return b + END


# LS1 易
ls1_g = 38                      # 光線與鏡面的夾角
ls1_i = 90 - ls1_g
fz = one('zh', phi=0, i=ls1_i, marks=('gi',), lab_i=d0(ls1_g))
fe = one('en', phi=0, i=ls1_i, marks=('gi',), lab_i=d0(ls1_g))
sq(LW, 1,
   r'一條光線射到平面鏡上的 O 點，與鏡面成 %d°，如圖所示（虛線為法線）。' % ls1_g,
   r'A ray strikes a plane mirror at O at %d° to the mirror surface, as shown (the dashed line is the normal).' % ls1_g,
   [P(1, 1, r'求入射角。', r'Find the angle of incidence.', r'$90°-%d°=%d°$ \quad 1A' % (ls1_g, ls1_i), r'$90°-%d°=%d°$ \quad 1A' % (ls1_g, ls1_i), '1A'),
    P(1, 1, r'寫出反射角。', r'State the angle of reflection.', r'%d° \quad 1A' % ls1_i, r'%d° \quad 1A' % ls1_i, '1A'),
    P(1, 1, r'求入射光線與反射光線之間的角。', r'Find the angle between the incident ray and the reflected ray.', r'$2\times%d°=%d°$ \quad 1A' % (ls1_i, 2 * ls1_i), r'$2\times%d°=%d°$ \quad 1A' % (ls1_i, 2 * ls1_i), '1A'),
    P(1, 2, r'一名學生說：「反射角等於 %d°。」指出他的錯誤。' % ls1_g, r'A student says, “The angle of reflection is %d°.” Point out his mistake.' % ls1_g,
      r'反射角應由法線量起，%d° 是光線與鏡面的夾角 \quad 1' % ls1_g, r'The angle of reflection should be measured from the normal; %d° is the angle between the ray and the mirror \quad 1' % ls1_g, '1')],
   fig_zh=fz, fig_en=fe)

# LS2 易：實驗
rows = [('入射角 $i$', '25°', '40°', '55°'), ('反射角 $r$', '25°', '41°', '54°')]
rowse = [('Angle of incidence $i$', '25°', '40°', '55°'), ('Angle of reflection $r$', '25°', '41°', '54°')]
sq(LW, 1,
   r'一名學生用光線箱、平面鏡及量角器研究光的反射，結果如下表。',
   r'A student uses a ray box, a plane mirror and a protractor to study the reflection of light. The results are shown in the table.',
   [P(1, 2, r'入射角和反射角應由哪一條線量起？', r'From which line should the angles of incidence and reflection be measured?',
      r'法線（在入射點與鏡面垂直的線）\quad 1', r'The normal (the line perpendicular to the mirror at the point of incidence) \quad 1', '1'),
    P(1, 2, r'由結果可得出甚麼結論？', r'What conclusion can be drawn from the results?', r'反射角等於入射角 \quad 1', r'The angle of reflection equals the angle of incidence \quad 1', '1'),
    P(1, 2, r'寫出反射定律中的另一條定律。', r'State the other law of reflection.',
      r'入射光線、反射光線及法線在同一平面上 \quad 1', r'The incident ray, the reflected ray and the normal lie in the same plane \quad 1', '1'),
    P(1, 2, r'若把入射角改為 70°，預測反射光線與鏡面的夾角。', r'If the angle of incidence is changed to 70°, predict the angle between the reflected ray and the mirror.',
      r'$90°-70°=20°$ \quad 1A', r'$90°-70°=20°$ \quad 1A', '1A')],
   fig_zh=tab(rows, '|l|c|c|c|'), fig_en=tab(rowse, '|l|c|c|c|'))

# LS3 易：豎直向下光線，鏡與水平成 20°
sq(LW, 1,
   r'一條豎直向下的光線射到一塊與水平成 20° 的平面鏡上的 O 點，如圖所示。',
   r'A vertically downward ray strikes a plane mirror, inclined at 20° to the horizontal, at O, as shown.',
   [P(1, 1, r'求入射角。', r'Find the angle of incidence.', r'法線與豎直成 20°，入射角 $=20°$ \quad 1A', r'The normal is at 20° to the vertical, so the angle of incidence is 20° \quad 1A', '1A'),
    P(2, 2, r'求反射光線與豎直方向的夾角。', r'Find the angle between the reflected ray and the vertical.',
      r'入射光線與反射光線之間的角 $=2\times20°$ \quad 1M\\$=40°$ \quad 1A', r'Angle between the incident and reflected rays $=2\times20°$ \quad 1M\\$=40°$ \quad 1A', '1M+1A'),
    P(1, 2, r'平面鏡應與水平成多少度，反射光線才會水平？', r'At what angle to the horizontal should the mirror be for the reflected ray to be horizontal?',
      r'45° \quad 1A', r'45° \quad 1A', '1A')],
   **figs(vray, th=20))
assert (2 * 20 + 90) - 90 == 40

# LS4 中：數據及異常值
rows = [('入射角 $i$', '15°', '25°', '35°', '45°', '55°', '65°'), ('反射角 $r$', '16°', '25°', '35°', '52°', '54°', '65°')]
rowse = [('Angle of incidence $i$', '15°', '25°', '35°', '45°', '55°', '65°'), ('Angle of reflection $r$', '16°', '25°', '35°', '52°', '54°', '65°')]
sq(LW, 2,
   r'一名學生驗證反射定律，記錄了下表的數據。',
   r'A student verifies the laws of reflection and records the data in the table.',
   [P(1, 2, r'指出哪一組數據最可能是錯誤的。', r'Identify the set of data that is most likely to be wrong.',
      r'$i=45°$，$r=52°$ 的一組 \quad 1', r'The set $i=45°$, $r=52°$ \quad 1', '1'),
    P(2, 3, r'學生以 $r$ 對 $i$ 作圖（不計 (a) 的一組）。描述線圖的形狀，並寫出它的斜率。', r'The student plots $r$ against $i$ (omitting the set in (a)). Describe the shape of the graph and state its slope.',
      r'通過原點的直線 \quad 1\\斜率 $=1$ \quad 1', r'A straight line through the origin \quad 1\\Slope $=1$ \quad 1', '1+1'),
    P(2, 3, r'寫出兩個可令這實驗更準確的做法。', r'Suggest two ways of making this experiment more accurate.',
      r'用很窄的光線 \quad 1\\在每條光線上標記兩點時，兩點相距較遠／確保所畫的法線與鏡面垂直（任何兩個合理答案）\quad 1',
      r'Use a very narrow ray \quad 1\\Mark two dots far apart on each ray / make sure the normal drawn is perpendicular to the mirror (any two reasonable answers) \quad 1', '1+1')],
   fig_zh=tab(rows, '|l|c|c|c|c|c|c|'), fig_en=tab(rowse, '|l|c|c|c|c|c|c|'))

# LS5 中：激光筆實驗步驟
sq(LW, 2,
   r'一名學生只有一枝激光筆、一塊平面鏡、一張白紙、一把直尺、一個量角器和鉛筆，要驗證「入射角等於反射角」。',
   r'A student has only a laser pen, a plane mirror, a sheet of white paper, a ruler, a protractor and a pencil, and wants to verify that "the angle of incidence equals the angle of reflection".',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
      r'在白紙上畫一條直線，把平面鏡豎立在紙上，使反射面沿着直線；在直線上取一點 O，用量角器畫出 O 點的法線 \quad 1\\把激光筆貼着紙面，令光束射到 O 點；在入射光束及反射光束上各點兩點，再連成直線 \quad 1\\用量角器量度兩條直線與法線的夾角（$i$ 及 $r$）；改變入射角重複數次，比較 $i$ 與 $r$ \quad 1',
      r'Draw a straight line on the paper and stand the mirror on the paper with its reflecting surface along the line; mark a point O on the line and draw the normal at O with the protractor \quad 1\\Keep the laser pen close to the paper and aim the beam at O; mark two dots on each of the incident and reflected beams and join them \quad 1\\Measure the angles between these lines and the normal ($i$ and $r$) with the protractor; repeat for different angles of incidence and compare $i$ with $r$ \quad 1', '1+1+1'),
    P(1, 2, r'為甚麼平面鏡的反射面要沿着紙上的直線？', r'Why should the reflecting surface of the mirror lie along the line on the paper?',
      r'令法線及入射點的位置正確，量得的角度才準確 \quad 1', r'So that the normal and the point of incidence are correctly located and the measured angles are accurate \quad 1', '1'),
    P(1, 2, r'寫出一項使用激光筆時的安全措施。', r'State one safety precaution when using the laser pen.',
      r'不可直視激光束或其反射光束／不可把光束射向別人的眼睛 \quad 1', r'Never look directly into the beam or its reflection / never point the beam at anyone’s eyes \quad 1', '1')])

# LS6 中：方格上找反射點
xa = 2 * 9 / (2 + 4)
i6 = math.degrees(math.atan(xa / 2))
assert abs(xa - 3) < 1e-9
fz = gridpts('zh', (0, 2), (9, 4), 10, ny=5)
fe = gridpts('en', (0, 2), (9, 4), 10, ny=5)
sq(LW, 2,
   r'圖中方格每格的邊長代表 10 cm，平面鏡沿方格底線放置。由一盞小燈 A 發出的一條光線被平面鏡在 P 點反射後到達一名學生的眼睛 B。',
   r'Each square of the grid represents 10 cm and the plane mirror lies along the bottom line of the grid. A ray from a small lamp A is reflected by the mirror at point P and reaches a student’s eye at B.',
   [P(2, 3, r'利用反射定律，解釋為何 $\dfrac{\text{P 與 A 的水平距離}}{\text{A 的高度}}=\dfrac{\text{P 與 B 的水平距離}}{\text{B 的高度}}$。', r'Using the law of reflection, explain why $\dfrac{\text{horizontal distance from A to P}}{\text{height of A}}=\dfrac{\text{horizontal distance from P to B}}{\text{height of B}}$.',
      r'入射角等於反射角，所以入射光線與鏡面的夾角等於反射光線與鏡面的夾角 \quad 1\\A、P 和 B、P 構成的兩個直角三角形相似（等角），對應邊成比例 \quad 1',
      r'The angle of incidence equals the angle of reflection, so the two rays make equal angles with the mirror \quad 1\\The right-angled triangles formed by A, P and by B, P are similar (equal angles), so corresponding sides are in proportion \quad 1', '1+1'),
    P(2, 3, r'求 P 與 A 的水平距離。', r'Find the horizontal distance from A to P.',
      r'$\dfrac{x}{20}=\dfrac{90-x}{40}$ \quad 1M\\$x=30$ cm \quad 1A', r'$\dfrac{x}{20}=\dfrac{90-x}{40}$ \quad 1M\\$x=30$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求入射角。', r'Find the angle of incidence.',
      r'$\tan i=\dfrac{30}{20}$，$i=%s$ \quad 1A' % dg(i6, 1), r'$\tan i=\dfrac{30}{20}$, $i=%s$ \quad 1A' % dg(i6, 1), '1A')],
   fig_zh=fz, fig_en=fe)

# LS7 中：陽光射入井
e = 56
i7 = (90 + e) / 2
sq(LW, 2,
   r'陽光以仰角 56°（與水平的夾角）射來。要在一口井的正上方裝一塊平面鏡，把陽光豎直向下反射入井內。陽光與井在同一豎直平面內。',
   r'Sunlight arrives at an elevation of 56° (its angle to the horizontal). A plane mirror is to be fixed directly above a well to reflect the sunlight vertically down into the well. The sunlight and the well lie in the same vertical plane.',
   [P(2, 2, r'求入射光線與反射光線之間的角，並由此求入射角。', r'Find the angle between the incident and reflected rays, and hence the angle of incidence.',
      r'由鏡看，太陽在水平線上 56°，反射光線豎直向下：兩者相差 $90°+56°=146°$ \quad 1M\\入射角 $=146°\div2=73°$ \quad 1A',
      r'Seen from the mirror, the Sun is 56° above the horizontal and the reflected ray points vertically down: they differ by $90°+56°=146°$ \quad 1M\\Angle of incidence $=146°\div2=73°$ \quad 1A', '1M+1A'),
    P(2, 3, r'求平面鏡與水平的夾角。', r'Find the angle between the mirror and the horizontal.',
      r'反射光線（豎直）與法線成 73°，所以法線與水平成 $90°-73°=17°$ \quad 1M\\鏡與法線垂直，與水平成 $90°-17°=73°$ \quad 1A',
      r'The reflected (vertical) ray makes 73° with the normal, so the normal makes $90°-73°=17°$ with the horizontal \quad 1M\\The mirror is perpendicular to the normal: $90°-17°=73°$ to the horizontal \quad 1A', '1M+1A'),
    P(1, 2, r'稍後太陽的仰角增大。平面鏡與水平的夾角應增大還是減小？', r'Later the elevation of the Sun increases. Should the angle between the mirror and the horizontal be increased or decreased?',
      r'增大（入射角 $=\dfrac{90°+\text{仰角}}{2}$ 增大，鏡與水平的夾角等於入射角）\quad 1', r'Increased (angle of incidence $=\dfrac{90°+\text{elevation}}{2}$ increases, and the mirror’s angle to the horizontal equals the angle of incidence) \quad 1', '1')])
assert i7 == 73
# 驗算：入射方向 180+56=236°，鏡線 73°，反射方向 2*73-236=-90°
assert (2 * 73 - 236) % 360 == 270

# LS8 中：光線偏轉角與入射角
sq(LW, 2,
   r'一條光線射到平面鏡上，入射角為 $i$。光線被反射後，行進方向偏轉了 $d$。',
   r'A ray strikes a plane mirror with an angle of incidence $i$. After reflection, its direction of travel is deviated by $d$.',
   [P(2, 3, r'證明 $d=180°-2i$。', r'Show that $d=180°-2i$.',
      r'入射光線與反射光線之間的角 $=i+r=2i$ \quad 1\\光線原來的方向與新方向相差 $180°-2i$，即 $d=180°-2i$ \quad 1',
      r'The angle between the incident and reflected rays is $i+r=2i$ \quad 1\\The original direction and the new direction differ by $180°-2i$, so $d=180°-2i$ \quad 1', '1+1'),
    P(1, 1, r'當 $i=35°$ 時，求 $d$。', r'Find $d$ when $i=35°$.', r'$d=180°-70°=110°$ \quad 1A', r'$d=180°-70°=110°$ \quad 1A', '1A'),
    P(2, 2, r'要令光線偏轉 100°，入射角應是多少？', r'What angle of incidence is needed to deviate the ray by 100°?',
      r'$100°=180°-2i$ \quad 1M\\$i=40°$ \quad 1A', r'$100°=180°-2i$ \quad 1M\\$i=40°$ \quad 1A', '1M+1A'),
    P(1, 2, r'$d$ 的最大可能值是多少？在甚麼情況下出現？', r'What is the largest possible value of $d$, and when does it occur?',
      r'180°，光線沿法線射到鏡上（$i=0°$）\quad 1', r'180°, when the ray strikes the mirror along the normal ($i=0°$) \quad 1', '1')])

# LS9 難：天花板燈、地上鏡
hl, he, X = 2.4, 1.5, 3.0
x9 = hl * X / (hl + he)
i9 = math.degrees(math.atan(x9 / hl))
sq(LW, 3,
   r'一盞小燈 L 裝在天花板上，離地 2.4 m。一塊平面鏡平放在地上。一名學生的眼睛 E 離地 1.5 m，與 L 的水平距離為 3.0 m，如圖所示（不按比例）。學生從地上的平面鏡看見燈的像。',
   r'A small lamp L is fixed on the ceiling, 2.4 m above the floor. A plane mirror lies flat on the floor. A student’s eye E is 1.5 m above the floor, at a horizontal distance of 3.0 m from L, as shown (not to scale). The student sees an image of the lamp in the mirror on the floor.',
   [P(3, 4, r'設由 L 發出的光線在 P 點被反射後到達 E。求 P 與 L 的水平距離。', r'A ray from L is reflected at point P and reaches E. Find the horizontal distance between P and L.',
      r'$i=r$，兩個直角三角形相似 \quad 1\\$\dfrac{x}{2.4}=\dfrac{3.0-x}{1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x9, 3), r'$i=r$, so the two right-angled triangles are similar \quad 1\\$\dfrac{x}{2.4}=\dfrac{3.0-x}{1.5}$ \quad 1M\\$x=%s$ m \quad 1A' % sf(x9, 3), '1+1M+1A'),
    P(1, 2, r'求入射角。', r'Find the angle of incidence.',
      r'$\tan i=\dfrac{%s}{2.4}$，$i=%s$ \quad 1A' % (sf(x9, 3), dg(i9, 1)), r'$\tan i=\dfrac{%s}{2.4}$, $i=%s$ \quad 1A' % (sf(x9, 3), dg(i9, 1)), '1A'),
    P(2, 3, r'學生沿水平方向後退，遠離燈。P 點會移向燈還是移向學生？解釋你的答案。', r'The student moves horizontally backwards, away from the lamp. Does P move towards the lamp or towards the student? Explain your answer.',
      r'移向學生（遠離燈）\quad 1\\$x=\dfrac{2.4X}{3.9}$，水平距離 $X$ 增大時 $x$ 亦增大 \quad 1', r'Towards the student (away from the lamp) \quad 1\\$x=\dfrac{2.4X}{3.9}$, so $x$ increases as the horizontal distance $X$ increases \quad 1', '1+1')],
   **figs(lampeye))

# LS10 難：兩條光線射到同一鏡上
sq(LW, 3,
   r'兩條光線 X 和 Y 在同一平面內射到一塊平面鏡上，X 的入射角為 25°，Y 的入射角為 55°。兩條光線射到鏡上同一點 O，而且在法線的同一邊。',
   r'Two rays X and Y in the same plane strike a plane mirror at the same point O, on the same side of the normal. The angle of incidence of X is 25° and that of Y is 55°.',
   [P(1, 2, r'求兩條入射光線之間的角。', r'Find the angle between the two incident rays.', r'$55°-25°=30°$ \quad 1A', r'$55°-25°=30°$ \quad 1A', '1A'),
    P(2, 3, r'求兩條反射光線之間的角，並解釋你的答案。', r'Find the angle between the two reflected rays and explain your answer.',
      r'30° \quad 1A\\兩條反射光線都在法線的另一邊，與法線分別成 25° 及 55°（反射角等於入射角），相差 30° \quad 1',
      r'30° \quad 1A\\Both reflected rays are on the other side of the normal, at 25° and 55° to it (angle of reflection = angle of incidence), so they differ by 30° \quad 1', '1A+1'),
    P(2, 3, r'求入射光線 X 與反射光線 Y 之間的角。', r'Find the angle between incident ray X and reflected ray Y.',
      r'X 與法線成 25°，反射光線 Y 在法線另一邊成 55° \quad 1M\\兩者之間的角 $=25°+55°=80°$ \quad 1A', r'X is at 25° to the normal on one side and reflected ray Y is at 55° on the other side \quad 1M\\Angle between them $=25°+55°=80°$ \quad 1A', '1M+1A')])

# =====================================================================
# law：S
# =====================================================================
s(LW, 1, 2, 3,
  r'一條光線被一塊平面鏡反射，入射光線與反射光線之間的角是 96°。求反射角，及反射光線與鏡面的夾角。',
  r'A ray is reflected by a plane mirror. The angle between the incident ray and the reflected ray is 96°. Find the angle of reflection and the angle between the reflected ray and the mirror surface.',
  r'反射角 $=96°\div2=48°$ \quad 1A\\與鏡面的夾角 $=90°-48°=42°$ \quad 1A', r'Angle of reflection $=96°\div2=48°$ \quad 1A\\Angle with the mirror $=90°-48°=42°$ \quad 1A')

s(LW, 1, 2, 3,
  r'一條光線射到一塊平面鏡上，與鏡面成 23°。求反射角，及入射光線與反射光線之間的角。',
  r'A ray strikes a plane mirror at 23° to the mirror surface. Find the angle of reflection and the angle between the incident ray and the reflected ray.',
  r'反射角 $=90°-23°=67°$ \quad 1A\\兩光線之間的角 $=2\times67°=134°$ \quad 1A', r'Angle of reflection $=90°-23°=67°$ \quad 1A\\Angle between the rays $=2\times67°=134°$ \quad 1A')

s(LW, 2, 2, 3,
  r'一條光線被一塊平面鏡反射後，行進方向偏轉了 140°。求入射角。',
  r'After reflection by a plane mirror, the direction of travel of a ray is deviated by 140°. Find the angle of incidence.',
  r'$140°=180°-2i$ \quad 1M\\$i=20°$ \quad 1A', r'$140°=180°-2i$ \quad 1M\\$i=20°$ \quad 1A')

s(LW, 2, 2, 3,
  r'一塊平面鏡與水平成 35°。一條水平光線射到鏡的反射面上，被反射後向上行進。求反射光線與水平方向的夾角。',
  r'A plane mirror is inclined at 35° to the horizontal. A horizontal ray strikes its reflecting surface and travels upwards after reflection. Find the angle between the reflected ray and the horizontal.',
  r'入射光線與鏡面成 35°，反射光線與鏡面亦成 35° \quad 1M\\與水平的夾角 $=35°+35°=70°$ \quad 1A', r'The incident ray makes 35° with the mirror, and so does the reflected ray \quad 1M\\Angle with the horizontal $=35°+35°=70°$ \quad 1A')

hl, he, X = 0.60, 0.90, 2.0
x5 = hl * X / (hl + he)
i5 = math.degrees(math.atan(x5 / hl))
s(LW, 2, 3, 4,
  r'一塊平面鏡平放在桌上。一盞小燈在鏡面上方 0.60 m，一名學生的眼睛在鏡面上方 0.90 m，兩者的水平距離為 2.0 m。燈發出的光被鏡反射後到達眼睛。求反射點與燈的水平距離，及入射角。',
  r'A plane mirror lies flat on a table. A small lamp is 0.60 m above the mirror and a student’s eye is 0.90 m above the mirror, the horizontal distance between them being 2.0 m. Light from the lamp is reflected by the mirror into the eye. Find the horizontal distance from the lamp to the point of reflection, and the angle of incidence.',
  r'$\dfrac{x}{0.60}=\dfrac{2.0-x}{0.90}$ \quad 1M\\$x=%s$ m \quad 1A\\$\tan i=\dfrac{0.80}{0.60}$，$i=%s$ \quad 1A' % (sf(x5, 2), dg(i5, 1)),
  r'$\dfrac{x}{0.60}=\dfrac{2.0-x}{0.90}$ \quad 1M\\$x=%s$ m \quad 1A\\$\tan i=\dfrac{0.80}{0.60}$, $i=%s$ \quad 1A' % (sf(x5, 2), dg(i5, 1)))
assert sf(x5, 2) == '0.80'

s(LW, 2, 2, 3,
  r'一條光線被一塊平面鏡反射。反射光線與鏡面的夾角是反射角的兩倍。求反射角，及入射光線與反射光線之間的角。',
  r'A ray is reflected by a plane mirror. The angle between the reflected ray and the mirror surface is twice the angle of reflection. Find the angle of reflection and the angle between the incident ray and the reflected ray.',
  r'$r+2r=90°$，$r=30°$ \quad 1A\\兩光線之間的角 $=2\times30°=60°$ \quad 1A', r'$r+2r=90°$, so $r=30°$ \quad 1A\\Angle between the rays $=2\times30°=60°$ \quad 1A')

h7, e7 = 1.8, 25
d7 = h7 / tand(e7)
s(LW, 3, 3, 4,
  r'一塊平面鏡豎直地裝在牆上。一束激光向牆行進，與水平成 25° 向下射到鏡上離地 1.8 m 的一點。反射光束射到地上的哪一點？求該點與牆的距離。',
  r'A plane mirror is fixed vertically on a wall. A laser beam travelling towards the wall, sloping downwards at 25° to the horizontal, strikes the mirror at a point 1.8 m above the floor. Find the distance from the wall to the point where the reflected beam reaches the floor.',
  r'鏡豎直，法線水平；入射角 $=25°$，反射光束亦與水平成 25° 向下（離開牆）\quad 1M\\距離 $=\dfrac{1.8}{\tan25°}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d7, 3),
  r'The mirror is vertical so the normal is horizontal; angle of incidence $=25°$, and the reflected beam also slopes downwards at 25° to the horizontal (away from the wall) \quad 1M\\Distance $=\dfrac{1.8}{\tan25°}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d7, 3))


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
    return Q


_selfcheck()


# ---------------- 角度格式：數學模式外的角度加 $...$，數學模式內用 ^\circ ----------------
def _degfix(t):
    if not isinstance(t, str) or '°' not in t:
        return t
    segs, cur, inm, i = [], '', False, 0
    while i < len(t):
        c = t[i]
        if c == '\\' and i + 1 < len(t):   # 跳過轉義字元（包括 \\ 及 \$）
            cur += t[i:i + 2]
            i += 2
            continue
        if c == '$':
            segs.append((inm, cur))
            segs.append((None, '$'))
            cur, inm = '', not inm
        else:
            cur += c
        i += 1
    segs.append((inm, cur))
    out = []
    for m_, p in segs:
        if m_ is None:
            out.append(p)
        elif m_:
            out.append(p.replace('°', r'^\circ'))
        else:
            out.append(re.sub(r'(\d+(?:\.\d+)?)°', lambda mm: '$' + mm.group(1) + r'^\circ$', p))
    return ''.join(out)


_TXT = ('zh', 'en', 'zh_after', 'en_after', 'why_zh', 'why_en', 'ans_zh', 'ans_en', 'ms_zh', 'ms_en')
for _q in Q:
    for _k in _TXT:
        if _k in _q:
            _q[_k] = _degfix(_q[_k])
    for _k in ('opts', 'opts_zh', 'opts_en'):
        if _k in _q:
            _q[_k] = [_degfix(_o) for _o in _q[_k]]
            assert len(set(_q[_k])) == 4
    for _p in _q.get('parts', []):
        for _k in _TXT:
            if _k in _p:
                _p[_k] = _degfix(_p[_k])
    for _k in list(_TXT) + ['opts', 'opts_zh', 'opts_en']:
        _v = _q.get(_k)
        for _t in (_v if isinstance(_v, list) else [_v]):
            assert not (isinstance(_t, str) and '°' in _t), (_k, _t)
    for _p in _q.get('parts', []):
        for _k in _TXT:
            assert '°' not in _p.get(_k, ''), _p.get(_k)
