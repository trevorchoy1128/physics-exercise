# C6 新題：程差與亮紋暗紋（g6b）
import math, re

TOPICS = {'path': {'zh': '程差與亮紋暗紋', 'en': 'Path difference and bright and dark fringes'}}
TP = 'path'


def T(s, **kw):
    """把 <<name>> 換成數值（避免與 LaTeX 的 { } % 衝突）。"""
    for k, v in kw.items():
        s = s.replace('<<%s>>' % k, str(v))
    assert '<<' not in s, s
    return s


def g3(x, n=3):
    """n 位有效數字（普通寫法）。"""
    if x == 0:
        return '0'
    e = math.floor(math.log10(abs(x)))
    d = max(n - 1 - e, 0)
    return '%.*f' % (d, round(x, d))


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        m /= 10; e += 1
    return r'%.*f\times10^{%d}' % (n - 1, m, e)


def mc(diff, zh, en, right, wrongs, letter, why_zh, why_en, **kw):
    """right / wrongs：字串（中英相同）或 (zh, en)。正確答案放在 letter。"""
    i = 'ABCD'.index(letter)
    allo = list(wrongs)
    allo.insert(i, right)
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in allo):
        q['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in allo]
        q['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in allo]
    else:
        q['opts'] = allo
    q.update(kw)
    return q


# ---------- 圖 ----------
def pfig(lab1, lab2, lang='zh', py=1.9, kind='slit', show_O=True, extra='', plab='P'):
    """S1、S2 及屏上（或接收器路徑上）一點 P；lab1/lab2 標在 S1P、S2P 上。
    kind: 'slit' 雙縫+屏幕；'mw' 微波發射器+接收器路徑。"""
    X = 6.4
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    if kind == 'slit':
        b += r'\draw[line width=1.2pt] (0,-1.6)--(0,-0.68) (0,-0.52)--(0,0.52) (0,0.68)--(0,1.6)--(0,2.6);'
        b += r'\draw[line width=1.5pt] (%.2f,-1.6)--(%.2f,2.6);' % (X, X)
        b += r'\node[above] at (%.2f,2.6) {%s};' % (X, '屏幕' if lang == 'zh' else 'screen')
        b += r'\node[above] at (0,2.6) {%s};' % ('雙縫' if lang == 'zh' else 'double slit')
    else:
        for y in (0.6, -0.6):
            b += r'\draw[thick] (-0.75,%.2f) rectangle (-0.05,%.2f);' % (y - 0.17, y + 0.17)
        b += r'\draw[dashed] (%.2f,-1.6)--(%.2f,2.6);' % (X, X)
        b += r'\node[above,align=center] at (%.2f,2.6) {%s};' % (X, '接收器移動路徑' if lang == 'zh' else 'path of receiver')
    b += r'\fill (0,0.6) circle (1.7pt) node[left,inner sep=3pt] {S$_1$}; \fill (0,-0.6) circle (1.7pt) node[left,inner sep=3pt] {S$_2$};' if kind == 'slit' else \
         r'\fill (0,0.6) circle (1.7pt); \fill (0,-0.6) circle (1.7pt); \node[left,inner sep=3pt] at (-0.75,0.6) {S$_1$}; \node[left,inner sep=3pt] at (-0.75,-0.6) {S$_2$};'
    b += r'\draw[thick] (0,0.6) -- (%.2f,%.2f) node[pos=0.5,above,sloped,inner sep=2pt] {%s};' % (X, py, lab1)
    b += r'\draw[thick] (0,-0.6) -- (%.2f,%.2f) node[pos=0.5,below,sloped,inner sep=2pt] {%s};' % (X, py, lab2)
    b += r'\fill (%.2f,%.2f) circle (1.8pt) node[right,inner sep=3pt] {%s};' % (X, py, plab)
    if show_O:
        b += r'\draw[densely dotted] (%.2f,0) -- (%.2f,0); \fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {O};' % (5.0 if lab1 else 0, X, X)
    b += extra + r'\end{tikzpicture}'
    return b


def screen_pts(pts, lang='zh', nb=7, sep=0.55):
    """屏幕正面圖：亮紋（灰色）及標示的點。pts: [(位置（以條紋間距計，亮紋為整數）, 標籤)]"""
    b = r'\begin{tikzpicture}[font=\small]'
    W = 0.24
    half = nb // 2
    b += r'\draw (%.2f,0) rectangle (%.2f,1.0);' % (-(half + 0.8) * sep * 2, (half + 0.8) * sep * 2)
    for k in range(-half, half + 1):
        x = k * sep * 2
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (x - W, x + W)
    for pos, lab in pts:
        x = pos * sep * 2
        b += r'\draw (%.3f,1.0) -- (%.3f,1.3); \node[above,inner sep=1pt] at (%.3f,1.3) {%s};' % (x, x, x, lab)
    b += r'\node[below,font=\footnotesize] at (0,0) {%s};' % ('屏幕上的條紋（灰色部分為亮紋）' if lang == 'zh' else 'fringes on the screen (bright fringes shaded grey)')
    return b + r'\end{tikzpicture}'


Q = []

# =================== MC ===================
# MC1 易：程差 1.5λ
Q.append(mc(1,
    r'兩個同相的相干光源 S$_1$ 和 S$_2$ 發出波長為 $\lambda$ 的單色光。屏幕上一點 P 與兩光源的程差為 $1.5\lambda$。在 P 點會觀察到甚麼？',
    r'Two coherent sources S$_1$ and S$_2$, in phase, emit monochromatic light of wavelength $\lambda$. The path difference from the two sources to a point P on a screen is $1.5\lambda$. What is observed at P?',
    ('暗紋', 'a dark fringe'),
    [('亮紋', 'a bright fringe'), ('介乎亮紋與暗紋之間的光度', 'a brightness between that of a bright fringe and a dark fringe'),
     ('未能判斷，因為不知道 $\\lambda$ 的數值', 'cannot be determined since the value of $\\lambda$ is not known')],
    'B',
    r'程差 $=1.5\lambda=(1+\tfrac12)\lambda$，屬 $(n+\tfrac12)\lambda$ 形式，兩列波在 P 點反相相遇，產生相消干涉，所以是暗紋。只要知道程差是波長的多少倍便可判斷，毋須知道 $\lambda$ 的數值。',
    r'Path difference $=1.5\lambda=(1+\tfrac12)\lambda$, of the form $(n+\tfrac12)\lambda$. The two waves meet in antiphase at P, giving destructive interference: a dark fringe. Only the ratio of path difference to wavelength matters, so the value of $\lambda$ is not needed.'))

# MC2 易：哪個程差是暗紋
lam = 500
Q.append(mc(1,
    r'在楊氏雙縫實驗中，所用單色光的波長為 500 nm。屏幕上某點與兩條狹縫的程差是下列哪一個數值時，該點會出現暗紋？',
    r"In a Young's double-slit experiment, monochromatic light of wavelength 500 nm is used. For which of the following path differences from the two slits will a point on the screen be a dark fringe?",
    '1250 nm', ['500 nm', '1000 nm', '1500 nm'], 'C',
    r'$\dfrac{1250}{500}=2.5$，即程差 $=(2+\tfrac12)\lambda$，是暗紋。500 nm、1000 nm、1500 nm 分別是 $1\lambda$、$2\lambda$、$3\lambda$，都是亮紋。',
    r'$\dfrac{1250}{500}=2.5$, i.e. path difference $=(2+\tfrac12)\lambda$: a dark fringe. 500 nm, 1000 nm and 1500 nm are $1\lambda$, $2\lambda$ and $3\lambda$ respectively, all giving bright fringes.'))

# MC3 易：微波，第幾條暗紋
lam3, l1, l2 = 2.8, 52.4, 45.4
r3 = (l1 - l2) / lam3
assert abs(r3 - 2.5) < 1e-9
Q.append(mc(1,
    r'兩個同相的微波發射器 S$_1$ 和 S$_2$ 發出波長為 2.8 cm 的微波。接收器沿虛線移動，O 點的訊號最強，而 O 點與 S$_1$、S$_2$ 等距。接收器在 P 點時，S$_1$P 和 S$_2$P 的長度如圖所示（不按比例）。由 O 點起計，P 點是第幾個訊號最弱的位置？',
    r'Two microwave transmitters S$_1$ and S$_2$, in phase, emit microwaves of wavelength 2.8 cm. A receiver moves along the dotted line. The signal is strongest at O, which is equidistant from S$_1$ and S$_2$. The lengths S$_1$P and S$_2$P are shown in the figure (not to scale). Counting from O, P is which position of minimum signal?',
    ('第 3 個', 'the 3rd'), [('第 2 個', 'the 2nd'), ('第 4 個', 'the 4th'), ('P 點不是訊號最弱的位置', 'P is not a position of minimum signal')], 'A',
    r'程差 $=52.4-45.4=7.0$ cm $=\dfrac{7.0}{2.8}\lambda=2.5\lambda$。最弱位置的程差依次為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$……，所以 P 是第 3 個。選「第 2 個」是誤以為 $(n+\tfrac12)\lambda$ 中的 $n=2$ 就是第 2 個。',
    r'Path difference $=52.4-45.4=7.0$ cm $=\dfrac{7.0}{2.8}\lambda=2.5\lambda$. Minima occur at $0.5\lambda$, $1.5\lambda$, $2.5\lambda$, ..., so P is the 3rd. Choosing "the 2nd" mistakes $n=2$ in $(n+\tfrac12)\lambda$ for the order of the minimum.',
    fig_zh=pfig('S$_1$P = 52.4 cm', 'S$_2$P = 45.4 cm', 'zh', kind='mw', py=-1.5).replace('(6.40,-1.20)', '(6.40,-1.20)'),
    fig_en=pfig('S$_1$P = 52.4 cm', 'S$_2$P = 45.4 cm', 'en', kind='mw', py=-1.5)))
# 注意：P 在 O 之下時 S1P > S2P，合理。

# MC4 中：第 2 條暗紋求 λ
d4 = 900
lam4 = d4 / 1.5
Q.append(mc(2,
    r'在雙縫干涉實驗中，P 點是中央亮紋一旁的第 2 條暗紋。兩條狹縫至 P 點的程差為 900 nm。光的波長是多少？',
    r'In a double-slit interference experiment, P is the 2nd dark fringe on one side of the central bright fringe. The path difference from the two slits to P is 900 nm. What is the wavelength of the light?',
    '%d nm' % lam4, ['360 nm', '450 nm', '900 nm'], 'C',
    r'第 2 條暗紋：程差 $=(1+\tfrac12)\lambda=1.5\lambda$。$1.5\lambda=900$ nm，$\lambda=%d$ nm。450 nm 是誤用 $2\lambda$；360 nm 是誤用 $2.5\lambda$（把第 2 條暗紋當作 $n=2$）；900 nm 是誤用 $1\lambda$。' % lam4,
    r'2nd dark fringe: path difference $=(1+\tfrac12)\lambda=1.5\lambda$. $1.5\lambda=900$ nm gives $\lambda=%d$ nm. 450 nm wrongly uses $2\lambda$; 360 nm wrongly uses $2.5\lambda$ (taking $n=2$ for the 2nd dark fringe); 900 nm wrongly uses $1\lambda$.' % lam4))

# MC5 中：第 3 條亮紋的程差
lam5 = 550
Q.append(mc(2,
    r'波長 550 nm 的單色光照射雙縫。在屏幕上，中央亮紋一旁的第 3 條亮紋（中央亮紋不計算在內）與兩條狹縫的程差是多少？',
    r'Monochromatic light of wavelength 550 nm illuminates a double slit. On the screen, what is the path difference from the two slits to the 3rd bright fringe on one side of the central bright fringe (the central bright fringe is not counted)?',
    '%d nm' % (3 * lam5), ['%d nm' % (2 * lam5), '%d nm' % (2.5 * lam5), '%d nm' % (3.5 * lam5)], 'D',
    r'中央亮紋程差為 0，第 1、2、3 條亮紋的程差分別為 $\lambda$、$2\lambda$、$3\lambda$。程差 $=3\times550=%d$ nm。1375 nm（$2.5\lambda$）及 1925 nm（$3.5\lambda$）是暗紋的條件；1100 nm 是把中央亮紋算作第 1 條。' % (3 * lam5),
    r'The central bright fringe has zero path difference; the 1st, 2nd and 3rd bright fringes have $\lambda$, $2\lambda$ and $3\lambda$. Path difference $=3\times550=%d$ nm. 1375 nm ($2.5\lambda$) and 1925 nm ($3.5\lambda$) are conditions for dark fringes; 1100 nm counts the central bright fringe as the 1st.' % (3 * lam5)))

# MC6 中：相位關係
Q.append(mc(2,
    r'波長 500 nm 的光從雙縫射到屏幕上的 Q 點，兩條狹縫至 Q 點的程差為 750 nm。兩列光波到達 Q 點時的相位關係是怎樣？Q 點是亮紋還是暗紋？',
    r'Light of wavelength 500 nm passes through a double slit and reaches point Q on a screen. The path difference from the two slits to Q is 750 nm. What is the phase relationship of the two light waves on arriving at Q, and is Q a bright or dark fringe?',
    ('反相；暗紋', 'antiphase; dark fringe'),
    [('同相；亮紋', 'in phase; bright fringe'), ('同相；暗紋', 'in phase; dark fringe'), ('反相；亮紋', 'antiphase; bright fringe')], 'B',
    r'$\dfrac{750}{500}=1.5$，程差 $=1.5\lambda$，即多出半個波長，兩列波反相相遇，相消干涉，Q 點是暗紋。反相必定對應暗紋，所以「同相；暗紋」和「反相；亮紋」自相矛盾。',
    r'$\dfrac{750}{500}=1.5$, so path difference $=1.5\lambda$, an extra half wavelength. The waves meet in antiphase and interfere destructively: Q is dark. Antiphase always gives a dark fringe, so "in phase; dark" and "antiphase; bright" are self-contradictory.'))

# MC7 中：經過 3 條暗紋後到達第 4 條暗紋
lam7 = 480
Q.append(mc(2,
    r'在雙縫干涉實驗中，所用光的波長為 480 nm。一個光感測器由中央亮紋的中心 O 沿屏幕向上移動，途中經過 3 條暗紋，然後停在第 4 條暗紋的中心 X。兩條狹縫至 X 的程差是多少？',
    r'In a double-slit interference experiment, light of wavelength 480 nm is used. A light sensor moves up the screen from the centre O of the central bright fringe. It passes 3 dark fringes and stops at the centre X of the 4th dark fringe. What is the path difference from the two slits to X?',
    '%d nm' % (3.5 * lam7), ['%d nm' % (3 * lam7), '%d nm' % (4 * lam7), '%d nm' % (4.5 * lam7)], 'A',
    r'第 1 至第 4 條暗紋的程差為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$、$3.5\lambda$。程差 $=3.5\times480=%d$ nm。1440 nm（$3\lambda$）及 1920 nm（$4\lambda$）是亮紋；2160 nm 是誤用 $(4+\tfrac12)\lambda$。' % (3.5 * lam7),
    r'The 1st to 4th dark fringes have path differences $0.5\lambda$, $1.5\lambda$, $2.5\lambda$, $3.5\lambda$. Path difference $=3.5\times480=%d$ nm. 1440 nm ($3\lambda$) and 1920 nm ($4\lambda$) are bright fringes; 2160 nm wrongly uses $(4+\tfrac12)\lambda$.' % (3.5 * lam7)))

# MC8 中：判斷題
Q.append({'kind': 'MC', 'diff': 2, 'topic': TP,
  'zh': r'在楊氏雙縫實驗中，兩條狹縫是同相的相干光源。下列哪些敘述正確？',
  'zh_after': r'(1) 在中央亮紋的中心，程差為零。\par (2) 相鄰兩條暗紋的程差相差 $\tfrac12\lambda$。\par (3) 在暗紋的中心，兩列光波反相相遇。',
  'en': r"In a Young's double-slit experiment, the two slits act as coherent sources in phase. Which of the following statements are correct?",
  'en_after': r'(1) The path difference at the centre of the central bright fringe is zero.\par (2) The path differences at two adjacent dark fringes differ by $\tfrac12\lambda$.\par (3) At the centre of a dark fringe, the two light waves meet in antiphase.',
  'opts_zh': ['只有 (1) 和 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) and (2) only', '(1) and (3) only', '(2) and (3) only', '(1), (2) and (3)'],
  'answer': 'B',
  'why_zh': r'(1) 正確：中央亮紋與兩縫等距。(2) 錯誤：相鄰暗紋的程差如 $0.5\lambda$ 和 $1.5\lambda$，相差 $\lambda$，不是 $\tfrac12\lambda$（$\tfrac12\lambda$ 是相鄰亮紋與暗紋之差）。(3) 正確：程差 $(n+\tfrac12)\lambda$ 使兩列波反相，相消干涉。',
  'why_en': r'(1) Correct: the central bright fringe is equidistant from the slits. (2) Incorrect: adjacent dark fringes, e.g. $0.5\lambda$ and $1.5\lambda$, differ by $\lambda$, not $\tfrac12\lambda$ ($\tfrac12\lambda$ is the difference between a bright fringe and the next dark fringe). (3) Correct: a path difference of $(n+\tfrac12)\lambda$ makes the waves meet in antiphase, interfering destructively.'})

# MC9 中：固定程差，哪個波長是暗紋
d9 = 1800
r = {l: d9 / l for l in (450, 600, 720, 900)}
assert r[720] == 2.5
Q.append(mc(2,
    r'屏幕上 P 點與雙縫兩條狹縫的程差為 1800 nm。改用下列哪一種波長的單色光時，P 點會出現暗紋？',
    r'The path difference from the two slits of a double slit to point P on a screen is 1800 nm. With which of the following wavelengths of monochromatic light will P be a dark fringe?',
    '720 nm', ['450 nm', '600 nm', '900 nm'], 'D',
    r'$\dfrac{1800}{720}=2.5$，程差 $=(2+\tfrac12)\lambda$，暗紋。$\dfrac{1800}{450}=4$、$\dfrac{1800}{600}=3$、$\dfrac{1800}{900}=2$，都是整數倍，是亮紋。',
    r'$\dfrac{1800}{720}=2.5$, so path difference $=(2+\tfrac12)\lambda$: dark. $\dfrac{1800}{450}=4$, $\dfrac{1800}{600}=3$ and $\dfrac{1800}{900}=2$ are whole numbers, giving bright fringes.'))

# MC10 中：判斷哪些波長在 P 為亮紋
d10 = 2400
chk = [d10 / l for l in (400, 480, 560)]
assert chk[0] == 6 and chk[1] == 5 and abs(chk[2] - round(chk[2])) > 0.1
Q.append({'kind': 'MC', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，屏幕上 P 點與兩條狹縫的程差為 $2.40\unit{\upmu m}$。用下列哪些波長的單色光時，P 點會出現亮紋？',
  'zh_after': r'(1) 400 nm \par (2) 480 nm \par (3) 560 nm',
  'en': r'In a double-slit interference experiment, the path difference from the two slits to point P on the screen is $2.40\unit{\upmu m}$. For which of the following wavelengths of monochromatic light will P be a bright fringe?',
  'en_after': r'(1) 400 nm \par (2) 480 nm \par (3) 560 nm',
  'opts_zh': ['只有 (1)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) only', '(1) and (2) only', '(2) and (3) only', '(1), (2) and (3)'],
  'answer': 'B',
  'why_zh': r'亮紋要求程差 $=n\lambda$。$\dfrac{2400}{400}=6$ ✓；$\dfrac{2400}{480}=5$ ✓；$\dfrac{2400}{560}=%s$，不是整數（亦不是 $n+\tfrac12$），既非亮紋亦非暗紋。' % g3(chk[2]),
  'why_en': r'A bright fringe requires path difference $=n\lambda$. $\dfrac{2400}{400}=6$ ✓; $\dfrac{2400}{480}=5$ ✓; $\dfrac{2400}{560}=%s$, not a whole number (nor $n+\tfrac12$), so neither bright nor dark.' % g3(chk[2])})

# MC11 難：反相微波發射器
lam11, a1, a2 = 3.0, 60.0, 54.0
assert (a1 - a2) / lam11 == 2
Q.append(mc(3,
    r'兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，但接線令它們發出的微波\textbf{反相}，波長為 3.0 cm。S$_1$P 和 S$_2$P 的長度如圖所示（不按比例）。接收器在 P 點會探測到甚麼？',
    r'Two microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator but connected so that they emit microwaves \textbf{in antiphase}. The wavelength is 3.0 cm. The lengths S$_1$P and S$_2$P are shown in the figure (not to scale). What does a receiver detect at P?',
    ('最弱的訊號', 'a minimum signal'),
    [('最強的訊號', 'a maximum signal'), ('介乎最強與最弱之間的訊號', 'a signal between maximum and minimum'), ('訊號強弱不斷改變', 'a signal that keeps changing in strength')], 'C',
    r'程差 $=60.0-54.0=6.0$ cm $=2\lambda$。若兩發射器同相，P 點會是最強；但它們反相，程差為整數倍波長時兩列波仍然反相到達，產生相消干涉，所以訊號最弱。選「最強」是忽略了兩波源反相。兩波源相干，干涉圖樣穩定，訊號不會不斷改變。',
    r'Path difference $=60.0-54.0=6.0$ cm $=2\lambda$. For sources in phase P would be a maximum, but the sources are in antiphase, so with a whole-number path difference the waves still arrive in antiphase: destructive interference, a minimum. "Maximum" ignores the antiphase sources. The sources are coherent, so the pattern is steady and the signal does not keep changing.',
    fig_zh=pfig('S$_1$P = 60.0 cm', 'S$_2$P = 54.0 cm', 'zh', kind='mw', py=-1.5, show_O=False),
    fig_en=pfig('S$_1$P = 60.0 cm', 'S$_2$P = 54.0 cm', 'en', kind='mw', py=-1.5, show_O=False)))

# MC12 難：同相改為反相後 O 與 P
Q.append(mc(3,
    r'兩個同相的相干點波源產生干涉圖樣。O 點與兩波源等距；P 點是 O 點一旁的第 2 個相消干涉位置。若把兩波源改為\textbf{反相}（波長不變），O 點和 P 點會變成怎樣？',
    r'Two coherent point sources in phase produce an interference pattern. O is equidistant from the two sources; P is the 2nd position of destructive interference on one side of O. If the sources are changed to be \textbf{in antiphase} (wavelength unchanged), what happens at O and P?',
    ('O：相消干涉；P：相長干涉', 'O: destructive; P: constructive'),
    [('O：相長干涉；P：相消干涉', 'O: constructive; P: destructive'),
     ('O：相長干涉；P：相長干涉', 'O: constructive; P: constructive'),
     ('O：相消干涉；P：相消干涉', 'O: destructive; P: destructive')], 'D',
    r'O 點程差為 0；P 點程差為 $1.5\lambda$。兩波源反相時，額外多了半個波長的「相差」，條件互換：程差 $n\lambda$ 變成相消，程差 $(n+\tfrac12)\lambda$ 變成相長。所以 O 變成相消，P 變成相長。「O 相長；P 相消」是沒有考慮反相的情況（即原本的圖樣）。',
    r'At O the path difference is 0; at P it is $1.5\lambda$. With antiphase sources an extra half-cycle is introduced and the conditions swap: $n\lambda$ gives destructive and $(n+\tfrac12)\lambda$ gives constructive interference. So O becomes destructive and P constructive. "O constructive; P destructive" is the original in-phase pattern.'))

# MC13 難：換光後由第 2 條暗紋變第 1 條亮紋
Q.append(mc(3,
    r'在雙縫干涉實驗中，用波長為 $\lambda_1$ 的光時，屏幕上 P 點是中央亮紋一旁的第 2 條暗紋。改用波長為 $\lambda_2$ 的光後（其他不變），P 點變成中央亮紋一旁的第 1 條亮紋（中央亮紋不計）。$\lambda_2:\lambda_1$ 是多少？',
    r'In a double-slit interference experiment using light of wavelength $\lambda_1$, point P on the screen is the 2nd dark fringe on one side of the central bright fringe. When light of wavelength $\lambda_2$ is used instead (all else unchanged), P becomes the 1st bright fringe on one side of the central bright fringe (central fringe not counted). What is $\lambda_2:\lambda_1$?',
    '3 : 2', ['2 : 3', '2 : 1', '1 : 2'], 'A',
    r'P 點的程差不變。第 2 條暗紋：程差 $=1.5\lambda_1$；第 1 條亮紋：程差 $=\lambda_2$。$\lambda_2=1.5\lambda_1$，$\lambda_2:\lambda_1=3:2$。2 : 3 是把比倒轉；2 : 1 是誤把第 2 條暗紋當作 $2\lambda_1$。',
    r'The path difference at P is unchanged. 2nd dark fringe: $1.5\lambda_1$; 1st bright fringe: $\lambda_2$. So $\lambda_2=1.5\lambda_1$ and $\lambda_2:\lambda_1=3:2$. 2 : 3 inverts the ratio; 2 : 1 wrongly takes the 2nd dark fringe as $2\lambda_1$.'))

# MC14 易：中央亮紋的程差（附圖）
Q.append(mc(1,
    r'圖中 S$_1$、S$_2$ 是雙縫，O 是屏幕上中央亮紋的中心，P 是 O 點上方的第 1 條亮紋的中心（不按比例）。所用光的波長為 $\lambda$。兩條狹縫至 O 點和至 P 點的程差分別是多少？',
    r'In the figure, S$_1$ and S$_2$ are the double slits, O is the centre of the central bright fringe on the screen and P is the centre of the 1st bright fringe above O (not to scale). The wavelength of the light is $\lambda$. What are the path differences from the two slits to O and to P respectively?',
    ('$0$ 和 $\\lambda$', '$0$ and $\\lambda$'),
    [('$0$ 和 $\\tfrac12\\lambda$', '$0$ and $\\tfrac12\\lambda$'), ('$\\lambda$ 和 $2\\lambda$', '$\\lambda$ and $2\\lambda$'), ('$\\tfrac12\\lambda$ 和 $\\lambda$', '$\\tfrac12\\lambda$ and $\\lambda$')], 'A',
    r'O 點與兩縫等距，程差 $=0$。由 O 向上，下一條亮紋的程差增加一個波長，所以 P 點程差 $=\lambda$。$\tfrac12\lambda$ 是第 1 條暗紋的程差。',
    r'O is equidistant from the slits, so path difference $=0$. Moving up from O, the next bright fringe has path difference one wavelength more, so at P it is $\lambda$. $\tfrac12\lambda$ belongs to the 1st dark fringe.',
    fig_zh=pfig('', '', 'zh', py=1.4), fig_en=pfig('', '', 'en', py=1.4)))

# =================== SQ ===================
# SQ1 易：微波，判斷最強
lamA, s1, s2 = 3.0, 72.0, 66.0
pdA = s1 - s2
Q.append({'kind': 'SQ', 'diff': 1, 'topic': TP,
  'zh': r'兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，同相地發出波長為 3.0 cm 的微波。接收器沿虛線移動。圖中顯示接收器在 P 點時 S$_1$P 和 S$_2$P 的長度（不按比例）。',
  'en': r'Two microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator and emit microwaves of wavelength 3.0 cm in phase. A receiver moves along the dotted line. The figure shows the lengths S$_1$P and S$_2$P when the receiver is at P (not to scale).',
  'fig_zh': pfig('S$_1$P = 72.0 cm', 'S$_2$P = 66.0 cm', 'zh', kind='mw', py=-1.5),
  'fig_en': pfig('S$_1$P = 72.0 cm', 'S$_2$P = 66.0 cm', 'en', kind='mw', py=-1.5),
  'parts': [
    {'marks': 1, 'lines': 1, 'zh': '求兩個發射器至 P 點的程差。', 'en': 'Find the path difference from the two transmitters to P.',
     'ms_zh': r'程差 $=72.0-66.0=6.0$ cm', 'ms_en': r'Path difference $=72.0-66.0=6.0$ cm', 'mark': '1A'},
    {'marks': 2, 'lines': 2, 'zh': r'以波長的倍數表示 (a) 的答案，並指出接收器在 P 點探測到最強還是最弱的訊號。',
     'en': r'Express your answer to (a) in terms of the wavelength, and state whether the receiver detects a maximum or a minimum signal at P.',
     'ms_zh': r'$\dfrac{6.0}{3.0}=2$，程差 $=2\lambda$ \quad 1A\\ 最強的訊號 \quad 1A', 'ms_en': r'$\dfrac{6.0}{3.0}=2$, path difference $=2\lambda$ \quad 1A\\ Maximum signal \quad 1A', 'mark': '1A+1A'},
    {'marks': 2, 'lines': 3, 'zh': r'解釋為何接收器在 P 點探測到 (b) 所述的訊號。', 'en': r'Explain why the receiver detects the signal stated in (b) at P.',
     'ms_zh': r'程差是波長的整數倍，兩列微波同相到達 P 點。\quad 1\\ 發生相長干涉，所以訊號最強。\quad 1', 'ms_en': r'The path difference is a whole number of wavelengths, so the two waves arrive at P in phase. \quad 1\\ Constructive interference occurs, giving a maximum signal. \quad 1', 'mark': '1+1'},
  ]})

# SQ2 易：屏上 O、P、Q 點
lamB = 650
Q.append({'kind': 'SQ', 'diff': 1, 'topic': TP,
  'zh': r'在楊氏雙縫實驗中，波長 650 nm 的紅色激光照射雙縫，屏幕上形成干涉條紋，如圖所示。O 是中央亮紋的中心，P 是 O 點右方第 2 條暗紋的中心，Q 是 P 點右方相鄰亮紋的中心。',
  'en': r"In a Young's double-slit experiment, red laser light of wavelength 650 nm illuminates a double slit and interference fringes are formed on the screen, as shown. O is the centre of the central bright fringe, P is the centre of the 2nd dark fringe to the right of O, and Q is the centre of the bright fringe next to P on its right.",
  'fig_zh': screen_pts([(0, 'O'), (1.5, 'P'), (2, 'Q')], 'zh', nb=7),
  'fig_en': screen_pts([(0, 'O'), (1.5, 'P'), (2, 'Q')], 'en', nb=7),
  'parts': [
    {'marks': 1, 'lines': 1, 'zh': '兩條狹縫至 O 點的程差是多少？', 'en': 'What is the path difference from the two slits to O?',
     'ms_zh': '0（零）', 'ms_en': '0 (zero)', 'mark': '1A'},
    {'marks': 2, 'lines': 2, 'zh': '求兩條狹縫至 P 點的程差。', 'en': 'Find the path difference from the two slits to P.',
     'ms_zh': r'程差 $=(1+\tfrac12)\lambda=1.5\lambda$ \quad 1M\\ $=1.5\times650=%d$ nm \quad 1A' % (1.5 * lamB),
     'ms_en': r'Path difference $=(1+\tfrac12)\lambda=1.5\lambda$ \quad 1M\\ $=1.5\times650=%d$ nm \quad 1A' % (1.5 * lamB), 'mark': '1M+1A'},
    {'marks': 1, 'lines': 1, 'zh': '兩條狹縫至 Q 點的程差是多少？', 'en': 'What is the path difference from the two slits to Q?',
     'ms_zh': r'$2\lambda=%d$ nm' % (2 * lamB), 'ms_en': r'$2\lambda=%d$ nm' % (2 * lamB), 'mark': '1A'},
  ]})

# SQ3 中：由第 3 條暗紋求 λ，再換光
pd3 = 1.40e-6
lamC = pd3 / 2.5
fC = 3e8 / lamC
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，屏幕上 P 點是中央亮紋一旁的第 3 條暗紋。已知兩條狹縫至 P 點的程差為 $1.40\unit{\upmu m}$。',
  'en': r'In a double-slit interference experiment, point P on the screen is the 3rd dark fringe on one side of the central bright fringe. The path difference from the two slits to P is $1.40\unit{\upmu m}$.',
  'parts': [
    {'marks': 1, 'lines': 1, 'zh': r'寫出產生暗紋的程差條件。', 'en': 'Write down the condition on path difference for a dark fringe.',
     'ms_zh': r'程差 $=(n+\tfrac12)\lambda$，$n=0,1,2,\ldots$', 'ms_en': r'Path difference $=(n+\tfrac12)\lambda$, $n=0,1,2,\ldots$', 'mark': '1A'},
    {'marks': 2, 'lines': 2, 'zh': '求光的波長，答案以 nm 表示。', 'en': 'Find the wavelength of the light in nm.',
     'ms_zh': r'第 3 條暗紋：$2.5\lambda=1.40\times10^{-6}$ \quad 1M\\ $\lambda=%s\unit{m}=%d$ nm \quad 1A' % (sci(lamC), round(lamC * 1e9)),
     'ms_en': r'3rd dark fringe: $2.5\lambda=1.40\times10^{-6}$ \quad 1M\\ $\lambda=%s\unit{m}=%d$ nm \quad 1A' % (sci(lamC), round(lamC * 1e9)), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 2, 'zh': '求光的頻率。（光速 $c=3.0\\times10^{8}\\unit{m\\,s^{-1}}$）', 'en': r'Find the frequency of the light. (Speed of light $c=3.0\times10^{8}\unit{m\,s^{-1}}$)',
     'ms_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{%s}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (sci(lamC), sci(fC)),
     'ms_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{%s}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (sci(lamC), sci(fC)), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 3, 'zh': '把光源換成波長 700 nm 的紅光，其他不變。P 點會變成亮紋還是暗紋？試加以解釋。',
     'en': 'The light source is replaced by red light of wavelength 700 nm, with everything else unchanged. Will P become a bright or a dark fringe? Explain.',
     'ms_zh': r'$\dfrac{1400}{700}=2$，程差 $=2\lambda$（波長的整數倍）\quad 1\\ 兩列光波同相相遇，相長干涉，P 點是亮紋（第 2 條亮紋）。\quad 1',
     'ms_en': r'$\dfrac{1400}{700}=2$, path difference $=2\lambda$ (a whole number of wavelengths) \quad 1\\ The waves meet in phase, constructive interference: P is a bright fringe (the 2nd bright fringe). \quad 1', 'mark': '1+1'},
  ]})

