# B9 新題（批次 B9-b5）：離開圓周及離心解釋、向心力的來源
# focus：以繩斷後方向及離心錯誤概念的解釋題為主。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次無溫度計／燈泡圖）

TOPICS = {
    'leave': {'zh': '離開圓周及離心解釋', 'en': 'Leaving the circle'},
    'source': {'zh': '向心力的來源', 'en': 'Sources of centripetal force'},
}
G = 9.81
GZ = r'取 $g=9.81$ m s$^{-2}$。'
GE = r'Take $g=9.81$ m s$^{-2}$.'
GZA = r'忽略空氣阻力，取 $g=9.81$ m s$^{-2}$。'
GEA = r'Neglect air resistance and take $g=9.81$ m s$^{-2}$.'
TP = 'leave'


# ---------------- 數字格式（四捨五入） ----------------
def f(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if v != 0 and abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


def sci(x, n=2):
    e = math.floor(math.log10(abs(x)))
    m = float(f(x / 10 ** e, n))
    if m >= 10:
        e += 1
        m = float(f(x / 10 ** e, n))
    return r'%s\times10^{%d}' % (f(m, n), e)


def o3(k):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return (zh[k], en[k])


Q = []
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, wzh, wen, **kw):
    """correct、wrong 的每項可為字串（中英相同）或 (中, 英)。letter 為正確答案位置。"""
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': wzh, 'why_en': wen}
    if any(isinstance(o, tuple) for o in opts):
        q['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        q['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        cz = correct[0] if isinstance(correct, tuple) else correct
        ce = correct[1] if isinstance(correct, tuple) else correct
        CHECK.append((q['opts_zh'], cz, letter))
        CHECK.append((q['opts_en'], ce, letter))
    else:
        q['opts'] = opts
        CHECK.append((opts, correct, letter))
    q.update(kw)
    Q.append(q)
    return q


def mcn(diff, zh, en, cand, unit, wzh, wen, n=3, **kw):
    """數值 MC：cand[0] 正確，其餘錯誤；按數值由小至大排列。"""
    vals = sorted(cand)
    opts = [f(v, n) + (' ' + unit if unit else '') for v in vals]
    assert len(set(opts)) == 4, opts
    ans = 'ABCD'[vals.index(cand[0])]
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts': opts, 'answer': ans,
         'why_zh': wzh, 'why_en': wen}
    CHECK.append((opts, f(cand[0], n) + (' ' + unit if unit else ''), ans))
    q.update(kw)
    Q.append(q)
    return q


def sq(diff, zh, en, parts, **kw):
    q = {'kind': 'SQ', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'parts': parts}
    q.update(kw)
    Q.append(q)
    return q


def P(marks, lines, zh, en, mzh, men, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mzh, 'ms_en': men, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, azh, aen, **kw):
    q = {'kind': 'S', 'diff': diff, 'topic': TP, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': azh, 'ans_en': aen}
    q.update(kw)
    Q.append(q)
    return q


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'
AR2 = r'-{Stealth[length=2mm]}'
DA = r'{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]}'
VIEW = {'zh': {'top': '俯視圖', 'side': '側視圖', 'front': '正視圖', 'not': '（不按比例）'},
        'en': {'top': 'top view', 'side': 'side view', 'front': 'front view', 'not': ' (not to scale)'}}


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def cs(a):
    return math.cos(math.radians(a)), math.sin(math.radians(a))


def rot_arrow(R, a0, a1, rot, cx=0.0, cy=0.0):
    """在半徑 R 畫轉動方向箭咀（a0 < a1）。"""
    if rot == 'cw':
        a0, a1 = a1, a0
    x, y = cx + R * cs(a0)[0], cy + R * cs(a0)[1]
    return r'\draw[thick,%s] (%.3f,%.3f) arc[start angle=%g,end angle=%g,radius=%g];' % (AR2, x, y, a0, a1, R)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def circ_dirs(L, rot, p, obj, arrows, string=False, view='top', R=1.5, alen=1.15, rot_at=None, extra='',
              olab='O', circle='solid'):
    """圓周（俯視或側視）：物體在角度 p；arrows=[(標籤, 絕對角度)] 從物體畫出的候選方向。"""
    b = PIC
    b += r'\draw[%s] (0,0) circle (%g);' % ('thin' if circle == 'solid' else 'thin,dashed', R)
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {%s};' % olab
    ra = rot_at if rot_at is not None else p + 160
    b += rot_arrow(R + 0.3, ra - 25, ra + 25, rot)
    px, py = R * cs(p)[0], R * cs(p)[1]
    if string:
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (px, py)
    b += r'\fill (%.3f,%.3f) circle (2.6pt);' % (px, py)
    lx, ly = (R - 0.4) * cs(p - 30)[0], (R - 0.4) * cs(p - 30)[1]
    b += r'\node at (%.3f,%.3f) {%s};' % (lx, ly, obj)
    for lab, a in arrows:
        c, s = cs(a)
        dd = (a - p - 180) % 360
        inward = dd < 1 or dd > 359
        ln = 0.75 if inward else alen
        ex, ey = px + ln * c, py + ln * s
        b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, px, py, ex, ey)
        if inward:
            c2, s2 = cs(p + 90)
            b += r'\node at (%.3f,%.3f) {%s};' % (ex + 0.1 * c + 0.25 * c2, ey + 0.1 * s + 0.25 * s2, lab)
        else:
            b += r'\node at (%.3f,%.3f) {%s};' % (ex + 0.28 * c, ey + 0.28 * s, lab)
    b += extra
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.75, VIEW[L][view])
    return b + END


def paths4(L, p, rot, labs, obj='P', R=1.4, groove=False, gap=None, view='top'):
    """四條候選路徑：labs={'tan':'A','rad':'B','out':'C','back':'D'}。p 為物體位置角度。"""
    b = PIC
    if groove:
        # 環形槽：缺口在 p 前方
        g0, g1 = gap
        for rr in (R - 0.12, R + 0.12):
            b += r'\draw[thick] (%.3f,%.3f) arc[start angle=%g,end angle=%g,radius=%g];' % (
                rr * cs(g1)[0], rr * cs(g1)[1], g1, g0 + 360, rr)
    else:
        b += r'\draw[thin,dashed] (0,0) circle (%g);' % R
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    sgn = 1 if rot == 'ccw' else -1
    b += rot_arrow(R + 0.35, p + sgn * 150 - 25, p + sgn * 150 + 25, rot)
    b += r'\begin{scope}[rotate=%g%s]' % (p, '' if rot == 'ccw' else ',yscale=-1')
    pts = {
        'tan': r'(%.3f,0) -- (%.3f,2.3)' % (R, R),
        'rad': r'(%.3f,0) -- (%.3f,0)' % (R, R + 1.9),
        'out': r'(%.3f,0) .. controls (%.3f,1.0) and (%.3f,1.7) .. (%.3f,2.2)' % (R, R + 0.15, R + 0.8, R + 1.9),
        'back': r'(%.3f,0) -- (%.3f,-2.0)' % (R, R),
        'diag': r'(%.3f,0) -- (%.3f,1.6)' % (R, R + 1.6),
    }
    ends = {'tan': (R, 2.3), 'rad': (R + 1.9, 0), 'out': (R + 1.9, 2.2), 'back': (R, -2.0), 'diag': (R + 1.6, 1.6)}
    offs = {'tan': (0, 0.3), 'rad': (0.3, 0), 'out': (0.25, 0.2), 'back': (0, -0.3), 'diag': (0.25, 0.2)}
    b += r'\end{scope}'
    for k, lab in labs.items():
        ex, ey = ends[k]
        ox, oy = offs[k]
        # 手動旋轉／鏡射端點
        def tr(x, y):
            y = y * sgn
            c, s = cs(p)
            return x * c - y * s, x * s + y * c
        path = pts[k]
        b += r'\begin{scope}[rotate=%g%s]\draw[thick,dashed] %s;\end{scope}' % (p, '' if rot == 'ccw' else ',yscale=-1', path)
        X, Y = tr(ex + ox, ey + oy)
        b += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (X, Y, lab)
    px, py = R * cs(p)[0], R * cs(p)[1]
    b += r'\fill (%.3f,%.3f) circle (2.6pt);' % (px, py)
    lx, ly = (R - 0.4) * cs(p - sgn * 15)[0], (R - 0.4) * cs(p - sgn * 15)[1]
    b += r'\node at (%.3f,%.3f) {%s};' % (lx, ly, obj)
    ys = [-R - 0.8]
    for k in labs:
        ex, ey = ends[k]
        c, s = cs(p)
        ys.append(ex * s + ey * sgn * c - 0.95)
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (min(ys), VIEW[L][view])
    return b + END


def vcircle(L, rot, pts, R=1.4, ground=None, string=None, obj=None, extra='', view='side', rr=(118, 158)):
    """垂直圓周（側視）：pts={標籤: 角度}；ground=地面 y；string=角度（畫繩及小球）。"""
    b = PIC + r'\draw[thin,dashed] (0,0) circle (%g);' % R
    b += r'\fill (0,0) circle (1.5pt); \node[left,inner sep=3pt] at (0,0) {O};'
    b += rot_arrow(R + 0.3, rr[0], rr[1], rot)
    for lab, a in pts.items():
        c, s = cs(a)
        b += r'\fill (%.3f,%.3f) circle (1.8pt); \node at (%.3f,%.3f) {%s};' % (R * c, R * s, (R + 0.35) * c, (R + 0.35) * s, lab)
    if string is not None:
        c, s = cs(string)
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (3pt);' % (R * c, R * s, R * c, R * s)
        if obj:
            b += r'\node at (%.3f,%.3f) {%s};' % ((R - 0.45) * cs(string + 20)[0], (R - 0.45) * cs(string + 20)[1], obj)
    if ground is not None:
        b += r'\draw[thick] (-2.4,%.3f) -- (2.6,%.3f);' % (ground, ground)
        x = -2.3
        while x < 2.6:
            b += r'\draw[gray] (%.3f,%.3f) -- ++(-0.15,-0.15);' % (x + 0.15, ground)
            x += 0.35
    b += extra
    return b + END


def table_fig(rows, hw=2.6, cw=1.45, rh=0.62):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def ground_line(x0, x1, y):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y, x1, y)
    x = x0 + 0.1
    while x < x1 - 0.05:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(-0.15,-0.15);' % (x + 0.15, y)
        x += 0.35
    return b


# ---------------- 答案字母平衡 ----------------
def nx():
    cnt = {k: 0 for k in 'ABCD'}
    for q in Q:
        if q['kind'] == 'MC':
            cnt[q['answer']] += 1
    m = min(cnt.values())
    mins = [k for k in 'ABCD' if cnt[k] == m]
    return mins[(len(Q) * 7) % len(mins)]


def lab4(letter, cands):
    """cands[0] 為正確；回傳 [(標籤, 值)]，正確值的標籤為 W/X/Y/Z 中與 letter 對應的一個。"""
    labs = 'WXYZ'
    pos = 'ABCD'.index(letter)
    rest = [l for i, l in enumerate(labs) if i != pos]
    out = [(labs[pos], cands[0])] + list(zip(rest, cands[1:]))
    return out


WXYZ = ['W', 'X', 'Y', 'Z']


def mcl(diff, zh, en, letter, wzh, wen, **kw):
    """選項為 W、X、Y、Z（圖上標籤）。"""
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts': list(WXYZ), 'answer': letter,
         'why_zh': wzh, 'why_en': wen}
    q.update(kw)
    Q.append(q)
    return q


def mcd(diff, zh, en, cand, wzh, wen, n=3, **kw):
    """數值 MC（角度，單位 °）。"""
    vals = sorted(cand)
    opts = ['$' + f(v, n) + r'^\circ$' for v in vals]
    assert len(set(opts)) == 4, opts
    ans = 'ABCD'[vals.index(cand[0])]
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'opts': opts, 'answer': ans,
         'why_zh': wzh, 'why_en': wen}
    CHECK.append((opts, '$' + f(cand[0], n) + r'^\circ$', ans))
    q.update(kw)
    Q.append(q)
    return q


# =====================================================================
# 離開圓周及離心解釋 —— MC（33 題）
# =====================================================================
TP = 'leave'

# L1 易：單車輪上的泥
p = 60
lt = nx()
lc = 'WXYZ'['ABCD'.index(lt)]
mp = dict(lab4(lt, [p - 90, p, p + 90, p + 180]))
Q_ = mcl(1,
    r'一輛單車被倒轉放在地上，學生用手令後輪沿順時針方向轉動（側視圖如下）。輪胎上一塊泥在 P 點離開輪胎。泥塊離開輪胎一刻的速度沿哪一個方向？',
    r'A bicycle is placed upside down on the ground and a student spins its rear wheel clockwise (side view below). A lump of mud leaves the tyre at point P. In which direction is the velocity of the mud at the instant it leaves the tyre?',
    lt,
    r'物體離開圓周一刻的速度沿該點的切線方向，並與轉動方向一致。順時針轉動時，P 點的速度方向指向圖中右下方（%s）。沿半徑向外的箭咀是「離心力」的錯誤想法；沿半徑向內是向心加速度的方向，不是速度方向；另一條切線方向與轉動方向相反。' % lc,
    r'At the instant it leaves, the velocity is along the tangent at that point, in the sense of rotation. For clockwise rotation the velocity at P points down to the right (%s). The radially outward arrow comes from the wrong idea of a ‘centrifugal force’; radially inward is the direction of the centripetal acceleration, not the velocity; the other tangent is opposite to the rotation.' % lc,
    **figs(lambda L: circ_dirs(L, 'cw', p, 'P', [(k, v) for k, v in mp.items()], view='side', rot_at=200,
                              extra=r'\foreach \a in {20,65,...,335} \draw[gray!50] (0,0) -- (\a:1.5);'
                              r'\draw[line width=2pt,gray!60] (0,0) circle (1.58);')))
assert 'ABCD'['WXYZ'.index([k for k, v in mp.items() if v == p - 90][0])] == lt

# L2 易：陶輪上的泥粒
lt = nx()
ozh = ['向北', '向東', '向南', '向西']
oen = ['north', 'east', 'south', 'west']
cor = 0
wr = [1, 2, 3]
mc(1,
   r'一個陶輪在水平面上沿逆時針方向轉動（俯視圖如下）。陶輪邊緣上的一小粒濕泥在 P 點（陶輪的正東面）飛離陶輪。從上俯視，泥粒飛離後在水平方向上沿哪一個方向運動？',
   r'A potter’s wheel rotates anticlockwise in a horizontal plane (top view below). A small bit of wet clay on the rim flies off at point P (due east of the centre). Seen from above, in which horizontal direction does the clay move after it flies off?',
   (ozh[0], oen[0]), [(ozh[i], oen[i]) for i in wr], lt,
   r'離開陶輪後，水平方向上沒有力作用於泥粒，它沿 P 點的切線方向以勻速運動。逆時針轉動時，正東面那點的速度向北。向東是沿半徑向外（「離心力」的錯誤想法）；向南是順時針轉動時的方向；向西是指向圓心。',
   r'After leaving the wheel, no horizontal force acts on the clay, so it moves at constant velocity along the tangent at P. For anticlockwise rotation the velocity at the east point is towards the north. East is radially outward (the wrong ‘centrifugal force’ idea); south would be for clockwise rotation; west is towards the centre.',
   **figs(lambda L: circ_dirs(L, 'ccw', 0, 'P', [], rot_at=150,
                             extra=r'\draw[%s] (2.3,1.0) -- (2.3,1.7) node[above,inner sep=1pt] {%s};' % (AR2, 'N'))))

# L3 易：汽車後座的紙箱
lt = nx()
mc(1,
   r'一輛汽車在水平路面上急轉彎，放在後座上的一個紙箱滑向彎外一側的車門。以下哪些陳述是正確的？\\(1) 有一個向外的力把紙箱推向車門。\\(2) 座位對紙箱的摩擦力不足以提供紙箱隨汽車轉彎所需的向心力。\\(3) 從地面上看，紙箱傾向保持原來的直線運動，而汽車則向彎內轉。',
   r'A car makes a sharp turn on a level road. A box on the back seat slides towards the door on the outer side of the bend. Which of the following statements are correct?\\(1) An outward force pushes the box towards the door.\\(2) The friction from the seat on the box is not enough to provide the centripetal force needed for the box to turn with the car.\\(3) Seen from the ground, the box tends to keep moving in its original straight line while the car turns into the bend.',
   o3('23'), [o3('1'), o3('12'), o3('123')], lt,
   r'在地面參考系中沒有向外的力，(1) 錯。紙箱要隨汽車轉彎，需要指向圓心的合力；摩擦力不足時，紙箱的路徑比汽車的路徑彎曲得較少，於是相對汽車移向彎外，所以 (2)、(3) 正確。',
   r'In the ground frame there is no outward force, so (1) is wrong. To turn with the car the box needs a net force towards the centre; if friction is not enough, the box’s path curves less than the car’s, so it moves towards the outside relative to the car. (2) and (3) are correct.')

# L4 易：繩斷後一刻的水平力
lt = nx()
mc(1,
   r'一個小球以輕繩繫於光滑水平桌面上的釘子，在桌面上作勻速圓周運動。繩突然斷掉。繩斷後一刻，作用於小球的水平合力是怎樣的？',
   r'A small ball is tied by a light string to a nail on a smooth horizontal table and moves in uniform circular motion on the table. The string suddenly breaks. Just after the string breaks, what is the resultant horizontal force on the ball?',
   ('零', 'zero'),
   [('一個向外的力，大小等於繩斷前的張力', 'an outward force equal in size to the tension before the string broke'),
    ('一個指向釘子的力，大小等於繩斷前的張力', 'a force towards the nail equal in size to the tension before the string broke'),
    ('一個沿運動方向的力，令小球保持運動', 'a force along the direction of motion that keeps the ball moving')], lt,
   r'繩斷前，水平方向上只有繩的張力（提供向心力）；繩斷後，張力消失，桌面光滑，水平合力為零。不存在「離心力」；物體保持運動不需要沿運動方向的力（牛頓第一定律）。',
   r'Before the break, the only horizontal force is the tension (providing the centripetal force). After the break the tension disappears and the table is smooth, so the horizontal resultant force is zero. There is no ‘centrifugal force’, and no force along the motion is needed to keep the ball moving (Newton’s first law).')

# L5 易：四條路徑
lt = nx()
kinds = ['tan', 'rad', 'out', 'back']
lb = dict(zip(kinds, [None] * 4))
pos = 'ABCD'.index(lt)
order = [k for k in kinds if k != 'tan']
order.insert(pos, 'tan')
labs5 = {k: 'ABCD'[i] for i, k in enumerate(order)}
mc(1,
   r'一塊小木塊以細繩繫於光滑水平桌面上的釘子 O，沿逆時針方向作勻速圓周運動（俯視圖如下）。木塊經過 P 點時細繩斷掉。從上俯視，木塊隨後最可能沿哪一條虛線運動？',
   r'A small block is tied by a thread to a nail O on a smooth horizontal table and moves anticlockwise in uniform circular motion (top view below). The thread breaks when the block passes point P. Seen from above, along which dashed line is the block most likely to move afterwards?',
   'A' if lt == 'A' else lt, [x for x in 'ABCD' if x != lt], lt,
   r'繩斷後水平方向沒有力，木塊沿 P 點的切線方向（與轉動方向一致）作勻速直線運動，即路徑 %s。沿半徑向外的直線及向外彎曲的曲線都來自「離心力」的錯誤概念；另一條切線與轉動方向相反。' % lt,
   r'After the break there is no horizontal force, so the block moves in a straight line at constant velocity along the tangent at P in the sense of rotation, i.e. path %s. The radial line and the outward-curving path both come from the wrong idea of a ‘centrifugal force’; the other tangent is against the rotation.' % lt,
   **figs(lambda L: paths4(L, -30, 'ccw', labs5)))
Q[-1]['opts'] = ['A', 'B', 'C', 'D']
assert labs5['tan'] == lt

# L6 易：巴士乘客向外傾
lt = nx()
mc(1,
   r'一輛巴士在水平路面上向左轉彎，站着的乘客感到身體向右傾。以下哪一項是最恰當的解釋？',
   r'A bus turns left on a level road and the standing passengers feel their bodies lean to the right. Which of the following is the best explanation?',
   ('乘客的身體傾向保持原來的直線運動，而巴士向左轉，所以乘客相對巴士向右傾。', 'The passengers’ bodies tend to keep moving in the original straight line while the bus turns left, so they lean to the right relative to the bus.'),
   [('有一個向右的離心力作用於乘客。', 'A centrifugal force to the right acts on the passengers.'),
    ('巴士的地板對乘客施加一個向右的力。', 'The floor of the bus exerts a force to the right on the passengers.'),
    ('乘客所受的向心力大於他們所需的向心力。', 'The centripetal force on the passengers is greater than they need.')], lt,
   r'從地面看，沒有向外的力。乘客的腳隨地板轉彎（地板的摩擦力向左，指向圓心），但上身因慣性傾向沿原來的直線前進，所以相對巴士向右（彎外）傾。地板的摩擦力是向左的，不是向右；若向心力大於所需，乘客會向彎內移。',
   r'Seen from the ground there is no outward force. The passengers’ feet turn with the floor (friction from the floor acts to the left, towards the centre), but their upper bodies, because of inertia, tend to continue in the original straight line, so they lean to the right (outside) relative to the bus. The friction is to the left, not right; a larger-than-needed centripetal force would move them inwards.')

# L7 易：撒鹽車的轉盤
p = 90
lt = nx()
lc = 'WXYZ'['ABCD'.index(lt)]
mp = dict(lab4(lt, [0, 90, 180, 270]))
mcl(1,
    r'冬天，撒鹽車車尾的一個水平圓盤高速轉動，把鹽粒撒到路面上。圖為圓盤的俯視圖，圓盤沿順時針方向轉動，一粒鹽在 P 點離開圓盤邊緣。從上俯視，鹽粒離開圓盤一刻的速度沿哪一個方向？',
    r'In winter, a horizontal disc at the back of a gritting truck spins rapidly and throws salt grains onto the road. The figure is a top view of the disc, which rotates clockwise. A salt grain leaves the edge of the disc at point P. Seen from above, in which direction is the grain’s velocity at the instant it leaves the disc?',
    lt,
    r'鹽粒離開圓盤一刻的速度沿 P 點的切線，並與轉動方向一致；順時針轉動時，最上方那點的速度向右（%s）。沿半徑向外是「被離心力拋出」的錯誤想法；向左是逆時針轉動的方向；向下指向圓心，是向心加速度的方向。' % lc,
    r'At the instant it leaves, the grain’s velocity is along the tangent at P in the sense of rotation; for clockwise rotation the velocity at the top point is to the right (%s). Radially outward is the wrong idea of being ‘thrown out by centrifugal force’; to the left would be anticlockwise; downwards is towards the centre, the direction of the centripetal acceleration.' % lc,
    **figs(lambda L: circ_dirs(L, 'cw', p, 'P', list(mp.items()), rot_at=220, R=1.3)))
assert 'ABCD'['WXYZ'.index([k for k, v in mp.items() if v == 0][0])] == lt

# L8 易：搖蜜機
lt = nx()
mc(1,
   r'養蜂人把蜂巢框放入搖蜜機，令蜂巢框繞豎直軸高速轉動，蜜糖便從蜂巢的小格中飛出。以下哪一項最能解釋此現象？',
   r'A beekeeper puts honeycomb frames into a honey extractor, which spins the frames rapidly about a vertical axis, and honey flies out of the cells. Which of the following best explains this?',
   ('蜜糖要隨蜂巢作圓周運動便需要向心力；轉速高時，蜂巢對蜜糖可施加的力不足以提供所需的向心力，蜜糖於是沿切線方向飛離蜂巢。',
    'The honey needs a centripetal force to move in a circle with the frame. At high spin rates the force that the comb can exert on the honey is not enough to provide the centripetal force needed, so the honey flies off along a tangent.'),
   [('轉動令蜜糖受到一個向外的離心力，把蜜糖推出蜂巢。', 'The spinning produces an outward centrifugal force on the honey that pushes it out of the cells.'),
    ('轉速越高，蜜糖的重量越大，所以蜜糖流出。', 'The higher the spin rate, the greater the weight of the honey, so it flows out.'),
    ('蜂巢對蜜糖施加一個向外的推力，把蜜糖推出。', 'The comb exerts an outward push on the honey, pushing it out.')], lt,
   r'所需向心力 $F=m\omega^2r$ 隨轉速增大；蜂巢（及蜜糖的黏力）能提供的力有上限，不足時蜜糖不能再隨蜂巢轉，便沿切線方向離開。沒有向外的離心力，蜂巢對蜜糖的力也不是向外的；重量與轉速無關。',
   r'The centripetal force needed, $F=m\omega^2r$, increases with the spin rate. The force the comb (and the stickiness of honey) can provide is limited; when it is not enough, the honey can no longer turn with the comb and leaves along a tangent. There is no outward centrifugal force, the comb does not push outwards, and weight does not depend on spin rate.')

