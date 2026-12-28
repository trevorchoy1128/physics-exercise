# B9 新題：向心加速度、向心力的來源（批次 B9-b2）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb

TOPICS = {'acc': {'zh': '向心加速度', 'en': 'Centripetal acceleration'},
          'source': {'zh': '向心力的來源', 'en': 'Sources of centripetal force'}}
G = 9.81
pi = math.pi
rad = math.radians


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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def o3(*keys):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return [zh[k] for k in keys], [en[k] for k in keys]


Q = []


def MC(diff, topic, zh, en, opts, ans, wz, we, fig=None, figz=None, fige=None, optz=None, opte=None, chk=None, **kw):
    q = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': ans, 'why_zh': wz, 'why_en': we}
    if opts is not None:
        q['opts'] = opts
    else:
        q['opts_zh'], q['opts_en'] = optz, opte
    if fig: q['fig'] = fig
    if figz: q['fig_zh'], q['fig_en'] = figz, fige
    if chk is not None: q['_chk'] = chk
    q.update(kw)
    Q.append(q)


def NMC(diff, topic, zh, en, correct, wrong, unit, wz, we, n=3, fmt=None, **kw):
    """數值 MC：四個值由小至大排列，答案字母自動定出。"""
    f = fmt or (lambda v: sf(v, n))
    vals = [correct] + list(wrong)
    strs = [f(v) for v in vals]
    order = sorted(range(4), key=lambda i: vals[i])
    opts = [strs[i] + unit for i in order]
    ans = 'ABCD'[order.index(0)]
    MC(diff, topic, zh, en, opts, ans, wz, we, chk=strs[0] + unit, **kw)


def SQ(diff, topic, zh, en, parts, **kw):
    q = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    q.update(kw)
    Q.append(q)


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


def S(diff, topic, marks, lines, zh, en, az, ae, **kw):
    q = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    q.update(kw)
    Q.append(q)


# ================= 圖 =================
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = '-{Stealth[length=2.4mm]}'


def T(b):
    return PIC + b + END


def arr(x1, y1, x2, y2, lab=None, pos='right', opt='thick'):
    s = r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (opt, AR, x1, y1, x2, y2)
    if lab:
        s += r' node[%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def W(L, zh, en):
    return zh if L == 'zh' else en


def anchor_of(dx, dy):
    a = math.degrees(math.atan2(dy, dx)) % 360
    names = ['right', 'above right', 'above', 'above left', 'left', 'below left', 'below', 'below right']
    return names[int(((a + 22.5) % 360) // 45)]


def topview(L, ang=90, ccw=True, arrows=None, R=1.6, olab='O', objlab=None, extra='', ring=True, pts=None, rlab=None, mot=True, rang=150, obj=True):
    """俯視圖：圓周、圓心 O、物體在角度 ang。arrows={標籤: 'in'/'out'/'fwd'/'back'}。pts={標籤: 角度} 其他點。"""
    a = rad(ang)
    x, y = R * math.cos(a), R * math.sin(a)
    s = ''
    if ring:
        s += r'\draw[dashed] (0,0) circle (%.2f);' % R
    rb = rad(ang + (rang if ccw else -rang))
    s += r'\fill (0,0) circle (1.6pt); \node[%s,inner sep=2pt] at (0,0) {%s};' % (anchor_of(-math.cos(rb), -math.sin(rb)) if rlab else 'below left', olab)
    if rlab:
        nx, ny = -math.sin(rb), math.cos(rb)
        if ny < 0: nx, ny = -nx, -ny
        s += r'\draw[gray] (0,0) -- (%.3f,%.3f);' % (R * math.cos(rb), R * math.sin(rb))
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (anchor_of(nx, ny), R / 2 * math.cos(rb), R / 2 * math.sin(rb), rlab)
    if mot:
        sgn = 1 if ccw else -1
        a1, a2 = ang + sgn * 200, ang + sgn * 245
        s += r'\draw[thick,%s] (%.3f:%.2f) arc[start angle=%.1f,end angle=%.1f,radius=%.2f];' % (AR, a1, R + 0.3, a1, a2, R + 0.3)
    if obj:
        s += r'\fill (%.3f,%.3f) circle (3pt);' % (x, y)
    if objlab:
        sg = 1 if ccw else -1
        bx, by = sg * math.sin(a) + math.cos(a), -sg * math.cos(a) + math.sin(a)
        s += r'\node[%s,inner sep=7pt] at (%.3f,%.3f) {%s};' % (anchor_of(bx, by), x, y, objlab)
    sgn = 1 if ccw else -1
    D = {'in': (-math.cos(a), -math.sin(a)), 'out': (math.cos(a), math.sin(a)),
         'fwd': (-sgn * math.sin(a), sgn * math.cos(a)), 'back': (sgn * math.sin(a), -sgn * math.cos(a))}
    for lab, d in (arrows or {}).items():
        ux, uy = D[d] if isinstance(d, str) else (math.cos(rad(d)), math.sin(rad(d)))
        ln = 1.0
        s += arr(x + 0.12 * ux, y + 0.12 * uy, x + ln * ux, y + ln * uy, lab, anchor_of(ux, uy))
    for lab, pa in (pts or {}).items():
        px, py = R * math.cos(rad(pa)), R * math.sin(rad(pa))
        s += r'\fill (%.3f,%.3f) circle (2.4pt); \node[%s,inner sep=4pt] at (%.3f,%.3f) {%s};' % (px, py, anchor_of(math.cos(rad(pa)), math.sin(rad(pa))), px, py, lab)
    return T(s + extra)


def hatch(x1, x2, y, up=True):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    n = int((x2 - x1) / 0.2)
    for i in range(n):
        xx = x1 + 0.1 + i * 0.2
        s += r'\draw[line width=0.3pt] (%.2f,%.2f) -- ++(%.2f,%.2f);' % (xx, y, 0.15, 0.15 if up else -0.15)
    return s


def carfront(L, forces=False, centre_left=True):
    """汽車正視圖（水平路面），圓心在左方。"""
    s = r'\draw[thick] (-2.6,0) -- (2.6,0);'
    s += r'\draw[thick,fill=white] (-1.1,0.35) rectangle (1.1,1.15); \draw[thick,fill=white] (-0.75,1.15) -- (-0.55,1.75) -- (0.55,1.75) -- (0.75,1.15);'
    s += r'\fill (-1.0,0) rectangle (-0.6,0.35); \fill (0.6,0) rectangle (1.0,0.35);'
    s += arr(-2.0, 2.3, -3.2, 2.3) + r'\node[above,inner sep=2pt] at (-2.6,2.3) {%s};' % W(L, '往圓心', 'to centre')
    if forces:
        s += arr(0, 0.75, 0, -0.5, '$W$', 'right')
    return T(s)


def cone(L, th=30, thlab=r'$\theta$', Llab=None, pole=False, forces=False, rlab=None, ballab=None, Slen=2.8):
    a = rad(th)
    xb, yb = Slen * math.sin(a), 3 - Slen * math.cos(a)
    s = ''
    if pole:
        s += r'\draw[line width=2.2pt] (0,%.2f) -- (0,3.0);' % (yb - 1.3) + hatch(-0.8, 0.8, yb - 1.3)
    else:
        s += hatch(-1.0, 1.0, 3.0, up=True)
    s += r'\draw[dashed] (0,3) -- (0,%.3f);' % (yb - (0.9 if not pole else 0.0)) if not pole else ''
    s += r'\draw[dashed] (0,%.3f) ellipse (%.3f and 0.38);' % (yb, xb)
    s += r'\draw[thick] (0,3) -- (%.3f,%.3f);' % (xb, yb)
    s += r'\fill (0,%.3f) circle (1.3pt);' % yb
    s += r'\draw (0,2.2) arc[start angle=-90,end angle=%.1f,radius=0.8]; \node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
        -90 + th, 0.95 * math.sin(a / 2) + 0.05, 3 - 0.95 * math.cos(a / 2), thlab)
    s += r'\draw[fill=white] (%.3f,%.3f) circle (0.17);' % (xb, yb)
    if Llab:
        s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (xb / 2 + 0.05, (3 + yb) / 2 + 0.1, Llab)
    if ballab:
        s += r'\node[right,inner sep=6pt] at (%.3f,%.3f) {%s};' % (xb, yb, ballab)
    if rlab:
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt] {%s};' % (yb - 0.65, xb, yb - 0.65, rlab)
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xb, yb - 0.2, xb, yb - 0.8)
    if forces:
        s += arr(xb, yb, xb - 0.9 * math.sin(a), yb + 0.9 * math.cos(a), '$T$', 'below left') + arr(xb, yb - 0.17, xb, yb - 1.1, '$W$', 'right')
    if pole:
        s += r'\node[left,inner sep=4pt] at (0,%.3f) {%s};' % (yb - 0.6, W(L, '柱', 'pole'))
    return T(s)


def bowl(L, th=50, thlab=r'$\theta$', Rlab=None, forces=False):
    Rb = 2.8
    a = rad(th)
    bx, by = Rb * math.sin(a), -Rb * math.cos(a)
    s = r'\draw[line width=1.2pt] (-%.2f,0) arc[start angle=180,end angle=360,radius=%.2f];' % (Rb, Rb)
    s += r'\draw[line width=0.4pt] (-%.2f,0) arc[start angle=180,end angle=360,radius=%.2f];' % (Rb + 0.12, Rb + 0.12)
    s += r'\fill (0,0) circle (1.5pt); \node[above,inner sep=3pt] at (0,0) {C};'
    s += r'\draw[dashed] (0,0) -- (0,%.2f);' % (-Rb)
    s += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (bx, by)
    if Rlab:
        s += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (bx * 0.55, by * 0.55, Rlab)
    s += r'\draw (0,-0.7) arc[start angle=-90,end angle=%.1f,radius=0.7]; \node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (-90 + th, 0.85 * math.sin(a / 2) + 0.06, -0.85 * math.cos(a / 2), thlab)
    s += r'\draw[dashed,gray] (0,%.3f) ellipse (%.3f and 0.3);' % (by, bx)
    s += r'\draw[fill=white] (%.3f,%.3f) circle (0.14);' % (bx, by)
    if forces:
        s += arr(bx, by, bx - 1.0 * math.sin(a), by + 1.0 * math.cos(a), '$R$', 'left') + arr(bx, by - 0.14, bx, by - 1.0, '$W$', 'right')
    return T(s)


def bank(L, th=20, thlab=r'$\theta$', forces=False, wrong=False, body='car'):
    """傾斜路面橫截面，圓心在左方。"""
    a = rad(th)
    Lr = 5.0
    s = r'\draw[thick] (0,0) -- (%.3f,0);' % (Lr * math.cos(a) + 0.4)
    s += r'\draw[thick] (0,0) -- (%.3f,%.3f) -- (%.3f,0);' % (Lr * math.cos(a), Lr * math.sin(a), Lr * math.cos(a))
    s += r'\draw (0.9,0) arc[start angle=0,end angle=%.1f,radius=0.9]; \node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (th, 0.95 * math.cos(a / 2), 0.95 * math.sin(a / 2), thlab)
    cx, cy = 2.6 * math.cos(a), 2.6 * math.sin(a)
    s += (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\draw[thick,fill=white] (-0.75,0.12) rectangle (0.75,0.62);'
          + (r'\draw[thick,fill=white] (-0.45,0.62) -- (-0.3,0.95) -- (0.3,0.95) -- (0.45,0.62);' if body == 'car' else r'\draw[thick,fill=white] (-0.75,0.62) rectangle (0.75,0.95);') +
          r'\fill (-0.7,0) rectangle (-0.4,0.12); \fill (0.4,0) rectangle (0.7,0.12);'
          r'\fill (0,0.45) circle (1.5pt);\end{scope}') % (cx, cy, th)
    gx, gy = cx - 0.45 * math.sin(a), cy + 0.45 * math.cos(a)
    s += arr(-0.4, 3.2, -1.6, 3.2) + r'\node[above,inner sep=2pt] at (-1.0,3.2) {%s};' % W(L, '往圓心', 'to centre')
    if forces:
        s += arr(gx, gy, gx - 1.3 * math.sin(a), gy + 1.3 * math.cos(a), '$R$', 'left') + arr(gx, gy, gx, gy - 1.3, '$W$', 'right')
    if wrong:
        s += arr(gx, gy, gx - 1.3 * math.sin(a), gy + 1.3 * math.cos(a), '$R$', 'above') + arr(gx, gy, gx, gy - 1.3, '$W$', 'below')
        s += arr(gx, gy, gx - 1.3, gy) + arr(gx, gy, gx + 1.3, gy)
        s += r'\node[above,align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % (gx - 1.45, gy + 0.5, W(L, '向心力', 'centripetal\\\\force'))
        s += r'\node[above,align=center,font=\footnotesize] at (%.3f,%.3f) {%s};' % (gx + 1.45, gy + 0.5, W(L, '離心力', 'centrifugal\\\\force'))
        s += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (gx - 1.45, gy + 0.5, gx - 1.2, gy + 0.05, gx + 1.45, gy + 0.5, gx + 1.2, gy + 0.05)
    return T(s)


def plane(L, th=30, forces=True, thlab=r'$\theta$'):
    """飛機後視圖，向左轉彎（左翼較低）。"""
    a = rad(th)
    ux, uy = math.cos(a), -math.sin(a)  # 機翼方向（向右上：右翼高）→ 右翼在 (+ux,-uy)
    wx, wy = math.cos(a), math.sin(a)
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (-2.4 * wx, -2.4 * wy, 2.4 * wx, 2.4 * wy)
    s += r'\draw[thick,fill=white] (0,0) circle (0.35);'
    s += r'\fill (0,0) circle (1.5pt);'
    lx, ly = -2.3 * math.sin(a), 2.3 * math.cos(a)
    if forces:
        s += arr(0, 0, lx, ly, '$L$', 'above left')
        s += arr(0, 0, 0, -1.9, '$W$', 'right')
        s += r'\draw[dashed] (0,0) -- (0,2.4);'
        s += r'\draw (0,1.3) arc[start angle=90,end angle=%.1f,radius=1.3]; \node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (90 + th, -1.45 * math.sin(a / 2), 1.45 * math.cos(a / 2), thlab)
    s += arr(-2.6, -1.6, -3.8, -1.6) + r'\node[above,inner sep=2pt] at (-3.2,-1.6) {%s};' % W(L, '往圓心', 'to centre')
    return T(s)


def rod2(L, r1lab, r2lab, labA='A', labB='B'):
    """俯視圖：O 為固定釘，A、B 以兩條繩串連，一起繞 O 轉動。"""
    s = r'\draw[dashed] (0,0) circle (1.4); \draw[dashed] (0,0) circle (3.0);'
    s += r'\fill (0,0) circle (2pt); \node[above left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[thick] (0,0) -- (1.25,0) (1.55,0) -- (2.85,0);'
    s += r'\draw[thick,fill=white] (1.25,-0.15) rectangle (1.55,0.15) (2.85,-0.15) rectangle (3.15,0.15);'
    s += r'\node[above left,inner sep=2pt] at (1.25,0.15) {%s}; \node[above right,inner sep=3pt] at (3.15,0.15) {%s};' % (labA, labB)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.6) -- (1.4,-0.6) node[midway,below,inner sep=2pt] {%s};' % r1lab
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-1.35) -- (3.0,-1.35) node[midway,below,inner sep=2pt] {%s};' % r2lab
    s += r'\draw[gray] (1.4,-0.2) -- (1.4,-0.7) (3.0,-0.2) -- (3.0,-1.5);'
    s += r'\draw[thick,%s] (60:3.35) arc[start angle=60,end angle=110,radius=3.35];' % AR
    return T(s)


def turnside(L, rlab=None, string=False, blab=None):
    """轉盤側視圖。"""
    s = r'\draw[thick,fill=gray!15] (-2.6,0) rectangle (2.6,0.22);'
    s += r'\draw[thick] (-0.18,0) rectangle (0.18,-0.9); \draw[thick] (-0.9,-0.9) -- (0.9,-0.9);'
    s += r'\draw[dashed] (0,-1.1) -- (0,2.0); \node[above] at (0,2.0) {%s};' % W(L, '轉軸', 'axis')
    s += r'\draw[thick,%s] (-0.45,1.55) arc[start angle=200,end angle=520,x radius=0.48,y radius=0.16];' % AR
    s += r'\draw[thick,fill=white] (1.5,0.22) rectangle (2.0,0.62);'
    if blab:
        s += r'\node[above,inner sep=3pt] at (1.75,0.62) {%s};' % blab
    if string:
        s += r'\draw[thick] (0,0.42) -- (1.5,0.42); \fill (0,0.42) circle (1.5pt);'
    if rlab:
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.45) -- (1.75,-0.45) node[midway,below,inner sep=2pt] {%s};' % rlab
        s += r'\draw[gray] (1.75,0.0) -- (1.75,-0.6);'
    return T(s)


def tube(L, rlab='$r$'):
    """離心力實驗：橡膠塞、玻璃管、懸掛砝碼。"""
    s = r'\draw[thick,fill=gray!10] (-0.12,-1.4) rectangle (0.12,0.6);'
    s += r'\draw[dashed] (0,0.75) ellipse (3.0 and 0.4);'
    s += r'\draw[thick] (0,0.6) -- (3.0,0.75); \draw[thick] (0,0.6) -- (0,-2.0);'
    s += r'\draw[fill=gray!30] (3.0,0.75) circle (0.18);'
    s += r'\node[above right,inner sep=4pt] at (3.05,0.85) {%s};' % W(L, '橡膠塞', 'rubber stopper')
    s += r'\draw[thick,fill=white] (-0.3,-2.0) rectangle (0.3,-2.6); \node[right,inner sep=6pt] at (0.3,-2.3) {%s};' % W(L, '懸掛的砝碼', 'hanging masses')
    s += r'\node[left,inner sep=6pt] at (-0.12,-0.4) {%s};' % W(L, '玻璃管', 'glass tube')
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,1.45) -- (3.0,1.45) node[midway,above,inner sep=2pt] {%s};' % rlab
    s += r'\draw[gray] (0,0.7) -- (0,1.6) (3.0,0.95) -- (3.0,1.6);'
    return T(s)


def bead(L, rlab='$r$', axis=True):
    s = r'\draw[thick] (0,0) ellipse (2.2 and 0.5);'
    s += r'\draw[dashed] (0,-1.2) -- (0,1.6);' + (r'\node[above] at (0,1.6) {%s};' % W(L, '豎直轉軸', 'vertical axis') if axis else '') + r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[fill=white] (2.2,0) circle (0.15);'
    s += r'\node[right,inner sep=5pt] at (2.3,0.1) {%s};' % W(L, '珠子', 'bead')
    s += r'\node[below left,inner sep=2pt] at (-1.2,-0.42) {%s};' % W(L, '水平鐵線圈', 'horizontal wire ring')
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (2.05,0) node[midway,above,inner sep=2pt] {%s};' % rlab
    return T(s)


def wreck(L):
    s = hatch(-1.0, 1.0, 3.2)
    s += r'\draw[thick] (0,3.2) -- (0,0.35);'
    s += r'\draw[dashed] (-1.5,0.55) arc[start angle=-120,end angle=-60,radius=3.0];'
    s += r'\fill[gray!50] (0,0) circle (0.35); \draw[thick] (0,0) circle (0.35);'
    s += arr(0.45, 0, 1.5, 0, '$v$', 'right')
    s += r'\node[left,inner sep=4pt] at (0,1.8) {%s};' % W(L, '鋼纜', 'cable')
    s += r'\node[left,inner sep=6pt] at (-0.35,0) {%s};' % W(L, '拆樓鐵球', 'wrecking ball')
    return T(s)


def rails(L):
    """玩具火車正視圖，圓心在左方。"""
    s = r'\draw[thick] (-2.4,0) -- (2.4,0);'
    s += r'\fill (-1.0,0) rectangle (-0.75,0.25); \fill (0.75,0) rectangle (1.0,0.25);'
    s += r'\draw[thick,fill=white] (-1.05,0.25) rectangle (-0.6,0.55) (0.6,0.25) rectangle (1.05,0.55);'
    s += r'\draw[thick,fill=white] (-0.6,0.12) rectangle (-0.52,0.55) (0.52,0.12) rectangle (0.6,0.55);'
    s += r'\draw[thick,fill=white] (-1.3,0.55) rectangle (1.3,1.5);'
    s += r'\node[below,inner sep=3pt,font=\footnotesize] at (-1.1,0) {%s};' % W(L, '內路軌', 'inner rail')
    s += r'\node[below,inner sep=3pt,font=\footnotesize] at (1.1,0) {%s};' % W(L, '外路軌', 'outer rail')
    s += arr(-1.9, 2.0, -3.1, 2.0) + r'\node[above,inner sep=2pt] at (-2.5,2.0) {%s};' % W(L, '往圓心', 'to centre')
    s += r'\draw[-{Stealth[length=1.6mm]}] (0.15,-0.85) node[below,inner sep=1pt,font=\footnotesize] {%s} -- (0.54,0.1);' % W(L, '輪緣', 'flange')
    return T(s)


def halfpipe(L):
    s = r'\draw[line width=1.2pt] (-2.6,2.6) arc[start angle=180,end angle=360,radius=2.6];'
    s += r'\fill (0,2.6) circle (1.5pt); \node[above] at (0,2.6) {%s};' % W(L, '圓心', 'centre')
    s += r'\fill (0,0) circle (3pt);'
    s += arr(0, 0.12, 0, 1.2, 'P', 'above') + arr(0, -0.12, 0, -1.0, 'Q', 'below') + arr(0.12, 0, 1.2, 0, 'R', 'right') + arr(-0.12, 0, -1.2, 0, 'S', 'left')
    s += r'\draw[thick,%s] (-1.2,-0.55) .. controls (-0.6,-0.75) .. (-0.1,-0.75);' % AR if False else ''
    s += r'\node[right,inner sep=3pt,align=left,font=\footnotesize] at (2.8,1.0) {%s};' % W(L, '滑板手向右滑', 'skateboarder\\\\moving right')
    return T(s)


def wheel(L):
    s = r'\draw[line width=1.2pt] (0,0) circle (1.6); \draw (0,0) circle (1.48);'
    for k in range(8):
        s += r'\draw[line width=0.4pt] (0,0) -- (%.3f:1.48);' % (k * 45)
    s += r'\fill (0,0) circle (2pt); \node[inner sep=1pt,font=\footnotesize] at (-0.2,-0.42) {O};'
    s += r'\fill (0,1.6) circle (2.2pt); \node[above,inner sep=3pt] at (0,1.6) {P};'
    s += r'\draw[thick] (0,0) -- (0,1.48); \fill (0,0.8) circle (2.2pt); \node[right,inner sep=3pt] at (0,0.8) {Q};'
    s += r'\draw[thick,%s] (30:1.95) arc[start angle=30,end angle=-30,radius=1.95];' % AR
    s += r'\draw[thick] (0,-1.6) -- (-0.5,-2.4) (0,0) -- (0.6,-2.4);' if False else ''
    return T(s)


def centrifuge(L):
    s = r'\draw[thick] (0,0) circle (2.3); \fill (0,0) circle (2pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[thick,fill=white] (0.45,-0.16) -- (1.65,-0.16) arc[start angle=-90,end angle=90,radius=0.16] -- (0.45,0.16) -- cycle;'
    s += r'\fill[gray!45] (1.0,-0.16) -- (1.65,-0.16) arc[start angle=-90,end angle=90,radius=0.16] -- (1.0,0.16) -- cycle;'
    s += r'\draw[thick] (0.45,-0.16) -- (1.65,-0.16) arc[start angle=-90,end angle=90,radius=0.16] -- (0.45,0.16) -- cycle;'
    s += r'\node[above,inner sep=4pt] at (1.0,0.16) {S}; \node[right,inner sep=3pt] at (1.81,0) {B};'
    s += r'\draw[thick,%s] (60:2.6) arc[start angle=60,end angle=110,radius=2.6];' % AR
    s += r'\node[below,inner sep=3pt,font=\footnotesize] at (1.1,-0.2) {%s};' % W(L, '離心管', 'tube')
    return T(s)


def rotor(L):
    s = r'\draw[line width=1.4pt] (-1.9,0.3) -- (-1.9,3.2) (1.9,0.3) -- (1.9,3.2);'
    s += r'\draw[dashed] (0,0.3) -- (0,3.5); \node[above] at (0,3.5) {%s};' % W(L, '轉軸', 'axis')
    s += r'\draw[thick] (-1.85,0.3) -- (1.85,0.3); \node[below,inner sep=3pt,font=\footnotesize] at (0.95,0.3) {%s};' % W(L, '已降下的地台', 'floor (lowered)')
    s += r'\draw[thick,fill=white] (1.5,1.4) rectangle (1.9,2.0); \node[left,inner sep=3pt] at (1.5,1.7) {X};'
    s += r'\draw[thick,%s] (-0.5,2.9) arc[start angle=200,end angle=520,x radius=0.52,y radius=0.17];' % AR
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0.9) -- (1.9,0.9) node[midway,above,inner sep=2pt] {$r$};'
    return T(s)


