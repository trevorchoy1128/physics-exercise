# B4 力的合成與分解：技巧操練 B08。
# 斜面角、作圖題各力的大小和方向原本只在圖中，作圖題（第 12–16 題）更只有題號和圖；
# 改寫成完整題目，圖保留。數據及答案不變。
R = {}
STEM = r'(?<=\\qf\{).*?(?=\\answerlines)'   # 去掉 \qf 內原有的題幹，保留答題線及右邊的圖
G = r'（取 $g=9.81\unit{m\,s^{-2}}$）'
GE = r' (Take $g=9.81\unit{m\,s^{-2}}$.)'


def kb(i, zh, en, strip=STEM):
    R[i] = {'keepbody': True, 'zh_pre': zh, 'en_pre': en}
    if strip:
        R[i]['strip'] = strip


# ---------- 細項 2：斜面上分解重量 ----------
W2 = ('求木塊重量 (a) 沿斜面的分量；(b) 垂直於斜面的分量。',
      'Find the component of the weight of the block (a) along the incline; (b) perpendicular to the incline.')
kb('DR-B08-Q07', r'一個質量為 2.0 kg 的木塊放在與水平成 $30^\circ$ 的斜面上。' + W2[0] + G,
   r'A block of mass 2.0 kg rests on an incline at $30^\circ$ to the horizontal. ' + W2[1] + GE)
kb('DR-B08-Q08', r'一個質量為 5.0 kg 的木塊放在與水平成 $20^\circ$ 的斜面上。' + W2[0] + G,
   r'A block of mass 5.0 kg rests on an incline at $20^\circ$ to the horizontal. ' + W2[1] + GE)
kb('DR-B08-Q09', r'一個質量為 10 kg 的木塊放在與水平成 $45^\circ$ 的斜面上。' + W2[0] + G,
   r'A block of mass 10 kg rests on an incline at $45^\circ$ to the horizontal. ' + W2[1] + GE)
kb('DR-B08-Q10', r'一個重 60 N 的木塊放在與水平成 $15^\circ$ 的斜面上。' + W2[0],
   r'A block of weight 60 N rests on an incline at $15^\circ$ to the horizontal. ' + W2[1])
kb('DR-B08-Q11', r'一個重 40 N 的木塊放在斜面上，斜面與\textbf{豎直}邊的夾角為 $60^\circ$（注意：不是與水平所成的角）。' + W2[0],
   r'A block of weight 40 N rests on an incline. The angle between the incline and the \textbf{vertical} side is $60^\circ$ (note: this is not the angle to the horizontal). ' + W2[1])

# ---------- 細項 3：作圖求合力（原本只有題號和圖）----------
DZ = '用作圖法（按比例畫圖，首尾相接或平行四邊形）求這兩個力的合力的大小和方向。方向以合力與向右方向所成的角表示（由向右方向逆時針量度）。'
DE = 'By scale drawing (tip-to-tail or parallelogram), find the magnitude and direction of the resultant of the two forces. Give the direction as the angle between the resultant and the rightward direction (measured anticlockwise from the rightward direction).'
kb('DR-B08-Q12', '兩個力作用於同一點：一個 3 N 的力向右，一個 4 N 的力向上，如圖所示（比例：1 格 ＝ 1 N）。' + DZ,
   'Two forces act at the same point: a 3 N force to the right and a 4 N force upwards, as shown (scale: 1 square = 1 N). ' + DE, strip=None)
kb('DR-B08-Q13', r'兩個力作用於同一點：一個 6 N 的力向右，一個 8 N 的力指向右上方，與向右方向成 $60^\circ$，如圖所示（比例：1 格 ＝ 1 N）。' + DZ,
   r'Two forces act at the same point: a 6 N force to the right and an 8 N force pointing up to the right at $60^\circ$ to the rightward direction, as shown (scale: 1 square = 1 N). ' + DE, strip=None)
kb('DR-B08-Q14', r'兩個力作用於同一點：一個 4 N 的力向右，一個 3 N 的力指向左上方，與向右方向成 $120^\circ$，如圖所示（比例：1 格 ＝ 1 N）。' + DZ,
   r'Two forces act at the same point: a 4 N force to the right and a 3 N force pointing up to the left at $120^\circ$ to the rightward direction, as shown (scale: 1 square = 1 N). ' + DE, strip=None)
kb('DR-B08-Q15', '兩個力作用於同一點：一個 30 N 的力向上，一個 40 N 的力向左，如圖所示（比例：1 格 ＝ 10 N）。' + DZ,
   'Two forces act at the same point: a 30 N force upwards and a 40 N force to the left, as shown (scale: 1 square = 10 N). ' + DE, strip=None)
kb('DR-B08-Q16', r'兩個力作用於同一點：一個 40 N 的力向右，一個 30 N 的力指向右上方，與向右方向成 $50^\circ$，如圖所示（比例：1 格 ＝ 10 N）。' + DZ,
   r'Two forces act at the same point: a 40 N force to the right and a 30 N force pointing up to the right at $50^\circ$ to the rightward direction, as shown (scale: 1 square = 10 N). ' + DE, strip=None)

# ---------- 細項 4：三力平衡（斜面角、兩個已知力的方向原本只在圖中）----------
kb('DR-B08-Q19', r'一個重 30 N 的木塊靜止在與水平成 $30^\circ$ 的光滑斜面上，由一個沿斜面向上的力 $F$ 拉住。求 (a) $F$；(b) 斜面對木塊的法向力 $R$。',
   r'A block of weight 30 N is held at rest on a smooth incline at $30^\circ$ to the horizontal by a force $F$ acting up the incline. Find (a) $F$; (b) the normal reaction $R$ on the block from the incline.')
kb('DR-B08-Q21', '三個力作用在同一點上，令該點保持平衡。其中兩個力是 6 N 向右和 8 N 向上，如圖所示。求第三個力的大小和方向。',
   'Three forces act on a point and keep it in equilibrium. Two of the forces are 6 N to the right and 8 N upwards, as shown. Find the magnitude and direction of the third force.')
