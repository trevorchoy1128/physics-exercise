# B5 新題批次 B5-b2：力矩原理（principle）—— 蹺蹺板、槓桿工具、桿秤、吊飾等
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'principle': {'zh': '力矩原理', 'en': 'Principle of moments'}}
T = 'principle'
g = 9.81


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


def N(x, n=3):
    return sf(x, n) + ' N'


def M_(x, n=3):
    return sf(x, n) + ' m'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
W = {'zh': {'pivot': '支點', 'hinge': '鉸鏈', 'ceiling': '天花板', 'rock': '石頭', 'wheel': '車輪', 'axle': '輪軸',
            'elbow': '肘關節', 'biceps': '二頭肌', 'ball': '球', 'pan': '秤盤', 'cp': '秤砣', 'nut': '胡桃',
            'string': '繩', 'sb': '彈簧秤', 'bucket': '水桶', 'stone': '石塊', 'post': '木柱', 'cap': '瓶蓋',
            'hand': '手', 'cable': '鋼索', 'card': '紙板', 'ice': '冰塊', 'can': '汽水罐', 'shoulder': '肩膊',
            'toes': '腳趾着地點', 'heel': '腳跟', 'ankle': '踝關節', 'branch': '樹枝', 'bag': '袋',
            'front': '前', 'rear': '後', 'basket': '籮'},
     'en': {'pivot': 'pivot', 'hinge': 'hinge', 'ceiling': 'ceiling', 'rock': 'rock', 'wheel': 'wheel', 'axle': 'axle',
            'elbow': 'elbow', 'biceps': 'biceps', 'ball': 'ball', 'pan': 'pan', 'cp': 'counterpoise', 'nut': 'nut',
            'string': 'string', 'sb': 'spring balance', 'bucket': 'bucket', 'stone': 'stone', 'post': 'post', 'cap': 'cap',
            'hand': 'hand', 'cable': 'cable', 'card': 'card', 'ice': 'ice', 'can': 'can', 'shoulder': 'shoulder',
            'toes': 'ball of foot', 'heel': 'heel', 'ankle': 'ankle', 'branch': 'branch', 'bag': 'bag',
            'front': 'front', 'rear': 'rear', 'basket': 'basket'}}


def hatch_h(x1, x2, y, up=False):
    """水平面（地面或天花板）加斜線。up=True 斜線在上面（天花板）。"""
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    k = 1 if up else -1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y + 0.15 * k)
        x += 0.25
    return s


def tri(x, y, lab=None, ground=True, labpos='left'):
    """三角形支點，頂點在 (x,y)。"""
    s = r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x, y, x - 0.25, y - 0.45, x + 0.25, y - 0.45)
    if ground:
        s += hatch_h(x - 0.55, x + 0.55, y - 0.45)
    if lab:
        if labpos == 'left':
            s += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x - 0.2, y - 0.25, lab)
        else:
            s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x + 0.2, y - 0.25, lab)
    return s


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, y + 0.15, x2, y - 0.15, x2, y + 0.15) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def down(x, ytop, ln, lab=None, pos='above'):
    """向下的力：箭咀尖在 (x,ytop)。"""
    s = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, ytop + ln, x, ytop)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, ytop + ln, lab)
    return s


def upf(x, ybot, ln, lab=None, pos='below'):
    """向上的力，箭咀尖在 (x,ybot)（由下面推上）。"""
    s = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, ybot - ln, x, ybot)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, ybot - ln, lab)
    return s


def pull(x, y, ln, lab=None, pos='above'):
    """由 (x,y) 出發向上拉的力。"""
    s = r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y + ln)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y + ln, lab)
    return s


def _bw(lab, w):
    return w if '$' in lab else max(w, 0.19 * len(lab) + 0.2)


def hang(x, y, drop, lab, w=0.7, hgt=0.5):
    """由 (x,y) 掛下的重物（繩 + 方塊，標籤在方塊內）。"""
    w = _bw(lab, w)
    s = r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, y - drop)
    s += r'\filldraw[fill=gray!20,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y - drop, x + w / 2, y - drop - hgt)
    s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x, y - drop - hgt / 2, lab)
    return s


def block(x, y, lab, w=0.8, hgt=0.55):
    """放在 (x,y) 面上的方塊（小孩、箱等），標籤在內。"""
    w = _bw(lab, w)
    return (r'\filldraw[fill=gray!20,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y, x + w / 2, y + hgt) +
            r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x, y + hgt / 2, lab))


def sbal(x, y, top, lab):
    """彈簧秤：由 (x,y) 用繩向上連到彈簧秤，秤頂掛於 top。"""
    s = r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x, top - 1.0)
    s += r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.15, top - 1.0, x + 0.15, top - 0.2)
    s += r'\draw[thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.08, top - 0.6, x + 0.08, top - 0.6)
    s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, top - 0.2, x, top)
    s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x + 0.15, top - 0.6, lab)
    return s


def rodbar(x1, x2, y=0.0, h=0.14):
    return r'\filldraw[fill=gray!15,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x1, y - h / 2, x2, y + h / 2)


def lev(x0, x1, piv=None, ptype='tri', items=(), dims=(), plab=None, extra='', h=0.14, ruler=None, top=2.0):
    """水平桿（繪圖座標）。ptype：'tri' 三角支點、'hang' 以繩吊於天花板、'pin' 小圓轉軸、None。
    items：('d',x,ln,lab[,pos]) 向下力；('u',x,ln,lab[,pos]) 由下推上；('p',x,ln,lab[,pos]) 向上拉；
           ('m',x,drop,lab[,w]) 掛重物；('b',x,lab[,w]) 放在桿上的方塊；('s',x,lab) 彈簧秤。
    dims：(xa,xb,lab,y)。ruler：[(x, 文字)] 米尺刻度。"""
    s = PIC + rodbar(x0, x1, 0, h)
    if ruler:
        sbx = [it[1] for it in items if it[0] == 's']
        for x, t in ruler:
            s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, h / 2, x, h / 2 - 0.1)
            if t:
                anc = 'above left' if any(abs(x - sx) < 1e-6 for sx in sbx) else 'above'
                s += r'\node[%s,font=\scriptsize,inner sep=1pt] at (%.3f,%.3f) {%s};' % (anc, x, h / 2, t)
    if piv is not None:
        if ptype == 'tri':
            s += tri(piv, -h / 2, plab)
        elif ptype == 'hang':
            s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (piv, h / 2, piv, top)
            s += hatch_h(piv - 0.6, piv + 0.6, top, up=True)
            if plab:
                s += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (piv, h / 2 + 0.35, plab)
        elif ptype == 'pin':
            s += r'\draw[thick,fill=white] (%.3f,0) circle (0.09);' % piv
            if plab:
                s += r'\node[above,inner sep=4pt] at (%.3f,%.3f) {%s};' % (piv, h / 2, plab)
    for it in items:
        k = it[0]
        if k == 'd':
            s += down(it[1], h / 2, it[2], it[3], it[4] if len(it) > 4 else 'above')
        elif k == 'u':
            s += upf(it[1], -h / 2, it[2], it[3], it[4] if len(it) > 4 else 'below')
        elif k == 'p':
            s += pull(it[1], h / 2, it[2], it[3], it[4] if len(it) > 4 else 'above')
        elif k == 'm':
            s += hang(it[1], -h / 2, it[2], it[3], it[4] if len(it) > 4 else 0.7)
        elif k == 'b':
            s += block(it[1], h / 2, it[2], it[3] if len(it) > 3 else 0.8)
        elif k == 's':
            s += sbal(it[1], h / 2, top, it[2])
    for d in dims:
        s += dimh(d[0], d[1], d[3], d[2])
    return s + extra + END


def table(rows, cw=1.5, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hd)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------- 專用圖 ----------
def wheelbarrow(L, d1, d2, Flab, Wlab):
    """手推車側視示意：輪軸 O 在左；重量作用線距 O d1，手柄末端距 O d2（標籤）。"""
    t = W[L]
    s = PIC
    s += hatch_h(-0.9, 6.9, -0.55)
    s += r'\draw[thick] (0,0) circle (0.55); \fill (0,0) circle (1.6pt); \node[above left,inner sep=1pt] at (-0.05,0.05) {O};'
    s += r'\draw[thick] (0,0) -- (6.2,0.9);'
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0.4,0.25) -- (0.9,1.6) -- (3.4,1.6) -- (3.1,0.55) -- cycle;'
    s += r'\draw[thick] (3.0,0.43) -- (3.0,-0.55);'
    xg = 1.9
    s += r'\fill (%.2f,1.0) circle (1.6pt);' % xg
    s += r'\draw[->,very thick] (%.2f,1.0) -- (%.2f,-0.1) node[below right,inner sep=1pt,fill=white] {%s};' % (xg, xg, Wlab)
    s += r'\draw[->,very thick] (6.2,0.9) -- (6.2,2.2) node[above,inner sep=2pt] {%s};' % Flab
    s += r'\draw[gray,dashed] (0,0) -- (0,-1.3) (%.2f,-0.1) -- (%.2f,-1.3) (6.2,0.9) -- (6.2,-1.3);' % (xg, xg)
    s += dimh(0, xg, -1.2, d1) + dimh(0, 6.2, -1.85, d2)
    return s + END


def forearm(L, dm, dl, Flab, Wlab, wf=None, ballab=None):
    """前臂示意：肘 O 在左；二頭肌在 x=0.9 處向上拉；手持重物在 x=5.8。wf=(x, 標籤, 距離標籤) 前臂重量。"""
    t = W[L]
    s = PIC
    s += r'\filldraw[fill=gray!10,draw=black,thick] (-0.25,0.2) rectangle (0.25,2.8);'
    s += r'\node[left,inner sep=3pt] at (-0.25,2.2) {%s};' % ('上臂' if L == 'zh' else 'upper arm')
    s += r'\filldraw[fill=gray!10,draw=black,thick] (0,-0.2) rectangle (6.0,0.2);'
    s += r'\draw[thick,fill=white] (0,0) circle (0.1); \node[left,inner sep=4pt] at (-0.05,-0.1) {O};'
    s += r'\node[below left,inner sep=2pt,font=\footnotesize] at (-0.1,-0.25) {%s};' % t['elbow']
    s += r'\draw[->,very thick] (1.2,0.2) -- (1.2,2.0) node[above right,inner sep=1pt] {%s};' % Flab
    s += r'\filldraw[fill=gray!35,draw=black] (5.6,0.62) circle (0.42);'
    if ballab:
        s += r'\node[right,inner sep=4pt] at (6.0,0.75) {%s};' % ballab
    s += r'\draw[->,very thick] (5.6,0.2) -- (5.6,-1.0) node[right,inner sep=2pt,pos=0.7] {%s};' % Wlab
    low = -2.0
    if wf:
        x, lb = wf[0], wf[1]
        s += r'\fill (%.2f,0) circle (1.5pt); \draw[->,very thick] (%.2f,0) -- (%.2f,-0.9) node[right,inner sep=2pt,pos=0.7] {%s};' % (x, x, x, lb)
        low = -2.6
    s += r'\draw[gray,dashed] (0,-0.9) -- (0,%.2f) (1.2,-0.2) -- (1.2,-1.35) (5.6,-1.0) -- (5.6,%.2f);' % (low - 0.1, low + 0.6 if wf else low - 0.1)
    s += dimh(0, 1.2, -1.25, dm)
    if wf:
        s += r'\draw[gray,dashed] (%.2f,-0.9) -- (%.2f,-1.95);' % (wf[0], wf[0])
        s += dimh(0, wf[0], -1.85, wf[2])
        s += r'\draw[gray,dashed] (5.6,-1.0) -- (5.6,-2.55);'
        s += dimh(0, 5.6, -2.45, dl)
    else:
        s += dimh(0, 5.6, -1.9, dl)
    return s + END


def steelyard(L, a, x, cplab, panlab=None):
    """桿秤：懸點 P（繩吊天花板）；秤盤在左方 a 處；秤砣在右方 x 處。"""
    t = W[L]
    s = PIC + rodbar(-1.6, 6.4, 0, 0.12)
    s += r'\draw (0,0.06) -- (0,1.6);' + hatch_h(-0.6, 0.6, 1.6, up=True)
    s += r'\node[right,inner sep=2pt] at (0,0.45) {P};'
    s += r'\draw (-1.2,-0.06) -- (-1.2,-0.5) (-1.2,-0.5) -- (-1.75,-1.3) (-1.2,-0.5) -- (-0.65,-1.3);'
    s += r'\draw[thick] (-1.85,-1.3) -- (-0.55,-1.3) arc[start angle=0,end angle=-180,x radius=0.65,y radius=0.2];'
    if panlab:
        s += r'\node[left,inner sep=3pt] at (-1.85,-1.35) {%s};' % panlab
    s += r'\draw (4.2,-0.06) -- (4.2,-0.55);'
    s += r'\filldraw[fill=gray!40,draw=black] (3.95,-0.55) rectangle (4.45,-1.05);'
    s += r'\node[right,inner sep=3pt] at (4.45,-0.8) {%s};' % cplab
    s += r'\draw[gray,dashed] (0,0) -- (0,-1.9) (-1.2,-1.55) -- (-1.2,-1.9) (4.2,-1.05) -- (4.2,-1.9);'
    s += dimh(-1.2, 0, -1.8, a) + dimh(0, 4.2, -1.8, x)
    return s + END


def nutcracker(L, d1, d2, Flab, angle=20):
    """胡桃鉗示意：鉸鏈 O 在左，兩臂張開；胡桃在 d1，手在末端 d2 向兩臂施力。"""
    t = W[L]
    s = PIC
    a = math.radians(angle / 2)
    Lr = 6.0
    xe, ye = Lr * math.cos(a), Lr * math.sin(a)
    s += r'\draw[line width=3pt] (0,0) -- (%.3f,%.3f); \draw[line width=3pt] (0,0) -- (%.3f,%.3f);' % (xe, ye, xe, -ye)
    s += r'\draw[thick,fill=white] (0,0) circle (0.12); \node[left,inner sep=4pt] at (0,0) {O};'
    xn = 1.6
    yn = xn * math.tan(a)
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,0) ellipse (%.3f and %.3f);' % (xn, 0.3, max(yn - 0.06, 0.12))
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f); \node[above,inner sep=1pt] at (%.3f,%.3f) {%s};' % (xn, 0.1, xn - 0.4, 0.9, xn - 0.4, 0.9, t['nut'])
    yt = (xe - 0.2) * math.tan(a)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,above,inner sep=2pt] {%s};' % (xe - 0.2, yt + 1.2, xe - 0.2, yt + 0.1, Flab)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,below,inner sep=2pt] {%s};' % (xe - 0.2, -yt - 1.2, xe - 0.2, -yt - 0.1, Flab)
    s += r'\draw[gray,dashed] (0,-0.2) -- (0,-1.9) (%.3f,-0.2) -- (%.3f,-2.5) (%.3f,%.3f) -- (%.3f,-3.2);' % (xn, xn, xe - 0.2, -yt - 1.6, xe - 0.2)
    s = s.replace('(0,-0.2) -- (0,-1.9)', '(0,-0.2) -- (0,-3.2)')
    s += dimh(0, xn, -2.4, d1) + dimh(0, xe - 0.2, -3.05, d2)
    return s + END


def mobile2(L, labs):
    """兩層吊飾。labs: dict a,b（上桿左右長度），c,d（下桿左右長度），m1,m2（下桿兩端）、M（上桿右端）。"""
    s = PIC
    s += hatch_h(1.6, 3.6, 3.7, up=True)
    s += r'\draw (2.6,3.7) -- (2.6,2.0); \node[right,inner sep=2pt] at (2.6,3.1) {X};'
    s += rodbar(0, 5.6, 2.0, 0.1)
    s += dimh(0, 2.6, 2.45, labs['a'], 'above') + dimh(2.6, 5.6, 2.45, labs['b'], 'above')
    s += hang(5.6, 1.95, 0.7, labs['M'])
    s += r'\draw (0,1.95) -- (0,0.6); \node[right,inner sep=2pt] at (0,1.1) {Y};'
    s += rodbar(-1.6, 2.4, 0.6, 0.1)
    s += dimh(-1.6, 0, 0.05, labs['c'], 'below') if False else ''
    s += hang(-1.6, 0.55, 0.6, labs['m1']) + hang(2.4, 0.55, 0.6, labs['m2'])
    s += r'\draw[gray,dashed] (-1.6,-0.75) -- (-1.6,-1.25) (0,0.55) -- (0,-1.25) (2.4,-0.75) -- (2.4,-1.25);'
    s += dimh(-1.6, 0, -1.15, labs['c']) + dimh(0, 2.4, -1.15, labs['d'])
    return s + END


def shadoof(L, d1, d2, Wlab, Clab):
    """桔槔：木柱頂支點 O；左端掛水桶，右端綁石塊（作平衡重）。"""
    t = W[L]
    s = PIC + hatch_h(-0.6, 7.6, -3.1)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (3.85,-3.1) rectangle (4.15,-0.2);'
    s += r'\node[right,inner sep=3pt] at (4.15,-1.6) {%s};' % t['post']
    s += rodbar(0, 7.0, 0, 0.14)
    s += r'\draw[thick,fill=white] (4.0,0) circle (0.09); \node[above,inner sep=4pt] at (4.0,0.07) {O};'
    s += r'\draw (0.2,-0.07) -- (0.2,-1.2);'
    s += r'\draw[thick,fill=gray!20] (-0.15,-1.2) -- (0.55,-1.2) -- (0.45,-1.9) -- (-0.05,-1.9) -- cycle;'
    s += r'\node[left,inner sep=3pt] at (-0.15,-1.55) {%s};' % t['bucket']
    s += r'\draw[->,very thick] (0.2,-1.9) -- (0.2,-2.5) node[right,inner sep=2pt] {%s};' % Wlab
    s += r'\filldraw[fill=gray!50,draw=black] (6.55,0.07) rectangle (7.0,0.55);'
    s += r'\draw[->,very thick] (6.78,0.55) -- (6.78,-0.75) node[below,inner sep=2pt] {%s};' % Clab
    s += dimh(0.2, 4.0, 0.85, d1, 'above') + dimh(4.0, 6.78, 0.85, d2, 'above')
    return s + END


def foot(L, d1, d2, Flab, Rlab):
    """踮腳示意：腳簡化為桿，O 為腳趾着地點；踝關節向下的力在 d1；腳跟的阿基里斯腱向上拉力在 d2。"""
    t = W[L]
    s = PIC + hatch_h(-0.8, 5.0, -0.25)
    s += r'\draw[line width=3pt] (0,0) -- (4.2,0.9);'
    s += r'\draw[thick,fill=white] (0,0) circle (0.1); \node[below left,inner sep=2pt] at (-0.05,-0.3) {O};'
    s += r'\node[above left,inner sep=2pt] at (0,0.1) {%s};' % t['toes']
    xa = 2.6
    ya = xa * 0.9 / 4.2
    s += r'\fill (%.3f,%.3f) circle (1.8pt); \draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, ya, xa, ya + 1.5, xa, ya + 0.1)
    s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xa, ya + 1.5, Rlab)
    s += r'\draw[->,very thick] (4.2,0.9) -- (4.2,2.6) node[above,inner sep=2pt] {%s};' % Flab
    s += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,-1.0) (4.2,0.85) -- (4.2,-1.0) (0,-0.6) -- (0,-1.0);' % (xa, ya - 0.05, xa)
    s += r'\draw[gray,dashed] (0,-0.1) -- (0,-0.3);'
    s += dimh(0, xa, -0.95, d1) + dimh(0, 4.2, -1.6, d2)
    s += r'\node[right,inner sep=3pt,font=\footnotesize] at (4.2,0.6) {%s};' % t['heel']
    return s + END


def opener(L, d1, d2, Flab):
    """開瓶器示意：A 為支點（壓着瓶蓋頂），B 鉤住瓶蓋邊（距 A d1），手在 C（距 A d2）向上拉。"""
    t = W[L]
    s = PIC
    s += r'\filldraw[fill=gray!10,draw=black,thick] (-0.9,-2.0) -- (-0.9,-0.6) -- (-0.55,-0.15) -- (0.55,-0.15) -- (0.9,-0.6) -- (0.9,-2.0);'
    s += r'\filldraw[fill=gray!40,draw=black] (-0.6,-0.15) rectangle (0.6,0.0);'
    s += r'\node[left,inner sep=3pt] at (-0.6,-0.1) {%s};' % t['cap']
    s += rodbar(-0.55, 5.6, 0.12, 0.16)
    s += r'\fill (-0.45,0.04) circle (1.8pt); \node[above left,inner sep=1pt] at (-0.45,0.2) {A};'
    s += r'\fill (0.55,0.04) circle (1.8pt); \node[above,inner sep=2pt] at (0.55,0.2) {B};'
    s += r'\fill (5.4,0.12) circle (1.8pt); \node[below,inner sep=3pt] at (5.4,0.04) {C};'
    s += r'\draw[->,very thick] (5.4,0.2) -- (5.4,1.5) node[above,inner sep=2pt] {%s};' % Flab
    s += r'\draw[gray,dashed] (-0.45,0.2) -- (-0.45,1.1) (0.55,0.2) -- (0.55,1.1) (5.4,1.55) -- (5.4,1.55);'
    s += dimh(-0.45, 0.55, 0.95, d1, 'above')
    s += r'\draw[gray,dashed] (-0.45,-0.2) -- (-0.45,-2.5) (5.4,-0.0) -- (5.4,-2.5);'
    s += dimh(-0.45, 5.4, -2.4, d2)
    return s + END


def scissors(L, d1, d2, Flab, objlab):
    """剪刀／鉗子示意（俯視）：樞軸 O 在中間；物件在左方 d1；手在右方 d2。"""
    t = W[L]
    s = PIC
    s += r'\draw[line width=2.6pt] (-2.6,0.32) -- (0,0) -- (4.0,-0.55); \draw[line width=2.6pt] (-2.6,-0.32) -- (0,0) -- (4.0,0.55);'
    s += r'\draw[thick] (4.35,0.75) circle (0.35) (4.35,-0.75) circle (0.35);'
    s += r'\draw[thick,fill=white] (0,0) circle (0.12); \node[above,inner sep=5pt] at (0,0.05) {O};'
    xo = -1.6
    s += r'\filldraw[fill=gray!40,draw=black] (%.2f,-0.25) rectangle (%.2f,0.25);' % (xo - 0.08, xo + 0.08)
    s += r'\node[above,inner sep=2pt] at (%.2f,0.6) {%s};' % (xo, objlab)
    s += r'\draw[->,very thick] (3.8,1.75) -- (3.8,0.58) node[pos=0,above,inner sep=2pt] {%s};' % Flab
    s += r'\draw[->,very thick] (3.8,-1.75) -- (3.8,-0.58) node[pos=0,below,inner sep=2pt] {%s};' % Flab
    s += r'\draw[gray,dashed] (%.2f,-0.3) -- (%.2f,-2.4) (0,-0.2) -- (0,-2.4) (3.8,-2.2) -- (3.8,-2.4);' % (xo, xo)
    s += dimh(xo, 0, -2.3, d1) + dimh(0, 3.8, -2.3, d2)
    return s + END