def puck(L, lab):
    s = r'\draw[dashed] (0,0) circle (2.4); \fill (0,0) circle (2pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[thick] (0,0) -- (0.6,0); \draw[thick,fill=white] (0.6,-0.14) rectangle (1.6,0.14); \draw[thick] (1.6,0) -- (2.25,0);'
    s += r'\node[above,inner sep=4pt,font=\footnotesize] at (1.1,0.14) {%s};' % W(L, '彈簧秤', 'spring balance')
    s += r'\draw[thick,fill=gray!30] (2.4,0) circle (0.15);'
    s += r'\node[right,inner sep=5pt] at (2.55,0) {%s};' % lab
    s += r'\draw[thick,%s] (35:2.75) arc[start angle=35,end angle=80,radius=2.75];' % AR
    return T(s)


def graph(L, xs, ys, xl, yl, nx, ny, xstep, ystep, pts):
    """正方形方格（每格 0.8 cm），pts 為數據點 (x, y)。"""
    c = 0.8
    s = r'\draw[gray!45,line width=0.3pt] (0,0) grid[step=%.2f] (%.2f,%.2f);' % (c / 2, nx * c, ny * c)
    s += r'\draw[gray!80,line width=0.5pt] (0,0) grid[step=%.2f] (%.2f,%.2f);' % (c, nx * c, ny * c)
    s += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (nx * c + 0.4, xl)
    s += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above] {%s};' % (ny * c + 0.4, yl)
    for i in range(nx + 1):
        if i % 1 == 0:
            s += r'\node[below,font=\footnotesize] at (%.2f,0) {%s};' % (i * c, xs(i))
    for j in range(1, ny + 1):
        s += r'\node[left,font=\footnotesize] at (0,%.2f) {%s};' % (j * c, ys(j))
    for (x, y) in pts:
        X, Y = x / xstep * c, y / ystep * c
        s += r'\draw (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % (X, Y, X, Y, X, Y, X, Y)
    x1, y1 = pts[-1]
    s += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (x1 / xstep * c * 1.08, y1 / ystep * c * 1.08)
    return T(s)


def boxfloor(L):
    s = hatch(-2.4, 2.4, 0, up=False)
    s += r'\draw[thick,fill=white] (-0.6,0) rectangle (0.6,0.9); \node at (0,0.45) {%s};' % W(L, '包裹', 'parcel')
    s += r'\node[below,inner sep=6pt] at (1.6,0) {%s};' % W(L, '車斗地板', 'floor of van')
    s += arr(-1.6, 1.5, -2.8, 1.5) + r'\node[above,inner sep=2pt] at (-2.2,1.5) {%s};' % W(L, '往圓心', 'to centre')
    return T(s)


# ======================================================================
# 向心加速度 acc：MC 17
# ======================================================================
_ar = {'P': 'in', 'Q': 'out', 'R': 'fwd', 'S': 'back'}
MC(1, 'acc', r'圖中所示為一架玩具車沿水平圓形路軌以恆速率作逆時針運動的俯視圖，O 為圓心。玩具車在圖示一刻位於 X。哪一個箭咀顯示玩具車在該刻的加速度方向？',
   r'The figure shows the top view of a toy car moving anticlockwise with constant speed along a horizontal circular track with centre O. At the instant shown, the toy car is at X. Which arrow shows the direction of the acceleration of the toy car at that instant?',
   ['P', 'Q', 'R', 'S'], 'A',
   r'勻速圓周運動的加速度（向心加速度）時刻指向圓心，即 P。R 是速度方向（沿切線）；以為加速度沿運動方向會選 R；Q 是「離心」的錯誤概念。',
   r'The acceleration in uniform circular motion (centripetal acceleration) always points towards the centre, i.e. P. R is the direction of the velocity (along the tangent); thinking that acceleration is along the motion gives R; Q comes from the wrong idea of a "centrifugal" effect.',
   figz=topview('zh', 120, True, _ar, objlab='X'), fige=topview('en', 120, True, _ar, objlab='X'))

oz, oe = o3('1', '12', '13', '123')
MC(1, 'acc', r'摩天輪以恆定的轉速轉動，其中一個車廂作勻速圓周運動。以下哪些有關這車廂的物理量保持不變？\\ (1) 轉一圈所需的時間\\ (2) 加速度的方向\\ (3) 作用於車廂的合力',
   r'A Ferris wheel rotates at a steady rate, and one of its capsules is in uniform circular motion. Which of the following quantities of this capsule remain constant?\\ (1) the time taken for one revolution\\ (2) the direction of the acceleration\\ (3) the net force on the capsule',
   None, 'A',
   r'轉速恆定，周期（轉一圈所需的時間）不變，(1) 正確。加速度時刻指向圓心，車廂位置改變時方向也隨之改變，(2) 錯。合力 $F=ma$ 同樣時刻指向圓心，大小不變但方向不斷改變，合力不是恆量，(3) 錯。只有 (1)。',
   r'The rate of rotation is steady, so the period (time for one revolution) is constant: (1) is correct. The acceleration always points towards the centre, so its direction changes as the capsule moves round: (2) is wrong. The net force $F=ma$ also always points towards the centre; its magnitude is constant but its direction keeps changing, so it is not constant: (3) is wrong. (1) only.',
   optz=oz, opte=oe)

v3, r3 = 1.5, 2.5
NMC(1, 'acc', r'一艘遙控模型船在水池中以恆速率 1.5 m s$^{-1}$ 沿半徑 2.5 m 的水平圓周航行。模型船的向心加速度是多少？',
    r'A remote-controlled model boat sails on a pond with a constant speed of 1.5 m s$^{-1}$ along a horizontal circle of radius 2.5 m. What is the centripetal acceleration of the model boat?',
    v3 ** 2 / r3, [v3 / r3, v3 * r3, v3 ** 2 / r3 ** 2], ' m s$^{-2}$',
    r'$a=\dfrac{v^2}{r}=\dfrac{1.5^2}{2.5}=%s$ m s$^{-2}$。$\dfrac{v}{r}=%s$ 漏了平方；$vr=%s$ 公式錯；$\dfrac{v^2}{r^2}=%s$ 把半徑也平方了。' % (sf(v3 ** 2 / r3), sf(v3 / r3), sf(v3 * r3), sf(v3 ** 2 / r3 ** 2)),
    r'$a=\dfrac{v^2}{r}=\dfrac{1.5^2}{2.5}=%s$ m s$^{-2}$. $\dfrac{v}{r}=%s$ misses the square; $vr=%s$ uses a wrong formula; $\dfrac{v^2}{r^2}=%s$ squares the radius too.' % (sf(v3 ** 2 / r3), sf(v3 / r3), sf(v3 * r3), sf(v3 ** 2 / r3 ** 2)))

r4, w4 = 0.40, 2.5
NMC(1, 'acc', r'酒樓圓桌上的玻璃轉盤以角速度 2.5 rad s$^{-1}$ 轉動。轉盤上一隻碟與轉軸相距 0.40 m，隨轉盤轉動。碟的向心加速度是多少？',
    r'The glass turntable on a round restaurant table rotates with an angular speed of 2.5 rad s$^{-1}$. A plate on the turntable, 0.40 m from the axis, rotates with the turntable. What is the centripetal acceleration of the plate?',
    r4 * w4 ** 2, [r4 * w4, w4 ** 2, w4 ** 2 / r4], ' m s$^{-2}$',
    r'$a=r\omega^2=0.40\times2.5^2=%s$ m s$^{-2}$。$r\omega=%s$ 是速率（單位 m s$^{-1}$）；$%s$ 只計 $\omega^2$；$\omega^2/r=%s$ 公式倒轉。' % (sf(r4 * w4 ** 2), sf(r4 * w4), sf(w4 ** 2), sf(w4 ** 2 / r4)),
    r'$a=r\omega^2=0.40\times2.5^2=%s$ m s$^{-2}$. $r\omega=%s$ is the speed (in m s$^{-1}$); $%s$ is just $\omega^2$; $\omega^2/r=%s$ inverts the formula.' % (sf(r4 * w4 ** 2), sf(r4 * w4), sf(w4 ** 2), sf(w4 ** 2 / r4)))

r5, n5 = 0.050, 1500
w5 = n5 * 2 * pi / 60
a5 = r5 * w5 ** 2
NMC(2, 'acc', r'實驗室的旋塗機把一塊晶片以每分鐘 1500 轉的轉速轉動。晶片邊緣與轉軸相距 5.0 cm。晶片邊緣的向心加速度是多少？',
    r'A spin coater in a laboratory rotates a wafer at 1500 revolutions per minute. The edge of the wafer is 5.0 cm from the axis. What is the centripetal acceleration of the edge of the wafer?',
    a5, [r5 * 25 ** 2, r5 * n5 ** 2, r5 * (n5 * 2 * pi) ** 2], ' m s$^{-2}$',
    r'$\omega=\dfrac{1500\times2\pi}{60}=%s$ rad s$^{-1}$，$a=r\omega^2=0.050\times%s^2=%s$ m s$^{-2}$。$%s$：以每秒 25 轉當作 $\omega$（漏 $2\pi$）；$%s$：沒有換算 rpm；$%s$：漏除 60。' % (
        sf(w5), sf(w5), sf(a5), sf(r5 * 625), sf(r5 * n5 ** 2), sf(r5 * (n5 * 2 * pi) ** 2)),
    r'$\omega=\dfrac{1500\times2\pi}{60}=%s$ rad s$^{-1}$, $a=r\omega^2=0.050\times%s^2=%s$ m s$^{-2}$. $%s$: uses 25 rev s$^{-1}$ as $\omega$ (misses $2\pi$); $%s$: rpm not converted; $%s$: forgets to divide by 60.' % (
        sf(w5), sf(w5), sf(a5), sf(r5 * 625), sf(r5 * n5 ** 2), sf(r5 * (n5 * 2 * pi) ** 2)),
    fmt=lambda v: '$' + sci(v) + '$')

MC(2, 'acc', r'一塊水平圓盤以恆角速度繞通過其中心的豎直軸轉動。P 和 Q 是圓盤上的兩點，與轉軸的距離分別為 $r$ 和 $3r$。$\dfrac{Q\text{ 的向心加速度}}{P\text{ 的向心加速度}}$ 是多少？',
   r'A horizontal disc rotates with constant angular velocity about a vertical axis through its centre. P and Q are two points on the disc at distances $r$ and $3r$ from the axis respectively. What is $\dfrac{\text{centripetal acceleration of Q}}{\text{centripetal acceleration of P}}$?',
   [r'$\dfrac{1}{3}$', '1', '3', '9'], 'C',
   r'同一圓盤上各點的 $\omega$ 相同，$a=r\omega^2\propto r$，所以比為 3。用 $a=v^2/r$ 而以為 $v$ 相同會得 $\frac{1}{3}$；以為 $a\propto r^2$ 會得 9；以為同一圓盤加速度相同會得 1。',
   r'All points on the disc have the same $\omega$, so $a=r\omega^2\propto r$ and the ratio is 3. Using $a=v^2/r$ with the same $v$ gives $\frac{1}{3}$; thinking $a\propto r^2$ gives 9; thinking all points have the same acceleration gives 1.')

MC(2, 'acc', r'汽車 X 以 10 m s$^{-1}$ 駛過半徑 40 m 的水平彎道，汽車 Y 以 20 m s$^{-1}$ 駛過半徑 50 m 的水平彎道。$\dfrac{Y\text{ 的向心加速度}}{X\text{ 的向心加速度}}$ 是多少？',
   r'Car X travels round a horizontal bend of radius 40 m at 10 m s$^{-1}$. Car Y travels round a horizontal bend of radius 50 m at 20 m s$^{-1}$. What is $\dfrac{\text{centripetal acceleration of Y}}{\text{centripetal acceleration of X}}$?',
   ['1.6', '2', '3.2', '4'], 'C',
   r'$a_X=\dfrac{10^2}{40}=%s$ m s$^{-2}$，$a_Y=\dfrac{20^2}{50}=%s$ m s$^{-2}$，比為 $\dfrac{8.0}{2.5}=3.2$。1.6 誤用了 $\dfrac{v}{r}$ 之比；2 只考慮速率之比；4 只考慮 $v^2$ 之比，漏了半徑。' % (sf(100 / 40, 2), sf(400 / 50, 2)),
   r'$a_X=\dfrac{10^2}{40}=%s$ m s$^{-2}$, $a_Y=\dfrac{20^2}{50}=%s$ m s$^{-2}$, so the ratio is $\dfrac{8.0}{2.5}=3.2$. 1.6 wrongly uses the ratio of $\dfrac{v}{r}$; 2 considers only the ratio of speeds; 4 considers only the ratio of $v^2$ and ignores the radii.' % (sf(100 / 40, 2), sf(400 / 50, 2)))

NMC(2, 'acc', r'一個冰球以一條輕繩繫於光滑冰面上的固定點，以恆速率 2.5 m s$^{-1}$ 作勻速圓周運動。由某一點起計，冰球轉了半圈。在這段時間內，冰球速度的改變的量值是多少？',
    r'An ice puck tied by a light string to a fixed point on smooth ice moves in uniform circular motion with a constant speed of 2.5 m s$^{-1}$. Starting from a certain point, the puck makes half a revolution. What is the magnitude of the change in velocity of the puck during this time?',
    5.0, [0.0001, 2.5, 2.5 * math.sqrt(2)], ' m s$^{-1}$',
    r'轉了半圈後速度方向剛好相反：$\Delta v=2.5-(-2.5)=5.0$ m s$^{-1}$。以為速率不變所以改變為 0 是錯的（速度是矢量）；$3.5$ m s$^{-1}$ 是轉了四分之一圈的情況。',
    r'After half a revolution the velocity is exactly reversed: $\Delta v=2.5-(-2.5)=5.0$ m s$^{-1}$. Thinking that the change is 0 because the speed is unchanged is wrong (velocity is a vector); $3.5$ m s$^{-1}$ is the case for a quarter of a revolution.',
    fmt=lambda v: '0' if v < 0.01 else sf(v, 2))

v9, r9 = 6.0, 3.0
t9 = (pi * r9 / 2) / v9
dv9 = v9 * math.sqrt(2)
aav9 = dv9 / t9
NMC(3, 'acc', r'一名單車手以恆速率 6.0 m s$^{-1}$ 沿半徑 3.0 m 的水平圓形路徑行駛，由 P 駛至 Q，剛好轉了四分之一圈。單車手由 P 至 Q 的平均加速度的量值是多少？',
    r'A cyclist moves with a constant speed of 6.0 m s$^{-1}$ along a horizontal circular path of radius 3.0 m, from P to Q, which is exactly a quarter of a revolution. What is the magnitude of the average acceleration of the cyclist from P to Q?',
    aav9, [0.0001, v9 / t9, v9 ** 2 / r9], ' m s$^{-2}$',
    r'所需時間 $t=\dfrac{\frac{1}{4}(2\pi r)}{v}=\dfrac{\pi(3.0)}{2(6.0)}=%s$ s；P 和 Q 的速度互相垂直，$|\Delta v|=\sqrt{6.0^2+6.0^2}=%s$ m s$^{-1}$；平均加速度 $=\dfrac{%s}{%s}=%s$ m s$^{-2}$。$%s$ m s$^{-2}$ 是瞬時向心加速度 $v^2/r$；$%s$ 以 $\Delta v=6.0$ 計；0 誤以為速率不變便沒有加速度。' % (
        sf(t9), sf(dv9), sf(dv9), sf(t9), sf(aav9), sf(v9 ** 2 / r9), sf(v9 / t9)),
    r'Time taken $t=\dfrac{\frac{1}{4}(2\pi r)}{v}=\dfrac{\pi(3.0)}{2(6.0)}=%s$ s; the velocities at P and Q are perpendicular, so $|\Delta v|=\sqrt{6.0^2+6.0^2}=%s$ m s$^{-1}$; average acceleration $=\dfrac{%s}{%s}=%s$ m s$^{-2}$. $%s$ m s$^{-2}$ is the instantaneous centripetal acceleration $v^2/r$; $%s$ takes $\Delta v=6.0$; 0 wrongly assumes no acceleration since the speed is constant.' % (
        sf(t9), sf(dv9), sf(dv9), sf(t9), sf(aav9), sf(v9 ** 2 / r9), sf(v9 / t9)),
    fmt=lambda v: '0' if v < 0.01 else sf(v))

oz, oe = o3('12', '13', '23', '123')
MC(1, 'acc', r'一件物體作勻速圓周運動。以下哪些物理量的量值保持不變？\\ (1) 動能\\ (2) 動量\\ (3) 加速度',
   r'An object is in uniform circular motion. The magnitudes of which of the following quantities remain constant?\\ (1) kinetic energy\\ (2) momentum\\ (3) acceleration',
   None, 'D',
   r'速率不變，所以動能 $\frac{1}{2}mv^2$、動量的量值 $mv$ 和加速度的量值 $v^2/r$ 都不變（題目只問量值）。動量和加速度的方向會改變，但這不影響量值。',
   r'The speed is constant, so the kinetic energy $\frac{1}{2}mv^2$, the magnitude of momentum $mv$ and the magnitude of acceleration $v^2/r$ are all constant (only magnitudes are asked). The directions of momentum and acceleration change, but this does not affect their magnitudes.',
   optz=oz, opte=oe)

MC(2, 'acc', r'一個水平轉盤以恆角速度轉動。一名學生把智能手機（內有加速度感應器）放在轉盤上不同位置，量度手機在與轉軸相距 $r$ 時的向心加速度 $a$。以下哪一項最能描述 $a$ 與 $r$ 的關係？',
   r'A horizontal turntable rotates with constant angular velocity. A student places a smartphone (with an acceleration sensor) at different positions on the turntable and measures the centripetal acceleration $a$ of the phone at distance $r$ from the axis. Which of the following best describes the relationship between $a$ and $r$?',
   None, 'B',
   r'$\omega$ 固定，$a=r\omega^2$，所以 $a$ 與 $r$ 成正比。以 $a=v^2/r$ 並以為 $v$ 固定會誤選 $a\propto\frac{1}{r}$；其實 $v=r\omega$ 也隨 $r$ 增加。',
   r'$\omega$ is fixed, so $a=r\omega^2$ and $a$ is directly proportional to $r$. Using $a=v^2/r$ with $v$ assumed fixed wrongly gives $a\propto\frac{1}{r}$; in fact $v=r\omega$ also increases with $r$.',
   optz=[r'$a$ 與 $r$ 無關', r'$a$ 與 $r$ 成正比', r'$a$ 與 $r$ 成反比', r'$a$ 與 $r^2$ 成正比'],
   opte=[r'$a$ is independent of $r$', r'$a$ is directly proportional to $r$', r'$a$ is inversely proportional to $r$', r'$a$ is directly proportional to $r^2$'])

NMC(2, 'acc', r'一輛巴士以某恆速率駛過一個水平彎道。若巴士以快 50\% 的速率駛過同一彎道，它的向心加速度變為原來的多少倍？',
    r'A bus travels round a horizontal bend at a certain constant speed. If the bus travels round the same bend at a speed 50\% higher, how many times the original value does its centripetal acceleration become?',
    2.25, [1.5, 3.0, math.sqrt(1.5)], '',
    r'$a=\dfrac{v^2}{r}$，$r$ 不變，$a\propto v^2$：$1.5^2=2.25$ 倍。1.5 倍以為 $a\propto v$；3 倍誤把 1.5 再乘以 2；1.22 倍誤用 $\sqrt{1.5}$。',
    r'$a=\dfrac{v^2}{r}$ with $r$ unchanged, so $a\propto v^2$: $1.5^2=2.25$ times. 1.5 times assumes $a\propto v$; 3 times wrongly doubles 1.5; 1.22 times wrongly uses $\sqrt{1.5}$.',
    fmt=lambda v: {2.25: '2.25', 1.5: '1.5', 3.0: '3', }.get(v, sf(v)))

r13, k13 = 0.080, 2000
w13 = math.sqrt(k13 * G / r13)
n13 = w13 * 60 / (2 * pi)
w13b = math.sqrt(k13 / r13)
NMC(3, 'acc', r'某離心機的樣本與轉軸相距 8.0 cm。要使樣本的向心加速度達到 $2000g$（$g=9.81$ m s$^{-2}$），離心機每分鐘最少要轉多少圈？',
    r'In a centrifuge, a sample is 8.0 cm from the axis. To give the sample a centripetal acceleration of $2000g$ ($g=9.81$ m s$^{-2}$), what is the minimum number of revolutions per minute of the centrifuge?',
    n13, [w13b * 60 / (2 * pi), w13, w13 * 60], '',
    r'$r\omega^2=2000\times9.81$，$\omega=\sqrt{\dfrac{19620}{0.080}}=%s$ rad s$^{-1}$；每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$。$%s$ 漏乘 $g$；$%s$ 是 $\omega$ 的數值（沒有換算）；$%s$ 只乘 60 而沒有除以 $2\pi$。' % (
        sf(w13), sf(w13), sf(n13), sf(w13b * 60 / (2 * pi)), sf(w13), sci(w13 * 60)),
    r'$r\omega^2=2000\times9.81$, $\omega=\sqrt{\dfrac{19620}{0.080}}=%s$ rad s$^{-1}$; revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$. $%s$ forgets to multiply by $g$; $%s$ is the value of $\omega$ (not converted); $%s$ multiplies by 60 without dividing by $2\pi$.' % (
        sf(w13), sf(w13), sf(n13), sf(w13b * 60 / (2 * pi)), sf(w13), sci(w13 * 60)),
    fmt=lambda v: '$' + sci(v) + '$' if v >= 1000 else sf(v))

MC(1, 'acc', r'一件物體以速率 $v$ 和角速度 $\omega$ 作半徑為 $r$ 的勻速圓周運動。以下哪一個式子\textbf{不}等於物體的向心加速度？',
   r'An object moves in uniform circular motion of radius $r$ with speed $v$ and angular velocity $\omega$. Which of the following expressions is \textbf{not} equal to the centripetal acceleration of the object?',
   [r'$\dfrac{v^2}{r}$', r'$r\omega^2$', r'$v\omega$', r'$\dfrac{v}{\omega}$'], 'D',
   r'$v=r\omega$，所以 $\dfrac{v^2}{r}=r\omega^2=v\omega$ 都是向心加速度；$\dfrac{v}{\omega}=r$ 是半徑，單位為 m，不是加速度。',
   r'Since $v=r\omega$, $\dfrac{v^2}{r}=r\omega^2=v\omega$ are all the centripetal acceleration; $\dfrac{v}{\omega}=r$ is the radius, with unit m, not an acceleration.')

oz, oe = o3('1', '12', '23', '123')
MC(2, 'acc', r'一件物體作勻速圓周運動。以下哪些陳述是正確的？\\ (1) 物體的加速度與速度互相垂直。\\ (2) 物體的加速度方向不斷改變。\\ (3) 作用於物體的合力不對物體做功。',
   r'An object is in uniform circular motion. Which of the following statements are correct?\\ (1) The acceleration of the object is perpendicular to its velocity.\\ (2) The direction of the acceleration of the object keeps changing.\\ (3) The net force acting on the object does no work on it.',
   None, 'D',
   r'(1) 加速度指向圓心，速度沿切線，兩者垂直。(2) 物體轉動時，「指向圓心」的方向不斷改變。(3) 合力與位移（沿切線）時刻垂直，不做功，所以動能不變。三項都正確。',
   r'(1) The acceleration points to the centre and the velocity is along the tangent, so they are perpendicular. (2) As the object moves round, the direction "towards the centre" keeps changing. (3) The net force is always perpendicular to the displacement (along the tangent), so it does no work and the KE is constant. All three are correct.',
   optz=oz, opte=oe)

