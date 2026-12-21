# 題目改寫（C7 聲音）：技巧操練 C25 示波器讀數、C26 按要求畫新波形、C27 聲波位移圖與氣壓圖（中英）。
# key = 題目編號；keepbody：保留原有填充格及圖，只在前面加完整題目（strip 去掉原本只有符號或沒有情境的句子）。
R = {}
OZ = '下圖顯示示波器屏幕上的一個聲音訊號'
OE = 'The figure shows a sound signal on a CRO screen'


def kb(i, zh, en, strip=None):
    R[i] = {'keepbody': True, 'zh_pre': zh, 'en_pre': en}
    if strip:
        R[i]['strip'] = strip


# ---------- C25 示波器讀數 ----------
for k in range(1, 6):
    kb('DR-C25-Q%02d' % k,
       OZ + '。數一數：(a) 一個完整的波（由一個波峰到下一個波峰）在屏幕上佔多少格？(b) 振幅（由中線到波峰）佔多少格？',
       OE + '. Count (a) the number of divisions taken up by one complete wave (from one crest to the next crest) and (b) the number of divisions for the amplitude (from the centre line to a crest).')
for k, tb in {6: '5', 7: '2', 8: '0.1', 9: '10'}.items():
    kb('DR-C25-Q%02d' % k,
       OZ + '，時基為 %s ms／格（橫向每一格代表 %s ms）。求訊號的周期 $T$，答案以 s 表示。' % (tb, tb),
       OE + '. The time base is %s ms/div (each horizontal division represents %s ms). Find the period $T$ of the signal in s.' % (tb, tb),
       r'求周期。|Find the period\.')
kb('DR-C25-Q10', OZ + '，時基為 1 ms／格（橫向每一格代表 1 ms）。', OE + '. The time base is 1 ms/div (each horizontal division represents 1 ms).')
for k, tb in {11: '5', 12: '0.5', 13: '0.2', 14: '2'}.items():
    kb('DR-C25-Q%02d' % k,
       OZ + '，時基為 %s ms／格（橫向每一格代表 %s ms）。求訊號的頻率 $f$。' % (tb, tb),
       OE + '. The time base is %s ms/div (each horizontal division represents %s ms). Find the frequency $f$ of the signal.' % (tb, tb),
       r'求頻率。|Find the frequency\.')
for k, (g, u) in {16: ('2', 'V'), 17: ('0.5', 'V'), 18: ('20', 'mV')}.items():
    kb('DR-C25-Q%02d' % k,
       OZ + '，Y 增益為 %s %s／格（直向每一格代表 %s %s）。求訊號的振幅。' % (g, u, g, u),
       OE + '. The Y-gain is %s %s/div (each vertical division represents %s %s). Find the amplitude of the signal.' % (g, u, g, u),
       r'求振幅。|Find the amplitude\.')
kb('DR-C25-Q19', OZ + '，Y 增益為 1 V／格（直向每一格代表 1 V）。', OE + '. The Y-gain is 1 V/div (each vertical division represents 1 V).')
kb('DR-C25-Q20', OZ + '，時基為 2 ms／格，Y 增益為 5 mV／格。求訊號的周期、頻率和振幅。',
   OE + '. The time base is 2 ms/div and the Y-gain is 5 mV/div. Find the period, frequency and amplitude of the signal.',
   r'求周期、頻率和振幅。|Find the period, frequency and amplitude\.')
for k in (21, 22, 23):
    kb('DR-C25-Q%02d' % k,
       '兩個聲音訊號 X 和 Y 用相同的時基和 Y 增益顯示在示波器屏幕上（見下圖）。哪一個聲音的音調較高？哪一個較響？各說明原因。',
       'Two sound signals X and Y are displayed on a CRO screen with the same time base and Y-gain (see the figure). Which sound has the higher pitch? Which is louder? Give a reason for each.')

# ---------- C26 按要求畫新波形（第 1–20 題）----------
C26Z = {1: '響度增加，振幅變為原來的 1.5 倍。', 2: '振幅加倍。', 3: '聲音變輕，振幅減半。', 4: '振幅變為原來的 3 倍。',
        5: '示波器的 Y 增益為 0.2 V／格。聲音的振幅由 0.6 V 增至 0.8 V。',
        6: '頻率加倍，響度不變。', 7: '頻率減半，響度不變。', 8: '頻率變為原來的 2.5 倍，響度不變。',
        9: '示波器的時基為 1.25 ms／格。聲音的頻率由 200 Hz 增至 400 Hz，響度不變。',
        10: '示波器的時基為 0.5 ms／格。聲音的頻率由 500 Hz 減至 250 Hz，響度不變。',
        11: '振幅加倍，同時頻率減半。', 12: '頻率加倍，同時振幅減半。', 13: '頻率變為原來的 2.5 倍，振幅變為原來的 1.5 倍。',
        14: '頻率及振幅都變為原來的 1.5 倍。', 15: '頻率減半，同時振幅減半。',
        16: '聲音不變，但把示波器的時基由 1 ms／格改為 2 ms／格。', 17: '聲音不變，但把示波器的時基由 2 ms／格改為 1 ms／格。',
        18: '聲音不變，但把示波器的 Y 增益由 1 V／格改為 2 V／格。', 19: '聲音不變，但把示波器的 Y 增益由 0.5 V／格改為 0.25 V／格。',
        20: '聲音不變，但把示波器的時基由 1 ms／格改為 0.5 ms／格，同時把 Y 增益由 2 V／格改為 1 V／格。'}
