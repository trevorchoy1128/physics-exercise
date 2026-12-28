# C3 新題 批次 C3-b7：透鏡公式、量度焦距及應用、成像特點（綜合題及難題：u–v 圖像分析、移動物體時像的變化、應用情境）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb

TOPICS = {
    'formula': {'zh': '透鏡公式', 'en': 'Lens formula'},
    'exp': {'zh': '量度焦距及應用', 'en': 'Measuring focal length and applications'},
    'image': {'zh': '成像特點', 'en': 'Image formation by lenses'},
}


# ---------------- 數字 ----------------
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
    s = '%.*f' % (max(d, 0), v)
    return s.replace('-', '−') if False else s


def img_v(u, f):
    """透鏡公式求 v（實正虛負）。"""
    return 1 / (1 / f - 1 / u)


def obj_u(v, f):
    return 1 / (1 / f - 1 / v)


def foc(u, v):
    return 1 / (1 / u + 1 / v)


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>=Stealth]'
END = r'\end{tikzpicture}'
AR = r'{Stealth[length=2.2mm,width=1.8mm]}'
ARR = r'{Stealth[length=2.2mm,width=1.8mm,reversed]}'


def lens(x, h, conv=True, lab=None, y0=0):
    """透鏡符號：凸透鏡雙箭咀向外，凹透鏡雙箭咀向內。"""
    a = AR if conv else ARR
    b = r'\draw[line width=1pt,%s-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (a, a, x, y0 - h, x, y0 + h)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y0 + h + 0.05, lab)
    return b


def hlens(x, y, w, conv=True):
    a = AR if conv else ARR
    return r'\draw[line width=1pt,%s-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (a, a, x - w, y, x + w, y)