def tongs(L, d1, d2, Flab, objlab):
    """夾子示意：鉸鏈 O 在左端；手指在 d1 處按；物件在末端 d2。"""
    t = W[L]
    s = PIC
    s += r'\draw[line width=2.6pt] (0,0) -- (6.0,0.7); \draw[line width=2.6pt] (0,0) -- (6.0,-0.7);'
    s += r'\draw[thick,fill=white] (0,0) circle (0.12); \node[left,inner sep=4pt] at (0,0) {O};'
    x1 = 2.2
    y1 = x1 * 0.7 / 6.0
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,above,inner sep=2pt] {%s};' % (x1, y1 + 1.2, x1, y1 + 0.08, Flab)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,below,inner sep=2pt] {%s};' % (x1, -y1 - 1.2, x1, -y1 - 0.08, Flab)
    s += r'\filldraw[fill=gray!25,draw=black] (5.7,-0.6) rectangle (6.3,0.6);'
    s += r'\node[right,inner sep=3pt] at (6.3,0) {%s};' % objlab
    s += r'\draw[gray,dashed] (0,-0.2) -- (0,-3.0) (%.3f,-1.95) -- (%.3f,-2.45) (6.0,-0.65) -- (6.0,-3.0);' % (x1, x1)
    s += dimh(0, x1, -2.35, d1) + dimh(0, 6.0, -2.95, d2)
    return s + END


def handlever(L, d1, d2, Flab, Rlab, olab='O'):
    """一端轉軸的槓桿（如煞車手掣、壓罐器）：O 在左，阻力在 d1（向下或向上），手在 d2 向下按。"""
    s = PIC + rodbar(0, 6.0, 0, 0.16)
    s += r'\draw[thick,fill=white] (0,0) circle (0.1); \node[left,inner sep=4pt] at (0,0) {%s};' % olab
    s += r'\draw[->,very thick] (1.4,-1.3) -- (1.4,-0.08) node[pos=0,below,inner sep=2pt] {%s};' % Rlab
    s += r'\draw[->,very thick] (5.8,1.4) -- (5.8,0.08) node[pos=0,above,inner sep=2pt] {%s};' % Flab
    s += r'\draw[gray,dashed] (0,0.15) -- (0,1.2) (1.4,0.1) -- (1.4,1.2) (5.8,1.4) -- (5.8,1.6);'
    s += dimh(0, 1.4, 0.95, d1, 'above')
    s += r'\draw[gray,dashed] (0,-0.15) -- (0,-2.0) (5.8,-0.1) -- (5.8,-2.0);'
    s += dimh(0, 5.8, -1.9, d2)
    return s + END


def pole(L, d1, d2, W1, W2):
    """扁擔：肩膊 S 為支點；前籮在左（距 S d1），後籮在右（距 S d2）。"""
    t = W[L]
    s = PIC + rodbar(0, 7.0, 0, 0.12)
    xs = 3.0
    s += r'\filldraw[fill=gray!25,draw=black] (%.2f,-0.06) arc[start angle=0,end angle=-180,x radius=0.35,y radius=0.3] -- cycle;' % (xs + 0.35)
    s += r'\node[below,inner sep=3pt] at (%.2f,-0.36) {S（%s）};' % (xs, t['shoulder']) if L == 'zh' else r'\node[below,inner sep=3pt] at (%.2f,-0.36) {S (%s)};' % (xs, t['shoulder'])
    for x, lb in ((0.3, W1), (6.7, W2)):
        s += r'\draw (%.2f,-0.06) -- (%.2f,-0.9) (%.2f,-0.9) -- (%.2f,-1.4) (%.2f,-0.9) -- (%.2f,-1.4);' % (x, x, x, x - 0.45, x, x + 0.45)
        s += r'\draw[thick,fill=gray!20] (%.2f,-1.4) -- (%.2f,-1.4) -- (%.2f,-2.1) -- (%.2f,-2.1) -- cycle;' % (x - 0.5, x + 0.5, x + 0.38, x - 0.38)
        s += r'\node[font=\footnotesize] at (%.2f,-1.75) {%s};' % (x, lb)
    s += dimh(0.3, xs, 0.45, d1, 'above') + dimh(xs, 6.7, 0.45, d2, 'above')
    return s + END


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
# =====================================================================
# MC 50 題
# =====================================================================

# mc1 易：輕蹺蹺板求距離
W1, d1, W2 = 320, 1.8, 480
d2 = W1 * d1 / W2
Q.append(mc(1,
    r'一塊輕蹺蹺板在中點以支點承托。一名重 320 N 的小孩坐在支點左面 1.8 m 處。一名重 480 N 的小孩應坐在支點右面多遠處，蹺蹺板才能保持水平平衡？',
    r'A light see-saw is supported at its mid-point by a pivot. A child of weight 320 N sits 1.8 m to the left of the pivot. How far to the right of the pivot should a child of weight 480 N sit so that the see-saw balances horizontally?',
    M_(d2, 2), [M_(W2 * d1 / W1, 2), M_(d1, 2), M_(d1 * W1 / (W1 + W2), 2)], 'B',
    r'順時針力矩 = 逆時針力矩：$480d=320\times1.8$，$d=%s$ m。2.7 m：把兩個重量的比倒轉；1.8 m：以為距離相同；0.72 m：誤用總重量。' % sf(d2, 2),
    r'Clockwise moment = anticlockwise moment: $480d=320\times1.8$, $d=%s$ m. 2.7 m: weight ratio inverted; 1.8 m: assumed equal distances; 0.72 m: total weight wrongly used.' % sf(d2, 2),
    **figs(lambda L: lev(0, 8, 4, 'tri', [('b', 1.0, '320 N', 0.9), ('b', 6.0, '480 N', 0.9)],
                         [(1.0, 4.0, '1.8 m', -0.95), (4.0, 6.0, '$d$', -0.95)], plab=W[L]['pivot']))))

# mc2 易：力矩原理的敘述
Q.append(mc(1,
    r'一枝桿在幾個力作用下保持平衡。根據力矩原理，以下哪一項必定正確？',
    r'A rod is in equilibrium under the action of several forces. According to the principle of moments, which of the following must be true?',
    ('對任何一點，順時針力矩之和等於逆時針力矩之和。', 'About any point, the sum of clockwise moments equals the sum of anticlockwise moments.'),
    [('支點兩邊的力的大小之和相等。', 'The sums of the magnitudes of the forces on the two sides of the pivot are equal.'),
     ('支點兩邊的力與支點的距離相等。', 'The forces on the two sides of the pivot are at equal distances from the pivot.'),
     ('只有對支點而言，順時針力矩之和才等於逆時針力矩之和。', 'The sum of clockwise moments equals the sum of anticlockwise moments only about the pivot.')], 'C',
    r'力矩原理：物體平衡時，對任何一點，順時針力矩之和等於逆時針力矩之和。兩邊的力或距離不一定相等；而且不限於對支點取力矩。',
    r'Principle of moments: for a body in equilibrium, the sum of clockwise moments about any point equals the sum of anticlockwise moments about that point. The forces or distances on the two sides need not be equal, and the point need not be the pivot.'))

# mc3 易：輕桿中點支點
F1, a1, b2 = 6.0, 0.25, 0.15
F2 = F1 * a1 / b2
Q.append(mc(1,
    r'一枝輕桿以支點 O 承托。一個 6.0 N 的重物掛在 O 左面 25 cm 處，另一個重量 $W$ 的重物掛在 O 右面 15 cm 處，桿保持水平，如圖所示。$W$ 是多少？',
    r'A light rod is supported by a pivot O. A load of 6.0 N hangs 25 cm to the left of O and another load of weight $W$ hangs 15 cm to the right of O. The rod stays horizontal as shown. What is $W$?',
    N(F2, 2), [N(F1 * b2 / a1, 2), N(F1, 2), N(F1 * a1, 2)], 'D',
    r'$W\times0.15=6.0\times0.25$，$W=%s$ N。3.6 N：距離比倒轉；6.0 N：以為兩邊重量相等；1.5 N：只計算了 6.0 N 的力矩，沒有除以力臂。' % sf(F2, 2),
    r'$W\times0.15=6.0\times0.25$, $W=%s$ N. 3.6 N: distance ratio inverted; 6.0 N: assumed equal loads; 1.5 N: moment of the 6.0 N load taken as the answer.' % sf(F2, 2),
    **figs(lambda L: lev(0, 7, 3.5, 'tri', [('m', 1.0, 0.6, '6.0 N', 0.8), ('m', 5.0, 0.6, '$W$', 0.7)],
                         [(1.0, 3.5, '25 cm', -1.95), (3.5, 5.0, '15 cm', -1.95)], plab='O'))))

# mc4 易：均勻米尺以 50 cm 承托
w1, x1, w2 = 0.40, 20, 0.60
dx = w1 * (50 - x1) / w2
xa = 50 + dx
Q.append(mc(1,
    r'一把均勻米尺以 50 cm 刻度處的支點承托。一個 0.40 N 的砝碼掛在 20 cm 刻度處。一個 0.60 N 的砝碼應掛在哪個刻度，米尺才保持水平？',
    r'A uniform metre rule is supported by a pivot at the 50 cm mark. A 0.40 N mass hangs at the 20 cm mark. At which mark should a 0.60 N mass be hung so that the rule stays horizontal?',
    '%d cm' % round(xa), ['%d cm' % round(50 + (50 - x1) * w2 / w1), '30 cm', '80 cm'], 'A',
    r'米尺的重量作用於 50 cm（支點），力矩為零。$0.60d=0.40\times(50-20)$，$d=%d$ cm，所以掛在 $50+%d=%d$ cm。95 cm：比例倒轉；30 cm：把距離當作刻度讀數；80 cm：以為距離相同。' % (round(dx), round(dx), round(xa)),
    r'The weight of the rule acts at 50 cm (the pivot) and has no moment. $0.60d=0.40\times(50-20)$, $d=%d$ cm, so hang it at $50+%d=%d$ cm. 95 cm: ratio inverted; 30 cm: the distance taken as the reading; 80 cm: equal distances assumed.' % (round(dx), round(dx), round(xa))))

# mc5 易：撬棍
Wr, dl, Ltot = 900, 0.15, 1.50
F = Wr * dl / (Ltot - dl)
Q.append(mc(1,
    r'一名工人用一枝長 1.50 m 的輕撬棍撬起一塊石頭。支點離撬棍與石頭接觸的一端 0.15 m，石頭對撬棍施加 900 N 的向下的力。工人在撬棍另一端施加豎直向下的力，最少要多大才可撬起石頭？',
    r'A worker uses a light crowbar of length 1.50 m to lift a rock. The pivot is 0.15 m from the end touching the rock, and the rock exerts a downward force of 900 N on the crowbar. What is the minimum vertical downward force the worker must apply at the other end?',
    N(F), [N(Wr * dl / Ltot, 3), N(Wr * (Ltot - dl) / dl, 3), N(Wr - Wr * dl / (Ltot - dl), 3)], 'C',
    r'工人的力臂 $=1.50-0.15=1.35$ m。$F\times1.35=900\times0.15$，$F=%s$ N。90.0 N：把整枝撬棍的長度當作力臂；8100 N：比例倒轉；800 N：誤把兩個力相減。' % sf(F, 3),
    r'The worker’s moment arm $=1.50-0.15=1.35$ m. $F\times1.35=900\times0.15$, $F=%s$ N. 90.0 N: the whole length used as the arm; 8100 N: ratio inverted; 800 N: forces subtracted.' % sf(F, 3)))

# mc6 易：開瓶器 判斷題
Q.append(mc(1,
    r'一名學生用開瓶器打開汽水瓶蓋，開瓶器繞壓在瓶蓋頂的一點轉動。以下哪些做法可以令開瓶所需的力減少？\par(1)\ 手握在手柄上離轉動點較遠的位置。\par(2)\ 改用手柄較長的開瓶器。\par(3)\ 手握在手柄上較接近轉動點的位置。',
    r'A student opens the cap of a soft-drink bottle with a bottle opener. The opener turns about a point pressing on the top of the cap. Which of the following can reduce the force needed?\par(1)\ Holding the handle at a point farther from the turning point.\par(2)\ Using an opener with a longer handle.\par(3)\ Holding the handle at a point nearer to the turning point.',
    st('12'), [st('1'), st('3'), st('23')], 'D',
    r'所需力矩固定（由瓶蓋決定）。力臂愈大，所需的力愈小，所以 (1)、(2) 正確；(3) 減小力臂，所需的力反而增大。',
    r'The moment needed is fixed by the cap. A larger moment arm means a smaller force, so (1) and (2) are correct; (3) reduces the arm and increases the force needed.'))

# mc7 中：兩小孩同一邊
m1, r1, m2, r2, m3 = 25, 1.6, 15, 0.8, 35
d3 = (m1 * r1 + m2 * r2) / m3
Q.append(mc(2,
    r'一塊輕蹺蹺板在中點以支點承托。質量 25 kg 的小孩坐在支點左面 1.6 m 處，質量 15 kg 的小孩坐在支點左面 0.80 m 處。質量 35 kg 的小孩應坐在支點右面多遠處，蹺蹺板才保持平衡？',
    r'A light see-saw is supported at its mid-point by a pivot. A 25 kg child sits 1.6 m to the left of the pivot and a 15 kg child sits 0.80 m to the left of the pivot. How far to the right of the pivot should a 35 kg child sit to balance the see-saw?',
    M_(d3), [M_((m1 + m2) * (r1 + r2) / m3), M_(m1 * r1 / m3), M_((m1 + m2) * r1 / m3)], 'A',
    r'$35d=25\times1.6+15\times0.80=52$，$d=%s$ m（$g$ 兩邊約去）。2.74 m：把質量相加及距離相加後才相乘；1.14 m：漏了 15 kg 的小孩；1.83 m：把兩名小孩都當作在 1.6 m 處。' % sf(d3),
    r'$35d=25\times1.6+15\times0.80=52$, $d=%s$ m ($g$ cancels). 2.74 m: masses added and distances added before multiplying; 1.14 m: the 15 kg child ignored; 1.83 m: both children taken at 1.6 m.' % sf(d3),
    **figs(lambda L: lev(0, 8.4, 4.2, 'tri', [('b', 0.9, '25 kg', 0.9), ('b', 2.3, '15 kg', 0.9), ('b', 6.3, '35 kg', 0.9)],
                         [(0.9, 4.2, '1.6 m', -0.95), (2.3, 4.2, '0.80 m', -1.6), (4.2, 6.3, '$d$', -0.95)], plab=W[L]['pivot']))))

# mc8 中：桿秤讀數
a, mcp, x = 5.0, 0.25, 32
m = mcp * x / a
Q.append(mc(2,
    r'一把桿秤以繩在 P 點吊起。秤盤掛在 P 點左面 5.0 cm 處，0.25 kg 的秤砣可在 P 點右面沿秤桿移動。秤盤空着時，秤砣在 P 點秤桿剛好水平（即秤桿與秤盤的重量對 P 的合力矩為零）。秤盤放了一件貨物後，秤砣要移到 P 點右面 32 cm 處，秤桿才再次水平。貨物的質量是多少？',
    r'A steelyard is hung by a string at point P. The pan hangs 5.0 cm to the left of P, and a 0.25 kg counterpoise can slide along the beam to the right of P. With the pan empty, the beam is horizontal when the counterpoise is at P (i.e. the weights of the beam and pan have no net moment about P). With some goods on the pan, the counterpoise must be moved to 32 cm to the right of P to make the beam horizontal again. What is the mass of the goods?',
    sf(m, 2) + ' kg', [sf(mcp * a / x, 2) + ' kg', sf(mcp * (x - a) / a, 2) + ' kg', sf(mcp * x / 10, 2) + ' kg'], 'B',
    r'$m g\times5.0=0.25g\times32$，$m=%s$ kg。0.039 kg：比例倒轉；1.4 kg：誤用 $32-5.0$ 作力臂；0.80 kg：除錯了數。' % sf(m, 2),
    r'$m g\times5.0=0.25g\times32$, $m=%s$ kg. 0.039 kg: ratio inverted; 1.4 kg: $32-5.0$ used as the arm; 0.80 kg: wrong divisor.' % sf(m, 2),
    **figs(lambda L: steelyard(L, '5.0 cm', '32 cm', W[L]['cp'] + ' 0.25 kg', W[L]['pan']))))

# mc9 中：胡桃鉗
F, d1, d2 = 30, 2.5, 15
R = F * d2 / d1
Q.append(mc(2,
    r'一個胡桃鉗由兩枝在 O 點以鉸鏈相連的輕臂組成。一顆胡桃放在兩臂之間，離 O 點 2.5 cm。一名學生在兩臂末端（離 O 點 15 cm）各施加一個 30 N 的力，力與臂垂直，如圖所示。每枝臂對胡桃施加的力是多少？',
    r'A nutcracker consists of two light arms hinged at O. A nut is placed between the arms 2.5 cm from O. A student applies a force of 30 N perpendicular to each arm at its end, 15 cm from O, as shown. What is the force exerted on the nut by each arm?',
    N(R, 3), [N(F * d1 / d2, 2), N(F * (d2 - d1) / d1, 3), N(2 * R, 3)], 'C',
    r'對 O 取力矩（考慮一枝臂）：$R\times2.5=30\times15$，$R=%s$ N。5.0 N：比例倒轉；150 N：誤用 $15-2.5$ 作力臂；360 N：把兩枝臂的力相加。' % sf(R, 3),
    r'Taking moments about O for one arm: $R\times2.5=30\times15$, $R=%s$ N. 5.0 N: ratio inverted; 150 N: $15-2.5$ used as the arm; 360 N: forces on both arms added.' % sf(R, 3),
    **figs(lambda L: nutcracker(L, '2.5 cm', '15 cm', '30 N'))))

# mc10 中：前臂
mb, dm, dl = 3.0, 4.0, 32
Fm = mb * g * dl / dm
Q.append(mc(2,
    r'一名學生手持一個 3.0 kg 的啞鈴，前臂保持水平，上臂豎直。前臂可當作以肘關節 O 為支點的輕桿：二頭肌在離 O 點 4.0 cm 處豎直向上拉前臂，啞鈴在離 O 點 32 cm 處。二頭肌的拉力是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A student holds a 3.0 kg dumbbell with the forearm horizontal and the upper arm vertical. The forearm can be treated as a light rod pivoted at the elbow O: the biceps pulls the forearm vertically upwards at 4.0 cm from O, and the dumbbell is 32 cm from O. What is the pull of the biceps? (Take $g=9.81$ m s$^{-2}$.)',
    N(Fm), [N(mb * g, 3), N(mb * dl / dm, 2), N(mb * g * dm / dl, 3)], 'D',
    r'$F\times0.040=3.0\times9.81\times0.32$，$F=%s$ N。29.4 N：只計算了啞鈴的重量；24 N：漏乘 $g$；3.68 N：比例倒轉。' % sf(Fm, 3),
    r'$F\times0.040=3.0\times9.81\times0.32$, $F=%s$ N. 29.4 N: just the weight of the dumbbell; 24 N: $g$ omitted; 3.68 N: ratio inverted.' % sf(Fm, 3),
    **figs(lambda L: forearm(L, '4.0 cm', '32 cm', '$F$', '', ballab='3.0 kg'))))

# mc11 中：手推車
Wl, d1, d2 = 600, 0.35, 1.40
F = Wl * d1 / d2
Q.append(mc(2,
    r'一架輕手推車載着貨物，貨物的總重量為 600 N，其作用線與車輪輪軸 O 的水平距離為 0.35 m。工人在把手末端施加一個豎直向上的力 $F$ 把車抬起，把手末端與 O 的水平距離為 1.40 m，如圖所示。$F$ 是多少？',
    r'A light wheelbarrow carries a load of total weight 600 N whose line of action is 0.35 m horizontally from the axle O. A worker lifts the handles with a vertical upward force $F$ at the end, 1.40 m horizontally from O, as shown. What is $F$?',
    N(F), [N(Wl * d1 / (d2 - d1)), N(Wl - Wl * d1 / d2), N(Wl * d2 / d1)], 'A',
    r'對 O 取力矩：$F\times1.40=600\times0.35$，$F=%s$ N。200 N：誤用 $1.40-0.35$ 作力臂；450 N：把車輪的支持力當作答案；2400 N：比例倒轉。' % sf(F, 3),
    r'Moments about O: $F\times1.40=600\times0.35$, $F=%s$ N. 200 N: $1.40-0.35$ used as the arm; 450 N: the force at the wheel; 2400 N: ratio inverted.' % sf(F, 3),
    **figs(lambda L: wheelbarrow(L, '0.35 m', '1.40 m', '$F$', '600 N'))))

# mc12 中：吊飾單桿
mL, a, b = 0.12, 20, 30
mR = mL * a / b
Q.append(mc(2,
    r'一個吊飾由一枝輕桿及兩件裝飾物組成。輕桿以一條繩在 X 點吊起，0.12 kg 的裝飾物掛在 X 點左面 20 cm 的左端，另一件裝飾物掛在 X 點右面 30 cm 的右端，桿保持水平。右端裝飾物的質量是多少？',
    r'A mobile consists of a light rod and two ornaments. The rod is hung by a string at X. A 0.12 kg ornament hangs at the left end, 20 cm from X, and another ornament hangs at the right end, 30 cm from X. The rod is horizontal. What is the mass of the ornament at the right end?',
    sf(mR, 2) + ' kg', [sf(mL * b / a, 2) + ' kg', sf(mL * a / (a + b), 2) + ' kg', '0.12 kg'], 'B',
    r'$m\times30=0.12\times20$，$m=%s$ kg。0.18 kg：比例倒轉；0.048 kg：誤用桿的總長 50 cm；0.12 kg：以為兩邊質量相同。' % sf(mR, 2),
    r'$m\times30=0.12\times20$, $m=%s$ kg. 0.18 kg: ratio inverted; 0.048 kg: total length 50 cm used; 0.12 kg: equal masses assumed.' % sf(mR, 2)))

# mc13 中：夾子（第三類）
F, d1, d2 = 12, 4.0, 12
R = F * d1 / d2
Q.append(mc(2,
    r'一個輕夾子的兩臂在 O 點以鉸鏈相連。一名學生用手指在離 O 點 4.0 cm 處向每枝臂施加 12 N 的力，力與臂垂直，夾子末端離 O 點 12 cm，夾着一塊冰塊，如圖所示。每枝臂對冰塊施加的力是多少？',
    r'A light pair of tongs has two arms hinged at O. A student presses each arm with a force of 12 N perpendicular to the arm at 4.0 cm from O. The tips, 12 cm from O, grip an ice cube, as shown. What is the force exerted on the ice cube by each arm?',
    N(F * d1 / d2, 2), [N(F * d2 / d1, 2), N(F * d1 / (d2 - d1), 2), N(F, 2)], 'C',
    r'對 O 取力矩：$R\times12=12\times4.0$，$R=%s$ N。夾子的施力點比阻力點更接近支點，所以夾着冰塊的力比手指的力小。36 N：比例倒轉；6.0 N：誤用 $12-4.0$ 作力臂。' % sf(R, 2),
    r'Moments about O: $R\times12=12\times4.0$, $R=%s$ N. The effort is nearer the hinge than the load, so the gripping force is smaller than the finger force. 36 N: ratio inverted; 6.0 N: $12-4.0$ used as the arm.' % sf(R, 2),
    **figs(lambda L: tongs(L, '4.0 cm', '12 cm', '12 N', W[L]['ice']))))

