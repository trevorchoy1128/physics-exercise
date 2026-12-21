# B2 直線運動：技巧操練 B03 運動線圖的看圖題只寫「求加速度。」等，補上情境（圖是甚麼線圖），題目及圖保持不變。
R = {}
def pre(i, zh, en):
    R[i] = {'keepbody': True, 'zh_pre': zh, 'en_pre': en}

ST = ('一個物體沿直線運動，下圖是它的位移–時間（$s$–$t$）圖。',
      'An object moves along a straight line. Its displacement–time ($s$–$t$) graph is shown below.')
VT = ('一個物體沿直線運動，下圖是它的速度–時間（$v$–$t$）圖。',
      'An object moves along a straight line. Its velocity–time ($v$–$t$) graph is shown below.')
for n in (1, 2, 4, 5):
    pre('DR-B03-Q%02d' % n, *ST)
for n in range(6, 16):
    pre('DR-B03-Q%02d' % n, *VT)