# SQ4 中：微波，相干、求 λ 及 f
x1, x2 = 85.0, 79.6
lamD = (x1 - x2) / 1.5
fD = 3e8 / (lamD / 100)
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，同相地發出微波。接收器由 O 點（與兩發射器等距）沿虛線移動，O 點的訊號最強。接收器到達 X 點時，探測到 O 點起計的第 2 個最弱訊號。S$_1$X 和 S$_2$X 的長度如圖所示（不按比例）。',
  'en': r'Two microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator and emit microwaves in phase. A receiver moves along the dotted line starting from O, which is equidistant from the transmitters; the signal at O is a maximum. At X, the receiver detects the 2nd minimum counting from O. The lengths S$_1$X and S$_2$X are shown in the figure (not to scale).',
  'fig_zh': pfig('S$_1$X = 85.0 cm', 'S$_2$X = 79.6 cm', 'zh', kind='mw', py=-1.5, plab='X'),
  'fig_en': pfig('S$_1$X = 85.0 cm', 'S$_2$X = 79.6 cm', 'en', kind='mw', py=-1.5, plab='X'),
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '為甚麼兩個發射器要由同一個振盪器推動？', 'en': 'Why are the two transmitters driven by the same oscillator?',
     'ms_zh': r'使兩個發射器成為相干波源：頻率相同，相位差保持不變。\quad 1\\ 這樣才會形成穩定的干涉圖樣（最強和最弱的位置固定）。\quad 1',
     'ms_en': r'To make the transmitters coherent sources: same frequency and a constant phase difference. \quad 1\\ So that a stable interference pattern is formed (fixed positions of maxima and minima). \quad 1', 'mark': '1+1'},
    {'marks': 2, 'lines': 3, 'zh': '求微波的波長。', 'en': 'Find the wavelength of the microwaves.',
     'ms_zh': r'程差 $=85.0-79.6=5.4$ cm；第 2 個最弱：$1.5\lambda=5.4$ \quad 1M\\ $\lambda=%s$ cm \quad 1A' % g3(lamD, 2),
     'ms_en': r'Path difference $=85.0-79.6=5.4$ cm; 2nd minimum: $1.5\lambda=5.4$ \quad 1M\\ $\lambda=%s$ cm \quad 1A' % g3(lamD, 2), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 2, 'zh': '求微波的頻率。（$c=3.0\\times10^{8}\\unit{m\\,s^{-1}}$）', 'en': r'Find the frequency of the microwaves. ($c=3.0\times10^{8}\unit{m\,s^{-1}}$)',
     'ms_zh': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{%s}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (g3(lamD / 100, 2), sci(fD)),
     'ms_en': r'$f=\dfrac{c}{\lambda}=\dfrac{3.0\times10^{8}}{%s}$ \quad 1M\\ $=%s$ Hz \quad 1A' % (g3(lamD / 100, 2), sci(fD)), 'mark': '1M+1A'},
  ]})

