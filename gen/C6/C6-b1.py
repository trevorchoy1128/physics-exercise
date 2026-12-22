import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb

TOPICS = {'em': {'zh': '電磁波譜', 'en': 'The electromagnetic spectrum'},
          'wave': {'zh': '光的波動本質及干涉條件', 'en': 'Wave nature of light and conditions for interference'}}
c = 3.0e8


def sci(x, sf=3):
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e, sf - 1)
    if abs(m) >= 10:
        m /= 10; e += 1
    return ('%.*f' % (sf - 1, m)) + r'\times10^{%d}' % e


def g(x, sf=3):
    """有效數字（保留尾 0，不用科學記數法）。"""
    if x == 0:
        return '0'
    e = math.floor(math.log10(abs(x)))
    d = sf - 1 - e
    v = round(x, d)
    if v != 0 and math.floor(math.log10(abs(v))) != e:
        e += 1; d -= 1; v = round(x, d)
    return ('%.*f' % (d, v)) if d > 0 else '%d' % round(v)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def T(body):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + body + r'\end{tikzpicture}'


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


O3 = {'zh': ['只有 (1) 和 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
      'en': ['(1) and (2) only', '(1) and (3) only', '(2) and (3) only', '(1), (2) and (3)']}


def o3(*keys):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return [zh[k] for k in keys], [en[k] for k in keys]


# ================= 圖 =================
def radar_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-0.6,0) -- (7.8,0);'
    for i in range(17):
        b += r'\draw[line width=0.3pt] (%.2f,0) -- (%.2f,-0.15);' % (-0.5 + 0.5 * i, -0.65 + 0.5 * i)
    # 雷達天線（碟形，開口向右上）
    b += r'\draw[thick] (0.3,0) -- (0.3,0.85);'
    b += r'\begin{scope}[shift={(0.3,1.15)},rotate=-40]\draw[thick] (-0.55,0.3) .. controls (-0.3,-0.35) and (0.3,-0.35) .. (0.55,0.3);\draw (0,-0.22) -- (0,0.35);\fill (0,0.35) circle (0.05);\end{scope}'
    b += r'\node[below,inner sep=4pt] at (0.3,-0.15) {%s};' % ('雷達' if zh else 'radar')
    # 飛機（側視）
    b += r'\draw[thick] (6.4,3.6) ellipse (0.85 and 0.14);'
    b += r'\draw[thick] (6.55,3.5) -- (6.15,3.05) -- (5.95,3.05) -- (6.15,3.5);'
    b += r'\draw[thick] (5.75,3.7) -- (5.55,4.05) -- (5.7,4.05) -- (5.95,3.72);'
    b += r'\node[right,inner sep=4pt] at (7.25,3.6) {%s};' % ('飛機' if zh else 'aircraft')
    b += ray(0.75, 1.6, 5.5, 3.75, 'thick,dashed')
    b += ray(5.75, 3.25, 0.95, 1.1, 'thick,dashed')
    b += r'\node[above left,font=\footnotesize,inner sep=2pt] at (3.0,2.65) {%s};' % ('微波脈衝' if zh else 'microwave pulse')
    b += r'\node[below right,font=\footnotesize,inner sep=2pt] at (3.6,2.05) {%s};' % ('回波' if zh else 'echo')
    return T(b)


def gps_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-3.6,0) .. controls (0,0.7) .. (3.6,0);'
    b += r'\node[below] at (0,0.25) {%s};' % ('地球表面' if zh else "Earth's surface")
    b += r'\fill (0,0.53) circle (0.07); \draw[thick] (0,0.53) -- (0,0.9); \draw[thick] (-0.18,0.9) -- (0.18,0.9);'
    b += r'\node[right,inner sep=4pt] at (0.15,0.75) {%s};' % ('GPS 接收器' if zh else 'GPS receiver')
    b += r'\draw[thick] (-0.25,4.3) rectangle (0.25,4.7); \draw (-1.05,4.42) rectangle (-0.25,4.58) (0.25,4.42) rectangle (1.05,4.58);'
    b += r'\node[above] at (0,4.7) {%s};' % ('GPS 衞星' if zh else 'GPS satellite')
    b += ray(0, 4.3, 0, 0.95, 'thick,dashed')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-2.4,0.48) -- (-2.4,4.5) node[midway,left,align=right] {$2.02\times10^{7}$ m};'
    b += r'\draw[gray] (-2.55,4.5) -- (-1.1,4.5); \draw[gray] (-2.55,0.48) -- (-0.2,0.53);'
    return T(b)


def spec_bar(lang):
    zh = lang == 'zh'
    names = (['無線電波', '微波', 'P', '可見光', '紫外線', 'Q', '$\\gamma$ 射線'] if zh else
             ['radio\\\\waves', 'micro-\\\\waves', 'P', 'visible\\\\light', 'ultra-\\\\violet', 'Q', '$\\gamma$-rays'])
    w = 1.55
    b = ''
    for i, n in enumerate(names):
        b += r'\draw[thick] (%.2f,0) rectangle (%.2f,1.0);' % (i * w, (i + 1) * w)
        b += r'\node[align=center,font=\footnotesize] at (%.3f,0.5) {%s};' % ((i + 0.5) * w, n)
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (0.3,-0.45) -- (%.2f,-0.45);' % (7 * w - 0.3)
    b += r'\node[below] at (%.3f,-0.5) {%s};' % (3.5 * w, '頻率增加' if zh else 'increasing frequency')
    return T(b)


def choc_fig(lang):
    zh = lang == 'zh'
    sp = 1.5   # 6.1 cm -> 1.5 單位
    b = r'\draw[thick,rounded corners=2pt] (0,0) rectangle (7.6,1.6);'
    xs = [0.9 + sp * i for i in range(5)]
    for i, x in enumerate(xs):
        b += r'\fill[black!25] (%.2f,0.8) ellipse (0.32 and 0.24); \draw (%.2f,0.8) ellipse (0.32 and 0.24);' % (x, x)
    b += r'\node[above right,inner sep=2pt,font=\footnotesize] at (7.6,1.6) {%s};' % ('朱古力' if zh else 'chocolate')
    b += r'\draw[gray] (%.2f,0.8) -- (%.2f,-0.75) (%.2f,0.8) -- (%.2f,-0.75);' % (xs[0], xs[0], xs[2], xs[2])
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.2f,-0.6) -- (%.2f,-0.6) node[midway,below] {12.2 cm};' % (xs[0], xs[2])
    b += r'\node[below right,font=\footnotesize,align=left] at (%.2f,-0.25) {%s};' % (xs[3] - 0.6, '灰色：熔化的位置' if zh else 'grey: melted spots')
    return T(b)


def two_bulbs_fig(lang):
    zh = lang == 'zh'
    b = bulb(0, 1.6, scale=1.0) + bulb(0, -0.6, scale=1.0)
    b += r'\node[left,inner sep=6pt] at (-0.45,1.6) {X}; \node[left,inner sep=6pt] at (-0.45,-0.6) {Y};'
    b += r'\draw[line width=1.6pt] (5.0,-1.6) -- (5.0,2.8);'
    b += r'\node[below] at (5.0,-1.6) {%s};' % ('白色屏幕' if zh else 'white screen')
    for y0 in (1.6, -0.6):
        for y1 in (2.2, 0.5, -1.0):
            b += ray(0.5, y0, 4.95, y1, 'line width=0.5pt')
    b += r'\node[font=\footnotesize] at (0,-2.0) {%s};' % ('兩個相同的燈泡' if zh else 'two identical bulbs')
    return T(b)


def block_fig(lang):
    zh = lang == 'zh'
    b = r'\fill[black!8] (2,0) rectangle (5.2,2.4); \draw[thick] (2,0) rectangle (5.2,2.4);'
    b += r'\node[below,font=\footnotesize] at (3.6,0) {%s};' % ('玻璃（折射率 1.60）' if zh else 'glass (refractive index 1.60)')
    b += ray(-1.8, 1.4, 2, 1.4) + ray(2, 1.4, 5.2, 1.4) + ray(5.2, 1.4, 7.4, 1.4)
    b += r'\node[above,font=\footnotesize] at (0.1,1.45) {%s};' % ('單色光' if zh else 'monochromatic light')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (2,2.75) -- (5.2,2.75) node[midway,above] {4.0 cm};'
    b += r'\draw[gray] (2,2.4) -- (2,2.9) (5.2,2.4) -- (5.2,2.9);'
    b += r'\node[above] at (6.3,1.45) {%s};' % ('空氣' if zh else 'air')
    return T(b)


def mw_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-0.9,0.7) rectangle (0.2,1.5); \draw[thick] (0.2,0.85) -- (0.6,0.7) -- (0.6,1.5) -- (0.2,1.35);'
    b += r'\node[below,align=center,font=\footnotesize] at (-0.2,0.65) {%s};' % ('微波發射器' if zh else 'microwave\\\\transmitter')
    # 金屬板與雙縫
    X = 3.0
    b += r'\fill (%.2f,-0.9) rectangle (%.2f,0.55); \fill (%.2f,0.85) rectangle (%.2f,1.35); \fill (%.2f,1.65) rectangle (%.2f,3.1);' % (X, X + 0.15, X, X + 0.15, X, X + 0.15)
    b += r'\node[above,font=\footnotesize] at (%.2f,3.1) {%s};' % (X + 0.07, '有兩道狹縫的金屬板' if zh else 'metal plate with two slits')
    b += ray(0.6, 1.1, X - 0.05, 1.1)
    # 接收器路徑
    b += r'\draw[dashed] (6.4,-0.9) -- (6.4,3.1);'
    b += r'\draw[thick] (6.4,1.9) circle (0.12); \draw[thick] (6.52,1.9) -- (7.1,1.9);'
    b += r'\node[right,font=\footnotesize] at (7.1,1.9) {%s};' % ('接收器' if zh else 'receiver')
    b += r'\draw[-{Stealth[length=1.8mm]}] (6.85,0.4) -- (6.85,-0.6); \draw[-{Stealth[length=1.8mm]}] (6.85,0.4) -- (6.85,1.4);'
    b += r'\node[right,font=\footnotesize,align=left] at (6.95,0.4) {%s};' % ('沿虛線移動' if zh else 'moved along\\\\the dashed line')
    return T(b)


def bell_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-2.2,0) -- (2.2,0); \fill[black!15] (-2.2,-0.3) rectangle (2.2,0); \draw[thick] (-2.2,-0.3) rectangle (2.2,0);'
    b += r'\draw[thick] (-1.8,0) -- (-1.8,2.0) arc[start angle=180,end angle=0,radius=1.8] -- (1.8,0);'
    b += r'\node[above] at (0,3.8) {%s};' % ('鐘罩' if zh else 'bell jar')
    # 電鈴
    b += r'\draw[thick] (-1.3,0) -- (-1.3,1.2); \draw[thick] (-1.75,1.2) arc[start angle=180,end angle=0,radius=0.45] -- cycle;'
    b += r'\draw (-0.9,1.55) -- (-0.55,1.9); \fill (-0.55,1.9) circle (0.07);'
    b += r'\node[below,font=\footnotesize] at (-1.0,-0.3) {%s};' % ('電鈴' if zh else 'electric bell')
    # 燈泡
    b += r'\draw[thick] (0.9,0) -- (0.9,0.55);' + bulb(0.9, 1.55, scale=1.0, rays=True)
    b += r'\node[below,font=\footnotesize] at (1.0,-0.3) {%s};' % ('燈泡' if zh else 'light bulb')
    # 抽氣管
    b += r'\draw[thick] (0.1,-0.3) -- (0.1,-0.9) -- (3.2,-0.9); \draw[thick] (-0.1,-0.3) -- (-0.1,-1.1) -- (3.2,-1.1);'
    b += r'\node[right,font=\footnotesize] at (3.2,-1.0) {%s};' % ('接真空泵' if zh else 'to vacuum pump')
    return T(b)


def spk_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-2.6,0.6) rectangle (-1.0,1.6); \node[align=center,font=\footnotesize] at (-1.8,1.1) {%s};' % ('訊號\\\\產生器' if zh else 'signal\\\\generator')
    for y in (2.2, 0.0):
        b += r'\draw[thick] (0.2,%.2f) rectangle (0.45,%.2f); \draw[thick] (0.45,%.2f) -- (0.8,%.2f) -- (0.8,%.2f) -- (0.45,%.2f);' % (y - 0.25, y + 0.25, y + 0.25, y + 0.5, y - 0.5, y - 0.25)
    b += r'\draw (-1.0,1.3) -- (-0.4,1.3) -- (-0.4,2.2) -- (0.2,2.2); \draw (-1.0,0.9) -- (-0.4,0.9) -- (-0.4,0.0) -- (0.2,0.0);'
    b += r'\node[above,font=\footnotesize] at (0.5,2.75) {%s};' % ('揚聲器 S$_1$' if zh else 'loudspeaker S$_1$')
    b += r'\node[below,font=\footnotesize] at (0.5,-0.55) {%s};' % ('揚聲器 S$_2$' if zh else 'loudspeaker S$_2$')
    b += r'\draw[dashed] (5.2,-0.9) -- (5.2,3.1);'
    b += r'\draw[thick] (5.2,1.6) circle (0.15); \draw[thick] (5.35,1.6) -- (5.9,1.6);'
    b += r'\node[right,font=\footnotesize] at (5.9,1.6) {%s};' % ('咪高峰' if zh else 'microphone')
    b += r'\draw[-{Stealth[length=1.8mm]}] (5.6,0.6) -- (5.6,-0.4); \draw[-{Stealth[length=1.8mm]}] (5.6,0.6) -- (5.6,1.2);'
    b += r'\node[right,font=\footnotesize] at (5.7,0.4) {%s};' % ('沿虛線移動' if zh else 'moved along the dashed line')
    return T(b)


def mz_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-1.6,-0.3) rectangle (-0.2,0.3); \node[font=\footnotesize] at (-0.9,0) {%s};' % ('激光' if zh else 'laser')
    S1, M1, M2, S2 = (1.4, 0), (1.4, 2.2), (4.6, 0), (4.6, 2.2)
    b += ray(-0.2, 0, S1[0], 0) + ray(S1[0], 0, M2[0], 0) + ray(S1[0], 0, S1[0], M1[1])
    b += ray(M1[0], M1[1], S2[0], S2[1]) + ray(M2[0], M2[1], S2[0], S2[1]) + ray(S2[0], S2[1], 7.0, 2.2)
    for (x, y), half in ((S1, True), (M1, False), (M2, False), (S2, True)):
        b += r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f);' % ('line width=1.2pt,dashed' if half else 'line width=2.2pt', x - 0.35, y - 0.35, x + 0.35, y + 0.35)
    b += r'\node[below right,font=\footnotesize] at (1.55,-0.2) {B$_1$}; \node[above left,font=\footnotesize] at (1.25,2.4) {M$_1$};'
    b += r'\node[below right,font=\footnotesize] at (4.75,-0.2) {M$_2$}; \node[above left,font=\footnotesize] at (4.45,2.4) {B$_2$};'
    b += r'\draw[line width=1.6pt] (7.0,1.2) -- (7.0,3.2); \node[below] at (7.0,1.2) {%s};' % ('屏幕' if zh else 'screen')
    return T(b)


Q = []

# ======================================================================
#  em — MC
# ======================================================================
l1 = c / 2.4e9
l2 = c / 102.4e6
f3 = c / 940e-9
l4 = c / 1.2e15
t10 = 2.0e7 / c
f12 = c / 0.21
d13 = c * 0.20e-3 / 2
yr = 365 * 24 * 3600
d14 = 4.2 * c * yr
f21a, f21b = c / 700e-9, c / 400e-9
f22 = 2400 / 1.0e-6; l22 = c / f22
t23 = 2 * 45e3 / c; r23 = 1 / t23
f24 = c / 250
l27 = c / 5.0e14
N30a, N30b = 1.5e3 / (c / 900e6), 1.5e3 / (c / 1800e6)

