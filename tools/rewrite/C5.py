# 題目改寫（C5 波的現象和駐波）：技巧操練 C17–C22（中英）。
# keepbody：保留原有填充格及圖，在前面加情境／完整問句；strip 去掉原本只列數據的句子。
R = {}


def kb(i, zh, en, strip=None):
    R[i] = {'keepbody': True, 'zh_pre': zh, 'en_pre': en}
    if strip:
        R[i]['strip'] = strip


def z(i, zh, en):
    R[i] = {'zh': zh, 'en': en}


# ---------- C17 水波反射及折射：引用其他題號的題目改為獨立題目 ----------
z('DR-C17-Q23', r'波以 $40^\circ$ 由深水斜射入一條淺水帶（淺水波長是深水的 0.6 倍），再回到深水。波離開淺水帶回到深水後，前進方向怎樣？',
  r'Waves travel at $40^\circ$ from deep water into a strip of shallow water (wavelength 0.6 times that in deep water) and then return to deep water. After the waves leave the shallow strip and return to deep water, what is their direction of travel?')
z('DR-C17-Q25', r'直線水波正射入一條淺水帶，然後回到深水。比較三個區域（深水、淺水帶、之後的深水）的頻率、波速和波長。',
  r'Straight water waves enter a strip of shallow water normally and then return to deep water. Compare the frequency, wave speed and wavelength in the three regions (deep water, the shallow strip and the deep water after it).')

# ---------- C18 衍射作圖 ----------
GZ = '下圖顯示直線水波射向一塊有缺口的障礙物。'
GE = 'The figure shows straight water waves approaching a barrier with a gap. '
for k in (1, 2, 3, 6, 7):
    kb('DR-C18-Q%02d' % k, GZ, GE.strip())
z('DR-C18-Q05', r'直線水波通過障礙物上的缺口。情況一：缺口闊度約為波長的 4 倍；情況二：缺口闊度與波長相若。哪一個情況的衍射較明顯？解釋。',
  r'Straight water waves pass through a gap in a barrier. Case 1: the gap width is about 4 times the wavelength. Case 2: the gap width is similar to the wavelength. In which case is diffraction more obvious? Explain.')

# ---------- C19 腹線節線作圖 ----------
IZ = r'下圖顯示兩個同相波源 $S_1$、$S_2$ 在某一刻發出的水波（實線是波峰，虛線是波谷）。'
IE = r'The figure shows the water waves produced by two sources $S_1$ and $S_2$ in phase at an instant (solid lines: crests; dashed lines: troughs). '
for k in range(1, 16):
    kb('DR-C19-Q%02d' % k, IZ, IE.strip())
AZ = r'下圖顯示兩個波源 $S_1$、$S_2$ 在某一刻發出的水波（實線是波峰，虛線是波谷）。'
AE = r'The figure shows the water waves produced by two sources $S_1$ and $S_2$ at an instant (solid lines: crests; dashed lines: troughs).'
for k in (16, 17, 18, 20):
    kb('DR-C19-Q%02d' % k, AZ, AE)

# ---------- C20 建設性與相消干涉 ----------
for k, lam in {1: '3', 2: '2', 3: '4', 4: '2.5', 5: '1.2'}.items():
    kb('DR-C20-Q%02d' % k,
       r'兩個波源 S$_1$ 和 S$_2$ 發出波長 $\lambda=%s\unit{cm}$ 的波，下圖標出 P 點與兩個波源的距離。求 P 點的程差（以 cm 表示），並寫成 $\lambda$ 的倍數。' % lam,
       r'Two sources S$_1$ and S$_2$ emit waves of wavelength $\lambda=%s\unit{cm}$. The figure shows the distances of point P from the two sources. Find the path difference at P (in cm) and write it as a multiple of $\lambda$.' % lam,
       r'波長 \$\\lambda=[\d.]+\\unit\{cm\}\$。求 P 點的程差，並寫成 \$\\lambda\$ 的倍數。|Wavelength \$\\lambda=[\d.]+\\unit\{cm\}\$\. Find the path difference at P and write it as a multiple of \$\\lambda\$\.')