# SQ5 中：表格判斷亮暗
lamE = 600
pts = [('A', 0), ('B', 900), ('C', 1500), ('D', 2100)]
tab = r'\begin{tabular}{|c|c|c|c|c|}\hline %s & A & B & C & D \\ \hline %s & 0 & 900 & 1500 & 2100 \\ \hline\end{tabular}'
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，所用光的波長為 600 nm。下表列出屏幕上四點 A、B、C、D 與兩條狹縫的程差，這四點都在中央亮紋的同一側。',
  'en': r'In a double-slit interference experiment, light of wavelength 600 nm is used. The table shows the path differences from the two slits to four points A, B, C and D on the screen, all on the same side of the central bright fringe.',
  'fig_zh': tab % ('點', '程差 / nm'), 'fig_en': tab % ('Point', 'Path difference / nm'),
  'parts': [
    {'marks': 2, 'lines': 2, 'zh': '指出每一點是亮紋還是暗紋。', 'en': 'State whether each point is a bright fringe or a dark fringe.',
     'ms_zh': r'A：亮紋（$0$）；B：暗紋（$1.5\lambda$）；C：暗紋（$2.5\lambda$）；D：暗紋（$3.5\lambda$）\\ 全對 2 分；對 2 至 3 個 1 分',
     'ms_en': r'A: bright ($0$); B: dark ($1.5\lambda$); C: dark ($2.5\lambda$); D: dark ($3.5\lambda$)\\ All correct: 2; 2 or 3 correct: 1', 'mark': '2'},
    {'marks': 1, 'lines': 1, 'zh': '由中央亮紋起計，C 點是第幾條暗紋？', 'en': 'Counting from the central bright fringe, C is which dark fringe?',
     'ms_zh': r'$2.5\lambda=(2+\tfrac12)\lambda$，第 3 條暗紋', 'ms_en': r'$2.5\lambda=(2+\tfrac12)\lambda$: the 3rd dark fringe', 'mark': '1A'},
    {'marks': 2, 'lines': 3, 'zh': '若改用波長 500 nm 的光（其他不變），A、B、C、D 之中哪些點會是亮紋？寫出計算。',
     'en': 'If light of wavelength 500 nm is used instead (all else unchanged), which of A, B, C and D will be bright fringes? Show your working.',
     'ms_zh': r'$\dfrac{900}{500}=1.8$，$\dfrac{1500}{500}=3$，$\dfrac{2100}{500}=4.2$ \quad 1\\ A 和 C 是亮紋 \quad 1',
     'ms_en': r'$\dfrac{900}{500}=1.8$, $\dfrac{1500}{500}=3$, $\dfrac{2100}{500}=4.2$ \quad 1\\ A and C are bright fringes \quad 1', 'mark': '1+1'},
  ]})