# L9 易：單擺在最高點剪斷
lt = nx()
mc(1,
   r'一個單擺的擺錘來回擺動。當擺錘到達擺動的最高位置（瞬間靜止）時，擺線被剪斷。忽略空氣阻力，擺錘隨後怎樣運動？',
   r'The bob of a simple pendulum swings to and fro. The thread is cut when the bob reaches the highest point of its swing, where it is momentarily at rest. Neglecting air resistance, how does the bob move afterwards?',
   ('由靜止垂直落下', 'It falls vertically from rest.'),
   [('沿該點的切線方向作直線運動', 'It moves in a straight line along the tangent at that point.'),
    ('沿擺線方向向外飛出', 'It flies outwards along the line of the thread.'),
    ('以水平初速度作拋體運動', 'It moves as a projectile with a horizontal initial velocity.')], lt,
   r'擺錘在最高位置時速度為零；擺線剪斷後只受重量，所以由靜止垂直落下。「沿切線飛出」只適用於物體有速度時；沒有向外的力令它沿擺線飛出；擺錘在最低點（速度水平）被剪斷時才會以水平初速度作拋體運動。',
   r'At the highest point the bob’s velocity is zero; after the thread is cut only its weight acts, so it falls vertically from rest. ‘Flying off along the tangent’ applies only when the object is moving; no outward force throws it along the thread; a horizontal-launch projectile happens only if the thread is cut at the lowest point, where the velocity is horizontal.')

# L10 易：環形槽的缺口
lt = nx()
kinds = ['rad', 'out', 'diag']
pos = 'ABCD'.index(lt)
kinds.insert(pos, 'tan')
labs10 = {k: 'ABCD'[i] for i, k in enumerate(kinds)}
mc(1,
   r'一個環形槽平放在水平桌面上，槽的一段被移去（俯視圖如下）。一粒小鋼珠在槽內沿逆時針方向滾動，在 P 點離開槽。忽略摩擦，從上俯視，鋼珠離開槽後沿哪一條虛線運動？',
   r'A circular groove lies flat on a horizontal table with one section removed (top view below). A small steel ball rolls anticlockwise round the groove and leaves the groove at point P. Neglecting friction, seen from above, along which dashed line does the ball move after leaving the groove?',
   lt, [x for x in 'ABCD' if x != lt], lt,
   r'在槽內，槽壁對鋼珠的力提供向心力。離開槽後水平方向沒有力，鋼珠沿 P 點的切線方向作勻速直線運動（%s）。沿半徑向外、向外彎曲的曲線及介乎兩者之間的斜線都假設了有向外的力。' % lt,
   r'In the groove, the force from the wall provides the centripetal force. After leaving, no horizontal force acts, so the ball moves in a straight line at constant velocity along the tangent at P (%s). The radial line, the outward-curving path and the slanting line in between all assume an outward force.' % lt,
   **figs(lambda L: paths4(L, 0, 'ccw', labs10, groove=True, gap=(0, 55))))
Q[-1]['opts'] = ['A', 'B', 'C', 'D']


def lanyard(L, mp, target=True):
    """俯視圖：四點 mp={標籤: 角度}，目標 T 在正東。"""
    R = 1.3
    b = PIC + r'\draw[thin,dashed] (0,0) circle (%g);' % R
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    b += rot_arrow(R + 0.3, 115, 155, 'cw')
    for lab, a in mp.items():
        c, s = cs(a)
        b += r'\fill (%.3f,%.3f) circle (2pt); \node at (%.3f,%.3f) {%s};' % (R * c, R * s, (R + 0.32) * c + (0.12 if a in (90, 270) else 0), (R + 0.32) * s, lab)
    if target:
        b += r'\draw[thick] (4.0,0) circle (0.25) (4.0,0) circle (0.08); \node[below,inner sep=4pt] at (4.0,-0.25) {%s};' % ('目標 T' if L == 'zh' else 'target T')
    b += r'\draw[%s] (-2.4,0.9) -- (-2.4,1.6) node[above,inner sep=1pt] {N};' % AR2
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.75, VIEW[L]['top'])
    return b + END


def puck_table(L, mp):
    """氣墊桌（俯視）：mp={標籤: (x, y)} 為桌邊上的點。"""
    R = 1.0
    b = PIC + r'\draw[thick] (-3,-2) rectangle (3,2);'
    b += r'\draw[thin,dashed] (0,0) circle (%g);' % R
    b += r'\fill (0,0) circle (1.6pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    b += rot_arrow(R + 0.25, 200, 245, 'ccw')
    px, py = R * cs(30)[0], R * cs(30)[1]
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (2.8pt); \node[below right,inner sep=2pt] at (%.3f,%.3f) {P};' % (px, py, px, py, px, py)
    for lab, (x, y) in mp.items():
        b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
        if abs(y - 2) < 1e-6:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, lab)
        elif abs(y + 2) < 1e-6:
            b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, lab)
        else:
            b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, lab)
    b += r'\node[font=\footnotesize] at (0,-2.75) {%s};' % VIEW[L]['top']
    return b + END


# L11 中：摩天輪最高點放開鑰匙
lt = nx()
mc(2,
   r'一個摩天輪在豎直平面上沿逆時針方向勻速轉動（側視圖如下）。當一名乘客的車廂到達最高點 X 時，她把一條鑰匙伸出窗外然後放開（沒有拋擲）。忽略空氣阻力，從地面上看，鑰匙隨後怎樣運動？',
   r'A Ferris wheel rotates anticlockwise at constant speed in a vertical plane (side view below). When a passenger’s cabin reaches the highest point X, she holds a key out of the window and lets go (without throwing it). Neglecting air resistance, how does the key move afterwards, as seen from the ground?',
   ('作拋體運動，開始時以水平速度向左運動', 'It moves as a projectile, starting with a horizontal velocity to the left.'),
   [('由靜止垂直落下', 'It falls vertically from rest.'),
    ('作拋體運動，開始時以水平速度向右運動', 'It moves as a projectile, starting with a horizontal velocity to the right.'),
    ('先沿半徑方向向上飛出，然後落下', 'It first flies upwards along the radius, then falls.')], lt,
   r'放手一刻，鑰匙的速度等於車廂在 X 的速度：沿切線方向，逆時針轉動時最高點的速度向左。放手後只受重量，所以作開始時水平向左的拋體運動。「由靜止落下」忽略了鑰匙原有的速度；向右是順時針轉動的情況；沒有向外的力令它沿半徑飛出。',
   r'At release, the key has the same velocity as the cabin at X: along the tangent, and for anticlockwise rotation the velocity at the top is to the left. Afterwards only its weight acts, so it is a projectile launched horizontally to the left. ‘Falls from rest’ ignores the key’s velocity; ‘to the right’ is for clockwise rotation; no outward force sends it along the radius.',
   **figs(lambda L: vcircle(L, 'ccw', {'X': 90}, ground=-1.9,
                            extra=r'\draw[thick] (0,0) -- (-0.9,-1.9) (0,0) -- (0.9,-1.9);'
                            r'\node[font=\footnotesize] at (0,-2.45) {%s};' % VIEW[L]['side'])))

# L12 中：與圓心同高時繩斷
lt = nx()
mc(2,
   r'一個小球繫於輕繩，在豎直平面上沿逆時針方向作圓周運動（側視圖如下）。當小球經過與圓心 O 同一水平的 P 點並向上運動時，繩突然斷掉。忽略空氣阻力，小球隨後怎樣運動？',
   r'A small ball tied to a light string moves anticlockwise in a vertical circle (side view below). As the ball passes point P, at the same level as the centre O, and is moving upwards, the string suddenly breaks. Neglecting air resistance, how does the ball move afterwards?',
   ('先垂直向上運動，然後垂直落下', 'It moves vertically upwards, then falls vertically.'),
   [('沿水平方向向右飛出，然後作拋體運動', 'It flies off horizontally to the right and then moves as a projectile.'),
    ('沿圓周繼續向上運動一段，然後落下', 'It continues upwards along the circle for a while, then falls.'),
    ('立即由靜止垂直落下', 'It immediately falls vertically from rest.')], lt,
   r'在 P 點，速度沿切線方向，即垂直向上。繩斷後只受重量（向下），與速度在同一直線上，所以小球先垂直向上減速，然後垂直落下。水平向右是沿半徑向外（「離心」錯誤）；沒有張力便不會再沿圓周運動；小球在 P 點並非靜止。',
   r'At P the velocity is along the tangent, i.e. vertically upwards. After the break only the weight (downwards) acts, along the same line as the velocity, so the ball decelerates vertically upwards and then falls vertically. Horizontally to the right is radially outward (the ‘centrifugal’ error); without the tension it can no longer follow the circle; the ball is not at rest at P.',
   **figs(lambda L: vcircle(L, 'ccw', {'P': 0}, string=0,
                            extra=r'\node[font=\footnotesize] at (0,-2.1) {%s};' % VIEW[L]['side'])))

# L14 中：頭頂轉動鎖匙繩，向東的目標
lt = nx()
mp = dict(lab4(lt, [90, 0, 270, 180]))
lc = 'WXYZ'['ABCD'.index(lt)]
mcl(2,
    r'一名學生在頭頂上方把一條繫着鎖匙的掛繩在水平面上沿順時針方向轉動（俯視圖如下）。目標 T 在轉動中心 O 的正東方。為了令鎖匙放開後在水平方向上直接飛向 T，學生應在哪一點放開掛繩？',
    r'A student whirls a lanyard with a key on it in a horizontal circle above his head, clockwise as seen from above (top view below). Target T is due east of the centre O. At which point should the student let go so that the key flies horizontally straight towards T?',
    lt,
    r'放開後鎖匙沿放開點的切線方向飛出。順時針轉動時，在最北的一點速度向東，所以應在 %s 放開。在最東的一點放開（最近目標）時，速度向南；在最南點放開時速度向西；在最西點放開時速度向北。' % lc,
    r'After release the key flies along the tangent at the release point. For clockwise rotation the velocity at the northernmost point is due east, so release at %s. At the easternmost point (nearest the target) the velocity is south; at the southernmost point it is west; at the westernmost point it is north.' % lc,
    **figs(lanyard, mp))
assert 'ABCD'['WXYZ'.index([k for k, v in mp.items() if v == 90][0])] == lt

# L15 中：倒轉單車輪上的水點（判斷）
lt = nx()
mc(2,
   r'一個濕的單車輪繞固定的輪軸轉動，水點從輪胎飛出。以下哪些陳述是正確的？\\(1) 輪的角速度越大，水點越容易離開輪胎。\\(2) 水點離開輪胎一刻的速度沿該點的切線方向。\\(3) 角速度相同時，近輪軸的水點比在輪胎上的水點更容易離開車輪。',
   r'A wet bicycle wheel spins about its fixed axle and water drops fly off the tyre. Which of the following statements are correct?\\(1) The greater the angular speed of the wheel, the more easily drops leave the tyre.\\(2) At the instant a drop leaves the tyre, its velocity is along the tangent at that point.\\(3) At the same angular speed, a drop near the axle leaves the wheel more easily than a drop on the tyre.',
   o3('12'), [o3('2'), o3('13'), o3('123')], lt,
   r'水點所需的向心力 $F=m\omega^2r$。$\omega$ 越大所需的力越大，附着力不足時水點便離開，(1) 正確。離開時速度沿切線，(2) 正確。近輪軸的 $r$ 較小，所需向心力較小，較難離開，(3) 錯。',
   r'The centripetal force needed by a drop is $F=m\omega^2r$. A larger $\omega$ needs a larger force, so when adhesion is not enough the drop leaves: (1) is correct. The velocity at leaving is along the tangent: (2) is correct. Near the axle $r$ is smaller, so a smaller force is needed and the drop is less likely to leave: (3) is wrong.')

# L16 中：轉盤上兩粒水滴
lt = nx()
mc(2,
   r'兩粒質量相同的水滴附在一塊水平圓盤上，分別與轉軸相距 $r$ 和 $2r$。圓盤對每粒水滴可提供的最大附着力相同。圓盤的角速度由零慢慢增加。哪一粒水滴先離開圓盤？為甚麼？',
   r'Two water drops of the same mass cling to a horizontal disc at distances $r$ and $2r$ from the axis. The maximum adhesive force the disc can provide on each drop is the same. The angular speed of the disc is increased slowly from zero. Which drop leaves the disc first, and why?',
   ('距離 $2r$ 的水滴，因為角速度相同時它所需的向心力較大', 'The drop at $2r$, because at the same angular speed it needs a larger centripetal force'),
   [('距離 $r$ 的水滴，因為它的角速度較大', 'The drop at $r$, because its angular speed is larger'),
    ('兩粒同時離開，因為它們的角速度相同', 'Both leave at the same time, because their angular speeds are the same'),
    ('距離 $r$ 的水滴，因為它所需的向心力較大', 'The drop at $r$, because it needs a larger centripetal force')], lt,
   r'兩粒水滴的角速度 $\omega$ 相同（同一圓盤）。所需向心力 $F=m\omega^2r$ 與 $r$ 成正比，外側水滴所需的力是內側的 2 倍，所以當 $\omega$ 增加時，外側水滴所需的力先超過最大附着力而離開。角速度相同不代表所需的力相同。',
   r'Both drops have the same $\omega$ (same disc). The centripetal force needed, $F=m\omega^2r$, is proportional to $r$, so the outer drop needs twice the force of the inner one. As $\omega$ increases, the outer drop’s required force exceeds the maximum adhesion first, so it leaves first. The same $\omega$ does not mean the same force is needed.')

# L17 中：細線最大張力 → 最大轉速
m_, r_, T_ = 0.30, 0.80, 12.0
w = math.sqrt(T_ / (m_ * r_))
rpm = w * 60 / (2 * math.pi)
mcn(2,
    r'一塊質量 0.30 kg 的小石以長 0.80 m 的細線繫於光滑水平桌面上的固定點，在桌面上作勻速圓周運動。細線所受的張力超過 12 N 便會斷掉。小石每分鐘最多可轉多少圈而細線不斷？',
    r'A small stone of mass 0.30 kg is tied by a thread of length 0.80 m to a fixed point on a smooth horizontal table and moves in uniform circular motion on the table. The thread breaks if the tension exceeds 12 N. What is the maximum number of revolutions per minute of the stone without the thread breaking?',
    [rpm, w * 60, (T_ / (m_ * r_)) * 60 / (2 * math.pi), math.sqrt(T_ / (m_ * r_ ** 2)) * 60 / (2 * math.pi)], '',
    r'張力提供向心力：$T=m\omega^2r$，$\omega=\sqrt{\dfrac{12}{(0.30)(0.80)}}=%s$ rad s$^{-1}$；每分鐘圈數 $=\dfrac{%s\times60}{2\pi}=%s$。%s：漏了除以 $2\pi$；%s：漏了開方；%s：誤用 $T=m\omega^2r^2$。' % (f(w), f(w), f(rpm), f(w * 60), f((T_ / (m_ * r_)) * 60 / (2 * math.pi)), f(math.sqrt(T_ / (m_ * r_ ** 2)) * 60 / (2 * math.pi))),
    r'The tension provides the centripetal force: $T=m\omega^2r$, $\omega=\sqrt{\dfrac{12}{(0.30)(0.80)}}=%s$ rad s$^{-1}$; revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$. %s: forgot to divide by $2\pi$; %s: forgot the square root; %s: wrongly used $T=m\omega^2r^2$.' % (f(w), f(w), f(rpm), f(w * 60), f((T_ / (m_ * r_)) * 60 / (2 * math.pi)), f(math.sqrt(T_ / (m_ * r_ ** 2)) * 60 / (2 * math.pi))))

# L19 中：遲了放手 → 方向偏差
Tp, dt = 0.40, 0.050
ang = 360 * dt / Tp
mcd(2,
    r'一名學生把繫在繩上的小球在水平面上轉動，每轉一圈需時 0.40 s。他本打算在小球經過 P 點時放手，令小球沿 P 點的切線方向飛出，但他遲了 0.050 s 才放手。從上俯視，小球飛出的方向與原本打算的方向相差多少度？',
    r'A student whirls a small ball on a string in a horizontal circle, taking 0.40 s for each revolution. He intends to let go as the ball passes point P so that it flies off along the tangent at P, but he lets go 0.050 s late. Seen from above, by how many degrees does the actual direction of flight differ from the intended one?',
    [ang, 180 * dt / Tp, 0.050 * 360, 90.0],
    r'小球沿放手點的切線方向飛出；切線方向隨小球繞圓心轉過的角度而轉動。0.050 s 內轉過 $\dfrac{0.050}{0.40}\times360^\circ=%s^\circ$，所以飛出方向相差 $%s^\circ$。$22.5^\circ$：誤用 $180^\circ$ 為一圈；$18.0^\circ$：誤把 0.050 乘 360；$90.0^\circ$：以為遲放手方向一定偏一個直角。' % (f(ang), f(ang)),
    r'The ball flies along the tangent at the point of release, and the tangent direction turns through the same angle as the ball does about the centre. In 0.050 s the ball turns through $\dfrac{0.050}{0.40}\times360^\circ=%s^\circ$, so the direction differs by $%s^\circ$. $22.5^\circ$: used $180^\circ$ for one revolution; $18.0^\circ$: multiplied 0.050 by 360; $90.0^\circ$: assumed a late release always changes the direction by a right angle.' % (f(ang), f(ang)))

# L20 中：投石帶在高處放開
h_, v_ = 1.6, 15.0
t_ = math.sqrt(2 * h_ / G)
d_ = v_ * t_
mcn(2,
    r'一名學生在離地面 1.6 m 的高度用投石帶令一塊石頭在水平面上作圓周運動，並在石頭速率為 15 m s$^{-1}$ 時放開。石頭沿水平方向飛出。' + GZA + r'石頭落地點與放開點之間的水平距離是多少？',
    r'A student whirls a stone in a sling in a horizontal circle 1.6 m above level ground and releases it when its speed is 15 m s$^{-1}$. The stone flies off horizontally. ' + GEA + r' What is the horizontal distance between the point of release and the point where the stone lands?',
    [d_, v_ * math.sqrt(h_ / G), v_ * 2 * h_ / G, 2 * d_], 'm',
    r'放開後石頭作平拋運動：$t=\sqrt{\dfrac{2h}{g}}=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s，水平距離 $=vt=15\times%s=%s$ m。%s m：漏了 2；%s m：沒有開方；%s m：多乘了 2。' % (f(t_), f(t_), f(d_), f(v_ * math.sqrt(h_ / G)), f(v_ * 2 * h_ / G), f(2 * d_)),
    r'After release the stone is a horizontal projectile: $t=\sqrt{\dfrac{2h}{g}}=\sqrt{\dfrac{2(1.6)}{9.81}}=%s$ s, horizontal distance $=vt=15\times%s=%s$ m. %s m: the factor 2 omitted; %s m: no square root; %s m: an extra factor of 2.' % (f(t_), f(t_), f(d_), f(v_ * math.sqrt(h_ / G)), f(v_ * 2 * h_ / G), f(2 * d_)))

# L21 中：離心力（判斷）
lt = nx()
mc(2,
   r'一輛汽車在水平路面上以勻速率轉彎，一名乘客感到身體被壓向彎外一側的車門。以下哪些陳述是正確的？\\(1) 從地面上看，沒有向外的力作用於乘客。\\(2) 車門對乘客施加一個指向圓心的力，提供部分向心力。\\(3) 乘客所受的向心力的反作用力向外，作用於乘客身上，令乘客被壓向車門。',
   r'A car goes round a bend on a level road at constant speed, and a passenger feels pressed against the door on the outer side of the bend. Which of the following statements are correct?\\(1) Seen from the ground, no outward force acts on the passenger.\\(2) The door exerts a force on the passenger towards the centre, providing part of the centripetal force.\\(3) The reaction to the centripetal force on the passenger acts outwards on the passenger, pressing her against the door.',
   o3('12'), [o3('1'), o3('23'), o3('123')], lt,
   r'乘客傾向沿直線運動，車門向內推乘客，令她隨汽車轉彎，所以 (1)、(2) 正確。根據牛頓第三定律，車門推乘客的反作用力是乘客推車門的力，作用於車門而不是乘客，所以 (3) 錯。',
   r'The passenger tends to move in a straight line; the door pushes her inwards so that she turns with the car, so (1) and (2) are correct. By Newton’s third law, the reaction to the door’s push on the passenger is the passenger’s push on the door, which acts on the door, not on the passenger, so (3) is wrong.')

# L22 中：脫水機（判斷）
lt = nx()
mc(2,
   r'一部脫水機的轉筒筒壁上有很多小孔。脫水時轉筒繞豎直軸轉動，濕衣物緊貼筒壁。以下哪些陳述是正確的？\\(1) 提高轉筒的角速度可以令更多水離開衣物。\\(2) 角速度相同時，轉筒的半徑較大，脫水效果較好。\\(3) 從上俯視，水點穿過小孔後沿切線方向運動。',
   r'The drum of a spin dryer has many small holes in its wall. During spinning the drum rotates about a vertical axis and the wet clothes are pressed against the wall. Which of the following statements are correct?\\(1) Increasing the angular speed of the drum removes more water from the clothes.\\(2) At the same angular speed, a drum of larger radius dries better.\\(3) Seen from above, water drops move along a tangent after passing through the holes.',
   o3('123'), [o3('12'), o3('13'), o3('3')], lt,
   r'水點所需向心力 $F=m\omega^2r$：$\omega$ 或 $r$ 增大，所需的力增大，衣物對水的附着力更容易不足，更多水離開，(1)、(2) 正確。水點穿過小孔後水平方向沒有力，沿離開點的切線方向運動（不是沿半徑），(3) 正確。',
   r'The centripetal force needed by water, $F=m\omega^2r$, increases with $\omega$ or $r$, so the adhesion of the clothes is more easily insufficient and more water leaves: (1) and (2) are correct. After passing through a hole no horizontal force acts, so the drop moves along the tangent at the point where it left (not along the radius): (3) is correct.')

# L23 難：光滑轉桿上的珠
lt = nx()
mc(3,
   r'一顆小珠穿在一枝光滑的水平桿上，桿繞通過其一端的豎直軸轉動。小珠起初在轉軸附近，隨後沿桿向外滑向桿的另一端。從地面上看，以下哪一項是最恰當的解釋？',
   r'A small bead is threaded on a smooth horizontal rod, which rotates about a vertical axis through one end. The bead starts near the axis and then slides outwards along the rod towards the other end. Seen from the ground, which of the following is the best explanation?',
   ('桿對小珠的力垂直於桿，沒有沿桿指向轉軸的分量，不能提供圓周運動所需的向心力；小珠傾向沿直線運動，相對於桿便沿桿向外移。',
    'The force from the rod on the bead is perpendicular to the rod and has no component along the rod towards the axis, so it cannot provide the centripetal force for circular motion. The bead tends to move in a straight line, so relative to the rod it moves outwards along the rod.'),
   [('小珠受到一個沿桿向外的離心力。', 'An outward centrifugal force along the rod acts on the bead.'),
    ('桿對小珠施加一個沿桿向外的推力。', 'The rod exerts an outward push along the rod on the bead.'),
    ('小珠的重量有沿桿向外的分量。', 'The weight of the bead has a component outwards along the rod.')], lt,
   r'桿光滑，對小珠的力只垂直於桿；要作圓周運動，需要沿桿指向轉軸的力，但沒有這個力。小珠於是傾向沿直線（切線）運動，離轉軸越來越遠，看起來像沿桿向外滑。沒有向外的離心力；桿不會沿桿向外推；桿水平，重量向下，沒有沿桿的分量。',
   r'The rod is smooth, so its force on the bead is only perpendicular to the rod. Circular motion needs a force along the rod towards the axis, and there is none. The bead therefore tends to move in a straight line (along a tangent), getting farther from the axis, which looks like sliding outwards along the rod. There is no outward centrifugal force; the rod cannot push along itself; the rod is horizontal, so the weight (downwards) has no component along it.')

# L24 中：氣墊桌上的圓盤撞桌邊
lt = nx()
sq3 = math.sqrt(3)
cands = [(0.0, 2.0), (0.866, 2.0), (3.0, 1.732), (2.309, -2.0)]
mp24 = dict(lab4(lt, cands))
lc = 'WXYZ'['ABCD'.index(lt)]
mcl(2,
    r'一個小圓盤在光滑的氣墊桌上以細線繫於桌中央的釘子 O，沿逆時針方向作勻速圓周運動（俯視圖如下，不按比例）。小圓盤經過 P 點時細線被燒斷。小圓盤會撞向桌邊上哪一點？',
    r'A small puck on a smooth air table is tied by a thread to a pin O at the centre of the table and moves anticlockwise in uniform circular motion (top view below, not to scale). The thread is burnt through as the puck passes point P. Which point on the edge of the table will the puck hit?',
    lt,
    r'細線燒斷後水平方向沒有力，小圓盤沿 P 點的切線方向（垂直於 OP，與轉動方向一致）作直線運動，撞向 %s。沿 OP 方向向外會撞向右邊的點（「離心」錯誤）；正上方的點假設小圓盤向北運動；下方的點是相反的切線方向。' % lc,
    r'After the thread is burnt there is no horizontal force, so the puck moves in a straight line along the tangent at P (perpendicular to OP, in the sense of rotation) and hits %s. Moving outwards along OP would hit the point on the right (the ‘centrifugal’ error); the point straight above assumes the puck moves due north; the point at the bottom is along the opposite tangent.' % lc,
    **figs(puck_table, mp24))