Lm, Lh = 0.10, 0.075
wm, wh = 2 * pi / 3600, 2 * pi / 43200
rat16 = (Lm * wm ** 2) / (Lh * wh ** 2)
NMC(3, 'acc', r'一個掛牆鐘的分針長 0.10 m，時針長 0.075 m，兩者都以恆角速度轉動。$\dfrac{\text{分針末端的向心加速度}}{\text{時針末端的向心加速度}}$ 是多少？',
    r'The minute hand of a wall clock is 0.10 m long and the hour hand is 0.075 m long. Both rotate with constant angular velocity. What is $\dfrac{\text{centripetal acceleration of the tip of the minute hand}}{\text{centripetal acceleration of the tip of the hour hand}}$?',
    rat16, [Lm / Lh * 12, 144, 144 * Lh / Lm], '',
    r'分針每 1 h 轉一圈，時針每 12 h 轉一圈，$\dfrac{\omega_m}{\omega_h}=12$。$a=r\omega^2$：比 $=\dfrac{0.10}{0.075}\times12^2=%s$。16 以為 $a\propto r\omega$；144 漏了長度比；108 把長度比倒轉。' % sf(rat16),
    r'The minute hand makes one revolution in 1 h and the hour hand in 12 h, so $\dfrac{\omega_m}{\omega_h}=12$. $a=r\omega^2$: ratio $=\dfrac{0.10}{0.075}\times12^2=%s$. 16 assumes $a\propto r\omega$; 144 ignores the length ratio; 108 inverts the length ratio.' % sf(rat16),
    fmt=lambda v: '%d' % round(v))

r17, n17 = 0.045, 7200
T17 = 60 / n17
a17 = 4 * pi ** 2 * r17 / T17 ** 2
v17 = 2 * pi * r17 / T17
NMC(2, 'acc', r'電腦硬碟的碟片以每分鐘 7200 轉的恆定轉速轉動。碟片上一點與轉軸相距 4.5 cm。該點的向心加速度約是多少？',
    r'The platter of a computer hard disk rotates at a constant 7200 revolutions per minute. A point on the platter is 4.5 cm from the axis. What is the approximate centripetal acceleration of this point?',
    a17, [r17 / T17 ** 2, 2 * pi / T17, v17], ' m s$^{-2}$',
    r'$T=\dfrac{60}{7200}=%s$ s，$\omega=\dfrac{2\pi}{T}$，$a=r\omega^2=\dfrac{4\pi^2r}{T^2}=%s$ m s$^{-2}$。%s 漏了 $4\pi^2$；%s 是角速度（rad s$^{-1}$）的數值；%s 是速率（m s$^{-1}$）的數值。' % (
        sci(T17), sci(a17), sf(r17 / T17 ** 2), sf(2 * pi / T17), sf(v17)),
    r'$T=\dfrac{60}{7200}=%s$ s, $\omega=\dfrac{2\pi}{T}$, $a=r\omega^2=\dfrac{4\pi^2r}{T^2}=%s$ m s$^{-2}$. %s misses $4\pi^2$; %s is the value of the angular velocity (in rad s$^{-1}$); %s is the value of the speed (in m s$^{-1}$).' % (
        sci(T17), sci(a17), sf(r17 / T17 ** 2), sf(2 * pi / T17), sf(v17)),
    fmt=lambda v: '$' + sci(v) + '$' if v >= 1000 else sf(v))


# ======================================================================
# 向心力的來源 source：MC 33
# ======================================================================
MC(1, 'source', r'圖中所示為一輛汽車在水平路面上以恆速率轉彎時的正視圖，彎道的圓心在汽車的左方。哪一個力提供汽車所需的向心力？',
   r'The figure shows the front view of a car turning a corner with constant speed on a horizontal road. The centre of the bend is on the left of the car. Which force provides the centripetal force needed by the car?',
   None, 'D',
   r'水平路面上，唯一指向圓心（水平向左）的力是路面對輪胎的側向摩擦力。重量和正向反作用力都是豎直的，互相平衡；空氣阻力與運動方向相反（沿切線），不指向圓心。',
   r'On a horizontal road, the only force pointing towards the centre (horizontally to the left) is the sideways friction from the road on the tyres. The weight and the normal reaction are vertical and balance each other; air resistance is opposite to the motion (along the tangent), not towards the centre.',
   figz=carfront('zh'), fige=carfront('en'),
   optz=['汽車的重量', '路面對汽車的正向反作用力', '空氣阻力', '路面對輪胎的摩擦力'],
   opte=['the weight of the car', 'the normal reaction from the road on the car', 'air resistance', 'the friction from the road on the tyres'])

MC(1, 'source', r'一個圓環平放並固定在光滑的水平桌面上。一個小球貼着圓環的內壁，在桌面上以恆速率沿圓環作圓周運動。哪一個力提供小球所需的向心力？',
   r'A circular hoop is laid flat and fixed on a smooth horizontal table. A small ball moves round the inside wall of the hoop on the table with constant speed. Which force provides the centripetal force needed by the ball?',
   None, 'B',
   r'圓環內壁向內推小球（正向反作用力，指向圓心），提供向心力。桌面光滑，沒有摩擦力；重量與桌面的正向反作用力都是豎直的，互相平衡。',
   r'The inside wall of the hoop pushes the ball inwards (a normal reaction towards the centre), providing the centripetal force. The table is smooth so there is no friction; the weight and the normal reaction from the table are vertical and balance each other.',
   optz=['桌面對小球的摩擦力', '圓環內壁對小球的正向反作用力', '小球的重量', '桌面對小球的正向反作用力'],
   opte=['the friction from the table on the ball', 'the normal reaction from the wall of the hoop on the ball', 'the weight of the ball', 'the normal reaction from the table on the ball'])

oz, oe = o3('12', '13', '23', '123')
MC(1, 'source', r'以下哪些有關向心力的陳述是正確的？\\ (1) 向心力是作用於物體的合力，使物體作圓周運動。\\ (2) 向心力的方向時刻指向圓心。\\ (3) 向心力必定只由一個力提供。',
   r'Which of the following statements about centripetal force are correct?\\ (1) The centripetal force is the net force acting on an object which makes it move in a circle.\\ (2) The centripetal force always points towards the centre.\\ (3) The centripetal force must be provided by a single force only.',
   None, 'A',
   r'(1)、(2) 正確。(3) 錯：向心力可以由幾個力的合力提供，例如在拱橋頂點由重量和正向反作用力的合力提供，或由某力的分量提供（例如錐擺中張力的水平分量）。',
   r'(1) and (2) are correct. (3) is wrong: the centripetal force can be the resultant of several forces, e.g. at the top of a hump bridge it is the resultant of the weight and the normal reaction, or a component of a force (e.g. the horizontal component of the tension in a conical pendulum).',
   optz=oz, opte=oe)

MC(1, 'source', r'在花式溜冰表演中，兩名溜冰員手拉手，在冰面上繞着他們之間的一點作勻速圓周運動。冰面的摩擦可略去不計。哪一個力提供其中一名溜冰員所需的向心力？',
   r'In a figure skating show, two skaters hold hands and move in uniform circular motion about a point between them on the ice. Friction from the ice is negligible. Which force provides the centripetal force needed by one of the skaters?',
   None, 'D',
   r'冰面光滑，水平方向只有同伴的手的拉力，它指向圓心，提供向心力。重量與冰面的正向反作用力都是豎直的，互相平衡。',
   r'The ice is smooth, so the only horizontal force is the pull from the partner’s hand, which points towards the centre and provides the centripetal force. The weight and the normal reaction from the ice are vertical and balance each other.',
   optz=['溜冰員的重量', '冰面對溜冰員的正向反作用力', '冰面對冰刀的摩擦力', '同伴的手對溜冰員的拉力'],
   opte=['the weight of the skater', 'the normal reaction from the ice on the skater', 'the friction from the ice on the blades', 'the pull from the partner’s hand on the skater'])

MC(1, 'source', r'一列火車以恆速率駛過一段水平（沒有傾斜）的彎軌。哪一個力提供火車所需的向心力？',
   r'A train travels with constant speed round a horizontal (unbanked) curved track. Which force provides the centripetal force needed by the train?',
   None, 'A',
   r'彎軌沒有傾斜，外路軌向內推車輪的輪緣，這個側向力指向圓心，提供向心力。內路軌不會向外推（那會指離圓心）；重量與路軌的豎直反作用力互相平衡。',
   r'The track is not banked. The outer rail pushes inwards on the wheel flanges; this sideways force points towards the centre and provides the centripetal force. The inner rail does not push outwards (that would point away from the centre); the weight and the vertical reaction from the rails balance each other.',
   optz=['外路軌對車輪輪緣的側向推力', '內路軌對車輪輪緣的側向推力', '火車的重量', '路軌對車輪的豎直反作用力'],
   opte=['the sideways push from the outer rail on the wheel flanges', 'the sideways push from the inner rail on the wheel flanges', 'the weight of the train', 'the vertical reaction from the rails on the wheels'])

MC(2, 'source', r'一個小球以輕繩懸掛於天花板，在水平面上作勻速圓周運動（錐擺），如圖所示。空氣阻力可略去不計。以下哪一項正確列出作用於小球的所有力？',
   r'A small ball hangs from the ceiling by a light string and moves in uniform circular motion in a horizontal plane (a conical pendulum), as shown. Air resistance is negligible. Which of the following correctly lists all the forces acting on the ball?',
   None, 'A',
   r'小球只受重量和繩的張力。兩者的合力（即張力的水平分量）指向圓心，就是向心力；向心力不是額外的力，不可在受力圖上另外畫出。「離心力」並不存在。',
   r'The ball is acted on by its weight and the tension in the string only. Their resultant (the horizontal component of the tension) points towards the centre and is the centripetal force. The centripetal force is not an extra force and must not be drawn separately on a free-body diagram. There is no "centrifugal force".',
   figz=cone('zh', 35), fige=cone('en', 35),
   optz=['重量和張力', '重量、張力和向心力', '重量、張力和離心力', '只有張力'],
   opte=['weight and tension', 'weight, tension and centripetal force', 'weight, tension and centrifugal force', 'tension only'])

MC(2, 'source', r'一個小球在一個固定的光滑半球形碗的內壁上，沿水平圓周以恆速率運動，如圖所示。C 為碗的球心。哪一個力提供小球所需的向心力？',
   r'A small ball moves with constant speed in a horizontal circle on the inner surface of a fixed smooth hemispherical bowl, as shown. C is the centre of the bowl. Which force provides the centripetal force needed by the ball?',
   None, 'D',
   r'碗面光滑，小球只受重量和碗的正向反作用力 $R$（沿半徑指向 C）。$R$ 的豎直分量與重量平衡，$R$ 的水平分量指向圓周的圓心，提供向心力。',
   r'The bowl is smooth, so the ball is acted on only by its weight and the normal reaction $R$ from the bowl (along the radius towards C). The vertical component of $R$ balances the weight, and the horizontal component of $R$ points towards the centre of the circle, providing the centripetal force.',
   figz=bowl('zh', 50), fige=bowl('en', 50),
   optz=['小球的重量', '正向反作用力的豎直分量', '碗面對小球的摩擦力', '正向反作用力的水平分量'],
   opte=['the weight of the ball', 'the vertical component of the normal reaction', 'the friction from the bowl on the ball', 'the horizontal component of the normal reaction'])

MC(2, 'source', r'一隻海鷗張開雙翼，翼身向內傾斜，在空中沿水平圓周以恆速率滑翔。空氣對雙翼的升力垂直於翼面。哪一個力提供海鷗所需的向心力？',
   r'A seagull glides with constant speed in a horizontal circle with its wings spread and tilted inwards. The lift from the air on the wings is perpendicular to the wings. Which force provides the centripetal force needed by the seagull?',
   None, 'D',
   r'翼面傾斜，升力也傾斜：升力的豎直分量與重量平衡，水平分量指向圓心，提供向心力。重量是豎直的；空氣阻力沿切線與運動方向相反。',
   r'The wings are tilted, so the lift is tilted too: its vertical component balances the weight and its horizontal component points towards the centre, providing the centripetal force. The weight is vertical; air resistance is along the tangent, opposite to the motion.',
   optz=['升力的豎直分量', '海鷗的重量', '空氣阻力', '升力的水平分量'],
   opte=['the vertical component of the lift', 'the weight of the seagull', 'air resistance', 'the horizontal component of the lift'])

MC(3, 'source', r'一條粗糙的傾斜彎道是為某速率 $v_0$ 而設計的（以 $v_0$ 行駛時不需要摩擦力）。一輛汽車以高於 $v_0$ 的恆速率在這彎道上沿水平圓周轉彎而沒有打滑。以下哪一項最能描述提供汽車所需向心力的力？',
   r'A rough banked bend is designed for a speed $v_0$ (no friction is needed at $v_0$). A car travels round this bend in a horizontal circle at a constant speed higher than $v_0$ without skidding. Which of the following best describes the force(s) providing the centripetal force needed by the car?',
   None, 'B',
   r'速率高於 $v_0$ 時，所需向心力 $\frac{mv^2}{r}$ 大於正向反作用力所能提供的，汽車有向外（沿斜面向上）滑的趨勢，所以摩擦力沿斜面\textbf{向下}。正向反作用力的水平分量與摩擦力的水平分量（兩者都指向圓心）一同提供向心力。C 是速率低於 $v_0$ 的情況。',
   r'Above $v_0$, the centripetal force needed $\frac{mv^2}{r}$ is greater than the normal reaction alone can provide, so the car tends to slide outwards (up the slope) and friction acts \textbf{down} the slope. The horizontal components of the normal reaction and of the friction (both towards the centre) together provide the centripetal force. C is the case for a speed below $v_0$.',
   optz=['只有正向反作用力的水平分量', '正向反作用力的水平分量，加上沿斜面向下的摩擦力的水平分量', '正向反作用力的水平分量，減去沿斜面向上的摩擦力的水平分量', '只有摩擦力'],
   opte=['the horizontal component of the normal reaction only', 'the horizontal component of the normal reaction plus the horizontal component of the friction acting down the slope', 'the horizontal component of the normal reaction minus the horizontal component of the friction acting up the slope', 'friction only'])

_ar10 = {'P': 'back', 'Q': 'out', 'R': 'fwd', 'S': 'in'}
MC(2, 'source', r'圖中所示為一個水平轉盤沿逆時針方向以恆角速度轉動的俯視圖，O 為轉軸。一枚硬幣在 X 隨轉盤轉動而沒有滑動。哪一個箭咀顯示轉盤對硬幣的摩擦力的方向？',
   r'The figure shows the top view of a horizontal turntable rotating anticlockwise with constant angular velocity about O. A coin at X rotates with the turntable without slipping. Which arrow shows the direction of the friction from the turntable on the coin?',
   ['P', 'Q', 'R', 'S'], 'D',
   r'硬幣作勻速圓周運動，水平方向只有摩擦力，所以摩擦力就是向心力，指向 O（S）。很多學生以為摩擦力與運動方向相反而選 P；Q 是「離心」的錯誤概念；R 是速度方向。',
   r'The coin is in uniform circular motion and the only horizontal force on it is friction, so the friction is the centripetal force and points towards O (S). Many students think friction opposes the motion and choose P; Q comes from the wrong "centrifugal" idea; R is the direction of the velocity.',
   figz=topview('zh', 30, True, _ar10, objlab='X'), fige=topview('en', 30, True, _ar10, objlab='X'))

m11, r11, n11 = 0.012, 0.090, 45
w11 = n11 * 2 * pi / 60
f11 = m11 * r11 * w11 ** 2
NMC(2, 'source', r'一個質量為 12 g 的膠擦放在黑膠唱盤上，與轉軸相距 9.0 cm。唱盤以每分鐘 45 轉的轉速轉動，膠擦隨唱盤轉動而沒有滑動。唱盤對膠擦的摩擦力是多少？',
    r'An eraser of mass 12 g is placed on a vinyl turntable, 9.0 cm from the axis. The turntable rotates at 45 revolutions per minute and the eraser rotates with it without slipping. What is the friction from the turntable on the eraser?',
    f11, [m11 * r11 * n11 ** 2, m11 * r11 * 0.75 ** 2, m11 * G], ' N',
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ rad s$^{-1}$；摩擦力提供向心力：$f=mr\omega^2=0.012\times0.090\times%s^2=%s$ N。$%s$ N 沒有換算 rpm；$%s$ N 以每秒 0.75 轉當作 $\omega$；$%s$ N 是膠擦的重量。' % (
        sf(w11), sf(w11), sf(f11), sf(m11 * r11 * n11 ** 2), sci(m11 * r11 * 0.5625), sf(m11 * G)),
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ rad s$^{-1}$; friction provides the centripetal force: $f=mr\omega^2=0.012\times0.090\times%s^2=%s$ N. $%s$ N does not convert rpm; $%s$ N uses 0.75 rev s$^{-1}$ as $\omega$; $%s$ N is the weight of the eraser.' % (
        sf(w11), sf(w11), sf(f11), sf(m11 * r11 * n11 ** 2), sci(m11 * r11 * 0.5625), sf(m11 * G)),
    fmt=lambda v: '$' + sci(v) + '$' if v < 0.001 else sf(v))

M12, m12, r12 = 0.30, 0.10, 0.50
v12 = math.sqrt(M12 * G * r12 / m12)
NMC(2, 'source', r'在一個向心力實驗中，一個質量為 0.10 kg 的橡膠塞繫於一條輕繩，繩穿過一支豎直的玻璃管，下端掛着 0.30 kg 的砝碼，如圖所示。橡膠塞在水平面上作半徑 0.50 m 的勻速圓周運動，砝碼保持靜止。假設繩是水平的，而繩與玻璃管之間沒有摩擦。橡膠塞的速率是多少？',
    r'In a centripetal force experiment, a rubber stopper of mass 0.10 kg is tied to a light string which passes through a vertical glass tube and carries hanging masses of 0.30 kg at its lower end, as shown. The stopper moves in uniform circular motion of radius 0.50 m in a horizontal plane and the hanging masses stay at rest. Assume that the string is horizontal and there is no friction between the string and the tube. What is the speed of the stopper?',
    v12, [math.sqrt(m12 * G * r12 / m12), M12 * G * r12 / m12, math.sqrt(M12 * G / (m12 * r12))], ' m s$^{-1}$',
    r'砝碼靜止，繩的張力 $T=Mg=0.30\times9.81=%s$ N，張力提供橡膠塞的向心力：$T=\dfrac{mv^2}{r}$，$v=\sqrt{\dfrac{%s\times0.50}{0.10}}=%s$ m s$^{-1}$。$%s$ 誤用橡膠塞的重量作張力；$%s$ 漏了開方；$%s$ 其實是 $\omega$（rad s$^{-1}$）的數值。' % (
        sf(M12 * G), sf(M12 * G), sf(v12), sf(math.sqrt(G * r12)), sf(M12 * G * r12 / m12), sf(math.sqrt(M12 * G / (m12 * r12)))),
    r'The hanging masses are at rest, so the tension $T=Mg=0.30\times9.81=%s$ N, and the tension provides the centripetal force on the stopper: $T=\dfrac{mv^2}{r}$, $v=\sqrt{\dfrac{%s\times0.50}{0.10}}=%s$ m s$^{-1}$. $%s$ wrongly uses the weight of the stopper as the tension; $%s$ forgets the square root; $%s$ is actually the value of $\omega$ (in rad s$^{-1}$).' % (
        sf(M12 * G), sf(M12 * G), sf(v12), sf(math.sqrt(G * r12)), sf(M12 * G * r12 / m12), sf(math.sqrt(M12 * G / (m12 * r12)))),
    figz=tube('zh'), fige=tube('en'))

th13 = 35
NMC(2, 'source', r'一個錐擺的擺錘在水平面上作勻速圓周運動，繩與豎直線成 $35^\circ$。擺錘的向心加速度是多少？（$g=9.81$ m s$^{-2}$）',
    r'The bob of a conical pendulum moves in uniform circular motion in a horizontal plane, with the string at $35^\circ$ to the vertical. What is the centripetal acceleration of the bob? ($g=9.81$ m s$^{-2}$)',
    G * math.tan(rad(th13)), [G * math.sin(rad(th13)), G * math.cos(rad(th13)), G / math.tan(rad(th13))], ' m s$^{-2}$',
    r'豎直：$T\cos35^\circ=mg$；水平：$T\sin35^\circ=ma$。相除得 $a=g\tan35^\circ=%s$ m s$^{-2}$。$%s$ 用了 $\sin$；$%s$ 用了 $\cos$；$%s$ 把 $\tan$ 倒轉。' % (
        sf(G * math.tan(rad(th13))), sf(G * math.sin(rad(th13))), sf(G * math.cos(rad(th13))), sf(G / math.tan(rad(th13)))),
    r'Vertically: $T\cos35^\circ=mg$; horizontally: $T\sin35^\circ=ma$. Dividing gives $a=g\tan35^\circ=%s$ m s$^{-2}$. $%s$ uses $\sin$; $%s$ uses $\cos$; $%s$ inverts $\tan$.' % (
        sf(G * math.tan(rad(th13))), sf(G * math.sin(rad(th13))), sf(G * math.cos(rad(th13))), sf(G / math.tan(rad(th13)))))

L14, th14 = 1.2, 25
c14 = math.cos(rad(th14))
T14 = 2 * pi * math.sqrt(L14 * c14 / G)
NMC(3, 'source', r'一個錐擺的繩長 1.2 m，擺錘在水平面上作勻速圓周運動，繩與豎直線成 $25^\circ$。擺錘轉一圈需時多少？',
    r'A conical pendulum has a string of length 1.2 m. The bob moves in uniform circular motion in a horizontal plane with the string at $25^\circ$ to the vertical. How long does the bob take to make one revolution?',
    T14, [2 * pi * math.sqrt(L14 / G), 2 * pi * math.sqrt(L14 * math.sin(rad(th14)) / G), math.sqrt(G / (L14 * c14))], ' s',
    r'$r=L\sin\theta$，$a=g\tan\theta=r\omega^2$，所以 $\omega^2=\dfrac{g}{L\cos\theta}$，$T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{1.2\cos25^\circ}{9.81}}=%s$ s。$%s$ s 漏了 $\cos\theta$；$%s$ s 誤用 $\sin\theta$；$%s$ 是 $\omega$ 的數值。' % (
        sf(T14), sf(2 * pi * math.sqrt(L14 / G)), sf(2 * pi * math.sqrt(L14 * math.sin(rad(th14)) / G)), sf(math.sqrt(G / (L14 * c14)))),
    r'$r=L\sin\theta$ and $a=g\tan\theta=r\omega^2$, so $\omega^2=\dfrac{g}{L\cos\theta}$ and $T=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{1.2\cos25^\circ}{9.81}}=%s$ s. $%s$ s misses $\cos\theta$; $%s$ s wrongly uses $\sin\theta$; $%s$ is the value of $\omega$.' % (
        sf(T14), sf(2 * pi * math.sqrt(L14 / G)), sf(2 * pi * math.sqrt(L14 * math.sin(rad(th14)) / G)), sf(math.sqrt(G / (L14 * c14)))))

r15, th15 = 400, 5
v15 = math.sqrt(r15 * G * math.tan(rad(th15)))
NMC(2, 'source', r'一段鐵路彎軌的半徑為 400 m，路軌傾斜 $5.0^\circ$。火車以某速率行駛時，路軌不需對輪緣施加側向力，只靠路軌的正向反作用力便能提供向心力。這速率是多少？',
    r'A curved railway track has a radius of 400 m and is banked at $5.0^\circ$. At a certain speed, the rails need not exert any sideways force on the wheel flanges; the normal reaction from the track alone provides the centripetal force. What is this speed?',
    v15, [math.sqrt(r15 * G * math.cos(rad(th15))), r15 * G * math.tan(rad(th15)), math.sqrt(r15 * G / math.tan(rad(th15)))], ' m s$^{-1}$',
    r'$R\cos\theta=mg$，$R\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $v=\sqrt{rg\tan\theta}=\sqrt{400\times9.81\times\tan5.0^\circ}=%s$ m s$^{-1}$。$%s$ 誤用 $\cos\theta$；$%s$ 漏了開方；$%s$ 把 $\tan\theta$ 放錯位置。' % (
        sf(v15), sf(math.sqrt(r15 * G * math.cos(rad(th15)))), sf(r15 * G * math.tan(rad(th15))), sf(math.sqrt(r15 * G / math.tan(rad(th15))))),
    r'$R\cos\theta=mg$, $R\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $v=\sqrt{rg\tan\theta}=\sqrt{400\times9.81\times\tan5.0^\circ}=%s$ m s$^{-1}$. $%s$ wrongly uses $\cos\theta$; $%s$ forgets the square root; $%s$ puts $\tan\theta$ in the wrong place.' % (
        sf(v15), sf(math.sqrt(r15 * G * math.cos(rad(th15)))), sf(r15 * G * math.tan(rad(th15))), sf(math.sqrt(r15 * G / math.tan(rad(th15))))))