# SQ6 中：M、N 之間有幾多條亮紋
lamF = 600
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，O 是屏幕上中央亮紋的中心。M 點在 O 點的上方，兩條狹縫至 M 點的程差為 $2.5\lambda$；N 點在 O 點的下方，程差為 $1.5\lambda$，其中 $\lambda$ 是光的波長。',
  'en': r'In a double-slit interference experiment, O is the centre of the central bright fringe on the screen. Point M is above O and the path difference from the two slits to M is $2.5\lambda$; point N is below O and the path difference to N is $1.5\lambda$, where $\lambda$ is the wavelength of the light.',
  'parts': [
    {'marks': 1, 'lines': 1, 'zh': '由中央亮紋起計，M 點是第幾條暗紋？', 'en': 'Counting from the central bright fringe, M is which dark fringe?',
     'ms_zh': '第 3 條暗紋', 'ms_en': 'The 3rd dark fringe', 'mark': '1A'},
    {'marks': 2, 'lines': 3, 'zh': r'M 點與 N 點之間共有多少條亮紋（包括中央亮紋）？解釋你的答案。', 'en': 'How many bright fringes (including the central bright fringe) are there between M and N? Explain your answer.',
     'ms_zh': r'O 與 M 之間：程差 $0$（中央）、$\lambda$、$2\lambda$；O 與 N 之間：$\lambda$ \quad 1\\ 共 4 條 \quad 1',
     'ms_en': r'Between O and M: path differences $0$ (central), $\lambda$, $2\lambda$; between O and N: $\lambda$ \quad 1\\ 4 bright fringes in total \quad 1', 'mark': '1+1'},
    {'marks': 2, 'lines': 2, 'zh': r'若 $\lambda=600$ nm，求兩條狹縫至 M 點的程差，答案以 $\upmu$m 表示。', 'en': r'If $\lambda=600$ nm, find the path difference from the two slits to M in $\upmu$m.',
     'ms_zh': r'程差 $=2.5\times600$ nm \quad 1M\\ $=1500$ nm $=1.5\unit{\upmu m}$ \quad 1A', 'ms_en': r'Path difference $=2.5\times600$ nm \quad 1M\\ $=1500$ nm $=1.5\unit{\upmu m}$ \quad 1A', 'mark': '1M+1A'},
  ]})