assert 'ABCD'['WXYZ'.index([k for k, v in mp24.items() if v == (0.0, 2.0)][0])] == lt

# L25 中：豎直投石帶
lt = nx()
mp25 = dict(lab4(lt, [90, 0, 270, 180]))
lc = 'WXYZ'['ABCD'.index(lt)]
mcl(2,
    r'一名學生用投石帶令一塊石頭在豎直平面上沿順時針方向作圓周運動（側視圖如下）。他想石頭放開後以水平速度向右飛出。他應在哪一點放開石頭？',
    r'A student uses a sling to whirl a stone clockwise in a vertical circle (side view below). He wants the stone to fly off with a horizontal velocity to the right after release. At which point should he release the stone?',
    lt,
    r'放開一刻石頭的速度沿切線方向。順時針轉動時：最高點速度向右（%s），最右點速度向下，最低點速度向左，最左點速度向上。在最右點放開是以為石頭會沿半徑向外飛出。' % lc,
    r'At release the stone’s velocity is along the tangent. For clockwise rotation: at the top the velocity is to the right (%s); at the rightmost point it is downwards; at the bottom it is to the left; at the leftmost point it is upwards. Releasing at the rightmost point assumes the stone flies out along the radius.' % lc,
    **figs(lambda L: vcircle(L, 'cw', mp25, extra=r'\node[font=\footnotesize] at (0,-2.2) {%s};' % VIEW[L]['side'])))
assert 'ABCD'['WXYZ'.index([k for k, v in mp25.items() if v == 90][0])] == lt

# L27 中：拱橋頂離開路面
r_ = 15.0
v0 = math.sqrt(G * r_)
mcn(2,
    r'一條拱橋的頂部可視為半徑 15 m 的豎直圓弧。一輛汽車駛過拱橋頂。' + GZ + r'汽車的速率至少要多大，才會在橋頂離開路面？',
    r'The top of a hump-backed bridge can be taken as a vertical circular arc of radius 15 m. A car drives over the top of the bridge. ' + GE + r' What is the minimum speed at which the car would leave the road surface at the top?',
    [v0, math.sqrt(2 * G * r_), G * r_, math.sqrt(G / r_)], 'm s$^{-1}$',
    r'在橋頂：$mg-N=\dfrac{mv^2}{r}$。速率越大，$N$ 越小；$N=0$ 時只有重量提供向心力，$v=\sqrt{gr}=\sqrt{9.81\times15}=%s$ m s$^{-1}$。速率再大，重量不足以提供所需的向心力，汽車便離開路面（不是被「離心力」拋起）。%s：誤用 $\sqrt{2gr}$；%s：漏了開方；%s：算出的是 $\sqrt{g/r}$（單位為 s$^{-1}$）。' % (f(v0), f(math.sqrt(2 * G * r_)), f(G * r_), f(math.sqrt(G / r_))),
    r'At the top: $mg-N=\dfrac{mv^2}{r}$. The faster the car, the smaller $N$; when $N=0$ the weight alone provides the centripetal force, $v=\sqrt{gr}=\sqrt{9.81\times15}=%s$ m s$^{-1}$. Any faster and the weight is not enough to provide the required centripetal force, so the car leaves the road (it is not thrown up by a ‘centrifugal force’). %s: used $\sqrt{2gr}$; %s: no square root; %s: this is $\sqrt{g/r}$ (unit s$^{-1}$).' % (f(v0), f(math.sqrt(2 * G * r_)), f(G * r_), f(math.sqrt(G / r_))))

# L29 中：脫水時衣物留下、水離開
lt = nx()
mc(2,
   r'洗衣機脫水時，衣物留在內筒中隨內筒轉動，但水卻穿過筒壁的小孔離開。以下哪一項最能解釋為何衣物不會離開內筒？',
   r'When a washing machine spins, the clothes stay in the drum and turn with it, but water leaves through the small holes in the drum wall. Which of the following best explains why the clothes do not leave the drum?',
   ('筒壁對衣物施加指向轉軸的正向反作用力，提供衣物所需的向心力；在小孔處，沒有足夠的力提供水所需的向心力。',
    'The drum wall exerts a normal reaction on the clothes towards the axis, providing the centripetal force they need; at the holes there is not enough force to provide the centripetal force needed by the water.'),
   [('衣物所受的離心力比水所受的小。', 'The centrifugal force on the clothes is smaller than that on the water.'),
    ('衣物的質量較大，所以不需要向心力。', 'The clothes have a larger mass, so they need no centripetal force.'),
    ('衣物的角速度比內筒的小。', 'The angular speed of the clothes is smaller than that of the drum.')], lt,
   r'衣物被筒壁擋住，筒壁的正向反作用力（指向轉軸）提供向心力，所以衣物隨內筒作圓周運動。水在小孔處沒有筒壁推它，衣物的附着力又不足，所以水沿切線方向穿過小孔離開。沒有「離心力」；任何作圓周運動的物體都需要向心力；衣物與內筒一起轉，角速度相同。',
   r'The clothes are held by the wall, whose normal reaction (towards the axis) provides the centripetal force, so they move in a circle with the drum. At a hole nothing from the wall pushes on the water and the adhesion of the clothes is not enough, so the water leaves through the hole along a tangent. There is no ‘centrifugal force’; every object in circular motion needs a centripetal force; the clothes turn with the drum at the same angular speed.')

# L30 中：頭頂轉動網球後放手（判斷）
lt = nx()
mc(2,
   r'一名學生在頭頂上方把一個繫於繩上的網球在水平面上轉動（繩可視為水平），然後放手。忽略空氣阻力，以下哪些有關網球放手後的陳述是正確的？\\(1) 網球的水平速度保持不變。\\(2) 從上俯視，網球沿放手一刻的切線方向作直線運動。\\(3) 網球在豎直方向上作由靜止開始的自由下落。',
   r'A student whirls a tennis ball on a string in a horizontal circle above his head (the string can be taken as horizontal) and then lets go. Neglecting air resistance, which of the following statements about the ball after release are correct?\\(1) The horizontal velocity of the ball stays constant.\\(2) Seen from above, the ball moves in a straight line along the tangent at the instant of release.\\(3) Vertically, the ball falls freely starting from rest.',
   o3('123'), [o3('12'), o3('2'), o3('23')], lt,
   r'放手後只受重量（豎直向下），水平方向沒有力，水平速度不變，從上看沿切線作直線運動，(1)、(2) 正確。放手時速度水平，豎直方向初速度為零，所以豎直方向作由靜止開始的自由下落，(3) 正確。',
   r'After release only the weight (vertically downwards) acts. There is no horizontal force, so the horizontal velocity is constant and, seen from above, the ball moves in a straight line along the tangent: (1) and (2) are correct. The velocity at release is horizontal, so the initial vertical velocity is zero and the ball falls freely from rest vertically: (3) is correct.')

# L31 中：榨汁機
rpm_, r_ = 6000, 0.080
w = rpm_ * 2 * math.pi / 60
v_ = r_ * w
mcn(2,
    r'一部榨汁機的濾網籃每分鐘轉 6000 圈，籃的半徑為 0.080 m。果汁穿過濾網邊緣的小孔時的速率是多少？',
    r'The mesh basket of a juicer rotates at 6000 revolutions per minute. The radius of the basket is 0.080 m. What is the speed of the juice as it passes through the small holes at the edge of the mesh?',
    [v_, r_ * rpm_, r_ * rpm_ / 60, r_ * rpm_ * 2 * math.pi], 'm s$^{-1}$',
    r'$\omega=\dfrac{6000\times2\pi}{60}=%s$ rad s$^{-1}$，$v=r\omega=0.080\times%s=%s$ m s$^{-1}$。%s：直接用 6000 乘 $r$；%s：只除以 60，漏了 $2\pi$；%s：乘了 $2\pi$ 但漏了除以 60。' % (f(w), f(w), f(v_), f(r_ * rpm_), f(r_ * rpm_ / 60), f(r_ * rpm_ * 2 * math.pi)),
    r'$\omega=\dfrac{6000\times2\pi}{60}=%s$ rad s$^{-1}$, $v=r\omega=0.080\times%s=%s$ m s$^{-1}$. %s: 6000 used directly; %s: divided by 60 but $2\pi$ omitted; %s: multiplied by $2\pi$ but forgot to divide by 60.' % (f(w), f(w), f(v_), f(r_ * rpm_), f(r_ * rpm_ / 60), f(r_ * rpm_ * 2 * math.pi)))

# ---------- 難 ----------
# L18 難：繩斷後與圓心的距離
r_, v_, t_ = 0.60, 2.0, 0.40
dd = math.sqrt(r_ ** 2 + (v_ * t_) ** 2)
mcn(3,
    r'一個小球以長 0.60 m 的輕繩繫於光滑水平桌面上的釘子 O，以 2.0 m s$^{-1}$ 的速率作勻速圓周運動。繩突然斷掉。繩斷後 0.40 s，小球與 O 的距離是多少？（小球仍在桌面上。）',
    r'A small ball is tied by a light string of length 0.60 m to a nail O on a smooth horizontal table and moves in uniform circular motion at 2.0 m s$^{-1}$. The string suddenly breaks. What is the distance of the ball from O 0.40 s after the break? (The ball is still on the table.)',
    [dd, r_ + v_ * t_, v_ * t_, r_], 'm',
    r'繩斷後小球沿切線以 2.0 m s$^{-1}$ 作直線運動，0.40 s 內移動 $2.0\times0.40=0.80$ m。切線垂直於半徑，所以距離 $=\sqrt{0.60^2+0.80^2}=%s$ m。1.40 m：以為小球沿半徑向外移動；0.800 m：只算了移動距離；0.600 m：以為小球仍在原來的圓周上。' % f(dd),
    r'After the break the ball moves in a straight line along the tangent at 2.0 m s$^{-1}$, covering $2.0\times0.40=0.80$ m in 0.40 s. The tangent is perpendicular to the radius, so the distance $=\sqrt{0.60^2+0.80^2}=%s$ m. 1.40 m: assumes the ball moves outwards along the radius; 0.800 m: only the distance moved; 0.600 m: assumes the ball stays on the original circle.' % f(dd))

# L28 難：在旋轉平台上沿半徑拋球
lt = nx()
mc(3,
   r'一個水平旋轉平台沿逆時針方向勻速轉動（從上俯視）。站在平台邊緣的一名小孩把一個球相對於自己沿半徑方向向外（背離轉軸）拋出。從地面上俯視，球離開小孩的手一刻的速度沿哪一個方向？',
   r'A horizontal roundabout rotates anticlockwise at constant speed (seen from above). A child standing at its edge throws a ball radially outwards (away from the axis) relative to himself. Seen from above by an observer on the ground, in which direction is the ball’s velocity at the instant it leaves the child’s hand?',
   ('介乎沿半徑向外與平台轉動方向的切線之間', 'Between radially outwards and the tangent in the direction of rotation'),
   [('沿半徑向外', 'Radially outwards'),
    ('沿平台轉動方向的切線', 'Along the tangent in the direction of rotation'),
    ('介乎沿半徑向外與轉動方向相反的切線之間', 'Between radially outwards and the tangent opposite to the rotation')], lt,
   r'拋出前，球已隨小孩以速度 $v$ 沿轉動方向的切線運動。從地面看，球的速度 = 小孩的速度（沿切線）+ 球相對小孩的速度（沿半徑向外），合速度介乎兩者之間。「沿半徑向外」忽略了球原有的切線速度；「只沿切線」忽略了拋出的速度；方向相反的切線與轉動方向不符。',
   r'Before the throw the ball is already moving with the child at speed $v$ along the tangent in the direction of rotation. From the ground, the ball’s velocity = the child’s velocity (along the tangent) + the ball’s velocity relative to the child (radially outwards), so the resultant lies between the two. ‘Radially outwards’ ignores the tangential velocity; ‘along the tangent’ ignores the throw; the opposite tangent is against the rotation.')

# L33 難：豎直圓周底點繩斷
m_, r_, Tm = 0.50, 1.0, 20.0
vb = math.sqrt((Tm - m_ * G) * r_ / m_)
mcn(3,
    r'一個質量 0.50 kg 的小球繫於長 1.0 m 的輕繩一端，在豎直平面上作圓周運動。繩所受的張力超過 20 N 便會斷掉。小球的速率慢慢增加，繩最終在小球經過最低點時斷掉。' + GZ + r'繩斷時小球在最低點的速率至少是多少？',
    r'A small ball of mass 0.50 kg is tied to one end of a light string of length 1.0 m and moves in a vertical circle. The string breaks if the tension exceeds 20 N. The speed of the ball is increased slowly and the string finally breaks as the ball passes the lowest point. ' + GE + r' What is the minimum speed of the ball at the lowest point when the string breaks?',
    [vb, math.sqrt(Tm * r_ / m_), math.sqrt((Tm + m_ * G) * r_ / m_), (Tm - m_ * G) * r_ / m_], 'm s$^{-1}$',
    r'張力在最低點最大（$T-mg=\dfrac{mv^2}{r}$），所以繩在最低點最先斷。$20-0.50(9.81)=\dfrac{0.50v^2}{1.0}$，$v=%s$ m s$^{-1}$。%s：漏了重量；%s：用了最高點的式子 $T+mg$；%s：漏了開方。' % (f(vb), f(math.sqrt(Tm * r_ / m_)), f(math.sqrt((Tm + m_ * G) * r_ / m_)), f((Tm - m_ * G) * r_ / m_)),
    r'The tension is greatest at the lowest point ($T-mg=\dfrac{mv^2}{r}$), so the string breaks there first. $20-0.50(9.81)=\dfrac{0.50v^2}{1.0}$, $v=%s$ m s$^{-1}$. %s: weight omitted; %s: used the top-point equation $T+mg$; %s: no square root.' % (f(vb), f(math.sqrt(Tm * r_ / m_)), f(math.sqrt((Tm + m_ * G) * r_ / m_)), f((Tm - m_ * G) * r_ / m_)))

# L34 難：豎直圓周底點繩斷後落地
hc, r_, w = 1.50, 0.60, 8.0
v_ = r_ * w
h_ = hc - r_
t_ = math.sqrt(2 * h_ / G)
d_ = v_ * t_
mcn(3,
    r'一個小球繫於長 0.60 m 的輕繩，在豎直平面上以角速度 8.0 rad s$^{-1}$ 作圓周運動，圓心離水平地面 1.50 m。小球經過最低點時繩斷掉。' + GZA + r'小球落地點與繩斷時小球位置之間的水平距離是多少？',
    r'A small ball on a light string of length 0.60 m moves in a vertical circle with angular speed 8.0 rad s$^{-1}$. The centre of the circle is 1.50 m above level ground. The string breaks as the ball passes the lowest point. ' + GEA + r' What is the horizontal distance between the point where the ball lands and the position of the ball when the string breaks?',
    [d_, v_ * math.sqrt(2 * hc / G), w * t_, v_ * math.sqrt(h_ / G)], 'm',
    r'$v=r\omega=0.60\times8.0=%s$ m s$^{-1}$（水平）；最低點離地 $1.50-0.60=0.90$ m，$t=\sqrt{\dfrac{2(0.90)}{9.81}}=%s$ s；距離 $=vt=%s$ m。%s m：用了圓心高度 1.50 m；%s m：把 $\omega$ 當作速率；%s m：用了 $t=\sqrt{h/g}$。' % (f(v_), f(t_), f(d_), f(v_ * math.sqrt(2 * hc / G)), f(w * t_), f(v_ * math.sqrt(h_ / G))),
    r'$v=r\omega=0.60\times8.0=%s$ m s$^{-1}$ (horizontal); the lowest point is $1.50-0.60=0.90$ m above the ground, $t=\sqrt{\dfrac{2(0.90)}{9.81}}=%s$ s; distance $=vt=%s$ m. %s m: used the height of the centre, 1.50 m; %s m: took $\omega$ as the speed; %s m: used $t=\sqrt{h/g}$.' % (f(v_), f(t_), f(d_), f(v_ * math.sqrt(2 * hc / G)), f(w * t_), f(v_ * math.sqrt(h_ / G))))

# L35 難：太空中旋轉的環形太空站
lt = nx()
mc(3,
   r'一個環形太空站在太空中繞其中心軸轉動（假設站內物體除接觸力外不受其他力）。一名太空人站在環的外壁（地板）上，把手中的一個扳手放開（沒有拋擲）。以下哪些陳述是正確的？\\(1) 放開後沒有力作用於扳手。\\(2) 從一個不隨太空站轉動的觀察者看來，扳手放開後沿直線運動。\\(3) 放開前，太空人的手對扳手施加一個指向轉軸的力。',
   r'A ring-shaped space station in space rotates about its central axis (assume that objects in the station experience no forces other than contact forces). An astronaut standing on the outer wall (the floor) of the ring lets go of a spanner in her hand (without throwing it). Which of the following statements are correct?\\(1) No force acts on the spanner after release.\\(2) To an observer who does not rotate with the station, the spanner moves in a straight line after release.\\(3) Before release, the astronaut’s hand exerts a force on the spanner towards the axis.',
   o3('123'), [o3('12'), o3('23'), o3('1')], lt,
   r'放開前扳手隨太空人作圓周運動，所需向心力由手提供，方向指向轉軸，(3) 正確。放開後扳手不再與任何物體接觸，沒有力作用，(1) 正確；按牛頓第一定律，扳手沿放開點的切線作勻速直線運動，(2) 正確。太空人看見扳手「落」向地板，只是因為地板轉動而扳手沿直線前進。',
   r'Before release the spanner moves in a circle with the astronaut; the centripetal force is provided by her hand, towards the axis: (3) is correct. After release the spanner touches nothing, so no force acts: (1) is correct; by Newton’s first law the spanner moves at constant velocity in a straight line along the tangent: (2) is correct. The astronaut sees it ‘fall’ to the floor only because the floor turns while the spanner goes straight.')

# L36 難：兩粒水滴離開時的角速度比
r1, r2, w2 = 0.10, 0.25, 20.0
w1 = w2 * math.sqrt(r2 / r1)
mcn(3,
    r'兩粒質量相同的水滴附在一個水平轉盤上，與轉軸的距離分別為 0.10 m 及 0.25 m，轉盤對兩粒水滴可提供的最大附着力相同。轉盤的角速度慢慢增加，距離 0.25 m 的水滴在角速度為 20 rad s$^{-1}$ 時離開。距離 0.10 m 的水滴在角速度為多少時離開？',
    r'Two water drops of the same mass cling to a horizontal turntable at 0.10 m and 0.25 m from the axis, and the maximum adhesive force on each drop is the same. The angular speed is increased slowly, and the drop at 0.25 m leaves when the angular speed is 20 rad s$^{-1}$. At what angular speed does the drop at 0.10 m leave?',
    [w1, w2 * r2 / r1, w2 * math.sqrt(r1 / r2), w2 * r1 / r2], 'rad s$^{-1}$',
    r'離開時 $m\omega^2r=F_\text{max}$（相同），所以 $\omega^2r$ 相同：$\omega_1=20\sqrt{\dfrac{0.25}{0.10}}=%s$ rad s$^{-1}$。%s：漏了開方；%s、%s：比例倒轉（以為內側水滴先離開）。' % (f(w1), f(w2 * r2 / r1), f(w2 * math.sqrt(r1 / r2)), f(w2 * r1 / r2)),
    r'On leaving, $m\omega^2r=F_\text{max}$ (the same), so $\omega^2r$ is the same: $\omega_1=20\sqrt{\dfrac{0.25}{0.10}}=%s$ rad s$^{-1}$. %s: no square root; %s, %s: ratio inverted (as if the inner drop left first).' % (f(w1), f(w2 * r2 / r1), f(w2 * math.sqrt(r1 / r2)), f(w2 * r1 / r2)))


def bowl(L, th=55, lab=r'$\theta$', forces=False, rlab=None):
    """半球形碗的豎直截面：小球在內壁上，半徑與豎直線成 th。"""
    R = 2.0
    b = PIC + r'\draw[thick] (%.3f,0) arc[start angle=180,end angle=360,radius=%g];' % (-R, R)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,0) (%.3f,0) -- (%.3f,0);' % (-R - 0.3, -R, R, R + 0.3)
    b += r'\fill (0,0) circle (1.5pt); \node[above left,inner sep=2pt] at (0,0) {C};'
    b += r'\draw[dashed] (0,0.3) -- (0,%.3f);' % (-R - 0.2)
    a = -90 + th
    bx, by = (R - 0.15) * cs(a)[0], (R - 0.15) * cs(a)[1]
    b += r'\draw[thin] (0,0) -- (%.3f,%.3f);' % (bx, by)
    b += r'\fill[gray!50] (%.3f,%.3f) circle (0.15); \draw (%.3f,%.3f) circle (0.15);' % (bx, by, bx, by)
    b += r'\draw (0,-0.6) arc[start angle=-90,end angle=%g,radius=0.6]; \node at (%.3f,%.3f) {%s};' % (a, 0.85 * cs(-90 + th / 2)[0], 0.85 * cs(-90 + th / 2)[1], lab)
    b += r'\draw[dashed] (0,%.3f) -- (%.3f,%.3f);' % (by, bx - 0.15, by)
    if rlab:
        b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (bx / 2, by, rlab)
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.6, '豎直截面' if L == 'zh' else 'vertical cross-section')
    return b + END


# =====================================================================
# 向心力的來源 —— MC（17 題）
# =====================================================================
TP = 'source'

# S1 易：水平圓形鋼線上的珠
lt = nx()
mc(1,
   r'一顆小珠穿在一個固定的水平圓形光滑鋼線圈上，以勻速率沿鋼線圈運動。哪一個力提供小珠所需的向心力？',
   r'A small bead is threaded on a fixed, smooth, horizontal circular wire loop and moves round the loop at constant speed. Which force provides the centripetal force on the bead?',
   ('鋼線對小珠的力的水平分量', 'The horizontal component of the force from the wire on the bead'),
   [('小珠的重量', 'The weight of the bead'),
    ('鋼線與小珠之間的摩擦力', 'Friction between the wire and the bead'),
    ('一個向外的離心力', 'An outward centrifugal force')], lt,
   r'鋼線對小珠的正向反作用力有豎直分量（平衡重量）和水平分量（指向圓心），後者提供向心力。重量豎直向下，沒有指向圓心的分量；鋼線光滑，沒有摩擦力；離心力並不存在，而且方向向外。',
   r'The normal reaction from the wire has a vertical component (balancing the weight) and a horizontal component (towards the centre); the latter provides the centripetal force. The weight is vertical and has no component towards the centre; the wire is smooth, so there is no friction; a centrifugal force does not exist and would point outwards anyway.')

# S2 易：小孩拉着轉盤扶手
lt = nx()
mc(1,
   r'遊樂場的水平轉盤以勻速轉動，一名小孩站在轉盤上，雙手拉着固定在轉盤上的扶手，隨轉盤作勻速圓周運動。轉盤表面很滑，摩擦力可略去不計。哪一個力提供小孩所需的向心力？',
   r'A horizontal playground roundabout rotates steadily. A child stands on it holding a handrail fixed to the roundabout and moves with it in uniform circular motion. The surface of the roundabout is very slippery, so friction can be neglected. Which force provides the centripetal force needed by the child?',
   ('扶手對小孩雙手向內的拉力', 'The inward pull of the handrail on the child’s hands'),
   [('小孩的重量', 'The weight of the child'),
    ('小孩雙手對扶手向外的拉力', 'The outward pull of the child’s hands on the handrail'),
    ('轉盤對小孩向上的正向反作用力', 'The upward normal reaction of the roundabout on the child')], lt,
   r'向心力必須是作用於小孩、指向圓心的力。轉盤光滑，唯一的水平力是扶手對小孩向內（指向轉軸）的拉力，它提供向心力。小孩拉扶手的力作用於扶手，不是作用於小孩，而且方向向外；重量及正向反作用力都是豎直的，互相平衡。',
   r'The centripetal force must be a force on the child pointing towards the centre. The roundabout is smooth, so the only horizontal force is the inward pull of the handrail on the child (towards the axis), which provides the centripetal force. The pull of the child on the handrail acts on the handrail, not on the child, and points outwards; the weight and the normal reaction are vertical and balance each other.')

# S4 易：隔離體圖
lt = nx()
mc(1,
   r'一個小球以輕繩繫於光滑水平桌面上的釘子，在桌面上作勻速圓周運動。畫小球的隔離體圖時，應畫出哪些力？',
   r'A small ball tied by a light string to a nail on a smooth horizontal table moves in uniform circular motion on the table. Which forces should be drawn on the free-body diagram of the ball?',
   ('重量、桌面的正向反作用力、繩的張力', 'weight, normal reaction from the table, tension in the string'),
   [('重量、桌面的正向反作用力、繩的張力、向心力', 'weight, normal reaction from the table, tension in the string, centripetal force'),
    ('重量、桌面的正向反作用力、繩的張力、離心力', 'weight, normal reaction from the table, tension in the string, centrifugal force'),
    ('重量、繩的張力、向心力', 'weight, tension in the string, centripetal force')], lt,
   r'隔離體圖只畫真實的力（由其他物體施加）。向心力不是另一個力，而是合力的名稱，此例中由張力提供，不可重複畫出；離心力並不存在。桌面的正向反作用力與重量平衡，不可漏畫。',
   r'A free-body diagram shows only real forces exerted by other bodies. The centripetal force is not an extra force but the name of the resultant force, here provided by the tension, so it must not be drawn again; a centrifugal force does not exist. The normal reaction from the table balances the weight and must not be left out.')