Q += [
 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': g(l1 * 100) + ' cm',
  'zh': r'一副藍牙耳機以頻率 2.4 GHz 的微波與手提電話通訊。這微波在空氣中的波長是多少？（空氣中電磁波的速率 $=3.0\times10^{8}$ m s$^{-1}$）',
  'en': r'A pair of Bluetooth earphones communicates with a mobile phone using microwaves of frequency 2.4 GHz. What is the wavelength of the microwaves in air? (Speed of electromagnetic waves in air $=3.0\times10^{8}$ m s$^{-1}$)',
  'opts': ['1.25 cm', g(l1 * 100) + ' cm', '125 cm', '8.0 m'], 'answer': 'B',
  'why_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{2.4\times10^{9}}=%s$ m $=%s$ cm。A 把 G 當作 $10^{10}$；C 把 G 當作 $10^{8}$；D 誤用 $\dfrac{f}{c}$。' % (g(l1), g(l1 * 100)),
  'why_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{2.4\times10^{9}}=%s$ m $=%s$ cm. A takes G as $10^{10}$; C takes G as $10^{8}$; D wrongly uses $\dfrac{f}{c}$.' % (g(l1), g(l1 * 100))},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': g(l2) + ' m',
  'zh': r'某 FM 電台以頻率 102.4 MHz 的無線電波廣播。這無線電波在空氣中的波長是多少？',
  'en': r'An FM radio station broadcasts using radio waves of frequency 102.4 MHz. What is the wavelength of the radio waves in air?',
  'opts': [g(c / 102.4e9) + ' m', g(c / 102.4e5) + ' m', g(l2) + ' m', g(c / 102.4e3) + ' m'], 'answer': 'C',
  'why_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{102.4\times10^{6}}=%s$ m。A 把 MHz 當作 $10^{9}$ Hz；B 把 MHz 當作 $10^{5}$ Hz；D 把 MHz 當作 kHz。' % g(l2),
  'why_en': r'$\lambda=\dfrac{3.0\times10^{8}}{102.4\times10^{6}}=%s$ m. A takes MHz as $10^{9}$ Hz; B takes MHz as $10^{5}$ Hz; D takes MHz as kHz.' % g(l2)},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': '$' + sci(f3) + '$ Hz',
  'zh': r'電視遙控器發出波長 940 nm 的紅外線。這紅外線的頻率是多少？',
  'en': r'A TV remote control emits infrared of wavelength 940 nm. What is the frequency of the infrared?',
  'opts': ['$' + sci(f3) + '$ Hz', '$' + sci(c / 940) + '$ Hz', '$' + sci(c / 940e-6) + '$ Hz', '$' + sci(940e-9 / c) + '$ Hz'], 'answer': 'A',
  'why_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{940\times10^{-9}}=%s$ Hz。B 沒有把 nm 換成 m；C 把 nm 當作 $\mu$m（$10^{-6}$ m）；D 誤用 $\dfrac{\lambda}{c}$。' % sci(f3),
  'why_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{940\times10^{-9}}=%s$ Hz. B does not convert nm to m; C takes nm as $\mu$m ($10^{-6}$ m); D wrongly uses $\dfrac{\lambda}{c}$.' % sci(f3)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '紫外線',
  'zh': r'某電磁波在真空中的頻率是 $1.2\times10^{15}$ Hz。它屬於哪一種電磁波？',
  'en': r'An electromagnetic wave has a frequency of $1.2\times10^{15}$ Hz in a vacuum. Which type of electromagnetic wave is it?',
  'opts_zh': ['可見光', '紫外線', 'X 射線', '紅外線'], 'opts_en': ['visible light', 'ultraviolet', 'X-rays', 'infrared'], 'answer': 'B',
  '_chk_en': 'ultraviolet',
  'why_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.2\times10^{15}}=%s$ m $=%s$ nm，比紫光（約 400 nm）短，但比 X 射線（約 $10^{-10}$ m）長得多，所以是紫外線。選 A 的同學以為 $10^{15}$ Hz 仍在可見光範圍（可見光約 $4\times10^{14}$ 至 $7.5\times10^{14}$ Hz）；紅外線頻率比可見光低。' % (sci(l4, 2), g(l4 * 1e9)),
  'why_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.2\times10^{15}}=%s$ m $=%s$ nm, shorter than violet light (about 400 nm) but much longer than X-rays (about $10^{-10}$ m), so it is ultraviolet. Those choosing A think $10^{15}$ Hz is still visible (visible light is about $4\times10^{14}$ to $7.5\times10^{14}$ Hz); infrared has a lower frequency than visible light.' % (sci(l4, 2), g(l4 * 1e9))},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': '紅外線 — 夜視鏡',
  'zh': r'以下哪一組電磁波與其用途配對正確？',
  'en': r'Which of the following pairs of electromagnetic wave and its use is correct?',
  'opts_zh': ['微波 — 拍攝骨骼影像', '$\\gamma$ 射線 — 電視遙控器', '無線電波 — 為手術器具消毒', '紅外線 — 夜視鏡'],
  'opts_en': ['microwaves — imaging bones', '$\\gamma$-rays — TV remote controls', 'radio waves — sterilising surgical tools', 'infrared — night-vision goggles'],
  'answer': 'D',
  'why_zh': r'夜視鏡探測物體發出的紅外線，D 正確。拍攝骨骼影像用 X 射線；遙控器用紅外線；為手術器具消毒用紫外線或 $\gamma$ 射線。',
  'why_en': r'Night-vision goggles detect the infrared given out by objects, so D is correct. Bones are imaged with X-rays; remote controls use infrared; surgical tools are sterilised with ultraviolet or $\gamma$-rays.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些有關微波爐的陳述是正確的？\par (1) 爐內的微波被食物中的水分子吸收，使食物變熱。\par (2) 爐門上的金屬網把微波反射回爐內，減少微波洩漏。\par (3) 爐內微波的速率比真空中的光速慢得多。',
  'en': r'Which of the following statements about a microwave oven is/are correct?\par (1) The microwaves in the oven are absorbed by water molecules in the food, so the food gets hot.\par (2) The metal mesh on the oven door reflects the microwaves back into the oven, reducing leakage.\par (3) The microwaves in the oven travel much more slowly than light in a vacuum.',
  'opts_zh': O3['zh'], 'opts_en': O3['en'], 'answer': 'A',
  'why_zh': r'(1) 正確：微波被食物中的水分子吸收而產生熱。(2) 正確：金屬網的網孔比微波波長（約 12 cm）小得多，微波會被反射。(3) 錯誤：微波是電磁波，在空氣中的速率約為 $3.0\times10^{8}$ m s$^{-1}$，與光速相同。',
  'why_en': r'(1) Correct: the microwaves are absorbed by water molecules in the food, producing heat. (2) Correct: the holes in the metal mesh are much smaller than the microwave wavelength (about 12 cm), so the microwaves are reflected. (3) Incorrect: microwaves are electromagnetic waves and travel at about $3.0\times10^{8}$ m s$^{-1}$ in air, the same as light.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': '紫外線',
  'zh': r'電焊時，焊接處會發出強烈的光。電焊工人必須戴上有深色濾光片的面罩，主要是保護眼睛免受哪一種輻射傷害（例如引致角膜發炎的「電焊眼」）？',
  'en': r'Arc welding gives out very intense light. Welders must wear a mask with a dark filter, mainly to protect their eyes from which radiation (which can cause "arc eye", an inflammation of the cornea)?',
  'opts_zh': ['無線電波', '微波', '紫外線', 'X 射線'], 'opts_en': ['radio waves', 'microwaves', 'ultraviolet', 'X-rays'], 'answer': 'C',
  '_chk_en': 'ultraviolet',
  'why_zh': r'電弧會發出強烈紫外線，紫外線會傷害眼睛的角膜，所以要戴面罩。電焊不會發出大量無線電波、微波或 X 射線。',
  'why_en': r'The welding arc gives out intense ultraviolet, which damages the cornea of the eye, so a mask is needed. Welding does not give out significant radio waves, microwaves or X-rays.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些有關 $\gamma$ 射線的陳述是正確的？\par (1) $\gamma$ 射線可用來殺死癌細胞。\par (2) $\gamma$ 射線可用來為已包裝的醫療用品消毒。\par (3) 一張薄紙已足以擋住 $\gamma$ 射線。',
  'en': r'Which of the following statements about $\gamma$-rays is/are correct?\par (1) $\gamma$-rays can be used to kill cancer cells.\par (2) $\gamma$-rays can be used to sterilise packaged medical supplies.\par (3) A thin sheet of paper is enough to stop $\gamma$-rays.',
  'opts_zh': o3('1', '12', '23', '123')[0], 'opts_en': o3('1', '12', '23', '123')[1], 'answer': 'B',
  'why_zh': r'(1)、(2) 正確：$\gamma$ 射線能量高，能殺死細胞（包括癌細胞和細菌），而且穿透力強，可穿過包裝為物品消毒。(3) 錯誤：$\gamma$ 射線穿透力極強，要用厚鉛或厚混凝土才能大幅減弱。',
  'why_en': r'(1) and (2) are correct: $\gamma$-rays are highly energetic and kill cells (including cancer cells and bacteria), and are penetrating enough to pass through packaging to sterilise the contents. (3) is incorrect: $\gamma$-rays are very penetrating; thick lead or thick concrete is needed to reduce them greatly.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$\\dfrac{1}{4}$ 倍',
  'zh': r'在真空中，電磁波 P 的頻率是電磁波 Q 的 4 倍。P 的波長是 Q 的多少倍？',
  'en': r'In a vacuum, the frequency of electromagnetic wave P is 4 times that of electromagnetic wave Q. How many times is the wavelength of P compared with that of Q?',
  'opts_zh': ['4 倍', '1 倍（相同）', '$\\dfrac{1}{4}$ 倍', '$\\dfrac{1}{16}$ 倍'], 'opts_en': ['4 times', '1 time (the same)', '$\\dfrac{1}{4}$ times', '$\\dfrac{1}{16}$ times'], 'answer': 'C',
  '_chk_en': '$\\dfrac{1}{4}$ times',
  'why_zh': r'在真空中 $c=f\lambda$ 對兩者相同，所以 $\lambda\propto\dfrac{1}{f}$，$\dfrac{\lambda_P}{\lambda_Q}=\dfrac{f_Q}{f_P}=\dfrac{1}{4}$。A 以為 $\lambda$ 與 $f$ 成正比；B 把「速率相同」誤當作「波長相同」；D 誤把關係當作平方反比。',
  'why_en': r'In a vacuum $c=f\lambda$ is the same for both, so $\lambda\propto\dfrac{1}{f}$ and $\dfrac{\lambda_P}{\lambda_Q}=\dfrac{f_Q}{f_P}=\dfrac{1}{4}$. A assumes $\lambda$ is proportional to $f$; B confuses "same speed" with "same wavelength"; D wrongly uses an inverse-square relation.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': g(t10 * 1e3) + ' ms',
  'zh': r'一顆 GPS 衞星位於某接收器正上方 $2.0\times10^{7}$ m。衞星發出的無線電訊號需要多少時間才到達接收器？',
  'en': r'A GPS satellite is $2.0\times10^{7}$ m directly above a receiver. How long does a radio signal from the satellite take to reach the receiver?',
  'opts': [g(t10 * 1e3 / 10) + ' ms', g(2 * t10 * 1e3) + ' ms', g(t10 * 1e4) + ' ms', g(t10 * 1e3) + ' ms'], 'answer': 'D',
  'why_zh': r'$t=\dfrac{d}{c}=\dfrac{2.0\times10^{7}}{3.0\times10^{8}}=%s$ s $=%s$ ms。A 和 C 換算 ms 時錯了 10 倍；B 誤把單程當作來回，多乘了 2。' % (g(t10), g(t10 * 1e3)),
  'why_en': r'$t=\dfrac{d}{c}=\dfrac{2.0\times10^{7}}{3.0\times10^{8}}=%s$ s $=%s$ ms. A and C are out by a factor of 10 in converting to ms; B treats the one-way trip as a round trip and multiplies by 2.' % (g(t10), g(t10 * 1e3))},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'雷暴時，小明看見閃電的同時，收音機發出「咔嚓」的雜音；約 3 s 後他才聽到雷聲。以下哪項是最好的解釋？',
  'en': r'During a thunderstorm, a student sees a flash of lightning and at the same moment hears a crackle from his radio. He hears the thunder about 3 s later. Which of the following is the best explanation?',
  'opts_zh': ['光和無線電波都是電磁波，在空氣中的速率相同，而且比聲速快得多。', '光比無線電波快，而無線電波比聲波快。', '無線電波能穿過雲層，聲波則不能。', '雷聲要經地面反射後才到達小明。'],
  'opts_en': ['Light and radio waves are both electromagnetic waves; they travel at the same speed in air, much faster than sound.', 'Light travels faster than radio waves, and radio waves travel faster than sound.', 'Radio waves can pass through clouds but sound cannot.', 'The thunder reaches the student only after reflecting from the ground.'],
  'answer': 'A',
  'why_zh': r'閃電同時發出光和無線電波，兩者都是電磁波，以約 $3.0\times10^{8}$ m s$^{-1}$ 傳播，所以同時到達；聲速只約 340 m s$^{-1}$，所以雷聲遲到。B 錯在以為不同電磁波速率不同；C、D 不能解釋時間差。',
  'why_en': r'Lightning gives out light and radio waves at the same time. Both are electromagnetic waves travelling at about $3.0\times10^{8}$ m s$^{-1}$, so they arrive together; sound travels at only about 340 m s$^{-1}$, so the thunder arrives later. B wrongly assumes different electromagnetic waves have different speeds; C and D do not explain the time delay.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$' + sci(f12) + '$ Hz',
  'zh': r'射電望遠鏡接收太空中氫原子發出、在真空中波長為 21 cm 的電磁波。這電磁波的頻率是多少？',
  'en': r'A radio telescope receives electromagnetic waves of wavelength 21 cm in a vacuum emitted by hydrogen atoms in space. What is the frequency of these waves?',
  'opts': ['$' + sci(c / 21) + '$ Hz', '$' + sci(c / 2.1) + '$ Hz', '$' + sci(c / 0.021) + '$ Hz', '$' + sci(f12) + '$ Hz'], 'answer': 'D',
  'why_zh': r'$\lambda=21$ cm $=0.21$ m，$f=\dfrac{3.0\times10^{8}}{0.21}=%s$ Hz。A 把 21 cm 當作 21 m；B 當作 2.1 m；C 當作 2.1 cm。' % sci(f12),
  'why_en': r'$\lambda=21$ cm $=0.21$ m, $f=\dfrac{3.0\times10^{8}}{0.21}=%s$ Hz. A takes 21 cm as 21 m; B as 2.1 m; C as 2.1 cm.' % sci(f12)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '%d km' % round(d13 / 1e3),
  'zh': r'機場雷達向一架飛機發出微波脈衝，$0.20$ ms 後收到由飛機反射回來的回波。飛機與雷達相距多遠？',
  'en': r'An airport radar sends a microwave pulse towards an aircraft and receives the echo reflected from the aircraft $0.20$ ms later. How far is the aircraft from the radar?',
  'opts': ['%d km' % round(2 * d13 / 1e3), '%d km' % round(d13 / 1e3), '%d km' % round(d13 / 2e3), '3.0 km'], 'answer': 'B',
  'why_zh': r'0.20 ms 是來回時間，距離 $=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.20\times10^{-3})}{2}=%s$ m $=%s$ km。A 沒有除以 2；C 除了兩次 2；D 換算 ms 時錯了 10 倍。' % (sci(d13, 2), '%d' % round(d13 / 1e3)),
  'why_en': r'0.20 ms is the round-trip time, so distance $=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.20\times10^{-3})}{2}=%s$ m $=%s$ km. A does not divide by 2; C divides by 2 twice; D is out by a factor of 10 in converting ms.' % (sci(d13, 2), '%d' % round(d13 / 1e3))},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$' + sci(d14) + '$ m',
  'zh': r'一光年是光在真空中一年所走的距離。比鄰星與地球相距約 4.2 光年，即約多少米？（一年取 365 日）',
  'en': r'A light-year is the distance travelled by light in a vacuum in one year. Proxima Centauri is about 4.2 light-years from the Earth. About how many metres is this? (Take one year as 365 days.)',
  'opts': ['$' + sci(d14) + '$ m', '$' + sci(4.2 * c) + '$ m', '$' + sci(4.2 * c * 365 * 24) + '$ m', '$' + sci(4.2 * c * 365 * 3600) + '$ m'], 'answer': 'A',
  'why_zh': r'1 年 $=365\times24\times3600=%s$ s，距離 $=4.2\times(3.0\times10^{8})\times(%s)=%s$ m。B 只用了 1 s；C 漏乘 3600（以小時計）；D 漏乘 24。' % (sci(yr), sci(yr), sci(d14)),
  'why_en': r'1 year $=365\times24\times3600=%s$ s, so distance $=4.2\times(3.0\times10^{8})\times(%s)=%s$ m. B uses only 1 s; C omits the factor 3600 (works in hours); D omits the factor 24.' % (sci(yr), sci(yr), sci(d14))},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'家中的 Wi-Fi 路由器同時用 2.4 GHz 和 5.0 GHz 兩個頻段傳送訊號。以下哪些陳述是正確的？\par (1) 5.0 GHz 訊號的波長較短。\par (2) 兩種訊號在空氣中的速率相同。\par (3) 5.0 GHz 訊號繞過牆壁的衍射較明顯。',
  'en': r'A home Wi-Fi router sends signals in two bands, 2.4 GHz and 5.0 GHz. Which of the following statements is/are correct?\par (1) The 5.0 GHz signal has a shorter wavelength.\par (2) The two signals travel at the same speed in air.\par (3) The 5.0 GHz signal diffracts more noticeably around walls.',
  'opts_zh': o3('1', '3', '12', '23')[0], 'opts_en': o3('1', '3', '12', '23')[1], 'answer': 'C',
  'why_zh': r'(1) 正確：$c$ 相同，頻率較高的波長較短（2.4 GHz 約 12.5 cm，5.0 GHz 約 6.0 cm）。(2) 正確：兩者都是電磁波。(3) 錯誤：波長較長的 2.4 GHz 訊號衍射較明顯，所以較易繞過障礙物。',
  'why_en': r'(1) Correct: with the same $c$, the higher frequency has the shorter wavelength (2.4 GHz: about 12.5 cm; 5.0 GHz: about 6.0 cm). (2) Correct: both are electromagnetic waves. (3) Incorrect: the 2.4 GHz signal, with the longer wavelength, diffracts more and passes around obstacles more easily.'},

 {'kind': 'MC', 'diff': 3, 'topic': 'em',
  'zh': r'住在山谷的居民發現，收音機在山後仍能清楚接收波長約 1500 m 的長波電台，卻接收不到波長約 0.5 m 的電視訊號。最主要的原因是',
  'en': r'Residents in a valley find that their radios behind a hill can still receive a long-wave station (wavelength about 1500 m) clearly, but they cannot receive TV signals of wavelength about 0.5 m. The main reason is that',
  'opts_zh': ['長波在空氣中的速率較高。', '長波的波長與山丘的大小相若，繞過山丘時衍射較顯著。', '長波的頻率較高，能穿過山丘。', '長波被山丘反射回山谷。'],
  'opts_en': ['long waves travel faster in air.', 'the wavelength of the long waves is comparable to the size of the hill, so they diffract more around it.', 'long waves have a higher frequency and can pass through the hill.', 'long waves are reflected by the hill back into the valley.'],
  'answer': 'B',
  'why_zh': r'波長與障礙物大小相若時衍射最明顯。長波波長很長，能繞過山丘到達山後；電視訊號波長短，衍射不明顯，山後成為「陰影區」。A 錯：所有電磁波速率相同；C 錯：長波頻率較低；D 被山反射的波不會到達山後。',
  'why_en': r'Diffraction is most noticeable when the wavelength is comparable to the size of the obstacle. The long waves bend round the hill to reach the far side; the short-wavelength TV signals hardly diffract, so the far side is in a "shadow". A is wrong: all electromagnetic waves have the same speed; C is wrong: long waves have a lower frequency; D: waves reflected by the hill do not reach the far side.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些有關 X 射線和 $\gamma$ 射線的陳述是正確的？\par (1) 兩者都能穿過人體的軟組織。\par (2) $\gamma$ 射線由放射性物質的原子核發出。\par (3) 高速電子撞擊金屬靶時會產生 X 射線。',
  'en': r'Which of the following statements about X-rays and $\gamma$-rays is/are correct?\par (1) Both can pass through the soft tissues of the human body.\par (2) $\gamma$-rays are emitted by the nuclei of radioactive substances.\par (3) X-rays are produced when fast-moving electrons hit a metal target.',
  'opts_zh': O3['zh'], 'opts_en': O3['en'], 'answer': 'D',
  'why_zh': r'三句都正確：兩者波長極短、穿透力強；$\gamma$ 射線來自原子核；X 光管以高速電子撞擊金屬靶產生 X 射線。兩者的分別主要在於來源，波長範圍有重疊。',
  'why_en': r'All three are correct: both have very short wavelengths and are penetrating; $\gamma$-rays come from nuclei; an X-ray tube produces X-rays by firing fast electrons at a metal target. They differ mainly in their source; their wavelength ranges overlap.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些是紅外線的用途？\par (1) 耳溫槍量度體溫\par (2) 經光纖傳送互聯網數據\par (3) 令鈔票上的螢光油墨發光以辨別偽鈔',
  'en': r'Which of the following are uses of infrared?\par (1) measuring body temperature with an ear thermometer\par (2) sending internet data through optical fibres\par (3) making fluorescent ink on banknotes glow to detect forgeries',
  'opts_zh': o3('1', '12', '13', '23')[0], 'opts_en': o3('1', '12', '13', '23')[1], 'answer': 'B',
  'why_zh': r'(1) 耳溫槍探測耳道發出的紅外線。(2) 光纖通訊一般用波長約 1300 nm 至 1550 nm 的紅外線。(3) 令螢光油墨發光的是紫外線，不是紅外線。',
  'why_en': r'(1) An ear thermometer detects the infrared emitted by the ear canal. (2) Optical fibre communication usually uses infrared of wavelength about 1300 nm to 1550 nm. (3) Fluorescent ink is made to glow by ultraviolet, not infrared.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': '紫外線',
  'zh': r'大氣中的臭氧層吸收了太陽發出的大部分哪一種輻射，減少我們皮膚曬傷及患皮膚癌的風險？',
  'en': r'The ozone layer in the atmosphere absorbs most of which radiation from the Sun, reducing our risk of sunburn and skin cancer?',
  'opts_zh': ['紅外線', '可見光', '紫外線', '無線電波'], 'opts_en': ['infrared', 'visible light', 'ultraviolet', 'radio waves'], 'answer': 'C',
  '_chk_en': 'ultraviolet',
  'why_zh': r'臭氧層吸收大部分紫外線。紫外線會令皮膚曬傷及增加患皮膚癌的風險。紅外線主要令人感到溫暖；可見光和無線電波大部分可穿過大氣。',
  'why_en': r'The ozone layer absorbs most ultraviolet, which causes sunburn and increases the risk of skin cancer. Infrared mainly makes us feel warm; visible light and radio waves mostly pass through the atmosphere.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'以下哪一組電磁輻射與其過量照射的危害配對\textbf{不}正確？',
  'en': r'Which of the following pairs of electromagnetic radiation and the hazard of overexposure is \textbf{not} correct?',
  'opts_zh': ['紫外線 — 皮膚曬傷，增加患皮膚癌的風險', 'X 射線 — 破壞活細胞', '紅外線 — 灼傷皮膚', '電台廣播的無線電波 — 令皮膚曬黑'],
  'opts_en': ['ultraviolet — sunburn, higher risk of skin cancer', 'X-rays — damage to living cells', 'infrared — burns to the skin', 'radio waves from broadcasting — tanning of the skin'],
  'answer': 'D',
  'why_zh': r'令皮膚曬黑的是紫外線；電台廣播的無線電波強度低、頻率低，不會令皮膚曬黑。A、B、C 的配對都正確。',
  'why_en': r'Skin tanning is caused by ultraviolet; radio waves from broadcasting are weak and of low frequency and do not tan the skin. A, B and C are correct pairs.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$%s$ 至 $%s$ Hz' % (sci(f21a), sci(f21b)),
  'zh': r'可見光在真空中的波長範圍約為 400 nm 至 700 nm。可見光的頻率範圍約為',
  'en': r'Visible light has wavelengths from about 400 nm to 700 nm in a vacuum. The frequency range of visible light is about',
  'opts_zh': ['$%s$ 至 $%s$ Hz' % (sci(f21a), sci(f21b)), '$%s$ 至 $%s$ Hz' % (sci(c / 700), sci(c / 400)), '$%s$ 至 $%s$ Hz' % (sci(400e-9 / c), sci(700e-9 / c)), '$%s$ 至 $%s$ Hz' % (sci(c / 700e-6), sci(c / 400e-6))],
  'opts_en': ['$%s$ to $%s$ Hz' % (sci(f21a), sci(f21b)), '$%s$ to $%s$ Hz' % (sci(c / 700), sci(c / 400)), '$%s$ to $%s$ Hz' % (sci(400e-9 / c), sci(700e-9 / c)), '$%s$ to $%s$ Hz' % (sci(c / 700e-6), sci(c / 400e-6))],
  'answer': 'A',
  'why_zh': r'$f=\dfrac{c}{\lambda}$：$\dfrac{3.0\times10^{8}}{700\times10^{-9}}=%s$ Hz，$\dfrac{3.0\times10^{8}}{400\times10^{-9}}=%s$ Hz。B 沒有換算 nm；C 誤用 $\dfrac{\lambda}{c}$；D 把 nm 當作 $\mu$m。' % (sci(f21a), sci(f21b)),
  'why_en': r'$f=\dfrac{c}{\lambda}$: $\dfrac{3.0\times10^{8}}{700\times10^{-9}}=%s$ Hz and $\dfrac{3.0\times10^{8}}{400\times10^{-9}}=%s$ Hz. B does not convert nm; C wrongly uses $\dfrac{\lambda}{c}$; D takes nm as $\mu$m.' % (sci(f21a), sci(f21b))},

 {'kind': 'MC', 'diff': 3, 'topic': 'em', '_chk': g(l22) + ' m',
  'zh': r'某電磁波在空氣中傳播時，空間中某一點的電場在 1.0 $\mu$s 內完成 2400 次振動。這電磁波的波長是多少？',
  'en': r'As an electromagnetic wave travels in air, the electric field at a point completes 2400 oscillations in 1.0 $\mu$s. What is the wavelength of the wave?',
  'opts': ['125 m', g(f22 / c, 2) + ' m', g(l22) + ' m', '$' + sci(c / 2.4e12) + '$ m'], 'answer': 'C',
  'why_zh': r'$f=\dfrac{2400}{1.0\times10^{-6}}=%s$ Hz，$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{%s}=%s$ m。A 把 $\mu$s 當作 ms（$f=2.4\times10^{6}$ Hz）；B 誤用 $\dfrac{f}{c}$；D 把 $\mu$s 當作 ns。' % (sci(f22, 2), sci(f22, 2), g(l22)),
  'why_en': r'$f=\dfrac{2400}{1.0\times10^{-6}}=%s$ Hz, $\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{%s}=%s$ m. A takes $\mu$s as ms ($f=2.4\times10^{6}$ Hz); B wrongly uses $\dfrac{f}{c}$; D takes $\mu$s as ns.' % (sci(f22, 2), sci(f22, 2), g(l22))},

 {'kind': 'MC', 'diff': 3, 'topic': 'em', '_chk': '$' + sci(r23) + '$',
  'zh': r'某雷達要偵測最遠 45 km 的目標。為免混淆，雷達每發出一個脈衝後，要等最遠目標的回波返回才發出下一個脈衝。雷達每秒最多可發出多少個脈衝？',
  'en': r'A radar is designed to detect targets up to 45 km away. To avoid confusion, after sending each pulse it waits for the echo from the farthest target to return before sending the next pulse. What is the maximum number of pulses it can send per second?',
  'opts': ['$' + sci(2 * r23) + '$', '$' + sci(1 / (2 * 45 / c)) + '$', '$' + sci(r23 / 2) + '$', '$' + sci(r23) + '$'], 'answer': 'D',
  'why_zh': r'回波來回時間 $t=\dfrac{2\times45\times10^{3}}{3.0\times10^{8}}=%s$ s，每秒最多 $\dfrac{1}{t}=%s$ 個脈衝。A 只計單程；B 沒有把 km 換成 m；C 把來回距離再多乘了 2。' % (sci(t23, 2), sci(r23)),
  'why_en': r'Round-trip time $t=\dfrac{2\times45\times10^{3}}{3.0\times10^{8}}=%s$ s, so at most $\dfrac{1}{t}=%s$ pulses per second. A uses the one-way distance only; B does not convert km to m; C doubles the round-trip distance again.' % (sci(t23, 2), sci(r23))},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$' + sci(f24, 2) + '$',
  'zh': r'某無線電波在空氣中的波長是 250 m。每秒有多少個波峰經過空間中某一點？',
  'en': r'A radio wave has a wavelength of 250 m in air. How many crests pass a point in space each second?',
  'opts': ['$' + sci(f24, 2) + '$', '$' + sci(250 / c, 2) + '$', '$' + sci(250 * c, 2) + '$', '$' + sci(f24 / 1e3, 2) + '$'], 'answer': 'A',
  'why_zh': r'每秒經過的波峰數就是頻率：$f=\dfrac{3.0\times10^{8}}{250}=%s$ Hz。B 誤用 $\dfrac{\lambda}{c}$；C 誤用 $c\lambda$；D 在換算時多除了 1000。' % sci(f24, 2),
  'why_en': r'The number of crests passing per second is the frequency: $f=\dfrac{3.0\times10^{8}}{250}=%s$ Hz. B wrongly uses $\dfrac{\lambda}{c}$; C wrongly uses $c\lambda$; D wrongly divides by 1000.' % sci(f24, 2)},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': 'X 射線',
  'zh': r'某電磁波的波長與原子的大小（約 $1\times10^{-10}$ m）相若。它最可能是',
  'en': r'An electromagnetic wave has a wavelength similar to the size of an atom (about $1\times10^{-10}$ m). It is most likely',
  'opts_zh': ['紫外線', 'X 射線', '微波', '紅外線'], 'opts_en': ['ultraviolet', 'X-rays', 'microwaves', 'infrared'], 'answer': 'B', '_chk_en': 'X-rays',
  'why_zh': r'X 射線的波長約為 $10^{-11}$ 至 $10^{-8}$ m，與原子大小相若。紫外線約 $10^{-8}$ 至 $4\times10^{-7}$ m；紅外線約 $10^{-6}$ 至 $10^{-3}$ m；微波約 $10^{-3}$ 至 $10^{-1}$ m。',
  'why_en': r'X-rays have wavelengths of about $10^{-11}$ to $10^{-8}$ m, similar to the size of an atom. Ultraviolet: about $10^{-8}$ to $4\times10^{-7}$ m; infrared: about $10^{-6}$ to $10^{-3}$ m; microwaves: about $10^{-3}$ to $10^{-1}$ m.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些陳述對所有電磁波都正確？\par (1) 電磁波會傳遞能量。\par (2) 電磁波在真空中的頻率都相同。\par (3) 電磁波可以被反射。',
  'en': r'Which of the following statements is/are true for all electromagnetic waves?\par (1) They transfer energy.\par (2) They all have the same frequency in a vacuum.\par (3) They can be reflected.',
  'opts_zh': o3('12', '23', '13', '123')[0], 'opts_en': o3('12', '23', '13', '123')[1], 'answer': 'C',
  'why_zh': r'(1)、(3) 正確：所有波都傳遞能量，也可以被反射。(2) 錯誤：在真空中相同的是速率，不是頻率；不同電磁波的頻率不同。',
  'why_en': r'(1) and (3) are correct: all waves transfer energy and can be reflected. (2) is incorrect: what is the same in a vacuum is the speed, not the frequency; different electromagnetic waves have different frequencies.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': g(l27 * 1e9) + ' nm',
  'zh': r'某單色光在空氣中的頻率是 $5.0\times10^{14}$ Hz。它在空氣中的波長是多少？',
  'en': r'A monochromatic light has a frequency of $5.0\times10^{14}$ Hz in air. What is its wavelength in air?',
  'opts': ['60 nm', '6000 nm', '$' + sci(5.0e14 / c * 1e-9 * 1e9, 2) + '$ nm', g(l27 * 1e9) + ' nm'], 'answer': 'D',
  'why_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=%s$ m $=%s$ nm。A、B 在換算 nm（$10^{-9}$ m）時錯了 10 倍；C 誤用 $\dfrac{f}{c}$ 並把結果當作 nm。' % (sci(l27, 2), g(l27 * 1e9)),
  'why_en': r'$\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=%s$ m $=%s$ nm. A and B are out by a factor of 10 in converting to nm ($10^{-9}$ m); C wrongly uses $\dfrac{f}{c}$ and takes the result as nm.' % (sci(l27, 2), g(l27 * 1e9))},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'把鈔票放在驗鈔機的紫外燈下，鈔票上會顯示出平時看不見的圖案。這是因為',
  'en': r'When a banknote is placed under the ultraviolet lamp of a banknote checker, a pattern that is normally invisible appears. This is because',
  'opts_zh': ['紫外線把油墨加熱，令油墨發出紅外線。', '紫外線被油墨反射，所以人眼看見紫外線。', '鈔票上的螢光油墨吸收紫外線後發出可見光。', '紫外線令鈔票變得透明。'],
  'opts_en': ['the ultraviolet heats the ink, which then gives out infrared.', 'the ultraviolet is reflected by the ink, so our eyes see the ultraviolet.', 'the fluorescent ink on the banknote absorbs ultraviolet and gives out visible light.', 'the ultraviolet makes the banknote transparent.'],
  'answer': 'C',
  'why_zh': r'螢光物質吸收紫外線後發出可見光，所以圖案在紫外燈下才看得見。人眼看不見紫外線（B 錯），也看不見紅外線（A 錯）。',
  'why_en': r'Fluorescent substances absorb ultraviolet and give out visible light, so the pattern shows up only under the UV lamp. Our eyes cannot see ultraviolet (B is wrong) or infrared (A is wrong).'},

 {'kind': 'MC', 'diff': 3, 'topic': 'em',
  'zh': r'電磁波 P 在真空中的波長是 400 nm，電磁波 Q 在真空中的頻率是 $1.5\times10^{15}$ Hz。以下哪些陳述是正確的？\par (1) Q 的波長比 P 的短。\par (2) Q 是紫外線。\par (3) 在真空中，Q 比 P 傳播得快。',
  'en': r'Electromagnetic wave P has a wavelength of 400 nm in a vacuum, and electromagnetic wave Q has a frequency of $1.5\times10^{15}$ Hz in a vacuum. Which of the following statements is/are correct?\par (1) Q has a shorter wavelength than P.\par (2) Q is ultraviolet.\par (3) In a vacuum, Q travels faster than P.',
  'opts_zh': O3['zh'], 'opts_en': O3['en'], 'answer': 'A',
  'why_zh': r'$\lambda_Q=\dfrac{3.0\times10^{8}}{1.5\times10^{15}}=%s$ m $=%s$ nm，比 P 的 400 nm 短，(1) 正確；200 nm 比紫光短、比 X 射線長得多，是紫外線，(2) 正確。(3) 錯誤：真空中所有電磁波速率相同。' % (sci(c / 1.5e15, 2), g(c / 1.5e15 * 1e9)),
  'why_en': r'$\lambda_Q=\dfrac{3.0\times10^{8}}{1.5\times10^{15}}=%s$ m $=%s$ nm, shorter than the 400 nm of P, so (1) is correct; 200 nm is shorter than violet light but much longer than X-rays, so it is ultraviolet and (2) is correct. (3) is incorrect: all electromagnetic waves travel at the same speed in a vacuum.' % (sci(c / 1.5e15, 2), g(c / 1.5e15 * 1e9))},

 {'kind': 'MC', 'diff': 3, 'topic': 'em', '_chk': '%d' % round(N30b - N30a),
  'zh': r'一座基站同時以 900 MHz 和 1800 MHz 的微波與 1.5 km 外的手提電話通訊。在兩者之間的 1.5 km 路程上，1800 MHz 的微波比 900 MHz 的微波多容納了多少個波長？',
  'en': r'A base station communicates with a mobile phone 1.5 km away using microwaves of both 900 MHz and 1800 MHz. Along the 1.5 km path between them, how many more wavelengths of the 1800 MHz microwaves are there than of the 900 MHz microwaves?',
  'opts': ['%d' % round(N30b - N30a), '%d' % round(N30b), '%d' % round(N30a + N30b), '%d' % round(N30a / 2)], 'answer': 'A',
  'why_zh': r'900 MHz：$\lambda=\dfrac{3.0\times10^{8}}{900\times10^{6}}=%s$ m，波長數 $=\dfrac{1500}{%s}=%d$；1800 MHz：$\lambda=%s$ m，波長數 $=%d$。相差 $%d$。B 是 1800 MHz 的總波長數；C 把兩者相加；D 誤把波長數減半。' % (g(c / 900e6), g(c / 900e6), round(N30a), g(c / 1800e6), round(N30b), round(N30b - N30a)),
  'why_en': r'900 MHz: $\lambda=\dfrac{3.0\times10^{8}}{900\times10^{6}}=%s$ m, number of wavelengths $=\dfrac{1500}{%s}=%d$; 1800 MHz: $\lambda=%s$ m, number $=%d$. Difference $=%d$. B is the total number for 1800 MHz; C adds the two; D wrongly halves the number.' % (g(c / 900e6), g(c / 900e6), round(N30a), g(c / 1800e6), round(N30b), round(N30b - N30a))},
]

