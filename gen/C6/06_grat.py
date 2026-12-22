# C6 衍射光柵 新題（g6d）
import math
TOPICS = {'grat': {'zh': '衍射光柵', 'en': 'Diffraction grating'}}

S_ = math.sin; R_ = math.radians; D_ = math.degrees

def asind(x): return D_(math.asin(x))
def atand(x): return D_(math.atan(x))
def sind(a): return S_(R_(a))
def tand(a): return math.tan(R_(a))

def sf(x, n=3):
    """n 位有效數字（一般寫法）。"""
    if x == 0: return '0'
    e = math.floor(math.log10(abs(x)))
    dec = max(n - 1 - e, 0)
    return '%.*f' % (dec, round(x, n - 1 - e))

def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10: m /= 10; e += 1
    return r'%.*f\times10^{%d}' % (n - 1, m, e)

def nm(x, n=3): return sf(x * 1e9, n)

# ---------------- 圖 helper ----------------
def tz(b):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + b + r'\end{tikzpicture}'

def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))

def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))

def dimv(x, y1, y2):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)

LASER = {'zh': '激光', 'en': 'laser'}
WHITE = {'zh': '白光', 'en': 'white light'}
SCREEN = {'zh': '屏幕', 'en': 'screen'}

def beam(g, lam=None, orders=(), both=False, theta=None, between=None, src=LASER):
    """光柵後的光束圖。g=(zh,en) 光柵標籤；orders=[(n, 角度)]。"""
    out = []
    for i, L in enumerate(('zh', 'en')):
        b = r'\draw[thick] (0,-0.32) rectangle (1.3,0.32); \node at (0.65,0) {%s};' % src[L]
        b += ray(1.3, 0, 2.8, 0)
        if lam: b += r'\node[above,inner sep=3pt] at (2.05,0) {%s};' % lam
        b += r'\draw[line width=1.3pt] (3.0,-2.2) -- (3.0,2.2); \node[above,align=center] at (3.0,2.2) {%s};' % g[i]
        Ln = 4.4
        b += ray(3.0, 0, 3.0 + Ln, 0) + r'\node[right] at (%.2f,0) {$n=0$};' % (3.0 + Ln)
        for n, ang in orders:
            for s in ((1, -1) if both else (1,)):
                t = R_(ang) * s
                x2, y2 = 3.0 + Ln * math.cos(t), Ln * math.sin(t)
                b += ray(3.0, 0, x2, y2) + r'\node[right] at (%.2f,%.2f) {$n=%d$};' % (x2, y2, n)
        if theta:
            ang = orders[0][1]
            b += r'\draw (4.5,0) arc (0:%.2f:1.5);' % ang
            a2 = R_(ang / 2)
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (3.0 + 1.95 * math.cos(a2), 1.95 * math.sin(a2), theta)
        if between:
            ang = orders[0][1]
            b += r'\draw (%.3f,%.3f) arc (%.2f:%.2f:1.5);' % (3.0 + 1.5 * math.cos(R_(-ang)), 1.5 * math.sin(R_(-ang)), -ang, ang)
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,0.30) {%s};' % (3.0 + 1.5 + 0.55, between)
        out.append(tz(b))
    return out

def scr(g, Dval, yval, lam=None, Dlab=None, ylab=None, both=False, angle=None, plab='P', src=LASER, ext=None):
    """俯視圖：光柵在 x=0，屏幕在 x=Lx。both=True 時標 P 及 P'，ylab 為 PP' 距離。"""
    sc = 5.0 / Dval
    Y = yval * sc
    if Y > 2.5:
        sc *= 2.5 / Y; Y = 2.5
    Lx = Dval * sc
    out = []
    for i, L in enumerate(('zh', 'en')):
        b = r'\draw[thick] (-3.0,-0.3) rectangle (-1.8,0.3); \node at (-2.4,0) {%s};' % src[L]
        b += ray(-1.8, 0, -0.15, 0)
        if lam: b += r'\node[above,inner sep=3pt] at (-0.95,0) {%s};' % lam
        b += r'\draw[line width=1.3pt] (0,-2.9) -- (0,2.9); \node[above,align=center] at (0,2.9) {%s};' % g[i]
        b += r'\draw[line width=1.6pt] (%.2f,-2.9) -- (%.2f,2.9); \node[above] at (%.2f,2.9) {%s};' % (Lx, Lx, Lx, SCREEN[L])
        b += r'\draw[dashed] (0,0) -- (%.2f,0);' % Lx + r'\fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {O};' % Lx
        for s in ((1, -1) if both else (1,)):
            b += ray(0, 0, Lx, s * Y) + r'\fill (%.2f,%.2f) circle (1.8pt);' % (Lx, s * Y)
        b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (Lx, Y, plab)
        if both:
            b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s$^{\prime}$};' % (Lx, -Y, plab)
        if Dlab:
            b += dimh(0, Lx, -3.35, Dlab)
        if ylab:
            lo = -Y if both else 0
            b += r'\draw[gray] (%.2f,%.2f) -- ++(1.2,0) (%.2f,%.2f) -- ++(1.2,0);' % (Lx, Y, Lx, lo)
            b += dimv(Lx + 1.1, lo, Y) + r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (Lx + 1.2, (Y + lo) / 2 + (0.35 if both else 0), ylab)
        if angle:
            a = atand(Y / Lx)
            b += r'\draw (1.3,0) arc (0:%.2f:1.3);' % a
            b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (1.75 * math.cos(R_(a / 2)), 1.75 * math.sin(R_(a / 2)), angle)
        if ext: b += ext
        out.append(tz(b))
    return out

def spec_strip(lab_c, xs, labs, second=None):
    """屏幕正面：中央白色亮紋及兩旁第一級光譜（陰影帶），xs=(內端,外端) 圖上位置。"""
    a, c = xs
    b = r'\draw (-%.2f,-0.6) rectangle (%.2f,0.6);' % (c + 0.8, c + 0.8)
    b += r'\draw (-0.12,-0.45) rectangle (0.12,0.45); \node[above] at (0,0.6) {%s};' % lab_c
    for s in (1, -1):
        x1, x2 = s * a, s * c
        b += r'\shade[left color=gray!15,right color=gray!75] (%.2f,-0.45) rectangle (%.2f,0.45);' % (min(x1, x2), max(x1, x2)) if s == 1 else \
             r'\shade[left color=gray!75,right color=gray!15] (%.2f,-0.45) rectangle (%.2f,0.45);' % (min(x1, x2), max(x1, x2))
        b += r'\node[above] at (%.2f,0.6) {%s}; \node[above] at (%.2f,0.6) {%s};' % (x1, labs[0], x2, labs[1])
    return b

