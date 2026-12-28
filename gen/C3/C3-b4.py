# C3 新題 批次 C3-b4：透鏡公式（formula）
# focus：以透鏡公式計算為主，著重實正虛負及放大率。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from figlib import bulb

TOPICS = {'formula': {'zh': '透鏡公式', 'en': 'Lens formula'}}
T = 'formula'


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


def nf(x, n=3):
    """準確值（不多於 n 位有效數字）照寫，否則取 n 位有效數字。"""
    y = float('%.*g' % (n, x))
    if abs(x - y) < 1e-9 * max(1.0, abs(x)):
        s = ('%.6f' % y).rstrip('0').rstrip('.')
        return s
    return sf(x, n)


def cm(x, unit='cm', n=3):
    """長度選項：負數放入 $ $。"""
    return ('$%s$ %s' % (nf(x, n), unit)) if x < 0 else '%s %s' % (nf(x, n), unit)


def q(x, n=3):
    """算式中的數（負數加括號外的符號不用）。"""
    return nf(x, n)


def r1(x, n=3):
    """\\dfrac{1}{x}"""
    return r'\dfrac{1}{%s}' % nf(x, n)


def vimg(u, f):
    return 1 / (1 / f - 1 / u)


def uobj(v, f):
    return 1 / (1 / f - 1 / v)


def flen(u, v):
    return 1 / (1 / u + 1 / v)


LF = r'$\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$'
SGN_ZH = '（採用「實正虛負」：實像的像距取正值，虛像的像距取負值；凸透鏡的焦距取正值，凹透鏡的焦距取負值）'
SGN_EN = ' (Use the real-is-positive convention: v is positive for a real image and negative for a virtual image; f is positive for a convex lens and negative for a concave lens.)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AH = 'Stealth[length=2.0mm,width=2.4mm]'
AHR = 'Stealth[length=2.0mm,width=2.4mm,reversed]'
LAB = {
    'zh': {'obj': '物體', 'img': '像', 'screen': '屏幕', 'candle': '蠟燭', 'cam': '照相機', 'sensor': '感光元件',
           'lens': '透鏡', 'slide': '幻燈片', 'eye': '眼', 'lamp': '小燈泡', 'nts': '（不按比例）', 'phone': '手機',
           'beetle': '甲蟲', 'stamp': '郵票', 'person': '人', 'vase': '花瓶', 'code': '二維碼', 'flower': '花'},
    'en': {'obj': 'object', 'img': 'image', 'screen': 'screen', 'candle': 'candle', 'cam': 'camera', 'sensor': 'sensor',
           'lens': 'lens', 'slide': 'slide', 'eye': 'eye', 'lamp': 'small lamp', 'nts': '(not to scale)', 'phone': 'phone',
           'beetle': 'beetle', 'stamp': 'stamp', 'person': 'person', 'vase': 'vase', 'code': 'QR code', 'flower': 'flower'},
}


def lens(x, kind='convex', h=1.5, lab='L'):
    a = AH if kind == 'convex' else AHR
    s = r'\draw[line width=0.9pt,{%s}-{%s}] (%.2f,%.2f) -- (%.2f,%.2f);' % (a, a, x, -h, x, h)
    if lab:
        s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, h + 0.05, lab)
    return s


def arrow(x, h, lab=None, dashed=False, side='left'):
    st = 'very thick,dashed' if dashed else 'very thick'
    s = r'\draw[%s,-{Stealth[length=2.4mm]}] (%.2f,0) -- (%.2f,%.2f);' % (st, x, x, h)
    if lab:
        s += r'\node[%s,inner sep=4pt] at (%.2f,%.2f) {%s};' % (side, x, h * 0.75, lab)
    return s


def candle(x, h, lab=None):
    s = r'\draw[thick,fill=white] (%.2f,0) rectangle (%.2f,%.2f);' % (x - 0.13, x + 0.13, h - 0.35)
    s += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, h - 0.35, x, h - 0.25)
    s += r'\draw[fill=gray!40] (%.2f,%.2f) .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f) .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f);' % (
        x, h - 0.27, x - 0.16, h - 0.15, x - 0.02, h - 0.05, x, h + 0.08, x + 0.02, h - 0.05, x + 0.16, h - 0.15, x, h - 0.27)
    if lab:
        s += r'\node[left,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x - 0.13, h * 0.45, lab)
    return s


def screen(x, L, h=1.6):
    return (r'\draw[line width=2.2pt,gray!70] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, -h, x, h) +
            r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, h + 0.05, LAB[L]['screen']))


def dim(x1, x2, y, lab, pos='below'):
    s = r'\draw[gray,thin] (%.2f,-0.08) -- (%.2f,%.2f) (%.2f,-0.08) -- (%.2f,%.2f);' % (x1, x1, y - 0.15, x2, x2, y - 0.15)
    s += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,%s,inner sep=2pt] {%s};'
          % (x1, y, x2, y, pos, lab))
    return s


def fpt(x, lab='F'):
    return r'\draw (%.2f,-0.1) -- (%.2f,0.1); \node[below,inner sep=2pt] at (%.2f,-0.1) {%s};' % (x, x, x, lab)


def eye(x, L):
    s = (r'\draw[thick] (%.2f,0.36) .. controls (%.2f,0.25) and (%.2f,0.12) .. (%.2f,0) .. controls (%.2f,-0.12) and (%.2f,-0.25) .. (%.2f,-0.36);'
         % (x + 0.55, x + 0.3, x + 0.08, x, x + 0.08, x + 0.3, x + 0.55))
    s += r'\fill (%.2f,0) ellipse (0.05 and 0.12);' % (x + 0.12)
    s += r'\node[above,inner sep=2pt] at (%.2f,0.38) {%s};' % (x + 0.45, LAB[L]['eye'])
    return s


def bench(L, kind='convex', xo=-3.5, ho=1.0, olab=None, ocandle=False, olamp=False, xi=None, hi=None, ilab=None,
          virt=False, scr=None, dims=(), F=(), x0=None, x1=None, nts=True, lensl='L', ilside=None):
    """光具座／光線圖示意：透鏡在 x=0。dims=[(x1,x2,y,文字)]。"""
    t = LAB[L]
    xs = [xo, 0] + ([xi] if xi is not None else []) + ([scr] if scr is not None else []) + [f[0] for f in F]
    a, b = (x0 if x0 is not None else min(xs) - 0.8), (x1 if x1 is not None else max(xs) + 0.8)
    s = PIC + r'\draw[thin] (%.2f,0) -- (%.2f,0);' % (a, b)
    s += lens(0, kind, lab=lensl)
    if ocandle:
        s += candle(xo, ho, olab)
    elif olamp:
        s += bulb(xo, 0, scale=0.8) + (r'\node[above,inner sep=2pt] at (%.2f,0.45) {%s};' % (xo, olab) if olab else '')
    else:
        s += arrow(xo, ho, olab)
    if scr is not None:
        s += screen(scr, L)
    if xi is not None:
        s += arrow(xi, hi, ilab, dashed=virt, side=ilside or ('left' if hi > 0 else 'right'))
    for fx, fl in F:
        s += fpt(fx, fl)
    for d in dims:
        s += dim(*d)
    if nts:
        ymin = min([d[2] for d in dims] + [-1.6])
        s += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % ((a + b) / 2, ymin - 0.65, t['nts'])
    return s + END


def camera(L, olab, ulab, vlab, oh=1.2, ox=-4.6, cam='cam'):
    t = LAB[L]
    s = PIC + r'\draw[thick] (-0.25,-1.2) rectangle (2.9,1.2);'
    s += r'\node[above,inner sep=2pt] at (1.3,1.2) {%s};' % t[cam]
    s += r'\draw[dashed,thin] (%.2f,0) -- (2.6,0);' % ox
    s += lens(0.3, 'convex', h=0.9, lab=None)
    s += r'\fill[gray!55] (2.55,-0.85) rectangle (2.7,0.85);'
    s += r'\node[below,inner sep=2pt] at (2.62,-1.2) {%s};' % t['sensor']
    s += arrow(ox, oh) + r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (ox, oh, olab)
    if ulab:
        s += dim(ox, 0.3, -1.95, ulab)
    if vlab:
        s += dim(0.3, 2.62, -2.55 if True else -1.95, vlab)
    s += r'\node[font=\footnotesize] at (-1.0,%.2f) {%s};' % (-3.25 if vlab else -2.65, t['nts'])
    return s + END


def projector(L, ulab=None, vlab=None, sx=6.5):
    t = LAB[L]
    s = PIC + r'\draw[dashed,thin] (-3.3,0) -- (%.2f,0);' % sx
    s += bulb(-3.1, 0.15, scale=0.9)
    s += r'\fill[gray!35] (-1.66,-0.55) rectangle (-1.54,0.55); \draw (-1.66,-0.55) rectangle (-1.54,0.55);'
    s += r'\node[above,inner sep=2pt] at (-1.6,0.55) {%s};' % t['slide']
    s += lens(0, 'convex', h=1.0)
    s += screen(sx, L, h=1.8)
    if ulab:
        s += dim(-1.6, 0, -2.2, ulab)
    if vlab:
        s += dim(0, sx, -2.2, vlab)
    s += r'\node[font=\footnotesize] at (%.2f,-3.0) {%s};' % (sx / 2 - 1.0, t['nts'])
    return s + END


def magnifier(L, olab, ulab=None, xo=-1.6, ho=0.6, xi=None, hi=None, ilab=None, vlab=None):
    s = PIC + r'\draw[thin] (%.2f,0) -- (1.8,0);' % (min(xo, xi if xi is not None else 0) - 0.7)
    s += lens(0, 'convex', h=1.3)
    s += arrow(xo, ho)
    if olab:
        s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (xo, ho, olab)
    if xi is not None:
        s += arrow(xi, hi, ilab, dashed=True)
    s += eye(1.9, L)
    if ulab:
        s += dim(xo, 0, -1.7, ulab)
    if vlab:
        s += dim(xi, 0, -2.4, vlab)
    s += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-3.05 if vlab else -2.35, LAB[L]['nts'])
    return s + END


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
_rng = random.Random(3404)
LET = list('ABCD' * 12)
_rng.shuffle(LET)
CHECK = []
Q = []


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    if letter is None:
        letter = LET.pop()
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    return _mcq(diff, zh, en, opts, letter, why_zh, why_en, **kw)


def mcs(diff, zh, en, opts, idx, why_zh, why_en, **kw):
    """選項次序固定（判斷題等），idx 為正確選項位置。"""
    return _mcq(diff, zh, en, list(opts), 'ABCD'[idx], why_zh, why_en, **kw)


def _mcq(diff, zh, en, opts, letter, why_zh, why_en, **kw):
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    cor = opts['ABCD'.index(letter)]
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['_chk'] = cor[0] if isinstance(cor, tuple) else cor
    else:
        d['opts'] = opts
        d['_chk'] = cor
    d.update(kw)
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


VALS = []   # (計算值, 預期值) 供自我檢查

# =====================================================================
# MC（易 15）
# =====================================================================
# m1
f, u = 18, 45
v = vimg(u, f); VALS.append((v, 30))
w1 = 1 / (1 / f + 1 / u)
mc(1, r'一個物體放在焦距為 18 cm 的凸透鏡前 45 cm 處。像距是多少？',
   r'An object is placed 45 cm in front of a convex lens of focal length 18 cm. What is the image distance?',
   cm(v), [cm(w1), cm(-v), cm(u - f)],
   r'%s：$\dfrac{1}{45}+\dfrac{1}{v}=\dfrac{1}{18}$，$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{45}=\dfrac{1}{30}$，$v=30$ cm（正值，實像）。%s cm：把 $\dfrac{1}{18}$ 和 $\dfrac{1}{45}$ 相加；$-30$ cm：符號錯誤；27 cm：誤用 $u-f$。' % (LF, nf(w1)),
   r'%s: $\dfrac{1}{45}+\dfrac{1}{v}=\dfrac{1}{18}$, $\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{45}=\dfrac{1}{30}$, $v=30$ cm (positive: real image). %s cm: $\dfrac{1}{18}$ and $\dfrac{1}{45}$ added; $-30$ cm: wrong sign; 27 cm: $u-f$ used wrongly.' % (LF, nf(w1)))

# m2
f, u = 16, 12
v = vimg(u, f); VALS.append((v, -48))
w = 1 / (1 / f + 1 / u)
mc(1, r'一個物體放在焦距為 16 cm 的凸透鏡前 12 cm 處。按「實正虛負」的符號規定，像距 $v$ 是多少？',
   r'An object is placed 12 cm in front of a convex lens of focal length 16 cm. Using the real-is-positive convention, what is the image distance $v$?',
   cm(v), [cm(-v), cm(w), cm(-w)],
   r'$\dfrac{1}{v}=\dfrac{1}{16}-\dfrac{1}{12}=-\dfrac{1}{48}$，$v=-48$ cm。負號表示虛像（物距小於焦距）。48 cm：漏了負號；$\pm%s$ cm：把兩個倒數相加。' % nf(w),
   r'$\dfrac{1}{v}=\dfrac{1}{16}-\dfrac{1}{12}=-\dfrac{1}{48}$, $v=-48$ cm. The negative sign shows a virtual image (object within the focal length). 48 cm: sign omitted; $\pm%s$ cm: the reciprocals added.' % nf(w))

# m3
f, u = -24, 40
v = vimg(u, f); VALS.append((v, -15))
w = vimg(u, 24)
mc(1, r'一個物體放在焦距為 24 cm 的凹透鏡前 40 cm 處。按「實正虛負」的符號規定，像距 $v$ 是多少？',
   r'An object is placed 40 cm in front of a concave lens of focal length 24 cm. Using the real-is-positive convention, what is the image distance $v$?',
   cm(v), [cm(-v), cm(w), cm(-w)],
   r'凹透鏡 $f=-24$ cm：$\dfrac{1}{v}=\dfrac{1}{-24}-\dfrac{1}{40}=-\dfrac{8}{120}$，$v=-15$ cm（虛像）。$\pm60$ cm：把凹透鏡的焦距當作 $+24$ cm；15 cm：漏了負號。',
   r'For a concave lens $f=-24$ cm: $\dfrac{1}{v}=\dfrac{1}{-24}-\dfrac{1}{40}=-\dfrac{8}{120}$, $v=-15$ cm (virtual image). $\pm60$ cm: focal length of the concave lens taken as $+24$ cm; 15 cm: sign omitted.')

# m4 判斷題
mcs(1, r'使用透鏡公式 %s 並採用「實正虛負」時，下列哪些是正確的？\\(1) 凸透鏡的焦距 $f$ 取正值。\\(2) 在屏幕上形成的像，像距 $v$ 取正值。\\(3) 凹透鏡所成的像，像距 $v$ 取正值。' % LF,
    r'When the lens formula %s is used with the real-is-positive convention, which of the following are correct?\\(1) The focal length $f$ of a convex lens is positive.\\(2) For an image formed on a screen, the image distance $v$ is positive.\\(3) For an image formed by a concave lens, the image distance $v$ is positive.' % LF,
    [st('1'), st('12'), st('13'), st('123')], 1,
    r'(1) 正確：凸透鏡是會聚透鏡，$f$ 取正值。(2) 正確：能在屏幕上接收的像是實像，$v$ 取正值。(3) 錯誤：凹透鏡對實物只能成虛像，$v$ 取負值。',
    r'(1) Correct: a convex lens is converging, so $f$ is positive. (2) Correct: an image on a screen is real, so $v$ is positive. (3) Wrong: a concave lens forms only virtual images of real objects, so $v$ is negative.')

# m5
f, v = 12, 60
u = uobj(v, f); VALS.append((u, 15))
w = uobj(-v, f); VALS.append((w, 10))
mc(1, r'一塊焦距為 12 cm 的凸透鏡在距透鏡 60 cm 的屏幕上形成一個清晰的像。物體與透鏡相距多少？',
   r'A convex lens of focal length 12 cm forms a sharp image on a screen 60 cm from the lens. How far is the object from the lens?',
   cm(u), [cm(w), cm(v - f), cm(v + f)],
   r'屏幕上的像是實像，$v=+60$ cm：$\dfrac{1}{u}=\dfrac{1}{12}-\dfrac{1}{60}=\dfrac{4}{60}$，$u=15$ cm。10 cm：把 $v$ 當作 $-60$ cm；48 cm 和 72 cm：誤用 $v-f$ 或 $v+f$。',
   r'An image on a screen is real, so $v=+60$ cm: $\dfrac{1}{u}=\dfrac{1}{12}-\dfrac{1}{60}=\dfrac{4}{60}$, $u=15$ cm. 10 cm: $v$ taken as $-60$ cm; 48 cm and 72 cm: $v-f$ or $v+f$ used wrongly.')

