# 題目改寫（Book 3 C2 光的折射，技巧操練 C04–C06）：把只列符號的數據／空格改成完整題目。
# 數據、答案不變。keepbody：保留原有的圖（\qf 的第二個參數），只把題目文字換成完整題目。
R = {}
QF = r'(?s)(?<=\\qf\{).*?(?=\}\{\\begin\{tikzpicture\})'   # \qf{文字}{圖} 的「文字」

# ---------- C04 細項 2：i < C、i = C、i > C（第 6–11 題）----------
MED = {'玻璃': ('glass', '1.50'), '水': ('water', '1.33'), '鑽石': ('diamond', '2.42')}
C04_2 = {6: ('玻璃', '30.0'), 7: ('玻璃', '41.8'), 8: ('玻璃', '55.0'), 9: ('水', '40.0'), 10: ('水', '60.0'), 11: ('鑽石', '20.0')}
for k, (m, i) in C04_2.items():
    me, n = MED[m]
    R['DR-C04-Q%02d' % k] = {'keepbody': True, 'strip': QF,
        'zh_pre': r'光線在%s（折射率 $n=%s$）內射向 O 點，入射角 $i=%s^\circ$。\par'
                  r'(a) 求%s的臨界角 $C$。\quad $C=$ \fillin\par'
                  r'(b) 比較入射角 $i$ 和臨界角 $C$，在空格填上「＜」、「＝」或「＞」：\quad $i$ \fillin[1.2cm] $C$\par'
                  r'(c) 在圖上畫出光線離開 O 點後的路線（包括反射光）。' % (m, n, i, m),
        'en_pre': r'A ray in %s (refractive index $n=%s$) strikes O at an angle of incidence $i=%s^\circ$.\par'
                  r'(a) Find the critical angle $C$ of %s.\quad $C=$ \fillin\par'
                  r'(b) Compare the angle of incidence $i$ with the critical angle $C$ by writing ‘$<$’, ‘$=$’ or ‘$>$’ in the blank:\quad $i$ \fillin[1.2cm] $C$\par'
                  r'(c) On the diagram, draw the path of the light after it leaves O (including any reflected ray).' % (me, n, i, me)}

# ---------- C04 細項 3：稜鏡光路（第 12–16 題）----------
C04_3 = {
    12: ('稜鏡的折射率是 1.50。光線垂直射入稜鏡底面。', '光線射到斜邊時的入射角是多少？',
         'The refractive index of the prism is 1.50. The ray enters the base of the prism normally.', 'What is the angle of incidence when the ray reaches the slanted face?'),
    13: ('稜鏡的折射率是 1.50。光線垂直射入稜鏡的斜邊。', '光線射到稜鏡另外兩個面時的入射角是多少？',
         'The refractive index of the prism is 1.50. The ray enters the hypotenuse face of the prism normally.', 'What is the angle of incidence when the ray reaches each of the other two faces?'),
    14: ('同一形狀的稜鏡，但折射率只有 1.30。光線垂直射入底面。', '光線射到斜邊時的入射角是多少？',
         'A prism of the same shape, but with a refractive index of only 1.30. The ray enters the base normally.', 'What is the angle of incidence when the ray reaches the slanted face?'),
    15: ('一塊 30°–60°–90° 稜鏡的折射率是 1.50。光線垂直射入底面。', '光線射到斜邊時的入射角是多少？',
         'A 30°–60°–90° prism has a refractive index of 1.50. The ray enters the base normally.', 'What is the angle of incidence when the ray reaches the slanted face?'),
    16: ('同一個 30°–60°–90° 稜鏡（折射率 1.50）。光線垂直射入左面。', '光線射到斜邊時的入射角是多少？',
         'The same 30°–60°–90° prism (refractive index 1.50). The ray enters the left face normally.', 'What is the angle of incidence when the ray reaches the slanted face?'),
}
for k, (z1, z2, e1, e2) in C04_3.items():
    R['DR-C04-Q%02d' % k] = {'keepbody': True, 'strip': QF,
        'zh_pre': z1 + r'\par(a) ' + z2 + r'\quad\fillin[2cm]\par(b) 求稜鏡的臨界角 $C$。\quad $C=$ \fillin[2cm]\par(c) 在圖上畫出光線之後的路線，直至光線離開稜鏡。',
        'en_pre': e1 + r'\par(a) ' + e2 + r'\quad\fillin[2cm]\par(b) Find the critical angle $C$ of the prism.\quad $C=$ \fillin[2cm]\par(c) On the diagram, draw the subsequent path of the ray until it leaves the prism.'}

# ---------- C04 細項 5：半圓玻璃塊，逐步增大 i（第 22–26 題）----------
SEMI_Z = r'光線沿半徑射向半圓玻璃塊的圓心 O，在曲面不偏折。玻璃的折射率是 1.50（臨界角 $C=41.8^\circ$）。'
SEMI_E = r'A ray travels along a radius towards the centre O of a semicircular glass block, so it is not deviated at the curved surface. The refractive index of the glass is 1.50 (critical angle $C=41.8^\circ$). '
for k, i in {22: '20.0', 23: '35.0', 24: '41.8', 25: '50.0'}.items():
    R['DR-C04-Q%02d' % k] = {'keepbody': True, 'strip': QF,
        'zh_pre': SEMI_Z + r'光線在 O 點的入射角 $i=%s^\circ$。在圖上畫出光線在 O 點之後的路線（包括反射光）。' % i,
        'en_pre': SEMI_E + r'The angle of incidence at O is $i=%s^\circ$. On the diagram, draw the path of the light after O (including any reflected ray).' % i}