# ======================================================================
#  em — SQ
# ======================================================================
lq1 = c / 2.45e9
lq2a, lq2b = c / 3.5e9, c / 28e9
dq3 = c * 0.40e-3 / 2; lq3 = c / 3.0e9; dq3b = c * 0.30e-3 / 2
fq4 = c / 300e-9
lq5 = c / 900e6
fq6P = c / 5.0e-7; lq6Q = c / 1.5e18; fq6R = c / 2.5; fq6S = c / 1.0e-5; tq6 = 9.0e9 / c
lq7 = c / 2.2e9; tq7 = 4.0e5 / c
fq8 = c / 0.050e-9; lq8 = c / 30e9
fq9 = c / 1550e-9; tq9 = 50e3 / 2.0e8
tq10 = 2.02e7 / c; dq10 = c * 1.0e-6; lq10 = c / 1.575e9
lq12d = 340 * 4.5; tq12 = lq12d / c
lamq13 = 2 * 0.061; cq13 = lamq13 * 2.45e9
fq14 = c / 850e-9
lam16 = [0.50, 1.0, 2.0, 4.0, 5.0]; f16 = [600, 300, 150, 75, 60]
fq16p = c / 0.75
lq17a, lq17b = c / 1044e3, c / 99.7e6
fq18 = c / 254e-9