# mc14 中：桔槔
Wb, d1, d2 = 150, 2.4, 0.90
C = Wb * d1 / d2
Q.append(mc(2,
    r'桔槔是一種古代汲水工具：一枝輕木桿放在木柱頂的支點 O 上，一端掛着水桶，另一端綁着石塊作平衡重。盛滿水的水桶重 150 N，懸掛點離 O 點 2.4 m；石塊離 O 點 0.90 m。若木桿在水桶盛滿水時剛好平衡，石塊的重量是多少？',
    r'A shadoof is an ancient device for lifting water: a light wooden pole rests on a pivot O at the top of a post, with a bucket hung at one end and a stone tied to the other end as a counterweight. The bucket full of water weighs 150 N and hangs 2.4 m from O; the stone is 0.90 m from O. If the pole just balances when the bucket is full, what is the weight of the stone?',
    N(C), [N(Wb * d2 / d1), N(Wb * (d1 + d2) / d2), N(Wb * d1 * d2, 3)], 'D',
    r'$C\times0.90=150\times2.4$，$C=%s$ N。56.3 N：比例倒轉；550 N：誤用 $2.4+0.90$ 作力臂；324 N：把三個數相乘。' % sf(C, 3),
    r'$C\times0.90=150\times2.4$, $C=%s$ N. 56.3 N: ratio inverted; 550 N: $2.4+0.90$ used as the arm; 324 N: three numbers multiplied.' % sf(C, 3),
    **figs(lambda L: shadoof(L, '2.4 m', '0.90 m', '150 N', '$C$'))))

# mc15 難：不等臂天平
ml, al, ar = 500, 21.0, 20.0
mt = ml * ar / al
Q.append(mc(3,
    r'一個天平的橫樑是輕桿，但兩臂不等長：左秤盤掛在支點左面 21.0 cm，右秤盤掛在支點右面 20.0 cm（秤盤的質量可忽略不計）。一件貨物放在左秤盤，右秤盤要放 500 g 的砝碼，橫樑才保持水平。貨物的真正質量是多少？',
    r'The beam of a balance is a light rod, but its arms are unequal: the left pan hangs 21.0 cm to the left of the pivot and the right pan hangs 20.0 cm to the right (the masses of the pans are negligible). Goods are placed on the left pan and 500 g of standard masses on the right pan keep the beam horizontal. What is the true mass of the goods?',
    '%s g' % sf(mt), ['%s g' % sf(ml * al / ar), '500 g', '%s g' % sf(ml - (al - ar) * 10, 3)], 'A',
    r'對支點取力矩：$m\times21.0=500\times20.0$，$m=%s$ g。525 g：比例倒轉；500 g：忽略臂不等長；490 g：把臂長差當作質量差。' % sf(mt),
    r'Taking moments about the pivot: $m\times21.0=500\times20.0$, $m=%s$ g. 525 g: ratio inverted; 500 g: unequal arms ignored; 490 g: the arm difference treated as a mass difference.' % sf(mt)))
# mc16 易：力矩原理應用（給力矩值）
Ma, Mb, F = 12, 6.0, 40
d = (Ma + Mb) / F
Q.append(mc(1,
    r'一枝桿在三個力作用下保持平衡。對支點而言，其中兩個力分別產生 12 N m 及 6.0 N m 的逆時針力矩；第三個力的大小是 40 N，產生順時針力矩。第三個力與支點的垂直距離是多少？',
    r'A rod is in equilibrium under three forces. About the pivot, two of the forces produce anticlockwise moments of 12 N m and 6.0 N m; the third force has magnitude 40 N and produces a clockwise moment. What is the perpendicular distance of the third force from the pivot?',
    M_(d, 2), [M_((Ma - Mb) / F, 2), M_(F / (Ma + Mb), 2), M_(Ma / F, 2)], 'B',
    r'$40d=12+6.0$，$d=%s$ m。0.15 m：把兩個逆時針力矩相減；2.2 m：把 $F$ 除以力矩；0.30 m：漏了 6.0 N m。' % sf(d, 2),
    r'$40d=12+6.0$, $d=%s$ m. 0.15 m: the two anticlockwise moments subtracted; 2.2 m: force divided by moment; 0.30 m: the 6.0 N m moment omitted.' % sf(d, 2)))

# mc17 中：求支點位置
F1, F2, Lr = 30, 50, 1.2
x = F2 * Lr / (F1 + F2)
Q.append(mc(2,
    r'一枝長 1.2 m 的輕桿，左端掛着 30 N 的重物，右端掛着 50 N 的重物。支點應放在離左端多遠處，桿才保持水平？',
    r'A light rod 1.2 m long has a 30 N load hanging at its left end and a 50 N load hanging at its right end. How far from the left end should the pivot be placed so that the rod stays horizontal?',
    M_(x, 2), [M_(F1 * Lr / (F1 + F2), 2), M_(F1 / F2 * Lr, 2), M_(Lr / 2, 2)], 'C',
    r'設支點離左端 $x$：$30x=50(1.2-x)$，$80x=60$，$x=%s$ m（支點較接近較重的一端）。0.45 m：答了支點離右端的距離；0.72 m：直接用重量比乘桿長；0.60 m：以為支點在中點。' % sf(x, 2),
    r'Let the pivot be $x$ from the left end: $30x=50(1.2-x)$, $80x=60$, $x=%s$ m (the pivot is nearer the heavier end). 0.45 m: distance from the right end; 0.72 m: weight ratio times length; 0.60 m: mid-point assumed.' % sf(x, 2),
    **figs(lambda L: lev(0, 7.2, 4.5, 'tri', [('m', 0.1, 0.6, '30 N'), ('m', 7.1, 0.6, '50 N')],
                         [(0.1, 4.5, '$x$', -1.65), (0.1, 7.1, '1.2 m', -2.3)]))))

# mc18 中：同一邊兩重物
Fa, da, Fb, db, dc = 20, 0.40, 10, 0.10, 0.30
Fc = (Fa * da + Fb * db) / dc
Q.append(mc(2,
    r'一枝輕桿以支點 O 承托。20 N 的重物掛在 O 左面 0.40 m 處，10 N 的重物掛在 O 左面 0.10 m 處。O 右面 0.30 m 處要掛多重的物體，桿才保持水平？',
    r'A light rod is supported by a pivot O. A 20 N load hangs 0.40 m to the left of O and a 10 N load hangs 0.10 m to the left of O. What load must hang 0.30 m to the right of O to keep the rod horizontal?',
    N(Fc), [N(Fa * da / dc), N((Fa + Fb) * da / dc), N((Fa * da - Fb * db) / dc)], 'D',
    r'$0.30W=20\times0.40+10\times0.10=9.0$，$W=%s$ N。26.7 N：漏了 10 N 的力矩；40.0 N：把兩個重物都當作在 0.40 m 處；23.3 N：把兩個同方向的力矩相減。' % sf(Fc),
    r'$0.30W=20\times0.40+10\times0.10=9.0$, $W=%s$ N. 26.7 N: the 10 N load ignored; 40.0 N: both loads taken at 0.40 m; 23.3 N: two moments of the same sense subtracted.' % sf(Fc),
    **figs(lambda L: lev(0, 7.0, 4.0, 'tri', [('m', 0.8, 0.6, '20 N'), ('m', 3.2, 0.6, '10 N'), ('m', 6.4, 0.6, '$W$')],
                         [(0.8, 4.0, '0.40 m', -1.95), (3.2, 4.0, '0.10 m', -2.6), (4.0, 6.4, '0.30 m', -1.95)], plab='O'))))

# mc19 易：彈簧秤向上拉
Wl, dl, ds = 12, 0.25, 0.60
T_ = Wl * dl / ds
Q.append(mc(1,
    r'一枝輕桿的左端以轉軸 O 固定，可自由轉動。12 N 的重物掛在離 O 點 0.25 m 處，一個彈簧秤在離 O 點 0.60 m 處豎直向上拉着桿，使桿保持水平，如圖所示。彈簧秤的讀數是多少？',
    r'A light rod is pivoted freely at its left end O. A 12 N load hangs 0.25 m from O, and a spring balance pulls the rod vertically upwards at 0.60 m from O so that the rod stays horizontal, as shown. What is the reading of the spring balance?',
    N(T_, 2), [N(Wl * ds / dl, 2), N(Wl * dl / (ds - dl), 2), N(Wl, 2)], 'A',
    r'對 O 取力矩：$T\times0.60=12\times0.25$，$T=%s$ N。29 N：比例倒轉；8.6 N：誤用 $0.60-0.25$ 作力臂；12 N：以為讀數等於重量。' % sf(T_, 2),
    r'Moments about O: $T\times0.60=12\times0.25$, $T=%s$ N. 29 N: ratio inverted; 8.6 N: $0.60-0.25$ used as the arm; 12 N: reading taken as the load.' % sf(T_, 2),
    **figs(lambda L: lev(0, 6.5, 0, 'pin', [('m', 2.5, 0.6, '12 N'), ('s', 6.0, W[L]['sb'])],
                         [(0, 2.5, '0.25 m', -1.75), (0, 6.0, '0.60 m', -2.4)], plab='O', top=2.2,
                         extra=r'\draw[gray] (0,-0.15) -- (0,-2.5);'))))

# mc20 中：一名小孩移位，另一名要怎樣移
W1, r1, W2 = 300, 2.0, 400
r2 = W1 * r1 / W2
r1n = 1.6
r2n = W1 * r1n / W2
Q.append(mc(2,
    r'一塊輕蹺蹺板在中點以支點承托。重 300 N 的小孩坐在支點左面 2.0 m 處，重 400 N 的小孩坐在支點右面，蹺蹺板平衡。其後 300 N 的小孩移到支點左面 1.6 m 處。400 N 的小孩應怎樣移動，蹺蹺板才再次平衡？',
    r'A light see-saw is supported at its mid-point. A child of weight 300 N sits 2.0 m to the left of the pivot and a child of weight 400 N sits to the right; the see-saw balances. The 300 N child then moves to 1.6 m to the left of the pivot. How should the 400 N child move so that the see-saw balances again?',
    ('向支點移近 %s m' % sf(r2 - r2n, 2), 'move %s m towards the pivot' % sf(r2 - r2n, 2)),
    [('向支點移近 %s m' % sf(r1 - r1n, 2), 'move %s m towards the pivot' % sf(r1 - r1n, 2)),
     ('遠離支點移開 %s m' % sf(r2 - r2n, 2), 'move %s m away from the pivot' % sf(r2 - r2n, 2)),
     ('遠離支點移開 %s m' % sf(r1 - r1n, 2), 'move %s m away from the pivot' % sf(r1 - r1n, 2))], 'B',
    r'原本 $400r=300\times2.0$，$r=1.5$ m；之後 $400r^\prime=300\times1.6$，$r^\prime=1.2$ m。所以要向支點移近 0.30 m。0.40 m：以為兩人移動的距離相同。' ,
    r'Initially $400r=300\times2.0$, $r=1.5$ m; afterwards $400r^\prime=300\times1.6$, $r^\prime=1.2$ m. So move 0.30 m towards the pivot. 0.40 m: assumed both move the same distance.'))

# mc21 難：成人向下按
W1, r1, W2, r2, rF = 250, 2.0, 350, 1.0, 1.5
F = (W1 * r1 - W2 * r2) / rF
Q.append(mc(3,
    r'一塊輕蹺蹺板在中點以支點承托。重 250 N 的小孩坐在支點左面 2.0 m 處，重 350 N 的小孩坐在支點右面 1.0 m 處。一名成人在支點右面 1.5 m 處向下按蹺蹺板，使它保持水平。成人施加的力是多少？',
    r'A light see-saw is supported at its mid-point. A child of weight 250 N sits 2.0 m to the left of the pivot and a child of weight 350 N sits 1.0 m to the right of the pivot. An adult pushes down on the see-saw 1.5 m to the right of the pivot to keep it horizontal. What force does the adult exert?',
    N(F), [N((W1 * r1 + W2 * r2) / rF), N(W1 * r1 - W2 * r2), N((W1 * r1 - W2 * r2) / (r1 + rF), 3)], 'C',
    r'逆時針力矩 $=250\times2.0=500$ N m；順時針力矩 $=350\times1.0+1.5F$。$500=350+1.5F$，$F=%s$ N。567 N：把兩名小孩的力矩相加；150 N：求出力矩差後沒有除以力臂；42.9 N：誤用 $2.0+1.5$ 作力臂。' % sf(F),
    r'Anticlockwise moment $=250\times2.0=500$ N m; clockwise $=350\times1.0+1.5F$. $500=350+1.5F$, $F=%s$ N. 567 N: the children’s moments added; 150 N: the moment difference not divided by the arm; 42.9 N: $2.0+1.5$ used as the arm.' % sf(F)))
# mc22 易：平衡後一人移近支點
Q.append(mc(1,
    r'兩名小孩 P 和 Q 分別坐在一塊輕蹺蹺板支點的左右兩面，蹺蹺板保持水平平衡。其後 P 沿蹺蹺板向支點移近一些，Q 不動。蹺蹺板會怎樣？',
    r'Two children P and Q sit on the left and right of the pivot of a light see-saw, which balances horizontally. P then moves a little towards the pivot while Q stays still. What happens to the see-saw?',
    ('Q 的一邊下降，因為 P 的逆時針力矩減少了。', 'Q’s side goes down because the anticlockwise moment due to P decreases.'),
    [('P 的一邊下降，因為 P 的重量增加了。', 'P’s side goes down because P’s weight increases.'),
     ('保持平衡，因為兩名小孩的重量沒有改變。', 'It stays balanced because the weights of the children do not change.'),
     ('P 的一邊下降，因為 P 的力臂減少了。', 'P’s side goes down because P’s moment arm decreases.')], 'D',
    r'P 在左面產生逆時針力矩 $W_P d_P$。$d_P$ 減小，逆時針力矩減少，比 Q 的順時針力矩小，所以蹺蹺板順時針轉動，Q 的一邊下降。重量不變不代表力矩不變。',
    r'P produces an anticlockwise moment $W_P d_P$ on the left. When $d_P$ decreases this moment becomes smaller than Q’s clockwise moment, so the see-saw turns clockwise and Q’s side goes down. Unchanged weights do not mean unchanged moments.'))

# mc23 中：米尺同一邊有向上的力
w1, x1, w2, x2, xs = 2.0, 10, 1.0, 30, 20
M = w1 * (50 - x1) / 100 + w2 * (50 - x2) / 100
Fs = M / ((50 - xs) / 100)
Q.append(mc(2,
    r'一把均勻米尺以 50 cm 刻度處的支點承托。2.0 N 的重物掛在 10 cm 刻度處，1.0 N 的重物掛在 30 cm 刻度處。一個彈簧秤在 20 cm 刻度處豎直向上拉米尺，使米尺保持水平。彈簧秤的讀數是多少？',
    r'A uniform metre rule is supported by a pivot at the 50 cm mark. A 2.0 N load hangs at the 10 cm mark and a 1.0 N load hangs at the 30 cm mark. A spring balance pulls the rule vertically upwards at the 20 cm mark to keep it horizontal. What is the reading of the spring balance?',
    N(Fs, 2), [N(M / 0.20, 2), N(w1 + w2, 2), N((w1 * 0.40 - w2 * 0.20) / 0.30, 2)], 'A',
    r'米尺重量作用於支點，力矩為零。兩個重物的逆時針力矩 $=2.0\times0.40+1.0\times0.20=1.0$ N m；彈簧秤在支點左面向上拉，產生順時針力矩 $0.30F$。$0.30F=1.0$，$F=%s$ N。5.0 N：把 20 cm 刻度讀數當作力臂；3.0 N：只把重量相加；2.0 N：把兩個同方向的力矩相減。' % sf(Fs, 2),
    r'The rule’s weight acts at the pivot (no moment). Anticlockwise moment of the loads $=2.0\times0.40+1.0\times0.20=1.0$ N m; the upward pull to the left of the pivot gives a clockwise moment $0.30F$. $0.30F=1.0$, $F=%s$ N. 5.0 N: the mark reading used as the arm; 3.0 N: loads simply added; 2.0 N: moments of the same sense subtracted.' % sf(Fs, 2),
    **figs(lambda L: lev(0, 8, 4, 'tri', [('m', 0.8, 0.6, '2.0 N'), ('m', 2.4, 0.6, '1.0 N'), ('s', 1.6, W[L]['sb'])],
                         ruler=[(0, '0'), (0.8, '10'), (1.6, '20'), (2.4, '30'), (4, '50'), (8, '100')], top=2.6))))

# mc24 難：判斷題（向上和向下的力混合）
Q.append(mc(3,
    r'一枝輕桿以支點 O 承托，三個豎直的力作用於桿上：$P=30$ N 向下作用於 O 左面 0.50 m，$Q=10$ N 向上作用於 O 左面 0.20 m，$R$ 向下作用於 O 右面 0.40 m，桿保持水平，如圖所示。以下哪些陳述是正確的？\par(1)\ $Q$ 對 O 產生順時針力矩。\par(2)\ $R=32.5$ N。\par(3)\ 支點對桿的作用力是 52.5 N 向上。',
    r'A light rod is supported by a pivot O. Three vertical forces act on the rod: $P=30$ N downwards at 0.50 m to the left of O, $Q=10$ N upwards at 0.20 m to the left of O, and $R$ downwards at 0.40 m to the right of O. The rod stays horizontal as shown. Which of the following statements are correct?\par(1)\ $Q$ produces a clockwise moment about O.\par(2)\ $R=32.5$ N.\par(3)\ The force from the pivot on the rod is 52.5 N upwards.',
    st('123'), [st('1'), st('12'), st('23')], 'B',
    r'(1) $Q$ 在 O 左面向上推，令桿順時針轉，正確。(2) $30\times0.50=10\times0.20+0.40R$，$R=%s$ N，正確。(3) 合力為零：支點的力 $=30+32.5-10=52.5$ N 向上，正確。' % sf((15 - 2) / 0.40),
    r'(1) $Q$ pushes up to the left of O and tends to turn the rod clockwise: correct. (2) $30\times0.50=10\times0.20+0.40R$, $R=%s$ N: correct. (3) Net force zero: pivot force $=30+32.5-10=52.5$ N upwards: correct.' % sf((15 - 2) / 0.40),
    fig=lev(0, 6.4, 3.2, 'tri', [('d', 0.7, 1.0, '$P$ = 30 N'), ('u', 2.0, 1.0, '$Q$ = 10 N'), ('d', 5.6, 1.0, '$R$')],
            [(0.7, 3.2, '0.50 m', -1.8), (2.0, 3.2, '0.20 m', -2.45), (3.2, 5.6, '0.40 m', -1.8)], plab='O')))

# mc25 中：剪刀
F, d1, d2 = 20, 3.0, 9.0
R = F * d2 / d1
Q.append(mc(2,
    r'一名學生用一把輕剪刀剪紙板。紙板放在離樞軸 O 3.0 cm 處，她的手在離 O 9.0 cm 處向兩枝手柄各施加 20 N 的力，力與手柄垂直。每片刀刃對紙板施加的力是多少？',
    r'A student cuts a piece of card with a light pair of scissors. The card is 3.0 cm from the pivot O, and her hand applies a force of 20 N perpendicular to each handle at 9.0 cm from O. What force does each blade exert on the card?',
    N(R, 2), [N(F * d1 / d2, 2), N(F * (d1 + d2) / d1, 2), N(2 * R, 3)], 'C',
    r'對 O 取力矩：$R\times3.0=20\times9.0$，$R=%s$ N。6.7 N：比例倒轉；80 N：誤用 $3.0+9.0$ 作力臂；120 N：把兩片刀刃的力相加。' % sf(R, 2),
    r'Moments about O: $R\times3.0=20\times9.0$, $R=%s$ N. 6.7 N: ratio inverted; 80 N: $3.0+9.0$ used as the arm; 120 N: forces of both blades added.' % sf(R, 2),
    **figs(lambda L: scissors(L, '3.0 cm', '9.0 cm', '20 N', W[L]['card']))))

# mc26 中：單車煞車手掣
F, d1, d2 = 40, 2.0, 8.0
T_ = F * d2 / d1
Q.append(mc(2,
    r'單車的煞車手掣可當作以 O 為轉軸的輕槓桿。手指在離 O 8.0 cm 處施加 40 N 的力，鋼索在離 O 2.0 cm 處拉着手掣，兩個力都與手掣垂直，如圖所示。手掣保持靜止時，鋼索的張力是多少？',
    r'The brake lever of a bicycle can be treated as a light lever pivoted at O. A finger applies a force of 40 N at 8.0 cm from O and the brake cable pulls the lever at 2.0 cm from O; both forces are perpendicular to the lever, as shown. When the lever is at rest, what is the tension in the cable?',
    N(T_), [N(F * d1 / d2, 2), N(F * (d2 - d1) / d1), N(F * d2, 3)], 'D',
    r'對 O 取力矩：$T\times2.0=40\times8.0$，$T=%s$ N。10 N：比例倒轉；120 N：誤用 $8.0-2.0$ 作力臂；320 N：只計算了手指的力矩，沒有除以力臂。' % sf(T_),
    r'Moments about O: $T\times2.0=40\times8.0$, $T=%s$ N. 10 N: ratio inverted; 120 N: $8.0-2.0$ used as the arm; 320 N: only the moment of the finger force calculated, not divided by the arm.' % sf(T_),
    **figs(lambda L: handlever(L, '2.0 cm', '8.0 cm', '40 N', '$T$'))))

# mc27 難：米尺（計重量）求平衡點
wa, wb, wr = 2.0, 3.0, 1.0
x = (wb * 100 + wr * 50) / (wa + wb + wr)
Q.append(mc(3,
    r'一把重 1.0 N 的均勻米尺，在 0 cm 刻度處掛 2.0 N 的重物，在 100 cm 刻度處掛 3.0 N 的重物。支點應放在哪個刻度，米尺才保持水平？',
    r'A uniform metre rule of weight 1.0 N has a 2.0 N load hung at the 0 cm mark and a 3.0 N load hung at the 100 cm mark. At which mark should the pivot be placed so that the rule stays horizontal?',
    '%s cm' % sf(x), ['60.0 cm', '50.0 cm', '62.5 cm'], 'A',
    r'米尺的重量作用於 50 cm。設支點在 $x$ cm：$2.0x+1.0(x-50)=3.0(100-x)$，$6.0x=350$，$x=%s$ cm。60.0 cm：忽略了米尺的重量；50.0 cm：以為支點在中點；62.5 cm：把米尺重量的力矩方向弄錯（當作與 2.0 N 相反）。' % sf(x),
    r'The weight of the rule acts at 50 cm. Let the pivot be at $x$ cm: $2.0x+1.0(x-50)=3.0(100-x)$, $6.0x=350$, $x=%s$ cm. 60.0 cm: the rule’s weight ignored; 50.0 cm: mid-point assumed; 62.5 cm: wrong sense taken for the rule’s weight.' % sf(x)))

# mc28 難：桿秤判斷題
Q.append(mc(3,
    r'一把桿秤以繩吊在懸點 P，秤盤掛在 P 的一邊，秤砣可在另一邊沿秤桿移動。以下哪些陳述是正確的？\par(1)\ 秤桿上表示相同質量增量的刻度間距相等。\par(2)\ 換一個較重的秤砣，桿秤可量度的最大質量會增加。\par(3)\ 把秤盤的懸掛點移近 P，桿秤可量度的最大質量會減少。',
    r'A steelyard is hung by a string at point P. The pan hangs on one side of P and a counterpoise can slide along the beam on the other side. Which of the following statements are correct?\par(1)\ The marks for equal increments of mass on the beam are equally spaced.\par(2)\ Using a heavier counterpoise increases the maximum mass the steelyard can measure.\par(3)\ Moving the pan’s hanging point nearer to P decreases the maximum mass the steelyard can measure.',
    st('12'), [st('2'), st('13'), st('123')], 'B',
    r'對 P 取力矩：$mga=Mgx$（加上固定的零點力矩），$x$ 與 $m$ 成線性關係，刻度間距相等，(1) 正確。最大質量 $m_{\max}=Mx_{\max}/a$：$M$ 增大則 $m_{\max}$ 增大，(2) 正確；$a$ 減小則 $m_{\max}$ 增大，(3) 錯誤。',
    r'Moments about P: $mga=Mgx$ (plus a constant zero-point moment), so $x$ is linear in $m$ and the marks are equally spaced: (1) correct. $m_{\max}=Mx_{\max}/a$: a larger $M$ increases $m_{\max}$, (2) correct; a smaller $a$ increases $m_{\max}$, so (3) is wrong.'))

