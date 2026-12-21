# B8 拋體運動：技巧操練 B12 拋體運動分析。
# 第 6–10 題原本只有情境（要填的表在格子內，轉換時丟失）→ 寫清楚要做甚麼並附回表格；
# 「續第 n 題」的題目單獨抽出時沒有數據 → 補回該題的情境數據（數據、答案不變）。
R = {}
def z(i, zh, en):
    R[i] = {'zh': zh, 'en': en}

TZ = (r'\par\vspace{1mm}{\centering\renewcommand{\arraystretch}{1.35}\begin{tabular}{|c|c|c|}\hline'
      r' & 水平（→） & 垂直（↑）\\\hline $u$ / m\,s$^{-1}$ &  & \\\hline $a$ / m\,s$^{-2}$ &  & \\\hline $s$ / m &  & \\\hline'
      r' $t$ & \multicolumn{2}{c|}{兩個方向相同}\\\hline\end{tabular}\par}')
TE = (r'\par\vspace{1mm}{\centering\renewcommand{\arraystretch}{1.35}\begin{tabular}{|c|c|c|}\hline'
      r' & Horizontal (→) & Vertical (↑)\\\hline $u$ / m\,s$^{-1}$ &  & \\\hline $a$ / m\,s$^{-2}$ &  & \\\hline $s$ / m &  & \\\hline'
      r' $t$ & \multicolumn{2}{c|}{same for both directions}\\\hline\end{tabular}\par}')
AZ = '把已知數據分水平和垂直兩欄填入下表（水平取向右為正，垂直取向上為正，忽略空氣阻力）。未知的量寫「?」。'
AE = "Fill in the known data in the table below, in separate horizontal and vertical columns (take rightwards and upwards as positive; neglect air resistance). Write ``?'' for unknown quantities."

S6 = ('一個球在地面以 18 m s$^{-1}$、與水平成 40° 拋出，落回同一水平的地面。',
      'A ball is projected from the ground at 18 m s$^{-1}$ at 40° to the horizontal and lands on the same level ground.')
S7 = ('一塊石頭由 20 m 高的懸崖頂以 8.0 m s$^{-1}$ 水平拋出，落到崖底的地面。',
      'A stone is thrown horizontally at 8.0 m s$^{-1}$ from the top of a 20 m high cliff and lands on the ground at the foot of the cliff.')
S8 = ('德泓在 15 m 高的大廈頂以 25 m s$^{-1}$、與水平成 30° 向上拋出一個球，球落到地面。',
      'Tak Wang throws a ball upwards at 25 m s$^{-1}$ at 30° to the horizontal from the top of a 15 m high building. The ball lands on the ground.')
S9 = ('一個籃球以 10 m s$^{-1}$、與水平成 55° 拋出，入籃時籃框比拋出點高 1.2 m。',
      'A basketball is thrown at 10 m s$^{-1}$ at 55° to the horizontal. The hoop is 1.2 m above the point of release when the ball goes in.')
S10 = ('一支箭以 60 m s$^{-1}$ 水平射出，射中 30 m 外的箭靶。',
       'An arrow is shot horizontally at 60 m s$^{-1}$ and hits a target 30 m away.')
for n, S in [(6, S6), (7, S7), (8, S8), (9, S9), (10, S10)]:
    z('DR-B12-Q%02d' % n, S[0] + AZ + TZ, S[1] + ' ' + AE + TE)

S16 = ('一個球以 3.0 m s$^{-1}$ 從 1.25 m 高的桌邊水平滾出，落到地面。',
       'A ball rolls horizontally off the edge of a 1.25 m high table at 3.0 m s$^{-1}$ and lands on the floor.')
S17 = ('一架飛機在 500 m 高空以 80 m s$^{-1}$ 水平飛行時放下一個物資包。忽略空氣阻力。',
       'A plane flying horizontally at 80 m s$^{-1}$ at a height of 500 m releases a supply package. Neglect air resistance.')
S19 = ('德泓在 2.0 m 高處以 12 m s$^{-1}$ 水平拋出一個球，球落到地面。',
       'Tak Wang throws a ball horizontally at 12 m s$^{-1}$ from a height of 2.0 m. The ball lands on the ground.')

z('DR-B12-Q11', S6[0] + '求球的飛行時間和射程。', S6[1] + ' Find the time of flight and the range of the ball.')
z('DR-B12-Q12', S7[0] + '求石頭的飛行時間，以及它落地處與崖底的水平距離。',
  S7[1] + ' Find the time of flight of the stone and the horizontal distance between its landing point and the foot of the cliff.')
z('DR-B12-Q14', S8[0] + '求球的飛行時間和射程。', S8[1] + ' Find the time of flight and the range of the ball.')
z('DR-B12-Q21', S16[0] + '求球落地時的速度（大小和方向）。', S16[1] + ' Find the velocity (magnitude and direction) of the ball when it lands.')
z('DR-B12-Q22', S17[0] + '求物資包落地時的速度（大小和方向）。', S17[1] + ' Find the velocity (magnitude and direction) of the package when it lands.')
z('DR-B12-Q23', S6[0] + '求球落地時的速度（大小和方向）。', S6[1] + ' Find the velocity (magnitude and direction) of the ball when it lands.')
z('DR-B12-Q24', S8[0] + '求球落地時的速度（大小和方向）。', S8[1] + ' Find the velocity (magnitude and direction) of the ball when it lands.')
z('DR-B12-Q25', S19[0] + '求球落地時的速度（大小和方向）。', S19[1] + ' Find the velocity (magnitude and direction) of the ball when it lands.')