R['DR-C04-Q26'] = {'keepbody': True, 'zh_pre': SEMI_Z, 'en_pre': SEMI_E}

# ---------- C05 細項 3：視深公式（英文版「Find $n$」→ 寫出名稱）----------
R['DR-C05-Q12'] = {'en': r'From directly above, a coin appears 30 cm deep in water (refractive index $n=1.33$). How deep is the coin actually?'}
R['DR-C05-Q13'] = {'en': r'A word under a 6.0 cm thick glass block appears 4.0 cm deep from directly above. Find the refractive index $n$ of the glass.'}
R['DR-C05-Q14'] = {'en': r'A fish tank is 1.2 m deep. From directly above, its bottom appears only 0.90 m deep. Find the refractive index $n$ of the water.'}
R['DR-C05-Q15'] = {'en': r"Tak Wang writes: ``Real depth 12 cm, apparent depth 9.0 cm, $n=\dfrac{9.0}{12}=0.75$.'' Find his mistake and the correct refractive index $n$."}

# ---------- C06 細項 3：代入斯涅耳定律（角一律寫明是與法線的夾角）----------
R['DR-C06-Q11'] = {'en': r'A ray travels from air into glass. The angle of incidence is $i=40^\circ$ and the angle of refraction is $r=25.4^\circ$. Find the refractive index of the glass.'}
R['DR-C06-Q12'] = {'en': r'A ray travels from air into water. The angle of incidence is $i=50^\circ$ and the angle of refraction is $r=35.2^\circ$. Find the refractive index of water.'}
R['DR-C06-Q13'] = {'zh': r'光線由水（折射率 1.33）射入玻璃。光線在水中與法線的夾角是 40°，在玻璃中與法線的夾角是 34.7°。求玻璃的折射率。',
                   'en': r'A ray travels from water (refractive index 1.33) into glass. The angle between the ray and the normal is 40° in water and 34.7° in glass. Find the refractive index of the glass.'}
R['DR-C06-Q14'] = {'zh': r'光線由玻璃射入空氣。光線在玻璃中與法線的夾角是 30°，在空氣中與法線的夾角是 48.6°。德泓寫：$n=\dfrac{\sin30^\circ}{\sin48.6^\circ}=0.67$。指出他的錯誤，並求玻璃的折射率。',
                   'en': r'A ray travels from glass into air. The angle between the ray and the normal is 30° in glass and 48.6° in air. Tak Wang writes: $n=\dfrac{\sin30^\circ}{\sin48.6^\circ}=0.67$. Point out his mistake and find the refractive index of the glass.'}
R['DR-C06-Q15'] = {'en': r'A ray in air strikes glass of refractive index 1.60 at an angle of incidence of 55°. Find the angle of refraction.'}

# ---------- C06 細項 4：sin i–sin r 圖（每題都附上數據）----------
TAB_IR = (r'{\centering\tabon\renewcommand{\arraystretch}{1.35}\setlength\tabcolsep{2mm}\begin{tabular}{|c|c|c|c|c|c|c|}\hline\thd\sffamily\bfseries $i$ & 15° & 25° & 35° & 45° & 55° & 65°\\\hline '
          r'$r$ & 10° & 16° & 22° & 28° & 33° & 37°\\\hline')
TAB_SIN = (r'$\sin i$ & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm]\\\hline '
           r'$\sin r$ & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm] & \fillin[1.1cm]\\\hline')
TAB_END = r'\end{tabular}\taboff\par}'
EXP_Z = r'德泓做實驗，量得光由空氣射入玻璃時的入射角 $i$ 和折射角 $r$（下表）。'
EXP_E = r'In an experiment, Tak Wang measures the angle of incidence $i$ and the angle of refraction $r$ for light travelling from air into glass (table below). '
R['DR-C06-Q16'] = {'keepbody': True, 'strip': r'(?s)^.*?(?=完成上表|Complete the table)',
    'zh_pre': EXP_Z + r'\par\vspace{1mm}' + TAB_IR + TAB_SIN + TAB_END,
    'en_pre': EXP_E + r'\par\vspace{1mm}' + TAB_IR + TAB_SIN + TAB_END}
R['DR-C06-Q17'] = {'keepbody': True, 'strip': r'(?s)^.*?(?=在下面的方格紙上|On the graph paper below)',
    'zh_pre': EXP_Z + r'光由空氣射入玻璃時，$\sin i=n\sin r$。\par\vspace{1mm}' + TAB_IR + TAB_END,
    'en_pre': EXP_E + r'For light travelling from air into glass, $\sin i=n\sin r$.\par\vspace{1mm}' + TAB_IR + TAB_END}
R['DR-C06-Q18'] = {'keepbody': True,
    'zh_pre': r'德泓用光由空氣射入玻璃的實驗數據（入射角 $i$：15°、25°、35°、45°、55°、65°；對應的折射角 $r$：10°、16°、22°、28°、33°、37°），'
              r'以 $\sin i$ 為縱軸、$\sin r$ 為橫軸畫圖，得到一條經過原點的直線。',
    'en_pre': r'Using data for light travelling from air into glass (angles of incidence $i$: 15°, 25°, 35°, 45°, 55°, 65°; corresponding angles of refraction $r$: 10°, 16°, 22°, 28°, 33°, 37°), '
              r'Tak Wang plots $\sin i$ on the vertical axis against $\sin r$ on the horizontal axis and obtains a straight line through the origin.'}