def ray(x1, y1, x2, y2, opt='thick'):
    """光線，箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def arrow_obj(x, h, lab=None, dashed=False, side='above'):
    st_ = 'line width=1.1pt,-' + AR + (',dash pattern=on 3pt off 2pt' if dashed else '')
    b = r'\draw[%s] (%.3f,0) -- (%.3f,%.3f);' % (st_, x, x, h)
    if lab:
        pos = 'above' if h > 0 else 'below'
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, h, lab)
    return b


def mark(x, lab, pos='below'):
    return r'\draw (%.3f,-0.08) -- (%.3f,0.08); \node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%s) {%s};' % (
        x, x, pos, x, '-0.08' if pos == 'below' else '0.08', lab)


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.24) (%.3f,%.3f) -- ++(0,0.24);' % (x1, y - 0.12, x2, y - 0.12))


def screen(x, h, lab=None):
    b = r'\fill[gray!35] (%.3f,%.3f) rectangle (%.3f,%.3f); \draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (
        x, -h, x + 0.14, h, x, -h, x + 0.14, h)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + 0.07, h, lab)
    return b


def tab(rows, spec=None):
    spec = spec or '|' + '|'.join(['c'] * len(rows[0])) + '|'
    t = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        t += ' & '.join(r) + r'\\\hline '
    return t + r'\end{tabular}}'


def graph(xlab, ylab, nx, ny, xv, yv, xt, yt, xfmt, yfmt, pts=(), lines=(), curves=(), extra='', sq=0.25, origin='O'):
    """方格圖：nx×ny 小格（正方形，邊長 sq cm）；xv、yv：每小格代表的數值；
    xt、yt：每隔幾小格標刻度；xfmt、yfmt：刻度數值格式函數。座標以數值輸入。"""
    W, H = nx * sq, ny * sq
    X = lambda v: v / xv * sq
    Y = lambda v: v / yv * sq
    b = PIC
    b += r'\draw[gray!35,line width=0.2pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (sq, W, H)
    b += r'\draw[gray!75,line width=0.45pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (sq * 5, W, H)
    b += r'\draw[line width=0.8pt,->] (0,0) -- (%.3f,0) node[below left,inner sep=3pt,yshift=-10pt] {%s};' % (W + 0.4, xlab)
    b += r'\draw[line width=0.8pt,->] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (H + 0.4, ylab)
    for i in range(xt, nx + 1, xt):
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=2pt,font=\footnotesize] {%s};' % (i * sq, i * sq, xfmt(i * xv))
    for j in range(yt, ny + 1, yt):
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=2pt,font=\footnotesize] {%s};' % (j * sq, j * sq, yfmt(j * yv))
    if origin:
        b += r'\node[below left,inner sep=2pt,font=\footnotesize] at (0,0) {%s};' % origin
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), Y(y1), X(x2), Y(y2))
    for c in curves:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(a), Y(c_)) for a, c_ in c)
    for x, y in pts:
        px, py = X(x), Y(y)
        b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
            px - 0.08, py - 0.08, px + 0.08, py + 0.08, px - 0.08, py + 0.08, px + 0.08, py - 0.08)
    b += extra
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def T(L, zh, en):
    return zh if L == 'zh' else en


# ---- 特定裝置圖 ----
def bench(L, u=None, v=None, D=None, conv=True, scr=True, olab=None, xs=(0, 3.0, 8.0), lens_lab='L', note=None):
    """光具座：物體在 xs[0]、透鏡在 xs[1]、屏幕在 xs[2]（不按比例）。"""
    x0, x1, x2 = xs
    b = PIC
    b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (x0 - 0.3, x2 + 0.4)
    b += arrow_obj(x0, 1.0, olab or T(L, '物體 O', 'object O'))
    b += lens(x1, 1.3, conv, lens_lab)
    if scr:
        b += screen(x2, 1.4, T(L, '屏幕', 'screen'))
    y = -1.75
    if u:
        b += dimh(x0, x1, y, u)
    if v:
        b += dimh(x1, x2, y, v)
    if D:
        b += dimh(x0, x2, y - 0.75, D)
    if note:
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((x0 + x2) / 2, 2.0, note)
    return b + END


def projector(L, u=None, v=None, slide_lab=None):
    b = PIC
    b += bulb(0.0, 0.0, 0.9)
    b += r'\node[below,inner sep=2pt] at (0,-0.95) {%s};' % T(L, '燈', 'lamp')
    b += r'\draw[dashed,gray] (0.5,0) -- (5.2,0) (5.8,0) -- (8.6,0);'
    b += r'\draw[line width=1.6pt] (1.4,-0.45) -- (1.4,0.45); \node[above,inner sep=2pt] at (1.4,0.45) {%s};' % (slide_lab or T(L, '幻燈片', 'slide'))
    b += lens(2.8, 0.8, True, T(L, '鏡頭', 'lens'))
    b += r'\draw (5.35,-0.15) -- (5.55,0.15) (5.55,-0.15) -- (5.75,0.15);'
    b += screen(8.6, 1.6, T(L, '屏幕', 'screen'))
    if u:
        b += dimh(1.4, 2.8, -1.25, u)
    if v:
        b += dimh(2.8, 8.6, -2.0, v)
    return b + END


def camera(L, u=None, v=None, person=True, sensor_lab=None):
    b = PIC
    b += r'\draw[thick] (5.2,-0.9) rectangle (7.0,0.9);'
    b += lens(5.2, 0.75, True, None)
    b += r'\node[above,inner sep=2pt] at (5.2,0.95) {%s};' % T(L, '鏡頭', 'lens')
    b += r'\draw[line width=2pt] (6.85,-0.6) -- (6.85,0.6); \node[right,align=left,font=\footnotesize] at (7.05,0) {%s};' % (sensor_lab or T(L, '感光元件', 'image\\\\sensor'))
    b += r'\draw[dashed,gray] (0,0) -- (6.85,0);'
    if person:
        b += arrow_obj(0.2, 1.4, T(L, '物體', 'object'))
    b += r'\draw (2.6,-0.15) -- (2.8,0.15) (2.8,-0.15) -- (3.0,0.15);'
    if u:
        b += dimh(0.2, 5.2, -1.45, u)
    if v:
        b += dimh(5.2, 6.85, -2.15, v)
    return b + END


def magnifier(L, h_lab, eye=True, paper=None):
    """側視：放大鏡水平放在紙上方。"""
    b = PIC
    b += r'\fill[gray!25] (-2.2,-0.12) rectangle (2.2,0); \draw (-2.2,-0.12) rectangle (2.2,0);'
    b += r'\node[below,inner sep=2pt] at (0,-0.12) {%s};' % (paper[0 if L == 'zh' else 1] if paper else T(L, '紙上的文字', 'printed words on paper'))
    b += hlens(0, 2.0, 1.3, True)
    b += r'\node[right,inner sep=3pt] at (1.3,2.0) {%s};' % T(L, '放大鏡', 'magnifying glass')
    b += r'\draw[gray] (-1.95,2.0) -- (-1.3,2.0);' + r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-1.75,0) -- (-1.75,2.0) node[midway,left,inner sep=2pt] {%s};' % h_lab
    if eye:
        b += r'\draw[thick] (-0.35,3.35) .. controls (-0.1,3.05) and (0.1,3.05) .. (0.35,3.35) .. controls (0.1,3.6) and (-0.1,3.6) .. (-0.35,3.35);'
        b += r'\fill (0,3.32) circle (0.08); \node[right,inner sep=4pt] at (0.35,3.35) {%s};' % T(L, '眼', 'eye')
    return b + END


def distant(L, v_lab):
    b = PIC
    b += r'\draw[thick] (0,-0.9) rectangle (1.0,0.9); \draw (0.5,-0.9) -- (0.5,0.9) (0,0) -- (1.0,0);'
    b += r'\node[below,align=center,font=\footnotesize] at (0.5,-0.95) {%s};' % T(L, '遠處的窗', 'distant\\\\window')
    for yy in (-0.4, 0, 0.4):
        b += ray(1.3, yy, 4.4, yy, 'thin')
    b += r'\draw (2.1,-0.15) -- (2.3,0.15) (2.3,-0.15) -- (2.5,0.15);'
    b += lens(4.6, 1.0, True, T(L, '凸透鏡', 'convex lens'))
    b += screen(6.9, 1.2, T(L, '白色屏幕', 'white screen'))
    b += dimh(4.6, 6.9, -1.55, v_lab)
    return b + END


Q = []

LF = r'$\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$'
# =====================================================================
# 透鏡公式 MC（17）
# =====================================================================
t = 'formula'
# F1 易
f, u = 18, 27
v = img_v(u, f)
Q.append(mc(1, t,
    r'一個物體放在焦距為 18 cm 的凸透鏡前 27 cm 處。像與透鏡的距離是多少？',
    r'An object is placed 27 cm in front of a convex lens of focal length 18 cm. What is the distance between the image and the lens?',
    sf(v, 2) + ' cm', [sf(1 / (1 / f + 1 / u), 2) + ' cm', sf(u - f, 2) + ' cm', sf(u + f, 2) + ' cm'], 'C',
    r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{27}=\dfrac{1}{54}$，$v=%s$ cm（正值，實像）。A：誤寫成 $\dfrac{1}{v}=\dfrac{1}{18}+\dfrac{1}{27}$；B：以 $u-f$ 計；D：以 $u+f$ 計。' % sf(v, 2),
    r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{27}=\dfrac{1}{54}$, $v=%s$ cm (positive: real image). A: wrongly uses $\dfrac{1}{v}=\dfrac{1}{18}+\dfrac{1}{27}$; B: uses $u-f$; D: uses $u+f$.' % sf(v, 2)))
assert abs(v - 54) < 1e-9

# F2 易：虛像求物距
f, v = 15, -30
u = obj_u(v, f)
Q.append(mc(1, t,
    r'一塊焦距為 15 cm 的凸透鏡形成一個虛像，像與透鏡相距 30 cm。物體與透鏡的距離是多少？',
    r'A convex lens of focal length 15 cm forms a virtual image 30 cm from the lens. What is the distance between the object and the lens?',
    sf(u, 2) + ' cm', [sf(obj_u(30, f), 2) + ' cm', '15 cm', '45 cm'], 'A',
    r'虛像 $v=-30$ cm：$\dfrac{1}{u}=\dfrac{1}{15}-\dfrac{1}{-30}=\dfrac{3}{30}$，$u=%s$ cm。B：漏了虛像的負號，當 $v=+30$ cm；C：以 $v-f$ 計；D：以 $v+f$ 計。' % sf(u, 2),
    r'Virtual image: $v=-30$ cm. $\dfrac{1}{u}=\dfrac{1}{15}-\dfrac{1}{-30}=\dfrac{3}{30}$, $u=%s$ cm. B: the negative sign of the virtual image is missed ($v=+30$ cm); C: uses $v-f$; D: uses $v+f$.' % sf(u, 2)))
assert abs(u - 10) < 1e-9

# F3 易：凹透鏡
f, u = -10, 15
v = img_v(u, f)
Q.append(mc(1, t,
    r'一個物體放在焦距為 10 cm 的凹透鏡前 15 cm 處。以「實正虛負」的符號規定，像距 $v$ 是多少？',
    r'An object is placed 15 cm in front of a concave lens of focal length 10 cm. Using the ‘real is positive’ sign convention, what is the image distance $v$?',
    '$-%s$ cm' % sf(-v, 1), ['$+%s$ cm' % sf(-v, 1), '$-30$ cm', '$+30$ cm'], 'B',
    r'凹透鏡 $f=-10$ cm：$\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{15}=-\dfrac{5}{30}$，$v=-6$ cm（虛像）。A：漏了負號；C：$f$ 取負但寫成 $\dfrac{1}{v}=\dfrac{1}{u}+\dfrac{1}{f}$；D：把 $f$ 當作 $+10$ cm 計算。',
    r'Concave lens: $f=-10$ cm. $\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{15}=-\dfrac{5}{30}$, $v=-6$ cm (virtual image). A: sign missed; C: uses $\dfrac{1}{v}=\dfrac{1}{u}+\dfrac{1}{f}$; D: takes $f=+10$ cm.'))
assert abs(v + 6) < 1e-9 and abs(1 / (1 / 15 + 1 / -10) + 30) < 1e-9 and abs(img_v(15, 10) - 30) < 1e-9

# F4 易：像高
ho, u, v = 3.0, 40, 60
hi = ho * v / u
Q.append(mc(1, t,
    r'一個高 3.0 cm 的物體放在凸透鏡前 40 cm 處，在透鏡另一邊 60 cm 處的屏幕上形成清晰的像。像高是多少？',
    r'An object 3.0 cm tall is placed 40 cm in front of a convex lens. A sharp image is formed on a screen 60 cm on the other side of the lens. What is the height of the image?',
    sf(hi, 2) + ' cm', [sf(ho * u / v, 2) + ' cm', sf(v / u, 2) + ' cm', sf(ho * v / (v - u), 2) + ' cm'], 'D',
    r'$m=\dfrac{v}{u}=\dfrac{60}{40}=1.5$，像高 $=1.5\times3.0=%s$ cm。A：用了 $\dfrac{u}{v}$；B：只求出放大率；C：誤用 $\dfrac{v}{v-u}$。' % sf(hi, 2),
    r'$m=\dfrac{v}{u}=\dfrac{60}{40}=1.5$, image height $=1.5\times3.0=%s$ cm. A: uses $\dfrac{u}{v}$; B: gives only the magnification; C: wrongly uses $\dfrac{v}{v-u}$.' % sf(hi, 2)))

# F5 中：符號規定判斷
Q.append(mc(2, t,
    r'以下是關於透鏡公式 ' + LF + r'（實正虛負）的陳述。哪些是正確的？\\(1) 凹透鏡的焦距 $f$ 取負值。\\(2) 算出 $v$ 為負值，表示像是虛像，與物體在透鏡的同一邊。\\(3) 算出 $v$ 為正值，表示像必定比物體大。',
    r'The following statements are about the lens formula ' + LF + r' (real is positive). Which of them are correct?\\(1) The focal length $f$ of a concave lens is taken as negative.\\(2) A negative value of $v$ means the image is virtual and on the same side of the lens as the object.\\(3) A positive value of $v$ means the image must be larger than the object.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(1)、(2) 正確。(3) 錯：$v$ 為正只表示實像；像的大小由 $m=\dfrac{v}{u}$ 決定，例如 $u>2f$ 時實像縮小。',
    r'(1) and (2) are correct. (3) is wrong: a positive $v$ only means a real image. The size depends on $m=\dfrac{v}{u}$; e.g. for $u>2f$ the real image is diminished.'))

# F6 中：放大鏡求 f
u, m = 8, 3
v = -m * u
f = foc(u, v)
Q.append(mc(2, t,
    r'一個物體放在凸透鏡前 8.0 cm 處，透過透鏡看到一個正立的虛像，像的大小是物體的 3 倍。透鏡的焦距是多少？',
    r'An object is placed 8.0 cm in front of a convex lens. An erect virtual image three times the size of the object is seen through the lens. What is the focal length of the lens?',
    sf(f, 2) + ' cm', [sf(foc(u, -v), 2) + ' cm', sf(-v, 2) + ' cm', sf(u - v, 2) + ' cm'], 'C',
    r'虛像 $v=-3\times8.0=-24$ cm：$\dfrac{1}{f}=\dfrac{1}{8}+\dfrac{1}{-24}=\dfrac{2}{24}$，$f=%s$ cm。A：漏了虛像的負號；B：誤以為像距等於焦距；D：把 $u$ 與 $|v|$ 相加。' % sf(f, 2),
    r'Virtual image: $v=-3\times8.0=-24$ cm. $\dfrac{1}{f}=\dfrac{1}{8}+\dfrac{1}{-24}=\dfrac{2}{24}$, $f=%s$ cm. A: sign of the virtual image missed; B: takes the image distance as $f$; D: adds $u$ and $|v|$.' % sf(f, 2)))
assert abs(f - 12) < 1e-9

# F7 中：投影求 f
v, m = 75, 4
u = v / m
f = foc(u, v)
Q.append(mc(2, t,
    r'一塊凸透鏡在距離透鏡 75 cm 的屏幕上形成一個倒立的像，像的大小是物體的 4 倍。透鏡的焦距是多少？',
    r'A convex lens forms an inverted image on a screen 75 cm from the lens. The image is four times the size of the object. What is the focal length of the lens?',
    sf(f, 3) + ' cm', [sf(u, 3) + ' cm', sf(1 / (1 / u - 1 / v), 3) + ' cm', sf(u + v, 3) + ' cm'], 'A',
    r'$u=\dfrac{v}{m}=\dfrac{75}{4}=18.75$ cm；$\dfrac{1}{f}=\dfrac{1}{18.75}+\dfrac{1}{75}$，$f=%s$ cm。B：把物距當作焦距；C：誤把像當作虛像（$v=-75$ cm）；D：把 $u$ 與 $v$ 相加。' % sf(f, 3),
    r'$u=\dfrac{v}{m}=\dfrac{75}{4}=18.75$ cm; $\dfrac{1}{f}=\dfrac{1}{18.75}+\dfrac{1}{75}$, $f=%s$ cm. B: takes the object distance as $f$; C: treats the image as virtual ($v=-75$ cm); D: adds $u$ and $v$.' % sf(f, 3)))
assert abs(f - 15) < 1e-9 and abs(1 / (1 / u - 1 / v) - 25) < 1e-9

# F8 中：物體移動，像的移動
f, u1, u2 = 10, 40, 15
v1, v2 = img_v(u1, f), img_v(u2, f)
Q.append(mc(2, t,
    r'一個物體放在焦距為 10 cm 的凸透鏡前 40 cm 處，並在屏幕上成像。把物體移至透鏡前 15 cm 處，屏幕要怎樣移動才可再次得到清晰的像？',
    r'An object placed 40 cm in front of a convex lens of focal length 10 cm forms an image on a screen. The object is then moved to 15 cm in front of the lens. How should the screen be moved to obtain a sharp image again?',
    ('遠離透鏡 %s cm' % sf(v2 - v1, 3), 'by %s cm away from the lens' % sf(v2 - v1, 3)),
    [('移近透鏡 %s cm' % sf(v2 - v1, 3), 'by %s cm towards the lens' % sf(v2 - v1, 3)),
     ('遠離透鏡 %s cm' % sf(u1 - u2, 2) + '（與物體移動的距離相同）', 'by %s cm away from the lens (the same distance as the object moved)' % sf(u1 - u2, 2)),
     ('移近透鏡 5.0 cm', 'by 5.0 cm towards the lens')], 'D',
    r'$u=40$ cm 時 $v=\dfrac{1}{\frac{1}{10}-\frac{1}{40}}=%s$ cm；$u=15$ cm 時 $v=%s$ cm。屏幕要遠離透鏡 $%s-%s=%s$ cm。物體移近透鏡（仍在 $f$ 以外），實像會遠離透鏡，所以 A、C 錯；B 誤以為像移動的距離與物體相同。' % (sf(v1, 3), sf(v2, 2), sf(v2, 2), sf(v1, 3), sf(v2 - v1, 3)),
    r'For $u=40$ cm, $v=\dfrac{1}{\frac{1}{10}-\frac{1}{40}}=%s$ cm; for $u=15$ cm, $v=%s$ cm. The screen must move $%s-%s=%s$ cm away from the lens. When the object moves towards the lens (still outside $f$) the real image moves away, so A and C are wrong; B assumes the image moves the same distance as the object.' % (sf(v1, 3), sf(v2, 2), sf(v2, 2), sf(v1, 3), sf(v2 - v1, 3))))
assert abs(v1 - 40/3) < 1e-9 and abs(v2 - 30) < 1e-9

# F9 中：物像距離及放大率
Dd, m = 45, 2
u = Dd / (1 + m); v = m * u; f = foc(u, v)
Q.append(mc(2, t,
    r'一塊凸透鏡把物體成像在屏幕上，物體與屏幕相距 45 cm，像的大小是物體的 2 倍。透鏡的焦距是多少？',
    r'A convex lens forms an image of an object on a screen. The object and the screen are 45 cm apart and the image is twice the size of the object. What is the focal length of the lens?',
    sf(f, 2) + ' cm', [sf(u, 2) + ' cm', sf(Dd / 2, 3) + ' cm', sf(v, 2) + ' cm'], 'B',
    r'$u+v=45$ cm 及 $v=2u$，得 $u=15$ cm、$v=30$ cm。$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$，$f=%s$ cm。A：給出物距；C：把透鏡放在正中間；D：給出像距。' % sf(f, 2),
    r'$u+v=45$ cm and $v=2u$, so $u=15$ cm and $v=30$ cm. $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$, $f=%s$ cm. A: the object distance; C: lens placed midway; D: the image distance.' % sf(f, 2)))
assert abs(f - 10) < 1e-9

# F10 中：凹透鏡求 f
u, m = 30, 0.25
v = -m * u; f = foc(u, v)
Q.append(mc(2, t,
    r'一個物體放在一塊凹透鏡前 30 cm 處，所成的像的大小是物體的 $\dfrac{1}{4}$。以「實正虛負」的符號規定，透鏡的焦距是多少？',
    r'An object is placed 30 cm in front of a concave lens. The image formed is $\dfrac{1}{4}$ of the size of the object. Using the ‘real is positive’ sign convention, what is the focal length of the lens?',
    '$-%s$ cm' % sf(-f, 2), ['$-%s$ cm' % sf(foc(u, -v), 2), '$+%s$ cm' % sf(foc(u, -v), 2), '$-%s$ cm' % sf(u - v, 3)], 'A',
    r'凹透鏡成虛像：$v=-\dfrac{30}{4}=-7.5$ cm。$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-7.5}=-\dfrac{3}{30}$，$f=-10$ cm。B、C：把 $v$ 當作 $+7.5$ cm；D：把 $u$ 與 $|v|$ 相加。',
    r'A concave lens forms a virtual image: $v=-\dfrac{30}{4}=-7.5$ cm. $\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-7.5}=-\dfrac{3}{30}$, $f=-10$ cm. B, C: take $v=+7.5$ cm; D: adds $u$ and $|v|$.'))
assert abs(f + 10) < 1e-9 and abs(foc(30, 7.5) - 6) < 1e-9

# F11 中：判斷題
f, u = 20, 50
v = img_v(u, f)
Q.append(mc(2, t,
    r'一個物體放在焦距為 20 cm 的凸透鏡前 50 cm 處。以下哪些陳述是正確的？\\(1) 像距約為 %s cm。\\(2) 像比物體小。\\(3) 像是正立的。' % sf(v, 3),
    r'An object is placed 50 cm in front of a convex lens of focal length 20 cm. Which of the following statements are correct?\\(1) The image distance is about %s cm.\\(2) The image is smaller than the object.\\(3) The image is erect.' % sf(v, 3),
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{50}$，$v=%s$ cm，(1) 正確。$m=\dfrac{%s}{50}=%s<1$，像縮小，(2) 正確。$v$ 為正，是倒立的實像，(3) 錯。' % (sf(v, 3), sf(v, 3), sf(v / u, 2)),
    r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{50}$, $v=%s$ cm, so (1) is correct. $m=\dfrac{%s}{50}=%s<1$: diminished, so (2) is correct. $v$ is positive, so the image is real and inverted; (3) is wrong.' % (sf(v, 3), sf(v, 3), sf(v / u, 2))))

# F12 難：物體移近 5.0 cm，放大率由 1 變 2
du = 5.0
f = du / 0.5  # u 由 2f 變 1.5f
assert abs(img_v(2 * f, f) / (2 * f) - 1) < 1e-9 and abs(img_v(1.5 * f, f) / (1.5 * f) - 2) < 1e-9
Q.append(mc(3, t,
    r'一個物體放在凸透鏡前，在屏幕上形成與物體大小相同的實像。把物體沿主軸移近透鏡 5.0 cm，並移動屏幕，屏幕上的實像變成物體的 2 倍大。透鏡的焦距是多少？',
    r'An object in front of a convex lens forms a real image of the same size as the object on a screen. The object is moved 5.0 cm along the principal axis towards the lens, and after moving the screen, the real image becomes twice the size of the object. What is the focal length of the lens?',
    sf(f, 2) + ' cm', ['5.0 cm', '20 cm', '15 cm'], 'D',
    r'等大實像時 $u=2f$。實像 $m=\dfrac{v}{u}=\dfrac{f}{u-f}$，$m=2$ 時 $u=1.5f$。所以 $2f-1.5f=0.5f=5.0$ cm，$f=%s$ cm。A：把移動距離當作焦距；B：給出原來的物距 $2f$；C：給出新的物距 $1.5f$。' % sf(f, 2),
    r'A same-size real image means $u=2f$. For a real image $m=\dfrac{v}{u}=\dfrac{f}{u-f}$, so $m=2$ gives $u=1.5f$. Hence $2f-1.5f=0.5f=5.0$ cm and $f=%s$ cm. A: takes the displacement as $f$; B: the original object distance $2f$; C: the new object distance $1.5f$.' % sf(f, 2)))

# F13 中：放大鏡放大率
f, v = 8, -24
u = obj_u(v, f); m = -v / u
Q.append(mc(2, t,
    r'一名學生用焦距為 8.0 cm 的放大鏡閱讀地圖。透過放大鏡看到的虛像在透鏡前 24 cm 處。像的放大率是多少？',
    r'A student reads a map with a magnifying glass of focal length 8.0 cm. The virtual image seen through the lens is 24 cm in front of the lens. What is the magnification of the image?',
    sf(m, 2), [sf(24 / 8, 2), sf(24 / obj_u(24, f), 2), sf(1 / m, 2)], 'B',
    r'$v=-24$ cm：$\dfrac{1}{u}=\dfrac{1}{8}+\dfrac{1}{24}=\dfrac{4}{24}$，$u=6.0$ cm；$m=\dfrac{24}{6.0}=%s$。A：以 $\dfrac{|v|}{f}$ 計；C：漏了負號，得 $u=12$ cm；D：用了 $\dfrac{u}{v}$。' % sf(m, 2),
    r'$v=-24$ cm: $\dfrac{1}{u}=\dfrac{1}{8}+\dfrac{1}{24}=\dfrac{4}{24}$, $u=6.0$ cm; $m=\dfrac{24}{6.0}=%s$. A: uses $\dfrac{|v|}{f}$; C: sign missed, giving $u=12$ cm; D: uses $\dfrac{u}{v}$.' % sf(m, 2)))
assert abs(m - 4) < 1e-9

# F14 難：最短物屏距離 4f
Q.append(mc(3, t,
    r'一個發光物體與一塊屏幕相距 72 cm，兩者固定不動。現有三塊凸透鏡，焦距各不相同。哪些透鏡放在物體與屏幕之間的適當位置時，能在屏幕上形成清晰的像？\\(1) 焦距 15 cm 的透鏡\\(2) 焦距 18 cm 的透鏡\\(3) 焦距 20 cm 的透鏡',
    r'A luminous object and a screen are fixed 72 cm apart. There are three convex lenses of different focal lengths. Which lenses can form a sharp image on the screen when placed at a suitable position between the object and the screen?\\(1) the lens of focal length 15 cm\\(2) the lens of focal length 18 cm\\(3) the lens of focal length 20 cm',
    st('12'), [st('1'), st('23'), st('123')], 'A',
    r'凸透鏡所成實像與物體的距離最少為 $4f$（$u=v=2f$ 時）。要在 72 cm 外的屏幕上成像，需 $4f\le72$ cm，即 $f\le18$ cm。$f=15$ cm 可以；$f=18$ cm 時 $u=v=36$ cm，剛好可以；$f=20$ cm 時 $4f=80$ cm $>72$ cm，不可能。B：漏了剛好等於 $4f$ 的 (2)；C、D 包括了 (3)。',
    r'The distance between an object and the real image formed by a convex lens is at least $4f$ (when $u=v=2f$). To form an image on a screen 72 cm away, $4f\le72$ cm, i.e. $f\le18$ cm. $f=15$ cm works; for $f=18$ cm, $u=v=36$ cm just works; for $f=20$ cm, $4f=80$ cm $>72$ cm, which is impossible. B: misses (2), the case exactly equal to $4f$; C, D include (3).'))

# F15 中：物體移動，像移動距離
f, u1, u2 = 10, 25, 12.5
v1, v2 = img_v(u1, f), img_v(u2, f)
Q.append(mc(2, t,
    r'一個發光物體沿主軸由焦距為 10 cm 的凸透鏡前 25 cm 處移至 12.5 cm 處。在這段時間內，物體的實像移動了多少距離？',
    r'A luminous object is moved along the principal axis from 25 cm to 12.5 cm in front of a convex lens of focal length 10 cm. Through what distance does the real image of the object move during this time?',
    sf(v2 - v1, 3) + ' cm', ['12.5 cm', sf(v1, 3) + ' cm', sf(v2, 2) + ' cm'], 'C',
    r'$u=25$ cm：$v=\dfrac{1}{\frac{1}{10}-\frac{1}{25}}=%s$ cm；$u=12.5$ cm：$v=%s$ cm。像移動 $%s-%s=%s$ cm（遠離透鏡）。A：以為像與物移動相同距離；B、D：只算出其中一個像距。' % (sf(v1, 3), sf(v2, 2), sf(v2, 2), sf(v1, 3), sf(v2 - v1, 3)),
    r'$u=25$ cm: $v=\dfrac{1}{\frac{1}{10}-\frac{1}{25}}=%s$ cm; $u=12.5$ cm: $v=%s$ cm. The image moves $%s-%s=%s$ cm (away from the lens). A: assumes the image moves the same distance as the object; B, D: only one image distance.' % (sf(v1, 3), sf(v2, 2), sf(v2, 2), sf(v1, 3), sf(v2 - v1, 3))))

# F16 難：相機對焦移動鏡頭
f, u = 6.0, 150.0
v = img_v(u, f); dv = (v - f) * 10  # mm
Q.append(mc(3, t,
    r'一部簡單照相機的鏡頭可視為一塊焦距為 6.0 cm 的凸透鏡。拍攝很遠的景物時，鏡頭與感光元件相距 6.0 cm。現在要拍攝鏡頭前 1.5 m 的花，鏡頭要怎樣移動才可得到清晰的像？',
    r'The lens of a simple camera can be regarded as a convex lens of focal length 6.0 cm. When a very distant scene is photographed, the lens is 6.0 cm from the image sensor. The camera is now used to photograph a flower 1.5 m in front of the lens. How should the lens be moved to obtain a sharp image?',
    ('遠離感光元件 %s mm' % sf(dv, 2), 'by %s mm away from the sensor' % sf(dv, 2)),
    [('移近感光元件 %s mm' % sf(dv, 2), 'by %s mm towards the sensor' % sf(dv, 2)),
     ('遠離感光元件 %s mm' % sf(dv / 10, 2), 'by %s mm away from the sensor' % sf(dv / 10, 2)),
     ('移近感光元件 %s mm' % sf((f - 1 / (1 / f + 1 / u)) * 10, 2), 'by %s mm towards the sensor' % sf((f - 1 / (1 / f + 1 / u)) * 10, 2))], 'B',
    r'$\dfrac{1}{v}=\dfrac{1}{6.0}-\dfrac{1}{150}$，$v=%s$ cm。物體移近，像距增大，鏡頭要遠離感光元件 $%s-6.0=%s$ cm $=%s$ mm。A、D：移動方向錯（D 更誤寫成 $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$）；C：cm 換 mm 出錯。' % (sf(v, 4), sf(v, 4), sf(v - f, 2), sf(dv, 2)),
    r'$\dfrac{1}{v}=\dfrac{1}{6.0}-\dfrac{1}{150}$, $v=%s$ cm. A nearer object gives a larger image distance, so the lens moves $%s-6.0=%s$ cm $=%s$ mm away from the sensor. A, D: wrong direction (D also uses $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$); C: wrong cm–mm conversion.' % (sf(v, 4), sf(v, 4), sf(v - f, 2), sf(dv, 2))))
assert abs(dv - 2.5) < 1e-9

# F17 易：物在焦點
Q.append(mc(1, t,
    r'一個物體放在焦距為 10 cm 的凸透鏡前 10 cm 處。根據透鏡公式，像在哪裏？',
    r'An object is placed 10 cm in front of a convex lens of focal length 10 cm. According to the lens formula, where is the image?',
    ('在無限遠處（折射光線互相平行）', 'At infinity (the refracted rays are parallel)'),
    [('在透鏡另一邊 5.0 cm 處', '5.0 cm on the other side of the lens'),
     ('在透鏡另一邊 20 cm 處', '20 cm on the other side of the lens'),
     ('與物體在同一位置', 'At the same position as the object')], 'A',
    r'$\dfrac{1}{v}=\dfrac{1}{10}-\dfrac{1}{10}=0$，$v$ 趨向無限大：由焦點發出的光線經透鏡折射後平行於主軸，不會相交，像在無限遠處。B：誤用 $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$；C：誤以為像在 $2f$；D：沒有根據。',
    r'$\dfrac{1}{v}=\dfrac{1}{10}-\dfrac{1}{10}=0$, so $v$ tends to infinity: rays from the focal point become parallel to the axis after refraction and never meet, so the image is at infinity. B: uses $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$; C: assumes the image is at $2f$; D: no basis.'))


def lensdiag(L, conv=True, xo=-4.0, ho=1.0, F=2.0, ulab=None, olab=None, Fmarks=True, twoF=False, extra='', note=True, xr=4.5):
    """透鏡（在 x=0）及物體的示意圖（不按比例）。F：圖中焦點與透鏡的距離。"""
    b = PIC
    b += r'\draw (%.3f,0) -- (%.3f,0);' % (min(xo, -2 * F if twoF else -F) - 0.6, xr)
    b += lens(0, 1.4, conv, 'L')
    b += arrow_obj(xo, ho, None if olab == '-' else (olab or T(L, '物體', 'object')))
    if Fmarks:
        b += mark(-F, 'F') + mark(F, 'F')
        if twoF:
            b += mark(-2 * F, '2F') + mark(2 * F, '2F')
    if ulab:
        b += dimh(xo, 0, -1.8, ulab)
    if note:
        b += r'\node[font=\footnotesize,anchor=east] at (%.3f,%.2f) {%s};' % (xr, -2.4 if ulab else -1.6, T(L, '（不按比例）', '(not to scale)'))
    b += extra
    return b + END


# =====================================================================
# 透鏡公式 SQ（10）
# =====================================================================
# FS1 易
f, ho, u = 15, 2.0, 25
v = img_v(u, f); m = v / u; hi = m * ho
Q.append(sq(1, t,
    r'一個高 2.0 cm 的發光物體放在焦距為 15 cm 的凸透鏡 L 前 25 cm 處，如下圖所示。在透鏡另一邊移動屏幕，直至屏幕上出現清晰的像。',
    r'A luminous object 2.0 cm tall is placed 25 cm in front of a convex lens L of focal length 15 cm, as shown below. A screen on the other side of the lens is moved until a sharp image appears on it.',
    [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
       r'$\dfrac{1}{25}+\dfrac{1}{v}=\dfrac{1}{15}$ 1M；$v=%s$ cm 1A' % sf(v, 3),
       r'$\dfrac{1}{25}+\dfrac{1}{v}=\dfrac{1}{15}$ 1M; $v=%s$ cm 1A' % sf(v, 3), '1M+1A'),
     P(2, 3, r'求像的高度。', r'Find the height of the image.',
       r'$m=\dfrac{v}{u}=\dfrac{%s}{25}=%s$ 1M；像高 $=%s\times2.0=%s$ cm 1A' % (sf(v, 3), sf(m, 2), sf(m, 2), sf(hi, 2)),
       r'$m=\dfrac{v}{u}=\dfrac{%s}{25}=%s$ 1M; image height $=%s\times2.0=%s$ cm 1A' % (sf(v, 3), sf(m, 2), sf(m, 2), sf(hi, 2)), '1M+1A'),
     P(1, 1, r'寫出像的兩項性質（實／虛、正立／倒立）。', r'State two properties of the image (real/virtual, erect/inverted).',
       r'實像、倒立 1', r'real and inverted 1', '1')],
    **figs(bench, u='25 cm', v='$v$ = ?', xs=(0, 3.2, 8.0))))
assert abs(v - 37.5) < 1e-9 and abs(hi - 3.0) < 1e-9

# FS2 中：凹透鏡，物體移遠
f, ho, u1, u2 = -12, 4.8, 36, 60
v1, v2 = img_v(u1, f), img_v(u2, f)
m1, m2 = -v1 / u1, -v2 / u2
Q.append(sq(2, t,
    r'一個高 4.8 cm 的物體放在一塊焦距為 12 cm 的凹透鏡 L 前 36 cm 處，如下圖所示。F 為透鏡的焦點。採用「實正虛負」的符號規定。',
    r'An object 4.8 cm tall is placed 36 cm in front of a concave lens L of focal length 12 cm, as shown below. F is a focal point of the lens. Use the ‘real is positive’ sign convention.',
    [P(2, 3, r'求像距 $v$，並說明像在透鏡哪一邊。', r'Find the image distance $v$ and state on which side of the lens the image is.',
       r'$\dfrac{1}{36}+\dfrac{1}{v}=\dfrac{1}{-12}$，$v=%s$ cm 1A；負號表示虛像，與物體在透鏡同一邊 1' % sf(v1, 2),
       r'$\dfrac{1}{36}+\dfrac{1}{v}=\dfrac{1}{-12}$, $v=%s$ cm 1A; the negative sign shows a virtual image on the same side as the object 1' % sf(v1, 2), '1A+1'),
     P(2, 3, r'求像的高度。', r'Find the height of the image.',
       r'$m=\dfrac{%s}{36}=%s$ 1M；像高 $=%s\times4.8=%s$ cm 1A' % (sf(-v1, 2), sf(m1, 2), sf(m1, 2), sf(m1 * ho, 2)),
       r'$m=\dfrac{%s}{36}=%s$ 1M; image height $=%s\times4.8=%s$ cm 1A' % (sf(-v1, 2), sf(m1, 2), sf(m1, 2), sf(m1 * ho, 2)), '1M+1A'),
     P(2, 3, r'把物體移至透鏡前 60 cm 處。求新的像距，並描述像的位置和大小有何改變。', r'The object is moved to 60 cm in front of the lens. Find the new image distance and describe how the position and the size of the image change.',
       r'$v=%s$ cm 1A；像移離透鏡（向 F 移近），並變得較小（像高 %s cm）1' % (sf(v2, 2), sf(m2 * ho, 3)),
       r'$v=%s$ cm 1A; the image moves away from the lens (towards F) and becomes smaller (height %s cm) 1' % (sf(v2, 2), sf(m2 * ho, 3)), '1A+1')],
    **figs(lensdiag, conv=False, xo=-3.6, ho=1.1, F=1.2, ulab='36 cm')))
assert abs(v1 + 9) < 1e-9 and abs(v2 + 10) < 1e-9

# FS3 中：投影機
ho, hi, v = 3.0, 135.0, 450.0
m = hi / ho; u = v / m; f = foc(u, v)
Q.append(sq(2, t,
    r'一部投影機的鏡頭可視為一塊凸透鏡。高 3.0 cm 的幻燈片在距離鏡頭 4.5 m 的屏幕上形成高 1.35 m 的清晰的像，如下圖所示（不按比例）。',
    r'The lens of a projector can be regarded as a convex lens. A slide 3.0 cm tall forms a sharp image 1.35 m tall on a screen 4.5 m from the lens, as shown below (not to scale).',
    [P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{135}{3.0}=%s$ 1A' % sf(m, 2), r'$m=\dfrac{135}{3.0}=%s$ 1A' % sf(m, 2), '1A'),
     P(2, 3, r'求幻燈片與鏡頭的距離。', r'Find the distance between the slide and the lens.',
       r'$u=\dfrac{v}{m}=\dfrac{450}{45}$ 1M $=%s$ cm 1A' % sf(u, 3), r'$u=\dfrac{v}{m}=\dfrac{450}{45}$ 1M $=%s$ cm 1A' % sf(u, 3), '1M+1A'),
     P(2, 3, r'求鏡頭的焦距。', r'Find the focal length of the lens.',
       r'$\dfrac{1}{f}=\dfrac{1}{10.0}+\dfrac{1}{450}$ 1M；$f=%s$ cm 1A' % sf(f, 3), r'$\dfrac{1}{f}=\dfrac{1}{10.0}+\dfrac{1}{450}$ 1M; $f=%s$ cm 1A' % sf(f, 3), '1M+1A'),
     P(2, 3, r'把屏幕移遠一些。為了在屏幕上再次得到清晰的像，幻燈片應移近還是移離鏡頭？像會變大還是變小？', r'The screen is moved farther away. To obtain a sharp image on the screen again, should the slide be moved towards or away from the lens? Will the image become larger or smaller?',
       r'$v$ 增大，$\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$ 增大，所以 $u$ 減小：幻燈片移近鏡頭 1；$m=\dfrac{v}{u}$ 增大，像變大 1',
       r'$v$ increases, so $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$ increases and $u$ decreases: move the slide towards the lens 1; $m=\dfrac{v}{u}$ increases, so the image becomes larger 1', '1+1')],
    **figs(projector, v='4.5 m')))
assert abs(m - 45) < 1e-9 and abs(u - 10) < 1e-9

# FS4 難：同一透鏡兩個 m = 3 的位置
f, m = 12, 3
uR = f * (1 + 1 / m); vR = m * uR
uV = f * (1 - 1 / m); vV = -m * uV
Q.append(sq(3, t,
    r'一塊凸透鏡的焦距為 12 cm。一名學生發現，把物體放在主軸上兩個不同的位置，都可以得到大小是物體 3 倍的像：一個是實像，另一個是虛像。採用「實正虛負」的符號規定。',
    r'A convex lens has a focal length of 12 cm. A student finds that there are two different object positions on the principal axis that give an image three times the size of the object: one image is real and the other is virtual. Use the ‘real is positive’ sign convention.',
    [P(2, 3, r'求得到實像時的物距。', r'Find the object distance for the real image.',
       r'$v=3u$：$\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{12}$ 1M；$u=%s$ cm 1A' % sf(uR, 2),
       r'$v=3u$: $\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{12}$ 1M; $u=%s$ cm 1A' % sf(uR, 2), '1M+1A'),
     P(2, 3, r'求得到虛像時的物距。', r'Find the object distance for the virtual image.',
       r'$v=-3u$：$\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{1}{12}$ 1M；$u=%s$ cm 1A' % sf(uV, 1),
       r'$v=-3u$: $\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{1}{12}$ 1M; $u=%s$ cm 1A' % sf(uV, 1), '1M+1A'),
     P(1, 2, r'因此，兩個物體位置相距多少？', r'Hence, how far apart are the two object positions?',
       r'$%s-%s=%s$ cm 1A' % (sf(uR, 2), sf(uV, 1), sf(uR - uV, 1)), r'$%s-%s=%s$ cm 1A' % (sf(uR, 2), sf(uV, 1), sf(uR - uV, 1)), '1A'),
     P(1, 3, r'解釋為何凸透鏡不能形成比物體小的虛像。', r'Explain why a convex lens cannot form a virtual image smaller than the object.',
       r'虛像時 $u<f$，$\dfrac{1}{|v|}=\dfrac{1}{u}-\dfrac{1}{f}<\dfrac{1}{u}$，所以 $|v|>u$，$m=\dfrac{|v|}{u}>1$ 1',
       r'For a virtual image $u<f$ and $\dfrac{1}{|v|}=\dfrac{1}{u}-\dfrac{1}{f}<\dfrac{1}{u}$, so $|v|>u$ and $m=\dfrac{|v|}{u}>1$ 1', '1')]))
assert abs(uR - 16) < 1e-9 and abs(uV - 8) < 1e-9

# FS5 中：放大鏡升高
f, u1, u2 = 20, 12, 15
v1, v2 = img_v(u1, f), img_v(u2, f)
Q.append(sq(2, t,
    r'一名學生把焦距為 20 cm 的放大鏡水平地放在一張地圖上方 12 cm 處，從上方透過放大鏡觀看地圖，如下圖所示（不按比例）。採用「實正虛負」的符號規定。',
    r'A student holds a magnifying glass of focal length 20 cm horizontally 12 cm above a map and looks at the map through it from above, as shown below (not to scale). Use the ‘real is positive’ sign convention.',
    [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
       r'$\dfrac{1}{12}+\dfrac{1}{v}=\dfrac{1}{20}$ 1M；$v=%s$ cm 1A' % sf(v1, 2), r'$\dfrac{1}{12}+\dfrac{1}{v}=\dfrac{1}{20}$ 1M; $v=%s$ cm 1A' % sf(v1, 2), '1M+1A'),
     P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{30}{12}=%s$ 1A' % sf(-v1 / u1, 2), r'$m=\dfrac{30}{12}=%s$ 1A' % sf(-v1 / u1, 2), '1A'),
     P(2, 3, r'學生把放大鏡升高至地圖上方 15 cm 處。求新的放大率，並說明看到的像變大還是變小。', r'The student raises the magnifying glass to 15 cm above the map. Find the new magnification and state whether the image seen becomes larger or smaller.',
       r'$v=%s$ cm，$m=\dfrac{60}{15}=%s$ 1A；像變大 1' % (sf(v2, 2), sf(-v2 / u2, 2)), r'$v=%s$ cm, $m=\dfrac{60}{15}=%s$ 1A; the image becomes larger 1' % (sf(v2, 2), sf(-v2 / u2, 2)), '1A+1'),
     P(1, 2, r'把放大鏡再升高至地圖上方 24 cm 處，學生再看不到正立放大的像。解釋原因。', r'When the magnifying glass is raised further to 24 cm above the map, the student can no longer see an erect magnified image. Explain why.',
       r'地圖在焦點以外（$u>f$），透鏡形成倒立的實像，不再是正立的虛像 1', r'The map is now outside the focal point ($u>f$); the lens forms an inverted real image instead of an erect virtual image 1', '1')],
    **figs(magnifier, '12 cm', paper=('地圖', 'map'))))
assert abs(v1 + 30) < 1e-9 and abs(v2 + 60) < 1e-9

# FS6 易：找錯
f, u = -24, 40
v = img_v(u, f)
Q.append(sq(1, t,
    r'一個物體放在一塊焦距為 24 cm 的凹透鏡前 40 cm 處。一名學生這樣計算像距：\\$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{24}$，所以 $v=60$ cm。',
    r'An object is placed 40 cm in front of a concave lens of focal length 24 cm. A student calculates the image distance as follows:\\$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{24}$, so $v=60$ cm.',
    [P(1, 2, r'指出學生的錯誤。', r'Point out the mistake of the student.',
       r'凹透鏡的焦距應取負值（$f=-24$ cm）1', r'The focal length of a concave lens should be negative ($f=-24$ cm) 1', '1'),
     P(2, 3, r'求正確的像距。', r'Find the correct image distance.',
       r'$\dfrac{1}{40}+\dfrac{1}{v}=-\dfrac{1}{24}$ 1M；$v=%s$ cm 1A' % sf(v, 2), r'$\dfrac{1}{40}+\dfrac{1}{v}=-\dfrac{1}{24}$ 1M; $v=%s$ cm 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{15}{40}=%s$ 1A' % sf(-v / u, 2), r'$m=\dfrac{15}{40}=%s$ 1A' % sf(-v / u, 2), '1A')]))
assert abs(v + 15) < 1e-9 and abs(1 / (1 / 24 - 1 / 40) - 60) < 1e-9

# FS7 中：照相機拍攝長頸鹿
f, H, u1, u2, sensor = 50.0, 5400.0, 12000.0, 8000.0, 24.0
v1, v2 = img_v(u1, f), img_v(u2, f)
h1, h2 = H * v1 / u1, H * v2 / u2
Q.append(sq(2, t,
    r'一部照相機的鏡頭可視為一塊焦距為 50 mm 的凸透鏡，感光元件高 24 mm。攝影師在一隻高 5.4 m 的長頸鹿前 12 m 處拍照，如下圖所示（不按比例）。',
    r'The lens of a camera can be regarded as a convex lens of focal length 50 mm, and its image sensor is 24 mm tall. A photographer takes a photograph of a giraffe 5.4 m tall from 12 m away, as shown below (not to scale).',
    [P(2, 3, r'求鏡頭與感光元件的距離。', r'Find the distance between the lens and the image sensor.',
       r'$\dfrac{1}{12000}+\dfrac{1}{v}=\dfrac{1}{50}$ 1M；$v=%s$ mm 1A' % sf(v1, 3), r'$\dfrac{1}{12000}+\dfrac{1}{v}=\dfrac{1}{50}$ 1M; $v=%s$ mm 1A' % sf(v1, 3), '1M+1A'),
     P(2, 3, r'求長頸鹿在感光元件上的像的高度，並說明整隻長頸鹿能否拍進照片。', r'Find the height of the image of the giraffe on the sensor, and state whether the whole giraffe can be captured.',
       r'像高 $=5400\times\dfrac{%s}{12000}=%s$ mm 1A；小於 24 mm，可以 1' % (sf(v1, 3), sf(h1, 3)), r'Image height $=5400\times\dfrac{%s}{12000}=%s$ mm 1A; less than 24 mm, so yes 1' % (sf(v1, 3), sf(h1, 3)), '1A+1'),
     P(2, 3, r'攝影師走近至長頸鹿前 8.0 m 處，並重新對焦。證明整隻長頸鹿再不能拍進照片。', r'The photographer walks to 8.0 m from the giraffe and refocuses. Show that the whole giraffe can no longer be captured.',
       r'$v=%s$ mm 1M；像高 $=5400\times\dfrac{%s}{8000}=%s$ mm $>24$ mm 1A' % (sf(v2, 3), sf(v2, 3), sf(h2, 3)), r'$v=%s$ mm 1M; image height $=5400\times\dfrac{%s}{8000}=%s$ mm $>24$ mm 1A' % (sf(v2, 3), sf(v2, 3), sf(h2, 3)), '1M+1A')],
    **figs(camera, u='12 m')))
assert h1 < sensor < h2

# FS8 難：物體移動，像的速率
f, u1, u2, tt = 15, 60, 25, 4.0
v1, v2 = img_v(u1, f), img_v(u2, f)
m1, m2 = v1 / u1, v2 / u2


def movefig(L):
    b = PIC + r'\draw (-6.6,0) -- (4.6,0);' + lens(0, 1.4, True, 'L') + mark(-1.5, 'F') + mark(1.5, 'F')
    b += arrow_obj(-6.0, 0.9, 'P') + r'\draw[line width=1.1pt,gray,-' + AR + r'] (-2.5,0) -- (-2.5,0.9) node[above,inner sep=2pt] {Q};'
    b += r'\draw[-{Stealth[length=2mm]}] (-5.7,1.25) -- (-2.8,1.25);'
    b += dimh(-6.0, 0, -1.8, '60 cm') + dimh(-2.5, 0, -2.55, '25 cm')
    b += r'\node[font=\footnotesize,anchor=east] at (4.6,-2.55) {%s};' % T(L, '（不按比例）', '(not to scale)')
    return b + END


Q.append(sq(3, t,
    r'一個物體沿主軸由 P 移至 Q，用了 4.0 s。P 和 Q 分別在焦距為 15 cm 的凸透鏡 L 前 60 cm 和 25 cm 處，如下圖所示。在整個過程中，透鏡另一邊的屏幕不斷移動，使屏幕上一直有清晰的像。',
    r'An object moves along the principal axis from P to Q in 4.0 s. P and Q are 60 cm and 25 cm in front of a convex lens L of focal length 15 cm respectively, as shown below. Throughout the motion, a screen on the other side of the lens is moved so that a sharp image is always formed on it.',
    [P(2, 3, r'求物體在 P 和在 Q 時的像距。', r'Find the image distances when the object is at P and at Q.',
       r'P：$v=%s$ cm 1A；Q：$v=%s$ cm 1A' % (sf(v1, 2), sf(v2, 3)), r'At P: $v=%s$ cm 1A; at Q: $v=%s$ cm 1A' % (sf(v1, 2), sf(v2, 3)), '1A+1A'),
     P(2, 3, r'分別求物體和屏幕在這 4.0 s 內的平均速率。', r'Find the average speeds of the object and of the screen during the 4.0 s.',
       r'物體：$\dfrac{35}{4.0}=%s$ cm s$^{-1}$ 1A；屏幕：$\dfrac{%s}{4.0}=%s$ cm s$^{-1}$ 1A' % (sf((u1 - u2) / tt, 3), sf(v2 - v1, 3), sf((v2 - v1) / tt, 3)),
       r'Object: $\dfrac{35}{4.0}=%s$ cm s$^{-1}$ 1A; screen: $\dfrac{%s}{4.0}=%s$ cm s$^{-1}$ 1A' % (sf((u1 - u2) / tt, 3), sf(v2 - v1, 3), sf((v2 - v1) / tt, 3)), '1A+1A'),
     P(2, 3, r'物體在 Q 時的像高是物體在 P 時的像高的多少倍？', r'How many times is the image height when the object is at Q compared with that when the object is at P?',
       r'$m_P=\dfrac{20}{60}=\dfrac{1}{3}$，$m_Q=\dfrac{37.5}{25}=1.5$ 1M；$\dfrac{1.5}{1/3}=%s$ 倍 1A' % sf(m2 / m1, 2),
       r'$m_P=\dfrac{20}{60}=\dfrac{1}{3}$, $m_Q=\dfrac{37.5}{25}=1.5$ 1M; $\dfrac{1.5}{1/3}=%s$ times 1A' % sf(m2 / m1, 2), '1M+1A'),
     P(1, 2, r'若物體繼續以相同速率向 F 移近，屏幕的移動速率會怎樣？解釋你的答案。', r'If the object continues to move towards F at the same speed, how would the speed of the screen change? Explain your answer.',
       r'屏幕速率越來越大：$u$ 趨近 $f$ 時 $v$ 趨向無限大，$u$ 的微小改變令 $v$ 大幅改變 1',
       r'The screen speed keeps increasing: as $u$ approaches $f$, $v$ tends to infinity, so a small change in $u$ causes a large change in $v$ 1', '1')],
    fig_zh=movefig('zh'), fig_en=movefig('en')))
assert abs(v1 - 20) < 1e-9 and abs(v2 - 37.5) < 1e-9 and abs(m2 / m1 - 4.5) < 1e-9

# FS9 易：物在 2f
f, u = 18, 36
v = img_v(u, f)
Q.append(sq(1, t,
    r'一個物體放在焦距為 18 cm 的凸透鏡前 36 cm 處。',
    r'An object is placed 36 cm in front of a convex lens of focal length 18 cm.',
    [P(2, 3, r'求像距。', r'Find the image distance.',
       r'$\dfrac{1}{36}+\dfrac{1}{v}=\dfrac{1}{18}$ 1M；$v=%s$ cm 1A' % sf(v, 2), r'$\dfrac{1}{36}+\dfrac{1}{v}=\dfrac{1}{18}$ 1M; $v=%s$ cm 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'求像的放大率。', r'Find the magnification of the image.', r'$m=\dfrac{36}{36}=1$ 1A', r'$m=\dfrac{36}{36}=1$ 1A', '1A'),
     P(1, 2, r'把物體移至透鏡前 24 cm 處，像會變大還是變小？', r'The object is moved to 24 cm in front of the lens. Will the image become larger or smaller?',
       r'變大（$v=%s$ cm，$m=%s$）1' % (sf(img_v(24, f), 2), sf(img_v(24, f) / 24, 2)), r'Larger ($v=%s$ cm, $m=%s$) 1' % (sf(img_v(24, f), 2), sf(img_v(24, f) / 24, 2)), '1')]))
assert abs(v - 36) < 1e-9

# FS10 中：凹透鏡像距表
f = -10
us = [5, 20, 100]
vs = [img_v(x, f) for x in us]
FS10tab = {L: tab([[T(L, '物距 $u$ / cm', 'object distance $u$ / cm')] + [str(x) for x in us],
                   [T(L, '像距 $v$ / cm', 'image distance $v$ / cm'), '$%s$' % ('-' + sf(-vs[0], 3)), '', '']],
                  '|l|c|c|c|') for L in ('zh', 'en')}
Q.append(sq(2, t,
    r'一個物體放在焦距為 10 cm 的凹透鏡前不同位置。下表是一名學生用透鏡公式（實正虛負）計算的部分結果。',
    r'An object is placed at different positions in front of a concave lens of focal length 10 cm. The table shows part of the results calculated by a student using the lens formula (real is positive).',
    [P(2, 3, r'求表中 $u=20$ cm 和 $u=100$ cm 的像距。', r'Find the image distances for $u=20$ cm and $u=100$ cm in the table.',
       r'$v=%s$ cm 1A；$v=%s$ cm 1A' % (sf(vs[1], 3), sf(vs[2], 3)), r'$v=%s$ cm 1A; $v=%s$ cm 1A' % (sf(vs[1], 3), sf(vs[2], 3)), '1A+1A'),
     P(1, 2, r'根據結果，凹透鏡所成的像必定位於主軸上哪一範圍？', r'According to the results, within which range on the principal axis must the image formed by a concave lens lie?',
       r'在透鏡與（物體同一邊的）焦點 F 之間 1', r'Between the lens and the focal point F (on the same side as the object) 1', '1'),
     P(1, 2, r'物體由 5 cm 移至 100 cm 時，像的大小有何改變？', r'How does the size of the image change as the object moves from 5 cm to 100 cm?',
       r'像變小（$m$ 由 %s 減至 %s）1' % (sf(-vs[0] / us[0], 2), sf(-vs[2] / us[2], 2)), r'The image becomes smaller ($m$ decreases from %s to %s) 1' % (sf(-vs[0] / us[0], 2), sf(-vs[2] / us[2], 2)), '1'),
     P(1, 2, r'解釋為何這些像不能投射在屏幕上。', r'Explain why these images cannot be formed on a screen.',
       r'$v$ 為負，是虛像：折射光線只是看似由像發出，並沒有真正會聚於像的位置 1', r'$v$ is negative so the images are virtual: the refracted rays only appear to come from the image and do not actually meet there 1', '1')],
    fig_zh=FS10tab['zh'], fig_en=FS10tab['en']))

# =====================================================================
# 透鏡公式 S（7）
# =====================================================================
f, u = 24, 32
v = img_v(u, f)
Q.append(s(1, t, 2, 3,
    r'一個物體放在焦距為 24 cm 的凸透鏡前 32 cm 處。求像距，並說明像是實像還是虛像。',
    r'An object is placed 32 cm in front of a convex lens of focal length 24 cm. Find the image distance and state whether the image is real or virtual.',
    r'$\dfrac{1}{32}+\dfrac{1}{v}=\dfrac{1}{24}$ 1M\\$v=%s$ cm，正值，是實像 1A' % sf(v, 3),
    r'$\dfrac{1}{32}+\dfrac{1}{v}=\dfrac{1}{24}$ 1M\\$v=%s$ cm, positive, so the image is real 1A' % sf(v, 3)))

f, u = -12, 6
v = img_v(u, f)
Q.append(s(1, t, 2, 3,
    r'一個物體放在焦距為 12 cm 的凹透鏡前 6.0 cm 處。採用「實正虛負」的符號規定，求像距。',
    r'An object is placed 6.0 cm in front of a concave lens of focal length 12 cm. Using the ‘real is positive’ sign convention, find the image distance.',
    r'$\dfrac{1}{6.0}+\dfrac{1}{v}=-\dfrac{1}{12}$ 1M\\$v=%s$ cm（虛像，在透鏡前 %s cm）1A' % (sf(v, 2), sf(-v, 2)),
    r'$\dfrac{1}{6.0}+\dfrac{1}{v}=-\dfrac{1}{12}$ 1M\\$v=%s$ cm (virtual image, %s cm in front of the lens) 1A' % (sf(v, 2), sf(-v, 2))))
assert abs(v + 4) < 1e-9

ho, hi, v = 1.6, 4.0, 35
m = hi / ho; u = v / m; f = foc(u, v)
Q.append(s(2, t, 3, 4,
    r'一個高 1.6 cm 的物體經凸透鏡在屏幕上形成高 4.0 cm 的像，屏幕與透鏡相距 35 cm。求物距及透鏡的焦距。',
    r'An object 1.6 cm tall forms an image 4.0 cm tall on a screen through a convex lens. The screen is 35 cm from the lens. Find the object distance and the focal length of the lens.',
    r'$m=\dfrac{4.0}{1.6}=2.5$，$u=\dfrac{35}{2.5}=%s$ cm 1M+1A\\$\dfrac{1}{f}=\dfrac{1}{14}+\dfrac{1}{35}$，$f=%s$ cm 1A' % (sf(u, 2), sf(f, 2)),
    r'$m=\dfrac{4.0}{1.6}=2.5$, $u=\dfrac{35}{2.5}=%s$ cm 1M+1A\\$\dfrac{1}{f}=\dfrac{1}{14}+\dfrac{1}{35}$, $f=%s$ cm 1A' % (sf(u, 2), sf(f, 2))))
assert abs(f - 10) < 1e-9

f, m = 12, 5
u = f * (1 - 1 / m)
Q.append(s(2, t, 3, 4,
    r'透過一塊焦距為 12 cm 的放大鏡看到一個正立的虛像，像的大小是物體的 5 倍。求物體與放大鏡的距離。',
    r'An erect virtual image five times the size of the object is seen through a magnifying glass of focal length 12 cm. Find the distance between the object and the magnifying glass.',
    r'虛像：$v=-5u$ 1M\\$\dfrac{1}{u}-\dfrac{1}{5u}=\dfrac{1}{12}$ 1M\\$u=%s$ cm 1A' % sf(u, 2),
    r'Virtual image: $v=-5u$ 1M\\$\dfrac{1}{u}-\dfrac{1}{5u}=\dfrac{1}{12}$ 1M\\$u=%s$ cm 1A' % sf(u, 2)))
assert abs(u - 9.6) < 1e-9

m, vv = 0.6, 9.0
u = vv / m; f = foc(u, -vv)
Q.append(s(2, t, 3, 4,
    r'一塊凹透鏡形成一個大小是物體 0.6 倍的像，像與透鏡相距 9.0 cm。求物距及透鏡的焦距（連符號，實正虛負）。',
    r'A concave lens forms an image 0.6 times the size of the object. The image is 9.0 cm from the lens. Find the object distance and the focal length of the lens (with sign, real is positive).',
    r'$u=\dfrac{9.0}{0.6}=%s$ cm 1A\\$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{-9.0}$ 1M\\$f=%s$ cm 1A' % (sf(u, 2), sf(f, 3)),
    r'$u=\dfrac{9.0}{0.6}=%s$ cm 1A\\$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{-9.0}$ 1M\\$f=%s$ cm 1A' % (sf(u, 2), sf(f, 3))))
assert abs(f + 22.5) < 1e-9

f, u1, u2 = 20, 30, 45
v1, v2 = img_v(u1, f), img_v(u2, f)
Q.append(s(2, t, 3, 4,
    r'一個物體放在焦距為 20 cm 的凸透鏡前 30 cm 處，在屏幕上形成清晰的像。把物體移至透鏡前 45 cm 處，屏幕要向哪個方向移動多少，才可再次得到清晰的像？',
    r'An object placed 30 cm in front of a convex lens of focal length 20 cm forms a sharp image on a screen. The object is moved to 45 cm in front of the lens. In which direction and by how much should the screen be moved to obtain a sharp image again?',
    r'$u=30$ cm：$v=%s$ cm 1M\\$u=45$ cm：$v=%s$ cm 1M\\屏幕移近透鏡 %s cm 1A' % (sf(v1, 2), sf(v2, 2), sf(v1 - v2, 2)),
    r'$u=30$ cm: $v=%s$ cm 1M\\$u=45$ cm: $v=%s$ cm 1M\\The screen moves %s cm towards the lens 1A' % (sf(v1, 2), sf(v2, 2), sf(v1 - v2, 2))))
assert abs(v1 - 60) < 1e-9 and abs(v2 - 36) < 1e-9

Dd, m = 72, 0.2
u = Dd / (1 + m); v = m * u; f = foc(u, v)
Q.append(s(3, t, 3, 4,
    r'一塊凸透鏡在屏幕上形成物體的清晰的像，像的大小是物體的 $\dfrac{1}{5}$，物體與屏幕相距 72 cm。求透鏡的焦距。',
    r'A convex lens forms a sharp image of an object on a screen. The image is $\dfrac{1}{5}$ of the size of the object, and the object and the screen are 72 cm apart. Find the focal length of the lens.',
    r'$u+v=72$ 及 $v=\dfrac{u}{5}$ 1M\\$u=%s$ cm，$v=%s$ cm 1A\\$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{12}$，$f=%s$ cm 1A' % (sf(u, 2), sf(v, 2), sf(f, 2)),
    r'$u+v=72$ and $v=\dfrac{u}{5}$ 1M\\$u=%s$ cm, $v=%s$ cm 1A\\$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{12}$, $f=%s$ cm 1A' % (sf(u, 2), sf(v, 2), sf(f, 2))))
assert abs(f - 10) < 1e-9

# =====================================================================
# 量度焦距及應用 MC（17）
# =====================================================================
t = 'exp'
f2 = lambda x: '%.2f' % x
f3 = lambda x: '%.3f' % x
f0 = lambda x: '%d' % round(x)
f1 = lambda x: '%.1f' % x
IU = r'$\dfrac{1}{u}$ / cm$^{-1}$'
IV = r'$\dfrac{1}{v}$ / cm$^{-1}$'

# E1 易：遠物法原理
Q.append(mc(1, t,
    r'一名學生用一塊凸透鏡把遠處窗戶的像清晰地投射在白色牆上，並量度透鏡與牆的距離，作為透鏡焦距的近似值。為何這個距離約等於焦距？',
    r'A student uses a convex lens to form a sharp image of a distant window on a white wall, and takes the distance between the lens and the wall as an approximate value of the focal length. Why is this distance approximately equal to the focal length?',
    ('由遠處物體射到透鏡的光線差不多平行，經透鏡折射後會聚於焦平面附近', 'Light rays from a distant object reaching the lens are nearly parallel, so they converge near the focal plane after refraction'),
    [('遠處物體所成的像必定與物體一樣大', 'The image of a distant object is always the same size as the object'),
     ('遠處物體位於 2F，所以像也在 2F', 'The distant object is at 2F, so the image is also at 2F'),
     ('牆把光線反射回透鏡，令光線會聚於焦點', 'The wall reflects the light back to the lens so that the light converges at the focal point')], 'C',
    r'物距很大時 $\dfrac{1}{u}\approx0$，$v\approx f$：來自遠處同一點的光線差不多互相平行，經凸透鏡後會聚在焦平面上。A：遠物的像很小；B：物體遠於 2F，不在 2F；D：與反射無關。',
    r'For a very large object distance $\dfrac{1}{u}\approx0$, so $v\approx f$: rays from a point on a distant object are nearly parallel and converge on the focal plane. A: the image of a distant object is very small; B: the object is far beyond 2F, not at 2F; D: reflection is irrelevant.'))

# E2 易：投影機
Q.append(mc(1, t,
    r'投影機的鏡頭是一塊焦距為 $f$ 的凸透鏡。要在遠處的屏幕上得到正立、放大的像，幻燈片應放在哪裏？應怎樣放置？',
    r'The lens of a projector is a convex lens of focal length $f$. To obtain an upright, magnified image on a distant screen, where should the slide be placed and how should it be put in?',
    ('離鏡頭 $f$ 與 $2f$ 之間，倒轉放置', 'Between $f$ and $2f$ from the lens, put in upside down'),
    [('離鏡頭多於 $2f$，倒轉放置', 'More than $2f$ from the lens, put in upside down'),
     ('離鏡頭 $f$ 與 $2f$ 之間，正立放置', 'Between $f$ and $2f$ from the lens, put in upright'),
     ('離鏡頭少於 $f$，正立放置', 'Less than $f$ from the lens, put in upright')], 'D',
    r'$f<u<2f$ 時形成在 $2f$ 以外的倒立、放大實像；因為像是倒立的，幻燈片要倒轉放置，屏幕上的像才正立。A：$u>2f$ 時像縮小；B：像會倒轉；C：$u<f$ 形成虛像，不能投射在屏幕上。',
    r'For $f<u<2f$ the image is real, inverted and magnified, beyond $2f$. Since the image is inverted, the slide must be put in upside down to give an upright picture. A: for $u>2f$ the image is diminished; B: the picture would be upside down; C: for $u<f$ the image is virtual and cannot be projected.'))

# E3 易：1/v–1/u 圖截距
f = 12.5
g3 = graph(IU, IV, 25, 25, 0.004, 0.004, 5, 5, f2, f2, lines=[((0, 1 / f), (1 / f, 0))],
           pts=[(x, 1 / f - x) for x in (0.012, 0.024, 0.036, 0.048, 0.060)], sq=0.24)
Q.append(mc(1, t,
    r'一名學生用凸透鏡做實驗，量度不同物距 $u$ 的像距 $v$，然後繪畫 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖，如下圖所示。透鏡的焦距是多少？',
    r'A student carries out an experiment with a convex lens, measuring the image distance $v$ for different object distances $u$, and plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ as shown below. What is the focal length of the lens?',
    '12.5 cm', ['0.080 cm', '6.3 cm', '25 cm'], 'A',
    r'由 $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$，兩軸的截距都等於 $\dfrac{1}{f}=0.080$ cm$^{-1}$，$f=\dfrac{1}{0.080}=12.5$ cm。B：截距未取倒數；C：把兩個截距相加後才取倒數；D：把 $\dfrac{1}{u}=\dfrac{1}{v}=0.040$ cm$^{-1}$ 的點（即 $u=v=2f$）當作 $\dfrac{1}{f}$。',
    r'From $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$, both intercepts equal $\dfrac{1}{f}=0.080$ cm$^{-1}$, so $f=\dfrac{1}{0.080}=12.5$ cm. B: the reciprocal is not taken; C: the two intercepts are added before taking the reciprocal; D: takes the point $\dfrac{1}{u}=\dfrac{1}{v}=0.040$ cm$^{-1}$ (i.e. $u=v=2f$) as $\dfrac{1}{f}$.',
    fig=g3))

# E4 中：v–u 圖與 v = u 線
f = 15
cur = [(x, x * f / (x - f)) for x in (19, 20, 21, 22.5, 25, 27.5, 30, 35, 40, 50, 60, 70, 75)]
g4 = graph(r'$u$ / cm', r'$v$ / cm', 40, 40, 2, 2, 5, 5, f0, f0, curves=[cur], sq=0.16,
           extra=r'\draw[dashed] (0,0) -- (6.4,6.4) node[above right,inner sep=1pt,font=\footnotesize] {$v=u$};')
Q.append(mc(2, t,
    r'下圖顯示一塊凸透鏡所成實像的像距 $v$ 與物距 $u$ 的關係曲線，虛線是 $v=u$ 的直線。透鏡的焦距是多少？',
    r'The figure shows the curve of image distance $v$ against object distance $u$ for the real images formed by a convex lens. The dashed line is the line $v=u$. What is the focal length of the lens?',
    '15 cm', ['30 cm', '60 cm', '7.5 cm'], 'B',
    r'曲線與 $v=u$ 相交於 $u=v=30$ cm，此時物在 $2f$：$2f=30$ cm，$f=15$ cm。A：把交點讀數當作 $f$；C：以為交點在 $\dfrac{f}{2}$；D：多除了 2。',
    r'The curve meets $v=u$ at $u=v=30$ cm, which happens when the object is at $2f$: $2f=30$ cm, $f=15$ cm. A: takes the intersection reading as $f$; C: assumes the intersection is at $\dfrac{f}{2}$; D: divides by 2 once too often.',
    fig=g4))

# E5 難：m–v 圖
f = 12
pts5 = [(18, 0.5), (24, 1.0), (30, 1.5), (36, 2.0), (48, 3.0), (60, 4.0)]
for vv, mm in pts5:
    assert abs(vv / obj_u(vv, f) - mm) < 1e-9
g5 = graph(r'$v$ / cm', r'$m$', 35, 25, 2, 0.2, 5, 5, f0, f1, pts=pts5, lines=[((f, 0), (66, 66 / f - 1))], sq=0.2)
Q.append(mc(3, t,
    r'一名學生用凸透鏡在屏幕上形成實像，量度不同像距 $v$ 時像的放大率 $m$，並繪畫 $m$ 對 $v$ 的線圖，如下圖所示。由透鏡公式可得 $m=\dfrac{v}{f}-1$。透鏡的焦距是多少？',
    r'A student uses a convex lens to form real images on a screen, measures the magnification $m$ for different image distances $v$, and plots $m$ against $v$ as shown below. From the lens formula, $m=\dfrac{v}{f}-1$. What is the focal length of the lens?',
    '12 cm', ['24 cm', '6.0 cm', '0.083 cm'], 'D',
    r'由 $m=\dfrac{v}{f}-1$：$m=0$ 時 $v=f$（橫軸截距），或斜率 $=\dfrac{1}{f}=\dfrac{4.0-1.0}{60-24}=0.0833$ cm$^{-1}$，$f=12$ cm。A：讀出 $m=1$ 時的 $v$（即 $2f$）；B：多除了 2；C：斜率未取倒數。',
    r'From $m=\dfrac{v}{f}-1$: when $m=0$, $v=f$ (the horizontal intercept); or slope $=\dfrac{1}{f}=\dfrac{4.0-1.0}{60-24}=0.0833$ cm$^{-1}$, so $f=12$ cm. A: reads $v$ at $m=1$ (which is $2f$); B: divides by 2 once too often; C: the reciprocal of the slope is not taken.',
    fig=g5))

# E6 中：數據表求 f
rows6 = [(30, 60), (40, 40), (60, 30)]
for uu, vv in rows6:
    assert abs(foc(uu, vv) - 20) < 1e-9
T6 = {L: tab([[T(L, '物距 $u$ / cm', 'object distance $u$ / cm')] + [str(a) for a, b in rows6],
              [T(L, '像距 $v$ / cm', 'image distance $v$ / cm')] + [str(b) for a, b in rows6]], '|l|c|c|c|') for L in ('zh', 'en')}
Q.append(mc(2, t,
    r'一名學生用一塊凸透鏡在屏幕上成像，記錄了下表的數據。透鏡的焦距是多少？',
    r'A student forms images on a screen with a convex lens and records the data in the table below. What is the focal length of the lens?',
    '20 cm', ['40 cm', '10 cm', '60 cm'], 'C',
    r'任何一組數據：$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{40}=\dfrac{1}{20}$，$f=20$ cm。A：誤以為 $u=v$ 時 $u=f$（其實 $u=v=2f$）；B：再多除了 2；D：取了最大的讀數。',
    r'Any set of data: $\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{40}=\dfrac{1}{20}$, $f=20$ cm. A: assumes $u=f$ when $u=v$ (actually $u=v=2f$); B: halves once more; D: takes the largest reading.',
    fig_zh=T6['zh'], fig_en=T6['en']))

# E7 中：實驗注意事項
Q.append(mc(2, t,
    r'在「量度凸透鏡的物距 $u$ 和像距 $v$ 以求焦距」的實驗中，以下哪些做法可以提高結果的準確度？\\(1) 把屏幕前後移動，找出像最清晰的位置才讀數。\\(2) 在較暗的環境進行實驗。\\(3) 把物體放在非常接近焦點的位置，使像距盡量小。',
    r'In an experiment to find the focal length of a convex lens by measuring the object distance $u$ and image distance $v$, which of the following practices can improve the accuracy of the result?\\(1) Moving the screen back and forth to locate the position of the sharpest image before taking readings.\\(2) Carrying out the experiment in a dim environment.\\(3) Placing the object very close to the focal point so that the image distance is as small as possible.',
    st('12'), [st('1'), st('123'), st('23')], 'A',
    r'(1)、(2) 正確：較暗的環境令屏幕上的像更清楚，較易判斷清晰位置。(3) 錯：物體接近焦點時像距非常大（趨向無限大），不是很小。',
    r'(1) and (2) are correct: a dim environment makes the image on the screen clearer, so the sharp position is easier to judge. (3) is wrong: when the object is close to the focal point, the image distance becomes very large (tends to infinity), not small.'))

# E8 中：相機鏡頭移動範圍
f, u = 40.0, 1000.0
v = img_v(u, f); dv = v - f
Q.append(mc(2, t,
    r'一部照相機的鏡頭可視為一塊焦距為 40 mm 的凸透鏡，可拍攝由鏡頭前 1.0 m 至無限遠的物體。為了在感光元件上得到清晰的像，鏡頭與感光元件的距離最少要能夠改變多少？',
    r'The lens of a camera can be regarded as a convex lens of focal length 40 mm. The camera can photograph objects from 1.0 m in front of the lens to infinity. For a sharp image on the image sensor, by at least how much must the lens-to-sensor distance be adjustable?',
    sf(dv, 2) + ' mm', [sf(f - 1 / (1 / f + 1 / u), 2) + ' mm', sf(v, 3) + ' mm', sf(dv * 10, 2) + ' mm'], 'B',
    r'物在無限遠：$v=40$ mm；物在 1000 mm：$\dfrac{1}{v}=\dfrac{1}{40}-\dfrac{1}{1000}$，$v=%s$ mm。改變量 $=%s-40=%s$ mm。A：誤用 $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$；C：只給出像距；D：單位換算錯。' % (sf(v, 3), sf(v, 3), sf(dv, 2)),
    r'Object at infinity: $v=40$ mm; object at 1000 mm: $\dfrac{1}{v}=\dfrac{1}{40}-\dfrac{1}{1000}$, $v=%s$ mm. Change $=%s-40=%s$ mm. A: uses $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$; C: only the image distance; D: wrong unit conversion.' % (sf(v, 3), sf(v, 3), sf(dv, 2))))

# E9 中：投影機屏幕移遠
Q.append(mc(2, t,
    r'一部投影機在屏幕上形成清晰的像。把投影機移離屏幕後，要調校鏡頭與幻燈片的距離，才可再次得到清晰的像。以下哪一項正確描述所需的調校及新的像？',
    r'A projector forms a sharp image on a screen. The projector is then moved farther away from the screen, and the distance between the lens and the slide must be adjusted to obtain a sharp image again. Which of the following correctly describes the adjustment and the new image?',
    ('鏡頭移近幻燈片；像變大', 'Move the lens closer to the slide; the image becomes larger'),
    [('鏡頭移離幻燈片；像變大', 'Move the lens away from the slide; the image becomes larger'),
     ('鏡頭移離幻燈片；像變小', 'Move the lens away from the slide; the image becomes smaller'),
     ('鏡頭移近幻燈片；像變小', 'Move the lens closer to the slide; the image becomes smaller')], 'D',
    r'像距 $v$ 增大，由 $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$，$u$ 要減小（但仍大於 $f$），即鏡頭移近幻燈片；$m=\dfrac{v}{u}$ 增大，像變大。',
    r'The image distance $v$ increases. From $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$, $u$ must decrease (still greater than $f$), i.e. the lens moves closer to the slide; $m=\dfrac{v}{u}$ increases, so the image becomes larger.'))

# E10 中：放大鏡物體移向焦點
Q.append(mc(2, t,
    r'一名學生透過放大鏡觀看米粒上的微雕。他把米粒由貼近透鏡的位置慢慢移向焦點，米粒一直在焦點以內。在這過程中，看到的虛像有何改變？',
    r'A student looks at a micro-carving on a grain of rice through a magnifying glass. He moves the rice grain slowly from a position very close to the lens towards the focal point, always keeping it within the focal point. How does the virtual image seen change during the process?',
    ('像變大，並移離透鏡', 'The image becomes larger and moves away from the lens'),
    [('像變小，並移近透鏡', 'The image becomes smaller and moves towards the lens'),
     ('像變大，並移近透鏡', 'The image becomes larger and moves towards the lens'),
     ('像的大小不變，只是移離透鏡', 'The image size is unchanged but it moves away from the lens')], 'C',
    r'虛像 $|v|=\dfrac{uf}{f-u}$：$u$ 增大至接近 $f$ 時，$|v|$ 迅速增大（像移離透鏡），$m=\dfrac{|v|}{u}=\dfrac{f}{f-u}$ 也增大。例如 $f=10$ cm：$u=2$ cm 時 $m=1.25$；$u=8$ cm 時 $m=5$。',
    r'For the virtual image $|v|=\dfrac{uf}{f-u}$: as $u$ increases towards $f$, $|v|$ increases rapidly (the image moves away from the lens) and $m=\dfrac{|v|}{u}=\dfrac{f}{f-u}$ also increases. E.g. $f=10$ cm: $m=1.25$ at $u=2$ cm; $m=5$ at $u=8$ cm.'))

# E11 難：1/v–1/u 圖找異常數據
f = 10
xs11 = [0.020, 0.030, 0.040, 0.050, 0.060, 0.070, 0.080]
pts11 = [(x, 1 / f - x) for x in xs11]
pts11[3] = (0.050, 0.064)
g11 = graph(IU, IV, 30, 30, 0.004, 0.004, 5, 5, f2, f2, pts=pts11, lines=[((0, 0.1), (0.1, 0))], sq=0.2)
Q.append(mc(3, t,
    r'一名學生量度凸透鏡的物距 $u$ 和像距 $v$，繪畫 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖，並畫出最佳擬合直線，如下圖所示。以下哪一項正確？',
    r'A student measures the object distance $u$ and image distance $v$ for a convex lens, plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ and draws the best-fit straight line as shown below. Which of the following is correct?',
    ('$f=10$ cm；$\\dfrac{1}{u}=0.050$ cm$^{-1}$ 的數據應重新量度', '$f=10$ cm; the reading at $\\dfrac{1}{u}=0.050$ cm$^{-1}$ should be measured again'),
    [('$f=10$ cm；$\\dfrac{1}{u}=0.020$ cm$^{-1}$ 的數據應重新量度', '$f=10$ cm; the reading at $\\dfrac{1}{u}=0.020$ cm$^{-1}$ should be measured again'),
     ('$f=5.0$ cm；$\\dfrac{1}{u}=0.050$ cm$^{-1}$ 的數據應重新量度', '$f=5.0$ cm; the reading at $\\dfrac{1}{u}=0.050$ cm$^{-1}$ should be measured again'),
     ('$f=0.10$ cm；所有數據都可信', '$f=0.10$ cm; all readings are reliable')], 'A',
    r'兩軸截距都是 $0.10$ cm$^{-1}$，$f=\dfrac{1}{0.10}=10$ cm。$\dfrac{1}{u}=0.050$ cm$^{-1}$ 的數據點明顯偏離直線，應重新量度。B：該點在直線上；C：把兩個截距相加才取倒數；D：截距未取倒數。',
    r'Both intercepts are $0.10$ cm$^{-1}$, so $f=\dfrac{1}{0.10}=10$ cm. The point at $\dfrac{1}{u}=0.050$ cm$^{-1}$ lies clearly off the line and should be measured again. B: that point is on the line; C: the intercepts are added before taking the reciprocal; D: the reciprocal is not taken.',
    fig=g11))

# E12 中：u < f 時無讀數
Q.append(mc(2, t,
    r'在量度凸透鏡的 $u$ 和 $v$ 的實驗中，當物體放在焦點以內時，無論怎樣移動屏幕，都不能在屏幕上得到像。以下哪些是原因？\\(1) 所成的像是虛像。\\(2) 像與物體在透鏡的同一邊。\\(3) 折射光線離開透鏡後是發散的，不會相交。',
    r'In an experiment to measure $u$ and $v$ for a convex lens, when the object is placed within the focal point, no image can be obtained on the screen no matter how the screen is moved. Which of the following are the reasons?\\(1) The image formed is virtual.\\(2) The image is on the same side of the lens as the object.\\(3) The refracted rays diverge after leaving the lens and do not meet.',
    st('123'), [st('1'), st('12'), st('13')], 'B',
    r'物在焦點以內時，折射光線發散，不會真正相交，只是反向延長線在物體同一邊相交，形成虛像，所以不能投射在屏幕上。三項都正確。',
    r'With the object within the focal point, the refracted rays diverge and never actually meet; only their backward extensions meet on the same side as the object, forming a virtual image that cannot be caught on a screen. All three are correct.'))

# E13 中：遠物法誤差
u, v = 500.0, 20.1
f = foc(u, v)
Q.append(mc(2, t,
    r'一名學生用遠物法量度凸透鏡的焦距。他以 5.0 m 外的一棵樹作為物體，量得透鏡與屏幕的距離為 20.1 cm，便把 20.1 cm 當作焦距。根據透鏡公式，透鏡的真正焦距是多少？',
    r'A student measures the focal length of a convex lens by the distant-object method. Using a tree 5.0 m away as the object, he finds the lens-to-screen distance to be 20.1 cm and takes 20.1 cm as the focal length. According to the lens formula, what is the actual focal length of the lens?',
    sf(f, 3) + ' cm', ['20.1 cm', sf(1 / (1 / v - 1 / u), 3) + ' cm', sf(v / 2, 3) + ' cm'], 'C',
    r'$\dfrac{1}{f}=\dfrac{1}{500}+\dfrac{1}{20.1}$，$f=%s$ cm，略小於 20.1 cm（樹不是真正在無限遠）。A：忽略物距；B：把 $\dfrac{1}{u}$ 減去而不是加上；D：誤以為像在 $2f$。' % sf(f, 3),
    r'$\dfrac{1}{f}=\dfrac{1}{500}+\dfrac{1}{20.1}$, $f=%s$ cm, slightly less than 20.1 cm (the tree is not really at infinity). A: ignores the object distance; B: subtracts $\dfrac{1}{u}$ instead of adding it; D: assumes the image is at $2f$.' % sf(f, 3)))

# E14 中：相機對焦距離
f, v = 35.0, 35.5
u = obj_u(v, f)
Q.append(mc(2, t,
    r'一部照相機的鏡頭可視為一塊焦距為 35 mm 的凸透鏡。鏡頭調校至與感光元件相距 35.5 mm。在鏡頭前多遠的物體會在感光元件上形成清晰的像？',
    r'The lens of a camera can be regarded as a convex lens of focal length 35 mm. The lens is adjusted to be 35.5 mm from the image sensor. How far in front of the lens must an object be to form a sharp image on the sensor?',
    sf(u / 1000, 2) + ' m', [sf(1 / (1 / f + 1 / v), 3) + ' mm', '0.50 mm', '70.5 mm'], 'D',
    r'$\dfrac{1}{u}=\dfrac{1}{35}-\dfrac{1}{35.5}$，$u=%s$ mm $\approx%s$ m。A：誤寫成 $\dfrac{1}{u}=\dfrac{1}{f}+\dfrac{1}{v}$；B：只是 $v-f$；C：把 $f$ 與 $v$ 相加。' % (sf(u, 3), sf(u / 1000, 2)),
    r'$\dfrac{1}{u}=\dfrac{1}{35}-\dfrac{1}{35.5}$, $u=%s$ mm $\approx%s$ m. A: uses $\dfrac{1}{u}=\dfrac{1}{f}+\dfrac{1}{v}$; B: just $v-f$; C: adds $f$ and $v$.' % (sf(u, 3), sf(u / 1000, 2))))
assert abs(u - 2485) < 1e-6

# E15 易：哪一項形成虛像
Q.append(mc(1, t,
    r'以下哪一種用途中，凸透鏡形成的是虛像？',
    r'In which of the following uses does a convex lens form a virtual image?',
    ('放大鏡', 'a magnifying glass'),
    [('照相機', 'a camera'), ('投影機', 'a projector'), ('放大機（把底片印成大照片）', 'an enlarger (printing large photographs from negatives)')], 'A',
    r'放大鏡的物體在焦點以內，形成正立、放大的虛像。照相機、投影機和放大機都把實像投射在感光元件、屏幕或相紙上。',
    r'In a magnifying glass the object is within the focal point, giving an erect, magnified virtual image. A camera, a projector and an enlarger all form real images on a sensor, a screen or photographic paper.'))

# E16 難：uv 對 (u+v) 圖
f = 8
pairs = [(9, 72), (10, 40), (12, 24), (16, 16), (20, 40 / 3)]
pts16 = [(a + b, a * b) for a, b in pairs]
for a, b in pairs:
    assert abs(foc(a, b) - f) < 1e-9
g16 = graph(r'$(u+v)$ / cm', r'$uv$ / cm$^2$', 45, 40, 2, 20, 5, 10, f0, f0, pts=pts16, lines=[((0, 0), (90, 720))], sq=0.14)
Q.append(mc(3, t,
    r'一名學生量度凸透鏡的物距 $u$ 和像距 $v$，然後以 $uv$ 為縱軸、$(u+v)$ 為橫軸繪畫線圖，得出一條穿過原點的直線，如下圖所示。透鏡的焦距是多少？',
    r'A student measures the object distance $u$ and image distance $v$ for a convex lens, and plots $uv$ on the vertical axis against $(u+v)$ on the horizontal axis. A straight line through the origin is obtained, as shown below. What is the focal length of the lens?',
    '8.0 cm', ['0.125 cm', '16 cm', '32 cm'], 'B',
    r'$\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$ 可寫成 $\dfrac{u+v}{uv}=\dfrac{1}{f}$，即 $uv=f(u+v)$，所以斜率 $=f=\dfrac{720}{90}=8.0$ cm。A：把斜率取了倒數；C：誤以為斜率是 $\dfrac{f}{2}$；D：讀出最小的 $(u+v)$，那是 $4f$。',
    r'$\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$ can be written as $\dfrac{u+v}{uv}=\dfrac{1}{f}$, i.e. $uv=f(u+v)$, so the slope $=f=\dfrac{720}{90}=8.0$ cm. A: takes the reciprocal of the slope; C: assumes the slope is $\dfrac{f}{2}$; D: reads the smallest $(u+v)$, which is $4f$.',
    fig=g16))

# E17 易：相機像的性質
Q.append(mc(1, t,
    r'照相機拍攝遠處的景物時，感光元件上的像有甚麼性質？',
    r'When a camera photographs a distant scene, what are the properties of the image on the image sensor?',
    ('實像、倒立、縮小', 'real, inverted, diminished'),
    [('虛像、正立、縮小', 'virtual, erect, diminished'), ('實像、正立、縮小', 'real, erect, diminished'), ('實像、倒立、放大', 'real, inverted, magnified')], 'C',
    r'景物在 $2f$ 以外，凸透鏡在 $f$ 與 $2f$ 之間形成倒立、縮小的實像。A：虛像不能落在感光元件上；B：實像是倒立的；D：$u>2f$ 時像縮小。',
    r'The scene is beyond $2f$, so the convex lens forms a real, inverted, diminished image between $f$ and $2f$. A: a virtual image cannot fall on the sensor; B: a real image is inverted; D: for $u>2f$ the image is diminished.'))


def lampwall(L, u=None, D=None):
    b = PIC + r'\draw[dashed,gray] (0.4,0) -- (4.6,0) (5.2,0) -- (8.0,0);'
    b += bulb(0.0, 0.0, 0.9) + r'\node[below,inner sep=2pt] at (0,-0.95) {%s};' % T(L, '燈泡', 'lamp')
    b += lens(1.8, 0.9, True, T(L, '凸透鏡', 'convex lens'))
    b += r'\draw (4.8,-0.15) -- (5.0,0.15) (5.0,-0.15) -- (5.2,0.15);'
    b += r'\fill[gray!40] (8.0,-1.6) rectangle (8.25,1.6); \draw (8.0,-1.6) -- (8.0,1.6); \node[above,inner sep=2pt] at (8.1,1.6) {%s};' % T(L, '牆', 'wall')
    if u:
        b += dimh(0.0, 1.8, -1.55, u)
    if D:
        b += dimh(1.8, 8.0, -2.3, D)
    return b + END


def twolens(L):
    b = PIC + r'\draw[dashed,gray] (-0.3,0) -- (8.4,0);'
    b += arrow_obj(0, 0.8, T(L, '物體', 'object'))
    b += lens(2.0, 1.2, True, '$\\mathrm{L_1}$')
    b += r'\draw[line width=0.8pt,dash pattern=on 3pt off 2pt,' + AR + '-' + AR + r'] (6.0,-1.2) -- (6.0,1.2); \node[above,inner sep=2pt] at (6.0,1.25) {$\mathrm{L_2}$};'
    b += screen(8.0, 1.4, T(L, '屏幕', 'screen'))
    b += dimh(0, 2.0, -1.7, '20.0 cm') + dimh(0, 6.0, -2.45, '60.0 cm') + dimh(0, 8.0, -3.2, '80.0 cm')
    return b + END


# =====================================================================
# 量度焦距及應用 SQ（10）
# =====================================================================
# ES1 易：遠物法
Q.append(sq(1, t,
    r'一名學生用一塊凸透鏡、一塊白色屏幕和一把米尺，以遠處的窗戶作為物體，粗略量度透鏡的焦距，如下圖所示（不按比例）。',
    r'A student roughly measures the focal length of a convex lens using the lens, a white screen and a metre rule, with a distant window as the object, as shown below (not to scale).',
    [P(2, 4, r'描述量度焦距的步驟。', r'Describe the procedure for measuring the focal length.',
       r'把透鏡對着遠處的窗戶，前後移動屏幕（或透鏡），直至屏幕上出現清晰的像 1；用米尺量度透鏡（光心）與屏幕的距離，即為焦距 1',
       r'Point the lens towards the distant window and move the screen (or lens) back and forth until a sharp image appears on the screen 1; measure the distance between the lens (optical centre) and the screen with the metre rule; this is the focal length 1', '1+1'),
     P(1, 2, r'為何這方法只能得出焦距的近似值？', r'Why does this method give only an approximate value of the focal length?',
       r'窗戶並非真正在無限遠處，射到透鏡的光線不是完全平行，像距略大於焦距 1', r'The window is not really at infinity, so the rays reaching the lens are not exactly parallel and the image distance is slightly larger than $f$ 1', '1'),
     P(1, 2, r'量得的距離是 14.6 cm。透鏡的真正焦距比 14.6 cm 略大還是略小？試用透鏡公式說明。', r'The distance measured is 14.6 cm. Is the actual focal length slightly larger or slightly smaller than 14.6 cm? Explain using the lens formula.',
       r'略小：$\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{14.6}>\dfrac{1}{14.6}$ 1', r'Slightly smaller: $\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{14.6}>\dfrac{1}{14.6}$ 1', '1')],
    **figs(distant, '$v$')))

# ES2 中：1/u–1/v 數據及圖
f = 12
us2 = [15, 18, 20, 24, 30, 40]
vs2 = [img_v(x, f) for x in us2]
vrec = [sf(x, 3) for x in vs2]
iu = [sf(1 / x, 3) for x in us2]
iv = [sf(1 / float(x), 3) for x in vrec]
T2 = {}
for L in ('zh', 'en'):
    iu_ = ['$%s$' % x for x in iu]; iv_ = ['$%s$' % x for x in iv]
    iu_[3] = ''; iv_[3] = ''
    T2[L] = tab([['$u$ / cm'] + [str(x) for x in us2], ['$v$ / cm'] + vrec,
                 ['$1/u$ / cm$^{-1}$'] + iu_, ['$1/v$ / cm$^{-1}$'] + iv_], '|c|' + 'c|' * 6)
g2 = graph(IU, IV, 25, 25, 0.004, 0.004, 5, 5, f2, f2, pts=[(1 / a, 1 / float(b)) for a, b in zip(us2, vrec)],
           lines=[((0, 1 / f), (1 / f, 0))], sq=0.25)
Q.append(sq(2, t,
    r'一名學生把發光物體、凸透鏡和屏幕放在光具座上。對每一個物距 $u$，他移動屏幕直至像最清晰，並記錄像距 $v$。結果如下表所示。',
    r'A student places a luminous object, a convex lens and a screen on an optical bench. For each object distance $u$, he moves the screen until the image is sharpest and records the image distance $v$. The results are shown in the table below.',
    [P(2, 2, r'求表中 $u=24$ cm 一欄的 $\dfrac{1}{u}$ 和 $\dfrac{1}{v}$。', r'Find $\dfrac{1}{u}$ and $\dfrac{1}{v}$ for the column $u=24$ cm in the table.',
       r'$\dfrac{1}{u}=%s$ cm$^{-1}$ 1A；$\dfrac{1}{v}=%s$ cm$^{-1}$ 1A' % (iu[3], iv[3]), r'$\dfrac{1}{u}=%s$ cm$^{-1}$ 1A; $\dfrac{1}{v}=%s$ cm$^{-1}$ 1A' % (iu[3], iv[3]), '1A+1A'),
     P(2, 3, r'學生把數據畫成 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖，並畫出最佳擬合直線，如下圖所示。由線圖求透鏡的焦距。', r'The student plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ and draws the best-fit straight line as shown below. Find the focal length of the lens from the graph.',
       r'截距 $=\dfrac{1}{f}\approx0.083$ cm$^{-1}$ 1M；$f\approx12$ cm 1A（接受 11.7–12.3 cm）', r'Intercept $=\dfrac{1}{f}\approx0.083$ cm$^{-1}$ 1M; $f\approx12$ cm 1A (accept 11.7–12.3 cm)', '1M+1A', fig=g2),
     P(1, 2, r'學生發現 $u=10$ cm 時無法在屏幕上得到像。解釋原因。', r'The student finds that no image can be obtained on the screen when $u=10$ cm. Explain why.',
       r'$u<f$，透鏡形成虛像，不能投射在屏幕上 1', r'$u<f$, so the lens forms a virtual image, which cannot be formed on a screen 1', '1'),
     P(1, 2, r'建議一項可提高實驗準確度的做法。', r'Suggest one practice that can improve the accuracy of the experiment.',
       r'在較暗的環境進行／前後移動屏幕找出最清晰的位置／由透鏡中心量度距離／每個物距重複量度取平均（任何一項）1',
       r'Work in a dim room / move the screen back and forth to find the sharpest position / measure from the centre of the lens / repeat for each $u$ and take the average (any one) 1', '1')],
    fig_zh=T2['zh'], fig_en=T2['en']))

# ES3 中：v–u 曲線
f = 20
cur3 = [(x, x * f / (x - f)) for x in (25, 26, 27.5, 30, 33, 36, 40, 45, 50, 60, 70, 80, 90, 100)]
g3b = graph(r'$u$ / cm', r'$v$ / cm', 50, 50, 2, 2, 10, 10, f0, f0, curves=[cur3], sq=0.13,
            extra=r'\draw[dashed] (0,0) -- (6.5,6.5) node[above right,inner sep=1pt,font=\footnotesize] {$v=u$};')
Q.append(sq(2, t,
    r'下圖顯示一塊凸透鏡形成實像時，像距 $v$ 隨物距 $u$ 改變的曲線。虛線是 $v=u$ 的直線。',
    r'The figure shows how the image distance $v$ varies with the object distance $u$ when a convex lens forms real images. The dashed line is the line $v=u$.',
    [P(2, 3, r'由曲線與虛線的交點，求透鏡的焦距。', r'From the intersection of the curve and the dashed line, find the focal length of the lens.',
       r'交點 $u=v=40$ cm，即 $u=2f$ 1M；$f=20$ cm 1A', r'Intersection at $u=v=40$ cm, i.e. $u=2f$ 1M; $f=20$ cm 1A', '1M+1A'),
     P(1, 2, r'由曲線讀出 $u=30$ cm 時的像距，並求像的放大率。', r'Read the image distance at $u=30$ cm from the curve and find the magnification of the image.',
       r'$v=60$ cm，$m=\dfrac{60}{30}=2.0$ 1A', r'$v=60$ cm, $m=\dfrac{60}{30}=2.0$ 1A', '1A'),
     P(1, 2, r'描述物體由 100 cm 移向 25 cm 時，像距如何改變。', r'Describe how the image distance changes as the object moves from 100 cm to 25 cm.',
       r'像距增大，而且越接近焦點增大得越快 1', r'The image distance increases, and increases more and more rapidly as the object approaches the focal point 1', '1'),
     P(1, 2, r'若物距非常大，像距會趨向甚麼數值？', r'If the object distance is very large, what value does the image distance approach?',
       r'趨向焦距，即 20 cm 1', r'It approaches the focal length, i.e. 20 cm 1', '1')],
    fig=g3b))
assert abs(img_v(30, f) - 60) < 1e-9

# ES4 難：u 對 1/m 線圖
f = 15
ms4 = [4.0, 3.0, 2.0, 1.0, 0.5]
us4 = [f * (1 + 1 / mm) for mm in ms4]
for uu, mm in zip(us4, ms4):
    assert abs(img_v(uu, f) / uu - mm) < 1e-9
T4 = {L: tab([[T(L, '放大率 $m$', 'magnification $m$')] + [sf(mm, 2) for mm in ms4],
              [T(L, '物距 $u$ / cm', 'object distance $u$ / cm')] + [sf(uu, 4) if uu < 20 else sf(uu, 3) for uu in us4]], '|l|c|c|c|c|c|') for L in ('zh', 'en')}
g4b = graph(r'$\dfrac{1}{m}$', r'$u$ / cm', 50, 50, 0.05, 1, 10, 10, f1, f0, pts=[(1 / mm, uu) for mm, uu in zip(ms4, us4)],
            lines=[((0, f), (2.3, f * 3.3))], sq=0.12)
Q.append(sq(3, t,
    r'一名學生用一塊凸透鏡在屏幕上形成實像，量度不同物距 $u$ 時像的放大率 $m$，結果如下表所示。',
    r'A student uses a convex lens to form real images on a screen and measures the magnification $m$ of the image for different object distances $u$. The results are shown in the table below.',
    [P(2, 4, r'由透鏡公式 ' + LF + r' 及 $m=\dfrac{v}{u}$，證明 $u=f+\dfrac{f}{m}$。', r'Using the lens formula ' + LF + r' and $m=\dfrac{v}{u}$, show that $u=f+\dfrac{f}{m}$.',
       r'以 $v=mu$ 代入：$\dfrac{1}{u}+\dfrac{1}{mu}=\dfrac{1}{f}$ 1M；$\dfrac{m+1}{mu}=\dfrac{1}{f}$，$u=\dfrac{f(m+1)}{m}=f+\dfrac{f}{m}$ 1',
       r'Substitute $v=mu$: $\dfrac{1}{u}+\dfrac{1}{mu}=\dfrac{1}{f}$ 1M; $\dfrac{m+1}{mu}=\dfrac{1}{f}$, so $u=\dfrac{f(m+1)}{m}=f+\dfrac{f}{m}$ 1', '1M+1'),
     P(2, 3, r'學生繪畫 $u$ 對 $\dfrac{1}{m}$ 的線圖，如下圖所示。由線圖求透鏡的焦距。', r'The student plots $u$ against $\dfrac{1}{m}$ as shown below. Find the focal length of the lens from the graph.',
       r'縱軸截距（或斜率）$=f$ 1M；$f=15$ cm 1A', r'The vertical intercept (or the slope) $=f$ 1M; $f=15$ cm 1A', '1M+1A', fig=g4b),
     P(1, 2, r'物距接近焦距時，像的放大率會怎樣？', r'What happens to the magnification of the image as the object distance approaches the focal length?',
       r'$\dfrac{1}{m}\to0$，放大率趨向無限大 1', r'$\dfrac{1}{m}\to0$, so the magnification tends to infinity 1', '1'),
     P(2, 3, r'求像的放大率為 1.5 時的物距。', r'Find the object distance when the magnification of the image is 1.5.',
       r'$u=15+\dfrac{15}{1.5}$ 1M $=%s$ cm 1A' % sf(15 + 15 / 1.5, 2), r'$u=15+\dfrac{15}{1.5}$ 1M $=%s$ cm 1A' % sf(15 + 15 / 1.5, 2), '1M+1A')],
    fig_zh=T4['zh'], fig_en=T4['en']))
assert abs(img_v(25, f) / 25 - 1.5) < 1e-9

# ES5 易：放大鏡
f, v = 5.0, -25.0
u = obj_u(v, f); m = -v / u
Q.append(sq(1, t,
    r'一名鐘錶維修員用一塊焦距為 5.0 cm 的凸透鏡作放大鏡，觀看手錶內的細小齒輪。',
    r'A watch repairer uses a convex lens of focal length 5.0 cm as a magnifying glass to look at the tiny gears inside a watch.',
    [P(1, 2, r'齒輪應放在透鏡前哪個範圍？', r'Within what range in front of the lens should the gears be placed?',
       r'在透鏡與焦點之間（少於 5.0 cm）1', r'Between the lens and the focal point (less than 5.0 cm) 1', '1'),
     P(1, 2, r'寫出所看到的像的兩項性質。', r'State two properties of the image seen.',
       r'虛像、正立、放大（任何兩項）1', r'Virtual, erect, magnified (any two) 1', '1'),
     P(3, 4, r'若所看到的像在透鏡前 25 cm 處，求齒輪與透鏡的距離及像的放大率。', r'If the image seen is 25 cm in front of the lens, find the distance between the gears and the lens and the magnification of the image.',
       r'$\dfrac{1}{u}+\dfrac{1}{-25}=\dfrac{1}{5.0}$ 1M；$u=%s$ cm 1A；$m=\dfrac{25}{%s}=%s$ 1A' % (sf(u, 3), sf(u, 3), sf(m, 2)),
       r'$\dfrac{1}{u}+\dfrac{1}{-25}=\dfrac{1}{5.0}$ 1M; $u=%s$ cm 1A; $m=\dfrac{25}{%s}=%s$ 1A' % (sf(u, 3), sf(u, 3), sf(m, 2)), '1M+1A+1A')]))
assert abs(m - 6) < 1e-9

# ES6 中：相機鏡頭與感光元件距離
f = 50.0
us6 = [500.0, 1000.0, 5000.0]
vs6 = [img_v(x, f) for x in us6]
T6b = {}
for L in ('zh', 'en'):
    T6b[L] = tab([[T(L, '物距', 'object distance'), '0.50 m', '1.0 m', '5.0 m', T(L, '無限遠', 'infinity')],
                  [T(L, '鏡頭與感光元件的距離 / mm', 'lens-to-sensor distance / mm'), '', sf(vs6[1], 3), '', '50.0']], '|l|c|c|c|c|')
umin = obj_u(55.0, f)
Q.append(sq(2, t,
    r'一部照相機的鏡頭可視為一塊焦距為 50.0 mm 的凸透鏡。對焦時，鏡頭前後移動，改變鏡頭與感光元件的距離。下表列出拍攝不同物距的物體時，鏡頭與感光元件所需的距離。',
    r'The lens of a camera can be regarded as a convex lens of focal length 50.0 mm. To focus, the lens moves back and forth to change the lens-to-sensor distance. The table lists the lens-to-sensor distances required for objects at different distances.',
    [P(2, 3, r'求表中物距為 0.50 m 及 5.0 m 時鏡頭與感光元件的距離。', r'Find the lens-to-sensor distances in the table for object distances of 0.50 m and 5.0 m.',
       r'$%s$ mm 1A；$%s$ mm 1A' % (sf(vs6[0], 3), sf(vs6[2], 3)), r'$%s$ mm 1A; $%s$ mm 1A' % (sf(vs6[0], 3), sf(vs6[2], 3)), '1A+1A'),
     P(1, 2, r'根據表中結果，說明拍攝較近的物體時鏡頭應怎樣移動。', r'Based on the results in the table, state how the lens should be moved when photographing a nearer object.',
       r'物距越小，像距越大，所以鏡頭要移離感光元件 1', r'The smaller the object distance, the larger the image distance, so the lens should move away from the sensor 1', '1'),
     P(2, 3, r'鏡頭與感光元件的距離最大可調至 55.0 mm。求這部照相機能清晰拍攝的最近物距。', r'The lens-to-sensor distance can be adjusted to at most 55.0 mm. Find the shortest object distance that this camera can photograph sharply.',
       r'$\dfrac{1}{u}=\dfrac{1}{50.0}-\dfrac{1}{55.0}$ 1M；$u=%s$ mm $=%s$ m 1A' % (sf(umin, 3), sf(umin / 1000, 2)),
       r'$\dfrac{1}{u}=\dfrac{1}{50.0}-\dfrac{1}{55.0}$ 1M; $u=%s$ mm $=%s$ m 1A' % (sf(umin, 3), sf(umin / 1000, 2)), '1M+1A')],
    fig_zh=T6b['zh'], fig_en=T6b['en']))
assert abs(umin - 550) < 1e-6

# ES7 中：燈絲在牆上成像，兩個位置
ho, hi, v = 1.5, 30.0, 240.0
m = hi / ho; u = v / m; f = foc(u, v); Dd = u + v
Q.append(sq(2, t,
    r'一個燈泡與一幅白牆固定不動。把一塊凸透鏡放在燈泡前 $u$ 處時，燈泡內高 1.5 cm 的燈絲在牆上形成高 30 cm 的清晰的像，牆與透鏡相距 2.40 m，如下圖所示（不按比例）。',
    r'A lamp and a white wall are fixed. When a convex lens is placed at a distance $u$ in front of the lamp, the filament of height 1.5 cm forms a sharp image 30 cm tall on the wall, which is 2.40 m from the lens, as shown below (not to scale).',
    [P(1, 2, r'求像的放大率。', r'Find the magnification of the image.', r'$m=\dfrac{30}{1.5}=%s$ 1A' % sf(m, 2), r'$m=\dfrac{30}{1.5}=%s$ 1A' % sf(m, 2), '1A'),
     P(2, 3, r'求 $u$。', r'Find $u$.', r'$u=\dfrac{240}{20}$ 1M $=%s$ cm 1A' % sf(u, 2), r'$u=\dfrac{240}{20}$ 1M $=%s$ cm 1A' % sf(u, 2), '1M+1A'),
     P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
       r'$\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{240}$ 1M；$f=%s$ cm 1A' % sf(f, 3), r'$\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{240}$ 1M; $f=%s$ cm 1A' % sf(f, 3), '1M+1A'),
     P(2, 3, r'把透鏡移向牆，在另一位置可再次在牆上得到清晰的像。這時透鏡與燈泡相距多少？像有多高？', r'When the lens is moved towards the wall, a sharp image is obtained on the wall again at another position. How far is the lens from the lamp now, and how tall is the image?',
       r'$u$、$v$ 互換：透鏡與燈泡相距 %s cm 1A；$m=\dfrac{12}{240}=0.05$，像高 $=0.05\times1.5=%s$ cm 1A' % (sf(v, 3), sf(ho * u / v, 3)),
       r'$u$ and $v$ interchange: the lens is %s cm from the lamp 1A; $m=\dfrac{12}{240}=0.05$, image height $=0.05\times1.5=%s$ cm 1A' % (sf(v, 3), sf(ho * u / v, 3)), '1A+1A')],
    **figs(lampwall, u='$u$', D='2.40 m')))
assert abs(u - 12) < 1e-9

# ES8 易：重複量度
u = 30.0
vv8 = [59.5, 60.6, 60.2]
vm = sum(vv8) / 3; f = foc(u, vm)
T8 = {L: tab([[T(L, '次數', 'trial'), '1', '2', '3'], [T(L, '像距 $v$ / cm', 'image distance $v$ / cm')] + ['%.1f' % x for x in vv8]], '|l|c|c|c|') for L in ('zh', 'en')}
Q.append(sq(1, t,
    r'一名學生把物體放在凸透鏡前 30.0 cm 處，三次移動屏幕找出最清晰的像，記錄像距如下表。',
    r'A student places an object 30.0 cm in front of a convex lens. He locates the sharpest image on a screen three times and records the image distances in the table below.',
    [P(1, 2, r'為何要重複量度？', r'Why are the measurements repeated?', r'減少隨機誤差（判斷像最清晰的位置有誤差），取平均值較準確 1',
       r'To reduce random errors (in judging the position of the sharpest image); the average is more reliable 1', '1'),
     P(1, 2, r'求像距的平均值。', r'Find the average image distance.', r'$\dfrac{59.5+60.6+60.2}{3}=%s$ cm 1A' % sf(vm, 3), r'$\dfrac{59.5+60.6+60.2}{3}=%s$ cm 1A' % sf(vm, 3), '1A'),
     P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
       r'$\dfrac{1}{f}=\dfrac{1}{30.0}+\dfrac{1}{%s}$ 1M；$f=%s$ cm 1A' % (sf(vm, 3), sf(f, 3)), r'$\dfrac{1}{f}=\dfrac{1}{30.0}+\dfrac{1}{%s}$ 1M; $f=%s$ cm 1A' % (sf(vm, 3), sf(f, 3)), '1M+1A'),
     P(1, 2, r'寫出這個實驗的一個誤差來源。', r'State one source of error in this experiment.',
       r'難以準確判斷像最清晰的位置／透鏡中心的位置不易確定（任何一項）1', r'Difficulty in judging the position of the sharpest image / uncertainty in the position of the centre of the lens (any one) 1', '1')],
    fig_zh=T8['zh'], fig_en=T8['en']))

# ES9 難：驗證 m = v/u，找出異常像高，光具座長度限制
f9, ho9 = 12.0, 2.0
us9 = [18.0, 22.0, 30.0, 45.0]
vs9 = [img_v(x, f9) for x in us9]
vrec9 = [sf(x, 3) for x in vs9]
hrec9 = ['4.0', '2.9', '1.3', '0.7']
vu9 = [sf(float(b_) / a_, 2) for a_, b_ in zip(us9, vrec9)]
hh9 = [sf(float(h_) / ho9, 2) for h_ in hrec9]
assert vrec9 == ['36.0', '26.4', '20.0', '16.4']
assert vu9 == ['2.0', '1.2', '0.67', '0.36'] and hh9 == ['2.0', '1.5', '0.65', '0.35']
u9n = 13.0
v9n = img_v(u9n, f9)
assert u9n + v9n > 100
T9 = {L: tab([['$u$ / cm'] + [sf(x, 3) for x in us9],
              ['$v$ / cm'] + vrec9,
              [T(L, '像高 $h_i$ / cm', 'image height $h_i$ / cm')] + hrec9], '|l|c|c|c|c|') for L in ('zh', 'en')}
Q.append(sq(3, t,
    r'一名學生在長 1.0 m 的光具座上，用一塊凸透鏡把高 2.0 cm 的發光物體成像在屏幕上。他記錄了物距 $u$、像距 $v$ 及屏幕上的像高 $h_i$，結果如下表所示。',
    r'On an optical bench 1.0 m long, a student uses a convex lens to form images of a luminous object 2.0 cm tall on a screen. He records the object distance $u$, the image distance $v$ and the image height $h_i$ on the screen. The results are shown in the table below.',
    [P(2, 3, r'用 $u=18.0$ cm 一組數據求透鏡的焦距。', r'Using the data for $u=18.0$ cm, find the focal length of the lens.',
       r'$\dfrac{1}{f}=\dfrac{1}{18.0}+\dfrac{1}{36.0}$ 1M；$f=%s$ cm 1A' % sf(f9, 3),
       r'$\dfrac{1}{f}=\dfrac{1}{18.0}+\dfrac{1}{36.0}$ 1M; $f=%s$ cm 1A' % sf(f9, 3), '1M+1A'),
     P(2, 3, r'對每組數據計算 $\dfrac{v}{u}$ 及 $\dfrac{h_i}{2.0}$。哪一組的像高讀數很可能記錄錯誤？試加以說明。', r'For each set of data, calculate $\dfrac{v}{u}$ and $\dfrac{h_i}{2.0}$. Which reading of image height is most likely recorded wrongly? Explain.',
       r'$\dfrac{v}{u}$：%s；$\dfrac{h_i}{2.0}$：%s 1；$u=22.0$ cm 一組：$\dfrac{h_i}{h_o}=1.5$ 與 $m=\dfrac{v}{u}=1.2$ 相差很大（其他組大致相等），像高應約為 %s cm 1' % ('、'.join(vu9), '、'.join(hh9), sf(ho9 * float(vrec9[1]) / 22.0, 2)),
       r'$\dfrac{v}{u}$: %s; $\dfrac{h_i}{2.0}$: %s 1; the set $u=22.0$ cm: $\dfrac{h_i}{h_o}=1.5$ differs greatly from $m=\dfrac{v}{u}=1.2$ (the other sets roughly agree); the image height should be about %s cm 1' % (', '.join(vu9), ', '.join(hh9), sf(ho9 * float(vrec9[1]) / 22.0, 2)), '1+1'),
     P(2, 3, r'學生想再量度 $u=13.0$ cm 一組數據，卻在光具座上找不到清晰的像。用計算加以解釋。', r'The student wants to take another set of data at $u=13.0$ cm, but cannot find a sharp image on the optical bench. Explain with a calculation.',
       r'$\dfrac{1}{v}=\dfrac{1}{12.0}-\dfrac{1}{13.0}$，$v=%s$ cm 1M；物體與像相距 $13.0+%s=%s$ cm，超過光具座的長度 1.0 m，屏幕無法放在像的位置 1' % (sf(v9n, 3), sf(v9n, 3), sf(u9n + v9n, 3)),
       r'$\dfrac{1}{v}=\dfrac{1}{12.0}-\dfrac{1}{13.0}$, $v=%s$ cm 1M; the object–image distance is $13.0+%s=%s$ cm, longer than the 1.0 m bench, so the screen cannot be placed at the image 1' % (sf(v9n, 3), sf(v9n, 3), sf(u9n + v9n, 3)), '1M+1'),
     P(1, 2, r'解釋為何 $u=45.0$ cm 時量得的像高的百分誤差較大。', r'Explain why the measured image height at $u=45.0$ cm has a larger percentage error.',
       r'像很小（約 0.7 cm），量度像高的誤差（約 0.1 cm）相對於像高的比例較大 1',
       r'The image is very small (about 0.7 cm), so the reading error (about 0.1 cm) is a large fraction of the image height 1', '1')],
    fig_zh=T9['zh'], fig_en=T9['en']))

# ES10 中：兩塊透鏡的 1/v–1/u 線
fP, fQ = 10, 20
g10 = graph(IU, IV, 30, 30, 0.004, 0.004, 5, 5, f2, f2, lines=[((0, 1 / fP), (1 / fP, 0)), ((0, 1 / fQ), (1 / fQ, 0))], sq=0.2,
            extra=r'\node[font=\footnotesize] at (3.6,1.85) {P}; \node[font=\footnotesize] at (1.9,1.05) {Q};')
vP, vQ = img_v(30, fP), img_v(30, fQ)
Q.append(sq(2, t,
    r'兩名學生分別用凸透鏡 P 和 Q 做實驗，把結果繪成 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖，如下圖所示。',
    r'Two students carry out experiments with convex lenses P and Q respectively, and plot $\dfrac{1}{v}$ against $\dfrac{1}{u}$ as shown below.',
    [P(2, 3, r'由線圖求 P 和 Q 的焦距。', r'Find the focal lengths of P and Q from the graph.',
       r'P：截距 0.10 cm$^{-1}$，$f=10$ cm 1A；Q：截距 0.050 cm$^{-1}$，$f=20$ cm 1A', r'P: intercept 0.10 cm$^{-1}$, $f=10$ cm 1A; Q: intercept 0.050 cm$^{-1}$, $f=20$ cm 1A', '1A+1A'),
     P(2, 3, r'把物體放在每塊透鏡前 30 cm 處，求兩者所成像的像距。', r'An object is placed 30 cm in front of each lens. Find the image distance for each lens.',
       r'P：$v=%s$ cm 1A；Q：$v=%s$ cm 1A' % (sf(vP, 2), sf(vQ, 2)), r'P: $v=%s$ cm 1A; Q: $v=%s$ cm 1A' % (sf(vP, 2), sf(vQ, 2)), '1A+1A'),
     P(1, 2, r'在 (b) 的情況下，哪一塊透鏡形成放大的像？試加以說明。', r'In the situation of (b), which lens forms a magnified image? Explain.',
       r'Q：$m=\dfrac{60}{30}=2>1$（P 的 $m=0.5$）1', r'Q: $m=\dfrac{60}{30}=2>1$ (for P, $m=0.5$) 1', '1')],
    fig=g10))

# =====================================================================
# 量度焦距及應用 S（7）
# =====================================================================
Q.append(s(1, t, 2, 3,
    r'一名學生用凸透鏡把遠處一棵樹的像清晰地投射在屏幕上，透鏡與屏幕相距 22.5 cm。若把一支蠟燭放在透鏡前 45 cm 處，估計其像距。',
    r'A student uses a convex lens to form a sharp image of a distant tree on a screen 22.5 cm from the lens. If a candle is placed 45 cm in front of the lens, estimate the image distance.',
    r'$f\approx22.5$ cm 1A\\蠟燭在 $2f$，像距 $\approx45$ cm 1A', r'$f\approx22.5$ cm 1A\\The candle is at $2f$, so the image distance $\approx45$ cm 1A'))

Q.append(s(1, t, 2, 3,
    r'一名學生繪畫凸透鏡的 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 線圖，得出一條直線，與 $\dfrac{1}{v}$ 軸相交於 0.0625 cm$^{-1}$。求透鏡的焦距。',
    r'A student plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ for a convex lens and obtains a straight line that cuts the $\dfrac{1}{v}$-axis at 0.0625 cm$^{-1}$. Find the focal length of the lens.',
    r'$\dfrac{1}{u}=0$ 時 $\dfrac{1}{v}=\dfrac{1}{f}=0.0625$ cm$^{-1}$ 1M\\$f=%s$ cm 1A' % sf(1 / 0.0625, 3),
    r'When $\dfrac{1}{u}=0$, $\dfrac{1}{v}=\dfrac{1}{f}=0.0625$ cm$^{-1}$ 1M\\$f=%s$ cm 1A' % sf(1 / 0.0625, 3)))

f, u = 28.0, 1400.0
v = img_v(u, f)
Q.append(s(2, t, 2, 3,
    r'一部照相機的鏡頭可視為一塊焦距為 28 mm 的凸透鏡。拍攝鏡頭前 1.4 m 的人時，鏡頭與感光元件的距離應為多少？',
    r'The lens of a camera can be regarded as a convex lens of focal length 28 mm. When a person 1.4 m in front of the lens is photographed, what should the lens-to-sensor distance be?',
    r'$\dfrac{1}{1400}+\dfrac{1}{v}=\dfrac{1}{28}$ 1M\\$v=%s$ mm 1A' % sf(v, 3), r'$\dfrac{1}{1400}+\dfrac{1}{v}=\dfrac{1}{28}$ 1M\\$v=%s$ mm 1A' % sf(v, 3)))

f, v = 6.0, -30.0
u = obj_u(v, f); m = -v / u
Q.append(s(2, t, 3, 4,
    r'一名學生用焦距為 6.0 cm 的放大鏡觀察樹葉的葉脈，看到的像在透鏡前 30 cm 處。求樹葉與透鏡的距離及像的放大率。',
    r'A student observes the veins of a leaf with a magnifying glass of focal length 6.0 cm. The image seen is 30 cm in front of the lens. Find the distance between the leaf and the lens, and the magnification of the image.',
    r'$\dfrac{1}{u}+\dfrac{1}{-30}=\dfrac{1}{6.0}$ 1M\\$u=%s$ cm 1A\\$m=\dfrac{30}{5.0}=%s$ 1A' % (sf(u, 2), sf(m, 2)),
    r'$\dfrac{1}{u}+\dfrac{1}{-30}=\dfrac{1}{6.0}$ 1M\\$u=%s$ cm 1A\\$m=\dfrac{30}{5.0}=%s$ 1A' % (sf(u, 2), sf(m, 2))))
assert abs(u - 5) < 1e-9

f, v = 10.0, 410.0
u = obj_u(v, f); m = v / u
Q.append(s(2, t, 3, 4,
    r'一部投影機的鏡頭可視為一塊焦距為 10.0 cm 的凸透鏡，屏幕與鏡頭相距 4.1 m。求幻燈片與鏡頭的距離及像的放大率。',
    r'The lens of a projector can be regarded as a convex lens of focal length 10.0 cm. The screen is 4.1 m from the lens. Find the distance between the slide and the lens, and the magnification of the image.',
    r'$\dfrac{1}{u}=\dfrac{1}{10.0}-\dfrac{1}{410}$ 1M\\$u=%s$ cm 1A\\$m=\dfrac{410}{10.25}=%s$ 1A' % (sf(u, 3), sf(m, 2)),
    r'$\dfrac{1}{u}=\dfrac{1}{10.0}-\dfrac{1}{410}$ 1M\\$u=%s$ cm 1A\\$m=\dfrac{410}{10.25}=%s$ 1A' % (sf(u, 3), sf(m, 2))))
assert abs(u - 10.25) < 1e-9 and abs(m - 40) < 1e-9

u1, v1, u2 = 25.0, 37.5, 20.0
f = foc(u1, v1); v2 = img_v(u2, f)
Q.append(s(2, t, 3, 4,
    r'在光具座實驗中，物體放在凸透鏡前 25.0 cm 處時，屏幕在透鏡後 37.5 cm 處得到清晰的像。若把物體移至透鏡前 20.0 cm 處，屏幕應放在透鏡後多遠？',
    r'In an optical bench experiment, a sharp image is obtained on a screen 37.5 cm behind a convex lens when the object is 25.0 cm in front of the lens. If the object is moved to 20.0 cm in front of the lens, how far behind the lens should the screen be placed?',
    r'$\dfrac{1}{f}=\dfrac{1}{25.0}+\dfrac{1}{37.5}$，$f=%s$ cm 1M+1A\\$\dfrac{1}{v}=\dfrac{1}{15.0}-\dfrac{1}{20.0}$，$v=%s$ cm 1A' % (sf(f, 3), sf(v2, 3)),
    r'$\dfrac{1}{f}=\dfrac{1}{25.0}+\dfrac{1}{37.5}$, $f=%s$ cm 1M+1A\\$\dfrac{1}{v}=\dfrac{1}{15.0}-\dfrac{1}{20.0}$, $v=%s$ cm 1A' % (sf(f, 3), sf(v2, 3))))
assert abs(f - 15) < 1e-9 and abs(v2 - 60) < 1e-9

u, v = 1200.0, 15.2
f = foc(u, v); pe = (v - f) / f * 100
Q.append(s(3, t, 3, 4,
    r'一名學生用 12 m 外的一座大廈作為物體，以遠物法量度凸透鏡的焦距，量得像距為 15.2 cm，並以此作為焦距。用透鏡公式求透鏡的真正焦距，並求學生的結果的百分誤差。',
    r'A student uses a building 12 m away as the object to measure the focal length of a convex lens by the distant-object method. The image distance measured is 15.2 cm, which he takes as the focal length. Use the lens formula to find the actual focal length, and find the percentage error of the student’s result.',
    r'$\dfrac{1}{f}=\dfrac{1}{1200}+\dfrac{1}{15.2}$ 1M\\$f=%s$ cm 1A\\百分誤差 $=\dfrac{15.2-%s}{%s}\times100\%%=%s\%%$ 1A' % (sf(f, 4), sf(f, 4), sf(f, 4), sf(pe, 2)),
    r'$\dfrac{1}{f}=\dfrac{1}{1200}+\dfrac{1}{15.2}$ 1M\\$f=%s$ cm 1A\\Percentage error $=\dfrac{15.2-%s}{%s}\times100\%%=%s\%%$ 1A' % (sf(f, 4), sf(f, 4), sf(f, 4), sf(pe, 2))))

# =====================================================================
# 成像特點 MC（16）
# =====================================================================
t = 'image'
# I1 易
Q.append(mc(1, t,
    r'一個物體放在凸透鏡前，物距大於兩倍焦距（$u>2f$）。以下哪一項正確描述所成的像？',
    r'An object is placed in front of a convex lens at a distance greater than twice the focal length ($u>2f$). Which of the following correctly describes the image formed?',
    ('實像、倒立、縮小，位於透鏡另一邊 $f$ 與 $2f$ 之間', 'real, inverted, diminished, between $f$ and $2f$ on the other side of the lens'),
    [('實像、倒立、放大，位於透鏡另一邊 $2f$ 以外', 'real, inverted, magnified, beyond $2f$ on the other side of the lens'),
     ('虛像、正立、縮小，與物體在透鏡同一邊', 'virtual, erect, diminished, on the same side as the object'),
     ('實像、倒立、縮小，位於透鏡另一邊 $2f$ 以外', 'real, inverted, diminished, beyond $2f$ on the other side of the lens')], 'D',
    r'$u>2f$ 時，像在另一邊 $f$ 與 $2f$ 之間，$v<u$，所以是倒立、縮小的實像（例如照相機）。A 是 $f<u<2f$ 的情況；B 是凹透鏡的像；C 的位置錯。',
    r'For $u>2f$, the image is between $f$ and $2f$ on the other side, with $v<u$: real, inverted and diminished (e.g. a camera). A describes $f<u<2f$; B describes a concave lens; C has the wrong position.'))

# I2 易
Q.append(mc(1, t,
    r'一個物體放在凸透鏡前 $f$ 與 $2f$ 之間。像在哪裏？',
    r'An object is placed between $f$ and $2f$ in front of a convex lens. Where is the image?',
    ('在透鏡另一邊 $2f$ 以外', 'beyond $2f$ on the other side of the lens'),
    [('在透鏡另一邊 $f$ 與 $2f$ 之間', 'between $f$ and $2f$ on the other side of the lens'),
     ('在透鏡另一邊剛好 $2f$ 處', 'exactly at $2f$ on the other side of the lens'),
     ('與物體在透鏡同一邊', 'on the same side of the lens as the object')], 'B',
    r'$f<u<2f$ 時 $v>2f$，形成倒立、放大的實像（例如投影機）。A 是 $u>2f$ 的情況；C 是 $u=2f$ 的情況；D 是 $u<f$ 的虛像。',
    r'For $f<u<2f$, $v>2f$ and the image is real, inverted and magnified (e.g. a projector). A is the case $u>2f$; C is the case $u=2f$; D is the virtual image for $u<f$.'))

# I3 易
Q.append(mc(1, t,
    r'不論物體放在凹透鏡前甚麼位置，所成的像都有甚麼性質？',
    r'Wherever an object is placed in front of a concave lens, what are the properties of the image formed?',
    ('虛像、正立、縮小', 'virtual, erect, diminished'),
    [('虛像、正立、放大', 'virtual, erect, magnified'), ('實像、倒立、縮小', 'real, inverted, diminished'), ('實像、正立、縮小', 'real, erect, diminished')], 'A',
    r'凹透鏡令光線發散，折射光線的反向延長線在物體同一邊、焦點以內相交，形成正立、縮小的虛像。B 是凸透鏡在 $u<f$ 時的像；C 是凸透鏡在 $u>2f$ 時的像；D 不存在。',
    r'A concave lens makes light diverge; the backward extensions of the refracted rays meet on the object’s side within the focal point, giving a virtual, erect, diminished image. B is a convex lens with $u<f$; C is a convex lens with $u>2f$; D does not exist.'))

# I4 易
Q.append(mc(1, t,
    r'一個物體放在凸透鏡前 $2f$ 處。以下哪些陳述是正確的？\\(1) 像在透鏡另一邊 $2f$ 處。\\(2) 像與物體大小相同。\\(3) 像是正立的。',
    r'An object is placed at $2f$ in front of a convex lens. Which of the following statements are correct?\\(1) The image is at $2f$ on the other side of the lens.\\(2) The image is the same size as the object.\\(3) The image is erect.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'$u=2f$ 時 $\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{2f}=\dfrac{1}{2f}$，$v=2f$，$m=1$。像是實像，所以是倒立的，(3) 錯。',
    r'For $u=2f$, $\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{2f}=\dfrac{1}{2f}$, so $v=2f$ and $m=1$. The image is real and hence inverted, so (3) is wrong.'))

# I5 中：放大鏡移近
Q.append(mc(2, t,
    r'一個物體放在凸透鏡的焦點以內，形成虛像。把物體由焦點附近慢慢移近透鏡，像有何改變？',
    r'An object placed within the focal point of a convex lens forms a virtual image. The object is moved slowly from near the focal point towards the lens. How does the image change?',
    ('像變小，並移近透鏡', 'The image becomes smaller and moves towards the lens'),
    [('像變大，並移近透鏡', 'The image becomes larger and moves towards the lens'),
     ('像變大，並移離透鏡', 'The image becomes larger and moves away from the lens'),
     ('像變成倒立的實像', 'The image becomes a real, inverted image')], 'D',
    r'虛像 $m=\dfrac{f}{f-u}$：$u$ 減小時 $m$ 減小（但仍大於 1），$|v|=\dfrac{uf}{f-u}$ 也減小，像移近透鏡。物體仍在焦點以內，像仍是正立虛像，C 錯。',
    r'For the virtual image $m=\dfrac{f}{f-u}$: as $u$ decreases, $m$ decreases (but stays above 1) and $|v|=\dfrac{uf}{f-u}$ decreases, so the image moves towards the lens. The object is still within the focal point, so the image remains erect and virtual; C is wrong.'))

# I6 中：凹透鏡物體移近
Q.append(mc(2, t,
    r'一個物體由很遠處沿主軸移向一塊凹透鏡。在這過程中，像有何改變？',
    r'An object moves along the principal axis from very far away towards a concave lens. How does the image change during the process?',
    ('像由焦點附近移向透鏡，並逐漸變大，但始終比物體小', 'The image moves from near the focal point towards the lens and grows larger, but is always smaller than the object'),
    [('像由透鏡移向焦點，並逐漸變小', 'The image moves from the lens towards the focal point and becomes smaller'),
     ('像由焦點附近移向透鏡，並逐漸變大，最後比物體大', 'The image moves from near the focal point towards the lens and grows larger, finally becoming larger than the object'),
     ('像的位置不變，只是逐漸變大', 'The position of the image does not change; it only becomes larger')], 'A',
    r'凹透鏡：物體很遠時像在焦點附近、很細小；物體移近，$|v|=\dfrac{u|f|}{u+|f|}$ 減小，像移向透鏡，$m=\dfrac{|f|}{u+|f|}$ 增大但始終小於 1。',
    r'Concave lens: for a distant object the image is tiny and near the focal point. As the object approaches, $|v|=\dfrac{u|f|}{u+|f|}$ decreases (image moves towards the lens) and $m=\dfrac{|f|}{u+|f|}$ increases but is always less than 1.'))


def ptsfig(L):
    F = 1.5
    b = PIC + r'\draw (-4.9,0) -- (4.2,0);' + lens(0, 1.2, True, 'L')
    b += mark(-F, 'F') + mark(F, 'F') + mark(-2 * F, '2F') + mark(2 * F, '2F')
    for x, lab in ((-4.2, 'P'), (-3.0, 'Q'), (-2.25, 'R'), (-0.75, 'S')):
        b += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,0.05) {%s};' % (x, x, lab)
    return b + END


# I7 中：哪一位置得倒立放大的像
Q.append(mc(2, t,
    r'下圖中 F 為凸透鏡 L 的焦點，2F 與透鏡的距離是焦距的兩倍。把物體放在主軸上 P、Q、R、S 中哪一點，會形成倒立、放大的像？',
    r'In the figure below, F is a focal point of the convex lens L, and 2F is at twice the focal length from the lens. At which of the points P, Q, R and S on the principal axis should an object be placed to form an inverted, magnified image?',
    'R', ['P', 'Q', 'S'], 'C',
    r'倒立、放大的實像需要 $f<u<2f$，即 R。P（$u>2f$）得縮小實像；Q（$u=2f$）得等大實像；S（$u<f$）得正立放大虛像。',
    r'An inverted, magnified real image requires $f<u<2f$, i.e. R. P ($u>2f$) gives a diminished real image; Q ($u=2f$) a same-size real image; S ($u<f$) an erect, magnified virtual image.',
    fig_zh=ptsfig('zh'), fig_en=ptsfig('en')))

# I8 中：移走屏幕
Q.append(mc(2, t,
    r'凸透鏡在屏幕上形成一個物體的清晰實像。若把屏幕移走，以下哪些陳述是正確的？\\(1) 實像仍然在原來的位置形成。\\(2) 眼睛在像的後方（遠離透鏡一方）適當位置向透鏡觀看，仍可看到像。\\(3) 沒有屏幕，像便會消失。',
    r'A convex lens forms a sharp real image of an object on a screen. If the screen is removed, which of the following statements are correct?\\(1) The real image is still formed at the same position.\\(2) An eye at a suitable position behind the image (on the side away from the lens) looking towards the lens can still see the image.\\(3) Without the screen, the image disappears.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'實像是折射光線真正相交的地方，與有沒有屏幕無關，(1) 正確、(3) 錯。光線相交後繼續前進並散開，眼睛在像後方接收這些光線便看到像，(2) 正確。',
    r'A real image is where refracted rays actually meet, whether or not a screen is there, so (1) is correct and (3) is wrong. The rays continue and spread out after meeting, so an eye behind the image receiving them sees the image; (2) is correct.'))

# I9 中：等大實像
Dd = 40
u = v = Dd / 2; f = foc(u, v)
Q.append(mc(2, t,
    r'一塊凸透鏡形成一個與物體大小相同的倒立實像，物體與像相距 40 cm。透鏡的焦距是多少？',
    r'A convex lens forms an inverted real image of the same size as the object. The object and the image are 40 cm apart. What is the focal length of the lens?',
    sf(f, 2) + ' cm', ['20 cm', '40 cm', '5.0 cm'], 'D',
    r'等大實像時 $u=v=2f$，$u+v=4f=40$ cm，$f=10$ cm。A：誤以為 $u=f$；B：把物像距離當作焦距；C：多除了 2。',
    r'For a same-size real image, $u=v=2f$, so $u+v=4f=40$ cm and $f=10$ cm. A: assumes $u=f$; B: takes the object–image distance as $f$; C: divides by 2 once too often.'))

# I10 中：u = 1.5f
u = 1.5
v = img_v(u, 1.0)
Q.append(mc(2, t,
    r'一個物體放在焦距為 $f$ 的凸透鏡前 $1.5f$ 處。像距和放大率分別是多少？',
    r'An object is placed at $1.5f$ in front of a convex lens of focal length $f$. What are the image distance and the magnification respectively?',
    ('像距 $3f$；放大率 2', 'image distance $3f$; magnification 2'),
    [('像距 $1.5f$；放大率 1', 'image distance $1.5f$; magnification 1'),
     ('像距 $3f$；放大率 0.5', 'image distance $3f$; magnification 0.5'),
     ('像距 $0.6f$；放大率 0.4', 'image distance $0.6f$; magnification 0.4')], 'A',
    r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{1.5f}=\dfrac{1}{3f}$，$v=3f$；$m=\dfrac{3f}{1.5f}=2$。B：誤以為 $v=u$；C：放大率用了 $\dfrac{u}{v}$；D：誤用 $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$。',
    r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{1.5f}=\dfrac{1}{3f}$, $v=3f$; $m=\dfrac{3f}{1.5f}=2$. B: assumes $v=u$; C: uses $\dfrac{u}{v}$ for magnification; D: uses $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$.'))
assert abs(v - 3) < 1e-9 and abs(1 / (1 + 1 / 1.5) - 0.6) < 1e-9

# I11 中：兩個物體的像高之比
mA = img_v(3, 1) / 3; mB = img_v(1.5, 1) / 1.5
Q.append(mc(2, t,
    r'兩個高度相同的物體 A 和 B 放在同一塊凸透鏡前，A 的物距是 $3f$，B 的物距是 $1.5f$（$f$ 為焦距）。A 的像高與 B 的像高之比是多少？',
    r'Two objects A and B of the same height are placed in front of the same convex lens. The object distance of A is $3f$ and that of B is $1.5f$, where $f$ is the focal length. What is the ratio of the image height of A to that of B?',
    '1 : 4', ['1 : 2', '2 : 1', '4 : 1'], 'B',
    r'$m=\dfrac{f}{u-f}$：$m_A=\dfrac{f}{2f}=0.5$，$m_B=\dfrac{f}{0.5f}=2$，比 $=0.5:2=1:4$。A：誤以為像高與物距成反比；C：比例倒轉並用了物距之比；D：比例倒轉。',
    r'$m=\dfrac{f}{u-f}$: $m_A=\dfrac{f}{2f}=0.5$, $m_B=\dfrac{f}{0.5f}=2$, ratio $=0.5:2=1:4$. A: assumes image height is inversely proportional to object distance; C: inverted ratio using object distances; D: inverted ratio.'))
assert abs(mA / mB - 0.25) < 1e-9

# I12 難：物體由 3f 移至 2f
Q.append(mc(3, t,
    r'一個物體沿主軸由凸透鏡前 $3f$ 處移至 $2f$ 處（$f$ 為焦距）。以下哪些陳述是正確的？\\(1) 像移離透鏡。\\(2) 像移動的距離比物體移動的距離短。\\(3) 像逐漸變大。',
    r'An object moves along the principal axis from $3f$ to $2f$ in front of a convex lens of focal length $f$. Which of the following statements are correct?\\(1) The image moves away from the lens.\\(2) The image moves through a shorter distance than the object.\\(3) The image becomes larger.',
    st('123'), [st('1'), st('13'), st('23')], 'D',
    r'$u=3f$ 時 $v=1.5f$；$u=2f$ 時 $v=2f$。像移離透鏡 $0.5f$，比物體移動的 $f$ 短；$m$ 由 0.5 增至 1，像變大。三項都正確。',
    r'At $u=3f$, $v=1.5f$; at $u=2f$, $v=2f$. The image moves $0.5f$ away from the lens, shorter than the object’s $f$; $m$ increases from 0.5 to 1, so the image becomes larger. All three are correct.'))

# I13 易：凸透鏡能形成的像
Q.append(mc(1, t,
    r'以下哪些像可以由一塊凸透鏡形成？\\(1) 正立的實像\\(2) 放大的虛像\\(3) 縮小的實像',
    r'Which of the following images can be formed by a convex lens?\\(1) an erect real image\\(2) a magnified virtual image\\(3) a diminished real image',
    st('23'), [st('2'), st('12'), st('123')], 'C',
    r'單一塊透鏡所成的實像必定倒立，(1) 錯。$u<f$ 時得放大虛像，(2) 對；$u>2f$ 時得縮小實像，(3) 對。',
    r'A real image formed by a single lens is always inverted, so (1) is wrong. $u<f$ gives a magnified virtual image, so (2) is correct; $u>2f$ gives a diminished real image, so (3) is correct.'))

# I14 難：屏幕與透鏡固定，物體移近，換透鏡
Q.append(mc(3, t,
    r'一塊凸透鏡在屏幕上形成一個物體的清晰的像。把物體移近透鏡（仍在焦點以外），但透鏡和屏幕都不移動。要在屏幕上再次得到清晰的像，應把原來的透鏡換成以下哪一塊透鏡（放在同一位置）？',
    r'A convex lens forms a sharp image of an object on a screen. The object is moved closer to the lens (still outside the focal point), while the lens and the screen are not moved. To obtain a sharp image on the screen again, the original lens should be replaced by which of the following lenses (at the same position)?',
    ('焦距較短的凸透鏡', 'a convex lens of shorter focal length'),
    [('焦距較長的凸透鏡', 'a convex lens of longer focal length'),
     ('焦距相同但直徑較大的凸透鏡', 'a convex lens of the same focal length but larger diameter'),
     ('焦距相同的凹透鏡', 'a concave lens of the same focal length')], 'A',
    r'$v$ 不變而 $u$ 減小，$\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$ 增大，所以 $f$ 要減小。B 方向相反；C 只令像更亮，不改變像的位置；D 凹透鏡不能形成實像。',
    r'With $v$ unchanged and $u$ decreased, $\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$ increases, so $f$ must be smaller. B is the opposite; C only makes the image brighter without changing its position; D: a concave lens cannot form a real image.'))

# I15 中：看到正立的像
Q.append(mc(2, t,
    r'一名學生透過一塊透鏡觀看遠近不同的物件，每次都只記下「看到的像是正立的」，沒有記錄像的大小。根據這個資料，以下哪些陳述可能正確？\\(1) 透鏡是凸透鏡。\\(2) 透鏡是凹透鏡。\\(3) 看到的像是虛像。',
    r'A student looks at objects through a lens and records only that ‘the image seen is erect’, without recording the size of the image. Based on this information, which of the following statements may be correct?\\(1) The lens is a convex lens.\\(2) The lens is a concave lens.\\(3) The image seen is a virtual image.',
    st('123'), [st('1'), st('2'), st('13')], 'D',
    r'凸透鏡（物在焦點以內）和凹透鏡都可以形成正立的虛像，所以 (1)、(2) 都可能；單一塊透鏡所成的正立像必定是虛像，(3) 正確。只知道「正立」不能判斷透鏡種類，必須再看像的大小。',
    r'Both a convex lens (object within the focal point) and a concave lens can form erect virtual images, so (1) and (2) are both possible; an erect image from a single lens must be virtual, so (3) is correct. ‘Erect’ alone cannot identify the lens; the image size is also needed.'))

# I16 難：u 由 2.5f 移至 1.25f
m1 = 1 / (2.5 - 1); m2 = 1 / (1.25 - 1)
Q.append(mc(3, t,
    r'一個物體沿主軸由凸透鏡前 $2.5f$ 處移至 $1.25f$ 處（$f$ 為焦距）。物體在 $1.25f$ 時的像高是物體在 $2.5f$ 時的像高的多少倍？',
    r'An object moves along the principal axis from $2.5f$ to $1.25f$ in front of a convex lens of focal length $f$. How many times is the image height when the object is at $1.25f$ compared with that when it is at $2.5f$?',
    sf(m2 / m1, 1), ['2', '4', '1.6'], 'B',
    r'$m=\dfrac{v}{u}=\dfrac{f}{u-f}$：$u=2.5f$ 時 $m=\dfrac{1}{1.5}$；$u=1.25f$ 時 $m=\dfrac{1}{0.25}=4$。比 $=4\times1.5=%s$。A：誤以為像高與物距成反比；C：只算出後者的放大率；D：誤用 $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$，得 $m=\dfrac{f}{u+f}$，比 $=\dfrac{3.5}{2.25}\approx1.6$。' % sf(m2 / m1, 1),
    r'$m=\dfrac{v}{u}=\dfrac{f}{u-f}$: at $u=2.5f$, $m=\dfrac{1}{1.5}$; at $u=1.25f$, $m=\dfrac{1}{0.25}=4$. Ratio $=4\times1.5=%s$. A: assumes image height inversely proportional to object distance; C: only the second magnification; D: uses $\dfrac{1}{v}=\dfrac{1}{f}+\dfrac{1}{u}$, giving $m=\dfrac{f}{u+f}$ and ratio $=\dfrac{3.5}{2.25}\approx1.6$.' % sf(m2 / m1, 1)))
assert abs(m2 / m1 - 6) < 1e-9

# =====================================================================
# 成像特點 SQ（10）
# =====================================================================
# IS1 易：成像表
IS1tab = {}
for L in ('zh', 'en'):
    IS1tab[L] = tab([[T(L, '物距', 'object distance'), T(L, '像的位置', 'image position'), T(L, '像的性質', 'nature of image'), T(L, '應用', 'application')],
                     ['$u>2f$', T(L, '另一邊 $f$ 與 $2f$ 之間', 'other side, between $f$ and $2f$'), '(a)', '(a)'],
                     ['$u=2f$', T(L, '另一邊 $2f$ 處', 'other side, at $2f$'), T(L, '實像、倒立、等大', 'real, inverted, same size'), T(L, '等大影印', 'same-size copying')],
                     ['$f<u<2f$', '(b)', T(L, '實像、倒立、放大', 'real, inverted, magnified'), '(b)'],
                     ['$u<f$', T(L, '與物體同一邊', 'same side as object'), '(c)', '(c)']], '|c|c|c|c|')
Q.append(sq(1, t,
    r'下表總結凸透鏡（焦距 $f$）在不同物距 $u$ 時所成的像，部分空格以 (a)、(b)、(c) 表示。',
    r'The table summarizes the images formed by a convex lens (focal length $f$) for different object distances $u$. Some blanks are marked (a), (b) and (c).',
    [P(2, 2, r'填寫 (a)：$u>2f$ 時像的性質及一項應用。', r'Fill in (a): the nature of the image and one application for $u>2f$.',
       r'實像、倒立、縮小 1；照相機（或眼睛）1', r'real, inverted, diminished 1; camera (or the eye) 1', '1+1'),
     P(2, 2, r'填寫 (b)：$f<u<2f$ 時像的位置及一項應用。', r'Fill in (b): the image position and one application for $f<u<2f$.',
       r'透鏡另一邊 $2f$ 以外 1；投影機 1', r'beyond $2f$ on the other side 1; projector 1', '1+1'),
     P(2, 2, r'填寫 (c)：$u<f$ 時像的性質及一項應用。', r'Fill in (c): the nature of the image and one application for $u<f$.',
       r'虛像、正立、放大 1；放大鏡 1', r'virtual, erect, magnified 1; magnifying glass 1', '1+1')],
    fig_zh=IS1tab['zh'], fig_en=IS1tab['en']))


# IS2 中：物體移近透鏡
def axisfig(L):
    k = 0.1
    b = PIC + r'\draw (-4.6,0) -- (3.2,0);' + lens(0, 1.2, True, 'L')
    b += mark(-10 * k, 'F') + mark(10 * k, 'F') + mark(-20 * k, '2F') + mark(20 * k, '2F')
    for d, lab in ((40, 'A'), (20, 'B'), (15, 'C'), (5, 'D')):
        b += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,0.05) {%s};' % (-d * k, -d * k, lab)
    b += r'\node[font=\footnotesize,anchor=east] at (3.2,-1.2) {%s};' % T(L, '（按比例）', '(drawn to scale)')
    return b + END


Q.append(sq(2, t,
    r'一個物體沿主軸先後放在凸透鏡 L 前的 A、B、C、D 四點。透鏡的焦距為 10 cm，A、B、C、D 與透鏡的距離分別為 40 cm、20 cm、15 cm 及 5 cm，如下圖所示。',
    r'An object is placed in turn at points A, B, C and D on the principal axis in front of a convex lens L of focal length 10 cm. A, B, C and D are 40 cm, 20 cm, 15 cm and 5 cm from the lens respectively, as shown below.',
    [P(1, 2, r'物體在哪一點時，所成的像是縮小的實像？', r'At which point does the object form a diminished real image?', r'A（$u>2f$）1', r'A ($u>2f$) 1', '1'),
     P(2, 3, r'描述物體由 A 移至 C 時，像的位置和大小如何改變。', r'Describe how the position and the size of the image change as the object moves from A to C.',
       r'像移離透鏡（由 $f$ 與 $2f$ 之間移至 $2f$ 以外）1；像由縮小變為等大，再變為放大 1', r'The image moves away from the lens (from between $f$ and $2f$ to beyond $2f$) 1; it changes from diminished to same size to magnified 1', '1+1'),
     P(2, 3, r'物體在 D 時，寫出像的性質，並說明怎樣才可看到這個像。', r'With the object at D, state the nature of the image and explain how the image can be seen.',
       r'正立、放大的虛像 1；眼睛在透鏡另一邊透過透鏡觀看（不能用屏幕接收）1', r'Erect, magnified, virtual 1; look through the lens from the other side (it cannot be caught on a screen) 1', '1+1'),
     P(1, 2, r'若把物體放在焦點 F 上，解釋為何不能在屏幕上得到像。', r'If the object is placed at the focal point F, explain why no image can be obtained on a screen.',
       r'由 F 發出的光線經透鏡折射後平行於主軸，不會相交（像在無限遠處）1', r'Rays from F become parallel to the axis after refraction and never meet (image at infinity) 1', '1')],
    fig_zh=axisfig('zh'), fig_en=axisfig('en')))


# IS3 中：方格作圖
def gridfig(L):
    s_ = 0.25
    b = PIC + r'\draw[gray!45,line width=0.25pt,step=%.2f] (%.2f,%.2f) grid (%.2f,%.2f);' % (s_, -14 * s_, -6 * s_, 26 * s_, 4 * s_)
    b += r'\draw[line width=0.6pt] (%.2f,0) -- (%.2f,0);' % (-14 * s_, 26 * s_)
    b += lens(0, 3.8 * s_, True, 'L')
    b += r'\fill (%.2f,0) circle (1.6pt) node[below,inner sep=3pt] {F}; \fill (%.2f,0) circle (1.6pt) node[below,inner sep=3pt] {F};' % (-8 * s_, 8 * s_)
    b += r'\draw[line width=1.1pt,-%s] (%.2f,0) -- (%.2f,%.2f); \node[left,inner sep=2pt] at (%.2f,%.2f) {O};' % (AR, -12 * s_, -12 * s_, 2 * s_, -12 * s_, 1 * s_)
    b += r'\node[above right,font=\footnotesize,align=left] at (%.2f,%.2f) {%s};' % (4 * s_, 2 * s_, T(L, '每小格代表 0.5 cm', 'each small square represents 0.5 cm'))
    return b + END


f, u, ho = 4.0, 6.0, 1.0
v = img_v(u, f); hi = ho * v / u
Q.append(sq(2, t,
    r'下圖按比例在方格上顯示投影機的鏡頭 L（凸透鏡）、它的兩個焦點 F 及幻燈片上的圖案 O，每一小格代表 0.5 cm。',
    r'The figure shows, to scale on a grid, the lens L (a convex lens) of a projector, its two focal points F and a pattern O on the slide. Each small square represents 0.5 cm.',
    [P(2, 4, r'在圖上畫出由 O 的頂端發出的兩條光線，以找出像的位置，並畫出像。', r'On the figure, draw two rays from the top of O to locate the image, and draw the image.',
       r'平行主軸的光線折射後經過右邊的 F；經光心的光線直線前進 1；兩線相交於透鏡右方 24 格、主軸下方 4 格處，畫出倒立的像 1',
       r'A ray parallel to the axis passes through the right-hand F after refraction; a ray through the optical centre goes straight 1; they meet 24 squares to the right of the lens and 4 squares below the axis; draw the inverted image there 1', '1+1'),
     P(2, 2, r'由圖求像距及像高（以 cm 表示）。', r'From the figure, find the image distance and the image height (in cm).',
       r'像距 $=24\times0.5=%s$ cm 1A；像高 $=4\times0.5=%s$ cm 1A' % (sf(v, 2), sf(hi, 2)), r'Image distance $=24\times0.5=%s$ cm 1A; image height $=4\times0.5=%s$ cm 1A' % (sf(v, 2), sf(hi, 2)), '1A+1A'),
     P(1, 2, r'用透鏡公式驗證 (b) 的像距。', r'Verify the image distance in (b) using the lens formula.',
       r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{4.0}$，$v=%s$ cm，與作圖結果相符 1' % sf(v, 2), r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{4.0}$, $v=%s$ cm, agreeing with the drawing 1' % sf(v, 2), '1'),
     P(1, 2, r'幻燈片應怎樣放入投影機，屏幕上的圖案才是正立的？解釋原因。', r'How should the slide be put into the projector so that the pattern on the screen is upright? Explain.',
       r'倒轉放入，因為所成的實像是倒立的 1', r'Upside down, because the real image formed is inverted 1', '1')],
    fig_zh=gridfig('zh'), fig_en=gridfig('en')))
assert abs(v - 12) < 1e-9 and abs(hi - 2) < 1e-9

# IS4 易：照相機與投影機
Q.append(sq(1, t,
    r'照相機和投影機都利用凸透鏡形成實像。',
    r'Both a camera and a projector use a convex lens to form real images.',
    [P(1, 2, r'照相機拍攝遠處景物時，物距 $u$ 與像距 $v$ 哪一個較大？', r'When a camera photographs a distant scene, which is larger, the object distance $u$ or the image distance $v$?', r'$u$ 較大 1', r'$u$ is larger 1', '1'),
     P(1, 2, r'投影機在遠處屏幕上成像時，$u$ 與 $v$ 哪一個較大？', r'When a projector forms an image on a distant screen, which is larger, $u$ or $v$?', r'$v$ 較大 1', r'$v$ is larger 1', '1'),
     P(2, 3, r'利用 $m=\dfrac{v}{u}$，解釋為何照相機的像是縮小的，而投影機的像是放大的。', r'Using $m=\dfrac{v}{u}$, explain why the image in a camera is diminished while that of a projector is magnified.',
       r'照相機 $v<u$，$m<1$，像縮小 1；投影機 $v>u$，$m>1$，像放大 1', r'Camera: $v<u$, so $m<1$ and the image is diminished 1; projector: $v>u$, so $m>1$ and the image is magnified 1', '1+1')]))

# IS5 中：物體在焦點兩旁
f = 10
uA, uB = 10.5, 9.5
vA, vB = img_v(uA, f), img_v(uB, f)
Q.append(sq(2, t,
    r'一塊凸透鏡的焦距為 10 cm。一個物體先放在透鏡前 10.5 cm 處，然後移至 9.5 cm 處，如下圖所示（不按比例）。採用「實正虛負」的符號規定。',
    r'A convex lens has a focal length of 10 cm. An object is first placed 10.5 cm in front of the lens and then moved to 9.5 cm, as shown below (not to scale). Use the ‘real is positive’ sign convention.',
    [P(2, 3, r'求兩個位置的像距。', r'Find the image distances for the two positions.',
       r'$u=10.5$ cm：$v=%s$ cm 1A；$u=9.5$ cm：$v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), r'$u=10.5$ cm: $v=%s$ cm 1A; $u=9.5$ cm: $v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), '1A+1A'),
     P(2, 3, r'比較兩個像的性質（實／虛、正立／倒立、大小）。', r'Compare the natures of the two images (real/virtual, erect/inverted, size).',
       r'10.5 cm：倒立、放大的實像（$m=%s$）1；9.5 cm：正立、放大的虛像（$m=%s$）1' % (sf(vA / uA, 2), sf(-vB / uB, 2)),
       r'10.5 cm: real, inverted, magnified ($m=%s$) 1; 9.5 cm: virtual, erect, magnified ($m=%s$) 1' % (sf(vA / uA, 2), sf(-vB / uB, 2)), '1+1'),
     P(1, 2, r'物體只移動了 1.0 cm，像卻有很大的改變。解釋原因。', r'The object moves only 1.0 cm, but the image changes greatly. Explain why.',
       r'物體越過了焦點：焦點是實像與虛像的分界，物體接近焦點時像距趨向無限大 1', r'The object crosses the focal point, which separates real and virtual images; near the focal point the image distance tends to infinity 1', '1')],
    **figs(lensdiag, conv=True, xo=-2.6, ho=0.8, F=2.4, ulab=None, olab='-',
           extra=r'\draw[line width=1.1pt,gray,-' + AR + r'] (-2.2,0) -- (-2.2,0.8); \node[above left,inner sep=2pt,font=\footnotesize] at (-2.55,0.8) {10.5 cm}; \node[above right,inner sep=2pt,font=\footnotesize] at (-2.25,0.8) {9.5 cm};')))
assert abs(vA - 210) < 1e-9 and abs(vB + 190) < 1e-9


# IS6 難：兩支蠟燭
def candles(L):
    k = 0.06
    b = PIC + r'\draw (-4.0,0) -- (4.4,0);' + lens(0, 1.3, True, 'L') + mark(-15 * k, 'F') + mark(15 * k, 'F')
    b += arrow_obj(-45 * k, 0.8, 'B') + arrow_obj(-20 * k, 0.8, 'A')
    b += dimh(-20 * k, 0, -1.6, '20 cm') + dimh(-45 * k, 0, -2.35, '45 cm')
    b += screen(60 * k, 1.3, T(L, '屏幕', 'screen'))
    b += r'\node[font=\footnotesize,anchor=east] at (4.4,-2.35) {%s};' % T(L, '（按比例）', '(drawn to scale)')
    return b + END


f = 15
vA, vB = img_v(20, f), img_v(45, f)
mA, mB = vA / 20, vB / 45
Q.append(sq(3, t,
    r'兩支高度相同的蠟燭 A 和 B 放在焦距為 15 cm 的凸透鏡 L 前，分別與透鏡相距 20 cm 和 45 cm，如下圖所示。一塊屏幕放在透鏡另一邊 60 cm 處。',
    r'Two candles A and B of the same height are placed in front of a convex lens L of focal length 15 cm, at 20 cm and 45 cm from the lens respectively, as shown below. A screen is placed 60 cm on the other side of the lens.',
    [P(2, 3, r'求 A 和 B 的像距。', r'Find the image distances of A and B.',
       r'A：$v=%s$ cm 1A；B：$v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), r'A: $v=%s$ cm 1A; B: $v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), '1A+1A'),
     P(1, 2, r'描述在屏幕上看到的情況。', r'Describe what is seen on the screen.',
       r'A 的像清晰（倒立、放大）；B 的光在屏幕前已相交後再散開，只形成模糊的光斑 1', r'A sharp (inverted, magnified) image of A; light from B has already met before the screen and spread out again, giving only a blurred patch 1', '1'),
     P(2, 3, r'若兩支蠟燭的像都清晰地形成（在各自的位置），A 的像高是 B 的像高的多少倍？', r'If both candles form sharp images (at their own positions), how many times is the image height of A compared with that of B?',
       r'$m_A=\dfrac{60}{20}=3$，$m_B=\dfrac{22.5}{45}=0.5$ 1M；$\dfrac{3}{0.5}=%s$ 倍 1A' % sf(mA / mB, 1), r'$m_A=\dfrac{60}{20}=3$, $m_B=\dfrac{22.5}{45}=0.5$ 1M; $\dfrac{3}{0.5}=%s$ times 1A' % sf(mA / mB, 1), '1M+1A'),
     P(1, 2, r'據此解釋為何照相機拍攝遠近不同的物件時，未必能同時把所有物件拍得清晰。', r'Hence explain why a camera may not be able to photograph objects at different distances sharply at the same time.',
       r'不同物距的像距不同，而感光元件只在一個位置，只有一個物距的像剛好落在感光元件上 1', r'Objects at different distances have different image distances, but the sensor is at one position only, so only one object distance gives an image exactly on the sensor 1', '1')],
    fig_zh=candles('zh'), fig_en=candles('en')))
assert abs(vA - 60) < 1e-9 and abs(vB - 22.5) < 1e-9 and abs(mA / mB - 6) < 1e-9

# IS7 易：實像與虛像
Q.append(sq(1, t,
    r'透鏡所成的像可以是實像或虛像。',
    r'The image formed by a lens may be real or virtual.',
    [P(2, 3, r'寫出實像與虛像的兩項分別。', r'State two differences between a real image and a virtual image.',
       r'實像由光線真正相交而成，虛像只是光線的反向延長線相交 1；實像可投射在屏幕上，虛像不可以（或：單一透鏡的實像倒立，虛像正立）1',
       r'A real image is formed where rays actually meet; a virtual image is where the backward extensions of rays meet 1; a real image can be caught on a screen, a virtual image cannot (or: with a single lens, real images are inverted, virtual images are erect) 1', '1+1'),
     P(1, 1, r'凹透鏡形成哪一類像？', r'What kind of image does a concave lens form?', r'虛像（正立、縮小）1', r'virtual (erect, diminished) 1', '1'),
     P(1, 1, r'凸透鏡在甚麼情況下形成虛像？', r'Under what condition does a convex lens form a virtual image?', r'物體放在焦點以內（$u<f$）1', r'When the object is within the focal point ($u<f$) 1', '1')]))

# IS8 中：兩塊不同焦距的透鏡
fA, fB, u = 7.0, 14, 21
vA, vB = img_v(u, fA), img_v(u, fB)
Q.append(sq(2, t,
    r'凸透鏡 X 和 Y 的焦距分別為 7.0 cm 和 14 cm。同一個物體分別放在每塊透鏡前 21 cm 處。',
    r'Convex lenses X and Y have focal lengths 7.0 cm and 14 cm respectively. The same object is placed 21 cm in front of each lens.',
    [P(2, 3, r'不用計算，寫出每塊透鏡所成的像的性質，並說明理由。', r'Without calculation, state the nature of the image formed by each lens and give reasons.',
       r'X：$u>2f$（$21>14$），倒立、縮小的實像 1；Y：$f<u<2f$（$14<21<28$），倒立、放大的實像 1',
       r'X: $u>2f$ ($21>14$), real, inverted, diminished 1; Y: $f<u<2f$ ($14<21<28$), real, inverted, magnified 1', '1+1'),
     P(2, 3, r'求兩塊透鏡的像距。', r'Find the image distances for the two lenses.',
       r'X：$v=%s$ cm 1A；Y：$v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), r'X: $v=%s$ cm 1A; Y: $v=%s$ cm 1A' % (sf(vA, 3), sf(vB, 3)), '1A+1A'),
     P(1, 2, r'哪一塊透鏡較適合用作投影機的鏡頭，把物體的大像投射在遠處的屏幕上？', r'Which lens is more suitable as a projector lens to project a large image of the object onto a distant screen?',
       r'Y：像放大而且像距大（$m=%s$）1' % sf(vB / u, 2), r'Y: the image is magnified with a large image distance ($m=%s$) 1' % sf(vB / u, 2), '1')]))


# IS9 難：放在主軸上的鉛筆
def pencil(L):
    k = 0.1
    b = PIC + r'\draw (-3.3,0) -- (3.0,0);' + lens(0, 1.2, True, 'L') + mark(-10 * k, 'F') + mark(10 * k, 'F')
    b += r'\draw[line width=3pt,gray] (%.3f,0) -- (%.3f,0);' % (-25 * k, -15 * k)
    b += r'\node[above,inner sep=3pt] at (%.3f,0.05) {P}; \node[above,inner sep=3pt] at (%.3f,0.05) {Q};' % (-25 * k, -15 * k)
    b += dimh(-15 * k, 0, -1.6, '15 cm') + dimh(-25 * k, 0, -2.35, '25 cm')
    return b + END


f = 10
vP, vQ = img_v(25, f), img_v(15, f)
Q.append(sq(3, t,
    r'一支長 10.0 cm 的鉛筆 PQ 沿主軸放在焦距為 10 cm 的凸透鏡 L 前，P 端和 Q 端分別與透鏡相距 25 cm 和 15 cm，如下圖所示。',
    r'A pencil PQ of length 10.0 cm lies along the principal axis in front of a convex lens L of focal length 10 cm. Ends P and Q are 25 cm and 15 cm from the lens respectively, as shown below.',
    [P(2, 3, r'求 P 端和 Q 端的像與透鏡的距離。', r'Find the distances of the images of ends P and Q from the lens.',
       r'P：$v=%s$ cm 1A；Q：$v=%s$ cm 1A' % (sf(vP, 3), sf(vQ, 2)), r'P: $v=%s$ cm 1A; Q: $v=%s$ cm 1A' % (sf(vP, 3), sf(vQ, 2)), '1A+1A'),
     P(1, 2, r'鉛筆的像有多長？', r'How long is the image of the pencil?', r'$%s-%s=%s$ cm 1A' % (sf(vQ, 2), sf(vP, 3), sf(vQ - vP, 3)), r'$%s-%s=%s$ cm 1A' % (sf(vQ, 2), sf(vP, 3), sf(vQ - vP, 3)), '1A'),
     P(1, 2, r'像中哪一端較接近透鏡？', r'Which end of the image is nearer to the lens?', r'P 的像（%s cm 處）較接近透鏡 1' % sf(vP, 3), r'The image of P (at %s cm) is nearer to the lens 1' % sf(vP, 3), '1'),
     P(1, 2, r'鉛筆的像的長度與鉛筆長度之比，並不等於 P 端或 Q 端的放大率。解釋原因。', r'The ratio of the length of the image to the length of the pencil is not equal to the magnification at end P or end Q. Explain why.',
       r'像長與鉛筆長之比為 %s；鉛筆上不同的點物距不同，放大率也不同（P 端 $m=%s$，Q 端 $m=%s$），所以像不是均勻放大的 1' % (sf((vQ - vP) / 10, 3), sf(vP / 25, 2), sf(vQ / 15, 1)),
       r'The ratio is %s; different points on the pencil have different object distances and hence different magnifications ($m=%s$ at P, $m=%s$ at Q), so the image is not uniformly magnified 1' % (sf((vQ - vP) / 10, 3), sf(vP / 25, 2), sf(vQ / 15, 1)), '1')],
    fig_zh=pencil('zh'), fig_en=pencil('en')))
assert abs(vP - 50 / 3) < 1e-9 and abs(vQ - 30) < 1e-9

# IS10 中：判斷透鏡
Q.append(sq(2, t,
    r'一名學生把一塊透鏡貼近書頁，眼睛在透鏡上方遠處觀看，然後把透鏡慢慢向上移離書頁。',
    r'A student holds a lens close to a page of a book and looks through it from far above. The lens is then slowly raised away from the page.',
    [P(2, 3, r'若透鏡是凸透鏡，描述字的像如何改變。', r'If the lens is a convex lens, describe how the image of the words changes.',
       r'起初字正立、放大，並越來越大 1；透鏡升至約一個焦距時像變得模糊，再升高字變成倒立（最後縮小）1',
       r'At first the words are erect and magnified, becoming larger and larger 1; at about one focal length the image becomes blurred, and beyond that the words become inverted (finally diminished) 1', '1+1'),
     P(1, 2, r'若透鏡是凹透鏡，描述字的像如何改變。', r'If the lens is a concave lens, describe how the image of the words changes.',
       r'字一直正立、縮小，透鏡升高時越來越小 1', r'The words stay erect and diminished, becoming smaller as the lens is raised 1', '1'),
     P(1, 2, r'建議另一個不用觀看書上文字的方法，以判斷透鏡是凸透鏡還是凹透鏡。', r'Suggest another method, without looking at the words, to decide whether the lens is convex or concave.',
       r'用透鏡把遠處窗戶的光投射在屏幕上：能形成清晰實像的是凸透鏡，不能的是凹透鏡 1', r'Try to form an image of a distant window on a screen: a convex lens gives a sharp real image, a concave lens cannot 1', '1')]))

# =====================================================================
# 成像特點 S（6）
# =====================================================================
f, u, ho = 22, 44, 2.5
v = img_v(u, f)
Q.append(s(1, t, 2, 3,
    r'一個高 2.5 cm 的物體放在焦距為 22 cm 的凸透鏡前 44 cm 處。求像距及像高。',
    r'An object 2.5 cm tall is placed 44 cm in front of a convex lens of focal length 22 cm. Find the image distance and the image height.',
    r'物在 $2f$：$v=%s$ cm 1A\\$m=1$，像高 $=%s$ cm 1A' % (sf(v, 2), sf(ho * v / u, 2)),
    r'The object is at $2f$: $v=%s$ cm 1A\\$m=1$, image height $=%s$ cm 1A' % (sf(v, 2), sf(ho * v / u, 2))))
assert abs(v - 44) < 1e-9

ho, hi, u = 4.8, 1.2, 40
m = hi / ho; v = m * u
Q.append(s(1, t, 2, 3,
    r'一個高 4.8 cm 的物體放在凸透鏡前 40 cm 處，在屏幕上形成高 1.2 cm 的像。求像距。',
    r'An object 4.8 cm tall placed 40 cm in front of a convex lens forms an image 1.2 cm tall on a screen. Find the image distance.',
    r'$m=\dfrac{1.2}{4.8}=0.25$ 1M\\$v=0.25\times40=%s$ cm 1A' % sf(v, 2), r'$m=\dfrac{1.2}{4.8}=0.25$ 1M\\$v=0.25\times40=%s$ cm 1A' % sf(v, 2)))

f, u = 25, 35
v = img_v(u, f)
Q.append(s(2, t, 3, 4,
    r'一個物體放在焦距為 25 cm 的凸透鏡前 35 cm 處。求像距及放大率，並寫出像的性質。',
    r'An object is placed 35 cm in front of a convex lens of focal length 25 cm. Find the image distance and the magnification, and state the nature of the image.',
    r'$\dfrac{1}{v}=\dfrac{1}{25}-\dfrac{1}{35}$，$v=%s$ cm 1A\\$m=\dfrac{87.5}{35}=%s$ 1A\\實像、倒立、放大 1' % (sf(v, 3), sf(v / u, 2)),
    r'$\dfrac{1}{v}=\dfrac{1}{25}-\dfrac{1}{35}$, $v=%s$ cm 1A\\$m=\dfrac{87.5}{35}=%s$ 1A\\real, inverted, magnified 1' % (sf(v, 3), sf(v / u, 2))))
assert abs(v - 87.5) < 1e-9

f, u = -20, 20
v = img_v(u, f)
Q.append(s(2, t, 3, 4,
    r'一個物體放在焦距為 20 cm 的凹透鏡前 20 cm 處。求像距（實正虛負）及放大率，並寫出像的性質。',
    r'An object is placed 20 cm in front of a concave lens of focal length 20 cm. Find the image distance (real is positive) and the magnification, and state the nature of the image.',
    r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{20}$，$v=%s$ cm 1A\\$m=\dfrac{10}{20}=%s$ 1A\\虛像、正立、縮小 1' % (sf(v, 2), sf(-v / u, 1)),
    r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{20}$, $v=%s$ cm 1A\\$m=\dfrac{10}{20}=%s$ 1A\\virtual, erect, diminished 1' % (sf(v, 2), sf(-v / u, 1))))
assert abs(v + 10) < 1e-9

v = 18
f = v * 2 / 3
Q.append(s(2, t, 3, 4,
    r'一個物體放在凸透鏡前，物距是焦距的 3 倍，所成實像與透鏡相距 18 cm。求透鏡的焦距。',
    r'An object is placed in front of a convex lens at a distance three times the focal length. The real image formed is 18 cm from the lens. Find the focal length of the lens.',
    r'$\dfrac{1}{3f}+\dfrac{1}{18}=\dfrac{1}{f}$ 1M\\$\dfrac{1}{18}=\dfrac{2}{3f}$ 1M\\$f=%s$ cm 1A' % sf(f, 2),
    r'$\dfrac{1}{3f}+\dfrac{1}{18}=\dfrac{1}{f}$ 1M\\$\dfrac{1}{18}=\dfrac{2}{3f}$ 1M\\$f=%s$ cm 1A' % sf(f, 2)))
assert abs(foc(3 * f, 18) - f) < 1e-9

f, ho, u1, u2 = 16, 1.5, 40, 20
h1 = ho * img_v(u1, f) / u1; h2 = ho * img_v(u2, f) / u2
Q.append(s(3, t, 3, 4,
    r'一個高 1.5 cm 的物體沿主軸由焦距為 16 cm 的凸透鏡前 40 cm 處移至 20 cm 處，每次都用屏幕接收清晰的像。求像高的改變。',
    r'An object 1.5 cm tall is moved along the principal axis from 40 cm to 20 cm in front of a convex lens of focal length 16 cm, and a sharp image is caught on a screen each time. Find the change in the image height.',
    r'$u=40$ cm：$v=%s$ cm，像高 $=%s$ cm 1A\\$u=20$ cm：$v=%s$ cm，像高 $=%s$ cm 1A\\像高增加 $%s$ cm 1A' % (sf(img_v(u1, f), 3), sf(h1, 3), sf(img_v(u2, f), 2), sf(h2, 2), sf(h2 - h1, 3)),
    r'$u=40$ cm: $v=%s$ cm, image height $=%s$ cm 1A\\$u=20$ cm: $v=%s$ cm, image height $=%s$ cm 1A\\The image height increases by $%s$ cm 1A' % (sf(img_v(u1, f), 3), sf(h1, 3), sf(img_v(u2, f), 2), sf(h2, 2), sf(h2 - h1, 3))))
assert abs(h1 - 1.0) < 1e-9 and abs(h2 - 6.0) < 1e-9


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('formula', 'MC'): 17, ('formula', 'SQ'): 10, ('formula', 'S'): 7,
            ('exp', 'MC'): 17, ('exp', 'SQ'): 10, ('exp', 'S'): 7,
            ('image', 'MC'): 16, ('image', 'SQ'): 10, ('image', 'S'): 6}
    assert cnt == Counter(want), cnt
    for opts, correct, letter in CHECK:
        assert opts['ABCD'.index(letter)] == correct, (opts, correct, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