# SQ7 難：反相發射器
lamG, g1, g2 = 2.4, 50.0, 46.4
assert abs((g1 - g2) / lamG - 1.5) < 1e-9
Q.append({'kind': 'SQ', 'diff': 3, 'topic': TP,
  'zh': r'兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，但接線令它們發出的微波\textbf{反相}，波長為 2.4 cm。O 點與兩發射器等距。接收器由 O 點沿虛線移動至 P 點。S$_1$P 和 S$_2$P 的長度如圖所示（不按比例）。',
  'en': r'Two microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator but connected so that they emit microwaves \textbf{in antiphase}. The wavelength is 2.4 cm. O is equidistant from the transmitters. A receiver moves along the dotted line from O to P. The lengths S$_1$P and S$_2$P are shown in the figure (not to scale).',
  'fig_zh': pfig('S$_1$P = 50.0 cm', 'S$_2$P = 46.4 cm', 'zh', kind='mw', py=-1.5),
  'fig_en': pfig('S$_1$P = 50.0 cm', 'S$_2$P = 46.4 cm', 'en', kind='mw', py=-1.5),
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '接收器在 O 點探測到最強還是最弱的訊號？解釋你的答案。', 'en': 'Does the receiver detect a maximum or a minimum signal at O? Explain your answer.',
     'ms_zh': r'O 點程差為零，但兩列波由反相的波源發出，到達 O 點時仍然反相。\quad 1\\ 相消干涉，訊號最弱。\quad 1',
     'ms_en': r'The path difference at O is zero, but the waves are emitted in antiphase, so they still arrive at O in antiphase. \quad 1\\ Destructive interference: minimum signal. \quad 1', 'mark': '1+1'},
    {'marks': 2, 'lines': 3, 'zh': '接收器在 P 點探測到最強還是最弱的訊號？寫出計算。', 'en': 'Does the receiver detect a maximum or a minimum signal at P? Show your working.',
     'ms_zh': r'程差 $=50.0-46.4=3.6$ cm $=1.5\lambda$ \quad 1\\ 程差多出半個波長，抵消了波源的反相，兩列波同相到達，訊號最強。\quad 1',
     'ms_en': r'Path difference $=50.0-46.4=3.6$ cm $=1.5\lambda$ \quad 1\\ The extra half wavelength cancels the antiphase of the sources, so the waves arrive in phase: maximum signal. \quad 1', 'mark': '1+1'},
    {'marks': 2, 'lines': 3, 'zh': '接收器由 O 點移至 P 點的過程中，共探測到多少個最強訊號的位置（包括 P 點）？解釋你的答案。', 'en': 'As the receiver moves from O to P, how many positions of maximum signal does it detect (including P)? Explain your answer.',
     'ms_zh': r'反相波源：最強位置的程差為 $0.5\lambda$、$1.5\lambda$ \quad 1\\ 共 2 個 \quad 1',
     'ms_en': r'Antiphase sources: maxima at path differences $0.5\lambda$ and $1.5\lambda$ \quad 1\\ 2 positions \quad 1', 'mark': '1+1'},
  ]})

