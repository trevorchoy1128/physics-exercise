# 題目改寫（Book 3 C4 波的本質，技巧操練 C11–C16）：
# 原題只寫「在表內寫上…」「$\lambda$ ＝___」「縱波向右傳播。」等，題意要靠細項說明及圖。
# 這裏在題目前加上情境（是甚麼波、圖是甚麼圖、要求甚麼），原有的填充格、表格及圖全部保留（keepbody）。
# 數據、答案不變。key = 題目編號。
R = {}


def kb(qid, zh, en, strip=None):
    R[qid] = {'keepbody': True, 'zh_pre': zh, 'en_pre': en}
    if strip:
        R[qid]['strip'] = strip


TW_ZH = r'圖示為一列橫波在某一刻的位移–距離圖，箭咀表示波的傳播方向。'
TW_EN = r'The figure shows the displacement–distance graph of a transverse wave at a certain instant. The arrow shows the direction of travel of the wave.'
T0_ZH = r'圖示為一列橫波在某一刻的位移–距離圖。'
T0_EN = r'The figure shows the displacement–distance graph of a transverse wave at a certain instant.'
LW_ZH = r'圖示為一列縱波在某一刻的位移–距離圖。'
LW_EN = r'The figure shows the displacement–distance graph of a longitudinal wave at a certain instant.'

# ---------- C11 橫波粒子運動方向 ----------
for k in (1, 2, 3):
    kb('DR-C11-Q%02d' % k,
       TW_ZH + r'用「後一點」法判斷粒子 P 此刻向上還是向下運動，並完成下列填充。',
       TW_EN + r" Use the ``point behind'' method to decide whether particle P is moving up or down at this instant, and complete the following.",
       r"用「後一點」法：\\par\s*|Use the ``point behind'' method:\\par\s*")
for k in (4, 5):
    kb('DR-C11-Q%02d' % k, TW_ZH, TW_EN)
for k in range(6, 16):
    kb('DR-C11-Q%02d' % k,
       TW_ZH + r'圖中各點的粒子此刻正向上（$\uparrow$）還是向下（$\downarrow$）運動？把答案寫在表內。',
       TW_EN + r' Is the particle at each marked point moving up ($\uparrow$) or down ($\downarrow$) at this instant? Write your answers in the table.',
       r'在表內寫上各點的運動方向（\$\\uparrow\$ 或 \$\\downarrow\$）。|Write the direction of motion of each point \(\$\\uparrow\$ or \$\\downarrow\$\) in the table\.')
for k in range(16, 21):
    kb('DR-C11-Q%02d' % k, T0_ZH, T0_EN)
for k in range(21, 25):
    kb('DR-C11-Q%02d' % k,
       TW_ZH + r'圖中各點的粒子此刻正向上（$\uparrow$）、向下（$\downarrow$）運動，還是瞬間靜止？把答案寫在表內。',
       TW_EN + r' Is the particle at each marked point moving up ($\uparrow$), moving down ($\downarrow$) or momentarily at rest at this instant? Write your answers in the table.',
       r"在表內寫上各點的運動方向（\$\\uparrow\$、\$\\downarrow\$ 或「靜止」）。|Write the direction of motion of each point \(\$\\uparrow\$, \$\\downarrow\$ or ``at rest''\) in the table\.")
for k in range(26, 30):
    kb('DR-C11-Q%02d' % k, T0_ZH, T0_EN)

# ---------- C12 相位關係 ----------
for k in (1, 2, 3, 4, 6, 7, 8, 10):
    kb('DR-C12-Q%02d' % k, T0_ZH, T0_EN)
for k in range(11, 16):
    kb('DR-C12-Q%02d' % k,
       TW_ZH + r'比較粒子 P 和 Q 的振動，完成下列填充。',
       TW_EN + r' Compare the vibrations of particles P and Q and complete the following.')
kb('DR-C12-Q19', r'圖示為一列縱波在某一刻的位移–距離圖（向右為正）。',
   r'The figure shows the displacement–distance graph of a longitudinal wave at a certain instant (displacement to the right is positive).',
   r'這是縱波的位移–距離圖（向右為正）。')

# ---------- C13 縱波密部疏部 ----------
for k in range(1, 6):
    kb('DR-C13-Q%02d' % k,
       LW_ZH + r'圖中各點的粒子此刻的位移是向右（→）、向左（←），還是沒有位移？把答案寫在表內。',
       LW_EN + r' Is the displacement of the particle at each marked point to the right (→), to the left (←) or zero at this instant? Write your answers in the table.',
       r"在表內寫上各點粒子此刻的位移方向（→、← 或「沒有位移」）。|Write the displacement direction of each particle \(→, ← or ``no displacement''\)\.")