# m6
f, u = 18, 30
v = vimg(u, f); m = v / u; VALS.append((v, 45))
mc(1, r'一個物體放在焦距為 18 cm 的凸透鏡前 30 cm 處。像的放大率是多少？',
   r'An object is placed 30 cm in front of a convex lens of focal length 18 cm. What is the magnification of the image?',
   nf(m), [nf(u / v), nf(f / u), nf(v / f)],
   r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{30}=\dfrac{1}{45}$，$v=45$ cm；放大率 $m=\dfrac{v}{u}=\dfrac{45}{30}=1.5$。%s：把 $\dfrac{u}{v}$ 當作放大率；0.6 和 2.5：誤用 $\dfrac{f}{u}$ 或 $\dfrac{v}{f}$。' % nf(u / v),
   r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{30}=\dfrac{1}{45}$, $v=45$ cm; magnification $m=\dfrac{v}{u}=\dfrac{45}{30}=1.5$. %s: $\dfrac{u}{v}$ taken as the magnification; 0.6 and 2.5: $\dfrac{f}{u}$ or $\dfrac{v}{f}$ used wrongly.' % nf(u / v))

# m7
f, u, h = 20, 25, 2.0
v = vimg(u, f); m = v / u; VALS.append((v, 100))
mc(1, r'一個高 2.0 cm 的物體放在焦距為 20 cm 的凸透鏡前 25 cm 處。像高是多少？',
   r'An object of height 2.0 cm is placed 25 cm in front of a convex lens of focal length 20 cm. What is the height of the image?',
   sf(h * m, 2) + ' cm', [sf(h / m, 2) + ' cm', sf(h * u / f, 2) + ' cm', sf(h * v / f, 2) + ' cm'],
   r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{25}=\dfrac{1}{100}$，$v=100$ cm；$m=\dfrac{100}{25}=4$，像高 $=4\times2.0=8.0$ cm。0.50 cm：把物高除以 $m$；2.5 cm 和 10 cm：誤用 $\dfrac{u}{f}$ 或 $\dfrac{v}{f}$ 作放大率。',
   r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{25}=\dfrac{1}{100}$, $v=100$ cm; $m=\dfrac{100}{25}=4$, image height $=4\times2.0=8.0$ cm. 0.50 cm: object height divided by $m$; 2.5 cm and 10 cm: $\dfrac{u}{f}$ or $\dfrac{v}{f}$ used as the magnification.')

# m8
mc(1, r'一名學生用透鏡公式計算一塊凸透鏡所成的像，得出像距 $v=-20$ cm（採用「實正虛負」）。下列哪一項正確描述這個像？',
   r'A student uses the lens formula to find the image formed by a convex lens and obtains $v=-20$ cm (real-is-positive convention). Which of the following correctly describes the image?',
   ('虛像，與物體在透鏡同一邊，距透鏡 20 cm', 'virtual, on the same side of the lens as the object, 20 cm from the lens'),
   [('實像，與物體在透鏡同一邊，距透鏡 20 cm', 'real, on the same side of the lens as the object, 20 cm from the lens'),
    ('虛像，在透鏡另一邊，距透鏡 20 cm', 'virtual, on the opposite side of the lens, 20 cm from the lens'),
    ('實像，可在透鏡另一邊 20 cm 處的屏幕上看見', 'real, and can be seen on a screen 20 cm from the lens on the opposite side')],
   r'$v$ 為負值表示虛像，虛像與物體在透鏡同一邊，不能在屏幕上接收；數值 20 cm 是像與透鏡的距離。',
   r'A negative $v$ means a virtual image, which is on the same side of the lens as the object and cannot be caught on a screen; 20 cm is the distance of the image from the lens.')

# m9
f, u = 14, 28
v = vimg(u, f); VALS.append((v, 28))
mc(1, r'一個物體放在焦距為 14 cm 的凸透鏡前 28 cm 處。下列哪一項正確給出像距及像的大小？',
   r'An object is placed 28 cm in front of a convex lens of focal length 14 cm. Which of the following correctly gives the image distance and the size of the image?',
   ('28 cm，與物體同樣大小', '28 cm, same size as the object'),
   [('14 cm，比物體小', '14 cm, smaller than the object'), ('$-28$ cm，與物體同樣大小', '$-28$ cm, same size as the object'),
    ('56 cm，比物體大', '56 cm, larger than the object')],
   r'$\dfrac{1}{v}=\dfrac{1}{14}-\dfrac{1}{28}=\dfrac{1}{28}$，$v=+28$ cm（實像）；$m=\dfrac{28}{28}=1$，像與物體同樣大小。$-28$ cm：符號錯誤，這裏是實像。',
   r'$\dfrac{1}{v}=\dfrac{1}{14}-\dfrac{1}{28}=\dfrac{1}{28}$, $v=+28$ cm (real image); $m=\dfrac{28}{28}=1$, so the image is the same size as the object. $-28$ cm: wrong sign, the image is real.')

# m10
f, u = -15, 45
v = vimg(u, f); m = abs(v) / u; VALS.append((v, -11.25))
w = vimg(u, 15)
mc(1, r'一個物體放在焦距為 15 cm 的凹透鏡前 45 cm 處。像的放大率是多少？',
   r'An object is placed 45 cm in front of a concave lens of focal length 15 cm. What is the magnification of the image?',
   nf(m), [nf(1 / m), nf(15 / u), nf(w / u)],
   r'$f=-15$ cm：$\dfrac{1}{v}=-\dfrac{1}{15}-\dfrac{1}{45}=-\dfrac{4}{45}$，$v=-11.25$ cm；$m=\dfrac{|v|}{u}=\dfrac{11.25}{45}=0.25$。4：把 $\dfrac{u}{v}$ 當作放大率；%s：誤用 $\dfrac{f}{u}$；0.5：把凹透鏡的焦距當作 $+15$ cm（得 $v=22.5$ cm）。' % nf(15 / u),
   r'$f=-15$ cm: $\dfrac{1}{v}=-\dfrac{1}{15}-\dfrac{1}{45}=-\dfrac{4}{45}$, $v=-11.25$ cm; $m=\dfrac{|v|}{u}=\dfrac{11.25}{45}=0.25$. 4: $\dfrac{u}{v}$ taken as the magnification; %s: $\dfrac{f}{u}$ used; 0.5: focal length of the concave lens taken as $+15$ cm (giving $v=22.5$ cm).' % nf(15 / u))

# m11
mc(1, r'由透鏡公式 %s，像距 $v$ 可寫成' % LF, r'From the lens formula %s, the image distance $v$ can be written as' % LF,
   r'$v=\dfrac{uf}{u-f}$', [r'$v=\dfrac{uf}{f-u}$', r'$v=\dfrac{u-f}{uf}$', r'$v=\dfrac{uf}{u+f}$'],
   r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{u}=\dfrac{u-f}{uf}$，所以 $v=\dfrac{uf}{u-f}$。$\dfrac{u-f}{uf}$ 是 $\dfrac{1}{v}$ 而不是 $v$；$\dfrac{uf}{f-u}$ 符號相反；$\dfrac{uf}{u+f}$ 是把兩個倒數相加的結果。',
   r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{u}=\dfrac{u-f}{uf}$, so $v=\dfrac{uf}{u-f}$. $\dfrac{u-f}{uf}$ is $\dfrac{1}{v}$, not $v$; $\dfrac{uf}{f-u}$ has the wrong sign; $\dfrac{uf}{u+f}$ comes from adding the reciprocals.')

# m12
u = v = 30
f = flen(u, v); VALS.append((f, 15))
mc(1, r'一個物體放在一塊凸透鏡前 30 cm 處，在透鏡另一邊距透鏡 30 cm 的屏幕上形成清晰的像。透鏡的焦距是多少？',
   r'An object is placed 30 cm in front of a convex lens. A sharp image is formed on a screen 30 cm from the lens on the other side. What is the focal length of the lens?',
   cm(f), [cm(30), cm(60), cm(7.5)],
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{30}=\dfrac{2}{30}$，$f=15$ cm（物體在 $2f$，像與物體同樣大小）。30 cm：誤以為 $f=u$；60 cm：誤用 $u+v$；7.5 cm：多除了 2。',
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{30}=\dfrac{2}{30}$, $f=15$ cm (object at $2f$, image the same size as the object). 30 cm: $f=u$ assumed; 60 cm: $u+v$ used; 7.5 cm: divided by 2 once too often.')

# m13
f, u = 25, 15
v = vimg(u, f); VALS.append((v, -37.5))
w = 1 / (1 / f + 1 / u)
mc(1, r'一名學生用焦距為 25 cm 的凸透鏡作放大鏡，物體放在透鏡前 15 cm 處。按「實正虛負」，像距 $v$ 是多少？',
   r'A student uses a convex lens of focal length 25 cm as a magnifying glass. The object is 15 cm in front of the lens. Using the real-is-positive convention, what is the image distance $v$?',
   cm(v), [cm(-v), cm(w), cm(-w)],
   r'$\dfrac{1}{v}=\dfrac{1}{25}-\dfrac{1}{15}=-\dfrac{2}{75}$，$v=-37.5$ cm（虛像，與物體同一邊）。37.5 cm：漏了負號；$\pm%s$ cm：把兩個倒數相加。' % nf(w),
   r'$\dfrac{1}{v}=\dfrac{1}{25}-\dfrac{1}{15}=-\dfrac{2}{75}$, $v=-37.5$ cm (virtual, on the same side as the object). 37.5 cm: sign omitted; $\pm%s$ cm: the reciprocals added.' % nf(w))

# m14
u, v = 12, -8
f = flen(u, v); VALS.append((f, -24))
w = flen(u, 8)
mc(1, r'一個物體放在一塊凹透鏡前 12 cm 處，所成的虛像距透鏡 8 cm。按「實正虛負」，透鏡的焦距 $f$ 是多少？',
   r'An object is placed 12 cm in front of a concave lens. The virtual image formed is 8 cm from the lens. Using the real-is-positive convention, what is the focal length $f$ of the lens?',
   cm(f), [cm(-w), cm(w), cm(-f)],
   r'虛像 $v=-8$ cm：$\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{-8}=-\dfrac{1}{24}$，$f=-24$ cm（負值，符合凹透鏡）。$\pm%s$ cm：把 $v$ 當作 $+8$ cm；24 cm：漏了負號。' % nf(w),
   r'Virtual image, $v=-8$ cm: $\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{-8}=-\dfrac{1}{24}$, $f=-24$ cm (negative, as expected for a concave lens). $\pm%s$ cm: $v$ taken as $+8$ cm; 24 cm: sign omitted.' % nf(w))

# m15
u, v = 60, 20
f = flen(u, v); VALS.append((f, 15))
mc(1, r'一塊凸透鏡把距透鏡 60 cm 的物體在另一邊距透鏡 20 cm 的屏幕上成像。透鏡的焦距是多少？',
   r'A convex lens forms an image of an object 60 cm from the lens on a screen 20 cm from the lens on the other side. What is the focal length of the lens?',
   cm(f), [cm(u - v), cm(flen(-u, v)), cm(u + v)],
   r'$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{20}=\dfrac{4}{60}$，$f=15$ cm。30 cm：把兩個倒數相減；40 cm 和 80 cm：誤用 $u-v$ 或 $u+v$。',
   r'$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{20}=\dfrac{4}{60}$, $f=15$ cm. 30 cm: the reciprocals subtracted; 40 cm and 80 cm: $u-v$ or $u+v$ used wrongly.')

# =====================================================================
# MC（中 25、難 10）
# =====================================================================
# m16 難：物體與屏幕固定
D, f = 99, 22
r = math.sqrt(D * D - 4 * f * D)
ua, ub = (D - r) / 2, (D + r) / 2; VALS += [(ua, 33), (ub, 66)]
mc(3, r'一個物體與一塊屏幕相距 %s cm，兩者固定不動。把一塊焦距為 %s cm 的凸透鏡放在兩者之間並沿主軸移動。當透鏡與物體相距多少時，屏幕上會出現清晰的像？' % (nf(D), nf(f)),
   r'An object and a screen are %s cm apart and fixed in position. A convex lens of focal length %s cm is placed between them and moved along the principal axis. At what distance(s) of the lens from the object will a sharp image appear on the screen?' % (nf(D), nf(f)),
   ('%s cm 或 %s cm' % (nf(ua), nf(ub)), '%s cm or %s cm' % (nf(ua), nf(ub))),
   [('只有 %s cm' % nf(ua), '%s cm only' % nf(ua)), ('只有 %s cm' % nf(D / 2), '%s cm only' % nf(D / 2)), ('只有 %s cm' % nf(ub), '%s cm only' % nf(ub))],
   r'$u+v=%s$：$\dfrac{1}{u}+\dfrac{1}{%s-u}=\dfrac{1}{%s}$，整理得 $u^2-%su+%s=0$，$u=%s$ cm 或 %s cm。兩個位置的 $u$ 和 $v$ 互換，所以有兩個位置。%s cm：誤以為 $u=v$；只選一個答案是漏了另一個根。' % (nf(D), nf(D), nf(f), nf(D), '%d' % round(D * f), nf(ua), nf(ub), nf(D / 2)),
   r'$u+v=%s$: $\dfrac{1}{u}+\dfrac{1}{%s-u}=\dfrac{1}{%s}$, giving $u^2-%su+%s=0$, so $u=%s$ cm or %s cm. The values of $u$ and $v$ swap between the two positions, so there are two positions. %s cm: $u=v$ assumed wrongly; a single answer misses the other root.' % (nf(D), nf(D), nf(f), nf(D), '%d' % round(D * f), nf(ua), nf(ub), nf(D / 2)))

# m17
f, m = 18, 2
u = f * (1 + 1 / m); VALS.append((u, 27)); VALS.append((f * (1 - 1 / m), 9))
mc(2, r'一塊焦距為 18 cm 的凸透鏡在屏幕上形成一個倒立的像，像高是物高的 2 倍。物體與透鏡相距多少？',
   r'A convex lens of focal length 18 cm forms an inverted image on a screen. The image is 2 times as tall as the object. How far is the object from the lens?',
   cm(u), [cm(f * (1 - 1 / m)), cm(m * f), cm(m * u)],
   r'實像：$v=2u$，$\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{3}{2u}=\dfrac{1}{18}$，$u=27$ cm。9 cm：誤取 $v=-2u$（虛像）；36 cm：誤用 $2f$；54 cm 是像距。',
   r'Real image: $v=2u$, $\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{3}{2u}=\dfrac{1}{18}$, $u=27$ cm. 9 cm: $v=-2u$ (virtual image) taken wrongly; 36 cm: $2f$ used; 54 cm is the image distance.')

# m18
f, m = 12, 3
u = f * (1 - 1 / m); v = -m * u; VALS += [(u, 8), (v, -24)]
mc(2, r'一名學生用焦距為 12 cm 的凸透鏡觀看一枚硬幣，看到一個正立的像，像的大小是硬幣的 3 倍。按「實正虛負」，像距 $v$ 是多少？',
   r'A student views a coin through a convex lens of focal length 12 cm and sees an upright image 3 times the size of the coin. Using the real-is-positive convention, what is the image distance $v$?',
   cm(v), [cm(-v), cm(-3 * f), cm(f * (1 + m))],
   r'正立的像是虛像：$v=-3u$。$\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{2}{3u}=\dfrac{1}{12}$，$u=8$ cm，$v=-24$ cm。24 cm：漏了負號；$-36$ cm：誤用 $3f$；48 cm：誤當作倒立的實像（$u=16$ cm，$v=48$ cm）。',
   r'An upright image is virtual: $v=-3u$. $\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{2}{3u}=\dfrac{1}{12}$, $u=8$ cm, $v=-24$ cm. 24 cm: sign omitted; $-36$ cm: $3f$ used; 48 cm: treated wrongly as an inverted real image ($u=16$ cm, $v=48$ cm).')

# m19
f, m = -18, 0.4
u = (1 - 1 / m) * f; v = -m * u; VALS += [(u, 27), (v, -10.8)]
mc(2, r'一塊焦距為 18 cm 的凹透鏡形成一個像，像高是物高的 0.4 倍。物體與透鏡相距多少？',
   r'A concave lens of focal length 18 cm forms an image whose height is 0.4 times that of the object. How far is the object from the lens?',
   cm(u), [cm(-v), cm(18 / m), cm(18 * m)],
   r'凹透鏡成虛像：$v=-0.4u$，$f=-18$ cm。$\dfrac{1}{u}-\dfrac{1}{0.4u}=-\dfrac{1.5}{u}=-\dfrac{1}{18}$，$u=27$ cm。10.8 cm 是像與透鏡的距離；45 cm 和 7.2 cm：誤用 $\dfrac{f}{m}$ 或 $mf$。',
   r'A concave lens forms a virtual image: $v=-0.4u$, $f=-18$ cm. $\dfrac{1}{u}-\dfrac{1}{0.4u}=-\dfrac{1.5}{u}=-\dfrac{1}{18}$, $u=27$ cm. 10.8 cm is the image distance; 45 cm and 7.2 cm: $\dfrac{f}{m}$ or $mf$ used wrongly.')

# m20
f = 10
v1, v2 = vimg(30, f), vimg(15, f); VALS += [(v1, 15), (v2, 30)]
mc(2, r'一個物體沿主軸由一塊焦距為 10 cm 的凸透鏡前 30 cm 處移至 15 cm 處。屏幕隨着移動，使像保持清晰。在這過程中，像',
   r'An object is moved along the principal axis from 30 cm to 15 cm in front of a convex lens of focal length 10 cm. A screen is moved so that the image stays sharp. During this process, the image',
   ('遠離透鏡 15 cm，並且變大', 'moves 15 cm away from the lens and becomes larger'),
   [('移近透鏡 15 cm，並且變大', 'moves 15 cm towards the lens and becomes larger'),
    ('遠離透鏡 15 cm，並且變小', 'moves 15 cm away from the lens and becomes smaller'),
    ('遠離透鏡 7.5 cm，並且變大', 'moves 7.5 cm away from the lens and becomes larger')],
   r'$u=30$ cm 時 $v=15$ cm，$m=0.5$；$u=15$ cm 時 $v=30$ cm，$m=2$。像由 15 cm 移至 30 cm，即遠離透鏡 15 cm，並由縮小變為放大。',
   r'For $u=30$ cm, $v=15$ cm and $m=0.5$; for $u=15$ cm, $v=30$ cm and $m=2$. The image moves from 15 cm to 30 cm, i.e. 15 cm away from the lens, and changes from diminished to magnified.')

# m21 難
ho, hi, v = 5.0, 2.0, 24
m = hi / ho; u = v / m; f = flen(u, v); VALS += [(u, 60), (f, 120 / 7)]
mc(3, r'一個高 5.0 cm 的物體經一塊凸透鏡在屏幕上形成一個高 2.0 cm 的清晰的像。屏幕與透鏡相距 24 cm。透鏡的焦距是多少？',
   r'A convex lens forms a sharp image of height 2.0 cm on a screen from an object of height 5.0 cm. The screen is 24 cm from the lens. What is the focal length of the lens?',
   cm(f), [cm(flen(v * m, v)), cm(u - v), cm(flen(u, -v))],
   r'$m=\dfrac{2.0}{5.0}=0.4=\dfrac{v}{u}$，$u=\dfrac{24}{0.4}=60$ cm；$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{24}=\dfrac{7}{120}$，$f=%s$ cm。%s cm：把放大率寫成 $\dfrac{u}{v}$（得 $u=9.6$ cm）；36 cm：誤用 $u-v$；$-40$ cm：屏幕上是實像，$v$ 不應取負值。' % (nf(f), nf(flen(v * m, v))),
   r'$m=\dfrac{2.0}{5.0}=0.4=\dfrac{v}{u}$, $u=\dfrac{24}{0.4}=60$ cm; $\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{24}=\dfrac{7}{120}$, $f=%s$ cm. %s cm: magnification taken as $\dfrac{u}{v}$ (giving $u=9.6$ cm); 36 cm: $u-v$ used; $-40$ cm: the image on a screen is real, so $v$ should not be negative.' % (nf(f), nf(flen(v * m, v))))

# m22 判斷題
mcs(2, r'一個物體放在一塊焦距為 $f$ 的凸透鏡前 $1.5f$ 處。下列哪些是正確的？\\(1) 像距為 $3f$。\\(2) 放大率為 2。\\(3) 像是倒立的實像。',
    r'An object is placed at a distance $1.5f$ in front of a convex lens of focal length $f$. Which of the following are correct?\\(1) The image distance is $3f$.\\(2) The magnification is 2.\\(3) The image is real and inverted.',
    [st('12'), st('13'), st('23'), st('123')], 3,
    r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{1.5f}=\dfrac{1}{3f}$，$v=3f$（正值，實像，倒立）；$m=\dfrac{3f}{1.5f}=2$。三項都正確。',
    r'$\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{1.5f}=\dfrac{1}{3f}$, $v=3f$ (positive: real and inverted); $m=\dfrac{3f}{1.5f}=2$. All three are correct.')

# m23 難：照相機
f, u = 4.5, 300
v = vimg(u, f); dv = (v - f) * 10; dw = (f - 1 / (1 / f + 1 / u)) * 10
mc(3, r'一部簡單照相機的鏡頭可看成一塊焦距為 4.5 cm 的凸透鏡。拍攝遠處景物時，鏡頭與感光元件相距 4.5 cm。若要拍攝一個距鏡頭 3.0 m 的人，鏡頭應怎樣移動？',
   r'The lens of a simple camera can be taken as a convex lens of focal length 4.5 cm. When a distant scene is photographed, the lens is 4.5 cm from the sensor. To photograph a person 3.0 m from the lens, how should the lens be moved?',
   ('移離感光元件 %s mm' % sf(dv, 2), 'by %s mm away from the sensor' % sf(dv, 2)),
   [('移近感光元件 %s mm' % sf(dv, 2), 'by %s mm towards the sensor' % sf(dv, 2)),
    ('移近感光元件 %s mm' % sf(dw, 2), 'by %s mm towards the sensor' % sf(dw, 2)),
    ('不用移動', 'it need not be moved')],
   r'$u=300$ cm：$\dfrac{1}{v}=\dfrac{1}{4.5}-\dfrac{1}{300}$，$v=%s$ cm。像距比 4.5 cm 大 %s cm $=%s$ mm，所以鏡頭要移離感光元件。%s mm：把兩個倒數相加（得 $v<f$）；「不用移動」：誤以為 3.0 m 已算遠處，像仍在焦點上。' % (sf(v, 4), sf(v - f, 2), sf(dv, 2), sf(dw, 2)),
   r'$u=300$ cm: $\dfrac{1}{v}=\dfrac{1}{4.5}-\dfrac{1}{300}$, $v=%s$ cm. The image distance is %s cm $=%s$ mm larger than 4.5 cm, so the lens moves away from the sensor. %s mm: reciprocals added (giving $v<f$); ‘need not be moved’: 3.0 m wrongly treated as a distant object, so the image is taken to be still at the focus.' % (sf(v, 4), sf(v - f, 2), sf(dv, 2), sf(dw, 2)))

# m24 投影機
hs, hi, v = 2.4, 120, 600
m = hi / hs; u = v / m; f = flen(u, v); VALS += [(m, 50), (u, 12)]
mc(2, r'一部投影機把一張高 2.4 cm 的幻燈片在距鏡頭 6.0 m 的屏幕上投射成一個高 1.2 m 的清晰的像。鏡頭可看成一塊凸透鏡。它的焦距是多少？',
   r'A projector forms a sharp image 1.2 m tall of a slide 2.4 cm tall on a screen 6.0 m from the lens. The lens can be taken as a convex lens. What is its focal length?',
   cm(f), [cm(u), cm(flen(u, -v)), cm(f / 100)],
   r'$m=\dfrac{120}{2.4}=50$，$u=\dfrac{600}{50}=12$ cm；$\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{600}$，$f=%s$ cm。12 cm：誤以為 $f=u$；%s cm：把實像的 $v$ 取負值；%s cm：單位錯誤（以 m 計卻寫成 cm）。' % (nf(f), nf(flen(u, -v)), nf(f / 100)),
   r'$m=\dfrac{120}{2.4}=50$, $u=\dfrac{600}{50}=12$ cm; $\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{600}$, $f=%s$ cm. 12 cm: $f=u$ assumed; %s cm: $v$ of the real image taken as negative; %s cm: unit error (value in m written in cm).' % (nf(f), nf(flen(u, -v)), nf(f / 100)))

# m25
u, v = 6, -18
f = flen(u, v); VALS.append((f, 9))
mc(2, r'一個物體放在一塊透鏡前 6 cm 處，所成的正立虛像與物體在透鏡同一邊，距透鏡 18 cm。下列哪一項正確？',
   r'An object is placed 6 cm in front of a lens. The upright virtual image formed is on the same side as the object, 18 cm from the lens. Which of the following is correct?',
   ('凸透鏡，焦距 9 cm', 'convex lens, focal length 9 cm'),
   [('凸透鏡，焦距 4.5 cm', 'convex lens, focal length 4.5 cm'), ('凹透鏡，焦距 9 cm', 'concave lens, focal length 9 cm'),
    ('凹透鏡，焦距 4.5 cm', 'concave lens, focal length 4.5 cm')],
   r'虛像 $v=-18$ cm：$\dfrac{1}{f}=\dfrac{1}{6}-\dfrac{1}{18}=\dfrac{2}{18}$，$f=+9$ cm，正值表示凸透鏡。4.5 cm：把 $v$ 當作 $+18$ cm；凹透鏡的虛像比物體更近透鏡，不會在 18 cm 處。',
   r'Virtual image, $v=-18$ cm: $\dfrac{1}{f}=\dfrac{1}{6}-\dfrac{1}{18}=\dfrac{2}{18}$, $f=+9$ cm; positive, so it is a convex lens. 4.5 cm: $v$ taken as $+18$ cm; a concave lens gives a virtual image nearer the lens than the object, not at 18 cm.')

# m26
u, m = 30, 0.5
v = -m * u; f = flen(u, v); VALS.append((f, -30))
mc(2, r'一個物體放在一塊凹透鏡前 30 cm 處，所成的像高是物高的一半。按「實正虛負」，透鏡的焦距是多少？',
   r'An object is placed 30 cm in front of a concave lens. The image is half as tall as the object. Using the real-is-positive convention, what is the focal length of the lens?',
   cm(f), [cm(-flen(u, -v)), cm(flen(u, -v)), cm(-f)],
   r'$v=-0.5\times30=-15$ cm；$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-15}=-\dfrac{1}{30}$，$f=-30$ cm。$\pm10$ cm：把 $v$ 當作 $+15$ cm；30 cm：漏了負號。',
   r'$v=-0.5\times30=-15$ cm; $\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-15}=-\dfrac{1}{30}$, $f=-30$ cm. $\pm10$ cm: $v$ taken as $+15$ cm; 30 cm: sign omitted.')

# m27
f, u = -28, 28
v = vimg(u, f); VALS.append((v, -14))
mc(2, r'一個物體放在一塊焦距為 28 cm 的凹透鏡前 28 cm 處。按「實正虛負」，像距是多少？',
   r'An object is placed 28 cm in front of a concave lens of focal length 28 cm. Using the real-is-positive convention, what is the image distance?',
   (cm(v), cm(v)), [(cm(-28), cm(-28)), (cm(14), cm(14)), ('不能成像（像在無限遠處）', 'no image (the image is at infinity)')],
   r'$\dfrac{1}{v}=-\dfrac{1}{28}-\dfrac{1}{28}=-\dfrac{1}{14}$，$v=-14$ cm。「無限遠」：誤把凹透鏡當作凸透鏡（物體在凸透鏡焦點上才不成像）；$+14$ cm：符號錯誤；$-28$ cm：誤以為像在焦點上。',
   r'$\dfrac{1}{v}=-\dfrac{1}{28}-\dfrac{1}{28}=-\dfrac{1}{14}$, $v=-14$ cm. "At infinity": the concave lens treated as a convex lens (only an object at the focus of a convex lens gives no image); $+14$ cm: wrong sign; $-28$ cm: the image wrongly assumed to be at the focus.')

# m28
f, v = 6.0, -25
u = uobj(v, f); m = -v / u; VALS.append((m, 1 + 25 / 6))
mc(2, r'一名鐘錶匠用焦距為 6.0 cm 的凸透鏡觀看零件，看到的虛像在透鏡前 25 cm 處。像的放大率是多少？',
   r'A watchmaker views a small part through a convex lens of focal length 6.0 cm. The virtual image is 25 cm in front of the lens. What is the magnification of the image?',
   sf(m), [sf(25 / 6.0), sf(25 / 6.0 - 1), sf(u / 25)],
   r'$v=-25$ cm：$\dfrac{1}{u}=\dfrac{1}{6.0}+\dfrac{1}{25}$，$u=%s$ cm；$m=\dfrac{25}{%s}=%s$。%s：誤用 $\dfrac{|v|}{f}$；%s：誤用實像的關係 $\dfrac{v-f}{f}$；%s：把 $\dfrac{u}{v}$ 當作放大率。' % (sf(u), sf(u), sf(m), sf(25 / 6.0), sf(25 / 6.0 - 1), sf(u / 25)),
   r'$v=-25$ cm: $\dfrac{1}{u}=\dfrac{1}{6.0}+\dfrac{1}{25}$, $u=%s$ cm; $m=\dfrac{25}{%s}=%s$. %s: $\dfrac{|v|}{f}$ used; %s: the real-image relation $\dfrac{v-f}{f}$ used; %s: $\dfrac{u}{v}$ taken as the magnification.' % (sf(u), sf(u), sf(m), sf(25 / 6.0), sf(25 / 6.0 - 1), sf(u / 25)))

# m29
f, u = -14, 10
v = vimg(u, f); w = vimg(u, 14)
mc(2, r'一個物體放在一塊焦距為 14 cm 的凹透鏡前 10 cm 處。下列哪一項正確描述所成的像？',
   r'An object is placed 10 cm in front of a concave lens of focal length 14 cm. Which of the following correctly describes the image?',
   ('正立、虛像，距透鏡 %s cm' % sf(-v), 'upright, virtual, %s cm from the lens' % sf(-v)),
   [('正立、虛像，距透鏡 %s cm' % nf(-w), 'upright, virtual, %s cm from the lens' % nf(-w)),
    ('倒立、實像，距透鏡 %s cm' % sf(-v), 'inverted, real, %s cm from the lens' % sf(-v)),
    ('倒立、實像，距透鏡 %s cm' % nf(-w), 'inverted, real, %s cm from the lens' % nf(-w))],
   r'$\dfrac{1}{v}=-\dfrac{1}{14}-\dfrac{1}{10}=-\dfrac{24}{140}$，$v=%s$ cm，虛像（正立、縮小）。%s cm：把凹透鏡的焦距當作 $+14$ cm。凹透鏡對實物不會成實像。' % (sf(v), nf(-w)),
   r'$\dfrac{1}{v}=-\dfrac{1}{14}-\dfrac{1}{10}=-\dfrac{24}{140}$, $v=%s$ cm: a virtual image (upright, diminished). %s cm: the focal length of the concave lens taken as $+14$ cm. A concave lens never forms a real image of a real object.' % (sf(v), nf(-w)))

# m30
u, m = 21, 2
v = m * u; f = flen(u, v); VALS.append((f, 14))
mc(2, r'一個物體放在一塊凸透鏡前 21 cm 處，在屏幕上形成一個倒立的像，像高是物高的 2 倍。透鏡的焦距是多少？',
   r'An object is placed 21 cm in front of a convex lens and forms an inverted image on a screen. The image is twice as tall as the object. What is the focal length of the lens?',
   cm(f), [cm(flen(u, -v)), cm(u / 3), cm(u / 2)],
   r'$v=2\times21=42$ cm（實像）；$\dfrac{1}{f}=\dfrac{1}{21}+\dfrac{1}{42}=\dfrac{3}{42}$，$f=14$ cm。42 cm：把 $v$ 取負值；7 cm 和 10.5 cm：誤以為 $f=\dfrac{u}{3}$ 或 $\dfrac{u}{2}$。',
   r'$v=2\times21=42$ cm (real image); $\dfrac{1}{f}=\dfrac{1}{21}+\dfrac{1}{42}=\dfrac{3}{42}$, $f=14$ cm. 42 cm: $v$ taken as negative; 7 cm and 10.5 cm: $f=\dfrac{u}{3}$ or $\dfrac{u}{2}$ assumed.')

# m31 難：最短距離 4f
f = 12
for Dt in (48, 54, 64):
    assert Dt * Dt - 4 * f * Dt >= 0
assert 40 * 40 - 4 * f * 40 < 0
mc(3, r'用一塊焦距為 12 cm 的凸透鏡把一個物體成像在屏幕上。若物體與屏幕的距離是下列哪一個數值，無論透鏡放在兩者之間哪裏，屏幕上都不能得到清晰的像？',
   r'A convex lens of focal length 12 cm is used to form an image of an object on a screen. For which of the following object-to-screen distances is it impossible to obtain a sharp image on the screen, wherever the lens is placed between them?',
   '40 cm', ['48 cm', '54 cm', '64 cm'],
   r'設物體與屏幕相距 $D$：$\dfrac{1}{u}+\dfrac{1}{D-u}=\dfrac{1}{12}$，即 $u^2-Du+12D=0$。有實數解須 $D^2-48D\ge0$，即 $D\ge4f=48$ cm。所以 40 cm 不可能；48 cm 時 $u=v=24$ cm；54 cm 和 64 cm 各有兩個位置。',
   r'Let the object-to-screen distance be $D$: $\dfrac{1}{u}+\dfrac{1}{D-u}=\dfrac{1}{12}$, i.e. $u^2-Du+12D=0$. Real solutions need $D^2-48D\ge0$, i.e. $D\ge4f=48$ cm. So 40 cm is impossible; at 48 cm, $u=v=24$ cm; 54 cm and 64 cm each give two positions.')

# m32 手機鏡頭（mm）
f, u = 4.0, 500
v = vimg(u, f)
mc(2, r'一部手機的鏡頭可看成一塊焦距為 4.0 mm 的凸透鏡。用它拍攝距鏡頭 50 cm 的一本書時，鏡頭與感光元件的距離應是多少？',
   r'The camera lens of a mobile phone can be taken as a convex lens of focal length 4.0 mm. When it photographs a book 50 cm from the lens, what should the distance between the lens and the sensor be?',
   sf(v) + ' mm', [sf(1 / (1 / f + 1 / u)) + ' mm', '4.00 mm', sf(vimg(50, f)) + ' mm'],
   r'$u=50$ cm $=500$ mm：$\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{500}$，$v=%s$ mm。%s mm：把兩個倒數相加；4.00 mm：誤以為像一定在焦點上（只適用於很遠的物體）；%s mm：把 50 cm 當作 50 mm。' % (sf(v), sf(1 / (1 / f + 1 / u)), sf(vimg(50, f))),
   r'$u=50$ cm $=500$ mm: $\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{500}$, $v=%s$ mm. %s mm: reciprocals added; 4.00 mm: the image wrongly assumed to be at the focus (true only for very distant objects); %s mm: 50 cm taken as 50 mm.' % (sf(v), sf(1 / (1 / f + 1 / u)), sf(vimg(50, f))))

# m33 樹的像高
f, u, H = 4.0, 24, 15
v = vimg(u, f); hi = H * v / u; VALS += [(v, 4.8), (hi, 3.0)]
v2 = 1 / (1 / f + 1 / u); h2 = H * v2 / u
hF = H * f / u; hW = H * v / f
mc(2, r'一部照相機的鏡頭可看成一塊焦距為 4.0 cm 的凸透鏡。它拍攝一個距鏡頭 24 cm、高 15 cm 的玩偶。玩偶在感光元件上的像高是多少？',
   r'The lens of a camera can be taken as a convex lens of focal length 4.0 cm. It photographs a doll 15 cm tall and 24 cm from the lens. What is the height of the image of the doll on the sensor?',
   sf(hi, 2) + ' cm', [sf(h2, 2) + ' cm', sf(hF, 2) + ' cm', sf(hW, 2) + ' cm'],
   r'$\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{24}=\dfrac{5}{24}$，$v=4.8$ cm；$m=\dfrac{v}{u}=\dfrac{4.8}{24}=0.2$，像高 $=0.2\times15=3.0$ cm。%s cm：把兩個倒數相加（即把實像的 $v$ 當作負值）；%s cm：誤以為像一定在焦點上（$v=f$，只適用於很遠的物體）；%s cm：誤用 $\dfrac{v}{f}$ 作放大率。' % (sf(h2, 2), sf(hF, 2), sf(hW, 2)),
   r'$\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{24}=\dfrac{5}{24}$, $v=4.8$ cm; $m=\dfrac{v}{u}=\dfrac{4.8}{24}=0.2$, image height $=0.2\times15=3.0$ cm. %s cm: reciprocals added (i.e. $v$ of the real image taken as negative); %s cm: the image wrongly assumed to be at the focus ($v=f$, true only for very distant objects); %s cm: $\dfrac{v}{f}$ used as the magnification.' % (sf(h2, 2), sf(hF, 2), sf(hW, 2)))
assert len({sf(hi, 2), sf(h2, 2), sf(hF, 2), sf(hW, 2)}) == 4

# m34 數據表找錯
f = 15
us = [20, 25, 45, 60]
vs = [vimg(x, f) for x in us]
bad = 'ABCD'.index(LET.pop())
vs_show = list(vs)
vs_show[bad] = {0: 50, 1: 30, 2: 25, 3: 18}[bad]   # 整齊而保持 v 隨 u 遞減，不易一眼看出
names = ['P', 'Q', 'R', 'S']
for i in range(4):
    if i != bad:
        assert abs(vs[i] - float(nf(vs[i]))) < 1e-9
assert all(vs_show[i] > vs_show[i + 1] for i in range(3)) and abs(vs_show[bad] - vs[bad]) > 1
rows_zh = [['組別'] + names, ['$u$ / cm'] + [nf(x) for x in us], ['$v$ / cm'] + [nf(x) for x in vs_show]]
rows_en = [['Set'] + names, ['$u$ / cm'] + [nf(x) for x in us], ['$v$ / cm'] + [nf(x) for x in vs_show]]
mcs(2, r'一名學生用一塊焦距為 15 cm 的凸透鏡做實驗，記錄了四組物距 $u$ 和像距 $v$（都是實像），如下表所示。其中一組數據記錄錯誤。是哪一組？',
    r'A student does an experiment with a convex lens of focal length 15 cm and records four sets of object distance $u$ and image distance $v$ (all real images), as shown in the table. One set was recorded wrongly. Which set is it?',
    names, bad,
    r'用 $v=\dfrac{uf}{u-f}$ 逐組驗算：$u=20$ cm 時 $v=60$ cm；$u=25$ cm 時 $v=37.5$ cm；$u=45$ cm 時 $v=22.5$ cm；$u=60$ cm 時 $v=20$ cm。組別 %s 記錄的 %s cm 與計算值不符。（只看 $v$ 隨 $u$ 增大而減小並不足夠，必須逐組代入透鏡公式驗算。）' % (names[bad], nf(vs_show[bad])),
    r'Check each set with $v=\dfrac{uf}{u-f}$: $u=20$ cm gives $v=60$ cm; $u=25$ cm gives $v=37.5$ cm; $u=45$ cm gives $v=22.5$ cm; $u=60$ cm gives $v=20$ cm. The recorded %s cm of set %s does not agree with the calculated value. (Checking only that $v$ decreases as $u$ increases is not enough; each set must be checked with the lens formula.)' % (nf(vs_show[bad]), names[bad]),
    fig_zh=tab(rows_zh, '|c|c|c|c|c|'), fig_en=tab(rows_en, '|c|c|c|c|c|'))

# m35
u, m = 8, 2.5
v = -m * u; f = flen(u, v); VALS.append((f, 40 / 3))
mc(2, r'一塊凸透鏡把放在透鏡前 8 cm 處的物體成一個正立的像，像高是物高的 2.5 倍。透鏡的焦距是多少？',
   r'A convex lens forms an upright image of an object placed 8 cm in front of it. The image is 2.5 times as tall as the object. What is the focal length of the lens?',
   cm(f), [cm(flen(u, -v)), cm(-v), cm(-f)],
   r'正立的像是虛像，$v=-2.5\times8=-20$ cm；$\dfrac{1}{f}=\dfrac{1}{8}-\dfrac{1}{20}=\dfrac{3}{40}$，$f=%s$ cm。%s cm：把 $v$ 取正值；20 cm 是像距；$-%s$ cm：凸透鏡的焦距是正值。' % (nf(f), nf(flen(u, -v)), nf(f)),
   r'An upright image is virtual, $v=-2.5\times8=-20$ cm; $\dfrac{1}{f}=\dfrac{1}{8}-\dfrac{1}{20}=\dfrac{3}{40}$, $f=%s$ cm. %s cm: $v$ taken as positive; 20 cm is the image distance; $-%s$ cm: a convex lens has a positive focal length.' % (nf(f), nf(flen(u, -v)), nf(f)))

# m36 難：凹透鏡可能的像距
f = -20
uu = uobj(-8, f); VALS.append((uu, 40 / 3))
mc(3, r'一個實物放在一塊焦距為 20 cm 的凹透鏡前。按「實正虛負」，下列哪一個可能是像距 $v$？',
   r'A real object is placed in front of a concave lens of focal length 20 cm. Using the real-is-positive convention, which of the following could be the image distance $v$?',
   cm(-8), [cm(-25), cm(15), cm(-30)],
   r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{u}$，右邊必定是負數而且比 $-\dfrac{1}{20}$ 更負，所以 $v$ 是負值，且 $|v|<20$ cm（虛像總在透鏡與焦點之間）。只有 $-8$ cm 符合（對應 $u=%s$ cm）。$+15$ cm 是實像，不可能；$-25$ cm 和 $-30$ cm 超出焦距。' % nf(uu),
   r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{u}$; the right-hand side is always negative and more negative than $-\dfrac{1}{20}$, so $v$ is negative with $|v|<20$ cm (the virtual image always lies between the lens and the focus). Only $-8$ cm fits (for $u=%s$ cm). $+15$ cm would be a real image, impossible; $-25$ cm and $-30$ cm lie beyond the focal length.' % nf(uu))

# m37 凹透鏡像高
f, u, h = -18, 36, 9.0
v = vimg(u, f); m = -v / u; VALS.append((v, -12))
mc(2, r'一個高 9.0 cm 的物體放在一塊焦距為 18 cm 的凹透鏡前 36 cm 處。像高是多少？',
   r'An object of height 9.0 cm is placed 36 cm in front of a concave lens of focal length 18 cm. What is the height of the image?',
   sf(h * m, 2) + ' cm', [sf(h * 18 / u, 2) + ' cm', sf(h, 2) + ' cm', sf(h / m, 2) + ' cm'],
   r'$\dfrac{1}{v}=-\dfrac{1}{18}-\dfrac{1}{36}=-\dfrac{3}{36}$，$v=-12$ cm；$m=\dfrac{12}{36}=\dfrac{1}{3}$，像高 $=3.0$ cm。4.5 cm：誤用 $\dfrac{f}{u}$；9.0 cm：誤以為物體在 $2|f|$ 時像與物體同樣大小（只適用於凸透鏡）；27 cm：把 $m$ 倒轉。',
   r'$\dfrac{1}{v}=-\dfrac{1}{18}-\dfrac{1}{36}=-\dfrac{3}{36}$, $v=-12$ cm; $m=\dfrac{12}{36}=\dfrac{1}{3}$, image height $=3.0$ cm. 4.5 cm: $\dfrac{f}{u}$ used; 9.0 cm: an object at $2|f|$ wrongly assumed to give a same-size image (true only for a convex lens); 27 cm: $m$ inverted.')

# m38
u, m = 16, 1.5
v = -m * u; f = flen(u, v); VALS.append((f, 48))
mc(2, r'一個物體放在一塊透鏡前 16 cm 處，形成一個正立的像，像高是物高的 1.5 倍。按「實正虛負」，透鏡的焦距是多少？',
   r'An object is placed 16 cm in front of a lens and forms an upright image 1.5 times as tall as the object. Using the real-is-positive convention, what is the focal length of the lens?',
   cm(f), [cm(flen(u, -v)), cm(-f), cm(-flen(u, -v))],
   r'正立而放大的像是凸透鏡所成的虛像：$v=-24$ cm。$\dfrac{1}{f}=\dfrac{1}{16}-\dfrac{1}{24}=\dfrac{1}{48}$，$f=+48$ cm。%s cm：把 $v$ 取正值；$-48$ cm：凹透鏡不會成放大的像。' % nf(flen(u, -v)),
   r'An upright, magnified image is a virtual image formed by a convex lens: $v=-24$ cm. $\dfrac{1}{f}=\dfrac{1}{16}-\dfrac{1}{24}=\dfrac{1}{48}$, $f=+48$ cm. %s cm: $v$ taken as positive; $-48$ cm: a concave lens never forms a magnified image.' % nf(flen(u, -v)))

# m39 像高比
f = 20
mA, mB = vimg(60, f) / 60, vimg(30, f) / 30; VALS += [(mA, 0.5), (mB, 2)]
mc(2, r'一個物體放在一塊焦距為 20 cm 的凸透鏡前 60 cm 處，在屏幕上形成清晰的像。把物體移至透鏡前 30 cm 處，再移動屏幕得到清晰的像。新像的高度是原來像高的多少倍？',
   r'An object is placed 60 cm in front of a convex lens of focal length 20 cm and a sharp image is formed on a screen. The object is moved to 30 cm in front of the lens and the screen is moved to obtain a sharp image again. How many times the original image height is the new image height?',
   nf(mB / mA), [nf(60 / 30), nf(mA / mB), '1'],
   r'$u=60$ cm：$v=30$ cm，$m=0.5$；$u=30$ cm：$v=60$ cm，$m=2$。像高比 $=\dfrac{2}{0.5}=4$。2：誤以為像高與物距成反比；0.25：比例倒轉；1：誤以為像高不變。',
   r'$u=60$ cm: $v=30$ cm, $m=0.5$; $u=30$ cm: $v=60$ cm, $m=2$. Ratio of image heights $=\dfrac{2}{0.5}=4$. 2: image height wrongly taken as inversely proportional to the object distance; 0.25: ratio inverted; 1: no change assumed.')

# m40
f = 21
u = f * 4 / 3; v = 3 * u; VALS += [(u, 28), (v, 84)]
mc(2, r'用一塊焦距為 %s cm 的凸透鏡在屏幕上成像時，透鏡與屏幕的距離是透鏡與物體距離的 3 倍。物體與屏幕相距多少？' % nf(f),
   r'When a convex lens of focal length %s cm forms an image on a screen, the lens-to-screen distance is 3 times the lens-to-object distance. How far apart are the object and the screen?' % nf(f),
   cm(u + v), [cm(v - u), cm(v), cm(u)],
   r'$v=3u$：$\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{%s}$，$u=%s$ cm，$v=%s$ cm。物體在透鏡一邊、屏幕在另一邊，距離 $=u+v=%s$ cm。%s cm：誤用 $v-u$；%s cm 和 %s cm 分別只是 $v$ 和 $u$。' % (nf(f), nf(u), nf(v), nf(u + v), nf(v - u), nf(v), nf(u)),
   r'$v=3u$: $\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{%s}$, $u=%s$ cm, $v=%s$ cm. The object and the screen are on opposite sides of the lens, so the separation is $u+v=%s$ cm. %s cm: $v-u$ used; %s cm and %s cm are only $v$ and $u$.' % (nf(f), nf(u), nf(v), nf(u + v), nf(v - u), nf(v), nf(u)))

# m41 放大鏡
f, u = 4.0, 3.2
v = vimg(u, f); m = -v / u; VALS += [(v, -16), (m, 5)]
mc(2, r'一塊焦距為 4.0 cm 的凸透鏡放在一張郵票上方 3.2 cm 處。透過透鏡看到郵票的像，像的放大率是多少？',
   r'A convex lens of focal length 4.0 cm is held 3.2 cm above a stamp. The image of the stamp is seen through the lens. What is the magnification of the image?',
   sf(m, 2), [sf(1 / m, 2), sf(f / u, 3), sf(-v / f, 2)],
   r'$\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{3.2}=-\dfrac{1}{16}$，$v=-16$ cm；$m=\dfrac{16}{3.2}=5.0$。0.20：把 $m$ 倒轉；1.25：誤用 $\dfrac{f}{u}$；4.0：誤用 $\dfrac{|v|}{f}$。',
   r'$\dfrac{1}{v}=\dfrac{1}{4.0}-\dfrac{1}{3.2}=-\dfrac{1}{16}$, $v=-16$ cm; $m=\dfrac{16}{3.2}=5.0$. 0.20: $m$ inverted; 1.25: $\dfrac{f}{u}$ used; 4.0: $\dfrac{|v|}{f}$ used.')

# m42 凹透鏡求 u
f, v = -10, -6
u = uobj(v, f); VALS.append((u, 15))
mc(2, r'一塊焦距為 10 cm 的凹透鏡形成一個距透鏡 6.0 cm 的像。物體與透鏡相距多少？',
   r'A concave lens of focal length 10 cm forms an image 6.0 cm from the lens. How far is the object from the lens?',
   cm(u), [cm(uobj(v, -f)), cm(-u), sf(-v, 2) + ' cm'],
   r'凹透鏡成虛像：$v=-6.0$ cm，$f=-10$ cm。$\dfrac{1}{u}=\dfrac{1}{-10}-\dfrac{1}{-6}=\dfrac{4}{60}$，$u=15$ cm。3.75 cm：把凹透鏡的焦距當作 $+10$ cm；$-15$ cm：實物的物距是正值；6.0 cm 是像距。',
   r'A concave lens forms a virtual image: $v=-6.0$ cm, $f=-10$ cm. $\dfrac{1}{u}=\dfrac{1}{-10}-\dfrac{1}{-6}=\dfrac{4}{60}$, $u=15$ cm. 3.75 cm: focal length of the concave lens taken as $+10$ cm; $-15$ cm: the object distance of a real object is positive; 6.0 cm is the image distance.')
assert abs(uobj(-6, 10) - 3.75) < 1e-9

# m43
u, m = 18, 4
v = m * u; f = flen(u, v); VALS.append((f, 14.4))
mc(2, r'一個物體放在一塊凸透鏡前 18 cm 處，在屏幕上形成一個倒立的像，像高是物高的 4 倍。透鏡的焦距是多少？',
   r'An object is placed 18 cm in front of a convex lens and forms an inverted image on a screen 4 times as tall as the object. What is the focal length of the lens?',
   cm(f), [cm(flen(u, -v)), cm(u / m), cm(u + v)],
   r'$v=4\times18=72$ cm；$\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{72}=\dfrac{5}{72}$，$f=14.4$ cm。24 cm：把 $v$ 取負值；4.5 cm：誤用 $\dfrac{u}{m}$；90 cm：誤用 $u+v$。',
   r'$v=4\times18=72$ cm; $\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{72}=\dfrac{5}{72}$, $f=14.4$ cm. 24 cm: $v$ taken as negative; 4.5 cm: $\dfrac{u}{m}$ used; 90 cm: $u+v$ used.')

# m44 投影
f, u = 15, 15.5
v = vimg(u, f); VALS.append((v, 465))
w = 1 / (1 / f + 1 / u)
mc(2, r'一部電影放映機的鏡頭可看成一塊焦距為 15 cm 的凸透鏡。菲林放在鏡頭前 15.5 cm 處。屏幕應放在距鏡頭多遠，才可得到清晰的像？',
   r'The lens of a film projector can be taken as a convex lens of focal length 15 cm. The film is 15.5 cm in front of the lens. How far from the lens should the screen be placed to obtain a sharp image?',
   nf(v / 100) + ' m', [nf((u + v) / 100) + ' m', nf(f / 100) + ' m', sf(w / 100) + ' m'],
   r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{15.5}=\dfrac{0.5}{232.5}$，$v=465$ cm $=4.65$ m。4.81 m：誤用 $u+v$（那是菲林至屏幕的距離）；0.15 m：誤以為像在焦點上；%s m：把兩個倒數相加（即把實像的 $v$ 當作負值）。' % sf(w / 100),
   r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{15.5}=\dfrac{0.5}{232.5}$, $v=465$ cm $=4.65$ m. 4.81 m: $u+v$ used (the film-to-screen distance); 0.15 m: the image wrongly assumed to be at the focus; %s m: reciprocals added (i.e. $v$ of the real image taken as negative).' % sf(w / 100))

# m45 門鏡（凹透鏡）
f, u, H = -2.5, 150, 170
v = vimg(u, f); hi = H * (-v) / u
w = vimg(u, 2.5); hw = H * w / u
mc(2, r'大門上的防盜眼實際由多塊透鏡組成，這裏簡化為一塊焦距為 2.5 cm 的凹透鏡。一名高 170 cm 的訪客站在透鏡外 1.5 m 處。訪客的像高是多少？',
   r'The peephole viewer on a door actually consists of several lenses; here it is simplified as a single concave lens of focal length 2.5 cm. A visitor 170 cm tall stands 1.5 m outside the lens. What is the height of the image of the visitor?',
   sf(hi) + ' cm', [sf(hw) + ' cm', sf(-v) + ' cm', sf(H) + ' cm'],
   r'$u=150$ cm，$f=-2.5$ cm：$\dfrac{1}{v}=-\dfrac{1}{2.5}-\dfrac{1}{150}$，$v=%s$ cm；$m=\dfrac{|v|}{u}$，像高 $=170\times\dfrac{%s}{150}=%s$ cm。%s cm：把焦距當作 $+2.5$ cm；%s cm：把像距當作像高；%s cm：誤以為像與物體同樣大小。' % (sf(v, 4), sf(-v, 4), sf(hi), sf(hw), sf(-v), sf(H)),
   r'$u=150$ cm, $f=-2.5$ cm: $\dfrac{1}{v}=-\dfrac{1}{2.5}-\dfrac{1}{150}$, $v=%s$ cm; $m=\dfrac{|v|}{u}$, image height $=170\times\dfrac{%s}{150}=%s$ cm. %s cm: focal length taken as $+2.5$ cm; %s cm: the image distance taken as the image height; %s cm: the image wrongly assumed to be the same size as the object.' % (sf(v, 4), sf(-v, 4), sf(hi), sf(hw), sf(-v), sf(H)))
assert len({sf(hi), sf(hw), sf(-v), sf(H)}) == 4

# m46 難
D, m = 80, 3
u = D / (1 + m); v = m * u; f = flen(u, v); VALS += [(u, 20), (f, 15)]
uv = D / (m - 1); fv = flen(uv, -m * uv)
mc(3, r'一個物體與一塊屏幕相距 80 cm。把一塊凸透鏡放在兩者之間某處時，屏幕上出現清晰的像，像高是物高的 3 倍。透鏡的焦距是多少？',
   r'An object and a screen are 80 cm apart. When a convex lens is placed at a certain point between them, a sharp image 3 times as tall as the object appears on the screen. What is the focal length of the lens?',
   cm(f), [cm(u), cm(D / 3), cm(fv)],
   r'$u+v=80$，$v=3u$：$u=20$ cm，$v=60$ cm；$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$，$f=15$ cm。20 cm 是物距；%s cm：誤用 $\dfrac{80}{3}$；60 cm：誤當作虛像（$v=-3u$）計算。' % nf(D / 3),
   r'$u+v=80$ and $v=3u$: $u=20$ cm, $v=60$ cm; $\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$, $f=15$ cm. 20 cm is the object distance; %s cm: $\dfrac{80}{3}$ used; 60 cm: treated wrongly as a virtual image ($v=-3u$).' % nf(D / 3))
VALS.append((fv, 60))

# m47 難：第二位置放大率
D, u1 = 90, 18
v1 = D - u1; f = flen(u1, v1); u2 = v1; m2 = u1 / u2; VALS += [(f, 14.4), (vimg(u2, f), 18)]
mc(3, r'一個物體與一塊屏幕相距 90 cm，兩者固定不動。一塊凸透鏡放在距物體 18 cm 處時，屏幕上出現清晰的像。把透鏡移向屏幕，直至屏幕上再次出現清晰的像。在第二個位置，像的放大率是多少？',
   r'An object and a screen are 90 cm apart and fixed. A sharp image appears on the screen when a convex lens is placed 18 cm from the object. The lens is moved towards the screen until a sharp image appears again. What is the magnification of the image at the second position?',
   nf(m2), [nf(1 / m2), '1', '0.5'],
   r'第一位置 $u=18$ cm，$v=72$ cm（$f=14.4$ cm）。由於透鏡公式對 $u$ 和 $v$ 對稱，第二位置 $u=72$ cm，$v=18$ cm，$m=\dfrac{18}{72}=0.25$。4 是第一位置的放大率。',
   r'At the first position $u=18$ cm and $v=72$ cm ($f=14.4$ cm). Since the lens formula is symmetric in $u$ and $v$, at the second position $u=72$ cm and $v=18$ cm, so $m=\dfrac{18}{72}=0.25$. 4 is the magnification at the first position.')

# m48 難：兩個放大率
d = 8
f = d / (2 - 4 / 3); VALS.append((f, 12))
mc(3, r'一個物體放在一塊凸透鏡前，屏幕上形成一個實像，放大率為 3。把物體沿主軸移離透鏡 8.0 cm，再移動屏幕，得到放大率為 1 的實像。透鏡的焦距是多少？',
   r'An object in front of a convex lens forms a real image of magnification 3 on a screen. The object is moved 8.0 cm farther from the lens along the principal axis, and the screen is moved to give a real image of magnification 1. What is the focal length of the lens?',
   cm(f), [sf(d, 2) + ' cm', cm(3 * d), sf(d * 3 / 4, 2) + ' cm'],
   r'實像 $v=mu$，代入透鏡公式得 $u=f\left(1+\dfrac{1}{m}\right)$。$m=3$：$u_1=\dfrac{4f}{3}$；$m=1$：$u_2=2f$。$u_2-u_1=\dfrac{2f}{3}=8.0$，$f=12$ cm。8.0 cm：誤以為 $u_2-u_1=f$；24 cm：誤用 $\dfrac{f}{3}$；6.0 cm：誤用 $\dfrac{4f}{3}$。',
   r'For a real image $v=mu$; the lens formula gives $u=f\left(1+\dfrac{1}{m}\right)$. $m=3$: $u_1=\dfrac{4f}{3}$; $m=1$: $u_2=2f$. $u_2-u_1=\dfrac{2f}{3}=8.0$, so $f=12$ cm. 8.0 cm: $u_2-u_1=f$ assumed; 24 cm: $\dfrac{f}{3}$ used; 6.0 cm: $\dfrac{4f}{3}$ used.')

# m49 難：凹透鏡像的移動
f = -15
va, vb = vimg(30, f), vimg(10, f); VALS += [(va, -10), (vb, -6)]
mc(3, r'一個物體沿主軸由一塊焦距為 15 cm 的凹透鏡前 30 cm 處移至 10 cm 處。在這過程中，物體的像',
   r'An object is moved along the principal axis from 30 cm to 10 cm in front of a concave lens of focal length 15 cm. During this process, the image of the object',
   ('移近透鏡 4.0 cm，並且變大', 'moves 4.0 cm towards the lens and becomes larger'),
   [('遠離透鏡 4.0 cm，並且變大', 'moves 4.0 cm away from the lens and becomes larger'),
    ('移近透鏡 4.0 cm，並且變小', 'moves 4.0 cm towards the lens and becomes smaller'),
    ('移近透鏡 20 cm，並且變大', 'moves 20 cm towards the lens and becomes larger')],
   r'$u=30$ cm：$\dfrac{1}{v}=-\dfrac{1}{15}-\dfrac{1}{30}$，$v=-10$ cm，$m=\dfrac{1}{3}$；$u=10$ cm：$v=-6.0$ cm，$m=0.6$。像由距透鏡 10 cm 移至 6.0 cm，即移近透鏡 4.0 cm，並且變大。20 cm 是物體移動的距離。',
   r'$u=30$ cm: $\dfrac{1}{v}=-\dfrac{1}{15}-\dfrac{1}{30}$, $v=-10$ cm, $m=\dfrac{1}{3}$; $u=10$ cm: $v=-6.0$ cm, $m=0.6$. The image moves from 10 cm to 6.0 cm from the lens, i.e. 4.0 cm towards the lens, and becomes larger. 20 cm is the distance moved by the object.')

# m50 難：判斷題（凸透鏡虛像）
mcs(3, r'一塊凸透鏡形成一個物體的虛像。下列哪些必定正確？\\(1) 像與透鏡的距離大於物體與透鏡的距離。\\(2) 像的放大率大於 1。\\(3) 像與透鏡的距離大於焦距。',
    r'A convex lens forms a virtual image of an object. Which of the following must be correct?\\(1) The image is farther from the lens than the object is.\\(2) The magnification of the image is greater than 1.\\(3) The image is farther from the lens than the focal length.',
    [st('12'), st('13'), st('23'), st('123')], 0,
    r'虛像 $v<0$：$\dfrac{1}{|v|}=\dfrac{1}{u}-\dfrac{1}{f}<\dfrac{1}{u}$，所以 $|v|>u$，(1) 正確；$m=\dfrac{|v|}{u}>1$，(2) 正確。$|v|=\dfrac{uf}{f-u}$，只有 $u>\dfrac{f}{2}$ 時才大於 $f$；例如 $f=20$ cm，$u=5$ cm 時 $|v|=6.67$ cm $<f$，所以 (3) 不一定正確。',
    r'Virtual image, $v<0$: $\dfrac{1}{|v|}=\dfrac{1}{u}-\dfrac{1}{f}<\dfrac{1}{u}$, so $|v|>u$ and (1) is correct; $m=\dfrac{|v|}{u}>1$, so (2) is correct. $|v|=\dfrac{uf}{f-u}$ exceeds $f$ only when $u>\dfrac{f}{2}$; e.g. $f=20$ cm, $u=5$ cm gives $|v|=6.67$ cm $<f$, so (3) need not be correct.')
assert abs(-vimg(5, 20) - 20 / 3) < 1e-9

# =====================================================================
# SQ（易 9、中 15、難 6）
# =====================================================================
# SQ1 易：蠟燭、光具座
f, u, h = 20, 36, 4.0
v = vimg(u, f); m = v / u; VALS += [(v, 45), (m, 1.25), (m * h, 5.0)]
sq(1, r'如圖所示，一支高 4.0 cm 的蠟燭放在一塊焦距為 %s cm 的凸透鏡 L 前 %s cm 處。移動透鏡另一邊的屏幕，直至屏幕上出現清晰的像。' % (nf(f), nf(u)),
   r'As shown in the figure, a candle 4.0 cm tall is placed %s cm in front of a convex lens L of focal length %s cm. A screen on the other side of the lens is moved until a sharp image appears on it.' % (nf(u), nf(f)),
   [P(2, 3, r'求透鏡與屏幕的距離。', r'Find the distance between the lens and the screen.',
      r'$\dfrac{1}{%s}+\dfrac{1}{v}=\dfrac{1}{%s}$ \quad 1M\\$v=%s$ cm \quad 1A' % (nf(u), nf(f), nf(v)),
      r'$\dfrac{1}{%s}+\dfrac{1}{v}=\dfrac{1}{%s}$ \quad 1M\\$v=%s$ cm \quad 1A' % (nf(u), nf(f), nf(v)), '1M+1A'),
    P(2, 3, r'求像的放大率及像高。', r'Find the magnification and the height of the image.',
      r'$m=\dfrac{v}{u}=\dfrac{%s}{%s}=%s$ \quad 1A\\像高 $=%s\times4.0=%s$ cm \quad 1A' % (nf(v), nf(u), nf(m), nf(m), sf(m * h, 2)),
      r'$m=\dfrac{v}{u}=\dfrac{%s}{%s}=%s$ \quad 1A\\Image height $=%s\times4.0=%s$ cm \quad 1A' % (nf(v), nf(u), nf(m), nf(m), sf(m * h, 2)), '1A+1A'),
    P(2, 2, r'寫出像的兩個特點（除大小外）。', r'State two characteristics of the image (other than its size).',
      r'實像 \quad 1\\倒立 \quad 1', r'Real \quad 1\\Inverted \quad 1', '1+1')],
   **figs(bench, xo=-3.6, ho=1.1, olab=None, ocandle=True, scr=4.6, dims=[(-3.6, 0, -2.0, '%s cm' % nf(u)), (0, 4.6, -2.0, '?')], F=[]))

# SQ2 易：放大鏡
f, u, h = 10, 6.0, 2.4
v = vimg(u, f); m = -v / u; VALS += [(v, -15), (m, 2.5)]
sq(1, r'一名學生用一塊焦距為 10 cm 的凸透鏡作放大鏡，觀看郵票上一個高 2.4 mm 的字。如圖所示，郵票放在透鏡前 6.0 cm 處。' + SGN_ZH,
   r'A student uses a convex lens of focal length 10 cm as a magnifying glass to look at a letter 2.4 mm tall on a stamp. As shown in the figure, the stamp is 6.0 cm in front of the lens.' + SGN_EN,
   [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
      r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{10}$ \quad 1M\\$v=-15$ cm \quad 1A',
      r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{10}$ \quad 1M\\$v=-15$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'(a) 的答案中的負號有甚麼意義？', r'What does the negative sign in the answer to (a) mean?',
      r'像是虛像，與郵票在透鏡同一邊 \quad 1', r'The image is virtual and on the same side of the lens as the stamp \quad 1', '1'),
    P(2, 3, r'求學生看到的字的像高。', r'Find the height of the image of the letter seen by the student.',
      r'$m=\dfrac{15}{6.0}=2.5$ \quad 1M\\像高 $=2.5\times2.4=6.0$ mm \quad 1A',
      r'$m=\dfrac{15}{6.0}=2.5$ \quad 1M\\Image height $=2.5\times2.4=6.0$ mm \quad 1A', '1M+1A')],
   **figs(lambda L: magnifier(L, LAB[L]['stamp'], ulab='6.0 cm')))

# SQ3 易：凹透鏡
f, u, h = -20, 60, 8.0
v = vimg(u, f); m = -v / u; VALS += [(v, -15), (m, 0.25)]
sq(1, r'如圖所示，一個高 8.0 cm 的物體 O 放在一塊焦距為 20 cm 的凹透鏡 L 前 60 cm 處。' + SGN_ZH,
   r'As shown in the figure, an object O 8.0 cm tall is placed 60 cm in front of a concave lens L of focal length 20 cm.' + SGN_EN,
   [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
      r'$\dfrac{1}{60}+\dfrac{1}{v}=\dfrac{1}{-20}$ \quad 1M\\$v=-15$ cm \quad 1A',
      r'$\dfrac{1}{60}+\dfrac{1}{v}=\dfrac{1}{-20}$ \quad 1M\\$v=-15$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求像高。', r'Find the height of the image.',
      r'$m=\dfrac{15}{60}=0.25$ \quad 1M\\像高 $=0.25\times8.0=2.0$ cm \quad 1A',
      r'$m=\dfrac{15}{60}=0.25$ \quad 1M\\Image height $=0.25\times8.0=2.0$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'一名學生想用屏幕接收這個像。解釋為何他不會成功。', r'A student wants to catch this image on a screen. Explain why he will not succeed.',
      r'$v$ 為負值，像是虛像（沒有光線真正會聚在像的位置），不能在屏幕上形成 \quad 1',
      r'$v$ is negative, so the image is virtual (light does not actually converge there) and cannot be formed on a screen \quad 1', '1')],
   **figs(bench, kind='concave', xo=-4.2, ho=1.1, olab='O', dims=[(-4.2, 0, -2.0, '60 cm')], x1=2.0))

# SQ4 易：由 u、v 求 f
u, v = 28, 21
f = flen(u, v); VALS += [(f, 12), (v / u, 0.75)]
sq(1, r'在一個光具座實驗中，一個物體放在一塊凸透鏡前 28 cm 處，屏幕放在透鏡另一邊 21 cm 處時得到清晰的像，如圖所示。',
   r'In an optical bench experiment, an object is placed 28 cm in front of a convex lens. A sharp image is obtained when the screen is 21 cm from the lens on the other side, as shown in the figure.',
   [P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{28}+\dfrac{1}{21}$ \quad 1M\\$f=12$ cm \quad 1A',
      r'$\dfrac{1}{f}=\dfrac{1}{28}+\dfrac{1}{21}$ \quad 1M\\$f=12$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{21}{28}=0.75$ \quad 1A', r'$m=\dfrac{21}{28}=0.75$ \quad 1A', '1A'),
    P(2, 3, r'把物體移至距透鏡 12 cm 處。用透鏡公式說明屏幕上能否得到清晰的像。',
      r'The object is moved to 12 cm from the lens. Use the lens formula to explain whether a sharp image can be obtained on the screen.',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{12}=0$，$v$ 趨向無限大 \quad 1\\折射光線互相平行，不會在屏幕上成像 \quad 1',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{12}=0$, so $v$ tends to infinity \quad 1\\The refracted rays are parallel and no image is formed on the screen \quad 1', '1+1')],
   **figs(bench, xo=-4.0, ho=1.1, olab='O', scr=3.0, dims=[(-4.0, 0, -2.0, '28 cm'), (0, 3.0, -2.0, '21 cm')]))

# SQ5 易：照相機
f, u = 3.5, 140
v = vimg(u, f)
sq(1, r'一部簡單照相機的鏡頭可看成一塊焦距為 3.5 cm 的凸透鏡。鏡頭可前後移動，令感光元件上的像清晰。照相機拍攝一個距鏡頭 1.4 m 的花瓶，如圖所示。',
   r'The lens of a simple camera can be taken as a convex lens of focal length 3.5 cm. The lens can be moved forwards or backwards to give a sharp image on the sensor. The camera photographs a vase 1.4 m from the lens, as shown in the figure.',
   [P(2, 3, r'求鏡頭與感光元件的距離。', r'Find the distance between the lens and the sensor.',
      r'$\dfrac{1}{140}+\dfrac{1}{v}=\dfrac{1}{3.5}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v),
      r'$\dfrac{1}{140}+\dfrac{1}{v}=\dfrac{1}{3.5}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v), '1M+1A'),
    P(2, 3, r'照相機之前拍攝遠處的山，當時鏡頭與感光元件相距 3.5 cm。由拍山改為拍花瓶時，鏡頭應移近還是移離感光元件？移動多少？',
      r'The camera was earlier used to photograph a distant mountain, when the lens was 3.5 cm from the sensor. When it changes from photographing the mountain to the vase, should the lens be moved towards or away from the sensor? By how much?',
      r'移離感光元件 \quad 1\\移動 $%s-3.5\approx%s$ cm（約 %s mm）\quad 1A' % (sf(v), sf(v - f, 2), sf((v - f) * 10, 2)),
      r'Away from the sensor \quad 1\\By $%s-3.5\approx%s$ cm (about %s mm) \quad 1A' % (sf(v), sf(v - f, 2), sf((v - f) * 10, 2)), '1+1A')],
   **figs(lambda L: camera(L, LAB[L]['vase'], '1.4 m', None)))

# SQ6 易：凹透鏡符號錯誤
f, u = -16, 24
v = vimg(u, f); m = -v / u; VALS += [(v, -9.6), (m, 0.4), (vimg(u, 16), 48)]
sq(1, r'一個物體放在一塊焦距為 16 cm 的凹透鏡前 24 cm 處。一名學生寫下 $\dfrac{1}{24}+\dfrac{1}{v}=\dfrac{1}{16}$，得出 $v=48$ cm，並說「像是實像，在透鏡另一邊 48 cm 處」。',
   r'An object is placed 24 cm in front of a concave lens of focal length 16 cm. A student writes $\dfrac{1}{24}+\dfrac{1}{v}=\dfrac{1}{16}$, obtains $v=48$ cm and says "the image is real, 48 cm from the lens on the other side".',
   [P(1, 2, r'不用計算，說明為何學生的結論必定錯誤。', r'Without calculation, explain why the student’s conclusion must be wrong.',
      r'凹透鏡對實物只會成虛像（正立、縮小），不會成實像 \quad 1',
      r'A concave lens forms only virtual (upright, diminished) images of real objects, never real images \quad 1', '1'),
    P(2, 3, r'求正確的像距 $v$（採用「實正虛負」）。', r'Find the correct image distance $v$ (real-is-positive convention).',
      r'$\dfrac{1}{24}+\dfrac{1}{v}=\dfrac{1}{-16}$ \quad 1M\\$v=-9.6$ cm \quad 1A',
      r'$\dfrac{1}{24}+\dfrac{1}{v}=\dfrac{1}{-16}$ \quad 1M\\$v=-9.6$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{9.6}{24}=0.4$ \quad 1A', r'$m=\dfrac{9.6}{24}=0.4$ \quad 1A', '1A')])

# SQ7 易：表格
f = 8
d7 = [(12, vimg(12, f)), (16, vimg(16, f)), (6, vimg(6, f))]
VALS += [(d7[0][1], 24), (d7[1][1], 16), (d7[2][1], -24)]
rz = [['$u$ / cm', '$v$ / cm', '實像／虛像', '放大率 $m$'], ['12', '(a)', '(a)', '(a)'], ['16', '(b)', '(b)', '(b)'], ['6', '(c)', '(c)', '(c)']]
re_ = [['$u$ / cm', '$v$ / cm', 'real / virtual', 'magnification $m$'], ['12', '(a)', '(a)', '(a)'], ['16', '(b)', '(b)', '(b)'], ['6', '(c)', '(c)', '(c)']]
sq(1, r'一個物體先後放在一塊焦距為 8 cm 的凸透鏡前三個不同的位置。完成下表各行的空格（$v$ 採用「實正虛負」）。',
   r'An object is placed in turn at three different positions in front of a convex lens of focal length 8 cm. Complete the blanks in each row of the table ($v$ in the real-is-positive convention).',
   [P(2, 3, r'完成 $u=12$ cm 一行。', r'Complete the row for $u=12$ cm.',
      r'$\dfrac{1}{v}=\dfrac{1}{8}-\dfrac{1}{12}$，$v=24$ cm \quad 1A\\實像，$m=2$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{8}-\dfrac{1}{12}$, $v=24$ cm \quad 1A\\Real, $m=2$ \quad 1A', '1A+1A'),
    P(2, 3, r'完成 $u=16$ cm 一行。', r'Complete the row for $u=16$ cm.',
      r'$v=16$ cm \quad 1A\\實像，$m=1$ \quad 1A', r'$v=16$ cm \quad 1A\\Real, $m=1$ \quad 1A', '1A+1A'),
    P(2, 3, r'完成 $u=6$ cm 一行。', r'Complete the row for $u=6$ cm.',
      r'$\dfrac{1}{v}=\dfrac{1}{8}-\dfrac{1}{6}$，$v=-24$ cm \quad 1A\\虛像，$m=4$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{8}-\dfrac{1}{6}$, $v=-24$ cm \quad 1A\\Virtual, $m=4$ \quad 1A', '1A+1A')],
   fig_zh=tab(rz, '|c|c|c|c|'), fig_en=tab(re_, '|c|c|c|c|'))

# SQ8 易：玩具投影機
f, u, h = 6.0, 6.5, 3.0
v = vimg(u, f); m = v / u; VALS += [(v, 78), (m, 12)]
sq(1, r'圖中所示為一部玩具投影機。鏡頭 L 可看成一塊焦距為 6.0 cm 的凸透鏡，一張高 3.0 cm 的幻燈片放在 L 前 6.5 cm 處，在屏幕上形成清晰的像。',
   r'The figure shows a toy projector. The lens L can be taken as a convex lens of focal length 6.0 cm. A slide 3.0 cm tall is placed 6.5 cm in front of L and forms a sharp image on the screen.',
   [P(2, 3, r'求屏幕與 L 的距離。', r'Find the distance between the screen and L.',
      r'$\dfrac{1}{6.5}+\dfrac{1}{v}=\dfrac{1}{6.0}$ \quad 1M\\$v=78$ cm \quad 1A',
      r'$\dfrac{1}{6.5}+\dfrac{1}{v}=\dfrac{1}{6.0}$ \quad 1M\\$v=78$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求屏幕上像的高度。', r'Find the height of the image on the screen.',
      r'$m=\dfrac{78}{6.5}=12$ \quad 1M\\像高 $=12\times3.0=36$ cm \quad 1A',
      r'$m=\dfrac{78}{6.5}=12$ \quad 1M\\Image height $=12\times3.0=36$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'解釋為何幻燈片要倒轉放入投影機。', r'Explain why the slide is inserted upside down.',
      r'凸透鏡所成的實像是倒立的，幻燈片倒轉放入，屏幕上的像便是正立的 \quad 1',
      r'The real image formed by a convex lens is inverted, so an upside-down slide gives an upright picture on the screen \quad 1', '1')],
   **figs(projector, ulab='6.5 cm', vlab='?'))

# SQ9 易：虛像求 f
u, v = 9, -36
f = flen(u, v); VALS.append((f, 12))
sq(1, r'一個物體 O 放在一塊透鏡 L 前 9.0 cm 處。透過透鏡觀看，看見一個正立的像 I，I 與 O 在透鏡同一邊，距透鏡 36 cm，如圖所示。',
   r'An object O is placed 9.0 cm in front of a lens L. Looking through the lens, an upright image I is seen on the same side of the lens as O, 36 cm from the lens, as shown in the figure.',
   [P(2, 3, r'求 L 的焦距（採用「實正虛負」）。', r'Find the focal length of L (real-is-positive convention).',
      r'$\dfrac{1}{f}=\dfrac{1}{9.0}+\dfrac{1}{-36}$ \quad 1M\\$f=+12$ cm \quad 1A',
      r'$\dfrac{1}{f}=\dfrac{1}{9.0}+\dfrac{1}{-36}$ \quad 1M\\$f=+12$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'L 是凸透鏡還是凹透鏡？試加以說明。', r'Is L a convex lens or a concave lens? Explain.',
      r'凸透鏡：$f$ 為正值（或：像放大，凹透鏡的像必定縮小）\quad 1',
      r'Convex: $f$ is positive (or: the image is magnified, whereas a concave lens always gives a diminished image) \quad 1', '1'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{36}{9.0}=4$ \quad 1A', r'$m=\dfrac{36}{9.0}=4$ \quad 1A', '1A')],
   **figs(bench, kind='convex', xo=-1.4, ho=0.5, olab='O', xi=-4.4, hi=2.0, ilab='I', virt=True, lensl='L',
          dims=[(-1.4, 0, -1.9, '9.0 cm'), (-4.4, 0, -2.6, '36 cm')], x1=1.6))

# ---------------- SQ 中 ----------------
# SQ10 中：物屏固定 100 cm
D, f = 100, 21
r = math.sqrt(D * D - 4 * f * D); ua, ub = (D - r) / 2, (D + r) / 2; VALS += [(ua, 30), (ub, 70)]
sq(2, r'一個發光物體與一塊屏幕相距 100 cm，兩者固定不動。一塊焦距為 21 cm 的凸透鏡放在兩者之間，透鏡與物體相距 $u$，如圖所示。',
   r'A luminous object and a screen are 100 cm apart and fixed. A convex lens of focal length 21 cm is placed between them at a distance $u$ from the object, as shown in the figure.',
   [P(2, 3, r'屏幕上出現清晰的像時，證明 $u^2-100u+2100=0$。', r'When a sharp image appears on the screen, show that $u^2-100u+2100=0$.',
      r'$v=100-u$，$\dfrac{1}{u}+\dfrac{1}{100-u}=\dfrac{1}{21}$ \quad 1M\\$21(100-u+u)=u(100-u)$，即 $u^2-100u+2100=0$ \quad 1',
      r'$v=100-u$, $\dfrac{1}{u}+\dfrac{1}{100-u}=\dfrac{1}{21}$ \quad 1M\\$21(100-u+u)=u(100-u)$, i.e. $u^2-100u+2100=0$ \quad 1', '1M+1'),
    P(2, 3, r'求 $u$ 的兩個可能數值，並求各自的放大率。', r'Find the two possible values of $u$ and the magnification in each case.',
      r'$u=30$ cm 或 70 cm \quad 1A\\$m=\dfrac{70}{30}=%s$ 及 $\dfrac{30}{70}=%s$ \quad 1A' % (sf(70 / 30), sf(30 / 70)),
      r'$u=30$ cm or 70 cm \quad 1A\\$m=\dfrac{70}{30}=%s$ and $\dfrac{30}{70}=%s$ \quad 1A' % (sf(70 / 30), sf(30 / 70)), '1A+1A'),
    P(2, 3, r'若把屏幕移至距物體 80 cm 處，說明為何無論透鏡放在哪裏，屏幕上都不能得到清晰的像。',
      r'If the screen is moved to 80 cm from the object, explain why no sharp image can be obtained on the screen wherever the lens is placed.',
      r'$u^2-80u+21\times80=0$ 的判別式 $80^2-4(1680)<0$，沒有實數解 \quad 1\\（或：物屏距離最少要 $4f=84$ cm）\quad 1',
      r'For $u^2-80u+21\times80=0$ the discriminant $80^2-4(1680)<0$, so there is no real solution \quad 1\\(or: the object-to-screen distance must be at least $4f=84$ cm) \quad 1', '1+1')],
   **figs(bench, xo=-3.0, ho=1.0, olab='O', scr=5.0, dims=[(-3.0, 0, -2.0, '$u$'), (-3.0, 5.0, -2.7, '100 cm')]))
assert 80 ** 2 - 4 * 1680 < 0

# SQ11 中：手機拍二維碼
f, u, W = 4.2, 250, 60
v = vimg(u, f); w = W * v / u; v2 = vimg(150, f)
sq(2, r'一部手機的鏡頭可看成一塊焦距為 4.2 mm 的凸透鏡。鏡頭可沿主軸稍為移動，令感光元件上的像清晰。手機拍攝一個闊 6.0 cm 的二維碼，二維碼距鏡頭 25 cm，如圖所示。',
   r'The camera lens of a mobile phone can be taken as a convex lens of focal length 4.2 mm. The lens can move slightly along its principal axis to give a sharp image on the sensor. The phone photographs a QR code 6.0 cm wide, 25 cm from the lens, as shown in the figure.',
   [P(2, 3, r'求鏡頭與感光元件的距離（以 mm 表示）。', r'Find the distance between the lens and the sensor in mm.',
      r'$u=250$ mm：$\dfrac{1}{250}+\dfrac{1}{v}=\dfrac{1}{4.2}$ \quad 1M\\$v=%s$ mm \quad 1A' % sf(v),
      r'$u=250$ mm: $\dfrac{1}{250}+\dfrac{1}{v}=\dfrac{1}{4.2}$ \quad 1M\\$v=%s$ mm \quad 1A' % sf(v), '1M+1A'),
    P(2, 3, r'求二維碼在感光元件上的像的闊度。', r'Find the width of the image of the QR code on the sensor.',
      r'$m=\dfrac{%s}{250}$ \quad 1M\\闊度 $=60\times\dfrac{%s}{250}=%s$ mm \quad 1A' % (sf(v, 4), sf(v, 4), sf(w)),
      r'$m=\dfrac{%s}{250}$ \quad 1M\\Width $=60\times\dfrac{%s}{250}=%s$ mm \quad 1A' % (sf(v, 4), sf(v, 4), sf(w)), '1M+1A'),
    P(2, 3, r'把手機移近至距二維碼 15 cm。鏡頭應移近還是移離感光元件？求新的像距。',
      r'The phone is moved closer to 15 cm from the QR code. Should the lens move towards or away from the sensor? Find the new image distance.',
      r'$\dfrac{1}{v}=\dfrac{1}{4.2}-\dfrac{1}{150}$，$v=%s$ mm \quad 1A\\像距增大，鏡頭移離感光元件 \quad 1' % sf(v2),
      r'$\dfrac{1}{v}=\dfrac{1}{4.2}-\dfrac{1}{150}$, $v=%s$ mm \quad 1A\\The image distance increases, so the lens moves away from the sensor \quad 1' % sf(v2), '1A+1')],
   **figs(lambda L: camera(L, LAB[L]['code'], '25 cm', None, oh=1.0, cam='phone')))

# SQ12 中：凹透鏡、物體移遠
f, u, h = -25, 40, 12
v = vimg(u, f); m = -v / u; hi = h * m
sq(2, r'如圖所示，一個高 12 cm 的物體 O 放在一塊焦距為 25 cm 的凹透鏡 L 前 40 cm 處。' + SGN_ZH,
   r'As shown in the figure, an object O 12 cm tall is placed 40 cm in front of a concave lens L of focal length 25 cm.' + SGN_EN,
   [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
      r'$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{-25}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v),
      r'$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{-25}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v), '1M+1A'),
    P(2, 3, r'求像高。', r'Find the height of the image.',
      r'$m=\dfrac{%s}{40}=%s$ \quad 1M\\像高 $=%s$ cm \quad 1A' % (sf(-v), sf(m), sf(hi)),
      r'$m=\dfrac{%s}{40}=%s$ \quad 1M\\Image height $=%s$ cm \quad 1A' % (sf(-v), sf(m), sf(hi)), '1M+1A'),
    P(2, 3, r'把 O 沿主軸移至非常遠的地方。用透鏡公式說明像會在哪裏。',
      r'O is moved along the principal axis to a very great distance. Use the lens formula to explain where the image will be.',
      r'$u$ 很大時 $\dfrac{1}{u}\to0$，$\dfrac{1}{v}\approx\dfrac{1}{-25}$ \quad 1\\像在透鏡前約 25 cm（即焦點 F）處，是虛像 \quad 1',
      r'For a very large $u$, $\dfrac{1}{u}\to0$ and $\dfrac{1}{v}\approx\dfrac{1}{-25}$ \quad 1\\The image is about 25 cm in front of the lens (at the focus F) and is virtual \quad 1', '1+1')],
   **figs(bench, kind='concave', xo=-4.0, ho=1.2, olab='O', dims=[(-4.0, 0, -2.0, '40 cm')], x1=2.0))

# SQ13 中：由放大率及 v 求 u、f
m, v = 2.5, 70
u = v / m; f = flen(u, v); VALS += [(u, 28), (f, 20)]
sq(2, r'一塊凸透鏡在距透鏡 70 cm 的屏幕上形成一個物體的清晰倒立的像，像高是物高的 2.5 倍，如圖所示。',
   r'A convex lens forms a sharp inverted image of an object on a screen 70 cm from the lens. The image is 2.5 times as tall as the object, as shown in the figure.',
   [P(1, 2, r'求物距。', r'Find the object distance.',
      r'$u=\dfrac{70}{2.5}=28$ cm \quad 1A', r'$u=\dfrac{70}{2.5}=28$ cm \quad 1A', '1A'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{28}+\dfrac{1}{70}$ \quad 1M\\$f=20$ cm \quad 1A',
      r'$\dfrac{1}{f}=\dfrac{1}{28}+\dfrac{1}{70}$ \quad 1M\\$f=20$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'若要得到與物體同樣大小的像，物體和屏幕應分別放在距透鏡多遠？',
      r'To obtain an image the same size as the object, how far from the lens should the object and the screen each be placed?',
      r'$m=1$：$u=v$，$\dfrac{2}{u}=\dfrac{1}{20}$ \quad 1M\\物體和屏幕都距透鏡 40 cm \quad 1A',
      r'$m=1$: $u=v$, $\dfrac{2}{u}=\dfrac{1}{20}$ \quad 1M\\Both the object and the screen are 40 cm from the lens \quad 1A', '1M+1A')],
   **figs(bench, xo=-2.2, ho=0.7, olab='O', xi=4.9, hi=-1.6, ilab=None, scr=5.2, dims=[(-2.2, 0, -2.3, '$u$'), (0, 5.2, -2.3, '70 cm')]))

# SQ14 中：放大鏡看甲蟲
f, u, h = 8.0, 6.0, 5.0
v = vimg(u, f); m = -v / u; u5 = f * (1 - 1 / 5); VALS += [(v, -24), (m, 4), (u5, 6.4)]
sq(2, r'一名學生把一塊焦距為 8.0 cm 的凸透鏡放在一隻長 5.0 mm 的甲蟲上方 6.0 cm 處，透過透鏡觀看甲蟲，如圖所示。' + SGN_ZH,
   r'A student holds a convex lens of focal length 8.0 cm 6.0 cm above a beetle 5.0 mm long and looks at the beetle through the lens, as shown in the figure.' + SGN_EN,
   [P(2, 3, r'求像距 $v$。', r'Find the image distance $v$.',
      r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{8.0}$ \quad 1M\\$v=-24$ cm \quad 1A',
      r'$\dfrac{1}{6.0}+\dfrac{1}{v}=\dfrac{1}{8.0}$ \quad 1M\\$v=-24$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求甲蟲的像的長度。', r'Find the length of the image of the beetle.',
      r'$m=\dfrac{24}{6.0}=4$，像長 $=20$ mm \quad 1A', r'$m=\dfrac{24}{6.0}=4$, image length $=20$ mm \quad 1A', '1A'),
    P(2, 3, r'學生想得到放大率為 5 的像。透鏡應放在甲蟲上方多高？',
      r'The student wants an image of magnification 5. How high above the beetle should the lens be held?',
      r'$v=-5u$：$\dfrac{1}{u}-\dfrac{1}{5u}=\dfrac{1}{8.0}$ \quad 1M\\$u=6.4$ cm \quad 1A',
      r'$v=-5u$: $\dfrac{1}{u}-\dfrac{1}{5u}=\dfrac{1}{8.0}$ \quad 1M\\$u=6.4$ cm \quad 1A', '1M+1A')],
   **figs(lambda L: magnifier(L, LAB[L]['beetle'], ulab='6.0 cm', xo=-1.6, ho=0.35)))

# SQ15 中：同 |f| 的凸凹透鏡比較（表）
fa, u = 18, 12
vx, vy = vimg(u, fa), vimg(u, -fa); VALS += [(vx, -36), (vy, -7.2)]
rz = [['透鏡', '種類', '焦距', '物距'], ['X', '凸透鏡', '18 cm', '12 cm'], ['Y', '凹透鏡', '18 cm', '12 cm']]
re_ = [['Lens', 'Type', 'Focal length', 'Object distance'], ['X', 'convex', '18 cm', '12 cm'], ['Y', 'concave', '18 cm', '12 cm']]
sq(2, r'兩塊透鏡 X 和 Y 的資料如下表所示。同一個物體分別放在兩塊透鏡前 12 cm 處。' + SGN_ZH,
   r'The table shows information about two lenses X and Y. The same object is placed 12 cm in front of each lens in turn.' + SGN_EN,
   [P(2, 3, r'求 X 所成的像的像距及放大率。', r'Find the image distance and the magnification of the image formed by X.',
      r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{12}$，$v=-36$ cm \quad 1A\\$m=\dfrac{36}{12}=3$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{18}-\dfrac{1}{12}$, $v=-36$ cm \quad 1A\\$m=\dfrac{36}{12}=3$ \quad 1A', '1A+1A'),
    P(2, 3, r'求 Y 所成的像的像距及放大率。', r'Find the image distance and the magnification of the image formed by Y.',
      r'$\dfrac{1}{v}=\dfrac{1}{-18}-\dfrac{1}{12}$，$v=-7.2$ cm \quad 1A\\$m=\dfrac{7.2}{12}=0.6$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{-18}-\dfrac{1}{12}$, $v=-7.2$ cm \quad 1A\\$m=\dfrac{7.2}{12}=0.6$ \quad 1A', '1A+1A'),
    P(1, 2, r'兩個像都是正立的虛像。只透過透鏡觀看，怎樣分辨哪一塊是凸透鏡？',
      r'Both images are upright and virtual. Looking through the lenses only, how can you tell which one is the convex lens?',
      r'凸透鏡的像放大（比物體大），凹透鏡的像縮小 \quad 1',
      r'The convex lens gives a magnified image (larger than the object); the concave lens gives a diminished one \quad 1', '1')],
   fig_zh=tab(rz, '|c|c|c|c|'), fig_en=tab(re_, '|c|c|c|c|'))

# SQ16 中：幻燈機、屏幕移遠
f, v1, v2, h = 10, 300, 500, 2.4
u1, u2 = uobj(v1, f), uobj(v2, f); m1 = v1 / u1
sq(2, r'一部幻燈機的鏡頭可看成一塊焦距為 10 cm 的凸透鏡。一張高 2.4 cm 的幻燈片在距鏡頭 3.0 m 的屏幕上形成清晰的像，如圖所示。',
   r'The lens of a slide projector can be taken as a convex lens of focal length 10 cm. A slide 2.4 cm tall forms a sharp image on a screen 3.0 m from the lens, as shown in the figure.',
   [P(2, 3, r'求幻燈片與鏡頭的距離。', r'Find the distance between the slide and the lens.',
      r'$\dfrac{1}{u}+\dfrac{1}{300}=\dfrac{1}{10}$ \quad 1M\\$u=%s$ cm \quad 1A' % sf(u1),
      r'$\dfrac{1}{u}+\dfrac{1}{300}=\dfrac{1}{10}$ \quad 1M\\$u=%s$ cm \quad 1A' % sf(u1), '1M+1A'),
    P(2, 3, r'求屏幕上像的高度。', r'Find the height of the image on the screen.',
      r'$m=\dfrac{300}{%s}=%s$ \quad 1M\\像高 $=%s$ cm \quad 1A' % (sf(u1, 4), sf(m1), sf(m1 * h)),
      r'$m=\dfrac{300}{%s}=%s$ \quad 1M\\Image height $=%s$ cm \quad 1A' % (sf(u1, 4), sf(m1), sf(m1 * h)), '1M+1A'),
    P(2, 3, r'把屏幕移至距鏡頭 5.0 m 處。幻燈片應移近還是移離鏡頭？移動多少？',
      r'The screen is moved to 5.0 m from the lens. Should the slide be moved towards or away from the lens? By how much?',
      r'$\dfrac{1}{u}=\dfrac{1}{10}-\dfrac{1}{500}$，$u=%s$ cm \quad 1A\\移近鏡頭約 %s cm \quad 1A' % (sf(u2), sf(u1 - u2, 2)),
      r'$\dfrac{1}{u}=\dfrac{1}{10}-\dfrac{1}{500}$, $u=%s$ cm \quad 1A\\Towards the lens by about %s cm \quad 1A' % (sf(u2), sf(u1 - u2, 2)), '1A+1A')],
   **figs(projector, ulab='?', vlab='3.0 m'))

# SQ17 難：保安攝影機
f, u, H, S = 8.0, 6000, 1800, 4.8
v = vimg(u, f); hi = H * v / u; umin = f * (1 + H / S); VALS.append((umin, 3008))
sq(3, r'一部保安攝影機的鏡頭可看成一塊焦距為 8.0 mm 的凸透鏡，感光元件高 4.8 mm。鏡頭會自動移動，令感光元件上的像清晰。一名高 1.80 m 的人站在鏡頭前 6.0 m 處，如圖所示。',
   r'The lens of a security camera can be taken as a convex lens of focal length 8.0 mm, and its sensor is 4.8 mm tall. The lens moves automatically to give a sharp image on the sensor. A person 1.80 m tall stands 6.0 m in front of the lens, as shown in the figure.',
   [P(2, 3, r'求鏡頭與感光元件的距離（以 mm 表示）。', r'Find the distance between the lens and the sensor in mm.',
      r'$\dfrac{1}{6000}+\dfrac{1}{v}=\dfrac{1}{8.0}$ \quad 1M\\$v=%s$ mm \quad 1A' % sf(v),
      r'$\dfrac{1}{6000}+\dfrac{1}{v}=\dfrac{1}{8.0}$ \quad 1M\\$v=%s$ mm \quad 1A' % sf(v), '1M+1A'),
    P(2, 3, r'求人在感光元件上的像高。', r'Find the height of the image of the person on the sensor.',
      r'$m=\dfrac{%s}{6000}$ \quad 1M\\像高 $=1800\times\dfrac{%s}{6000}=%s$ mm \quad 1A' % (sf(v, 4), sf(v, 4), sf(hi)),
      r'$m=\dfrac{%s}{6000}$ \quad 1M\\Image height $=1800\times\dfrac{%s}{6000}=%s$ mm \quad 1A' % (sf(v, 4), sf(v, 4), sf(hi)), '1M+1A'),
    P(3, 4, r'這人走向攝影機。求他與鏡頭的最短距離，使他的全身仍可完整地拍攝在感光元件上。',
      r'The person walks towards the camera. Find the shortest distance from the lens at which his whole body can still be captured on the sensor.',
      r'像高最多 4.8 mm：$m=\dfrac{4.8}{1800}=\dfrac{1}{375}$ \quad 1M\\$v=\dfrac{u}{375}$，$\dfrac{1}{u}+\dfrac{375}{u}=\dfrac{1}{8.0}$ \quad 1M\\$u=376\times8.0=3008$ mm $\approx3.01$ m（接受 3.0 m）\quad 1A',
      r'Image height at most 4.8 mm: $m=\dfrac{4.8}{1800}=\dfrac{1}{375}$ \quad 1M\\$v=\dfrac{u}{375}$, $\dfrac{1}{u}+\dfrac{375}{u}=\dfrac{1}{8.0}$ \quad 1M\\$u=376\times8.0=3008$ mm $\approx3.01$ m (accept 3.0 m) \quad 1A', '1M+1M+1A')],
   **figs(lambda L: camera(L, LAB[L]['person'], '6.0 m', None, oh=1.4)))

# SQ18 中：找出錯誤
u, v = 15, -30
f = flen(u, v); VALS += [(f, 30), (flen(15, 30), 10)]
sq(2, r'一個物體放在一塊透鏡前 15 cm 處，所成的虛像與物體在透鏡同一邊，距透鏡 30 cm。一名學生的計算如下：\\$\dfrac{1}{15}+\dfrac{1}{30}=\dfrac{1}{f}$，所以 $f=10$ cm。',
   r'An object is placed 15 cm in front of a lens. The virtual image formed is on the same side as the object, 30 cm from the lens. A student’s working is:\\$\dfrac{1}{15}+\dfrac{1}{30}=\dfrac{1}{f}$, so $f=10$ cm.',
   [P(1, 2, r'指出學生的錯誤。', r'Point out the student’s mistake.',
      r'虛像的像距應取負值，$v=-30$ cm \quad 1', r'The image distance of a virtual image should be negative, $v=-30$ cm \quad 1', '1'),
    P(2, 3, r'求透鏡的正確焦距，並說明透鏡的種類。', r'Find the correct focal length and state the type of lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{-30}$，$f=30$ cm \quad 1A\\$f$ 為正值，是凸透鏡 \quad 1',
      r'$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{-30}$, $f=30$ cm \quad 1A\\$f$ is positive, so it is a convex lens \quad 1', '1A+1'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{30}{15}=2$ \quad 1A', r'$m=\dfrac{30}{15}=2$ \quad 1A', '1A')])

# SQ19 中：換透鏡
u, f1, f2, h = 40, 15, 20, 5.0
v1, v2 = vimg(u, f1), vimg(u, f2); VALS += [(v1, 24), (v2, 40)]
sq(2, r'在光具座上，一支高 5.0 cm 的蠟燭放在一塊焦距為 15 cm 的凸透鏡前 40 cm 處，在屏幕上得到清晰的像，如圖所示。',
   r'On an optical bench, a candle 5.0 cm tall is placed 40 cm in front of a convex lens of focal length 15 cm, and a sharp image is obtained on the screen, as shown in the figure.',
   [P(2, 3, r'求屏幕與透鏡的距離及像高。', r'Find the distance between the screen and the lens, and the height of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{40}$，$v=24$ cm \quad 1A\\像高 $=\dfrac{24}{40}\times5.0=3.0$ cm \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{40}$, $v=24$ cm \quad 1A\\Image height $=\dfrac{24}{40}\times5.0=3.0$ cm \quad 1A', '1A+1A'),
    P(3, 4, r'把透鏡換成焦距為 20 cm 的凸透鏡，放在同一位置，蠟燭不動。屏幕應移近還是移離透鏡？移動多少？',
      r'The lens is replaced by a convex lens of focal length 20 cm at the same position, with the candle unmoved. Should the screen be moved towards or away from the lens? By how much?',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{40}$ \quad 1M\\$v=40$ cm \quad 1A\\移離透鏡 16 cm \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{40}$ \quad 1M\\$v=40$ cm \quad 1A\\Away from the lens by 16 cm \quad 1A', '1M+1A+1A'),
    P(1, 2, r'求新的像高。', r'Find the new image height.',
      r'$m=1$，像高 $=5.0$ cm \quad 1A', r'$m=1$, image height $=5.0$ cm \quad 1A', '1A')],
   **figs(bench, xo=-4.0, ho=1.1, ocandle=True, scr=2.8, dims=[(-4.0, 0, -2.0, '40 cm')]))

# SQ20 中：由像判斷透鏡
ho, hi, u = 6.0, 2.4, 30
m = hi / ho; v = -m * u; f = flen(u, v); VALS += [(v, -12), (f, -20)]
sq(2, r'一個高 6.0 cm 的物體 O 放在一塊透鏡 L 前 30 cm 處。透過 L 觀看，看見一個高 2.4 cm 的正立的像 I，如圖所示。',
   r'An object O 6.0 cm tall is placed 30 cm in front of a lens L. Looking through L, an upright image I 2.4 cm tall is seen, as shown in the figure.',
   [P(1, 2, r'L 是哪一種透鏡？試加以說明。', r'What type of lens is L? Explain.',
      r'凹透鏡：正立而縮小的像只能由凹透鏡形成 \quad 1', r'Concave: only a concave lens forms an upright, diminished image \quad 1', '1'),
    P(2, 3, r'求像距 $v$（採用「實正虛負」）。', r'Find the image distance $v$ (real-is-positive convention).',
      r'$m=\dfrac{2.4}{6.0}=0.4$ \quad 1M\\虛像，$v=-0.4\times30=-12$ cm \quad 1A',
      r'$m=\dfrac{2.4}{6.0}=0.4$ \quad 1M\\Virtual image, $v=-0.4\times30=-12$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求 L 的焦距。', r'Find the focal length of L.',
      r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-12}$ \quad 1M\\$f=-20$ cm（焦距 20 cm）\quad 1A',
      r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{-12}$ \quad 1M\\$f=-20$ cm (focal length 20 cm) \quad 1A', '1M+1A')],
   **figs(bench, kind='concave', xo=-4.0, ho=1.25, olab='O', xi=-1.6, hi=0.5, ilab='I', virt=True, lensl='L',
          dims=[(-4.0, 0, -2.0, '30 cm')], x1=1.6))

# SQ21 中：放大鏡讀字
f, v, h = 12, -30, 3.0
u = uobj(v, f); m = -v / u; VALS.append((m, 3.5))
sq(2, r'一名老人用一塊焦距為 12 cm 的凸透鏡閱讀報紙，他調節透鏡的位置，使字的虛像在透鏡前 30 cm 處，如圖所示。',
   r'An elderly man reads a newspaper with a convex lens of focal length 12 cm. He adjusts the lens so that the virtual image of the print is 30 cm in front of the lens, as shown in the figure.',
   [P(2, 3, r'求報紙與透鏡的距離。', r'Find the distance between the newspaper and the lens.',
      r'$v=-30$ cm：$\dfrac{1}{u}=\dfrac{1}{12}+\dfrac{1}{30}$ \quad 1M\\$u=%s$ cm \quad 1A' % sf(u),
      r'$v=-30$ cm: $\dfrac{1}{u}=\dfrac{1}{12}+\dfrac{1}{30}$ \quad 1M\\$u=%s$ cm \quad 1A' % sf(u), '1M+1A'),
    P(2, 3, r'報紙上的字高 3.0 mm。求字的像高。', r'The print on the newspaper is 3.0 mm tall. Find the height of its image.',
      r'$m=\dfrac{30}{%s}=3.5$ \quad 1M\\像高 $=3.5\times3.0=10.5$ mm \quad 1A' % sf(u, 4),
      r'$m=\dfrac{30}{%s}=3.5$ \quad 1M\\Image height $=3.5\times3.0=10.5$ mm \quad 1A' % sf(u, 4), '1M+1A'),
    P(1, 2, r'若他把透鏡移至距報紙 12 cm 處，用透鏡公式說明會看到甚麼。',
      r'If he moves the lens to 12 cm from the newspaper, use the lens formula to explain what he will see.',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{12}=0$，像在無限遠處，他看不到清晰的像（字變得非常模糊）\quad 1',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{12}=0$: the image is at infinity, so he cannot see a sharp image (the print is very blurred) \quad 1', '1')],
   **figs(lambda L: magnifier(L, 'O', ulab='$u$', xo=-1.5, ho=0.4, xi=-4.2, hi=1.4, ilab=LAB[L]['img'], vlab='30 cm')))

# SQ22 中：照相機近攝
f, vmax, h = 5.0, 5.5, 4.0
umin = uobj(vmax, f); m = vmax / umin; VALS += [(umin, 55), (m, 0.1)]
v40 = vimg(40, f)
sq(2, r'一部照相機的鏡頭可看成一塊焦距為 5.0 cm 的凸透鏡。鏡頭與感光元件的距離 $v$ 可在 5.0 cm 至 5.5 cm 之間調節，如圖所示。',
   r'The lens of a camera can be taken as a convex lens of focal length 5.0 cm. The distance $v$ between the lens and the sensor can be adjusted from 5.0 cm to 5.5 cm, as shown in the figure.',
   [P(2, 3, r'求這部照相機能拍得清晰照片的最短物距。', r'Find the shortest object distance at which this camera can take a sharp photograph.',
      r'$v=5.5$ cm：$\dfrac{1}{u}=\dfrac{1}{5.0}-\dfrac{1}{5.5}$ \quad 1M\\$u=55$ cm \quad 1A',
      r'$v=5.5$ cm: $\dfrac{1}{u}=\dfrac{1}{5.0}-\dfrac{1}{5.5}$ \quad 1M\\$u=55$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'一朵直徑 4.0 cm 的花放在 (a) 所求的距離。求花在感光元件上的像的直徑。',
      r'A flower of diameter 4.0 cm is placed at the distance found in (a). Find the diameter of the image of the flower on the sensor.',
      r'$m=\dfrac{5.5}{55}=0.1$ \quad 1M\\直徑 $=0.40$ cm（4.0 mm）\quad 1A', r'$m=\dfrac{5.5}{55}=0.1$ \quad 1M\\Diameter $=0.40$ cm (4.0 mm) \quad 1A', '1M+1A'),
    P(2, 3, r'解釋為何花放在距鏡頭 40 cm 處時不能拍得清晰的照片。', r'Explain why a sharp photograph cannot be taken when the flower is 40 cm from the lens.',
      r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{40}$，$v=%s$ cm \quad 1A\\大於 5.5 cm，鏡頭不能移到那麼遠 \quad 1' % sf(v40),
      r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{40}$, $v=%s$ cm \quad 1A\\This exceeds 5.5 cm, so the lens cannot be moved that far \quad 1' % sf(v40), '1A+1')],
   **figs(lambda L: camera(L, LAB[L]['flower'], '$u$', '$v$', oh=0.9)))

# SQ23 中：由 2f 移近
f, h = 20, 3.0
v1, v2 = vimg(40, f), vimg(30, f); VALS += [(v1, 40), (v2, 60)]
sq(2, r'一個高 3.0 cm 的物體 O 放在一塊焦距為 20 cm 的凸透鏡前 40 cm 處，屏幕放在透鏡另一邊，得到清晰的像，如圖所示。',
   r'An object O 3.0 cm tall is placed 40 cm in front of a convex lens of focal length 20 cm. A screen on the other side of the lens shows a sharp image, as shown in the figure.',
   [P(1, 2, r'求屏幕與透鏡的距離。', r'Find the distance between the screen and the lens.',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{40}$，$v=40$ cm \quad 1A', r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{40}$, $v=40$ cm \quad 1A', '1A'),
    P(2, 3, r'把 O 移近透鏡 10 cm。屏幕應移近還是移離透鏡？移動多少？',
      r'O is moved 10 cm closer to the lens. Should the screen be moved towards or away from the lens? By how much?',
      r'$u=30$ cm：$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}$，$v=60$ cm \quad 1A\\移離透鏡 20 cm \quad 1A',
      r'$u=30$ cm: $\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}$, $v=60$ cm \quad 1A\\Away from the lens by 20 cm \quad 1A', '1A+1A'),
    P(2, 3, r'求 O 移動前後的像高。', r'Find the image heights before and after O is moved.',
      r'移動前 $m=1$，像高 3.0 cm \quad 1A\\移動後 $m=\dfrac{60}{30}=2$，像高 6.0 cm \quad 1A',
      r'Before: $m=1$, image height 3.0 cm \quad 1A\\After: $m=\dfrac{60}{30}=2$, image height 6.0 cm \quad 1A', '1A+1A')],
   **figs(bench, xo=-3.6, ho=1.0, olab='O', scr=3.6, F=[(-1.8, 'F'), (1.8, 'F')], dims=[(-3.6, 0, -2.0, '40 cm')]))

# SQ24 中：凹透鏡與屏幕
f, u = -12, 18
v = vimg(u, f); m = -v / u; VALS += [(v, -7.2), (m, 0.4)]
sq(2, r'一名學生把一個小燈泡放在一塊焦距為 12 cm 的凹透鏡前 18 cm 處，然後在透鏡另一邊前後移動屏幕，想在屏幕上找到燈泡的像，如圖所示。',
   r'A student places a small lamp 18 cm in front of a concave lens of focal length 12 cm. He then moves a screen back and forth on the other side of the lens, trying to find an image of the lamp on it, as shown in the figure.',
   [P(1, 2, r'解釋為何他找不到像。', r'Explain why he cannot find an image.',
      r'凹透鏡使光線發散，折射光線不會會聚，只形成虛像，不能在屏幕上接收 \quad 1',
      r'The concave lens makes the light diverge; the refracted rays never meet, so only a virtual image is formed, which cannot be caught on a screen \quad 1', '1'),
    P(2, 3, r'求像距 $v$（採用「實正虛負」）。', r'Find the image distance $v$ (real-is-positive convention).',
      r'$\dfrac{1}{18}+\dfrac{1}{v}=\dfrac{1}{-12}$ \quad 1M\\$v=-7.2$ cm \quad 1A',
      r'$\dfrac{1}{18}+\dfrac{1}{v}=\dfrac{1}{-12}$ \quad 1M\\$v=-7.2$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'他拿走屏幕，改為透過透鏡觀看燈泡。描述他看到的像的位置，並求像的放大率。',
      r'He removes the screen and looks at the lamp through the lens instead. Describe the position of the image he sees and find its magnification.',
      r'像在燈泡那一邊、距透鏡 7.2 cm 處 \quad 1\\$m=\dfrac{7.2}{18}=0.4$ \quad 1A',
      r'The image is on the lamp’s side of the lens, 7.2 cm from the lens \quad 1\\$m=\dfrac{7.2}{18}=0.4$ \quad 1A', '1+1A')],
   **figs(bench, kind='concave', xo=-3.6, ho=0.8, olamp=True, olab=None, scr=3.4, dims=[(-3.6, 0, -2.0, '18 cm')]))

# ---------------- SQ 難 ----------------
# SQ25 難：物屏 75 cm，像 4 倍
D, m = 75, 4
u = D / (1 + m); v = m * u; f = flen(u, v); VALS += [(u, 15), (v, 60), (f, 12)]
sq(3, r'一個物體 O 與一塊屏幕相距 75 cm，兩者固定不動。一塊凸透鏡 L 放在兩者之間某處時，屏幕上出現清晰的像，像高是物高的 4 倍，如圖所示。',
   r'An object O and a screen are 75 cm apart and fixed. When a convex lens L is placed at a certain point between them, a sharp image 4 times as tall as the object appears on the screen, as shown in the figure.',
   [P(2, 3, r'求物距和像距。', r'Find the object distance and the image distance.',
      r'$u+v=75$，$v=4u$ \quad 1M\\$u=15$ cm，$v=60$ cm \quad 1A', r'$u+v=75$, $v=4u$ \quad 1M\\$u=15$ cm, $v=60$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求 L 的焦距。', r'Find the focal length of L.',
      r'$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{60}$ \quad 1M\\$f=12$ cm \quad 1A',
      r'$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{60}$ \quad 1M\\$f=12$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'L 沿主軸移動到另一位置時，屏幕上再次出現清晰的像。求這時 L 與 O 的距離及像的放大率。',
      r'When L is moved along the axis to another position, a sharp image appears on the screen again. Find the distance between L and O at this position, and the magnification of the image.',
      r'$u$ 和 $v$ 互換：L 距 O 60 cm \quad 1A\\$m=\dfrac{15}{60}=0.25$ \quad 1A',
      r'$u$ and $v$ interchange: L is 60 cm from O \quad 1A\\$m=\dfrac{15}{60}=0.25$ \quad 1A', '1A+1A')],
   **figs(bench, xo=-1.6, ho=0.5, olab='O', xi=4.5, hi=-1.6, scr=4.8, dims=[(-1.6, 4.8, -2.4, '75 cm')]))

# SQ26 難：兩個實像求 f
d, ho, h1, h2 = 6.0, 2.0, 3.0, 1.5
m1, m2 = h1 / ho, h2 / ho
f = d / ((1 + 1 / m2) - (1 + 1 / m1)); VALS.append((f, 9))
u1, u2 = f * (1 + 1 / m1), f * (1 + 1 / m2); v1, v2 = m1 * u1, m2 * u2
VALS += [(v1, 22.5), (v2, 15.75)]
sq(3, r'一個高 2.0 cm 的物體放在一塊凸透鏡前，屏幕上得到一個高 3.0 cm 的清晰實像。然後把物體沿主軸移離透鏡 6.0 cm，再移動屏幕，得到一個高 1.5 cm 的清晰實像。',
   r'An object 2.0 cm tall is placed in front of a convex lens, and a sharp real image 3.0 cm tall is obtained on a screen. The object is then moved 6.0 cm farther from the lens along the principal axis, and the screen is moved to obtain a sharp real image 1.5 cm tall.',
   [P(2, 3, r'對實像，設放大率為 $m$，證明物距 $u=f\left(1+\dfrac{1}{m}\right)$。', r'For a real image of magnification $m$, show that the object distance is $u=f\left(1+\dfrac{1}{m}\right)$.',
      r'$v=mu$：$\dfrac{1}{u}+\dfrac{1}{mu}=\dfrac{1}{f}$ \quad 1M\\$\dfrac{m+1}{mu}=\dfrac{1}{f}$，$u=f\left(1+\dfrac{1}{m}\right)$ \quad 1',
      r'$v=mu$: $\dfrac{1}{u}+\dfrac{1}{mu}=\dfrac{1}{f}$ \quad 1M\\$\dfrac{m+1}{mu}=\dfrac{1}{f}$, $u=f\left(1+\dfrac{1}{m}\right)$ \quad 1', '1M+1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$m_1=1.5$，$m_2=0.75$：$u_1=\dfrac{5f}{3}$，$u_2=\dfrac{7f}{3}$ \quad 1M\\$u_2-u_1=\dfrac{2f}{3}=6.0$，$f=9.0$ cm \quad 1A',
      r'$m_1=1.5$, $m_2=0.75$: $u_1=\dfrac{5f}{3}$, $u_2=\dfrac{7f}{3}$ \quad 1M\\$u_2-u_1=\dfrac{2f}{3}=6.0$, $f=9.0$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求兩次的像距。', r'Find the two image distances.',
      r'$u_1=15$ cm，$v_1=1.5\times15=22.5$ cm \quad 1A\\$u_2=21$ cm，$v_2=0.75\times21=%s$ cm \quad 1A' % sf(v2),
      r'$u_1=15$ cm, $v_1=1.5\times15=22.5$ cm \quad 1A\\$u_2=21$ cm, $v_2=0.75\times21=%s$ cm \quad 1A' % sf(v2), '1A+1A')])

# SQ27 難：同一透鏡兩種 m=2 的像
u1, m = 10, 2
v1 = -m * u1; f = flen(u1, v1); v2 = vimg(30, f); VALS += [(f, 20), (v2, 60)]
sq(3, r'一個物體 O 放在透鏡 X 前 10 cm 處，透過 X 看見一個正立的像 I，像高是物高的 2 倍，如圖所示。',
   r'An object O is placed 10 cm in front of a lens X. Looking through X, an upright image I twice as tall as the object is seen, as shown in the figure.',
   [P(3, 4, r'求 X 的焦距，並說明 X 是哪一種透鏡。', r'Find the focal length of X and state the type of lens.',
      r'正立的像是虛像：$v=-20$ cm \quad 1M\\$\dfrac{1}{f}=\dfrac{1}{10}+\dfrac{1}{-20}$，$f=+20$ cm \quad 1A\\凸透鏡 \quad 1',
      r'An upright image is virtual: $v=-20$ cm \quad 1M\\$\dfrac{1}{f}=\dfrac{1}{10}+\dfrac{1}{-20}$, $f=+20$ cm \quad 1A\\Convex lens \quad 1', '1M+1A+1'),
    P(3, 4, r'把 O 移至距 X 30 cm 處。求像距及放大率，並描述像的性質。',
      r'O is moved to 30 cm from X. Find the image distance and the magnification, and describe the nature of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}$，$v=60$ cm \quad 1A\\$m=\dfrac{60}{30}=2$ \quad 1A\\倒立的實像（在透鏡另一邊）\quad 1',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{30}$, $v=60$ cm \quad 1A\\$m=\dfrac{60}{30}=2$ \quad 1A\\Real and inverted (on the other side of the lens) \quad 1', '1A+1A+1'),
    P(1, 2, r'兩次的放大率相同。說明怎樣由像距的符號分辨這兩個像。', r'The magnifications in the two cases are the same. Explain how the sign of the image distance distinguishes the two images.',
      r'第一次 $v<0$，是正立的虛像；第二次 $v>0$，是倒立的實像 \quad 1',
      r'In the first case $v<0$: an upright virtual image; in the second case $v>0$: an inverted real image \quad 1', '1')],
   **figs(bench, kind='convex', xo=-1.4, ho=0.7, olab='O', xi=-2.8, hi=1.4, ilab='I', virt=True, lensl='X',
          dims=[(-1.4, 0, -2.0, '10 cm')], x1=1.6))

# SQ28 難：投影機選鏡頭
v, W, Ws, fa = 400, 160, 3.2, 7.5
m = W / Ws; u = v / m; f = flen(u, v); u2 = uobj(v, fa); m2 = v / u2; W2 = m2 * Ws
VALS += [(m, 50), (u, 8)]
sq(3, r'一名老師要用投影機把一張闊 3.2 cm 的幻燈片投射在距鏡頭 4.0 m 的屏幕上，屏幕的闊度為 1.6 m。投影機的鏡頭可看成一塊凸透鏡，如圖所示。',
   r'A teacher wants to use a projector to project a slide 3.2 cm wide onto a screen 4.0 m from the lens. The screen is 1.6 m wide. The lens of the projector can be taken as a convex lens, as shown in the figure.',
   [P(2, 3, r'若像剛好佔滿屏幕的闊度，求所需的放大率及幻燈片與鏡頭的距離。',
      r'If the image just fills the width of the screen, find the magnification required and the distance between the slide and the lens.',
      r'$m=\dfrac{160}{3.2}=50$ \quad 1A\\$u=\dfrac{400}{50}=8.0$ cm \quad 1A', r'$m=\dfrac{160}{3.2}=50$ \quad 1A\\$u=\dfrac{400}{50}=8.0$ cm \quad 1A', '1A+1A'),
    P(2, 3, r'求所需鏡頭的焦距。', r'Find the focal length of the lens required.',
      r'$\dfrac{1}{f}=\dfrac{1}{8.0}+\dfrac{1}{400}$ \quad 1M\\$f=%s$ cm \quad 1A' % sf(f),
      r'$\dfrac{1}{f}=\dfrac{1}{8.0}+\dfrac{1}{400}$ \quad 1M\\$f=%s$ cm \quad 1A' % sf(f), '1M+1A'),
    P(3, 4, r'老師只有一個焦距為 7.5 cm 的鏡頭，屏幕仍放在距鏡頭 4.0 m 處。求像的闊度，並判斷像能否完全投射在屏幕上。',
      r'The teacher has only a lens of focal length 7.5 cm, and the screen stays 4.0 m from the lens. Find the width of the image and decide whether the whole image falls on the screen.',
      r'$\dfrac{1}{u}=\dfrac{1}{7.5}-\dfrac{1}{400}$，$u=%s$ cm \quad 1M\\$m=\dfrac{400}{%s}=%s$，闊度 $=%s$ m \quad 1A\\大於 1.6 m，像不能完全投射在屏幕上 \quad 1' % (sf(u2), sf(u2, 4), sf(m2), sf(W2 / 100)),
      r'$\dfrac{1}{u}=\dfrac{1}{7.5}-\dfrac{1}{400}$, $u=%s$ cm \quad 1M\\$m=\dfrac{400}{%s}=%s$, width $=%s$ m \quad 1A\\This exceeds 1.6 m, so the image does not all fall on the screen \quad 1' % (sf(u2), sf(u2, 4), sf(m2), sf(W2 / 100)), '1M+1A+1')],
   **figs(projector, ulab='$u$', vlab='4.0 m'))
assert W2 > 160

# SQ29 難：物像距離最小值（表）
f = 10
us = [15, 20, 30, 40]
vs = [vimg(x, f) for x in us]; ds = [a + b for a, b in zip(us, vs)]
VALS += [(vs[0], 30), (vs[1], 20), (vs[2], 15), (ds[1], 40)]
_mb = lambda t: r'\makebox[1.0cm]{%s}' % t
rz = [['$u$ / cm'] + [_mb(t) for t in ('15', '20', '30', '40')], ['$v$ / cm'] + [_mb(t) for t in ('30', '', '15', '')], ['$u+v$ / cm'] + [_mb(t) for t in ('45', '', '', '')]]
re_ = rz
sq(3, r'一名學生研究一塊焦距為 10 cm 的凸透鏡所成的實像，記錄物距 $u$、像距 $v$ 及物體與像的距離 $u+v$，部分結果如下表所示。',
   r'A student studies the real images formed by a convex lens of focal length 10 cm and records the object distance $u$, the image distance $v$ and the object-to-image distance $u+v$. Some of the results are shown in the table.',
   [P(3, 4, r'計算並完成表中的空格。', r'Calculate and complete the blanks in the table.',
      r'$u=20$ cm：$v=20$ cm，$u+v=40$ cm \quad 1A\\$u=30$ cm：$u+v=45$ cm \quad 1A\\$u=40$ cm：$v=%s$ cm，$u+v=%s$ cm \quad 1A' % (sf(vs[3]), sf(ds[3])),
      r'$u=20$ cm: $v=20$ cm, $u+v=40$ cm \quad 1A\\$u=30$ cm: $u+v=45$ cm \quad 1A\\$u=40$ cm: $v=%s$ cm, $u+v=%s$ cm \quad 1A' % (sf(vs[3]), sf(ds[3])), '1A+1A+1A'),
    P(1, 2, r'由表中結果，寫出 $u+v$ 的最小值及當時物體的位置。', r'From the results, state the minimum value of $u+v$ and the position of the object at that time.',
      r'最小值 40 cm（$=4f$），物體在 $2f$（20 cm）處 \quad 1', r'Minimum 40 cm ($=4f$), with the object at $2f$ (20 cm) \quad 1', '1'),
    P(2, 3, r'學生把一塊屏幕放在距物體 35 cm 處，並在兩者之間移動透鏡。解釋為何屏幕上不能出現清晰的像。',
      r'The student places a screen 35 cm from the object and moves the lens between them. Explain why no sharp image can appear on the screen.',
      r'實像的物像距離最少為 $4f=40$ cm \quad 1\\35 cm 小於 40 cm，沒有位置能令 $u+v=35$ cm 並滿足透鏡公式 \quad 1',
      r'The object-to-image distance of a real image is at least $4f=40$ cm \quad 1\\35 cm is less than 40 cm, so no position gives $u+v=35$ cm while satisfying the lens formula \quad 1', '1+1')],
   fig_zh=tab(rz, '|c|c|c|c|c|'), fig_en=tab(re_, '|c|c|c|c|c|'))
assert 35 ** 2 - 4 * f * 35 < 0

# SQ30 中：像在哪一邊未知
u, d = 20, 60
fr, fv = flen(u, d), flen(u, -d); VALS += [(fr, 15), (fv, 30)]
sq(2, r'一個物體放在一塊透鏡前 20 cm 處，所成的像距透鏡 60 cm，但不知道像在透鏡哪一邊。',
   r'An object is placed 20 cm in front of a lens. The image formed is 60 cm from the lens, but it is not known on which side of the lens the image is.',
   [P(2, 3, r'若像是實像，求透鏡的焦距，並說明透鏡的種類。', r'If the image is real, find the focal length and state the type of lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$，$f=15$ cm \quad 1A\\凸透鏡 \quad 1',
      r'$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$, $f=15$ cm \quad 1A\\Convex lens \quad 1', '1A+1'),
    P(2, 3, r'若像是虛像，求透鏡的焦距，並說明透鏡的種類。', r'If the image is virtual, find the focal length and state the type of lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{-60}$，$f=30$ cm \quad 1A\\仍是凸透鏡（$f>0$）\quad 1',
      r'$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{-60}$, $f=30$ cm \quad 1A\\Still a convex lens ($f>0$) \quad 1', '1A+1'),
    P(2, 3, r'兩種情況的放大率是多少？建議一個簡單方法分辨像是實像還是虛像。',
      r'What is the magnification in each case? Suggest a simple way to tell whether the image is real or virtual.',
      r'兩種情況都是 $m=\dfrac{60}{20}=3$ \quad 1A\\在透鏡另一邊放屏幕：能在屏幕上接收到的是實像，否則是虛像（或：倒立的是實像）\quad 1',
      r'$m=\dfrac{60}{20}=3$ in both cases \quad 1A\\Put a screen on the other side of the lens: if the image can be caught on it, it is real; otherwise it is virtual (or: an inverted image is real) \quad 1', '1A+1')])

# =====================================================================
# S 短計算（易 6、中 10、難 4）
# =====================================================================
f, u = 25, 40
v = vimg(u, f)
s(1, 2, 3, r'一個物體放在一塊焦距為 25 cm 的凸透鏡前 40 cm 處。求像距。',
  r'An object is placed 40 cm in front of a convex lens of focal length 25 cm. Find the image distance.',
  r'$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{25}$ \quad 1M\\$v=%s$ cm（實像）\quad 1A' % sf(v),
  r'$\dfrac{1}{40}+\dfrac{1}{v}=\dfrac{1}{25}$ \quad 1M\\$v=%s$ cm (real image) \quad 1A' % sf(v))

f, u = -30, 20
v = vimg(u, f); VALS.append((v, -12))
s(1, 2, 3, r'一個物體放在一塊焦距為 30 cm 的凹透鏡前 20 cm 處。求像距 $v$（採用「實正虛負」）。',
  r'An object is placed 20 cm in front of a concave lens of focal length 30 cm. Find the image distance $v$ (real-is-positive convention).',
  r'$\dfrac{1}{20}+\dfrac{1}{v}=\dfrac{1}{-30}$ \quad 1M\\$v=-12$ cm \quad 1A',
  r'$\dfrac{1}{20}+\dfrac{1}{v}=\dfrac{1}{-30}$ \quad 1M\\$v=-12$ cm \quad 1A')

u, v = 48, 16
f = flen(u, v); VALS.append((f, 12))
s(1, 2, 3, r'一塊凸透鏡把距透鏡 48 cm 的物體在另一邊距透鏡 16 cm 的屏幕上成清晰的像。求透鏡的焦距。',
  r'A convex lens forms a sharp image of an object 48 cm from the lens on a screen 16 cm from the lens on the other side. Find the focal length of the lens.',
  r'$\dfrac{1}{f}=\dfrac{1}{48}+\dfrac{1}{16}$ \quad 1M\\$f=12$ cm \quad 1A',
  r'$\dfrac{1}{f}=\dfrac{1}{48}+\dfrac{1}{16}$ \quad 1M\\$f=12$ cm \quad 1A')

u, v = 10, -40
f = flen(u, v)
s(1, 2, 3, r'一個物體放在一塊透鏡前 10 cm 處，形成一個與物體在同一邊、距透鏡 40 cm 的虛像。求透鏡的焦距。',
  r'An object is placed 10 cm in front of a lens and forms a virtual image on the same side, 40 cm from the lens. Find the focal length of the lens.',
  r'$\dfrac{1}{f}=\dfrac{1}{10}+\dfrac{1}{-40}$ \quad 1M\\$f=%s$ cm \quad 1A' % sf(f),
  r'$\dfrac{1}{f}=\dfrac{1}{10}+\dfrac{1}{-40}$ \quad 1M\\$f=%s$ cm \quad 1A' % sf(f))

f, v = 9, 36
u = uobj(v, f); VALS.append((u, 12))
s(1, 2, 3, r'一塊焦距為 %s cm 的凸透鏡在距透鏡 %s cm 的屏幕上形成清晰的像。求物距。' % (nf(f), nf(v)),
  r'A convex lens of focal length %s cm forms a sharp image on a screen %s cm from the lens. Find the object distance.' % (nf(f), nf(v)),
  r'$\dfrac{1}{u}+\dfrac{1}{%s}=\dfrac{1}{%s}$ \quad 1M\\$u=%s$ cm \quad 1A' % (nf(v), nf(f), nf(u)),
  r'$\dfrac{1}{u}+\dfrac{1}{%s}=\dfrac{1}{%s}$ \quad 1M\\$u=%s$ cm \quad 1A' % (nf(v), nf(f), nf(u)))

s(1, 2, 3, r'一個高 7.5 cm 的物體放在一塊凸透鏡前 50 cm 處，在距透鏡 20 cm 的屏幕上形成清晰的像。求像高。',
  r'An object 7.5 cm tall is placed 50 cm in front of a convex lens and forms a sharp image on a screen 20 cm from the lens. Find the height of the image.',
  r'$m=\dfrac{20}{50}=0.4$ \quad 1M\\像高 $=0.4\times7.5=3.0$ cm \quad 1A',
  r'$m=\dfrac{20}{50}=0.4$ \quad 1M\\Image height $=0.4\times7.5=3.0$ cm \quad 1A')

# 中
f, u = 7.5, 5.0
v = vimg(u, f); m = -v / u; VALS += [(v, -15), (m, 3)]
s(2, 3, 4, r'一塊焦距為 7.5 cm 的凸透鏡用作放大鏡，物體放在透鏡前 5.0 cm 處。求像距 $v$（採用「實正虛負」）及像的放大率。',
  r'A convex lens of focal length 7.5 cm is used as a magnifying glass with the object 5.0 cm in front of it. Find the image distance $v$ (real-is-positive convention) and the magnification.',
  r'$\dfrac{1}{5.0}+\dfrac{1}{v}=\dfrac{1}{7.5}$ \quad 1M\\$v=-15$ cm \quad 1A\\$m=\dfrac{15}{5.0}=3$ \quad 1A',
  r'$\dfrac{1}{5.0}+\dfrac{1}{v}=\dfrac{1}{7.5}$ \quad 1M\\$v=-15$ cm \quad 1A\\$m=\dfrac{15}{5.0}=3$ \quad 1A')

f, m = -16, 0.2
u = (1 - 1 / m) * f; v = -m * u; VALS += [(u, 64), (v, -12.8)]
s(2, 3, 4, r'一塊焦距為 16 cm 的凹透鏡形成一個物體的像，像高是物高的 $\dfrac{1}{5}$。求物距及像距。',
  r'A concave lens of focal length 16 cm forms an image of an object. The image height is $\dfrac{1}{5}$ of the object height. Find the object distance and the image distance.',
  r'$v=-\dfrac{u}{5}$：$\dfrac{1}{u}-\dfrac{5}{u}=\dfrac{1}{-16}$ \quad 1M\\$u=64$ cm \quad 1A\\$v=-12.8$ cm \quad 1A',
  r'$v=-\dfrac{u}{5}$: $\dfrac{1}{u}-\dfrac{5}{u}=\dfrac{1}{-16}$ \quad 1M\\$u=64$ cm \quad 1A\\$v=-12.8$ cm \quad 1A')

u, v = 32, 48
f = flen(u, v); VALS.append((f, 19.2))
s(2, 3, 4, r'一個物體放在一塊凸透鏡前 32 cm 處，在透鏡另一邊 48 cm 的屏幕上形成清晰的像。求透鏡的焦距及像的放大率。',
  r'An object is placed 32 cm in front of a convex lens and forms a sharp image on a screen 48 cm from the lens on the other side. Find the focal length of the lens and the magnification of the image.',
  r'$\dfrac{1}{f}=\dfrac{1}{32}+\dfrac{1}{48}$ \quad 1M\\$f=19.2$ cm \quad 1A\\$m=\dfrac{48}{32}=1.5$ \quad 1A',
  r'$\dfrac{1}{f}=\dfrac{1}{32}+\dfrac{1}{48}$ \quad 1M\\$f=19.2$ cm \quad 1A\\$m=\dfrac{48}{32}=1.5$ \quad 1A')

f, u = 3.0, 200
v = vimg(u, f)
s(2, 2, 3, r'一部照相機的鏡頭可看成一塊焦距為 3.0 cm 的凸透鏡。拍攝一個距鏡頭 2.0 m 的物體時，鏡頭與感光元件的距離是多少？',
  r'The lens of a camera can be taken as a convex lens of focal length 3.0 cm. When it photographs an object 2.0 m from the lens, what is the distance between the lens and the sensor?',
  r'$\dfrac{1}{200}+\dfrac{1}{v}=\dfrac{1}{3.0}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v),
  r'$\dfrac{1}{200}+\dfrac{1}{v}=\dfrac{1}{3.0}$ \quad 1M\\$v=%s$ cm \quad 1A' % sf(v))

f, v, h = 8.0, 240, 2.0
u = uobj(v, f); m = v / u; VALS.append((m, 29))
s(2, 3, 4, r'一部投影機的鏡頭可看成一塊焦距為 8.0 cm 的凸透鏡，屏幕距鏡頭 2.4 m。一張高 2.0 cm 的幻燈片在屏幕上形成清晰的像。求幻燈片與鏡頭的距離及屏幕上像的高度。',
  r'The lens of a projector can be taken as a convex lens of focal length 8.0 cm, and the screen is 2.4 m from the lens. A slide 2.0 cm tall forms a sharp image on the screen. Find the distance between the slide and the lens, and the height of the image on the screen.',
  r'$\dfrac{1}{u}+\dfrac{1}{240}=\dfrac{1}{8.0}$ \quad 1M\\$u=%s$ cm \quad 1A\\$m=\dfrac{240}{%s}=29$，像高 $=58$ cm \quad 1A' % (sf(u), sf(u, 4)),
  r'$\dfrac{1}{u}+\dfrac{1}{240}=\dfrac{1}{8.0}$ \quad 1M\\$u=%s$ cm \quad 1A\\$m=\dfrac{240}{%s}=29$, image height $=58$ cm \quad 1A' % (sf(u), sf(u, 4)))

f, m = -9, 0.5
u = (1 - 1 / m) * f; v = -m * u; VALS += [(u, 9), (v, -4.5)]
s(2, 3, 4, r'一塊焦距為 9.0 cm 的凹透鏡形成一個物體的像，像高是物高的一半。求物距及像距（採用「實正虛負」）。',
  r'A concave lens of focal length 9.0 cm forms an image of an object. The image is half as tall as the object. Find the object distance and the image distance (real-is-positive convention).',
  r'$v=-\dfrac{u}{2}$：$\dfrac{1}{u}-\dfrac{2}{u}=\dfrac{1}{-9.0}$ \quad 1M\\$u=9.0$ cm \quad 1A\\$v=-4.5$ cm \quad 1A',
  r'$v=-\dfrac{u}{2}$: $\dfrac{1}{u}-\dfrac{2}{u}=\dfrac{1}{-9.0}$ \quad 1M\\$u=9.0$ cm \quad 1A\\$v=-4.5$ cm \quad 1A')

f, m = 20, 4
u = f * (1 - 1 / m); v = -m * u; VALS += [(u, 15), (v, -60)]
s(2, 3, 4, r'用一塊焦距為 20 cm 的凸透鏡觀看一個物體，看到一個正立的像，像高是物高的 4 倍。求物距及像距（採用「實正虛負」）。',
  r'An object is viewed through a convex lens of focal length 20 cm, and an upright image 4 times as tall as the object is seen. Find the object distance and the image distance (real-is-positive convention).',
  r'正立的像是虛像，$v=-4u$：$\dfrac{1}{u}-\dfrac{1}{4u}=\dfrac{1}{20}$ \quad 1M\\$u=15$ cm \quad 1A\\$v=-60$ cm \quad 1A',
  r'An upright image is virtual, $v=-4u$: $\dfrac{1}{u}-\dfrac{1}{4u}=\dfrac{1}{20}$ \quad 1M\\$u=15$ cm \quad 1A\\$v=-60$ cm \quad 1A')

f, u = -15, 10
v = vimg(u, f); VALS += [(v, -6), (1 / (1 / 15 - 1 / 10), -30)]
s(2, 2, 3, r'一個物體放在一塊焦距為 15 cm 的凹透鏡前 10 cm 處。一名學生寫下 $\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{10}$，得出 $v=-30$ cm。指出學生的錯誤，並求正確的像距。',
  r'An object is placed 10 cm in front of a concave lens of focal length 15 cm. A student writes $\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{10}$ and obtains $v=-30$ cm. Point out the student’s mistake and find the correct image distance.',
  r'凹透鏡的焦距應取 $-15$ cm \quad 1\\$\dfrac{1}{v}=\dfrac{1}{-15}-\dfrac{1}{10}$，$v=-6.0$ cm \quad 1A',
  r'The focal length of a concave lens should be $-15$ cm \quad 1\\$\dfrac{1}{v}=\dfrac{1}{-15}-\dfrac{1}{10}$, $v=-6.0$ cm \quad 1A')

f, m = 18, 1.8
u = f * (1 + 1 / m); v = m * u; VALS += [(u, 28), (v, 50.4)]
s(2, 3, 4, r'一塊焦距為 18 cm 的凸透鏡在屏幕上形成一個倒立的像，像高是物高的 1.8 倍。求透鏡與屏幕的距離。',
  r'A convex lens of focal length 18 cm forms an inverted image on a screen. The image is 1.8 times as tall as the object. Find the distance between the lens and the screen.',
  r'$v=1.8u$：$\dfrac{1}{u}+\dfrac{1}{1.8u}=\dfrac{1}{18}$ \quad 1M\\$u=28$ cm \quad 1A\\$v=1.8\times28=50.4$ cm \quad 1A',
  r'$v=1.8u$: $\dfrac{1}{u}+\dfrac{1}{1.8u}=\dfrac{1}{18}$ \quad 1M\\$u=28$ cm \quad 1A\\$v=1.8\times28=50.4$ cm \quad 1A')

f, u = 4.5, 600
v = vimg(u, f)
s(2, 2, 3, r'一部手機的鏡頭可看成一塊焦距為 4.5 mm 的凸透鏡。拍攝很遠的景物時，鏡頭與感光元件相距 4.5 mm。改為拍攝距鏡頭 60 cm 的人時，鏡頭要移離感光元件多少？',
  r'The camera lens of a mobile phone can be taken as a convex lens of focal length 4.5 mm. For very distant scenes the lens is 4.5 mm from the sensor. When it photographs a person 60 cm from the lens instead, how far must the lens move away from the sensor?',
  r'$\dfrac{1}{600}+\dfrac{1}{v}=\dfrac{1}{4.5}$，$v=%s$ mm \quad 1M\\移動 $%s$ mm \quad 1A' % (sf(v, 4), sf(v - f, 2)),
  r'$\dfrac{1}{600}+\dfrac{1}{v}=\dfrac{1}{4.5}$, $v=%s$ mm \quad 1M\\It moves $%s$ mm \quad 1A' % (sf(v, 4), sf(v - f, 2)))

# 難
D, f = 64, 12
r = math.sqrt(D * D - 4 * f * D); VALS += [((D - r) / 2, 16), ((D + r) / 2, 48)]
s(3, 3, 5, r'一個物體與一塊屏幕相距 64 cm，兩者固定不動。一塊焦距為 12 cm 的凸透鏡放在兩者之間。求透鏡與物體之間所有可能的距離，使屏幕上出現清晰的像。',
  r'An object and a screen are 64 cm apart and fixed. A convex lens of focal length 12 cm is placed between them. Find all possible distances between the lens and the object for which a sharp image appears on the screen.',
  r'$\dfrac{1}{u}+\dfrac{1}{64-u}=\dfrac{1}{12}$ \quad 1M\\$u^2-64u+768=0$ \quad 1M\\$u=16$ cm 或 48 cm \quad 1A',
  r'$\dfrac{1}{u}+\dfrac{1}{64-u}=\dfrac{1}{12}$ \quad 1M\\$u^2-64u+768=0$ \quad 1M\\$u=16$ cm or 48 cm \quad 1A')

f = -30
va, vb = vimg(15, f), vimg(60, f); VALS += [(va, -10), (vb, -20)]
s(3, 3, 4, r'一個物體沿主軸由一塊焦距為 30 cm 的凹透鏡前 15 cm 處移至 60 cm 處。求物體的像移動了多少，並說明像是移近還是移離透鏡。',
  r'An object is moved along the principal axis from 15 cm to 60 cm in front of a concave lens of focal length 30 cm. Find how far the image moves, and state whether it moves towards or away from the lens.',
  r'$u=15$ cm：$\dfrac{1}{v}=-\dfrac{1}{30}-\dfrac{1}{15}$，$v=-10$ cm \quad 1A\\$u=60$ cm：$\dfrac{1}{v}=-\dfrac{1}{30}-\dfrac{1}{60}$，$v=-20$ cm \quad 1A\\像移離透鏡 10 cm（移向焦點）\quad 1A',
  r'$u=15$ cm: $\dfrac{1}{v}=-\dfrac{1}{30}-\dfrac{1}{15}$, $v=-10$ cm \quad 1A\\$u=60$ cm: $\dfrac{1}{v}=-\dfrac{1}{30}-\dfrac{1}{60}$, $v=-20$ cm \quad 1A\\The image moves 10 cm away from the lens (towards the focus) \quad 1A')

d = 12
s(3, 3, 5, r'一塊凸透鏡能在兩個物體位置形成高度是物高 2 倍的像：一個是實像，另一個是虛像。兩個物體位置相距 12 cm。求透鏡的焦距。',
  r'A convex lens can form an image twice the height of the object at two object positions: one gives a real image and the other a virtual image. The two object positions are 12 cm apart. Find the focal length of the lens.',
  r'實像 $v=2u$：$\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{1}{f}$，$u=1.5f$ \quad 1M\\虛像 $v=-2u$：$\dfrac{1}{u}-\dfrac{1}{2u}=\dfrac{1}{f}$，$u=0.5f$ \quad 1M\\$1.5f-0.5f=f=12$ cm \quad 1A',
  r'Real image, $v=2u$: $\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{1}{f}$, $u=1.5f$ \quad 1M\\Virtual image, $v=-2u$: $\dfrac{1}{u}-\dfrac{1}{2u}=\dfrac{1}{f}$, $u=0.5f$ \quad 1M\\$1.5f-0.5f=f=12$ cm \quad 1A')
VALS += [(flen(1.5 * d, 3 * d), d), (flen(0.5 * d, -d), d)]

f, m = 24, 3
u = f * (1 - 1 / m); v = -m * u; VALS += [(u, 16), (v, -48)]
s(3, 3, 4, r'用一塊焦距為 24 cm 的凸透鏡觀看一個物體，看到一個正立的像，像高是物高的 3 倍。求物體與像之間的距離。',
  r'An object is viewed through a convex lens of focal length 24 cm, and an upright image 3 times as tall as the object is seen. Find the distance between the object and the image.',
  r'虛像 $v=-3u$：$\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{1}{24}$，$u=16$ cm \quad 1M\\$v=-48$ cm \quad 1A\\兩者在同一邊，距離 $=48-16=32$ cm \quad 1A',
  r'Virtual image, $v=-3u$: $\dfrac{1}{u}-\dfrac{1}{3u}=\dfrac{1}{24}$, $u=16$ cm \quad 1M\\$v=-48$ cm \quad 1A\\Both are on the same side, so the distance $=48-16=32$ cm \quad 1A')


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter(x['kind'] for x in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for i, x in enumerate(Q):
        assert x['diff'] in (1, 2, 3) and x['topic'] in TOPICS
        if x['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = x.get('opts_' + L) or x['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            o = x.get('opts_zh') or x['opts']
            assert o['ABCD'.index(x['answer'])] == x['_chk'], (i, x['_chk'])
        elif x['kind'] == 'SQ':
            assert 2 <= len(x['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in x['parts']) <= 8, i
        else:
            assert 2 <= x['marks'] <= 3, i
        for k, val in x.items():
            if isinstance(val, str):
                assert '<br' not in val and "\\'" not in val, (i, k)
    for a, b in VALS:
        assert abs(a - b) < 1e-6 * max(1, abs(b)), (a, b)
    d = Counter(x['diff'] for x in Q)
    a = Counter(x['answer'] for x in Q if x['kind'] == 'MC')
    nf_ = sum(1 for x in Q if x.get('fig') or x.get('fig_zh'))
    sqf = sum(1 for x in Q if x['kind'] == 'SQ' and (x.get('fig') or x.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf_, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