# S5 易：硬幣漏斗捐款箱
lt = nx()
mc(1,
   r'博物館的「漏斗捐款箱」內壁是一個光滑的圓錐面。一枚硬幣投入後，在某一刻沿內壁上的一個水平圓周以勻速率運動。略去摩擦。哪一個力提供硬幣在這一刻所需的向心力？',
   r'The inner surface of a “coin funnel” donation box in a museum is a smooth cone. After a coin is dropped in, at a certain moment it moves at constant speed along a horizontal circle on the inner surface. Neglect friction. Which force provides the centripetal force on the coin at that moment?',
   ('漏斗內壁對硬幣的正向反作用力的水平分量', 'The horizontal component of the normal reaction from the funnel surface'),
   [('漏斗內壁對硬幣的正向反作用力的豎直分量', 'The vertical component of the normal reaction from the funnel surface'),
    ('硬幣的重量', 'The weight of the coin'),
    ('一個向外的離心力', 'An outward centrifugal force')], lt,
   r'正向反作用力垂直於傾斜的漏斗內壁，斜向上並指向軸心，可分解為豎直分量（平衡重量）和水平分量（指向圓周的圓心，提供向心力）。重量豎直向下，沒有水平分量；離心力並不存在，而且方向向外。',
   r'The normal reaction is perpendicular to the sloping funnel surface, pointing upwards and towards the axis. It resolves into a vertical component (balancing the weight) and a horizontal component (towards the centre of the circle), which provides the centripetal force. The weight is vertically downwards with no horizontal component; a centrifugal force does not exist and would point outwards anyway.')

# S16 易：狗在草地上轉圈跑
lt = nx()
mc(1,
   r'一隻狗在水平草地上以勻速率沿圓形路線奔跑。哪一個力提供狗所需的向心力？',
   r'A dog runs at constant speed along a circular path on level grass. Which force provides the centripetal force on the dog?',
   ('地面對狗爪的摩擦力', 'Friction from the ground on the dog’s paws'),
   [('狗爪對地面的推力', 'The push of the dog’s paws on the ground'),
    ('地面對狗的正向反作用力', 'The normal reaction from the ground on the dog'),
    ('狗的重量', 'The weight of the dog')], lt,
   r'作用於狗而指向圓心的水平力只有地面的摩擦力。狗爪推地面的力作用於地面，不是作用於狗；正向反作用力和重量都是豎直的，互相平衡。',
   r'The only horizontal force on the dog towards the centre is friction from the ground. The push of the paws acts on the ground, not on the dog; the normal reaction and the weight are both vertical and balance each other.')

# S3 中：巴士吊環
lt = nx()
mc(2,
   r'一輛巴士在水平路面上以勻速率向左轉彎。車頂扶手上掛着一個吊環（沒有人拉着），吊環隨巴士一同轉彎並保持靜止於某傾斜位置。以下哪一項正確描述吊環的傾斜方向及其向心力的來源？',
   r'A bus turns left at constant speed on a level road. A hanging strap handle (not held by anyone) hangs from the roof rail; it turns with the bus and stays at rest in a tilted position relative to the bus. Which of the following correctly describes the direction of tilt of the handle and the source of its centripetal force?',
   ('吊環向右（彎外）傾斜；向心力由帶子張力的水平分量提供', 'It tilts to the right (outside of the bend); the centripetal force is provided by the horizontal component of the tension in the strap'),
   [('吊環向左（彎內）傾斜；向心力由帶子張力的水平分量提供', 'It tilts to the left (inside of the bend); the centripetal force is provided by the horizontal component of the tension in the strap'),
    ('吊環向右（彎外）傾斜；向心力由離心力提供', 'It tilts to the right (outside of the bend); the centripetal force is provided by the centrifugal force'),
    ('吊環保持豎直；向心力由吊環的重量提供', 'It hangs vertically; the centripetal force is provided by the weight of the handle')], lt,
   r'吊環需要指向左方（圓心）的水平力。只有帶子的張力可提供水平分量，所以帶子的下端必須偏向右方，張力才會斜向左上方，即吊環向彎外傾斜。若吊環豎直，張力沒有水平分量；離心力並不存在；重量豎直，不能提供水平的向心力。',
   r'The handle needs a horizontal force towards the left (the centre). Only the strap tension can have a horizontal component, so the lower end of the strap must swing to the right, making the tension point up and to the left: the handle tilts outwards. If it hung vertically the tension would have no horizontal component; there is no centrifugal force; the weight is vertical and cannot provide a horizontal centripetal force.')

# S6 中：飛車走壁
lt = nx()
mc(2,
   r'在「飛車走壁」表演中，電單車手在一個大圓筒的豎直內壁上，沿水平圓周以勻速率行駛，沒有向下滑。哪一個力提供電單車（連車手）所需的向心力？',
   r'In a “wall of death” show, a motorcyclist rides at constant speed along a horizontal circle on the vertical inner wall of a large cylinder without sliding down. Which force provides the centripetal force on the motorcycle (with rider)?',
   ('筒壁對輪胎的正向反作用力', 'The normal reaction from the wall on the tyres'),
   [('筒壁對輪胎的摩擦力', 'The friction from the wall on the tyres'),
    ('電單車（連車手）的重量', 'The weight of the motorcycle (with rider)'),
    ('引擎的推力', 'The thrust of the engine')], lt,
   r'筒壁豎直，正向反作用力垂直於筒壁，水平指向圓筒的軸心，提供向心力。筒壁對輪胎沿豎直方向的摩擦力與重量平衡，令電單車不會滑下；重量豎直向下；引擎推力沿運動方向（切線），不指向圓心。',
   r'The wall is vertical, so its normal reaction is perpendicular to the wall, pointing horizontally towards the axis of the cylinder; it provides the centripetal force. The vertical friction from the wall on the tyres balances the weight so the motorcycle does not slide down; the weight is vertically downwards; the thrust of the engine is along the direction of motion (tangential), not towards the centre.')

# S7 中：環形路軌最高點的玩具車
lt = nx()
mc(2,
   r'一架玩具車沿豎直環形路軌的內側行駛，以大於最低所需的速率經過環的最高點（車頂向下）。在最高點，哪些力提供玩具車所需的向心力？',
   r'A toy car runs round the inside of a vertical loop track and passes the top of the loop (upside down) at a speed greater than the minimum needed. At the top, which forces provide the centripetal force on the car?',
   ('重量及路軌對車的正向反作用力，兩者都向下', 'The weight and the normal reaction from the track on the car, both downwards'),
   [('只有重量', 'The weight only'),
    ('路軌對車向上的正向反作用力減去重量', 'The upward normal reaction from the track minus the weight'),
    ('只有一個向下的向心力', 'Only a downward centripetal force')], lt,
   r'在最高點，路軌在車的上方，正向反作用力把車向下推（指向圓心），重量也向下：$N+mg=\dfrac{mv^2}{r}$。只有在最低所需速率時 $N=0$，才只由重量提供。路軌在車上方，不會向上推車。向心力不是另一個力。',
   r'At the top the track is above the car, so the normal reaction pushes the car downwards (towards the centre), and the weight is also downwards: $N+mg=\dfrac{mv^2}{r}$. Only at the minimum speed is $N=0$ and the weight alone provides it. The track is above the car and cannot push it upwards. The centripetal force is not an extra force.')

# S8 中：鞦韆最低點（判斷）
lt = nx()
mc(2,
   r'一名小孩坐在鞦韆上擺動。當鞦韆經過最低點時，以下哪些陳述是正確的？\\(1) 繩的總張力大於小孩與座板的總重量。\\(2) 作用於小孩及座板的合力向上。\\(3) 除了張力和重量外，還有一個向心力作用於小孩及座板。',
   r'A child sits on a swing and swings to and fro. As the swing passes the lowest point, which of the following statements are correct?\\(1) The total tension in the ropes is greater than the total weight of the child and the seat.\\(2) The resultant force on the child and the seat is upwards.\\(3) Besides the tension and the weight, a centripetal force acts on the child and the seat.',
   o3('12'), [o3('1'), o3('2'), o3('123')], lt,
   r'在最低點，圓心在上方，向心力（合力）向上：$T-mg=\dfrac{mv^2}{r}>0$，所以 $T>mg$，(1)、(2) 正確。向心力就是 $T$ 與 $mg$ 的合力，不是第三個力，(3) 錯。',
   r'At the lowest point the centre is above, so the centripetal (resultant) force is upwards: $T-mg=\dfrac{mv^2}{r}>0$, so $T>mg$: (1) and (2) are correct. The centripetal force is the resultant of $T$ and $mg$, not a third force: (3) is wrong.')

# S9 中：旋轉太空站
lt = nx()
mc(2,
   r'一個環形太空站在太空中繞其中心軸轉動（假設站內物體除接觸力外不受其他力）。一名太空人站在環的外壁上（作為地板），隨太空站作勻速圓周運動。哪一個力提供太空人所需的向心力？',
   r'A ring-shaped space station in space rotates about its central axis (assume that objects in the station experience no forces other than contact forces). An astronaut stands on the outer wall of the ring (which acts as the floor) and moves in uniform circular motion with the station. Which force provides the centripetal force on the astronaut?',
   ('地板對太空人的正向反作用力，指向轉軸', 'The normal reaction from the floor on the astronaut, towards the axis'),
   [('地板對太空人的正向反作用力，背離轉軸', 'The normal reaction from the floor on the astronaut, away from the axis'),
    ('太空人的重量', 'The weight of the astronaut'),
    ('作用於太空人的離心力', 'The centrifugal force on the astronaut')], lt,
   r'外壁在太空人「腳下」，即在他離轉軸較遠的一方；正向反作用力把他推向轉軸，提供向心力。正向反作用力不可能背離轉軸（地板只能推、不能拉）；題目假設除接觸力外沒有其他力，所以不用考慮重量；離心力並不存在。',
   r'The outer wall is ‘under’ the astronaut’s feet, on the side farther from the axis; its normal reaction pushes him towards the axis, providing the centripetal force. The normal reaction cannot point away from the axis (the floor can only push, not pull); we are told there are no forces other than contact forces, so weight does not come in; a centrifugal force does not exist.')

# S11 中：巴士吊環角度
v_, r_ = 8.0, 25.0
th = math.degrees(math.atan(v_ ** 2 / (r_ * G)))
mcd(2,
    r'一輛巴士在水平路面上以 8.0 m s$^{-1}$ 沿半徑 25 m 的彎道行駛。車頂掛着的一個吊環隨巴士轉彎，相對巴士靜止。' + GZ + r'吊環的帶子與豎直線所成的角度是多少？',
    r'A bus travels round a bend of radius 25 m on a level road at 8.0 m s$^{-1}$. A strap handle hanging from the roof turns with the bus and is at rest relative to the bus. ' + GE + r' What is the angle between the strap and the vertical?',
    [th, math.degrees(math.asin(v_ ** 2 / (r_ * G))), 90 - th, math.degrees(math.atan(v_ / (r_ * G)))],
    r'張力的豎直分量平衡重量：$T\cos\theta=mg$；水平分量提供向心力：$T\sin\theta=\dfrac{mv^2}{r}$。所以 $\tan\theta=\dfrac{v^2}{rg}=\dfrac{8.0^2}{25\times9.81}$，$\theta=%s^\circ$。$%s^\circ$：誤用 $\sin\theta$；$%s^\circ$：求了與水平線的角度；$%s^\circ$：漏了 $v$ 的平方。' % (f(th), f(math.degrees(math.asin(v_ ** 2 / (r_ * G)))), f(90 - th), f(math.degrees(math.atan(v_ / (r_ * G))))),
    r'The vertical component of the tension balances the weight: $T\cos\theta=mg$; the horizontal component provides the centripetal force: $T\sin\theta=\dfrac{mv^2}{r}$. So $\tan\theta=\dfrac{v^2}{rg}=\dfrac{8.0^2}{25\times9.81}$, $\theta=%s^\circ$. $%s^\circ$: used $\sin\theta$; $%s^\circ$: the angle with the horizontal; $%s^\circ$: $v$ not squared.' % (f(th), f(math.degrees(math.asin(v_ ** 2 / (r_ * G)))), f(90 - th), f(math.degrees(math.atan(v_ / (r_ * G))))))

# S12 中：實驗室離心機（原為太空站，改情境）
m_, r_, rpm = 2.0e-3, 0.10, 3000
w = rpm * 2 * math.pi / 60
N_ = m_ * w ** 2 * r_
mcn(2,
    r'一部實驗室離心機令試管在水平面上繞豎直軸轉動，每分鐘轉 3000 圈。試管底部與轉軸相距 0.10 m，管底有一團質量 2.0 g 的沉澱物隨試管轉動。試管底部對沉澱物的水平力是多少？',
    r'A laboratory centrifuge spins test tubes in a horizontal plane about a vertical axis at 3000 revolutions per minute. The bottom of a tube is 0.10 m from the axis, and a lump of sediment of mass 2.0 g at the bottom moves round with the tube. What is the horizontal force from the bottom of the tube on the sediment?',
    [N_, m_ * w * r_, m_ * w ** 2 * (r_ * 100), (m_ * 1000) * w ** 2 * r_], 'N',
    r'試管底部的力提供全部向心力：$\omega=\dfrac{3000\times2\pi}{60}=%s$ rad s$^{-1}$，$F=m\omega^2r=(2.0\times10^{-3})(%s)^2(0.10)=%s$ N。%s N：漏了 $\omega$ 的平方；%s N：把 $r$ 以 cm（10）代入；%s N：把質量以 g（2.0）代入。' % (f(w), f(w), f(N_), f(m_ * w * r_), f(m_ * w ** 2 * r_ * 100), f(m_ * 1000 * w ** 2 * r_)),
    r'The force from the bottom of the tube provides all the centripetal force: $\omega=\dfrac{3000\times2\pi}{60}=%s$ rad s$^{-1}$, $F=m\omega^2r=(2.0\times10^{-3})(%s)^2(0.10)=%s$ N. %s N: $\omega$ not squared; %s N: $r$ substituted in cm (10); %s N: mass substituted in g (2.0).' % (f(w), f(w), f(N_), f(m_ * w * r_), f(m_ * w ** 2 * r_ * 100), f(m_ * 1000 * w ** 2 * r_)))

# S13 中：水桶在最高點
m_, r_, v_ = 1.2, 0.90, 4.0
N_ = m_ * (v_ ** 2 / r_ - G)
mcn(2,
    r'一個盛有 1.2 kg 水的水桶在豎直平面上作半徑 0.90 m 的圓周運動。水桶經過最高點（桶口向下）時速率為 4.0 m s$^{-1}$。' + GZ + r'在最高點，桶底對水的力是多少？',
    r'A bucket containing 1.2 kg of water is swung in a vertical circle of radius 0.90 m. At the highest point (bucket upside down) its speed is 4.0 m s$^{-1}$. ' + GE + r' At the highest point, what is the force from the bottom of the bucket on the water?',
    [N_, m_ * (v_ ** 2 / r_ + G), m_ * v_ ** 2 / r_, m_ * G], 'N',
    r'在最高點，桶底在水的上方，向下推水；重量也向下。兩者合力提供向心力：$N+mg=\dfrac{mv^2}{r}$，$N=1.2\left(\dfrac{4.0^2}{0.90}-9.81\right)=%s$ N。%s N：把 $mg$ 的符號弄錯；%s N：漏了重量；%s N：以為桶底的力等於水的重量。' % (f(N_), f(m_ * (v_ ** 2 / r_ + G)), f(m_ * v_ ** 2 / r_), f(m_ * G)),
    r'At the top the bucket bottom is above the water and pushes it downwards; the weight is also downwards. Together they provide the centripetal force: $N+mg=\dfrac{mv^2}{r}$, $N=1.2\left(\dfrac{4.0^2}{0.90}-9.81\right)=%s$ N. %s N: wrong sign for $mg$; %s N: weight omitted; %s N: assumed the force equals the weight of the water.' % (f(N_), f(m_ * (v_ ** 2 / r_ + G)), f(m_ * v_ ** 2 / r_), f(m_ * G)))

# S10 難：粗糙傾斜彎道，車速高於設計速率（判斷）
lt = nx()
mc(3,
   r'一條粗糙的傾斜彎道設計成：汽車以速率 $v_0$ 行駛時，不需要摩擦力也能轉彎。一輛汽車以大於 $v_0$ 的速率沿這條彎道轉彎而沒有滑動。以下哪些陳述是正確的？\\(1) 路面對汽車的摩擦力沿斜面向下。\\(2) 正向反作用力的水平分量提供部分向心力。\\(3) 摩擦力的水平分量指向彎道的圓心。',
   r'A rough banked bend is designed so that a car travelling at speed $v_0$ needs no friction to go round it. A car goes round this bend at a speed greater than $v_0$ without slipping. Which of the following statements are correct?\\(1) The friction from the road on the car acts down the slope.\\(2) The horizontal component of the normal reaction provides part of the centripetal force.\\(3) The horizontal component of the friction points towards the centre of the bend.',
   o3('123'), [o3('12'), o3('2'), o3('23')], lt,
   r'速率大於 $v_0$ 時，所需向心力大於正向反作用力的水平分量所能提供的，汽車傾向沿斜面向上（向外）滑，所以摩擦力沿斜面向下，(1) 正確。正向反作用力的水平分量指向圓心，提供部分向心力，(2) 正確。沿斜面向下的摩擦力的水平分量也指向圓心，補足所需的向心力，(3) 正確。',
   r'Above $v_0$ the centripetal force needed is more than the horizontal component of the normal reaction can supply, so the car tends to slide up (outwards along) the slope; friction therefore acts down the slope: (1) is correct. The horizontal component of the normal reaction points to the centre and provides part of the centripetal force: (2) is correct. The friction down the slope also has a horizontal component towards the centre, making up the rest: (3) is correct.')

# S14 難：豎直圓周與圓心同高的位置（判斷）
lt = nx()
mc(3,
   r'一個小球繫於輕繩，在豎直平面上作圓周運動。當小球經過與圓心同一水平的位置時，以下哪些陳述是正確的？\\(1) 繩的張力提供小球所需的向心力。\\(2) 小球的重量沒有指向圓心的分量。\\(3) 作用於小球的合力指向圓心。',
   r'A small ball tied to a light string moves in a vertical circle. As the ball passes the position at the same level as the centre, which of the following statements are correct?\\(1) The tension in the string provides the centripetal force on the ball.\\(2) The weight of the ball has no component towards the centre.\\(3) The resultant force on the ball points towards the centre.',
   o3('12'), [o3('1'), o3('13'), o3('123')], lt,
   r'在該位置，繩水平，張力水平指向圓心；重量豎直向下，與半徑垂直，沒有指向圓心的分量，所以向心力只由張力提供，(1)、(2) 正確。合力是水平張力與豎直重量的合成，斜向下方，不指向圓心（重量令小球的速率改變），(3) 錯。',
   r'At this position the string is horizontal, so the tension points horizontally to the centre; the weight is vertical, perpendicular to the radius, with no component towards the centre. The centripetal force is provided by the tension alone: (1) and (2) are correct. The resultant of the horizontal tension and the vertical weight points obliquely downwards, not to the centre (the weight changes the ball’s speed): (3) is wrong.')

# S15 難：碗內小球的向心力
m_, th = 0.10, 60.0
Fc = m_ * G * math.tan(math.radians(th))
mcn(3,
    r'一個質量 0.10 kg 的小球在光滑半球形碗的內壁上沿水平圓周以勻速率運動。碗的球心 C 與小球的連線與豎直線成 $60^\circ$（見下圖）。' + GZ + r'小球所需的向心力是多少？',
    r'A small ball of mass 0.10 kg moves at constant speed in a horizontal circle on the inner surface of a smooth hemispherical bowl. The line joining the centre C of the bowl to the ball makes $60^\circ$ with the vertical (see the figure). ' + GE + r' What is the centripetal force on the ball?',
    [Fc, m_ * G * math.sin(math.radians(th)), m_ * G * math.cos(math.radians(th)), m_ * G / math.tan(math.radians(th))], 'N',
    r'正向反作用力 $N$ 沿半徑指向 C，與豎直線成 $60^\circ$：$N\cos60^\circ=mg$，$N\sin60^\circ=F_c$，所以 $F_c=mg\tan60^\circ=0.10(9.81)\tan60^\circ=%s$ N。%s N：用了 $mg\sin\theta$（把重量當作 $N$）；%s N：用了 $mg\cos\theta$；%s N：用了 $mg/\tan\theta$（角度用錯）。' % (f(Fc), f(m_ * G * math.sin(math.radians(th))), f(m_ * G * math.cos(math.radians(th))), f(m_ * G / math.tan(math.radians(th)))),
    r'The normal reaction $N$ acts along the radius towards C at $60^\circ$ to the vertical: $N\cos60^\circ=mg$, $N\sin60^\circ=F_c$, so $F_c=mg\tan60^\circ=0.10(9.81)\tan60^\circ=%s$ N. %s N: used $mg\sin\theta$ (taking the weight as $N$); %s N: used $mg\cos\theta$; %s N: used $mg/\tan\theta$ (wrong angle).' % (f(Fc), f(m_ * G * math.sin(math.radians(th))), f(m_ * G * math.cos(math.radians(th))), f(m_ * G / math.tan(math.radians(th)))),
    **figs(bowl, 60, r'$60^\circ$'))

# S17 難：單車在水平路面轉彎（判斷）
lt = nx()
mc(3,
   r'一名單車手在水平路面上以勻速率轉彎，車身向彎內傾斜。以下哪些陳述是正確的？\\(1) 路面對輪胎的摩擦力提供向心力。\\(2) 路面對輪胎的正向反作用力有一個指向圓心的水平分量。\\(3) 如果路面結冰而摩擦力為零，單車手無論怎樣傾斜車身也不能在這水平路面上轉彎。',
   r'A cyclist rounds a bend at constant speed on a level road, leaning into the bend. Which of the following statements are correct?\\(1) Friction from the road on the tyres provides the centripetal force.\\(2) The normal reaction from the road on the tyres has a horizontal component towards the centre.\\(3) If the road were icy with zero friction, the cyclist could not go round the bend on this level road however he leaned.',
   o3('13'), [o3('1'), o3('12'), o3('123')], lt,
   r'路面水平，正向反作用力垂直於路面，即豎直向上，沒有水平分量（車身傾斜不改變這一點），(2) 錯。唯一的水平力是摩擦力，它提供向心力，(1) 正確；沒有摩擦力便沒有指向圓心的力，不能轉彎，(3) 正確。',
   r'The road is level, so the normal reaction is perpendicular to it, i.e. vertically upwards, with no horizontal component (leaning does not change this): (2) is wrong. The only horizontal force is friction, which provides the centripetal force: (1) is correct; with no friction there is no force towards the centre, so the cyclist cannot turn: (3) is correct.')


# ---------------- SQ 用圖 ----------------
def puck_table2(L):
    """氣墊桌（俯視，按比例 1 m = 2.5 單位）：桌 2.4 m × 1.6 m，O 在中央，P 在 O 正北 0.40 m。"""
    b = PIC + r'\draw[thick] (-3,-2) rectangle (3,2);'
    b += r'\draw[thin,dashed] (0,0) circle (1.0);'
    b += r'\fill (0,0) circle (1.6pt); \node[below,inner sep=3pt] at (0,0) {O};'
    b += rot_arrow(1.25, 300, 345, 'ccw')
    b += r'\draw[thick] (0,0) -- (0,1.0); \fill (0,1.0) circle (2.8pt); \node[above right,inner sep=2pt] at (0,1.0) {P};'
    b += r'\node[below right,inner sep=4pt] at (-3,2) {OP = 0.40 m};'
    b += r'\draw[%s] (-3,-2.35) -- (3,-2.35) node[midway,below,inner sep=2pt] {2.4 m};' % DA
    b += r'\draw[%s] (3.35,-2) -- (3.35,2) node[midway,right,inner sep=2pt] {1.6 m};' % DA
    b += r'\node[font=\footnotesize] at (0,-3.05) {%s};' % VIEW[L]['top']
    return b + END


def strap_fig(L, th=15):
    """巴士內吊環（正視，望向車頭），帶子向右偏 th。"""
    b = PIC + r'\draw[thick] (-2.6,0) rectangle (2.6,3.2);'
    b += r'\draw[line width=1.6pt] (-1.5,2.9) -- (1.5,2.9);'
    x0, y0, Ls = 0.0, 2.9, 1.6
    ex, ey = x0 + Ls * math.sin(math.radians(th)), y0 - Ls * math.cos(math.radians(th))
    b += r'\draw[dashed] (0,2.9) -- (0,%.3f);' % (y0 - Ls - 0.3)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f); \draw[thick] (%.3f,%.3f) circle (0.18);' % (x0, y0, ex, ey, ex + 0.18 * math.sin(math.radians(th)), ey - 0.18 * math.cos(math.radians(th)))
    b += r'\draw (0,%.3f) arc[start angle=-90,end angle=%g,radius=0.9]; \node at (%.3f,%.3f) {$\theta$};' % (y0 - 0.9, -90 + th, 0.45, y0 - 0.8)
    b += r'\draw[%s] (-0.5,0.5) -- (-1.9,0.5); \node[above,font=\footnotesize] at (-1.2,0.55) {%s};' % (AR2, '往彎道圓心' if L == 'zh' else 'to centre of bend')
    b += r'\node[font=\footnotesize] at (0,-0.4) {%s};' % (VIEW[L]['front'] + ('（望向車頭）' if L == 'zh' else ' (looking forward)'))
    return b + END


