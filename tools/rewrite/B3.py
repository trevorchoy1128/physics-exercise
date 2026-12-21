# B3 力和運動：技巧操練 B07 F=ma 列方程。
# 原題把質量寫成「(2.0 kg)」標籤、斜面角及各物體質量只在圖中標示、g 只在答案頁註明；
# 改寫成完整題目（情境＋每個量的名稱＋所求），圖保留。數據及答案不變。（B06 隔離體圖的題目已寫清楚，不用改。）
R = {}
STEM = r'(?<=\\qf\{).*?(?=\\answerlines)'   # 去掉 \qf 內原有的題幹，保留答題線及右邊的圖
G = r'（取 $g=9.81\unit{m\,s^{-2}}$）'
GE = r' (Take $g=9.81\unit{m\,s^{-2}}$.)'


def kb(i, zh, en):
    R[i] = {'keepbody': True, 'strip': STEM, 'zh_pre': zh, 'en_pre': en}


# ---------- 細項 1：單一物體 ----------
kb('DR-B07-Q01', '一個質量為 2.0 kg 的木塊放在粗糙水平地面上，受 10 N 向右的水平推力，木塊所受的摩擦力為 4.0 N。求木塊的加速度。',
   'A block of mass 2.0 kg on rough horizontal ground is pushed to the right by a horizontal force of 10 N. The friction on the block is 4.0 N. Find the acceleration of the block.')
kb('DR-B07-Q02', '一輛質量為 5.0 kg 的手推車被一條水平的繩向右拉，繩的張力為 30 N，手推車所受的摩擦力為 12 N。求手推車的加速度。',
   'A trolley of mass 5.0 kg is pulled to the right by a horizontal string. The tension in the string is 30 N and the friction on the trolley is 12 N. Find the acceleration of the trolley.')
kb('DR-B07-Q03', '一輛質量為 1200 kg 的汽車在水平路面上行駛，驅動力為 3000 N，阻力為 600 N。求汽車的加速度。',
   'A car of mass 1200 kg moves on a horizontal road. The driving force is 3000 N and the resistive force is 600 N. Find the acceleration of the car.')
kb('DR-B07-Q04', '一個質量為 4.0 kg 的木塊在粗糙水平地面上向右滑行，沒有推力，水平方向只受 6.0 N 的摩擦力。求木塊加速度的大小和方向。',
   'A block of mass 4.0 kg slides to the right on rough horizontal ground with no pushing force. The only horizontal force on it is a friction of 6.0 N. Find the magnitude and direction of the acceleration of the block.')
kb('DR-B07-Q05', r'一個質量為 3.0 kg 的木塊受水平推力 $F$ 作用，在粗糙水平地面上以 2.0 m s$^{-2}$ 向右加速，木塊所受的摩擦力為 5.0 N。求推力 $F$。',
   r'A block of mass 3.0 kg on rough horizontal ground is acted on by a horizontal pushing force $F$ and accelerates to the right at 2.0 m s$^{-2}$. The friction on the block is 5.0 N. Find the pushing force $F$.')

# ---------- 細項 2：升降機視重（補上 g）----------
LZ = '質量為 60 kg 的德泓站在升降機內的磅上。'
LE = 'Tak Wang, of mass 60 kg, stands on a scale in a lift. '
kb('DR-B07-Q06', LZ + r'升降機由靜止開始以 1.5 m s$^{-2}$ 向上加速。求磅的讀數 $R$。' + G,
   LE + r'The lift starts from rest and accelerates upwards at 1.5 m s$^{-2}$. Find the scale reading $R$.' + GE)
kb('DR-B07-Q07', LZ + r'升降機以 2.0 m s$^{-2}$ 向下加速。求磅的讀數 $R$。' + G,
   LE + r'The lift accelerates downwards at 2.0 m s$^{-2}$. Find the scale reading $R$.' + GE)
kb('DR-B07-Q08', LZ + r'升降機以等速向上運動。求磅的讀數 $R$。' + G,
   LE + r'The lift moves upwards at constant velocity. Find the scale reading $R$.' + GE)