for k in range(6, 16):
    kb('DR-C13-Q%02d' % k, LW_ZH, LW_EN)

# ---------- C14 縱波粒子運動方向 ----------
DIR = {1: 'R', 2: 'L', 3: 'R', 4: 'L', 5: 'R', 6: 'R', 7: 'L', 8: 'R', 9: 'L', 10: 'R',
       11: 'R', 12: 'L', 13: 'R', 14: 'L', 15: 'R', 16: 'R', 17: 'L', 18: 'R', 19: 'L'}
ST = r'縱波向[右左]傳播。|A longitudinal wave travels to the (?:right|left)\.'
for k, d in DIR.items():
    zd, ed = ('右', 'right') if d == 'R' else ('左', 'left')
    head_z = r'一列縱波向%s傳播，圖示為它在某一刻的位移–距離圖。' % zd
    head_e = r'A longitudinal wave travels to the %s. The figure shows its displacement–distance graph at a certain instant.' % ed
    if k <= 5:
        kb('DR-C14-Q%02d' % k,
           head_z + r'先把圖當作橫波，判斷各粒子此刻向上（$\up$）、向下（$\dn$）運動，還是靜止，把答案寫在表內。',
           head_e + r' First treat the graph as a transverse wave: is each particle moving up ($\up$), moving down ($\dn$) or at rest at this instant? Write your answers in the table.', ST)
    elif k <= 10:
        kb('DR-C14-Q%02d' % k,
           head_z + r'各粒子此刻正向右、向左運動，還是靜止？把答案寫在表內。',
           head_e + r' Is each particle moving to the right, moving to the left or at rest at this instant? Write your answers in the table.', ST)
    elif k <= 15:
        kb('DR-C14-Q%02d' % k,
           r'圖中上排是介質中粒子的平衡位置，下排是一列向%s傳播的縱波在某一刻各粒子的位置。粒子 X、Y、Z 此刻正向右、向左運動，還是靜止？' % zd,
           r'In the figure, the upper row shows the equilibrium positions of the particles in a medium, and the lower row shows their positions at a certain instant when a longitudinal wave travels to the %s. Is each of particles X, Y and Z moving to the right, moving to the left or at rest at this instant?' % ed, ST)
    else:
        kb('DR-C14-Q%02d' % k, head_z + r'完成下列填充。', head_e + r' Complete the following.', ST)

# ---------- C15 分辨位移–距離圖與位移–時間圖 ----------
for k in range(1, 6):
    kb('DR-C15-Q%02d' % k,
       r'圖示為描述一列波的線圖。只看橫軸，完成下列填充。'
       r'（(c) 的選擇：甲＝某一刻所有粒子的位移；乙＝一個粒子在不同時刻的位移。）',
       r'The figure shows a graph describing a wave. Look at the horizontal axis only and complete the following. '
       r'(Choices for (c): I = the displacements of all the particles at one instant; II = the displacement of one particle at different times.)')
LAM = {6: True, 7: False, 8: True, 9: False, 10: False}
for k, lam in LAM.items():
    if lam:
        kb('DR-C15-Q%02d' % k,
           r'圖示為一列波在某一刻的位移–距離圖。從圖中讀出這列波的波長 $\lambda$ 及振幅 $A$，並寫上單位。',
           r'The figure shows the displacement–distance graph of a wave at a certain instant. Read the wavelength $\lambda$ and the amplitude $A$ of the wave from the graph, with units.')
    else:
        kb('DR-C15-Q%02d' % k,
           r'圖示為一列波上某一粒子的位移–時間圖。從圖中讀出這列波的週期 $T$ 及振幅 $A$，並寫上單位。',
           r'The figure shows the displacement–time graph of a particle on a wave. Read the period $T$ and the amplitude $A$ of the wave from the graph, with units.')
for k in range(11, 16):
    kb('DR-C15-Q%02d' % k,
       r'下面兩幅線圖描述同一列波：左圖是這列波在某一刻的位移–距離圖，右圖是波上某一粒子的位移–時間圖。',
       r'The two graphs below describe the same wave: the left one is the displacement–distance graph of the wave at a certain instant, and the right one is the displacement–time graph of a particle on the wave.')

