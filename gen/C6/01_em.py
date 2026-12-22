import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
TOPICS = {'em': {'zh': '電磁波譜', 'en': 'The electromagnetic spectrum'}}
c = 3.0e8


def sci(x, sf=2):
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e, sf - 1)
    if abs(m) >= 10:
        m /= 10; e += 1
    return ('%.*f' % (sf - 1, m)) + r'\times10^{%d}' % e


def g(x, sf=3):
    return '%.*g' % (sf, x)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def T(body):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + body + r'\end{tikzpicture}'


# ---------------- 數據 ----------------
f4 = 5.8e9; l4 = c / f4                      # Wi-Fi 5.8 GHz
l5 = 0.10e-9; f5 = c / l5                    # X 射線 0.10 nm
f6 = 864e3; l6 = c / f6                      # AM 864 kHz
f7 = 1.5e13; l7 = c / f7                     # 紅外線
lm12 = c / 10e9; ratio12 = lm12 / 500e-9     # 10 GHz 微波 / 500 nm 光
l13 = 3.0e-6; f13 = c / l13
f16 = 100e6; l16 = c / f16; N16 = 1.2e3 / l16
fS1 = 1.8e9; lS1 = c / fS1
lS2 = 532e-9; fS2 = c / lS2
lS3 = 3.2e-2; fS3 = c / lS3
tS4 = 8.3 * 60; dS4 = c * tS4
dS5 = 7.8e10; tS5 = 2 * dS5 / c
fxS6, frS6 = 6.0e18, 600e3; rS6 = fxS6 / frS6
lB = 1e-2; fB = c / lB                       # SQ1 B
lR = 250e-9; fR = c / lR                     # SQ2 R
fN = 13.56e6; lN = c / fN                    # SQ3 NFC
fsat = 12e9; lsat = c / fsat; hsat = 3.6e7; tsat = 2 * hsat / c
fU1, fU2 = c / 315e-9, c / 280e-9            # SQ5 UVB
fred = c / 700e-9                            # SQ6

assert abs(l4 - 0.05172) < 1e-4 and abs(l6 - 347.2) < 0.1 and abs(N16 - 400) < 1e-9

# ---------------- 圖 ----------------
def spec_axis(lang):
    sx = 0.72
    b = r'\draw[thick,-{Stealth[length=2.4mm]}] (0,0) -- (%.2f,0);' % (14 * sx + 0.6)
    for k in range(-12, 3):
        x = (k + 12) * sx
        b += r'\draw (%.3f,0) -- (%.3f,-0.15);' % (x, x)
        if k % 2 == 0:
            b += r'\node[below,font=\footnotesize] at (%.3f,-0.15) {$10^{%d}$};' % (x, k)
    b += r'\node[right] at (%.2f,0) {%s};' % (14 * sx + 0.6, '波長 / m' if lang == 'zh' else 'wavelength / m')
    for lab, lg in (('A', math.log10(5e-7)), ('B', -2), ('C', -5)):
        x = (lg + 12) * sx
        b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,0.9) -- (%.3f,0.08); \node[above] at (%.3f,0.9) {%s};' % (x, x, x, lab)
    return T(b)


def sat_fig(lang):
    zh = lang == 'zh'
    b = r'\draw[thick] (-4.2,0) .. controls (0,0.9) .. (4.2,0);'
    b += r'\node[below] at (0,0.3) {%s};' % ('地球表面' if zh else "Earth's surface")
    # 地面站
    b += r'\draw[thick] (-2.6,0.38) -- (-2.6,0.75); \draw[thick] (-3.0,1.05) arc (200:340:0.42);'
    b += r'\node[left,align=right,font=\footnotesize] at (-3.05,0.8) {%s};' % ('發射站' if zh else 'transmitting\\\\station')
    b += r'\draw[thick] (2.6,0.38) -- (2.6,0.75); \draw[thick] (2.2,1.05) arc (200:340:0.42);'
    b += r'\node[right,align=left,font=\footnotesize] at (3.05,0.8) {%s};' % ('接收站' if zh else 'receiving\\\\station')
    # 衞星
    b += r'\draw[thick] (-0.25,4.3) rectangle (0.25,4.7); \draw (-1.05,4.42) rectangle (-0.25,4.58) (0.25,4.42) rectangle (1.05,4.58);'
    b += r'\node[above] at (0,4.7) {%s};' % ('通訊衞星' if zh else 'communication satellite')
    b += ray(-2.6, 1.05, -0.25, 4.3, 'thick,dashed') + ray(0.25, 4.3, 2.6, 1.05, 'thick,dashed')
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (-4.4,0.0) -- (-4.4,4.5) node[midway,left,align=right] {$3.6\times10^{7}$ m\\%s};' % ('（高度）' if zh else '(height)')
    b += r'\draw[gray] (-4.55,4.5) -- (-1.1,4.5);'
    return T(b)


def _prism_rays(n, P0, d0):
    """光線經等邊三稜鏡兩次折射（2D 史涅耳定律），回傳入射點、出射點、出射方向。"""
    import numpy as _np
    A, B, C = _np.array([0., 0.]), _np.array([2.4, 0.]), _np.array([1.2, 2.4 * math.sqrt(3) / 2])
    def hit(P, d, U, V):
        M = _np.array([d, U - V]).T
        t, u = _np.linalg.solve(M, U - P)
        return P + t * d
    def refr(d, nrm, n1, n2):
        d = d / _np.linalg.norm(d); nrm = nrm / _np.linalg.norm(nrm)
        if _np.dot(d, nrm) > 0: nrm = -nrm
        ci = -_np.dot(d, nrm); r = n1 / n2; k = 1 - r * r * (1 - ci * ci)
        return r * d + (r * ci - math.sqrt(k)) * nrm
    d0 = _np.array(d0) / _np.linalg.norm(d0)
    P1 = hit(_np.array(P0), d0, A, C)
    e = C - A; d1 = refr(d0, _np.array([-e[1], e[0]]), 1.0, n)
    P2 = hit(P1, d1, B, C)
    e = C - B; d2 = refr(d1, _np.array([-e[1], e[0]]), n, 1.0)
    return P1, P2, d2