# mc29 易：kg 蹺蹺板
m1, d1, m2 = 30, 1.4, 42
d2 = m1 * d1 / m2
Q.append(mc(1,
    r'一塊輕蹺蹺板在中點承托。質量 30 kg 的小孩坐在支點左面 1.4 m 處。質量 42 kg 的小孩要坐在支點右面多遠處，蹺蹺板才平衡？',
    r'A light see-saw is supported at its mid-point. A 30 kg child sits 1.4 m to the left of the pivot. How far to the right of the pivot must a 42 kg child sit to balance the see-saw?',
    M_(d2, 2), [M_(m2 * d1 / m1, 2), M_(d1 * m1 / (m1 + m2), 2), M_(d1, 2)], 'C',
    r'$42g\times d=30g\times1.4$，$g$ 約去，$d=%s$ m。2.0 m：比例倒轉；0.58 m：誤用兩人的總質量；1.4 m：以為距離相等。' % sf(d2, 2),
    r'$42g\times d=30g\times1.4$; $g$ cancels, $d=%s$ m. 2.0 m: ratio inverted; 0.58 m: total mass used; 1.4 m: equal distances assumed.' % sf(d2, 2)))

# mc30 易：求未知重量
W2, d2, d1 = 450, 1.6, 1.2
W1 = W2 * d2 / d1
Q.append(mc(1,
    r'一塊輕蹺蹺板在中點承托。一名小孩坐在支點左面 1.2 m 處，另一名重 450 N 的小孩坐在支點右面 1.6 m 處，蹺蹺板保持平衡。左面小孩的重量是多少？',
    r'A light see-saw is supported at its mid-point. A child sits 1.2 m to the left of the pivot, and another child of weight 450 N sits 1.6 m to the right of the pivot. The see-saw balances. What is the weight of the child on the left?',
    N(W1), [N(W2 * d1 / d2), N(W2), N(W2 * (d1 + d2) / d1)], 'D',
    r'$W\times1.2=450\times1.6$，$W=%s$ N。338 N：比例倒轉；450 N：以為兩人一樣重；1050 N：誤用 $1.2+1.6$。坐得較近支點的小孩較重。' % sf(W1),
    r'$W\times1.2=450\times1.6$, $W=%s$ N. 338 N: ratio inverted; 450 N: equal weights assumed; 1050 N: $1.2+1.6$ used. The child nearer the pivot is heavier.' % sf(W1)))

# mc31 中：扁擔
Wf, df, Wr = 160, 0.60, 120
dr = Wf * df / Wr
Q.append(mc(2,
    r'一名小販用扁擔挑着兩個籮：前籮重 160 N，掛在肩膊（支點）前面 0.60 m 處；後籮重 120 N，掛在肩膊後面。扁擔的重量可忽略。後籮要掛在肩膊後面多遠處，扁擔才保持水平？',
    r'A hawker carries two baskets with a shoulder pole: the front basket weighs 160 N and hangs 0.60 m in front of the shoulder (the pivot); the rear basket weighs 120 N and hangs behind the shoulder. The weight of the pole is negligible. How far behind the shoulder must the rear basket hang so that the pole stays horizontal?',
    M_(dr, 2), [M_(Wr * df / Wf, 2), M_(df * (Wf + Wr) / Wr, 2), M_(df, 2)], 'A',
    r'$120d=160\times0.60$，$d=%s$ m。0.45 m：比例倒轉；1.4 m：誤用兩個籮的總重量；0.60 m：以為距離相等。' % sf(dr, 2),
    r'$120d=160\times0.60$, $d=%s$ m. 0.45 m: ratio inverted; 1.4 m: total weight used; 0.60 m: equal distances assumed.' % sf(dr, 2),
    **figs(lambda L: pole(L, '0.60 m', '$d$', '160 N', '120 N'))))

# mc32 中：壓罐器
F, d2, d1 = 50, 40, 8.0
R = F * d2 / d1
Q.append(mc(2,
    r'一部壓罐器的手柄是一枝以 O 為轉軸的輕槓桿。汽水罐放在離 O 8.0 cm 處，一名學生在離 O 40 cm 的手柄末端施加 50 N 的豎直向下的力，手柄保持水平。手柄對汽水罐施加的力是多少？',
    r'The handle of a can crusher is a light lever pivoted at O. A can is placed 8.0 cm from O, and a student applies a vertical downward force of 50 N at the end of the handle, 40 cm from O. The handle is horizontal. What force does the handle exert on the can?',
    N(R), [N(F * d1 / d2, 2), N(F * (d2 - d1) / d1), N(F * d2, 3)], 'B',
    r'對 O 取力矩：$R\times8.0=50\times40$，$R=%s$ N。10 N：比例倒轉；200 N：誤用 $40-8.0$ 作力臂；2000 N：只計算了手的力矩。' % sf(R),
    r'Moments about O: $R\times8.0=50\times40$, $R=%s$ N. 10 N: ratio inverted; 200 N: $40-8.0$ used as the arm; 2000 N: only the moment of the hand’s force.' % sf(R)))

# mc33 中：踮腳
Wb, d1, d2 = 600, 0.12, 0.16
F = Wb * d1 / d2
Q.append(mc(2,
    r'一名學生用一隻腳踮起腳尖站立。腳可當作以腳趾着地點 O 為支點的輕桿：小腿骨在踝關節（離 O 0.12 m）向下壓腳，力的大小為 600 N；小腿肌肉經阿基里斯腱在腳跟（離 O 0.16 m）豎直向上拉。三個力都可當作豎直，如圖所示。阿基里斯腱的拉力是多少？',
    r'A student stands on tiptoe on one foot. The foot can be treated as a light rod pivoted at the ball of the foot O: the leg bone pushes down on the foot at the ankle (0.12 m from O) with a force of 600 N, and the calf muscle pulls vertically upwards at the heel (0.16 m from O) through the Achilles tendon. All forces can be taken as vertical, as shown. What is the pull of the Achilles tendon?',
    N(F), [N(Wb * d2 / d1), N(Wb * d1 / (d2 - d1)), N(Wb - F)], 'C',
    r'對 O 取力矩：$F\times0.16=600\times0.12$，$F=%s$ N。800 N：比例倒轉；1800 N：誤用 $0.16-0.12$ 作力臂；150 N：把地面的力當作答案。' % sf(F),
    r'Moments about O: $F\times0.16=600\times0.12$, $F=%s$ N. 800 N: ratio inverted; 1800 N: $0.16-0.12$ used as the arm; 150 N: the force from the ground.' % sf(F),
    **figs(lambda L: foot(L, '0.12 m', '0.16 m', '$F$', '600 N'))))

# mc34 易：哪一個改變令蹺蹺板順時針轉
Q.append(mc(1,
    r'一塊輕蹺蹺板在中點承托，左面坐着小孩 X，右面坐着小孩 Y，蹺蹺板保持平衡。以下哪一個改變會令蹺蹺板順時針轉動（Y 的一邊下降）？',
    r'A light see-saw is supported at its mid-point with child X on the left and child Y on the right; it balances. Which of the following changes would make the see-saw turn clockwise (Y’s side going down)?',
    ('Y 向遠離支點的方向移動。', 'Y moves away from the pivot.'),
    [('X 向遠離支點的方向移動。', 'X moves away from the pivot.'),
     ('Y 向支點移近。', 'Y moves towards the pivot.'),
     ('X 手上多拿一個書包。', 'X picks up a school bag.')], 'D',
    r'Y 遠離支點，Y 的順時針力矩增大，大於 X 的逆時針力矩，蹺蹺板順時針轉。其餘三個改變都令逆時針力矩大於順時針力矩。',
    r'If Y moves away from the pivot, Y’s clockwise moment increases and exceeds X’s anticlockwise moment, so the see-saw turns clockwise. The other three changes make the anticlockwise moment larger.'))

# mc35 中：打孔機
F, d2, d1 = 25, 9.0, 3.0
R = F * d2 / d1
Q.append(mc(2,
    r'一部打孔機的手柄以 O 為轉軸。一名學生在離 O 9.0 cm 處向下按手柄，力的大小為 25 N；打孔針在離 O 3.0 cm 處連接手柄。手柄保持水平，兩個力都與手柄垂直。手柄對打孔針施加的力是多少？（手柄重量可忽略）',
    r'The handle of a hole puncher is pivoted at O. A student presses down on the handle with a force of 25 N at 9.0 cm from O; the punching pin is connected to the handle at 3.0 cm from O. The handle is horizontal and both forces are perpendicular to it. What force does the handle exert on the pin? (Neglect the weight of the handle.)',
    N(R, 2), [N(F * d1 / d2, 2), N(F * (d2 - d1) / d1, 2), N(F, 2)], 'A',
    r'$R\times3.0=25\times9.0$，$R=%s$ N。8.3 N：比例倒轉；50 N：誤用 $9.0-3.0$ 作力臂；25 N：以為兩個力相等。' % sf(R, 2),
    r'$R\times3.0=25\times9.0$, $R=%s$ N. 8.3 N: ratio inverted; 50 N: $9.0-3.0$ used as the arm; 25 N: equal forces assumed.' % sf(R, 2)))

# mc36 難：兩層吊飾
m1, c, d = 30, 6.0, 9.0
m2 = m1 * c / d
a, b = 12, 15
M = (m1 + m2) * a / b
Q.append(mc(3,
    r'一個兩層吊飾由兩枝輕桿組成，如圖所示。上桿以繩在 X 點吊起，左端以繩在 Y 點吊着下桿，右端掛着質量 $M$ 的裝飾物。下桿兩端分別掛着 30 g 及質量 $m$ 的裝飾物。兩枝桿都保持水平。$M$ 是多少？',
    r'A two-level mobile consists of two light rods, as shown. The upper rod is hung by a string at X; its left end supports the lower rod by a string at Y, and an ornament of mass $M$ hangs at its right end. Ornaments of 30 g and mass $m$ hang at the two ends of the lower rod. Both rods are horizontal. What is $M$?',
    '%s g' % sf(M, 2), ['%s g' % sf(m1 * a / b, 2), '%s g' % sf(m2 * a / b, 2), '%s g' % sf((m1 + m2) * b / a, 2)], 'B',
    r'下桿：$m\times9.0=30\times6.0$，$m=%s$ g。下桿連裝飾物共 $%s$ g，作用於 Y。上桿：$M\times15=%s\times12$，$M=%s$ g。24 g：只計算了 30 g；16 g：只計算了 $m$；63 g：比例倒轉。' % (sf(m2, 2), sf(m1 + m2, 2), sf(m1 + m2, 2), sf(M, 2)),
    r'Lower rod: $m\times9.0=30\times6.0$, $m=%s$ g. The lower rod and ornaments total $%s$ g acting at Y. Upper rod: $M\times15=%s\times12$, $M=%s$ g. 24 g: only the 30 g used; 16 g: only $m$ used; 63 g: ratio inverted.' % (sf(m2, 2), sf(m1 + m2, 2), sf(m1 + m2, 2), sf(M, 2)),
    fig=mobile2('zh', {'a': '12 cm', 'b': '15 cm', 'c': '6.0 cm', 'd': '9.0 cm', 'm1': '30 g', 'm2': '$m$', 'M': '$M$'})))

# mc37 易：g 和 cm
m1, d1, d2 = 150, 12, 18
m2 = m1 * d1 / d2
Q.append(mc(1,
    r'一枝輕桿以支點承托。150 g 的砝碼掛在支點左面 12 cm 處。要在支點右面 18 cm 處掛多少質量的砝碼，桿才保持水平？',
    r'A light rod is supported by a pivot. A 150 g mass hangs 12 cm to the left of the pivot. What mass must hang 18 cm to the right of the pivot to keep the rod horizontal?',
    '%s g' % sf(m2), ['%s g' % sf(m1 * d2 / d1), '%s g' % sf(m1 * d1 / (d1 + d2)), '%s g' % sf(m1 * d1, 3)], 'C',
    r'$m\times18=150\times12$，$m=%s$ g（單位一致即可，不必換算成 N 及 m）。225 g：比例倒轉；60.0 g：誤用 $12+18$；1800 g：只計算了左面的力矩，沒有除以 18。' % sf(m2),
    r'$m\times18=150\times12$, $m=%s$ g (consistent units are enough; no need to convert to N and m). 225 g: ratio inverted; 60.0 g: $12+18$ used; 1800 g: left moment not divided by 18.' % sf(m2)))

# mc38 中：哪一個槓桿最省力
cases = [(0.20, 1.0), (0.30, 1.2), (0.10, 0.40), (0.25, 1.5)]
Fs_ = [400 * a / b for a, b in cases]
Q.append(mc(2,
    r'一名學生用四枝不同的輕槓桿撬起同一個 400 N 的重物，施力與阻力都與槓桿垂直。各選項列出重物與支點的距離 $d_1$ 及施力點與支點的距離 $d_2$。哪一枝槓桿所需的施力最小？',
    r'A student uses four different light levers to lift the same 400 N load. The effort and the load are perpendicular to the lever in each case. The options give the distance $d_1$ of the load from the pivot and the distance $d_2$ of the effort from the pivot. Which lever needs the smallest effort?',
    '$d_1=0.25$ m，$d_2=1.5$ m', ['$d_1=0.20$ m，$d_2=1.0$ m', '$d_1=0.30$ m，$d_2=1.2$ m', '$d_1=0.10$ m，$d_2=0.40$ m'], 'D',
    r'$F=400\times\dfrac{d_1}{d_2}$：A %s N；B %s N；C %s N；D %s N。D 的 $d_2/d_1=6$ 最大，所需的力最小。$d_1$ 最小（C）不一定最省力，要看比例。' % tuple(sf(x, 3) for x in Fs_),
    r'$F=400\times\dfrac{d_1}{d_2}$: A %s N; B %s N; C %s N; D %s N. D has the largest $d_2/d_1=6$, so the smallest effort. The smallest $d_1$ (C) is not necessarily best; the ratio matters.' % tuple(sf(x, 3) for x in Fs_)))
Q[-1]['opts_en'] = [o.replace('，', ', ') for o in Q[-1].pop('opts')]
Q[-1]['opts_zh'] = [o.replace(', ', '，') for o in Q[-1]['opts_en']]
CHECK[-1] = (Q[-1]['opts_zh'], Q[-1]['opts_zh'][3], 'D')

# mc39 易：力臂比
Wl, k = 400, 5
Q.append(mc(1,
    r'一枝輕槓桿保持平衡。施力點與支點的距離是重物與支點距離的 5 倍，兩個力都與槓桿垂直。若重物重 400 N，施力是多少？',
    r'A light lever is in equilibrium. The effort is 5 times as far from the pivot as the load, and both forces are perpendicular to the lever. If the load is 400 N, what is the effort?',
    N(Wl / k, 2), [N(Wl * k, 2), N(Wl / (k + 1), 3), N(Wl - Wl / k, 3)], 'A',
    r'$F\times5d=400\times d$，$F=%s$ N。2000 N：比例倒轉；66.7 N：誤用 $5+1$；320 N：把兩力相減。' % sf(Wl / k, 2),
    r'$F\times5d=400\times d$, $F=%s$ N. 2000 N: ratio inverted; 66.7 N: $5+1$ used; 320 N: forces subtracted.' % sf(Wl / k, 2)))

# mc40 難：實驗數據哪一組不符力矩原理
rows = [(2.0, 30, 3.0, 20), (1.5, 40, 2.0, 30), (2.5, 24, 1.5, 36), (1.0, 45, 3.0, 15)]
bad = [i for i, (F1, d1, F2, d2) in enumerate(rows) if abs(F1 * d1 - F2 * d2) > 1e-9]
Q.append(mc(3,
    r'一名學生用一把以 50 cm 刻度承托的均勻米尺驗證力矩原理。他在支點左面距離 $d_1$ 處掛重量 $F_1$ 的砝碼，再在右面調整重量 $F_2$ 的砝碼的位置 $d_2$，直至米尺水平。下表是他的記錄。哪一組數據最可能記錄錯誤？',
    r'A student verifies the principle of moments using a uniform metre rule pivoted at the 50 cm mark. He hangs a weight $F_1$ at distance $d_1$ to the left of the pivot and adjusts the position $d_2$ of a weight $F_2$ on the right until the rule is horizontal. His records are shown in the table. Which set of data was most likely recorded wrongly?',
    ('第 3 組', 'Set 3'), [('第 1 組', 'Set 1'), ('第 2 組', 'Set 2'), ('第 4 組', 'Set 4')], 'C',
    r'計算 $F_1d_1$ 及 $F_2d_2$（N cm）：第 1 組 60、60；第 2 組 60、60；第 3 組 60、54；第 4 組 45、45。只有第 3 組兩者不相等，不符合力矩原理。',
    r'Compute $F_1d_1$ and $F_2d_2$ (N cm): set 1: 60, 60; set 2: 60, 60; set 3: 60, 54; set 4: 45, 45. Only set 3 has unequal values, which does not agree with the principle of moments.',
    fig_zh=table([('組', ['1', '2', '3', '4']), ('$F_1$ / N', [sf(r[0], 2) for r in rows]), ('$d_1$ / cm', [str(r[1]) for r in rows]),
                  ('$F_2$ / N', [sf(r[2], 2) for r in rows]), ('$d_2$ / cm', [str(r[3]) for r in rows])]),
    fig_en=table([('Set', ['1', '2', '3', '4']), ('$F_1$ / N', [sf(r[0], 2) for r in rows]), ('$d_1$ / cm', [str(r[1]) for r in rows]),
                  ('$F_2$ / N', [sf(r[2], 2) for r in rows]), ('$d_2$ / cm', [str(r[3]) for r in rows])])))
assert bad == [2]

# mc41 中：放袋子令蹺蹺板平衡
mA, dA, mB, dB, mb = 35, 1.5, 28, 2.0, 7.0
diff_ = mB * dB - mA * dA
xb = diff_ / mb
Q.append(mc(2,
    r'一塊輕蹺蹺板在中點承托。質量 35 kg 的小孩坐在支點左面 1.5 m 處，質量 28 kg 的小孩坐在支點右面 2.0 m 處，蹺蹺板不平衡。要把一個 7.0 kg 的袋放在蹺蹺板上令它平衡，袋應放在哪裏？',
    r'A light see-saw is supported at its mid-point. A 35 kg child sits 1.5 m to the left of the pivot and a 28 kg child sits 2.0 m to the right of the pivot; the see-saw does not balance. A 7.0 kg bag is to be placed on the see-saw to balance it. Where should the bag be placed?',
    ('支點左面 %s m' % sf(xb, 2), '%s m to the left of the pivot' % sf(xb, 2)),
    [('支點右面 %s m' % sf(xb, 2), '%s m to the right of the pivot' % sf(xb, 2)),
     ('支點左面 %s m' % sf(xb / 2, 2), '%s m to the left of the pivot' % sf(xb / 2, 2)),
     ('支點右面 %s m' % sf(xb / 2, 2), '%s m to the right of the pivot' % sf(xb / 2, 2))], 'B',
    r'左面：$35\times1.5=52.5$ kg m；右面：$28\times2.0=56$ kg m。右面較大，袋要放在左面補足 $56-52.5=3.5$ kg m：$7.0x=3.5$，$x=%s$ m。放在右面會令兩邊更不平衡；0.25 m 是計算錯誤。' % sf(xb, 2),
    r'Left: $35\times1.5=52.5$ kg m; right: $28\times2.0=56$ kg m. The right side is larger, so the bag must go on the left to supply $56-52.5=3.5$ kg m: $7.0x=3.5$, $x=%s$ m. Placing it on the right makes the imbalance worse; 0.25 m is a calculation slip.' % sf(xb, 2)))

# mc42 難：前臂連自身重量
Wf, xf, Wb, xb2, xm = 15, 0.15, 40, 0.35, 0.045
F = (Wf * xf + Wb * xb2) / xm
Q.append(mc(3,
    r'一名學生的前臂保持水平，手上托着一個重 40 N 的物件，物件離肘關節 O 0.35 m。前臂重 15 N，重量作用於離 O 0.15 m 處。二頭肌在離 O 0.045 m 處豎直向上拉前臂。二頭肌的拉力是多少？',
    r'A student holds his forearm horizontal with an object of weight 40 N in his hand, 0.35 m from the elbow O. The forearm weighs 15 N and its weight acts at 0.15 m from O. The biceps pulls the forearm vertically upwards at 0.045 m from O. What is the pull of the biceps?',
    N(F), [N(Wb * xb2 / xm), N((Wf + Wb) * xb2 / xm), N((Wb * xb2 - Wf * xf) / xm)], 'D',
    r'對 O 取力矩：$0.045F=15\times0.15+40\times0.35=16.25$，$F=%s$ N。311 N：忽略前臂重量；428 N：把前臂重量也當作在 0.35 m 處；261 N：把前臂重量的力矩方向弄錯。' % sf(F),
    r'Moments about O: $0.045F=15\times0.15+40\times0.35=16.25$, $F=%s$ N. 311 N: forearm weight ignored; 428 N: forearm weight also taken at 0.35 m; 261 N: wrong sense for the forearm’s moment.' % sf(F),
    **figs(lambda L: forearm(L, '0.045 m', '0.35 m', '$F$', '40 N', wf=(2.4, '15 N', '0.15 m')))))

# mc43 中：剪枝鉸剪
R, d1, d2 = 600, 2.0, 30
F = R * d1 / d2
Q.append(mc(2,
    r'要剪斷一枝樹枝，鉸剪的每片刀刃須對樹枝施加 600 N 的力。樹枝放在離鉸剪樞軸 2.0 cm 處，園丁的手握在離樞軸 30 cm 的手柄末端，力與手柄垂直。每隻手最少要施加多大的力？（鉸剪重量可忽略）',
    r'To cut a branch, each blade of a pair of shears must exert a force of 600 N on it. The branch is 2.0 cm from the pivot of the shears, and the gardener holds the handles at their ends, 30 cm from the pivot, with forces perpendicular to the handles. What is the minimum force each hand must apply? (Neglect the weight of the shears.)',
    N(F, 2), [N(R * d2 / d1, 2), N(R * d1 / (d2 - d1), 2), N(R / 2 * d1 / d2, 2)], 'A',
    r'$F\times30=600\times2.0$，$F=%s$ N。9000 N：比例倒轉；43 N：誤用 $30-2.0$ 作力臂；20 N：誤以為兩隻手分擔 600 N。' % sf(F, 2),
    r'$F\times30=600\times2.0$, $F=%s$ N. 9000 N: ratio inverted; 43 N: $30-2.0$ used as the arm; 20 N: assumed the two hands share the 600 N.' % sf(F, 2)))