oz, oe = o3('1', '12', '13', '123')
MC(2, 'source', r'一輛汽車以恆速率駛過路面一個凹位的最低點，路面在該處可視為豎直平面上的一段圓弧。以下哪些有關汽車在最低點時的陳述是正確的？\\ (1) 路面對汽車的正向反作用力大於汽車的重量。\\ (2) 作用於汽車的合力向上。\\ (3) 汽車所需的向心力就是路面對汽車的正向反作用力。',
   r'A car travels with constant speed through the lowest point of a dip in a road. The road there can be regarded as an arc of a circle in a vertical plane. Which of the following statements about the car at the lowest point are correct?\\ (1) The normal reaction from the road on the car is greater than the weight of the car.\\ (2) The net force on the car is upwards.\\ (3) The centripetal force needed by the car is the normal reaction from the road on the car.',
   None, 'B',
   r'最低點的圓心在上方，合力須向上（指向圓心）：$R-mg=\dfrac{mv^2}{r}$，所以 $R>mg$。(1)、(2) 正確。(3) 錯：向心力是 $R$ 與 $mg$ 的合力 $R-mg$，不是 $R$ 本身。',
   r'At the lowest point the centre is above, so the net force must be upwards (towards the centre): $R-mg=\dfrac{mv^2}{r}$, hence $R>mg$. (1) and (2) are correct. (3) is wrong: the centripetal force is the resultant $R-mg$ of $R$ and $mg$, not $R$ itself.',
   optz=oz, opte=oe)

MC(1, 'source', r'一輛汽車在水平路面上以恆速率向左轉彎。一名乘客坐在右邊座位上，身體貼着右邊的車門。假設座位光滑。哪一個力提供乘客所需的向心力？',
   r'A car turns left with constant speed on a horizontal road. A passenger sitting on the right-hand seat is pressed against the right-hand door. Assume the seat is smooth. Which force provides the centripetal force needed by the passenger?',
   None, 'A',
   r'汽車向左轉，圓心在左方。乘客的身體本來傾向沿直線前進，車門向左（向內）推乘客，這正向反作用力提供向心力。並沒有把乘客推向車門的「離心力」；座位光滑，沒有摩擦力；重量是豎直的。',
   r'The car turns left, so the centre is on the left. The passenger’s body tends to keep moving in a straight line, and the door pushes the passenger to the left (inwards); this normal reaction provides the centripetal force. There is no "centrifugal force" pushing the passenger towards the door; the seat is smooth so there is no friction; the weight is vertical.',
   optz=['車門對乘客的正向反作用力', '座位對乘客的摩擦力', '把乘客推向車門的離心力', '乘客的重量'],
   opte=['the normal reaction from the door on the passenger', 'the friction from the seat on the passenger', 'the centrifugal force pushing the passenger towards the door', 'the weight of the passenger'])

MC(3, 'source', r'圖中所示為一張光滑水平桌面的俯視圖。兩個質量同為 $m$ 的小方塊 A 和 B 以兩條輕繩串連在固定釘 O 上，與 O 的距離分別為 $r$ 和 $2r$。兩方塊繞 O 以相同的恆角速度轉動，兩條繩保持在同一直線上。$\dfrac{\text{繩 OA 的張力}}{\text{繩 AB 的張力}}$ 是多少？',
   r'The figure shows the top view of a smooth horizontal table. Two small blocks A and B, each of mass $m$, are connected in series by two light strings to a fixed peg O, at distances $r$ and $2r$ from O respectively. Both blocks rotate about O with the same constant angular velocity, and the two strings stay in a straight line. What is $\dfrac{\text{tension in string OA}}{\text{tension in string AB}}$?',
   [r'$\dfrac{1}{2}$', '1', r'$\dfrac{3}{2}$', '2'], 'C',
   r'B：只有繩 AB 拉向內，$T_{AB}=m(2r)\omega^2$。A：繩 OA 向內拉，繩 AB 向外拉，$T_{OA}-T_{AB}=mr\omega^2$，所以 $T_{OA}=3mr\omega^2$。比為 $\frac{3}{2}$。以為兩條繩的張力相等會選 1；忘記繩 AB 向外拉 A 會得 $\frac{1}{2}$；2 只是半徑之比。',
   r'For B: only string AB pulls inwards, $T_{AB}=m(2r)\omega^2$. For A: string OA pulls inwards and string AB pulls outwards, $T_{OA}-T_{AB}=mr\omega^2$, so $T_{OA}=3mr\omega^2$. The ratio is $\frac{3}{2}$. Thinking the two tensions are equal gives 1; forgetting that string AB pulls A outwards gives $\frac{1}{2}$; 2 is just the ratio of the radii.',
   figz=rod2('zh', '$r$', '$2r$'), fige=rod2('en', '$r$', '$2r$'))

m19, r19, n19 = 0.25, 0.40, 2.5
w19 = n19 * 2 * pi
T19 = m19 * r19 * w19 ** 2
NMC(2, 'source', r'一個質量為 0.25 kg 的小球以輕繩繫於光滑水平桌面上的固定點，在桌面上每秒轉 2.5 圈，作半徑 0.40 m 的勻速圓周運動。繩的張力是多少？',
    r'A small ball of mass 0.25 kg is tied by a light string to a fixed point on a smooth horizontal table. It moves on the table in uniform circular motion of radius 0.40 m, making 2.5 revolutions per second. What is the tension in the string?',
    T19, [m19 * r19 * n19 ** 2, m19 * r19 * w19, T19 + m19 * G], ' N',
    r'$\omega=2.5\times2\pi=%s$ rad s$^{-1}$；張力提供向心力：$T=mr\omega^2=0.25\times0.40\times%s^2=%s$ N。$%s$ N 以 2.5 當作 $\omega$；$%s$ N 漏了平方；$%s$ N 誤把重量加入（重量由桌面的正向反作用力平衡）。' % (
        sf(w19), sf(w19), sf(T19), sf(m19 * r19 * n19 ** 2), sf(m19 * r19 * w19), sf(T19 + m19 * G)),
    r'$\omega=2.5\times2\pi=%s$ rad s$^{-1}$; the tension provides the centripetal force: $T=mr\omega^2=0.25\times0.40\times%s^2=%s$ N. $%s$ N uses 2.5 as $\omega$; $%s$ N misses the square; $%s$ N wrongly adds the weight (which is balanced by the normal reaction from the table).' % (
        sf(w19), sf(w19), sf(T19), sf(m19 * r19 * n19 ** 2), sf(m19 * r19 * w19), sf(T19 + m19 * G)))

MC(3, 'source', r'一條粗糙的傾斜彎道是為某速率 $v_0$ 而設計的（以 $v_0$ 行駛時不需要摩擦力）。一輛汽車以\textbf{低於} $v_0$ 的恆速率在這彎道上沿水平圓周轉彎而沒有打滑。路面對汽車的摩擦力沿哪一個方向？',
   r'A rough banked bend is designed for a speed $v_0$ (no friction is needed at $v_0$). A car travels round this bend in a horizontal circle at a constant speed \textbf{lower} than $v_0$ without skidding. In which direction does the friction from the road on the car act?',
   None, 'A',
   r'速率低於 $v_0$ 時所需向心力較小，正向反作用力的水平分量「太大」，汽車有沿斜面向下（向內）滑的趨勢，摩擦力因此沿斜面向上，其水平分量指離圓心，抵銷部分多出的向內力。',
   r'Below $v_0$ the centripetal force needed is smaller, so the horizontal component of the normal reaction is "too large" and the car tends to slide down the slope (inwards). Friction therefore acts up the slope; its horizontal component points away from the centre and cancels part of the extra inward force.',
   optz=['沿斜面向上', '沿斜面向下', '沒有摩擦力', '水平指向圓心'],
   opte=['up the slope', 'down the slope', 'there is no friction', 'horizontally towards the centre'])

oz, oe = o3('1', '12', '13', '123')
MC(2, 'source', r'一個單擺的擺錘在豎直平面上來回擺動。當擺錘經過最低點時，以下哪些陳述是正確的？\\ (1) 繩的張力大於擺錘的重量。\\ (2) 作用於擺錘的合力為零。\\ (3) 張力與重量之差提供擺錘所需的向心力。',
   r'The bob of a simple pendulum swings to and fro in a vertical plane. When the bob passes through its lowest point, which of the following statements are correct?\\ (1) The tension in the string is greater than the weight of the bob.\\ (2) The net force on the bob is zero.\\ (3) The difference between the tension and the weight provides the centripetal force needed by the bob.',
   None, 'C',
   r'最低點時擺錘正沿圓弧運動，需要向上（指向懸點）的向心力：$T-mg=\dfrac{mv^2}{L}$，所以 $T>mg$，合力不是零。(1)、(3) 正確。',
   r'At the lowest point the bob is moving along a circular arc and needs an upward centripetal force (towards the point of suspension): $T-mg=\dfrac{mv^2}{L}$, so $T>mg$ and the net force is not zero. (1) and (3) are correct.',
   optz=oz, opte=oe)

MC(1, 'source', r'一名滑板手以某速率經過 U 形滑道的最低點，滑道在該處可視為豎直平面上的一段圓弧，如圖所示。哪一個箭咀顯示滑板手在最低點時所受合力的方向？（空氣阻力和摩擦可略去不計。）',
   r'A skateboarder passes through the lowest point of a U-shaped ramp at a certain speed. The ramp there can be regarded as an arc of a circle in a vertical plane, as shown. Which arrow shows the direction of the net force on the skateboarder at the lowest point? (Air resistance and friction are negligible.)',
   ['P', 'Q', 'R', 'S'], 'A',
   r'在最低點，滑板手只受重量（向下）和滑道的正向反作用力（向上），而 $R>mg$，合力向上指向圓心（P），提供向心力。R 是速度方向；Q 是重量的方向。',
   r'At the lowest point the skateboarder is acted on only by the weight (down) and the normal reaction from the ramp (up), with $R>mg$, so the net force is upwards towards the centre (P), providing the centripetal force. R is the direction of the velocity; Q is the direction of the weight.',
   figz=halfpipe('zh'), fige=halfpipe('en'))

MC(1, 'source', r'一名速度滑冰運動員在水平冰面上以恆速率沿彎道滑行。哪一個力提供他所需的向心力？',
   r'A speed skater skates with constant speed round a bend on horizontal ice. Which force provides the centripetal force needed by him?',
   None, 'A',
   r'冰刀斜切入冰面，冰面對冰刀有側向的摩擦力（指向圓心），提供向心力。正向反作用力和重量都是豎直的；空氣阻力沿切線與運動方向相反。冰面雖滑，但仍可提供側向摩擦力。',
   r'The blades cut into the ice at an angle, and the ice exerts a sideways friction on the blades (towards the centre), which provides the centripetal force. The normal reaction and the weight are vertical; air resistance is along the tangent opposite to the motion. Although ice is slippery, it can still provide sideways friction.',
   optz=['冰面對冰刀的側向摩擦力', '冰面對運動員的正向反作用力', '運動員的重量', '空氣阻力'],
   opte=['the sideways friction from the ice on the blades', 'the normal reaction from the ice on the skater', 'the weight of the skater', 'air resistance'])

m24, th24 = 0.20, 40
T24 = m24 * G / math.cos(rad(th24))
NMC(2, 'source', r'一個質量為 0.20 kg 的擺錘作錐擺運動，繩與豎直線成 $40^\circ$。繩的張力是多少？',
    r'A bob of mass 0.20 kg moves as a conical pendulum, with the string at $40^\circ$ to the vertical. What is the tension in the string?',
    T24, [m24 * G * math.cos(rad(th24)), m24 * G / math.sin(rad(th24)), m24 * G * math.tan(rad(th24))], ' N',
    r'豎直方向沒有加速度：$T\cos40^\circ=mg$，$T=\dfrac{0.20\times9.81}{\cos40^\circ}=%s$ N。$%s$ N 誤寫 $T=mg\cos\theta$；$%s$ N 誤用 $\sin\theta$；$%s$ N 是張力的水平分量（向心力）。' % (
        sf(T24), sf(m24 * G * math.cos(rad(th24))), sf(m24 * G / math.sin(rad(th24))), sf(m24 * G * math.tan(rad(th24)))),
    r'No vertical acceleration: $T\cos40^\circ=mg$, $T=\dfrac{0.20\times9.81}{\cos40^\circ}=%s$ N. $%s$ N wrongly writes $T=mg\cos\theta$; $%s$ N wrongly uses $\sin\theta$; $%s$ N is the horizontal component of the tension (the centripetal force).' % (
        sf(T24), sf(m24 * G * math.cos(rad(th24))), sf(m24 * G / math.sin(rad(th24))), sf(m24 * G * math.tan(rad(th24)))))

oz, oe = o3('1', '12', '13', '123')
MC(3, 'source', r'一個錐擺的擺錘在水平面上作勻速圓周運動。若擺錘的速率增加（繩長不變），繩與豎直線所成的角度會增大。以下哪些陳述是正確的？\\ (1) 繩的張力增大。\\ (2) 張力的豎直分量保持不變。\\ (3) 擺錘的圓周半徑增大。',
   r'The bob of a conical pendulum moves in uniform circular motion in a horizontal plane. If the speed of the bob increases (with the string length unchanged), the angle between the string and the vertical increases. Which of the following statements are correct?\\ (1) The tension in the string increases.\\ (2) The vertical component of the tension remains unchanged.\\ (3) The radius of the circle of the bob increases.',
   None, 'D',
   r'(2) 豎直分量 $T\cos\theta$ 必須等於 $mg$，所以不變。(1) $\theta$ 增大，$\cos\theta$ 減小，$T=\dfrac{mg}{\cos\theta}$ 增大。(3) $r=L\sin\theta$ 隨 $\theta$ 增大。三項都正確。',
   r'(2) The vertical component $T\cos\theta$ must equal $mg$, so it is unchanged. (1) As $\theta$ increases, $\cos\theta$ decreases, so $T=\dfrac{mg}{\cos\theta}$ increases. (3) $r=L\sin\theta$ increases with $\theta$. All three are correct.',
   optz=oz, opte=oe)

MC(1, 'source', r'一件物件放在水平轉盤上，隨轉盤轉動而沒有滑動。若轉盤的角速度加倍，而物件仍沒有滑動，轉盤對物件的摩擦力變為原來的多少倍？',
   r'An object on a horizontal turntable rotates with the turntable without slipping. If the angular velocity of the turntable is doubled and the object still does not slip, how many times the original value does the friction from the turntable on the object become?',
   ['1', '2', '4', '8'], 'C',
   r'摩擦力提供向心力：$f=mr\omega^2$，$r$ 不變，$\omega$ 加倍，$f$ 變為 $2^2=4$ 倍。以為 $f\propto\omega$ 會選 2；以為摩擦力只與重量有關會選 1。',
   r'Friction provides the centripetal force: $f=mr\omega^2$. With $r$ unchanged and $\omega$ doubled, $f$ becomes $2^2=4$ times. Thinking $f\propto\omega$ gives 2; thinking friction depends only on the weight gives 1.')

F27, m27, r27 = 12, 0.80, 1.5
v27 = math.sqrt(F27 * r27 / m27)
NMC(2, 'source', r'圖中所示為光滑冰面上一個冰球的俯視圖。冰球以一個彈簧秤繫於固定點 O，在冰面上作半徑 1.5 m 的勻速圓周運動。冰球的質量為 0.80 kg，彈簧秤的讀數為 12 N。冰球的速率是多少？（彈簧秤和繩的質量可略去不計。）',
    r'The figure shows the top view of a puck on smooth ice. The puck is attached through a spring balance to a fixed point O and moves on the ice in uniform circular motion of radius 1.5 m. The mass of the puck is 0.80 kg and the reading of the spring balance is 12 N. What is the speed of the puck? (The masses of the spring balance and the string are negligible.)',
    v27, [math.sqrt(F27 / (m27 * r27)), F27 * r27 / m27, math.sqrt(F27 * r27 / (m27 * G))], ' m s$^{-1}$',
    r'彈簧秤的拉力提供向心力：$12=\dfrac{0.80v^2}{1.5}$，$v=\sqrt{\dfrac{12\times1.5}{0.80}}=%s$ m s$^{-1}$。$%s$ 是 $\omega$ 的數值；$%s$ 漏了開方；$%s$ 誤把質量乘以 $g$。' % (
        sf(v27), sf(math.sqrt(F27 / (m27 * r27))), sf(F27 * r27 / m27), sf(math.sqrt(F27 * r27 / (m27 * G)))),
    r'The pull of the spring balance provides the centripetal force: $12=\dfrac{0.80v^2}{1.5}$, $v=\sqrt{\dfrac{12\times1.5}{0.80}}=%s$ m s$^{-1}$. $%s$ is the value of $\omega$; $%s$ forgets the square root; $%s$ wrongly multiplies the mass by $g$.' % (
        sf(v27), sf(math.sqrt(F27 / (m27 * r27))), sf(F27 * r27 / m27), sf(math.sqrt(F27 * r27 / (m27 * G)))),
    figz=puck('zh', '冰球'), fige=puck('en', 'puck'))

Rb28, th28 = 0.25, 60
r28 = Rb28 * math.sin(rad(th28))
v28 = math.sqrt(r28 * G * math.tan(rad(th28)))
NMC(3, 'source', r'一個小球在一個光滑半球形碗的內壁上作水平勻速圓周運動，碗的半徑為 0.25 m，C 為碗的球心。連接 C 與小球的半徑與豎直線成 $60^\circ$，如圖所示。小球的速率是多少？',
    r'A small ball moves in uniform circular motion in a horizontal circle on the inner surface of a smooth hemispherical bowl of radius 0.25 m. C is the centre of the bowl. The radius joining C and the ball makes $60^\circ$ with the vertical, as shown. What is the speed of the ball?',
    v28, [math.sqrt(Rb28 * G * math.tan(rad(th28))), math.sqrt(r28 * G * math.sin(rad(th28))), math.sqrt(r28 * G * math.tan(rad(30)))], ' m s$^{-1}$',
    r'圓周半徑 $r=0.25\sin60^\circ=%s$ m。$R\cos60^\circ=mg$，$R\sin60^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $v=\sqrt{rg\tan60^\circ}=%s$ m s$^{-1}$。$%s$ 誤以碗的半徑 0.25 m 作圓周半徑；$%s$ 誤用 $\sin60^\circ$；$%s$ 誤用 $\tan30^\circ$（角度量錯）。' % (
        sf(r28), sf(v28), sf(math.sqrt(Rb28 * G * math.tan(rad(th28)))), sf(math.sqrt(r28 * G * math.sin(rad(th28)))), sf(math.sqrt(r28 * G * math.tan(rad(30))))),
    r'Radius of the circle $r=0.25\sin60^\circ=%s$ m. $R\cos60^\circ=mg$, $R\sin60^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $v=\sqrt{rg\tan60^\circ}=%s$ m s$^{-1}$. $%s$ wrongly takes the bowl radius 0.25 m as the radius of the circle; $%s$ wrongly uses $\sin60^\circ$; $%s$ wrongly uses $\tan30^\circ$ (wrong angle).' % (
        sf(r28), sf(v28), sf(math.sqrt(Rb28 * G * math.tan(rad(th28)))), sf(math.sqrt(r28 * G * math.sin(rad(th28)))), sf(math.sqrt(r28 * G * math.tan(rad(30))))),
    figz=bowl('zh', 60, thlab='$60^\\circ$', Rlab='0.25 m'), fige=bowl('en', 60, thlab='$60^\\circ$', Rlab='0.25 m'))

oz, oe = o3('13', '12', '23', '123')
MC(2, 'source', r'在以下哪些情況中，向心力\textbf{完全}由摩擦力提供？\\ (1) 貨車在水平路面上轉彎時，放在車斗地板上而沒有滑動的一個箱\\ (2) 以設計速率駛過光滑傾斜彎道的汽車\\ (3) 隨水平轉盤轉動而沒有滑動的一枚硬幣',
   r'In which of the following situations is the centripetal force provided \textbf{entirely} by friction?\\ (1) a box resting without sliding on the floor of the cargo area of a lorry turning on a horizontal road\\ (2) a car travelling round a smooth banked bend at its design speed\\ (3) a coin rotating with a horizontal turntable without slipping',
   None, 'A',
   r'(1)、(3) 中物件放在水平面上，水平方向只有摩擦力，所以摩擦力就是向心力。(2) 彎道光滑，沒有摩擦力，向心力由正向反作用力的水平分量提供。',
   r'In (1) and (3) the objects rest on horizontal surfaces and the only horizontal force is friction, so friction is the centripetal force. In (2) the bend is smooth, so there is no friction; the centripetal force is the horizontal component of the normal reaction.',
   optz=oz, opte=oe)

v30, r30 = 80, 1200
t30 = v30 ** 2 / (r30 * G)
NMC(2, 'source', r'一架飛機以恆速率 80 m s$^{-1}$ 沿半徑 1200 m 的水平圓周轉彎。升力垂直於機翼。若只有升力和重量作用於飛機，機翼與水平所成的傾角是多少？',
    r'An aircraft turns in a horizontal circle of radius 1200 m at a constant speed of 80 m s$^{-1}$. The lift is perpendicular to the wings. If only the lift and the weight act on the aircraft, what is the angle of the wings to the horizontal?',
    math.degrees(math.atan(t30)), [math.degrees(math.asin(t30)), math.degrees(math.acos(t30)), 90 - math.degrees(math.atan(t30))], '$^\\circ$',
    r'$L\cos\theta=mg$，$L\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $\tan\theta=\dfrac{v^2}{rg}=\dfrac{80^2}{1200\times9.81}=%s$，$\theta=%s^\circ$。$%s^\circ$ 誤用 $\sin$；$%s^\circ$ 誤用 $\cos$；$%s^\circ$ 是升力與水平的夾角。' % (
        sf(t30), sf(math.degrees(math.atan(t30))), sf(math.degrees(math.asin(t30))), sf(math.degrees(math.acos(t30))), sf(90 - math.degrees(math.atan(t30)))),
    r'$L\cos\theta=mg$, $L\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $\tan\theta=\dfrac{v^2}{rg}=\dfrac{80^2}{1200\times9.81}=%s$, $\theta=%s^\circ$. $%s^\circ$ wrongly uses $\sin$; $%s^\circ$ wrongly uses $\cos$; $%s^\circ$ is the angle between the lift and the horizontal.' % (
        sf(t30), sf(math.degrees(math.atan(t30))), sf(math.degrees(math.asin(t30))), sf(math.degrees(math.acos(t30))), sf(90 - math.degrees(math.atan(t30)))))

m31, r31, w31, f31 = 0.20, 0.25, 4.0, 0.30
T31 = m31 * r31 * w31 ** 2 - f31
NMC(3, 'source', r'一個質量為 0.20 kg 的方塊放在粗糙的水平轉盤上，與轉軸相距 0.25 m，並以一條水平輕繩繫於轉軸，如圖所示。轉盤對方塊最多只能提供 0.30 N 的摩擦力。當轉盤以 4.0 rad s$^{-1}$ 轉動而方塊沒有滑動時，繩的張力最少是多少？',
    r'A block of mass 0.20 kg rests on a rough horizontal turntable, 0.25 m from the axis, and is tied to the axis by a horizontal light string, as shown. The turntable can provide a friction of at most 0.30 N on the block. When the turntable rotates at 4.0 rad s$^{-1}$ and the block does not slip, what is the minimum tension in the string?',
    T31, [m31 * r31 * w31 ** 2, m31 * r31 * w31 ** 2 + f31, f31], ' N',
    r'所需向心力 $=mr\omega^2=0.20\times0.25\times4.0^2=%s$ N。摩擦力（指向轉軸）最多提供 0.30 N，其餘由張力提供：$T=%s-0.30=%s$ N。$%s$ N 忽略了摩擦力；$%s$ N 把摩擦力當作向外；0.30 N 只是最大摩擦力。' % (
        sf(m31 * r31 * w31 ** 2, 2), sf(m31 * r31 * w31 ** 2, 2), sf(T31, 2), sf(m31 * r31 * w31 ** 2, 2), sf(m31 * r31 * w31 ** 2 + f31, 2)),
    r'Centripetal force needed $=mr\omega^2=0.20\times0.25\times4.0^2=%s$ N. Friction (towards the axis) provides at most 0.30 N and the rest comes from the tension: $T=%s-0.30=%s$ N. $%s$ N ignores friction; $%s$ N takes friction as outwards; 0.30 N is just the maximum friction.' % (
        sf(m31 * r31 * w31 ** 2, 2), sf(m31 * r31 * w31 ** 2, 2), sf(T31, 2), sf(m31 * r31 * w31 ** 2, 2), sf(m31 * r31 * w31 ** 2 + f31, 2)),
    fmt=lambda v: sf(v, 2), figz=turnside('zh', '0.25 m', string=True), fige=turnside('en', '0.25 m', string=True))