kb('DR-B07-Q09', LZ + r'升降機向上運動，但以 1.2 m s$^{-2}$ 減速。求磅的讀數 $R$。' + G,
   LE + r'The lift moves upwards but decelerates at 1.2 m s$^{-2}$. Find the scale reading $R$.' + GE)
kb('DR-B07-Q10', LZ + r'磅的讀數是 700 N。求升降機加速度的大小和方向。' + G,
   LE + r'The scale reads 700 N. Find the magnitude and direction of the acceleration of the lift.' + GE)

# ---------- 細項 3：斜面（斜面角原本只在圖中）----------
kb('DR-B07-Q11', r'一個質量為 2.0 kg 的木塊由靜止沿光滑斜面滑下，斜面與水平成 $30^\circ$。求木塊的加速度。' + G,
   r'A block of mass 2.0 kg slides from rest down a smooth incline at $30^\circ$ to the horizontal. Find the acceleration of the block.' + GE)
kb('DR-B07-Q12', r'一個質量為 5.0 kg 的木塊由靜止沿光滑斜面滑下，斜面與水平成 $20^\circ$。求木塊的加速度。' + G,
   r'A block of mass 5.0 kg slides from rest down a smooth incline at $20^\circ$ to the horizontal. Find the acceleration of the block.' + GE)
kb('DR-B07-Q13', r'一個質量為 4.0 kg 的木塊沿粗糙斜面向下滑，斜面與水平成 $30^\circ$，木塊所受的摩擦力為 8.0 N。求木塊的加速度。' + G,
   r'A block of mass 4.0 kg slides down a rough incline at $30^\circ$ to the horizontal. The friction on the block is 8.0 N. Find the acceleration of the block.' + GE)
kb('DR-B07-Q14', r'一條與斜面平行的繩把一個質量為 3.0 kg 的木塊沿光滑斜面向上拉，斜面與水平成 $25^\circ$，繩的張力為 20 N。求木塊的加速度。' + G,
   r'A string parallel to the incline pulls a block of mass 3.0 kg up a smooth incline at $25^\circ$ to the horizontal. The tension in the string is 20 N. Find the acceleration of the block.' + GE)
kb('DR-B07-Q15', r'一個質量為 2.0 kg 的木塊被推出後，沿粗糙斜面向上滑行（已沒有推力），斜面與水平成 $35^\circ$，木塊所受的摩擦力為 4.0 N。求木塊加速度的大小和方向。' + G,
   r'A block of mass 2.0 kg is given a push and then slides up a rough incline at $35^\circ$ to the horizontal (there is no pushing force any more). The friction on the block is 4.0 N. Find the magnitude and direction of the acceleration of the block.' + GE)

# ---------- 細項 4：連接體（各物體質量原本只在圖中）----------
kb('DR-B07-Q16', '木塊 A（2.0 kg）和木塊 B（3.0 kg）並排放在光滑水平地面上，德泓用 15 N 的水平力向右推 A，A 推着 B 一起加速。求 (a) 兩木塊的加速度；(b) A 推 B 的力。',
   'Block A (2.0 kg) and block B (3.0 kg) are side by side on smooth horizontal ground. Tak Wang pushes A to the right with a horizontal force of 15 N, and A pushes B so that they accelerate together. Find (a) the acceleration of the blocks; (b) the force exerted by A on B.')
kb('DR-B07-Q17', '在光滑水平地面上，木塊 A（4.0 kg）用一條水平的繩拉着木塊 B（2.0 kg）。一個 24 N 向右的水平拉力作用在 A 上。求 (a) 兩木塊的加速度；(b) 繩的張力。',
   'On smooth horizontal ground, block A (4.0 kg) pulls block B (2.0 kg) by a horizontal string. A horizontal pulling force of 24 N to the right acts on A. Find (a) the acceleration of the blocks; (b) the tension in the string.')
kb('DR-B07-Q18', '一個質量為 5000 kg 的火車頭拉着一卡質量為 3000 kg 的車廂，火車頭的驅動力為 12 000 N。不計阻力。求 (a) 火車的加速度；(b) 火車頭與車廂連接處的張力。',
   'A locomotive of mass 5000 kg pulls a carriage of mass 3000 kg. The driving force on the locomotive is 12 000 N. Ignore resistive forces. Find (a) the acceleration of the train; (b) the tension in the coupling between the locomotive and the carriage.')