# SQ8 難：可見光範圍內可能的波長
pdH = 2100
cands = [(n, pdH / (n + 0.5)) for n in range(0, 8)]
vis = [(n, l) for n, l in cands if 400 <= l <= 700]
assert [n for n, _ in vis] == [3, 4]
Q.append({'kind': 'SQ', 'diff': 3, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，使用某種可見光（波長介乎 400 nm 與 700 nm 之間）。屏幕上 P 點是一條暗紋，兩條狹縫至 P 點的程差為 $2.10\unit{\upmu m}$。',
  'en': r'In a double-slit interference experiment, a certain visible light (wavelength between 400 nm and 700 nm) is used. Point P on the screen is a dark fringe, and the path difference from the two slits to P is $2.10\unit{\upmu m}$.',
  'parts': [
    {'marks': 3, 'lines': 4, 'zh': '求所用光所有可能的波長。', 'en': 'Find all possible wavelengths of the light.',
     'ms_zh': r'$(n+\tfrac12)\lambda=2100$ nm，$\lambda=\dfrac{2100}{n+0.5}$ \quad 1M\\ $n=2$：840 nm（太長）；$n=3$：%d nm；$n=4$：%d nm；$n=5$：%d nm（太短）\quad 1M\\ 可能的波長：%d nm 或 %d nm \quad 1A' % (round(cands[3][1]), round(cands[4][1]), round(cands[5][1]), round(vis[0][1]), round(vis[1][1])),
     'ms_en': r'$(n+\tfrac12)\lambda=2100$ nm, $\lambda=\dfrac{2100}{n+0.5}$ \quad 1M\\ $n=2$: 840 nm (too long); $n=3$: %d nm; $n=4$: %d nm; $n=5$: %d nm (too short) \quad 1M\\ Possible wavelengths: %d nm or %d nm \quad 1A' % (round(cands[3][1]), round(cands[4][1]), round(cands[5][1]), round(vis[0][1]), round(vis[1][1])), 'mark': '1M+1M+1A'},
    {'marks': 2, 'lines': 3, 'zh': r'一位同學發現，由中央亮紋的中心移到 P 點，途中經過 3 條暗紋（P 點不計）。由此決定光的波長。',
     'en': r'A student finds that, moving from the centre of the central bright fringe to P, 3 dark fringes are passed (P not counted). Hence determine the wavelength of the light.',
     'ms_zh': r'P 是第 4 條暗紋，$n=3$，程差 $=3.5\lambda$ \quad 1M\\ $\lambda=\dfrac{2100}{3.5}=%d$ nm \quad 1A' % round(vis[0][1]),
     'ms_en': r'P is the 4th dark fringe, $n=3$, path difference $=3.5\lambda$ \quad 1M\\ $\lambda=\dfrac{2100}{3.5}=%d$ nm \quad 1A' % round(vis[0][1]), 'mark': '1M+1A'},
  ]})