def prism_fig(lang):
    """(a) 側面：陽光經三稜鏡色散射到屏幕；(b) 屏幕正面：光譜及兩支溫度計。"""
    zh = lang == 'zh'
    b = r'\draw[thick] (0,0) -- (2.4,0) -- (1.2,2.078) -- cycle;'
    P0, d0 = (-2.4, -0.15), (1.0, 0.42)
    sx = 6.4
    ends = []
    for k, n in enumerate((1.46, 1.49, 1.52, 1.55, 1.58, 1.61)):
        P1, P2, d2 = _prism_rays(n, P0, d0)
        t = (sx - P2[0]) / d2[0]
        E = P2 + t * d2
        ends.append(E[1])
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (P1[0], P1[1], P2[0], P2[1], E[0], E[1])
    b += ray(P0[0], P0[1], P1[0], P1[1])
    b += r'\node[above left,inner sep=2pt] at (%.2f,%.2f) {%s};' % (P0[0] + 0.9, P0[1] + 0.35, '陽光' if zh else 'sunlight')
    top, bot = max(ends), min(ends)
    b += r'\draw[line width=1.6pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (sx, bot - 1.0, sx, top + 1.2)
    b += r'\node[below] at (%.2f,%.2f) {%s};' % (sx, bot - 1.0, '屏幕' if zh else 'screen')
    b += r'\node[right,font=\footnotesize] at (%.2f,%.3f) {%s}; \node[right,font=\footnotesize] at (%.2f,%.3f) {%s};' % (
        sx + 0.05, top, '紅' if zh else 'red', sx + 0.05, bot, '紫' if zh else 'violet')
    b += r'\node[font=\small] at (2.0,%.2f) {%s};' % (bot - 1.55, '(a) 側面' if zh else '(a) Side view')
    # (b) 屏幕正面
    ox = 9.0
    names = ['紅', '橙', '黃', '綠', '藍', '紫'] if zh else ['red', 'orange', 'yellow', 'green', 'blue', 'violet']
    h, y0, x1, x2 = 0.42, 2.0, ox + 1.05, ox + 3.85
    b += r'\draw[line width=0.6pt] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (ox, y0 - 6 * h - 0.35, ox + 5.0, y0 + 1.75)
    for i, nm in enumerate(names):
        yy = y0 - (i + 1) * h
        b += r'\fill[black!%d] (%.2f,%.3f) rectangle (%.2f,%.3f);' % (6 + 4 * i, x1, yy, x2, yy + h)
        b += r'\draw[line width=0.3pt] (%.2f,%.3f) rectangle (%.2f,%.3f);' % (x1, yy, x2, yy + h)
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (%.2f,%.3f) {%s};' % (x1, yy + h / 2, nm)
    b += r'\draw[dashed,line width=0.4pt] (%.2f,%.3f) rectangle (%.2f,%.3f);' % (x1, y0, x2, y0 + 0.9)
    b += r'\node[font=\scriptsize,above,inner sep=2pt] at (%.2f,%.3f) {%s};' % ((x1 + x2) / 2, y0 + 0.9, '紅光以外（看不見光）' if zh else 'beyond red (no light seen)')
    from figlib import thermometer
    for lab, yy in (('Q', y0 + 0.45), ('P', y0 - 3.5 * h)):
        b += r'\begin{scope}[shift={(%.2f,%.3f)},rotate=-90]' % (x1 + 0.45, yy) + thermometer(0, 0, length=3.0, level=0.45) + r'\end{scope}'
        b += r'\node[right,inner sep=3pt] at (%.2f,%.3f) {%s};' % (x1 + 0.45 + 3.0, yy, lab)
    b += r'\node[font=\small] at (%.2f,%.2f) {%s};' % (ox + 2.5, bot - 1.55, '(b) 屏幕正面' if zh else '(b) Front view of the screen')
    return T(b)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