m32, r32, v32 = 900, 35, 11
R32 = m32 * (G - v32 ** 2 / r32)
NMC(2, 'source', r'一輛質量為 900 kg 的汽車以 11 m s$^{-1}$ 駛過一條拱橋的最高點，橋頂可視為半徑 35 m 的豎直圓弧。橋面對汽車的正向反作用力是多少？',
    r'A car of mass 900 kg passes over the highest point of an arched bridge at 11 m s$^{-1}$. The top of the bridge can be regarded as a vertical circular arc of radius 35 m. What is the normal reaction from the bridge on the car?',
    R32, [m32 * (G + v32 ** 2 / r32), m32 * v32 ** 2 / r32, m32 * G], ' N',
    r'最高點的圓心在下方，合力向下：$mg-R=\dfrac{mv^2}{r}$，$R=900\left(9.81-\dfrac{11^2}{35}\right)=%s$ N。$%s$ N 把方向弄錯（用了 $R-mg$）；$%s$ N 是所需向心力；$%s$ N 是重量。' % (
        sci(R32), sci(m32 * (G + v32 ** 2 / r32)), sci(m32 * v32 ** 2 / r32), sci(m32 * G)),
    r'At the top the centre is below, so the net force is downwards: $mg-R=\dfrac{mv^2}{r}$, $R=900\left(9.81-\dfrac{11^2}{35}\right)=%s$ N. $%s$ N has the direction wrong (uses $R-mg$); $%s$ N is the centripetal force needed; $%s$ N is the weight.' % (
        sci(R32), sci(m32 * (G + v32 ** 2 / r32)), sci(m32 * v32 ** 2 / r32), sci(m32 * G)),
    fmt=lambda v: '$' + sci(v) + '$')

MC(2, 'source', r'一個球以繩繫於一支豎直柱的頂端，在水平面上繞柱作勻速圓周運動，繩與柱成一角度，如圖所示。空氣阻力可略去不計。作用於球的合力沿哪一個方向？',
   r'A ball is tied by a rope to the top of a vertical pole and moves in uniform circular motion round the pole in a horizontal plane, with the rope at an angle to the pole, as shown. Air resistance is negligible. In which direction does the net force on the ball act?',
   None, 'D',
   r'球在水平面上作勻速圓周運動，合力就是向心力，必須水平指向圓周的圓心（即柱上與球同高的一點）。合力不是沿繩：沿繩的只是張力；張力與重量的合力才是水平的。',
   r'The ball moves in uniform circular motion in a horizontal plane, so the net force is the centripetal force and must be horizontal, towards the centre of the circle (the point on the pole at the same height as the ball). The net force is not along the rope: only the tension is along the rope; the resultant of the tension and the weight is horizontal.',
   figz=cone('zh', 50, pole=True), fige=cone('en', 50, pole=True),
   optz=['沿繩指向柱頂', '豎直向下', '合力為零', '水平指向柱'],
   opte=['along the rope towards the top of the pole', 'vertically downwards', 'the net force is zero', 'horizontally towards the pole'])