# mc44 中：第三名小孩坐哪裏
mL, mR, half, m3 = 20, 30, 2.0, 10
x3 = (mR * half - mL * half) / m3
Q.append(mc(2,
    r'一塊長 4.0 m 的輕蹺蹺板在中點承托。質量 20 kg 的小孩坐在左端，質量 30 kg 的小孩坐在右端。質量 10 kg 的小孩應坐在哪裏，蹺蹺板才平衡？',
    r'A light see-saw 4.0 m long is supported at its mid-point. A 20 kg child sits at the left end and a 30 kg child sits at the right end. Where should a 10 kg child sit to balance the see-saw?',
    ('左面，離支點 %s m' % sf(x3, 2), 'on the left, %s m from the pivot' % sf(x3, 2)),
    [('右面，離支點 %s m' % sf(x3, 2), 'on the right, %s m from the pivot' % sf(x3, 2)),
     ('左面，離支點 1.0 m', 'on the left, 1.0 m from the pivot'),
     ('不可能令蹺蹺板平衡', 'it is impossible to balance the see-saw')], 'B',
    r'右面力矩 $=30\times2.0=60$ kg m，左面 $=20\times2.0=40$ kg m，左面要多 20 kg m：$10x=20$，$x=%s$ m，即坐在左端（與 20 kg 的小孩一起）。' % sf(x3, 2),
    r'Right: $30\times2.0=60$ kg m; left: $20\times2.0=40$ kg m. The left needs another 20 kg m: $10x=20$, $x=%s$ m, i.e. at the left end beside the 20 kg child.' % sf(x3, 2)))

# mc45 難：桿秤零點
wp, ap, wr_, ar, wc = 2.0, 5.0, 0.50, 3.0, 2.5
z = (wp * ap - wr_ * ar) / wc
Q.append(mc(3,
    r'一把桿秤以繩吊在懸點 P。空秤盤重 2.0 N，掛在 P 左面 5.0 cm 處；秤桿重 0.50 N，重心在 P 右面 3.0 cm 處；秤砣重 2.5 N，可在 P 右面沿秤桿移動。秤桿上的「0 kg」刻度應在 P 右面多遠處？',
    r'A steelyard is hung by a string at point P. The empty pan weighs 2.0 N and hangs 5.0 cm to the left of P; the beam weighs 0.50 N with its centre of gravity 3.0 cm to the right of P; the counterpoise weighs 2.5 N and can slide along the beam to the right of P. How far to the right of P should the "0 kg" mark be?',
    '%s cm' % sf(z, 2), ['%s cm' % sf(wp * ap / wc, 2), '%s cm' % sf((wp * ap + wr_ * ar) / wc, 2), '%s cm' % sf((wp * ap - wr_ * ar) / (wc + wr_), 2)], 'C',
    r'秤盤空着、秤砣在零點 $z$ 時：$2.0\times5.0=0.50\times3.0+2.5z$，$z=%s$ cm。4.0 cm：忽略秤桿重量；4.6 cm：把秤桿重量的力矩方向弄錯；2.8 cm：把秤桿重量加到秤砣上。' % sf(z, 2),
    r'With the pan empty and the counterpoise at the zero mark $z$: $2.0\times5.0=0.50\times3.0+2.5z$, $z=%s$ cm. 4.0 cm: the beam’s weight ignored; 4.6 cm: wrong sense for the beam’s moment; 2.8 cm: the beam’s weight added to the counterpoise.' % sf(z, 2)))

# mc46 中：為何以 50 cm 承托米尺
Q.append(mc(2,
    r'在驗證力矩原理的實驗中，學生通常把均勻米尺的支點放在 50 cm 刻度處。這樣做的主要原因是甚麼？',
    r'In an experiment to verify the principle of moments, students usually place the pivot of a uniform metre rule at the 50 cm mark. What is the main reason for this?',
    ('米尺的重量作用線穿過支點，對支點沒有力矩，不會影響結果。', 'The line of action of the rule’s weight passes through the pivot, so it has no moment about the pivot and does not affect the results.'),
    [('這樣可令支點對米尺的力為零。', 'This makes the force from the pivot on the rule zero.'),
     ('這樣兩邊的砝碼必須相同，較易比較。', 'This requires equal masses on both sides, which are easier to compare.'),
     ('這樣米尺不會因自身重量而彎曲。', 'This prevents the rule from bending under its own weight.')], 'D',
    r'均勻米尺的重心在 50 cm。支點放在 50 cm 時，重量的力臂為零，所以只需考慮砝碼的力矩。支點的力不為零（要承托全部重量）；兩邊砝碼不必相同。',
    r'The centre of gravity of a uniform rule is at 50 cm. With the pivot there, the weight has zero moment arm, so only the masses’ moments matter. The pivot force is not zero (it supports everything), and the masses need not be equal.'))
# mc47 易
F1, d1, F2 = 5.0, 0.60, 15
d2 = F1 * d1 / F2
Q.append(mc(1,
    r'一枝輕桿以支點承托，5.0 N 的重物掛在支點左面 0.60 m 處。15 N 的重物應掛在支點右面多遠處，桿才保持水平？',
    r'A light rod is supported by a pivot, with a 5.0 N load hanging 0.60 m to the left of the pivot. How far to the right of the pivot should a 15 N load hang to keep the rod horizontal?',
    M_(d2, 2), [M_(F2 * d1 / F1, 2), M_(d1, 2), M_(d1 * F1 / (F1 + F2), 2)], 'A',
    r'$15d=5.0\times0.60$，$d=%s$ m。1.8 m：比例倒轉；0.60 m：以為距離相等；0.15 m：誤用兩個重量之和。' % sf(d2, 2),
    r'$15d=5.0\times0.60$, $d=%s$ m. 1.8 m: ratio inverted; 0.60 m: equal distances assumed; 0.15 m: sum of loads used.' % sf(d2, 2)))

# mc48 中：水箱浮球閥
U, d2, d1 = 4.0, 20, 2.5
R = U * d2 / d1
Q.append(mc(2,
    r'水箱的浮球閥由一枝以 O 為轉軸的輕桿組成。浮球在桿的末端，離 O 20 cm，水把浮球向上推的力是 4.0 N；桿在離 O 2.5 cm 處壓着進水閥。桿保持水平，各力都是豎直的。桿對進水閥施加的力是多少？',
    r'The float valve of a water tank consists of a light rod pivoted at O. The float is at the end of the rod, 20 cm from O, and the water pushes the float upwards with a force of 4.0 N; the rod presses on the inlet valve at 2.5 cm from O. The rod is horizontal and all forces are vertical. What force does the rod exert on the inlet valve?',
    N(R, 2), [N(U * d1 / d2, 2), N(U * (d2 - d1) / d1, 2), N(U, 2)], 'B',
    r'對 O 取力矩：$R\times2.5=4.0\times20$，$R=%s$ N。0.50 N：比例倒轉；28 N：誤用 $20-2.5$ 作力臂；4.0 N：以為兩力相等。' % sf(R, 2),
    r'Moments about O: $R\times2.5=4.0\times20$, $R=%s$ N. 0.50 N: ratio inverted; 28 N: $20-2.5$ used as the arm; 4.0 N: equal forces assumed.' % sf(R, 2)))

# mc49 難：右臂不夠長，要加重物
Wc, dc, dx0 = 3.0, 0.20, 0.10
X = Wc * dc / dx0
dx1, arm = 0.25, 0.40
extra = (X * dx1 - Wc * arm) / arm
Q.append(mc(3,
    r'一枝輕桿以支點 O 承托，支點右面的部分長 0.40 m。物件 X 掛在 O 左面 0.10 m 處時，用 3.0 N 的砝碼掛在 O 右面 0.20 m 處便可令桿平衡。其後把 X 移到 O 左面 0.25 m 處，並把 3.0 N 的砝碼移到右端。最少還要在右端多掛多重的砝碼，桿才可再次平衡？',
    r'A light rod is supported by a pivot O; the part to the right of O is 0.40 m long. When object X hangs 0.10 m to the left of O, a 3.0 N weight hung 0.20 m to the right of O balances the rod. X is then moved to 0.25 m to the left of O and the 3.0 N weight is moved to the right end. What additional weight must at least be hung at the right end to balance the rod again?',
    N(extra, 2), [N(X * dx1 / arm, 2), N(X * dx1 / arm - Wc * dc / arm, 2), N(X - Wc, 2)], 'C',
    r'X 的重量：$0.10X=3.0\times0.20$，$X=6.0$ N。移動後 X 的力矩 $=6.0\times0.25=1.5$ N m；3.0 N 在右端提供 $3.0\times0.40=1.2$ N m；欠 0.30 N m，$0.40W=0.30$，$W=%s$ N。%s N：右端所需的總重量；%s N：誤用了 3.0 N 原來的力矩；3.0 N：把兩個重量相減。' % (sf(extra, 2), sf(X * dx1 / arm, 2), sf(X * dx1 / arm - Wc * dc / arm, 2)),
    r'Weight of X: $0.10X=3.0\times0.20$, $X=6.0$ N. After moving, X’s moment $=6.0\times0.25=1.5$ N m; the 3.0 N at the end gives $3.0\times0.40=1.2$ N m; 0.30 N m is missing: $0.40W=0.30$, $W=%s$ N. %s N: total weight needed at the end; %s N: the old moment of the 3.0 N used; 3.0 N: weights subtracted.' % (sf(extra, 2), sf(X * dx1 / arm, 2), sf(X * dx1 / arm - Wc * dc / arm, 2))))

# mc50 中：天平騎碼
arm, ms, mr, xr = 15, 200, 10, 9.0
mo = (ms * arm + mr * xr) / arm
Q.append(mc(2,
    r'一個等臂天平的兩個秤盤各掛在支點兩面 15 cm 處（橫樑及秤盤平衡時對支點沒有合力矩）。物件放在左秤盤，右秤盤放 200 g 的砝碼後，再把一個 10 g 的騎碼放在右臂上離支點 9.0 cm 處，橫樑剛好水平。物件的質量是多少？',
    r'An equal-arm balance has its two pans hung 15 cm on each side of the pivot (the beam and pans alone have no net moment about the pivot). An object is placed on the left pan and 200 g is placed on the right pan; a 10 g rider is then placed on the right arm 9.0 cm from the pivot, and the beam is just horizontal. What is the mass of the object?',
    '%s g' % sf(mo), ['210 g', '%s g' % sf(ms + mr * arm / xr), '%s g' % sf(ms - mr * xr / arm)], 'D',
    r'對支點取力矩：$15m=200\times15+10\times9.0$，$m=%s$ g。210 g：把騎碼當作放在秤盤；217 g：騎碼的比例倒轉；194 g：把騎碼的力矩放錯一邊。' % sf(mo),
    r'Moments about the pivot: $15m=200\times15+10\times9.0$, $m=%s$ g. 210 g: rider treated as on the pan; 217 g: rider ratio inverted; 194 g: rider’s moment put on the wrong side.' % sf(mo)))

# =====================================================================
# SQ 30 題
# =====================================================================

# sq1 易
WA, dA, WB = 360, 1.5, 270
dB = WA * dA / WB
Q.append(sq(1,
    r'一塊輕蹺蹺板在中點以支點承托。重 360 N 的小孩 A 坐在支點左面 1.5 m 處，重 270 N 的小孩 B 坐在支點右面，蹺蹺板保持水平平衡，如圖所示。',
    r'A light see-saw is supported at its mid-point by a pivot. Child A of weight 360 N sits 1.5 m to the left of the pivot and child B of weight 270 N sits to the right; the see-saw balances horizontally, as shown.',
    [P(1, 2, r'寫出力矩原理。', r'State the principle of moments.',
       r'物體平衡時，對任何一點，順時針力矩之和等於逆時針力矩之和。', r'For a body in equilibrium, the sum of clockwise moments about any point equals the sum of anticlockwise moments about the same point.', '1'),
     P(2, 3, r'求 B 與支點的距離 $d$。', r'Find the distance $d$ of B from the pivot.',
       r'$270d=360\times1.5$ (1M)；$d=%s$ m (1A)' % sf(dB, 2), r'$270d=360\times1.5$ (1M); $d=%s$ m (1A)' % sf(dB, 2), '1M+1A'),
     P(1, 2, r'若 B 再向遠離支點的方向移動 0.50 m，蹺蹺板會向哪一方向轉動？', r'If B moves a further 0.50 m away from the pivot, in which direction will the see-saw turn?',
       r'順時針（B 的一邊下降），因為 B 的順時針力矩增大。(1)', r'Clockwise (B’s side goes down) because B’s clockwise moment increases. (1)', '1')],
    **figs(lambda L: lev(0, 8, 4, 'tri', [('b', 1.0, 'A', 0.7), ('b', 6.7, 'B', 0.7)],
                         [(1.0, 4.0, '1.5 m', -0.95), (4.0, 6.7, '$d$', -0.95)], plab=W[L]['pivot']))))

# sq2 中：驗證力矩原理的實驗
F1, d1, F2 = 1.5, 40, 2.0
d2p = F1 * d1 / F2
Q.append(sq(2,
    r'一名學生用以下儀器驗證力矩原理：一把均勻米尺、一個刀口支架、兩組有槽砝碼及線圈。米尺放在 50 cm 刻度處的刀口上，砝碼以線圈掛在米尺上，如圖所示。',
    r'A student verifies the principle of moments with the following apparatus: a uniform metre rule, a knife-edge support, two sets of slotted masses and loops of thread. The rule rests on the knife edge at the 50 cm mark and the masses hang from the rule by loops of thread, as shown.',
    [P(3, 5, r'描述實驗步驟。', r'Describe the procedure of the experiment.',
       r'在支點一面某距離 $d_1$ 掛重量 $F_1$ 的砝碼，在另一面掛重量 $F_2$ 的砝碼 (1)；移動 $F_2$ 的位置直至米尺水平，記錄 $d_2$ (1)；改變 $F_1$、$d_1$ 重複數次，比較 $F_1d_1$ 及 $F_2d_2$ 是否相等 (1)',
       r'Hang a weight $F_1$ at a distance $d_1$ on one side of the pivot and a weight $F_2$ on the other side (1); move $F_2$ until the rule is horizontal and record $d_2$ (1); repeat with different $F_1$ and $d_1$ and compare $F_1d_1$ with $F_2d_2$ (1)', '1+1+1'),
     P(1, 2, r'為何米尺要放在 50 cm 刻度處的刀口上？', r'Why is the rule placed on the knife edge at the 50 cm mark?',
       r'米尺的重心在 50 cm，其重量通過支點，對支點的力矩為零 (1)', r'The centre of gravity of the rule is at 50 cm, so its weight passes through the pivot and has no moment about it (1)', '1'),
     P(2, 3, r'在其中一次實驗中，1.5 N 的砝碼掛在支點左面 40 cm 處。根據力矩原理，2.0 N 的砝碼應掛在哪個刻度處，米尺才水平？', r'In one trial, a 1.5 N mass hangs 40 cm to the left of the pivot. According to the principle of moments, at which mark should a 2.0 N mass hang so that the rule is horizontal?',
       r'$2.0d=1.5\times40$，$d=%s$ cm (1M)；刻度 $=50+30=%s$ cm (1A)' % (sf(d2p, 2), sf(50 + d2p, 2)), r'$2.0d=1.5\times40$, $d=%s$ cm (1M); mark $=50+30=%s$ cm (1A)' % (sf(d2p, 2), sf(50 + d2p, 2)), '1M+1A')],
    **figs(lambda L: lev(0, 8, 4, 'tri', [('m', 1.6, 0.6, '$F_1$'), ('m', 6.2, 0.6, '$F_2$')],
                         [(1.6, 4.0, '$d_1$', -1.95), (4.0, 6.2, '$d_2$', -1.95)],
                         ruler=[(0, '0'), (4, '50'), (8, '100')]))))

# sq3 中：撬棍
Lc, a, R = 1.2, 0.20, 1500
F = R * a / (Lc - a)
Fmax = 250
x = Fmax * Lc / (R + Fmax)
Q.append(sq(2,
    r'一名工人用一枝長 1.2 m 的輕撬棍撬起一塊大石。支點離撬棍與大石接觸的一端 0.20 m，大石對撬棍施加 1500 N 的豎直向下的力。工人在撬棍另一端豎直向下施力，如圖所示。',
    r'A worker uses a light crowbar 1.2 m long to lift a large rock. The pivot is 0.20 m from the end of the crowbar touching the rock, and the rock exerts a vertical downward force of 1500 N on the crowbar. The worker pushes vertically downwards at the other end, as shown.',
    [P(2, 3, r'求工人最少要施加的力。', r'Find the minimum force the worker must apply.',
       r'$F\times(1.2-0.20)=1500\times0.20$ (1M)；$F=%s$ N (1A)' % sf(F), r'$F\times(1.2-0.20)=1500\times0.20$ (1M); $F=%s$ N (1A)' % sf(F), '1M+1A'),
     P(2, 3, r'提出兩個方法，令工人所需的力減少。', r'Suggest two ways to reduce the force needed by the worker.',
       r'把支點移近大石 (1)；改用較長的撬棍／在離支點更遠處施力 (1)', r'Move the pivot nearer the rock (1); use a longer crowbar / push farther from the pivot (1)', '1+1'),
     P(2, 4, r'工人最多只能施加 250 N 的力。撬棍長度不變，支點最遠可離大石的一端多遠，他仍可撬起大石？', r'The worker can push with at most 250 N. With the same crowbar, what is the greatest distance of the pivot from the rock end so that he can still lift the rock?',
       r'$1500x=250(1.2-x)$ (1M)；$x=%s$ m (1A)' % sf(x), r'$1500x=250(1.2-x)$ (1M); $x=%s$ m (1A)' % sf(x), '1M+1A')],
    **figs(lambda L: lev(0, 7.2, 1.2, 'tri', [('d', 7.1, 0.9, '$F$', 'above')],
                         [(0.15, 1.2, '0.20 m', -1.0), (0.15, 7.1, '1.2 m', -1.65)], plab=W[L]['pivot'],
                         extra=r'\filldraw[fill=gray!25,draw=black] (-1.6,0.07) -- (0.35,0.07) -- (0.2,0.9) -- (-0.6,1.25) -- (-1.4,0.95) -- cycle;'
                               + r'\node[font=\footnotesize] at (-0.75,0.55) {%s};' % W[L]['rock']
                               + r'\draw[->,very thick] (0.15,1.6) -- (0.15,0.07); \node[above,inner sep=2pt] at (0.15,1.6) {1500 N};'))))

# sq4 中：手推車
Wl, d1, d2 = 800, 0.45, 1.50
F = Wl * d1 / d2
Fm = 200
dmax = Fm * d2 / Wl
Q.append(sq(2,
    r'一架輕手推車載着沙包，沙包的總重量為 800 N，其作用線與車輪輪軸 O 的水平距離為 0.45 m。工人在把手末端施加豎直向上的力 $F$，把手末端與 O 的水平距離為 1.50 m，手推車保持靜止，如圖所示。',
    r'A light wheelbarrow carries sandbags of total weight 800 N whose line of action is 0.45 m horizontally from the axle O. A worker applies a vertical upward force $F$ at the end of the handles, 1.50 m horizontally from O, and the wheelbarrow is at rest, as shown.',
    [P(2, 3, r'求 $F$。', r'Find $F$.',
       r'$F\times1.50=800\times0.45$ (1M)；$F=%s$ N (1A)' % sf(F), r'$F\times1.50=800\times0.45$ (1M); $F=%s$ N (1A)' % sf(F), '1M+1A'),
     P(2, 3, r'解釋為何把沙包放在較接近車輪的位置，工人會較易把車抬起。', r'Explain why it is easier for the worker to lift the wheelbarrow if the sandbags are placed nearer the wheel.',
       r'沙包重量對 O 的力臂減小，其力矩減小 (1)；$F$ 的力臂不變，所以所需的 $F$ 較小 (1)', r'The moment arm of the load about O decreases, so its moment decreases (1); the arm of $F$ is unchanged, so a smaller $F$ is needed (1)', '1+1'),
     P(2, 3, r'若工人最多只能施加 200 N 的力，沙包重量的作用線最遠可離 O 多遠？', r'If the worker can apply at most 200 N, what is the greatest horizontal distance of the load’s line of action from O?',
       r'$800d=200\times1.50$ (1M)；$d=%s$ m (1A)' % sf(dmax), r'$800d=200\times1.50$ (1M); $d=%s$ m (1A)' % sf(dmax), '1M+1A')],
    **figs(lambda L: wheelbarrow(L, '0.45 m', '1.50 m', '$F$', '800 N'))))

# sq5 難：前臂
Wb, xb, Wf, xf, xm = 50, 0.30, 20, 0.14, 0.040
F = (Wb * xb + Wf * xf) / xm
xm2 = 0.050
F2 = (Wb * xb + Wf * xf) / xm2
Q.append(sq(3,
    r'一名學生的前臂保持水平，手上拿着一個重 50 N 的鉛球，鉛球離肘關節 O 0.30 m。前臂重 20 N，重量作用於離 O 0.14 m 處。二頭肌在離 O 0.040 m 處豎直向上拉前臂，如圖所示。',
    r'A student holds a shot of weight 50 N in his hand with the forearm horizontal; the shot is 0.30 m from the elbow O. The forearm weighs 20 N and its weight acts at 0.14 m from O. The biceps pulls the forearm vertically upwards at 0.040 m from O, as shown.',
    [P(2, 4, r'求二頭肌的拉力 $F$。', r'Find the pull $F$ of the biceps.',
       r'$0.040F=50\times0.30+20\times0.14$ (1M)；$F=%s$ N (1A)' % sf(F), r'$0.040F=50\times0.30+20\times0.14$ (1M); $F=%s$ N (1A)' % sf(F), '1M+1A'),
     P(2, 3, r'解釋為何二頭肌的拉力遠大於鉛球的重量。', r'Explain why the pull of the biceps is much larger than the weight of the shot.',
       r'二頭肌的力臂（0.040 m）遠小於鉛球重量的力臂（0.30 m）(1)；要產生相同大小的力矩，拉力須遠大於重量 (1)', r'The moment arm of the biceps (0.040 m) is much smaller than that of the shot (0.30 m) (1); to produce an equal moment the pull must be much larger (1)', '1+1'),
     P(2, 3, r'若另一名學生的二頭肌在離肘關節 0.050 m 處連接前臂（其他數據相同），求他的二頭肌所需的拉力。', r'If another student’s biceps is attached at 0.050 m from the elbow (other data the same), find the pull needed by his biceps.',
       r'$0.050F^\prime=%s$ (1M)；$F^\prime=%s$ N (1A)' % (sf(Wb * xb + Wf * xf, 3), sf(F2)), r'$0.050F^\prime=%s$ (1M); $F^\prime=%s$ N (1A)' % (sf(Wb * xb + Wf * xf, 3), sf(F2)), '1M+1A')],
    **figs(lambda L: forearm(L, '0.040 m', '0.30 m', '$F$', '50 N', wf=(2.2, '20 N', '0.14 m')))))