Q += [
 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'下表列出廚房內三種電器所用的電磁輻射。',
  'en': r'The table below shows the electromagnetic radiation used by three kitchen appliances.',
  'fig_zh': tab([[r'\textbf{電器}', r'\textbf{作用}', r'\textbf{所用的輻射}'], ['微波爐', '以 2.45 GHz 的輻射加熱食物', 'X'], ['多士爐', '發紅的電熱絲烘麵包', 'Y'], ['消毒碗櫃', '燈管發出的輻射殺死細菌', 'Z']], '|c|c|c|'),
  'fig_en': tab([[r'\textbf{Appliance}', r'\textbf{Function}', r'\textbf{Radiation used}'], ['microwave oven', 'heats food with 2.45 GHz radiation', 'X'], ['toaster', 'red-hot wires toast the bread', 'Y'], ['dish steriliser', 'radiation from a tube kills germs', 'Z']], '|c|c|c|'),
  'parts': [
   {'marks': 3, 'lines': 3, 'zh': r'寫出 X、Y 和 Z 分別是哪一種電磁輻射。', 'en': r'Name the types of electromagnetic radiation X, Y and Z.',
    'ms_zh': r'X：微波 \quad 1\\ Y：紅外線 \quad 1\\ Z：紫外線 \quad 1', 'ms_en': r'X: microwaves \quad 1\\ Y: infrared \quad 1\\ Z: ultraviolet \quad 1', 'mark': '1+1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'求 X 在空氣中的波長。（空氣中電磁波的速率 $=3.0\times10^{8}$ m s$^{-1}$）', 'en': r'Find the wavelength of X in air. (Speed of electromagnetic waves in air $=3.0\times10^{8}$ m s$^{-1}$)',
    'ms_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{2.45\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq1),
    'ms_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{2.45\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq1), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'消毒碗櫃的門一打開，燈管便會自動關掉。為甚麼要有這設計？', 'en': r'The tube of the dish steriliser switches off automatically when its door is opened. Why is this design needed?',
    'ms_zh': r'紫外線會傷害眼睛及皮膚（令皮膚曬傷），避免使用者受照射。 \quad 1', 'ms_en': r'Ultraviolet damages the eyes and skin (causes sunburn); this prevents the user from being exposed. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'某 5G 流動網絡使用下表的兩個頻段。',
  'en': r'A 5G mobile network uses the two frequency bands shown in the table below.',
  'fig_zh': tab([[r'\textbf{頻段}', r'\textbf{頻率}'], ['低頻段', '3.5 GHz'], ['毫米波頻段', '28 GHz']], '|c|c|'),
  'fig_en': tab([[r'\textbf{Band}', r'\textbf{Frequency}'], ['low band', '3.5 GHz'], ['millimetre-wave band', '28 GHz']], '|c|c|'),
  'parts': [
   {'marks': 3, 'lines': 4, 'zh': r'求兩個頻段的電磁波在空氣中的波長。', 'en': r'Find the wavelengths in air of the electromagnetic waves in the two bands.',
    'ms_zh': r'$\lambda=\dfrac{c}{f}$ \quad 1M\\ 3.5 GHz：$\lambda=\dfrac{3.0\times10^{8}}{3.5\times10^{9}}=%s$ m \quad 1A\\ 28 GHz：$\lambda=\dfrac{3.0\times10^{8}}{28\times10^{9}}=%s$ m \quad 1A' % (g(lq2a), g(lq2b)),
    'ms_en': r'$\lambda=\dfrac{c}{f}$ \quad 1M\\ 3.5 GHz: $\lambda=\dfrac{3.0\times10^{8}}{3.5\times10^{9}}=%s$ m \quad 1A\\ 28 GHz: $\lambda=\dfrac{3.0\times10^{8}}{28\times10^{9}}=%s$ m \quad 1A' % (g(lq2a), g(lq2b)), 'mark': '1M+1A+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'工程師指出，毫米波頻段的訊號較難繞過大廈，所以要建更多基站。用波的性質解釋這現象。', 'en': r'Engineers point out that signals in the millimetre-wave band pass around buildings less easily, so more base stations are needed. Explain this using a wave property.',
    'ms_zh': r'毫米波的波長較短（遠小於大廈的大小）， \quad 1\\ 所以繞過大廈的衍射較不明顯，大廈後面較難收到訊號。 \quad 1',
    'ms_en': r'The millimetre waves have a shorter wavelength (much smaller than the size of a building), \quad 1\\ so they diffract less around buildings and the signal behind a building is weak. \quad 1', 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'兩個頻段的訊號在空氣中的速率是否相同？', 'en': r'Do the signals in the two bands travel at the same speed in air?',
    'ms_zh': r'相同（兩者都是電磁波，速率約為 $3.0\times10^{8}$ m s$^{-1}$）。 \quad 1', 'ms_en': r'Yes (both are electromagnetic waves travelling at about $3.0\times10^{8}$ m s$^{-1}$). \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'圖 1 顯示機場雷達向一架飛機發出頻率 3.0 GHz 的微波脈衝（不按比例）。雷達在發出脈衝後 0.40 ms 收到回波。',
  'en': r'Figure 1 shows an airport radar sending a pulse of microwaves of frequency 3.0 GHz towards an aircraft (not to scale). The radar receives the echo 0.40 ms after sending the pulse.',
  'fig_zh': radar_fig('zh'), 'fig_en': radar_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求飛機與雷達之間的距離。', 'en': r'Find the distance between the aircraft and the radar.',
    'ms_zh': r'距離 $=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.40\times10^{-3})}{2}$ \quad 1M\\ $=%s$ m（%s km） \quad 1A' % (sci(dq3, 2), g(dq3 / 1e3)),
    'ms_en': r'Distance $=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.40\times10^{-3})}{2}$ \quad 1M\\ $=%s$ m (%s km) \quad 1A' % (sci(dq3, 2), g(dq3 / 1e3)), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求所用微波的波長。', 'en': r'Find the wavelength of the microwaves used.',
    'ms_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{3.0\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq3),
    'ms_en': r'$\lambda=\dfrac{3.0\times10^{8}}{3.0\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq3), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'稍後，另一個脈衝的回波在發出後 0.30 ms 收到。飛機正飛近還是飛離雷達？求兩次量度之間飛機與雷達的距離改變了多少。', 'en': r'Later, the echo of another pulse is received 0.30 ms after it is sent. Is the aircraft moving towards or away from the radar? Find the change in the distance between the aircraft and the radar between the two measurements.',
    'ms_zh': r'飛近雷達（回波時間較短） \quad 1\\ 新距離 $=\dfrac{(3.0\times10^{8})(0.30\times10^{-3})}{2}=%s$ m，改變 $=%s$ m \quad 1' % (sci(dq3b, 2), sci(dq3 - dq3b, 2)),
    'ms_en': r'Towards the radar (shorter echo time) \quad 1\\ New distance $=\dfrac{(3.0\times10^{8})(0.30\times10^{-3})}{2}=%s$ m, change $=%s$ m \quad 1' % (sci(dq3b, 2), sci(dq3 - dq3b, 2)), 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'電焊時，電弧會發出強烈的可見光、紅外線和紫外線。',
  'en': r'In arc welding, the arc gives out intense visible light, infrared and ultraviolet.',
  'parts': [
   {'marks': 1, 'lines': 2, 'zh': r'電焊工人必須戴上有深色濾光片的面罩。寫出一個原因。', 'en': r'Welders must wear a mask with a dark filter. Give one reason.',
    'ms_zh': r'紫外線（及強光）會傷害眼睛（例如令角膜發炎）。 \quad 1', 'ms_en': r'Ultraviolet (and intense light) damages the eyes (e.g. inflames the cornea). \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'電焊工人亦要穿長袖衣服。為甚麼？', 'en': r'Welders also wear long-sleeved clothing. Why?',
    'ms_zh': r'避免皮膚受紫外線照射而曬傷（及增加患皮膚癌的風險）。 \quad 1', 'ms_en': r'To prevent the skin being exposed to ultraviolet, which causes sunburn (and increases the risk of skin cancer). \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'焊接後，金屬發出紅外線而變得燙手。寫出紅外線在日常生活中的一個用途。', 'en': r'After welding, the metal gives out infrared and is too hot to touch. State one use of infrared in daily life.',
    'ms_zh': r'任何一項：遙控器、烤爐／暖爐、熱影像相機、耳溫槍、夜視鏡…… \quad 1', 'ms_en': r'Any one: remote controls, grills / heaters, thermal imaging cameras, ear thermometers, night-vision goggles, ... \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'電弧發出的某紫外線在空氣中的波長是 300 nm。求它的頻率。', 'en': r'Some of the ultraviolet from the arc has a wavelength of 300 nm in air. Find its frequency.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{300\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq4, 2),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{300\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq4, 2), 'mark': '1M+1A'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'某手提電話以頻率 900 MHz 的微波與基站通訊。',
  'en': r'A mobile phone communicates with a base station using microwaves of frequency 900 MHz.',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求這微波在空氣中的波長。', 'en': r'Find the wavelength of the microwaves in air.',
    'ms_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{900\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq5),
    'ms_en': r'$\lambda=\dfrac{3.0\times10^{8}}{900\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq5), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'有人建議長時間通話時使用耳機，令電話遠離頭部。寫出強烈微波對人體的一個可能危害。', 'en': r'Some people suggest using earphones during long calls to keep the phone away from the head. State one possible hazard of intense microwaves to the human body.',
    'ms_zh': r'微波被身體組織（水分）吸收，令體內組織受熱。 \quad 1', 'ms_en': r'Microwaves are absorbed by body tissues (water), heating the tissues inside the body. \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'把手提電話放進一個有蓋的金屬餅乾罐內，電話便接收不到訊號。解釋原因，並寫出這顯示了微波的哪一種性質。', 'en': r'When the mobile phone is put inside a closed metal biscuit tin, it cannot receive any signal. Explain why, and state which property of microwaves this shows.',
    'ms_zh': r'金屬罐把微波反射（擋住），微波不能進入罐內。 \quad 1\\ 微波會被金屬反射。 \quad 1', 'ms_en': r'The metal tin reflects (blocks) the microwaves, so they cannot enter the tin. \quad 1\\ Microwaves are reflected by metals. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 3, 'topic': 'em',
  'zh': r'下表列出四種電磁波 P、Q、R 和 S 在真空中的部分數據。',
  'en': r'The table below shows some data for four electromagnetic waves P, Q, R and S in a vacuum.',
  'fig_zh': tab([[r'\textbf{電磁波}', r'\textbf{波長 / m}', r'\textbf{頻率 / Hz}'], ['P', r'$5.0\times10^{-7}$', r'\rule{1.2cm}{0.4pt}'], ['Q', r'\rule{1.2cm}{0.4pt}', r'$1.5\times10^{18}$'], ['R', '2.5', r'$1.2\times10^{8}$'], ['S', r'$1.0\times10^{-5}$', r'$3.0\times10^{13}$']], '|c|c|c|'),
  'fig_en': tab([[r'\textbf{Wave}', r'\textbf{Wavelength / m}', r'\textbf{Frequency / Hz}'], ['P', r'$5.0\times10^{-7}$', r'\rule{1.2cm}{0.4pt}'], ['Q', r'\rule{1.2cm}{0.4pt}', r'$1.5\times10^{18}$'], ['R', '2.5', r'$1.2\times10^{8}$'], ['S', r'$1.0\times10^{-5}$', r'$3.0\times10^{13}$']], '|c|c|c|'),
  'parts': [
   {'marks': 3, 'lines': 4, 'zh': r'求 P 的頻率和 Q 的波長。', 'en': r'Find the frequency of P and the wavelength of Q.',
    'ms_zh': r'$c=f\lambda$ \quad 1M\\ P：$f=\dfrac{3.0\times10^{8}}{5.0\times10^{-7}}=%s$ Hz \quad 1A\\ Q：$\lambda=\dfrac{3.0\times10^{8}}{1.5\times10^{18}}=%s$ m \quad 1A' % (sci(fq6P, 2), sci(lq6Q, 2)),
    'ms_en': r'$c=f\lambda$ \quad 1M\\ P: $f=\dfrac{3.0\times10^{8}}{5.0\times10^{-7}}=%s$ Hz \quad 1A\\ Q: $\lambda=\dfrac{3.0\times10^{8}}{1.5\times10^{18}}=%s$ m \quad 1A' % (sci(fq6P, 2), sci(lq6Q, 2)), 'mark': '1M+1A+1A'},
   {'marks': 2, 'lines': 2, 'zh': r'寫出 Q 和 S 分別是哪一種電磁波。', 'en': r'Name the types of electromagnetic waves Q and S.',
    'ms_zh': r'Q：X 射線（或 $\gamma$ 射線） \quad 1\\ S：紅外線 \quad 1', 'ms_en': r'Q: X-rays (or $\gamma$-rays) \quad 1\\ S: infrared \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'一艘距離地球 $9.0\times10^{9}$ m 的太空船同時發出 Q 和 R。哪一種先到達地球？求它們所需的時間。', 'en': r'A spacecraft $9.0\times10^{9}$ m from the Earth emits Q and R at the same moment. Which one reaches the Earth first? Find the time they take.',
    'ms_zh': r'同時到達（真空中所有電磁波速率相同）。 \quad 1\\ $t=\dfrac{9.0\times10^{9}}{3.0\times10^{8}}=%s$ s \quad 1' % g(tq6),
    'ms_en': r'They arrive at the same time (all electromagnetic waves have the same speed in a vacuum). \quad 1\\ $t=\dfrac{9.0\times10^{9}}{3.0\times10^{8}}=%s$ s \quad 1' % g(tq6), 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'國際太空站在地面控制站正上方約 400 km 處經過。控制站以頻率 2.2 GHz 的無線電波與太空站通訊。',
  'en': r'The International Space Station passes about 400 km directly above a ground control station. The station communicates with it using radio waves of frequency 2.2 GHz.',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求這無線電波的波長。', 'en': r'Find the wavelength of the radio waves.',
    'ms_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{2.2\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq7),
    'ms_en': r'$\lambda=\dfrac{3.0\times10^{8}}{2.2\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq7), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求訊號由控制站到達太空站所需的時間。', 'en': r'Find the time taken for a signal to travel from the control station to the space station.',
    'ms_zh': r'$t=\dfrac{4.0\times10^{5}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(tq7),
    'ms_en': r'$t=\dfrac{4.0\times10^{5}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(tq7), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'兩名太空人在太空站外工作，即使相距很近也要用無線電對話。為甚麼？', 'en': r'Two astronauts working outside the space station must talk by radio even when they are very close together. Why?',
    'ms_zh': r'太空是真空，聲音需要介質才能傳播，而無線電波（電磁波）可在真空中傳播。 \quad 1', 'ms_en': r'Space is a vacuum; sound needs a medium to travel, but radio waves (electromagnetic waves) can travel through a vacuum. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'機場保安使用兩種掃描器，資料如下表。',
  'en': r'Airport security uses two kinds of scanner, as shown in the table below.',
  'fig_zh': tab([[r'\textbf{掃描器}', r'\textbf{所用的電磁波}'], ['行李掃描器', '波長 0.050 nm 的 X 射線'], ['乘客身體掃描器', '頻率 30 GHz 的電磁波']], '|c|c|'),
  'fig_en': tab([[r'\textbf{Scanner}', r'\textbf{Electromagnetic waves used}'], ['luggage scanner', 'X-rays of wavelength 0.050 nm'], ['passenger body scanner', 'electromagnetic waves of frequency 30 GHz']], '|c|c|'),
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求行李掃描器所用 X 射線的頻率。', 'en': r'Find the frequency of the X-rays used by the luggage scanner.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{0.050\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq8, 2),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{0.050\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq8, 2), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求身體掃描器所用電磁波的波長，並寫出它屬於哪一種電磁波。', 'en': r'Find the wavelength of the electromagnetic waves used by the body scanner and name the type of electromagnetic wave.',
    'ms_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{30\times10^{9}}=%s$ m \quad 1\\ 微波 \quad 1' % g(lq8),
    'ms_en': r'$\lambda=\dfrac{3.0\times10^{8}}{30\times10^{9}}=%s$ m \quad 1\\ Microwaves \quad 1' % g(lq8), 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'為甚麼不用 X 射線經常掃描乘客的身體？', 'en': r'Why are X-rays not used to scan passengers routinely?',
    'ms_zh': r'X 射線會破壞活細胞，經常照射會增加患癌風險。 \quad 1', 'ms_en': r'X-rays damage living cells; frequent exposure increases the risk of cancer. \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'行李中的金屬物件在 X 射線影像中特別清楚。解釋原因。', 'en': r'Metal objects in luggage show up very clearly in the X-ray image. Explain why.',
    'ms_zh': r'金屬吸收 X 射線比衣物等多得多，所以在影像中形成明顯的陰影。 \quad 1', 'ms_en': r'Metals absorb X-rays much more than clothing etc., so they form a clear shadow in the image. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'光纖寬頻以在真空中波長為 1550 nm 的電磁波傳送數據。',
  'en': r'Fibre broadband sends data using electromagnetic waves of wavelength 1550 nm in a vacuum.',
  'parts': [
   {'marks': 1, 'lines': 1, 'zh': r'這電磁波屬於哪一種電磁波？', 'en': r'Which type of electromagnetic wave is this?',
    'ms_zh': r'紅外線 \quad 1', 'ms_en': r'Infrared \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'求它的頻率。', 'en': r'Find its frequency.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{1550\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq9),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{1550\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq9), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'這電磁波在光纖內的速率是 $2.0\times10^{8}$ m s$^{-1}$。求訊號經 50 km 長的光纖所需的時間。', 'en': r'The speed of the waves in the fibre is $2.0\times10^{8}$ m s$^{-1}$. Find the time taken for a signal to travel along 50 km of fibre.',
    'ms_zh': r'$t=\dfrac{50\times10^{3}}{2.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(tq9, 2),
    'ms_en': r'$t=\dfrac{50\times10^{3}}{2.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % sci(tq9, 2), 'mark': '1M+1A'},
  ]},

 {'kind': 'SQ', 'diff': 3, 'topic': 'em',
  'zh': r'圖 1 顯示一顆 GPS 衞星位於某 GPS 接收器正上方 $2.02\times10^{7}$ m（不按比例）。衞星發出頻率 1.575 GHz 的無線電訊號，接收器由訊號的傳播時間計算與衞星的距離。',
  'en': r'Figure 1 shows a GPS satellite $2.02\times10^{7}$ m directly above a GPS receiver (not to scale). The satellite sends radio signals of frequency 1.575 GHz, and the receiver calculates its distance from the satellite from the travel time of the signal.',
  'fig_zh': gps_fig('zh'), 'fig_en': gps_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求訊號由衞星到達接收器所需的時間。', 'en': r'Find the time taken for the signal to travel from the satellite to the receiver.',
    'ms_zh': r'$t=\dfrac{2.02\times10^{7}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(tq10),
    'ms_en': r'$t=\dfrac{2.02\times10^{7}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(tq10), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'若接收器量度時間的誤差是 1.0 $\mu$s，計算出的距離會有多大誤差？', 'en': r'If the receiver measures the time with an error of 1.0 $\mu$s, what is the resulting error in the calculated distance?',
    'ms_zh': r'距離誤差 $=c\times\Delta t=(3.0\times10^{8})(1.0\times10^{-6})$ \quad 1M\\ $=%s$ m \quad 1A' % g(dq10),
    'ms_en': r'Distance error $=c\times\Delta t=(3.0\times10^{8})(1.0\times10^{-6})$ \quad 1M\\ $=%s$ m \quad 1A' % g(dq10), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求 GPS 訊號的波長，並由此解釋為何 GPS 接收器的天線可以造得很細小。', 'en': r'Find the wavelength of the GPS signal, and hence explain why the antenna of a GPS receiver can be very small.',
    'ms_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{1.575\times10^{9}}=%s$ m \quad 1\\ 波長只約 20 cm，天線的大小只需與波長相若（或為其一部分）。 \quad 1' % g(lq10),
    'ms_en': r'$\lambda=\dfrac{3.0\times10^{8}}{1.575\times10^{9}}=%s$ m \quad 1\\ The wavelength is only about 20 cm, and an antenna only needs to be comparable to (a fraction of) the wavelength. \quad 1' % g(lq10), 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'圖 1 顯示電磁波譜，P 和 Q 代表其中兩種電磁波。',
  'en': r'Figure 1 shows the electromagnetic spectrum. P and Q represent two types of electromagnetic wave.',
  'fig_zh': spec_bar('zh'), 'fig_en': spec_bar('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 2, 'zh': r'寫出 P 和 Q 分別是哪一種電磁波。', 'en': r'Name the types of electromagnetic waves P and Q.',
    'ms_zh': r'P：紅外線 \quad 1\\ Q：X 射線 \quad 1', 'ms_en': r'P: infrared \quad 1\\ Q: X-rays \quad 1', 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出 P 的一個用途。', 'en': r'State one use of P.',
    'ms_zh': r'任何一項：遙控器、熱影像相機、烤爐、光纖通訊…… \quad 1', 'ms_en': r'Any one: remote controls, thermal imaging cameras, grills, optical fibre communication, ... \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'寫出 Q 對人體的一個危害，以及使用 Q 時的一項安全措施。', 'en': r'State one hazard of Q to the human body and one safety precaution when using Q.',
    'ms_zh': r'危害：破壞活細胞／增加患癌風險 \quad 1\\ 措施：工作人員站在鉛屏後面／穿鉛衣／盡量減少照射時間 \quad 1', 'ms_en': r'Hazard: damages living cells / increases the risk of cancer \quad 1\\ Precaution: staff stand behind a lead screen / wear lead aprons / keep exposure time short \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'雷暴時，一名學生看見閃電的同時，收音機發出「咔嚓」的雜音。4.5 s 後他聽到雷聲。（空氣中聲速 $=340$ m s$^{-1}$）',
  'en': r'During a thunderstorm, a student sees a flash of lightning and at the same moment hears a crackle from a radio. He hears the thunder 4.5 s later. (Speed of sound in air $=340$ m s$^{-1}$)',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'估算閃電與學生之間的距離。', 'en': r'Estimate the distance between the lightning and the student.',
    'ms_zh': r'$d=vt=340\times4.5$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq12d, 3),
    'ms_en': r'$d=vt=340\times4.5$ \quad 1M\\ $=%s$ m \quad 1A' % g(lq12d, 3), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求閃電的光到達學生所需的時間，並解釋為何在 (a) 中可以忽略這時間。', 'en': r'Find the time taken for the light from the lightning to reach the student, and explain why this time can be ignored in (a).',
    'ms_zh': r'$t=\dfrac{%s}{3.0\times10^{8}}=%s$ s \quad 1\\ 這時間遠小於 4.5 s，對結果影響極小。 \quad 1' % (g(lq12d, 3), sci(tq12, 2)),
    'ms_en': r'$t=\dfrac{%s}{3.0\times10^{8}}=%s$ s \quad 1\\ This is much smaller than 4.5 s, so it hardly affects the result. \quad 1' % (g(lq12d, 3), sci(tq12, 2)), 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'解釋為何收音機的雜音與閃電同時出現。', 'en': r'Explain why the crackle from the radio occurs at the same time as the flash.',
    'ms_zh': r'閃電同時發出無線電波和光，兩者都是電磁波，以相同速率傳播，所以同時到達。 \quad 1', 'ms_en': r'The lightning gives out radio waves and light at the same time; both are electromagnetic waves travelling at the same speed, so they arrive together. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 3, 'topic': 'em',
  'zh': r'一名學生拿走微波爐的轉盤，放入一塊朱古力，開動微波爐一會兒。朱古力上出現多個熔化的位置，如圖 1 所示（俯視圖）。微波爐所用微波的頻率是 2.45 GHz。已知相鄰兩個熔化位置相距半個波長。',
  'en': r'A student removes the turntable of a microwave oven, puts in a bar of chocolate and switches on the oven for a short while. Several melted spots appear on the chocolate, as shown in Figure 1 (top view). The frequency of the microwaves used by the oven is 2.45 GHz. Adjacent melted spots are half a wavelength apart.',
  'fig_zh': choc_fig('zh'), 'fig_en': choc_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 1, 'lines': 2, 'zh': r'由圖 1 求相鄰兩個熔化位置的距離。', 'en': r'From Figure 1, find the distance between two adjacent melted spots.',
    'ms_zh': r'12.2 cm 包含 2 個間距，間距 $=\dfrac{12.2}{2}=6.1$ cm \quad 1', 'ms_en': r'12.2 cm contains 2 spacings, so spacing $=\dfrac{12.2}{2}=6.1$ cm \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'求微波的波長。', 'en': r'Find the wavelength of the microwaves.',
    'ms_zh': r'$\lambda=2\times6.1=%s$ cm \quad 1' % g(lamq13 * 100), 'ms_en': r'$\lambda=2\times6.1=%s$ cm \quad 1' % g(lamq13 * 100), 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'由此估算微波在空氣中的速率。', 'en': r'Hence estimate the speed of the microwaves in air.',
    'ms_zh': r'$v=f\lambda=(2.45\times10^{9})(%s)$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (g(lamq13), sci(cq13)),
    'ms_en': r'$v=f\lambda=(2.45\times10^{9})(%s)$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (g(lamq13), sci(cq13)), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'解釋為何微波爐平時要有轉盤。', 'en': r'Explain why a microwave oven normally has a turntable.',
    'ms_zh': r'微波在爐內某些固定位置特別強（熱點），轉盤令食物不斷移動，使各部分受熱較平均。 \quad 1', 'ms_en': r'The microwaves are strongest at certain fixed positions (hot spots); the turntable keeps the food moving so it is heated more evenly. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'某空調遙控器發出波長 850 nm 的紅外線訊號。',
  'en': r'An air-conditioner remote control sends signals using infrared of wavelength 850 nm.',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求這紅外線的頻率。', 'en': r'Find the frequency of the infrared.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{850\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq14),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{850\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq14), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'按下按鈕時，肉眼看不見遙控器發光，但在手提電話相機的畫面中卻看見遙控器的發光二極管在閃動。解釋原因。', 'en': r'When a button is pressed, no light is seen from the remote control by eye, but the LED of the remote control is seen flashing on the screen of a mobile phone camera. Explain why.',
    'ms_zh': r'人眼看不見紅外線，但相機的感光元件能探測紅外線。 \quad 1', 'ms_en': r'The human eye cannot detect infrared, but the camera sensor can. \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'把遙控器指向白色牆壁而非空調機，仍可控制空調機。這顯示了紅外線的哪一種性質？', 'en': r'The air conditioner can still be controlled when the remote control is pointed at a white wall instead of at the air conditioner. Which property of infrared does this show?',
    'ms_zh': r'紅外線可以被反射。 \quad 1', 'ms_en': r'Infrared can be reflected. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'陽光除了可見光外，還包含其他電磁輻射。',
  'en': r'Apart from visible light, sunlight contains other electromagnetic radiation.',
  'parts': [
   {'marks': 2, 'lines': 2, 'zh': r'寫出陽光中除可見光外的兩種電磁輻射。', 'en': r'Name two types of electromagnetic radiation in sunlight other than visible light.',
    'ms_zh': r'紅外線 \quad 1\\ 紫外線 \quad 1', 'ms_en': r'Infrared \quad 1\\ Ultraviolet \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'在陰天戶外活動一整天，皮膚仍可能曬傷。解釋原因。', 'en': r'People may still get sunburnt after a whole day outdoors on a cloudy day. Explain why.',
    'ms_zh': r'令皮膚曬傷的是紫外線， \quad 1\\ 大部分紫外線仍可穿過雲層到達地面。 \quad 1', 'ms_en': r'Sunburn is caused by ultraviolet, \quad 1\\ and much of the ultraviolet still passes through the clouds to the ground. \quad 1', 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出一個減少皮膚受紫外線傷害的方法。', 'en': r'State one way to reduce skin damage by ultraviolet.',
    'ms_zh': r'任何一項：塗防曬霜、戴帽／撐傘、穿長袖衣服、避免在中午時分曝曬…… \quad 1', 'ms_en': r'Any one: apply sunscreen, wear a hat / use an umbrella, wear long sleeves, avoid the midday sun, ... \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'下表列出五種無線電波在空氣中的波長及頻率。',
  'en': r'The table below shows the wavelengths and frequencies in air of five radio waves.',
  'fig_zh': tab([[r'\textbf{波長 $\lambda$ / m}'] + [g(x, 2) for x in lam16], [r'\textbf{頻率 $f$ / MHz}'] + ['%d' % x for x in f16]], '|c|c|c|c|c|c|'),
  'fig_en': tab([[r'\textbf{Wavelength $\lambda$ / m}'] + [g(x, 2) for x in lam16], [r'\textbf{Frequency $f$ / MHz}'] + ['%d' % x for x in f16]], '|c|c|c|c|c|c|'),
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'計算每種無線電波的 $f\lambda$。這些結果顯示甚麼？', 'en': r'Calculate $f\lambda$ for each radio wave. What do the results show?',
    'ms_zh': r'每種都是 $f\lambda=3.0\times10^{8}$ m s$^{-1}$ \quad 1\\ 所有無線電波（電磁波）在空氣中的速率相同。 \quad 1', 'ms_en': r'Each gives $f\lambda=3.0\times10^{8}$ m s$^{-1}$ \quad 1\\ All the radio waves (electromagnetic waves) travel at the same speed in air. \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'若以 $f$ 對 $\dfrac{1}{\lambda}$ 作圖，描述所得的線，並寫出其斜率代表甚麼。', 'en': r'If $f$ is plotted against $\dfrac{1}{\lambda}$, describe the line obtained and state what its slope represents.',
    'ms_zh': r'穿過原點的直線 \quad 1\\ 斜率代表電磁波的速率 $c$（因為 $f=c\times\dfrac{1}{\lambda}$）。 \quad 1', 'ms_en': r'A straight line through the origin \quad 1\\ The slope represents the speed $c$ of the waves (since $f=c\times\dfrac{1}{\lambda}$). \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'預測波長為 0.75 m 的無線電波的頻率。', 'en': r'Predict the frequency of a radio wave of wavelength 0.75 m.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{0.75}$ \quad 1M\\ $=%s$ Hz（%d MHz） \quad 1A' % (sci(fq16p, 2), round(fq16p / 1e6)),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{0.75}$ \quad 1M\\ $=%s$ Hz (%d MHz) \quad 1A' % (sci(fq16p, 2), round(fq16p / 1e6)), 'mark': '1M+1A'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'下表列出兩個電台的廣播頻率。',
  'en': r'The table below shows the broadcasting frequencies of two radio stations.',
  'fig_zh': tab([[r'\textbf{電台}', r'\textbf{頻率}'], ['AM 電台', '1044 kHz'], ['FM 電台', '99.7 MHz']], '|c|c|'),
  'fig_en': tab([[r'\textbf{Station}', r'\textbf{Frequency}'], ['AM station', '1044 kHz'], ['FM station', '99.7 MHz']], '|c|c|'),
  'parts': [
   {'marks': 3, 'lines': 4, 'zh': r'求兩個電台所用無線電波在空氣中的波長。', 'en': r'Find the wavelengths in air of the radio waves used by the two stations.',
    'ms_zh': r'$\lambda=\dfrac{c}{f}$ \quad 1M\\ AM：$\lambda=\dfrac{3.0\times10^{8}}{1044\times10^{3}}=%s$ m \quad 1A\\ FM：$\lambda=\dfrac{3.0\times10^{8}}{99.7\times10^{6}}=%s$ m \quad 1A' % (g(lq17a), g(lq17b)),
    'ms_en': r'$\lambda=\dfrac{c}{f}$ \quad 1M\\ AM: $\lambda=\dfrac{3.0\times10^{8}}{1044\times10^{3}}=%s$ m \quad 1A\\ FM: $\lambda=\dfrac{3.0\times10^{8}}{99.7\times10^{6}}=%s$ m \quad 1A' % (g(lq17a), g(lq17b)), 'mark': '1M+1A+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'在大廈林立的地區，哪一個電台的訊號較易繞過大廈？解釋你的答案。', 'en': r'In an area with many tall buildings, which station’s signal passes around the buildings more easily? Explain your answer.',
    'ms_zh': r'AM 電台 \quad 1\\ 它的波長較長，與大廈的大小相若，衍射較明顯。 \quad 1', 'ms_en': r'The AM station \quad 1\\ Its wavelength is longer, comparable to the size of the buildings, so it diffracts more. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'某濾水器讓水流經一支發出波長 254 nm 紫外線的燈管，以殺死水中的細菌。燈管封在不透光的金屬外殼內。',
  'en': r'A water purifier lets water flow past a tube that emits ultraviolet of wavelength 254 nm, killing the bacteria in the water. The tube is sealed inside an opaque metal casing.',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求這紫外線的頻率。', 'en': r'Find the frequency of the ultraviolet.',
    'ms_zh': r'$f=\dfrac{3.0\times10^{8}}{254\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq18),
    'ms_en': r'$f=\dfrac{3.0\times10^{8}}{254\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq18), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'為甚麼燈管要封在不透光的金屬外殼內？', 'en': r'Why is the tube sealed inside an opaque metal casing?',
    'ms_zh': r'防止紫外線射出，傷害使用者的眼睛及皮膚。 \quad 1', 'ms_en': r'To stop the ultraviolet escaping and harming the user’s eyes and skin. \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'普通玻璃會吸收這種紫外線。由此解釋為何人在室內隔着玻璃窗曬太陽，皮膚不易曬傷。', 'en': r'Ordinary glass absorbs this kind of ultraviolet. Hence explain why people sitting indoors behind a glass window are unlikely to get sunburnt.',
    'ms_zh': r'陽光中能令皮膚曬傷的紫外線大部分被玻璃吸收，到達皮膚的很少。 \quad 1', 'ms_en': r'Most of the ultraviolet in sunlight that causes sunburn is absorbed by the glass, so little reaches the skin. \quad 1', 'mark': '1'},
  ]},
]

# ======================================================================
#  em — S
# ======================================================================
ls1 = c / 220e6
fs2 = c / 365e-9
fs3 = c / 0.12
ts4 = 3.84e8 / c
ls5 = c / 1.5e20
fs6 = c / 1.5e3
ds7 = 340 * 6.0; ts7 = ds7 / c
fs8 = c / 10e-6
ds9 = c * 0.12e-3 / 2
Ns10 = 1.0 / 650e-9
ts11 = 30 / c; Ns11 = 2.4e9 * ts11
ls12 = 0.5 / (1 - 1 / 1.2); fs12 = c / ls12


def S(diff, topic, marks, lines, zh, en, az, ae):
    return {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}


Q += [
 S(1, 'em', 2, 3, r'某數碼收音機接收頻率 220 MHz 的無線電波。求這無線電波在空氣中的波長。（空氣中電磁波的速率 $=3.0\times10^{8}$ m s$^{-1}$）',
   r'A digital radio receives radio waves of frequency 220 MHz. Find the wavelength of the radio waves in air. (Speed of electromagnetic waves in air $=3.0\times10^{8}$ m s$^{-1}$)',
   r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{220\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(ls1),
   r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{220\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(ls1)),
 S(1, 'em', 2, 3, r'驗鈔機的紫外燈發出波長 365 nm 的紫外線。求這紫外線的頻率。',
   r'The UV lamp of a banknote checker emits ultraviolet of wavelength 365 nm. Find the frequency of the ultraviolet.',
   r'$f=\dfrac{3.0\times10^{8}}{365\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs2),
   r'$f=\dfrac{3.0\times10^{8}}{365\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs2)),
 S(1, 'em', 2, 3, r'某微波在空氣中的波長是 12 cm。求它的頻率，答案以 GHz 表示。',
   r'A microwave has a wavelength of 12 cm in air. Find its frequency in GHz.',
   r'$f=\dfrac{3.0\times10^{8}}{0.12}$ \quad 1M\\ $=%s$ Hz $=%s$ GHz \quad 1A' % (sci(fs3, 2), g(fs3 / 1e9, 2)),
   r'$f=\dfrac{3.0\times10^{8}}{0.12}$ \quad 1M\\ $=%s$ Hz $=%s$ GHz \quad 1A' % (sci(fs3, 2), g(fs3 / 1e9, 2))),
 S(2, 'em', 2, 3, r'月球與地球相距約 $3.84\times10^{8}$ m。月球表面反射的陽光需要多少時間才到達地球？',
   r'The Moon is about $3.84\times10^{8}$ m from the Earth. How long does sunlight reflected from the Moon’s surface take to reach the Earth?',
   r'$t=\dfrac{3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(ts4),
   r'$t=\dfrac{3.84\times10^{8}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(ts4)),
 S(2, 'em', 2, 3, r'某放射源發出頻率 $1.5\times10^{20}$ Hz 的 $\gamma$ 射線。求它在真空中的波長。',
   r'A radioactive source emits $\gamma$-rays of frequency $1.5\times10^{20}$ Hz. Find their wavelength in a vacuum.',
   r'$\lambda=\dfrac{3.0\times10^{8}}{1.5\times10^{20}}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(ls5, 2),
   r'$\lambda=\dfrac{3.0\times10^{8}}{1.5\times10^{20}}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(ls5, 2)),
 S(2, 'em', 2, 3, r'某無線電波在空氣中傳播，相鄰兩個波峰相距 1.5 km。求這無線電波的頻率，答案以 kHz 表示。',
   r'A radio wave travels in air with adjacent crests 1.5 km apart. Find the frequency of the radio wave in kHz.',
   r'$\lambda=1.5\times10^{3}$ m，$f=\dfrac{3.0\times10^{8}}{1.5\times10^{3}}$ \quad 1M\\ $=%s$ Hz $=%d$ kHz \quad 1A' % (sci(fs6, 2), round(fs6 / 1e3)),
   r'$\lambda=1.5\times10^{3}$ m, $f=\dfrac{3.0\times10^{8}}{1.5\times10^{3}}$ \quad 1M\\ $=%s$ Hz $=%d$ kHz \quad 1A' % (sci(fs6, 2), round(fs6 / 1e3))),
 S(2, 'em', 3, 4, r'一名學生看見閃電後 6.0 s 聽到雷聲。（空氣中聲速 $=340$ m s$^{-1}$）求閃電與學生的距離，以及閃電的光到達學生所需的時間。',
   r'A student hears thunder 6.0 s after seeing a flash of lightning. (Speed of sound in air $=340$ m s$^{-1}$) Find the distance between the lightning and the student, and the time taken for the light of the flash to reach the student.',
   r'$d=340\times6.0=%d$ m \quad 1M+1A\\ $t=\dfrac{%d}{3.0\times10^{8}}=%s$ s \quad 1A' % (ds7, ds7, sci(ts7, 2)),
   r'$d=340\times6.0=%d$ m \quad 1M+1A\\ $t=\dfrac{%d}{3.0\times10^{8}}=%s$ s \quad 1A' % (ds7, ds7, sci(ts7, 2))),
 S(2, 'em', 2, 3, r'人體發出的紅外線中，最強的部分波長約為 10 $\mu$m。求這紅外線的頻率。',
   r'The strongest part of the infrared emitted by the human body has a wavelength of about 10 $\mu$m. Find the frequency of this infrared.',
   r'$f=\dfrac{3.0\times10^{8}}{10\times10^{-6}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs8, 2),
   r'$f=\dfrac{3.0\times10^{8}}{10\times10^{-6}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs8, 2)),
 S(2, 'em', 2, 3, r'一艘船的雷達發出微波脈衝，0.12 ms 後收到由另一艘船反射回來的回波。求兩艘船的距離。',
   r'The radar of a ship sends a microwave pulse and receives the echo reflected from another ship 0.12 ms later. Find the distance between the two ships.',
   r'$d=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.12\times10^{-3})}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(ds9, 2),
   r'$d=\dfrac{ct}{2}=\dfrac{(3.0\times10^{8})(0.12\times10^{-3})}{2}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(ds9, 2)),
 S(2, 'em', 2, 3, r'紅光在空氣中的波長是 650 nm。在 1.0 m 長的空氣中可容納多少個紅光的波長？',
   r'Red light has a wavelength of 650 nm in air. How many wavelengths of the red light fit into 1.0 m of air?',
   r'波長數 $=\dfrac{1.0}{650\times10^{-9}}$ \quad 1M\\ $=%s$ \quad 1A' % sci(Ns10),
   r'Number of wavelengths $=\dfrac{1.0}{650\times10^{-9}}$ \quad 1M\\ $=%s$ \quad 1A' % sci(Ns10)),
 S(3, 'em', 3, 4, r'一部手提電腦與 30 m 外的 Wi-Fi 路由器以頻率 2.4 GHz 的微波通訊。求訊號由路由器到達電腦所需的時間，以及在這段時間內路由器發出了多少個完整的波。',
   r'A laptop communicates with a Wi-Fi router 30 m away using microwaves of frequency 2.4 GHz. Find the time taken for a signal to travel from the router to the laptop, and the number of complete waves the router emits during this time.',
   r'$t=\dfrac{30}{3.0\times10^{8}}=%s$ s \quad 1M+1A\\ 波數 $=ft=(2.4\times10^{9})(%s)=%d$ \quad 1A' % (sci(ts11, 2), sci(ts11, 2), round(Ns11)),
   r'$t=\dfrac{30}{3.0\times10^{8}}=%s$ s \quad 1M+1A\\ Number of waves $=ft=(2.4\times10^{9})(%s)=%d$ \quad 1A' % (sci(ts11, 2), sci(ts11, 2), round(Ns11))),
 S(3, 'em', 3, 4, r'某電台把廣播頻率提高 20\%，在空氣中的波長因此縮短了 0.50 m。求原來的波長及頻率。',
   r'A radio station increases its broadcasting frequency by 20\%, so the wavelength in air becomes 0.50 m shorter. Find the original wavelength and frequency.',
   r'新波長 $=\dfrac{\lambda}{1.2}$，$\lambda-\dfrac{\lambda}{1.2}=0.50$ \quad 1M\\ $\lambda=%s$ m \quad 1A\\ $f=\dfrac{3.0\times10^{8}}{%s}=%s$ Hz \quad 1A' % (g(ls12, 2), g(ls12, 2), sci(fs12, 2)),
   r'New wavelength $=\dfrac{\lambda}{1.2}$, so $\lambda-\dfrac{\lambda}{1.2}=0.50$ \quad 1M\\ $\lambda=%s$ m \quad 1A\\ $f=\dfrac{3.0\times10^{8}}{%s}=%s$ Hz \quad 1A' % (g(ls12, 2), g(ls12, 2), sci(fs12, 2))),
]

# ======================================================================
#  wave — MC
# ======================================================================
lw5 = c / (1.6 * 5.0e14)
vw6 = c / 2.42
lw7 = 420e-9 * c / 2.25e8
lw11 = 420 * 1.49
lw12 = 400 * 1.50 / 1.33
Nw13 = 3.0e-3 / (600e-9 / 1.5)
fw19 = c / (1.33 * 450e-9)

Q += [
 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'以下哪項觀察顯示光會衍射？',
  'en': r'Which of the following observations shows that light can be diffracted?',
  'opts_zh': ['光照到鏡面後反射。', '激光經過一道很窄的狹縫後散開，照亮屏幕上比狹縫闊得多的範圍。', '光由空氣射進水中時偏折。', '物件在燈光下形成影子。'],
  'opts_en': ['Light is reflected by a mirror.', 'Laser light spreads out after passing through a very narrow slit, lighting up a region on the screen much wider than the slit.', 'Light bends when it passes from air into water.', 'An object casts a shadow under a lamp.'],
  'answer': 'B',
  'why_zh': r'衍射是波經過窄縫或障礙物邊緣時散開的現象，B 正確。A 是反射；C 是折射；D 顯示光沿直線傳播。',
  'why_en': r'Diffraction is the spreading of waves after passing through a narrow gap or round the edge of an obstacle, so B is correct. A is reflection; C is refraction; D shows that light travels in straight lines.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'以下哪些是相干波源？\par (1) 連接同一部訊號產生器的兩個揚聲器\par (2) 被同一束激光照射的雙縫\par (3) 兩支型號相同的紅色激光筆',
  'en': r'Which of the following are coherent sources?\par (1) two loudspeakers connected to the same signal generator\par (2) a double slit illuminated by the same laser beam\par (3) two red laser pointers of the same model',
  'opts_zh': o3('1', '12', '23', '123')[0], 'opts_en': o3('1', '12', '23', '123')[1], 'answer': 'B',
  'why_zh': r'相干波源須頻率相同及相位差恆定。(1) 兩個揚聲器由同一訊號驅動；(2) 兩道狹縫的光來自同一光源，所以都是相干的。(3) 兩支獨立的激光筆頻率不會完全相同，相位亦隨機變化，不是相干波源。',
  'why_en': r'Coherent sources must have the same frequency and a constant phase difference. In (1) both loudspeakers are driven by the same signal; in (2) the light at both slits comes from the same source, so both are coherent. In (3) two independent laser pointers do not have exactly the same frequency and their phases vary randomly, so they are not coherent.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'把兩個揚聲器連接到同一部訊號產生器，很容易便能聽到聲音的干涉；但兩個相同的燈泡照向同一屏幕，卻看不到干涉條紋。主要原因是',
  'en': r'Interference of sound is easily heard from two loudspeakers connected to the same signal generator, but no interference fringes are seen when two identical light bulbs shine on the same screen. The main reason is that',
  'opts_zh': ['光的速率太高，干涉來不及發生。', '光是橫波，橫波不能干涉。', '兩個燈泡的光強度不同。', '燈泡的光由大量原子隨機發出，兩個燈泡的光之間沒有恆定的相位差。'],
  'opts_en': ['light travels too fast for interference to occur.', 'light is a transverse wave and transverse waves cannot interfere.', 'the two bulbs give out light of different intensities.', 'the light from a bulb is emitted randomly by a huge number of atoms, so there is no constant phase difference between the light from the two bulbs.'],
  'answer': 'D',
  'why_zh': r'兩個燈泡不是相干光源：它們的光由大量原子隨機發出，相位差不斷隨機改變，干涉圖樣瞬息萬變，看起來只是均勻照明。A、B 錯：光能干涉；C：強度不同只會令暗紋不夠暗，不是主要原因。',
  'why_en': r'The two bulbs are not coherent: their light is emitted randomly by huge numbers of atoms, so the phase difference keeps changing randomly and any pattern changes too fast to be seen; the screen looks evenly lit. A and B are wrong: light can interfere. C: different intensities would only make dark fringes less dark; it is not the main reason.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave', '_chk': '頻率',
  'zh': r'一束紅光由空氣射進玻璃後，在玻璃內看來仍是紅色。光由一種介質進入另一種介質時，以下哪一個物理量保持不變，並決定光的顏色？',
  'en': r'A beam of red light passes from air into glass and still looks red inside the glass. When light passes from one medium into another, which quantity stays the same and determines the colour of the light?',
  'opts_zh': ['速率', '波長', '頻率', '前進方向'], 'opts_en': ['speed', 'wavelength', 'frequency', 'direction of travel'], 'answer': 'C', '_chk_en': 'frequency',
  'why_zh': r'頻率由光源決定，進入另一介質時不變，光的顏色由頻率決定。速率和波長都會改變；斜射時方向也會改變。',
  'why_en': r'The frequency is fixed by the source and does not change when light enters another medium; the colour of light is determined by its frequency. The speed and wavelength both change, and the direction changes for oblique incidence.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave', '_chk': g(lw5 * 1e9) + ' nm',
  'zh': r'頻率為 $5.0\times10^{14}$ Hz 的單色光射進折射率為 1.60 的玻璃。光在玻璃中的波長是多少？',
  'en': r'Monochromatic light of frequency $5.0\times10^{14}$ Hz enters glass of refractive index 1.60. What is the wavelength of the light in the glass?',
  'opts': ['600 nm', g(600 * 1.6) + ' nm', g(600 / 1.6 ** 2) + ' nm', g(lw5 * 1e9) + ' nm'], 'answer': 'D',
  'why_zh': r'空氣中 $\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=600$ nm；玻璃中 $\lambda_g=\dfrac{\lambda}{n}=\dfrac{600}{1.60}=%s$ nm。A 是空氣中的波長；B 誤乘 $n$；C 誤除以 $n^2$。' % g(lw5 * 1e9),
  'why_en': r'In air $\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=600$ nm; in glass $\lambda_g=\dfrac{\lambda}{n}=\dfrac{600}{1.60}=%s$ nm. A is the wavelength in air; B wrongly multiplies by $n$; C wrongly divides by $n^2$.' % g(lw5 * 1e9)},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave', '_chk': '$' + sci(vw6) + '$ m s$^{-1}$',
  'zh': r'鑽石的折射率是 2.42。光在鑽石中的速率是多少？',
  'en': r'The refractive index of diamond is 2.42. What is the speed of light in diamond?',
  'opts': ['$' + sci(c * 2.42) + '$ m s$^{-1}$', '$' + sci(vw6) + '$ m s$^{-1}$', '$3.00\\times10^{8}$ m s$^{-1}$', '$' + sci(c / 2.42 ** 2) + '$ m s$^{-1}$'], 'answer': 'B',
  'why_zh': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{2.42}=%s$ m s$^{-1}$。A 誤乘 $n$；C 以為光速不變；D 誤除以 $n^2$。' % sci(vw6),
  'why_en': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{2.42}=%s$ m s$^{-1}$. A wrongly multiplies by $n$; C assumes the speed is unchanged; D wrongly divides by $n^2$.' % sci(vw6)},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave', '_chk': g(lw7 * 1e9) + ' nm',
  'zh': r'某單色光在一種液體中的速率是 $2.25\times10^{8}$ m s$^{-1}$，波長是 420 nm。這光在空氣中的波長是多少？',
  'en': r'A monochromatic light travels at $2.25\times10^{8}$ m s$^{-1}$ in a liquid, where its wavelength is 420 nm. What is its wavelength in air?',
  'opts': [g(lw7 * 1e9) + ' nm', g(420 * 2.25 / 3.0) + ' nm', '420 nm', g(420 * (3.0 / 2.25) ** 2) + ' nm'], 'answer': 'A',
  'why_zh': r'頻率不變，$\lambda\propto v$：$\lambda_{\text{空氣}}=420\times\dfrac{3.0\times10^{8}}{2.25\times10^{8}}=%s$ nm。B 把比例倒轉；C 以為波長不變；D 把比例平方。' % g(lw7 * 1e9),
  'why_en': r'The frequency is unchanged, so $\lambda\propto v$: $\lambda_{\text{air}}=420\times\dfrac{3.0\times10^{8}}{2.25\times10^{8}}=%s$ nm. B inverts the ratio; C assumes the wavelength is unchanged; D squares the ratio.' % g(lw7 * 1e9)},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'日常生活中很少察覺到光的衍射，主要原因是',
  'en': r'We seldom notice the diffraction of light in daily life. The main reason is that',
  'opts_zh': ['光在空氣中的速率太高。', '光是電磁波，不需要介質。', '光的波長遠比日常物件及縫隙的大小為短。', '光的頻率太低。'],
  'opts_en': ['light travels too fast in air.', 'light is an electromagnetic wave and needs no medium.', 'the wavelength of light is much shorter than the size of everyday objects and gaps.', 'the frequency of light is too low.'],
  'answer': 'C',
  'why_zh': r'只有當縫隙或障礙物的大小與波長相若時，衍射才明顯。光的波長只約 $10^{-7}$ m，遠小於門口、窗戶等，所以衍射不明顯。光的頻率其實很高（D 錯）；速率及需否介質與衍射是否明顯無關。',
  'why_en': r'Diffraction is noticeable only when the gap or obstacle is comparable in size to the wavelength. The wavelength of light is only about $10^{-7}$ m, much smaller than doorways and windows, so diffraction is hardly noticed. Light actually has a very high frequency (D is wrong); its speed and the need for a medium do not decide how noticeable diffraction is.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'楊氏雙縫實驗支持「光是一種波」的說法。以下哪項是最好的理由？',
  'en': r'Young’s double-slit experiment supports the idea that light is a wave. Which of the following is the best reason?',
  'opts_zh': ['若光是微粒，屏幕上只會出現兩條與狹縫對應的亮帶，不會出現多條明暗相間的條紋。', '實驗量度到光在真空中的速率是 $3.0\\times10^{8}$ m s$^{-1}$。', '實驗顯示光是縱波。', '實驗顯示光經過狹縫後頻率改變。'],
  'opts_en': ['If light were particles, only two bright bands opposite the slits would appear, not many alternate bright and dark fringes.', 'The experiment measures the speed of light in a vacuum as $3.0\\times10^{8}$ m s$^{-1}$.', 'The experiment shows that light is a longitudinal wave.', 'The experiment shows that the frequency of light changes after passing through the slits.'],
  'answer': 'A',
  'why_zh': r'明暗相間的條紋是干涉的結果，暗紋處是兩列光波相消，只有波才會這樣。實驗不量度光速（B），亦不顯示光是縱波（C，光是橫波）或頻率改變（D）。',
  'why_en': r'The alternate bright and dark fringes are caused by interference; at the dark fringes two light waves cancel, which only waves can do. The experiment does not measure the speed of light (B), nor show that light is longitudinal (C; light is transverse) or that its frequency changes (D).'},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave',
  'zh': r'在一個用激光作光源的雙縫實驗中，屏幕上出現清晰的干涉條紋。以下哪些改變會令\textbf{雙縫干涉條紋}消失？\par (1) 改用白光光源，並在一道狹縫前放紅色濾色片、另一道狹縫前放綠色濾色片\par (2) 改用白光光源（不用濾色片），並在雙縫前加一道單縫\par (3) 用不透光的紙遮住其中一道狹縫',
  'en': r'In a double-slit experiment using a laser, clear interference fringes are seen on the screen. Which of the following changes would make the \textbf{double-slit interference fringes} disappear?\par (1) using a white light source, with a red filter in front of one slit and a green filter in front of the other\par (2) using a white light source (no filters) with a single slit placed in front of the double slit\par (3) covering one of the slits with opaque paper',
  'opts_zh': o3('12', '13', '23', '123')[0], 'opts_en': o3('12', '13', '23', '123')[1], 'answer': 'B',
  'why_zh': r'(1) 兩道狹縫的光頻率不同，相位差不恆定，不是相干的，條紋消失。(3) 只剩一道狹縫，沒有兩列波疊加，雙縫干涉條紋消失（只餘單縫衍射圖樣）。(2) 白光經單縫後到達雙縫的光仍是相干的，會出現中央白色、兩旁彩色的條紋，不會消失。',
  'why_en': r'(1) The light from the two slits has different frequencies, so the phase difference is not constant; they are not coherent and the fringes disappear. (3) With only one slit there are no two waves to superpose, so the double-slit fringes disappear (only a single-slit diffraction pattern remains). (2) White light through a single slit still gives coherent light at the double slit; fringes with a white centre and coloured edges appear, so they do not disappear.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave', '_chk': g(lw11) + ' nm',
  'zh': r'某單色光在折射率為 1.49 的亞加力膠中的波長是 420 nm。它在空氣中的波長是多少？',
  'en': r'A monochromatic light has a wavelength of 420 nm in acrylic of refractive index 1.49. What is its wavelength in air?',
  'opts': [g(420 / 1.49) + ' nm', '420 nm', g(lw11) + ' nm', g(420 * 1.49 ** 2) + ' nm'], 'answer': 'C',
  'why_zh': r'$\lambda_{\text{空氣}}=n\lambda_{\text{膠}}=1.49\times420=%s$ nm。A 誤除以 $n$；B 以為波長不變；D 誤乘 $n^2$。' % g(lw11),
  'why_en': r'$\lambda_{\text{air}}=n\lambda_{\text{acrylic}}=1.49\times420=%s$ nm. A wrongly divides by $n$; B assumes the wavelength is unchanged; D wrongly multiplies by $n^2$.' % g(lw11)},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave', '_chk': g(lw12) + ' nm',
  'zh': r'某單色光在折射率為 1.50 的玻璃中的波長是 400 nm。光由玻璃射進折射率為 1.33 的水中。光在水中的波長是多少？',
  'en': r'A monochromatic light has a wavelength of 400 nm in glass of refractive index 1.50. The light passes from the glass into water of refractive index 1.33. What is its wavelength in the water?',
  'opts': [g(lw12) + ' nm', g(400 * 1.33 / 1.50) + ' nm', '600 nm', g(400 * 1.33) + ' nm'], 'answer': 'A',
  'why_zh': r'空氣中 $\lambda=1.50\times400=600$ nm；水中 $\lambda_w=\dfrac{600}{1.33}=%s$ nm（即 $\lambda\propto\dfrac{1}{n}$）。B 把折射率比倒轉；C 是空氣中的波長；D 誤用 $1.33\times400$。' % g(lw12),
  'why_en': r'In air $\lambda=1.50\times400=600$ nm; in water $\lambda_w=\dfrac{600}{1.33}=%s$ nm (i.e. $\lambda\propto\dfrac{1}{n}$). B inverts the ratio of refractive indices; C is the wavelength in air; D wrongly uses $1.33\times400$.' % g(lw12)},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave', '_chk': '%d' % round(Nw13),
  'zh': r'在空氣中波長為 600 nm 的單色光垂直穿過一塊厚 3.0 mm、折射率為 1.50 的玻璃片。玻璃片內可容納多少個這光的波長？',
  'en': r'Monochromatic light of wavelength 600 nm in air passes normally through a glass plate 3.0 mm thick with refractive index 1.50. How many wavelengths of the light fit inside the glass plate?',
  'opts': ['%d' % round(3.0e-3 / 600e-9), '%d' % round(3.0e-3 / (600e-9 * 1.5)), '%d' % round(Nw13), '%d' % round(3.0e-3 / (600e-9 / 1.5 ** 2))], 'answer': 'C',
  'why_zh': r'$\lambda_g=\dfrac{600}{1.50}=400$ nm，波長數 $=\dfrac{3.0\times10^{-3}}{400\times10^{-9}}=%d$。A 用了空氣中的波長；B 誤把波長乘以 $n$；D 誤把波長除以 $n^2$。' % round(Nw13),
  'why_en': r'$\lambda_g=\dfrac{600}{1.50}=400$ nm, number of wavelengths $=\dfrac{3.0\times10^{-3}}{400\times10^{-9}}=%d$. A uses the wavelength in air; B wrongly multiplies the wavelength by $n$; D wrongly divides it by $n^2$.' % round(Nw13)},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'把一個正在響鬧及發光的鬧鐘放在鐘罩內，然後把罩內的空氣抽走。之後仍看見鬧鐘的燈光，但聽不到鬧鐘聲。這顯示',
  'en': r'An alarm clock that is ringing and glowing is placed in a bell jar, and the air in the jar is pumped out. The light of the clock can still be seen but the ringing can no longer be heard. This shows that',
  'opts_zh': ['光和聲音都需要介質才能傳播。', '抽走空氣後鬧鐘停止響鬧。', '光在真空中的速率比在空氣中慢。', '光可以在真空中傳播，聲音則需要介質。'],
  'opts_en': ['both light and sound need a medium to travel.', 'the clock stops ringing after the air is removed.', 'light travels more slowly in a vacuum than in air.', 'light can travel through a vacuum but sound needs a medium.'],
  'answer': 'D',
  'why_zh': r'抽走空氣後仍看見燈光，表示光不需要介質；聽不到聲音，表示聲音需要介質。鬧鐘其實仍在響鬧（B 錯）；光在真空中最快（C 錯）。',
  'why_en': r'The light is still seen after the air is removed, so light needs no medium; the sound is not heard, so sound needs a medium. The clock is in fact still ringing (B is wrong); light is fastest in a vacuum (C is wrong).'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'以下哪些現象可以用光的波動理論解釋，卻\textbf{不能}單用「光沿直線傳播」解釋？\par (1) 光被平面鏡反射\par (2) 用激光照射刀片時，影子邊緣出現細小的明暗條紋\par (3) 白光照射光碟表面時出現彩色條紋',
  'en': r'Which of the following can be explained by the wave theory of light but \textbf{cannot} be explained simply by "light travels in straight lines"?\par (1) light reflected by a plane mirror\par (2) fine bright and dark bands at the edge of the shadow of a razor blade lit by a laser\par (3) coloured bands seen on the surface of a CD under white light',
  'opts_zh': o3('1', '12', '13', '23')[0], 'opts_en': o3('1', '12', '13', '23')[1], 'answer': 'D',
  'why_zh': r'(2) 是光在刀片邊緣的衍射及干涉；(3) 是光碟上密集的坑紋令不同波長的光在不同方向加強（衍射及干涉）。兩者都是波的特性。(1) 反射可以用光沿直線傳播（及反射定律）解釋。',
  'why_en': r'(2) is due to diffraction and interference of light at the edge of the blade; (3) is due to the closely spaced tracks on the CD reinforcing different wavelengths in different directions (diffraction and interference). Both are wave properties. (1) Reflection can be explained with straight-line travel (and the law of reflection).'},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'以下哪些性質是聲波和光波\textbf{共有}的？\par (1) 會衍射\par (2) 會干涉\par (3) 可在真空中傳播',
  'en': r'Which of the following properties are \textbf{shared} by sound waves and light waves?\par (1) They can be diffracted.\par (2) They can interfere.\par (3) They can travel through a vacuum.',
  'opts_zh': O3['zh'], 'opts_en': O3['en'], 'answer': 'A',
  'why_zh': r'衍射和干涉是所有波的共同特性，(1)、(2) 正確。(3) 錯誤：聲波需要介質，只有光（電磁波）可在真空中傳播。',
  'why_en': r'Diffraction and interference are properties of all waves, so (1) and (2) are correct. (3) is incorrect: sound needs a medium; only light (an electromagnetic wave) can travel through a vacuum.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'在雙縫實驗中，用激光代替燈泡作光源有甚麼好處？\par (1) 激光是單色光，條紋較清晰。\par (2) 激光光束各部分的光是相干的，所以不需要在雙縫前加單縫。\par (3) 激光的速率比燈光高，條紋較快出現。',
  'en': r'What are the advantages of using a laser instead of a light bulb as the light source in a double-slit experiment?\par (1) Laser light is monochromatic, so the fringes are sharper.\par (2) The light across the laser beam is coherent, so no single slit is needed in front of the double slit.\par (3) Laser light travels faster than lamp light, so the fringes appear sooner.',
  'opts_zh': o3('1', '2', '12', '123')[0], 'opts_en': o3('1', '2', '12', '123')[1], 'answer': 'C',
  'why_zh': r'(1)、(2) 正確：激光是單色及相干的。(3) 錯誤：所有光在空氣中的速率相同。',
  'why_en': r'(1) and (2) are correct: laser light is monochromatic and coherent. (3) is incorrect: all light travels at the same speed in air.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'用光做雙縫實驗時，狹縫要窄至約 0.1 mm；但用微波示範干涉時，金屬板上的狹縫可闊數厘米。為甚麼？',
  'en': r'In a double-slit experiment with light, the slits must be as narrow as about 0.1 mm; but when microwaves are used to demonstrate interference, the slits in the metal plate can be a few centimetres wide. Why?',
  'opts_zh': ['微波的速率比光慢。', '微波不能穿過很窄的狹縫。', '微波的頻率比光高。', '微波的波長約為數厘米，狹縫的大小與波長相若時衍射才明顯，兩列波才能重疊產生干涉。'],
  'opts_en': ['Microwaves travel more slowly than light.', 'Microwaves cannot pass through very narrow slits.', 'Microwaves have a higher frequency than light.', 'Microwaves have wavelengths of a few centimetres; diffraction is noticeable only when the slit size is comparable to the wavelength, so that the two waves overlap and interfere.'],
  'answer': 'D',
  'why_zh': r'兩道狹縫的波要衍射散開、互相重疊才能干涉，而衍射在狹縫大小與波長相若時最明顯。光的波長很短，狹縫要很窄；微波波長約數厘米，狹縫可較闊。微波與光速率相同（A 錯），頻率較低（C 錯）。',
  'why_en': r'The waves from the two slits must spread out by diffraction and overlap to interfere, and diffraction is most noticeable when the slit size is comparable to the wavelength. Light has a very short wavelength, so the slits must be very narrow; microwaves have wavelengths of a few cm, so the slits can be wider. Microwaves travel at the same speed as light (A is wrong) and have a lower frequency (C is wrong).'},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave', '_chk': '$' + sci(fw19) + '$ Hz',
  'zh': r'某單色光在折射率為 1.33 的水中的波長是 450 nm。這光的頻率是多少？',
  'en': r'A monochromatic light has a wavelength of 450 nm in water of refractive index 1.33. What is the frequency of the light?',
  'opts': ['$' + sci(c / 450e-9) + '$ Hz', '$' + sci(fw19) + '$ Hz', '$' + sci(c * 1.33 / 450e-9) + '$ Hz', '$' + sci(c / (1.33 ** 2 * 450e-9)) + '$ Hz'], 'answer': 'B',
  'why_zh': r'水中光速 $v=\dfrac{3.0\times10^{8}}{1.33}=%s$ m s$^{-1}$，$f=\dfrac{v}{\lambda_w}=\dfrac{%s}{450\times10^{-9}}=%s$ Hz。A 用了真空光速配水中波長；C 誤乘 $n$；D 誤除以 $n^2$。' % (sci(c / 1.33), sci(c / 1.33), sci(fw19)),
  'why_en': r'Speed in water $v=\dfrac{3.0\times10^{8}}{1.33}=%s$ m s$^{-1}$, $f=\dfrac{v}{\lambda_w}=\dfrac{%s}{450\times10^{-9}}=%s$ Hz. A uses the speed in a vacuum with the wavelength in water; C wrongly multiplies by $n$; D wrongly divides by $n^2$.' % (sci(c / 1.33), sci(c / 1.33), sci(fw19))},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'在楊氏雙縫實驗中，屏幕上出現暗紋。暗紋說明了甚麼？',
  'en': r'In Young’s double-slit experiment, dark fringes appear on the screen. What do the dark fringes show?',
  'opts_zh': ['兩列光波在該處相消干涉，即光加光可以產生黑暗。', '光在該處被雙縫吸收。', '光沿直線傳播，所以沒有光到達該處。', '光在該處的頻率變為零。'],
  'opts_en': ['The two light waves interfere destructively there, i.e. light added to light can give darkness.', 'The light is absorbed by the double slit at those places.', 'Light travels in straight lines, so no light reaches those places.', 'The frequency of the light becomes zero there.'],
  'answer': 'A',
  'why_zh': r'暗紋處兩列光波反相相遇而抵消（相消干涉），這是波的特性。B、C、D 都不能解釋為何兩道狹縫都打開時才出現暗紋。',
  'why_en': r'At a dark fringe the two light waves meet in antiphase and cancel (destructive interference), a property of waves. B, C and D cannot explain why the dark fringes appear only when both slits are open.'},
]

# ======================================================================
#  wave — SQ
# ======================================================================
vq2 = c / 1.60; lq2g = 640 / 1.60; tq2b = 0.040 / vq2
Nq2 = 0.040 / (lq2g * 1e-9) - 0.040 / (640e-9)
nq3w = 600 / 451; lq3g = 600 / 1.50; nq3d = c / 1.24e8; lq3d = 600 / nq3d
lq4 = 2.8e-2; fq4w = c / lq4
nq7 = c / 2.25e8; lq7w = 589 / float(g(nq7))
nq9 = c / 2.04e8; lq9 = 1310 / nq9; fq9w = c / 1310e-9
dLq10 = 900e-9 * 1e9; Nq10 = dLq10 / 600
dLq10b = 1.8e-6; Nq10b = dLq10b / 600e-9; nd10 = sum(1 for k in range(10) if k + 0.5 < Nq10b)
dyq12 = 2.40 / 1.33


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}

Q += [
 SQ(1, 'wave', r'圖 1 顯示兩個相同的燈泡 X 和 Y 發出的光照到同一塊白色屏幕上。屏幕被均勻照亮，看不到任何干涉條紋。',
    r'Figure 1 shows the light from two identical light bulbs X and Y falling on the same white screen. The screen is evenly lit and no interference fringes are seen.',
    [P(2, 3, r'解釋為何屏幕上看不到干涉條紋。', r'Explain why no interference fringes are seen on the screen.',
       r'X 和 Y 不是相干光源： \quad 1\\ 兩燈的光由大量原子隨機發出，相位差不恆定（且頻率不止一個），干涉圖樣不斷快速改變，看起來只是均勻照明。 \quad 1',
       r'X and Y are not coherent sources: \quad 1\\ their light is emitted randomly by many atoms, so the phase difference is not constant (and there is a mixture of frequencies); any pattern changes so fast that the screen just looks evenly lit. \quad 1', '1+1'),
     P(2, 2, r'寫出兩個光源成為相干光源的兩個條件。', r'State two conditions for two light sources to be coherent.',
       r'頻率相同 \quad 1\\ 相位差恆定 \quad 1', r'Same frequency \quad 1\\ Constant phase difference \quad 1', '1+1'),
     P(1, 2, r'建議一個改動，使屏幕上出現穩定的干涉條紋。', r'Suggest one change so that stable interference fringes appear on the screen.',
       r'只用一個光源：例如用激光照射雙縫；或用一個燈泡加濾色片及單縫，再照射雙縫。 \quad 1',
       r'Use a single source: e.g. shine a laser on a double slit; or use one bulb with a colour filter and a single slit, then a double slit. \quad 1', '1')],
    fig_zh=two_bulbs_fig('zh'), fig_en=two_bulbs_fig('en'), **F1),

 SQ(3, 'wave', r'圖 1 顯示在空氣中波長為 640 nm 的單色光垂直射進一塊厚 4.0 cm、折射率為 1.60 的玻璃塊，然後射出到空氣中。',
    r'Figure 1 shows monochromatic light of wavelength 640 nm in air entering a glass block 4.0 cm thick with refractive index 1.60 at normal incidence, and then leaving into the air.',
    [P(2, 3, r'求光在玻璃中的速率。', r'Find the speed of light in the glass.',
       r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.60}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vq2),
       r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.60}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vq2), '1M+1A'),
     P(2, 3, r'求光在玻璃中的波長。', r'Find the wavelength of the light in the glass.',
       r'$\lambda_g=\dfrac{\lambda}{n}=\dfrac{640}{1.60}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(lq2g),
       r'$\lambda_g=\dfrac{\lambda}{n}=\dfrac{640}{1.60}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(lq2g), '1M+1A'),
     P(2, 3, r'求光穿過玻璃塊所需的時間。', r'Find the time taken for the light to pass through the glass block.',
       r'$t=\dfrac{0.040}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(vq2), sci(tq2b)),
       r'$t=\dfrac{0.040}{%s}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(vq2), sci(tq2b)), '1M+1A'),
     P(2, 3, r'玻璃塊內所容納的波長數目，比同樣厚度的空氣多多少個？', r'How many more wavelengths fit inside the glass block than in the same thickness of air?',
       r'玻璃：$\dfrac{0.040}{400\times10^{-9}}=1.00\times10^{5}$；空氣：$\dfrac{0.040}{640\times10^{-9}}=6.25\times10^{4}$ \quad 1M\\ 多 $%s$ 個 \quad 1A' % sci(Nq2),
       r'Glass: $\dfrac{0.040}{400\times10^{-9}}=1.00\times10^{5}$; air: $\dfrac{0.040}{640\times10^{-9}}=6.25\times10^{4}$ \quad 1M\\ $%s$ more \quad 1A' % sci(Nq2), '1M+1A')],
    fig_zh=block_fig('zh'), fig_en=block_fig('en'), **F1),

 SQ(2, 'wave', r'在空氣中波長為 600 nm 的單色光分別射進三種介質。下表列出部分數據。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Monochromatic light of wavelength 600 nm in air enters three different media. The table below shows some of the data. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    [P(2, 3, r'求水的折射率。', r'Find the refractive index of water.',
       r'$n=\dfrac{\lambda_{\text{空氣}}}{\lambda_{\text{水}}}=\dfrac{600}{451}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq3w),
       r'$n=\dfrac{\lambda_{\text{air}}}{\lambda_{\text{water}}}=\dfrac{600}{451}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq3w), '1M+1A'),
     P(1, 2, r'求光在玻璃中的波長。', r'Find the wavelength of the light in glass.',
       r'$\lambda=\dfrac{600}{1.50}=%s$ nm \quad 1' % g(lq3g), r'$\lambda=\dfrac{600}{1.50}=%s$ nm \quad 1' % g(lq3g), '1'),
     P(2, 3, r'求光在鑽石中的波長。', r'Find the wavelength of the light in diamond.',
       r'$n=\dfrac{3.0\times10^{8}}{1.24\times10^{8}}=%s$ \quad 1M\\ $\lambda=\dfrac{600}{%s}=%s$ nm \quad 1A' % (g(nq3d), g(nq3d), g(lq3d)),
       r'$n=\dfrac{3.0\times10^{8}}{1.24\times10^{8}}=%s$ \quad 1M\\ $\lambda=\dfrac{600}{%s}=%s$ nm \quad 1A' % (g(nq3d), g(nq3d), g(lq3d)), '1M+1A'),
     P(1, 2, r'光在三種介質中的頻率有何關係？', r'How do the frequencies of the light in the three media compare?',
       r'相同（$%s$ Hz），頻率由光源決定。 \quad 1' % sci(c / 600e-9, 2), r'The same ($%s$ Hz); the frequency is fixed by the source. \quad 1' % sci(c / 600e-9, 2), '1')],
    fig_zh=tab([[r'\textbf{介質}', r'\textbf{折射率}', r'\textbf{光速 / m s$^{-1}$}', r'\textbf{波長 / nm}'], ['水', '?', '', '451'], ['玻璃', '1.50', '', '?'], ['鑽石', '', r'$1.24\times10^{8}$', '?']], '|c|c|c|c|'),
    fig_en=tab([[r'\textbf{Medium}', r'\textbf{Refractive index}', r'\textbf{Speed / m s$^{-1}$}', r'\textbf{Wavelength / nm}'], ['water', '?', '', '451'], ['glass', '1.50', '', '?'], ['diamond', '', r'$1.24\times10^{8}$', '?']], '|c|c|c|c|')),

 SQ(2, 'wave', r'圖 1 顯示用微波示範干涉的裝置（俯視圖）。微波發射器發出波長 2.8 cm 的微波，射向一塊有兩道狹縫的金屬板。把接收器沿虛線移動時，讀數交替地升高和降低。',
    r'Figure 1 shows an arrangement for demonstrating interference with microwaves (top view). The transmitter emits microwaves of wavelength 2.8 cm towards a metal plate with two slits. As the receiver is moved along the dashed line, its reading rises and falls alternately.',
    [P(2, 3, r'求微波的頻率。', r'Find the frequency of the microwaves.',
       r'$f=\dfrac{3.0\times10^{8}}{2.8\times10^{-2}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq4w),
       r'$f=\dfrac{3.0\times10^{8}}{2.8\times10^{-2}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fq4w), '1M+1A'),
     P(2, 3, r'解釋為何接收器的讀數交替地升高和降低。', r'Explain why the reading of the receiver rises and falls alternately.',
       r'兩道狹縫發出的微波是相干的，在虛線上疊加產生干涉。 \quad 1\\ 讀數高的位置兩列波同相相遇（建設性干涉），讀數低的位置反相相遇（相消干涉）。 \quad 1',
       r'The microwaves from the two slits are coherent and superpose along the line, producing interference. \quad 1\\ Where the reading is high the waves meet in phase (constructive interference); where it is low they meet in antiphase (destructive interference). \quad 1', '1+1'),
     P(1, 2, r'若用金屬片遮住其中一道狹縫，接收器沿虛線移動時的讀數會怎樣？', r'If one slit is covered with a metal sheet, how will the reading change as the receiver is moved along the dashed line?',
       r'不再交替升降，讀數只在正對狹縫附近較大，向兩旁逐漸減弱（沒有干涉）。 \quad 1', r'It no longer rises and falls alternately; the reading is largest near the position opposite the slit and decreases gradually to either side (no interference). \quad 1', '1')],
    fig_zh=mw_fig('zh'), fig_en=mw_fig('en'), **F1),

 SQ(1, 'wave', r'圖 1 顯示鐘罩內放了一個正在響的電鈴和一個亮着的燈泡。把罩內的空氣慢慢抽走。',
    r'Figure 1 shows a ringing electric bell and a lit light bulb inside a bell jar. The air in the jar is slowly pumped out.',
    [P(2, 2, r'描述空氣被抽走時，對燈泡和電鈴的觀察結果。', r'Describe what is observed for the bulb and for the bell as the air is pumped out.',
       r'燈泡仍然可見，亮度不變 \quad 1\\ 鈴聲愈來愈弱，最後幾乎聽不到 \quad 1', r'The bulb can still be seen with no change in brightness \quad 1\\ The ringing becomes fainter and finally can hardly be heard \quad 1', '1+1'),
     P(2, 3, r'由此對光和聲音的傳播可得出甚麼結論？', r'What can be concluded about how light and sound travel?',
       r'光（電磁波）可在真空中傳播，不需要介質。 \quad 1\\ 聲音需要介質才能傳播。 \quad 1', r'Light (an electromagnetic wave) can travel through a vacuum and needs no medium. \quad 1\\ Sound needs a medium to travel. \quad 1', '1+1')],
    fig_zh=bell_fig('zh'), fig_en=bell_fig('en'), **F1),

 SQ(1, 'wave', r'下表比較聲波和光波的一些性質，其中四格留空。',
    r'The table below compares some properties of sound waves and light waves. Four boxes are left blank.',
    [P(4, 4, r'填寫表中 (i) 至 (iv)。', r'Fill in (i) to (iv) in the table.',
       r'(i) 縱波 \quad 1\\ (ii) 不需要 \quad 1\\ (iii) 約 $3.0\times10^{8}$ m s$^{-1}$ \quad 1\\ (iv) 會 \quad 1',
       r'(i) longitudinal \quad 1\\ (ii) no \quad 1\\ (iii) about $3.0\times10^{8}$ m s$^{-1}$ \quad 1\\ (iv) yes \quad 1', '1+1+1+1'),
     P(1, 2, r'寫出一個顯示光會干涉的實驗或現象。', r'State one experiment or phenomenon showing that light can interfere.',
       r'楊氏雙縫實驗中屏幕上出現明暗相間的條紋（或衍射光柵產生的亮點）。 \quad 1', r'Alternate bright and dark fringes on the screen in Young’s double-slit experiment (or the bright spots produced by a diffraction grating). \quad 1', '1')],
    fig_zh=tab([[r'\textbf{性質}', r'\textbf{聲波}', r'\textbf{光波}'], ['橫波／縱波', '(i)', '橫波'], ['傳播是否需要介質', '需要', '(ii)'], ['在空氣中的速率', r'約 340 m s$^{-1}$', '(iii)'], ['會否干涉', '會', '(iv)']], '|c|c|c|'),
    fig_en=tab([[r'\textbf{Property}', r'\textbf{Sound waves}', r'\textbf{Light waves}'], ['transverse / longitudinal', '(i)', 'transverse'], ['needs a medium to travel?', 'yes', '(ii)'], ['speed in air', r'about 340 m s$^{-1}$', '(iii)'], ['can interfere?', 'yes', '(iv)']], '|c|c|c|')),

 SQ(3, 'wave', r'十七、十八世紀時，科學家對光的本質有兩種理論。下表列出兩種理論對光由空氣射進水中時速率改變的預測。',
    r'In the 17th and 18th centuries, scientists had two theories about the nature of light. The table below shows what each theory predicts about the change in the speed of light when it passes from air into water.',
    [P(2, 3, r'後來有科學家量得光在水中的速率是 $2.25\times10^{8}$ m s$^{-1}$。求水的折射率。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）', r'Later, the speed of light in water was measured to be $2.25\times10^{8}$ m s$^{-1}$. Find the refractive index of water. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
       r'$n=\dfrac{c}{v}=\dfrac{3.0\times10^{8}}{2.25\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq7),
       r'$n=\dfrac{c}{v}=\dfrac{3.0\times10^{8}}{2.25\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq7), '1M+1A'),
     P(2, 3, r'這結果支持哪一種理論？解釋你的答案。', r'Which theory does this result support? Explain your answer.',
       r'波動說 \quad 1\\ 量得光在水中比在空氣中慢，與波動說的預測相符，與微粒說的預測相反。 \quad 1',
       r'The wave theory \quad 1\\ Light was found to be slower in water than in air, agreeing with the wave theory and contradicting the particle theory. \quad 1', '1+1'),
     P(2, 3, r'鈉燈發出在空氣中波長為 589 nm 的黃光。求這光在水中的波長。', r'A sodium lamp emits yellow light of wavelength 589 nm in air. Find the wavelength of this light in water.',
       r'$\lambda_w=\dfrac{589}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(nq7), g(lq7w)),
       r'$\lambda_w=\dfrac{589}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(nq7), g(lq7w)), '1M+1A')],
    fig_zh=tab([[r'\textbf{理論}', r'\textbf{預測：光在水中的速率}'], ['微粒說（光由微粒組成）', '比在空氣中快'], ['波動說（光是一種波）', '比在空氣中慢']], '|c|c|'),
    fig_en=tab([[r'\textbf{Theory}', r'\textbf{Prediction: speed of light in water}'], ['particle theory (light is made of particles)', 'faster than in air'], ['wave theory (light is a wave)', 'slower than in air']], '|c|c|')),

 SQ(2, 'wave', r'圖 1 中，兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一部訊號產生器，發出相同頻率的聲音。一名學生把咪高峰沿虛線移動，發現聲音交替地變大和變小。',
    r'In Figure 1, two loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of the same frequency. A student moves a microphone along the dashed line and finds that the sound becomes loud and soft alternately.',
    [P(2, 3, r'解釋為何聲音交替地變大和變小。', r'Explain why the sound becomes loud and soft alternately.',
       r'兩個揚聲器是相干波源，兩列聲波在虛線上疊加（干涉）。 \quad 1\\ 在同相相遇處建設性干涉（聲音大），反相相遇處相消干涉（聲音小）。 \quad 1',
       r'The loudspeakers are coherent sources and the two sound waves superpose (interfere) along the line. \quad 1\\ Where they meet in phase there is constructive interference (loud); where they meet in antiphase there is destructive interference (soft). \quad 1', '1+1'),
     P(2, 3, r'學生把 S$_2$ 改為連接另一部訊號產生器，並把兩部的頻率都調至 500 Hz。他發現大聲和細聲的位置不斷移動。解釋原因。', r'The student connects S$_2$ to a second signal generator instead, and sets both generators to 500 Hz. He finds that the positions of loud and soft sound keep moving. Explain why.',
       r'兩部訊號產生器的頻率不可能完全相同（相位亦互不相關）， \quad 1\\ 所以兩列聲波的相位差不斷改變，不是相干的，干涉圖樣不穩定。 \quad 1',
       r'The frequencies of two separate generators cannot be exactly the same (and their phases are unrelated), \quad 1\\ so the phase difference between the two waves keeps changing; they are not coherent and the pattern is not steady. \quad 1', '1+1'),
     P(1, 2, r'用 (b) 的結果解釋為何兩盞獨立的燈不能在屏幕上產生干涉條紋。', r'Use the result of (b) to explain why two separate lamps cannot produce interference fringes on a screen.',
       r'兩盞獨立的燈與兩部獨立的訊號產生器一樣，不是相干光源，相位差隨機改變，所以沒有穩定的條紋。 \quad 1',
       r'Like the two separate generators, two separate lamps are not coherent; the phase difference changes randomly, so there are no steady fringes. \quad 1', '1')],
    fig_zh=spk_fig('zh'), fig_en=spk_fig('en'), **F1),

 SQ(2, 'wave', r'光纖通訊使用在真空中波長為 1310 nm 的光。光在光纖芯內的速率是 $2.04\times10^{8}$ m s$^{-1}$。（真空中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Optical fibre communication uses light of wavelength 1310 nm in a vacuum. The speed of the light in the fibre core is $2.04\times10^{8}$ m s$^{-1}$. (Speed of light in a vacuum $=3.0\times10^{8}$ m s$^{-1}$)',
    [P(2, 3, r'求光纖芯的折射率。', r'Find the refractive index of the fibre core.',
       r'$n=\dfrac{3.0\times10^{8}}{2.04\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq9),
       r'$n=\dfrac{3.0\times10^{8}}{2.04\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(nq9), '1M+1A'),
     P(2, 3, r'求光在光纖芯內的波長。', r'Find the wavelength of the light in the fibre core.',
       r'$\lambda=\dfrac{1310}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(nq9), g(lq9)),
       r'$\lambda=\dfrac{1310}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(nq9), g(lq9)), '1M+1A'),
     P(2, 3, r'求光在光纖芯內的頻率，並解釋為何它與在真空中的頻率相同。', r'Find the frequency of the light in the fibre core, and explain why it is the same as in a vacuum.',
       r'$f=\dfrac{3.0\times10^{8}}{1310\times10^{-9}}=%s$ Hz \quad 1\\ 頻率由光源決定；每秒進入光纖的波數等於每秒離開的波數，所以頻率不變。 \quad 1' % sci(fq9w),
       r'$f=\dfrac{3.0\times10^{8}}{1310\times10^{-9}}=%s$ Hz \quad 1\\ The frequency is set by the source; the number of waves entering the fibre per second equals the number leaving, so the frequency does not change. \quad 1' % sci(fq9w), '1+1')]),

 SQ(3, 'wave', r'圖 1 中，一束波長 600 nm 的激光被半透鏡 B$_1$ 分成兩束，分別經平面鏡 M$_1$ 和 M$_2$ 反射，再在半透鏡 B$_2$ 重合，射到屏幕上。兩條路徑的長度相等，屏幕中央是亮點。',
    r'In Figure 1, a laser beam of wavelength 600 nm is split into two beams by a half-silvered mirror B$_1$. The beams are reflected by plane mirrors M$_1$ and M$_2$ and recombine at a half-silvered mirror B$_2$ before reaching the screen. The two paths have equal lengths, and the centre of the screen is bright.',
    [P(2, 3, r'解釋為何到達屏幕的兩束光是相干的。', r'Explain why the two beams reaching the screen are coherent.',
       r'兩束光來自同一激光的同一光束， \quad 1\\ 所以頻率相同，相位差恆定。 \quad 1', r'Both beams come from the same laser beam, \quad 1\\ so they have the same frequency and a constant phase difference. \quad 1', '1+1'),
     P(1, 2, r'解釋為何屏幕中央是亮點。', r'Explain why the centre of the screen is bright.',
       r'兩條路徑相等，程差為零，兩束光同相相遇，產生建設性干涉。 \quad 1', r'The paths are equal, so the path difference is zero; the beams meet in phase and interfere constructively. \quad 1', '1'),
     P(2, 3, r'現調節裝置，使經 M$_2$ 的路徑比經 M$_1$ 的路徑長 %s nm。求兩束光在屏幕中央的程差相當於多少個波長，並推斷屏幕中央是亮還是暗。' % g(dLq10, 3), r'The apparatus is now adjusted so that the path via M$_2$ is %s nm longer than the path via M$_1$. Find the path difference at the centre of the screen in terms of the wavelength, and deduce whether the centre is bright or dark.' % g(dLq10, 3),
       r'程差 $=\dfrac{%s}{600}\lambda=%s\lambda$ \quad 1\\ 暗：程差是半波長的奇數倍，兩束光反相相遇，產生相消干涉。 \quad 1' % (g(dLq10, 3), g(Nq10, 2)),
       r'Path difference $=\dfrac{%s}{600}\lambda=%s\lambda$ \quad 1\\ Dark: the path difference is an odd number of half-wavelengths, so the beams meet in antiphase and interfere destructively. \quad 1' % (g(dLq10, 3), g(Nq10, 2)), '1+1'),
     P(2, 3, r'由兩條路徑相等開始，慢慢加長經 M$_2$ 的路徑，直至程差為 %s $\mu$m。在這過程中，屏幕中央變暗多少次？最後中央是亮還是暗？' % g(dLq10b * 1e6, 2), r'Starting with equal path lengths, the path via M$_2$ is slowly lengthened until the path difference is %s $\mu$m. How many times does the centre of the screen become dark during the process? Is the centre finally bright or dark?' % g(dLq10b * 1e6, 2),
       r'最後程差 $=\dfrac{%s\times10^{-6}}{600\times10^{-9}}=%d\lambda$；程差為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$ 時中央變暗，共 %d 次 \quad 1\\ 最後程差是波長的整數倍，中央是亮的。 \quad 1' % (g(dLq10b * 1e6, 2), round(Nq10b), nd10),
       r'Final path difference $=\dfrac{%s\times10^{-6}}{600\times10^{-9}}=%d\lambda$; the centre is dark when the path difference is $0.5\lambda$, $1.5\lambda$ and $2.5\lambda$, i.e. %d times \quad 1\\ The final path difference is a whole number of wavelengths, so the centre is bright. \quad 1' % (g(dLq10b * 1e6, 2), round(Nq10b), nd10), '1+1')],
    fig_zh=mz_fig('zh'), fig_en=mz_fig('en'), **F1),

 SQ(1, 'wave', r'下表列出四項有關光的觀察。',
    r'The table below lists four observations about light.',
    [P(2, 2, r'哪兩項觀察顯示光具有波動性？', r'Which two observations show that light has a wave nature?',
       r'Q \quad 1\\ R \quad 1', r'Q \quad 1\\ R \quad 1', '1+1'),
     P(2, 3, r'解釋 Q 中暗紋如何形成。', r'Explain how the dark fringes in Q are formed.',
       r'來自兩道狹縫的光波在暗紋處反相相遇（程差為半波長的奇數倍）， \quad 1\\ 互相抵消，即相消干涉。 \quad 1', r'At a dark fringe the light waves from the two slits meet in antiphase (the path difference is an odd number of half-wavelengths), \quad 1\\ and cancel each other: destructive interference. \quad 1', '1+1')],
    fig_zh=tab([[r'\textbf{觀察}', r'\textbf{內容}'], ['P', '光被平面鏡反射'], ['Q', '光通過雙縫後，屏幕上出現明暗相間的條紋'], ['R', '激光通過很窄的單縫後散開'], ['S', '物件在陽光下形成清晰的影子']], '|c|l|'),
    fig_en=tab([[r'\textbf{Observation}', r'\textbf{Description}'], ['P', 'light is reflected by a plane mirror'], ['Q', 'alternate bright and dark fringes appear on a screen after light passes through a double slit'], ['R', 'laser light spreads out after passing through a very narrow single slit'], ['S', 'an object casts a sharp shadow in sunlight']], '|c|p{8.5cm}|')),

 SQ(2, 'wave', r'一名學生在空氣中做雙縫實驗，量得條紋間距是 2.40 mm。然後他把整套裝置（光源、雙縫及屏幕）浸在折射率為 1.33 的水中，其他設定不變。',
    r'A student performs a double-slit experiment in air and measures the fringe separation as 2.40 mm. He then immerses the whole apparatus (light source, double slit and screen) in water of refractive index 1.33, with everything else unchanged.',
    [P(2, 3, r'解釋為何在水中的條紋間距會改變。', r'Explain why the fringe separation changes in water.',
       r'光在水中速率較慢，頻率不變，所以波長變短（$\lambda_w=\dfrac{\lambda}{n}$）。 \quad 1\\ 條紋間距與波長成正比，所以條紋間距變小。 \quad 1',
       r'Light is slower in water while its frequency is unchanged, so its wavelength is shorter ($\lambda_w=\dfrac{\lambda}{n}$). \quad 1\\ The fringe separation is proportional to the wavelength, so it decreases. \quad 1', '1+1'),
     P(2, 3, r'求在水中的條紋間距。', r'Find the fringe separation in water.',
       r'$\Delta y_w=\dfrac{2.40}{1.33}$ \quad 1M\\ $=%s$ mm \quad 1A' % g(dyq12),
       r'$\Delta y_w=\dfrac{2.40}{1.33}$ \quad 1M\\ $=%s$ mm \quad 1A' % g(dyq12), '1M+1A'),
     P(1, 2, r'在水中，光的顏色會否改變？解釋你的答案。', r'Does the colour of the light change in water? Explain your answer.',
       r'不會，因為光的頻率不變，顏色由頻率決定。 \quad 1', r'No, because the frequency of the light is unchanged and the colour is determined by the frequency. \quad 1', '1')]),
]

# ======================================================================
#  wave — S
# ======================================================================
vs1 = c / 1.52
ns2 = c / 2.1e8
ls3 = 546 / 1.33
fs4 = c / (1.5 * 420e-9)
ns5 = 500 / 380
ts6 = 0.025 / (c / 1.5)
ls7 = 480 * 1.33 / 1.50
ts8 = 1000 * 1.5 / c - 1000 / c

Q += [
 S(1, 'wave', 2, 3, r'某玻璃的折射率是 1.52。求光在這玻璃中的速率。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
   r'A type of glass has a refractive index of 1.52. Find the speed of light in this glass. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
   r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.52}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vs1),
   r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.52}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vs1)),
 S(1, 'wave', 2, 3, r'光在某液體中的速率是 $2.1\times10^{8}$ m s$^{-1}$。求這液體的折射率。',
   r'The speed of light in a liquid is $2.1\times10^{8}$ m s$^{-1}$. Find the refractive index of the liquid.',
   r'$n=\dfrac{c}{v}=\dfrac{3.0\times10^{8}}{2.1\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(ns2),
   r'$n=\dfrac{c}{v}=\dfrac{3.0\times10^{8}}{2.1\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % g(ns2)),
 S(2, 'wave', 2, 3, r'水銀燈發出在空氣中波長為 546 nm 的綠光。綠光射進折射率為 1.33 的水中。求它在水中的波長。',
   r'A mercury lamp emits green light of wavelength 546 nm in air. The light enters water of refractive index 1.33. Find its wavelength in the water.',
   r'$\lambda_w=\dfrac{\lambda}{n}=\dfrac{546}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(ls3),
   r'$\lambda_w=\dfrac{\lambda}{n}=\dfrac{546}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(ls3)),
 S(2, 'wave', 3, 4, r'某單色光在折射率為 1.50 的玻璃中的波長是 420 nm。求這光的頻率。',
   r'A monochromatic light has a wavelength of 420 nm in glass of refractive index 1.50. Find the frequency of the light.',
   r'$v=\dfrac{3.0\times10^{8}}{1.50}=2.0\times10^{8}$ m s$^{-1}$ \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{2.0\times10^{8}}{420\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs4),
   r'$v=\dfrac{3.0\times10^{8}}{1.50}=2.0\times10^{8}$ m s$^{-1}$ \quad 1M\\ $f=\dfrac{v}{\lambda}=\dfrac{2.0\times10^{8}}{420\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fs4)),
 S(2, 'wave', 2, 3, r'某單色光在空氣中的波長是 500 nm，射進一塊透明膠後波長變為 380 nm。求這透明膠的折射率。',
   r'A monochromatic light has a wavelength of 500 nm in air. After entering a block of clear plastic, its wavelength becomes 380 nm. Find the refractive index of the plastic.',
   r'$n=\dfrac{\lambda_{\text{空氣}}}{\lambda_{\text{膠}}}=\dfrac{500}{380}$ \quad 1M\\ $=%s$ \quad 1A' % g(ns5),
   r'$n=\dfrac{\lambda_{\text{air}}}{\lambda_{\text{plastic}}}=\dfrac{500}{380}$ \quad 1M\\ $=%s$ \quad 1A' % g(ns5)),
 S(2, 'wave', 2, 3, r'光垂直穿過一塊厚 2.5 cm、折射率為 1.50 的玻璃。求光穿過玻璃所需的時間。',
   r'Light passes normally through a piece of glass 2.5 cm thick with refractive index 1.50. Find the time taken for the light to pass through the glass.',
   r'$v=\dfrac{3.0\times10^{8}}{1.50}=2.0\times10^{8}$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{0.025}{2.0\times10^{8}}=%s$ s \quad 1A' % sci(ts6),
   r'$v=\dfrac{3.0\times10^{8}}{1.50}=2.0\times10^{8}$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{0.025}{2.0\times10^{8}}=%s$ s \quad 1A' % sci(ts6)),
 S(3, 'wave', 3, 4, r'某單色光在水（折射率 1.33）中的波長是 480 nm。光由水射進折射率為 1.50 的玻璃。求光在玻璃中的波長。',
   r'A monochromatic light has a wavelength of 480 nm in water (refractive index 1.33). The light passes from the water into glass of refractive index 1.50. Find its wavelength in the glass.',
   r'空氣中 $\lambda=1.33\times480=%s$ nm \quad 1M\\ 玻璃中 $\lambda_g=\dfrac{%s}{1.50}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(1.33 * 480), g(1.33 * 480), g(ls7)),
   r'In air $\lambda=1.33\times480=%s$ nm \quad 1M\\ In glass $\lambda_g=\dfrac{%s}{1.50}$ \quad 1M\\ $=%s$ nm \quad 1A' % (g(1.33 * 480), g(1.33 * 480), g(ls7))),
 S(3, 'wave', 3, 4, r'兩個光脈衝同時出發，一個沿 1.0 km 長、折射率為 1.50 的光纖傳播，另一個在空氣中直線傳播 1.0 km。兩者到達終點的時間相差多少？（空氣中光速取 $3.0\times10^{8}$ m s$^{-1}$）',
   r'Two light pulses start at the same time. One travels along 1.0 km of optical fibre of refractive index 1.50; the other travels 1.0 km in a straight line through air. What is the difference in their arrival times? (Take the speed of light in air as $3.0\times10^{8}$ m s$^{-1}$.)',
   r'光纖：$t_1=\dfrac{1000}{2.0\times10^{8}}=5.0\times10^{-6}$ s \quad 1M\\ 空氣：$t_2=\dfrac{1000}{3.0\times10^{8}}=3.33\times10^{-6}$ s \quad 1M\\ 相差 $%s$ s \quad 1A' % sci(ts8),
   r'Fibre: $t_1=\dfrac{1000}{2.0\times10^{8}}=5.0\times10^{-6}$ s \quad 1M\\ Air: $t_2=\dfrac{1000}{3.0\times10^{8}}=3.33\times10^{-6}$ s \quad 1M\\ Difference $=%s$ s \quad 1A' % sci(ts8)),
]


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('em', 'MC'): 30, ('em', 'SQ'): 18, ('em', 'S'): 12,
                           ('wave', 'MC'): 20, ('wave', 'SQ'): 12, ('wave', 'S'): 8}), cnt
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
            if '_chk_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], (i, q['opts_en'][idx])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert abs(N30b - N30a - 4500) < 1e-6 and abs(Nw13 - 7500) < 1e-6 and abs(cq13 - 2.989e8) < 1e6
    assert abs(Nq10 - 1.5) < 1e-9 and abs(Nq10b - 3) < 1e-9 and nd10 == 3 and abs(Nq2 - 37500) < 1e-6 and abs(ls12 - 3.0) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
