# C6 新題：量度光波長的實驗（g6b）
import math

TOPICS = {'exp': {'zh': '量度光波長的實驗', 'en': 'Experiments to measure the wavelength of light'}}
TP = 'exp'


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        m /= 10; e += 1
    return r'%.*f\times10^{%d}' % (n - 1, m, e)


def mc(diff, zh, en, right, wrongs, letter, why_zh, why_en, **kw):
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


def polyfit1(xs, ys):
    n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
    m = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs)
    return m, my - m * mx


# ---------- 圖 ----------
def ray(x1, y1, x2, y2):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, mx, my) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (mx, my, x2, y2))


def dimh(x1, x2, y, lab):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt] {%s};' % (x1, y, x2, y, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def ds_setup(lang):
    zh = lang == 'zh'
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    b += r'\draw[thick] (0,-0.32) rectangle (1.4,0.32); \node at (0.7,0) {%s};' % ('激光' if zh else 'laser')
    b += ray(1.4, 0, 2.9, 0)
    b += r'\draw[line width=1.3pt] (2.9,-1.5)--(2.9,-0.3) (2.9,-0.14)--(2.9,0.14) (2.9,0.3)--(2.9,1.5); \node[above] at (2.9,1.5) {%s};' % ('雙縫' if zh else 'double slit')
    b += r'\draw[line width=1.6pt] (8.4,-1.5)--(8.4,1.5); \node[above] at (8.4,1.5) {%s};' % ('屏幕' if zh else 'screen')
    b += r'\draw[dashed,gray] (2.9,0) -- (8.4,1.1) (2.9,0) -- (8.4,-1.1);'
    b += dimh(2.9, 8.4, -1.95, '$D$')
    return b + r'\end{tikzpicture}'