# sq6 中：桿秤
a, Mc, x = 4.0, 0.30, 26
m = Mc * x / a
dx = 0.1 * a / Mc
xmax = 36
mmax = Mc * xmax / a
Q.append(sq(2,
    r'一把桿秤以繩吊在懸點 P。秤盤掛在 P 左面 4.0 cm 處，0.30 kg 的秤砣可在 P 右面沿秤桿移動。秤盤空着時，秤砣在 P 點秤桿便水平（秤桿與秤盤的重量對 P 的合力矩為零）。',
    r'A steelyard is hung by a string at point P. The pan hangs 4.0 cm to the left of P and a 0.30 kg counterpoise can slide along the beam to the right of P. With the pan empty, the beam is horizontal when the counterpoise is at P (the weights of the beam and pan have no net moment about P).',
    [P(2, 3, r'一袋米放在秤盤上，秤砣要放在 P 右面 26 cm 處秤桿才水平，如圖所示。求米的質量。', r'A bag of rice is placed on the pan, and the counterpoise must be 26 cm to the right of P for the beam to be horizontal, as shown. Find the mass of the rice.',
       r'$m\times4.0=0.30\times26$ (1M)；$m=%s$ kg (1A)' % sf(m), r'$m\times4.0=0.30\times26$ (1M); $m=%s$ kg (1A)' % sf(m), '1M+1A'),
     P(2, 3, r'秤桿上每增加 0.1 kg 的刻度相距多遠？', r'How far apart are the marks for every 0.1 kg on the beam?',
       r'$0.1\times4.0=0.30\Delta x$ (1M)；$\Delta x=%s$ cm (1A)' % sf(dx), r'$0.1\times4.0=0.30\Delta x$ (1M); $\Delta x=%s$ cm (1A)' % sf(dx), '1M+1A'),
     P(1, 2, r'秤桿在 P 右面的部分長 36 cm。求桿秤可量度的最大質量。', r'The beam extends 36 cm to the right of P. Find the maximum mass the steelyard can measure.',
       r'$m_{\max}=\dfrac{0.30\times36}{4.0}=%s$ kg (1)' % sf(mmax, 2), r'$m_{\max}=\dfrac{0.30\times36}{4.0}=%s$ kg (1)' % sf(mmax, 2), '1')],
    **figs(lambda L: steelyard(L, '4.0 cm', '26 cm', W[L]['cp'] + ' 0.30 kg', W[L]['pan']))))

# sq7 中：胡桃鉗
d1, d2, Rc = 3.0, 18, 270
F = Rc * d1 / d2
F5 = Rc * 5.0 / d2
Q.append(sq(2,
    r'一個胡桃鉗由兩枝在 O 點以鉸鏈相連的輕臂組成。一顆胡桃放在兩臂之間離 O 3.0 cm 處，每枝臂要對胡桃施加 270 N 的力才可把它壓碎。一名學生在兩臂末端（離 O 18 cm）施力，力與臂垂直，如圖所示。',
    r'A nutcracker consists of two light arms hinged at O. A nut placed between the arms 3.0 cm from O cracks when each arm exerts a force of 270 N on it. A student applies forces perpendicular to the arms at their ends, 18 cm from O, as shown.',
    [P(2, 3, r'求每隻手最少要施加的力 $F$。', r'Find the minimum force $F$ each hand must apply.',
       r'$F\times18=270\times3.0$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times18=270\times3.0$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(1, 2, r'若胡桃改放在離 O 5.0 cm 處，所需的 $F$ 是多少？', r'If the nut is placed 5.0 cm from O instead, what $F$ is needed?',
       r'$F=\dfrac{270\times5.0}{18}=%s$ N (1)' % sf(F5, 2), r'$F=\dfrac{270\times5.0}{18}=%s$ N (1)' % sf(F5, 2), '1'),
     P(1, 2, r'由此解釋為何應把胡桃放在接近鉸鏈的位置。', r'Hence explain why the nut should be placed close to the hinge.',
       r'胡桃愈近鉸鏈，阻力的力臂愈小，所需的手力愈小 (1)', r'The nearer the nut is to the hinge, the smaller the moment arm of the resistance, so a smaller hand force is needed (1)', '1')],
    **figs(lambda L: nutcracker(L, '3.0 cm', '18 cm', '$F$'))))