# ---------------- MC ----------------
Q = []
def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, fig=None, opts_en=None, extra=None):
    """correct 放在 letter 位置；wrong 為三個錯誤選項（依次填其餘位置）。"""
    k = 'ABCD'.index(letter)
    o = list(wrong); o.insert(k, correct)
    d = {'kind': 'MC', 'diff': diff, 'topic': 'grat', 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if opts_en:
        oe = list(opts_en[1]); oe.insert(k, opts_en[0])
        d['opts_zh'] = o; d['opts_en'] = oe
    else:
        d['opts'] = o
    if fig:
        if isinstance(fig, (list, tuple)): d['fig_zh'], d['fig_en'] = fig
        else: d['fig'] = fig
    if extra: d.update(extra)
    Q.append(d)

def mcs(diff, zh, en, opts_zh, opts_en, letter, why_zh, why_en, fig=None):
    d = {'kind': 'MC', 'diff': diff, 'topic': 'grat', 'zh': zh, 'en': en, 'answer': letter,
         'opts_zh': opts_zh, 'opts_en': opts_en, 'why_zh': why_zh, 'why_en': why_en}
    if fig: d['fig_zh'], d['fig_en'] = fig
    Q.append(d)

ST_ZH = ['只有 (1)', '只有 (3)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '只有 (1) 和 (3)', '(1)、(2) 和 (3)']
ST_EN = ['(1) only', '(3) only', '(1) and (2) only', '(2) and (3) only', '(1) and (3) only', '(1), (2) and (3)']
def st(*idx): return [ST_ZH[i] for i in idx], [ST_EN[i] for i in idx]

# M1 由每 mm 線數求 d（易）
N1 = 350; d1 = 1e-3 / N1
mc(1, r'一塊衍射光柵每 mm 有 %d 條線。光柵的縫距 $d$ 是多少？' % N1,
   r'A diffraction grating has %d lines per mm. What is the grating spacing $d$?' % N1,
   r'$%s$ m' % sci(d1), [r'$%s$ m' % sci(d1 * 1e3), r'$%s$ m' % sci(d1 * 10), r'$%s$ m' % sci(N1 * 1e-6)], 'C',
   r'$d=\dfrac{1\times10^{-3}\text{ m}}{%d}=%s$ m。$%s$ m 是忘記把 mm 換成 m；$%s$ m 是誤當作每 cm 的線數；$%s$ m 是把線數乘了上去而不是除。' % (N1, sci(d1), sci(d1 * 1e3), sci(d1 * 10), sci(N1 * 1e-6)),
   r'$d=\dfrac{1\times10^{-3}\text{ m}}{%d}=%s$ m. $%s$ m: mm not converted to m; $%s$ m: treated as lines per cm; $%s$ m: multiplied instead of divided.' % (N1, sci(d1), sci(d1 * 1e3), sci(d1 * 10), sci(N1 * 1e-6)))

# M2 求第一級角（易，附圖）
N2, lam2 = 450, 520e-9; d2 = 1e-3 / N2
s2 = lam2 / d2; th2 = asind(s2); th2b = asind(2 * lam2 / d2)
mc(1, r'波長 520 nm 的激光垂直射向每 mm 有 %d 條線的衍射光柵，如圖所示（不按比例）。第一級光束與中央光束所成的角 $\theta$ 是多少？' % N2,
   r'Laser light of wavelength 520 nm is incident normally on a diffraction grating with %d lines per mm, as shown (not to scale). What is the angle $\theta$ between the first-order beam and the central beam?' % N2,
   r'$%s^\circ$' % sf(th2), [r'$%s^\circ$' % sf(th2b), r'$%s^\circ$' % sf(2 * th2), r'$%s^\circ$' % sf(th2 / 2)], 'A',
   r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m；$\sin\theta=\dfrac{\lambda}{d}=\dfrac{520\times10^{-9}}{%s}=%s$，$\theta=%s^\circ$。$%s^\circ$ 是誤用 $n=2$；$%s^\circ$ 是兩邊第一級光束之間的角；$%s^\circ$ 是把角除以 2。' % (N2, sci(d2), sci(d2), sf(s2), sf(th2), sf(th2b), sf(2 * th2), sf(th2 / 2)),
   r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m; $\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s^\circ$. $%s^\circ$: used $n=2$; $%s^\circ$: angle between the two first-order beams; $%s^\circ$: angle halved.' % (N2, sci(d2), sf(s2), sf(th2), sf(th2b), sf(2 * th2), sf(th2 / 2)),
   fig=beam(('衍射光柵\\\\（每 mm %d 條線）' % N2, 'grating\\\\(%d lines per mm)' % N2), lam='520 nm', orders=[(1, th2)], theta=r'$\theta$'))

# M3 最高級別（易）
N3 = 5500; lam3 = 480e-9; d3 = 1e-2 / N3; r3 = d3 / lam3; n3 = int(r3)
mc(1, r'波長 480 nm 的單色光垂直射向每 cm 有 %d 條線的衍射光柵。可觀察到的亮紋的最高級別是多少？' % N3,
   r'Monochromatic light of wavelength 480 nm is incident normally on a diffraction grating with %d lines per cm. What is the highest order of bright fringes that can be observed?' % N3,
   '%d' % n3, ['%d' % (n3 + 1), '%d' % (2 * n3 + 1), '%d' % (2 * n3 + 2)], 'A',
   r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m；$n\le\dfrac{d}{\lambda}=%s$，取整數 $n=%d$（不可進位）。%d 是把 %s 進位；%d 及 %d 是亮點總數而不是最高級別。' % (N3, sci(d3), sf(r3), n3, n3 + 1, sf(r3), 2 * n3 + 1, 2 * n3 + 2),
   r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m; $n\le\dfrac{d}{\lambda}=%s$, so $n=%d$ (round down). %d: rounded up; %d and %d are numbers of spots, not the highest order.' % (N3, sci(d3), sf(r3), n3, n3 + 1, 2 * n3 + 1, 2 * n3 + 2))

# M4 白光：最靠近中央的顏色（易）
mc(1, r'一束狹窄的白光垂直射向衍射光柵。在第一級光譜中，哪一種顏色的光偏離中央亮紋最少？',
   r'A narrow beam of white light is incident normally on a diffraction grating. In the first-order spectrum, which colour is deviated least from the central bright fringe?',
   '紫色', ['紅色', '綠色', '所有顏色偏離的角度相同'], 'B',
   r'$\sin\theta=\dfrac{\lambda}{d}$，波長越短，$\theta$ 越小。紫光波長最短，所以偏離最少；紅光波長最長，偏離最多。不同波長的光偏離角度不同，所以白光被分成光譜。',
   r'$\sin\theta=\dfrac{\lambda}{d}$: the shorter the wavelength, the smaller $\theta$. Violet has the shortest wavelength so it is deviated least; red is deviated most. Different wavelengths are deviated by different angles, so white light is split into a spectrum.',
   opts_en=('violet', ['red', 'green', 'all colours are deviated by the same angle']))

# M5 改用線數較多的光柵（易）
mcs(1, r'激光垂直射向一塊衍射光柵。若把光柵換成每 mm 線數較多的光柵，第一級亮點的衍射角及屏幕上亮點的總數（屏幕足夠闊）有何改變？',
    r'A laser beam is incident normally on a diffraction grating. The grating is replaced by one with more lines per mm. How do the diffraction angle of the first-order spot and the total number of spots on a wide screen change?',
    ['衍射角：增大；亮點總數：增加', '衍射角：減小；亮點總數：增加', '衍射角：增大；亮點總數：減少或不變', '衍射角：減小；亮點總數：減少或不變'],
    ['angle: increases; number of spots: increases', 'angle: decreases; number of spots: increases', 'angle: increases; number of spots: decreases or unchanged', 'angle: decreases; number of spots: decreases or unchanged'],
    'C',
    r'線數較多，縫距 $d$ 較小。由 $\sin\theta=\dfrac{n\lambda}{d}$，$\theta$ 增大；最高級別 $n\le\dfrac{d}{\lambda}$ 減小（或取整數後不變），所以亮點總數減少或不變。',
    r'More lines per mm means a smaller $d$. From $\sin\theta=\dfrac{n\lambda}{d}$, $\theta$ increases; the highest order $n\le\dfrac{d}{\lambda}$ decreases (or stays the same after rounding down), so the number of spots decreases or stays the same.')

# M6 與雙縫比較（易）
o6 = st(0, 2, 5, 3)
mcs(1, r'用同一激光分別照射雙縫及衍射光柵。與雙縫形成的亮紋比較，下列哪些關於光柵形成的亮紋的描述是正確的？\\ (1) 光柵的亮紋較亮。\\ (2) 光柵的亮紋較窄、較銳利。\\ (3) 光柵的亮紋是由光的衍射而不涉及干涉形成的。',
    r'The same laser is used to illuminate a double slit and a diffraction grating in turn. Compared with the fringes formed by the double slit, which descriptions of the fringes formed by the grating are correct?\\ (1) The grating fringes are brighter.\\ (2) The grating fringes are narrower and sharper.\\ (3) The grating fringes are formed by diffraction only, with no interference involved.',
    o6[0], o6[1], 'B',
    r'光柵有大量狹縫，通過的光較多，並集中在少數方向，所以亮紋較亮 (1)；來自大量狹縫的光只在非常準確的方向才相長干涉，所以亮紋較窄 (2)。亮紋仍然是各狹縫的衍射光互相干涉形成的，所以 (3) 錯誤。',
    r'A grating has many slits, so more light passes through and it is concentrated in a few directions: brighter (1). Light from many slits interferes constructively only in very precise directions: narrower (2). The fringes are still formed by interference of the diffracted light from all slits, so (3) is wrong.')

# M7 d/λ 剛好是整數（難）
d7, lam7 = 3.0e-6, 750e-9; r7 = d7 / lam7
mc(3, r'波長 750 nm 的單色光垂直射向縫距 $d=3.0\ \mu$m 的衍射光柵。光柵後的屏幕非常闊。屏幕上可看到的亮點總數是多少？',
   r'Monochromatic light of wavelength 750 nm is incident normally on a diffraction grating of spacing $d=3.0\ \mu$m. A very wide screen is placed behind the grating. How many bright spots can be seen on the screen?',
   '7', ['9', '4', '8'], 'A',
   r'$\dfrac{d}{\lambda}=\dfrac{3.0\times10^{-6}}{750\times10^{-9}}=%.1f$。$n=4$ 時 $\sin\theta=1$，$\theta=90^\circ$，光沿光柵平面射出，不能射到屏幕上，所以最高級別是 3，亮點總數 $=2(3)+1=7$。9 是把第 4 級也計算在內；4 是最高級別；8 是漏了中央亮點。' % r7,
   r'$\dfrac{d}{\lambda}=%.1f$. For $n=4$, $\sin\theta=1$ and $\theta=90^\circ$: the light travels along the grating and cannot reach the screen. So the highest order is 3 and the number of spots $=2(3)+1=7$. 9 counts the 4th order; 4 is the highest order; 8 omits the central spot.' % r7)

# M8 由第二級角求每 mm 線數（中）
lam8, th8 = 546e-9, 40.0
d8 = 2 * lam8 / sind(th8); N8 = 1e-3 / d8
d8w = 2 * lam8 / tand(th8); N8w = 1e-3 / d8w
mc(2, r'波長 546 nm 的綠光垂直射向一塊衍射光柵，第二級亮紋與中央亮紋所成的角為 $40.0^\circ$。光柵每 mm 約有多少條線？',
   r'Green light of wavelength 546 nm is incident normally on a diffraction grating. The second-order bright fringe makes an angle of $40.0^\circ$ with the central bright fringe. Approximately how many lines per mm does the grating have?',
   '%.0f' % N8, ['%.0f' % (2 * N8), '%.0f' % N8w, '%.0f' % (N8 / 2)], 'D',
   r'$d=\dfrac{n\lambda}{\sin\theta}=\dfrac{2(546\times10^{-9})}{\sin40.0^\circ}=%s$ m；每 mm 線數 $=\dfrac{1\times10^{-3}}{d}=%.0f$。%.0f 是漏了 $n=2$（寫成 $d=\dfrac{\lambda}{\sin\theta}$）；%.0f 是誤用 $\tan\theta$；%.0f 是多乘了一次 2（寫成 $d=\dfrac{4\lambda}{\sin\theta}$）。' % (sci(d8), N8, 2 * N8, N8w, N8 / 2),
   r'$d=\dfrac{n\lambda}{\sin\theta}=\dfrac{2(546\times10^{-9})}{\sin40.0^\circ}=%s$ m; lines per mm $=\dfrac{1\times10^{-3}}{d}=%.0f$. %.0f: omitted $n=2$ ($d=\dfrac{\lambda}{\sin\theta}$); %.0f: used $\tan\theta$; %.0f: multiplied by 2 once too often ($d=\dfrac{4\lambda}{\sin\theta}$).' % (sci(d8), N8, 2 * N8, N8w, N8 / 2))

# M9 由屏上兩個第一級亮點距離求 λ（中，附圖）
N9, D9, PP9 = 420, 1.60, 1.10; d9 = 1e-3 / N9
th9 = atand(PP9 / 2 / D9); lam9 = d9 * sind(th9)
lam9_small = d9 * (PP9 / 2) / D9
lam9_nohalf = d9 * sind(atand(PP9 / D9))
mc(2, r'激光垂直射向每 mm 有 %d 條線的衍射光柵。下圖是俯視圖（不按比例），P 和 P$^{\prime}$ 是兩個第一級亮點。激光的波長是多少？' % N9,
   r'A laser beam is incident normally on a diffraction grating with %d lines per mm. The figure shows the top view (not to scale). P and P$^{\prime}$ are the two first-order spots. What is the wavelength of the laser light?' % N9,
   '%s nm' % nm(lam9), ['%s nm' % nm(lam9_small), '%s nm' % nm(lam9_nohalf), '%s nm' % nm(lam9 / 2)], 'C',
   r'OP $=\dfrac{%.2f}{2}=%.3f$ m；$\tan\theta=\dfrac{%.3f}{%.2f}$，$\theta=%.2f^\circ$；$\lambda=d\sin\theta=\dfrac{1\times10^{-3}}{%d}\sin%.2f^\circ=%s$ nm。%s nm 是用了小角近似 $\sin\theta\approx\dfrac{y}{D}$（此處角度太大，不可用）；%s nm 是沒有把 PP$^{\prime}$ 除以 2；%s nm 是誤用 $n=2$。' % (PP9, PP9 / 2, PP9 / 2, D9, th9, N9, th9, nm(lam9), nm(lam9_small), nm(lam9_nohalf), nm(lam9 / 2)),
   r'OP $=%.3f$ m; $\tan\theta=\dfrac{%.3f}{%.2f}$, $\theta=%.2f^\circ$; $\lambda=d\sin\theta=%s$ nm. %s nm: small-angle approximation used (angle too large); %s nm: PP$^{\prime}$ not halved; %s nm: used $n=2$.' % (PP9 / 2, PP9 / 2, D9, th9, nm(lam9), nm(lam9_small), nm(lam9_nohalf), nm(lam9 / 2)),
   fig=scr(('衍射光柵\\\\（每 mm %d 條線）' % N9, 'grating\\\\ (%d lines per mm)' % N9), D9, PP9 / 2, Dlab='%.2f m' % D9, ylab='%.2f m' % PP9, both=True))

# M10 相鄰兩級的角度差（中，附圖）
N10, lam10 = 380, 590e-9; d10 = 1e-3 / N10
t10a = asind(lam10 / d10); t10b = asind(2 * lam10 / d10); dt10 = t10b - t10a
mc(2, r'波長 590 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。下圖顯示中央光束及它其中一邊的第一級和第二級光束（不按比例）。第一級與第二級光束之間的夾角 $\phi$ 是多少？' % N10,
   r'Light of wavelength 590 nm is incident normally on a diffraction grating with %d lines per mm. The figure shows the central beam and the first- and second-order beams on one side (not to scale). What is the angle $\phi$ between the first-order and second-order beams?' % N10,
   r'$%s^\circ$' % sf(dt10), [r'$%s^\circ$' % sf(t10a), r'$%s^\circ$' % sf(t10b), r'$%s^\circ$' % sf(t10a + t10b)], 'D',
   r'$\sin\theta_1=\dfrac{\lambda}{d}=%s$，$\theta_1=%s^\circ$；$\sin\theta_2=\dfrac{2\lambda}{d}=%s$，$\theta_2=%s^\circ$；$\phi=\theta_2-\theta_1=%s^\circ$。$%s^\circ$ 是以為相鄰級別的角度差都等於 $\theta_1$（$\theta$ 不與 $n$ 成正比，$\sin\theta$ 才是）；$%s^\circ$ 是 $\theta_2$；$%s^\circ$ 是把兩角相加。' % (sf(lam10 / d10), sf(t10a), sf(2 * lam10 / d10), sf(t10b), sf(dt10), sf(t10a), sf(t10b), sf(t10a + t10b)),
   r'$\sin\theta_1=%s$, $\theta_1=%s^\circ$; $\sin\theta_2=%s$, $\theta_2=%s^\circ$; $\phi=\theta_2-\theta_1=%s^\circ$. $%s^\circ$ assumes equal angular steps ($\sin\theta$, not $\theta$, is proportional to $n$); $%s^\circ$ is $\theta_2$; $%s^\circ$ adds the angles.' % (sf(lam10 / d10), sf(t10a), sf(2 * lam10 / d10), sf(t10b), sf(dt10), sf(t10a), sf(t10b), sf(t10a + t10b)),
   fig=None)
# 角度差圖：自己畫
def phi_fig():
    out = []
    for i, L in enumerate(('zh', 'en')):
        b = r'\draw[thick] (0,-0.32) rectangle (1.3,0.32); \node at (0.65,0) {%s};' % LASER[L]
        b += ray(1.3, 0, 2.8, 0) + r'\node[above,inner sep=3pt] at (2.05,0) {590 nm};'
        b += r'\draw[line width=1.3pt] (3.0,-1.0) -- (3.0,3.2); \node[above,align=center] at (3.0,3.2) {%s};' % (('衍射光柵\\\\（每 mm %d 條線）' % N10) if L == 'zh' else ('grating\\\\ (%d lines per mm)' % N10))
        Ln = 4.4
        b += ray(3.0, 0, 7.4, 0) + r'\node[right] at (7.4,0) {$n=0$};'
        for n, a in ((1, t10a), (2, t10b)):
            x2, y2 = 3.0 + Ln * math.cos(R_(a)), Ln * math.sin(R_(a))
            b += ray(3.0, 0, x2, y2) + r'\node[right] at (%.2f,%.2f) {$n=%d$};' % (x2, y2, n)
        b += r'\draw (%.3f,%.3f) arc (%.2f:%.2f:2.0);' % (3 + 2 * math.cos(R_(t10a)), 2 * math.sin(R_(t10a)), t10a, t10b)
        am = R_((t10a + t10b) / 2)
        b += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {$\phi$};' % (3 + 2.4 * math.cos(am), 2.4 * math.sin(am))
        out.append(tz(b))
    return out
Q[-1]['fig_zh'], Q[-1]['fig_en'] = phi_fig()

# M11 第二級與第三級重疊（中）
lam11 = 420e-9; lam11b = 3 * lam11 / 2
mc(2, r'一束含有多種波長的光垂直射向衍射光柵。波長 420 nm 的光的第三級亮線，與另一波長的光的第二級亮線在屏幕上同一位置出現。該波長是多少？',
   r'Light containing several wavelengths is incident normally on a diffraction grating. The third-order line of the 420 nm light falls at the same position on the screen as the second-order line of light of another wavelength. What is that wavelength?',
   '%s nm' % nm(lam11b), ['%s nm' % nm(lam11 * 2 / 3), '%s nm' % nm(lam11 * 2), '%s nm' % nm(lam11 * 4 / 3)], 'B',
   r'同一位置即 $\theta$ 相同：$d\sin\theta=3(420)=2\lambda$，$\lambda=%s$ nm。%s nm 是把 2 和 3 對調；%s nm 是誤以為第 $n$ 級波長乘 $n$；%s nm 是用錯級數 (4:3)。' % (nm(lam11b), nm(lam11 * 2 / 3), nm(lam11 * 2), nm(lam11 * 4 / 3)),
   r'Same position means same $\theta$: $d\sin\theta=3(420)=2\lambda$, $\lambda=%s$ nm. %s nm: 2 and 3 swapped; %s nm: wavelength doubled; %s nm: wrong orders (4:3).' % (nm(lam11b), nm(lam11 * 2 / 3), nm(lam11 * 2), nm(lam11 * 4 / 3)))

# M12 白光光譜重疊（中）
o12 = st(0, 2, 3, 5)
mcs(2, r'白光（波長由 400 nm 至 700 nm）垂直射向一塊衍射光柵，屏幕足夠闊。下列哪些敘述是正確的？\\ (1) 第一級光譜與第二級光譜不會重疊。\\ (2) 第二級光譜與第三級光譜會重疊。\\ (3) 第一級光譜的紅光比第二級光譜的紫光偏離中央更多。',
    r'White light (wavelengths from 400 nm to 700 nm) is incident normally on a diffraction grating and the screen is wide enough. Which statements are correct?\\ (1) The first-order and second-order spectra do not overlap.\\ (2) The second-order and third-order spectra overlap.\\ (3) Red light in the first-order spectrum is deviated more than violet light in the second-order spectrum.',
    o12[0], o12[1], 'B',
    r'比較 $n\lambda$（$\sin\theta=\dfrac{n\lambda}{d}$）：第一級紅光 $1\times700=700$ nm $<$ 第二級紫光 $2\times400=800$ nm，所以 (1) 對、(3) 錯；第二級紅光 $2\times700=1400$ nm $>$ 第三級紫光 $3\times400=1200$ nm，所以 (2) 對。結果與光柵的 $d$ 無關。',
    r'Compare $n\lambda$ ($\sin\theta=\dfrac{n\lambda}{d}$): first-order red $700$ nm $<$ second-order violet $800$ nm, so (1) is correct and (3) is wrong; second-order red $1400$ nm $>$ third-order violet $1200$ nm, so (2) is correct. This does not depend on $d$.')

# M13 增加亮點數目（中）
o13 = st(0, 1, 2, 4)
mcs(2, r'激光垂直射向衍射光柵，在一塊足夠闊的屏幕上形成亮點。下列哪些改變可能會令屏幕上的亮點數目增加？\\ (1) 改用每 mm 線數較少的光柵\\ (2) 改用波長較長的激光\\ (3) 把屏幕移近光柵',
    r'A laser beam is incident normally on a diffraction grating, forming bright spots on a wide screen. Which changes could increase the number of spots on the screen?\\ (1) using a grating with fewer lines per mm\\ (2) using a laser of longer wavelength\\ (3) moving the screen closer to the grating',
    o13[0], o13[1], 'A',
    r'亮點數目由最高級別 $n\le\dfrac{d}{\lambda}$ 決定。(1) 線數較少，$d$ 較大，$\dfrac{d}{\lambda}$ 增大，可能增加；(2) $\lambda$ 較長，$\dfrac{d}{\lambda}$ 減小；(3) 改變 $D$ 只改變亮點在屏幕上的位置，不改變衍射角，亮點數目不變。',
    r'The number of spots depends on the highest order $n\le\dfrac{d}{\lambda}$. (1) Fewer lines, larger $d$, $\dfrac{d}{\lambda}$ increases; (2) longer $\lambda$ decreases $\dfrac{d}{\lambda}$; (3) changing $D$ changes only the positions of the spots, not the angles, so the number is unchanged.')

# M14 由亮點總數推算光柵（難）
lam14 = 500e-9
# 9 點 -> n_max=4 -> 4 < d/λ < 5 (d/λ=4 時第4級在90°看不到) -> 2.0 < d < 2.5 μm -> 400 < N < 500
c14 = [380, 450, 520, 260]
def nmax(N, lam):
    r = 1e-3 / N / lam; n = int(r)
    if abs(r - n) < 1e-9: n -= 1
    return n
assert [nmax(N, lam14) for N in c14] == [5, 4, 3, 7]
mc(3, r'波長 500 nm 的單色光垂直射向一塊衍射光柵，在一塊非常闊的屏幕上共看到 9 個亮點。這塊光柵每 mm 的線數可能是',
   r'Monochromatic light of wavelength 500 nm is incident normally on a diffraction grating. A total of 9 bright spots are seen on a very wide screen. The number of lines per mm of the grating could be',
   '450', ['380', '520', '260'], 'B',
   r'9 個亮點：$2n+1=9$，最高級別 $n=4$，所以 $4<\dfrac{d}{\lambda}\le5$，即 $2.0\ \mu\text{m}<d\le2.5\ \mu$m，每 mm 線數 $N$ 滿足 $400\le N<500$（$d=2.0\ \mu$m 時第 4 級在 $90^\circ$，看不到）。只有 450 符合。380：$\dfrac{d}{\lambda}=%s$，11 個亮點；520：$%s$，7 個；260：$%s$，15 個。' % (sf(1e-3 / 380 / lam14), sf(1e-3 / 520 / lam14), sf(1e-3 / 260 / lam14)),
   r'9 spots: $2n+1=9$, $n_{\max}=4$, so $4<\dfrac{d}{\lambda}\le5$, i.e. $2.0\ \mu\text{m}<d\le2.5\ \mu$m: $400\le N<500$ lines per mm (at $d=2.0\ \mu$m the 4th order is at $90^\circ$ and not seen). Only 450 fits. 380: $\dfrac{d}{\lambda}=%s$, 11 spots; 520: $%s$, 7 spots; 260: $%s$, 15 spots.' % (sf(1e-3 / 380 / lam14), sf(1e-3 / 520 / lam14), sf(1e-3 / 260 / lam14)))

# M15 每 cm 線數，第三級角（中）
N15, lam15 = 2500, 405e-9; d15 = 1e-2 / N15
t15 = asind(3 * lam15 / d15); t15a = asind(lam15 / d15); t15w = asind(3 * lam15 / (d15 * 10))
mc(2, r'波長 405 nm 的紫色激光垂直射向每 cm 有 %d 條線的衍射光柵。第三級亮點的衍射角是多少？' % N15,
   r'Violet laser light of wavelength 405 nm is incident normally on a diffraction grating with %d lines per cm. What is the diffraction angle of the third-order spot?' % N15,
   r'$%s^\circ$' % sf(t15), [r'$%s^\circ$' % sf(t15a), r'$%s^\circ$' % sf(t15w), r'$%s^\circ$' % sf(2 * t15)], 'A',
   r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m；$\sin\theta_3=\dfrac{3\lambda}{d}=%s$，$\theta_3=%s^\circ$。$%s^\circ$ 是用了 $n=1$；$%s^\circ$ 是把每 cm 換算錯，令 $d$ 大了 10 倍；$%s^\circ$ 是兩邊第三級之間的角。' % (N15, sci(d15, 2), sf(3 * lam15 / d15), sf(t15), sf(t15a), sf(t15w), sf(2 * t15)),
   r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m; $\sin\theta_3=\dfrac{3\lambda}{d}=%s$, $\theta_3=%s^\circ$. $%s^\circ$: $n=1$; $%s^\circ$: per-cm conversion wrong, $d$ 10 times too large; $%s^\circ$: angle between the two third-order spots.' % (N15, sci(d15, 2), sf(3 * lam15 / d15), sf(t15), sf(t15a), sf(t15w), sf(2 * t15)))

# M16 兩邊第二級光束夾角，求 λ（中，附圖）
N16, A16 = 520, 64.0; d16 = 1e-3 / N16
lam16 = d16 * sind(A16 / 2) / 2
mc(2, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵。下圖顯示中央光束兩邊的第二級光束，兩者所成的角已在圖中標示（不按比例）。光的波長是多少？' % N16,
   r'Monochromatic light is incident normally on a diffraction grating with %d lines per mm. The figure shows the two second-order beams on either side of the central beam; the angle between them is marked (not to scale). What is the wavelength of the light?' % N16,
   '%s nm' % nm(lam16), ['%s nm' % nm(2 * lam16), '%s nm' % nm(d16 * sind(A16) / 2), '%s nm' % nm(d16 * sind(A16) / 4)], 'D',
   r'$\theta_2=\dfrac{%.1f^\circ}{2}=%.1f^\circ$；$d=\dfrac{1\times10^{-3}}{%d}$ m；$\lambda=\dfrac{d\sin\theta_2}{2}=%s$ nm。%s nm 是漏了 $n=2$；%s nm 是沒有把角除以 2；%s nm 是兩個錯誤一同出現。' % (A16, A16 / 2, N16, nm(lam16), nm(2 * lam16), nm(d16 * sind(A16) / 2), nm(d16 * sind(A16) / 4)),
   r'$\theta_2=%.1f^\circ$; $\lambda=\dfrac{d\sin\theta_2}{2}=%s$ nm. %s nm: $n=2$ omitted; %s nm: angle not halved; %s nm: angle not halved and divided by 4.' % (A16 / 2, nm(lam16), nm(2 * lam16), nm(d16 * sind(A16) / 2), nm(d16 * sind(A16) / 4)),
   fig=beam(('衍射光柵\\\\（每 mm %d 條線）' % N16, 'grating\\\\ (%d lines per mm)' % N16), orders=[(2, A16 / 2)], both=True, between=r'$%.1f^\circ$' % A16))
# 修正：此題 why_en 的第三個錯誤描述
Q[-1]['why_en'] = r'$\theta_2=%.1f^\circ$; $\lambda=\dfrac{d\sin\theta_2}{2}=%s$ nm. %s nm: $n=2$ omitted; %s nm: angle not halved; %s nm: angle not halved and $\div 2$ applied twice.' % (A16 / 2, nm(lam16), nm(2 * lam16), nm(d16 * sind(A16) / 2), nm(d16 * sind(A16) / 4))
Q[-1]['why_zh'] = r'$\theta_2=\dfrac{%.1f^\circ}{2}=%.1f^\circ$；$d=\dfrac{1\times10^{-3}}{%d}$ m；$\lambda=\dfrac{d\sin\theta_2}{2}=%s$ nm。%s nm 是漏了 $n=2$；%s nm 是沒有把角除以 2；%s nm 是沒有把角除以 2 而又多除了一次 2。' % (A16, A16 / 2, N16, nm(lam16), nm(2 * lam16), nm(d16 * sind(A16) / 2), nm(d16 * sind(A16) / 4))

# M17 求屏幕距離（中，附圖）
N17, lam17, y17 = 610, 560e-9, 0.50; d17 = 1e-3 / N17
t17 = asind(lam17 / d17); D17 = y17 / tand(t17)
mc(2, r'波長 560 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。下圖是俯視圖（不按比例），O 是中央亮點，P 是第一級亮點，OP 的距離已在圖中標示。光柵與屏幕的距離 $D$ 是多少？' % N17,
   r'Light of wavelength 560 nm is incident normally on a diffraction grating with %d lines per mm. The figure shows the top view (not to scale). O is the central spot and P is a first-order spot; the distance OP is marked. What is the grating–screen distance $D$?' % N17,
   '%s m' % sf(D17), ['%s m' % sf(y17 / sind(t17)), '%s m' % sf(y17 * tand(t17)), '%s m' % sf(y17 / tand(asind(2 * lam17 / d17)))], 'C',
   r'$\sin\theta=\dfrac{\lambda}{d}=(560\times10^{-9})(%d\times10^{3})=%s$，$\theta=%s^\circ$；$D=\dfrac{y}{\tan\theta}=\dfrac{0.50}{\tan%s^\circ}=%s$ m。%s m 是用了 $\sin\theta$；%s m 是把 $\tan\theta$ 乘錯方向；%s m 是誤當作第二級。' % (N17, sf(lam17 / d17), sf(t17), sf(t17), sf(D17), sf(y17 / sind(t17)), sf(y17 * tand(t17)), sf(y17 / tand(asind(2 * lam17 / d17)))),
   r'$\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s^\circ$; $D=\dfrac{y}{\tan\theta}=%s$ m. %s m: used $\sin\theta$; %s m: multiplied by $\tan\theta$; %s m: treated as second order.' % (sf(lam17 / d17), sf(t17), sf(D17), sf(y17 / sind(t17)), sf(y17 * tand(t17)), sf(y17 / tand(asind(2 * lam17 / d17)))),
   fig=scr(('衍射光柵\\\\（每 mm %d 條線）' % N17, 'grating\\\\ (%d lines per mm)' % N17), D17, y17, lam='560 nm', Dlab='$D$', ylab='0.50 m'))

# M18 線數加倍的效果（易）
mcs(1, r'激光垂直射向一塊衍射光柵。若把光柵換成每 mm 線數為原來兩倍的光柵，下列哪一項必定正確？（$\theta_1$ 為第一級亮點的衍射角。）',
    r'A laser beam is incident normally on a diffraction grating. The grating is replaced by one with twice as many lines per mm. Which of the following must be correct? ($\theta_1$ is the diffraction angle of the first-order spot.)',
    [r'$\theta_1$ 變為原來的兩倍', r'$\tan\theta_1$ 變為原來的兩倍', r'第一級亮點與中央亮點在屏幕上的距離變為原來的兩倍', r'$\sin\theta_1$ 變為原來的兩倍'],
    [r'$\theta_1$ is doubled', r'$\tan\theta_1$ is doubled', r'the distance between the first-order and central spots on the screen is doubled', r'$\sin\theta_1$ is doubled'],
    'D',
    r'線數加倍，$d$ 減半。$\sin\theta_1=\dfrac{\lambda}{d}$，所以 $\sin\theta_1$ 加倍。$\theta_1$、$\tan\theta_1$ 及屏幕上的距離 $y=D\tan\theta_1$ 都不與 $\sin\theta_1$ 成正比，只在小角時才約為兩倍。',
    r'Twice the lines means $d$ is halved, so $\sin\theta_1=\dfrac{\lambda}{d}$ doubles. $\theta_1$, $\tan\theta_1$ and the distance $y=D\tan\theta_1$ are not proportional to $\sin\theta_1$; they only roughly double for small angles.')

# M19 看不到第二級（中）
N19 = 760; d19 = 1e-3 / N19; lim19 = d19 / 2
c19 = [450e-9, 532e-9, 635e-9, 670e-9]
assert [2 * l < d19 for l in c19] == [True, True, True, False]
mc(2, r'把不同的激光分別垂直射向每 mm 有 %d 條線的衍射光柵，屏幕足夠闊。用下列哪一種波長的激光時，\textbf{不能}看到第二級亮點？' % N19,
   r'Different lasers are directed in turn normally at a diffraction grating with %d lines per mm. The screen is wide enough. With which wavelength can the second-order spot \textbf{not} be seen?' % N19,
   '670 nm', ['450 nm', '532 nm', '635 nm'], 'D',
   r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m。要看到第二級，須 $2\lambda<d$，即 $\lambda<%s$ nm。只有 670 nm 超過此值（$\sin\theta_2=%s>1$）。' % (N19, sci(d19), nm(lim19), sf(2 * 670e-9 / d19)),
   r'$d=%s$ m. The second order is seen only if $2\lambda<d$, i.e. $\lambda<%s$ nm. Only 670 nm exceeds this ($\sin\theta_2=%s>1$).' % (sci(d19), nm(lim19), sf(2 * 670e-9 / d19)))

# M20 兩種波長首次重合（難）
N20 = 350; d20 = 1e-3 / N20; la, lb = 480e-9, 640e-9
# 4(480)=3(640)=1920 nm
t20 = asind(1920e-9 / d20)
mc(3, r'一束含有 480 nm 及 640 nm 兩種波長的光垂直射向每 mm 有 %d 條線的衍射光柵。除中央亮線外，兩種光的亮線第一次在同一方向出現時，該方向與中央亮線所成的角是多少？' % N20,
   r'A beam containing two wavelengths, 480 nm and 640 nm, is incident normally on a diffraction grating with %d lines per mm. Apart from the central line, at what angle from the central line do lines of the two colours first coincide?' % N20,
   r'$%s^\circ$' % sf(t20), [r'$%s^\circ$' % sf(asind(3 * la / d20)), r'$%s^\circ$' % sf(asind(lb / d20)), r'$%s^\circ$' % sf(asind(2 * lb / d20) - asind(lb / d20))], 'C',
   r'重合時 $n_1(480)=n_2(640)$，最小整數解 $n_1=4$、$n_2=3$，$n\lambda=1920$ nm。$\sin\theta=\dfrac{1920\times10^{-9}}{%s}=%s$，$\theta=%s^\circ$（此時 $\sin\theta<1$，看得到）。$%s^\circ$ 是 480 nm 的第三級；$%s^\circ$ 是 640 nm 的第一級；$%s^\circ$ 是 640 nm 第一、二級之間的角。' % (sci(d20), sf(1920e-9 / d20), sf(t20), sf(asind(3 * la / d20)), sf(asind(lb / d20)), sf(asind(2 * lb / d20) - asind(lb / d20))),
   r'Coincidence when $n_1(480)=n_2(640)$; smallest integers $n_1=4$, $n_2=3$, $n\lambda=1920$ nm. $\sin\theta=%s$, $\theta=%s^\circ$ ($\sin\theta<1$, so it is observable). $%s^\circ$: 3rd order of 480 nm; $%s^\circ$: 1st order of 640 nm; $%s^\circ$: angle between 1st and 2nd orders of 640 nm.' % (sf(1920e-9 / d20), sf(t20), sf(asind(3 * la / d20)), sf(asind(lb / d20)), sf(asind(2 * lb / d20) - asind(lb / d20))))

# M21 由兩個第二級亮點求亮點總數（難，附圖）
lam21, D21, PP21 = 650e-9, 0.80, 1.24
t21 = atand(PP21 / 2 / D21); d21 = 2 * lam21 / sind(t21); r21 = d21 / lam21; n21 = int(r21)
assert n21 == 3
mc(3, r'波長 650 nm 的激光垂直射向一塊衍射光柵。下圖是俯視圖（不按比例），P 和 P$^{\prime}$ 是中央亮點 O 兩邊的\textbf{第二級}亮點。若屏幕足夠闊，屏幕上共可看到多少個亮點？',
   r'Laser light of wavelength 650 nm is incident normally on a diffraction grating. The figure shows the top view (not to scale). P and P$^{\prime}$ are the \textbf{second-order} spots on either side of the central spot O. If the screen is wide enough, how many spots can be seen in total?',
   '%d' % (2 * n21 + 1), ['5', '9', '6'], 'C',
   r'OP $=%.2f$ m，$\tan\theta_2=\dfrac{%.2f}{%.2f}$，$\theta_2=%s^\circ$；$d=\dfrac{2\lambda}{\sin\theta_2}=%s$ m；$\dfrac{d}{\lambda}=%s$，最高級別 3，總數 $2(3)+1=7$。5 是以為第二級已是最高級別；9 是把 %s 進位成 4；6 是漏了中央亮點。' % (PP21 / 2, PP21 / 2, D21, sf(t21), sci(d21), sf(r21), sf(r21)),
   r'OP $=%.2f$ m, $\tan\theta_2=\dfrac{%.2f}{%.2f}$, $\theta_2=%s^\circ$; $d=\dfrac{2\lambda}{\sin\theta_2}=%s$ m; $\dfrac{d}{\lambda}=%s$, highest order 3, total $2(3)+1=7$. 5: assumes 2nd order is the highest; 9: %s rounded up to 4; 6: central spot omitted.' % (PP21 / 2, PP21 / 2, D21, sf(t21), sci(d21), sf(r21), sf(r21)),
   fig=scr(('衍射光柵', 'grating'), D21, PP21 / 2, lam='650 nm', Dlab='%.2f m' % D21, ylab='%.2f m' % PP21, both=True))

# M22 白光光譜圖（中，附圖）
o22 = st(0, 4, 2, 5)
spz = spec_strip('W', (1.4, 3.6), ('X', 'Y'))
mcs(2, r'一束狹窄的白光垂直射向衍射光柵。下圖顯示屏幕上的中央亮紋 W 及兩旁的第一級光譜（正面看，不按比例），X 和 Y 是第一級光譜的兩端。下列哪些敘述是正確的？\\ (1) W 是白色的。\\ (2) X 端是紅色的。\\ (3) 第二級光譜會比第一級光譜闊。',
    r'A narrow beam of white light is incident normally on a diffraction grating. The figure shows the central fringe W and the first-order spectra on either side as seen on the screen (front view, not to scale). X and Y are the two ends of a first-order spectrum. Which statements are correct?\\ (1) W is white.\\ (2) End X is red.\\ (3) The second-order spectrum is wider than the first-order spectrum.',
    o22[0], o22[1], 'B',
    r'中央 $n=0$ 時所有波長的 $\theta=0$，各色重疊成白色 (1)。X 較近中央，偏離最少，是波長最短的紫色，所以 (2) 錯。第 $n$ 級光譜兩端的 $\sin\theta$ 相差 $\dfrac{n(700-400)\text{ nm}}{d}$，$n$ 越大相差越大，所以第二級光譜較闊 (3)。',
    r'At $n=0$, $\theta=0$ for all wavelengths, so the colours overlap to give white (1). X is nearer the centre and deviated least, so it is violet (shortest wavelength): (2) is wrong. The ends of the $n$th-order spectrum differ in $\sin\theta$ by $\dfrac{n(700-400)\text{ nm}}{d}$, which grows with $n$, so the second-order spectrum is wider (3).',
    fig=(tz(spz), tz(spz)))

# ---------------- SQ ----------------
def sq(diff, zh, en, parts, fig=None, after=None):
    d = {'kind': 'SQ', 'diff': diff, 'topic': 'grat', 'zh': zh, 'en': en, 'parts': parts}
    if fig: d['fig_zh'], d['fig_en'] = fig
    if after: d['zh_after'], d['en_after'] = after
    Q.append(d)
def P(marks, lines, zh, en, ms_zh, ms_en, mark, fig=None):
    p = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    if fig: p['fig_zh'], p['fig_en'] = fig
    return p

# SQ1（易，附圖）
N, lam = 450, 650e-9; d = 1e-3 / N; t1 = asind(lam / d); r = d / lam
sq(1, r'波長 650 nm 的紅色激光垂直射向每 mm 有 %d 條線的衍射光柵，如圖所示（不按比例）。' % N,
   r'Red laser light of wavelength 650 nm is incident normally on a diffraction grating with %d lines per mm, as shown (not to scale).' % N,
   [P(1, 2, r'求光柵的縫距 $d$。', r'Find the grating spacing $d$.',
      r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m \quad 1A' % (N, sci(d)), r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m \quad 1A' % (N, sci(d)), '1A'),
    P(2, 3, r'求第一級光束的衍射角 $\theta$。', r'Find the diffraction angle $\theta$ of the first-order beam.',
      r'$d\sin\theta=n\lambda$：$(%s)\sin\theta=1\times(650\times10^{-9})$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d), sf(t1)),
      r'$d\sin\theta=n\lambda$: $(%s)\sin\theta=1\times(650\times10^{-9})$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d), sf(t1)), '1M+1A'),
    P(2, 3, r'若光柵後放一塊非常闊的屏幕，屏幕上共可看到多少個亮點？', r'If a very wide screen is placed behind the grating, how many spots can be seen in total?',
      r'$n\le\dfrac{d}{\lambda}=%s$，最高級別 $n=%d$ \quad 1M\\ 亮點數目 $=2(%d)+1=%d$ \quad 1A' % (sf(r), int(r), int(r), 2 * int(r) + 1),
      r'$n\le\dfrac{d}{\lambda}=%s$, highest order $n=%d$ \quad 1M\\ number of spots $=2(%d)+1=%d$ \quad 1A' % (sf(r), int(r), int(r), 2 * int(r) + 1), '1M+1A')],
   fig=beam(('衍射光柵\\\\（每 mm %d 條線）' % N, 'grating\\\\ (%d lines per mm)' % N), lam='650 nm', orders=[(1, t1)], theta=r'$\theta$'))

# SQ2 實驗（易，附圖）
N, D, PP = 530, 1.25, 0.86; d = 1e-3 / N; t = atand(PP / 2 / D); lam = d * sind(t)
sq(1, r'一名學生用下圖的裝置量度激光的波長（俯視圖，不按比例）。激光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕與光柵平行。P 和 P$^{\prime}$ 是兩個第一級亮點。' % N,
   r'A student uses the set-up below to measure the wavelength of a laser (top view, not to scale). The laser beam is incident normally on a diffraction grating with %d lines per mm and the screen is parallel to the grating. P and P$^{\prime}$ are the two first-order spots.' % N,
   [P(1, 2, r'為甚麼用衍射光柵比用雙縫更適合量度波長？', r'Why is a diffraction grating better than a double slit for measuring the wavelength?',
      r'光柵的亮點較亮、較銳利（較窄），而且分得較開，位置可以較準確地量度。 \quad 1',
      r'The grating spots are brighter and sharper (narrower) and more widely separated, so their positions can be measured more accurately. \quad 1', '1'),
    P(2, 3, r'他量度 PP$^{\prime}$ 而不是 OP。試解釋這做法的好處，並寫出他還需要量度的另一個量。', r'He measures PP$^{\prime}$ instead of OP. Explain the advantage of this, and state one other quantity he needs to measure.',
      r'量度較長的距離，百分誤差較小／不需找出中央亮點的準確位置 \quad 1\\ 光柵與屏幕的距離 $D$ \quad 1',
      r'A longer distance gives a smaller percentage error / no need to locate the exact centre \quad 1\\ the grating–screen distance $D$ \quad 1', '1+1'),
    P(3, 4, r'他量得 PP$^{\prime}=%.2f$ m 及 $D=%.2f$ m（數據已標在圖上）。求激光的波長。' % (PP, D), r'He obtains PP$^{\prime}=%.2f$ m and $D=%.2f$ m (marked on the figure). Find the wavelength of the laser.' % (PP, D),
      r'$\tan\theta=\dfrac{%.2f/2}{%.2f}$，$\theta=%s^\circ$ \quad 1M\\ $d=\dfrac{1\times10^{-3}}{%d}=%s$ m，$\lambda=d\sin\theta$ \quad 1M\\ $\lambda=%s$ m（%s nm） \quad 1A' % (PP, D, sf(t), N, sci(d), sci(lam), nm(lam)),
      r'$\tan\theta=\dfrac{%.2f/2}{%.2f}$, $\theta=%s^\circ$ \quad 1M\\ $d=%s$ m, $\lambda=d\sin\theta$ \quad 1M\\ $\lambda=%s$ m (%s nm) \quad 1A' % (PP, D, sf(t), sci(d), sci(lam), nm(lam)), '1M+1M+1A')],
   fig=scr(('衍射光柵\\\\（每 mm %d 條線）' % N, 'grating\\\\ (%d lines per mm)' % N), D, PP / 2, Dlab='%.2f m' % D, ylab='%.2f m' % PP, both=True))

# SQ3 白光光譜（中，附圖）
N = 400; d = 1e-3 / N
tv, tr = asind(400e-9 / d), asind(700e-9 / d)
sq(2, r'一束狹窄的白光（波長由 400 nm 至 700 nm）垂直射向每 mm 有 %d 條線的衍射光柵。下圖顯示屏幕上的中央亮紋 W 及其中一邊的第一級光譜（正面看，不按比例），A 和 B 是光譜的兩端。' % N,
   r'A narrow beam of white light (wavelengths from 400 nm to 700 nm) is incident normally on a diffraction grating with %d lines per mm. The figure shows the central fringe W and the first-order spectrum on one side as seen on the screen (front view, not to scale). A and B are the two ends of the spectrum.' % N,
   [P(2, 3, r'解釋為何 W 是白色的，並指出 A 端是甚麼顏色。', r'Explain why W is white, and state the colour at end A.',
      r'中央 $n=0$，所有波長的 $\theta=0$，各色光在同一位置重疊，所以是白色 \quad 1\\ A 是紫色 \quad 1',
      r'At $n=0$, $\theta=0$ for all wavelengths, so all colours overlap and give white \quad 1\\ A is violet \quad 1', '1+1'),
    P(2, 3, r'求第一級光譜兩端的衍射角，由此求第一級光譜所佔的角度。', r'Find the diffraction angles of the two ends of the first-order spectrum, and hence the angular width of the first-order spectrum.',
      r'$\sin\theta_V=\dfrac{400\times10^{-9}}{%s}$，$\theta_V=%s^\circ$；$\sin\theta_R=\dfrac{700\times10^{-9}}{%s}$，$\theta_R=%s^\circ$ \quad 1M\\ 角度 $=%s^\circ$ \quad 1A' % (sci(d), sf(tv), sci(d), sf(tr), sf(tr - tv)),
      r'$\theta_V=%s^\circ$, $\theta_R=%s^\circ$ \quad 1M\\ angular width $=%s^\circ$ \quad 1A' % (sf(tv), sf(tr), sf(tr - tv)), '1M+1A'),
    P(2, 3, r'證明第二級光譜與第三級光譜會重疊。', r'Show that the second-order and third-order spectra overlap.',
      r'第二級紅光：$n\lambda=2\times700=1400$ nm；第三級紫光：$3\times400=1200$ nm \quad 1M\\ $1400>1200$，第二級紅光的 $\sin\theta$ 比第三級紫光大，所以兩者重疊 \quad 1',
      r'second-order red: $n\lambda=1400$ nm; third-order violet: $1200$ nm \quad 1M\\ $1400>1200$, so second-order red is deviated more than third-order violet: they overlap \quad 1', '1M+1')],
   fig=(tz(r'\draw (-1.0,-0.6) rectangle (4.6,0.6); \draw (-0.12,-0.45) rectangle (0.12,0.45); \node[above] at (0,0.6) {W};'
           r'\shade[left color=gray!15,right color=gray!75] (1.6,-0.45) rectangle (3.8,0.45); \node[above] at (1.6,0.6) {A}; \node[above] at (3.8,0.6) {B};'),) * 2)

# SQ4 數據表（中）
N4 = 3500; d = 1e-2 / N4; lam = 560e-9
tab = [(n, round(asind(n * lam / d), 1)) for n in (1, 2, 3)]
sins = [sind(a) for _, a in tab]
lam_fit = d * sins[2] / 3
tz_ = r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (7.5,1.6); \draw (0,0.8) -- (7.5,0.8); \foreach \x in {1.8,3.7,5.6} \draw (\x,0) -- (\x,1.6);'
tab_zh = tz_ + r'\node at (0.9,1.2) {級數 $n$}; \node at (0.9,0.4) {$\theta$};' + ''.join(r'\node at (%.2f,1.2) {%d}; \node at (%.2f,0.4) {$%.1f^\circ$};' % (2.75 + 1.9 * i, n, 2.75 + 1.9 * i, a) for i, (n, a) in enumerate(tab)) + r'\end{tikzpicture}'
tab_en = tab_zh.replace('級數 $n$', 'order $n$')
n5 = int(d / lam)
sq(2, r'單色光垂直射向每 cm 有 %d 條線的衍射光柵。學生量得各級亮紋的衍射角 $\theta$，結果如下表。' % N4,
   r'Monochromatic light is incident normally on a diffraction grating with %d lines per cm. A student measures the diffraction angle $\theta$ of each order, as shown in the table.' % N4,
   [P(2, 3, r'計算各級的 $\sin\theta$，並指出 $\sin\theta$ 與 $n$ 的關係。', r'Calculate $\sin\theta$ for each order and state the relation between $\sin\theta$ and $n$.',
      r'$\sin\theta=%s,\ %s,\ %s$ \quad 1\\ $\sin\theta$ 與 $n$ 成正比（約為 1:2:3） \quad 1' % tuple(sf(s) for s in sins),
      r'$\sin\theta=%s,\ %s,\ %s$ \quad 1\\ $\sin\theta$ is proportional to $n$ (about 1:2:3) \quad 1' % tuple(sf(s) for s in sins), '1+1'),
    P(2, 3, r'用第三級的數據求光的波長。', r'Use the data of the third order to find the wavelength.',
      r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1M\\ $\lambda=\dfrac{d\sin\theta_3}{3}=%s$ nm \quad 1A' % (N4, sci(d), nm(lam_fit)),
      r'$d=%s$ m \quad 1M\\ $\lambda=\dfrac{d\sin\theta_3}{3}=%s$ nm \quad 1A' % (sci(d), nm(lam_fit)), '1M+1A'),
    P(2, 3, r'學生聲稱可以看到第六級亮紋。他的說法正確嗎？試加以解釋。', r'The student claims that the sixth-order fringe can be seen. Is he correct? Explain.',
      r'$\sin\theta_6=\dfrac{6\lambda}{d}=%s>1$／$\dfrac{d}{\lambda}=%s<6$ \quad 1M\\ 不正確，最高只可看到第 %d 級 \quad 1A' % (sf(6 * lam_fit / d), sf(d / lam_fit), n5),
      r'$\sin\theta_6=%s>1$ / $\dfrac{d}{\lambda}=%s<6$ \quad 1M\\ Not correct; the highest order is %d \quad 1A' % (sf(6 * lam_fit / d), sf(d / lam_fit), n5), '1M+1A')],
   fig=(tab_zh, tab_en))
assert n5 == 5

# SQ5 屏幕，不可用小角近似（中，附圖）
N5 = 6000; d = 1e-2 / N5; D, PP = 1.80, 1.40
t = atand(PP / 2 / D); lam = d * sind(t); lam_s = d * PP / 2 / D
sq(2, r'激光垂直射向每 cm 有 %d 條線的衍射光柵。下圖是俯視圖（不按比例），P 和 P$^{\prime}$ 是兩個第一級亮點，圖中標示了 $D$ 及 PP$^{\prime}$。' % N5,
   r'A laser beam is incident normally on a diffraction grating with %d lines per cm. The figure shows the top view (not to scale). P and P$^{\prime}$ are the two first-order spots; $D$ and PP$^{\prime}$ are marked.' % N5,
   [P(2, 3, r'求第一級亮點的衍射角。', r'Find the diffraction angle of the first-order spots.',
      r'$\tan\theta=\dfrac{%.2f}{%.2f}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (PP / 2, D, sf(t)),
      r'$\tan\theta=\dfrac{%.2f}{%.2f}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (PP / 2, D, sf(t)), '1M+1A'),
    P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
      r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m（%s nm） \quad 1A' % (N5, sci(d), sci(lam), nm(lam)),
      r'$d=%s$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m (%s nm) \quad 1A' % (sci(d), sci(lam), nm(lam)), '1M+1A'),
    P(2, 3, r'另一學生用 $\lambda=\dfrac{dy}{D}$ 計算，得出 %s nm。解釋為何這方法在此不適用。' % nm(lam_s), r'Another student uses $\lambda=\dfrac{dy}{D}$ and obtains %s nm. Explain why this method is not suitable here.' % nm(lam_s),
      r'$\lambda=\dfrac{dy}{D}$ 假設 $\sin\theta\approx\tan\theta$，只適用於很小的角 \quad 1\\ 此處 $\theta=%s^\circ$，$\sin\theta=%s$ 與 $\tan\theta=%s$ 相差頗大 \quad 1' % (sf(t), sf(sind(t)), sf(tand(t))),
      r'$\lambda=\dfrac{dy}{D}$ assumes $\sin\theta\approx\tan\theta$, valid only for small angles \quad 1\\ here $\theta=%s^\circ$: $\sin\theta=%s$ differs considerably from $\tan\theta=%s$ \quad 1' % (sf(t), sf(sind(t)), sf(tand(t))), '1+1')],
   fig=scr(('衍射光柵\\\\（每 cm %d 條線）' % N5, 'grating\\\\ (%d lines per cm)' % N5), D, PP / 2, Dlab='%.2f m' % D, ylab='%.2f m' % PP, both=True))

# SQ6 換光柵比較（中，附圖）
lam, D = 600e-9, 1.00; Na, Nb = 300, 600
ta, tb = asind(lam * Na * 1e3), asind(lam * Nb * 1e3); ya, yb = D * tand(ta), D * tand(tb)
sq(2, r'波長 600 nm 的激光垂直射向光柵 X（每 mm %d 條線），屏幕在光柵後 %.2f m，如圖所示（俯視圖，不按比例）。其後把光柵 X 換成光柵 Y（每 mm %d 條線），其他不變。' % (Na, D, Nb),
   r'Laser light of wavelength 600 nm is incident normally on grating X (%d lines per mm). The screen is %.2f m behind the grating, as shown (top view, not to scale). Grating X is then replaced by grating Y (%d lines per mm), with everything else unchanged.' % (Na, D, Nb),
   [P(2, 3, r'求用光柵 X 時第一級亮點與中央亮點 O 的距離 OP。', r'Find the distance OP between the first-order spot and the central spot O when grating X is used.',
      r'$\sin\theta=(600\times10^{-9})(%d\times10^{3})=%s$，$\theta=%s^\circ$ \quad 1M\\ OP $=D\tan\theta=%s$ m \quad 1A' % (Na, sf(lam * Na * 1e3), sf(ta), sf(ya)),
      r'$\sin\theta=%s$, $\theta=%s^\circ$ \quad 1M\\ OP $=D\tan\theta=%s$ m \quad 1A' % (sf(lam * Na * 1e3), sf(ta), sf(ya)), '1M+1A'),
    P(2, 3, r'求用光柵 Y 時的 OP。', r'Find OP when grating Y is used.',
      r'$\sin\theta=%s$，$\theta=%s^\circ$ \quad 1M\\ OP $=%s$ m \quad 1A' % (sf(lam * Nb * 1e3), sf(tb), sf(yb)),
      r'$\sin\theta=%s$, $\theta=%s^\circ$ \quad 1M\\ OP $=%s$ m \quad 1A' % (sf(lam * Nb * 1e3), sf(tb), sf(yb)), '1M+1A'),
    P(2, 3, r'有學生說：「線數加倍，OP 便加倍。」試評論這說法。', r'A student says, "Doubling the number of lines doubles OP." Comment on this statement.',
      r'線數加倍只令 $\sin\theta$ 加倍；OP $=D\tan\theta$ 不與 $\sin\theta$ 成正比 \quad 1\\ 由 (a)、(b)，OP 由 %s m 增至 %s m，是原來的 %s 倍，多於兩倍，所以說法不正確 \quad 1' % (sf(ya), sf(yb), sf(yb / ya)),
      r'Doubling the lines only doubles $\sin\theta$; OP $=D\tan\theta$ is not proportional to $\sin\theta$ \quad 1\\ From (a), (b), OP rises from %s m to %s m, %s times, more than double, so the statement is wrong \quad 1' % (sf(ya), sf(yb), sf(yb / ya)), '1+1')],
   fig=scr(('光柵 X', 'grating X'), D, ya, lam='600 nm', Dlab='%.2f m' % D))

# SQ7 與雙縫比較（中）
a7, D7, lam7 = 0.15e-3, 2.00, 600e-9; dy7 = lam7 * D7 / a7
N7 = 200; t7 = asind(lam7 * N7 * 1e3); y7 = D7 * tand(t7)
sq(2, r'波長 600 nm 的激光垂直射向縫距 0.15 mm 的雙縫，屏幕在雙縫後 %.2f m。其後把雙縫換成每 mm 有 %d 條線的衍射光柵，屏幕位置不變。' % (D7, N7),
   r'Laser light of wavelength 600 nm is incident normally on a double slit of separation 0.15 mm. The screen is %.2f m behind the slits. The double slit is then replaced by a diffraction grating with %d lines per mm, with the screen unchanged.' % (D7, N7),
   [P(2, 3, r'求雙縫形成的條紋間距。', r'Find the fringe separation produced by the double slit.',
      r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(600\times10^{-9})(%.2f)}{0.15\times10^{-3}}$ \quad 1M\\ $=%s$ mm \quad 1A' % (D7, sf(dy7 * 1e3, 2)),
      r'$\Delta y=\dfrac{\lambda D}{a}$ \quad 1M\\ $=%s$ mm \quad 1A' % sf(dy7 * 1e3, 2), '1M+1A'),
    P(2, 3, r'求光柵形成的第一級亮點與中央亮點的距離。', r'Find the distance between the first-order spot and the central spot produced by the grating.',
      r'$\sin\theta=\dfrac{\lambda}{d}=(600\times10^{-9})(%d\times10^{3})=%s$，$\theta=%s^\circ$ \quad 1M\\ $y=D\tan\theta=%s$ m \quad 1A' % (N7, sf(lam7 * N7 * 1e3), sf(t7), sf(y7)),
      r'$\sin\theta=%s$, $\theta=%s^\circ$ \quad 1M\\ $y=D\tan\theta=%s$ m \quad 1A' % (sf(lam7 * N7 * 1e3), sf(t7), sf(y7)), '1M+1A'),
    P(2, 3, r'除了亮紋的間距外，寫出光柵形成的圖樣與雙縫形成的圖樣的兩個分別，並解釋其中一個。', r'Apart from the spacing, state two differences between the pattern formed by the grating and that formed by the double slit, and explain one of them.',
      r'光柵的亮點較亮，亮點較窄（較銳利） \quad 1\\ 解釋：光柵狹縫多，通過的光多並集中在少數方向，所以較亮／來自大量狹縫的光只在很準確的方向才相長干涉，稍偏離便互相抵消，所以較窄 \quad 1',
      r'grating spots are brighter and narrower (sharper) \quad 1\\ explanation: many slits let more light through, concentrated in a few directions, so brighter / light from many slits reinforces only in very precise directions and cancels slightly away, so narrower \quad 1', '1+1')])

# SQ8 由頻率求波長（中）
f8 = 6.12e14; lam = 3.0e8 / f8; th8 = 41.5
d = 2 * lam / sind(th8); N8 = 1e-3 / d; r = d / lam
sq(2, r'一支激光筆發出頻率為 $6.12\times10^{14}$ Hz 的光，垂直射向一塊衍射光柵。量得第二級亮點的衍射角為 $41.5^\circ$。（真空中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
   r'A laser pointer emits light of frequency $6.12\times10^{14}$ Hz, which is incident normally on a diffraction grating. The diffraction angle of the second-order spot is $41.5^\circ$. (Speed of light in vacuum $=3.0\times10^{8}$ m s$^{-1}$)',
   [P(1, 2, r'求光的波長。', r'Find the wavelength of the light.',
      r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{6.12\times10^{14}}=%s$ m \quad 1A' % sci(lam), r'$\lambda=\dfrac{c}{f}=%s$ m \quad 1A' % sci(lam), '1A'),
    P(2, 3, r'求光柵每 mm 的線數。', r'Find the number of lines per mm of the grating.',
      r'$d=\dfrac{2\lambda}{\sin41.5^\circ}=%s$ m \quad 1M\\ 每 mm 線數 $=\dfrac{1\times10^{-3}}{d}=%.0f$ \quad 1A' % (sci(d), N8),
      r'$d=\dfrac{2\lambda}{\sin41.5^\circ}=%s$ m \quad 1M\\ lines per mm $=%.0f$ \quad 1A' % (sci(d), N8), '1M+1A'),
    P(2, 3, r'屏幕足夠闊。求屏幕上亮點的總數。', r'The screen is wide enough. Find the total number of spots on the screen.',
      r'$\dfrac{d}{\lambda}=%s$，最高級別 %d \quad 1M\\ 總數 $=2(%d)+1=%d$ \quad 1A' % (sf(r), int(r), int(r), 2 * int(r) + 1),
      r'$\dfrac{d}{\lambda}=%s$, highest order %d \quad 1M\\ total $=%d$ \quad 1A' % (sf(r), int(r), 2 * int(r) + 1), '1M+1A')])

# SQ9 兩種波長（難，附圖）
N9, D9 = 600, 0.50; d = 1e-3 / N9; l1, l2 = 436e-9, 546e-9
a1, a2 = asind(l1 / d), asind(l2 / d); b1, b2 = asind(2 * l1 / d), asind(2 * l2 / d)
y1, y2 = D9 * tand(a1), D9 * tand(a2)
nm1, nm2 = int(d / l1), int(d / l2)
sq(3, r'一盞水銀燈發出的光經過濾光器後只含有波長 436 nm（藍色）及 546 nm（綠色）的光。一束狹窄的這種光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕在光柵後 %.2f m（見下圖，不按比例），B 和 G 分別是同一邊的藍色及綠色第一級亮線。' % (N9, D9),
   r'Light from a mercury lamp is filtered so that it contains only 436 nm (blue) and 546 nm (green) light. A narrow beam of this light is incident normally on a diffraction grating with %d lines per mm. The screen is %.2f m behind the grating (see the figure, not to scale). B and G are the blue and green first-order lines on the same side.' % (N9, D9),
   [P(2, 3, r'求兩種光的第一級光束之間的夾角。', r'Find the angle between the first-order beams of the two colours.',
      r'$\sin\theta_B=\dfrac{436\times10^{-9}}{%s}$，$\theta_B=%s^\circ$；$\theta_G=%s^\circ$ \quad 1M\\ 夾角 $=%s^\circ$ \quad 1A' % (sci(d), sf(a1), sf(a2), sf(a2 - a1)),
      r'$\theta_B=%s^\circ$; $\theta_G=%s^\circ$ \quad 1M\\ angle $=%s^\circ$ \quad 1A' % (sf(a1), sf(a2), sf(a2 - a1)), '1M+1A'),
    P(2, 3, r'求屏幕上同一邊的藍色及綠色第一級亮線之間的距離。', r'Find the distance on the screen between the blue and green first-order lines on the same side.',
      r'$y_B=%.2f\tan%s^\circ=%s$ m，$y_G=%.2f\tan%s^\circ=%s$ m \quad 1M\\ 距離 $=%s$ m \quad 1A' % (D9, sf(a1), sf(y1, 4), D9, sf(a2), sf(y2, 4), sf(y2 - y1)),
      r'$y_B=%s$ m, $y_G=%s$ m \quad 1M\\ distance $=%s$ m \quad 1A' % (sf(y1, 4), sf(y2, 4), sf(y2 - y1)), '1M+1A'),
    P(3, 4, r'學生想把兩種光的亮線分得更開，於是打算觀察第二級亮線。(i) 求兩種光的第二級光束之間的夾角。(ii) 這方法比觀察第一級好嗎？屏幕上兩種光各可看到多少條亮線？',
      r'To separate the lines further, a student plans to observe the second-order lines. (i) Find the angle between the second-order beams of the two colours. (ii) Is this better than observing the first order? How many lines of each colour can be seen on the screen?',
      r'(i) $\theta_B=%s^\circ$，$\theta_G=%s^\circ$，夾角 $=%s^\circ$ \quad 1A\\ (ii) 是，第二級的夾角較大 \quad 1\\ 藍光 $\dfrac{d}{\lambda}=%s$，最高第 %d 級，共 %d 條；綠光 $\dfrac{d}{\lambda}=%s$，最高第 %d 級，共 %d 條（假設屏幕足夠闊） \quad 1' % (sf(b1), sf(b2), sf(b2 - b1), sf(d / l1), nm1, 2 * nm1 + 1, sf(d / l2), nm2, 2 * nm2 + 1),
      r'(i) $\theta_B=%s^\circ$, $\theta_G=%s^\circ$, angle $=%s^\circ$ \quad 1A\\ (ii) yes, the angular separation is larger \quad 1\\ blue: $\dfrac{d}{\lambda}=%s$, up to order %d, %d lines; green: $\dfrac{d}{\lambda}=%s$, up to order %d, %d lines (screen wide enough) \quad 1' % (sf(b1), sf(b2), sf(b2 - b1), sf(d / l1), nm1, 2 * nm1 + 1, sf(d / l2), nm2, 2 * nm2 + 1), '1A+1+1')],
   fig=scr(('衍射光柵\\\\（每 mm %d 條線）' % N9, 'grating\\\\ (%d lines per mm)' % N9), D9, y2, Dlab='%.2f m' % D9, plab='G',
           src={'zh': '光源', 'en': 'source'},
           ext=''))
# 在 SQ9 圖加入藍色亮線 B
for k in ('fig_zh', 'fig_en'):
    sc = 5.0 / D9; YB = y1 * sc; Lx = D9 * sc
    Q[-1][k] = Q[-1][k].replace(r'\end{tikzpicture}', ray(0, 0, Lx, YB, 'thick,dashed') + r'\fill (%.2f,%.2f) circle (1.8pt) node[right,inner sep=3pt] {B};' % (Lx, YB) + r'\end{tikzpicture}')
assert y2 * 5.0 / D9 <= 2.5

# SQ10 米尺讀數（中，附圖）
N10, D10 = 280, 1.50; d10 = 1e-3 / N10
read = [12.0, 31.4, 50.0, 68.6, 88.0]  # cm
y2_10 = (read[4] - read[0]) / 2 / 100; t2_10 = atand(y2_10 / D10); lam10 = d10 * sind(t2_10) / 2
def ruler_fig(L):
    sc = 0.1
    b = r'\draw (0,0) rectangle (%.2f,0.5);' % (100 * sc)
    for c in range(0, 101, 10):
        b += r'\draw (%.2f,0) -- (%.2f,0.25); \node[below,font=\scriptsize] at (%.2f,0) {%d};' % (c * sc, c * sc, c * sc, c)
    for c in range(0, 101, 5):
        if c % 10: b += r'\draw (%.2f,0) -- (%.2f,0.15);' % (c * sc, c * sc)
    for i, c in enumerate(read):
        b += r'\fill (%.2f,0.95) circle (2.2pt); \node[above,font=\footnotesize] at (%.2f,1.05) {%.1f};' % (c * sc, c * sc, c)
    b += r'\node[font=\footnotesize] at (%.2f,-0.75) {%s};' % (50 * sc, '米尺讀數（cm）' if L == 'zh' else 'metre rule reading (cm)')
    return tz(b)
sq(2, r'激光垂直射向每 mm 有 %d 條線的衍射光柵，亮點落在一把貼在牆上的米尺上方。牆與光柵平行，相距 %.2f m。下圖顯示屏幕上的五個亮點（中間是中央亮點）及它們的米尺讀數。' % (N10, D10),
   r'A laser beam is incident normally on a diffraction grating with %d lines per mm. The spots fall just above a metre rule fixed on a wall, which is parallel to and %.2f m from the grating. The figure shows the five spots (the middle one is the central spot) and their readings on the metre rule.' % (N10, D10),
   [P(1, 2, r'為了減少誤差，應用哪兩個亮點的讀數計算？說明原因。', r'To reduce error, the readings of which two spots should be used? Give a reason.',
      r'兩個第二級亮點（最外的兩點），距離最長，百分誤差最小 \quad 1', r'the two second-order spots (outermost), the longest distance gives the smallest percentage error \quad 1', '1'),
    P(2, 3, r'求第二級亮點的衍射角。', r'Find the diffraction angle of the second-order spots.',
      r'$y_2=\dfrac{88.0-12.0}{2}=38.0$ cm $=0.380$ m \quad 1M\\ $\tan\theta_2=\dfrac{0.380}{%.2f}$，$\theta_2=%s^\circ$ \quad 1A' % (D10, sf(t2_10)),
      r'$y_2=\dfrac{88.0-12.0}{2}=38.0$ cm $=0.380$ m \quad 1M\\ $\tan\theta_2=\dfrac{0.380}{%.2f}$, $\theta_2=%s^\circ$ \quad 1A' % (D10, sf(t2_10)), '1M+1A'),
    P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
      r'$d\sin\theta_2=2\lambda$，$d=\dfrac{1\times10^{-3}}{%d}=%s$ m \quad 1M\\ $\lambda=%s$ m（%s nm） \quad 1A' % (N10, sci(d10), sci(lam10), nm(lam10)),
      r'$d\sin\theta_2=2\lambda$, $d=%s$ m \quad 1M\\ $\lambda=%s$ m (%s nm) \quad 1A' % (sci(d10), sci(lam10), nm(lam10)), '1M+1A')],
   fig=(ruler_fig('zh'), ruler_fig('en')))
# 檢查米尺讀數與 λ 一致
assert abs(D10 * tand(asind(lam10 / d10)) * 100 - 18.6) < 0.1

# SQ11 設計光柵（難）
lam11 = 600e-9
# 條件 (1)：第一級與第二級夾角至少 15°；(2)：第三級看得到 -> d > 3λ = 1.8 μm -> N < 556
def sep(dd): return asind(2 * lam11 / dd) - asind(lam11 / dd)
dl = 3 * lam11; Nmax = 1e-3 / dl
# 找夾角剛好 15° 的 d
lo, hi = 1.81e-6, 20e-6
for _ in range(200):
    mid = (lo + hi) / 2
    if sep(mid) > 15: lo = mid
    else: hi = mid
d15 = lo; Nmin = 1e-3 / d15
cand = [300, 380, 520, 600]
okc = [N for N in cand if 1e-3 / N > dl and sep(1e-3 / N) >= 15]
sq(3, r'學生想用波長 600 nm 的激光和一塊衍射光柵做演示。他要求：(1) 第一級與第二級光束（同一邊）之間的夾角最少 $15^\circ$；(2) 可以看到第三級亮點。他手上有四塊光柵，每 mm 分別有 300、380、520 及 600 條線。',
   r'A student wants to give a demonstration with a 600 nm laser and a diffraction grating. He requires: (1) the angle between the first- and second-order beams (same side) to be at least $15^\circ$; (2) the third-order spot to be visible. He has four gratings with 300, 380, 520 and 600 lines per mm.',
   [P(2, 3, r'為滿足要求 (2)，光柵每 mm 的線數最多是多少？哪一塊光柵因此不能用？', r'To satisfy requirement (2), what is the maximum number of lines per mm? Which grating therefore cannot be used?',
      r'須 $3\lambda<d$，$d>1.8\times10^{-6}$ m，每 mm 線數 $<%.0f$ \quad 1M\\ 每 mm 600 條線的光柵不能用 \quad 1A' % Nmax,
      r'Need $3\lambda<d$, $d>1.8\times10^{-6}$ m, lines per mm $<%.0f$ \quad 1M\\ the 600 lines/mm grating cannot be used \quad 1A' % Nmax, '1M+1A'),
    P(3, 4, r'計算其餘各塊光柵的第一級與第二級光束之間的夾角，並指出哪一塊或哪些光柵能同時滿足兩個要求。', r'Calculate the angle between the first- and second-order beams for each of the other gratings, and state which grating(s) satisfy both requirements.',
      r'每 mm 300 條：$%s^\circ-%s^\circ=%s^\circ$；380 條：$%s^\circ$；520 條：$%s^\circ$ \quad 1M+1A\\ 只有每 mm %s 條線的光柵符合 \quad 1A' % (sf(asind(2 * lam11 * 300e3)), sf(asind(lam11 * 300e3)), sf(sep(1e-3 / 300)), sf(sep(1e-3 / 380)), sf(sep(1e-3 / 520)), '、'.join(str(x) for x in okc)),
      r'300/mm: $%s^\circ-%s^\circ=%s^\circ$; 380/mm: $%s^\circ$; 520/mm: $%s^\circ$ \quad 1M+1A\\ only the %s lines/mm grating(s) \quad 1A' % (sf(asind(2 * lam11 * 300e3)), sf(asind(lam11 * 300e3)), sf(sep(1e-3 / 300)), sf(sep(1e-3 / 380)), sf(sep(1e-3 / 520)), ', '.join(str(x) for x in okc)), '1M+2A'),
    P(1, 2, r'用 (b) 選出的光柵時，第三級光束與中央光束所成的角是多少？', r'With the grating chosen in (b), what is the angle between the third-order beam and the central beam?',
      r'$\sin\theta_3=3(600\times10^{-9})(%d\times10^{3})=%s$，$\theta_3=%s^\circ$ \quad 1A' % (okc[-1], sf(3 * lam11 * okc[-1] * 1e3), sf(asind(3 * lam11 * okc[-1] * 1e3))),
      r'$\sin\theta_3=%s$, $\theta_3=%s^\circ$ \quad 1A' % (sf(3 * lam11 * okc[-1] * 1e3), sf(asind(3 * lam11 * okc[-1] * 1e3))), '1A')])
assert okc == [520]

# SQ12 每 cm、最高級別解釋（易）
N12, lam12 = 4500, 410e-9; d = 1e-2 / N12; t3 = asind(3 * lam12 / d); r = d / lam12
sq(1, r'波長 410 nm 的紫光垂直射向每 cm 有 %d 條線的衍射光柵。' % N12,
   r'Violet light of wavelength 410 nm is incident normally on a diffraction grating with %d lines per cm.' % N12,
   [P(1, 2, r'求光柵的縫距。', r'Find the grating spacing.',
      r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1A' % (N12, sci(d)), r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m \quad 1A' % (N12, sci(d)), '1A'),
    P(2, 3, r'求第三級亮紋的衍射角。', r'Find the diffraction angle of the third-order fringe.',
      r'$d\sin\theta=3\lambda$，$\sin\theta=\dfrac{3(410\times10^{-9})}{%s}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d), sf(t3)),
      r'$d\sin\theta=3\lambda$, $\sin\theta=\dfrac{3(410\times10^{-9})}{%s}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d), sf(t3)), '1M+1A'),
    P(2, 3, r'解釋為何看不到第六級亮紋。', r'Explain why the sixth-order fringe cannot be seen.',
      r'$\sin\theta_6=\dfrac{6\lambda}{d}=%s$ \quad 1\\ $\sin\theta$ 不可大於 1，所以沒有第六級亮紋（最高級別是 %d） \quad 1' % (sf(6 * lam12 / d), int(r)),
      r'$\sin\theta_6=\dfrac{6\lambda}{d}=%s$ \quad 1\\ $\sin\theta$ cannot exceed 1, so there is no sixth order (highest order %d) \quad 1' % (sf(6 * lam12 / d), int(r)), '1+1')])
assert int(r) == 5 and 6 * lam12 / d > 1

# SQ13 實驗步驟（中，附圖）
N13, D13, PP13 = 600, 0.600, 0.48
t13 = atand(PP13 / 2 / D13); lam13 = 1e-3 / N13 * sind(t13)
sq(2, r'設計一個實驗，用一塊每 mm 有 %d 條線的衍射光柵、一塊屏幕及一把米尺量度一支激光筆的波長。下圖是裝置的俯視圖（不按比例）。' % N13,
   r'Design an experiment to measure the wavelength of a laser pointer using a diffraction grating with %d lines per mm, a screen and a metre rule. The figure shows the top view of the set-up (not to scale).' % N13,
   [P(4, 6, r'描述實驗步驟，包括要量度的量、如何計算波長，以及一項提高準確度的方法。', r'Describe the procedure, including the quantities to be measured, how the wavelength is calculated, and one way to improve accuracy.',
      r'使激光垂直射向光柵，屏幕與光柵平行 \quad 1\\ 量度光柵與屏幕的距離 $D$ 及兩個第一級亮點的距離 PP$^{\prime}$ \quad 1\\ $\tan\theta=\dfrac{\text{PP}^{\prime}/2}{D}$，再用 $\lambda=d\sin\theta$，$d=\dfrac{1\times10^{-3}}{%d}$ m \quad 1\\ 改變 $D$ 重複量度取平均值／量度較高級別兩邊亮點的距離／在暗房進行 \quad 1' % N13,
      r'Direct the laser normally at the grating, with the screen parallel to the grating \quad 1\\ measure the grating–screen distance $D$ and the distance PP$^{\prime}$ between the two first-order spots \quad 1\\ $\tan\theta=\dfrac{\text{PP}^{\prime}/2}{D}$, then $\lambda=d\sin\theta$ with $d=\dfrac{1\times10^{-3}}{%d}$ m \quad 1\\ repeat with different $D$ and average / measure between higher-order spots / work in a dark room \quad 1' % N13, '1+1+1+1'),
    P(2, 3, r'某次量得 $D=%.3f$ m，PP$^{\prime}=%.2f$ m。求激光的波長。' % (D13, PP13), r'In one trial, $D=%.3f$ m and PP$^{\prime}=%.2f$ m. Find the wavelength of the laser.' % (D13, PP13),
      r'$\tan\theta=\dfrac{%.3f}{%.3f}$，$\theta=%s^\circ$ \quad 1M\\ $\lambda=\dfrac{1\times10^{-3}}{%d}\sin%s^\circ=%s$ nm \quad 1A' % (PP13 / 2, D13, sf(t13), N13, sf(t13), nm(lam13)),
      r'$\tan\theta=\dfrac{%.3f}{%.3f}$, $\theta=%s^\circ$ \quad 1M\\ $\lambda=%s$ nm \quad 1A' % (PP13 / 2, D13, sf(t13), nm(lam13)), '1M+1A')],
   fig=scr(('衍射光柵', 'grating'), 1.0, 0.36, Dlab='$D$', ylab=r'PP$^{\prime}$', both=True))

# SQ14 由亮點數目求波長範圍（難）
N14 = 250; d14 = 1e-3 / N14
lam_lo, lam_hi = d14 / 6, d14 / 5   # 11 spots: 5 <= d/λ < 6  →  d/6 < λ <= d/5，d/λ=5 時第5級在90°看不到，所以 5 < d/λ < 6
# 換 500/mm: d'=2 μm -> d'/λ 在 (2.5, 3) -> n=2 -> 5 spots
dd = 1e-3 / 500
assert int(dd / lam_hi) == 2 and int(dd / (lam_lo * 1.0001)) == 2
sq(3, r'一支激光筆的波長未知。它的光垂直射向每 mm 有 %d 條線的衍射光柵，在一塊非常闊的屏幕上共看到 11 個亮點。' % N14,
   r'A laser pointer has an unknown wavelength. Its light is incident normally on a diffraction grating with %d lines per mm, and a total of 11 spots are seen on a very wide screen.' % N14,
   [P(1, 2, r'最高級別是多少？', r'What is the highest order?', r'$2n+1=11$，$n=5$ \quad 1A', r'$2n+1=11$, $n=5$ \quad 1A', '1A'),
    P(3, 4, r'由此求激光波長的範圍。', r'Hence find the range of the wavelength of the laser.',
      r'$d=\dfrac{1\times10^{-3}}{%d}=4.0\times10^{-6}$ m \quad 1M\\ 看到第 5 級但看不到第 6 級：$5\lambda<d\le6\lambda$ \quad 1M\\ $%s\text{ nm}\le\lambda<%s$ nm \quad 1A' % (N14, nm(lam_lo), nm(lam_hi)),
      r'$d=4.0\times10^{-6}$ m \quad 1M\\ 5th order seen but not 6th: $5\lambda<d\le6\lambda$ \quad 1M\\ $%s\text{ nm}\le\lambda<%s$ nm \quad 1A' % (nm(lam_lo), nm(lam_hi)), '2M+1A'),
    P(2, 3, r'若把光柵換成每 mm 有 500 條線的光柵，屏幕上會看到多少個亮點？說明理由。', r'If the grating is replaced by one with 500 lines per mm, how many spots will be seen? Explain.',
      r'$d^{\prime}=2.0\times10^{-6}$ m，$\dfrac{d^{\prime}}{\lambda}$ 在 %s 與 %s 之間，最高級別 2 \quad 1M\\ 亮點數目 $=2(2)+1=5$ \quad 1A' % (sf(dd / lam_hi), sf(dd / lam_lo)),
      r'$d^{\prime}=2.0\times10^{-6}$ m, $\dfrac{d^{\prime}}{\lambda}$ lies between %s and %s, highest order 2 \quad 1M\\ number of spots $=5$ \quad 1A' % (sf(dd / lam_hi), sf(dd / lam_lo)), '1M+1A')])
# 註：λ = d/6 時第6級剛好在 90°，看不到，所以下限包括等號

# SQ15 基本（易，附圖）
lam15b, t15b = 580e-9, 24.0
d = lam15b / sind(t15b); N = 1e-3 / d; t2 = asind(2 * lam15b / d)
sq(1, r'波長 580 nm 的黃光垂直射向一塊衍射光柵。下圖顯示第一級光束與中央光束所成的角（不按比例）。',
   r'Yellow light of wavelength 580 nm is incident normally on a diffraction grating. The figure shows the angle between the first-order beam and the central beam (not to scale).',
   [P(2, 3, r'求光柵的縫距 $d$。', r'Find the grating spacing $d$.',
      r'$d\sin24.0^\circ=1\times(580\times10^{-9})$ \quad 1M\\ $d=%s$ m \quad 1A' % sci(d), r'$d\sin24.0^\circ=1\times(580\times10^{-9})$ \quad 1M\\ $d=%s$ m \quad 1A' % sci(d), '1M+1A'),
    P(1, 2, r'求光柵每 mm 的線數。', r'Find the number of lines per mm.',
      r'$\dfrac{1\times10^{-3}}{%s}=%.0f$ \quad 1A' % (sci(d), N), r'$\dfrac{1\times10^{-3}}{%s}=%.0f$ \quad 1A' % (sci(d), N), '1A'),
    P(2, 3, r'求第二級光束的衍射角。', r'Find the diffraction angle of the second-order beam.',
      r'$\sin\theta_2=\dfrac{2\lambda}{d}=2\sin24.0^\circ=%s$ \quad 1M\\ $\theta_2=%s^\circ$ \quad 1A' % (sf(2 * sind(t15b)), sf(t2)),
      r'$\sin\theta_2=2\sin24.0^\circ=%s$ \quad 1M\\ $\theta_2=%s^\circ$ \quad 1A' % (sf(2 * sind(t15b)), sf(t2)), '1M+1A')],
   fig=beam(('衍射光柵', 'grating'), lam='580 nm', orders=[(1, t15b)], theta=r'$24.0^\circ$'))

# SQ16 白光重疊及屏上位置（難，附圖）
N16b, D16 = 300, 1.20; d = 1e-3 / N16b
lv = 400e-9; lx = 3 * lv / 2; tov = asind(3 * lv / d); yov = D16 * tand(tov)
tr2, tv3 = asind(2 * 700e-9 / d), asind(3 * 400e-9 / d)
sq(3, r'一束狹窄的白光（400 nm 至 700 nm）垂直射向每 mm 有 %d 條線的衍射光柵，屏幕在光柵後 %.2f m，與光柵平行（見下圖，不按比例）。' % (N16b, D16),
   r'A narrow beam of white light (400 nm to 700 nm) is incident normally on a diffraction grating with %d lines per mm. The screen is %.2f m behind the grating and parallel to it (see the figure, not to scale).' % (N16b, D16),
   [P(2, 3, r'求第二級光譜的紅端（700 nm）及第三級光譜的紫端（400 nm）的衍射角，由此說明兩個光譜會重疊。', r'Find the diffraction angles of the red end (700 nm) of the second-order spectrum and the violet end (400 nm) of the third-order spectrum, and hence show that the two spectra overlap.',
      r'$\theta_{R2}=\sin^{-1}\dfrac{2(700\times10^{-9})}{%s}=%s^\circ$；$\theta_{V3}=\sin^{-1}\dfrac{3(400\times10^{-9})}{%s}=%s^\circ$ \quad 1M\\ $\theta_{R2}>\theta_{V3}$，所以重疊 \quad 1' % (sci(d), sf(tr2), sci(d), sf(tv3)),
      r'$\theta_{R2}=%s^\circ$; $\theta_{V3}=%s^\circ$ \quad 1M\\ $\theta_{R2}>\theta_{V3}$, so they overlap \quad 1' % (sf(tr2), sf(tv3)), '1M+1'),
    P(2, 3, r'在第三級光譜紫端的位置 Q，有哪一個波長的第二級光同時射到？', r'At Q, the position of the violet end of the third-order spectrum, which wavelength of the second order also arrives?',
      r'$2\lambda=3(400)$ \quad 1M\\ $\lambda=%s$ nm \quad 1A' % nm(lx), r'$2\lambda=3(400)$ \quad 1M\\ $\lambda=%s$ nm \quad 1A' % nm(lx), '1M+1A'),
    P(2, 3, r'求 Q 與中央亮紋 O 在屏幕上的距離。', r'Find the distance between Q and the central fringe O on the screen.',
      r'$\theta=%s^\circ$ \quad 1M\\ OQ $=D\tan\theta=%.2f\tan%s^\circ=%s$ m \quad 1A' % (sf(tv3), D16, sf(tv3), sf(yov)),
      r'$\theta=%s^\circ$ \quad 1M\\ OQ $=D\tan\theta=%s$ m \quad 1A' % (sf(tv3), sf(yov)), '1M+1A')],
   fig=scr(('衍射光柵\\\\（每 mm %d 條線）' % N16b, 'grating\\\\ (%d lines per mm)' % N16b), D16, yov, Dlab='%.2f m' % D16, plab='Q', src=WHITE))

# ---------------- S ----------------
def s(diff, marks, lines, zh, en, az, ae, fig=None):
    d = {'kind': 'S', 'diff': diff, 'topic': 'grat', 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    if fig: d['fig_zh'], d['fig_en'] = fig
    Q.append(d)

# S1
N = 8000; d = 1e-2 / N
s(1, 2, 3, r'一塊衍射光柵每 cm 有 %d 條線。求光柵的縫距，答案以 m 表示。' % N, r'A diffraction grating has %d lines per cm. Find the grating spacing in m.' % N,
  r'$d=\dfrac{1\text{ cm}}{%d}=\dfrac{1\times10^{-2}}{%d}$\\ $=%s$ m' % (N, N, sci(d)), r'$d=\dfrac{1\times10^{-2}}{%d}=%s$ m' % (N, sci(d)))
# S2
N, lam = 420, 470e-9; d = 1e-3 / N; t = asind(lam / d)
s(1, 2, 3, r'波長 470 nm 的藍光垂直射向每 mm 有 %d 條線的衍射光柵。求第一級亮紋的衍射角。' % N, r'Blue light of wavelength 470 nm is incident normally on a grating with %d lines per mm. Find the diffraction angle of the first-order fringe.' % N,
  r'$d=\dfrac{1\times10^{-3}}{%d}=%s$ m\\ $\sin\theta=\dfrac{\lambda}{d}=%s$，$\theta=%s^\circ$' % (N, sci(d), sf(lam / d), sf(t)),
  r'$d=%s$ m\\ $\sin\theta=\dfrac{\lambda}{d}=%s$, $\theta=%s^\circ$' % (sci(d), sf(lam / d), sf(t)))
# S3
N, lam = 200, 700e-9; d = 1e-3 / N; r = d / lam
s(1, 2, 3, r'波長 700 nm 的紅光垂直射向每 mm 有 %d 條線的衍射光柵，屏幕足夠闊。求最高級別及屏幕上亮點的總數。' % N, r'Red light of wavelength 700 nm is incident normally on a grating with %d lines per mm; the screen is wide enough. Find the highest order and the total number of spots.' % N,
  r'$\dfrac{d}{\lambda}=\dfrac{5.0\times10^{-6}}{700\times10^{-9}}=%s$，最高級別 %d\\ 亮點總數 $=2(%d)+1=%d$' % (sf(r), int(r), int(r), 2 * int(r) + 1),
  r'$\dfrac{d}{\lambda}=%s$, highest order %d\\ total $=2(%d)+1=%d$' % (sf(r), int(r), int(r), 2 * int(r) + 1))
# S4
N, t = 380, 28.0; d = 1e-3 / N; lam = d * sind(t) / 2
s(1, 2, 3, r'單色光垂直射向每 mm 有 %d 條線的衍射光柵，第二級亮紋的衍射角為 $28.0^\circ$。求光的波長。' % N, r'Monochromatic light is incident normally on a grating with %d lines per mm. The second-order fringe is at $28.0^\circ$. Find the wavelength.' % N,
  r'$d\sin\theta=2\lambda$\\ $\lambda=\dfrac{(1\times10^{-3}/%d)\sin28.0^\circ}{2}=%s$ m（%s nm）' % (N, sci(lam), nm(lam)),
  r'$d\sin\theta=2\lambda$\\ $\lambda=%s$ m (%s nm)' % (sci(lam), nm(lam)))
# S5（附圖）
D5, y5, lam5 = 2.40, 0.38, 589e-9
t = atand(y5 / D5); d = lam5 / sind(t); N = 1e-3 / d
s(2, 3, 4, r'波長 589 nm 的黃光垂直射向一塊衍射光柵。下圖是俯視圖（不按比例），O 是中央亮點，P 是第一級亮點。求光柵每 mm 的線數。',
  r'Yellow light of wavelength 589 nm is incident normally on a diffraction grating. The figure shows the top view (not to scale). O is the central spot and P is a first-order spot. Find the number of lines per mm of the grating.',
  r'$\tan\theta=\dfrac{%.2f}{%.2f}$，$\theta=%s^\circ$\\ $d=\dfrac{\lambda}{\sin\theta}=%s$ m\\ 每 mm 線數 $=\dfrac{1\times10^{-3}}{d}=%.0f$' % (y5, D5, sf(t), sci(d), N),
  r'$\tan\theta=\dfrac{%.2f}{%.2f}$, $\theta=%s^\circ$\\ $d=\dfrac{\lambda}{\sin\theta}=%s$ m\\ lines per mm $=%.0f$' % (y5, D5, sf(t), sci(d), N),
  fig=scr(('衍射光柵', 'grating'), D5, y5, lam='589 nm', Dlab='%.2f m' % D5, ylab='%.2f m' % y5))
# S6
N, lam = 650, 550e-9; d = 1e-3 / N; a, b = asind(lam / d), asind(2 * lam / d)
s(2, 3, 4, r'波長 550 nm 的光垂直射向每 mm 有 %d 條線的衍射光柵。求同一邊的第一級與第二級光束之間的夾角。' % N, r'Light of wavelength 550 nm is incident normally on a grating with %d lines per mm. Find the angle between the first- and second-order beams on the same side.' % N,
  r'$\sin\theta_1=\dfrac{\lambda}{d}=%s$，$\theta_1=%s^\circ$\\ $\sin\theta_2=\dfrac{2\lambda}{d}=%s$，$\theta_2=%s^\circ$\\ 夾角 $=%s^\circ$' % (sf(lam / d), sf(a), sf(2 * lam / d), sf(b), sf(b - a)),
  r'$\theta_1=%s^\circ$, $\theta_2=%s^\circ$\\ angle $=%s^\circ$' % (sf(a), sf(b), sf(b - a)))
# S7
f, N = 5.0e14, 2000; lam = 3.0e8 / f; d = 1e-2 / N; t = asind(3 * lam / d)
s(2, 3, 4, r'頻率為 $5.0\times10^{14}$ Hz 的光垂直射向每 cm 有 %d 條線的衍射光柵。求第三級亮點的衍射角。（光速 $=3.0\times10^{8}$ m s$^{-1}$）' % N,
  r'Light of frequency $5.0\times10^{14}$ Hz is incident normally on a grating with %d lines per cm. Find the diffraction angle of the third-order spot. (Speed of light $=3.0\times10^{8}$ m s$^{-1}$)' % N,
  r'$\lambda=\dfrac{c}{f}=%s$ m；$d=\dfrac{1\times10^{-2}}{%d}=%s$ m\\ $\sin\theta=\dfrac{3\lambda}{d}=%s$，$\theta=%s^\circ$' % (sci(lam, 2), N, sci(d, 2), sf(3 * lam / d), sf(t)),
  r'$\lambda=%s$ m; $d=%s$ m\\ $\sin\theta=\dfrac{3\lambda}{d}=%s$, $\theta=%s^\circ$' % (sci(lam, 2), sci(d, 2), sf(3 * lam / d), sf(t)))
# S8（附圖）
lam, d, D = 480e-9, 2.5e-6, 0.90; t = asind(2 * lam / d); y = D * tand(t)
s(2, 3, 4, r'波長 480 nm 的光垂直射向縫距 $2.5\ \mu$m 的衍射光柵，屏幕在光柵後 0.90 m（見下圖，不按比例）。P 是第二級亮點。求 OP。',
  r'Light of wavelength 480 nm is incident normally on a grating of spacing $2.5\ \mu$m. The screen is 0.90 m behind the grating (see figure, not to scale). P is a second-order spot. Find OP.',
  r'$\sin\theta_2=\dfrac{2(480\times10^{-9})}{2.5\times10^{-6}}=%s$，$\theta_2=%s^\circ$\\ OP $=D\tan\theta_2=0.90\tan%s^\circ=%s$ m' % (sf(2 * lam / d), sf(t), sf(t), sf(y)),
  r'$\sin\theta_2=%s$, $\theta_2=%s^\circ$\\ OP $=D\tan\theta_2=%s$ m' % (sf(2 * lam / d), sf(t), sf(y)),
  fig=scr((r'衍射光柵\\（$d=2.5\ \mu$m）', r'grating\\ ($d=2.5\ \mu$m)'), D, y, lam='480 nm', Dlab='0.90 m', ylab='?'))
# S9
s(2, 2, 3, r'波長 600 nm 的光垂直射向縫距 $2.4\ \mu$m 的衍射光柵，屏幕非常闊。求屏幕上亮點的總數。',
  r'Light of wavelength 600 nm is incident normally on a grating of spacing $2.4\ \mu$m. The screen is very wide. Find the total number of spots on the screen.',
  r'$\dfrac{d}{\lambda}=\dfrac{2.4\times10^{-6}}{600\times10^{-9}}=4$；第 4 級的 $\theta=90^\circ$，不能射到屏幕，最高級別是 3\\ 總數 $=2(3)+1=7$',
  r'$\dfrac{d}{\lambda}=4$; the 4th order is at $\theta=90^\circ$ and cannot reach the screen, so the highest order is 3\\ total $=2(3)+1=7$')
# S10
N = 250; d = 1e-3 / N; a, b = asind(2 * 400e-9 / d), asind(2 * 700e-9 / d)
s(2, 3, 4, r'白光（400 nm 至 700 nm）垂直射向每 mm 有 %d 條線的衍射光柵。求第二級光譜所佔的角度。' % N, r'White light (400 nm to 700 nm) is incident normally on a grating with %d lines per mm. Find the angular width of the second-order spectrum.' % N,
  r'$d=%s$ m\\ $\sin\theta_V=\dfrac{2(400\times10^{-9})}{d}$，$\theta_V=%s^\circ$；$\sin\theta_R=\dfrac{2(700\times10^{-9})}{d}$，$\theta_R=%s^\circ$\\ 角度 $=%s^\circ$' % (sci(d, 2), sf(a), sf(b), sf(b - a)),
  r'$d=%s$ m\\ $\theta_V=%s^\circ$, $\theta_R=%s^\circ$\\ width $=%s^\circ$' % (sci(d, 2), sf(a), sf(b), sf(b - a)))
# S11（難）
A1, A2, l1 = 47.0, 62.0, 640e-9
d = l1 / sind(A1 / 2); l2 = d * sind(A2 / 2) / 2
s(3, 3, 5, r'波長 640 nm 的激光垂直射向一塊衍射光柵，兩個第一級光束之間的夾角是 $47.0^\circ$。用另一支激光筆射向同一光柵時，兩個\textbf{第二級}光束之間的夾角是 $62.0^\circ$。求第二支激光筆的波長。',
  r'A 640 nm laser beam is incident normally on a diffraction grating; the angle between the two first-order beams is $47.0^\circ$. With another laser on the same grating, the angle between the two \textbf{second-order} beams is $62.0^\circ$. Find the wavelength of the second laser.',
  r'$\theta_1=23.5^\circ$：$d=\dfrac{640\times10^{-9}}{\sin23.5^\circ}=%s$ m\\ $\theta_2=31.0^\circ$：$2\lambda^{\prime}=d\sin31.0^\circ$\\ $\lambda^{\prime}=%s$ nm' % (sci(d), nm(l2)),
  r'$\theta_1=23.5^\circ$: $d=%s$ m\\ $\theta_2=31.0^\circ$: $2\lambda^{\prime}=d\sin31.0^\circ$\\ $\lambda^{\prime}=%s$ nm' % (sci(d), nm(l2)))
# S12（難）
lam, tmin = 520e-9, 15.0
dmax = lam / sind(tmin); dmin = 3 * lam
Nlo, Nhi = 1e-3 / dmax, 1e-3 / dmin
assert Nlo < Nhi
s(3, 3, 5, r'波長 520 nm 的光垂直射向一塊衍射光柵。要求第一級亮點的衍射角最少 $15.0^\circ$，而且屏幕上仍可看到第三級亮點。求光柵每 mm 線數的範圍。',
  r'Light of wavelength 520 nm is incident normally on a diffraction grating. The first-order diffraction angle must be at least $15.0^\circ$, and the third-order spot must still be visible. Find the range of the number of lines per mm.',
  r'$\theta_1\ge15.0^\circ$：$d\le\dfrac{520\times10^{-9}}{\sin15.0^\circ}=%s$ m，線數 $\ge%.0f$\\ 看到第三級：$d>3\lambda=1.56\times10^{-6}$ m，線數 $<%.0f$\\ 範圍：每 mm 約 %.0f 至 %.0f 條' % (sci(dmax), Nlo, Nhi, math.ceil(Nlo), math.floor(Nhi)),
  r'$\theta_1\ge15.0^\circ$: $d\le%s$ m, lines $\ge%.0f$\\ 3rd order visible: $d>3\lambda=1.56\times10^{-6}$ m, lines $<%.0f$\\ range: about %.0f to %.0f lines per mm' % (sci(dmax), Nlo, Nhi, math.ceil(Nlo), math.floor(Nhi)))

# ---------------- 自我檢查 ----------------
for q in Q:
    if q['kind'] == 'MC':
        o = q.get('opts') or q['opts_zh']
        assert len(o) == 4 and len(set(o)) == 4, o
        if 'opts_en' in q: assert len(set(q['opts_en'])) == 4