# =================== S 短計算 ===================
Q.append({'kind': 'S', 'diff': 1, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'在雙縫干涉實驗中，所用光的波長為 600 nm。屏幕上 P 點與兩條狹縫的程差為 $1.80\unit{\upmu m}$。P 點是亮紋還是暗紋？由中央亮紋起計（中央亮紋不計），它是第幾條？',
  'en': r'In a double-slit interference experiment, light of wavelength 600 nm is used. The path difference from the two slits to point P on the screen is $1.80\unit{\upmu m}$. Is P a bright or dark fringe? Counting from the central bright fringe (not counting the central fringe), which fringe is it?',
  'ans_zh': r'$\dfrac{1800}{600}=3$，程差 $=3\lambda$ \quad 1M\\ P 是第 3 條亮紋 \quad 1A',
  'ans_en': r'$\dfrac{1800}{600}=3$, path difference $=3\lambda$ \quad 1M\\ P is the 3rd bright fringe \quad 1A'})

Q.append({'kind': 'S', 'diff': 1, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'波長 520 nm 的綠色激光照射雙縫。求兩條狹縫至中央亮紋一旁第 2 條亮紋（中央亮紋不計）的程差。',
  'en': r'Green laser light of wavelength 520 nm illuminates a double slit. Find the path difference from the two slits to the 2nd bright fringe on one side of the central bright fringe (central fringe not counted).',
  'ans_zh': r'程差 $=2\lambda$ \quad 1M\\ $=2\times520=1040$ nm \quad 1A',
  'ans_en': r'Path difference $=2\lambda$ \quad 1M\\ $=2\times520=1040$ nm \quad 1A'})

