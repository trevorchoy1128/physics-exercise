# B10 萬有引力：技巧操練 B14 萬有引力及衛星。
# 原練習把 G、M、R 放在卷首，單獨抽題時學生不知要代入甚麼 → 每題寫出所需數據；
# 「第 n 題」「同步衛星的周期」等依賴前題的題目補回數據。數據、答案不變。
R = {}
def z(i, zh, en):
    R[i] = {'zh': zh, 'en': en}

RZ, RE = r'地球半徑 $R=6.37\times10^{6}\unit{m}$', r'the radius of the Earth $R=6.37\times10^{6}\unit{m}$'
GZ, GE = r'萬有引力常數 $G=6.67\times10^{-11}\unit{N\,m^2\,kg^{-2}}$', r'the gravitational constant $G=6.67\times10^{-11}\unit{N\,m^2\,kg^{-2}}$'
MZ, ME = r'地球質量 $M=5.97\times10^{24}\unit{kg}$', r'the mass of the Earth $M=5.97\times10^{24}\unit{kg}$'
gZ, gE = r'地面的重力場強度 $g=9.81\unit{N\,kg^{-1}}$', r'the gravitational field strength at the Earth\'s surface $g=9.81\unit{N\,kg^{-1}}$'
def given(*xs):
    zh = '已知' + '、'.join(x[0] for x in xs) + '。'
    en = 'Given ' + (', '.join(x[1] for x in xs[:-1]) + ' and ' + xs[-1][1] if len(xs) > 1 else xs[0][1]) + '.'
    return zh, en
GMR = given((GZ, GE), (MZ, ME), (RZ, RE))
GM = given((GZ, GE), (MZ, ME))

z('DR-B14-Q01', r'國際太空站在離地面 400 km 的高度繞地球運行。' + given((RZ, RE))[0] + r'求太空站與地心的距離 $r$（以 m 表示）。',
  r'The International Space Station orbits the Earth 400 km above the ground. ' + given((RZ, RE))[1] + r' Find its distance $r$ from the Earth\'s centre (in m).')
z('DR-B14-Q02', r'一顆導航衛星在離地面 20 200 km 的高度繞地球運行。' + given((RZ, RE))[0] + r'求衛星與地心的距離 $r$（以 m 表示）。',
  r'A navigation satellite orbits the Earth 20 200 km above the ground. ' + given((RZ, RE))[1] + r' Find its distance $r$ from the Earth\'s centre (in m).')
z('DR-B14-Q03', r'兩個鉛球的質量各為 5.0 kg、半徑各為 0.10 m，兩球表面相距 0.30 m。' + given((GZ, GE))[0] + '求兩球之間的引力。',
  r'Two lead spheres each have mass 5.0 kg and radius 0.10 m. Their surfaces are 0.30 m apart. ' + given((GZ, GE))[1] + ' Find the gravitational force between them.')
z('DR-B14-Q04', r'一顆衛星離地面的高度等於地球半徑 $R$。德泓說：「衛星的高度等於地球半徑，所以 $r=R$。」寫出衛星與地心的正確距離 $r$（以 $R$ 表示）。',
  r'A satellite is at a height above the ground equal to the Earth\'s radius $R$. Tak Wang says, ``The satellite\'s height equals the Earth\'s radius, so $r=R$.\'\' Write down the correct distance $r$ between the satellite and the Earth\'s centre, in terms of $R$.')
z('DR-B14-Q05', r'質量 500 kg 的衛星在離地面 400 km 的高度繞地球運行。' + GMR[0] + '求衛星所受的地球引力。',
  r'A 500 kg satellite orbits the Earth 400 km above the ground. ' + GMR[1] + ' Find the Earth\'s gravitational force on it.')
z('DR-B14-Q11', r'人造衛星繞地球作勻速圓周運動，由地球引力提供向心力。推導衛星速率 $v$ 的式子（以 $G$、$M$ 和軌道半徑 $r$ 表示），並求國際太空站（離地面 400 km）的速率。' + GMR[0],
  r'An artificial satellite moves in uniform circular motion around the Earth, with the Earth\'s gravitational force providing the centripetal force. Derive an expression for its speed $v$ in terms of $G$, $M$ and the orbital radius $r$, and find the speed of the International Space Station (400 km above the ground). ' + GMR[1])