def plane_fig(L, th=25):
    """飛機傾斜轉彎（正視）：升力 L 垂直於機翼。"""
    b = PIC
    c, s = cs(th)
    b += r'\draw[line width=2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-2.0 * c, -2.0 * s, 2.0 * c, 2.0 * s)
    b += r'\draw[thick,fill=white] (0,0) circle (0.28);'
    lx, ly = -2.0 * s, 2.0 * c
    b += r'\draw[thick,%s] (0,0) -- (%.3f,%.3f) node[above left,inner sep=1pt] {$L$};' % (AR, lx, ly)
    b += r'\draw[dashed] (0,0) -- (0,2.3);'
    b += r'\draw (0,1.2) arc[start angle=90,end angle=%g,radius=1.2]; \node at (%.3f,%.3f) {%s};' % (90 + th, -0.28, 1.5, r'$%g^\circ$' % th)
    b += r'\draw[thick,%s] (0,-0.28) -- (0,-1.6) node[below,inner sep=1pt] {$mg$};' % AR
    b += r'\draw[%s] (-2.6,-1.0) -- (-3.6,-1.0); \node[above,font=\footnotesize] at (-3.1,-0.95) {%s};' % (AR2, '往圓心' if L == 'zh' else 'to centre')
    b += r'\node[font=\footnotesize] at (0,-2.4) {%s};' % VIEW[L]['front']
    return b + END


def puck_side(L):
    """桌面上以繩繫於釘子的小圓盤（側視）。"""
    b = PIC + r'\fill[gray!15] (-0.5,-0.25) rectangle (4.5,0); \draw[thick] (-0.5,0) -- (4.5,0); \draw (-0.5,-0.25) -- (4.5,-0.25);'
    b += r'\draw[thick] (0,0) -- (0,0.35); \fill (0,0.35) circle (1.5pt); \node[above,inner sep=2pt] at (0,0.35) {%s};' % ('釘子 O' if L == 'zh' else 'nail O')
    b += r'\draw[thick] (0,0.15) -- (3.0,0.15); \draw[thick,fill=gray!50] (3.0,0) rectangle (3.6,0.3);'
    b += r'\node[above,inner sep=3pt] at (3.3,0.3) {%s};' % ('小圓盤' if L == 'zh' else 'puck')
    b += r'\draw[%s] (0,-0.6) -- (3.3,-0.6) node[midway,below,inner sep=2pt] {0.50 m};' % DA
    b += r'\node[font=\footnotesize] at (2,-1.35) {%s};' % VIEW[L]['side']
    return b + END


def station_fig(L):
    """環形太空站截面（不按比例）：太空人站在外壁。"""
    R = 1.8
    b = PIC + r'\draw[thick] (0,0) circle (%g); \draw[thick] (0,0) circle (%g);' % (R, R - 1.0)
    b += r'\fill (0,0) circle (1.6pt); \node[below,inner sep=3pt,font=\footnotesize] at (0,0) {%s};' % ('轉軸' if L == 'zh' else 'axis')
    b += rot_arrow(R + 0.3, 20, 70, 'ccw')
    # 太空人（簡單人形），腳在外壁上（最低處），頭向轉軸
    y0 = -R + 0.02
    b += r'\draw[thick] (0,%.3f) -- (-0.12,%.3f) (0,%.3f) -- (0.12,%.3f);' % (y0 + 0.35, y0, y0 + 0.35, y0)
    b += r'\draw[thick] (0,%.3f) -- (0,%.3f); \draw[thick] (-0.18,%.3f) -- (0.18,%.3f); \draw[thick] (0,%.3f) circle (0.09);' % (y0 + 0.35, y0 + 0.7, y0 + 0.58, y0 + 0.58, y0 + 0.8)
    b += r'\draw[gray] (0.2,%.3f) -- (1.45,-2.15); \node[right,font=\footnotesize,inner sep=2pt] at (1.45,-2.15) {%s};' % (y0 + 0.5, '太空人' if L == 'zh' else 'astronaut')
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.75, VIEW[L]['not'].strip())
    return b + END


# =====================================================================
# 離開圓周及離心解釋 —— SQ（20 題）
# =====================================================================
TP = 'leave'

# SQ-L1 易：轉動雨傘上的水點（圖）
p = 120
mp = {'W': p + 180, 'X': p, 'Y': p + 90, 'Z': p - 90}
sq(1,
   r'一名學生把一把濕雨傘的傘柄保持豎直，令雨傘沿逆時針方向轉動（俯視圖如下）。傘邊上的一滴水在 P 點離開雨傘。',
   r'A student holds a wet umbrella with its handle vertical and spins it anticlockwise (top view below). A drop of water on the edge of the umbrella leaves the umbrella at point P.',
   [P(1, 1, r'圖中哪一個箭咀（W、X、Y 或 Z）表示水點離開雨傘一刻的速度方向？',
      r'Which arrow (W, X, Y or Z) in the figure shows the direction of the velocity of the water drop at the instant it leaves the umbrella?',
      r'Y', r'Y', '1A'),
    P(2, 3, r'解釋為何雨傘轉得快時水點會離開傘邊。',
      r'Explain why the water drops leave the edge of the umbrella when it spins fast.',
      r'水點要隨雨傘作圓周運動，需要向心力 $m\omega^2r$（由傘面對水點的附着力提供）。\quad 1\\轉得快時所需的向心力增大，附着力不足以提供所需的向心力，水點便沿切線方向離開。\quad 1',
      r'To move in a circle with the umbrella a water drop needs a centripetal force $m\omega^2r$ (provided by the adhesion of the umbrella surface). \quad 1\\When it spins fast the required force is larger and the adhesion is not enough to provide it, so the drop leaves along the tangent. \quad 1', '1+1'),
    P(2, 3, r'一名學生說：「水點受到離心力，所以沿半徑方向（箭咀 X）向外飛出。」評論這句說話。',
      r'A student says, ‘The water drop is acted on by a centrifugal force, so it flies outwards along the radius (arrow X).’ Comment on this statement.',
      r'說法錯誤。沒有向外的「離心力」作用於水點；水點離開是因為向心力不足。\quad 1\\離開後水點沿切線方向（Y）運動，而不是沿半徑方向。\quad 1',
      r'The statement is wrong. No outward ‘centrifugal force’ acts on the water drop; it leaves because the centripetal force is insufficient. \quad 1\\After leaving it moves along the tangent (Y), not along the radius. \quad 1', '1+1')],
   **figs(lambda L: circ_dirs(L, 'ccw', p, 'P', list(mp.items()), view='top', rot_at=330,
                             extra=r'\foreach \a in {75,120,...,390} \draw[gray!60] (0,0) -- (\a:1.5);')))

# SQ-L2 易：小型賽車在油漬上失去抓地力（圖）
sq(1,
   r'一輛小型賽車（go-kart）在水平的圓形賽道上沿逆時針方向以勻速率行駛（俯視圖如下，O 為圓心）。賽車駛到 P 點時碰到一片油漬，路面與輪胎之間的摩擦力突然變為零。',
   r'A go-kart travels anticlockwise at constant speed on a level circular track (top view below, O is the centre). At point P the kart hits a patch of oil and the friction between the road and the tyres suddenly becomes zero.',
   [P(1, 2, r'在正常情況下，哪一個力提供賽車所需的向心力？',
      r'Under normal conditions, which force provides the centripetal force on the kart?',
      r'路面對輪胎的摩擦力（指向圓心）。\quad 1', r'Friction from the road on the tyres (towards the centre). \quad 1', '1A'),
    P(2, 3, r'描述賽車經過 P 點後（在油漬上）從上俯視的運動路徑，並解釋你的答案。',
      r'Describe the path of the kart after passing P (on the oil), as seen from above, and explain your answer.',
      r'賽車沿 P 點的切線方向作直線運動（向圖中左上方，垂直於 OP）。\quad 1\\因為水平方向沒有力（沒有向心力），根據牛頓第一定律，賽車保持勻速直線運動。\quad 1',
      r'The kart moves in a straight line along the tangent at P (up and to the left in the figure, perpendicular to OP). \quad 1\\There is no horizontal force (no centripetal force), so by Newton’s first law it keeps moving at constant velocity in a straight line. \quad 1', '1+1'),
    P(1, 2, r'駕駛者說他在油漬上被「拋向」賽道外側。從地面參考系解釋他為何駛向賽道外側。',
      r'The driver says he was ‘thrown’ towards the outside of the track on the oil. Explain, in the ground frame, why he ends up towards the outside of the track.',
      r'沒有力把賽車推向外；賽車沿切線直線前進，而賽道向內彎，所以賽車與圓心的距離越來越大，駛向外側。\quad 1',
      r'No force pushes the kart outwards; the kart goes straight along the tangent while the track curves inwards, so its distance from the centre increases and it ends up outside. \quad 1', '1')],
   **figs(lambda L: circ_dirs(L, 'ccw', 50, 'P', [], R=1.5, rot_at=230, circle='dashed')))

# SQ-L3 易：乘客被壓向車門
sq(1,
   r'一輛汽車在水平路面上以勻速率向右轉彎。坐在車廂左邊的一名乘客感到身體被壓向左邊的車門。',
   r'A car turns right at constant speed on a level road. A passenger sitting on the left side of the car feels her body pressed against the left door.',
   [P(1, 2, r'寫出一個為乘客提供向心力的力，並指出它的方向。',
      r'State one force that provides the centripetal force on the passenger and give its direction.',
      r'車門對乘客的正向反作用力（或座位對乘客的摩擦力），方向向右，即指向彎道的圓心。\quad 1',
      r'The normal reaction of the door on the passenger (or friction from the seat), directed to the right, i.e. towards the centre of the bend. \quad 1', '1A'),
    P(2, 3, r'解釋為何乘客會感到被壓向左邊的車門。',
      r'Explain why the passenger feels pressed against the left door.',
      r'乘客傾向保持原來的直線運動（慣性），而汽車向右轉。\quad 1\\車門（向右）推乘客，令她隨汽車轉彎；乘客感到的正是車門對她的推力。\quad 1',
      r'The passenger tends to keep moving in her original straight line (inertia) while the car turns right. \quad 1\\The door pushes her (to the right) to make her turn with the car; what she feels is this push from the door. \quad 1', '1+1'),
    P(1, 2, r'她的朋友說：「有一個向外的離心力把她推向車門。」指出這說法的錯誤。',
      r'Her friend says, ‘An outward centrifugal force pushes her against the door.’ Point out what is wrong with this statement.',
      r'從地面看，並沒有向外的力作用於乘客；作用於她的水平力（車門的推力）是向內的。\quad 1',
      r'Seen from the ground, no outward force acts on her; the horizontal force on her (the push of the door) is inwards. \quad 1', '1')])

# SQ-L4 易：陀螺上的水點（圖）
r_, w = 0.030, 60.0
v_ = r_ * w
sq(1,
   r'一個濕的陀螺在水平桌面上繞豎直軸沿順時針方向轉動（俯視圖如下）。陀螺的半徑為 0.030 m，角速度為 60 rad s$^{-1}$。陀螺邊緣的一粒水點在 P 點飛離陀螺。',
   r'A wet spinning top rotates clockwise about a vertical axis on a horizontal table (top view below). The radius of the top is 0.030 m and its angular speed is 60 rad s$^{-1}$. A water drop on the rim flies off the top at point P.',
   [P(2, 2, r'求水點飛離陀螺一刻的速率。', r'Find the speed of the drop at the instant it flies off.',
      r'$v=r\omega=0.030\times60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_), r'$v=r\omega=0.030\times60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_), '1M+1A'),
    P(1, 2, r'從上俯視，描述水點飛離後在水平方向上的運動方向。', r'Seen from above, describe the horizontal direction of motion of the drop after it flies off.',
      r'沿 P 點的切線方向（垂直於 OP），即圖中向下（與順時針轉動方向一致）。\quad 1',
      r'Along the tangent at P (perpendicular to OP), i.e. downwards in the figure (in the clockwise sense). \quad 1', '1A'),
    P(2, 3, r'陀螺上近轉軸的水點及邊緣的水點質量相同。解釋為何邊緣的水點較先飛離。',
      r'Drops near the axis and drops at the rim have the same mass. Explain why the drops at the rim fly off first.',
      r'所有水點的 $\omega$ 相同，所需向心力 $m\omega^2r$ 與 $r$ 成正比，邊緣的水點所需向心力最大。\quad 1\\附着力不足以提供所需的向心力時水點便飛離，所以邊緣的水點先飛離。\quad 1',
      r'All drops have the same $\omega$, so the centripetal force needed, $m\omega^2r$, is proportional to $r$; drops at the rim need the largest force. \quad 1\\A drop flies off when the adhesion cannot provide the required force, so drops at the rim leave first. \quad 1', '1+1')],
   **figs(lambda L: circ_dirs(L, 'cw', 0, 'P', [], R=1.3, rot_at=150)))

# SQ-L5 易：兩名學生對轉動濕毛巾的看法
sq(1,
   r'一名學生在空曠地方手持一條濕毛巾的一端，在頭頂上方把毛巾在水平面上快速轉動，水點從毛巾的另一端飛出。兩名同學有以下看法：\\同學甲：「水點受到離心力，所以沿半徑方向向外飛出。」\\同學乙：「水點是沿切線方向飛出的。」',
   r'In an open area, a student holds one end of a wet towel and swings it quickly in a horizontal circle above his head. Water drops fly off the free end of the towel. Two classmates comment:\\Student A: ‘The drops are acted on by a centrifugal force, so they fly outwards along the radius.’\\Student B: ‘The drops fly off along the tangent.’',
   [P(1, 1, r'哪一名同學的說法正確？', r'Which student is correct?', r'同學乙 \quad 1', r'Student B \quad 1', '1A'),
    P(2, 3, r'解釋水點為何會離開毛巾，以及為何沿切線方向飛出。',
      r'Explain why the drops leave the towel and why they fly off along the tangent.',
      r'水點要作圓周運動需要向心力；毛巾對水點的附着力不足以提供所需的向心力，水點便離開。\quad 1\\離開時水點的速度沿切線方向，離開後水平方向沒有力，所以沿切線方向作直線運動。\quad 1',
      r'The drops need a centripetal force to move in a circle; the adhesion of the towel is not enough to provide it, so the drops leave. \quad 1\\At leaving, a drop’s velocity is along the tangent, and afterwards there is no horizontal force, so it moves in a straight line along the tangent. \quad 1', '1+1'),
    P(1, 2, r'建議一個方法，令毛巾上更多的水被甩走。', r'Suggest one way to remove more water from the towel.',
      r'轉得更快（增加角速度）或用較長的毛巾／手臂伸直以增加半徑。\quad 1',
      r'Swing it faster (increase the angular speed), or use a longer towel / stretch the arm to increase the radius. \quad 1', '1A')])

# SQ-L6 易：繩上小球擊中目標（圖）
r_, fr = 0.75, 2.0
v_ = 2 * math.pi * r_ * fr
mp6 = {'W': 90, 'X': 0, 'Y': 270, 'Z': 180}


def lanyard_ccw(L):
    R = 1.3
    b = PIC + r'\draw[thin,dashed] (0,0) circle (%g);' % R
    b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    b += rot_arrow(R + 0.3, 115, 155, 'ccw')
    for lab, a in mp6.items():
        c, s = cs(a)
        b += r'\fill (%.3f,%.3f) circle (2pt); \node at (%.3f,%.3f) {%s};' % (R * c, R * s, (R + 0.32) * c + (0.12 if a in (90, 270) else 0), (R + 0.32) * s, lab)
    b += r'\draw[thick] (4.0,0) circle (0.25) (4.0,0) circle (0.08); \node[below,inner sep=4pt] at (4.0,-0.25) {%s};' % ('目標 T' if L == 'zh' else 'target T')
    b += r'\draw[%s] (-2.4,0.9) -- (-2.4,1.6) node[above,inner sep=1pt] {N};' % AR2
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-R - 0.75, VIEW[L]['top'])
    return b + END


