# D1 新題：電荷與起電（批次 D1-b1）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'charge': {'zh': '電荷與起電', 'en': 'Charges and charging'}}
T = 'charge'
E = 1.60e-19      # 電子電荷量
ME = 9.11e-31     # 電子質量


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


def sci(x, n=3):
    """科學記數：a\\times10^{b}（不含 $），四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (str(m), e)


# ---------------- 圖件 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'ins': '絕緣座', 'rod_p': '帶正電的棒', 'rod_n': '帶負電的棒', 'finger': '手指', 'cap': '金屬帽',
           'leaf': '金箔', 'case': '金屬外殼', 'plug': '絕緣塞', 'thread': '絕緣線', 'earth': '接地',
           'wool': '羊毛布', 'poly': '聚乙烯棒', 'rodXY': '金屬棒', 'switch': '開關 S', 'plate': '金屬板',
           'ball': '金屬塗層小球', 'stool': '絕緣凳', 'dome': '金屬圓頂', 'tap': '水龍頭', 'water': '水流',
           'eht': 'E.H.T. 電源', 'ins_handle': '絕緣柄', 'disc': '金屬片'},
    'en': {'ins': 'insulating stand', 'rod_p': 'positively charged rod', 'rod_n': 'negatively charged rod',
           'finger': 'finger', 'cap': 'metal cap', 'leaf': 'gold leaf', 'case': 'metal case', 'plug': 'insulating plug',
           'thread': 'insulating thread', 'earth': 'earth', 'wool': 'woollen cloth', 'poly': 'polythene rod',
           'rodXY': 'metal rod', 'switch': 'switch S', 'plate': 'metal plate', 'ball': 'metal-coated ball',
           'stool': 'insulating stool', 'dome': 'metal dome', 'tap': 'tap', 'water': 'water stream',
           'eht': 'E.H.T. supply', 'ins_handle': 'insulating handle', 'disc': 'metal disc'},
}


def sg(x, y, s, size=r'\scriptsize'):
    """畫一個 + 或 − 號。"""
    return r'\node[font=%s,inner sep=0] at (%.3f,%.3f) {$%s$};' % (size, x, y, '+' if s == '+' else '-')


def arc_signs(cx, cy, r, s, angles):
    return ''.join(sg(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)), s) for a in angles)


def sphere(cx, cy, r=0.6, left=None, right=None, uni=None, name=None, name_pos='above', stand=True, label_stand=None):
    """放在絕緣座上的金屬球。left/right=('+',n)：在左/右邊畫 n 個電荷；uni=('+',n)：均勻分佈。"""
    b = ''
    if stand:
        b += r'\draw[fill=gray!30] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx - 0.08, cy - r - 1.1, cx + 0.08, cy - r + 0.02)
        b += r'\draw[fill=gray!55] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx - 0.5, cy - r - 1.22, cx + 0.5, cy - r - 1.1)
        if label_stand:
            b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (cx + 0.12, cy - r - 0.6, label_stand)
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (cx, cy, r)
    rr = r * 0.72
    for side, a0 in ((left, 180), (right, 0)):
        if side:
            s, n = side
            span = 90 if n > 3 else 60
            angs = [a0 - span / 2 + span * i / (n - 1) for i in range(n)] if n > 1 else [a0]
            b += arc_signs(cx, cy, rr, s, angs)
    if uni:
        s, n = uni
        b += arc_signs(cx, cy, rr, s, [90 + 360 * i / n for i in range(n)])
    if name:
        if name_pos == 'above':
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (cx, cy + r, name)
        else:
            b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (name_pos, cx, cy, name)
    return b


def rod(x1, y1, length, ang, s, n=4, w=0.24, label=None, lab_pos='above'):
    """帶電棒：由 (x1,y1) 沿角度 ang 伸出，s='+'/'-'/None。"""
    b = r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f]' % (x1, y1, ang)
    b += r'\draw[fill=gray!15] (0,%.3f) rectangle (%.3f,%.3f);' % (-w / 2, length, w / 2)
    if s:
        for i in range(n):
            x = 0.25 + (length * 0.45 - 0.25) * i / max(n - 1, 1)
            b += r'\node[font=\scriptsize,inner sep=0] at (%.3f,0) {$%s$};' % (x, '+' if s == '+' else '-')
    b += r'\end{scope}'
    if label:
        ex, ey = x1 + length * 0.6 * math.cos(math.radians(ang)), y1 + length * 0.6 * math.sin(math.radians(ang))
        b += r'\node[%s,font=\footnotesize,inner sep=4pt] at (%.3f,%.3f) {%s};' % (lab_pos, ex, ey, label)
    return b


def earth(x, y):
    """接地符號，(x,y) 為導線末端。"""
    return (r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y - 0.15) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
                x - 0.3, y - 0.15, x + 0.3, y - 0.15, x - 0.19, y - 0.25, x + 0.19, y - 0.25, x - 0.08, y - 0.35, x + 0.08, y - 0.35))


def finger(x, y, ang=90, label=None, lab_side='right'):
    """手指：指尖在 (x,y)，由指尖沿 ang 方向伸出。"""
    b = r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f]' % (x, y, ang - 90)
    b += r'\draw[fill=white] (-0.17,1.3) -- (-0.17,0.17) arc[start angle=180,end angle=360,radius=0.17] -- (0.17,1.3);'
    b += r'\draw (-0.09,0.12) .. controls (-0.09,0.32) and (0.09,0.32) .. (0.09,0.12);'
    b += r'\end{scope}'
    if label:
        ex, ey = x + 0.9 * math.cos(math.radians(ang)), y + 0.9 * math.sin(math.radians(ang))
        b += r'\node[%s,font=\footnotesize,inner sep=5pt] at (%.3f,%.3f) {%s};' % (lab_side, ex, ey, label)
    return b


def electroscope(x=0, y=0, angle=0, cap=None, leaf=None, labels=None, L='zh'):
    """金箔驗電器。cap/leaf=('+',n)。angle：金箔張開角度（度）。labels=True 時標示各部分。"""
    t = LAB[L]
    b = r'\draw[thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 1.3, y, x + 1.3, y + 2.5)
    b += r'\draw[gray] (%.3f,%.3f) circle (0.95);' % (x, y + 1.15)
    b += r'\draw[fill=gray!45] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.2, y + 2.4, x + 0.2, y + 2.68)
    b += r'\draw[line width=1.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + 3.2, x, y + 0.55)
    b += r'\draw[fill=gray!20] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.75, y + 3.2, x + 0.75, y + 3.34)
    hx, hy, ln = x + 0.04, y + 1.85, 1.05
    a = math.radians(angle)
    lx, ly = hx + ln * math.sin(a), hy - ln * math.cos(a)
    b += r'\draw[line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (hx, hy, lx + (0.03 if angle == 0 else 0), ly)
    if cap:
        s, n = cap
        b += ''.join(sg(x - 0.55 + 1.1 * i / max(n - 1, 1), y + 3.5, s) for i in range(n))
    if leaf:
        s, n = leaf
        for i in range(n):
            f = 0.3 + 0.55 * i / max(n - 1, 1)
            b += sg(x - 0.17, hy - f * ln, s)
            px, py = hx + f * ln * math.sin(a), hy - f * ln * math.cos(a)
            b += sg(px + 0.17 * math.cos(a), py + 0.17 * math.sin(a), s)
    if labels:
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize,text=black] {%s};' % (x + 0.75, y + 3.27, x + 1.6, y + 3.27, t['cap'])
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize,text=black] {%s};' % (x + 0.2, y + 2.55, x + 1.6, y + 2.75, t['plug'])
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize,text=black] {%s};' % (lx, ly + 0.25, x + 1.6, y + 1.3, t['leaf'])
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,font=\footnotesize,text=black] {%s};' % (x + 1.3, y + 0.35, x + 1.6, y + 0.35, t['case'])
    return b


def hang(x, ytop, length, ang, r=0.22, name=None, signs=None, name_side='below'):
    """以絕緣線懸掛的小球：懸點 (x,ytop)；ang：線偏離垂直的角度（正值向右）。回傳 (code, 球心x, 球心y)。"""
    a = math.radians(ang)
    bx, by = x + length * math.sin(a), ytop - length * math.cos(a)
    b = r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, ytop, bx - r * math.sin(a), by + r * math.cos(a))
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (%.3f);' % (bx, by, r)
    if signs:
        b += sg(bx, by, signs)
    if name:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (name_side, bx, by - (r if name_side == 'below' else 0), name)
    return b, bx, by


def support(x1, x2, y):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    n = int((x2 - x1) / 0.2)
    for i in range(n):
        xx = x1 + 0.1 + i * 0.2
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (xx, y, xx + 0.12, y + 0.12)
    return b


def table(rows, cw=1.6, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol - 1):
        xx = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (xx, xx, -H)
    for r, (h, vals) in enumerate(rows):
        yy = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, yy, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, yy, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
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


Q = []

# ===================== 圖（各題用） =====================
def f_es_rod(L, rod_s='-', angle=30, cap=None, leaf=None, rod_y=4.3, rod_lab=True, finger_on=False):
    """驗電器 + 上方斜放的帶電棒。"""
    t = LAB[L]
    b = PIC + electroscope(0, 0, angle, cap, leaf, L=L)
    b += rod(0.25, rod_y, 3.0, 20, rod_s, 4, label=(t['rod_p'] if rod_s == '+' else t['rod_n']) if rod_lab else None, lab_pos='above left')
    if finger_on:
        b += finger(-0.75, 3.27, 180, t['finger'], 'above')
    return b + END


def f_es_label(L):
    return PIC + electroscope(0, 0, 32, labels=True, L=L) + END


# =====================================================================
# MC 易（15）
# =====================================================================
Q.append(mc(1,
    r'用羊毛布摩擦一枝不帶電的聚乙烯棒後，聚乙烯棒帶負電。下列哪一項正確描述摩擦期間發生的事情？',
    r'An uncharged polythene rod is rubbed with a woollen cloth and becomes negatively charged. Which of the following correctly describes what happens during rubbing?',
    ('電子由羊毛布轉移到聚乙烯棒', 'Electrons are transferred from the cloth to the rod.'),
    [('正電荷由聚乙烯棒轉移到羊毛布', 'Positive charges are transferred from the rod to the cloth.'),
     ('電子由聚乙烯棒轉移到羊毛布', 'Electrons are transferred from the rod to the cloth.'),
     ('摩擦產生了新的負電荷，留在聚乙烯棒上', 'Rubbing creates new negative charges, which stay on the rod.')],
    'B',
    r'摩擦起電只是電子由一件物體轉移到另一件物體；固體中的正電荷（質子）不會移動，電荷也不會被創造。聚乙烯棒得到電子而帶負電，所以電子由羊毛布轉移到聚乙烯棒。',
    r'Charging by friction only transfers electrons from one object to the other; positive charges (protons) in solids do not move and no charge is created. The rod gains electrons, so electrons move from the cloth to the rod.'))

Q.append(mc(1,
    r'一枝玻璃棒用絲綢摩擦後帶 $+5.0$ nC 的電荷。假設摩擦前兩者都不帶電，而且沒有電荷流失，絲綢帶多少電荷？',
    r'A glass rod rubbed with silk acquires a charge of $+5.0$ nC. Both were uncharged before rubbing and no charge is lost. What is the charge on the silk?',
    r'$-5.0$ nC',
    [r'$+5.0$ nC', r'0', r'$-2.5$ nC'],
    'C',
    r'電荷守恆：摩擦前總電荷為零，摩擦後總電荷仍為零，所以絲綢帶 $-5.0$ nC。玻璃棒失去多少電子，絲綢便得到多少電子。',
    r'Charge is conserved: the total charge is zero before and after rubbing, so the silk carries $-5.0$ nC. The silk gains exactly the electrons the rod loses.'))

def f_rod_ball(L, rod_s, ang, ball_s=None):
    t = LAB[L]
    b = PIC + support(-0.6, 0.6, 2.2)
    c, bx, by = hang(0, 2.2, 1.9, ang, r=0.25, signs=ball_s)
    b += c + r'\draw[densely dashed,gray] (0,2.2) -- (0,0.15);'
    b += rod(-1.0 - 3.0, by, 3.0, 0, rod_s, 4,
             label=t['rod_p'] if rod_s == '+' else t['rod_n'], lab_pos='below')
    return b + END

Q.append(mc(1,
    r'一個以絕緣線懸掛的輕小球放在一枝帶正電的醋酸纖維棒附近。小球被棒排斥，如圖所示。小球帶甚麼電荷？',
    r'A light ball hung by an insulating thread is placed near a positively charged acetate rod. The ball is repelled by the rod, as shown. What is the charge on the ball?',
    ('必定帶正電', 'It must be positively charged.'),
    [('必定帶負電', 'It must be negatively charged.'),
     ('必定不帶電', 'It must be uncharged.'),
     ('可能帶負電或不帶電', 'It may be negatively charged or uncharged.')],
    'A',
    r'同性電荷互相排斥。不帶電的物體只會被帶電棒吸引，不會被排斥，所以排斥是帶電的確實證據：小球必定帶正電。',
    r'Like charges repel. An uncharged object is only attracted by a charged rod, never repelled, so repulsion is a sure test: the ball must be positive.',
    **figs(lambda L: f_rod_ball(L, '+', 22))))

Q.append(mc(1,
    r'一名學生用手直接握住一枝銅棒，再用羊毛布摩擦它，發現銅棒不能帶電。主要原因是甚麼？',
    r'A student holds a copper rod directly in his hand and rubs it with a woollen cloth. He finds that the copper rod cannot be charged. What is the main reason?',
    ('銅棒得到的電荷經過學生的身體流到地面', 'The charge it gains flows through the student’s body to the earth.'),
    [('銅原子內沒有電子', 'Copper atoms contain no electrons.'),
     ('羊毛布與銅摩擦時不會有電子轉移', 'No electrons are transferred when wool is rubbed on copper.'),
     ('銅是絕緣體，電荷不能在它上面移動', 'Copper is an insulator, so charges cannot move on it.')],
    'D',
    r'銅是導體，人體也是導體。摩擦時銅棒上的電荷會經手和身體流到大地，所以銅棒不能保留電荷。若給銅棒裝上絕緣柄，便可以用摩擦令它帶電。',
    r'Copper and the human body are both conductors. Any charge on the rod flows through the hand and body to earth, so the rod cannot keep it. With an insulating handle the copper rod can be charged by rubbing.'))

Q.append(mc(1,
    r'一枝帶負電的棒接觸一個不帶電的金箔驗電器的金屬帽，然後移走。下列哪一項正確描述驗電器最後的情況？',
    r'A negatively charged rod touches the metal cap of an uncharged gold-leaf electroscope and is then removed. Which of the following correctly describes the electroscope afterwards?',
    ('驗電器帶負電，金箔張開', 'The electroscope is negatively charged and the leaf diverges.'),
    [('驗電器帶正電，金箔張開', 'The electroscope is positively charged and the leaf diverges.'),
     ('驗電器帶負電，金箔閉合', 'The electroscope is negatively charged and the leaf collapses.'),
     ('驗電器不帶電，金箔閉合', 'The electroscope is uncharged and the leaf collapses.')],
    'C',
    r'接觸起電：部分電子由棒流到驗電器，驗電器帶與棒同號的負電。金箔和金屬板都帶負電，互相排斥，所以移走棒後金箔仍然張開。（帶正電是感應起電的結果。）',
    r'Charging by contact: some electrons flow from the rod to the electroscope, which becomes negative like the rod. The leaf and the plate are both negative and repel, so the leaf stays open after the rod is removed. (A positive result would come from induction.)'))

Q.append(mc(1,
    r'下列哪一組物料全部都是電的導體？',
    r'Which of the following groups contains only conductors of electricity?',
    ('鋁、石墨、人體', 'aluminium, graphite, the human body'),
    [('銅、玻璃、鹽水', 'copper, glass, salt water'),
     ('鐵、聚乙烯、石墨', 'iron, polythene, graphite'),
     ('尼龍、絲綢、乾木', 'nylon, silk, dry wood')],
    'D',
    r'金屬（鋁）和石墨有自由電子，人體含有可導電的鹽溶液，都是導體。玻璃、聚乙烯、尼龍、絲綢、乾木都是絕緣體。',
    r'Metals (aluminium) and graphite have free electrons, and the body contains conducting salt solutions, so all three conduct. Glass, polythene, nylon, silk and dry wood are insulators.'))

Q.append(mc(1,
    r'一個放在絕緣座上的金屬球帶負電。一名學生用手指接觸金屬球後移開。下列哪一項正確描述接觸期間的電荷流動及金屬球最後的情況？',
    r'A metal sphere on an insulating stand is negatively charged. A student touches it with a finger and then removes the finger. Which of the following correctly describes the charge flow during the contact and the final state of the sphere?',
    ('電子由金屬球流到大地；金屬球不帶電', 'Electrons flow from the sphere to earth; the sphere becomes uncharged.'),
    [('電子由大地流到金屬球；金屬球不帶電', 'Electrons flow from earth to the sphere; the sphere becomes uncharged.'),
     ('正電荷由大地流到金屬球；金屬球不帶電', 'Positive charges flow from earth to the sphere; the sphere becomes uncharged.'),
     ('電子由金屬球流到大地；金屬球帶正電', 'Electrons flow from the sphere to earth; the sphere becomes positive.')],
    'B',
    r'人體和大地是導體，金屬球多出的電子經手指流到大地，直至金屬球不帶電為止。流動的是電子，不是正電荷；大地不會令金屬球變成帶正電。',
    r'The body and the earth conduct, so the excess electrons flow through the finger to earth until the sphere is neutral. Only electrons move, not positive charges, and earthing does not make the sphere positive.'))

Q.append(mc(1,
    r'油缸車在卸油時，會用一條導線把油缸接地。這樣做的主要原因是甚麼？',
    r'When a fuel tanker unloads fuel, its tank is connected to earth by a conducting cable. What is the main reason for this?',
    ('讓因摩擦而積聚在油缸上的電荷流走，避免產生火花引起爆炸', 'To let charge built up on the tank by friction flow away, so that no spark ignites the fuel.'),
    [('令燃油流得更快', 'To make the fuel flow faster.'),
     ('防止燃油被大地的電荷污染', 'To stop charges in the earth contaminating the fuel.'),
     ('令油缸帶正電，以吸引燃油', 'To make the tank positive so that it attracts the fuel.')],
    'A',
    r'燃油在管道中流動時與管壁摩擦，油缸會積聚電荷。若電荷積聚至很多，可能產生火花點燃燃油蒸氣。接地讓電荷持續流到大地。',
    r'Fuel rubbing against pipes as it flows charges the tank. A large build-up could cause a spark that ignites the fuel vapour. Earthing lets the charge flow away continuously.'))

Q.append(mc(1,
    r'一枝帶電的棒吸引一個以絕緣線懸掛的輕小球。由此可以得出甚麼結論？',
    r'A charged rod attracts a light ball hung by an insulating thread. What can be concluded?',
    ('小球帶與棒相反的電荷，或不帶電', 'The ball carries charge opposite to the rod, or is uncharged.'),
    [('小球必定帶與棒相反的電荷', 'The ball must carry charge opposite to the rod.'),
     ('小球必定不帶電', 'The ball must be uncharged.'),
     ('小球帶與棒相同的電荷', 'The ball carries the same kind of charge as the rod.')],
    'C',
    r'異性電荷互相吸引；帶電體也會吸引不帶電的物體（感應電荷較近帶電體）。所以吸引不能證明小球帶電，只能說小球帶相反電荷或不帶電。',
    r'Unlike charges attract, but a charged object also attracts an uncharged one (the induced charges are nearer the rod). So attraction only shows the ball is oppositely charged or uncharged.'))

Q.append(mc(1,
    r'在乾燥的日子，一名學生用膠梳梳頭後，發現頭髮豎起並且互相分開。頭髮互相分開的原因是甚麼？',
    r'On a dry day, a student combs his hair with a plastic comb. His hairs stand up and spread apart. Why do the hairs spread apart?',
    ('每條頭髮都帶同號電荷，互相排斥', 'Each hair carries the same kind of charge, so they repel each other.'),
    [('每條頭髮都不帶電，互相排斥', 'The hairs are uncharged and repel each other.'),
     ('相鄰的頭髮帶異號電荷，互相排斥', 'Neighbouring hairs carry opposite charges and repel each other.'),
     ('梳子吸走了頭髮的質量', 'The comb removes mass from the hairs.')],
    'A',
    r'梳子與頭髮摩擦，電子在兩者之間轉移，所有頭髮都帶同號電荷（與梳子相反），同性相斥，所以分開。',
    r'Rubbing transfers electrons between comb and hair, so all hairs carry the same kind of charge (opposite to the comb). Like charges repel, so they spread apart.'))

Q.append(mc(1,
    r'一個氣球在頭髮上摩擦後帶負電，然後可以「黏」在一幅不帶電的牆上。下列哪一項是最好的解釋？',
    r'A balloon rubbed on hair becomes negatively charged. It then "sticks" to an uncharged wall. Which of the following is the best explanation?',
    ('氣球令牆的表面感應出正電荷，兩者互相吸引', 'The balloon induces positive charge on the wall surface, which attracts it.'),
    [('牆本身帶正電', 'The wall itself is positively charged.'),
     ('氣球上的負電荷流入牆內', 'The negative charges on the balloon flow into the wall.'),
     ('氣球感應出負電荷在牆的表面', 'The balloon induces negative charge on the wall surface.')],
    'B',
    r'帶負電的氣球推開牆表面附近的電子（或令分子極化），使近氣球的表面帶正電，異性相吸。牆不帶電；若電荷流走，氣球便不會黏住。',
    r'The negative balloon pushes electrons in the wall surface away (or polarises its molecules), leaving the near surface positive. Unlike charges attract. The wall is uncharged overall; if the charge flowed away the balloon would not stick.'))

Q.append(mc(1,
    r'在電子工場內，技術員工作時會戴上一條以導線接地的「防靜電手帶」。這樣做的主要目的是甚麼？',
    r'In an electronics workshop, technicians wear an "anti-static wrist strap" connected to earth by a wire. What is the main purpose?',
    ('讓技術員身上積聚的電荷流到大地，避免放電損壞電子元件', 'To let charge on the technician’s body flow to earth, so that discharges do not damage electronic components.'),
    [('令技術員身體帶正電', 'To make the technician’s body positively charged.'),
     ('防止技術員觸電', 'To protect the technician from electric shocks from the mains.'),
     ('令電子元件帶電，方便安裝', 'To charge the electronic components for easier assembly.')],
    'D',
    r'人走動時與衣服、地面摩擦而積聚電荷；碰到電子元件時突然放電，可能損壞元件。手帶接地，電荷一產生便流走。',
    r'Walking and rubbing against clothes charges the body; a sudden discharge into a component may damage it. The earthed strap lets the charge flow away as soon as it builds up.'))

Q.append(mc(1,
    r'為甚麼金屬是良好的電導體？',
    r'Why are metals good conductors of electricity?',
    ('金屬內有大量可以自由移動的電子', 'Metals contain many electrons that are free to move.'),
    [('金屬內的質子可以自由移動', 'The protons in metals are free to move.'),
     ('金屬原子不含電子', 'Metal atoms have no electrons.'),
     ('金屬內的正離子可以在金屬內流動', 'The positive ions in metals can flow through the metal.')],
    'D',
    r'金屬內有大量自由電子，電荷可以藉這些電子移動。質子在原子核內，正離子固定在晶格位置，都不能自由移動。',
    r'Metals have many free electrons that carry charge through the metal. Protons are in nuclei and the positive ions are fixed in the lattice, so they cannot move freely.'))

Q.append(mc(1,
    r'一個金箔驗電器帶正電，金箔張開。一枝帶正電的棒慢慢移近驗電器的金屬帽，但沒有接觸它。金箔會怎樣？',
    r'A gold-leaf electroscope is positively charged and its leaf is open. A positively charged rod is moved slowly towards the cap without touching it. What happens to the leaf?',
    ('張開得更大', 'It diverges more.'),
    [('閉合', 'It collapses.'),
     ('先閉合，然後再張開', 'It first collapses and then diverges again.'),
     ('保持不變', 'It stays the same.')],
    'A',
    r'棒上的正電荷吸引電子由金箔和金屬板流向金屬帽，金箔和金屬板帶更多正電荷，排斥更強，所以張開更大。這是檢驗棒帶正電的可靠方法。',
    r'The positive rod attracts electrons from the leaf and plate up to the cap, so the leaf and plate carry more positive charge and repel more. The leaf diverges further — a reliable test for a positive rod.'))

Q.append(mc(1,
    r'下列哪一個是一件物體可能帶的電荷？（電子電荷的大小 $e=1.60\times10^{-19}$ C）',
    r'Which of the following could be the charge on an object? (Magnitude of electron charge $e=1.60\times10^{-19}$ C)',
    r'$-4.8\times10^{-19}$ C',
    [r'$-2.4\times10^{-19}$ C', r'$+1.0\times10^{-19}$ C', r'$+4.0\times10^{-19}$ C'],
    'B',
    r'物體的電荷必定是 $e$ 的整數倍。$4.8\times10^{-19}=3e$，可以；$2.4\times10^{-19}=1.5e$、$1.0\times10^{-19}=0.625e$、$4.0\times10^{-19}=2.5e$ 都不是整數倍。',
    r'Any charge must be a whole-number multiple of $e$. $4.8\times10^{-19}=3e$ is possible; $2.4\times10^{-19}=1.5e$, $1.0\times10^{-19}=0.625e$ and $4.0\times10^{-19}=2.5e$ are not whole multiples.'))
assert abs(4.8e-19 / E - 3) < 1e-9


# =====================================================================
# MC 中（25）
# =====================================================================
Q.append(mc(2,
    r'一枝帶正電的棒移近一個不帶電的金箔驗電器的金屬帽，但沒有接觸它，如圖所示。下列哪一項正確描述金屬帽及金箔所帶的電荷？',
    r'A positively charged rod is brought near the cap of an uncharged gold-leaf electroscope without touching it, as shown. Which of the following correctly describes the charges on the cap and on the leaf?',
    ('金屬帽帶負電，金箔帶正電', 'cap negative, leaf positive'),
    [('金屬帽帶正電，金箔帶負電', 'cap positive, leaf negative'),
     ('金屬帽和金箔都帶正電', 'cap and leaf both positive'),
     ('金屬帽和金箔都不帶電', 'cap and leaf both uncharged')],
    'B',
    r'正電荷吸引電子移向金屬帽，金屬帽帶負電；金箔和金屬板失去電子而帶正電，互相排斥，金箔張開。驗電器的總電荷仍是零。',
    r'The positive rod attracts electrons up to the cap, which becomes negative; the leaf and plate lose electrons, become positive and repel, so the leaf opens. The total charge on the electroscope is still zero.',
    **figs(lambda L: f_es_rod(L, '+', 30))))

Q.append(mc(2,
    r'一個金箔驗電器帶正電，金箔張開。一枝帶負電的棒由遠處慢慢移近金屬帽，最後非常接近金屬帽（沒有接觸）。在整個過程中，金箔會怎樣？',
    r'A gold-leaf electroscope is positively charged and its leaf is open. A negatively charged rod is moved slowly from far away until it is very close to the cap (without touching). What happens to the leaf during the whole process?',
    ('先逐漸閉合，然後再張開', 'It gradually collapses, then diverges again.'),
    [('一直張開得更大', 'It keeps diverging more.'),
     ('逐漸閉合，然後保持閉合', 'It gradually collapses and stays collapsed.'),
     ('保持不變', 'It stays the same.')],
    'C',
    r'負電荷把電子推向金箔，中和金箔上的正電荷，金箔逐漸閉合；棒再移近時，更多電子被推到金箔，金箔和金屬板帶負電，於是再次張開。若以為只會閉合，便忽略了棒很近時的情況。',
    r'The negative rod repels electrons down to the leaf, neutralising its positive charge, so the leaf collapses. As the rod comes closer, more electrons are pushed down; the leaf and plate become negative and the leaf opens again. Saying it just collapses ignores what happens when the rod is very close.'))

def f_xy(L, rod_s='+', fing='Y'):
    t = LAB[L]
    b = PIC + r'\draw[thick,fill=gray!8] (0,0) rectangle (4,0.3);'
    b += r'\node[below left,inner sep=2pt] at (0,0) {X}; \node[below right,inner sep=2pt] at (4,0) {Y};'
    for xx in (0.8, 3.2):
        b += r'\draw[fill=gray!30] (%.2f,-1.1) rectangle (%.2f,0);' % (xx - 0.08, xx + 0.08)
        b += r'\draw[fill=gray!55] (%.2f,-1.22) rectangle (%.2f,-1.1);' % (xx - 0.45, xx + 0.45)
    b += r'\node[font=\footnotesize] at (2,-0.75) {%s};' % t['ins']
    b += rod(-3.4, 0.15, 3.0, 0, rod_s, 4, label=t['rod_p'] if rod_s == '+' else t['rod_n'], lab_pos='above')
    if fing == 'Y':
        b += finger(4.0, 0.15, 0, t['finger'], 'above')
    elif fing == 'X':
        b += finger(0.4, 0.3, 90, t['finger'], 'right')
    return b + END

Q.append(mc(2,
    r'一枝不帶電的金屬棒 XY 放在兩個絕緣座上。一枝帶正電的棒放在 X 端附近，然後用手指接觸 Y 端，如圖所示。移開手指後，再移走帶電棒。金屬棒 XY 最後帶甚麼電荷？',
    r'An uncharged metal rod XY rests on two insulating stands. A positively charged rod is held near end X and a finger touches end Y, as shown. The finger is removed and then the charged rod is taken away. What is the final charge on the metal rod XY?',
    ('整枝棒帶負電', 'The whole rod is negatively charged.'),
    [('整枝棒帶正電', 'The whole rod is positively charged.'),
     ('X 端帶負電，Y 端帶正電', 'End X is negative and end Y is positive.'),
     ('不帶電', 'It is uncharged.')],
    'A',
    r'手指接觸哪一端都一樣：金屬棒和人體連成一個導體，帶正電的棒把電子由大地吸上金屬棒。先移開手指，多出的電子留在棒上；移走帶電棒後電子散開，整枝棒帶負電。以為接觸遠端 Y 會令棒帶正電是常見錯誤。',
    r'It does not matter which end is touched: the rod and body form one conductor and the positive rod attracts electrons up from earth. Removing the finger first traps the extra electrons; after the charged rod is removed they spread out, so the whole rod is negative. Thinking that touching far end Y gives a positive rod is a common mistake.',
    **figs(f_xy)))

def f_tribo(L):
    names = ['尼龍', '羊毛', '絲綢', '紙', '聚乙烯'] if L == 'zh' else ['nylon', 'wool', 'silk', 'paper', 'polythene']
    cw = 1.9
    b = PIC
    for k, nm in enumerate(names):
        b += r'\draw (%.2f,0) rectangle (%.2f,0.7); \node at (%.2f,0.35) {%s};' % (k * cw, (k + 1) * cw, (k + 0.5) * cw, nm)
    W = 5 * cw
    b += r'\draw[{Stealth[length=2mm]}-{Stealth[length=2mm]}] (0.2,-0.35) -- (%.2f,-0.35);' % (W - 0.2)
    lo, hi = (('較易失去電子', '較易得到電子') if L == 'zh' else ('loses electrons more easily', 'gains electrons more easily'))
    b += r'\node[below right,font=\footnotesize,inner sep=3pt] at (0,-0.4) {%s};' % lo
    b += r'\node[below left,font=\footnotesize,inner sep=3pt] at (%.2f,-0.4) {%s};' % (W, hi)
    return b + END

Q.append(mc(2,
    r'下表按物料失去電子的難易排列（越左越容易失去電子）。下列哪一對物料互相摩擦後，表中排在左方的物料帶負電？',
    r'The table lists some materials in order of how easily they lose electrons (the further left, the more easily electrons are lost). For which pair, after rubbing together, does the material further left in the table become negative?',
    ('沒有一對會出現這情況', 'This happens for none of the pairs.'),
    [('尼龍與絲綢', 'nylon and silk'),
     ('羊毛與聚乙烯', 'wool and polythene'),
     ('紙與聚乙烯', 'paper and polythene')],
    'D',
    r'兩種物料摩擦時，較易失去電子的（排在左方）把電子交給另一方，所以排在左方的必定帶正電。任何一對都不會令左方物料帶負電。',
    r'When two materials are rubbed, the one that loses electrons more easily (further left) gives electrons to the other, so it always becomes positive. No pair makes the left-hand material negative.',
    **figs(f_tribo)))

Q.append(mc(2,
    r'一枝聚乙烯棒用羊毛布摩擦後，得到 $2.5\times10^{10}$ 粒電子。聚乙烯棒帶多少電荷？（$e=1.60\times10^{-19}$ C）',
    r'A polythene rod gains $2.5\times10^{10}$ electrons when rubbed with a woollen cloth. What is the charge on the rod? ($e=1.60\times10^{-19}$ C)',
    r'$-4.0$ nC',
    [r'$+4.0$ nC', r'$-4.0\ \mu$C', r'$-40$ nC'],
    'C',
    r'$Q=-ne=-(2.5\times10^{10})(1.60\times10^{-19})=%s$ C $=-4.0$ nC。得到電子所以帶負電；$\mu$C 及 $-40$ nC 是單位換算錯誤（1 nC $=10^{-9}$ C）。' % ('-' + sci(2.5e10 * E, 2)),
    r'$Q=-ne=-(2.5\times10^{10})(1.60\times10^{-19})=%s$ C $=-4.0$ nC. It gains electrons so it is negative; $\mu$C and $-40$ nC are unit-conversion errors (1 nC $=10^{-9}$ C).' % ('-' + sci(2.5e10 * E, 2))))
assert sf(2.5e10 * E * 1e9, 2) == '4.0'

qa, qc = 12.0, -2.0
qb1 = qa / 2
qc_f = (qb1 + qc) / 2
Q.append(mc(2,
    r'三個相同的金屬球 A、B 和 C 放在絕緣座上。A 帶 $+12$ nC，B 不帶電，C 帶 $-2.0$ nC。先令 A 與 B 接觸後分開，再令 B 與 C 接觸後分開。C 最後帶多少電荷？',
    r'Three identical metal spheres A, B and C stand on insulating stands. A carries $+12$ nC, B is uncharged and C carries $-2.0$ nC. A touches B and they are separated; then B touches C and they are separated. What is the final charge on C?',
    r'$+%s$ nC' % sf(qc_f, 2),
    [r'$+%s$ nC' % sf((qa + qc) / 2, 2), r'$+%s$ nC' % sf(qb1, 2), r'$+%s$ nC' % sf((qa + qc) / 3, 2)],
    'B',
    r'A 與 B 接觸：各得 $\dfrac{12}{2}=6.0$ nC。B 與 C 接觸：各得 $\dfrac{6.0+(-2.0)}{2}=%s$ nC。$+5.0$ nC 是把 A 直接與 C 平分，$+3.3$ nC 是把總電荷三等分。' % sf(qc_f, 2),
    r'A and B: each gets $\dfrac{12}{2}=6.0$ nC. B and C: each gets $\dfrac{6.0+(-2.0)}{2}=%s$ nC. $+5.0$ nC shares A directly with C; $+3.3$ nC divides the total into three.' % sf(qc_f, 2)))

Q.append(mc(2,
    r'一枝帶負電的棒移近一個放在絕緣座上、不帶電的金屬球，但沒有接觸它，金屬球也沒有接地。以下哪些陳述是正確的？' + r'\\(1) 金屬球近棒的一面帶正電。\\(2) 金屬球的總電荷仍然是零。\\(3) 棒上的部分電荷轉移到金屬球。',
    r'A negatively charged rod is brought near an uncharged metal sphere on an insulating stand, without touching it. The sphere is not earthed. Which of the following statements is/are correct?\\(1) The side of the sphere near the rod becomes positive.\\(2) The total charge on the sphere is still zero.\\(3) Some charge on the rod is transferred to the sphere.',
    st('12'), [st('1'), st('3'), st('123')],
    'A',
    r'棒把球內的自由電子推到遠端，近端帶正電，(1) 正確。電子只是在球內重新分佈，沒有電荷進出，總電荷仍是零，(2) 正確。棒沒有接觸球，電荷不會轉移，(3) 錯誤。',
    r'The rod pushes free electrons to the far side, leaving the near side positive: (1) correct. Electrons only redistribute within the sphere, so the total is still zero: (2) correct. The rod does not touch the sphere, so no charge transfers: (3) wrong.'))

Q.append(mc(2,
    r'一個以絕緣線懸掛的不帶電金屬塗層小球被一枝帶負電的棒吸引，觸碰棒後隨即被推開。被推開時小球帶甚麼電荷？原因是甚麼？',
    r'An uncharged metal-coated ball hung by an insulating thread is attracted by a negatively charged rod. It touches the rod and is then pushed away. What is the charge on the ball when it is pushed away, and why?',
    ('負電；接觸時部分電子由棒轉移到小球', 'Negative; some electrons move from the rod to the ball on contact.'),
    [('正電；接觸時部分電子由小球轉移到棒', 'Positive; some electrons move from the ball to the rod on contact.'),
     ('正電；小球近棒一面的感應電荷留在小球上', 'Positive; the induced charge on the near side stays on the ball.'),
     ('不帶電；小球只是因為碰撞而彈開', 'Uncharged; the ball simply bounces off the rod.')],
    'C',
    r'接觸時，部分電子由棒流到小球，小球帶與棒同號的負電，同性相斥而被推開。',
    r'On contact some electrons flow from the rod to the ball, which becomes negative like the rod. Like charges repel, so the ball is pushed away.'))

Q.append(mc(2,
    r'在一個乾燥的日子，一名學生在地氈上行走後，用手觸摸金屬門柄時感到「觸電」。以下哪些陳述是正確的？\\(1) 學生的身體因為與地氈摩擦而帶電。\\(2) 觸摸門柄時，電荷在學生與門柄之間流動。\\(3) 在潮濕的日子，這情況較少發生。',
    r'On a dry day, a student walks across a carpet and then feels a small "shock" when touching a metal door handle. Which of the following statements is/are correct?\\(1) The student’s body becomes charged by friction with the carpet.\\(2) Charge flows between the student and the handle when it is touched.\\(3) This happens less often on humid days.',
    st('123'), [st('12'), st('13'), st('2')],
    'D',
    r'鞋與地氈摩擦令身體帶電，(1) 正確。手接近或接觸導電的門柄時，電荷突然流動（放電），(2) 正確。潮濕時物體表面的水分令電荷容易流走，不易積聚，(3) 正確。',
    r'Friction between shoes and carpet charges the body: (1) correct. When the hand reaches the conducting handle, charge suddenly flows (discharge): (2) correct. On humid days moisture lets charge leak away so it does not build up: (3) correct.'))

Q.append(mc(2,
    r'一枝帶負電的聚乙烯棒的某處被手指接觸了一下，之後發現棒上仍然帶有大量電荷。下列哪一項是最好的解釋？',
    r'A negatively charged polythene rod is touched briefly by a finger at one point. Afterwards the rod still carries most of its charge. Which of the following is the best explanation?',
    ('聚乙烯是絕緣體，只有手指接觸點附近的電荷能流走', 'Polythene is an insulator, so only the charge near the point touched can flow away.'),
    [('人體是絕緣體，電荷不能經人體流走', 'The human body is an insulator, so charge cannot flow through it.'),
     ('負電荷不能流到大地', 'Negative charge cannot flow to earth.'),
     ('手指令棒感應出更多負電荷', 'The finger induces more negative charge on the rod.')],
    'A',
    r'絕緣體內的電荷不能自由移動，所以只有接觸點附近的電荷經人體流到大地，其餘部分的電荷留在原處。人體其實是導體；電子可以流到大地。',
    r'Charges cannot move freely through an insulator, so only the charge near the point touched flows through the body to earth; the rest stays. The body is in fact a conductor, and electrons can flow to earth.'))

Q.append(mc(2,
    r'三個以絕緣線懸掛的輕小球 P、Q 和 R。已知 R 帶正電。實驗發現：P 吸引 Q；Q 排斥 R。下列哪一項有關 P 的結論是正確的？',
    r'Three light balls P, Q and R are hung by insulating threads. R is known to be positively charged. It is found that P attracts Q, and Q repels R. Which conclusion about P is correct?',
    ('P 帶負電或不帶電', 'P is negatively charged or uncharged.'),
    [('P 必定帶負電', 'P must be negatively charged.'),
     ('P 必定帶正電', 'P must be positively charged.'),
     ('P 必定不帶電', 'P must be uncharged.')],
    'D',
    r'Q 排斥 R，排斥只會在同性電荷之間發生，所以 Q 必定帶正電。P 吸引 Q：P 可以帶負電，也可以不帶電（帶電體會吸引不帶電的物體），所以不能確定 P 帶負電。',
    r'Q repels R and repulsion only occurs between like charges, so Q must be positive. P attracts Q: P may be negative or uncharged (a charged object attracts an uncharged one), so P is not necessarily negative.'))


Q.append(mc(2,
    r'下列哪一項可以用一個不帶電的金箔驗電器做到，而不需要其他已知帶電的物體？',
    r'Which of the following can be done with an uncharged gold-leaf electroscope alone, without any other object of known charge?',
    ('檢驗一枝棒是否帶電', 'Test whether a rod is charged.'),
    [('檢驗一枝棒帶正電還是負電', 'Test whether a rod is positively or negatively charged.'),
     ('量度棒上電荷的數值（以 C 為單位）', 'Measure the charge on a rod in coulombs.'),
     ('檢驗一枝棒是導體還是絕緣體，而不需令驗電器帶電', 'Test whether a rod is a conductor or an insulator without charging the electroscope.')],
    'C',
    r'帶電棒移近不帶電的驗電器時，不論正負，金箔都會張開，所以只能顯示棒是否帶電。要分辨正負，驗電器須先帶已知電荷。驗電器沒有刻度，不能量度電荷的數值；分辨導體與絕緣體要先令驗電器帶電，再用物體觸碰金屬帽。',
    r'A charged rod of either sign makes the leaf of an uncharged electroscope open, so it only shows whether the rod is charged. To tell the sign the electroscope must first carry a known charge. It has no scale to measure charge in coulombs, and to test conductors it must first be charged so that the object can be touched to the cap.'))

ne_rm = 4.8e-9 / E
Q.append(mc(2,
    r'一個放在絕緣座上的金屬球帶 $+4.8$ nC。用一條導線把它接地後，金屬球不帶電。接地期間，電子怎樣流動？流動的電子有多少粒？（$e=1.60\times10^{-19}$ C）',
    r'A metal sphere on an insulating stand carries $+4.8$ nC. It is connected to earth by a wire and becomes uncharged. How do electrons flow during the earthing, and how many flow? ($e=1.60\times10^{-19}$ C)',
    ('由大地流到金屬球；$%s$ 粒' % sci(ne_rm, 2), 'From earth to the sphere; $%s$' % sci(ne_rm, 2)),
    [('由金屬球流到大地；$%s$ 粒' % sci(ne_rm, 2), 'From the sphere to earth; $%s$' % sci(ne_rm, 2)),
     ('由大地流到金屬球；$%s$ 粒' % sci(ne_rm / 2, 2), 'From earth to the sphere; $%s$' % sci(ne_rm / 2, 2)),
     ('由金屬球流到大地；$%s$ 粒' % sci(ne_rm * 2, 2), 'From the sphere to earth; $%s$' % sci(ne_rm * 2, 2))],
    'A',
    r'金屬球帶正電即缺少電子，接地時電子由大地流入球中和正電荷。$n=\dfrac{Q}{e}=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$。以為正電荷流走是常見錯誤。' % sci(ne_rm, 2),
    r'A positive sphere lacks electrons, so on earthing electrons flow in from earth to neutralise it. $n=\dfrac{Q}{e}=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$. Thinking that positive charges flow away is a common mistake.' % sci(ne_rm, 2)))

Q.append(mc(2,
    r'用一枝帶正電的棒以感應方法令一個金箔驗電器帶電。步驟如下：\\步驟 1：把棒移近金屬帽（不接觸）。\\步驟 2：棒不動，用手指接觸金屬帽。\\步驟 3：移開手指。\\步驟 4：移走棒。\\在步驟 2 和步驟 4 之後，金箔分別是張開還是閉合？',
    r'A gold-leaf electroscope is charged by induction using a positively charged rod:\\Step 1: Bring the rod near the cap (no contact).\\Step 2: With the rod in place, touch the cap with a finger.\\Step 3: Remove the finger.\\Step 4: Remove the rod.\\Is the leaf open or closed after step 2 and after step 4?',
    ('步驟 2 後：閉合；步驟 4 後：張開', 'After step 2: closed; after step 4: open'),
    [('步驟 2 後：張開；步驟 4 後：閉合', 'After step 2: open; after step 4: closed'),
     ('步驟 2 後：張開；步驟 4 後：張開', 'After step 2: open; after step 4: open'),
     ('步驟 2 後：閉合；步驟 4 後：閉合', 'After step 2: closed; after step 4: closed')],
    'B',
    r'步驟 2：電子由大地被吸上驗電器，中和金箔的正電荷，金箔閉合（多出的負電荷集中在金屬帽）。步驟 4：移走棒後，多出的電子散佈到金箔和金屬板，驗電器帶負電，金箔張開。',
    r'Step 2: electrons are attracted up from earth and neutralise the leaf, so it closes (the extra negative charge is held on the cap). Step 4: with the rod gone, the extra electrons spread to the leaf and plate; the electroscope is negative and the leaf opens.'))

Q.append(mc(2,
    r'一枝帶電的棒移近一股從水龍頭流出的細水流，水流被吸向棒。若改用一枝帶相反電荷的棒，結果會怎樣？',
    r'A charged rod is held near a thin stream of water from a tap, and the stream bends towards the rod. What happens if a rod with the opposite charge is used instead?',
    ('水流仍然被吸向棒', 'The stream still bends towards the rod.'),
    [('水流被推離棒', 'The stream bends away from the rod.'),
     ('水流不受影響', 'The stream is unaffected.'),
     ('水流先被吸向棒，然後被推離', 'The stream first bends towards the rod and then away.')],
    'C',
    r'水流本身不帶電，棒令水流近棒的一面感應出相反電荷，異性相吸；這些電荷比遠端的同號電荷更近棒，吸力大於斥力。不論棒帶正電或負電，水流都被吸引。',
    r'The water is uncharged. The rod induces opposite charge on the near side of the stream, which is closer than the like charge on the far side, so attraction exceeds repulsion. The stream is attracted whatever the sign of the rod.'))

Q.append(mc(2,
    r'把一枝帶電的棒移近一片不帶電的細小紙屑，紙屑被吸起。紙是絕緣體，內裏沒有自由電子。以下哪些陳述是正確的？\\(1) 紙屑內的分子被極化，近棒的一面出現與棒相反的電荷。\\(2) 紙屑的總電荷仍然是零。\\(3) 紙屑一定會帶與棒相同的電荷。',
    r'A charged rod is brought near a small uncharged piece of paper, which is lifted up. Paper is an insulator with no free electrons. Which of the following statements is/are correct?\\(1) The molecules in the paper are polarised, so the side near the rod shows charge opposite to the rod.\\(2) The total charge on the paper is still zero.\\(3) The paper must carry the same charge as the rod.',
    st('12'), [st('1'), st('2'), st('13')],
    'D',
    r'絕緣體內的電子不能離開原子，但每個分子的電荷會稍為移位（極化），近棒的表面出現相反電荷，(1) 正確。電荷沒有進出紙屑，總電荷為零，(2) 正確。紙屑沒有接觸棒便被吸起，(3) 錯誤。',
    r'Electrons in an insulator cannot leave their atoms, but the charges in each molecule shift slightly (polarisation), so the near surface shows opposite charge: (1) correct. No charge enters or leaves, so the total is zero: (2) correct. The paper is lifted without touching the rod: (3) wrong.'))

Q.append(mc(2,
    r'一個放在絕緣座上的細小金屬球 X 帶 $+Q$。一個不帶電、半徑大很多的金屬球 Y（有絕緣柄）接觸 X 後分開。以下哪些陳述是正確的？\\(1) Y 帶正電。\\(2) X 和 Y 的總電荷仍然是 $+Q$。\\(3) X 和 Y 各帶 $+\dfrac{Q}{2}$。',
    r'A small metal sphere X on an insulating stand carries $+Q$. An uncharged metal sphere Y of much larger radius (with an insulating handle) touches X and is then separated. Which of the following statements is/are correct?\\(1) Y becomes positively charged.\\(2) The total charge on X and Y is still $+Q$.\\(3) X and Y each carry $+\dfrac{Q}{2}$.',
    st('12'), [st('1'), st('23'), st('123')],
    'C',
    r'接觸時電子由 Y 流向 X，Y 帶正電，(1) 正確。電荷守恆，總電荷仍為 $+Q$，(2) 正確。只有大小相同的球才會平分電荷；Y 較大，所分得的電荷較多，(3) 錯誤。',
    r'On contact electrons flow from Y to X, so Y becomes positive: (1) correct. Charge is conserved, so the total is still $+Q$: (2) correct. Charge is shared equally only by identical spheres; the larger Y takes more: (3) wrong.'))

n_e = 3.0e11
dm = n_e * ME
Q.append(mc(2,
    r'一枝聚乙烯棒用羊毛布摩擦後得到 $3.0\times10^{11}$ 粒電子。聚乙烯棒的質量增加了多少？（電子質量 $=9.11\times10^{-31}$ kg）',
    r'A polythene rod gains $3.0\times10^{11}$ electrons when rubbed with a woollen cloth. By how much does the mass of the rod increase? (mass of electron $=9.11\times10^{-31}$ kg)',
    r'$%s$ kg' % sci(dm, 2),
    [r'$%s$ kg' % sci(n_e * 1.60e-19, 2), r'$%s$ kg' % sci(dm / 2, 2), r'$%s$ kg' % sci(9.11e-31 / 3.0e11, 2)],
    'B',
    r'$\Delta m=nm_e=(3.0\times10^{11})(9.11\times10^{-31})=%s$ kg。$4.8\times10^{-8}$ kg 是誤用了電子電荷；$1.4\times10^{-19}$ kg 是錯把結果減半；$3.0\times10^{-42}$ kg 是把兩數相除。' % sci(dm, 2),
    r'$\Delta m=nm_e=(3.0\times10^{11})(9.11\times10^{-31})=%s$ kg. $4.8\times10^{-8}$ kg wrongly uses the electron charge; $1.4\times10^{-19}$ kg wrongly halves the result; $3.0\times10^{-42}$ kg divides the two numbers.' % sci(dm, 2)))

Q.append(mc(2,
    r'一個不帶電的金屬球放在絕緣座上。下列哪一項方法可以令它帶正電？',
    r'An uncharged metal sphere stands on an insulating stand. Which of the following methods makes it positively charged?',
    ('把帶負電的棒移近球，用手指接觸球，先移開手指，再移走棒', 'Bring a negative rod near the sphere, touch the sphere with a finger, remove the finger, then remove the rod.'),
    [('用帶負電的棒接觸球，然後移走棒', 'Touch the sphere with a negative rod, then remove the rod.'),
     ('把帶正電的棒移近球，用手指接觸球，先移開手指，再移走棒', 'Bring a positive rod near the sphere, touch the sphere with a finger, remove the finger, then remove the rod.'),
     ('把帶負電的棒移近球，用手指接觸球，先移走棒，再移開手指', 'Bring a negative rod near the sphere, touch the sphere with a finger, remove the rod, then remove the finger.')],
    'D',
    r'感應起電得到與棒相反的電荷：帶負電的棒把電子推到大地，先斷開接地再移走棒，球帶正電。接觸起電得到與棒同號的電荷（負）；正電棒感應得負電；若先移走棒，電子流回，球不帶電。',
    r'Induction gives the opposite charge to the rod: the negative rod pushes electrons to earth; breaking the earth first, then removing the rod, leaves the sphere positive. Contact gives the same sign as the rod (negative); a positive rod by induction gives negative; removing the rod first lets electrons flow back, leaving it neutral.'))

Q.append(mc(2,
    r'一個帶負電的金箔驗電器，金箔張開。一塊不帶電、用手握着的金屬板慢慢移近金屬帽，但沒有接觸它。金箔會怎樣？為甚麼？',
    r'A gold-leaf electroscope is negatively charged and its leaf is open. An uncharged metal plate held in the hand is moved slowly towards the cap without touching it. What happens to the leaf, and why?',
    ('稍為閉合；金屬板感應出正電荷，把驗電器的部分電子吸向金屬帽', 'It closes slightly; positive charge is induced on the plate, which attracts some electrons up to the cap.'),
    [('張開得更大；金屬板感應出負電荷', 'It opens more; negative charge is induced on the plate.'),
     ('完全閉合；驗電器的電荷經金屬板流到大地', 'It closes completely; the charge flows to earth through the plate.'),
     ('保持不變；金屬板不帶電', 'It stays the same; the plate is uncharged.')],
    'A',
    r'驗電器的負電荷把金屬板（經人體接地）近帽一面的電子推到大地，金屬板帶正電，吸引驗電器的部分電子移向金屬帽，金箔上的電荷減少，稍為閉合。沒有接觸，所以電荷不會流走。這說明金箔閉合不一定表示物體帶相反電荷。',
    r'The electroscope’s negative charge pushes electrons in the hand-held (earthed) plate away to earth, so the plate becomes positive and draws some of the electroscope’s electrons up to the cap. The leaf has less charge and closes slightly. There is no contact, so no charge flows away. A closing leaf therefore does not prove that an object is oppositely charged.'))

Q.append(mc(2,
    r'下列哪一項是比較接觸起電與感應起電的正確陳述？',
    r'Which of the following correctly compares charging by contact with charging by induction?',
    ('接觸起電令物體帶與帶電體同號的電荷；感應起電令物體帶相反的電荷', 'Contact gives the object the same sign as the charged body; induction gives the opposite sign.'),
    [('兩種方法都令物體帶與帶電體同號的電荷', 'Both methods give the object the same sign as the charged body.'),
     ('兩種方法都會令帶電體的電荷減少', 'Both methods reduce the charge on the charged body.'),
     ('感應起電需要帶電體與物體接觸', 'Induction requires the charged body to touch the object.')],
    'B',
    r'接觸時電荷由帶電體分給物體，物體帶同號電荷，帶電體的電荷減少。感應起電中帶電體沒有接觸物體，電荷由大地供應或流到大地，物體帶相反電荷，帶電體的電荷不變，可以重複使用。',
    r'On contact charge is shared, so the object gets the same sign and the charged body loses some charge. In induction the charged body never touches the object; charge comes from or goes to earth, so the object gets the opposite sign and the charged body keeps its charge and can be reused.'))

Q.append(mc(2,
    r'一枝帶電的棒先後移近兩個以絕緣線懸掛的輕小球 X 和 Y。棒吸引 X，排斥 Y。然後把 X 和 Y 互相移近。以下哪些推論必定正確？\\(1) Y 帶電。\\(2) X 帶電。\\(3) X 和 Y 互相吸引。',
    r'A charged rod is brought in turn near two light balls X and Y hung by insulating threads. The rod attracts X and repels Y. X and Y are then brought near each other. Which of the following deductions must be correct?\\(1) Y is charged.\\(2) X is charged.\\(3) X and Y attract each other.',
    st('13'), [st('1'), st('12'), st('123')],
    'B',
    r'排斥表示 Y 帶與棒同號的電荷，(1) 正確。X 被吸引：可能帶相反電荷，也可能不帶電，(2) 不一定正確。無論 X 帶相反電荷或不帶電，帶電的 Y 都會吸引 X，(3) 正確。',
    r'Repulsion shows Y carries the same sign as the rod: (1) correct. X is attracted, so it may be oppositely charged or uncharged: (2) not necessarily. Either way, charged Y attracts X: (3) correct.'))

def f_two_sph(L, rod_s='-', touching=True, finger_on=None, rod_lab=True):
    t = LAB[L]
    gap = 1.2 if touching else 1.6
    b = PIC + sphere(0, 0, 0.6, name='X') + sphere(gap, 0, 0.6, name='Y')
    b += rod(-4.4, 0, 3.0, 0, rod_s, 4, label=(t['rod_p'] if rod_s == '+' else t['rod_n']) if rod_lab else None, lab_pos='below')
    if finger_on == 'Y':
        b += finger(gap + 0.6, 0, 0, t['finger'], 'above')
    return b + END

Q.append(mc(2,
    r'兩個相同、不帶電的金屬球 X 和 Y 放在絕緣座上並互相接觸。一枝帶負電的棒移近 X，如圖所示。棒保持不動，把 X 和 Y 分開，然後移走棒。之後把 Y 接觸一個不帶電的金箔驗電器的金屬帽。以下哪些陳述是正確的？\\(1) X 帶正電。\\(2) 金箔張開。\\(3) 驗電器帶正電。',
    r'Two identical uncharged metal spheres X and Y on insulating stands are in contact. A negatively charged rod is brought near X, as shown. With the rod in place, X and Y are separated, and then the rod is removed. Y is then touched on the cap of an uncharged gold-leaf electroscope. Which of the following statements is/are correct?\\(1) X is positively charged.\\(2) The leaf diverges.\\(3) The electroscope becomes positively charged.',
    st('12'), [st('1'), st('13'), st('23')],
    'D',
    r'棒把電子推到遠端的 Y，分開後 X 帶正電、Y 帶負電，(1) 正確。Y 接觸驗電器，部分電子流到驗電器，驗電器帶負電，金箔張開，(2) 正確，(3) 錯誤。',
    r'The rod pushes electrons to the far sphere Y, so after separation X is positive and Y negative: (1) correct. Y shares its electrons with the electroscope, which becomes negative and its leaf opens: (2) correct, (3) wrong.',
    **figs(f_two_sph)))

qa, qb = -8.0e-9, 2.0e-9
qf = (qa + qb) / 2
nt = (qf - qa) / E
Q.append(mc(2,
    r'兩個相同的金屬球 A 和 B 放在絕緣座上，A 帶 $-8.0$ nC，B 帶 $+2.0$ nC。兩球接觸後分開。接觸期間，電子向哪個方向轉移？轉移了多少粒電子？（$e=1.60\times10^{-19}$ C）',
    r'Two identical metal spheres A and B on insulating stands carry $-8.0$ nC and $+2.0$ nC respectively. They are brought into contact and then separated. In which direction do electrons move during contact, and how many are transferred? ($e=1.60\times10^{-19}$ C)',
    ('由 A 到 B；$%s$ 粒' % sci(nt, 2), 'From A to B; $%s$' % sci(nt, 2)),
    [('由 B 到 A；$%s$ 粒' % sci(nt, 2), 'From B to A; $%s$' % sci(nt, 2)),
     ('由 A 到 B；$%s$ 粒' % sci(-qf / E, 2), 'From A to B; $%s$' % sci(-qf / E, 2)),
     ('由 A 到 B；$%s$ 粒' % sci(-qa / E, 2), 'From A to B; $%s$' % sci(-qa / E, 2))],
    'A',
    r'接觸後每球帶 $\dfrac{-8.0+2.0}{2}=-3.0$ nC。A 由 $-8.0$ nC 變為 $-3.0$ nC，失去 5.0 nC 的電子，這些電子流到 B。$n=\dfrac{5.0\times10^{-9}}{1.60\times10^{-19}}=%s$。$1.9\times10^{10}$ 是用最後電荷 3.0 nC 計算的錯誤。' % sci(nt, 2),
    r'After contact each carries $\dfrac{-8.0+2.0}{2}=-3.0$ nC. A changes from $-8.0$ nC to $-3.0$ nC, losing 5.0 nC of electrons to B. $n=\dfrac{5.0\times10^{-9}}{1.60\times10^{-19}}=%s$. $1.9\times10^{10}$ wrongly uses the final charge 3.0 nC.' % sci(nt, 2)))

Q.append(mc(2,
    r'一名學生站在絕緣凳上，用手按着范德格拉夫起電機的金屬圓頂。開動起電機後，學生的頭髮豎起並互相分開。以下哪些陳述是正確的？\\(1) 學生的頭髮帶與圓頂同號的電荷。\\(2) 若學生改為赤腳站在地上，頭髮便不會豎起。\\(3) 凳必須是絕緣體，以免電荷經學生流到大地。',
    r'A student stands on an insulating stool with a hand on the metal dome of a Van de Graaff generator. When the generator is switched on, the student’s hairs stand up and spread apart. Which of the following statements is/are correct?\\(1) The hairs carry the same kind of charge as the dome.\\(2) If the student stood barefoot on the floor instead, the hairs would not stand up.\\(3) The stool must be an insulator so that charge does not flow through the student to earth.',
    st('123'), [st('12'), st('13'), st('23')],
    'B',
    r'學生與圓頂接觸，以接觸方式帶同號電荷，每條頭髮帶同號電荷互相排斥，(1) 正確。若學生接地，電荷經身體流到大地，頭髮不會帶電，(2) 正確，所以 (3) 也正確。',
    r'Touching the dome, the student is charged by contact with the same sign, so the hairs repel each other: (1) correct. If earthed, the charge flows through the body to earth and the hairs stay uncharged: (2) correct, which is why (3) is also correct.'))


# =====================================================================
# MC 難（10）
# =====================================================================
Q.append(mc(3,
    r'一個金箔驗電器帶正電，金箔張開。一枝棒 R 移近金屬帽（沒有接觸），金箔稍為閉合。下列哪一項有關 R 的結論是正確的？',
    r'A gold-leaf electroscope is positively charged and its leaf is open. A rod R is brought near the cap (without touching) and the leaf closes slightly. Which conclusion about R is correct?',
    ('R 可能帶負電，也可能不帶電', 'R may be negatively charged or uncharged.'),
    [('R 必定帶負電', 'R must be negatively charged.'),
     ('R 必定帶正電', 'R must be positively charged.'),
     ('R 必定不帶電', 'R must be uncharged.')],
    'C',
    r'帶負電的棒會令金箔閉合；但不帶電的物體（尤其是用手握着的導體）也會被驗電器感應出負電荷，吸引電子到金屬帽，同樣令金箔稍為閉合。只有「張開得更大」才能確定棒帶同號電荷。',
    r'A negative rod closes the leaf, but an uncharged object (especially a hand-held conductor) also has negative charge induced on it by the electroscope, which draws electrons to the cap and closes the leaf slightly. Only increased divergence proves that the rod carries the same sign.'))

Q.append(mc(3,
    r'一個金箔驗電器帶負電，金箔張開。一枝帶大量正電荷的棒移近金屬帽，金箔先閉合，然後再次張開（棒沒有接觸金屬帽）。當金箔再次張開時，金屬帽及金箔各帶甚麼電荷？',
    r'A gold-leaf electroscope is negatively charged and its leaf is open. A rod carrying a large positive charge is brought towards the cap; the leaf first closes and then opens again (the rod does not touch the cap). When the leaf opens again, what are the charges on the cap and on the leaf?',
    ('金屬帽帶負電，金箔帶正電', 'cap negative, leaf positive'),
    [('金屬帽帶正電，金箔帶負電', 'cap positive, leaf negative'),
     ('金屬帽和金箔都帶負電', 'cap and leaf both negative'),
     ('金屬帽和金箔都帶正電', 'cap and leaf both positive')],
    'A',
    r'正電荷把驗電器的電子吸向金屬帽。金箔閉合時，金箔的電子剛好全被吸走；棒再移近，更多電子由金箔移到金屬帽，金箔帶正電再次張開。金屬帽集中了電子，帶負電。驗電器的總電荷仍是負的，沒有改變。',
    r'The positive rod draws electrons up to the cap. The leaf closes when it has lost all its excess electrons; as the rod comes closer, even more electrons move up, so the leaf becomes positive and opens again. The cap, holding these electrons, is negative. The total charge of the electroscope is still the same negative value.'))

Q.append(mc(3,
    r'一個放在絕緣座上的金屬球原來帶 $+2.0$ nC。一名學生用一枝帶負電的棒進行感應起電：把棒移近球，用手指接觸球，移開手指，然後移走棒。下列哪一項最能描述金屬球最後的電荷？',
    r'A metal sphere on an insulating stand initially carries $+2.0$ nC. A student carries out charging by induction with a negatively charged rod: the rod is brought near, the sphere is touched by a finger, the finger is removed, and then the rod is removed. Which of the following best describes the final charge on the sphere?',
    ('正電荷；理想情況下數值只由棒的電荷及位置決定，與原來的 $+2.0$ nC 無關', 'Positive; ideally its value is set only by the charge and position of the rod, independent of the original $+2.0$ nC'),
    [('負電荷，因為電子由棒流到球', 'Negative, because electrons flow from the rod to the sphere'),
     ('必定剛好是 $+2.0$ nC，因為接地不改變總電荷', 'Exactly $+2.0$ nC, because earthing does not change the total charge'),
     ('零，因為球曾經接地', 'Zero, because the sphere has been earthed')],
    'C',
    r'手指接觸時，球與大地相連，球上的電荷只由附近的帶負電棒決定：電子被推到大地，直至球只剩下與棒的感應相應的正電荷，原來的 $+2.0$ nC 已不影響結果（理想情況：棒的位置不變，沒有漏電）。先移開手指，再移走棒，球帶正電。棒沒有接觸球；接地期間總電荷會改變。',
    r'While earthed, the sphere’s charge is set only by the nearby negative rod: electrons are pushed to earth until the sphere carries the positive charge that matches the induction, so the original $+2.0$ nC no longer matters (ideal case: the rod stays in the same position and no charge leaks away). Removing the finger first and then the rod leaves the sphere positive. The rod never touches the sphere, and the total charge does change during earthing.'))

Q.append(mc(3,
    r'兩個相同、不帶電的金屬球 X 和 Y 放在絕緣座上並互相接觸。一枝帶正電的棒移近 X。棒保持不動，用手指接觸 Y 一下，然後移開手指。接着移走棒，最後才把 X 和 Y 分開。X 和 Y 最後各帶甚麼電荷？',
    r'Two identical uncharged metal spheres X and Y on insulating stands are in contact. A positively charged rod is brought near X. With the rod in place, Y is touched briefly by a finger and the finger is removed. The rod is then removed, and only after that are X and Y separated. What are the final charges on X and Y?',
    ('X：負電；Y：負電（兩者電荷相等）', 'X: negative; Y: negative (equal charges)'),
    [('X：負電；Y：不帶電', 'X: negative; Y: uncharged'),
     ('X：負電；Y：正電', 'X: negative; Y: positive'),
     ('X：不帶電；Y：負電', 'X: uncharged; Y: negative')],
    'D',
    r'手指接觸時，電子由大地被吸上 X 和 Y 組成的導體。移開手指後，這導體多了電子而帶負電。棒移走後兩球仍互相接觸，多出的電子平均分佈在兩個相同的球上，所以分開後兩球都帶等量負電。若在棒仍在時分開，才會出現 X 帶負電而 Y 不帶電。',
    r'While touched, electrons are drawn up from earth into the conductor formed by X and Y. After the finger is removed it has extra electrons. The rod is removed while the spheres still touch, so the extra electrons spread equally over the two identical spheres; after separation both carry equal negative charge. X negative with Y neutral would only happen if they were separated with the rod still present.',
    **figs(lambda L: f_two_sph(L, '+', True, 'Y'))))

qy0, qy1 = -4.0e-9, 1.0e-9
qx0 = 2 * qy1 - qy0
nn = (qy1 - qy0) / E
Q.append(mc(3,
    r'兩個相同的金屬球 X 和 Y 放在絕緣座上。Y 原來帶 $-4.0$ nC。兩球接觸後分開，Y 帶 $+1.0$ nC。接觸期間，電子向哪個方向轉移？轉移了多少粒電子？（$e=1.60\times10^{-19}$ C）',
    r'Two identical metal spheres X and Y stand on insulating stands. Y initially carries $-4.0$ nC. After they touch and separate, Y carries $+1.0$ nC. In which direction do electrons move during contact, and how many are transferred? ($e=1.60\times10^{-19}$ C)',
    ('由 Y 到 X；$%s$ 粒' % sci(nn, 2), 'From Y to X; $%s$' % sci(nn, 2)),
    [('由 X 到 Y；$%s$ 粒' % sci(nn, 2), 'From X to Y; $%s$' % sci(nn, 2)),
     ('由 Y 到 X；$%s$ 粒' % sci(3.0e-9 / E, 2), 'From Y to X; $%s$' % sci(3.0e-9 / E, 2)),
     ('由 Y 到 X；$%s$ 粒' % sci(qx0 / E, 2), 'From Y to X; $%s$' % sci(qx0 / E, 2))],
    'A',
    r'Y 由 $-4.0$ nC 變為 $+1.0$ nC，電荷增加 5.0 nC，即失去 5.0 nC 的電子給 X。$n=\dfrac{5.0\times10^{-9}}{1.60\times10^{-19}}=%s$。（X 原來帶 $2(1.0)-(-4.0)=+6.0$ nC。）$1.9\times10^{10}$ 是用 $4.0-1.0$ 計算的錯誤。' % sci(nn, 2),
    r'Y changes from $-4.0$ nC to $+1.0$ nC, an increase of 5.0 nC, so it loses 5.0 nC of electrons to X. $n=\dfrac{5.0\times10^{-9}}{1.60\times10^{-19}}=%s$. (X originally carried $2(1.0)-(-4.0)=+6.0$ nC.) $1.9\times10^{10}$ wrongly uses $4.0-1.0$.' % sci(nn, 2)))

Q.append(mc(3,
    r'一個金箔驗電器先以接觸方法帶負電。然後進行以下步驟：把一枝帶正電的棒移近金屬帽；用手指接觸金屬帽；移開手指；移走棒。以下哪些陳述是正確的？\\(1) 手指接觸金屬帽時，金箔閉合。\\(2) 驗電器最後帶負電。\\(3) 驗電器最後的電荷必定與原來的相同。',
    r'A gold-leaf electroscope is first negatively charged by contact. Then: a positively charged rod is brought near the cap; the cap is touched by a finger; the finger is removed; the rod is removed. Which of the following statements is/are correct?\\(1) The leaf collapses while the finger touches the cap.\\(2) The electroscope ends up negatively charged.\\(3) The final charge on the electroscope must equal the original charge.',
    st('12'), [st('1'), st('2'), st('123')],
    'B',
    r'手指接觸時驗電器接地，金箔的電荷流走，金箔閉合（電荷集中在金屬帽），(1) 正確。正電棒吸引電子留在驗電器上，最後帶負電，(2) 正確。最後的電荷由感應決定（理想情況下只由棒的電荷及位置決定），不一定與原來的相同，(3) 錯誤。',
    r'While touched the electroscope is earthed, so the leaf loses its charge and closes (the charge is held on the cap): (1) correct. The positive rod holds electrons on it, so it ends up negative: (2) correct. The final charge is set by the induction (ideally only by the charge and position of the rod), so it need not equal the original charge: (3) wrong.'))

def f_pingpong(L):
    t = LAB[L]
    b = PIC + r'\draw[thick,fill=gray!20] (0,0) rectangle (0.18,2.6); \draw[thick,fill=gray!20] (3.2,0) rectangle (3.38,2.6);'
    b += r'\node[above] at (0.09,2.6) {P ($+$)}; \node[above] at (3.29,2.6) {N ($-$)};'
    b += support(1.2, 2.4, 3.4) + r'\draw (1.69,3.4) -- (1.69,1.55); \draw[thick,fill=white] (1.69,1.3) circle (0.25);'
    b += r'\draw[<->] (1.05,0.8) -- (2.35,0.8);'
    b += r'\draw (0.09,0) -- (0.09,-0.9) -- (0.35,-0.9) (3.29,0) -- (3.29,-0.9) -- (3.03,-0.9);'
    b += r'\draw (0.35,-1.2) rectangle (3.03,-0.6); \node[font=\footnotesize] at (1.69,-0.9) {%s};' % t['eht']
    return b + END

Q.append(mc(3,
    r'一個輕的金屬塗層乒乓球以絕緣線懸掛在兩塊豎直金屬板 P 和 N 之間。P 和 N 連接到 E.H.T. 電源，P 帶正電，N 帶負電。小球不斷在兩板之間來回擺動，每次碰到一塊板便被推向另一塊板，如圖所示。以下哪些陳述是正確的？\\(1) 小球由 P 擺向 N 時帶正電。\\(2) 每次來回，小球都把電子由 N 帶到 P。\\(3) 若改用沒有金屬塗層的絕緣小球，小球會同樣不斷來回擺動。',
    r'A light metal-coated ping-pong ball hangs by an insulating thread between two vertical metal plates P and N connected to an E.H.T. supply; P is positive and N is negative. The ball keeps swinging between the plates, being pushed towards one plate each time it touches the other, as shown. Which of the following statements is/are correct?\\(1) The ball is positively charged when moving from P to N.\\(2) In each round trip the ball carries electrons from N to P.\\(3) If an uncoated insulating ball were used instead, it would swing back and forth in the same way.',
    st('12'), [st('1'), st('13'), st('23')],
    'C',
    r'小球碰到 P 時失去電子，帶正電，被 P 推開而擺向 N，(1) 正確。碰到 N 時，N 的電子流到小球，小球帶負電被推回 P，再把電子交給 P，所以電子由 N 帶到 P，(2) 正確。絕緣小球接觸時電荷不能在表面自由移動，不能這樣不斷交換電荷，(3) 錯誤。',
    r'Touching P, the ball loses electrons, becomes positive and is pushed towards N: (1) correct. At N, electrons flow onto the ball, which becomes negative and is pushed back to P, where it gives up the electrons, so electrons are carried from N to P: (2) correct. On an insulating ball charge cannot move freely over the surface, so it cannot keep exchanging charge like this: (3) wrong.',
    **figs(f_pingpong)))

Q.append(mc(3,
    r'三個相同的金屬球 X、Y 和 Z 放在絕緣座上。X 帶 $+Q$，Y 和 Z 不帶電。先令 X 與 Y 接觸後分開，再令 X 與 Z 接觸後分開，最後令 Y 與 Z 接觸後分開。Y 最後帶多少電荷？',
    r'Three identical metal spheres X, Y and Z stand on insulating stands. X carries $+Q$; Y and Z are uncharged. X touches Y and they are separated; then X touches Z and they are separated; finally Y touches Z and they are separated. What is the final charge on Y?',
    r'$+\dfrac{3Q}{8}$', [r'$+\dfrac{Q}{4}$', r'$+\dfrac{Q}{3}$', r'$+\dfrac{3Q}{4}$'],
    'B',
    r'X、Y：各 $\dfrac{Q}{2}$。X、Z：各 $\dfrac{Q}{4}$。Y、Z：各 $\dfrac{1}{2}\left(\dfrac{Q}{2}+\dfrac{Q}{4}\right)=\dfrac{3Q}{8}$。$\dfrac{3Q}{4}$ 是漏了平分；$\dfrac{Q}{3}$ 是錯把總電荷三等分。',
    r'X, Y: $\dfrac{Q}{2}$ each. X, Z: $\dfrac{Q}{4}$ each. Y, Z: $\dfrac{1}{2}\left(\dfrac{Q}{2}+\dfrac{Q}{4}\right)=\dfrac{3Q}{8}$ each. $\dfrac{3Q}{4}$ forgets to halve; $\dfrac{Q}{3}$ wrongly divides the total into three.'))
from fractions import Fraction as _F
assert (_F(1, 2) + _F(1, 4)) / 2 == _F(3, 8)

Q.append(mc(3,
    r'參考圖中的表（越左的物料越容易失去電子）。用紙摩擦一枝尼龍棒，然後把尼龍棒和紙先後移近一個帶正電的金箔驗電器的金屬帽（沒有接觸）。以下哪些陳述是正確的？\\(1) 尼龍棒帶正電。\\(2) 尼龍棒移近時，金箔張開得更大。\\(3) 紙移近時，金箔張開得更大。',
    r'Refer to the table (the further left, the more easily a material loses electrons). A nylon rod is rubbed with paper. The rod and then the paper are brought near the cap of a positively charged gold-leaf electroscope (without touching). Which of the following statements is/are correct?\\(1) The nylon rod is positively charged.\\(2) When the nylon rod is brought near, the leaf diverges more.\\(3) When the paper is brought near, the leaf diverges more.',
    st('12'), [st('1'), st('13'), st('123')],
    'D',
    r'尼龍排在紙的左方，較易失去電子，所以尼龍帶正電、紙帶負電，(1) 正確。正電棒移近正電驗電器，金箔張開更大，(2) 正確。帶負電的紙會令金箔閉合，(3) 錯誤。',
    r'Nylon is left of paper, so it loses electrons more easily: nylon becomes positive and paper negative: (1) correct. A positive rod near a positive electroscope makes the leaf diverge more: (2) correct. The negative paper makes the leaf close: (3) wrong.',
    **figs(f_tribo)))

dm2 = 1.82e-19
n2 = dm2 / ME
q2 = n2 * E
Q.append(mc(3,
    r'一枝聚乙烯棒用羊毛布摩擦後，質量增加了 $1.82\times10^{-19}$ kg。聚乙烯棒帶多少電荷？（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'After being rubbed with a woollen cloth, the mass of a polythene rod increases by $1.82\times10^{-19}$ kg. What is the charge on the rod? ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    r'$-%s$ nC' % sf(q2 * 1e9, 2),
    [r'$+%s$ nC' % sf(q2 * 1e9, 2), r'$-%s$ nC' % sf(q2 * 1e8, 2), r'$-%s$ $\mu$C' % sf(q2 * 1e9, 2)],
    'A',
    r'電子數目 $n=\dfrac{1.82\times10^{-19}}{9.11\times10^{-31}}=%s$；$Q=-ne=-(%s)(1.60\times10^{-19})=%s$ C $=-%s$ nC。質量增加即得到電子，所以帶負電。' % (sci(n2, 3), sci(n2, 3), '-' + sci(q2, 2), sf(q2 * 1e9, 2)),
    r'Number of electrons $n=\dfrac{1.82\times10^{-19}}{9.11\times10^{-31}}=%s$; $Q=-ne=-(%s)(1.60\times10^{-19})=%s$ C $=-%s$ nC. The mass increases, so it gained electrons and is negative.' % (sci(n2, 3), sci(n2, 3), '-' + sci(q2, 2), sf(q2 * 1e9, 2))))


# =====================================================================
# SQ（30）：易 9、中 15、難 6
# =====================================================================
def f_rub(L):
    t = LAB[L]
    b = PIC + rod(0, 0, 4.2, 0, None) + r'\node[above,font=\footnotesize] at (1.0,0.15) {%s};' % t['poly']
    b += r'\draw[fill=gray!35,rounded corners=2pt] (2.3,-0.45) .. controls (2.6,-0.3) and (2.9,-0.55) .. (3.3,-0.4) -- (3.35,0.4) .. controls (2.95,0.55) and (2.6,0.3) .. (2.25,0.45) -- cycle;'
    b += r'\node[below,font=\footnotesize] at (2.8,-0.5) {%s};' % t['wool']
    b += r'\draw[<->] (2.0,-1.15) -- (3.6,-1.15);'
    return b + END

Q.append(sq(1,
    r'一枝不帶電的聚乙烯棒用一塊不帶電的羊毛布摩擦，如圖所示。摩擦後，聚乙烯棒帶負電。',
    r'An uncharged polythene rod is rubbed with an uncharged woollen cloth, as shown. After rubbing, the rod is negatively charged.',
    [P(2, 2, r'用電子的轉移解釋聚乙烯棒為何帶負電。', r'Explain, in terms of the transfer of electrons, why the rod becomes negatively charged.',
       r'摩擦時，電子由羊毛布轉移到聚乙烯棒 \quad 1\\聚乙烯棒的電子多於質子，所以帶負電 \quad 1',
       r'During rubbing, electrons are transferred from the cloth to the rod \quad 1\\The rod has more electrons than protons, so it is negative \quad 1', '1+1'),
     P(1, 1, r'羊毛布帶甚麼電荷？', r'What is the charge on the woollen cloth?',
       r'正電荷（與棒的電荷大小相等） \quad 1', r'Positive (equal in size to the charge on the rod) \quad 1', '1'),
     P(1, 2, r'為甚麼聚乙烯棒的電荷可以留在被摩擦的位置，而不會散開？', r'Why does the charge on the rod stay where it was rubbed instead of spreading out?',
       r'聚乙烯是絕緣體，電荷不能在它上面自由移動 \quad 1', r'Polythene is an insulator, so charges cannot move freely through it \quad 1', '1')],
    **figs(f_rub)))

Q.append(sq(1,
    r'圖中顯示一個金箔驗電器。',
    r'The figure shows a gold-leaf electroscope.',
    [P(1, 2, r'為甚麼金屬帽與金屬外殼之間要用絕緣塞分隔？', r'Why is the insulating plug needed between the metal cap and the metal case?',
       r'防止驗電器（金屬帽、金屬棒和金箔）上的電荷經外殼流走 \quad 1', r'To stop the charge on the cap, rod and leaf from leaking away through the case \quad 1', '1'),
     P(2, 3, r'一枝帶正電的棒接觸金屬帽後移走。解釋為何金箔張開。', r'A positively charged rod touches the cap and is removed. Explain why the leaf diverges.',
       r'電子由驗電器流到棒，驗電器帶正電 \quad 1\\金箔和金屬板帶同號（正）電荷，互相排斥，所以金箔張開 \quad 1',
       r'Electrons flow from the electroscope to the rod, so the electroscope becomes positive \quad 1\\The leaf and the plate carry like (positive) charges and repel, so the leaf diverges \quad 1', '1+1'),
     P(1, 2, r'在 (b) 之後，用手指接觸金屬帽。金箔會怎樣？', r'After (b), the cap is touched by a finger. What happens to the leaf?',
       r'金箔閉合（電子由大地經人體流入驗電器，驗電器不帶電） \quad 1', r'The leaf collapses (electrons flow from earth through the body and the electroscope becomes neutral) \quad 1', '1')],
    **figs(f_es_label)))

Q.append(sq(1,
    r'在乾燥的日子，一名學生把一個氣球在頭髮上摩擦，氣球帶負電。然後他把氣球按在一幅不帶電的牆上，放手後氣球「黏」在牆上。',
    r'On a dry day, a student rubs a balloon on his hair and the balloon becomes negatively charged. He then presses the balloon against an uncharged wall; after he lets go, the balloon "sticks" to the wall.',
    [P(2, 3, r'解釋為何氣球會黏在牆上。', r'Explain why the balloon sticks to the wall.',
       r'氣球的負電荷令牆表面感應出正電荷（推開牆表面的電子／令分子極化） \quad 1\\異性電荷互相吸引，所以氣球黏在牆上 \quad 1',
       r'The negative balloon induces positive charge on the wall surface (repels electrons / polarises the molecules) \quad 1\\Unlike charges attract, so the balloon sticks \quad 1', '1+1'),
     P(1, 2, r'學生的頭髮帶甚麼電荷？', r'What is the charge on the student’s hair?',
       r'正電荷（頭髮失去電子給氣球） \quad 1', r'Positive (the hair loses electrons to the balloon) \quad 1', '1'),
     P(1, 2, r'在潮濕的日子做同一實驗，氣球很快便掉下來。提出一個原因。', r'On a humid day the balloon soon falls off. Suggest a reason.',
       r'空氣中的水分令氣球表面的電荷較易流走（漏電） \quad 1', r'Moisture in the air lets the charge on the balloon leak away more easily \quad 1', '1')]))

def f_tanker(L):
    t = LAB[L]
    b = PIC + r'\draw[thick,rounded corners=10pt] (0,0.5) rectangle (4.6,1.9);'
    b += r'\draw[thick] (4.6,0.5) rectangle (5.8,1.6); \draw[thick,fill=white] (1.0,0.5) circle (0.32) (3.6,0.5) circle (0.32) (5.2,0.5) circle (0.32);'
    b += r'\draw[thick] (-1.2,1.2) .. controls (-0.6,1.8) and (-0.2,1.2) .. (0,1.2);'
    b += r'\draw (2.3,0.5) -- (2.3,-0.3);' + earth(2.3, -0.3)
    b += r'\node[right,font=\footnotesize] at (2.4,-0.2) {%s};' % ('接地導線' if L == 'zh' else 'earthing cable')
    b += r'\node at (2.3,1.2) {%s};' % ('油缸' if L == 'zh' else 'fuel tank')
    return b + END

Q.append(sq(1,
    r'油缸車經喉管把燃油注入地下油缸時，司機會先用一條接地導線連接油缸車的油缸，如圖所示。',
    r'Before a fuel tanker pumps fuel through a hose into an underground tank, the driver connects the tanker’s fuel tank to earth with an earthing cable, as shown.',
    [P(1, 2, r'燃油流動時，油缸為何可能帶電？', r'Why may the fuel tank become charged as the fuel flows?',
       r'燃油與喉管／油缸內壁摩擦，電子轉移令它們帶電 \quad 1', r'Friction between the fuel and the hose / tank walls transfers electrons, charging them \quad 1', '1'),
     P(1, 2, r'若油缸積聚大量電荷，有甚麼危險？', r'What is the danger if a large charge builds up on the tank?',
       r'可能產生火花，點燃燃油蒸氣而引起火警或爆炸 \quad 1', r'A spark may occur and ignite the fuel vapour, causing a fire or explosion \quad 1', '1'),
     P(2, 2, r'解釋接地導線如何減低這種危險。', r'Explain how the earthing cable reduces this danger.',
       r'導線和大地都是導體，電荷一產生便經導線流到大地（或由大地流入中和） \quad 1\\油缸不能積聚大量電荷，不會產生火花 \quad 1',
       r'The cable and the earth conduct, so charge flows to (or from) earth as soon as it is produced \quad 1\\No large charge builds up, so no spark occurs \quad 1', '1+1')],
    **figs(f_tanker)))

Q.append(sq(1,
    r'一名學生想用一個金箔驗電器測試一枝棒是否帶電。驗電器原來不帶電。',
    r'A student wants to use a gold-leaf electroscope to test whether a rod is charged. The electroscope is initially uncharged.',
    [P(2, 3, r'描述他應怎樣做，以及怎樣從觀察判斷棒是否帶電。', r'Describe what he should do and how he can tell from the observation whether the rod is charged.',
       r'把棒移近（或接觸）金屬帽 \quad 1\\若金箔張開，棒帶電；若金箔不動，棒不帶電 \quad 1',
       r'Bring the rod near (or touch) the cap \quad 1\\If the leaf diverges the rod is charged; if not, it is uncharged \quad 1', '1+1'),
     P(1, 2, r'這個方法能否顯示棒帶正電還是負電？解釋你的答案。', r'Can this method show whether the rod is positive or negative? Explain.',
       r'不能；不論棒帶正電或負電，金箔都會張開 \quad 1', r'No; the leaf diverges whichever sign of charge the rod carries \quad 1', '1'),
     P(2, 3, r'若驗電器先帶已知的正電荷，學生應怎樣判斷一枝帶電棒所帶的電荷？', r'If the electroscope is first given a known positive charge, how can the student find the sign of a charged rod?',
       r'把棒移近金屬帽（不接觸）；若金箔張開更大，棒帶正電 \quad 1\\若金箔閉合（或先閉合後張開），棒帶負電 \quad 1',
       r'Bring the rod near the cap (no contact); if the leaf diverges more, the rod is positive \quad 1\\If the leaf closes (or closes then reopens), the rod is negative \quad 1', '1+1')]))

def f_spheres3(L, vals, names=('A', 'B', 'C'), gap=2.0):
    b = PIC
    for i, (nm, v) in enumerate(zip(names, vals)):
        b += sphere(i * gap, 0, 0.5, name=nm)
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (i * gap, -1.95, v)
    return b + END

qa, qb, qc = 9.0, -3.0, 0.0
qab = (qa + qb) / 2
qbc = (qab + qc) / 2
ntr = qbc * 1e-9 / E
Q.append(sq(1,
    r'三個相同的金屬球 A、B 和 C 放在絕緣座上，原來所帶的電荷如圖所示。先令 A 與 B 接觸後分開，再令 B 與 C 接觸後分開。（$e=1.60\times10^{-19}$ C）',
    r'Three identical metal spheres A, B and C stand on insulating stands. Their initial charges are shown. A touches B and they are separated; then B touches C and they are separated. ($e=1.60\times10^{-19}$ C)',
    [P(1, 2, r'求 A 與 B 分開後 A 所帶的電荷。', r'Find the charge on A after A and B are separated.',
       r'$\dfrac{9.0+(-3.0)}{2}=+%s$ nC \quad 1A' % sf(qab, 2), r'$\dfrac{9.0+(-3.0)}{2}=+%s$ nC \quad 1A' % sf(qab, 2), '1A'),
     P(1, 2, r'求 C 最後所帶的電荷。', r'Find the final charge on C.',
       r'$\dfrac{3.0+0}{2}=+%s$ nC \quad 1A' % sf(qbc, 2), r'$\dfrac{3.0+0}{2}=+%s$ nC \quad 1A' % sf(qbc, 2), '1A'),
     P(2, 3, r'B 與 C 接觸時，電子向哪個方向轉移？轉移了多少粒電子？', r'When B touches C, in which direction do electrons move and how many are transferred?',
       r'電子由 C 轉移到 B \quad 1\\$n=\dfrac{1.5\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(ntr, 2),
       r'Electrons move from C to B \quad 1\\$n=\dfrac{1.5\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(ntr, 2), '1+1A')],
    **figs(lambda L: f_spheres3(L, ['$+9.0$ nC', '$-3.0$ nC', '0']))))

def f_water(L):
    t = LAB[L]
    b = PIC + r'\draw[thick] (-0.9,3.2) -- (0.25,3.2) -- (0.25,2.75) -- (-0.25,2.75) -- (-0.25,2.95) -- (-0.9,2.95);'
    b += r'\node[above,font=\footnotesize] at (-0.3,3.2) {%s};' % t['tap']
    b += r'\draw[line width=1.6pt,gray] (0,2.75) .. controls (0,1.6) and (0.25,1.1) .. (0.75,0.0);'
    b += r'\node[left,font=\footnotesize] at (0,1.6) {%s};' % t['water']
    b += rod(0.85, 1.0, 2.8, 0, '-', 4, label=t['rod_n'], lab_pos='above')
    return b + END

Q.append(sq(1,
    r'一枝帶負電的棒移近一股由水龍頭流出的細水流，水流向棒彎曲，如圖所示。水流原來不帶電。',
    r'A negatively charged rod is held near a thin stream of water from a tap. The stream bends towards the rod, as shown. The water is initially uncharged.',
    [P(2, 3, r'解釋為何不帶電的水流會被棒吸引。', r'Explain why the uncharged stream is attracted by the rod.',
       r'棒令水流近棒的一面感應出正電荷，遠的一面出現負電荷 \quad 1\\正電荷較近棒，吸力大於斥力，所以水流被吸向棒 \quad 1',
       r'The rod induces positive charge on the near side of the stream and negative charge on the far side \quad 1\\The positive charge is nearer, so the attraction exceeds the repulsion and the stream bends towards the rod \quad 1', '1+1'),
     P(1, 2, r'若改用帶正電的棒，水流會怎樣？', r'What happens if a positively charged rod is used instead?',
       r'水流仍然向棒彎曲 \quad 1', r'The stream still bends towards the rod \quad 1', '1')],
    **figs(f_water)))

Q.append(sq(1,
    r'在電子工場內，技術員要戴上以導線接地的防靜電手帶，工作枱上也鋪了接地的導電膠墊。',
    r'In an electronics workshop, technicians wear anti-static wrist straps connected to earth by a wire, and the benches are covered with earthed conducting mats.',
    [P(1, 2, r'技術員的身體為何可能帶電？', r'Why may a technician’s body become charged?',
       r'走動時鞋與地面摩擦／衣服互相摩擦，電子轉移 \quad 1', r'Friction between shoes and floor / between clothes transfers electrons \quad 1', '1'),
     P(2, 3, r'解釋接地手帶如何保護電子元件。', r'Explain how the earthed strap protects electronic components.',
       r'身體上的電荷經手帶和導線流到大地，不會積聚 \quad 1\\觸摸元件時不會突然放電而損壞元件 \quad 1',
       r'Charge on the body flows through the strap and wire to earth, so none builds up \quad 1\\So there is no sudden discharge through a component that could damage it \quad 1', '1+1'),
     P(1, 2, r'為甚麼膠墊要用導電物料，而不用普通的絕緣膠？', r'Why are the mats made of conducting material instead of ordinary insulating plastic?',
       r'絕緣膠會因摩擦而積聚電荷，導電膠墊接地後電荷可以流走 \quad 1', r'Insulating plastic can build up charge by friction; an earthed conducting mat lets charge flow away \quad 1', '1')]))

Q.append(sq(1,
    r'一枝帶正電的棒接觸一個放在絕緣座上、不帶電的金屬球，然後移走。',
    r'A positively charged rod touches an uncharged metal sphere on an insulating stand and is then removed.',
    [P(1, 1, r'金屬球最後帶甚麼電荷？', r'What is the final charge on the sphere?', r'正電荷 \quad 1', r'Positive \quad 1', '1'),
     P(2, 3, r'用電子的流動解釋 (a) 的答案。', r'Explain your answer to (a) in terms of the movement of electrons.',
       r'接觸時，金屬球的部分自由電子被吸到棒上 \quad 1\\金屬球失去電子，所以帶正電 \quad 1',
       r'On contact, some free electrons in the sphere move onto the rod \quad 1\\The sphere loses electrons and so is positive \quad 1', '1+1'),
     P(1, 2, r'棒上的電荷有甚麼改變？', r'How does the charge on the rod change?',
       r'棒的正電荷減少 \quad 1', r'The positive charge on the rod decreases \quad 1', '1')]))

# ---------- SQ 中（15） ----------
Q.append(sq(2,
    r'一名學生要用一枝帶負電的棒，以感應方法令一個不帶電的金箔驗電器帶正電。圖中顯示第一步：把棒移近金屬帽，但沒有接觸。',
    r'A student wants to give an uncharged gold-leaf electroscope a positive charge by induction, using a negatively charged rod. The figure shows the first step: the rod is brought near the cap without touching it.',
    [P(2, 3, r'在第一步中，金箔張開。解釋原因。', r'In the first step the leaf diverges. Explain why.',
       r'棒的負電荷把驗電器的自由電子推到金箔和金屬板 \quad 1\\金箔和金屬板都帶負電，互相排斥 \quad 1',
       r'The negative rod repels free electrons down to the leaf and plate \quad 1\\Both carry negative charge and repel each other \quad 1', '1+1'),
     P(3, 4, r'寫出其後的步驟，並說明每一步中金箔的情況。', r'Write down the remaining steps and state what happens to the leaf in each.',
       r'棒保持不動，用手指接觸金屬帽：電子經人體流到大地，金箔閉合 \quad 1\\先移開手指（棒仍在原處）：金箔仍然閉合 \quad 1\\移走棒：正電荷散佈到金箔和金屬板，金箔張開 \quad 1',
       r'Keeping the rod still, touch the cap with a finger: electrons flow through the body to earth and the leaf collapses \quad 1\\Remove the finger first (rod still in place): the leaf stays closed \quad 1\\Remove the rod: the positive charge spreads to the leaf and plate and the leaf diverges \quad 1', '1+1+1'),
     P(1, 2, r'若學生在移開手指之前先移走棒，驗電器最後會怎樣？', r'If the student removed the rod before removing the finger, what would happen to the electroscope?',
       r'電子由大地流回，驗電器不帶電（金箔閉合） \quad 1', r'Electrons flow back from earth; the electroscope is uncharged (leaf closed) \quad 1', '1')],
    **figs(lambda L: f_es_rod(L, '-', 30, ('+', 3), ('-', 3)))))

def f_table_es(L):
    if L == 'zh':
        rows = [('棒', ['P', 'Q', 'R']), ('金箔的變化', ['張開更大', '稍為閉合', '先閉合後張開'])]
        return table(rows, cw=2.5, hw=2.3)
    rows = [('rod', ['P', 'Q', 'R']), ('leaf', ['diverges more', 'closes slightly', 'closes, then reopens'])]
    return table(rows, cw=3.2, hw=1.2)

Q.append(sq(2,
    r'一個金箔驗電器帶正電。三枝棒 P、Q 和 R 分別慢慢移近金屬帽（沒有接觸），觀察結果如表所示。',
    r'A gold-leaf electroscope is positively charged. Three rods P, Q and R are each brought slowly towards the cap (without touching). The observations are shown in the table.',
    [P(2, 2, r'P 帶甚麼電荷？解釋金箔為何張開更大。', r'What is the charge on P? Explain why the leaf diverges more.',
       r'P 帶正電 \quad 1\\P 把電子吸向金屬帽，金箔和金屬板帶更多正電荷，排斥更強 \quad 1',
       r'P is positive \quad 1\\P attracts electrons up to the cap, so the leaf and plate carry more positive charge and repel more \quad 1', '1+1'),
     P(2, 3, r'一名學生說：「Q 必定帶負電。」你是否同意？解釋你的答案。', r'A student says, "Q must be negatively charged." Do you agree? Explain your answer.',
       r'不同意 \quad 1\\不帶電的物體（如手握的導體）也會令金箔稍為閉合，所以 Q 可能帶負電，也可能不帶電 \quad 1',
       r'No \quad 1\\An uncharged object (e.g. a hand-held conductor) also makes the leaf close slightly, so Q may be negative or uncharged \quad 1', '1+1'),
     P(2, 3, r'R 帶甚麼電荷？解釋金箔為何先閉合後張開。', r'What is the charge on R? Explain why the leaf closes and then reopens.',
       r'R 帶（大量）負電荷 \quad 1\\R 把電子推到金箔，先中和金箔的正電荷（閉合），再令金箔帶負電而張開 \quad 1',
       r'R carries a (large) negative charge \quad 1\\It pushes electrons down to the leaf, first neutralising its positive charge (closes), then making it negative so it reopens \quad 1', '1+1')],
    **figs(f_table_es)))

Q.append(sq(2,
    r'兩個不帶電的金屬球 X 和 Y 放在絕緣座上並互相接觸。一枝帶負電的棒移近 X，如圖所示。',
    r'Two uncharged metal spheres X and Y stand on insulating stands and are in contact. A negatively charged rod is brought near X, as shown.',
    [P(1, 2, r'描述 X 和 Y 上電荷的分佈。', r'Describe the charge distribution on X and Y.',
       r'X 近棒的一面帶正電，Y 遠離棒的一面帶負電 \quad 1', r'The side of X near the rod is positive; the far side of Y is negative \quad 1', '1'),
     P(2, 3, r'棒保持不動，把 X 和 Y 分開，然後移走棒。X 和 Y 各帶甚麼電荷？兩者的電荷量有何關係？', r'With the rod in place, X and Y are separated and the rod is then removed. What charge does each carry, and how are the magnitudes related?',
       r'X 帶正電，Y 帶負電 \quad 1\\兩者電荷量相等（總電荷仍為零） \quad 1', r'X is positive and Y is negative \quad 1\\The magnitudes are equal (the total is still zero) \quad 1', '1+1'),
     P(1, 2, r'若在移走棒後才把 X 和 Y 分開，結果會怎樣？', r'What would happen if X and Y were separated only after the rod was removed?',
       r'電子重新平均分佈，兩球都不帶電 \quad 1', r'The electrons redistribute and both spheres are uncharged \quad 1', '1')],
    **figs(lambda L: f_two_sph(L, '-', True))))

def f_es_touch(L):
    t = LAB[L]
    b = PIC + electroscope(0, 0, 32, None, ('-', 3), L=L) + sg(-0.55, 3.5, '-') + sg(-0.2, 3.5, '-')
    b += rod(0.25, 3.46, 2.6, 0, None, label=('物件' if L == 'zh' else 'object'), lab_pos='above')
    b += r'\draw[fill=white,rounded corners=4pt] (2.75,3.1) rectangle (3.45,3.85); \node[right,font=\footnotesize] at (3.45,3.46) {%s};' % ('手' if L == 'zh' else 'hand')
    return b + END

Q.append(sq(2,
    r'一名學生用一個帶負電的金箔驗電器檢驗不同物件是導體還是絕緣體。他用手握着物件的一端，以另一端接觸金屬帽，如圖所示。',
    r'A student uses a negatively charged gold-leaf electroscope to test whether objects are conductors or insulators. Holding one end of each object in his hand, he touches the cap with the other end, as shown.',
    [P(2, 3, r'若物件是銅棒，金箔會怎樣？解釋你的答案。', r'If the object is a copper rod, what happens to the leaf? Explain.',
       r'金箔閉合 \quad 1\\電子經銅棒和人體流到大地，驗電器不帶電 \quad 1',
       r'The leaf collapses \quad 1\\Electrons flow through the copper and the body to earth, so the electroscope becomes neutral \quad 1', '1+1'),
     P(2, 3, r'若物件是乾的膠尺，金箔會怎樣？解釋你的答案。', r'If the object is a dry plastic ruler, what happens to the leaf? Explain.',
       r'金箔保持張開（或幾乎不變） \quad 1\\膠是絕緣體，電荷不能經膠尺流走 \quad 1',
       r'The leaf stays open (almost unchanged) \quad 1\\Plastic is an insulator, so charge cannot flow away through it \quad 1', '1+1'),
     P(1, 2, r'若物件是一枝濕的木棒，金箔慢慢閉合。這說明甚麼？', r'With a damp wooden stick, the leaf closes slowly. What does this show?',
       r'濕木是不良導體，電荷可以流走但流得很慢 \quad 1', r'Damp wood is a poor conductor: charge flows away, but slowly \quad 1', '1')],
    **figs(f_es_touch)))

Q.append(sq(2,
    r'一枝不帶電的金屬棒 XY 放在兩個絕緣座上。一枝帶正電的棒放在 X 端附近，然後用手指接觸 Y 端，如圖所示。',
    r'An uncharged metal rod XY rests on two insulating stands. A positively charged rod is held near end X and a finger then touches end Y, as shown.',
    [P(1, 2, r'手指接觸 Y 端之前，金屬棒 X 端和 Y 端各帶甚麼電荷？', r'Before the finger touches Y, what charges are on end X and end Y?',
       r'X 端帶負電，Y 端帶正電 \quad 1', r'End X is negative and end Y is positive \quad 1', '1'),
     P(2, 3, r'手指接觸 Y 端時，電子向哪個方向流動？解釋原因。', r'When the finger touches Y, in which direction do electrons flow? Explain.',
       r'電子由大地經人體流入金屬棒 \quad 1\\帶正電的棒吸引電子（中和 Y 端的正電荷） \quad 1',
       r'Electrons flow from earth through the body into the rod \quad 1\\They are attracted by the positively charged rod (neutralising the positive charge at Y) \quad 1', '1+1'),
     P(2, 3, r'先移開手指，再移走帶電棒。描述金屬棒最後的電荷及其分佈。', r'The finger is removed and then the charged rod is taken away. Describe the final charge on the metal rod and its distribution.',
       r'金屬棒帶負電 \quad 1\\電荷（電子）互相排斥，散佈在整枝棒的表面 \quad 1',
       r'The metal rod is negatively charged \quad 1\\The electrons repel each other and spread over the whole rod \quad 1', '1+1')],
    **figs(f_xy)))

def f_es_plain(L, angle=0, cap=None, leaf=None):
    return PIC + electroscope(0, 0, angle, cap, leaf, L=L) + END

Q.append(sq(2,
    r'一個金箔驗電器帶負電，金箔張開，如圖所示。一名學生在金屬帽附近點燃一根火柴，金箔慢慢閉合。（火焰附近的空氣含有大量帶正電及帶負電的離子。）',
    r'A gold-leaf electroscope is negatively charged and its leaf is open, as shown. A student lights a match near the cap, and the leaf slowly collapses. (The air near a flame contains many positive and negative ions.)',
    [P(2, 3, r'解釋金箔為何閉合。', r'Explain why the leaf collapses.',
       r'帶正電的離子被驗電器吸引，到達金屬帽後中和驗電器的負電荷 \quad 1\\驗電器的電荷減少，金箔和金屬板的斥力減少，金箔閉合 \quad 1',
       r'Positive ions are attracted to the electroscope and neutralise its negative charge at the cap \quad 1\\With less charge, the repulsion between leaf and plate decreases and the leaf collapses \quad 1', '1+1'),
     P(1, 2, r'若驗電器原來帶正電，金箔會否同樣閉合？', r'Would the leaf also collapse if the electroscope were positively charged?',
       r'會；這次是帶負電的離子被吸引並中和正電荷 \quad 1', r'Yes; this time the negative ions are attracted and neutralise the positive charge \quad 1', '1'),
     P(1, 2, r'為甚麼在乾燥的空氣中，驗電器可以保持帶電很長時間？', r'Why can an electroscope stay charged for a long time in dry air?',
       r'乾燥空氣是良好的絕緣體，電荷很難流走 \quad 1', r'Dry air is a good insulator, so charge hardly leaks away \quad 1', '1')],
    **figs(lambda L: f_es_plain(L, 32, ('-', 3), ('-', 3)))))

nrub = 4.8e-9 / E
dm3 = nrub * ME
Q.append(sq(2,
    r'一枝不帶電的醋酸纖維棒用一塊不帶電的布摩擦後，棒帶 $+4.8$ nC。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'An uncharged acetate rod is rubbed with an uncharged cloth and acquires $+4.8$ nC. ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    [P(2, 2, r'有多少粒電子轉移？電子向哪個方向轉移？', r'How many electrons are transferred, and in which direction?',
       r'$n=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\電子由棒轉移到布 \quad 1' % sci(nrub, 2),
       r'$n=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\Electrons move from the rod to the cloth \quad 1' % sci(nrub, 2), '1A+1'),
     P(2, 2, r'求布的質量的改變。', r'Find the change in mass of the cloth.',
       r'$\Delta m=(%s)(9.11\times10^{-31})$ \quad 1M\\$=%s$ kg（增加） \quad 1A' % (sci(nrub, 2), sci(dm3, 2)),
       r'$\Delta m=(%s)(9.11\times10^{-31})$ \quad 1M\\$=%s$ kg (increase) \quad 1A' % (sci(nrub, 2), sci(dm3, 2)), '1M+1A'),
     P(1, 2, r'布帶多少電荷？說明所用的原理。', r'What is the charge on the cloth? State the principle used.',
       r'$-4.8$ nC；電荷守恆 \quad 1', r'$-4.8$ nC; conservation of charge \quad 1', '1')]))

def f_switch(L, rod_s='+'):
    t = LAB[L]
    b = PIC + sphere(0, 0, 0.7, name=None)
    b += rod(-4.5, 0, 3.0, 0, rod_s, 4, label=t['rod_p'] if rod_s == '+' else t['rod_n'], lab_pos='below')
    b += r'\draw (0.7,0) -- (1.6,0); \fill (1.6,0) circle (1.5pt) (2.3,0) circle (1.5pt); \draw (1.6,0) -- (2.25,0.35); \draw (2.3,0) -- (2.8,0) -- (2.8,-0.5);'
    b += r'\node[above,font=\footnotesize] at (1.95,0.3) {%s};' % t['switch']
    b += earth(2.8, -0.5)
    return b + END

Q.append(sq(2,
    r'一個不帶電的金屬球放在絕緣座上，經開關 S 接地，S 原來斷開。一枝帶負電的棒放在金屬球附近，如圖所示。',
    r'An uncharged metal sphere on an insulating stand is connected to earth through switch S, which is initially open. A negatively charged rod is held near the sphere, as shown.',
    [P(2, 3, r'閉合 S。描述並解釋電子的流動。', r'S is closed. Describe and explain the flow of electrons.',
       r'電子由金屬球經導線流到大地 \quad 1\\棒的負電荷推斥球內的自由電子 \quad 1',
       r'Electrons flow from the sphere through the wire to earth \quad 1\\They are repelled by the negative charge on the rod \quad 1', '1+1'),
     P(2, 3, r'斷開 S，然後移走棒。金屬球最後帶甚麼電荷？若次序相反（先移走棒，再斷開 S），結果又會怎樣？', r'S is opened and then the rod is removed. What is the final charge on the sphere? What if the order were reversed (rod removed first, then S opened)?',
       r'帶正電 \quad 1\\次序相反：電子由大地流回，金屬球不帶電 \quad 1',
       r'Positive \quad 1\\Reversed order: electrons flow back from earth and the sphere is uncharged \quad 1', '1+1'),
     P(1, 2, r'在整個過程中，棒上的電荷有沒有改變？', r'Does the charge on the rod change during the process?',
       r'沒有改變（棒沒有接觸金屬球） \quad 1', r'No (the rod never touches the sphere) \quad 1', '1')],
    **figs(lambda L: f_switch(L, '-'))))

def f_balls(L):
    b = PIC + support(-0.4, 4.4, 2.6)
    c1, x1, y1 = hang(0.6, 2.6, 2.0, 12, r=0.25, name='P', signs='+')
    c2, x2, y2 = hang(3.4, 2.6, 2.0, -12, r=0.25, name='Q')
    return b + c1 + c2 + END

Q.append(sq(2,
    r'兩個輕的金屬塗層小球 P 和 Q 以絕緣線懸掛。P 帶正電，Q 的電荷未知。兩球互相吸引，如圖所示。',
    r'Two light metal-coated balls P and Q are hung by insulating threads. P is positively charged; the charge on Q is unknown. The balls attract each other, as shown.',
    [P(2, 3, r'Q 可能帶甚麼電荷？解釋你的答案。', r'What could the charge on Q be? Explain.',
       r'Q 帶負電或不帶電 \quad 1\\異性相吸；帶電的 P 也會吸引不帶電的物體（感應電荷） \quad 1',
       r'Q is negative or uncharged \quad 1\\Unlike charges attract; charged P also attracts an uncharged object (induced charge) \quad 1', '1+1'),
     P(2, 3, r'兩球接觸後立即互相推開。學生由此說 Q 原來不帶電。解釋這個推論。', r'After touching, the balls immediately push each other apart. A student concludes that Q was originally uncharged. Explain this reasoning.',
       r'接觸後兩球都帶正電（Q 原來不帶電，部分電子由 Q 流到 P），同性相斥 \quad 1\\若 Q 原來帶等量負電，接觸後兩球都不帶電，不會互相推開 \quad 1',
       r'After contact both are positive (electrons move from Q to P), so they repel \quad 1\\If Q had carried an equal negative charge, both would become neutral and would not repel \quad 1', '1+1'),
     P(1, 2, r'這個推論是否必定正確？簡略說明。', r'Is this conclusion necessarily correct? Explain briefly.',
       r'不一定；若 Q 原來帶較少的負電荷，接觸後兩球仍帶正電而互相推開 \quad 1', r'Not necessarily; if Q had a smaller negative charge, both would still end up positive and repel \quad 1', '1')],
    **figs(f_balls)))

Q.append(sq(2,
    r'農夫用一種靜電噴霧器噴灑農藥。噴嘴令每一顆農藥霧滴都帶負電，而農作物經泥土接地。',
    r'A farmer uses an electrostatic sprayer to spray pesticide. The nozzle gives every droplet a negative charge, and the crops are earthed through the soil.',
    [P(1, 2, r'為甚麼霧滴離開噴嘴後會互相散開，形成均勻的霧？', r'Why do the droplets spread apart into a fine, even mist after leaving the nozzle?',
       r'所有霧滴帶同號電荷，互相排斥 \quad 1', r'All droplets carry like charges and repel one another \quad 1', '1'),
     P(2, 3, r'解釋霧滴為何會被農作物吸引，連葉底也能噴到。', r'Explain why the droplets are attracted to the crops, even reaching the undersides of leaves.',
       r'帶負電的霧滴令農作物感應出正電荷（電子經泥土流到大地） \quad 1\\異性相吸，霧滴被吸向葉的各面（包括葉底） \quad 1',
       r'The negative droplets induce positive charge on the crops (electrons flow away through the soil to earth) \quad 1\\Unlike charges attract, so droplets are pulled onto all surfaces, including leaf undersides \quad 1', '1+1'),
     P(1, 2, r'提出使用這種噴霧器的一個好處。', r'Suggest one advantage of using this sprayer.',
       r'減少農藥浪費／減少農藥飄散污染環境 \quad 1', r'Less pesticide is wasted / less drifts away to pollute the environment \quad 1', '1')]))

Q.append(sq(2,
    r'下表按物料失去電子的難易排列（越左越容易失去電子）。一名學生用不同的布摩擦不同的棒。',
    r'The table lists materials in order of how easily they lose electrons (the further left, the more easily). A student rubs different rods with different cloths.',
    [P(2, 2, r'用羊毛布摩擦聚乙烯棒。聚乙烯棒和羊毛布各帶甚麼電荷？', r'A polythene rod is rubbed with a woollen cloth. What charge does each acquire?',
       r'聚乙烯棒帶負電 \quad 1\\羊毛布帶正電 \quad 1', r'The polythene rod is negative \quad 1\\The woollen cloth is positive \quad 1', '1+1'),
     P(1, 2, r'用絲綢摩擦尼龍棒。尼龍棒帶甚麼電荷？', r'A nylon rod is rubbed with silk. What is the charge on the nylon rod?',
       r'正電荷（尼龍較易失去電子） \quad 1', r'Positive (nylon loses electrons more easily) \quad 1', '1'),
     P(2, 3, r'描述如何用一枝已知帶負電的聚乙烯棒及一個金箔驗電器，檢驗 (b) 中尼龍棒所帶的電荷。', r'Describe how to check the charge on the nylon rod in (b) using a polythene rod known to be negative and a gold-leaf electroscope.',
       r'用聚乙烯棒接觸金屬帽，令驗電器帶負電 \quad 1\\把尼龍棒移近金屬帽：若金箔閉合（或先閉合後張開），尼龍棒帶正電 \quad 1',
       r'Touch the cap with the polythene rod to make the electroscope negative \quad 1\\Bring the nylon rod near the cap: if the leaf closes (or closes then reopens), the nylon rod is positive \quad 1', '1+1')],
    **figs(f_tribo)))

Q.append(sq(2,
    r'一名學生在乾燥的日子坐車，下車時用手觸摸金屬車門，感到「觸電」。',
    r'On a dry day, a student gets out of a car and feels a small "shock" when touching the metal door.',
    [P(2, 3, r'解釋學生的身體為何帶電。', r'Explain why the student’s body becomes charged.',
       r'下車時衣服與座位摩擦 \quad 1\\電子在兩者之間轉移，學生帶電（座椅是絕緣體，電荷不會流走） \quad 1',
       r'Clothes rub against the seat as the student gets out \quad 1\\Electrons transfer between them, charging the student (the insulating seat stops the charge leaking away) \quad 1', '1+1'),
     P(1, 2, r'觸摸車門時為何感到「觸電」？', r'Why is a "shock" felt on touching the door?',
       r'電荷突然在手與車門之間流動（放電） \quad 1', r'Charge suddenly flows between the hand and the door (a discharge) \quad 1', '1'),
     P(1, 2, r'提出一個方法減少這種情況。', r'Suggest one way to reduce this.',
       r'下車前先用手握住金屬門框，讓電荷慢慢流走／使用防靜電噴劑等（任何合理答案） \quad 1', r'Hold the metal frame while getting out so charge leaks away gradually / use anti-static spray (any sensible answer) \quad 1', '1')]))

Q.append(sq(2,
    r'一個不帶電的金箔驗電器放在桌上。一名學生先後做以下兩個實驗。\\實驗 I：用一枝帶負電的棒接觸金屬帽，然後移走棒。\\實驗 II：（驗電器已回復不帶電）用同一枝棒以感應方法令驗電器帶電。',
    r'An uncharged gold-leaf electroscope is on a bench. A student carries out two experiments.\\Experiment I: a negatively charged rod touches the cap and is removed.\\Experiment II: (the electroscope is first discharged) the same rod is used to charge the electroscope by induction.',
    [P(2, 2, r'在兩個實驗中，驗電器最後各帶甚麼電荷？', r'What is the final charge on the electroscope in each experiment?',
       r'實驗 I：負電 \quad 1\\實驗 II：正電 \quad 1', r'Experiment I: negative \quad 1\\Experiment II: positive \quad 1', '1+1'),
     P(1, 2, r'哪一個實驗中，棒上的電荷減少？解釋你的答案。', r'In which experiment does the charge on the rod decrease? Explain.',
       r'實驗 I；接觸時部分電子由棒轉移到驗電器 \quad 1', r'Experiment I; some electrons move from the rod to the electroscope on contact \quad 1', '1'),
     P(2, 3, r'描述一個簡單方法證明實驗 II 中驗電器帶正電。', r'Describe a simple way to show that the electroscope in Experiment II is positively charged.',
       r'把一枝已知帶正電的棒移近金屬帽（不接觸） \quad 1\\金箔張開更大，證明驗電器帶正電 \quad 1',
       r'Bring a rod known to be positive near the cap (without touching) \quad 1\\The leaf diverges more, showing the electroscope is positive \quad 1', '1+1')]))

def f_balloon_wall(L):
    b = PIC + ''.join(r'\draw (-0.3,%.2f) -- (0,%.2f);' % (y0 - 0.25, y0) for y0 in [-1.35 + 0.25 * i for i in range(12)]) + r'\draw[thick] (0,-1.6) -- (0,1.6);'
    b += r'\draw[thick,fill=white] (1.05,0) ellipse (1.0 and 1.25); \draw (1.05,-1.25) -- (0.95,-1.45) -- (1.15,-1.45) -- cycle; \draw (1.05,-1.45) .. controls (0.95,-1.8) and (1.25,-1.9) .. (1.1,-2.2);'
    for yy in (-0.8, -0.27, 0.27, 0.8):
        b += sg(0.4 if abs(yy) < 0.5 else 0.5, yy, '-')
    b += r'\node[above] at (1.05,1.25) {%s};' % ('氣球' if L == 'zh' else 'balloon')
    b += r'\node[left] at (-0.3,1.3) {%s};' % ('牆' if L == 'zh' else 'wall')
    return b + END

Q.append(sq(2,
    r'一個帶負電的氣球黏在一幅不帶電的牆上，如圖所示（只顯示氣球近牆一面的電荷）。',
    r'A negatively charged balloon sticks to an uncharged wall, as shown (only the charges on the side of the balloon near the wall are shown).',
    [P(1, 2, r'描述牆表面靠近氣球部分的電荷。', r'Describe the charge on the part of the wall surface near the balloon.',
       r'帶正電（感應電荷） \quad 1', r'Positive (induced charge) \quad 1', '1'),
     P(2, 3, r'牆的總電荷是零，但氣球仍被牆吸引。解釋原因。', r'The total charge on the wall is zero, yet the balloon is attracted. Explain why.',
       r'與正電荷對應的負電荷離氣球較遠 \quad 1\\距離越遠，電力越弱，所以吸力大於斥力，合力是吸力 \quad 1',
       r'The corresponding negative charge is farther from the balloon \quad 1\\The electric force weakens with distance, so the attraction exceeds the repulsion and the net force is attractive \quad 1', '1+1'),
     P(1, 2, r'為甚麼氣球上的負電荷不會流進牆內而中和？', r'Why does the negative charge on the balloon not flow into the wall and get neutralised?',
       r'氣球（及牆）是絕緣體，電荷不能自由移動 \quad 1', r'The balloon (and the wall) are insulators, so charges cannot move freely \quad 1', '1')],
    **figs(f_balloon_wall)))

# ---------- SQ 難（6） ----------
qx = 3.2e-9
nxy = qx / E
qz = qx / 2
Q.append(sq(3,
    r'兩個相同、不帶電的金屬球 X 和 Y 放在絕緣座上並互相接觸。一枝帶負電的棒移近 X。棒保持不動，把 X 和 Y 分開，然後移走棒。量得 X 帶 $+3.2$ nC。（$e=1.60\times10^{-19}$ C）',
    r'Two identical uncharged metal spheres X and Y on insulating stands are in contact. A negatively charged rod is brought near X. With the rod in place, X and Y are separated, and then the rod is removed. X is found to carry $+3.2$ nC. ($e=1.60\times10^{-19}$ C)',
    [P(2, 3, r'Y 帶多少電荷？有多少粒電子由 X 移到 Y？', r'What is the charge on Y? How many electrons moved from X to Y?',
       r'$-3.2$ nC \quad 1A\\$n=\dfrac{3.2\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(nxy, 2),
       r'$-3.2$ nC \quad 1A\\$n=\dfrac{3.2\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(nxy, 2), '1A+1A'),
     P(2, 3, r'把 X 和 Y 互相移近（不接觸），兩者互相吸引。之後讓兩者接觸，然後分開。兩者最後各帶多少電荷？解釋你的答案。', r'X and Y are brought near each other (not touching) and attract. They are then allowed to touch and are separated. What is the final charge on each? Explain.',
       r'兩者都不帶電 \quad 1\\總電荷為 $+3.2+(-3.2)=0$，由兩個相同的球平分 \quad 1',
       r'Both are uncharged \quad 1\\The total charge $+3.2+(-3.2)=0$ is shared equally by identical spheres \quad 1', '1+1'),
     P(2, 3, r'若不做 (b)，而是讓 X 接觸另一個相同、不帶電的金屬球 Z，然後分開。求 X 最後的電荷，並說明接觸期間電子的流動方向。', r'Instead of (b), X touches another identical uncharged metal sphere Z and they are separated. Find the final charge on X and state the direction of electron flow during contact.',
       r'X 帶 $\dfrac{3.2}{2}=+%s$ nC \quad 1A\\電子由 Z 流到 X \quad 1' % sf(qz * 1e9, 2),
       r'X carries $\dfrac{3.2}{2}=+%s$ nC \quad 1A\\Electrons flow from Z to X \quad 1' % sf(qz * 1e9, 2), '1A+1')],
    **figs(lambda L: f_two_sph(L, '-', True))))

Q.append(sq(3,
    r'一個金箔驗電器已帶正電，金箔張開。一名學生只有一枝帶正電的棒，但想令驗電器改為帶負電。',
    r'A gold-leaf electroscope is positively charged and its leaf is open. A student has only a positively charged rod but wants to make the electroscope negatively charged.',
    [P(3, 4, r'描述學生應採取的步驟。', r'Describe the steps the student should take.',
       r'把帶正電的棒移近金屬帽（不接觸） \quad 1\\棒保持不動，用手指接觸金屬帽，然後移開手指 \quad 1\\最後才移走棒 \quad 1',
       r'Bring the positive rod near the cap (without touching) \quad 1\\Keeping the rod still, touch the cap with a finger, then remove the finger \quad 1\\Only then remove the rod \quad 1', '1+1+1'),
     P(2, 3, r'解釋為何驗電器原來帶正電並不影響最後的結果。', r'Explain why the original positive charge does not affect the final result.',
       r'手指接觸時驗電器接地，電子由大地流入，直至驗電器的電荷只由附近的正電棒決定（理想情況：棒的位置不變，沒有漏電） \quad 1\\原來的正電荷被流入的電子中和，最後驗電器多出電子而帶負電 \quad 1',
       r'While touched, the electroscope is earthed and electrons flow in from earth until its charge depends only on the nearby positive rod (ideal case: the rod stays in place and no charge leaks away) \quad 1\\The original positive charge is neutralised by the incoming electrons and the electroscope ends up with extra electrons (negative) \quad 1', '1+1'),
     P(2, 3, r'在步驟中，學生把棒放得更接近金屬帽。這對驗電器最後的電荷有甚麼影響？解釋你的答案。', r'During the steps the student holds the rod closer to the cap. How does this affect the final charge on the electroscope? Explain.',
       r'最後的負電荷較多（金箔張開較大） \quad 1\\棒較近時，吸引較多電子由大地流入驗電器 \quad 1',
       r'The final negative charge is larger (the leaf diverges more) \quad 1\\A closer rod attracts more electrons from earth into the electroscope \quad 1', '1+1')]))

qa0, qb0 = 6.0, -10.0
q1 = (qa0 + qb0) / 2
q2 = (0 + q1) / 2
n_earth = abs(q1) * 1e-9 / E
Q.append(sq(3,
    r'兩個相同的金屬球 A 和 B 放在絕緣座上，A 帶 $+6.0$ nC，B 帶 $-10$ nC。進行以下步驟：\\步驟 1：A 與 B 接觸，然後分開。\\步驟 2：用手指接觸 A，然後移開。\\步驟 3：A 再與 B 接觸，然後分開。\\（$e=1.60\times10^{-19}$ C）',
    r'Two identical metal spheres A and B on insulating stands carry $+6.0$ nC and $-10$ nC respectively. The following steps are carried out:\\Step 1: A touches B and they are separated.\\Step 2: A is touched by a finger, which is then removed.\\Step 3: A touches B again and they are separated.\\($e=1.60\times10^{-19}$ C)',
    [P(1, 2, r'求步驟 1 後每個球的電荷。', r'Find the charge on each sphere after step 1.',
       r'$\dfrac{6.0+(-10)}{2}=%s$ nC \quad 1A' % sf(q1, 2), r'$\dfrac{6.0+(-10)}{2}=%s$ nC \quad 1A' % sf(q1, 2), '1A'),
     P(2, 3, r'在步驟 2 中，電子向哪個方向流動？有多少粒電子流動？', r'In step 2, in which direction do electrons flow, and how many?',
       r'電子由 A 經人體流到大地 \quad 1\\$n=\dfrac{2.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n_earth, 3),
       r'Electrons flow from A through the body to earth \quad 1\\$n=\dfrac{2.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n_earth, 3), '1+1A'),
     P(2, 2, r'求步驟 3 後每個球的電荷。', r'Find the charge on each sphere after step 3.',
       r'步驟 2 後 A 不帶電 \quad 1M\\每球 $\dfrac{0+(-2.0)}{2}=%s$ nC \quad 1A' % sf(q2, 2),
       r'After step 2, A is uncharged \quad 1M\\Each sphere: $\dfrac{0+(-2.0)}{2}=%s$ nC \quad 1A' % sf(q2, 2), '1M+1A')]))

Q.append(sq(3,
    r'一名學生站在絕緣凳上，一隻手按着范德格拉夫起電機的金屬圓頂。圓頂帶正電，學生的頭髮豎起。之後，他把另一隻手伸向一個接地的金屬水龍頭，在手接觸水龍頭前一刻感到「觸電」。',
    r'A student stands on an insulating stool with one hand on the metal dome of a Van de Graaff generator. The dome is positively charged and the student’s hair stands on end. He then reaches out with his other hand towards an earthed metal tap and feels a "shock" just before touching it.',
    [P(2, 3, r'解釋為何學生的頭髮豎起。', r'Explain why the student’s hair stands on end.',
       r'學生與圓頂接觸，電子由學生流到圓頂，學生（包括頭髮）帶正電 \quad 1\\每條頭髮帶同號電荷，互相排斥，也被頭部推開 \quad 1',
       r'In contact with the dome, electrons flow from the student to the dome, so the student (including hair) is positive \quad 1\\The hairs carry like charges and repel each other and the head \quad 1', '1+1'),
     P(2, 3, r'描述手接近水龍頭時電子的流動方向，並解釋之後頭髮的情況。', r'State the direction of electron flow as the hand nears the tap, and explain what then happens to the hair.',
       r'電子由大地經水龍頭流到學生 \quad 1\\學生的正電荷被中和，頭髮不再帶電而垂下 \quad 1',
       r'Electrons flow from earth through the tap to the student \quad 1\\The student’s positive charge is neutralised, so the hair is no longer charged and falls \quad 1', '1+1'),
     P(2, 3, r'若學生站在地上而不是絕緣凳上，按着圓頂時頭髮會否豎起？解釋你的答案。', r'If the student stood on the floor instead of the stool, would his hair stand on end while touching the dome? Explain.',
       r'不會 \quad 1\\學生經地面接地，電荷不斷由大地流入中和，學生不能積聚電荷 \quad 1',
       r'No \quad 1\\The student is earthed through the floor, so electrons keep flowing in from earth and no charge builds up \quad 1', '1+1')]))

Q.append(sq(3,
    r'一部家用電風扇的膠扇葉用了一段時間後，扇葉前緣積聚了很多塵埃，但旁邊接地的金屬外框卻較少塵埃。',
    r'After some time, the leading edges of the plastic blades of a household electric fan are covered in dust, while its earthed metal frame nearby has much less dust.',
    [P(2, 3, r'解釋扇葉為何帶電。', r'Explain why the blades become charged.',
       r'扇葉轉動時不斷與空氣（及空氣中的塵粒）摩擦 \quad 1\\電子轉移令扇葉帶電；膠是絕緣體，電荷不會流走 \quad 1',
       r'The spinning blades rub continually against the air (and dust particles) \quad 1\\Electron transfer charges the blades; plastic is an insulator, so the charge stays \quad 1', '1+1'),
     P(2, 3, r'解釋不帶電的塵粒為何會被扇葉吸引。', r'Explain why uncharged dust particles are attracted to the blades.',
       r'扇葉令塵粒近扇葉的一面感應出相反電荷 \quad 1\\相反電荷較近扇葉，吸力大於斥力 \quad 1',
       r'The blades induce opposite charge on the near side of each dust particle \quad 1\\The opposite charge is nearer, so the attraction exceeds the repulsion \quad 1', '1+1'),
     P(1, 2, r'為甚麼接地的金屬外框較少塵埃？', r'Why does the earthed metal frame collect less dust?',
       r'外框上因摩擦產生的電荷流到大地，外框不帶電，不會吸引塵粒 \quad 1', r'Charge produced on the frame by friction flows to earth, so it stays uncharged and does not attract dust \quad 1', '1')]))

Q.append(sq(3,
    r'一個金箔驗電器帶負電，金箔張開。一枝帶大量正電荷的棒由遠處慢慢移近金屬帽，最後接觸金屬帽，然後移走。',
    r'A gold-leaf electroscope is negatively charged and its leaf is open. A rod carrying a large positive charge is moved slowly from far away towards the cap, finally touches it, and is then removed.',
    [P(3, 4, r'描述棒移近（未接觸）期間金箔的變化，並加以解釋。', r'Describe and explain how the leaf behaves as the rod approaches (before contact).',
       r'棒吸引電子由金箔和金屬板移向金屬帽，金箔逐漸閉合 \quad 1\\當金箔的多餘電子全被吸走，金箔完全閉合 \quad 1\\棒再移近，更多電子移到金屬帽，金箔帶正電而再次張開 \quad 1',
       r'The rod draws electrons from the leaf and plate up to the cap, so the leaf gradually closes \quad 1\\When all the excess electrons have left the leaf, it is fully closed \quad 1\\As the rod comes closer, more electrons move up; the leaf becomes positive and opens again \quad 1', '1+1+1'),
     P(2, 3, r'棒接觸金屬帽後移走，金箔仍然張開。驗電器最後帶甚麼電荷？解釋你的答案。', r'After the rod touches the cap and is removed, the leaf is still open. What is the final charge on the electroscope? Explain.',
       r'正電荷 \quad 1\\接觸時，驗電器的電子流到棒，因為棒的正電荷比驗電器的負電荷多，驗電器最後失去電子 \quad 1',
       r'Positive \quad 1\\On contact electrons flow from the electroscope to the rod; since the rod’s positive charge exceeds the electroscope’s negative charge, the electroscope ends up short of electrons \quad 1', '1+1')]))

def f_handle(L):
    t = LAB[L]
    b = PIC + r'\draw[thick,fill=gray!8] (0,-0.12) rectangle (2.6,0.12);'
    b += r'\draw[fill=gray!45] (2.6,-0.2) rectangle (4.0,0.2);'
    b += r'\node[above,font=\footnotesize] at (1.3,0.12) {%s};' % ('銅棒' if L == 'zh' else 'copper rod')
    b += r'\node[above,font=\footnotesize] at (3.3,0.2) {%s};' % t['ins_handle']
    return b + END

Q.append(sq(2,
    r'一名學生用手直接握住一枝銅棒，用羊毛布摩擦後，發現銅棒不帶電。之後他給銅棒裝上絕緣柄（如圖所示），只握住絕緣柄再摩擦，銅棒便帶電。',
    r'A student holds a copper rod directly and rubs it with a woollen cloth, but the rod does not become charged. He then fits an insulating handle (as shown) and, holding only the handle, rubs it again; this time the rod becomes charged.',
    [P(2, 3, r'解釋為何第一次銅棒不帶電。', r'Explain why the rod was not charged the first time.',
       r'摩擦時銅棒確有電子轉移 \quad 1\\但銅和人體都是導體，電荷經人體流到大地 \quad 1',
       r'Electrons were transferred to or from the rod during rubbing \quad 1\\But copper and the body are conductors, so the charge flowed through the body to earth \quad 1', '1+1'),
     P(1, 2, r'第二次銅棒帶電後，電荷是集中在被摩擦的位置，還是散佈在整枝銅棒？', r'The second time, is the charge concentrated where the rod was rubbed or spread over the whole rod?',
       r'散佈在整枝銅棒（銅是導體，電荷可自由移動） \quad 1', r'Spread over the whole rod (copper is a conductor, so charges move freely) \quad 1', '1'),
     P(2, 3, r'描述如何用一個不帶電的金箔驗電器顯示第二次銅棒帶電。若學生之後用手觸摸銅棒的金屬部分，再做同一測試，會觀察到甚麼？', r'Describe how an uncharged gold-leaf electroscope could show that the rod is charged the second time. What would be seen if the student then touched the metal part of the rod and repeated the test?',
       r'把銅棒移近金屬帽，金箔張開，表示銅棒帶電 \quad 1\\觸摸後銅棒的電荷流到大地，再測試時金箔不張開 \quad 1',
       r'Bring the rod near the cap; the leaf diverges, showing the rod is charged \quad 1\\After touching, the charge flows to earth, so the leaf does not diverge in the repeat test \quad 1', '1+1')],
    **figs(f_handle)))


# =====================================================================
# S 短計算（20）：易 6、中 10、難 4
# =====================================================================
def nC(x):
    return sf(x, 2)

n = 3.0e10
q = n * E
Q.append(s(1, 2, 2,
    r'一個氣球在頭髮上摩擦後得到 $3.0\times10^{10}$ 粒電子。求氣球的電荷。（$e=1.60\times10^{-19}$ C）',
    r'A balloon gains $3.0\times10^{10}$ electrons when rubbed on hair. Find the charge on the balloon. ($e=1.60\times10^{-19}$ C)',
    r'$Q=-ne=-(3.0\times10^{10})(1.60\times10^{-19})$ \quad 1M\\$=%s$ C（$-%s$ nC） \quad 1A' % ('-' + sci(q, 2), sf(q * 1e9, 2)),
    r'$Q=-ne=-(3.0\times10^{10})(1.60\times10^{-19})$ \quad 1M\\$=%s$ C ($-%s$ nC) \quad 1A' % ('-' + sci(q, 2), sf(q * 1e9, 2))))

q = 8.0e-9
n = q / E
Q.append(s(1, 2, 2,
    r'一枝玻璃棒用絲綢摩擦後帶 $+8.0$ nC。求玻璃棒失去了多少粒電子。（$e=1.60\times10^{-19}$ C）',
    r'A glass rod rubbed with silk carries $+8.0$ nC. Find the number of electrons it has lost. ($e=1.60\times10^{-19}$ C)',
    r'$n=\dfrac{Q}{e}=\dfrac{8.0\times10^{-9}}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(n, 2),
    r'$n=\dfrac{Q}{e}=\dfrac{8.0\times10^{-9}}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A' % sci(n, 2)))

qa, qb = 6.0, -14.0
Q.append(s(1, 2, 2,
    r'兩個相同的金屬球放在絕緣座上，分別帶 $+6.0$ nC 和 $-14$ nC。兩球接觸後分開。求每個球最後的電荷。',
    r'Two identical metal spheres on insulating stands carry $+6.0$ nC and $-14$ nC. They touch and are then separated. Find the final charge on each sphere.',
    r'總電荷 $=6.0+(-14)=-8.0$ nC \quad 1M\\每球 $=\dfrac{-8.0}{2}=%s$ nC \quad 1A' % nC((qa + qb) / 2),
    r'Total charge $=6.0+(-14)=-8.0$ nC \quad 1M\\Each sphere $=\dfrac{-8.0}{2}=%s$ nC \quad 1A' % nC((qa + qb) / 2)))

n = 5.0e12
dm = n * ME
Q.append(s(1, 2, 2,
    r'一枝膠尺摩擦後得到 $5.0\times10^{12}$ 粒電子。求膠尺質量的增加。（電子質量 $=9.11\times10^{-31}$ kg）',
    r'A plastic ruler gains $5.0\times10^{12}$ electrons when rubbed. Find the increase in its mass. (mass of electron $=9.11\times10^{-31}$ kg)',
    r'$\Delta m=nm_e=(5.0\times10^{12})(9.11\times10^{-31})$ \quad 1M\\$=%s$ kg \quad 1A' % sci(dm, 2),
    r'$\Delta m=nm_e=(5.0\times10^{12})(9.11\times10^{-31})$ \quad 1M\\$=%s$ kg \quad 1A' % sci(dm, 2)))

q = 2.4e-9
n = q / E
Q.append(s(1, 2, 2,
    r'一個放在絕緣座上的金屬球帶 $-2.4$ nC。用一條導線把它接地，球變得不帶電。求有多少粒電子流動，並說明流動方向。（$e=1.60\times10^{-19}$ C）',
    r'A metal sphere on an insulating stand carries $-2.4$ nC. It is earthed by a wire and becomes uncharged. Find how many electrons flow and state the direction of flow. ($e=1.60\times10^{-19}$ C)',
    r'$n=\dfrac{2.4\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\電子由金屬球流到大地 \quad 1' % sci(n, 2),
    r'$n=\dfrac{2.4\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\Electrons flow from the sphere to earth \quad 1' % sci(n, 2)))

q = 1.2e-6
n = q / E
Q.append(s(1, 2, 2,
    r'一塊羊毛布與一枝聚乙烯棒摩擦後，羊毛布帶 $+1.2\ \mu$C。求聚乙烯棒的電荷及它得到的電子數目。（$e=1.60\times10^{-19}$ C）',
    r'After a woollen cloth is rubbed against a polythene rod, the cloth carries $+1.2\ \mu$C. Find the charge on the rod and the number of electrons it gained. ($e=1.60\times10^{-19}$ C)',
    r'棒的電荷 $=-1.2\ \mu$C（電荷守恆） \quad 1A\\$n=\dfrac{1.2\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 2),
    r'Charge on rod $=-1.2\ \mu$C (conservation of charge) \quad 1A\\$n=\dfrac{1.2\times10^{-6}}{1.60\times10^{-19}}=%s$ \quad 1A' % sci(n, 2)))

# 中 10
qa, qb, qc = 16.0, 0.0, -4.0
q1 = (qa + qb) / 2
q2 = (q1 + qc) / 2
Q.append(s(2, 2, 3,
    r'三個相同的金屬球 X、Y、Z 放在絕緣座上，分別帶 $+16$ nC、0 和 $-4.0$ nC。先令 X 與 Y 接觸後分開，再令 Y 與 Z 接觸後分開。求 Y 和 Z 最後的電荷。',
    r'Three identical metal spheres X, Y and Z on insulating stands carry $+16$ nC, 0 and $-4.0$ nC. X touches Y and they are separated; then Y touches Z and they are separated. Find the final charges on Y and Z.',
    r'X、Y 接觸後：Y 帶 $\dfrac{16}{2}=%s$ nC \quad 1M\\Y、Z 接觸後：各帶 $\dfrac{8.0+(-4.0)}{2}=+%s$ nC \quad 1A' % (nC(q1), nC(q2)),
    r'After X and Y: Y carries $\dfrac{16}{2}=%s$ nC \quad 1M\\After Y and Z: each carries $\dfrac{8.0+(-4.0)}{2}=+%s$ nC \quad 1A' % (nC(q1), nC(q2))))

qa, qb = -9.0e-9, 3.0e-9
qf = (qa + qb) / 2
n = (qf - qa) / E
Q.append(s(2, 3, 3,
    r'兩個相同的金屬球 A 和 B 放在絕緣座上，A 帶 $-9.0$ nC，B 帶 $+3.0$ nC。兩球接觸後分開。求接觸期間轉移的電子數目，並說明轉移方向。（$e=1.60\times10^{-19}$ C）',
    r'Two identical metal spheres A and B on insulating stands carry $-9.0$ nC and $+3.0$ nC. They touch and are then separated. Find the number of electrons transferred during contact and state the direction. ($e=1.60\times10^{-19}$ C)',
    r'最後每球帶 $\dfrac{-9.0+3.0}{2}=%s$ nC \quad 1M\\A 的電荷改變 $6.0$ nC，$n=\dfrac{6.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\電子由 A 轉移到 B \quad 1' % (nC(qf * 1e9), sci(n, 2)),
    r'Finally each carries $\dfrac{-9.0+3.0}{2}=%s$ nC \quad 1M\\The charge on A changes by $6.0$ nC: $n=\dfrac{6.0\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\Electrons move from A to B \quad 1' % (nC(qf * 1e9), sci(n, 2))))

q0 = 24.0
k = 3
qk = q0 / 2 ** k
Q.append(s(2, 2, 2,
    r'一個放在絕緣座上的金屬球帶 $+24$ nC。它依次與三個相同、不帶電的金屬球接觸，每次接觸後分開（每次用一個新的不帶電球）。求它最後的電荷。',
    r'A metal sphere on an insulating stand carries $+24$ nC. It touches three identical uncharged metal spheres in turn (a fresh uncharged sphere each time), separating after each contact. Find its final charge.',
    r'每次接觸後電荷減半：$24\times\left(\dfrac{1}{2}\right)^3$ \quad 1M\\$=+%s$ nC \quad 1A' % nC(qk),
    r'The charge halves at each contact: $24\times\left(\dfrac{1}{2}\right)^3$ \quad 1M\\$=+%s$ nC \quad 1A' % nC(qk)))

qb, qf = -4.0, 3.0
qa = 2 * qf - qb
Q.append(s(2, 2, 2,
    r'兩個相同的金屬球 A 和 B 放在絕緣座上，B 原來帶 $-4.0$ nC。兩球接觸後分開，各帶 $+3.0$ nC。求 A 原來的電荷。',
    r'Two identical metal spheres A and B stand on insulating stands. B initially carries $-4.0$ nC. After they touch and separate, each carries $+3.0$ nC. Find the original charge on A.',
    r'$\dfrac{Q_A+(-4.0)}{2}=3.0$ \quad 1M\\$Q_A=+%s$ nC \quad 1A' % nC(qa),
    r'$\dfrac{Q_A+(-4.0)}{2}=3.0$ \quad 1M\\$Q_A=+%s$ nC \quad 1A' % nC(qa)))

q = 4.8e-9
per = 2.0e9
nst = q / E / per
Q.append(s(2, 2, 3,
    r'用羊毛布摩擦一枝聚乙烯棒時，每擦一下平均有 $2.0\times10^{9}$ 粒電子轉移到棒上。要令棒帶 $-4.8$ nC，最少要擦多少下？（$e=1.60\times10^{-19}$ C）',
    r'When a polythene rod is rubbed with a woollen cloth, on average $2.0\times10^{9}$ electrons move to the rod per stroke. What is the minimum number of strokes needed to give the rod $-4.8$ nC? ($e=1.60\times10^{-19}$ C)',
    r'所需電子 $=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1M\\擦的次數 $=\dfrac{3.0\times10^{10}}{2.0\times10^{9}}=%s$ 下 \quad 1A' % (sci(q / E, 2), '15'),
    r'Electrons needed $=\dfrac{4.8\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1M\\Strokes $=\dfrac{3.0\times10^{10}}{2.0\times10^{9}}=%s$ \quad 1A' % (sci(q / E, 2), '15')))
assert abs(nst - 15) < 1e-9

q = 3.2e-9
n = q / E
Q.append(s(2, 2, 3,
    r'用一枝帶正電的棒以感應方法令一個放在絕緣座上的金屬球帶電，金屬球最後帶 $-3.2$ nC。求接地期間流動的電子數目，並說明電子由哪裏流到哪裏。（$e=1.60\times10^{-19}$ C）',
    r'A metal sphere on an insulating stand is charged by induction using a positively charged rod and ends up with $-3.2$ nC. Find the number of electrons that flowed while it was earthed and state where they flowed from and to. ($e=1.60\times10^{-19}$ C)',
    r'$n=\dfrac{3.2\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\電子由大地流到金屬球 \quad 1' % sci(n, 2),
    r'$n=\dfrac{3.2\times10^{-9}}{1.60\times10^{-19}}=%s$ \quad 1A\\Electrons flowed from earth to the sphere \quad 1' % sci(n, 2)))

q = 0.64e-6
n = q / E
dm = n * ME
Q.append(s(2, 3, 3,
    r'一個氣球帶 $-0.64\ \mu$C。求 (i) 氣球多出的電子數目；(ii) 這些電子的總質量。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'A balloon carries $-0.64\ \mu$C. Find (i) the number of excess electrons on it; (ii) the total mass of these electrons. ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    r'(i) $n=\dfrac{0.64\times10^{-6}}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A\\(ii) $m=(%s)(9.11\times10^{-31})=%s$ kg \quad 1A' % (sci(n, 2), sci(n, 2), sci(dm, 2)),
    r'(i) $n=\dfrac{0.64\times10^{-6}}{1.60\times10^{-19}}$ \quad 1M\\$=%s$ \quad 1A\\(ii) $m=(%s)(9.11\times10^{-31})=%s$ kg \quad 1A' % (sci(n, 2), sci(n, 2), sci(dm, 2))))

qx, qy, qz = 12.0, -2.0, 0.0
q1 = (qx + qy) / 2
q2 = (q1 + qz) / 2
n = q2 * 1e-9 / E
Q.append(s(2, 3, 3,
    r'三個相同的金屬球 X、Y、Z 放在絕緣座上，分別帶 $+12$ nC、$-2.0$ nC 和 0。先令 X 與 Y 接觸後分開，再令 Y 與 Z 接觸後分開。求 Z 最後的電荷，以及 Y 與 Z 接觸時轉移的電子數目。（$e=1.60\times10^{-19}$ C）',
    r'Three identical metal spheres X, Y and Z on insulating stands carry $+12$ nC, $-2.0$ nC and 0. X touches Y and they are separated; then Y touches Z and they are separated. Find the final charge on Z and the number of electrons transferred when Y touches Z. ($e=1.60\times10^{-19}$ C)',
    r'Y 帶 $\dfrac{12-2.0}{2}=%s$ nC \quad 1M\\Z 帶 $\dfrac{5.0}{2}=+%s$ nC \quad 1A\\$n=\dfrac{2.5\times10^{-9}}{1.60\times10^{-19}}=%s$（由 Z 到 Y） \quad 1A' % (nC(q1), nC(q2), sci(n, 2)),
    r'Y carries $\dfrac{12-2.0}{2}=%s$ nC \quad 1M\\Z carries $\dfrac{5.0}{2}=+%s$ nC \quad 1A\\$n=\dfrac{2.5\times10^{-9}}{1.60\times10^{-19}}=%s$ (from Z to Y) \quad 1A' % (nC(q1), nC(q2), sci(n, 2))))
assert nC(q1) == '5.0' and nC(q2) == '2.5'

q = 8.0e-19
n = q / E
Q.append(s(2, 2, 3,
    r'在一個實驗中，一顆細小油滴帶 $-8.0\times10^{-19}$ C。(i) 油滴多出了多少粒電子？(ii) 另一顆油滴的電荷被報告為 $-2.0\times10^{-19}$ C。解釋為何這個數值不可能正確。（$e=1.60\times10^{-19}$ C）',
    r'In an experiment, a tiny oil drop carries $-8.0\times10^{-19}$ C. (i) How many excess electrons does it have? (ii) The charge on another drop is reported as $-2.0\times10^{-19}$ C. Explain why this value cannot be correct. ($e=1.60\times10^{-19}$ C)',
    r'(i) $n=\dfrac{8.0\times10^{-19}}{1.60\times10^{-19}}=%s$ \quad 1A\\(ii) $\dfrac{2.0\times10^{-19}}{1.60\times10^{-19}}=1.25$，不是整數，但電荷必定是 $e$ 的整數倍 \quad 1' % sf(n, 1),
    r'(i) $n=\dfrac{8.0\times10^{-19}}{1.60\times10^{-19}}=%s$ \quad 1A\\(ii) $\dfrac{2.0\times10^{-19}}{1.60\times10^{-19}}=1.25$, not a whole number, but charge must be a whole-number multiple of $e$ \quad 1' % sf(n, 1)))
assert sf(n, 1) == '5'

dmc = 4.555e-20
n = dmc / ME
q = n * E
Q.append(s(2, 2, 3,
    r'一塊布摩擦一枝棒後，布的質量減少了 $4.555\times10^{-20}$ kg（只計電子轉移）。求布的電荷。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'After a cloth is rubbed against a rod, the mass of the cloth decreases by $4.555\times10^{-20}$ kg (due to electron transfer only). Find the charge on the cloth. ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    r'$n=\dfrac{4.555\times10^{-20}}{9.11\times10^{-31}}=%s$ \quad 1M\\$Q=+ne=+%s$ C（$+%s$ nC） \quad 1A' % (sci(n, 2), sci(q, 2), sf(q * 1e9, 2)),
    r'$n=\dfrac{4.555\times10^{-20}}{9.11\times10^{-31}}=%s$ \quad 1M\\$Q=+ne=+%s$ C ($+%s$ nC) \quad 1A' % (sci(n, 2), sci(q, 2), sf(q * 1e9, 2))))

# 難 4
qf = 2.0e-9
n = 2.5e10
dq = n * E
qa0 = qf - dq
qb0 = qf + dq
Q.append(s(3, 3, 4,
    r'兩個相同的金屬球 A 和 B 放在絕緣座上。兩球接觸後分開，各帶 $+2.0$ nC。已知接觸期間有 $2.5\times10^{10}$ 粒電子由 A 轉移到 B。求兩球原來的電荷。（$e=1.60\times10^{-19}$ C）',
    r'Two identical metal spheres A and B stand on insulating stands. After they touch and separate, each carries $+2.0$ nC. During contact, $2.5\times10^{10}$ electrons moved from A to B. Find the original charges on the two spheres. ($e=1.60\times10^{-19}$ C)',
    r'轉移的電荷 $=(2.5\times10^{10})(1.60\times10^{-19})=%s$ nC \quad 1M\\A 失去電子，電荷增加：$Q_A=2.0-4.0=%s$ nC \quad 1A\\$Q_B=2.0+4.0=+%s$ nC \quad 1A' % (sf(dq * 1e9, 2), sf(qa0 * 1e9, 2), sf(qb0 * 1e9, 2)),
    r'Charge transferred $=(2.5\times10^{10})(1.60\times10^{-19})=%s$ nC \quad 1M\\A loses electrons, so its charge rises: $Q_A=2.0-4.0=%s$ nC \quad 1A\\$Q_B=2.0+4.0=+%s$ nC \quad 1A' % (sf(dq * 1e9, 2), sf(qa0 * 1e9, 2), sf(qb0 * 1e9, 2))))

qx, qy = 12.0, -4.0
z1 = qx / 2; x1 = qx / 2
z2 = (z1 + qy) / 2
x2 = (x1 + z2) / 2
Q.append(s(3, 3, 4,
    r'三個相同的金屬球 X、Y、Z 放在絕緣座上。X 帶 $+12$ nC，Y 帶 $-4.0$ nC，Z 不帶電。Z 先與 X 接觸後分開，再與 Y 接觸後分開，最後再與 X 接觸後分開。求 X 最後的電荷。',
    r'Three identical metal spheres X, Y and Z stand on insulating stands. X carries $+12$ nC, Y carries $-4.0$ nC and Z is uncharged. Z touches X and is separated, then touches Y and is separated, and finally touches X again and is separated. Find the final charge on X.',
    r'Z 與 X：各 $%s$ nC \quad 1M\\Z 與 Y：各 $\dfrac{6.0+(-4.0)}{2}=%s$ nC \quad 1M\\Z 與 X：X 帶 $\dfrac{6.0+1.0}{2}=+%s$ nC \quad 1A' % (nC(z1), nC(z2), nC(x2)),
    r'Z and X: $%s$ nC each \quad 1M\\Z and Y: $\dfrac{6.0+(-4.0)}{2}=%s$ nC each \quad 1M\\Z and X: X carries $\dfrac{6.0+1.0}{2}=+%s$ nC \quad 1A' % (nC(z1), nC(z2), nC(x2))))

dm = 2.73e-19
n = dm / ME
q = n * E
Q.append(s(3, 3, 3,
    r'一枝聚乙烯棒用羊毛布摩擦後，質量增加了 $2.73\times10^{-19}$ kg。求羊毛布的電荷（以 nC 為單位）。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）',
    r'After a polythene rod is rubbed with a woollen cloth, its mass increases by $2.73\times10^{-19}$ kg. Find the charge on the woollen cloth in nC. ($e=1.60\times10^{-19}$ C; mass of electron $=9.11\times10^{-31}$ kg)',
    r'$n=\dfrac{2.73\times10^{-19}}{9.11\times10^{-31}}=%s$ \quad 1M\\棒的電荷 $=-ne=%s$ C \quad 1M\\羊毛布的電荷 $=+%s$ nC（電荷守恆） \quad 1A' % (sci(n, 3), '-' + sci(q, 2), sf(q * 1e9, 2)),
    r'$n=\dfrac{2.73\times10^{-19}}{9.11\times10^{-31}}=%s$ \quad 1M\\Charge on rod $=-ne=%s$ C \quad 1M\\Charge on cloth $=+%s$ nC (conservation of charge) \quad 1A' % (sci(n, 3), '-' + sci(q, 2), sf(q * 1e9, 2))))

nmin = next(k for k in range(1, 20) if 0.5 ** k < 0.1)
Q.append(s(3, 2, 3,
    r'一個放在絕緣座上的金屬球帶 $+Q$。每次用一個相同、不帶電的新金屬球接觸它，然後分開。最少要接觸多少次，金屬球的電荷才會少於原來的 $10\%$？',
    r'A metal sphere on an insulating stand carries $+Q$. Each time, a fresh identical uncharged metal sphere touches it and is separated. What is the minimum number of contacts needed for its charge to fall below $10\%$ of the original?',
    r'接觸 $k$ 次後電荷 $=Q\left(\dfrac{1}{2}\right)^k$ \quad 1M\\$\left(\dfrac{1}{2}\right)^3=0.125$，$\left(\dfrac{1}{2}\right)^4=0.0625<0.1$，最少 %d 次 \quad 1A' % nmin,
    r'After $k$ contacts the charge is $Q\left(\dfrac{1}{2}\right)^k$ \quad 1M\\$\left(\dfrac{1}{2}\right)^3=0.125$, $\left(\dfrac{1}{2}\right)^4=0.0625<0.1$, so at least %d contacts \quad 1A' % nmin))
assert nmin == 4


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
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a


_selfcheck()