z('DR-B14-Q12', r'國際太空站在離地面 400 km 的軌道上以 7670 m s$^{-1}$ 的速率繞地球運行。' + given((RZ, RE))[0] + '求太空站繞地球一圈的周期。',
  r'The International Space Station orbits the Earth 400 km above the ground at a speed of 7670 m s$^{-1}$. ' + given((RZ, RE))[1] + ' Find the period of its orbit.')
z('DR-B14-Q13', r'衛星 P 和國際太空站都繞地球作勻速圓周運動，衛星 P 的軌道半徑是國際太空站軌道半徑的 2 倍。衛星 P 的速率是國際太空站的多少倍？',
  r'Satellite P and the International Space Station both move in uniform circular motion around the Earth. The orbital radius of P is twice that of the International Space Station. How many times the speed of the International Space Station is the speed of P?')
z('DR-B14-Q15', r'月球繞地球作勻速圓周運動，與地心相距 $3.84\times10^{8}$ m。' + GM[0] + '求月球繞地球的周期（以日表示）。',
  r'The Moon moves in uniform circular motion around the Earth at $3.84\times10^{8}$ m from the Earth\'s centre. ' + GM[1] + ' Find the period of the Moon\'s orbit (in days).')
z('DR-B14-Q16', r'同步衛星繞地球的周期與地球自轉周期相同，即 24 小時。這個周期是多少秒？',
  r'The period of a geostationary satellite equals the Earth\'s period of rotation, i.e. 24 hours. Find this period in seconds.')
z('DR-B14-Q17', r'同步衛星繞地球的周期是 24 小時。' + GM[0] + r'求同步衛星的軌道半徑 $r$。',
  r'A geostationary satellite orbits the Earth with a period of 24 hours. ' + GM[1] + r' Find its orbital radius $r$.')
z('DR-B14-Q18', r'同步衛星繞地球的周期是 24 小時。' + GMR[0] + r'求同步衛星離地面的高度 $h$。',
  r'A geostationary satellite orbits the Earth with a period of 24 hours. ' + GMR[1] + r' Find its height $h$ above the ground.')
z('DR-B14-Q19', r'同步衛星繞地球的周期是 24 小時，軌道半徑是 $4.22\times10^{7}$ m。求同步衛星的速率。',
  r'A geostationary satellite orbits the Earth with a period of 24 hours and an orbital radius of $4.22\times10^{7}$ m. Find its speed.')
z('DR-B14-Q21', gZ.join(['已知', '。']) + r'求離地面 $0.5R$ 處的重力場強度，其中 $R$ 是地球半徑。',
  'Given ' + gE + r'. Find the gravitational field strength at a height $0.5R$ above the ground, where $R$ is the radius of the Earth.')
z('DR-B14-Q22', r'國際太空站在離地面 400 km 的高度繞地球運行。' + GMR[0] + '求太空站所在處的重力場強度。',
  r'The International Space Station orbits the Earth 400 km above the ground. ' + GMR[1] + ' Find the gravitational field strength at the position of the station.')
z('DR-B14-Q24', r'地面的重力場強度是 $9.81\unit{N\,kg^{-1}}$，$R$ 是地球半徑。德泓說：「$g\propto\dfrac{1}{h^2}$，所以離地面 $2R$ 處的 $g$ 是地面的 $\dfrac{1}{4}$。」指出他的錯處，並求離地面 $2R$ 處正確的 $g$。',
  r'The gravitational field strength at the Earth\'s surface is $9.81\unit{N\,kg^{-1}}$ and $R$ is the radius of the Earth. Tak Wang says, ``$g\propto\dfrac{1}{h^2}$, so $g$ at a height $2R$ above the ground is $\dfrac{1}{4}$ of that at the surface.\'\' Point out his mistake and find the correct $g$ at a height $2R$.')
z('DR-B14-Q25', r'地面的重力場強度是 $9.81\unit{N\,kg^{-1}}$，$R$ 是地球半徑。離地面 $3R$ 處的重力場強度是多少？\mcsq',
  r'The gravitational field strength at the Earth\'s surface is $9.81\unit{N\,kg^{-1}}$ and $R$ is the radius of the Earth. What is the gravitational field strength at a height $3R$ above the ground?\mcsq')

# raw string 內的 \' 只為了引號：還原為普通撇號（避免 LaTeX 當作重音符號）
for _k, _v in R.items():
    for _l in ('zh', 'en'):
        if _v.get(_l):
            _v[_l] = _v[_l].replace("\\'", "'")