kb('DR-C20-Q06', r'兩個波源 S$_1$ 和 S$_2$ 發出的波在 P 點相遇。', r'Waves from two sources S$_1$ and S$_2$ meet at point P.')
for k, (ph, pd) in {7: ('同相', '2\\lambda'), 9: ('同相', '0'), 12: ('反相', '2\\lambda'), 13: ('反相', '0.5\\lambda'), 14: ('反相', '0')}.items():
    phe = 'in phase' if ph == '同相' else 'in antiphase'
    kb('DR-C20-Q%02d' % k,
       r'兩個%s波源發出的波在 P 點相遇，P 點的程差為 $%s$。P 點是建設性干涉還是相消干涉？' % (ph, pd),
       r'Waves from two sources %s meet at P, where the path difference is $%s$. Is there constructive or destructive interference at P?' % (phe, pd),
       r'兩個波源[同反]相。P 點的程差 \$=[^$]*\$。|The two sources are in (?:anti)?phase\. The path difference at P \$=[^$]*\$\.')
for k, (ph, lam) in {8: ('同相', '4'), 10: ('同相', '2.8'), 11: ('同相', '1.5'), 15: ('反相', '4'), 16: ('反相', '3')}.items():
    phe = 'in phase' if ph == '同相' else 'in antiphase'
    kb('DR-C20-Q%02d' % k,
       r'兩個%s波源 S$_1$ 和 S$_2$ 發出波長 $\lambda=%s\unit{cm}$ 的波，下圖標出 P 點與兩個波源的距離。把 P 點的程差寫成 $\lambda$ 的倍數，並判斷 P 點是建設性干涉還是相消干涉。' % (ph, lam),
       r'Two sources S$_1$ and S$_2$ %s emit waves of wavelength $\lambda=%s\unit{cm}$. The figure shows the distances of point P from the two sources. Write the path difference at P as a multiple of $\lambda$, and state whether there is constructive or destructive interference at P.' % (phe, lam),
       r'兩個波源[同反]相，波長 \$\\lambda=[\d.]+\\unit\{cm\}\$。|The two sources are in (?:anti)?phase; wavelength \$\\lambda=[\d.]+\\unit\{cm\}\$\.')
z('DR-C20-Q23', r'兩個同相揚聲器 S$_1$ 和 S$_2$ 發出 500 Hz 的聲音，聲速為 340 m s$^{-1}$。德泓站在 Q 點，S$_1$Q ＝ 6.02 m，S$_2$Q ＝ 5.68 m。他聽到響聲還是靜音？',
  r'Two loudspeakers S$_1$ and S$_2$ in phase emit 500 Hz sound; the speed of sound is 340 m s$^{-1}$. Tak Wang stands at Q, where S$_1$Q $=$ 6.02 m and S$_2$Q $=$ 5.68 m. Does he hear a loud or a quiet sound?')
kb('DR-C20-Q25', '兩個揚聲器原本同相發出同一頻率的聲音。', 'Two loudspeakers originally emit sound of the same frequency in phase.')

# ---------- C21 駐波作圖 ----------
for k in (6, 7, 8, 9):
    kb('DR-C21-Q%02d' % k, '下圖顯示一條兩端固定的弦上形成的駐波。', 'The figure shows a stationary wave formed on a string fixed at both ends.')
for k in (16, 17, 18, 19):
    kb('DR-C21-Q%02d' % k, '下圖顯示一條弦上形成的駐波，圖中的字母代表弦上的粒子。',
       'The figure shows a stationary wave formed on a string; the letters mark particles on the string.')

# ---------- C22 駐波粒子運動 ----------
for k in (1, 2, 3):
    kb('DR-C22-Q%02d' % k, '下圖顯示一條弦上的駐波。', 'The figure shows a stationary wave on a string.')
kb('DR-C22-Q04', '下圖顯示某一刻一條弦上駐波的形狀。', 'The figure shows the shape of a stationary wave on a string at an instant.')
for k in range(6, 11):
    kb('DR-C22-Q%02d' % k, r'一條弦上形成駐波，振動的周期為 $T$。', r'A stationary wave is formed on a string; the period of vibration is $T$.')