# ---------- C16 畫一段時間後的波形 ----------
for k in range(1, 20):
    kb('DR-C16-Q%02d' % k,
       r'圖示為一列波此刻的位移–距離圖。',
       r'The figure shows the displacement–distance graph of a wave at this instant.')
kb('DR-C16-Q20', r'圖示為一列波此刻的位移–距離圖。', r'The figure shows the displacement–distance graph of a wave at this instant.')
SNAP_ZH = r'圖中實線是一列波在 $t=0$ 的位移–距離圖，虛線是同一列波在之後某一刻的位移–距離圖。'
SNAP_EN = r'In the figure, the solid curve is the displacement–distance graph of a wave at $t=0$, and the dashed curve is the displacement–distance graph of the same wave at a later instant.'
kb('DR-C16-Q21', SNAP_ZH + r'波向右傳播，週期為 0.8 s。虛線最早在甚麼時候出現？',
   SNAP_EN + r' The wave travels to the right and its period is 0.8 s. At what time does the dashed waveform first appear?',
   r'實線是 \$t=0\$ 的波形，虛線是之後的波形。波向右傳播，周期為 0\.8 s。虛線最早在甚麼時候出現？'
   r'|Solid: \$t=0\$; dashed: later\. The wave travels right, \$T=0\.8\$ s\. When does the dashed curve first appear\?')
kb('DR-C16-Q22', SNAP_ZH + r'波向\textbf{左}傳播，週期為 0.8 s。虛線最早在甚麼時候出現？',
   SNAP_EN + r' The wave travels to the \textbf{left} and its period is 0.8 s. At what time does the dashed waveform first appear?',
   r'同上圖，但波\\textbf\{向左\}傳播，周期為 0\.8 s。虛線最早在甚麼時候出現？'
   r'|Same graph, but the wave travels \\textbf\{left\}, \$T=0\.8\$ s\. When does the dashed curve first appear\?')
kb('DR-C16-Q23', SNAP_ZH + r'虛線是實線平移了半個波長的結果，波的週期為 0.4 s。(a) 虛線最早在甚麼時候出現？(b) 能否由兩條曲線判斷波的傳播方向？',
   SNAP_EN + r' The dashed curve is the solid curve shifted by half a wavelength, and the period of the wave is 0.4 s. (a) At what time does the dashed waveform first appear? (b) Can the direction of travel of the wave be found from the two curves?',
   r'虛線是實線平移了半個波長。周期為 0\.4 s。\(a\) 虛線最早在甚麼時候出現？\(b\) 能否由兩幅圖判斷波的傳播方向？'
   r'|Dashed = solid shifted \$\\frac\{\\lambda\}\{2\}\$; \$T=0\.4\$ s\. \(a\) When does the dashed curve first appear\? \(b\) Can the direction of travel be found\?')
kb('DR-C16-Q24', SNAP_ZH + r'波的週期為 0.2 s，由實線變成虛線用了 0.15 s。判斷波的傳播方向，並說明。',
   SNAP_EN + r' The period of the wave is 0.2 s, and it takes 0.15 s for the waveform to change from the solid curve to the dashed curve. Find the direction of travel of the wave and explain.',
   r'周期為 0\.2 s。由實線變成虛線用了 0\.15 s。判斷波的傳播方向，並說明。'
   r'|\$T=0\.2\$ s\. It takes 0\.15 s to change from solid to dashed\. Find the direction of travel and explain\.')
kb('DR-C16-Q25', SNAP_ZH + r'波向右傳播，週期為 0.4 s。寫出由實線變成虛線所需的所有可能時間（用 $n=0,1,2,\ldots$ 表示），並寫出在 0.5 s 至 1.0 s 之間的可能時間。',
   SNAP_EN + r' The wave travels to the right and its period is 0.4 s. Write down all the possible times for the waveform to change from the solid curve to the dashed curve (in terms of $n=0,1,2,\ldots$), and the possible times between 0.5 s and 1.0 s.',
   r'波向右傳播，周期為 0\.4 s。寫出所有可能由實線變成虛線所需的時間（用 \$n=0,1,2,\\ldots\$ 表示），並寫出 0\.5 s 至 1\.0 s 之間的可能時間。'
   r'|The wave travels right, \$T=0\.4\$ s\. Write all possible times to change from solid to dashed \(use \$n=0,1,2,\\ldots\$\) and those between 0\.5 s and 1\.0 s\.')