# ======================================================================
# 結構題 SQ：acc 10
# ======================================================================
r1, T1 = 0.60, 3.0
v1 = 2 * pi * r1 / T1
a1 = v1 ** 2 / r1
SQ(1, 'acc', r'一架玩具車沿半徑 0.60 m 的水平圓形路軌以恆速率作逆時針運動，每 3.0 s 繞一圈。圖 1 為俯視圖，O 為圓心，玩具車在圖示一刻位於 X。',
   r'A toy car moves anticlockwise with constant speed along a horizontal circular track of radius 0.60 m, making one lap every 3.0 s. Figure 1 shows the top view; O is the centre and the toy car is at X at the instant shown.',
   [P(2, 3, r'求玩具車的速率。', r'Find the speed of the toy car.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(0.60)}{3.0}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v1),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(0.60)}{3.0}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sf(v1), '1M+1A'),
    P(2, 3, r'求玩具車的向心加速度。', r'Find the centripetal acceleration of the toy car.',
      r'$a=\dfrac{v^2}{r}=\dfrac{%s^2}{0.60}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(v1), sf(a1)),
      r'$a=\dfrac{v^2}{r}=\dfrac{%s^2}{0.60}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(v1), sf(a1)), '1M+1A'),
    P(2, 0, r'在圖 1 的 X 處畫出箭咀，分別標示玩具車的速度 $v$ 和加速度 $a$ 的方向。', r'In Figure 1, draw arrows at X to show the directions of the velocity $v$ and the acceleration $a$ of the toy car.',
      r'$v$：沿切線，指向逆時針方向（在 X 處向左） \quad 1\\ $a$：由 X 指向 O \quad 1',
      r'$v$: along the tangent in the anticlockwise sense (to the left at X) \quad 1\\ $a$: from X towards O \quad 1', '1+1')],
   fig_zh=topview('zh', 90, True, None, objlab='X', rlab='0.60 m', rang=210), fig_en=topview('en', 90, True, None, objlab='X', rlab='0.60 m', rang=210),
   cap_zh='圖 1', cap_en='Figure 1')

r2 = 0.15
ws2 = [2.0, 4.0, 6.0, 8.0]
as2 = [r2 * w ** 2 for w in ws2]
n2 = 40
w2n = n2 * 2 * math.pi / 60
a2n = r2 * w2n ** 2
SQ(2, 'acc', r'一部智能手機固定在一個水平轉盤上，與轉軸相距某固定距離 $r$。一名學生把轉盤調至不同的角速度 $\omega$，用手機內的加速度感應器量度手機的向心加速度 $a$，結果如下表所示。',
   r'A smartphone is fixed on a horizontal turntable at a certain fixed distance $r$ from the axis. A student sets the turntable to different angular speeds $\omega$ and uses the acceleration sensor in the phone to measure the centripetal acceleration $a$ of the phone. The results are shown in the table.',
   [P(2, 3, r'根據表中數據，描述 $a$ 與 $\omega$ 的關係，並加以說明。', r'Using the data in the table, describe the relationship between $a$ and $\omega$. Explain your answer.',
      r'$\dfrac{a}{\omega^2}$ 都等於 %s m（或 $\omega$ 加倍時 $a$ 變為四倍） \quad 1\\ 所以 $a$ 與 $\omega^2$ 成正比。 \quad 1' % sf(r2, 2),
      r'$\dfrac{a}{\omega^2}$ is always %s m (or $a$ becomes four times as large when $\omega$ doubles) \quad 1\\ so $a$ is directly proportional to $\omega^2$. \quad 1' % sf(r2, 2), '1+1'),
    P(2, 3, r'求 $r$。', r'Find $r$.',
      r'$a=r\omega^2$，$r=\dfrac{a}{\omega^2}=\dfrac{%s}{%s^2}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sf(as2[1], 2), sf(ws2[1], 2), sf(r2, 2)),
      r'$a=r\omega^2$, $r=\dfrac{a}{\omega^2}=\dfrac{%s}{%s^2}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sf(as2[1], 2), sf(ws2[1], 2), sf(r2, 2)), '1M+1A'),
    P(2, 3, r'若轉盤以每分鐘 %d 轉的轉速轉動，求手機的向心加速度。' % n2, r'If the turntable rotates at %d revolutions per minute, find the centripetal acceleration of the phone.' % n2,
      r'$\omega=\dfrac{%d\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $a=r\omega^2=%s\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (n2, sf(w2n), sf(r2, 2), sf(w2n), sf(a2n)),
      r'$\omega=\dfrac{%d\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $a=r\omega^2=%s\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (n2, sf(w2n), sf(r2, 2), sf(w2n), sf(a2n)), '1M+1A')],
   fig_zh=tab([[r'$\omega$ / rad s$^{-1}$'] + [sf(x, 2) for x in ws2], ['$a$ / m s$^{-2}$'] + [sf(x, 2) for x in as2]], '|c|c|c|c|c|'),
   fig_en=tab([[r'$\omega$ / rad s$^{-1}$'] + [sf(x, 2) for x in ws2], ['$a$ / m s$^{-2}$'] + [sf(x, 2) for x in as2]], '|c|c|c|c|c|'))

v3q, r3q = 3.0, 0.50
SQ(2, 'acc', r'一個小球以輕繩繫於光滑水平桌面上的固定點 O，以恆速率 3.0 m s$^{-1}$ 沿半徑 0.50 m 的圓周作逆時針運動。圖 1 為俯視圖，P 和 Q 是圓周上一條直徑的兩端。',
   r'A small ball tied by a light string to a fixed point O on a smooth horizontal table moves anticlockwise along a circle of radius 0.50 m with a constant speed of 3.0 m s$^{-1}$. Figure 1 shows the top view; P and Q are the two ends of a diameter of the circle.',
   [P(2, 3, r'求小球的向心加速度。', r'Find the centripetal acceleration of the ball.',
      r'$a=\dfrac{v^2}{r}=\dfrac{3.0^2}{0.50}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(v3q ** 2 / r3q, 2),
      r'$a=\dfrac{v^2}{r}=\dfrac{3.0^2}{0.50}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(v3q ** 2 / r3q, 2), '1M+1A'),
    P(2, 3, r'小球由 P 運動至 Q。求小球速度的改變的量值，並寫出它的方向。', r'The ball moves from P to Q. Find the magnitude of the change in velocity of the ball and state its direction.',
      r'P 和 Q 的速度大小相同、方向相反：$|\Delta v|=3.0+3.0=%s$ m s$^{-1}$ \quad 1A\\ 方向與小球在 Q 的速度方向相同（向下） \quad 1' % sf(2 * v3q, 2),
      r'The velocities at P and Q are equal in size and opposite in direction: $|\Delta v|=3.0+3.0=%s$ m s$^{-1}$ \quad 1A\\ Direction: same as the velocity of the ball at Q (downwards) \quad 1' % sf(2 * v3q, 2), '1A+1'),
    P(2, 3, r'小球的速率保持不變。解釋為何小球仍有加速度。', r'The speed of the ball stays constant. Explain why the ball still has an acceleration.',
      r'速度是矢量，小球的運動方向不斷改變，所以速度不斷改變。 \quad 1\\ 加速度是速度改變率，因此小球有加速度（指向 O）。 \quad 1',
      r'Velocity is a vector; the direction of motion of the ball keeps changing, so its velocity keeps changing. \quad 1\\ Acceleration is the rate of change of velocity, so the ball has an acceleration (towards O). \quad 1', '1+1')],
   fig_zh=topview('zh', 0, True, None, pts={'P': 0, 'Q': 180}, obj=False, rlab='0.50 m', rang=90), fig_en=topview('en', 0, True, None, pts={'P': 0, 'Q': 180}, obj=False, rlab='0.50 m', rang=90),
   cap_zh='圖 1', cap_en='Figure 1')

n4 = 4500
w4q = n4 * 2 * pi / 60
aB4, aS4 = 0.12 * w4q ** 2, 0.070 * w4q ** 2
SQ(2, 'acc', r'圖 1 為一部離心機轉子的俯視圖。轉子繞轉軸 O 以每分鐘 4500 轉的轉速轉動。離心管的底部 B 與 O 相距 12 cm，管內液面 S 與 O 相距 7.0 cm。（$g=9.81$ m s$^{-2}$）',
   r'Figure 1 shows the top view of the rotor of a centrifuge. The rotor rotates about the axis O at 4500 revolutions per minute. The bottom B of the tube is 12 cm from O, and the liquid surface S in the tube is 7.0 cm from O. ($g=9.81$ m s$^{-2}$)',
   [P(2, 3, r'求轉子的角速度。', r'Find the angular velocity of the rotor.',
      r'$\omega=\dfrac{4500\times2\pi}{60}$ \quad 1M\\ $=%s$ rad s$^{-1}$ \quad 1A' % sf(w4q),
      r'$\omega=\dfrac{4500\times2\pi}{60}$ \quad 1M\\ $=%s$ rad s$^{-1}$ \quad 1A' % sf(w4q), '1M+1A'),
    P(2, 3, r'求 B 處的向心加速度，並以 $g$ 的倍數表示。', r'Find the centripetal acceleration at B and express it as a multiple of $g$.',
      r'$a_B=r\omega^2=0.12\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ $=\dfrac{%s}{9.81}g\approx%s\,g$ \quad 1A' % (sf(w4q), sci(aB4), sci(aB4), sci(aB4 / G)),
      r'$a_B=r\omega^2=0.12\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ $=\dfrac{%s}{9.81}g\approx%s\,g$ \quad 1A' % (sf(w4q), sci(aB4), sci(aB4), sci(aB4 / G)), '1A+1A'),
    P(2, 3, r'求 S 處的向心加速度，並解釋為何它與 B 處的不同。', r'Find the centripetal acceleration at S and explain why it is different from that at B.',
      r'$a_S=0.070\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ 管內各點的 $\omega$ 相同，$a=r\omega^2\propto r$，S 較接近 O，所以加速度較小。 \quad 1' % (sf(w4q), sci(aS4)),
      r'$a_S=0.070\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ All points in the tube have the same $\omega$ and $a=r\omega^2\propto r$; S is nearer to O, so its acceleration is smaller. \quad 1' % (sf(w4q), sci(aS4)), '1A+1')],
   fig_zh=centrifuge('zh'), fig_en=centrifuge('en'), cap_zh='圖 1', cap_en='Figure 1')

r5q, v5q = 25, 10.0
a5q = v5q ** 2 / r5q
t5q = (pi * r5q / 2) / v5q
dv5q = v5q * math.sqrt(2)
SQ(3, 'acc', r'一輛汽車以恆速率 10 m s$^{-1}$ 沿一個迴旋處作逆時針運動，路徑是半徑 25 m 的圓周，圓心為 O。圖 1 為俯視圖，汽車由 P 駛至 Q，剛好轉了四分之一圈。',
   r'A car moves anticlockwise round a roundabout with a constant speed of 10 m s$^{-1}$. Its path is a circle of radius 25 m with centre O. Figure 1 shows the top view; the car travels from P to Q, which is exactly a quarter of a revolution.',
   [P(2, 3, r'求汽車的向心加速度。', r'Find the centripetal acceleration of the car.',
      r'$a=\dfrac{v^2}{r}=\dfrac{10^2}{25}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a5q, 2),
      r'$a=\dfrac{v^2}{r}=\dfrac{10^2}{25}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a5q, 2), '1M+1A'),
    P(2, 3, r'求汽車由 P 駛至 Q 所需的時間。', r'Find the time taken for the car to travel from P to Q.',
      r'$t=\dfrac{\frac{1}{4}(2\pi\times25)}{10}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(t5q),
      r'$t=\dfrac{\frac{1}{4}(2\pi\times25)}{10}$ \quad 1M\\ $=%s$ s \quad 1A' % sf(t5q), '1M+1A'),
    P(3, 5, r'求汽車由 P 至 Q 的平均加速度的量值，並與 (a) 的答案比較。為何兩者不相等？', r'Find the magnitude of the average acceleration of the car from P to Q, and compare it with your answer to (a). Why are the two not equal?',
      r'P 和 Q 的速度互相垂直：$|\Delta v|=\sqrt{10^2+10^2}=%s$ m s$^{-1}$ \quad 1M\\ 平均加速度 $=\dfrac{%s}{%s}=%s$ m s$^{-2}$，小於 %s m s$^{-2}$ \quad 1A\\ 瞬時加速度的大小不變但方向不斷改變；平均加速度是各方向的加速度的「矢量平均」，所以較小。 \quad 1' % (sf(dv5q), sf(dv5q), sf(t5q), sf(dv5q / t5q), sf(a5q, 2)),
      r'The velocities at P and Q are perpendicular: $|\Delta v|=\sqrt{10^2+10^2}=%s$ m s$^{-1}$ \quad 1M\\ Average acceleration $=\dfrac{%s}{%s}=%s$ m s$^{-2}$, less than %s m s$^{-2}$ \quad 1A\\ The instantaneous acceleration is constant in size but keeps changing direction; the average acceleration is a "vector average" of accelerations in different directions, so it is smaller. \quad 1' % (sf(dv5q), sf(dv5q), sf(t5q), sf(dv5q / t5q), sf(a5q, 2)), '1M+1A+1')],
   fig_zh=topview('zh', 0, True, None, pts={'P': 0, 'Q': 90}, obj=False, rlab='25 m', rang=225), fig_en=topview('en', 0, True, None, pts={'P': 0, 'Q': 90}, obj=False, rlab='25 m', rang=225),
   cap_zh='圖 1', cap_en='Figure 1')

v6 = 162 / 3.6
a6 = v6 ** 2 / 150
SQ(1, 'acc', r'一輛賽車在一條水平圓形測試跑道上以恆速率 162 km h$^{-1}$ 行駛，跑道的半徑為 150 m。（$g=9.81$ m s$^{-2}$）',
   r'A racing car travels with a constant speed of 162 km h$^{-1}$ on a horizontal circular test track of radius 150 m. ($g=9.81$ m s$^{-2}$)',
   [P(1, 2, r'把賽車的速率換算為 m s$^{-1}$。', r'Convert the speed of the car to m s$^{-1}$.',
      r'$v=\dfrac{162\times1000}{3600}=%s$ m s$^{-1}$ \quad 1A' % sf(v6, 2), r'$v=\dfrac{162\times1000}{3600}=%s$ m s$^{-1}$ \quad 1A' % sf(v6, 2), '1A'),
    P(2, 3, r'求賽車的向心加速度。', r'Find the centripetal acceleration of the car.',
      r'$a=\dfrac{v^2}{r}=\dfrac{%s^2}{150}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(v6, 2), sf(a6)),
      r'$a=\dfrac{v^2}{r}=\dfrac{%s^2}{150}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(v6, 2), sf(a6)), '1M+1A'),
    P(1, 2, r'把 (b) 的答案以 $g$ 的倍數表示。', r'Express your answer to (b) as a multiple of $g$.',
      r'$\dfrac{%s}{9.81}=%s\,g$ \quad 1A' % (sf(a6), sf(a6 / G)), r'$\dfrac{%s}{9.81}=%s\,g$ \quad 1A' % (sf(a6), sf(a6 / G)), '1A'),
    P(1, 2, r'若賽車以相同速率駛過半徑只有 75 m 的彎道，它的向心加速度是多少？', r'If the car travels round a bend of radius only 75 m at the same speed, what is its centripetal acceleration?',
      r'$a\propto\dfrac{1}{r}$，$a=2\times%s=%s$ m s$^{-2}$ \quad 1A' % (sf(a6), sf(2 * a6)), r'$a\propto\dfrac{1}{r}$, $a=2\times%s=%s$ m s$^{-2}$ \quad 1A' % (sf(a6), sf(2 * a6)), '1A')])

xs7 = [1, 2, 3, 4]
v7 = 2.0
SQ(2, 'acc', r'一名學生令一架遙控車以相同的恆速率 $v$ 沿多條不同半徑 $r$ 的水平圓形路徑行駛，並量度它的向心加速度 $a$。圖 1 顯示 $a$ 對 $\dfrac{1}{r}$ 的線圖。',
   r'A student makes a remote-controlled car travel at the same constant speed $v$ along horizontal circular paths of different radii $r$ and measures its centripetal acceleration $a$. Figure 1 shows the graph of $a$ against $\dfrac{1}{r}$.',
   [P(1, 2, r'線圖是一條通過原點的直線。這顯示 $a$ 與 $r$ 有甚麼關係？', r'The graph is a straight line through the origin. What does this show about the relationship between $a$ and $r$?',
      r'$a$ 與 $r$ 成反比。 \quad 1', r'$a$ is inversely proportional to $r$. \quad 1', '1'),
    P(2, 3, r'利用線圖的斜率，求遙控車的速率 $v$。', r'Using the slope of the graph, find the speed $v$ of the car.',
      r'$a=\dfrac{v^2}{r}$，斜率 $=\dfrac{16-0}{4.0-0}=4.0$ m$^2$ s$^{-2}$ $=v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v7, 2),
      r'$a=\dfrac{v^2}{r}$, slope $=\dfrac{16-0}{4.0-0}=4.0$ m$^2$ s$^{-2}$ $=v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v7, 2), '1M+1A'),
    P(2, 3, r'求遙控車以相同速率沿半徑 0.40 m 的路徑行駛時的向心加速度。', r'Find the centripetal acceleration of the car when it travels at the same speed along a path of radius 0.40 m.',
      r'$\dfrac{1}{r}=\dfrac{1}{0.40}=2.5$ m$^{-1}$ \quad 1M\\ $a=4.0\times2.5=%s$ m s$^{-2}$ \quad 1A' % sf(v7 ** 2 / 0.40, 2),
      r'$\dfrac{1}{r}=\dfrac{1}{0.40}=2.5$ m$^{-1}$ \quad 1M\\ $a=4.0\times2.5=%s$ m s$^{-2}$ \quad 1A' % sf(v7 ** 2 / 0.40, 2), '1M+1A')],
   fig_zh=graph('zh', lambda i: str(i), lambda j: str(4 * j), '$1/r$ / m$^{-1}$', '$a$ / m s$^{-2}$', 5, 5, 1, 4, [(x, v7 ** 2 * x) for x in xs7]),
   fig_en=graph('en', lambda i: str(i), lambda j: str(4 * j), '$1/r$ / m$^{-1}$', '$a$ / m s$^{-2}$', 5, 5, 1, 4, [(x, v7 ** 2 * x) for x in xs7]),
   cap_zh='圖 1', cap_en='Figure 1')

w8 = math.sqrt(1.5 * G / 6.0)
a8 = 4.0 * w8 ** 2
SQ(2, 'acc', r'在一項機動遊戲中，一條水平長臂繞通過其一端的豎直軸以恆角速度轉動。臂上有兩個座位 X 和 Y，分別與轉軸相距 4.0 m 和 6.0 m。Y 的乘客的向心加速度為 $1.5g$。（$g=9.81$ m s$^{-2}$）',
   r'In a fairground ride, a long horizontal arm rotates with constant angular velocity about a vertical axis through one end. Two seats X and Y on the arm are 4.0 m and 6.0 m from the axis respectively. The centripetal acceleration of the passenger in Y is $1.5g$. ($g=9.81$ m s$^{-2}$)',
   [P(2, 3, r'求長臂的角速度。', r'Find the angular velocity of the arm.',
      r'$r\omega^2=1.5\times9.81$，$\omega^2=\dfrac{%s}{6.0}$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % (sf(1.5 * G), sf(w8)),
      r'$r\omega^2=1.5\times9.81$, $\omega^2=\dfrac{%s}{6.0}$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % (sf(1.5 * G), sf(w8)), '1M+1A'),
    P(2, 3, r'求 X 的乘客的向心加速度。', r'Find the centripetal acceleration of the passenger in X.',
      r'$a_X=4.0\omega^2$（或 $a_X=\dfrac{4.0}{6.0}\times1.5g$） \quad 1M\\ $=%s$ m s$^{-2}$（$=1.0g$） \quad 1A' % sf(a8),
      r'$a_X=4.0\omega^2$ (or $a_X=\dfrac{4.0}{6.0}\times1.5g$) \quad 1M\\ $=%s$ m s$^{-2}$ ($=1.0g$) \quad 1A' % sf(a8), '1M+1A'),
    P(2, 3, r'一名學生說：「根據 $a=\dfrac{v^2}{r}$，X 的半徑較小，所以 X 的乘客的向心加速度較大。」指出這說法的錯處。', r'A student says, "From $a=\dfrac{v^2}{r}$, X has a smaller radius, so the passenger in X has a larger centripetal acceleration." Point out what is wrong with this statement.',
      r'X 和 Y 在同一長臂上，$\omega$ 相同，但 X 的速率 $v=r\omega$ 也較小，不可只看 $r$。 \quad 1\\ 用 $a=r\omega^2$，$\omega$ 相同時 $a\propto r$，所以 X 的向心加速度較\textbf{小}。 \quad 1',
      r'X and Y are on the same arm and have the same $\omega$, but the speed $v=r\omega$ of X is also smaller, so one cannot look at $r$ alone. \quad 1\\ Using $a=r\omega^2$, with the same $\omega$, $a\propto r$, so the centripetal acceleration of X is \textbf{smaller}. \quad 1', '1+1')])

SQ(1, 'acc', r'一件物體作勻速圓周運動。',
   r'An object is in uniform circular motion.',
   [P(2, 3, r'以下各物理量中，哪些保持不變？哪些不斷改變？\\ 速率、速度、加速度的量值、加速度的方向', r'Which of the following quantities stay constant and which keep changing?\\ speed, velocity, magnitude of acceleration, direction of acceleration',
      r'不變：速率、加速度的量值 \quad 1\\ 改變：速度、加速度的方向 \quad 1', r'Constant: speed, magnitude of acceleration \quad 1\\ Changing: velocity, direction of acceleration \quad 1', '1+1'),
    P(2, 3, r'有人說：「物體的速率不變，所以它沒有加速度。」解釋為何這說法不正確，並寫出加速度的方向。', r'Someone says, "The speed of the object does not change, so it has no acceleration." Explain why this is incorrect and state the direction of the acceleration.',
      r'速度的方向不斷改變，即速度在改變，所以物體有加速度。 \quad 1\\ 加速度時刻指向圓心。 \quad 1', r'The direction of the velocity keeps changing, i.e. the velocity changes, so the object has an acceleration. \quad 1\\ The acceleration always points towards the centre. \quad 1', '1+1')])

n10, rP10 = 180, 0.34
w10 = n10 * 2 * pi / 60
SQ(2, 'acc', r'一輛單車被倒置在地上，後輪以每分鐘 180 轉的轉速穩定地轉動。車輪的半徑為 0.34 m。圖 1 為車輪的側視圖，O 為輪軸，P 在輪邊上，Q 在輻條上，位於 O 與 P 的正中間。',
   r'A bicycle is turned upside down on the ground and its rear wheel rotates steadily at 180 revolutions per minute. The radius of the wheel is 0.34 m. Figure 1 shows the side view of the wheel; O is the axle, P is on the rim and Q is on a spoke midway between O and P.',
   [P(1, 2, r'求車輪的角速度。', r'Find the angular velocity of the wheel.',
      r'$\omega=\dfrac{180\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w10), r'$\omega=\dfrac{180\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w10), '1A'),
    P(3, 4, r'求 P 和 Q 的向心加速度。', r'Find the centripetal accelerations of P and Q.',
      r'$a=r\omega^2$ \quad 1M\\ $a_P=0.34\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ $a_Q=0.17\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w10), sf(rP10 * w10 ** 2), sf(w10), sf(rP10 / 2 * w10 ** 2)),
      r'$a=r\omega^2$ \quad 1M\\ $a_P=0.34\times%s^2=%s$ m s$^{-2}$ \quad 1A\\ $a_Q=0.17\times%s^2=%s$ m s$^{-2}$ \quad 1A' % (sf(w10), sf(rP10 * w10 ** 2), sf(w10), sf(rP10 / 2 * w10 ** 2)), '1M+2A'),
    P(2, 3, r'輪邊和輻條上都黏有相同的泥粒。解釋為何輪邊上的泥粒較容易被甩走。', r'Identical bits of mud stick to the rim and to the spokes. Explain why the mud on the rim is more easily thrown off.',
      r'輪邊上的泥粒的向心加速度較大，所需的向心力 $ma$ 較大， \quad 1\\ 當所需向心力大於泥與車輪之間最大的附着力時，泥粒便不能隨車輪作圓周運動而飛走。 \quad 1',
      r'Mud on the rim has a larger centripetal acceleration, so the centripetal force needed, $ma$, is larger. \quad 1\\ When the force needed exceeds the maximum adhesive force between the mud and the wheel, the mud cannot keep moving in the circle and flies off. \quad 1', '1+1')],
   fig_zh=wheel('zh'), fig_en=wheel('en'), cap_zh='圖 1', cap_en='Figure 1')


# ======================================================================
# 結構題 SQ：source 20
# ======================================================================
m1q, v1q, r1q = 8.0, 12, 30
f1q = m1q * v1q ** 2 / r1q
SQ(1, 'source', r'一輛客貨車在水平路面上以恆速率 12 m s$^{-1}$ 轉彎，彎道可視為半徑 30 m 的圓弧。車斗地板上放着一個質量為 8.0 kg 的包裹，包裹隨車轉彎而沒有滑動。圖 1 為包裹的正視圖，圓心在左方。',
   r'A van turns a corner with a constant speed of 12 m s$^{-1}$ on a horizontal road. The bend can be regarded as an arc of a circle of radius 30 m. A parcel of mass 8.0 kg rests on the floor of the van and turns with the van without sliding. Figure 1 shows the front view of the parcel; the centre of the bend is on the left.',
   [P(2, 0, r'在圖 1 中畫出並標示作用於包裹的所有力。', r'In Figure 1, draw and label all the forces acting on the parcel.',
      r'重量（向下）及地板的正向反作用力（向上） \quad 1\\ 地板對包裹的摩擦力，水平向左（指向圓心） \quad 1\\ （畫出「向心力」作為額外的力扣 1 分）',
      r'Weight (down) and normal reaction from the floor (up) \quad 1\\ Friction from the floor on the parcel, horizontally to the left (towards the centre) \quad 1\\ (Deduct 1 mark for drawing an extra "centripetal force")', '1+1'),
    P(1, 2, r'哪一個力提供包裹所需的向心力？', r'Which force provides the centripetal force needed by the parcel?',
      r'地板對包裹的（靜）摩擦力 \quad 1', r'The (static) friction from the floor on the parcel \quad 1', '1'),
    P(2, 3, r'求這個力的量值。', r'Find the magnitude of this force.',
      r'$f=\dfrac{mv^2}{r}=\dfrac{8.0\times12^2}{30}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f1q),
      r'$f=\dfrac{mv^2}{r}=\dfrac{8.0\times12^2}{30}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f1q), '1M+1A'),
    P(1, 2, r'若客貨車以 24 m s$^{-1}$ 駛過同一彎道而包裹仍沒有滑動，所需的摩擦力是多少？', r'If the van travels round the same bend at 24 m s$^{-1}$ and the parcel still does not slide, what friction is needed?',
      r'$f\propto v^2$：$4\times%s=%s$ N \quad 1A' % (sf(f1q), sf(4 * f1q)), r'$f\propto v^2$: $4\times%s=%s$ N \quad 1A' % (sf(f1q), sf(4 * f1q)), '1A')],
   fig_zh=boxfloor('zh'), fig_en=boxfloor('en'), cap_zh='圖 1', cap_en='Figure 1')

m2q, L2q, th2q = 0.40, 1.5, 50
T2q = m2q * G / math.cos(rad(th2q))
r2q = L2q * math.sin(rad(th2q))
v2q = math.sqrt(r2q * G * math.tan(rad(th2q)))
SQ(2, 'source', r'一個質量為 0.40 kg 的球以一條長 1.5 m 的繩繫於一支豎直柱的頂端，在水平面上繞柱作勻速圓周運動，繩與柱成 $50^\circ$，如圖 1 所示。空氣阻力及繩的質量可略去不計。',
   r'A ball of mass 0.40 kg is tied by a rope of length 1.5 m to the top of a vertical pole. It moves in uniform circular motion round the pole in a horizontal plane, with the rope at $50^\circ$ to the pole, as shown in Figure 1. Air resistance and the mass of the rope are negligible.',
   [P(2, 0, r'畫出作用於球的所有力，並說明哪個力（或分量）提供向心力。', r'Draw all the forces acting on the ball, and state which force (or component) provides the centripetal force.',
      r'重量（向下）及繩的張力（沿繩指向柱頂），只有這兩個力 \quad 1\\ 張力的水平分量提供向心力 \quad 1',
      r'Weight (down) and tension (along the rope towards the top of the pole), these two forces only \quad 1\\ The horizontal component of the tension provides the centripetal force \quad 1', '1+1'),
    P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
      r'$T\cos50^\circ=mg$ \quad 1M\\ $T=\dfrac{0.40\times9.81}{\cos50^\circ}=%s$ N \quad 1A' % sf(T2q),
      r'$T\cos50^\circ=mg$ \quad 1M\\ $T=\dfrac{0.40\times9.81}{\cos50^\circ}=%s$ N \quad 1A' % sf(T2q), '1M+1A'),
    P(3, 4, r'求球的速率。', r'Find the speed of the ball.',
      r'$r=1.5\sin50^\circ=%s$ m \quad 1A\\ $T\sin50^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r2q), sf(v2q)),
      r'$r=1.5\sin50^\circ=%s$ m \quad 1A\\ $T\sin50^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r2q), sf(v2q)), '1A+1M+1A')],
   fig_zh=cone('zh', 50, thlab='$50^\\circ$', pole=True, Llab='1.5 m'), fig_en=cone('en', 50, thlab='$50^\\circ$', pole=True, Llab='1.5 m'), cap_zh='圖 1', cap_en='Figure 1')

ms3, M3, r3s = 0.020, 0.10, 0.60
T3s = M3 * G
w3s = math.sqrt(T3s / (ms3 * r3s))
P3s = 2 * pi / w3s
SQ(2, 'source', r'圖 1 所示的裝置用來研究向心力。一個質量為 0.020 kg 的橡膠塞繫於輕繩的一端，繩穿過一支豎直的玻璃管，另一端掛着總質量為 0.10 kg 的砝碼。學生握着玻璃管，令橡膠塞在水平面上作半徑 0.60 m 的勻速圓周運動，而砝碼保持靜止。',
   r'The apparatus in Figure 1 is used to study centripetal force. A rubber stopper of mass 0.020 kg is tied to one end of a light string which passes through a vertical glass tube; hanging masses of total mass 0.10 kg are attached to the other end. A student holds the tube and makes the stopper move in uniform circular motion of radius 0.60 m in a horizontal plane, while the hanging masses stay at rest.',
   [P(2, 3, r'哪一個力提供橡膠塞所需的向心力？為何它的量值等於砝碼的重量？', r'Which force provides the centripetal force needed by the stopper? Why is its magnitude equal to the weight of the hanging masses?',
      r'繩的張力 \quad 1\\ 砝碼靜止，作用於砝碼的合力為零，所以張力等於砝碼的重量（假設繩水平、繩與管之間沒有摩擦）。 \quad 1',
      r'The tension in the string \quad 1\\ The hanging masses are at rest, so the net force on them is zero and the tension equals their weight (assuming the string is horizontal and there is no friction between the string and the tube). \quad 1', '1+1'),
    P(3, 4, r'求橡膠塞的角速度及轉一圈所需的時間。', r'Find the angular velocity of the stopper and the time for one revolution.',
      r'$Mg=mr\omega^2$：$0.10\times9.81=0.020\times0.60\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A\\ 周期 $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(w3s), sf(P3s)),
      r'$Mg=mr\omega^2$: $0.10\times9.81=0.020\times0.60\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A\\ Period $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(w3s), sf(P3s)), '1M+2A'),
    P(2, 3, r'實際上，繩由玻璃管頂向橡膠塞稍為向上傾斜，並不完全水平。解釋為何此時橡膠塞所受的向心力略小於砝碼的重量。', r'In practice, the string slopes slightly upwards from the top of the tube to the stopper and is not exactly horizontal. Explain why the centripetal force on the stopper is then slightly less than the weight of the hanging masses.',
      r'張力仍等於砝碼的重量，但張力有一部分（豎直分量）要支持橡膠塞的重量， \quad 1\\ 只有張力的水平分量提供向心力，而水平分量小於張力。 \quad 1',
      r'The tension is still equal to the weight of the hanging masses, but part of it (the vertical component) supports the weight of the stopper. \quad 1\\ Only the horizontal component of the tension provides the centripetal force, and it is less than the tension. \quad 1', '1+1')],
   fig_zh=tube('zh', '0.60 m'), fig_en=tube('en', '0.60 m'), cap_zh='圖 1', cap_en='Figure 1')

m4s, r4s, w4s = 0.015, 0.10, 5.0
f4s = m4s * r4s * w4s ** 2
SQ(1, 'source', r'一枚質量為 15 g 的硬幣 P 放在水平轉盤上，與轉軸相距 0.10 m。轉盤以 5.0 rad s$^{-1}$ 的恆角速度轉動，硬幣隨轉盤轉動而沒有滑動。圖 1 為側視圖。',
   r'A coin P of mass 15 g is placed on a horizontal turntable, 0.10 m from the axis. The turntable rotates with a constant angular velocity of 5.0 rad s$^{-1}$ and the coin rotates with it without slipping. Figure 1 shows the side view.',
   [P(2, 0, r'在圖 1 中畫出並標示作用於硬幣的所有力。', r'In Figure 1, draw and label all the forces acting on the coin.',
      r'重量（向下）、轉盤的正向反作用力（向上） \quad 1\\ 摩擦力，水平指向轉軸 \quad 1',
      r'Weight (down), normal reaction from the turntable (up) \quad 1\\ Friction, horizontally towards the axis \quad 1', '1+1'),
    P(2, 3, r'求轉盤對硬幣的摩擦力。', r'Find the friction from the turntable on the coin.',
      r'$f=mr\omega^2=0.015\times0.10\times5.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f4s),
      r'$f=mr\omega^2=0.015\times0.10\times5.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f4s), '1M+1A'),
    P(1, 2, r'硬幣沿切線方向運動，但摩擦力卻指向轉軸。解釋原因。', r'The coin moves along the tangent, yet the friction points towards the axis. Explain why.',
      r'硬幣作勻速圓周運動，需要指向圓心的向心力；水平方向只有摩擦力，所以摩擦力必須指向轉軸（硬幣相對轉盤有向外滑的趨勢）。 \quad 1',
      r'The coin is in uniform circular motion and needs a centripetal force towards the centre; friction is the only horizontal force, so it must point towards the axis (the coin tends to slide outwards relative to the turntable). \quad 1', '1')],
   fig_zh=turnside('zh', '0.10 m', blab='P'), fig_en=turnside('en', '0.10 m', blab='P'), cap_zh='圖 1', cap_en='Figure 1')

m5s, Rb5, th5 = 0.050, 0.30, 50
R5s = m5s * G / math.cos(rad(th5))
r5s = Rb5 * math.sin(rad(th5))
v5s = math.sqrt(r5s * G * math.tan(rad(th5)))
SQ(3, 'source', r'一個質量為 0.050 kg 的小球在一個固定的光滑半球形碗的內壁上，沿水平圓周以恆速率運動。碗的半徑為 0.30 m，C 為碗的球心，連接 C 與小球的半徑與豎直線成 $50^\circ$，如圖 1 所示。',
   r'A small ball of mass 0.050 kg moves with constant speed in a horizontal circle on the inner surface of a fixed smooth hemispherical bowl. The radius of the bowl is 0.30 m and C is its centre. The radius joining C and the ball makes $50^\circ$ with the vertical, as shown in Figure 1.',
   [P(2, 0, r'在圖 1 中畫出並標示作用於小球的所有力。', r'In Figure 1, draw and label all the forces acting on the ball.',
      r'重量（豎直向下） \quad 1\\ 碗的正向反作用力，沿半徑指向 C \quad 1', r'Weight (vertically downwards) \quad 1\\ Normal reaction from the bowl, along the radius towards C \quad 1', '1+1'),
    P(2, 3, r'求碗對小球的正向反作用力。', r'Find the normal reaction from the bowl on the ball.',
      r'$R\cos50^\circ=mg$ \quad 1M\\ $R=\dfrac{0.050\times9.81}{\cos50^\circ}=%s$ N \quad 1A' % sf(R5s),
      r'$R\cos50^\circ=mg$ \quad 1M\\ $R=\dfrac{0.050\times9.81}{\cos50^\circ}=%s$ N \quad 1A' % sf(R5s), '1M+1A'),
    P(3, 4, r'求小球的速率。', r'Find the speed of the ball.',
      r'圓周半徑 $r=0.30\sin50^\circ=%s$ m \quad 1A\\ $R\sin50^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r5s), sf(v5s)),
      r'Radius of circle $r=0.30\sin50^\circ=%s$ m \quad 1A\\ $R\sin50^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r5s), sf(v5s)), '1A+1M+1A')],
   fig_zh=bowl('zh', 50, thlab='$50^\\circ$', Rlab='0.30 m'), fig_en=bowl('en', 50, thlab='$50^\\circ$', Rlab='0.30 m'), cap_zh='圖 1', cap_en='Figure 1')

m6, th6, v6p = 1500, 30, 60
L6 = m6 * G / math.cos(rad(th6))
r6p = v6p ** 2 / (G * math.tan(rad(th6)))
SQ(2, 'source', r'一架質量為 1500 kg 的小型飛機以恆速率 60 m s$^{-1}$ 沿水平圓周轉彎，機翼與水平成 $30^\circ$。升力 $L$ 垂直於機翼。圖 1 為從機尾所見的飛機（只顯示升力和重量）。',
   r'A light aircraft of mass 1500 kg turns in a horizontal circle with a constant speed of 60 m s$^{-1}$, with its wings at $30^\circ$ to the horizontal. The lift $L$ is perpendicular to the wings. Figure 1 shows the aircraft viewed from behind (only the lift and the weight are shown).',
   [P(2, 3, r'哪一個力（或分量）提供飛機所需的向心力？為何飛機轉彎時要把機翼傾斜？', r'Which force (or component) provides the centripetal force needed by the aircraft? Why must the aircraft tilt its wings to turn?',
      r'升力的水平分量 \quad 1\\ 機翼水平時升力豎直，沒有水平分量指向圓心，不能提供向心力。 \quad 1',
      r'The horizontal component of the lift \quad 1\\ With level wings the lift is vertical and has no horizontal component towards the centre, so it cannot provide a centripetal force. \quad 1', '1+1'),
    P(2, 3, r'求升力 $L$。', r'Find the lift $L$.',
      r'$L\cos30^\circ=mg$ \quad 1M\\ $L=\dfrac{1500\times9.81}{\cos30^\circ}=%s$ N \quad 1A' % sci(L6),
      r'$L\cos30^\circ=mg$ \quad 1M\\ $L=\dfrac{1500\times9.81}{\cos30^\circ}=%s$ N \quad 1A' % sci(L6), '1M+1A'),
    P(2, 3, r'求轉彎的半徑。', r'Find the radius of the turn.',
      r'$L\sin30^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $r=\dfrac{v^2}{g\tan30^\circ}$ \quad 1M\\ $r=\dfrac{60^2}{9.81\tan30^\circ}=%s$ m \quad 1A' % sf(r6p),
      r'$L\sin30^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $r=\dfrac{v^2}{g\tan30^\circ}$ \quad 1M\\ $r=\dfrac{60^2}{9.81\tan30^\circ}=%s$ m \quad 1A' % sf(r6p), '1M+1A')],
   fig_zh=plane('zh', 30, thlab='$30^\\circ$'), fig_en=plane('en', 30, thlab='$30^\\circ$'), cap_zh='圖 1', cap_en='Figure 1')

mA7, rA7, mB7, rB7, w7 = 0.20, 0.15, 0.30, 0.30, 6.0
TAB7 = mB7 * rB7 * w7 ** 2
TOA7 = TAB7 + mA7 * rA7 * w7 ** 2
SQ(3, 'source', r'圖 1 為一張光滑水平桌面的俯視圖。質量為 0.20 kg 的方塊 A 和質量為 0.30 kg 的方塊 B 以兩條輕繩串連在固定釘 O 上，A 和 B 與 O 的距離分別為 0.15 m 和 0.30 m。兩方塊繞 O 以 6.0 rad s$^{-1}$ 的恆角速度轉動，兩條繩保持在同一直線上。',
   r'Figure 1 shows the top view of a smooth horizontal table. Block A of mass 0.20 kg and block B of mass 0.30 kg are connected in series by two light strings to a fixed peg O. A and B are 0.15 m and 0.30 m from O respectively. Both blocks rotate about O with a constant angular velocity of 6.0 rad s$^{-1}$, and the two strings stay in a straight line.',
   [P(2, 3, r'分別寫出作用於 A 和 B 的水平力及其方向。', r'State the horizontal forces acting on A and on B, and their directions.',
      r'A：繩 OA 的張力（指向 O）及繩 AB 的張力（背離 O） \quad 1\\ B：只有繩 AB 的張力（指向 O） \quad 1',
      r'A: tension in OA (towards O) and tension in AB (away from O) \quad 1\\ B: tension in AB only (towards O) \quad 1', '1+1'),
    P(2, 3, r'求繩 AB 的張力。', r'Find the tension in string AB.',
      r'$T_{AB}=m_Br_B\omega^2=0.30\times0.30\times6.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(TAB7),
      r'$T_{AB}=m_Br_B\omega^2=0.30\times0.30\times6.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(TAB7), '1M+1A'),
    P(2, 3, r'求繩 OA 的張力。', r'Find the tension in string OA.',
      r'$T_{OA}-T_{AB}=m_Ar_A\omega^2$ \quad 1M\\ $T_{OA}=%s+0.20\times0.15\times6.0^2=%s$ N \quad 1A' % (sf(TAB7), sf(TOA7)),
      r'$T_{OA}-T_{AB}=m_Ar_A\omega^2$ \quad 1M\\ $T_{OA}=%s+0.20\times0.15\times6.0^2=%s$ N \quad 1A' % (sf(TAB7), sf(TOA7)), '1M+1A'),
    P(1, 2, r'兩條繩能承受的最大張力相同。若角速度慢慢增加，哪一條繩會先斷？', r'The two strings can withstand the same maximum tension. If the angular velocity increases slowly, which string breaks first?',
      r'繩 OA（它的張力總是較大） \quad 1', r'String OA (its tension is always larger) \quad 1', '1')],
   fig_zh=rod2('zh', '0.15 m', '0.30 m'), fig_en=rod2('en', '0.15 m', '0.30 m'), cap_zh='圖 1', cap_en='Figure 1')

m8, L8, v8 = 500, 8.0, 4.0
T8 = m8 * (G + v8 ** 2 / L8)
SQ(2, 'source', r'一個質量為 500 kg 的拆樓鐵球以一條長 8.0 m 的鋼纜懸掛，在豎直平面上擺動。圖 1 顯示鐵球經過最低點的一刻，此時速率為 4.0 m s$^{-1}$。鋼纜的質量可略去不計。',
   r'A wrecking ball of mass 500 kg hangs from a steel cable of length 8.0 m and swings in a vertical plane. Figure 1 shows the ball at the instant it passes through the lowest point, where its speed is 4.0 m s$^{-1}$. The mass of the cable is negligible.',
   [P(2, 3, r'寫出在最低點時作用於鐵球的力，並說明向心力由甚麼提供。', r'State the forces acting on the ball at the lowest point and explain what provides the centripetal force.',
      r'重量（向下）及鋼纜的張力（向上） \quad 1\\ 張力與重量的合力（$T-mg$，向上指向懸點）提供向心力 \quad 1',
      r'Weight (down) and tension in the cable (up) \quad 1\\ The resultant of the tension and the weight ($T-mg$, upwards towards the point of suspension) provides the centripetal force \quad 1', '1+1'),
    P(2, 3, r'求此時鋼纜的張力。', r'Find the tension in the cable at this instant.',
      r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=500\left(9.81+\dfrac{4.0^2}{8.0}\right)=%s$ N \quad 1A' % sci(T8),
      r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=500\left(9.81+\dfrac{4.0^2}{8.0}\right)=%s$ N \quad 1A' % sci(T8), '1M+1A'),
    P(2, 3, r'解釋為何鋼纜在鐵球經過最低點時最容易斷。', r'Explain why the cable is most likely to break when the ball passes through the lowest point.',
      r'鐵球在最低點的速率最大，所需的向心力 $\dfrac{mv^2}{r}$ 最大； \quad 1\\ 而且在最低點重量完全向下（背離懸點），張力要同時抵銷整個重量，所以張力最大。 \quad 1',
      r'The speed of the ball is greatest at the lowest point, so the centripetal force needed $\dfrac{mv^2}{r}$ is greatest; \quad 1\\ also, at the lowest point the whole weight acts away from the point of suspension, so the tension must also overcome the whole weight. Hence the tension is largest there. \quad 1', '1+1')],
   fig_zh=wreck('zh'), fig_en=wreck('en'), cap_zh='圖 1', cap_en='Figure 1')

r9, th9 = 500, 6.0
v9q = math.sqrt(r9 * G * math.tan(rad(th9)))
SQ(2, 'source', r'一段鐵路彎軌的路軌傾斜了 $\theta$ 角，彎軌半徑為 $r$。圖 1 為火車車廂的橫截面，圓心在左方。當火車以某「設計速率」$v$ 行駛時，路軌不需對輪緣施加任何側向力。',
   r'The track on a curved section of railway is banked at an angle $\theta$, and the radius of the curve is $r$. Figure 1 shows the cross-section of a train carriage; the centre of the curve is on the left. When the train travels at a certain "design speed" $v$, the rails need not exert any sideways force on the wheel flanges.',
   [P(2, 0, r'在圖 1 中畫出並標示火車以設計速率行駛時作用於車廂的力。', r'In Figure 1, draw and label the forces acting on the carriage when the train travels at the design speed.',
      r'重量（豎直向下） \quad 1\\ 路軌的正向反作用力，垂直於路軌平面 \quad 1', r'Weight (vertically downwards) \quad 1\\ Normal reaction from the track, perpendicular to the plane of the track \quad 1', '1+1'),
    P(2, 4, r'證明 $v^2=rg\tan\theta$。', r'Show that $v^2=rg\tan\theta$.',
      r'豎直：$R\cos\theta=mg$；水平：$R\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\ 相除：$\tan\theta=\dfrac{v^2}{rg}$，即 $v^2=rg\tan\theta$ \quad 1',
      r'Vertically: $R\cos\theta=mg$; horizontally: $R\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\ Dividing: $\tan\theta=\dfrac{v^2}{rg}$, i.e. $v^2=rg\tan\theta$ \quad 1', '1M+1'),
    P(1, 2, r'若 $r=500$ m，$\theta=6.0^\circ$，求設計速率。', r'If $r=500$ m and $\theta=6.0^\circ$, find the design speed.',
      r'$v=\sqrt{500\times9.81\times\tan6.0^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v9q), r'$v=\sqrt{500\times9.81\times\tan6.0^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v9q), '1A'),
    P(2, 3, r'若火車以高於設計速率的速率駛過彎軌，哪一條路軌會對輪緣施加側向力？這力沿哪一個方向？', r'If the train travels round the curve faster than the design speed, which rail exerts a sideways force on the wheel flanges? In which direction does this force act?',
      r'外路軌 \quad 1\\ 向內（指向圓心／沿路軌平面向下），補足所需額外的向心力 \quad 1',
      r'The outer rail \quad 1\\ Inwards (towards the centre / down the plane of the track), supplying the extra centripetal force needed \quad 1', '1+1')],
   fig_zh=bank('zh', 14, body='train'), fig_en=bank('en', 14, body='train'), cap_zh='圖 1', cap_en='Figure 1')

m10, r10, F10 = 0.50, 1.2, 6.0
v10 = math.sqrt(F10 * r10 / m10)
P10 = 2 * pi * r10 / v10
SQ(1, 'source', r'圖 1 為光滑冰面上一塊冰壺的俯視圖。冰壺的質量為 0.50 kg，以一個彈簧秤繫於固定點 O，在冰面上作半徑 1.2 m 的勻速圓周運動。彈簧秤的讀數為 6.0 N。（彈簧秤和繩的質量可略去不計。）',
   r'Figure 1 shows the top view of a small curling stone on smooth ice. The stone has a mass of 0.50 kg and is attached through a spring balance to a fixed point O. It moves on the ice in uniform circular motion of radius 1.2 m. The reading of the spring balance is 6.0 N. (The masses of the spring balance and the string are negligible.)',
   [P(1, 2, r'哪一個力提供冰壺所需的向心力？', r'Which force provides the centripetal force needed by the stone?',
      r'彈簧秤（繩）的拉力（張力） \quad 1', r'The pull (tension) from the spring balance (string) \quad 1', '1'),
    P(2, 3, r'求冰壺的速率。', r'Find the speed of the stone.',
      r'$6.0=\dfrac{0.50v^2}{1.2}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v10), r'$6.0=\dfrac{0.50v^2}{1.2}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v10), '1M+1A'),
    P(2, 3, r'求冰壺轉一圈所需的時間。', r'Find the time taken for the stone to make one revolution.',
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.2)}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sf(v10), sf(P10)), r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.2)}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sf(v10), sf(P10)), '1M+1A')],
   fig_zh=puck('zh', '冰壺'), fig_en=puck('en', 'stone'), cap_zh='圖 1', cap_en='Figure 1')

m11q, r11q, T11q = 50, 1.2, 1.5
w11q = 2 * pi / T11q
F11q = m11q * r11q * w11q ** 2
SQ(1, 'source', r'在一個花式溜冰動作中，男溜冰員站在原地轉動，拉着女溜冰員的手，使她在冰面上繞他作勻速圓周運動。女溜冰員的質量為 50 kg，她作半徑 1.2 m 的圓周運動，每 1.5 s 轉一圈。冰面的摩擦可略去不計，男溜冰員的手臂保持水平。',
   r'In a figure skating move, a male skater spins on the spot holding the hand of a female skater, making her move in uniform circular motion round him on the ice. The female skater has a mass of 50 kg and moves in a circle of radius 1.2 m, making one revolution every 1.5 s. Friction from the ice is negligible and the male skater’s arm stays horizontal.',
   [P(2, 3, r'寫出作用於女溜冰員的所有力，並指出哪一個力提供她所需的向心力。', r'State all the forces acting on the female skater, and identify which force provides the centripetal force she needs.',
      r'重量、冰面的正向反作用力、男溜冰員的拉力 \quad 1\\ 男溜冰員的拉力（水平指向圓心）提供向心力 \quad 1',
      r'Weight, normal reaction from the ice, pull from the male skater \quad 1\\ The pull from the male skater (horizontal, towards the centre) provides the centripetal force \quad 1', '1+1'),
    P(1, 2, r'求女溜冰員的角速度。', r'Find the angular velocity of the female skater.',
      r'$\omega=\dfrac{2\pi}{1.5}=%s$ rad s$^{-1}$ \quad 1A' % sf(w11q), r'$\omega=\dfrac{2\pi}{1.5}=%s$ rad s$^{-1}$ \quad 1A' % sf(w11q), '1A'),
    P(2, 3, r'求男溜冰員對她的拉力。', r'Find the pull of the male skater on her.',
      r'$F=mr\omega^2=50\times1.2\times%s^2$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(w11q), sci(F11q)), r'$F=mr\omega^2=50\times1.2\times%s^2$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(w11q), sci(F11q)), '1M+1A')])

m12, r12q, f12 = 0.30, 0.20, 0.54
w12a = math.sqrt(f12 / (m12 * r12q))
T12b = m12 * r12q * 5.0 ** 2 - f12
SQ(3, 'source', r'一個質量為 0.30 kg 的方塊放在粗糙的水平轉盤上，與轉軸相距 0.20 m，並以一條水平輕繩繫於轉軸，如圖 1 所示。轉盤對方塊最多只能提供 0.54 N 的摩擦力。開始時繩剛好拉直但沒有張力。轉盤的角速度由零開始慢慢增加。',
   r'A block of mass 0.30 kg rests on a rough horizontal turntable, 0.20 m from the axis, and is tied to the axis by a horizontal light string, as shown in Figure 1. The turntable can provide a friction of at most 0.54 N on the block. Initially the string is just straight with no tension. The angular velocity of the turntable increases slowly from zero.',
   [P(1, 2, r'角速度很小時，哪一個力提供方塊所需的向心力？', r'When the angular velocity is small, which force provides the centripetal force needed by the block?',
      r'轉盤對方塊的摩擦力（繩沒有張力） \quad 1', r'The friction from the turntable on the block (the string has no tension) \quad 1', '1'),
    P(2, 3, r'求繩開始有張力時的角速度。', r'Find the angular velocity at which the string starts to have tension.',
      r'$0.54=0.30\times0.20\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w12a, 2), r'$0.54=0.30\times0.20\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w12a, 2), '1M+1A'),
    P(2, 3, r'求角速度為 5.0 rad s$^{-1}$ 時繩的張力。', r'Find the tension in the string when the angular velocity is 5.0 rad s$^{-1}$.',
      r'$T+0.54=0.30\times0.20\times5.0^2=%s$ \quad 1M\\ $T=%s$ N \quad 1A' % (sf(m12 * r12q * 25, 2), sf(T12b, 2)), r'$T+0.54=0.30\times0.20\times5.0^2=%s$ \quad 1M\\ $T=%s$ N \quad 1A' % (sf(m12 * r12q * 25, 2), sf(T12b, 2)), '1M+1A'),
    P(2, 3, r'描述角速度由 0 增至 5.0 rad s$^{-1}$ 期間，摩擦力和繩的張力如何變化。', r'Describe how the friction and the tension in the string vary as the angular velocity increases from 0 to 5.0 rad s$^{-1}$.',
      r'$\omega<%s$ rad s$^{-1}$：摩擦力隨 $\omega^2$ 增加，張力為零 \quad 1\\ $\omega>%s$ rad s$^{-1}$：摩擦力保持在最大值 0.54 N，張力由零起增加（$T=0.060\omega^2-0.54$） \quad 1' % (sf(w12a, 2), sf(w12a, 2)),
      r'$\omega<%s$ rad s$^{-1}$: friction increases with $\omega^2$ and the tension is zero \quad 1\\ $\omega>%s$ rad s$^{-1}$: friction stays at its maximum 0.54 N and the tension increases from zero ($T=0.060\omega^2-0.54$) \quad 1' % (sf(w12a, 2), sf(w12a, 2)), '1+1')],
   fig_zh=turnside('zh', '0.20 m', string=True), fig_en=turnside('en', '0.20 m', string=True), cap_zh='圖 1', cap_en='Figure 1')

m13, r13q, v13 = 0.010, 0.15, 0.60
Fh13 = m13 * v13 ** 2 / r13q
Fv13 = m13 * G
R13 = math.hypot(Fh13, Fv13)
ang13 = math.degrees(math.atan(Fh13 / Fv13))
SQ(2, 'source', r'一粒質量為 0.010 kg 的珠子穿在一個固定的光滑水平鐵線圈上，沿鐵線圈以恆速率 0.60 m s$^{-1}$ 作半徑 0.15 m 的圓周運動，如圖 1 所示，O 為圓心。',
   r'A bead of mass 0.010 kg is threaded on a fixed smooth horizontal wire ring. It moves along the ring in a circle of radius 0.15 m with a constant speed of 0.60 m s$^{-1}$, as shown in Figure 1; O is the centre.',
   [P(1, 2, r'寫出作用於珠子的力。', r'State the forces acting on the bead.',
      r'重量及鐵線對珠子的正向反作用力（只有這兩個） \quad 1', r'Weight and the normal reaction from the wire on the bead (these two only) \quad 1', '1'),
    P(2, 3, r'求鐵線對珠子的正向反作用力的水平分量。', r'Find the horizontal component of the normal reaction from the wire on the bead.',
      r'水平分量提供向心力：$\dfrac{mv^2}{r}=\dfrac{0.010\times0.60^2}{0.15}$ \quad 1M\\ $=%s$ N（指向 O） \quad 1A' % sf(Fh13, 2),
      r'The horizontal component provides the centripetal force: $\dfrac{mv^2}{r}=\dfrac{0.010\times0.60^2}{0.15}$ \quad 1M\\ $=%s$ N (towards O) \quad 1A' % sf(Fh13, 2), '1M+1A'),
    P(3, 4, r'求正向反作用力的量值及它與豎直線所成的角度。', r'Find the magnitude of the normal reaction and the angle it makes with the vertical.',
      r'豎直分量 $=mg=%s$ N \quad 1A\\ $R=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\ $\tan\phi=\dfrac{%s}{%s}$，$\phi=%s^\circ$ \quad 1A' % (sf(Fv13), sf(Fh13, 2), sf(Fv13), sf(R13), sf(Fh13, 2), sf(Fv13), sf(ang13)),
      r'Vertical component $=mg=%s$ N \quad 1A\\ $R=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\ $\tan\phi=\dfrac{%s}{%s}$, $\phi=%s^\circ$ \quad 1A' % (sf(Fv13), sf(Fh13, 2), sf(Fv13), sf(R13), sf(Fh13, 2), sf(Fv13), sf(ang13)), '3A')],
   fig_zh=bead('zh', '0.15 m', axis=False), fig_en=bead('en', '0.15 m', axis=False), cap_zh='圖 1', cap_en='Figure 1')

m14, r14, v14 = 0.50, 0.40, 0.80
F14 = m14 * v14 ** 2 / r14
SQ(2, 'source', r'一列質量為 0.50 kg 的玩具火車以恆速率 0.80 m s$^{-1}$ 駛過一段水平（沒有傾斜）的彎軌，彎軌半徑為 0.40 m。圖 1 為火車的正視圖，圓心在左方。',
   r'A toy train of mass 0.50 kg travels with a constant speed of 0.80 m s$^{-1}$ round a horizontal (unbanked) curved track of radius 0.40 m. Figure 1 shows the front view of the train; the centre of the curve is on the left.',
   [P(2, 3, r'哪一條路軌對車輪的輪緣施加側向力？這力沿哪一個方向？', r'Which rail exerts a sideways force on the wheel flanges? In which direction does this force act?',
      r'外路軌 \quad 1\\ 水平指向圓心（向左） \quad 1', r'The outer rail \quad 1\\ Horizontally towards the centre (to the left) \quad 1', '1+1'),
    P(2, 3, r'求這側向力的量值。', r'Find the magnitude of this sideways force.',
      r'$F=\dfrac{mv^2}{r}=\dfrac{0.50\times0.80^2}{0.40}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(F14, 2), r'$F=\dfrac{mv^2}{r}=\dfrac{0.50\times0.80^2}{0.40}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(F14, 2), '1M+1A'),
    P(2, 3, r'解釋把彎軌傾斜（外路軌較高）如何可減少路軌對輪緣的側向力。', r'Explain how banking the track (outer rail higher) can reduce the sideways force on the flanges.',
      r'路軌傾斜時，路軌的正向反作用力也傾斜，有一個水平分量指向圓心， \quad 1\\ 這分量提供部分（或全部）向心力，所以輪緣所需的側向力減少。 \quad 1',
      r'When the track is banked, the normal reaction from the track is tilted and has a horizontal component towards the centre. \quad 1\\ This component provides part (or all) of the centripetal force, so less sideways force is needed on the flanges. \quad 1', '1+1')],
   fig_zh=rails('zh'), fig_en=rails('en'), cap_zh='圖 1', cap_en='Figure 1')

m15, th15q = 1000, 15
R15 = m15 * G / math.cos(rad(th15q))
SQ(2, 'source', r'一輛汽車以設計速率駛過一條光滑的傾斜彎道，路面與水平成 $15^\circ$。一名學生畫出汽車的受力圖，如圖 1 所示。',
   r'A car travels at the design speed round a smooth banked bend; the road is at $15^\circ$ to the horizontal. A student draws the free-body diagram of the car, as shown in Figure 1.',
   [P(2, 3, r'指出學生的受力圖中的兩個錯處。', r'Point out two mistakes in the student’s free-body diagram.',
      r'「向心力」不是額外的一個力，不應另外畫出（它是 $R$ 和 $W$ 的合力） \quad 1\\ 「離心力」並不存在（沒有物體施加這力），不應畫出 \quad 1',
      r'The "centripetal force" is not an extra force and should not be drawn separately (it is the resultant of $R$ and $W$) \quad 1\\ The "centrifugal force" does not exist (no object exerts it) and should not be drawn \quad 1', '1+1'),
    P(2, 3, r'哪個力（或分量）提供汽車所需的向心力？', r'Which force (or component) provides the centripetal force needed by the car?',
      r'只有 $W$ 和 $R$ 兩個力， \quad 1\\ $R$ 的水平分量（$R\sin15^\circ$，指向圓心）提供向心力 \quad 1',
      r'Only the two forces $W$ and $R$ act, \quad 1\\ and the horizontal component of $R$ ($R\sin15^\circ$, towards the centre) provides the centripetal force \quad 1', '1+1'),
    P(2, 3, r'汽車的質量為 1000 kg，求路面對汽車的正向反作用力 $R$。', r'The mass of the car is 1000 kg. Find the normal reaction $R$ from the road on the car.',
      r'$R\cos15^\circ=mg$ \quad 1M\\ $R=\dfrac{1000\times9.81}{\cos15^\circ}=%s$ N \quad 1A' % sci(R15),
      r'$R\cos15^\circ=mg$ \quad 1M\\ $R=\dfrac{1000\times9.81}{\cos15^\circ}=%s$ N \quad 1A' % sci(R15), '1M+1A')],
   fig_zh=bank('zh', 15, thlab='$15^\\circ$', wrong=True), fig_en=bank('en', 15, thlab='$15^\\circ$', wrong=True), cap_zh='圖 1', cap_en='Figure 1')

m16, r16, w16 = 55, 2.0, 2.5
N16 = m16 * r16 * w16 ** 2
SQ(2, 'source', r'圖 1 為遊樂場「轉筒」機動遊戲的豎直剖面圖。半徑為 2.0 m 的轉筒繞豎直軸以 2.5 rad s$^{-1}$ 的恆角速度轉動，然後地台降下。一名質量為 55 kg 的乘客 X 背貼筒壁，隨轉筒轉動而沒有滑下。',
   r'Figure 1 shows a vertical section of a "rotor" ride in a fairground. The drum of radius 2.0 m rotates about a vertical axis with a constant angular velocity of 2.5 rad s$^{-1}$, and then the floor is lowered. A passenger X of mass 55 kg rests with his back against the wall and rotates with the drum without sliding down.',
   [P(2, 0, r'在圖 1 中畫出並標示作用於乘客的所有力。', r'In Figure 1, draw and label all the forces acting on the passenger.',
      r'重量（向下）、筒壁的摩擦力（向上） \quad 1\\ 筒壁的正向反作用力，水平指向轉軸 \quad 1',
      r'Weight (down), friction from the wall (up) \quad 1\\ Normal reaction from the wall, horizontally towards the axis \quad 1', '1+1'),
    P(2, 3, r'求筒壁對乘客的正向反作用力及摩擦力。', r'Find the normal reaction and the friction from the wall on the passenger.',
      r'$R=mr\omega^2=55\times2.0\times2.5^2=%s$ N \quad 1A\\ $f=mg=55\times9.81=%s$ N \quad 1A' % (sf(N16), sf(m16 * G)),
      r'$R=mr\omega^2=55\times2.0\times2.5^2=%s$ N \quad 1A\\ $f=mg=55\times9.81=%s$ N \quad 1A' % (sf(N16), sf(m16 * G)), '1A+1A'),
    P(2, 3, r'若轉筒轉得更快，正向反作用力和摩擦力會怎樣改變？解釋你的答案。', r'If the drum rotates faster, how will the normal reaction and the friction change? Explain your answer.',
      r'正向反作用力增加，因為它提供向心力 $mr\omega^2$，隨 $\omega$ 增加 \quad 1\\ 摩擦力不變，因為乘客沒有豎直加速度，摩擦力仍等於重量 \quad 1',
      r'The normal reaction increases, because it provides the centripetal force $mr\omega^2$, which increases with $\omega$ \quad 1\\ The friction is unchanged, because the passenger has no vertical acceleration and the friction still equals the weight \quad 1', '1+1')],
   fig_zh=rotor('zh'), fig_en=rotor('en'), cap_zh='圖 1', cap_en='Figure 1')

m17, D17, r17q, k17 = 700, 3500, 80, 1.2
N17 = m17 * G + D17
v17a = math.sqrt(k17 * N17 * r17q / m17)
v17b = math.sqrt(k17 * m17 * G * r17q / m17)
SQ(3, 'source', r'一輛質量為 700 kg 的賽車裝有尾翼。賽車高速行駛時，空氣對尾翼產生 3500 N 的豎直向下的「下壓力」。賽車在水平路面上駛過半徑 80 m 的彎道。路面對輪胎可提供的最大側向摩擦力是路面對賽車的正向反作用力的 1.2 倍。',
   r'A racing car of mass 700 kg has a rear wing. When the car travels at high speed, the air exerts a vertically downward "downforce" of 3500 N on the wing. The car travels round a bend of radius 80 m on a horizontal road. The maximum sideways friction the road can provide on the tyres is 1.2 times the normal reaction from the road on the car.',
   [P(1, 2, r'哪一個力提供賽車所需的向心力？', r'Which force provides the centripetal force needed by the car?',
      r'路面對輪胎的側向摩擦力 \quad 1', r'The sideways friction from the road on the tyres \quad 1', '1'),
    P(3, 4, r'假設下壓力保持 3500 N，求賽車能安全駛過彎道的最高速率。', r'Assuming the downforce stays at 3500 N, find the maximum speed at which the car can travel round the bend safely.',
      r'$R=mg+3500=%s$ N \quad 1A\\ $f_{\max}=1.2R=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{\dfrac{1.2\times%s\times80}{700}}=%s$ m s$^{-1}$ \quad 1A' % (sci(N17), sci(N17), sf(v17a)),
      r'$R=mg+3500=%s$ N \quad 1A\\ $f_{\max}=1.2R=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{\dfrac{1.2\times%s\times80}{700}}=%s$ m s$^{-1}$ \quad 1A' % (sci(N17), sci(N17), sf(v17a)), '1A+1M+1A'),
    P(2, 3, r'解釋為何下壓力能令賽車以較高速率轉彎，並求沒有下壓力時的最高速率。', r'Explain why the downforce allows the car to turn at a higher speed, and find the maximum speed without the downforce.',
      r'下壓力令正向反作用力增加，路面可提供的最大摩擦力（即最大向心力）亦增加。 \quad 1\\ 沒有下壓力：$v=\sqrt{1.2\times9.81\times80}=%s$ m s$^{-1}$ \quad 1A' % sf(v17b),
      r'The downforce increases the normal reaction, so the maximum friction (i.e. the maximum centripetal force) the road can provide also increases. \quad 1\\ Without downforce: $v=\sqrt{1.2\times9.81\times80}=%s$ m s$^{-1}$ \quad 1A' % sf(v17b), '1+1A')])

vs18 = [1.0, 2.0, 3.0, 4.0]
m18, r18 = 0.20, 0.50
Ts18 = [m18 * v ** 2 / r18 for v in vs18]
SQ(1, 'source', r'一個小球以輕繩繫於光滑水平桌面上的固定點，在桌面上作半徑 0.50 m 的勻速圓周運動。一名學生用感應器量度小球在不同速率 $v$ 時繩的張力 $T$，結果如下表所示。',
   r'A small ball tied by a light string to a fixed point on a smooth horizontal table moves on the table in uniform circular motion of radius 0.50 m. A student uses a sensor to measure the tension $T$ in the string at different speeds $v$ of the ball. The results are shown in the table.',
   [P(1, 2, r'哪一個力提供小球所需的向心力？', r'Which force provides the centripetal force needed by the ball?',
      r'繩的張力 \quad 1', r'The tension in the string \quad 1', '1'),
    P(2, 3, r'利用表中數據，說明 $T$ 與 $v^2$ 成正比。', r'Using the data in the table, show that $T$ is directly proportional to $v^2$.',
      r'計算 $\dfrac{T}{v^2}$：各組都等於 %s kg m$^{-1}$ \quad 1\\ 比值不變，所以 $T\propto v^2$ \quad 1' % sf(m18 / r18, 2),
      r'Calculate $\dfrac{T}{v^2}$: it is %s kg m$^{-1}$ for every set \quad 1\\ The ratio is constant, so $T\propto v^2$ \quad 1' % sf(m18 / r18, 2), '1+1'),
    P(1, 2, r'預測小球以 5.0 m s$^{-1}$ 運動時繩的張力。', r'Predict the tension in the string when the ball moves at 5.0 m s$^{-1}$.',
      r'$T=%s\times5.0^2=%s$ N \quad 1A' % (sf(m18 / r18, 2), sf(m18 / r18 * 25, 2)), r'$T=%s\times5.0^2=%s$ N \quad 1A' % (sf(m18 / r18, 2), sf(m18 / r18 * 25, 2)), '1A'),
    P(1, 2, r'由 (b) 的比值求小球的質量。', r'Use the ratio in (b) to find the mass of the ball.',
      r'$\dfrac{T}{v^2}=\dfrac{m}{r}$，$m=%s\times0.50=%s$ kg \quad 1A' % (sf(m18 / r18, 2), sf(m18, 2)), r'$\dfrac{T}{v^2}=\dfrac{m}{r}$, $m=%s\times0.50=%s$ kg \quad 1A' % (sf(m18 / r18, 2), sf(m18, 2)), '1A')],
   fig_zh=tab([['$v$ / m s$^{-1}$'] + [sf(v, 2) for v in vs18], ['$T$ / N'] + [sf(t, 2) for t in Ts18]], '|c|c|c|c|c|'),
   fig_en=tab([['$v$ / m s$^{-1}$'] + [sf(v, 2) for v in vs18], ['$T$ / N'] + [sf(t, 2) for t in Ts18]], '|c|c|c|c|c|'))

m19q, r19q, P19 = 25, 1.8, 4.0
w19q = 2 * pi / P19
F19 = m19q * r19q * w19q ** 2
SQ(1, 'source', r'遊樂場的一個水平轉盤每 4.0 s 轉一圈。一名質量為 25 kg 的小孩站在轉盤上，與轉軸相距 1.8 m，手握着轉盤上的欄杆。轉盤表面濕滑，摩擦力可略去不計。',
   r'A horizontal roundabout in a playground makes one revolution every 4.0 s. A child of mass 25 kg stands on it, 1.8 m from the axis, holding a rail on the roundabout. The surface of the roundabout is wet and friction is negligible.',
   [P(1, 2, r'求轉盤的角速度。', r'Find the angular velocity of the roundabout.',
      r'$\omega=\dfrac{2\pi}{4.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(w19q), r'$\omega=\dfrac{2\pi}{4.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(w19q), '1A'),
    P(2, 3, r'欄杆對小孩的手施加多大的水平力？這力沿哪一個方向？', r'What horizontal force does the rail exert on the child’s hand? In which direction does it act?',
      r'$F=mr\omega^2=25\times1.8\times%s^2=%s$ N \quad 1A\\ 水平指向轉軸 \quad 1' % (sf(w19q), sf(F19)),
      r'$F=mr\omega^2=25\times1.8\times%s^2=%s$ N \quad 1A\\ Horizontally towards the axis \quad 1' % (sf(w19q), sf(F19)), '1A+1'),
    P(2, 3, r'小孩走到與轉軸相距 0.60 m 的位置，轉盤的周期不變。所需的水平力變為多少？', r'The child walks to a position 0.60 m from the axis and the period of the roundabout is unchanged. What horizontal force is now needed?',
      r'$\omega$ 不變，$F\propto r$ \quad 1M\\ $F=%s\times\dfrac{0.60}{1.8}=%s$ N \quad 1A' % (sf(F19), sf(F19 / 3)), r'$\omega$ is unchanged, so $F\propto r$ \quad 1M\\ $F=%s\times\dfrac{0.60}{1.8}=%s$ N \quad 1A' % (sf(F19), sf(F19 / 3)), '1M+1A')])

hs20 = [0.20, 0.40, 0.60, 0.80]
Ps20 = [2 * pi * math.sqrt(h / G) for h in hs20]
P2s20 = [float(sf(p)) ** 2 for p in Ps20]
k20 = sum(P2s20[i] * hs20[i] for i in range(4)) / sum(h * h for h in hs20)
g20 = 4 * pi ** 2 / float(sf(k20))
SQ(3, 'source', r'一名學生研究錐擺。擺錘以輕繩懸掛於固定點 O，在水平面上作勻速圓周運動。$h$ 是 O 與圓周所在平面之間的豎直距離，$T$ 是擺錘轉一圈所需的時間。學生改變擺錘的速率，量得下表的數據。',
   r'A student investigates a conical pendulum. The bob hangs from a fixed point O by a light string and moves in uniform circular motion in a horizontal plane. $h$ is the vertical distance between O and the plane of the circle, and $T$ is the time for the bob to make one revolution. The student changes the speed of the bob and obtains the data in the table.',
   [P(3, 5, r'設繩與豎直線成 $\theta$，圓周半徑為 $r$。利用作用於擺錘的力，證明 $T=2\pi\sqrt{\dfrac{h}{g}}$。', r'Let the string make an angle $\theta$ with the vertical and let the radius of the circle be $r$. By considering the forces on the bob, show that $T=2\pi\sqrt{\dfrac{h}{g}}$.',
      r'張力 $F$：$F\cos\theta=mg$，$F\sin\theta=mr\omega^2$ $\Rightarrow$ $\tan\theta=\dfrac{r\omega^2}{g}$ \quad 1M\\ 由幾何，$\tan\theta=\dfrac{r}{h}$，所以 $\omega^2=\dfrac{g}{h}$ \quad 1M\\ $T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1',
      r'Tension $F$: $F\cos\theta=mg$, $F\sin\theta=mr\omega^2$ $\Rightarrow$ $\tan\theta=\dfrac{r\omega^2}{g}$ \quad 1M\\ From geometry, $\tan\theta=\dfrac{r}{h}$, so $\omega^2=\dfrac{g}{h}$ \quad 1M\\ $T=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1', '2M+1'),
    P(3, 5, r'利用表中數據求 $g$ 的值。', r'Use the data in the table to find the value of $g$.',
      r'$T^2=\dfrac{4\pi^2}{g}h$，計算 $T^2$：%s s$^2$ \quad 1M\\ $\dfrac{T^2}{h}$ 約為 %s s$^2$ m$^{-1}$（或 $T^2$ 對 $h$ 線圖的斜率） \quad 1M\\ $g=\dfrac{4\pi^2}{%s}=%s$ m s$^{-2}$（接受 9.7 至 9.9） \quad 1A' % ('、'.join(sf(x) for x in P2s20), sf(k20), sf(k20), sf(g20)),
      r'$T^2=\dfrac{4\pi^2}{g}h$; calculate $T^2$: %s s$^2$ \quad 1M\\ $\dfrac{T^2}{h}$ is about %s s$^2$ m$^{-1}$ (or the slope of the graph of $T^2$ against $h$) \quad 1M\\ $g=\dfrac{4\pi^2}{%s}=%s$ m s$^{-2}$ (accept 9.7 to 9.9) \quad 1A' % (', '.join(sf(x) for x in P2s20), sf(k20), sf(k20), sf(g20)), '2M+1A'),
    P(1, 2, r'寫出一個能提高 $T$ 的量度準確度的方法。', r'Suggest one way to improve the accuracy of the measurement of $T$.',
      r'量度多圈（例如 10 圈）所需的時間再除以圈數（或重複量度取平均值）。 \quad 1', r'Time several revolutions (e.g. 10) and divide by the number of revolutions (or repeat and take the average). \quad 1', '1')],
   fig_zh=tab([['$h$ / m'] + [sf(h, 2) for h in hs20], ['$T$ / s'] + [sf(p) for p in Ps20]], '|c|c|c|c|c|'),
   fig_en=tab([['$h$ / m'] + [sf(h, 2) for h in hs20], ['$T$ / s'] + [sf(p) for p in Ps20]], '|c|c|c|c|c|'))


# ======================================================================
# 短計算 S：acc 7、source 13
# ======================================================================
def ms(z, e):
    return z, e


a = 2.4 ** 2 / 0.030
S(1, 'acc', 2, 3, r'一個陀螺以恆角速度轉動，陀螺邊緣與轉軸相距 3.0 cm，邊緣的速率為 2.4 m s$^{-1}$。求陀螺邊緣的向心加速度。',
  r'A spinning top rotates with constant angular velocity. Its rim is 3.0 cm from the axis and the speed of the rim is 2.4 m s$^{-1}$. Find the centripetal acceleration of the rim.',
  r'$a=\dfrac{v^2}{r}=\dfrac{2.4^2}{0.030}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a), r'$a=\dfrac{v^2}{r}=\dfrac{2.4^2}{0.030}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a))

a = 1.2 * 1.5 ** 2
S(1, 'acc', 2, 3, r'遊樂場「旋轉咖啡杯」中，一名乘客與轉軸相距 1.2 m，以 1.5 rad s$^{-1}$ 的恆角速度轉動。求乘客的向心加速度。',
  r'In a "spinning teacup" ride, a passenger is 1.2 m from the axis and rotates with a constant angular velocity of 1.5 rad s$^{-1}$. Find the centripetal acceleration of the passenger.',
  r'$a=r\omega^2=1.2\times1.5^2$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a), r'$a=r\omega^2=1.2\times1.5^2$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a))

w = 1200 * 2 * pi / 60
a = 0.030 * w ** 2
S(2, 'acc', 3, 4, r'車床上一件圓柱形工件以每分鐘 1200 轉的轉速轉動，工件表面與轉軸相距 3.0 cm。求工件表面上一點的向心加速度。',
  r'A cylindrical workpiece on a lathe rotates at 1200 revolutions per minute. Its surface is 3.0 cm from the axis. Find the centripetal acceleration of a point on the surface of the workpiece.',
  r'$\omega=\dfrac{1200\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $a=r\omega^2=0.030\times%s^2$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(w), sf(w), sf(a)),
  r'$\omega=\dfrac{1200\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $a=r\omega^2=0.030\times%s^2$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(w), sf(w), sf(a)))

v = math.sqrt(3.0 * 50)
S(2, 'acc', 2, 3, r'一輛汽車以恆速率駛過一個半徑 50 m 的水平彎道，它的向心加速度為 3.0 m s$^{-2}$。求汽車的速率。',
  r'A car travels with constant speed round a horizontal bend of radius 50 m. Its centripetal acceleration is 3.0 m s$^{-2}$. Find the speed of the car.',
  r'$3.0=\dfrac{v^2}{50}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v), r'$3.0=\dfrac{v^2}{50}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v))

w = math.sqrt(8.0 / 2.0)
S(2, 'acc', 3, 4, r'一件物體作半徑 2.0 m 的勻速圓周運動，向心加速度為 8.0 m s$^{-2}$。求物體轉一圈所需的時間。',
  r'An object moves in uniform circular motion of radius 2.0 m with a centripetal acceleration of 8.0 m s$^{-2}$. Find the time taken for the object to make one revolution.',
  r'$8.0=2.0\,\omega^2$，$\omega=%s$ rad s$^{-1}$ \quad 1M+1A\\ $T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(w, 2), sf(2 * pi / w)),
  r'$8.0=2.0\,\omega^2$, $\omega=%s$ rad s$^{-1}$ \quad 1M+1A\\ $T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(w, 2), sf(2 * pi / w)))

t = pi * 1.0 / 5.0
aav = 10 / t
S(3, 'acc', 3, 4, r'一件物體以恆速率 5.0 m s$^{-1}$ 作半徑 1.0 m 的勻速圓周運動。求物體轉半圈期間的平均加速度的量值，並與它的向心加速度比較。',
  r'An object moves in uniform circular motion of radius 1.0 m with a constant speed of 5.0 m s$^{-1}$. Find the magnitude of its average acceleration during half a revolution, and compare it with its centripetal acceleration.',
  r'時間 $t=\dfrac{\pi(1.0)}{5.0}=%s$ s；$|\Delta v|=5.0+5.0=10$ m s$^{-1}$ \quad 1M\\ 平均加速度 $=\dfrac{10}{%s}=%s$ m s$^{-2}$ \quad 1A\\ 向心加速度 $=\dfrac{5.0^2}{1.0}=%s$ m s$^{-2}$，平均加速度較小 \quad 1' % (sf(t), sf(t), sf(aav), sf(25.0)),
  r'Time $t=\dfrac{\pi(1.0)}{5.0}=%s$ s; $|\Delta v|=5.0+5.0=10$ m s$^{-1}$ \quad 1M\\ Average acceleration $=\dfrac{10}{%s}=%s$ m s$^{-2}$ \quad 1A\\ Centripetal acceleration $=\dfrac{5.0^2}{1.0}=%s$ m s$^{-2}$; the average acceleration is smaller \quad 1' % (sf(t), sf(t), sf(aav), sf(25.0)))

a = 300 ** 2 / 2000
S(2, 'acc', 2, 3, r'一架戰鬥機以 300 m s$^{-1}$ 沿半徑 2.0 km 的水平圓周轉彎。求戰鬥機的向心加速度，並以 $g$ 的倍數表示。（$g=9.81$ m s$^{-2}$）',
  r'A fighter jet turns in a horizontal circle of radius 2.0 km at 300 m s$^{-1}$. Find the centripetal acceleration of the jet and express it as a multiple of $g$. ($g=9.81$ m s$^{-2}$)',
  r'$a=\dfrac{300^2}{2000}=%s$ m s$^{-2}$ \quad 1A\\ $=\dfrac{%s}{9.81}g=%s\,g$ \quad 1A' % (sf(a), sf(a), sf(a / G)),
  r'$a=\dfrac{300^2}{2000}=%s$ m s$^{-2}$ \quad 1A\\ $=\dfrac{%s}{9.81}g=%s\,g$ \quad 1A' % (sf(a), sf(a), sf(a / G)))

T = 0.30 * 2.0 ** 2 / 0.80
S(1, 'source', 2, 3, r'一個質量為 0.30 kg 的小球以輕繩繫於光滑水平桌面上的固定點，以恆速率 2.0 m s$^{-1}$ 作半徑 0.80 m 的圓周運動。求繩的張力。',
  r'A small ball of mass 0.30 kg is tied by a light string to a fixed point on a smooth horizontal table. It moves in a circle of radius 0.80 m with a constant speed of 2.0 m s$^{-1}$. Find the tension in the string.',
  r'張力提供向心力：$T=\dfrac{mv^2}{r}=\dfrac{0.30\times2.0^2}{0.80}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(T),
  r'The tension provides the centripetal force: $T=\dfrac{mv^2}{r}=\dfrac{0.30\times2.0^2}{0.80}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(T))

f = 5.0 * 10 ** 2 / 25
S(1, 'source', 2, 3, r'一輛貨車以 10 m s$^{-1}$ 在水平路面上駛過一個半徑 25 m 的彎道。車斗地板上一個質量為 5.0 kg 的箱隨車轉彎而沒有滑動。求地板對箱的摩擦力。',
  r'A lorry travels round a bend of radius 25 m on a horizontal road at 10 m s$^{-1}$. A box of mass 5.0 kg on the floor of the lorry turns with the lorry without sliding. Find the friction from the floor on the box.',
  r'摩擦力提供向心力：$f=\dfrac{5.0\times10^2}{25}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f),
  r'Friction provides the centripetal force: $f=\dfrac{5.0\times10^2}{25}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f))

F = 0.15 * G * math.tan(rad(20))
S(2, 'source', 2, 3, r'一個質量為 0.15 kg 的擺錘作錐擺運動，繩與豎直線成 $20^\circ$。求作用於擺錘的向心力。',
  r'A bob of mass 0.15 kg moves as a conical pendulum with the string at $20^\circ$ to the vertical. Find the centripetal force acting on the bob.',
  r'$F_c=T\sin20^\circ$，$T\cos20^\circ=mg$ $\Rightarrow$ $F_c=mg\tan20^\circ$ \quad 1M\\ $=0.15\times9.81\times\tan20^\circ=%s$ N \quad 1A' % sf(F),
  r'$F_c=T\sin20^\circ$, $T\cos20^\circ=mg$ $\Rightarrow$ $F_c=mg\tan20^\circ$ \quad 1M\\ $=0.15\times9.81\times\tan20^\circ=%s$ N \quad 1A' % sf(F))

v = math.sqrt(0.20 * G * 0.50 / 0.025)
S(2, 'source', 3, 4, r'在一個向心力實驗中，一個質量為 25 g 的橡膠塞以穿過豎直玻璃管的繩繫着，繩的下端掛着 0.20 kg 的砝碼。橡膠塞在水平面上作半徑 0.50 m 的勻速圓周運動，砝碼保持靜止。假設繩水平，且繩與管之間沒有摩擦。求橡膠塞的速率。',
  r'In a centripetal force experiment, a rubber stopper of mass 25 g is tied to a string passing through a vertical glass tube, with hanging masses of 0.20 kg at the lower end of the string. The stopper moves in uniform circular motion of radius 0.50 m in a horizontal plane and the hanging masses stay at rest. Assume the string is horizontal and there is no friction between the string and the tube. Find the speed of the stopper.',
  r'張力 $=Mg=0.20\times9.81=%s$ N \quad 1M\\ $%s=\dfrac{0.025v^2}{0.50}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(0.2 * G), sf(0.2 * G), sf(v)),
  r'Tension $=Mg=0.20\times9.81=%s$ N \quad 1M\\ $%s=\dfrac{0.025v^2}{0.50}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(0.2 * G), sf(0.2 * G), sf(v)))

R = 60 * (G - 6.0 ** 2 / 12)
S(2, 'source', 3, 4, r'一名單車手連單車的總質量為 60 kg，以 6.0 m s$^{-1}$ 駛過路面一個駝峰的最高點，駝峰頂部可視為半徑 12 m 的豎直圓弧。求路面對單車的正向反作用力。',
  r'A cyclist and bicycle of total mass 60 kg pass over the highest point of a hump in the road at 6.0 m s$^{-1}$. The top of the hump can be regarded as a vertical circular arc of radius 12 m. Find the normal reaction from the road on the bicycle.',
  r'合力向下提供向心力：$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=60\left(9.81-\dfrac{6.0^2}{12}\right)$ \quad 1M\\ $=%s$ N \quad 1A' % sf(R),
  r'The net downward force provides the centripetal force: $mg-R=\dfrac{mv^2}{r}$ \quad 1M\\ $R=60\left(9.81-\dfrac{6.0^2}{12}\right)$ \quad 1M\\ $=%s$ N \quad 1A' % sf(R))

t = 20 ** 2 / (150 * G)
S(2, 'source', 3, 4, r'一條光滑的傾斜彎道的半徑為 150 m，設計速率為 20 m s$^{-1}$（以此速率行駛時，路面的正向反作用力剛好提供向心力）。求路面的傾斜角。',
  r'A smooth banked bend has a radius of 150 m and a design speed of 20 m s$^{-1}$ (at this speed, the normal reaction from the road alone provides the centripetal force). Find the angle of banking of the road.',
  r'$R\cos\theta=mg$，$R\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $\tan\theta=\dfrac{v^2}{rg}$ \quad 1M\\ $\tan\theta=\dfrac{20^2}{150\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(t), sf(math.degrees(math.atan(t)))),
  r'$R\cos\theta=mg$, $R\sin\theta=\dfrac{mv^2}{r}$ $\Rightarrow$ $\tan\theta=\dfrac{v^2}{rg}$ \quad 1M\\ $\tan\theta=\dfrac{20^2}{150\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(t), sf(math.degrees(math.atan(t)))))

T = 0.50 * (G + 2.0 ** 2 / 1.0)
S(1, 'source', 2, 3, r'一個質量為 0.50 kg 的擺錘以一條長 1.0 m 的輕繩懸掛，在豎直平面上擺動。擺錘經過最低點時的速率為 2.0 m s$^{-1}$。求此時繩的張力。',
  r'A bob of mass 0.50 kg hangs from a light string of length 1.0 m and swings in a vertical plane. Its speed at the lowest point is 2.0 m s$^{-1}$. Find the tension in the string at that point.',
  r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=0.50\left(9.81+\dfrac{2.0^2}{1.0}\right)=%s$ N \quad 1A' % sf(T),
  r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=0.50\left(9.81+\dfrac{2.0^2}{1.0}\right)=%s$ N \quad 1A' % sf(T))

w = math.sqrt(0.050 / (0.020 * 0.12))
S(2, 'source', 2, 3, r'一枚質量為 20 g 的硬幣放在水平轉盤上，與轉軸相距 0.12 m。轉盤對硬幣最多只能提供 0.050 N 的摩擦力。求硬幣不會滑動時轉盤的最大角速度。',
  r'A coin of mass 20 g is placed on a horizontal turntable, 0.12 m from the axis. The turntable can provide a friction of at most 0.050 N on the coin. Find the maximum angular velocity of the turntable at which the coin does not slip.',
  r'最大摩擦力提供向心力：$0.050=0.020\times0.12\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w),
  r'The maximum friction provides the centripetal force: $0.050=0.020\times0.12\,\omega^2$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(w))

L = 800 * G / math.cos(rad(25))
r = 50 ** 2 / (G * math.tan(rad(25)))
S(3, 'source', 3, 4, r'一架質量為 800 kg 的飛機以 50 m s$^{-1}$ 沿水平圓周轉彎，機翼與水平成 $25^\circ$。升力垂直於機翼，其他力可略去不計。求升力的量值及轉彎的半徑。',
  r'An aircraft of mass 800 kg turns in a horizontal circle at 50 m s$^{-1}$, with its wings at $25^\circ$ to the horizontal. The lift is perpendicular to the wings; other forces are negligible. Find the magnitude of the lift and the radius of the turn.',
  r'$L\cos25^\circ=mg$，$L=\dfrac{800\times9.81}{\cos25^\circ}=%s$ N \quad 1A\\ $L\sin25^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $r=\dfrac{v^2}{g\tan25^\circ}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sci(L), sf(r)),
  r'$L\cos25^\circ=mg$, $L=\dfrac{800\times9.81}{\cos25^\circ}=%s$ N \quad 1A\\ $L\sin25^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $r=\dfrac{v^2}{g\tan25^\circ}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sci(L), sf(r)))

f = 20 * 1.0 * 2.0 ** 2
S(1, 'source', 2, 3, r'一名質量為 20 kg 的小孩坐在水平旋轉木馬上，與轉軸相距 1.0 m，隨旋轉木馬以 2.0 rad s$^{-1}$ 轉動而沒有滑動。求座位對小孩的摩擦力。',
  r'A child of mass 20 kg sits on a horizontal merry-go-round, 1.0 m from the axis, and rotates with it at 2.0 rad s$^{-1}$ without slipping. Find the friction from the seat on the child.',
  r'摩擦力提供向心力：$f=mr\omega^2=20\times1.0\times2.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f, 2),
  r'Friction provides the centripetal force: $f=mr\omega^2=20\times1.0\times2.0^2$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f, 2))

R = 0.10 * G / math.cos(rad(40))
S(2, 'source', 2, 3, r'一個質量為 0.10 kg 的小球在一個光滑半球形碗的內壁上作水平勻速圓周運動。碗對小球的正向反作用力沿半徑指向碗的球心，並與豎直線成 $40^\circ$。求這正向反作用力的量值。',
  r'A small ball of mass 0.10 kg moves in uniform circular motion in a horizontal circle on the inner surface of a smooth hemispherical bowl. The normal reaction from the bowl on the ball acts along the radius towards the centre of the bowl and makes $40^\circ$ with the vertical. Find the magnitude of this normal reaction.',
  r'豎直方向平衡：$R\cos40^\circ=mg$ \quad 1M\\ $R=\dfrac{0.10\times9.81}{\cos40^\circ}=%s$ N \quad 1A' % sf(R),
  r'Vertical equilibrium: $R\cos40^\circ=mg$ \quad 1M\\ $R=\dfrac{0.10\times9.81}{\cos40^\circ}=%s$ N \quad 1A' % sf(R))

To = 0.10 * 0.40 * 5.0 ** 2
Ti = To + 0.10 * 0.20 * 5.0 ** 2
S(3, 'source', 3, 4, r'在光滑水平桌面上，兩個質量同為 0.10 kg 的小方塊以兩條輕繩串連在固定釘 O 上，分別與 O 相距 0.20 m 和 0.40 m，一同繞 O 以 5.0 rad s$^{-1}$ 轉動，兩條繩保持在同一直線上。求兩條繩的張力。',
  r'On a smooth horizontal table, two small blocks each of mass 0.10 kg are connected in series by two light strings to a fixed peg O, at 0.20 m and 0.40 m from O respectively. They rotate together about O at 5.0 rad s$^{-1}$ with the two strings in a straight line. Find the tensions in the two strings.',
  r'外繩：$T_2=0.10\times0.40\times5.0^2=%s$ N \quad 1A\\ 內方塊：$T_1-T_2=0.10\times0.20\times5.0^2$ \quad 1M\\ $T_1=%s$ N \quad 1A' % (sf(To, 2), sf(Ti, 2)),
  r'Outer string: $T_2=0.10\times0.40\times5.0^2=%s$ N \quad 1A\\ Inner block: $T_1-T_2=0.10\times0.20\times5.0^2$ \quad 1M\\ $T_1=%s$ N \quad 1A' % (sf(To, 2), sf(Ti, 2)))

w = math.sqrt(G / (0.50 * 0.40))
S(3, 'source', 3, 4, r'一個實驗室模型「轉筒」的內半徑為 0.40 m，繞豎直軸轉動。一塊小方塊貼在豎直內壁上，隨轉筒轉動。筒壁對方塊可提供的最大摩擦力是筒壁對方塊的正向反作用力的 0.50 倍。求方塊不會滑下時轉筒的最小角速度。',
  r'A laboratory model of a "rotor" has an inner radius of 0.40 m and rotates about a vertical axis. A small block rests against the vertical inner wall and rotates with the drum. The maximum friction the wall can provide on the block is 0.50 times the normal reaction from the wall on the block. Find the minimum angular velocity of the drum for the block not to slide down.',
  r'正向反作用力提供向心力：$R=mr\omega^2$；摩擦力平衡重量：$f=mg$ \quad 1M\\ 剛好不滑下：$mg=0.50\,mr\omega^2$ \quad 1M\\ $\omega=\sqrt{\dfrac{9.81}{0.50\times0.40}}=%s$ rad s$^{-1}$ \quad 1A' % sf(w),
  r'The normal reaction provides the centripetal force: $R=mr\omega^2$; friction balances the weight: $f=mg$ \quad 1M\\ Just not sliding: $mg=0.50\,mr\omega^2$ \quad 1M\\ $\omega=\sqrt{\dfrac{9.81}{0.50\times0.40}}=%s$ rad s$^{-1}$ \quad 1A' % sf(w))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('acc', 'MC'): 17, ('acc', 'SQ'): 10, ('acc', 'S'): 7,
                           ('source', 'MC'): 33, ('source', 'SQ'): 20, ('source', 'S'): 13}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                o = q.get('opts_zh') or q['opts']
                assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br' not in v, i
    # 數值重算
    assert abs(a5 - 0.05 * (50 * pi) ** 2) < 1e-6
    assert abs(T31 - 0.50) < 1e-9 and abs(TOA7 - 4.32) < 1e-9 and abs(TAB7 - 3.24) < 1e-9
    assert abs(T12b - 0.96) < 1e-9 and abs(w12a - 3.0) < 1e-9 and abs(g20 - G) < 0.1
    assert abs(rat16 - 192) < 1e-6 and abs(aav9 - 6 * math.sqrt(2) / (pi / 4)) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a_ = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a_.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