def ruler_strip(lang, first=2.0, sep=2.6, n=7, L=20, s=0.4):
    """屏幕上的條紋及下方的毫米尺。s：每 mm 的圖上長度（cm）。"""
    b = r'\begin{tikzpicture}[font=\small]'
    W = 0.5 * s * 1.0  # 亮紋闊 1.0 mm
    b += r'\draw (%.2f,0.9) rectangle (%.2f,1.9);' % (-0.3, L * s + 0.3)
    for k in range(n):
        x = (first + k * sep) * s
        b += r'\fill[gray!65] (%.3f,1.0) rectangle (%.3f,1.8);' % (x - W, x + W)
    b += r'\draw[thick] (-0.3,0) rectangle (%.2f,0.8);' % (L * s + 0.3)
    for mm in range(L + 1):
        x = mm * s
        h = 0.4 if mm % 5 == 0 else 0.22
        b += r'\draw (%.3f,0.8) -- (%.3f,%.2f);' % (x, x, 0.8 - h)
        if mm % 5 == 0:
            b += r'\node[font=\scriptsize] at (%.3f,0.2) {%d};' % (x, mm)
    b += r'\node[right,font=\scriptsize] at (%.2f,0.2) {mm};' % (L * s + 0.3)
    b += r'\node[below,font=\footnotesize] at (%.2f,-0.05) {%s};' % (L * s / 2, '灰色部分為亮紋' if lang == 'zh' else 'bright fringes shaded grey')
    return b + r'\end{tikzpicture}'


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), line=None, xfmt='%.1f', yfmt='%.1f', xev=1, yev=1, small=None):
    """DSE 圖紙：1 cm 大格、0.2 cm 小格（正方形）。xper/yper：每 1 cm 代表的數值。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1, xev):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(0, ny + 1, yev):
        if j == 0:
            continue
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    if line:
        (x1, y1), (x2, y2) = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
    return b + r'\end{tikzpicture}'


def grating_top(lang, D_lab, y_lab, ang=12.0):
    zh = lang == 'zh'
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    b += r'\draw[thick] (-2.4,-0.3) rectangle (-1.1,0.3); \node at (-1.75,0) {%s};' % ('激光' if zh else 'laser')
    b += ray(-1.1, 0, 0, 0)
    b += r'\draw[line width=1.3pt] (0,-2.0) -- (0,2.0); \node[above,align=center] at (0,2.0) {%s};' % ('衍射光柵\\\\（每 mm 300 條線）' if zh else 'grating\\\\(300 lines per mm)')
    L = 6.0
    Y = L * math.tan(math.radians(ang))
    b += r'\draw[line width=1.6pt] (%.2f,-2.0) -- (%.2f,2.0); \node[above] at (%.2f,2.0) {%s};' % (L, L, L, '屏幕' if zh else 'screen')
    b += ray(0, 0, L, 0) + ray(0, 0, L, Y) + ray(0, 0, L, -Y)
    for y in (Y, -Y, 0):
        b += r'\fill (%.2f,%.2f) circle (1.8pt);' % (L, y)
    b += r'\draw[gray] (%.2f,%.2f) -- ++(0.9,0) (%.2f,%.2f) -- ++(0.9,0);' % (L, Y, L, -Y)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,right,inner sep=2pt] {%s};' % (L + 0.8, -Y, L + 0.8, Y, y_lab)
    b += dimh(0, L, -2.45, D_lab)
    return b + r'\end{tikzpicture}'


Q = []

# =================== MC ===================
Q.append(mc(1,
    r'在學校實驗室用激光做雙縫干涉實驗時，下列哪一項是正確的安全措施？',
    r'Which of the following is a correct safety precaution when doing a double-slit interference experiment with a laser in the school laboratory?',
    ('不可直視激光束，亦要避免激光經鏡面反射入眼', 'Never look directly into the laser beam, and avoid reflections from shiny surfaces into the eyes'),
    [('戴上太陽眼鏡後便可直視激光束', 'Wear sunglasses so that the beam can be viewed directly'),
     ('把實驗室完全弄暗，以便直接望向激光筆', 'Make the laboratory completely dark so that one can look straight into the laser pointer'),
     ('用放大鏡對準激光束觀察光點', 'Observe the light spot by looking at the beam through a magnifying glass')], 'C',
    r'激光能量集中，直射或經反射入眼都可能永久損害視網膜，所以不可直視激光束，並移走會反射的物件。太陽眼鏡不能有效阻擋激光；房間弄暗時瞳孔放大，直視更危險；放大鏡會把光會聚，更危險。',
    r'Laser light is highly concentrated; entering the eye directly or by reflection may permanently damage the retina. So never look into the beam and remove reflecting objects. Sunglasses do not block laser light effectively; in a dark room the pupils are wider, making direct viewing more dangerous; a magnifying glass concentrates the light even more.'))

Q.append(mc(1,
    r'在雙縫干涉實驗中，學生量度第 1 條亮紋至第 11 條亮紋之間的距離，而不是只量度相鄰兩條亮紋之間的距離。這樣做的主要原因是甚麼？',
    r'In a double-slit interference experiment, a student measures the distance from the 1st bright fringe to the 11th bright fringe instead of the distance between two adjacent bright fringes only. What is the main reason for this?',
    ('減少量度條紋間距的百分誤差', 'To reduce the percentage error in measuring the fringe separation'),
    [('令條紋變得更光亮', 'To make the fringes brighter'), ('令條紋間距變大', 'To make the fringe separation larger'), ('消除光源的零點誤差', 'To eliminate the zero error of the light source')], 'A',
    r'相鄰亮紋相距只有幾 mm，用尺量度的誤差（約 $\pm0.5$ mm）相對很大。量度 10 個間距的總距離再除以 10，誤差不變但量度值大了 10 倍，百分誤差減少。這做法不會改變條紋的光度或間距。',
    r'Adjacent fringes are only a few mm apart, so the reading error of a ruler (about $\pm0.5$ mm) is relatively large. Measuring 10 spacings and dividing by 10 keeps the same reading error on a measurement 10 times larger, so the percentage error is reduced. It does not change the brightness or the separation of the fringes.'))

Q.append({'kind': 'MC', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，學生發現條紋太密，難以量度。在不改變光源的情況下，下列哪些做法可以令條紋間距變大，方便量度？',
  'zh_after': r'(1) 把屏幕移離雙縫 \par (2) 改用縫距較小的雙縫 \par (3) 改用功率較高的同色激光',
  'en': r'In a double-slit interference experiment, a student finds the fringes too close together to measure easily. Without changing the colour of the light source, which of the following can increase the fringe separation to make measurement easier?',
  'en_after': r'(1) Move the screen further from the double slit \par (2) Use a double slit with a smaller slit separation \par (3) Use a laser of the same colour with a higher power',
  'opts_zh': ['只有 (1)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) only', '(1) and (2) only', '(2) and (3) only', '(1), (2) and (3)'],
  'answer': 'B',
  'why_zh': r'$\Delta y=\dfrac{\lambda D}{a}$：增加 $D$ 或減少 $a$ 都會令 $\Delta y$ 增加，所以 (1)、(2) 正確。(3) 只令條紋更光亮，$\lambda$ 不變，$\Delta y$ 不變。',
  'why_en': r'$\Delta y=\dfrac{\lambda D}{a}$: increasing $D$ or decreasing $a$ increases $\Delta y$, so (1) and (2) are correct. (3) only makes the fringes brighter; $\lambda$ is unchanged, so $\Delta y$ is unchanged.'})

d4 = 1e-3 / 500
lam4 = d4 * math.sin(math.radians(18.0))
w1 = d4 * math.sin(math.radians(36.0))
w2 = d4 * math.tan(math.radians(18.0))
w3 = lam4 / 2
vals = [lam4, w1, w2, w3]
assert len(set(round(v * 1e9) for v in vals)) == 4
Q.append(mc(2,
    r'在衍射光柵實驗中，激光垂直射向每 mm 有 500 條線的光柵。學生量得光柵兩旁的兩條第 1 級光束之間的夾角為 36.0°。激光的波長是多少？',
    r'In a diffraction grating experiment, a laser beam is directed normally at a grating with 500 lines per mm. A student measures the angle between the two first-order beams on either side to be 36.0°. What is the wavelength of the laser light?',
    '%d nm' % round(lam4 * 1e9), ['%d nm' % round(w3 * 1e9), '%d nm' % round(w2 * 1e9), '%d nm' % round(w1 * 1e9, -1)], 'D',
    r'$d=\dfrac{1\times10^{-3}}{500}=2.0\times10^{-6}$ m；兩條第 1 級光束夾角 36.0°，所以 $\theta_1=18.0^\circ$。$\lambda=d\sin\theta_1=(2.0\times10^{-6})\sin18.0^\circ=%s$ m $=%d$ nm。%d nm 是誤用 36.0°；%d nm 是誤用 $\tan$；%d nm 是誤用 $n=2$。' % (sci(lam4), round(lam4 * 1e9), round(w1 * 1e9, -1), round(w2 * 1e9), round(w3 * 1e9)),
    r'$d=\dfrac{1\times10^{-3}}{500}=2.0\times10^{-6}$ m; the two first-order beams are 36.0° apart, so $\theta_1=18.0^\circ$. $\lambda=d\sin\theta_1=(2.0\times10^{-6})\sin18.0^\circ=%s$ m $=%d$ nm. %d nm wrongly uses 36.0°; %d nm wrongly uses $\tan$; %d nm wrongly uses $n=2$.' % (sci(lam4), round(lam4 * 1e9), round(w1 * 1e9, -1), round(w2 * 1e9), round(w3 * 1e9))))

Q.append(mc(2,
    r'在雙縫干涉實驗中，通常用激光而不用普通燈泡作光源。主要原因是甚麼？',
    r'In a double-slit interference experiment, a laser is usually used instead of an ordinary light bulb as the light source. What is the main reason?',
    ('激光是單色光，而且光束集中、光度高', 'Laser light is monochromatic, and the beam is concentrated and bright'),
    [('激光的波長比燈泡發出的光長', 'Laser light has a longer wavelength than light from a bulb'),
     ('激光不會發生衍射', 'Laser light does not diffract'),
     ('激光在空氣中傳播得比燈泡的光快', 'Laser light travels faster in air than light from a bulb')], 'C',
    r'激光只有單一波長，形成清晰的單色條紋，可以直接用 $\Delta y=\dfrac{\lambda D}{a}$ 求波長；光束集中，照射兩條狹縫時相干，條紋亦夠光亮。激光一樣會衍射（雙縫實驗正是依靠衍射）；各種光在空氣中的速率差不多相同；激光的波長不一定較長。',
    r'Laser light has a single wavelength, giving sharp single-colour fringes so that $\lambda$ can be found directly from $\Delta y=\dfrac{\lambda D}{a}$; the beam is concentrated, so light reaching the two slits is coherent and the fringes are bright. Laser light does diffract (the experiment relies on it); all light travels at about the same speed in air; laser light does not necessarily have a longer wavelength.'))

# MC6 難：圖像分析（判斷題）
pts6 = [(0.5, 1.2), (1.0, 2.4), (1.5, 3.6), (2.0, 4.8)]
Q.append({'kind': 'MC', 'diff': 3, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，學生改變雙縫與屏幕的距離 $D$，並量度相應的條紋間距 $\Delta y$，所得的線圖如下。縫距 $a$ 及光的波長 $\lambda$ 保持不變。下列哪些敘述正確？',
  'en': r'In a double-slit interference experiment, a student varies the distance $D$ between the double slit and the screen and measures the corresponding fringe separation $\Delta y$. The graph obtained is shown. The slit separation $a$ and the wavelength $\lambda$ are kept constant. Which of the following statements are correct?',
  'fig_zh': grid_graph(5, 5, 0.5, 1.0, '$D$ / m', r'$\Delta y$ / mm', pts=pts6, line=((0, 0), (2.08, 4.99)), yfmt='%.0f'),
  'fig_en': grid_graph(5, 5, 0.5, 1.0, '$D$ / m', r'$\Delta y$ / mm', pts=pts6, line=((0, 0), (2.08, 4.99)), yfmt='%.0f'),
  'zh_after': r'(1) $\Delta y$ 與 $D$ 成正比。\par (2) 線的斜率等於 $\dfrac{\lambda}{a}$。\par (3) 若改用縫距較大的雙縫重做實驗，線的斜率會增加。',
  'en_after': r'(1) $\Delta y$ is directly proportional to $D$.\par (2) The slope of the line equals $\dfrac{\lambda}{a}$.\par (3) If the experiment is repeated with a double slit of larger slit separation, the slope of the line increases.',
  'opts_zh': ['只有 (1)', '只有 (2)', '只有 (3)', '只有 (1) 和 (2)'],
  'opts_en': ['(1) only', '(2) only', '(3) only', '(1) and (2) only'],
  'answer': 'D',
  'why_zh': r'線是通過原點的直線，所以 $\Delta y\propto D$，(1) 正確。$\Delta y=\dfrac{\lambda}{a}D$，斜率 $=\dfrac{\lambda}{a}$，(2) 正確。$a$ 增加，斜率 $\dfrac{\lambda}{a}$ 減少，(3) 錯誤。',
  'why_en': r'The graph is a straight line through the origin, so $\Delta y\propto D$: (1) is correct. $\Delta y=\dfrac{\lambda}{a}D$, so slope $=\dfrac{\lambda}{a}$: (2) is correct. A larger $a$ gives a smaller slope $\dfrac{\lambda}{a}$: (3) is incorrect.'})

# =================== SQ ===================
Q.append({'kind': 'SQ', 'diff': 1, 'topic': TP,
  'zh': r'下圖顯示用激光量度光波長的雙縫干涉實驗裝置（俯視圖，不按比例）。$D$ 是雙縫與屏幕之間的距離。',
  'en': r'The figure shows the set-up of a double-slit interference experiment for measuring the wavelength of laser light (top view, not to scale). $D$ is the distance between the double slit and the screen.',
  'fig_zh': ds_setup('zh'), 'fig_en': ds_setup('en'),
  'parts': [
    {'marks': 2, 'lines': 2, 'zh': r'寫出量度 (i) $D$ 及 (ii) 屏幕上條紋間距所用的儀器。', 'en': r'Name the instruments used to measure (i) $D$ and (ii) the fringe separation on the screen.',
     'ms_zh': r'(i) 米尺／捲尺 \quad 1\\ (ii) 游標卡尺（或毫米尺）\quad 1', 'ms_en': r'(i) Metre rule / measuring tape \quad 1\\ (ii) Vernier caliper (or a millimetre scale) \quad 1', 'mark': '1+1'},
    {'marks': 1, 'lines': 2, 'zh': '為甚麼要量度多條亮紋之間的總距離，而不是只量相鄰兩條亮紋的距離？', 'en': 'Why should the total distance across several bright fringes be measured, instead of the distance between two adjacent bright fringes only?',
     'ms_zh': r'條紋間距很小，量度多個間距再取平均可減少百分誤差。', 'ms_en': r'The fringe separation is very small; measuring several spacings and taking the average reduces the percentage error.', 'mark': '1'},
    {'marks': 1, 'lines': 1, 'zh': '寫出一項使用激光時的安全措施。', 'en': 'State one safety precaution when using the laser.',
     'ms_zh': '不可直視激光束（或避免激光經光滑表面反射入眼）。', 'ms_en': 'Never look directly into the laser beam (or avoid reflections from shiny surfaces into the eyes).', 'mark': '1'},
  ]})

Q.append({'kind': 'SQ', 'diff': 1, 'topic': TP,
  'zh': r'某學生用一塊已知每 mm 線數的衍射光柵、激光筆、屏幕和米尺，量度激光的波長。',
  'en': r'A student uses a diffraction grating with a known number of lines per mm, a laser pointer, a screen and a metre rule to measure the wavelength of the laser light.',
  'parts': [
    {'marks': 3, 'lines': 5, 'zh': '描述實驗步驟，並說明怎樣由量度所得的數據求出波長。', 'en': 'Describe the procedure and explain how the wavelength is found from the measurements.',
     'ms_zh': r'讓激光垂直射向光柵，屏幕放在光柵後面並與光柵平行 \quad 1\\ 用米尺量度光柵與屏幕的距離 $D$，以及中央亮點與第 1 級亮點的距離 $y$ \quad 1\\ 由 $\tan\theta=\dfrac{y}{D}$ 求 $\theta$；$d=\dfrac{1\times10^{-3}}{N}$；由 $d\sin\theta=n\lambda$（$n=1$）求 $\lambda$ \quad 1',
     'ms_en': r'Direct the laser normally at the grating, with the screen behind and parallel to the grating \quad 1\\ Measure the grating–screen distance $D$ and the distance $y$ between the central spot and a first-order spot with the metre rule \quad 1\\ Find $\theta$ from $\tan\theta=\dfrac{y}{D}$; $d=\dfrac{1\times10^{-3}}{N}$; find $\lambda$ from $d\sin\theta=n\lambda$ with $n=1$ \quad 1', 'mark': '1+1+1'},
    {'marks': 1, 'lines': 2, 'zh': '為甚麼量度兩邊第 1 級亮點之間的距離再除以 2，會比只量中央亮點至一邊的第 1 級亮點好？', 'en': 'Why is it better to measure the distance between the first-order spots on both sides and divide by 2, rather than measuring from the central spot to one first-order spot?',
     'ms_zh': r'量度的距離較長，百分誤差較小；亦可減少光柵不是完全垂直於光束所引致的誤差。', 'ms_en': r'The measured distance is longer, giving a smaller percentage error; it also reduces the error caused by the grating not being exactly perpendicular to the beam.', 'mark': '1'},
    {'marks': 1, 'lines': 1, 'zh': '寫出一項安全措施。', 'en': 'State one safety precaution.',
     'ms_zh': r'不可直視激光束或其反射光。', 'ms_en': r'Do not look directly into the laser beam or its reflections.', 'mark': '1'},
  ]})

a3, D3, first, sep, n3 = 0.28e-3, 1.20, 2.0, 2.6, 7
span = (n3 - 1) * sep
dy3 = span / (n3 - 1) * 1e-3
lam3 = a3 * dy3 / D3
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，縫距為 0.28 mm，雙縫與屏幕的距離為 1.20 m。下圖顯示屏幕上的亮紋，以及放在亮紋下方的毫米尺（按實際大小的比例放大）。',
  'en': r'In a double-slit interference experiment, the slit separation is 0.28 mm and the distance between the double slit and the screen is 1.20 m. The figure shows the bright fringes on the screen with a millimetre scale placed below them (enlarged to scale).',
  'fig_zh': ruler_strip('zh'), 'fig_en': ruler_strip('en'),
  'parts': [
    {'marks': 2, 'lines': 2, 'zh': '利用圖中的尺，求條紋間距 $\\Delta y$。', 'en': r'Using the scale in the figure, find the fringe separation $\Delta y$.',
     'ms_zh': r'第 1 至第 7 條亮紋：$%.1f-%.1f=%.1f$ mm，共 6 個間距 \quad 1M\\ $\Delta y=\dfrac{%.1f}{6}=%.1f$ mm \quad 1A' % (first + span, first, span, span, dy3 * 1e3),
     'ms_en': r'1st to 7th bright fringe: $%.1f-%.1f=%.1f$ mm, 6 spacings \quad 1M\\ $\Delta y=\dfrac{%.1f}{6}=%.1f$ mm \quad 1A' % (first + span, first, span, span, dy3 * 1e3), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 3, 'zh': '求光的波長，答案以 nm 表示。', 'en': 'Find the wavelength of the light in nm.',
     'ms_zh': r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.28\times10^{-3})(%.1f\times10^{-3})}{1.20}$ \quad 1M\\ $=%s$ m $=%d$ nm \quad 1A' % (dy3 * 1e3, sci(lam3), round(lam3 * 1e9)),
     'ms_en': r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.28\times10^{-3})(%.1f\times10^{-3})}{1.20}$ \quad 1M\\ $=%s$ m $=%d$ nm \quad 1A' % (dy3 * 1e3, sci(lam3), round(lam3 * 1e9)), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 2, 'zh': '建議兩個方法，令條紋間距變大，使量度更準確（光源不變）。', 'en': 'Suggest two ways to increase the fringe separation so that the measurement is more accurate (light source unchanged).',
     'ms_zh': r'把屏幕移離雙縫（增加 $D$）\quad 1\\ 改用縫距較小的雙縫（減少 $a$）\quad 1', 'ms_en': r'Move the screen further from the slits (increase $D$) \quad 1\\ Use a double slit with a smaller slit separation (decrease $a$) \quad 1', 'mark': '1+1'},
  ]})

# SQ4 中：表格 + 空白圖紙
Ds = [0.80, 1.00, 1.20, 1.40, 1.60]
xs = [8.5, 10.7, 12.7, 15.0, 17.0]
dys = [x / 5 for x in xs]
m4, c4 = polyfit1(Ds, dys)
a4 = 0.25e-3
lam4b = m4 * 1e-3 * a4
rows = ' \\\\ \\hline '.join(r'%.2f & %.1f & ' % (D, x) for D, x in zip(Ds, xs))
tab4 = r'\begin{tabular}{|c|c|c|}\hline %s \\ \hline ' + rows + r' \\ \hline\end{tabular}'
hdr_zh = r'$D$ / m & 6 條亮紋的距離 $x$ / mm & $\Delta y$ / mm'
hdr_en = r'$D$ / m & distance across 6 bright fringes $x$ / mm & $\Delta y$ / mm'
blank = grid_graph(9, 9, 0.2, 0.4, '$D$ / m', r'$\Delta y$ / mm', yfmt='%.1f', xev=1, yev=1)
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，縫距 $a=0.25$ mm。學生改變雙縫與屏幕的距離 $D$，每次量度第 1 條至第 6 條亮紋中心之間的距離 $x$，結果如下表。',
  'en': r'In a double-slit interference experiment, the slit separation is $a=0.25$ mm. A student varies the distance $D$ between the double slit and the screen, and each time measures the distance $x$ between the centres of the 1st and the 6th bright fringes. The results are shown in the table.',
  'fig_zh': tab4 % hdr_zh, 'fig_en': tab4 % hdr_en,
  'parts': [
    {'marks': 1, 'lines': 1, 'zh': r'完成表中 $\Delta y$ 一欄。', 'en': r'Complete the $\Delta y$ column of the table.',
     'ms_zh': r'$\Delta y=\dfrac{x}{5}$：%s' % '、'.join('%.2f' % v for v in dys), 'ms_en': r'$\Delta y=\dfrac{x}{5}$: %s' % ', '.join('%.2f' % v for v in dys), 'mark': '1A'},
    {'marks': 3, 'lines': 0, 'zh': r'在下面的方格紙上，繪畫 $\Delta y$ 對 $D$ 的線圖。', 'en': r'On the graph paper below, plot a graph of $\Delta y$ against $D$.',
     'fig': blank,
     'ms_zh': r'正確描點 \quad 1\\ 所有點描得準確 \quad 1\\ 畫出通過原點的最佳擬合直線 \quad 1', 'ms_en': r'Points plotted correctly \quad 1\\ All points accurate \quad 1\\ Best-fit straight line through the origin \quad 1', 'mark': '1+1+1'},
    {'marks': 3, 'lines': 4, 'zh': r'由線圖求斜率，從而求光的波長。', 'en': r'Find the slope of the graph and hence the wavelength of the light.',
     'ms_zh': r'斜率 $=\dfrac{\lambda}{a}$，由線圖得斜率 $\approx%.2f$ mm m$^{-1}=%s$（接受 2.05 至 2.20）\quad 1M+1A\\ $\lambda=$ 斜率 $\times a=(%.2f\times10^{-3})(0.25\times10^{-3})=%d$ nm（接受 510 至 550 nm）\quad 1A' % (m4, sci(m4 * 1e-3), m4, round(lam4b * 1e9)),
     'ms_en': r'Slope $=\dfrac{\lambda}{a}$; from the graph, slope $\approx%.2f$ mm m$^{-1}=%s$ (accept 2.05 to 2.20) \quad 1M+1A\\ $\lambda=$ slope $\times a=(%.2f\times10^{-3})(0.25\times10^{-3})=%d$ nm (accept 510 to 550 nm) \quad 1A' % (m4, sci(m4 * 1e-3), m4, round(lam4b * 1e9)), 'mark': '1M+1A+1A'},
  ]})

# SQ5 中：光柵，求 θ 及 λ
d5 = 1e-3 / 300
D5, yy5 = 1.00, 0.380 / 2
th5 = math.degrees(math.atan(yy5 / D5))
lam5 = d5 * math.sin(math.radians(th5))
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'激光垂直射向一塊每 mm 有 300 條線的衍射光柵。屏幕與光柵平行，相距 1.00 m。學生量得兩邊第 1 級亮點之間的距離為 0.380 m（俯視圖，不按比例）。',
  'en': r'A laser beam is directed normally at a diffraction grating with 300 lines per mm. The screen is parallel to the grating and 1.00 m from it. The student measures the distance between the first-order spots on both sides to be 0.380 m (top view, not to scale).',
  'fig_zh': grating_top('zh', '1.00 m', '0.380 m'), 'fig_en': grating_top('en', '1.00 m', '0.380 m'),
  'parts': [
    {'marks': 2, 'lines': 2, 'zh': r'求第 1 級光束與中央光束之間的角 $\theta$。', 'en': r'Find the angle $\theta$ between a first-order beam and the central beam.',
     'ms_zh': r'$\tan\theta=\dfrac{0.380/2}{1.00}=0.190$ \quad 1M\\ $\theta=%.1f^\circ$ \quad 1A' % th5,
     'ms_en': r'$\tan\theta=\dfrac{0.380/2}{1.00}=0.190$ \quad 1M\\ $\theta=%.1f^\circ$ \quad 1A' % th5, 'mark': '1M+1A'},
    {'marks': 2, 'lines': 3, 'zh': '求激光的波長，答案以 nm 表示。', 'en': 'Find the wavelength of the laser light in nm.',
     'ms_zh': r'$d=\dfrac{1\times10^{-3}}{300}=%s$ m；$d\sin\theta=\lambda$ \quad 1M\\ $\lambda=(%s)\sin%.1f^\circ=%d$ nm \quad 1A' % (sci(d5), sci(d5), th5, round(lam5 * 1e9)),
     'ms_en': r'$d=\dfrac{1\times10^{-3}}{300}=%s$ m; $d\sin\theta=\lambda$ \quad 1M\\ $\lambda=(%s)\sin%.1f^\circ=%d$ nm \quad 1A' % (sci(d5), sci(d5), th5, round(lam5 * 1e9)), 'mark': '1M+1A'},
    {'marks': 1, 'lines': 2, 'zh': r'學生把 0.380 m 直接當作 $y$ 代入 $\tan\theta=\dfrac{y}{D}$。這會令所得的波長偏大還是偏小？', 'en': r'A student substitutes 0.380 m directly as $y$ in $\tan\theta=\dfrac{y}{D}$. Will the wavelength obtained be too large or too small?',
     'ms_zh': r'偏大（$\theta$ 偏大，$\sin\theta$ 偏大）', 'ms_en': r'Too large ($\theta$ and hence $\sin\theta$ too large)', 'mark': '1A'},
  ]})

# SQ6 難：預先畫好的線圖，不通過原點
D6 = [0.60, 0.90, 1.20, 1.50, 1.80]
y6 = [1.60, 2.62, 3.56, 4.56, 5.52]
m6, c6 = polyfit1(D6, y6)
x0_6 = -c6 / m6
lam6 = m6 * 1e-3 * 0.20e-3
line6 = ((x0_6, 0), (1.95, m6 * 1.95 + c6))
g6 = grid_graph(10, 6, 0.2, 1.0, '$D$ / m', r'$\Delta y$ / mm', pts=list(zip(D6, y6)), line=line6, yfmt='%.0f', xev=1)
Q.append({'kind': 'SQ', 'diff': 3, 'topic': TP,
  'zh': r'在雙縫干涉實驗中，縫距 $a=0.20$ mm。學生改變 $D$（他記錄的雙縫與屏幕之間的距離），量度相應的條紋間距 $\Delta y$，並畫出下面的線圖。',
  'en': r'In a double-slit interference experiment, the slit separation is $a=0.20$ mm. A student varies $D$ (his recorded distance between the double slit and the screen), measures the corresponding fringe separation $\Delta y$ and plots the graph below.',
  'fig_zh': g6, 'fig_en': g6,
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '求線的斜率。', 'en': 'Find the slope of the line.',
     'ms_zh': r'在線上取兩點相距較遠，例如 $(%.2f,\,0)$ 及 $(1.80,\,%.2f)$ \quad 1M\\ 斜率 $\approx%.2f$ mm m$^{-1}$（接受 3.10 至 3.40）\quad 1A' % (x0_6, m6 * 1.8 + c6, m6),
     'ms_en': r'Take two widely separated points on the line, e.g. $(%.2f,\,0)$ and $(1.80,\,%.2f)$ \quad 1M\\ Slope $\approx%.2f$ mm m$^{-1}$ (accept 3.10 to 3.40) \quad 1A' % (x0_6, m6 * 1.8 + c6, m6), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 3, 'zh': '求光的波長，答案以 nm 表示。', 'en': 'Find the wavelength of the light in nm.',
     'ms_zh': r'$\Delta y=\dfrac{\lambda}{a}D$，斜率 $=\dfrac{\lambda}{a}$ \quad 1M\\ $\lambda=(%.2f\times10^{-3})(0.20\times10^{-3})=%d$ nm（接受 620 至 680 nm）\quad 1A' % (m6, round(lam6 * 1e9)),
     'ms_en': r'$\Delta y=\dfrac{\lambda}{a}D$, slope $=\dfrac{\lambda}{a}$ \quad 1M\\ $\lambda=(%.2f\times10^{-3})(0.20\times10^{-3})=%d$ nm (accept 620 to 680 nm) \quad 1A' % (m6, round(lam6 * 1e9)), 'mark': '1M+1A'},
    {'marks': 2, 'lines': 4, 'zh': r'線不通過原點，而是與 $D$ 軸相交於約 %.1f m。提出一個可能的原因，並解釋為何用斜率求得的波長仍然可靠。' % x0_6,
     'en': r'The line does not pass through the origin but cuts the $D$-axis at about %.1f m. Suggest a possible reason, and explain why the wavelength found from the slope is still reliable.' % x0_6,
     'ms_zh': r'每次記錄的 $D$ 都比真正的雙縫至屏幕距離大約 0.1 m（例如由激光筆前端而不是由雙縫量起），屬系統誤差 \quad 1\\ 所有 $D$ 偏差相同，線只是平移，斜率不變，所以 $\lambda$ 仍然可靠 \quad 1',
     'ms_en': r'Each recorded $D$ is about 0.1 m larger than the true slit–screen distance (e.g. measured from the front of the laser instead of the double slit), a systematic error \quad 1\\ All values of $D$ are shifted by the same amount, so the line is only shifted and its slope is unchanged; $\lambda$ is still reliable \quad 1', 'mark': '1+1'},
  ]})

# =================== S ===================
Q.append({'kind': 'S', 'diff': 1, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'在雙縫干涉實驗中，學生量得第 1 條亮紋至第 9 條亮紋中心之間的距離為 20.0 mm。求條紋間距。',
  'en': r'In a double-slit interference experiment, a student measures the distance between the centres of the 1st and 9th bright fringes to be 20.0 mm. Find the fringe separation.',
  'ans_zh': r'第 1 至第 9 條亮紋之間有 8 個間距 \quad 1M\\ $\Delta y=\dfrac{20.0}{8}=2.50$ mm \quad 1A',
  'ans_en': r'There are 8 spacings between the 1st and 9th bright fringes \quad 1M\\ $\Delta y=\dfrac{20.0}{8}=2.50$ mm \quad 1A'})

dS2 = 1e-3 / 600
lS2 = dS2 * math.sin(math.radians(19.5))
Q.append({'kind': 'S', 'diff': 2, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'在衍射光柵實驗中，激光垂直射向每 mm 有 600 條線的光柵。學生量得第 1 級光束與中央光束之間的角為 19.5°。求激光的波長，答案以 nm 表示。',
  'en': r'In a diffraction grating experiment, a laser beam is directed normally at a grating with 600 lines per mm. The angle between a first-order beam and the central beam is measured to be 19.5°. Find the wavelength of the laser light in nm.',
  'ans_zh': r'$d=\dfrac{1\times10^{-3}}{600}=%s$ m；$d\sin\theta=n\lambda$ \quad 1M\\ $\lambda=(%s)\sin19.5^\circ=%d$ nm \quad 1A' % (sci(dS2), sci(dS2), round(lS2 * 1e9)),
  'ans_en': r'$d=\dfrac{1\times10^{-3}}{600}=%s$ m; $d\sin\theta=n\lambda$ \quad 1M\\ $\lambda=(%s)\sin19.5^\circ=%d$ nm \quad 1A' % (sci(dS2), sci(dS2), round(lS2 * 1e9))})

lS3 = 2.4e-3 * 0.25e-3
Q.append({'kind': 'S', 'diff': 2, 'topic': TP, 'marks': 2, 'lines': 3,
  'zh': r'在雙縫干涉實驗中，學生改變雙縫與屏幕的距離 $D$，畫出條紋間距 $\Delta y$ 對 $D$ 的線圖，得到一條通過原點的直線，斜率為 2.4 mm m$^{-1}$。縫距為 0.25 mm。求光的波長。',
  'en': r'In a double-slit interference experiment, a student varies the distance $D$ between the double slit and the screen and plots a graph of the fringe separation $\Delta y$ against $D$. A straight line through the origin with slope 2.4 mm m$^{-1}$ is obtained. The slit separation is 0.25 mm. Find the wavelength of the light.',
  'ans_zh': r'斜率 $=\dfrac{\lambda}{a}=2.4\times10^{-3}$ \quad 1M\\ $\lambda=(2.4\times10^{-3})(0.25\times10^{-3})=%s$ m $=%d$ nm \quad 1A' % (sci(lS3, 2), round(lS3 * 1e9)),
  'ans_en': r'Slope $=\dfrac{\lambda}{a}=2.4\times10^{-3}$ \quad 1M\\ $\lambda=(2.4\times10^{-3})(0.25\times10^{-3})=%s$ m $=%d$ nm \quad 1A' % (sci(lS3, 2), round(lS3 * 1e9))})

p1, p2 = 0.5 / 2.0 * 100, 0.5 / 20.0 * 100
Q.append({'kind': 'S', 'diff': 3, 'topic': TP, 'marks': 3, 'lines': 4,
  'zh': r'在雙縫干涉實驗中，條紋間距約為 2.0 mm。學生所用的尺的量度誤差為 $\pm0.5$ mm。比較以下兩種量度方法所得條紋間距的百分誤差：(i) 只量度相鄰兩條亮紋的距離；(ii) 量度第 1 條至第 11 條亮紋的距離（約 20.0 mm）。',
  'en': r'In a double-slit interference experiment, the fringe separation is about 2.0 mm. The ruler used has a reading error of $\pm0.5$ mm. Compare the percentage errors in the fringe separation for the two methods: (i) measuring the distance between two adjacent bright fringes only; (ii) measuring the distance from the 1st to the 11th bright fringe (about 20.0 mm).',
  'ans_zh': r'(i) 百分誤差 $=\dfrac{0.5}{2.0}\times100\%%=%d\%%$ \quad 1A\\ (ii) 百分誤差 $=\dfrac{0.5}{20.0}\times100\%%=%.1f\%%$ \quad 1A\\ 方法 (ii) 的百分誤差較小，只有 (i) 的十分之一 \quad 1' % (p1, p2),
  'ans_en': r'(i) Percentage error $=\dfrac{0.5}{2.0}\times100\%%=%d\%%$ \quad 1A\\ (ii) Percentage error $=\dfrac{0.5}{20.0}\times100\%%=%.1f\%%$ \quad 1A\\ Method (ii) has a much smaller percentage error, only one tenth of that in (i) \quad 1' % (p1, p2)})