Q = [
 # ================= MC =================
 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'以下哪項按頻率由低至高排列電磁波？',
  'en': r'Which of the following lists the electromagnetic waves in order of increasing frequency?',
  'opts_zh': ['微波、紫外線、可見光、$\\gamma$ 射線', '微波、可見光、X 射線、$\\gamma$ 射線', '$\\gamma$ 射線、X 射線、可見光、微波', '可見光、微波、X 射線、$\\gamma$ 射線'],
  'opts_en': ['microwaves, ultraviolet, visible light, $\\gamma$-rays', 'microwaves, visible light, X-rays, $\\gamma$-rays', '$\\gamma$-rays, X-rays, visible light, microwaves', 'visible light, microwaves, X-rays, $\\gamma$-rays'],
  'answer': 'B',
  'why_zh': r'頻率由低至高：無線電波、微波、紅外線、可見光、紫外線、X 射線、$\gamma$ 射線。A 把紫外線與可見光倒轉；C 是頻率由高至低（即波長由短至長）；D 把可見光與微波倒轉。',
  'why_en': r'In order of increasing frequency: radio waves, microwaves, infrared, visible light, ultraviolet, X-rays, $\gamma$-rays. A swaps ultraviolet and visible light; C is in decreasing frequency (increasing wavelength); D swaps visible light and microwaves.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'以下哪一個物理量對所有電磁波在真空中都相同？',
  'en': r'Which of the following quantities is the same for all electromagnetic waves in a vacuum?',
  'opts_zh': ['頻率', '波長', '振幅', '速率'], 'opts_en': ['frequency', 'wavelength', 'amplitude', 'speed'],
  'answer': 'D',
  'why_zh': r'所有電磁波在真空中都以相同速率 $c=3.0\times10^{8}$ m s$^{-1}$ 傳播。不同的電磁波頻率和波長都不同；振幅取決於波源的強度。',
  'why_en': r'All electromagnetic waves travel at the same speed $c=3.0\times10^{8}$ m s$^{-1}$ in a vacuum. Different electromagnetic waves have different frequencies and wavelengths; the amplitude depends on the strength of the source.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'以下哪些有關電磁波的陳述是正確的？\par (1) 電磁波是橫波。\par (2) 電磁波可以在真空中傳播。\par (3) 電磁波須依靠介質中的粒子振動來傳播。',
  'en': r'Which of the following statements about electromagnetic waves is/are correct?\par (1) Electromagnetic waves are transverse waves.\par (2) Electromagnetic waves can travel through a vacuum.\par (3) Electromagnetic waves need the vibration of particles in a medium to travel.',
  'opts_zh': ['只有 (1) 和 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) and (2) only', '(1) and (3) only', '(2) and (3) only', '(1), (2) and (3)'],
  'answer': 'A',
  'why_zh': r'(1) 正確：電磁波是橫波。(2) 正確：例如陽光可經真空的太空到達地球。(3) 錯誤：電磁波不需要介質，(3) 描述的是機械波（例如聲波）。',
  'why_en': r'(1) Correct: electromagnetic waves are transverse. (2) Correct: e.g. sunlight reaches the Earth through the vacuum of space. (3) Incorrect: electromagnetic waves do not need a medium; (3) describes mechanical waves such as sound.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'em', '_chk': g(l4 * 100) + ' cm',
  'zh': r'某無線路由器以頻率 5.8 GHz 的微波傳送訊號。這微波在空氣中的波長是多少？（空氣中電磁波的速率 $=3.0\times10^{8}$ m s$^{-1}$）',
  'en': r'A wireless router sends signals using microwaves of frequency 5.8 GHz. What is the wavelength of the microwaves in air? (Speed of electromagnetic waves in air $=3.0\times10^{8}$ m s$^{-1}$)',
  'opts': ['0.517 cm', g(l4 * 100) + ' cm', '51.7 cm', '19.3 m'], 'answer': 'B',
  'why_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{5.8\times10^{9}}=%s$ m $=%s$ cm。A 把 G 當作 $10^{10}$；C 把 G 當作 $10^{8}$；D 誤用 $\dfrac{f}{c}$。' % (g(l4), g(l4 * 100)),
  'why_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{5.8\times10^{9}}=%s$ m $=%s$ cm. A takes G as $10^{10}$; C takes G as $10^{8}$; D wrongly uses $\dfrac{f}{c}$.' % (g(l4), g(l4 * 100))},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': '$' + sci(f5) + '$ Hz',
  'zh': r'醫院所用的 X 射線在真空中的波長是 0.10 nm。它的頻率是多少？',
  'en': r'The X-rays used in a hospital have a wavelength of 0.10 nm in a vacuum. What is their frequency?',
  'opts': ['$3.3\\times10^{-19}$ Hz', '$3.0\\times10^{9}$ Hz', '$3.0\\times10^{17}$ Hz', '$' + sci(f5) + '$ Hz'], 'answer': 'D',
  'why_zh': r'$\lambda=0.10\times10^{-9}=1.0\times10^{-10}$ m，$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{1.0\times10^{-10}}=%s$ Hz。A 誤用 $\dfrac{\lambda}{c}$；B 沒有換算 nm（當作 0.10 m）；C 把 0.10 nm 錯換成 $1.0\times10^{-9}$ m。' % sci(f5),
  'why_en': r'$\lambda=0.10\times10^{-9}=1.0\times10^{-10}$ m, $f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{1.0\times10^{-10}}=%s$ Hz. A wrongly uses $\dfrac{\lambda}{c}$; B does not convert nm (takes 0.10 m); C wrongly converts 0.10 nm to $1.0\times10^{-9}$ m.' % sci(f5)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em', '_chk': g(l6) + ' m',
  'zh': r'某 AM 電台以頻率 864 kHz 的無線電波廣播。這無線電波在空氣中的波長是多少？',
  'en': r'An AM radio station broadcasts using radio waves of frequency 864 kHz. What is the wavelength of the radio waves in air?',
  'opts': [g(l6) + ' m', '0.347 m', '$2.88\\times10^{-3}$ m', '$3.47\\times10^{5}$ m'], 'answer': 'A',
  'why_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{864\times10^{3}}=%s$ m。B 把 k 當作 M（$10^{6}$）；C 誤用 $\dfrac{f}{c}$；D 沒有把 kHz 換成 Hz。' % g(l6),
  'why_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{864\times10^{3}}=%s$ m. B takes k as M ($10^{6}$); C wrongly uses $\dfrac{f}{c}$; D does not convert kHz to Hz.' % g(l6)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'某電磁波在真空中的頻率是 $1.5\times10^{13}$ Hz。它最可能是哪一種電磁波？',
  'en': r'An electromagnetic wave has a frequency of $1.5\times10^{13}$ Hz in a vacuum. Which type of electromagnetic wave is it most likely to be?',
  'opts_zh': ['微波', '紫外線', '紅外線', 'X 射線'], 'opts_en': ['microwaves', 'ultraviolet', 'infrared', 'X-rays'],
  'answer': 'C',
  'why_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.5\times10^{13}}=%s$ m $=20\ \mu$m，比可見光（約 400–700 nm）長但比微波（約 1 mm 至 0.1 m）短，所以是紅外線。只看「$10^{13}$ 很大」而選紫外線或 X 射線是常見錯誤。' % sci(l7),
  'why_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.5\times10^{13}}=%s$ m $=20\ \mu$m, longer than visible light (about 400–700 nm) but shorter than microwaves (about 1 mm to 0.1 m), so it is infrared. Choosing ultraviolet or X-rays just because $10^{13}$ looks large is a common mistake.' % sci(l7)},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'在漆黑的倒塌建築物中，救援人員用熱影像相機尋找被困的人。這種相機探測的是哪一種電磁波？',
  'en': r'In a dark collapsed building, rescuers use a thermal imaging camera to look for trapped people. Which type of electromagnetic wave does the camera detect?',
  'opts_zh': ['紫外線', '紅外線', '微波', '無線電波'], 'opts_en': ['ultraviolet', 'infrared', 'microwaves', 'radio waves'],
  'answer': 'B',
  'why_zh': r'所有溫暖的物體（包括人體）都會發出紅外線，熱影像相機探測紅外線，因此在黑暗中也能「看見」人。人體不會發出大量紫外線；微波和無線電波不是熱影像所用的輻射。',
  'why_en': r'All warm objects (including the human body) emit infrared radiation. A thermal imaging camera detects infrared, so it can "see" people in the dark. The body does not emit much ultraviolet; microwaves and radio waves are not used in thermal imaging.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些有關電磁波危害的陳述是正確的？\par (1) 長時間曝曬在陽光下，其中的紫外線會令皮膚曬傷，甚至增加患皮膚癌的風險。\par (2) X 射線和 $\gamma$ 射線能破壞活細胞。\par (3) 無線電波的頻率最低，所以完全不能穿過人體。',
  'en': r'Which of the following statements about the hazards of electromagnetic waves is/are correct?\par (1) Prolonged exposure to the ultraviolet radiation in sunlight can cause sunburn and increase the risk of skin cancer.\par (2) X-rays and $\gamma$-rays can damage living cells.\par (3) Radio waves have the lowest frequency, so they cannot pass through the human body at all.',
  'opts_zh': ['只有 (1)', '只有 (3)', '只有 (1) 和 (2)', '只有 (2) 和 (3)'],
  'opts_en': ['(1) only', '(3) only', '(1) and (2) only', '(2) and (3) only'],
  'answer': 'C',
  'why_zh': r'(1) 和 (2) 正確：頻率越高的電磁波能量越高，紫外線、X 射線和 $\gamma$ 射線都可傷害細胞。(3) 錯誤：無線電波可以穿過人體（例如在室內和衣袋中的收音機仍收到訊號），頻率低不代表不能穿過物體。',
  'why_en': r'(1) and (2) are correct: higher-frequency electromagnetic waves carry more energy, and ultraviolet, X-rays and $\gamma$-rays can all harm cells. (3) is incorrect: radio waves can pass through the human body (e.g. a radio in a pocket still receives signals); a low frequency does not mean they cannot pass through objects.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪一組電磁波與其來源\textbf{不}相配？',
  'en': r'Which of the following pairs of electromagnetic wave and its source is \textbf{NOT} correctly matched?',
  'opts_zh': ['$\\gamma$ 射線 —— 放射性物質', 'X 射線 —— X 射線管（高速電子撞擊金屬靶）', '紅外線 —— 熱的物體，例如人體', '紫外線 —— 微波爐內的磁控管'],
  'opts_en': ['$\\gamma$-rays — radioactive substances', 'X-rays — X-ray tubes (fast electrons hitting a metal target)', 'infrared — hot objects such as the human body', 'ultraviolet — the magnetron inside a microwave oven'],
  'answer': 'D',
  'why_zh': r'微波爐的磁控管產生的是微波。紫外線的來源包括太陽、水銀燈和消毒燈管。A、B、C 都是正確的配對。',
  'why_en': r'The magnetron in a microwave oven produces microwaves. Sources of ultraviolet include the Sun, mercury lamps and germicidal lamps. A, B and C are all correct pairs.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'一顆遙遠的恆星爆發時，同時發出 $\gamma$ 射線和可見光。兩者都經真空傳到地球。以下哪項正確？',
  'en': r'A distant star explodes and emits $\gamma$-rays and visible light at the same time. Both travel through a vacuum to the Earth. Which of the following is correct?',
  'opts_zh': ['$\\gamma$ 射線先到達，因為它的頻率較高。', '可見光先到達，因為它的波長較長。', '兩者同時到達。', '答案取決於恆星與地球的距離。'],
  'opts_en': ['The $\\gamma$-rays arrive first because their frequency is higher.', 'The visible light arrives first because its wavelength is longer.', 'Both arrive at the same time.', 'It depends on the distance between the star and the Earth.'],
  'answer': 'C',
  'why_zh': r'所有電磁波在真空中的速率都是 $c$，與頻率和波長無關，所以兩者走相同距離所需的時間相同。A、B 誤以為速率與頻率或波長有關；D：距離相同、速率相同，時間必定相同。',
  'why_en': r'All electromagnetic waves travel at speed $c$ in a vacuum, independent of frequency and wavelength, so both take the same time to cover the same distance. A and B wrongly assume the speed depends on frequency or wavelength; D: same distance and same speed always give the same time.'},

 {'kind': 'MC', 'diff': 3, 'topic': 'em', '_chk': '$' + sci(ratio12) + '$',
  'zh': r'某雷達所用的微波在空氣中的頻率是 10 GHz，而一束綠光在空氣中的波長是 500 nm。微波的波長是綠光波長的多少倍？',
  'en': r'The microwaves used by a radar have a frequency of 10 GHz in air, while a beam of green light has a wavelength of 500 nm in air. How many times is the wavelength of the microwaves compared with that of the green light?',
  'opts': ['$60$', '$' + sci(ratio12) + '$', '$6.0\\times10^{5}$', '$1.7\\times10^{-5}$'], 'answer': 'B',
  'why_zh': r'微波：$\lambda=\dfrac{3.0\times10^{8}}{10\times10^{9}}=0.030$ m。倍數 $=\dfrac{0.030}{500\times10^{-9}}=%s$。A 把 nm 當作 $\mu$m；C 把 GHz 當作 $10^{8}$ Hz；D 把比例倒轉。' % sci(ratio12),
  'why_en': r'Microwaves: $\lambda=\dfrac{3.0\times10^{8}}{10\times10^{9}}=0.030$ m. Ratio $=\dfrac{0.030}{500\times10^{-9}}=%s$. A takes nm as $\mu$m; C takes GHz as $10^{8}$ Hz; D inverts the ratio.' % sci(ratio12)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'某電磁波在真空中的波長是 3.0 $\mu$m。以下哪項正確地指出它的頻率及類別？',
  'en': r'An electromagnetic wave has a wavelength of 3.0 $\mu$m in a vacuum. Which of the following correctly gives its frequency and type?',
  'opts_zh': ['$1.0\\times10^{14}$ Hz，紫外線', '$1.0\\times10^{17}$ Hz，紫外線', '$1.0\\times10^{17}$ Hz，紅外線', '$1.0\\times10^{14}$ Hz，紅外線'],
  'opts_en': ['$1.0\\times10^{14}$ Hz, ultraviolet', '$1.0\\times10^{17}$ Hz, ultraviolet', '$1.0\\times10^{17}$ Hz, infrared', '$1.0\\times10^{14}$ Hz, infrared'],
  'answer': 'D',
  'why_zh': r'$f=\dfrac{3.0\times10^{8}}{3.0\times10^{-6}}=%s$ Hz。波長 3.0 $\mu$m 比紅光（約 700 nm）長，所以是紅外線。B、C 把 $\mu$m 當作 nm；A、B 把「比可見光長」誤當作紫外線。' % sci(f13),
  'why_en': r'$f=\dfrac{3.0\times10^{8}}{3.0\times10^{-6}}=%s$ Hz. A wavelength of 3.0 $\mu$m is longer than red light (about 700 nm), so it is infrared. B and C take $\mu$m as nm; A and B wrongly associate a wavelength longer than visible light with ultraviolet.' % sci(f13)},

 {'kind': 'MC', 'diff': 1, 'topic': 'em',
  'zh': r'某電磁波的波長與一個足球場的長度（約 100 m）相若。它最可能是',
  'en': r'An electromagnetic wave has a wavelength comparable to the length of a football pitch (about 100 m). It is most likely to be',
  'opts_zh': ['無線電波。', '微波。', '紅外線。', '$\\gamma$ 射線。'], 'opts_en': ['radio waves.', 'microwaves.', 'infrared.', '$\\gamma$-rays.'],
  'answer': 'A',
  'why_zh': r'無線電波是電磁波譜中波長最長的部分（由約 0.1 m 至數 km）。微波約為 1 mm 至 0.1 m；紅外線和 $\gamma$ 射線的波長遠比 1 m 短。',
  'why_en': r'Radio waves have the longest wavelengths in the electromagnetic spectrum (from about 0.1 m to several km). Microwaves are about 1 mm to 0.1 m; infrared and $\gamma$-rays have wavelengths far shorter than 1 m.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'一個電台以頻率 90 MHz 的無線電波廣播，另一個通訊系統使用頻率 9.0 GHz 的微波。在真空中，以下哪些陳述是正確的？\par (1) 微波的波長是無線電波波長的 $\dfrac{1}{100}$。\par (2) 兩者的速率相同。\par (3) 微波是縱波，而無線電波是橫波。',
  'en': r'A radio station broadcasts using radio waves of frequency 90 MHz, and a communication system uses microwaves of frequency 9.0 GHz. In a vacuum, which of the following statements is/are correct?\par (1) The wavelength of the microwaves is $\dfrac{1}{100}$ of that of the radio waves.\par (2) Both travel at the same speed.\par (3) Microwaves are longitudinal waves while radio waves are transverse waves.',
  'opts_zh': ['只有 (2)', '只有 (1) 和 (2)', '只有 (1) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(2) only', '(1) and (2) only', '(1) and (3) only', '(1), (2) and (3)'],
  'answer': 'B',
  'why_zh': r'$9.0\ \text{GHz}=9000$ MHz，頻率是 90 MHz 的 100 倍。由 $c=f\lambda$，$c$ 相同，波長是 $\dfrac{1}{100}$，(1) 正確。(2) 正確：所有電磁波在真空中速率相同。(3) 錯誤：所有電磁波都是橫波。',
  'why_en': r'$9.0\ \text{GHz}=9000$ MHz, which is 100 times 90 MHz. By $c=f\lambda$ with the same $c$, the wavelength is $\dfrac{1}{100}$, so (1) is correct. (2) is correct: all electromagnetic waves travel at the same speed in a vacuum. (3) is incorrect: all electromagnetic waves are transverse.'},

 {'kind': 'MC', 'diff': 3, 'topic': 'em', '_chk': '%d' % round(N16),
  'zh': r'一個發射站與一部接收器相距 1.2 km。發射站發出頻率 100 MHz 的無線電波。兩者之間的距離相等於多少個這無線電波的波長？',
  'en': r'A transmitting station and a receiver are 1.2 km apart. The station emits radio waves of frequency 100 MHz. How many wavelengths of these radio waves fit in the distance between them?',
  'opts': ['$2.5\\times10^{-3}$', '0.40', '40', '%d' % round(N16)], 'answer': 'D',
  'why_zh': r'$\lambda=\dfrac{3.0\times10^{8}}{100\times10^{6}}=3.0$ m。數目 $=\dfrac{1.2\times10^{3}}{3.0}=%d$。A 把比例倒轉（$\dfrac{\lambda}{d}$）；B 沒有把 km 換成 m；C 把 100 MHz 誤當作 $10^{7}$ Hz，得 $\lambda=30$ m。' % round(N16),
  'why_en': r'$\lambda=\dfrac{3.0\times10^{8}}{100\times10^{6}}=3.0$ m. Number $=\dfrac{1.2\times10^{3}}{3.0}=%d$. A inverts the ratio ($\dfrac{\lambda}{d}$); B does not convert km to m; C wrongly takes 100 MHz as $10^{7}$ Hz, giving $\lambda=30$ m.' % round(N16)},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'為甚麼可以用 X 射線拍攝骨骼的影像？',
  'en': r'Why can X-rays be used to take images of bones?',
  'opts_zh': ['X 射線能穿過肌肉等軟組織，但較多被骨骼吸收。', 'X 射線不能穿過任何人體組織。', 'X 射線在骨骼中的速率比在肌肉中快。', 'X 射線是可見光，所以可被菲林記錄。'],
  'opts_en': ['X-rays pass through soft tissues such as muscle, but are absorbed more by bones.', 'X-rays cannot pass through any body tissue.', 'X-rays travel faster in bones than in muscle.', 'X-rays are visible light, so they can be recorded on film.'],
  'answer': 'A',
  'why_zh': r'X 射線穿透力強，可穿過軟組織，但骨骼吸收較多，因此在感光底片上骨骼位置呈現較淺色的影像。B：若完全不能穿過便無法成像；C 與成像原理無關；D：X 射線不是可見光。',
  'why_en': r'X-rays are penetrating and pass through soft tissue, but bones absorb more of them, so bones appear as lighter areas on the film. B: if they could not pass through at all, no image would form; C is irrelevant to imaging; D: X-rays are not visible light.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'em',
  'zh': r'以下哪些有關紅光和紫光的陳述是正確的？\par (1) 紅光的波長比紫光的長。\par (2) 在真空中，紫光比紅光傳播得快。\par (3) 紅光的頻率比紫光的低。',
  'en': r'Which of the following statements about red light and violet light is/are correct?\par (1) Red light has a longer wavelength than violet light.\par (2) In a vacuum, violet light travels faster than red light.\par (3) Red light has a lower frequency than violet light.',
  'opts_zh': ['只有 (1)', '只有 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)'],
  'opts_en': ['(1) only', '(2) only', '(1) and (3) only', '(2) and (3) only'],
  'answer': 'C',
  'why_zh': r'紅光約 700 nm，紫光約 400 nm，(1) 正確。由 $c=f\lambda$，$c$ 相同，波長較長的紅光頻率較低，(3) 正確。(2) 錯誤：真空中所有電磁波速率相同。',
  'why_en': r'Red light is about 700 nm and violet light about 400 nm, so (1) is correct. By $c=f\lambda$ with the same $c$, red light with the longer wavelength has the lower frequency, so (3) is correct. (2) is incorrect: all electromagnetic waves have the same speed in a vacuum.'},

 # ================= SQ =================
 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'圖 1 顯示電磁波譜的波長軸（每一刻度代表波長乘以 10）。A、B 和 C 是三種電磁波在軸上的位置。',
  'en': r'Figure 1 shows the wavelength axis of the electromagnetic spectrum (each division represents a factor of 10 in wavelength). A, B and C mark the positions of three types of electromagnetic waves.',
  'fig_zh': spec_axis('zh'), 'fig_en': spec_axis('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 3, 'lines': 3, 'zh': r'寫出 A、B 和 C 分別是哪一種電磁波。', 'en': r'Name the types of electromagnetic waves at A, B and C.',
    'ms_zh': r'A：可見光 \quad 1\\ B：微波 \quad 1\\ C：紅外線 \quad 1', 'ms_en': r'A: visible light \quad 1\\ B: microwaves \quad 1\\ C: infrared \quad 1', 'mark': '1+1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'B 的波長是 $1\times10^{-2}$ m。求它的頻率。', 'en': r'The wavelength at B is $1\times10^{-2}$ m. Find its frequency.',
    'ms_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{1\times10^{-2}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fB),
    'ms_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{1\times10^{-2}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fB), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'A、B 和 C 之中，哪一種的頻率最高？解釋你的答案。', 'en': r'Which of A, B and C has the highest frequency? Explain your answer.',
    'ms_zh': r'A \quad 1\\ 所有電磁波的速率 $c$ 相同，由 $c=f\lambda$，波長最短的頻率最高。 \quad 1',
    'ms_en': r'A \quad 1\\ All electromagnetic waves have the same speed $c$; by $c=f\lambda$, the one with the shortest wavelength has the highest frequency. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'醫院使用多種電磁輻射。下表列出其中三種輻射 P、Q 和 R 在空氣中的波長及用途。',
  'en': r'A hospital uses several kinds of electromagnetic radiation. The table below shows the wavelengths in air and the uses of three of them, P, Q and R.',
  'fig_zh': tab([[r'\textbf{輻射}', r'\textbf{波長}', r'\textbf{用途}'], ['P', r'$2\times10^{-12}$ m', '殺死癌細胞'], ['Q', r'$1\times10^{-10}$ m', '拍攝骨骼影像'], ['R', '250 nm', '為手術器具消毒']], '|c|c|c|'),
  'fig_en': tab([[r'\textbf{Radiation}', r'\textbf{Wavelength}', r'\textbf{Use}'], ['P', r'$2\times10^{-12}$ m', 'killing cancer cells'], ['Q', r'$1\times10^{-10}$ m', 'imaging bones'], ['R', '250 nm', 'sterilising surgical tools']], '|c|c|c|'),
  'parts': [
   {'marks': 2, 'lines': 2, 'zh': r'寫出 P 和 R 分別是哪一種電磁輻射。', 'en': r'Name the types of radiation P and R.',
    'ms_zh': r'P：$\gamma$ 射線 \quad 1\\ R：紫外線 \quad 1', 'ms_en': r'P: $\gamma$-rays \quad 1\\ R: ultraviolet \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'求 R 的頻率。', 'en': r'Find the frequency of R.',
    'ms_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{250\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fR),
    'ms_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{250\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fR), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'解釋為何 Q 可以用來拍攝骨骼影像。', 'en': r'Explain why Q can be used to take images of bones.',
    'ms_zh': r'Q（X 射線）能穿過肌肉等軟組織， \quad 1\\ 但較多被骨骼吸收，所以骨骼在底片上形成影像。 \quad 1',
    'ms_en': r'Q (X-rays) can pass through soft tissues such as muscle, \quad 1\\ but is absorbed more by bones, so the bones form an image on the film. \quad 1', 'mark': '1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'操作 Q 的放射技師拍攝時會站在鉛屏後面。為甚麼？', 'en': r'The radiographer operating Q stands behind a lead screen when taking an image. Why?',
    'ms_zh': r'X 射線會破壞活細胞（長期接觸增加患癌風險），鉛能吸收 X 射線，減少技師所受的輻射。 \quad 1',
    'ms_en': r'X-rays can damage living cells (repeated exposure increases the risk of cancer); lead absorbs X-rays and reduces the radiographer’s exposure. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'em',
  'zh': r'子晴用電視遙控器轉台，遙控器以紅外線傳送訊號。她亦用智能手錶在店舖付款，手錶以頻率 13.56 MHz 的電磁波與付款機通訊。',
  'en': r'Jenny changes TV channels with a remote control, which sends signals using infrared. She also pays at a shop with a smart watch, which communicates with the payment terminal using electromagnetic waves of frequency 13.56 MHz.',
  'parts': [
   {'marks': 1, 'lines': 2, 'zh': r'除了遙控器外，寫出紅外線的另一個用途。', 'en': r'Apart from remote controls, state another use of infrared.',
    'ms_zh': r'任何一項：熱影像相機／夜視鏡、紅外線暖爐或烤爐、耳溫計、光纖通訊…… \quad 1',
    'ms_en': r'Any one: thermal imaging cameras / night-vision goggles, infrared heaters or grills, ear thermometers, optical fibre communication, ... \quad 1', 'mark': '1'},
   {'marks': 3, 'lines': 4, 'zh': r'求智能手錶所用電磁波在空氣中的波長，並寫出它是哪一種電磁波。', 'en': r'Find the wavelength in air of the electromagnetic waves used by the smart watch, and state which type of electromagnetic wave it is.',
    'ms_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{13.56\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A\\ 無線電波 \quad 1' % g(lN),
    'ms_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{13.56\times10^{6}}$ \quad 1M\\ $=%s$ m \quad 1A\\ radio waves \quad 1' % g(lN), 'mark': '1M+1A+1'},
   {'marks': 2, 'lines': 3, 'zh': r'子晴說：「紅外線的頻率比手錶所用的電磁波高得多，所以遙控器的訊號在空氣中傳播得較快。」她的說法是否正確？解釋你的答案。', 'en': r'Jenny says, "Infrared has a much higher frequency than the waves used by the watch, so the signal from the remote control travels faster in air." Is she correct? Explain your answer.',
    'ms_zh': r'不正確。 \quad 1\\ 所有電磁波在空氣（真空）中的速率都相同（約 $3.0\times10^{8}$ m s$^{-1}$），與頻率無關。 \quad 1',
    'ms_en': r'No. \quad 1\\ All electromagnetic waves travel at the same speed in air (vacuum), about $3.0\times10^{8}$ m s$^{-1}$, regardless of frequency. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 3, 'topic': 'em',
  'zh': r'圖 1 顯示一個衞星通訊系統（不按比例）。發射站向一顆位於地面上空 $3.6\times10^{7}$ m 的通訊衞星發出頻率 12 GHz 的微波訊號，衞星把訊號轉送到遠處的接收站。假設訊號差不多垂直上下傳播，並以 $3.0\times10^{8}$ m s$^{-1}$ 傳播。',
  'en': r'Figure 1 shows a satellite communication system (not to scale). A transmitting station sends microwave signals of frequency 12 GHz to a communication satellite $3.6\times10^{7}$ m above the ground, which relays the signals to a distant receiving station. Assume the signals travel almost vertically up and down at $3.0\times10^{8}$ m s$^{-1}$.',
  'fig_zh': sat_fig('zh'), 'fig_en': sat_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求微波的波長。', 'en': r'Find the wavelength of the microwaves.',
    'ms_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{12\times10^{9}}$ \quad 1M\\ $=%s$ m（2.5 cm） \quad 1A' % g(lsat, 2),
    'ms_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{12\times10^{9}}$ \quad 1M\\ $=%s$ m (2.5 cm) \quad 1A' % g(lsat, 2), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'估算訊號由發射站經衞星到達接收站所需的時間。', 'en': r'Estimate the time taken for a signal to travel from the transmitting station to the receiving station via the satellite.',
    'ms_zh': r'$t=\dfrac{2\times3.6\times10^{7}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(tsat, 2),
    'ms_en': r'$t=\dfrac{2\times3.6\times10^{7}}{3.0\times10^{8}}$ \quad 1M\\ $=%s$ s \quad 1A' % g(tsat, 2), 'mark': '1M+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出微波適合用於衞星通訊的一個原因。', 'en': r'State one reason why microwaves are suitable for satellite communication.',
    'ms_zh': r'微波能穿過大氣層（電離層）到達太空中的衞星。 \quad 1', 'ms_en': r'Microwaves can pass through the atmosphere (ionosphere) to reach satellites in space. \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'若改用頻率較高的微波（例如 30 GHz），(b) 的時間會否改變？解釋你的答案。', 'en': r'If microwaves of a higher frequency (e.g. 30 GHz) are used instead, will the time in (b) change? Explain your answer.',
    'ms_zh': r'不會改變。 \quad 1\\ 所有電磁波的速率相同，距離不變，所以時間不變（只有波長變短）。 \quad 1',
    'ms_en': r'No. \quad 1\\ All electromagnetic waves travel at the same speed and the distance is unchanged, so the time is unchanged (only the wavelength becomes shorter). \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'em',
  'zh': r'一瓶防曬霜的標籤說明它能阻擋兩種紫外線 UVA 和 UVB。下表列出它們在空氣中的波長範圍。',
  'en': r'The label of a bottle of sunscreen states that it blocks two kinds of ultraviolet radiation, UVA and UVB. The table shows their wavelength ranges in air.',
  'fig_zh': tab([[r'\textbf{種類}', r'\textbf{波長範圍 / nm}'], ['UVA', '315 – 400'], ['UVB', '280 – 315']], '|c|c|'),
  'fig_en': tab([[r'\textbf{Type}', r'\textbf{Wavelength range / nm}'], ['UVA', '315 – 400'], ['UVB', '280 – 315']], '|c|c|'),
  'parts': [
   {'marks': 3, 'lines': 4, 'zh': r'求 UVB 的頻率範圍。', 'en': r'Find the frequency range of UVB.',
    'ms_zh': r'$f=\dfrac{c}{\lambda}$ \quad 1M\\ 315 nm：$f=\dfrac{3.0\times10^{8}}{315\times10^{-9}}=%s$ Hz\\ 280 nm：$f=\dfrac{3.0\times10^{8}}{280\times10^{-9}}=%s$ Hz \quad 1A\\ 範圍：$%s$ Hz 至 $%s$ Hz \quad 1A' % (sci(fU1, 3), sci(fU2, 3), sci(fU1, 3), sci(fU2, 3)),
    'ms_en': r'$f=\dfrac{c}{\lambda}$ \quad 1M\\ 315 nm: $f=\dfrac{3.0\times10^{8}}{315\times10^{-9}}=%s$ Hz\\ 280 nm: $f=\dfrac{3.0\times10^{8}}{280\times10^{-9}}=%s$ Hz \quad 1A\\ Range: $%s$ Hz to $%s$ Hz \quad 1A' % (sci(fU1, 3), sci(fU2, 3), sci(fU1, 3), sci(fU2, 3)), 'mark': '1M+1A+1A'},
   {'marks': 1, 'lines': 2, 'zh': r'UVA 和 UVB 之中，哪一種的能量較高，對皮膚的傷害較大？', 'en': r'Which of UVA and UVB carries more energy and is more harmful to the skin?',
    'ms_zh': r'UVB（頻率較高，能量較高） \quad 1', 'ms_en': r'UVB (higher frequency, higher energy) \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出紫外線的一個有用的用途。', 'en': r'State one useful application of ultraviolet radiation.',
    'ms_zh': r'任何一項：消毒／殺菌、辨別偽鈔（令螢光物質發光）、幫助皮膚製造維他命 D…… \quad 1',
    'ms_en': r'Any one: sterilisation / killing germs, detecting forged banknotes (makes fluorescent substances glow), helping the skin produce vitamin D, ... \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 3, 'topic': 'em',
  'zh': r'在圖 1 的實驗中，一束陽光經三稜鏡色散，在白色屏幕上形成由紅至紫的光譜。溫度計 P 放在綠光的位置，溫度計 Q 放在紅光以外、屏幕上看不見光的位置。數分鐘後，兩支溫度計的讀數都比室溫高，而 Q 的讀數上升得最多。',
  'en': r'In the experiment in Figure 1, a beam of sunlight is dispersed by a prism, forming a spectrum from red to violet on a white screen. Thermometer P is placed in the green light, and thermometer Q is placed beyond the red end, where no light is seen on the screen. After a few minutes, both thermometers read above room temperature, and the reading of Q rises the most.',
  'fig_zh': prism_fig('zh'), 'fig_en': prism_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'寫出到達 Q 的是哪一種電磁輻射，並解釋為何 Q 的讀數上升。', 'en': r'Name the electromagnetic radiation reaching Q and explain why the reading of Q rises.',
    'ms_zh': r'紅外線 \quad 1\\ 紅外線被溫度計的玻璃泡吸收，使其溫度上升（紅外線具有熱效應）。 \quad 1',
    'ms_en': r'Infrared \quad 1\\ The infrared is absorbed by the bulb of the thermometer and raises its temperature (infrared has a heating effect). \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'屏幕上紅光的波長約為 700 nm。求它的頻率。', 'en': r'The wavelength of the red light on the screen is about 700 nm. Find its frequency.',
    'ms_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{700\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fred, 3),
    'ms_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{700\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fred, 3), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'紫光以外的位置也有看不見的輻射。建議一個方法探測它，並寫出預期的觀察結果。', 'en': r'There is also invisible radiation beyond the violet end. Suggest a method to detect it and state the expected observation.',
    'ms_zh': r'在紫光以外的位置放一張螢光紙（或螢光物質／紫外線感應珠）。 \quad 1\\ 螢光紙會發出可見光（感應珠會變色），顯示有紫外線。 \quad 1',
    'ms_en': r'Place a piece of fluorescent paper (or a fluorescent substance / UV-sensitive beads) beyond the violet end. \quad 1\\ The paper glows with visible light (the beads change colour), showing ultraviolet is present. \quad 1', 'mark': '1+1'},
  ]},

 # ================= S =================
 {'kind': 'S', 'diff': 1, 'topic': 'em', 'marks': 2, 'lines': 3,
  'zh': r'某手提電話以頻率 1.8 GHz 的微波與基站通訊。求這微波在空氣中的波長。（空氣中電磁波的速率 $=3.0\times10^{8}$ m s$^{-1}$）',
  'en': r'A mobile phone communicates with a base station using microwaves of frequency 1.8 GHz. Find the wavelength of the microwaves in air. (Speed of electromagnetic waves in air $=3.0\times10^{8}$ m s$^{-1}$)',
  'ans_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.8\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lS1),
  'ans_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.8\times10^{9}}$ \quad 1M\\ $=%s$ m \quad 1A' % g(lS1)},

 {'kind': 'S', 'diff': 1, 'topic': 'em', 'marks': 2, 'lines': 3,
  'zh': r'一支綠色激光筆發出波長 532 nm 的光。求這光的頻率。',
  'en': r'A green laser pointer emits light of wavelength 532 nm. Find the frequency of the light.',
  'ans_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{532\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fS2, 3),
  'ans_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{532\times10^{-9}}$ \quad 1M\\ $=%s$ Hz \quad 1A' % sci(fS2, 3)},

 {'kind': 'S', 'diff': 2, 'topic': 'em', 'marks': 2, 'lines': 3,
  'zh': r'交通警察的測速雷達發出在空氣中波長為 3.2 cm 的微波。求這微波的頻率，答案以 GHz 表示。',
  'en': r'A police speed radar emits microwaves of wavelength 3.2 cm in air. Find the frequency of the microwaves in GHz.',
  'ans_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{3.2\times10^{-2}}$ \quad 1M\\ $=%s$ Hz $=%s$ GHz \quad 1A' % (sci(fS3, 3), g(fS3 / 1e9)),
  'ans_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{3.2\times10^{-2}}$ \quad 1M\\ $=%s$ Hz $=%s$ GHz \quad 1A' % (sci(fS3, 3), g(fS3 / 1e9))},

 {'kind': 'S', 'diff': 2, 'topic': 'em', 'marks': 2, 'lines': 3,
  'zh': r'陽光由太陽經太空到達地球約需 8.3 分鐘。估算太陽與地球的距離。',
  'en': r'Sunlight takes about 8.3 minutes to travel from the Sun through space to the Earth. Estimate the distance between the Sun and the Earth.',
  'ans_zh': r'$t=8.3\times60=%d$ s\\ $d=ct=(3.0\times10^{8})(%d)$ \quad 1M\\ $=%s$ m \quad 1A' % (tS4, tS4, sci(dS4, 2)),
  'ans_en': r'$t=8.3\times60=%d$ s\\ $d=ct=(3.0\times10^{8})(%d)$ \quad 1M\\ $=%s$ m \quad 1A' % (tS4, tS4, sci(dS4, 2))},

 {'kind': 'S', 'diff': 3, 'topic': 'em', 'marks': 3, 'lines': 4,
  'zh': r'某時刻火星與地球相距 $7.8\times10^{10}$ m。控制中心向火星上的探測車發出無線電指令，探測車收到後立即回覆。求控制中心由發出指令至收到回覆最少需時多少分鐘。',
  'en': r'At a certain moment, Mars is $7.8\times10^{10}$ m from the Earth. The control centre sends a radio command to a rover on Mars, which replies immediately on receiving it. Find the minimum time, in minutes, from sending the command to receiving the reply.',
  'ans_zh': r'來回距離 $=2\times7.8\times10^{10}=1.56\times10^{11}$ m \quad 1M\\ $t=\dfrac{1.56\times10^{11}}{3.0\times10^{8}}=%d$ s \quad 1M\\ $=%s$ 分鐘 \quad 1A' % (round(tS5), g(tS5 / 60)),
  'ans_en': r'Round-trip distance $=2\times7.8\times10^{10}=1.56\times10^{11}$ m \quad 1M\\ $t=\dfrac{1.56\times10^{11}}{3.0\times10^{8}}=%d$ s \quad 1M\\ $=%s$ min \quad 1A' % (round(tS5), g(tS5 / 60))},

 {'kind': 'S', 'diff': 3, 'topic': 'em', 'marks': 3, 'lines': 4,
  'zh': r'某 X 射線的頻率是 $6.0\times10^{18}$ Hz，某無線電波的頻率是 600 kHz。兩者都在真空中傳播。無線電波的波長是 X 射線波長的多少倍？',
  'en': r'An X-ray has a frequency of $6.0\times10^{18}$ Hz and a radio wave has a frequency of 600 kHz. Both travel in a vacuum. How many times is the wavelength of the radio wave compared with that of the X-ray?',
  'ans_zh': r'$\lambda_{\text{X}}=\dfrac{3.0\times10^{8}}{6.0\times10^{18}}=5.0\times10^{-11}$ m；$\lambda_{\text{無線電}}=\dfrac{3.0\times10^{8}}{600\times10^{3}}=500$ m \quad 1M\\ 倍數 $=\dfrac{500}{5.0\times10^{-11}}$ \quad 1M\\ $=%s$ \quad 1A\\（或：$c$ 相同，$\dfrac{\lambda_{\text{無線電}}}{\lambda_{\text{X}}}=\dfrac{f_{\text{X}}}{f_{\text{無線電}}}$）' % sci(rS6),
  'ans_en': r'$\lambda_{\text{X}}=\dfrac{3.0\times10^{8}}{6.0\times10^{18}}=5.0\times10^{-11}$ m; $\lambda_{\text{radio}}=\dfrac{3.0\times10^{8}}{600\times10^{3}}=500$ m \quad 1M\\ Ratio $=\dfrac{500}{5.0\times10^{-11}}$ \quad 1M\\ $=%s$ \quad 1A\\ (or: same $c$, so $\dfrac{\lambda_{\text{radio}}}{\lambda_{\text{X}}}=\dfrac{f_{\text{X}}}{f_{\text{radio}}}$)' % sci(rS6)},
]
