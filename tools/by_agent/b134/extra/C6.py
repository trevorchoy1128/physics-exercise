# C6 運算練習：新增圖示題（數據直接標在圖上，不在文字列出）。
# EXTRA[setId] = [ {stage:{zh,en}, zh, en, ans_zh, ans_en, lines} ]
import math
EXTRA = {}

def ray(x1, y1, x2, y2, opt='thick'):
    """光線：箭咀放在中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))

def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))

def dimv(x, y1, y2, lab, pos='right'):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab)

def tikz(body):
    return r'\par\vspace{2mm}{\centering\begin{tikzpicture}[font=\small,line cap=round]' + body + r'\end{tikzpicture}\par}\vspace{1mm}'

# ---------- 雙縫干涉 ----------
def ds_setup(lam=None, a=None, D=None, dy=None, laser='激光'):
    b = r'\draw[thick] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % laser
    b += ray(1.4, 0, 2.7, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (2.05,0) {%s};' % lam
    # 雙縫板
    b += r'\draw[line width=1.3pt] (2.9,-1.5)--(2.9,-0.34) (2.9,-0.16)--(2.9,0.16) (2.9,0.34)--(2.9,1.5);'
    b += r'\node[above] at (2.9,1.5) {雙縫};'
    if a:
        b += r'\draw[gray] (2.9,0.25) -- (3.55,0.25) (2.9,-0.25) -- (3.55,-0.25);'
        b += dimv(3.45, -0.25, 0.25, '', 'right') + r'\node[right,inner sep=2pt] at (3.55,0) {%s};' % a
    # 屏幕
    b += r'\draw[line width=1.6pt] (8.6,-1.7)--(8.6,1.7); \node[above] at (8.6,1.7) {屏幕};'
    if D:
        b += dimh(2.9, 8.6, -2.15, D)
    if dy:
        # 屏幕上相鄰兩條亮紋
        b += r'\fill[gray!60] (8.75,0.42) rectangle (8.95,0.78) (8.75,-0.18) rectangle (8.95,0.18) (8.75,-0.78) rectangle (8.95,-0.42);'
        b += r'\draw[gray] (8.95,0.6) -- (9.45,0.6) (8.95,0) -- (9.45,0);'
        b += dimv(9.35, 0, 0.6, '', 'right') + r'\node[right,inner sep=2pt] at (9.45,0.3) {%s};' % dy
        b += r'\node[right,align=left,font=\footnotesize] at (9.0,-0.62) {灰色部分\\為亮紋};'
    return tikz(b)

def fringe_strip(n, sep_cm, lab, total=None):
    """屏幕上的條紋（正面看）：n 條亮紋，量第一條至最後一條中心的距離。"""
    w = 0.32
    x0 = 0.8
    b = r'\draw (0,0) rectangle (%.2f,1.0);' % (x0 * 2 + (n - 1) * sep_cm)
    for i in range(n):
        x = x0 + i * sep_cm
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (x - w / 2, x + w / 2)
    x1, x2 = x0, x0 + (n - 1) * sep_cm
    b += r'\draw[gray] (%.3f,0.92) -- (%.3f,1.45) (%.3f,0.92) -- (%.3f,1.45);' % (x1, x1, x2, x2)
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,1.35) -- (%.3f,1.35) node[midway,above,inner sep=2pt] {%s};' % (x1, x2, lab)
    b += r'\node[below,font=\footnotesize] at (%.2f,0) {屏幕上的干涉條紋（灰色部分為亮紋）};' % ((x0 * 2 + (n - 1) * sep_cm) / 2)
    return tikz(b)

SD = {'zh': '圖示題', 'en': 'Questions with diagrams'}
EXTRA['CA-雙縫干涉'] = [
 {'stage': SD, 'lines': 4,
  'zh': r'下圖顯示一個雙縫干涉實驗的裝置（不按比例）。圖中標示了所用光的波長、雙縫間距及雙縫與屏幕的距離。求屏幕上的條紋間距，答案以 mm 表示。' + ds_setup(lam='600 nm', a='0.30 mm', D='1.5 m'),
  'ans_zh': r'由圖：$\lambda=6.00\times10^{-7}\unit{m}$，$a=3.0\times10^{-4}\unit{m}$，$D=1.5\unit{m}$\par\begin{calc}\Delta y & =\dfrac{\lambda D}{a} & \\ & =\dfrac{(6.00\times10^{-7})\times1.5}{3.0\times10^{-4}} & \\ & =3.0\times10^{-3}\unit{m}=\fin{3.0\unit{mm}} & \\ \end{calc}'},
 {'stage': SD, 'lines': 5,
  'zh': r'在雙縫干涉實驗中，雙縫間距及雙縫與屏幕的距離如圖一所示。圖二顯示屏幕上的干涉條紋。求所用光的波長，答案以 nm 表示。' + ds_setup(a='0.30 mm', D='1.0 m') + r'{\centering\small 圖一\par}' + fringe_strip(5, 1.6, '8.0 mm') + r'{\centering\small 圖二\par}',
  'ans_zh': r'5 條亮紋之間有 4 個間距：$\Delta y=\dfrac{8.0}{4}=2.0\unit{mm}=2.0\times10^{-3}\unit{m}$；$a=3.0\times10^{-4}\unit{m}$\par\begin{calc}\Delta y & =\dfrac{\lambda D}{a} & \\ 2.0\times10^{-3} & =\dfrac{\lambda\times1.0}{3.0\times10^{-4}} & \\ \lambda & =6.0\times10^{-7}\unit{m}=\fin{600\unit{nm}} & \\ \end{calc}'},
 {'stage': SD, 'lines': 4,
  'zh': r'下圖顯示一個雙縫干涉實驗（不按比例）。圖中標示了光的波長、雙縫間距，以及屏幕上相鄰兩條亮紋中心之間的距離。求雙縫與屏幕的距離。' + ds_setup(lam='500 nm', a='0.40 mm', dy='1.5 mm'),
  'ans_zh': r'$\lambda=5.00\times10^{-7}\unit{m}$，$a=4.0\times10^{-4}\unit{m}$，$\Delta y=1.5\times10^{-3}\unit{m}$\par\begin{calc}\Delta y & =\dfrac{\lambda D}{a} & \\ 1.5\times10^{-3} & =\dfrac{(5.00\times10^{-7})\times D}{4.0\times10^{-4}} & \\ D & =\fin{1.2\unit{m}} & \\ \end{calc}'},
 {'stage': SD, 'lines': 5,
  'zh': r'下圖顯示一個微波雙縫干涉實驗（俯視圖，不按比例）。微波發射器 T 對準一塊有兩條狭縫的金屬板，接收器 R 沿直線 XY 移動。XY 與金屬板平行。P 和 Q 是兩個相鄰的最強訊號位置。求微波的波長，答案以 cm 表示。'
        + tikz(r'\draw[thick] (0,-0.4) rectangle (1.0,0.4); \node at (0.5,0) {T}; \draw[thick] (1.0,0.4) -- (1.5,0.6) (1.0,-0.4) -- (1.5,-0.6);'
               + ray(1.5, 0, 2.8, 0)
               + r'\draw[line width=1.6pt] (3.0,-1.6)--(3.0,-0.85) (3.0,-0.35)--(3.0,0.35) (3.0,0.85)--(3.0,1.6); \node[above] at (3.0,1.6) {金屬板};'
               + r'\draw[gray] (3.0,0.6) -- (3.75,0.6) (3.0,-0.6) -- (3.75,-0.6);' + dimv(3.65, -0.6, 0.6, '', 'right') + r'\node[right,inner sep=2pt] at (3.75,0) {15 cm};'
               + r'\draw[dashed] (8.4,-1.8) -- (8.4,1.8); \node[above] at (8.4,1.8) {X}; \node[below] at (8.4,-1.8) {Y};'
               + r'\fill (8.4,0) circle (1.6pt) node[left,inner sep=3pt] {P}; \fill (8.4,1.0) circle (1.6pt) node[left,inner sep=3pt] {Q};'
               + r'\draw[gray] (8.4,0) -- (9.0,0) (8.4,1.0) -- (9.0,1.0);' + dimv(8.9, 0, 1.0, '', 'right') + r'\node[right,inner sep=2pt] at (9.0,0.5) {40 cm};'
               + r'\draw[thick] (8.15,-1.15) rectangle (8.65,-0.75); \node[right] at (8.7,-0.95) {R};'
               + dimh(3.0, 8.4, -2.3, '2.0 m')),
  'ans_zh': r'$a=0.15\unit{m}$，$D=2.0\unit{m}$，$\Delta y=0.40\unit{m}$\par\begin{calc}\Delta y & =\dfrac{\lambda D}{a} & \\ 0.40 & =\dfrac{\lambda\times2.0}{0.15} & \\ \lambda & =0.030\unit{m}=\fin{3.0\unit{cm}} & \\ \end{calc}'},
]

# ---------- 衍射光柵 ----------
def grating(lab_g, lam=None, orders=(), theta_lab=None, both=False, between=None, lab_n=True):
    """orders: [(n, 角度°)]，畫第 n 級光束（上方；both=True 時上下都畫）。"""
    b = r'\draw[thick] (0,-0.32) rectangle (1.3,0.32); \node at (0.65,0) {激光};'
    b += ray(1.3, 0, 2.8, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (2.05,0) {%s};' % lam
    b += r'\draw[line width=1.3pt] (3.0,-2.0) -- (3.0,2.0); \node[above,align=center] at (3.0,2.0) {%s};' % lab_g
    L = 4.6
    b += ray(3.0, 0, 3.0 + L, 0, 'thick') + (r'\node[right] at (%.2f,0) {中央亮點（$n=0$）};' % (3.0 + L) if lab_n else '')
    for n, ang in orders:
        for s in ((1, -1) if both else (1,)):
            t = math.radians(ang) * s
            x2, y2 = 3.0 + L * math.cos(t), L * math.sin(t)
            b += ray(3.0, 0, x2, y2)
            if lab_n:
                b += r'\node[%s] at (%.2f,%.2f) {第 %d 級};' % ('right' if True else '', x2, y2, n)
    if theta_lab:
        n, ang = orders[0]
        b += r'\draw (4.4,0) arc (0:%.2f:1.4) node[pos=0.55,right,inner sep=2pt] {%s};' % (ang, theta_lab)
    if between:
        n, ang = orders[0]
        b += r'\draw (4.6,%.3f) arc (%.2f:%.2f:1.6);' % (-1.6 * math.sin(math.radians(ang)), -ang, ang)
        b += r'\node[right,inner sep=2pt] at (%.2f,0.62) {%s};' % (3.0 + 1.5, between)
    return tikz(b)

EXTRA['CA-衍射光柵'] = [
 {'stage': SD, 'lines': 5,
  'zh': r'激光垂直射向一塊衍射光柵，如下圖所示（不按比例）。圖中標示了激光的波長及光柵的線數。求第 1 級亮點與中央亮點所成的角 $\theta$。' + grating('衍射光柵\\\\（每 mm 400 條線）', lam='500 nm', orders=[(1, 22)], theta_lab=r'$\theta$'),
  'ans_zh': r'$d=\dfrac{1\times10^{-3}}{400}=2.5\times10^{-6}\unit{m}$，$\lambda=5.00\times10^{-7}\unit{m}$\par\begin{calc}d\sin\theta & =n\lambda & \\ (2.5\times10^{-6})\sin\theta & =1\times(5.00\times10^{-7}) & \\ \sin\theta & =0.200 & \\ \theta & =\fin{11.5^\circ} & \\ \end{calc}'},
 {'stage': SD, 'lines': 5,
  'zh': r'單色光垂直射向一塊每 mm 有 500 條線的衍射光柵。下圖顯示光柵兩邊的第 1 級光束，兩者所成的角已在圖中標示（不按比例）。求光的波長，答案以 nm 表示。' + grating('衍射光柵\\\\（每 mm 500 條線）', orders=[(1, 20)], both=True, between='40.0°'),
  'ans_zh': r'兩邊第 1 級光束相距 40.0°，所以 $\theta_1=20.0^\circ$；$d=\dfrac{1\times10^{-3}}{500}=2.0\times10^{-6}\unit{m}$\par\begin{calc}d\sin\theta & =n\lambda & \\ (2.0\times10^{-6})\sin20.0^\circ & =1\times\lambda & \\ \lambda & =6.84\times10^{-7}\unit{m}=\fin{684\unit{nm}} & \\ \end{calc}'},
 {'stage': SD, 'lines': 5,
  'zh': r'波長 600 nm 的激光垂直射向一塊衍射光柵。下圖顯示第 2 級光束與中央光束所成的角（不按比例）。求這塊光柵每 mm 有多少條線。' + grating('衍射光柵', lam='600 nm', orders=[(2, 30)], theta_lab='30.0°'),
  'ans_zh': r'$\lambda=6.00\times10^{-7}\unit{m}$，$n=2$\par\begin{calc}d\sin\theta & =n\lambda & \\ d\sin30.0^\circ & =2\times(6.00\times10^{-7}) & \\ d & =2.4\times10^{-6}\unit{m} & \\ \text{每 mm 線數} & =\dfrac{1\times10^{-3}}{2.4\times10^{-6}}=\fin{417} & \\ \end{calc}'},
 {'stage': SD, 'lines': 5,
  'zh': r'下圖顯示激光垂直射向一塊衍射光柵，光柵後方有一塊大屏幕（不按比例）。圖中標示了激光的波長及光柵的線數。屏幕上最多可以看到多少個亮點（包括中央亮點）？'
        + tikz(r'\draw[thick] (0,-0.32) rectangle (1.3,0.32); \node at (0.65,0) {激光};' + ray(1.3, 0, 2.8, 0) + r'\node[above,inner sep=3pt] at (2.05,0) {450 nm};'
               + r'\draw[line width=1.3pt] (3.0,-1.6) -- (3.0,1.6); \node[above,align=center] at (3.0,1.6) {衍射光柵\\（每 mm 600 條線）};'
               + r'\draw[line width=1.6pt] (7.4,-1.8) -- (7.4,1.8); \node[above] at (7.4,1.8) {屏幕};'),
  'ans_zh': r'$d=\dfrac{1\times10^{-3}}{600}=1.667\times10^{-6}\unit{m}$，$\lambda=4.50\times10^{-7}\unit{m}$；代入 $\theta=90^\circ$\par\begin{calc}d\sin90^\circ & =n\lambda & \\ 1.667\times10^{-6} & =n\times(4.50\times10^{-7}) & \\ n & =3.70 & \why{取 3（不可進位）}\\ \text{亮點數目} & =2\times3+1=\fin{7} & \\ \end{calc}'},
]

# ---------- 光柵屏幕距離（中英） ----------
def gscreen(lab_g, lam=None, D=None, y=None, angle=None, both=False, lab_y='P', yval=0.36, Dval=1.2, lab_g_en=None):
    sc = 5.0 / Dval  # 圖上 D 畫成 5 cm
    Y = yval * sc
    if Y > 2.6:
        sc *= 2.6 / Y; Y = 2.6
    Lx = Dval * sc
    b = r'\draw[thick] (-2.2,-0.3) rectangle (-1.0,0.3); \node at (-1.6,0) {LASER};' if False else ''
    b += ray(-1.6, 0, -0.15, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (-0.9,0) {%s};' % lam
    b += r'\draw[line width=1.3pt] (0,-2.9) -- (0,2.9); \node[above,align=center] at (0,2.9) {%s};' % lab_g
    b += r'\draw[line width=1.6pt] (%.2f,-2.9) -- (%.2f,2.9); \node[above] at (%.2f,2.9) {SCREEN};' % (Lx, Lx, Lx)
    b += r'\draw[dashed] (0,0) -- (%.2f,0);' % Lx + r'\fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {O};' % Lx
    for s in ((1, -1) if both else (1,)):
        b += ray(0, 0, Lx, s * Y) + r'\fill (%.2f,%.2f) circle (1.8pt);' % (Lx, s * Y)
    b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (Lx, Y, lab_y)
    if both:
        b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {%s};' % (Lx, -Y, r"P$^{\prime}$")
    if D:
        b += dimh(0, Lx, -3.35, D)
    if y:
        if both:
            b += r'\draw[gray] (%.2f,%.2f) -- ++(1.1,0) (%.2f,%.2f) -- ++(1.1,0);' % (Lx, Y, Lx, -Y) + dimv(Lx + 1.0, -Y, Y, '', 'right') + r'\node[right,inner sep=2pt] at (%.2f,0.55) {%s};' % (Lx + 1.1, y)
        else:
            b += r'\draw[gray] (%.2f,%.2f) -- ++(1.1,0) (%.2f,0) -- ++(1.1,0);' % (Lx, Y, Lx) + dimv(Lx + 1.0, 0, Y, '', 'right') + r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (Lx + 1.1, Y / 2, y)
    if angle:
        a = math.degrees(math.atan2(Y, Lx))
        b += r'\draw (1.3,0) arc (0:%.2f:1.3) node[pos=0.6,right,inner sep=2pt] {%s};' % (a, angle)
    return b

def gs(zhlab, enlab, **k):
    b = gscreen(zhlab, **k)
    zh = tikz(b.replace('SCREEN', '屏幕'))
    en = tikz(b.replace(zhlab, enlab).replace('SCREEN', 'screen'))
    return zh, en

SE = {'zh': '圖示題', 'en': 'Questions with diagrams'}
q1z, q1e = gs('衍射光柵\\\\（每 mm 500 條線）', 'grating\\\\(500 lines per mm)', D='1.20 m', y='0.36 m', yval=0.36, Dval=1.2)
q2z, q2e = gs('衍射光柵', 'grating', lam='600 nm', D='1.50 m', yval=0.472, Dval=1.5, lab_y='P')
q2z = q2z.replace(r'\node[above,align=center] at (0,2.9) {衍射光柵};', r'\node[above,align=center] at (0,2.9) {衍射光柵\\（$d=2.0\unit{\upmu m}$）};')
q2e = q2e.replace(r'\node[above,align=center] at (0,2.9) {grating};', r'\node[above,align=center] at (0,2.9) {grating\\($d=2.0\unit{\upmu m}$)};')
q3z, q3e = gs('衍射光柵', 'grating', lam='500 nm', D='1.00 m', y='0.80 m', both=True, yval=0.40, Dval=1.0)
q4z, q4e = gs('衍射光柵\\\\（每 mm 300 條線）', 'grating\\\\(300 lines per mm)', D='1.20 m', y='0.50 m', yval=0.50, Dval=1.2)
EXTRA['CA-光柵屏幕距離與最高級別'] = [
 {'stage': SE, 'lines': 6,
  'zh': r'下圖是一個衍射光柵實驗的俯視圖（不按比例）。單色光垂直射向光柵，O 是屏幕上的中央亮點，P 是第 1 級亮點。圖中標示了光柵的線數、光柵與屏幕的距離，以及 O 和 P 的距離。求光的波長，答案以 nm 表示。' + q1z,
  'en': r'The figure shows the top view of a diffraction grating experiment (not to scale). Monochromatic light is directed normally at the grating. O is the central bright spot on the screen and P is a first-order bright spot. The number of lines of the grating, the grating–screen distance and the distance OP are marked. Find the wavelength of the light in nm.' + q1e,
  'ans_zh': r'$d=\dfrac{1\times10^{-3}}{500}=2.0\times10^{-6}\unit{m}$\par\begin{calc}0.36 & =1.20\times\tan\theta_1 & \why{先用 tan}\\ \theta_1 & =16.70^\circ & \\ (2.0\times10^{-6})\sin16.70^\circ & =1\times\lambda & \\ \lambda & =5.75\times10^{-7}\unit{m}=\fin{575\unit{nm}} & \\ \end{calc}',
  'ans_en': r'$d=\dfrac{1\times10^{-3}}{500}=2.0\times10^{-6}\unit{m}$\par\begin{calc}0.36 & =1.20\times\tan\theta_1 & \why{use tan first}\\ \theta_1 & =16.70^\circ & \\ (2.0\times10^{-6})\sin16.70^\circ & =1\times\lambda & \\ \lambda & =5.75\times10^{-7}\unit{m}=\fin{575\unit{nm}} & \\ \end{calc}'},
 {'stage': SE, 'lines': 6,
  'zh': r'下圖是一個衍射光柵實驗的俯視圖（不按比例）。圖中標示了光的波長、光柵的縫距及光柵與屏幕的距離。O 是中央亮點，P 是第 1 級亮點。求 O 和 P 在屏幕上的距離。' + q2z,
  'en': r'The figure shows the top view of a diffraction grating experiment (not to scale). The wavelength of the light, the grating spacing and the grating–screen distance are marked. O is the central bright spot and P is a first-order bright spot. Find the distance between O and P on the screen.' + q2e,
  'ans_zh': r'$\lambda=6.00\times10^{-7}\unit{m}$，$d=2.0\times10^{-6}\unit{m}$\par\begin{calc}(2.0\times10^{-6})\sin\theta_1 & =1\times(6.00\times10^{-7}) & \why{先用 $d\sin\theta=n\lambda$}\\ \theta_1 & =17.46^\circ & \\ y_1 & =D\tan\theta_1=1.50\times\tan17.46^\circ & \\ & =\fin{0.472\unit{m}} & \\ \end{calc}',
  'ans_en': r'$\lambda=6.00\times10^{-7}\unit{m}$, $d=2.0\times10^{-6}\unit{m}$\par\begin{calc}(2.0\times10^{-6})\sin\theta_1 & =1\times(6.00\times10^{-7}) & \why{use $d\sin\theta=n\lambda$ first}\\ \theta_1 & =17.46^\circ & \\ y_1 & =D\tan\theta_1=1.50\times\tan17.46^\circ & \\ & =\fin{0.472\unit{m}} & \\ \end{calc}'},
 {'stage': SE, 'lines': 6,
  'zh': r'下圖是一個衍射光柵實驗的俯視圖（不按比例）。P 和 P$^{\prime}$ 是中央亮點 O 兩邊的第 1 級亮點。圖中標示了光的波長、光柵與屏幕的距離，以及 P 和 P$^{\prime}$ 的距離。求光柵的縫距 $d$。' + q3z,
  'en': r'The figure shows the top view of a diffraction grating experiment (not to scale). P and P$^{\prime}$ are the first-order bright spots on either side of the central spot O. The wavelength, the grating–screen distance and the distance PP$^{\prime}$ are marked. Find the grating spacing $d$.' + q3e,
  'ans_zh': r'O 至 P 的距離 $y_1=\dfrac{0.80}{2}=0.40\unit{m}$；$\lambda=5.00\times10^{-7}\unit{m}$\par\begin{calc}0.40 & =1.00\times\tan\theta_1 & \\ \theta_1 & =21.80^\circ & \\ d\sin21.80^\circ & =1\times(5.00\times10^{-7}) & \\ d & =1.35\times10^{-6}\unit{m}=\fin{1.35\unit{\upmu m}} & \\ \end{calc}',
  'ans_en': r'Distance from O to P: $y_1=\dfrac{0.80}{2}=0.40\unit{m}$; $\lambda=5.00\times10^{-7}\unit{m}$\par\begin{calc}0.40 & =1.00\times\tan\theta_1 & \\ \theta_1 & =21.80^\circ & \\ d\sin21.80^\circ & =1\times(5.00\times10^{-7}) & \\ d & =1.35\times10^{-6}\unit{m}=\fin{1.35\unit{\upmu m}} & \\ \end{calc}'},
 {'stage': SE, 'lines': 6,
  'zh': r'下圖是一個衍射光柵實驗的俯視圖（不按比例）。O 是中央亮點，P 是\textbf{第 2 級}亮點。圖中標示了光柵的線數、光柵與屏幕的距離，以及 O 和 P 的距離。求光的波長，答案以 nm 表示。' + q4z,
  'en': r'The figure shows the top view of a diffraction grating experiment (not to scale). O is the central bright spot and P is a \textbf{second-order} bright spot. The number of lines of the grating, the grating–screen distance and the distance OP are marked. Find the wavelength of the light in nm.' + q4e,
  'ans_zh': r'$d=\dfrac{1\times10^{-3}}{300}=3.33\times10^{-6}\unit{m}$，$n=2$\par\begin{calc}0.50 & =1.20\times\tan\theta_2 & \\ \theta_2 & =22.62^\circ & \\ (3.33\times10^{-6})\sin22.62^\circ & =2\times\lambda & \\ \lambda & =6.41\times10^{-7}\unit{m}=\fin{641\unit{nm}} & \\ \end{calc}',
  'ans_en': r'$d=\dfrac{1\times10^{-3}}{300}=3.33\times10^{-6}\unit{m}$, $n=2$\par\begin{calc}0.50 & =1.20\times\tan\theta_2 & \\ \theta_2 & =22.62^\circ & \\ (3.33\times10^{-6})\sin22.62^\circ & =2\times\lambda & \\ \lambda & =6.41\times10^{-7}\unit{m}=\fin{641\unit{nm}} & \\ \end{calc}'},
]
