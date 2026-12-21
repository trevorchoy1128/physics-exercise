# B9 圓周運動：技巧操練 B13 向心力來源。「同一汽車／同一石子」的題目單獨抽出時沒有數據 → 補回數據（答案不變）。
R = {}
def z(i, zh, en):
    R[i] = {'zh': zh, 'en': en}

z('DR-B13-Q12', r'質量 1200 kg 的汽車在水平路面上沿半徑 40 m 的彎道轉彎，路面最多只能提供 6000 N 的摩擦力。求汽車可安全轉彎的最高速率。',
  r'A car of mass 1200 kg travels round a bend of radius 40 m on a level road, where the road can provide a maximum friction of 6000 N. Find the maximum speed at which the car can turn safely.')
ST = ('0.50 kg 的石子用 0.80 m 長的繩在垂直面上作圓周運動。', 'A 0.50 kg stone on a 0.80 m string moves in a vertical circle. ')
z('DR-B13-Q17', ST[0] + r'石子在最高點的速率為 3.5 m s$^{-1}$，求此時繩的張力。',
  ST[1] + r'Its speed at the highest point is 3.5 m s$^{-1}$. Find the tension in the string at that point.')
z('DR-B13-Q18', ST[0] + '石子要剛好通過最高點（繩不鬆弛），它在最高點的最低速率是多少？',
  ST[1] + 'What is the minimum speed of the stone at the highest point for it to just pass that point (with the string just taut)?')