kb('DR-B07-Q19', '在粗糙水平地面上，木塊 A（3.0 kg）用一條水平的繩拉着木塊 B（2.0 kg）。一個 30 N 向右的水平拉力作用在 A 上，A 和 B 各受 2.0 N 的摩擦力。求 (a) 兩木塊的加速度；(b) 繩的張力。',
   'On rough horizontal ground, block A (3.0 kg) pulls block B (2.0 kg) by a horizontal string. A horizontal pulling force of 30 N to the right acts on A, and A and B each experience a friction of 2.0 N. Find (a) the acceleration of the blocks; (b) the tension in the string.')
kb('DR-B07-Q20', '在光滑水平地面上，木塊 A（3.0 kg）、B（2.0 kg）和 C（1.0 kg）用水平的繩連成一列。一個 18 N 向右的水平拉力作用在 A 上。求 (a) 三個木塊的加速度；(b) A、B 之間的繩的張力及 B、C 之間的繩的張力。',
   'On smooth horizontal ground, blocks A (3.0 kg), B (2.0 kg) and C (1.0 kg) are joined in a row by horizontal strings. A horizontal pulling force of 18 N to the right acts on A. Find (a) the acceleration of the blocks; (b) the tension in the string between A and B, and the tension in the string between B and C.')

# ---------- 細項 5：滑輪（質量原本只在圖中，補上 g）----------
kb('DR-B07-Q21', '木塊 A（3.0 kg）放在光滑水平桌面上，用一條輕繩經過光滑滑輪連着懸掛的物體 B（2.0 kg）。由靜止放手。求 (a) A 和 B 的加速度；(b) 繩的張力。' + G,
   'Block A (3.0 kg) is on a smooth horizontal table and is joined by a light string over a smooth pulley to a hanging mass B (2.0 kg). They are released from rest. Find (a) the acceleration of A and B; (b) the tension in the string.' + GE)
kb('DR-B07-Q22', '質量為 3.0 kg 和 5.0 kg 的兩個物體用一條輕繩跨過光滑滑輪懸掛，由靜止放手。求 (a) 兩物體的加速度；(b) 繩的張力。' + G,
   'Two masses of 3.0 kg and 5.0 kg hang from a light string over a smooth pulley and are released from rest. Find (a) the acceleration of the masses; (b) the tension in the string.' + GE)
kb('DR-B07-Q23', '木塊 A（4.0 kg）放在粗糙水平桌面上，所受的摩擦力為 4.0 N，A 用一條輕繩經過光滑滑輪連着懸掛的物體 B（1.0 kg）。由靜止放手。求 (a) A 和 B 的加速度；(b) 繩的張力。' + G,
   'Block A (4.0 kg) is on a rough horizontal table; the friction on it is 4.0 N. A is joined by a light string over a smooth pulley to a hanging mass B (1.0 kg). They are released from rest. Find (a) the acceleration of A and B; (b) the tension in the string.' + GE)
kb('DR-B07-Q24', '質量為 2.0 kg 和 2.5 kg 的兩個物體用一條輕繩跨過光滑滑輪懸掛，由靜止放手。求 (a) 兩物體的加速度；(b) 繩的張力。' + G,
   'Two masses of 2.0 kg and 2.5 kg hang from a light string over a smooth pulley and are released from rest. Find (a) the acceleration of the masses; (b) the tension in the string.' + GE)
kb('DR-B07-Q25', '質量為 6.0 kg 和 4.0 kg 的兩個物體用一條輕繩跨過光滑滑輪懸掛，由靜止放手。(a) 哪一個物體向下移動？(b) 求兩物體的加速度及繩的張力。' + G,
   'Two masses of 6.0 kg and 4.0 kg hang from a light string over a smooth pulley and are released from rest. (a) Which mass moves down? (b) Find the acceleration of the masses and the tension in the string.' + GE)