lamS3 = 2240 / 3.5
Q.append({'kind': 'S', 'diff': 2, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'在雙縫干涉實驗中，中央亮紋一旁的第 4 條暗紋與兩條狹縫的程差為 $2.24\unit{\upmu m}$。求光的波長，答案以 nm 表示。',
  'en': r'In a double-slit interference experiment, the path difference from the two slits to the 4th dark fringe on one side of the central bright fringe is $2.24\unit{\upmu m}$. Find the wavelength of the light in nm.',
  'ans_zh': r'第 4 條暗紋：程差 $=3.5\lambda$ \quad 1M\\ $\lambda=\dfrac{2240}{3.5}=%d$ nm \quad 1A' % round(lamS3),
  'ans_en': r'4th dark fringe: path difference $=3.5\lambda$ \quad 1M\\ $\lambda=\dfrac{2240}{3.5}=%d$ nm \quad 1A' % round(lamS3)})

fS4 = 10e9
lamS4 = 3e8 / fS4 * 100
assert abs(7.5 / lamS4 - 2.5) < 1e-9
Q.append({'kind': 'S', 'diff': 2, 'topic': TP, 'marks': 3, 'lines': 4,
  'zh': r'兩個同相的微波發射器發出頻率為 10 GHz 的微波。接收器放在 P 點，兩個發射器至 P 點的程差為 7.5 cm。接收器在 P 點探測到最強還是最弱的訊號？（$c=3.0\times10^{8}\unit{m\,s^{-1}}$）',
  'en': r'Two microwave transmitters in phase emit microwaves of frequency 10 GHz. A receiver is placed at P, where the path difference from the two transmitters is 7.5 cm. Does the receiver detect a maximum or a minimum signal at P? ($c=3.0\times10^{8}\unit{m\,s^{-1}}$)',
  'ans_zh': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{10\times10^{9}}=0.030$ m $=3.0$ cm \quad 1M\\ $\dfrac{7.5}{3.0}=2.5$，程差 $=2.5\lambda$ \quad 1M\\ 最弱的訊號 \quad 1A',
  'ans_en': r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{10\times10^{9}}=0.030$ m $=3.0$ cm \quad 1M\\ $\dfrac{7.5}{3.0}=2.5$, path difference $=2.5\lambda$ \quad 1M\\ Minimum signal \quad 1A'})

Q.append({'kind': 'S', 'diff': 2, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'波長 400 nm 的光從雙縫射到屏幕上的 R 點，兩條狹縫至 R 點的程差為 $1.0\unit{\upmu m}$。兩列光波到達 R 點時是同相還是反相？R 點是亮紋還是暗紋？',
  'en': r'Light of wavelength 400 nm passes through a double slit to point R on a screen. The path difference from the two slits to R is $1.0\unit{\upmu m}$. Do the two light waves arrive at R in phase or in antiphase? Is R a bright or a dark fringe?',
  'ans_zh': r'$\dfrac{1000}{400}=2.5$，程差 $=(2+\tfrac12)\lambda$ \quad 1M\\ 反相；暗紋 \quad 1A',
  'ans_en': r'$\dfrac{1000}{400}=2.5$, path difference $=(2+\tfrac12)\lambda$ \quad 1M\\ Antiphase; dark fringe \quad 1A'})

assert 10.0 / 4.0 == 2.5
Q.append({'kind': 'S', 'diff': 3, 'topic': TP, 'marks': 3, 'lines': 4,
  'zh': r'兩個\textbf{反相}的相干微波發射器發出波長為 4.0 cm 的微波。Q 點與兩個發射器的程差為 10.0 cm。接收器在 Q 點探測到最強還是最弱的訊號？解釋你的答案。',
  'en': r'Two coherent microwave transmitters \textbf{in antiphase} emit microwaves of wavelength 4.0 cm. The path difference from the transmitters to point Q is 10.0 cm. Does a receiver at Q detect a maximum or a minimum signal? Explain your answer.',
  'ans_zh': r'$\dfrac{10.0}{4.0}=2.5$，程差 $=2.5\lambda$ \quad 1M\\ 程差多出半個波長，加上兩波源本身反相，兩列波同相到達 Q 點 \quad 1\\ 相長干涉，訊號最強 \quad 1A',
  'ans_en': r'$\dfrac{10.0}{4.0}=2.5$, path difference $=2.5\lambda$ \quad 1M\\ The extra half wavelength together with the antiphase sources makes the waves arrive at Q in phase \quad 1\\ Constructive interference: maximum signal \quad 1A'})