# sq8 中：開瓶器
d1, d2, Rb = 1.2, 10, 150
F = Rb * d1 / d2
Q.append(sq(2,
    r'圖中顯示用開瓶器打開瓶蓋的情況。開瓶器在 A 點壓着瓶蓋頂，並在 B 點鉤住瓶蓋邊緣，AB 的水平距離為 1.2 cm。手在 C 點向手柄施加豎直向上的力 $F$，C 與 A 的水平距離為 10 cm。要撬開瓶蓋，瓶蓋邊緣須在 B 點對開瓶器施加 150 N 的豎直向下的力。開瓶器的重量可忽略。',
    r'The figure shows a bottle opener being used to open a cap. The opener presses on the top of the cap at A and hooks the edge of the cap at B; the horizontal distance AB is 1.2 cm. The hand applies a vertical upward force $F$ on the handle at C, which is 10 cm horizontally from A. To remove the cap, the edge of the cap must exert a vertical downward force of 150 N on the opener at B. The weight of the opener is negligible.',
    [P(1, 2, r'開瓶器繞哪一點轉動？', r'About which point does the opener turn?',
       r'A (1)', r'A (1)', '1'),
     P(2, 3, r'求所需的 $F$。', r'Find the force $F$ needed.',
       r'對 A 取力矩：$F\times10=150\times1.2$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'Moments about A: $F\times10=150\times1.2$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(1, 2, r'解釋為何手柄較長的開瓶器較易用。', r'Explain why an opener with a longer handle is easier to use.',
       r'$F$ 的力臂較大，產生相同力矩所需的 $F$ 較小 (1)', r'The moment arm of $F$ is larger, so a smaller $F$ gives the same moment (1)', '1')],
    **figs(lambda L: opener(L, '1.2 cm', '10 cm', '$F$'))))

# sq9 難：設計兩層吊飾
Ll, m1, m2 = 24, 20, 40
p_ = m2 * Ll / (m1 + m2)
Lu, M = 40, 90
q_ = M * Lu / (m1 + m2 + M)
Ttop = (m1 + m2 + M) / 1000 * g
Q.append(sq(3,
    r'一名學生設計一個兩層吊飾，所用的兩枝輕桿都要保持水平，如圖所示。下桿長 24 cm，左端掛 20 g、右端掛 40 g 的裝飾物，下桿以繩在 Y 點吊在上桿的左端。上桿長 40 cm，右端掛 90 g 的裝飾物，上桿以繩在 X 點吊於天花板。（取 $g=9.81$ m s$^{-2}$，繩的質量可忽略）',
    r'A student designs a two-level mobile in which both light rods must be horizontal, as shown. The lower rod is 24 cm long with a 20 g ornament at its left end and a 40 g ornament at its right end; it hangs from the left end of the upper rod by a string tied at Y. The upper rod is 40 cm long with a 90 g ornament at its right end, and it hangs from the ceiling by a string tied at X. (Take $g=9.81$ m s$^{-2}$; the strings have negligible mass.)',
    [P(2, 3, r'求 Y 與下桿左端的距離 $p$。', r'Find the distance $p$ of Y from the left end of the lower rod.',
       r'$20p=40(24-p)$ (1M)；$p=%s$ cm (1A)' % sf(p_, 2), r'$20p=40(24-p)$ (1M); $p=%s$ cm (1A)' % sf(p_, 2), '1M+1A'),
     P(2, 3, r'求 X 與上桿左端的距離 $q$。', r'Find the distance $q$ of X from the left end of the upper rod.',
       r'下桿連裝飾物共 60 g 作用於上桿左端 (1M)；$60q=90(40-q)$，$q=%s$ cm (1A)' % sf(q_, 2), r'The lower rod and its ornaments (60 g) act at the left end of the upper rod (1M); $60q=90(40-q)$, $q=%s$ cm (1A)' % sf(q_, 2), '1M+1A'),
     P(1, 2, r'求吊着 X 的繩的張力。', r'Find the tension in the string at X.',
       r'$T=(0.020+0.040+0.090)\times9.81=%s$ N (1)' % sf(Ttop), r'$T=(0.020+0.040+0.090)\times9.81=%s$ N (1)' % sf(Ttop), '1')],
    fig=mobile2('zh', {'a': '$q$', 'b': '', 'c': '$p$', 'd': '', 'm1': '20 g', 'm2': '40 g', 'M': '90 g'})))

# sq10 中：桔槔
Wf_, We, d1, C, d2 = 180, 30, 2.5, 100, 1.5
Mc_ = C * d2
Fup = (Wf_ * d1 - Mc_) / d1
Fdn = (Mc_ - We * d1) / d1
Q.append(sq(2,
    r'圖中的桔槔由一枝輕木桿及木柱組成，木桿可繞柱頂的 O 點轉動。水桶掛在木桿左端，離 O 2.5 m；重 100 N 的石塊綁在木桿右端，離 O 1.5 m。空水桶重 30 N，盛滿水時重 180 N。農夫用繩在水桶的懸掛點豎直地拉木桿。',
    r'The shadoof in the figure consists of a light wooden pole and a post; the pole can turn about O at the top of the post. A bucket hangs at the left end of the pole, 2.5 m from O; a 100 N stone is tied to the right end, 1.5 m from O. The empty bucket weighs 30 N and the full bucket weighs 180 N. A farmer pulls the pole vertically with a rope at the point where the bucket hangs.',
    [P(1, 2, r'求石塊對 O 的力矩。', r'Find the moment of the stone about O.',
       r'$100\times1.5=%s$ N m（順時針）(1)' % sf(Mc_), r'$100\times1.5=%s$ N m (clockwise) (1)' % sf(Mc_), '1'),
     P(2, 3, r'要令盛滿水的水桶保持靜止，農夫要向上拉多大的力？', r'What upward force must the farmer exert to hold the full bucket at rest?',
       r'$180\times2.5=150+2.5F$ (1M)；$F=%s$ N (1A)' % sf(Fup), r'$180\times2.5=150+2.5F$ (1M); $F=%s$ N (1A)' % sf(Fup), '1M+1A'),
     P(2, 3, r'要令空水桶保持靜止（例如把它放入井中時），農夫要向哪一方向拉，力的大小是多少？', r'To hold the empty bucket at rest (e.g. when lowering it into the well), in which direction must the farmer pull and how large is the force?',
       r'$30\times2.5=75$ N m $<150$ N m，要向下拉 (1)；$2.5F^\prime=150-75$，$F^\prime=%s$ N (1)' % sf(Fdn), r'$30\times2.5=75$ N m $<150$ N m, so he must pull downwards (1); $2.5F^\prime=150-75$, $F^\prime=%s$ N (1)' % sf(Fdn), '1+1'),
     P(1, 2, r'石塊對農夫有甚麼好處？', r'How does the stone help the farmer?',
       r'石塊的力矩抵消大部分水桶的力矩，提起滿桶水所需的力由 180 N 減至 %s N (1)' % sf(Fup), r'The stone’s moment balances most of the bucket’s moment, reducing the force needed to lift a full bucket from 180 N to %s N (1)' % sf(Fup), '1')],
    **figs(lambda L: shadoof(L, '2.5 m', '1.5 m', '', '100 N'))))

# sq11 易
Fa, da, Fb, db, dx = 4.0, 0.30, 2.0, 0.10, 0.25
X = (Fa * da + Fb * db) / dx
Q.append(sq(1,
    r'一枝輕桿以支點 O 承托。4.0 N 的重物掛在 O 左面 0.30 m 處，2.0 N 的重物掛在 O 左面 0.10 m 處，重量 $X$ 的重物掛在 O 右面 0.25 m 處，桿保持水平，如圖所示。',
    r'A light rod is supported by a pivot O. A 4.0 N load hangs 0.30 m to the left of O, a 2.0 N load hangs 0.10 m to the left of O, and a load of weight $X$ hangs 0.25 m to the right of O. The rod stays horizontal, as shown.',
    [P(2, 3, r'求 $X$。', r'Find $X$.',
       r'$0.25X=4.0\times0.30+2.0\times0.10$ (1M)；$X=%s$ N (1A)' % sf(X, 2), r'$0.25X=4.0\times0.30+2.0\times0.10$ (1M); $X=%s$ N (1A)' % sf(X, 2), '1M+1A'),
     P(1, 2, r'若把 2.0 N 的重物移到 O 右面 0.10 m 處，桿會向哪一方向轉動？', r'If the 2.0 N load is moved to 0.10 m to the right of O, in which direction will the rod turn?',
       r'順時針：逆時針力矩減至 1.2 N m，順時針力矩增至 1.6 N m (1)', r'Clockwise: the anticlockwise moment falls to 1.2 N m while the clockwise moment rises to 1.6 N m (1)', '1')],
    **figs(lambda L: lev(0, 6.4, 3.6, 'tri', [('m', 0.6, 0.6, '4.0 N'), ('m', 2.6, 0.6, '2.0 N'), ('m', 6.1, 0.6, '$X$')],
                         [(0.6, 3.6, '0.30 m', -1.95), (2.6, 3.6, '0.10 m', -2.6), (3.6, 6.1, '0.25 m', -1.95)], plab='O'))))

# sq12 中：蹺蹺板三名小孩（文字）
ma, ra, mb, rb, mc_ = 18, 2.0, 22, 1.0, 30
rc = (ma * ra + mb * rb) / mc_
rc2 = ma * ra / mc_
Q.append(sq(2,
    r'一塊長 4.0 m 的輕蹺蹺板在中點承托。質量 18 kg 的小孩 P 坐在左端，質量 22 kg 的小孩 Q 坐在支點左面 1.0 m 處。質量 30 kg 的小孩 R 坐在支點右面。',
    r'A light see-saw 4.0 m long is supported at its mid-point. Child P of mass 18 kg sits at the left end and child Q of mass 22 kg sits 1.0 m to the left of the pivot. Child R of mass 30 kg sits to the right of the pivot.',
    [P(2, 3, r'R 應坐在支點右面多遠處，蹺蹺板才平衡？', r'How far to the right of the pivot should R sit to balance the see-saw?',
       r'$30d=18\times2.0+22\times1.0$ (1M)；$d=%s$ m (1A)' % sf(rc), r'$30d=18\times2.0+22\times1.0$ (1M); $d=%s$ m (1A)' % sf(rc), '1M+1A'),
     P(1, 2, r'Q 離開蹺蹺板後，R 應坐在哪裏？', r'After Q leaves the see-saw, where should R sit?',
       r'$30d^\prime=18\times2.0$，$d^\prime=%s$ m（支點右面）(1)' % sf(rc2, 2), r'$30d^\prime=18\times2.0$, $d^\prime=%s$ m to the right of the pivot (1)' % sf(rc2, 2), '1'),
     P(2, 3, r'若 R 由一名質量 15 kg 的小孩代替（P 和 Q 仍在原位），這名小孩能否單獨令蹺蹺板平衡？試加以解釋。', r'If R is replaced by a child of mass 15 kg (P and Q stay where they are), can this child alone balance the see-saw? Explain.',
       r'最大順時針力矩 $=15\times2.0=30$ kg m（坐在右端）(1)；小於所需的 58 kg m，所以不能 (1)', r'The largest clockwise moment is $15\times2.0=30$ kg m (sitting at the right end) (1); this is less than the 58 kg m needed, so no (1)', '1+1')]))

# sq13 難：不等臂天平（交換秤盤）
m1_, m2_ = 400, 441
mt = math.sqrt(m1_ * m2_)
ratio = m1_ / mt
Q.append(sq(3,
    r'一個天平的橫樑是輕桿，但兩臂長度不等：左秤盤掛在支點左面 $a$ 處，右秤盤掛在支點右面 $b$ 處（秤盤的質量可忽略）。一件物件放在左秤盤時，右秤盤要放 400 g 的砝碼橫樑才水平；把物件改放在右秤盤時，左秤盤要放 441 g 的砝碼橫樑才水平。',
    r'The beam of a balance is a light rod but its arms are unequal: the left pan hangs at distance $a$ to the left of the pivot and the right pan at distance $b$ to the right (the masses of the pans are negligible). With an object on the left pan, 400 g on the right pan keeps the beam horizontal; with the object on the right pan, 441 g on the left pan keeps the beam horizontal.',
    [P(3, 5, r'設物件的真正質量為 $m$。寫出兩條力矩方程，並由此求 $m$。', r'Let the true mass of the object be $m$. Write down two moment equations and hence find $m$.',
       r'$ma=400b$ (1)；$441a=mb$ (1)；兩式相乘：$m^2=400\times441$，$m=%s$ g (1)' % sf(mt), r'$ma=400b$ (1); $441a=mb$ (1); multiplying: $m^2=400\times441$, $m=%s$ g (1)' % sf(mt), '1+1+1'),
     P(2, 3, r'求兩臂長度之比 $a:b$。', r'Find the ratio of the arm lengths $a:b$.',
       r'$\dfrac{a}{b}=\dfrac{400}{m}$ (1M)；$=%s$（即 $a:b=20:21$）(1A)' % sf(ratio), r'$\dfrac{a}{b}=\dfrac{400}{m}$ (1M); $=%s$ (i.e. $a:b=20:21$) (1A)' % sf(ratio), '1M+1A')],
    fig=lev(0, 6.0, 2.85, 'tri', [('m', 0.2, 0.6, '$m$'), ('m', 5.8, 0.6, '400 g')], [(0.2, 2.85, '$a$', -1.95), (2.85, 5.8, '$b$', -1.95)])))

# sq14 中：實驗數據表
rows = [(1.0, 40, 2.0), (1.5, 30, 2.5), (2.0, 35, 3.0)]
d2s = [20.2, 17.8, 23.6]
Q.append(sq(2,
    r'一名學生用一把以 50 cm 刻度承托的均勻米尺驗證力矩原理。他在支點左面距離 $d_1$ 處掛重量 $F_1$ 的砝碼，再在右面移動重量 $F_2$ 的砝碼，直至米尺水平，記錄距離 $d_2$。結果如下表。',
    r'A student verifies the principle of moments with a uniform metre rule pivoted at the 50 cm mark. He hangs a weight $F_1$ at distance $d_1$ to the left of the pivot and moves a weight $F_2$ on the right until the rule is horizontal, recording the distance $d_2$. The results are shown in the table.',
    [P(2, 3, r'計算每組的 $F_1d_1$ 及 $F_2d_2$（以 N cm 為單位）。', r'Calculate $F_1d_1$ and $F_2d_2$ (in N cm) for each set.',
       r'把每組的力乘以距離，例如 $1.0\times40$ (1M)；$F_1d_1$：40、45、70；$F_2d_2$：%s、%s、%s (1A)' % tuple(sf(r[2] * d, 3) for r, d in zip(rows, d2s)),
       r'Multiply each force by its distance, e.g. $1.0\times40$ (1M); $F_1d_1$: 40, 45, 70; $F_2d_2$: %s, %s, %s (1A)' % tuple(sf(r[2] * d, 3) for r, d in zip(rows, d2s)), '1M+1A'),
     P(1, 2, r'這些結果能否支持力矩原理？', r'Do the results support the principle of moments?',
       r'能，每組 $F_1d_1$ 與 $F_2d_2$ 在實驗誤差內相等 (1)', r'Yes; in each set $F_1d_1$ and $F_2d_2$ are equal within experimental error (1)', '1'),
     P(2, 3, r'指出一個可能的誤差來源，並提出改善方法。', r'Suggest one possible source of error and a way to improve.',
       r'例：很難判斷米尺是否剛好水平 (1)；可在米尺末端旁放一把豎直的尺或用水平儀檢查 (1)。或：線圈較粗，難以準確讀出位置；改用幼線並在線圈處讀數 (1+1)',
       r'E.g. it is hard to judge whether the rule is exactly horizontal (1); place a vertical rule beside the end of the metre rule or use a spirit level (1). Or: thick loops make positions hard to read; use fine thread and read at the loop (1+1)', '1+1')],
    fig_zh=table([('組', ['1', '2', '3']), ('$F_1$ / N', [sf(r[0], 2) for r in rows]), ('$d_1$ / cm', [str(r[1]) for r in rows]),
                  ('$F_2$ / N', [sf(r[2], 2) for r in rows]), ('$d_2$ / cm', [sf(d, 3) for d in d2s])]),
    fig_en=table([('Set', ['1', '2', '3']), ('$F_1$ / N', [sf(r[0], 2) for r in rows]), ('$d_1$ / cm', [str(r[1]) for r in rows]),
                  ('$F_2$ / N', [sf(r[2], 2) for r in rows]), ('$d_2$ / cm', [sf(d, 3) for d in d2s])])))

# sq15 中：剪刀剪厚紙板
Rc_, d1, d2 = 90, 2.0, 8.0
F = Rc_ * d1 / d2
Q.append(sq(2,
    r'要剪斷一塊厚紙板，剪刀每片刀刃須對紙板施加 90 N 的力。紙板放在離樞軸 O 2.0 cm 處，手在離 O 8.0 cm 處握着手柄，施力與手柄垂直，如圖所示。剪刀的重量可忽略。',
    r'To cut a thick card, each blade of a pair of scissors must exert a force of 90 N on the card. The card is 2.0 cm from the pivot O, and the hand holds the handles at 8.0 cm from O, applying forces perpendicular to the handles, as shown. Neglect the weight of the scissors.',
    [P(2, 3, r'求手在每枝手柄上須施加的力 $F$。', r'Find the force $F$ the hand must apply on each handle.',
       r'$F\times8.0=90\times2.0$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times8.0=90\times2.0$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(2, 3, r'一名學生發現用刀刃尖端剪厚紙板很吃力。用力矩原理解釋原因。', r'A student finds it very hard to cut thick card with the tips of the blades. Explain why using the principle of moments.',
       r'紙板離樞軸較遠，阻力的力臂較大，所需力矩較大 (1)；手的力臂不變，所以手須施加較大的力 (1)', r'The card is farther from the pivot, so the resistance has a larger moment arm and a larger moment is needed (1); the hand’s arm is unchanged, so a larger hand force is needed (1)', '1+1')],
    **figs(lambda L: scissors(L, '2.0 cm', '8.0 cm', '$F$', W[L]['card']))))

# sq16 易：扁擔
Lp, Wf2, Wr2 = 1.6, 150, 100
x = Wr2 * Lp / (Wf2 + Wr2)
Q.append(sq(1,
    r'一名小販用一枝長 1.6 m 的輕扁擔挑着兩個籮，前籮重 150 N 掛在扁擔前端，後籮重 100 N 掛在扁擔後端，扁擔在肩膊 S 上保持水平，如圖所示。',
    r'A hawker carries two baskets with a light shoulder pole 1.6 m long. The front basket (150 N) hangs at the front end and the rear basket (100 N) hangs at the rear end. The pole rests horizontally on the shoulder S, as shown.',
    [P(2, 3, r'求 S 與前端的距離 $x$。', r'Find the distance $x$ of S from the front end.',
       r'$150x=100(1.6-x)$ (1M)；$x=%s$ m (1A)' % sf(x, 2), r'$150x=100(1.6-x)$ (1M); $x=%s$ m (1A)' % sf(x, 2), '1M+1A'),
     P(2, 3, r'若前籮再加入一些貨物，肩膊應向前還是向後移，扁擔才再次水平？試加以解釋。', r'If more goods are put into the front basket, should the shoulder move forwards or backwards to make the pole horizontal again? Explain.',
       r'向前移 (1)；前籮的力臂要減小、後籮的力臂要增大，兩邊力矩才再次相等 (1)', r'Forwards (1); the front basket’s arm must decrease and the rear basket’s arm increase so that the moments are equal again (1)', '1+1')],
    **figs(lambda L: pole(L, '$x$', '', '150 N', '100 N'))))

# sq17 中：煞車手掣
F, d2, d1 = 30, 7.5, 2.5
T1 = F * d2 / d1
T2 = F * 5.0 / d1
Q.append(sq(2,
    r'單車的煞車手掣可當作以 O 為轉軸的輕槓桿。手指在離 O 7.5 cm 處施加 30 N 的力，鋼索在離 O 2.5 cm 處拉着手掣，兩個力都與手掣垂直，如圖所示。',
    r'A bicycle brake lever can be treated as a light lever pivoted at O. A finger applies a force of 30 N at 7.5 cm from O and the brake cable pulls the lever at 2.5 cm from O; both forces are perpendicular to the lever, as shown.',
    [P(2, 3, r'求鋼索的張力 $T$。', r'Find the tension $T$ in the cable.',
       r'$T\times2.5=30\times7.5$ (1M)；$T=%s$ N (1A)' % sf(T1, 2), r'$T\times2.5=30\times7.5$ (1M); $T=%s$ N (1A)' % sf(T1, 2), '1M+1A'),
     P(1, 2, r'若手指改在離 O 5.0 cm 處施加同樣大小的力，$T$ 變成多少？', r'If the finger applies the same force at 5.0 cm from O instead, what does $T$ become?',
       r'$T^\prime=\dfrac{30\times5.0}{2.5}=%s$ N (1)' % sf(T2, 2), r'$T^\prime=\dfrac{30\times5.0}{2.5}=%s$ N (1)' % sf(T2, 2), '1'),
     P(1, 2, r'由此說明手指應在手掣哪個位置按，煞車效果最好。', r'Hence state where on the lever the finger should press for the best braking.',
       r'在離 O 最遠的末端按，力臂最大，鋼索張力最大 (1)', r'At the end farthest from O, where the moment arm is largest, giving the largest cable tension (1)', '1')],
    **figs(lambda L: handlever(L, '2.5 cm', '7.5 cm', '30 N', '$T$'))))

# sq18 難：成人與小孩玩蹺蹺板
Wa, da, Wc, half = 720, 0.90, 300, 2.0
dneed = Wa * da / Wc
Fp = (Wa * da - Wc * half) / 1.5
Q.append(sq(3,
    r'一塊長 4.0 m 的輕蹺蹺板在中點承托。重 720 N 的成人坐在支點左面 0.90 m 處，重 300 N 的小孩想坐在支點右面令蹺蹺板平衡。',
    r'A light see-saw 4.0 m long is supported at its mid-point. An adult of weight 720 N sits 0.90 m to the left of the pivot, and a child of weight 300 N wants to sit to the right of the pivot to balance the see-saw.',
    [P(2, 3, r'求小孩須坐在支點右面多遠處。', r'Find how far to the right of the pivot the child must sit.',
       r'$300d=720\times0.90$ (1M)；$d=%s$ m (1A)' % sf(dneed), r'$300d=720\times0.90$ (1M); $d=%s$ m (1A)' % sf(dneed), '1M+1A'),
     P(1, 2, r'解釋為何小孩不能令蹺蹺板平衡。', r'Explain why the child cannot balance the see-saw.',
       r'支點右面只有 2.0 m，小於所需的 %s m (1)' % sf(dneed), r'There is only 2.0 m to the right of the pivot, less than the %s m needed (1)' % sf(dneed), '1'),
     P(2, 3, r'小孩坐在右端，另一名小孩在支點右面 1.5 m 處向下按蹺蹺板。求向下按的力最少要多大，蹺蹺板才平衡。', r'The child sits at the right end, and another child pushes down on the see-saw 1.5 m to the right of the pivot. Find the minimum downward push needed to balance the see-saw.',
       r'$720\times0.90=300\times2.0+1.5F$ (1M)；$F=%s$ N (1A)' % sf(Fp, 2), r'$720\times0.90=300\times2.0+1.5F$ (1M); $F=%s$ N (1A)' % sf(Fp, 2), '1M+1A'),
     P(1, 2, r'不用別人幫忙，成人可以怎樣做令蹺蹺板平衡？', r'Without help from others, what can the adult do to balance the see-saw?',
       r'成人向支點移近（坐在離支點不多於 $\frac{300\times2.0}{720}=0.83$ m 處）(1)', r'The adult moves nearer the pivot (to no more than $\frac{300\times2.0}{720}=0.83$ m from it) (1)', '1')],
    **figs(lambda L: lev(0, 8, 4, 'tri', [('b', 2.2, '720 N', 0.9), ('b', 7.6, '300 N', 0.8)],
                         [(2.2, 4.0, '0.90 m', -0.95), (4.0, 8.0, '2.0 m', -0.95)], plab=W[L]['pivot']))))

# sq19 中：踮腳
Wd, d1, d2 = 540, 0.10, 0.14
F = Wd * d1 / d2
Wd2 = Wd + 10 * g
F2 = Wd2 * d1 / d2
Q.append(sq(2,
    r'一名學生用一隻腳踮起腳尖站立。腳可當作以腳趾着地點 O 為支點的輕桿：小腿骨在踝關節（離 O 0.10 m）向下壓腳，力的大小等於學生的體重 540 N；阿基里斯腱在腳跟（離 O 0.14 m）豎直向上拉腳，如圖所示。',
    r'A student stands on tiptoe on one foot. The foot can be treated as a light rod pivoted at the ball of the foot O: the leg bone pushes down on the foot at the ankle (0.10 m from O) with a force equal to the student’s weight, 540 N; the Achilles tendon pulls the heel (0.14 m from O) vertically upwards, as shown.',
    [P(2, 3, r'求阿基里斯腱的拉力 $F$。', r'Find the pull $F$ of the Achilles tendon.',
       r'$F\times0.14=540\times0.10$ (1M)；$F=%s$ N (1A)' % sf(F), r'$F\times0.14=540\times0.10$ (1M); $F=%s$ N (1A)' % sf(F), '1M+1A'),
     P(1, 2, r'為何 $F$ 比 540 N 小？', r'Why is $F$ smaller than 540 N?',
       r'$F$ 的力臂（0.14 m）比體重的力臂（0.10 m）大 (1)', r'The moment arm of $F$ (0.14 m) is larger than that of the weight (0.10 m) (1)', '1'),
     P(2, 3, r'若學生背着一個 10 kg 的背包踮腳，求 $F$。（取 $g=9.81$ m s$^{-2}$）', r'If the student stands on tiptoe carrying a 10 kg backpack, find $F$. (Take $g=9.81$ m s$^{-2}$.)',
       r'向下的力 $=540+10\times9.81=%s$ N (1M)；$F=\dfrac{%s\times0.10}{0.14}=%s$ N (1A)' % (sf(Wd2), sf(Wd2), sf(F2)), r'Downward force $=540+10\times9.81=%s$ N (1M); $F=\dfrac{%s\times0.10}{0.14}=%s$ N (1A)' % (sf(Wd2), sf(Wd2), sf(F2)), '1M+1A')],
    **figs(lambda L: foot(L, '0.10 m', '0.14 m', '$F$', '540 N'))))

# sq20 易：彈簧秤
Wl, dl, ds = 8.0, 0.30, 0.50
T1 = Wl * dl / ds
T2 = Wl * 0.40 / ds
Q.append(sq(1,
    r'一枝輕桿的左端以轉軸 O 固定。8.0 N 的重物掛在離 O 0.30 m 處，一個彈簧秤在離 O 0.50 m 處豎直向上拉着桿，使桿保持水平，如圖所示。',
    r'A light rod is pivoted at its left end O. An 8.0 N load hangs 0.30 m from O, and a spring balance pulls the rod vertically upwards at 0.50 m from O so that the rod stays horizontal, as shown.',
    [P(2, 3, r'求彈簧秤的讀數。', r'Find the reading of the spring balance.',
       r'$T\times0.50=8.0\times0.30$ (1M)；$T=%s$ N (1A)' % sf(T1, 2), r'$T\times0.50=8.0\times0.30$ (1M); $T=%s$ N (1A)' % sf(T1, 2), '1M+1A'),
     P(1, 2, r'若把重物移到離 O 0.40 m 處，讀數變成多少？', r'If the load is moved to 0.40 m from O, what does the reading become?',
       r'$T^\prime=\dfrac{8.0\times0.40}{0.50}=%s$ N (1)' % sf(T2, 2), r'$T^\prime=\dfrac{8.0\times0.40}{0.50}=%s$ N (1)' % sf(T2, 2), '1')],
    **figs(lambda L: lev(0, 6.0, 0, 'pin', [('m', 3.0, 0.6, '8.0 N'), ('s', 5.0, W[L]['sb'])],
                         [(0, 3.0, '0.30 m', -1.75), (0, 5.0, '0.50 m', -2.4)], plab='O', top=2.2,
                         extra=r'\draw[gray] (0,-0.15) -- (0,-2.5);'))))

# sq21 中：米尺同一邊向上拉
w1, x1, xs, xd = 1.5, 15, 30, 90
M1 = w1 * (50 - x1) / 100
Fs = M1 / ((50 - xs) / 100)
Fd = M1 / ((xd - 50) / 100)
Q.append(sq(2,
    r'一把均勻米尺以 50 cm 刻度處的支點承托。1.5 N 的重物掛在 15 cm 刻度處，一個彈簧秤在 30 cm 刻度處豎直向上拉米尺，使米尺保持水平，如圖所示。',
    r'A uniform metre rule is supported by a pivot at the 50 cm mark. A 1.5 N load hangs at the 15 cm mark and a spring balance pulls the rule vertically upwards at the 30 cm mark so that the rule stays horizontal, as shown.',
    [P(2, 3, r'分別指出重物及彈簧秤的拉力對支點產生順時針還是逆時針力矩。', r'State whether the load and the pull of the spring balance each produce a clockwise or an anticlockwise moment about the pivot.',
       r'重物：逆時針 (1)；彈簧秤（支點左面向上拉）：順時針 (1)', r'Load: anticlockwise (1); spring balance (pulling up to the left of the pivot): clockwise (1)', '1+1'),
     P(2, 3, r'求彈簧秤的讀數。', r'Find the reading of the spring balance.',
       r'$F\times0.20=1.5\times0.35$ (1M)；$F=%s$ N (1A)' % sf(Fs), r'$F\times0.20=1.5\times0.35$ (1M); $F=%s$ N (1A)' % sf(Fs), '1M+1A'),
     P(2, 3, r'若改為在 90 cm 刻度處用彈簧秤豎直向下拉米尺，使它保持水平，讀數是多少？', r'If instead the spring balance pulls the rule vertically downwards at the 90 cm mark to keep it horizontal, what is the reading?',
       r'$F^\prime\times0.40=0.525$ (1M)；$F^\prime=%s$ N (1A)' % sf(Fd), r'$F^\prime\times0.40=0.525$ (1M); $F^\prime=%s$ N (1A)' % sf(Fd), '1M+1A')],
    **figs(lambda L: lev(0, 8, 4, 'tri', [('m', 1.2, 0.6, '1.5 N'), ('s', 2.4, W[L]['sb'])],
                         ruler=[(0, '0'), (1.2, '15'), (2.4, '30'), (4, '50'), (8, '100')], top=2.6))))

# sq22 中：剪枝鉸剪（文字）
R2, d1, d2, Fmax = 500, 2.5, 25, 40
F = R2 * d1 / d2
dmax = Fmax * d2 / R2
Q.append(sq(2,
    r'要剪斷一枝樹枝，剪枝鉸剪每片刀刃須對樹枝施加 500 N 的力。樹枝放在離樞軸 2.5 cm 處，園丁在離樞軸 25 cm 的手柄末端施力，力與手柄垂直。鉸剪的重量可忽略。',
    r'To cut a branch, each blade of a pair of pruning shears must exert a force of 500 N on it. The branch is 2.5 cm from the pivot and the gardener applies forces perpendicular to the handles at their ends, 25 cm from the pivot. Neglect the weight of the shears.',
    [P(2, 3, r'求每隻手須施加的力。', r'Find the force each hand must apply.',
       r'$F\times25=500\times2.5$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times25=500\times2.5$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(1, 2, r'為何剪枝鉸剪的手柄通常很長？', r'Why do pruning shears usually have long handles?',
       r'手的力臂大，可用較小的力產生所需的力矩 (1)', r'The hand’s moment arm is large, so a small force gives the moment needed (1)', '1'),
     P(2, 3, r'若園丁最多只能施加 40 N，樹枝最遠可放在離樞軸多遠處仍可剪斷？', r'If the gardener can apply at most 40 N, what is the greatest distance from the pivot at which the branch can still be cut?',
       r'$500d=40\times25$ (1M)；$d=%s$ cm (1A)' % sf(dmax, 2), r'$500d=40\times25$ (1M); $d=%s$ cm (1A)' % sf(dmax, 2), '1M+1A')]))

# sq23 易（文字）
F1, d1, d2 = 6.0, 0.20, 0.50
W_ = F1 * d1 / d2
Q.append(sq(1,
    r'一枝輕桿以支點承托，6.0 N 的重物掛在支點左面 0.20 m 處，重量 $W$ 的重物掛在支點右面 0.50 m 處，桿保持水平。',
    r'A light rod is supported by a pivot. A 6.0 N load hangs 0.20 m to the left of the pivot and a load of weight $W$ hangs 0.50 m to the right of the pivot. The rod stays horizontal.',
    [P(1, 2, r'6.0 N 的重物對支點產生的力矩是多少？註明方向。', r'What is the moment of the 6.0 N load about the pivot? State its sense.',
       r'$6.0\times0.20=1.2$ N m，逆時針 (1)', r'$6.0\times0.20=1.2$ N m, anticlockwise (1)', '1'),
     P(2, 3, r'用力矩原理求 $W$。', r'Use the principle of moments to find $W$.',
       r'$0.50W=1.2$ (1M)；$W=%s$ N (1A)' % sf(W_, 2), r'$0.50W=1.2$ (1M); $W=%s$ N (1A)' % sf(W_, 2), '1M+1A')]))

# sq24 中：釘書機（文字）
R3, d1, d2 = 60, 10, 12
F = R3 * d1 / d2
F6 = R3 * d1 / 6.0
Q.append(sq(2,
    r'一部釘書機的上蓋可繞後端的轉軸 O 轉動。釘書針在離 O 10 cm 處被壓下，要釘穿紙張，上蓋須對釘書針施加 60 N 的力。一名學生在上蓋離 O 12 cm 的前端豎直向下按，上蓋保持水平。上蓋的重量可忽略。',
    r'The top cover of a stapler can turn about a pivot O at its rear end. The staple is pushed down at 10 cm from O, and the cover must exert 60 N on the staple to drive it through the paper. A student presses vertically down at the front of the cover, 12 cm from O; the cover is horizontal. Neglect the weight of the cover.',
    [P(2, 3, r'求學生所需的力。', r'Find the force the student needs.',
       r'$F\times12=60\times10$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times12=60\times10$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(1, 2, r'若學生改在離 O 6.0 cm 處按，所需的力是多少？', r'If the student presses at 6.0 cm from O instead, what force is needed?',
       r'$F^\prime=\dfrac{60\times10}{6.0}=%s$ N (1)' % sf(F6), r'$F^\prime=\dfrac{60\times10}{6.0}=%s$ N (1)' % sf(F6), '1'),
     P(1, 2, r'在 6.0 cm 處按時，所需的力比 60 N 大。解釋原因。', r'When pressing at 6.0 cm the force needed is larger than 60 N. Explain why.',
       r'手的力臂（6.0 cm）比釘書針的力臂（10 cm）小，所以手的力要較大才可產生相同的力矩 (1)', r'The hand’s arm (6.0 cm) is smaller than the staple’s arm (10 cm), so a larger force is needed to give the same moment (1)', '1')]))

# sq25 難：求支點位置
x1 = (10 * 100 + 6 * 40) / 20
x2 = (10 * 100 + 6 * 40 + 5 * 50) / 25
Q.append(sq(3,
    r'一枝長 1.00 m 的輕桿 AB 上掛着三個重物：4.0 N 在 A 端，6.0 N 在離 A 0.40 m 處，10 N 在 B 端，如圖所示。',
    r'A light rod AB 1.00 m long carries three loads: 4.0 N at end A, 6.0 N at 0.40 m from A and 10 N at end B, as shown.',
    [P(3, 5, r'支點要放在離 A 多遠處，桿才保持水平？', r'How far from A must the pivot be placed so that the rod stays horizontal?',
       r'設支點離 A $x$ m：$4.0x+6.0(x-0.40)=10(1.00-x)$ (1M+1M)；$x=%s$ m (1A)' % sf(x1 / 100, 2),
       r'Let the pivot be $x$ m from A: $4.0x+6.0(x-0.40)=10(1.00-x)$ (1M+1M); $x=%s$ m (1A)' % sf(x1 / 100, 2), '2M+1A'),
     P(2, 4, r'若把輕桿換成一枝重 5.0 N 的均勻桿（重物位置不變），支點要放在離 A 多遠處？', r'If the light rod is replaced by a uniform rod of weight 5.0 N (loads unchanged), how far from A must the pivot be placed?',
       r'桿重作用於中點：$4.0x+6.0(x-0.40)+5.0(x-0.50)=10(1.00-x)$ (1M)；$x=%s$ m (1A)' % sf(x2 / 100, 3),
       r'The rod’s weight acts at the mid-point: $4.0x+6.0(x-0.40)+5.0(x-0.50)=10(1.00-x)$ (1M); $x=%s$ m (1A)' % sf(x2 / 100, 3), '1M+1A')],
    fig=lev(0, 8.0, None, None, [('m', 0.0, 0.6, '4.0 N'), ('m', 3.2, 0.6, '6.0 N'), ('m', 8.0, 0.6, '10 N')],
            [(0.0, 3.2, '0.40 m', -1.95), (0.0, 8.0, '1.00 m', -2.6)],
            extra=r'\node[above,inner sep=3pt] at (0,0.07) {A}; \node[above,inner sep=3pt] at (8,0.07) {B};')))

# sq26 易：單桿吊飾（文字）
Lr, ws, wm = 30, 0.20, 0.40
x = wm * Lr / (ws + wm)
Q.append(sq(1,
    r'一名學生用一枝長 30 cm 的輕桿造吊飾：重 0.20 N 的星星掛在左端，重 0.40 N 的月亮掛在右端。他要在桿上綁一條繩把吊飾吊起，使桿保持水平。',
    r'A student makes a mobile from a light rod 30 cm long: a star of weight 0.20 N hangs at the left end and a moon of weight 0.40 N hangs at the right end. He ties a string to the rod to hang the mobile so that the rod is horizontal.',
    [P(2, 3, r'繩應綁在離左端多遠處？', r'How far from the left end should the string be tied?',
       r'$0.20x=0.40(30-x)$ (1M)；$x=%s$ cm (1A)' % sf(x, 2), r'$0.20x=0.40(30-x)$ (1M); $x=%s$ cm (1A)' % sf(x, 2), '1M+1A'),
     P(1, 2, r'繩的張力是多少？', r'What is the tension in the string?',
       r'$0.20+0.40=0.60$ N (1)', r'$0.20+0.40=0.60$ N (1)', '1')]))

# sq27 難：桿秤（有秤盤及秤桿重量）
wp, ap, wb, ab, wc = 3.0, 6.0, 1.0, 4.0, 4.0
z = (wp * ap - wb * ab) / wc
mg2 = 2.0 * g
x2 = ((wp + mg2) * ap - wb * ab) / wc
step = 1.0 * g * ap / wc
Q.append(sq(3,
    r'一把桿秤以繩吊在懸點 P。秤盤重 3.0 N，掛在 P 左面 6.0 cm 處；秤桿重 1.0 N，重心在 P 右面 4.0 cm 處；秤砣重 4.0 N，可在 P 右面沿秤桿移動，如圖所示。（取 $g=9.81$ m s$^{-2}$）',
    r'A steelyard is hung by a string at point P. The pan weighs 3.0 N and hangs 6.0 cm to the left of P; the beam weighs 1.0 N with its centre of gravity 4.0 cm to the right of P; the counterpoise weighs 4.0 N and slides along the beam to the right of P, as shown. (Take $g=9.81$ m s$^{-2}$.)',
    [P(2, 3, r'求「0 kg」刻度與 P 的距離。', r'Find the distance of the "0 kg" mark from P.',
       r'$3.0\times6.0=1.0\times4.0+4.0z$ (1M)；$z=%s$ cm (1A)' % sf(z, 2), r'$3.0\times6.0=1.0\times4.0+4.0z$ (1M); $z=%s$ cm (1A)' % sf(z, 2), '1M+1A'),
     P(2, 3, r'秤盤上放了 2.0 kg 的貨物。秤砣應放在 P 右面多遠處？', r'Goods of 2.0 kg are placed on the pan. How far to the right of P should the counterpoise be?',
       r'$(3.0+2.0\times9.81)\times6.0=1.0\times4.0+4.0x$ (1M)；$x=%s$ cm (1A)' % sf(x2), r'$(3.0+2.0\times9.81)\times6.0=1.0\times4.0+4.0x$ (1M); $x=%s$ cm (1A)' % sf(x2), '1M+1A'),
     P(2, 3, r'證明秤桿上表示每 1 kg 的刻度間距相等，並求這間距。', r'Show that the marks for every 1 kg on the beam are equally spaced, and find the spacing.',
       r'$x=z+\dfrac{mg\times6.0}{4.0}$，$x$ 隨 $m$ 線性增加 (1)；間距 $=\dfrac{9.81\times6.0}{4.0}=%s$ cm (1)' % sf(step), r'$x=z+\dfrac{mg\times6.0}{4.0}$, so $x$ increases linearly with $m$ (1); spacing $=\dfrac{9.81\times6.0}{4.0}=%s$ cm (1)' % sf(step), '1+1')],
    **figs(lambda L: steelyard(L, '6.0 cm', '$x$', W[L]['cp'] + ' 4.0 N', W[L]['pan'] + ' 3.0 N'))))

# sq28 易：壓罐器（文字）
R4, d1, d2 = 300, 6.0, 36
F = R4 * d1 / d2
F30 = R4 * d1 / 30
Q.append(sq(1,
    r'一部壓罐器的手柄是一枝以 O 為轉軸的輕槓桿。要把汽水罐壓扁，手柄須在離 O 6.0 cm 處對罐施加 300 N 的力。一名學生在手柄上離 O 36 cm 處豎直向下按，手柄保持水平。',
    r'The handle of a can crusher is a light lever pivoted at O. To crush a can, the handle must exert 300 N on the can at 6.0 cm from O. A student pushes vertically down on the handle at 36 cm from O; the handle is horizontal.',
    [P(2, 3, r'求學生所需的力。', r'Find the force the student needs.',
       r'$F\times36=300\times6.0$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times36=300\times6.0$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(1, 2, r'若學生改在離 O 30 cm 處按，所需的力是多少？', r'If the student pushes at 30 cm from O instead, what force is needed?',
       r'$F^\prime=\dfrac{300\times6.0}{30}=%s$ N (1)' % sf(F30, 2), r'$F^\prime=\dfrac{300\times6.0}{30}=%s$ N (1)' % sf(F30, 2), '1')]))

# sq29 中：小孩拿起袋子
m1, r1, m2, r2, mb = 40, 1.5, 30, 2.0, 5.0
r2n = m1 * r1 / (m2 + mb)
r1n = (m2 + mb) * r2 / m1
Q.append(sq(2,
    r'一塊輕蹺蹺板在中點承托。質量 40 kg 的小孩 A 坐在支點左面 1.5 m 處，質量 30 kg 的小孩 B 坐在支點右面 2.0 m 處，如圖所示。',
    r'A light see-saw is supported at its mid-point. Child A of mass 40 kg sits 1.5 m to the left of the pivot and child B of mass 30 kg sits 2.0 m to the right of the pivot, as shown.',
    [P(1, 2, r'證明蹺蹺板平衡。', r'Show that the see-saw balances.',
       r'$40g\times1.5=60g$ N m $=30g\times2.0$ (1)', r'$40g\times1.5=60g$ N m $=30g\times2.0$ (1)', '1'),
     P(2, 3, r'B 拿起一個 5.0 kg 的袋（袋跟他在同一位置）。A 不動，B 應坐在支點右面多遠處，蹺蹺板才再次平衡？', r'B picks up a 5.0 kg bag (the bag is at B’s position). If A stays still, how far to the right of the pivot should B sit to balance the see-saw again?',
       r'$(30+5.0)d=40\times1.5$ (1M)；$d=%s$ m (1A)' % sf(r2n), r'$(30+5.0)d=40\times1.5$ (1M); $d=%s$ m (1A)' % sf(r2n), '1M+1A'),
     P(2, 3, r'若 B 拿着袋留在 2.0 m 處，A 應坐在支點左面多遠處？', r'If B stays at 2.0 m holding the bag, how far to the left of the pivot should A sit?',
       r'$40d^\prime=35\times2.0$ (1M)；$d^\prime=%s$ m (1A)' % sf(r1n), r'$40d^\prime=35\times2.0$ (1M); $d^\prime=%s$ m (1A)' % sf(r1n), '1M+1A')],
    **figs(lambda L: lev(0, 8.4, 4, 'tri', [('b', 1.0, 'A', 0.7), ('b', 8.0, 'B', 0.7)],
                         [(1.0, 4.0, '1.5 m', -0.95), (4.0, 8.0, '2.0 m', -0.95)], plab=W[L]['pivot']))))

# sq30 難：夾子
Rt, d1, d2 = 3.0, 6.0, 20
F = Rt * d2 / d1
F10 = Rt * d2 / 10
Q.append(sq(3,
    r'一個輕夾子長 20 cm，兩臂在 O 點以鉸鏈相連。一名學生用手指在離 O 6.0 cm 處向兩臂施力，力與臂垂直，夾子末端夾着一塊冰塊，如圖所示。要夾穩冰塊，每枝臂的末端須對冰塊施加 3.0 N 的力。',
    r'A light pair of tongs 20 cm long has two arms hinged at O. A student presses the arms with forces perpendicular to them at 6.0 cm from O, and the tips grip an ice cube, as shown. To hold the ice cube firmly, the tip of each arm must exert 3.0 N on it.',
    [P(2, 3, r'求手指在每枝臂上須施加的力 $F$。', r'Find the force $F$ the fingers must apply on each arm.',
       r'$F\times6.0=3.0\times20$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times6.0=3.0\times20$ (1M); $F=%s$ N (1A)' % sf(F, 2), '1M+1A'),
     P(2, 3, r'用夾子夾冰塊所需的力比直接用手指夾冰塊還要大。解釋原因，並指出用夾子的一個好處。', r'Using the tongs needs a larger force than gripping the ice with the fingers directly. Explain why, and state one advantage of using tongs.',
       r'手指的力臂（6.0 cm）比冰塊的力臂（20 cm）小，所以手指的力要較大 (1)；好處：手不用接觸冰塊／夾子末端移動的距離較大，可夾較遠或較大的物件 (1)',
       r'The finger’s arm (6.0 cm) is smaller than the ice cube’s arm (20 cm), so the finger force must be larger (1); advantage: the hand need not touch the ice / the tips move a larger distance (1)', '1+1'),
     P(1, 2, r'若學生改在離 O 10 cm 處按，求所需的力。', r'If the student presses at 10 cm from O instead, find the force needed.',
       r'$F^\prime=\dfrac{3.0\times20}{10}=%s$ N (1)' % sf(F10, 2), r'$F^\prime=\dfrac{3.0\times20}{10}=%s$ N (1)' % sf(F10, 2), '1')],
    **figs(lambda L: tongs(L, '6.0 cm', '20 cm', '$F$', W[L]['ice']))))

# =====================================================================
# S 20 題
# =====================================================================

# s1 易
W1, d1, W2 = 420, 1.2, 280
d2 = W1 * d1 / W2
Q.append(s(1, 2, 3,
    r'一塊輕蹺蹺板在中點承托。重 420 N 的小孩坐在支點左面 1.2 m 處。重 280 N 的小孩應坐在支點右面多遠處，蹺蹺板才平衡？',
    r'A light see-saw is supported at its mid-point. A child of weight 420 N sits 1.2 m to the left of the pivot. How far to the right of the pivot should a child of weight 280 N sit to balance the see-saw?',
    r'$280d=420\times1.2$ (1M)；$d=%s$ m (1A)' % sf(d2, 2), r'$280d=420\times1.2$ (1M); $d=%s$ m (1A)' % sf(d2, 2)))

# s2 易
F1, d1, d2 = 9.0, 0.16, 0.24
W_ = F1 * d1 / d2
Q.append(s(1, 2, 3,
    r'一枝輕桿以支點承托。9.0 N 的重物掛在支點左面 16 cm 處，重量 $W$ 的重物掛在支點右面 24 cm 處，桿保持水平。求 $W$。',
    r'A light rod is supported by a pivot. A 9.0 N load hangs 16 cm to the left of the pivot and a load of weight $W$ hangs 24 cm to the right of the pivot. The rod is horizontal. Find $W$.',
    r'$W\times24=9.0\times16$ (1M)；$W=%s$ N (1A)' % sf(W_, 2), r'$W\times24=9.0\times16$ (1M); $W=%s$ N (1A)' % sf(W_, 2)))

# s3 易：撬棍
R, a, b = 1200, 0.12, 0.96
F = R * a / b
Q.append(s(1, 2, 3,
    r'一名學生用一枝輕撬棍撬起一個木箱。木箱對撬棍的力是 1200 N，作用於支點一面 0.12 m 處；學生在支點另一面 0.96 m 處豎直向下施力，兩個力都與撬棍垂直。求學生所需的最小力。',
    r'A student uses a light crowbar to lift a wooden crate. The crate exerts 1200 N on the crowbar at 0.12 m on one side of the pivot; the student pushes vertically down at 0.96 m on the other side; both forces are perpendicular to the crowbar. Find the minimum force the student needs.',
    r'$F\times0.96=1200\times0.12$ (1M)；$F=%s$ N (1A)' % sf(F), r'$F\times0.96=1200\times0.12$ (1M); $F=%s$ N (1A)' % sf(F)))

# s4 中：三名小孩
m1, r1, m2, r2, r3 = 24, 1.8, 16, 0.60, 1.5
m3 = (m1 * r1 + m2 * r2) / r3
Q.append(s(2, 2, 3,
    r'一塊輕蹺蹺板在中點承托。質量 24 kg 的小孩坐在支點左面 1.8 m 處，質量 16 kg 的小孩坐在支點左面 0.60 m 處。要在支點右面 1.5 m 處坐一名多重的小孩（以 kg 表示），蹺蹺板才平衡？',
    r'A light see-saw is supported at its mid-point. A 24 kg child sits 1.8 m to the left of the pivot and a 16 kg child sits 0.60 m to the left of the pivot. What mass of child (in kg) must sit 1.5 m to the right of the pivot to balance the see-saw?',
    r'$1.5m=24\times1.8+16\times0.60$ (1M)；$m=%s$ kg (1A)' % sf(m3), r'$1.5m=24\times1.8+16\times0.60$ (1M); $m=%s$ kg (1A)' % sf(m3)))

# s5 易：米尺
w1, x1, w2 = 0.80, 35, 0.50
d = w1 * (50 - x1) / w2
Q.append(s(1, 2, 3,
    r'一把均勻米尺以 50 cm 刻度處的支點承托。0.80 N 的砝碼掛在 35 cm 刻度處。0.50 N 的砝碼應掛在哪個刻度，米尺才水平？',
    r'A uniform metre rule is supported by a pivot at the 50 cm mark. A 0.80 N mass hangs at the 35 cm mark. At which mark should a 0.50 N mass hang so that the rule is horizontal?',
    r'$0.50d=0.80\times15$，$d=%s$ cm (1M)；刻度 $=50+24=%s$ cm (1A)' % (sf(d, 2), sf(50 + d, 2)), r'$0.50d=0.80\times15$, $d=%s$ cm (1M); mark $=50+24=%s$ cm (1A)' % (sf(d, 2), sf(50 + d, 2))))

# s6 中：前臂
m, xl, xm = 5.0, 0.34, 0.050
F = m * g * xl / xm
Q.append(s(2, 2, 3,
    r'一名學生手持 5.0 kg 的啞鈴，前臂水平。把前臂當作以肘關節為支點的輕桿：啞鈴離肘關節 0.34 m，二頭肌在離肘關節 0.050 m 處豎直向上拉前臂。求二頭肌的拉力。（取 $g=9.81$ m s$^{-2}$）',
    r'A student holds a 5.0 kg dumbbell with the forearm horizontal. Treat the forearm as a light rod pivoted at the elbow: the dumbbell is 0.34 m from the elbow, and the biceps pulls vertically upwards at 0.050 m from the elbow. Find the pull of the biceps. (Take $g=9.81$ m s$^{-2}$.)',
    r'$0.050F=5.0\times9.81\times0.34$ (1M)；$F=%s$ N (1A)' % sf(F), r'$0.050F=5.0\times9.81\times0.34$ (1M); $F=%s$ N (1A)' % sf(F)))

# s7 中：手推車（質量）
mt, d1, d2 = 90, 0.50, 1.60
F = mt * g * d1 / d2
Q.append(s(2, 2, 3,
    r'一架手推車連貨物的總質量為 90 kg，總重量的作用線與輪軸的水平距離為 0.50 m。工人在離輪軸水平距離 1.60 m 的把手末端豎直向上施力，把車抬起並保持靜止。求工人施加的力。（取 $g=9.81$ m s$^{-2}$）',
    r'A wheelbarrow and its load have a total mass of 90 kg; the line of action of the total weight is 0.50 m horizontally from the axle. A worker lifts the handles with a vertical upward force at their ends, 1.60 m horizontally from the axle, and holds the wheelbarrow at rest. Find the force applied by the worker. (Take $g=9.81$ m s$^{-2}$.)',
    r'$F\times1.60=90\times9.81\times0.50$ (1M)；$F=%s$ N (1A)' % sf(F), r'$F\times1.60=90\times9.81\times0.50$ (1M); $F=%s$ N (1A)' % sf(F),
    **figs(lambda L: wheelbarrow(L, '0.50 m', '1.60 m', '$F$', '$mg$'))))

# s8 易：胡桃鉗
F, d1, d2 = 25, 2.0, 16
R = F * d2 / d1
Q.append(s(1, 2, 3,
    r'一個輕胡桃鉗的兩臂在 O 點以鉸鏈相連。胡桃放在離 O 2.0 cm 處，手在離 O 16 cm 處向每枝臂施加 25 N 的力，力與臂垂直。求每枝臂對胡桃施加的力。',
    r'A light nutcracker has two arms hinged at O. A nut is 2.0 cm from O and the hand applies a force of 25 N perpendicular to each arm at 16 cm from O. Find the force exerted on the nut by each arm.',
    r'$R\times2.0=25\times16$ (1M)；$R=%s$ N (1A)' % sf(R), r'$R\times2.0=25\times16$ (1M); $R=%s$ N (1A)' % sf(R)))

# s9 易：開瓶器
Rb, d1, d2 = 120, 1.0, 8.0
F = Rb * d1 / d2
Q.append(s(1, 2, 3,
    r'用開瓶器打開瓶蓋時，開瓶器繞壓着瓶蓋頂的 A 點轉動。瓶蓋邊緣在離 A 1.0 cm 處對開瓶器施加 120 N 的力；手在離 A 8.0 cm 處施力，兩個力都與手柄垂直。求所需的手力。',
    r'When a bottle opener is used, it turns about point A where it presses on the top of the cap. The edge of the cap exerts 120 N on the opener at 1.0 cm from A; the hand applies a force at 8.0 cm from A; both forces are perpendicular to the handle. Find the hand force needed.',
    r'$F\times8.0=120\times1.0$ (1M)；$F=%s$ N (1A)' % sf(F, 2), r'$F\times8.0=120\times1.0$ (1M); $F=%s$ N (1A)' % sf(F, 2)))

# s10 中：桿秤
a, Mc, m = 5.0, 0.40, 2.6
x = m * a / Mc
Q.append(s(2, 2, 3,
    r'一把桿秤的秤盤掛在懸點 P 左面 5.0 cm 處，0.40 kg 的秤砣在 P 右面移動。秤盤空着時秤砣在 P 點秤桿便水平。秤盤上放 2.6 kg 的魚時，秤砣應放在 P 右面多遠處？',
    r'The pan of a steelyard hangs 5.0 cm to the left of the hanging point P, and a 0.40 kg counterpoise moves to the right of P. With the pan empty the beam is horizontal when the counterpoise is at P. Where should the counterpoise be placed when a 2.6 kg fish is on the pan?',
    r'$0.40x=2.6\times5.0$ (1M)；$x=%s$ cm（P 右面）(1A)' % sf(x, 2), r'$0.40x=2.6\times5.0$ (1M); $x=%s$ cm to the right of P (1A)' % sf(x, 2)))

# s11 中：求支點位置
F1, F2, Lr = 18, 27, 1.5
x = F2 * Lr / (F1 + F2)
Q.append(s(2, 3, 4,
    r'一枝長 1.5 m 的輕桿，左端掛 18 N 的重物，右端掛 27 N 的重物。求支點應放在離左端多遠處，桿才保持水平。',
    r'A light rod 1.5 m long has an 18 N load at its left end and a 27 N load at its right end. Find how far from the left end the pivot should be placed so that the rod stays horizontal.',
    r'設離左端 $x$：$18x=27(1.5-x)$ (1M+1M)；$x=%s$ m (1A)' % sf(x, 2), r'Let it be $x$ from the left end: $18x=27(1.5-x)$ (1M+1M); $x=%s$ m (1A)' % sf(x, 2)))

# s12 難：蹺蹺板加向下推力
W1, r1, W2, r2, rF = 480, 1.8, 300, 2.0, 1.2
F = (W1 * r1 - W2 * r2) / rF
Q.append(s(3, 3, 4,
    r'一塊輕蹺蹺板在中點承托。重 480 N 的小孩坐在支點左面 1.8 m 處，重 300 N 的小孩坐在支點右面 2.0 m 處。另一人在支點右面 1.2 m 處豎直向下按蹺蹺板令它平衡。求向下按的力。',
    r'A light see-saw is supported at its mid-point. A child of weight 480 N sits 1.8 m to the left of the pivot and a child of weight 300 N sits 2.0 m to the right. Another person pushes vertically down on the see-saw 1.2 m to the right of the pivot to balance it. Find the downward push.',
    r'逆時針 $=480\times1.8=864$ N m；順時針 $=300\times2.0+1.2F$ (1M)；$864=600+1.2F$ (1M)；$F=%s$ N (1A)' % sf(F),
    r'Anticlockwise $=480\times1.8=864$ N m; clockwise $=300\times2.0+1.2F$ (1M); $864=600+1.2F$ (1M); $F=%s$ N (1A)' % sf(F)))

# s13 中：桔槔
Wb, d1, d2 = 160, 2.2, 1.1
C = Wb * d1 / d2
Q.append(s(2, 2, 3,
    r'一個桔槔的輕木桿可繞柱頂 O 轉動。重 160 N 的滿桶水掛在 O 一面 2.2 m 處，平衡重石塊綁在 O 另一面 1.1 m 處。若木桿剛好平衡，求石塊的重量。',
    r'The light pole of a shadoof can turn about O at the top of a post. A full bucket of weight 160 N hangs 2.2 m on one side of O and a counterweight stone is tied 1.1 m on the other side. If the pole just balances, find the weight of the stone.',
    r'$C\times1.1=160\times2.2$ (1M)；$C=%s$ N (1A)' % sf(C), r'$C\times1.1=160\times2.2$ (1M); $C=%s$ N (1A)' % sf(C),
    **figs(lambda L: shadoof(L, '2.2 m', '1.1 m', '160 N', '$C$'))))

# s14 易：夾子
F, d1, d2 = 9.0, 5.0, 15
R = F * d1 / d2
Q.append(s(1, 2, 3,
    r'一個輕麵包夾的兩臂在 O 點以鉸鏈相連。手指在離 O 5.0 cm 處向每枝臂施加 9.0 N 的力，夾子末端離 O 15 cm，夾着一塊麵包。力都與臂垂直。求每枝臂對麵包施加的力。',
    r'A light pair of bread tongs has two arms hinged at O. The fingers apply 9.0 N to each arm at 5.0 cm from O, and the tips, 15 cm from O, grip a piece of bread. All forces are perpendicular to the arms. Find the force exerted on the bread by each arm.',
    r'$R\times15=9.0\times5.0$ (1M)；$R=%s$ N (1A)' % sf(R, 2), r'$R\times15=9.0\times5.0$ (1M); $R=%s$ N (1A)' % sf(R, 2)))

# s15 中：汽車煞車踏板
Ff, d2, d1 = 200, 30, 5.0
R = Ff * d2 / d1
Q.append(s(2, 2, 3,
    r'汽車的煞車踏板是一枝以 O 為轉軸的輕槓桿。司機的腳在離 O 30 cm 處施加 200 N 的力，推桿在離 O 5.0 cm 處連接踏板，兩個力都與踏板垂直。求踏板對推桿施加的力。',
    r'The brake pedal of a car is a light lever pivoted at O. The driver’s foot applies 200 N at 30 cm from O, and the push rod is connected to the pedal at 5.0 cm from O; both forces are perpendicular to the pedal. Find the force exerted by the pedal on the push rod.',
    r'$R\times5.0=200\times30$ (1M)；$R=%s$ N (1A)' % sf(R), r'$R\times5.0=200\times30$ (1M); $R=%s$ N (1A)' % sf(R)))

# s16 難：不等臂天平
ma, mb = 250, 256
mt = math.sqrt(ma * mb)
Q.append(s(3, 3, 4,
    r'一個兩臂不等長的天平（橫樑及秤盤的質量可忽略）。一件物件放在左秤盤時，右秤盤要放 250 g 的砝碼才平衡；物件放在右秤盤時，左秤盤要放 256 g 的砝碼才平衡。求物件的真正質量。',
    r'A balance has arms of unequal length (the masses of the beam and pans are negligible). With an object on the left pan, 250 g on the right pan balances it; with the object on the right pan, 256 g on the left pan balances it. Find the true mass of the object.',
    r'設兩臂長 $a$、$b$：$ma=250b$ (1M)；$256a=mb$ (1M)；$m^2=250\times256$，$m=%s$ g (1A)' % sf(mt),
    r'Let the arms be $a$ and $b$: $ma=250b$ (1M); $256a=mb$ (1M); $m^2=250\times256$, $m=%s$ g (1A)' % sf(mt)))

# s17 中：兩層吊飾
ml, a, b = 50, 12, 20
M = ml * a / b
Q.append(s(2, 2, 3,
    r'一個吊飾的上桿是一枝輕桿，以繩在 X 點吊起。上桿左端離 X 12 cm，吊着一個總質量 50 g 的下層吊飾（已平衡）；上桿右端離 X 20 cm，掛着一件裝飾物。上桿保持水平，求右端裝飾物的質量。',
    r'The upper rod of a mobile is a light rod hung by a string at X. Its left end, 12 cm from X, supports a balanced lower section of total mass 50 g; its right end, 20 cm from X, carries an ornament. The upper rod is horizontal. Find the mass of the ornament at the right end.',
    r'$M\times20=50\times12$ (1M)；$M=%s$ g (1A)' % sf(M, 2), r'$M\times20=50\times12$ (1M); $M=%s$ g (1A)' % sf(M, 2)))

# s18 易：彈簧秤
Wl, dl, ds = 15, 0.20, 0.75
T_ = Wl * dl / ds
Q.append(s(1, 2, 3,
    r'一枝輕桿的一端以轉軸 O 固定。15 N 的重物掛在離 O 0.20 m 處，彈簧秤在離 O 0.75 m 處豎直向上拉着桿，桿保持水平。求彈簧秤的讀數。',
    r'A light rod is pivoted at one end O. A 15 N load hangs 0.20 m from O and a spring balance pulls the rod vertically upwards at 0.75 m from O. The rod is horizontal. Find the reading of the spring balance.',
    r'$T\times0.75=15\times0.20$ (1M)；$T=%s$ N (1A)' % sf(T_, 2), r'$T\times0.75=15\times0.20$ (1M); $T=%s$ N (1A)' % sf(T_, 2)))

# s19 中：米尺兩面有重物，同一面向上拉
Mac = 2.5 * 0.30
Mcw = 1.0 * 0.30
Fs = (Mac - Mcw) / 0.10
Q.append(s(2, 3, 4,
    r'一把均勻米尺以 50 cm 刻度處的支點承托。2.5 N 的重物掛在 20 cm 刻度處，1.0 N 的重物掛在 80 cm 刻度處。一個彈簧秤在 40 cm 刻度處豎直向上拉米尺，使米尺保持水平。求彈簧秤的讀數。',
    r'A uniform metre rule is supported by a pivot at the 50 cm mark. A 2.5 N load hangs at the 20 cm mark and a 1.0 N load hangs at the 80 cm mark. A spring balance pulls the rule vertically upwards at the 40 cm mark to keep it horizontal. Find the reading of the spring balance.',
    r'逆時針：$2.5\times0.30=0.75$ N m；順時針：$1.0\times0.30+0.10F$ (1M)；$0.75=0.30+0.10F$ (1M)；$F=%s$ N (1A)' % sf(Fs, 2),
    r'Anticlockwise: $2.5\times0.30=0.75$ N m; clockwise: $1.0\times0.30+0.10F$ (1M); $0.75=0.30+0.10F$ (1M); $F=%s$ N (1A)' % sf(Fs, 2),
    **figs(lambda L: lev(0, 8, 4, 'tri', [('m', 1.6, 0.6, '2.5 N'), ('m', 6.4, 0.6, '1.0 N'), ('s', 3.2, W[L]['sb'])],
                         ruler=[(0, '0'), (1.6, '20'), (3.2, '40'), (4, '50'), (6.4, '80'), (8, '100')], top=2.6))))

# s20 難：前臂最大負荷
Fmx, xm, Wf, xf, xl = 1500, 0.045, 18, 0.15, 0.33
Wmax = (Fmx * xm - Wf * xf) / xl
Q.append(s(3, 3, 4,
    r'一名學生的前臂保持水平。前臂重 18 N，重量作用於離肘關節 0.15 m 處；二頭肌在離肘關節 0.045 m 處豎直向上拉前臂，最大拉力為 1500 N。手上的物件離肘關節 0.33 m。求他用這個姿勢最多能托起多重的物件。',
    r'A student holds his forearm horizontal. The forearm weighs 18 N, acting 0.15 m from the elbow; the biceps pulls vertically upwards at 0.045 m from the elbow with a maximum pull of 1500 N. An object in the hand is 0.33 m from the elbow. Find the heaviest object he can hold in this position.',
    r'$1500\times0.045=18\times0.15+0.33W$ (1M+1M)；$W=%s$ N (1A)' % sf(Wmax),
    r'$1500\times0.045=18\times0.15+0.33W$ (1M+1M); $W=%s$ N (1A)' % sf(Wmax)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('principle', 'MC'): 50, ('principle', 'SQ'): 30, ('principle', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算幾個關鍵數值
    assert sf(320 * 1.8 / 480, 2) == '1.2' and sf(900 * 0.15 / 1.35) == '100'
    assert sf(3.0 * 9.81 * 0.32 / 0.04) == '235' and sf((15 * 0.15 + 40 * 0.35) / 0.045) == '361'
    assert sf((50 * 0.30 + 20 * 0.14) / 0.040) == '445' and sf(math.sqrt(400 * 441)) == '420'
    assert sf((1500 * 0.045 - 18 * 0.15) / 0.33) == '196' and sf(0.525 / 0.20) == '2.63'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