C26E = {1: 'The loudness increases: the amplitude becomes 1.5 times the original.', 2: 'The amplitude is doubled.',
        3: 'The sound becomes softer: the amplitude is halved.', 4: 'The amplitude becomes 3 times the original.',
        5: 'The Y-gain of the CRO is 0.2 V/div. The amplitude of the sound increases from 0.6 V to 0.8 V.',
        6: 'The frequency is doubled; the loudness is unchanged.', 7: 'The frequency is halved; the loudness is unchanged.',
        8: 'The frequency becomes 2.5 times the original; the loudness is unchanged.',
        9: 'The time base of the CRO is 1.25 ms/div. The frequency of the sound rises from 200 Hz to 400 Hz; the loudness is unchanged.',
        10: 'The time base of the CRO is 0.5 ms/div. The frequency of the sound falls from 500 Hz to 250 Hz; the loudness is unchanged.',
        11: 'The amplitude is doubled and, at the same time, the frequency is halved.',
        12: 'The frequency is doubled and, at the same time, the amplitude is halved.',
        13: 'The frequency becomes 2.5 times and the amplitude 1.5 times the original.',
        14: 'Both the frequency and the amplitude become 1.5 times the original.',
        15: 'The frequency is halved and, at the same time, the amplitude is halved.',
        16: 'The sound is unchanged, but the time base of the CRO is changed from 1 ms/div to 2 ms/div.',
        17: 'The sound is unchanged, but the time base of the CRO is changed from 2 ms/div to 1 ms/div.',
        18: 'The sound is unchanged, but the Y-gain of the CRO is changed from 1 V/div to 2 V/div.',
        19: 'The sound is unchanged, but the Y-gain of the CRO is changed from 0.5 V/div to 0.25 V/div.',
        20: 'The sound is unchanged, but the time base of the CRO is changed from 1 ms/div to 0.5 ms/div and the Y-gain from 2 V/div to 1 V/div.'}
for k in range(1, 21):
    if k <= 5:
        az, ae = '頻率不變，示波器的設定也不變。', ' The frequency and the CRO settings are unchanged.'
    elif k <= 15:
        az, ae = '示波器的設定不變。', ' The CRO settings are unchanged.'
    else:
        az, ae = '', ''
    kb('DR-C26-Q%02d' % k,
       '示波器屏幕上顯示一個聲音訊號（如下圖）。' + C26Z[k] + az + '在同一格上畫出' + ('屏幕上' if k > 15 else '') + '新的波形。',
       'A sound signal is displayed on a CRO screen (see the figure). ' + C26E[k] + ae + ' Draw the new waveform ' + ('seen on the screen ' if k > 15 else '') + 'on the same grid.',
       r'(?s)^.*?(在同一格上畫出新的波形。|Draw the new waveform on the same grid\.)')

# ---------- C27 聲波位移圖與氣壓圖 ----------
DZ = '下圖是一列聲波在某一刻的位移–距離圖：橫軸是空氣粒子平衡位置的距離，縱軸是粒子的位移（圖上註明正方向）。'
DE = 'The figure is the displacement–distance graph of a sound wave at an instant: the horizontal axis is the distance (equilibrium positions of the air particles) and the vertical axis is the displacement of the particles (the positive direction is marked on the graph). '
for k in range(1, 6):
    kb('DR-C27-Q%02d' % k, DZ + '圖中哪些點是密部的中心？哪些點是疏部的中心？',
       DE + 'Which points are centres of compression? Which are centres of rarefaction?')
for k in (6, 7, 9):
    kb('DR-C27-Q%02d' % k, DZ + '寫出圖中氣壓最高、氣壓最低及氣壓等於大氣壓的點。',
       DE + 'State the points where the air pressure is the highest, the lowest and equal to atmospheric pressure.')
kb('DR-C27-Q08', DZ, DE.strip())
for k in range(11, 16):
    kb('DR-C27-Q%02d' % k,
       '下圖上方是一列聲波在某一刻的位移–距離圖（位移向右為正）。先在位移圖上標出密部的中心 C 和疏部的中心 R，再在下方的軸上畫出同一刻的氣壓–距離圖（密部氣壓最高，疏部氣壓最低）。',
       'The upper graph is the displacement–distance graph of a sound wave at an instant (displacement to the right is positive). First mark the centres of compression C and of rarefaction R on it, then sketch the pressure–distance graph at the same instant on the axes below (highest pressure at compressions, lowest at rarefactions).')
kb('DR-C27-Q10', '下圖顯示聲波經過時，一排空氣粒子在某一刻的位置。',
   'The figure shows the positions of a row of air particles at an instant as a sound wave passes. State the points where the air pressure is the highest and the lowest.')