sq(1,
   r'一名學生把一個繫在長 0.75 m 繩上的小沙包在頭頂上方的水平面上沿逆時針方向轉動（俯視圖如下），每秒轉 2.0 圈。目標 T 在轉動中心 O 的正東方。圖中 W、X、Y、Z 分別是圓周最北、最東、最南及最西的點。',
   r'A student whirls a small beanbag on a string of length 0.75 m in a horizontal circle above his head, anticlockwise as seen from above (top view below), at 2.0 revolutions per second. Target T is due east of the centre O. W, X, Y and Z are the northernmost, easternmost, southernmost and westernmost points of the circle.',
   [P(2, 2, r'求沙包的速率。', r'Find the speed of the beanbag.',
      r'$v=\dfrac{2\pi r}{T}=2\pi(0.75)(2.0)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_),
      r'$v=\dfrac{2\pi r}{T}=2\pi(0.75)(2.0)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_), '1M+1A'),
    P(1, 1, r'學生應在哪一點放開繩，沙包才會在水平方向上飛向 T？', r'At which point should the student let go so that the beanbag flies horizontally towards T?',
      r'Y（最南的點，逆時針轉動時該點的速度向東）\quad 1', r'Y (the southernmost point; for anticlockwise rotation its velocity is due east) \quad 1', '1A'),
    P(1, 2, r'另一名學生認為應在最接近目標的 X 點放開。解釋為何這做法不能擊中 T。',
      r'Another student thinks he should let go at X, the point nearest the target. Explain why this would not hit T.',
      r'在 X 點速度沿切線方向向北，沙包放開後會向北飛出，而不是沿 OX 向東。\quad 1',
      r'At X the velocity is along the tangent, due north, so the beanbag would fly north, not east along OX. \quad 1', '1')],
   **figs(lanyard_ccw))

# SQ-L7 中：豎直圓周三個位置繩斷（圖）
sq(2,
   r'一個小球繫於輕繩，在豎直平面上沿逆時針方向作圓周運動（側視圖如下）。A 是最高點，B 是與圓心 O 同一水平的點，C 是最低點。忽略空氣阻力。',
   r'A small ball on a light string moves anticlockwise in a vertical circle (side view below). A is the highest point, B is at the same level as the centre O, and C is the lowest point. Neglect air resistance.',
   [P(1, 2, r'若繩在小球經過 A 時斷掉，描述小球隨後的運動。', r'If the string breaks as the ball passes A, describe the subsequent motion of the ball.',
      r'以水平速度向左飛出，作拋體運動（路徑為拋物線）。\quad 1', r'It flies off horizontally to the left and moves as a projectile (parabolic path). \quad 1', '1A'),
    P(1, 2, r'若繩在小球經過 B 時斷掉，描述小球隨後的運動。', r'If the string breaks as the ball passes B, describe the subsequent motion of the ball.',
      r'先垂直向上運動並減速，然後垂直落下。\quad 1', r'It moves vertically upwards, slowing down, and then falls vertically. \quad 1', '1A'),
    P(1, 2, r'若繩在小球經過 C 時斷掉，描述小球隨後的運動。', r'If the string breaks as the ball passes C, describe the subsequent motion of the ball.',
      r'以水平速度向右飛出，作拋體運動。\quad 1', r'It flies off horizontally to the right and moves as a projectile. \quad 1', '1A'),
    P(2, 3, r'解釋為何在上述三個情況中，小球都不會沿半徑方向飛離圓心。',
      r'Explain why, in all three cases, the ball does not fly away from the centre along the radius.',
      r'繩斷一刻小球的速度沿該點的切線方向（垂直於半徑）。\quad 1\\繩斷後只受重量，沒有沿半徑向外的力（沒有離心力），所以小球不會沿半徑向外飛出。\quad 1',
      r'At the instant of breaking the ball’s velocity is along the tangent (perpendicular to the radius). \quad 1\\After the break only the weight acts and there is no outward radial force (no centrifugal force), so the ball does not fly out along the radius. \quad 1', '1+1')],
   **figs(lambda L: vcircle(L, 'ccw', {'A': 90, 'B': 0, 'C': 270}, extra=r'\node[font=\footnotesize] at (0,-2.2) {%s};' % VIEW[L]['side'])))

# SQ-L8 中：單擺在最低點剪斷
m_, l_, v_, h_ = 0.20, 1.2, 3.0, 0.50
T_ = m_ * G + m_ * v_ ** 2 / l_
t_ = math.sqrt(2 * h_ / G)
d_ = v_ * t_
sq(2,
   r'一個質量 0.20 kg 的擺錘繫於長 1.2 m 的細線，在豎直平面上來回擺動。擺錘經過最低點時速率為 3.0 m s$^{-1}$，最低點離地面 0.50 m。' + GZA,
   r'A bob of mass 0.20 kg on a thread of length 1.2 m swings to and fro in a vertical plane. As the bob passes the lowest point its speed is 3.0 m s$^{-1}$, and the lowest point is 0.50 m above the floor. ' + GEA,
   [P(2, 3, r'求擺錘經過最低點時細線的張力。', r'Find the tension in the thread as the bob passes the lowest point.',
      r'$T-mg=\dfrac{mv^2}{r}$，$T=0.20(9.81)+\dfrac{0.20(3.0)^2}{1.2}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_),
      r'$T-mg=\dfrac{mv^2}{r}$, $T=0.20(9.81)+\dfrac{0.20(3.0)^2}{1.2}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_), '1M+1A'),
    P(2, 3, r'細線在擺錘經過最低點時被剪斷。求擺錘落地點與剪斷時擺錘位置之間的水平距離。',
      r'The thread is cut as the bob passes the lowest point. Find the horizontal distance between the landing point and the position of the bob when the thread is cut.',
      r'擺錘以 3.0 m s$^{-1}$ 水平飛出：$t=\sqrt{\dfrac{2(0.50)}{9.81}}=%s$ s \quad 1M\\距離 $=3.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(d_)),
      r'The bob leaves horizontally at 3.0 m s$^{-1}$: $t=\sqrt{\dfrac{2(0.50)}{9.81}}=%s$ s \quad 1M\\distance $=3.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(d_)), '1M+1A'),
    P(1, 2, r'若細線改為在擺錘到達擺動的最高位置時被剪斷，擺錘隨後怎樣運動？', r'If instead the thread were cut when the bob reached the highest point of its swing, how would the bob move?',
      r'該處速度為零，擺錘由靜止垂直落下。\quad 1', r'The velocity there is zero, so the bob falls vertically from rest. \quad 1', '1A')])

# SQ-L9 中：摩天輪頂放開電話（圖）
R_, Tp, H = 20.0, 120.0, 45.0
v_ = 2 * math.pi * R_ / Tp
t_ = math.sqrt(2 * H / G)
d_ = v_ * t_
sq(2,
   r'一個半徑 20 m 的摩天輪在豎直平面上沿順時針方向勻速轉動，每 120 s 轉一圈（側視圖如下）。一名乘客在車廂到達最高點 X（離地面 45 m）時，不小心把手提電話從窗口放開。' + GZA + r'（車廂的大小可略去不計。）',
   r'A Ferris wheel of radius 20 m rotates clockwise at constant speed in a vertical plane, making one revolution every 120 s (side view below). When a passenger’s cabin is at the highest point X (45 m above the ground), she accidentally lets go of her mobile phone out of the window. ' + GEA + r' (The size of the cabin can be neglected.)',
   [P(2, 2, r'求手提電話離手一刻的速率。', r'Find the speed of the phone at the instant it is let go.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(20)}{120}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_), r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(20)}{120}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % f(v_), '1M+1A'),
    P(1, 1, r'寫出手提電話離手一刻的速度方向。', r'State the direction of the velocity of the phone at the instant it is let go.',
      r'水平向右（沿 X 點的切線方向）\quad 1', r'Horizontally to the right (along the tangent at X) \quad 1', '1A'),
    P(3, 4, r'求手提電話落地點與 X 點正下方地面上一點之間的距離。', r'Find the distance between the landing point of the phone and the point on the ground directly below X.',
      r'$45=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\距離 $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(v_), f(t_), f(d_)),
      r'$45=\dfrac{1}{2}(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A\\distance $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(v_), f(t_), f(d_)), '1M+1A+1A')],
   **figs(lambda L: vcircle(L, 'cw', {'X': 90}, ground=-1.9,
                            extra=r'\draw[thick] (0,0) -- (-0.9,-1.9) (0,0) -- (0.9,-1.9);'
                            r'\node[font=\footnotesize] at (0,-2.45) {%s};' % VIEW[L]['side'])))

# SQ-L10 中：細線斷裂實驗（數據表）
r_ = 0.40
ms = [0.050, 0.080, 0.10, 0.16]
ws = [14.1, 11.2, 10.0, 7.9]
Ts = [m * w ** 2 * r_ for m, w in zip(ms, ws)]
Tav = sum(Ts) / 4
w20 = math.sqrt(Tav / (0.20 * r_))
rows = [(r'$m$ / kg', ['0.050', '0.080', '0.10', '0.16']),
        (r'$\omega$ / rad s$^{-1}$', ['14.1', '11.2', '10.0', '7.9'])]
sq(2,
   r'一名學生研究某種細線能承受的最大張力。他把質量 $m$ 的小物體以這種細線繫於光滑水平桌面上的固定點，令物體作半徑 0.40 m 的圓周運動，並慢慢增加角速度，直至細線斷掉。下表記錄了細線斷掉時的角速度 $\omega$。',
   r'A student investigates the maximum tension a type of thread can withstand. He ties a small object of mass $m$ with the thread to a fixed point on a smooth horizontal table, makes it move in a circle of radius 0.40 m, and slowly increases the angular speed until the thread breaks. The table shows the angular speed $\omega$ at which the thread breaks.',
   [P(2, 3, r'求 $m=0.050$ kg 時細線斷掉時的張力。', r'Find the tension at which the thread breaks when $m=0.050$ kg.',
      r'$T=m\omega^2r=0.050(14.1)^2(0.40)$ \quad 1M\\$=%s$ N \quad 1A' % f(Ts[0]), r'$T=m\omega^2r=0.050(14.1)^2(0.40)$ \quad 1M\\$=%s$ N \quad 1A' % f(Ts[0]), '1M+1A'),
    P(2, 3, r'用表中其他數據說明細線斷掉時的張力大約不變。', r'Use the other data in the table to show that the breaking tension is roughly constant.',
      r'$0.080(11.2)^2(0.40)=%s$ N，$0.10(10.0)^2(0.40)=%s$ N，$0.16(7.9)^2(0.40)=%s$ N \quad 1M\\全部約為 %s N，所以大約不變。\quad 1A' % (f(Ts[1]), f(Ts[2]), f(Ts[3]), f(Tav, 2)),
      r'$0.080(11.2)^2(0.40)=%s$ N, $0.10(10.0)^2(0.40)=%s$ N, $0.16(7.9)^2(0.40)=%s$ N \quad 1M\\All are about %s N, so roughly constant. \quad 1A' % (f(Ts[1]), f(Ts[2]), f(Ts[3]), f(Tav, 2)), '1M+1A'),
    P(2, 3, r'預測 $m=0.20$ kg 時細線斷掉時的角速度。', r'Predict the angular speed at which the thread breaks when $m=0.20$ kg.',
      r'$%s=0.20\,\omega^2(0.40)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % (f(Tav, 2), f(w20, 2)),
      r'$%s=0.20\,\omega^2(0.40)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % (f(Tav, 2), f(w20, 2)), '1M+1A'),
    P(1, 2, r'細線斷掉後，物體在桌面上怎樣運動？', r'How does the object move on the table after the thread breaks?',
      r'沿斷線一刻的切線方向作勻速直線運動。\quad 1', r'It moves at constant velocity in a straight line along the tangent at the instant of breaking. \quad 1', '1A')],
   fig=table_fig(rows, hw=2.6, cw=1.4))
assert all(abs(t - Tav) < 0.2 for t in Ts)

# SQ-L11 中：搖蜜機
m_, r_, Fm = 3.0e-4, 0.20, 0.050
w1 = 20.0
F1 = m_ * w1 ** 2 * r_
wmin = math.sqrt(Fm / (m_ * r_))
sq(2,
   r'搖蜜機令蜂巢框繞豎直軸轉動。蜂巢中一小滴質量 $3.0\times10^{-4}$ kg 的蜜糖與轉軸相距 0.20 m。蜂巢對這滴蜜糖可施加的最大力為 0.050 N。',
   r'A honey extractor spins honeycomb frames about a vertical axis. A small drop of honey of mass $3.0\times10^{-4}$ kg in the comb is 0.20 m from the axis. The maximum force the comb can exert on this drop is 0.050 N.',
   [P(2, 3, r'當角速度為 20 rad s$^{-1}$ 時，求這滴蜜糖所需的向心力。它會否離開蜂巢？', r'When the angular speed is 20 rad s$^{-1}$, find the centripetal force needed by the drop. Will it leave the comb?',
      r'$F=m\omega^2r=(3.0\times10^{-4})(20)^2(0.20)=%s$ N \quad 1A\\小於 0.050 N，蜜糖不會離開。\quad 1' % f(F1, 3),
      r'$F=m\omega^2r=(3.0\times10^{-4})(20)^2(0.20)=%s$ N \quad 1A\\This is less than 0.050 N, so the drop does not leave. \quad 1' % f(F1, 3), '1A+1'),
    P(2, 3, r'求令這滴蜜糖離開蜂巢所需的最低角速度。', r'Find the minimum angular speed needed for the drop to leave the comb.',
      r'$0.050=(3.0\times10^{-4})\omega^2(0.20)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % f(wmin),
      r'$0.050=(3.0\times10^{-4})\omega^2(0.20)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A' % f(wmin), '1M+1A'),
    P(2, 3, r'用向心力的概念解釋為何轉速足夠高時蜜糖會離開蜂巢。（不可用「離心力」作解釋。）',
      r'Using the idea of centripetal force, explain why the honey leaves the comb when the spin rate is high enough. (Do not use ‘centrifugal force’ in your explanation.)',
      r'所需向心力 $m\omega^2r$ 隨 $\omega$ 增大；當它超過蜂巢可提供的最大力時，蜂巢不能再令蜜糖作圓周運動。\quad 1\\蜜糖於是沿切線方向離開蜂巢。\quad 1',
      r'The centripetal force needed, $m\omega^2r$, increases with $\omega$; when it exceeds the maximum force the comb can give, the comb can no longer keep the drop moving in a circle. \quad 1\\The drop then leaves the comb along a tangent. \quad 1', '1+1')])

# SQ-L12 中：榨汁機
rpm_, r_, mp_ = 3600, 0.075, 5.0e-4
w = rpm_ * 2 * math.pi / 60
F_ = mp_ * w ** 2 * r_
sq(2,
   r'一部榨汁機的圓柱形濾網籃繞豎直軸每分鐘轉 3600 圈，籃的半徑為 0.075 m。打碎的水果緊貼在濾網的內壁上，果汁穿過濾網的小孔離開，果渣則留在籃內。',
   r'The cylindrical mesh basket of a juicer rotates about a vertical axis at 3600 revolutions per minute. The radius of the basket is 0.075 m. Crushed fruit is pressed against the inside of the mesh; juice passes out through the small holes, while the pulp stays in the basket.',
   [P(2, 2, r'求籃的角速度（以 rad s$^{-1}$ 表示）。', r'Find the angular speed of the basket in rad s$^{-1}$.',
      r'$\omega=\dfrac{3600\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % f(w), r'$\omega=\dfrac{3600\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % f(w), '1M+1A'),
    P(2, 2, r'一小塊質量 $5.0\times10^{-4}$ kg 的果渣緊貼濾網內壁。求它所需的向心力。', r'A small piece of pulp of mass $5.0\times10^{-4}$ kg is pressed against the inside of the mesh. Find the centripetal force it needs.',
      r'$F=m\omega^2r=(5.0\times10^{-4})(%s)^2(0.075)$ \quad 1M\\$=%s$ N \quad 1A' % (f(w), f(F_)),
      r'$F=m\omega^2r=(5.0\times10^{-4})(%s)^2(0.075)$ \quad 1M\\$=%s$ N \quad 1A' % (f(w), f(F_)), '1M+1A'),
    P(2, 3, r'解釋為何果渣留在籃內，而果汁卻離開籃。', r'Explain why the pulp stays in the basket but the juice leaves it.',
      r'果渣大過小孔，濾網對果渣施加指向轉軸的正向反作用力，提供它所需的向心力，所以果渣隨籃轉動。\quad 1\\果汁可穿過小孔，在小孔處沒有足夠的力提供它所需的向心力，所以果汁沿切線方向離開。\quad 1',
      r'The pulp is larger than the holes, so the mesh exerts a normal reaction on it towards the axis, providing the centripetal force it needs; it turns with the basket. \quad 1\\The juice can pass through the holes, where there is not enough force to provide its centripetal force, so it leaves along a tangent. \quad 1', '1+1')])

# SQ-L13 中：氣墊桌上燒斷細線（圖）
v_ = 1.5
dist = 1.2
t_ = dist / v_
sq(2,
   r'一張長 2.4 m、闊 1.6 m 的光滑氣墊桌上，一個小圓盤以細線繫於桌中央的釘子 O，以 1.5 m s$^{-1}$ 的速率沿逆時針方向作半徑 0.40 m 的勻速圓周運動（俯視圖如下）。小圓盤經過 O 正北方的 P 點時，細線被燒斷。',
   r'On a smooth air table 2.4 m long and 1.6 m wide, a small puck is tied by a thread to a pin O at the centre of the table and moves anticlockwise at 1.5 m s$^{-1}$ in a circle of radius 0.40 m (top view below). As the puck passes point P, due north of O, the thread is burnt through.',
   [P(1, 2, r'描述細線燒斷後小圓盤的運動。', r'Describe the motion of the puck after the thread is burnt.',
      r'沿 P 點的切線方向（向西，即圖中向左）以 1.5 m s$^{-1}$ 作勻速直線運動。\quad 1',
      r'It moves at a constant 1.5 m s$^{-1}$ in a straight line along the tangent at P (due west, i.e. to the left in the figure). \quad 1', '1A'),
    P(2, 3, r'小圓盤會撞向桌的哪一邊？求它撞到桌邊所需的時間。', r'Which edge of the table will the puck hit? Find the time it takes to reach that edge.',
      r'撞向左邊（西邊）的桌邊；P 與左邊的距離為 1.2 m。\quad 1\\$t=\dfrac{1.2}{1.5}=%s$ s \quad 1A' % f(t_, 2),
      r'It hits the left (west) edge; P is 1.2 m from that edge. \quad 1\\$t=\dfrac{1.2}{1.5}=%s$ s \quad 1A' % f(t_, 2), '1+1A'),
    P(2, 3, r'解釋為何小圓盤在燒斷細線後的速率不變，而在燒斷細線前它的速度卻不斷改變。',
      r'Explain why the speed of the puck is constant after the thread is burnt, whereas before that its velocity was changing all the time.',
      r'燒斷前，細線的張力（向心力）不斷改變速度的方向（速率不變）。\quad 1\\燒斷後水平方向沒有力，根據牛頓第一定律，速度（大小及方向）保持不變。\quad 1',
      r'Before burning, the tension (centripetal force) kept changing the direction of the velocity (the speed stayed constant). \quad 1\\After burning there is no horizontal force, so by Newton’s first law the velocity (both size and direction) stays constant. \quad 1', '1+1')],
   **figs(puck_table2))

# SQ-L14 中：撒鹽車轉盤
rpm_, r_, h_ = 540, 0.25, 0.80
w = rpm_ * 2 * math.pi / 60
v_ = r_ * w
t_ = math.sqrt(2 * h_ / G)
d_ = v_ * t_
sq(2,
   r'撒鹽車車尾的水平圓盤半徑為 0.25 m，每分鐘轉 540 圈，圓盤離路面 0.80 m。鹽粒在圓盤邊緣以水平速度飛離圓盤。' + GZA,
   r'The horizontal disc at the back of a gritting truck has a radius of 0.25 m and rotates at 540 revolutions per minute. The disc is 0.80 m above the road. Salt grains leave the edge of the disc with a horizontal velocity. ' + GEA,
   [P(2, 2, r'在貨車靜止時，求鹽粒飛離圓盤的速率。', r'With the truck at rest, find the speed at which the grains leave the disc.',
      r'$\omega=\dfrac{540\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=%s$ m s$^{-1}$ \quad 1A' % (f(w), f(v_)),
      r'$\omega=\dfrac{540\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\$v=r\omega=%s$ m s$^{-1}$ \quad 1A' % (f(w), f(v_)), '1M+1A'),
    P(2, 3, r'求鹽粒落在路面上時與飛離點之間的水平距離。', r'Find the horizontal distance between the point where a grain leaves the disc and where it lands on the road.',
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s \quad 1M\\距離 $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(v_), f(t_), f(d_)),
      r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s \quad 1M\\distance $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(v_), f(t_), f(d_)), '1M+1A'),
    P(1, 2, r'從上俯視，鹽粒會不會沿圓盤的半徑方向撒出？簡單解釋。', r'Seen from above, are the grains thrown out along the radius of the disc? Briefly explain.',
      r'不會。鹽粒離開時的速度沿圓盤邊緣的切線方向，離開後水平方向沒有力，所以沿切線方向運動。\quad 1',
      r'No. A grain’s velocity on leaving is along the tangent to the rim, and afterwards no horizontal force acts, so it moves along the tangent. \quad 1', '1')])

# SQ-L15 中：拱橋上的汽車離開路面
m_, r_, v1 = 1200.0, 20.0, 10.0
N1 = m_ * G - m_ * v1 ** 2 / r_
vmax = math.sqrt(G * r_)
sq(2,
   r'一條拱橋的頂部可視為半徑 20 m 的豎直圓弧。一輛質量 1200 kg 的汽車駛過拱橋頂。' + GZ,
   r'The top of a hump-backed bridge can be taken as a vertical circular arc of radius 20 m. A car of mass 1200 kg drives over the top of the bridge. ' + GE,
   [P(2, 3, r'汽車以 10 m s$^{-1}$ 駛過橋頂。求路面對汽車的正向反作用力。', r'The car passes the top at 10 m s$^{-1}$. Find the normal reaction from the road on the car.',
      r'$mg-N=\dfrac{mv^2}{r}$，$N=1200(9.81)-\dfrac{1200(10)^2}{20}$ \quad 1M\\$N=%s$ N \quad 1A' % f(N1),
      r'$mg-N=\dfrac{mv^2}{r}$, $N=1200(9.81)-\dfrac{1200(10)^2}{20}$ \quad 1M\\$N=%s$ N \quad 1A' % f(N1), '1M+1A'),
    P(2, 3, r'求汽車在橋頂仍能保持接觸路面的最高速率。', r'Find the maximum speed at which the car can stay in contact with the road at the top.',
      r'$N=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81\times20}=%s$ m s$^{-1}$ \quad 1A' % f(vmax),
      r'$N=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81\times20}=%s$ m s$^{-1}$ \quad 1A' % f(vmax), '1M+1A'),
    P(2, 3, r'解釋若汽車以更高的速率駛到橋頂會發生甚麼事。', r'Explain what happens if the car reaches the top at a higher speed.',
      r'所需向心力 $\dfrac{mv^2}{r}$ 大於汽車的重量，而路面不能向下拉汽車，所以沒有足夠的力提供所需的向心力。\quad 1\\汽車的路徑比橋面彎曲得較少，於是離開路面（短暫騰空）。\quad 1',
      r'The required centripetal force $\dfrac{mv^2}{r}$ is greater than the weight, and the road cannot pull the car down, so there is not enough force to provide it. \quad 1\\The car’s path curves less than the road, so it leaves the road surface (briefly airborne). \quad 1', '1+1')])

# SQ-L16 中：水桶在最低點手柄斷（圖）
m_, r_, v_, h_ = 2.0, 0.80, 5.0, 0.30
T_ = m_ * G + m_ * v_ ** 2 / r_
t_ = math.sqrt(2 * h_ / G)
d_ = v_ * t_
sq(2,
   r'一名工人以繩把一個盛水的水桶（總質量 2.0 kg）在豎直平面上作半徑 0.80 m 的圓周運動（側視圖如下）。水桶經過最低點 C 時速率為 5.0 m s$^{-1}$，C 點離地面 0.30 m。' + GZA + r'（水桶可視為質點。）',
   r'A worker swings a bucket of water (total mass 2.0 kg) on a rope in a vertical circle of radius 0.80 m (side view below). As the bucket passes the lowest point C its speed is 5.0 m s$^{-1}$, and C is 0.30 m above the ground. ' + GEA + r' (Treat the bucket as a particle.)',
   [P(2, 3, r'求水桶經過 C 時繩的張力。', r'Find the tension in the rope as the bucket passes C.',
      r'$T-mg=\dfrac{mv^2}{r}$，$T=2.0(9.81)+\dfrac{2.0(5.0)^2}{0.80}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_),
      r'$T-mg=\dfrac{mv^2}{r}$, $T=2.0(9.81)+\dfrac{2.0(5.0)^2}{0.80}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_), '1M+1A'),
    P(1, 2, r'為何繩最容易在水桶經過最低點時斷掉？', r'Why is the rope most likely to break as the bucket passes the lowest point?',
      r'在最低點，張力要同時平衡重量並提供向心力（$T=mg+\dfrac{mv^2}{r}$），而且速率最大，所以張力最大。\quad 1',
      r'At the lowest point the tension must both balance the weight and provide the centripetal force ($T=mg+\dfrac{mv^2}{r}$), and the speed is greatest there, so the tension is largest. \quad 1', '1'),
    P(2, 3, r'繩在水桶經過 C 時斷掉。求水桶落地點與 C 點之間的水平距離。', r'The rope breaks as the bucket passes C. Find the horizontal distance between the landing point and C.',
      r'水平飛出：$t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s \quad 1M\\距離 $=5.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(d_)),
      r'Launched horizontally: $t=\sqrt{\dfrac{2(0.30)}{9.81}}=%s$ s \quad 1M\\distance $=5.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(d_)), '1M+1A')],
   **figs(lambda L: vcircle(L, 'ccw', {}, string=270, obj=None, ground=-1.85,
                            extra=r'\node at (0.3,-1.12) {C};'
                            r'\node[font=\footnotesize] at (0,-2.45) {%s};' % (VIEW[L]['side'] + VIEW[L]['not']))))

# ---------- 難 ----------
# SQ-L17 難：光滑轉桿上的珠
m_, r_, w = 0.020, 0.30, 10.0
F_ = m_ * w ** 2 * r_
sq(3,
   r'一枝光滑的水平桿繞通過其一端 O 的豎直軸轉動，角速度為 10 rad s$^{-1}$。一顆質量 0.020 kg 的小珠穿在桿上，可沿桿自由滑動。桿的另一端有一個擋塊，與 O 相距 0.30 m。小珠起初放在 O 附近。',
   r'A smooth horizontal rod rotates about a vertical axis through one end O with angular speed 10 rad s$^{-1}$. A small bead of mass 0.020 kg is threaded on the rod and can slide freely along it. There is a stopper at the other end of the rod, 0.30 m from O. The bead is initially near O.',
   [P(2, 3, r'從地面參考系解釋為何小珠不能停留在離 O 某一固定距離處，而會沿桿向擋塊移動。',
      r'In the ground frame, explain why the bead cannot stay at a fixed distance from O but moves along the rod towards the stopper.',
      r'桿光滑，對小珠的力垂直於桿，沒有沿桿指向 O 的分量，不能提供作圓周運動所需的向心力。\quad 1\\小珠傾向沿直線（切線）運動，與 O 的距離不斷增加，所以相對桿向外滑。\quad 1',
      r'The rod is smooth, so its force on the bead is perpendicular to the rod, with no component along the rod towards O; it cannot provide the centripetal force needed for circular motion. \quad 1\\The bead tends to move in a straight line (along a tangent), so its distance from O keeps increasing and it slides outwards relative to the rod. \quad 1', '1+1'),
    P(2, 3, r'小珠到達擋塊後隨桿作勻速圓周運動。寫出提供小珠向心力的力，並求其大小。',
      r'After reaching the stopper, the bead moves in uniform circular motion with the rod. State the force that provides the centripetal force on the bead and find its size.',
      r'擋塊對小珠的推力（指向 O）\quad 1\\$F=m\omega^2r=0.020(10)^2(0.30)=%s$ N \quad 1A' % f(F_, 2),
      r'The push of the stopper on the bead (towards O) \quad 1\\$F=m\omega^2r=0.020(10)^2(0.30)=%s$ N \quad 1A' % f(F_, 2), '1+1A'),
    P(2, 3, r'擋塊突然脫落。從上俯視，描述小珠離開桿後在水平方向的運動，並求其速率。',
      r'The stopper suddenly falls off. Seen from above, describe the horizontal motion of the bead after it leaves the rod and find its speed.',
      r'沿離開一刻的切線方向作勻速直線運動 \quad 1\\$v=r\omega=0.30\times10=%s$ m s$^{-1}$ \quad 1A' % f(r_ * w, 2),
      r'It moves at constant velocity in a straight line along the tangent at the instant it leaves. \quad 1\\$v=r\omega=0.30\times10=%s$ m s$^{-1}$ \quad 1A' % f(r_ * w, 2), '1+1A')])

# SQ-L18 難：旋轉太空站（圖）
R_, m_, Tp = 40.0, 60.0, 16.0
w = 2 * math.pi / Tp
N_ = m_ * w ** 2 * R_
r2 = R_ - 1.0
v2 = w * r2
sq(3,
   r'一個半徑 40 m 的環形太空站在太空中繞中心軸轉動，每 16 s 轉一圈（下圖不按比例）。假設站內物體除接觸力外不受其他力。一名質量 60 kg 的太空人站在環的外壁（地板）上。',
   r'A ring-shaped space station of radius 40 m in space rotates about its central axis once every 16 s (figure not to scale). Assume that objects in the station experience no forces other than contact forces. An astronaut of mass 60 kg stands on the outer wall (the floor) of the ring.',
   [P(2, 3, r'求地板對太空人的正向反作用力。', r'Find the normal reaction from the floor on the astronaut.',
      r'$\omega=\dfrac{2\pi}{16}=%s$ rad s$^{-1}$；$N=m\omega^2r=60(%s)^2(40)$ \quad 1M\\$N=%s$ N \quad 1A' % (f(w), f(w), f(N_)),
      r'$\omega=\dfrac{2\pi}{16}=%s$ rad s$^{-1}$; $N=m\omega^2r=60(%s)^2(40)$ \quad 1M\\$N=%s$ N \quad 1A' % (f(w), f(w), f(N_)), '1M+1A'),
    P(1, 2, r'太空人把手中的扳手在離地板 1.0 m 處放開（沒有拋擲）。求扳手放開一刻的速率。', r'The astronaut lets go of a spanner 1.0 m above the floor (without throwing it). Find the speed of the spanner at the instant of release.',
      r'$v=\omega r=%s\times39=%s$ m s$^{-1}$ \quad 1A' % (f(w), f(v2)), r'$v=\omega r=%s\times39=%s$ m s$^{-1}$ \quad 1A' % (f(w), f(v2)), '1A'),
    P(1, 2, r'從一個不隨太空站轉動的觀察者看來，描述扳手放開後的運動。', r'To an observer not rotating with the station, describe the motion of the spanner after release.',
      r'沿放開點的切線方向作勻速直線運動（沒有力作用），直至撞到地板。\quad 1',
      r'It moves at constant velocity in a straight line along the tangent at the point of release (no force acts) until it hits the floor. \quad 1', '1'),
    P(2, 3, r'太空人看見扳手「落」到地板上。解釋這個現象。（不可用「離心力」作解釋。）', r'The astronaut sees the spanner ‘fall’ to the floor. Explain this. (Do not use ‘centrifugal force’ in your explanation.)',
      r'放開後沒有力提供向心力，扳手沿直線運動，與轉軸的距離不斷增加。\quad 1\\地板（外壁）在轉軸的遠方，扳手最終到達地板，所以太空人看見它「落」向地板。\quad 1',
      r'After release nothing provides a centripetal force, so the spanner moves in a straight line and its distance from the axis keeps increasing. \quad 1\\The floor (outer wall) is on the far side from the axis, so the spanner eventually reaches it, and the astronaut sees it ‘fall’ to the floor. \quad 1', '1+1')],
   **figs(station_fig))

# SQ-L19 難：豎直圓周最大張力及落地（圖）
m_, r_, Tm, hc = 0.40, 0.75, 25.0, 1.60
vb = math.sqrt((Tm - m_ * G) * r_ / m_)
hb = hc - r_
t_ = math.sqrt(2 * hb / G)
d_ = vb * t_
sq(3,
   r'一個質量 0.40 kg 的小球繫於長 0.75 m 的輕繩，在豎直平面上作圓周運動，圓心 O 離水平地面 1.60 m（側視圖如下）。繩所受的張力超過 25 N 便會斷掉。小球的速率慢慢增加，直至繩斷掉。' + GZA,
   r'A small ball of mass 0.40 kg on a light string of length 0.75 m moves in a vertical circle whose centre O is 1.60 m above level ground (side view below). The string breaks if the tension exceeds 25 N. The speed of the ball is increased slowly until the string breaks. ' + GEA,
   [P(2, 3, r'繩會在小球經過圓周上哪一點時斷掉？解釋你的答案。', r'At which point on the circle will the string break? Explain your answer.',
      r'最低點 \quad 1\\在最低點 $T=mg+\dfrac{mv^2}{r}$，張力要平衡重量並提供向心力，而且速率最大，所以張力最大。\quad 1',
      r'The lowest point \quad 1\\There $T=mg+\dfrac{mv^2}{r}$: the tension must balance the weight and provide the centripetal force, and the speed is greatest, so the tension is largest. \quad 1', '1A+1'),
    P(2, 3, r'求繩斷掉時小球的速率。', r'Find the speed of the ball when the string breaks.',
      r'$25-0.40(9.81)=\dfrac{0.40v^2}{0.75}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vb),
      r'$25-0.40(9.81)=\dfrac{0.40v^2}{0.75}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vb), '1M+1A'),
    P(3, 4, r'求小球落地點與繩斷時小球位置正下方的地面點之間的距離。', r'Find the distance between the landing point and the point on the ground directly below the ball when the string breaks.',
      r'最低點離地 $1.60-0.75=0.85$ m \quad 1A\\$t=\sqrt{\dfrac{2(0.85)}{9.81}}=%s$ s \quad 1M\\距離 $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(vb), f(t_), f(d_)),
      r'The lowest point is $1.60-0.75=0.85$ m above the ground \quad 1A\\$t=\sqrt{\dfrac{2(0.85)}{9.81}}=%s$ s \quad 1M\\distance $=%s\times%s=%s$ m \quad 1A' % (f(t_), f(vb), f(t_), f(d_)), '1A+1M+1A')],
   **figs(lambda L: vcircle(L, 'ccw', {}, string=270, ground=-2.3,
                            extra=r'\draw[%s] (2.0,0) -- (2.0,-2.3) node[midway,right,inner sep=2pt] {1.60 m};' % DA +
                            r'\draw[gray] (0.1,0) -- (2.1,0);'
                            r'\node[left,inner sep=2pt] at (0,-0.7) {0.75 m};'
                            r'\node[font=\footnotesize] at (0,-2.9) {%s};' % VIEW[L]['side'])))

# SQ-L20 難：旋轉平台上沿半徑拋球（圖）
R_, w, u = 2.0, 1.5, 4.0
vt = R_ * w
vr = math.hypot(vt, u)
ang = math.degrees(math.atan(vt / u))
sq(3,
   r'一個半徑 2.0 m 的水平旋轉平台以 1.5 rad s$^{-1}$ 沿逆時針方向轉動（俯視圖如下）。站在平台邊緣 P 點的小孩把一個球以相對於他自己 4.0 m s$^{-1}$ 的速率沿半徑向外水平拋出。圖中 $v$ 表示小孩的速度方向，$u$ 表示拋出方向（相對小孩）。',
   r'A horizontal roundabout of radius 2.0 m rotates anticlockwise at 1.5 rad s$^{-1}$ (top view below). A child standing at point P at its edge throws a ball horizontally, radially outwards, at 4.0 m s$^{-1}$ relative to himself. In the figure, $v$ shows the direction of the child’s velocity and $u$ the direction of the throw (relative to the child).',
   [P(1, 2, r'求小孩的速率 $v$。', r'Find the speed $v$ of the child.',
      r'$v=r\omega=2.0\times1.5=%s$ m s$^{-1}$ \quad 1A' % f(vt, 2), r'$v=r\omega=2.0\times1.5=%s$ m s$^{-1}$ \quad 1A' % f(vt, 2), '1A'),
    P(3, 4, r'從地面上看，求球離手一刻的速率，以及其速度方向與 OP 方向所成的角度。', r'Seen from the ground, find the speed of the ball just after release and the angle between its velocity and the direction OP.',
      r'速度 = $v$（切線）+ $u$（沿半徑），兩者互相垂直 \quad 1M\\速率 $=\sqrt{3.0^2+4.0^2}=%s$ m s$^{-1}$ \quad 1A\\$\tan\phi=\dfrac{3.0}{4.0}$，$\phi=%s^\circ$（偏向轉動方向）\quad 1A' % (f(vr, 2), f(ang)),
      r'Velocity = $v$ (tangential) + $u$ (radial), which are perpendicular \quad 1M\\speed $=\sqrt{3.0^2+4.0^2}=%s$ m s$^{-1}$ \quad 1A\\$\tan\phi=\dfrac{3.0}{4.0}$, $\phi=%s^\circ$ (towards the direction of rotation) \quad 1A' % (f(vr, 2), f(ang)), '1M+1A+1A'),
    P(2, 3, r'小孩以為球會沿半徑方向直線飛出。解釋為何從地面上看並非如此。', r'The child expects the ball to fly out in a straight line along the radius. Explain why, as seen from the ground, this is not the case.',
      r'拋出前球已隨平台具有切線方向的速度 $v$。\quad 1\\離手後水平方向沒有力，球保持 $v$ 與 $u$ 的合速度作直線運動，方向偏向轉動方向，不是沿半徑。\quad 1',
      r'Before the throw the ball already has the tangential velocity $v$ of the roundabout. \quad 1\\After release no horizontal force acts, so the ball keeps the resultant of $v$ and $u$ and moves in a straight line in that direction, which is turned towards the direction of rotation, not along the radius. \quad 1', '1+1')],
   **figs(lambda L: circ_dirs(L, 'ccw', 0, 'P', [(r'$v$', 90), (r'$u$', 0)], R=1.5, rot_at=200)))


# =====================================================================
# 向心力的來源 —— SQ（10 題）
# =====================================================================
TP = 'source'

# SQ-S1 易：火車彎軌
m_, v_, r_ = 4.0e5, 20.0, 800.0
F_ = m_ * v_ ** 2 / r_
sq(1,
   r'一列質量 $4.0\times10^5$ kg 的火車以 20 m s$^{-1}$ 駛過一段半徑 800 m 的水平彎軌。',
   r'A train of mass $4.0\times10^5$ kg travels at 20 m s$^{-1}$ round a level curve of radius 800 m.',
   [P(2, 2, r'求火車所需的向心力。', r'Find the centripetal force needed by the train.',
      r'$F=\dfrac{mv^2}{r}=\dfrac{(4.0\times10^5)(20)^2}{800}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F_, 2),
      r'$F=\dfrac{mv^2}{r}=\dfrac{(4.0\times10^5)(20)^2}{800}$ \quad 1M\\$=%s$ N \quad 1A' % sci(F_, 2), '1M+1A'),
    P(1, 2, r'哪一個力提供這個向心力？', r'Which force provides this centripetal force?',
      r'外側路軌對車輪輪緣向內（指向圓心）的側向推力 \quad 1', r'The inward (towards the centre) sideways push of the outer rail on the wheel flanges \quad 1', '1A'),
    P(1, 2, r'解釋為何路軌對車輪向上的正向反作用力不能提供這個向心力。', r'Explain why the upward normal reaction of the rails on the wheels cannot provide this centripetal force.',
      r'向心力必須是水平並指向圓心；路軌水平，向上的正向反作用力是豎直的（與重量平衡），沒有水平分量。\quad 1',
      r'The centripetal force must be horizontal, towards the centre; on level track the upward normal reaction is vertical (balancing the weight) and has no horizontal component. \quad 1', '1')])

# SQ-S2 易：桌上小圓盤的隔離體（圖）
m_, v_, r_ = 0.15, 2.0, 0.50
T_ = m_ * v_ ** 2 / r_
sq(1,
   r'一個質量 0.15 kg 的小圓盤以長 0.50 m 的輕繩繫於光滑水平桌面上的釘子 O，以 2.0 m s$^{-1}$ 的速率作勻速圓周運動（側視圖如下）。',
   r'A small puck of mass 0.15 kg is tied by a light string of length 0.50 m to a nail O on a smooth horizontal table and moves in uniform circular motion at 2.0 m s$^{-1}$ (side view below).',
   [P(1, 2, r'列出作用於小圓盤的所有力。', r'List all the forces acting on the puck.',
      r'重量、桌面的正向反作用力、繩的張力（三者都要寫出，不可寫向心力或離心力）\quad 1',
      r'Weight, normal reaction from the table, tension in the string (all three; centripetal or centrifugal force must not be listed) \quad 1', '1A'),
    P(1, 2, r'哪一個力提供小圓盤所需的向心力？', r'Which force provides the centripetal force on the puck?',
      r'繩的張力 \quad 1', r'The tension in the string \quad 1', '1A'),
    P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
      r'$T=\dfrac{mv^2}{r}=\dfrac{0.15(2.0)^2}{0.50}$ \quad 1M\\$=%s$ N \quad 1A' % f(T_, 2),
      r'$T=\dfrac{mv^2}{r}=\dfrac{0.15(2.0)^2}{0.50}$ \quad 1M\\$=%s$ N \quad 1A' % f(T_, 2), '1M+1A')],
   **figs(puck_side))

# SQ-S3 易：狗在草地上奔跑
m_, v_, r_ = 25.0, 5.0, 6.0
F_ = m_ * v_ ** 2 / r_
sq(1,
   r'一隻質量 25 kg 的狗在水平草地上以 5.0 m s$^{-1}$ 沿半徑 6.0 m 的圓形路線奔跑。',
   r'A dog of mass 25 kg runs at 5.0 m s$^{-1}$ along a circular path of radius 6.0 m on level grass.',
   [P(1, 2, r'寫出提供狗所需向心力的力。', r'State the force that provides the centripetal force on the dog.',
      r'地面對狗爪的摩擦力（指向圓心）\quad 1', r'Friction from the ground on the paws (towards the centre) \quad 1', '1A'),
    P(2, 2, r'求這個力的大小。', r'Find the size of this force.',
      r'$F=\dfrac{mv^2}{r}=\dfrac{25(5.0)^2}{6.0}$ \quad 1M\\$=%s$ N \quad 1A' % f(F_),
      r'$F=\dfrac{mv^2}{r}=\dfrac{25(5.0)^2}{6.0}$ \quad 1M\\$=%s$ N \quad 1A' % f(F_), '1M+1A'),
    P(2, 3, r'狗在濕滑的泥地上以同樣速率轉同樣的彎時向外滑倒。解釋原因。', r'On slippery wet mud the dog slips outwards when it makes the same turn at the same speed. Explain why.',
      r'泥地可提供的最大摩擦力較小，小於所需的向心力 %s N。\quad 1\\狗的路徑因此比原來的圓周彎曲得較少，相對圓周向外滑（不是被向外的力推出）。\quad 1' % f(F_),
      r'The maximum friction the mud can provide is smaller than the required centripetal force of %s N. \quad 1\\So the dog’s path curves less than the circle and it slides outwards relative to the circle (it is not pushed out by an outward force). \quad 1' % f(F_), '1+1')])

# SQ-S4 中：巴士吊環（圖）
v_, r_ = 10.0, 40.0
th = math.degrees(math.atan(v_ ** 2 / (r_ * G)))
sq(2,
   r'一輛巴士在水平路面上以 10 m s$^{-1}$ 沿半徑 40 m 的彎道向左轉。車頂扶手上的一個吊環隨巴士轉彎，相對巴士靜止，吊環的帶子與豎直線成角度 $\theta$（正視圖如下）。' + GZ,
   r'A bus turns left at 10 m s$^{-1}$ round a bend of radius 40 m on a level road. A strap handle hanging from the roof rail turns with the bus and is at rest relative to it; the strap makes an angle $\theta$ with the vertical (front view below). ' + GE,
   [P(1, 2, r'寫出作用於吊環的力。', r'State the forces acting on the handle.', r'重量、帶子的張力 \quad 1', r'Weight and the tension in the strap \quad 1', '1A'),
    P(1, 2, r'解釋為何吊環向彎外傾斜。', r'Explain why the handle tilts towards the outside of the bend.',
      r'吊環需要指向彎內的水平向心力，只有張力可提供；帶子向外傾斜，張力才有指向彎內的水平分量。\quad 1',
      r'The handle needs a horizontal centripetal force towards the inside of the bend, which only the tension can supply; only when the strap tilts outwards does the tension have a horizontal component towards the inside. \quad 1', '1'),
    P(3, 4, r'求 $\theta$。', r'Find $\theta$.',
      r'$T\cos\theta=mg$ \quad 1M\\$T\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\$\tan\theta=\dfrac{v^2}{rg}=\dfrac{10^2}{40(9.81)}$，$\theta=%s^\circ$ \quad 1A' % f(th),
      r'$T\cos\theta=mg$ \quad 1M\\$T\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\$\tan\theta=\dfrac{v^2}{rg}=\dfrac{10^2}{40(9.81)}$, $\theta=%s^\circ$ \quad 1A' % f(th), '1M+1M+1A')],
   **figs(strap_fig, 14))

# SQ-S5 中：碗內小球（圖）
R_, th = 0.25, 50.0
r_ = R_ * math.sin(math.radians(th))
v_ = math.sqrt(G * r_ * math.tan(math.radians(th)))
sq(2,
   r'一個小球在半徑 0.25 m 的光滑半球形碗內壁上沿水平圓周以勻速率運動。碗的球心 C 與小球的連線與豎直線成 $50^\circ$（豎直截面如下）。' + GZ,
   r'A small ball moves at constant speed in a horizontal circle on the inner surface of a smooth hemispherical bowl of radius 0.25 m. The line joining the centre C of the bowl to the ball makes $50^\circ$ with the vertical (vertical cross-section below). ' + GE,
   [P(1, 2, r'寫出作用於小球的力及其方向。', r'State the forces acting on the ball and their directions.',
      r'重量（豎直向下）；碗的正向反作用力（沿半徑指向 C）\quad 1', r'Weight (vertically downwards); normal reaction from the bowl (along the radius towards C) \quad 1', '1A'),
    P(1, 2, r'哪一個力（或分量）提供小球所需的向心力？', r'Which force (or component) provides the centripetal force on the ball?',
      r'正向反作用力的水平分量 \quad 1', r'The horizontal component of the normal reaction \quad 1', '1A'),
    P(2, 3, r'求小球作圓周運動的半徑。', r'Find the radius of the circle in which the ball moves.',
      r'$r=0.25\sin50^\circ$ \quad 1M\\$=%s$ m \quad 1A' % f(r_), r'$r=0.25\sin50^\circ$ \quad 1M\\$=%s$ m \quad 1A' % f(r_), '1M+1A'),
    P(2, 3, r'求小球的速率。', r'Find the speed of the ball.',
      r'$N\cos50^\circ=mg$，$N\sin50^\circ=\dfrac{mv^2}{r}$，$\tan50^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{9.81(%s)\tan50^\circ}=%s$ m s$^{-1}$ \quad 1A' % (f(r_), f(v_)),
      r'$N\cos50^\circ=mg$, $N\sin50^\circ=\dfrac{mv^2}{r}$, $\tan50^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{9.81(%s)\tan50^\circ}=%s$ m s$^{-1}$ \quad 1A' % (f(r_), f(v_)), '1M+1A')],
   **figs(bowl, 50, r'$50^\circ$', rlab=r'$r$'))

# SQ-S6 中：飛機傾斜轉彎（圖）
m_, v_, th = 1200.0, 60.0, 25.0
Lf = m_ * G / math.cos(math.radians(th))
r_ = v_ ** 2 / (G * math.tan(math.radians(th)))
sq(2,
   r'一架質量 1200 kg 的小型飛機以 60 m s$^{-1}$ 在水平面上作勻速圓周運動，機翼與水平成 $25^\circ$。升力 $L$ 垂直於機翼（正視圖如下）。' + GZ,
   r'A light aircraft of mass 1200 kg flies at 60 m s$^{-1}$ in a horizontal circle, with its wings at $25^\circ$ to the horizontal. The lift $L$ is perpendicular to the wings (front view below). ' + GE,
   [P(2, 3, r'求升力 $L$。', r'Find the lift $L$.',
      r'$L\cos25^\circ=mg$ \quad 1M\\$L=\dfrac{1200(9.81)}{\cos25^\circ}=%s$ N \quad 1A' % f(Lf),
      r'$L\cos25^\circ=mg$ \quad 1M\\$L=\dfrac{1200(9.81)}{\cos25^\circ}=%s$ N \quad 1A' % f(Lf), '1M+1A'),
    P(2, 3, r'求飛機所作圓周運動的半徑。', r'Find the radius of the circle.',
      r'$L\sin25^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{v^2}{g\tan25^\circ}=%s$ m \quad 1A' % f(r_),
      r'$L\sin25^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{v^2}{g\tan25^\circ}=%s$ m \quad 1A' % f(r_), '1M+1A'),
    P(1, 2, r'解釋為何飛機要傾斜機身才可以在水平面上轉彎。', r'Explain why the aircraft must bank in order to turn in a horizontal plane.',
      r'機翼水平時升力豎直，沒有水平分量；傾斜後升力才有指向圓心的水平分量提供向心力。\quad 1',
      r'With level wings the lift is vertical and has no horizontal component; only when banked does the lift have a horizontal component towards the centre to provide the centripetal force. \quad 1', '1')],
   **figs(plane_fig, 25))

# SQ-S7 中：太空站地板的正向反作用力與地球上的重量比較
R_, m_, Tp = 60.0, 65.0, 20.0
w = 2 * math.pi / Tp
N_ = m_ * w ** 2 * R_
ratio = N_ / (m_ * G)
sq(2,
   r'一個半徑 60 m 的環形太空站在太空中繞中心軸轉動，每 20 s 轉一圈。假設站內物體除接觸力外不受其他力。一名質量 65 kg 的太空人站在環的外壁（地板）上。（地球上 $g=9.81$ m s$^{-2}$。）',
   r'A ring-shaped space station of radius 60 m in space rotates about its central axis once every 20 s. Assume that objects in the station experience no forces other than contact forces. An astronaut of mass 65 kg stands on the outer wall (the floor). ($g=9.81$ m s$^{-2}$ on Earth.)',
   [P(1, 2, r'哪一個力為太空人提供向心力？寫出它的方向。', r'Which force provides the centripetal force on the astronaut? State its direction.',
      r'地板對太空人的正向反作用力，指向轉軸 \quad 1', r'The normal reaction from the floor on the astronaut, towards the axis \quad 1', '1A'),
    P(3, 4, r'求地板對太空人的正向反作用力，並把它與太空人在地球上的重量比較。', r'Find the normal reaction from the floor on the astronaut, and compare it with his weight on Earth.',
      r'$\omega=\dfrac{2\pi}{20}=%s$ rad s$^{-1}$ \quad 1M\\$N=m\omega^2r=65(%s)^2(60)=%s$ N \quad 1A\\地球上的重量 $=65(9.81)=%s$ N，$N$ 約為其 %s 倍（太空人感到較輕）\quad 1A' % (f(w), f(w), f(N_), f(m_ * G), f(ratio, 2)),
      r'$\omega=\dfrac{2\pi}{20}=%s$ rad s$^{-1}$ \quad 1M\\$N=m\omega^2r=65(%s)^2(60)=%s$ N \quad 1A\\Weight on Earth $=65(9.81)=%s$ N, so $N$ is about %s times this (he feels lighter) \quad 1A' % (f(w), f(w), f(N_), f(m_ * G), f(ratio, 2)), '1M+1A+1A'),
    P(1, 2, r'若太空站轉得較快，太空人會感到自己變重還是變輕？簡單解釋。', r'If the station rotated faster, would the astronaut feel heavier or lighter? Briefly explain.',
      r'變重；所需向心力 $m\omega^2r$ 增大，地板須以較大的正向反作用力推他。\quad 1',
      r'Heavier; the required centripetal force $m\omega^2r$ increases, so the floor must push him with a larger normal reaction. \quad 1', '1')])

# SQ-S8 中：水桶在最高點（圖）
r_, m_, v_ = 0.85, 1.5, 3.5
vmin = math.sqrt(G * r_)
N_ = m_ * (v_ ** 2 / r_ - G)
sq(2,
   r'一個盛有 1.5 kg 水的水桶在豎直平面上作半徑 0.85 m 的圓周運動（側視圖如下）。水桶在最高點 A 時桶口向下。' + GZ,
   r'A bucket containing 1.5 kg of water is swung in a vertical circle of radius 0.85 m (side view below). At the highest point A the bucket is upside down. ' + GE,
   [P(1, 2, r'寫出在 A 點作用於水的力。', r'State the forces acting on the water at A.',
      r'水的重量（向下）；桶底對水的力（向下）\quad 1', r'The weight of the water (downwards); the force from the bucket bottom on the water (downwards) \quad 1', '1A'),
    P(2, 3, r'求水在 A 點不會流出的最低速率。', r'Find the minimum speed at A for the water not to fall out.',
      r'最低速率時桶底的力為零：$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(0.85)}=%s$ m s$^{-1}$ \quad 1A' % f(vmin),
      r'At the minimum speed the force from the bucket bottom is zero: $mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(0.85)}=%s$ m s$^{-1}$ \quad 1A' % f(vmin), '1M+1A'),
    P(2, 3, r'水桶以 3.5 m s$^{-1}$ 經過 A。求桶底對水的力。', r'The bucket passes A at 3.5 m s$^{-1}$. Find the force from the bucket bottom on the water.',
      r'$N+mg=\dfrac{mv^2}{r}$ \quad 1M\\$N=1.5\left(\dfrac{3.5^2}{0.85}-9.81\right)=%s$ N \quad 1A' % f(N_),
      r'$N+mg=\dfrac{mv^2}{r}$ \quad 1M\\$N=1.5\left(\dfrac{3.5^2}{0.85}-9.81\right)=%s$ N \quad 1A' % f(N_), '1M+1A')],
   **figs(lambda L: vcircle(L, 'cw', {}, string=90,
                            extra=r'\draw[thick,fill=white] (-0.3,1.3) -- (0.3,1.3) -- (0.22,1.75) -- (-0.22,1.75) -- cycle;'
                            r'\node[above,inner sep=2pt] at (0,1.75) {A};'
                            r'\node[font=\footnotesize] at (0,-2.2) {%s};' % (VIEW[L]['side'] + VIEW[L]['not']))))

# SQ-S9 難：旋轉平台上的小孩（圖）
m_, r_, w, fmax = 30.0, 1.8, 2.0, 90.0
Fc = m_ * w ** 2 * r_
Fh = Fc - fmax
sq(3,
   r'一名質量 30 kg 的小孩站在水平旋轉平台上，與轉軸 O 相距 1.8 m，平台以 2.0 rad s$^{-1}$ 轉動（俯視圖如下）。平台地面對小孩可提供的最大摩擦力為 90 N。小孩用手拉住平台上一條固定的欄杆，隨平台作勻速圓周運動而沒有滑動。',
   r'A child of mass 30 kg stands on a horizontal roundabout 1.8 m from the axis O; the roundabout rotates at 2.0 rad s$^{-1}$ (top view below). The maximum friction the floor can provide on the child is 90 N. The child holds a fixed rail on the roundabout and moves in uniform circular motion with it without slipping.',
   [P(2, 2, r'求小孩所需的向心力。', r'Find the centripetal force needed by the child.',
      r'$F=m\omega^2r=30(2.0)^2(1.8)$ \quad 1M\\$=%s$ N \quad 1A' % f(Fc), r'$F=m\omega^2r=30(2.0)^2(1.8)$ \quad 1M\\$=%s$ N \quad 1A' % f(Fc), '1M+1A'),
    P(2, 3, r'摩擦力已達最大值。求欄杆對小孩的力（指向 O 的分量）。', r'The friction is at its maximum. Find the force from the rail on the child (its component towards O).',
      r'$F_\text{欄杆}+90=%s$ \quad 1M\\$F_\text{欄杆}=%s$ N \quad 1A' % (f(Fc), f(Fh)),
      r'$F_\text{rail}+90=%s$ \quad 1M\\$F_\text{rail}=%s$ N \quad 1A' % (f(Fc), f(Fh)), '1M+1A'),
    P(2, 3, r'小孩突然放開欄杆。描述並解釋他隨後相對平台的運動。（不可用「離心力」作解釋。）', r'The child suddenly lets go of the rail. Describe and explain his subsequent motion relative to the roundabout. (Do not use ‘centrifugal force’ in your explanation.)',
      r'90 N 的摩擦力不足以提供所需的 %s N 向心力。\quad 1\\小孩的路徑比圓周彎曲得較少（傾向沿切線運動），所以相對平台向外滑。\quad 1' % f(Fc),
      r'The friction of 90 N cannot provide the required %s N centripetal force. \quad 1\\His path curves less than the circle (he tends to move along a tangent), so he slides outwards relative to the roundabout. \quad 1' % f(Fc), '1+1')],
   **figs(lambda L: circ_dirs(L, 'ccw', 30, '', [], R=1.5, rot_at=220,
                             extra=r'\node[right,font=\footnotesize] at (1.5,0.75) {%s};' % ('小孩' if L == 'zh' else 'child'))))

# SQ-S10 難：豎直圓周中與圓心同高的位置（圖）
m_, r_, v_ = 0.30, 0.50, 3.0
T_ = m_ * v_ ** 2 / r_
W_ = m_ * G
Fn = math.hypot(T_, W_)
phi = math.degrees(math.atan(W_ / T_))
sq(3,
   r'一個質量 0.30 kg 的小球繫於長 0.50 m 的輕繩，在豎直平面上作圓周運動。小球經過與圓心 O 同一水平的 B 點時速率為 3.0 m s$^{-1}$（側視圖如下）。' + GZ,
   r'A small ball of mass 0.30 kg on a light string of length 0.50 m moves in a vertical circle. As it passes point B, at the same level as the centre O, its speed is 3.0 m s$^{-1}$ (side view below). ' + GE,
   [P(1, 2, r'寫出小球在 B 點所受的力及其方向。', r'State the forces on the ball at B and their directions.',
      r'重量（豎直向下）；繩的張力（水平指向 O）\quad 1', r'Weight (vertically downwards); tension (horizontally towards O) \quad 1', '1A'),
    P(2, 2, r'求小球在 B 點時繩的張力。', r'Find the tension in the string when the ball is at B.',
      r'張力獨自提供向心力：$T=\dfrac{mv^2}{r}=\dfrac{0.30(3.0)^2}{0.50}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_, 2),
      r'The tension alone provides the centripetal force: $T=\dfrac{mv^2}{r}=\dfrac{0.30(3.0)^2}{0.50}$ \quad 1M\\$T=%s$ N \quad 1A' % f(T_, 2), '1M+1A'),
    P(2, 3, r'求小球在 B 點所受合力的大小，及其方向與水平所成的角度。', r'Find the size of the resultant force on the ball at B and the angle its direction makes with the horizontal.',
      r'合力 $=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\$\tan\phi=\dfrac{%s}{%s}$，$\phi=%s^\circ$（在水平線下方，斜向 O 的下方）\quad 1A' % (f(T_, 2), f(W_), f(Fn), f(W_), f(T_, 2), f(phi)),
      r'Resultant $=\sqrt{%s^2+%s^2}=%s$ N \quad 1A\\$\tan\phi=\dfrac{%s}{%s}$, $\phi=%s^\circ$ (below the horizontal, pointing towards and below O) \quad 1A' % (f(T_, 2), f(W_), f(Fn), f(W_), f(T_, 2), f(phi)), '1A+1A'),
    P(1, 2, r'在 B 點合力並不指向圓心。這對小球的速率有何影響？', r'At B the resultant force does not point to the centre. What effect does this have on the speed of the ball?',
      r'重量沿切線方向（向下）的分量令小球的速率改變（向上運動時減慢，向下時加快）；所以豎直圓周運動不是勻速的。\quad 1',
      r'The weight acts along the tangent there, changing the ball’s speed (slowing it when moving up, speeding it when moving down); so the vertical circular motion is not at constant speed. \quad 1', '1')],
   **figs(lambda L: vcircle(L, 'ccw', {'B': 0}, string=0, extra=r'\node[font=\footnotesize] at (0,-2.1) {%s};' % VIEW[L]['side'])))


# =====================================================================
# 離開圓周及離心解釋 —— S（13 題）
# =====================================================================
TP = 'leave'

r_, fr = 0.70, 2.5
v_ = 2 * math.pi * r_ * fr
S(1, 2, 3,
  r'一名學生用投石帶令一塊石頭在水平面上作半徑 0.70 m 的圓周運動，每秒轉 2.5 圈，然後放開。求石頭放開一刻的速率，並寫出其速度方向。',
  r'A student whirls a stone in a sling in a horizontal circle of radius 0.70 m at 2.5 revolutions per second and then releases it. Find the speed of the stone at the instant of release and state the direction of its velocity.',
  r'$v=2\pi rf=2\pi(0.70)(2.5)=%s$ m s$^{-1}$ \quad 1A\\方向沿放開點的切線方向（與轉動方向一致）\quad 1' % f(v_),
  r'$v=2\pi rf=2\pi(0.70)(2.5)=%s$ m s$^{-1}$ \quad 1A\\Direction: along the tangent at the point of release (in the sense of rotation) \quad 1' % f(v_))

r_, w, Dw = 0.45, 4.0, 2.7
v_ = r_ * w
S(1, 2, 3,
  r'一個小球以長 0.45 m 的繩繫於光滑水平地面上的釘子，以 4.0 rad s$^{-1}$ 作勻速圓周運動。繩突然斷掉，小球沿切線方向前進，在該直線上 2.7 m 外有一幅牆。求小球由繩斷至撞牆所需的時間。',
  r'A small ball on a string of length 0.45 m tied to a nail on a smooth horizontal floor moves in uniform circular motion at 4.0 rad s$^{-1}$. The string suddenly breaks and the ball moves off along the tangent; a wall lies 2.7 m away along this line. Find the time from the break until the ball hits the wall.',
  r'$v=r\omega=0.45\times4.0=%s$ m s$^{-1}$（繩斷後速率不變）\quad 1M\\$t=\dfrac{2.7}{%s}=%s$ s \quad 1A' % (f(v_, 2), f(v_, 2), f(Dw / v_, 2)),
  r'$v=r\omega=0.45\times4.0=%s$ m s$^{-1}$ (unchanged after the break) \quad 1M\\$t=\dfrac{2.7}{%s}=%s$ s \quad 1A' % (f(v_, 2), f(v_, 2), f(Dw / v_, 2)))

m_, r_, Tm = 0.20, 0.50, 15.0
vmax = math.sqrt(Tm * r_ / m_)
S(1, 2, 3,
  r'一個質量 0.20 kg 的小物體以長 0.50 m 的細線繫於光滑水平桌面上的固定點，在桌面上作勻速圓周運動。細線能承受的最大張力為 15 N。求物體的最高速率。',
  r'A small object of mass 0.20 kg is tied by a thread of length 0.50 m to a fixed point on a smooth horizontal table and moves in uniform circular motion on the table. The thread can withstand a maximum tension of 15 N. Find the maximum speed of the object.',
  r'$15=\dfrac{0.20v^2}{0.50}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vmax),
  r'$15=\dfrac{0.20v^2}{0.50}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vmax))

m_, r_, w, Fa = 5.0e-5, 0.20, 25.0, 5.0e-3
Fn = m_ * w ** 2 * r_
S(1, 3, 4,
  r'一粒質量 $5.0\times10^{-5}$ kg 的水滴附在一塊水平轉盤上，與轉軸相距 0.20 m。轉盤以 25 rad s$^{-1}$ 轉動，轉盤對水滴的最大附着力為 $5.0\times10^{-3}$ N。水滴會否離開轉盤？試以計算說明。',
  r'A water drop of mass $5.0\times10^{-5}$ kg clings to a horizontal turntable 0.20 m from the axis. The turntable rotates at 25 rad s$^{-1}$ and the maximum adhesive force on the drop is $5.0\times10^{-3}$ N. Will the drop leave the turntable? Show your calculation.',
  r'所需向心力 $=m\omega^2r=(5.0\times10^{-5})(25)^2(0.20)$ \quad 1M\\$=%s$ N \quad 1A\\大於最大附着力 $5.0\times10^{-3}$ N，所以水滴會離開。\quad 1' % ('$' + sci(Fn, 3) + '$'),
  r'Centripetal force needed $=m\omega^2r=(5.0\times10^{-5})(25)^2(0.20)$ \quad 1M\\$=%s$ N \quad 1A\\This exceeds the maximum adhesion of $5.0\times10^{-3}$ N, so the drop will leave. \quad 1' % ('$' + sci(Fn, 3) + '$'))
Q[-1]['ans_zh'] = Q[-1]['ans_zh'].replace('$=$', '$=').replace('$$ N', '$ N')
Q[-1]['ans_en'] = Q[-1]['ans_en'].replace('$=$', '$=').replace('$$ N', '$ N')
assert Fn > Fa

m_, Fa, r_ = 4.0e-5, 0.020, 0.24
w = math.sqrt(Fa / (m_ * r_))
rpm = w * 60 / (2 * math.pi)
S(2, 3, 4,
  r'脫水機轉筒的半徑為 0.24 m。一粒質量 $4.0\times10^{-5}$ kg 的水滴附在緊貼筒壁的衣物上，衣物對它的最大附着力為 0.020 N。轉筒每分鐘最少要轉多少圈，水滴才會離開衣物？',
  r'The drum of a spin dryer has a radius of 0.24 m. A water drop of mass $4.0\times10^{-5}$ kg clings to the clothes pressed against the wall, and the maximum adhesive force on it is 0.020 N. What is the minimum number of revolutions per minute for the drop to leave the clothes?',
  r'$0.020=(4.0\times10^{-5})\omega^2(0.24)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\每分鐘圈數 $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (f(w), f(w), f(rpm)),
  r'$0.020=(4.0\times10^{-5})\omega^2(0.24)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (f(w), f(w), f(rpm)))

r_, Tp, h_ = 0.60, 0.30, 2.0
v_ = 2 * math.pi * r_ / Tp
t_ = math.sqrt(2 * h_ / G)
S(2, 3, 4,
  r'一名學生站在平台上，把繫在繩上的小球在離地面 2.0 m 的水平面上作半徑 0.60 m 的圓周運動，每轉一圈需時 0.30 s，然後放開。' + GZA + r'求小球落地點與放開點之間的水平距離。',
  r'A student on a platform whirls a small ball on a string in a horizontal circle of radius 0.60 m, 2.0 m above the ground, taking 0.30 s per revolution, and then lets go. ' + GEA + r' Find the horizontal distance between the point of release and the landing point.',
  r'$v=\dfrac{2\pi(0.60)}{0.30}=%s$ m s$^{-1}$ \quad 1A\\$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s \quad 1M\\距離 $=%s$ m \quad 1A' % (f(v_), f(t_), f(v_ * t_)),
  r'$v=\dfrac{2\pi(0.60)}{0.30}=%s$ m s$^{-1}$ \quad 1A\\$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s \quad 1M\\distance $=%s$ m \quad 1A' % (f(v_), f(t_), f(v_ * t_)))

v_ = 18.0
rmin = v_ ** 2 / G
S(2, 2, 3,
  r'一輛汽車以 18 m s$^{-1}$ 駛過一條拱橋的頂部，橋頂可視為豎直圓弧。' + GZ + r'為了令汽車在橋頂不會離開路面，橋頂圓弧的半徑最少要多大？',
  r'A car drives over the top of a hump-backed bridge at 18 m s$^{-1}$; the top can be taken as a vertical circular arc. ' + GE + r' What is the minimum radius of the arc so that the car does not leave the road at the top?',
  r'剛好不離開路面時 $N=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{18^2}{9.81}=%s$ m \quad 1A' % f(rmin),
  r'Just staying in contact, $N=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\$r=\dfrac{18^2}{9.81}=%s$ m \quad 1A' % f(rmin))

hc, r_, v_ = 1.2, 0.50, 3.0
H = hc + r_
t_ = math.sqrt(2 * H / G)
S(2, 3, 4,
  r'一個小球繫於長 0.50 m 的繩，在豎直平面上作圓周運動，圓心離地面 1.2 m。小球經過最高點時速率為 3.0 m s$^{-1}$，繩在此時斷掉。' + GZA + r'求小球落地點與最高點正下方地面點之間的距離。',
  r'A small ball on a string of length 0.50 m moves in a vertical circle whose centre is 1.2 m above the ground. As the ball passes the highest point at 3.0 m s$^{-1}$, the string breaks. ' + GEA + r' Find the distance between the landing point and the point on the ground directly below the highest point.',
  r'最高點離地 $1.2+0.50=1.7$ m，小球以 3.0 m s$^{-1}$ 水平飛出 \quad 1A\\$t=\sqrt{\dfrac{2(1.7)}{9.81}}=%s$ s \quad 1M\\距離 $=3.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(v_ * t_)),
  r'The highest point is $1.2+0.50=1.7$ m above the ground and the ball leaves horizontally at 3.0 m s$^{-1}$ \quad 1A\\$t=\sqrt{\dfrac{2(1.7)}{9.81}}=%s$ s \quad 1M\\distance $=3.0\times%s=%s$ m \quad 1A' % (f(t_), f(t_), f(v_ * t_)))

m_, r_, v_, t_ = 20.0, 0.80, 3.0, 0.50
Tn = m_ * v_ ** 2 / r_
S(2, 3, 4,
  r'一個質量 20 kg 的冰壺以長 0.80 m 的繩繫於光滑冰面上的一根柱，以 3.0 m s$^{-1}$ 繞柱作勻速圓周運動。求繩斷前繩的張力。繩突然斷掉，求繩斷後 0.50 s 內冰壺移動的距離，並說明其運動方向與繩斷前一刻繩的方向有何關係。',
  r'A curling stone of mass 20 kg, tied by a rope of length 0.80 m to a post on smooth ice, moves in uniform circular motion round the post at 3.0 m s$^{-1}$. Find the tension in the rope before it breaks. The rope suddenly breaks. Find the distance moved by the stone in the 0.50 s after the break, and state how its direction of motion is related to the direction of the rope just before the break.',
  r'$T=\dfrac{mv^2}{r}=\dfrac{20(3.0)^2}{0.80}=%s$ N \quad 1A\\繩斷後沒有水平力，冰壺以 3.0 m s$^{-1}$ 作勻速直線運動：距離 $=3.0\times0.50=%s$ m \quad 1A\\運動方向沿切線，與繩斷前一刻繩的方向垂直 \quad 1' % (f(Tn), f(v_ * t_, 2)),
  r'$T=\dfrac{mv^2}{r}=\dfrac{20(3.0)^2}{0.80}=%s$ N \quad 1A\\After the break there is no horizontal force, so the stone moves in a straight line at a constant 3.0 m s$^{-1}$: distance $=3.0\times0.50=%s$ m \quad 1A\\It moves along the tangent, perpendicular to the direction of the rope just before the break \quad 1' % (f(Tn), f(v_ * t_, 2)))

m_, r_, fm = 5.0e-3, 0.12, 0.020
vl = math.sqrt(fm * r_ / m_)
S(2, 2, 3,
  r'一枚質量 5.0 g 的硬幣放在水平轉盤上，與轉軸相距 0.12 m。轉盤對硬幣可提供的最大摩擦力為 0.020 N。轉盤的轉速慢慢增加，直至硬幣滑離。求硬幣開始滑動時的速率。',
  r'A coin of mass 5.0 g is placed on a horizontal turntable 0.12 m from the axis. The maximum friction the turntable can provide on the coin is 0.020 N. The turntable speeds up slowly until the coin slides off. Find the speed of the coin when it starts to slide.',
  r'$0.020=\dfrac{(5.0\times10^{-3})v^2}{0.12}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vl),
  r'$0.020=\dfrac{(5.0\times10^{-3})v^2}{0.12}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % f(vl))

w, m_, Fa = 80.0, 3.0e-5, 0.012
rmin = Fa / (m_ * w ** 2)
S(2, 2, 3,
  r'一部離心式沙律脫水器的籃以 80 rad s$^{-1}$ 轉動。菜葉上每粒質量 $3.0\times10^{-5}$ kg 的水點，所受的最大附着力為 0.012 N。求水點與轉軸的距離最少要多大，才會離開菜葉。',
  r'The basket of a salad spinner rotates at 80 rad s$^{-1}$. Each water drop of mass $3.0\times10^{-5}$ kg on the lettuce has a maximum adhesive force of 0.012 N. Find the minimum distance from the axis at which drops will leave the lettuce.',
  r'$0.012=(3.0\times10^{-5})(80)^2r$ \quad 1M\\$r=%s$ m \quad 1A' % f(rmin),
  r'$0.012=(3.0\times10^{-5})(80)^2r$ \quad 1M\\$r=%s$ m \quad 1A' % f(rmin))

fr, ang = 3.0, 60.0
tl = ang / 360 / fr
S(2, 2, 3,
  r'一名學生把繫在繩上的小球在水平面上轉動，每秒轉 3.0 圈。小球經過 P 點時，若放手，它會沿 P 點的切線方向飛出；但目標所在的方向比這切線方向沿轉動方向再轉了 $60^\circ$。小球經過 P 點後多久放手，才能飛向目標？',
  r'A student whirls a small ball on a string in a horizontal circle at 3.0 revolutions per second. If he let go as the ball passed point P, it would fly off along the tangent at P; but the target lies in a direction turned a further $60^\circ$ from this tangent, in the sense of rotation. How long after the ball passes P should he let go so that it flies towards the target?',
  r'切線方向隨小球轉過的角度轉動，須再轉 $60^\circ$，即 $\dfrac{60}{360}$ 圈 \quad 1M\\$t=\dfrac{60}{360}\times\dfrac{1}{3.0}=%s$ s \quad 1A' % f(tl),
  r'The tangent direction turns through the same angle as the ball, so it must turn another $60^\circ$, i.e. $\dfrac{60}{360}$ revolution \quad 1M\\$t=\dfrac{60}{360}\times\dfrac{1}{3.0}=%s$ s \quad 1A' % f(tl))

r_, v_, Ls, h_ = 0.30, 2.0, 0.40, 0.80
t_ = math.sqrt(2 * h_ / G)
along = Ls + v_ * t_
dist = math.sqrt(r_ ** 2 + along ** 2)
S(3, 3, 5,
  r'一個小球以長 0.30 m 的繩繫於光滑水平桌面中央的釘子，以 2.0 m s$^{-1}$ 作勻速圓周運動。桌面離地面 0.80 m。繩斷後，小球沿切線方向在桌面上滑行 0.40 m 到達桌邊，然後落到地上。' + GZA + r'求小球落地點與釘子正下方地面點之間的距離。',
  r'A small ball tied by a string of length 0.30 m to a nail at the centre of a smooth horizontal table moves in uniform circular motion at 2.0 m s$^{-1}$. The table top is 0.80 m above the floor. After the string breaks, the ball slides 0.40 m along the tangent to the table edge and then falls to the floor. ' + GEA + r' Find the distance between the landing point and the point on the floor directly below the nail.',
  r'離開桌邊後：$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s，水平再移動 $2.0\times%s=%s$ m \quad 1M\\沿切線方向共移動 $0.40+%s=%s$ m \quad 1A\\距離 $=\sqrt{0.30^2+%s^2}=%s$ m \quad 1A' % (f(t_), f(t_), f(v_ * t_), f(v_ * t_), f(along), f(along), f(dist)),
  r'After leaving the edge: $t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s, moving a further $2.0\times%s=%s$ m horizontally \quad 1M\\total distance along the tangent $=0.40+%s=%s$ m \quad 1A\\distance $=\sqrt{0.30^2+%s^2}=%s$ m \quad 1A' % (f(t_), f(t_), f(v_ * t_), f(v_ * t_), f(along), f(along), f(dist)))

# =====================================================================
# 向心力的來源 —— S（7 題）
# =====================================================================
TP = 'source'

m_, v_, r_ = 55.0, 8.0, 20.0
S(1, 2, 3,
  r'一名質量 55 kg 的滑冰者在水平冰面上以 8.0 m s$^{-1}$ 沿半徑 20 m 的彎道滑行。寫出提供向心力的力，並求其大小。',
  r'A skater of mass 55 kg skates at 8.0 m s$^{-1}$ round a bend of radius 20 m on level ice. State the force that provides the centripetal force and find its size.',
  r'冰面對冰刀的（側向）摩擦力 \quad 1\\$F=\dfrac{55(8.0)^2}{20}=%s$ N \quad 1A' % f(m_ * v_ ** 2 / r_),
  r'The (sideways) friction from the ice on the blades \quad 1\\$F=\dfrac{55(8.0)^2}{20}=%s$ N \quad 1A' % f(m_ * v_ ** 2 / r_))

m_, w, r_ = 0.25, 6.0, 0.60
S(1, 2, 3,
  r'一個質量 0.25 kg 的小球以長 0.60 m 的輕繩繫於光滑水平桌面上的釘子，以 6.0 rad s$^{-1}$ 作勻速圓周運動。求繩的張力。',
  r'A small ball of mass 0.25 kg is tied by a light string of length 0.60 m to a nail on a smooth horizontal table and moves in uniform circular motion at 6.0 rad s$^{-1}$. Find the tension in the string.',
  r'張力提供向心力：$T=m\omega^2r=0.25(6.0)^2(0.60)$ \quad 1M\\$T=%s$ N \quad 1A' % f(m_ * w ** 2 * r_),
  r'The tension provides the centripetal force: $T=m\omega^2r=0.25(6.0)^2(0.60)$ \quad 1M\\$T=%s$ N \quad 1A' % f(m_ * w ** 2 * r_))

v_, r_ = 80.0, 900.0
th = math.degrees(math.atan(v_ ** 2 / (r_ * G)))
S(2, 2, 3,
  r'一架飛機以 80 m s$^{-1}$ 在水平面上沿半徑 900 m 的圓周轉彎，升力垂直於機翼。' + GZ + r'求機翼與水平所成的角度。',
  r'An aeroplane turns at 80 m s$^{-1}$ in a horizontal circle of radius 900 m; the lift is perpendicular to the wings. ' + GE + r' Find the angle between the wings and the horizontal.',
  r'$L\cos\theta=mg$，$L\sin\theta=\dfrac{mv^2}{r}$，$\tan\theta=\dfrac{v^2}{rg}=\dfrac{80^2}{900(9.81)}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % f(th),
  r'$L\cos\theta=mg$, $L\sin\theta=\dfrac{mv^2}{r}$, $\tan\theta=\dfrac{v^2}{rg}=\dfrac{80^2}{900(9.81)}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % f(th))

m_, r_, v_ = 0.12, 0.25, 2.2
N_ = m_ * (v_ ** 2 / r_ - G)
S(2, 2, 3,
  r'一架質量 0.12 kg 的玩具車沿半徑 0.25 m 的豎直環形路軌內側行駛，以 2.2 m s$^{-1}$ 經過環的最高點。' + GZ + r'求路軌在最高點對玩具車的正向反作用力。',
  r'A toy car of mass 0.12 kg runs round the inside of a vertical loop of radius 0.25 m and passes the top at 2.2 m s$^{-1}$. ' + GE + r' Find the normal reaction from the track on the car at the top.',
  r'$N+mg=\dfrac{mv^2}{r}$（兩者都向下）\quad 1M\\$N=0.12\left(\dfrac{2.2^2}{0.25}-9.81\right)=%s$ N \quad 1A' % f(N_),
  r'$N+mg=\dfrac{mv^2}{r}$ (both downwards) \quad 1M\\$N=0.12\left(\dfrac{2.2^2}{0.25}-9.81\right)=%s$ N \quad 1A' % f(N_))

m_, l_, v_ = 28.0, 2.5, 4.0
T_ = m_ * (G + v_ ** 2 / l_)
S(2, 2, 3,
  r'一名小孩連座板的總質量為 28 kg，鞦韆繩長 2.5 m。鞦韆經過最低點時速率為 4.0 m s$^{-1}$。' + GZ + r'求此時繩的總張力。',
  r'A child and the seat have a total mass of 28 kg, and the swing ropes are 2.5 m long. As the swing passes the lowest point its speed is 4.0 m s$^{-1}$. ' + GE + r' Find the total tension in the ropes at that moment.',
  r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=28\left(9.81+\dfrac{4.0^2}{2.5}\right)=%s$ N \quad 1A' % f(T_),
  r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=28\left(9.81+\dfrac{4.0^2}{2.5}\right)=%s$ N \quad 1A' % f(T_))

R_, k_ = 8.0, 3.0
w = math.sqrt(k_ * G / R_)
Tp = 2 * math.pi / w
S(3, 3, 4,
  r'訓練機師用的大型離心機中，座艙裝在長臂末端，在水平面上繞豎直軸轉動，座艙與轉軸相距 8.0 m。設計者希望座椅靠背對機師的水平推力等於他重量的 3.0 倍。' + GZ + r'求離心機轉一圈所需的時間。',
  r'In a large centrifuge for training pilots, the cabin is at the end of a long arm that rotates in a horizontal plane about a vertical axis, 8.0 m from the axis. The designers want the horizontal push from the seat back on the pilot to be 3.0 times his weight. ' + GE + r' Find the time for one revolution.',
  r'座椅靠背的水平推力提供向心力：$m\omega^2(8.0)=3.0m(9.81)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (f(w), f(Tp)),
  r'The horizontal push from the seat back provides the centripetal force: $m\omega^2(8.0)=3.0m(9.81)$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (f(w), f(Tp)))

R_, th = 0.40, 40.0
r_ = R_ * math.sin(math.radians(th))
v_ = math.sqrt(G * r_ * math.tan(math.radians(th)))
S(3, 3, 5,
  r'一粒小鋼珠在半徑 0.40 m 的光滑半球形碗內壁上沿水平圓周以勻速率運動，碗的球心與鋼珠的連線與豎直線成 $40^\circ$。' + GZ + r'求鋼珠的速率。',
  r'A small steel ball moves at constant speed in a horizontal circle on the inner surface of a smooth hemispherical bowl of radius 0.40 m. The line joining the centre of the bowl to the ball makes $40^\circ$ with the vertical. ' + GE + r' Find the speed of the ball.',
  r'圓周半徑 $r=0.40\sin40^\circ=%s$ m \quad 1A\\$N\cos40^\circ=mg$，$N\sin40^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $v^2=gr\tan40^\circ$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (f(r_), f(v_)),
  r'Radius of circle $r=0.40\sin40^\circ=%s$ m \quad 1A\\$N\cos40^\circ=mg$, $N\sin40^\circ=\dfrac{mv^2}{r}$ $\Rightarrow$ $v^2=gr\tan40^\circ$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (f(r_), f(v_)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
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
            assert '上題' not in q[k] and 'previous question' not in q[k]
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('leave', 'MC'): 33, ('leave', 'SQ'): 20, ('leave', 'S'): 13,
                         ('source', 'MC'): 17, ('source', 'SQ'): 10, ('source', 'S'): 7}), c
    d = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    return d, a


_DIFF, _ANS = _selfcheck()
