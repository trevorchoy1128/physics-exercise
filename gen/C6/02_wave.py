import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
TOPICS = {'wave': {'zh': '光的波動本質及干涉條件', 'en': 'Wave nature of light and conditions for interference'}}
c = 3.0e8


def sci(x, sf=2):
    e = math.floor(math.log10(abs(x)))
    m = round(x / 10 ** e, sf - 1)
    if abs(m) >= 10:
        m /= 10; e += 1
    return ('%.*f' % (sf - 1, m)) + r'\times10^{%d}' % e


def g(x, sf=3):
    return '%.*g' % (sf, x)


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def T(body):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + body + r'\end{tikzpicture}'


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ---------------- 數據 ----------------
l5 = 650 / 1.33                      # 紅激光入水 (nm)
v6 = c / 1.50; f6 = c / 600e-9       # 玻璃
n10 = 600 / 450; v10 = c / n10       # 液體
v2 = c / 1.33; l2 = 520 / 1.33       # SQ2 綠光入水


# ---------------- 圖 ----------------
def ds_fig(lang):
    zh = lang == 'zh'
    L = (['燈', '濾色片', '單縫', '雙縫', '屏幕'] if zh else ['lamp', 'colour\\\\filter', 'single\\\\slit', 'double\\\\slit', 'screen'])
    from figlib import bulb
    b = bulb(0, 0, scale=1.0)
    b += ray(0.5, 0, 1.45, 0)
    b += r'\draw[line width=0.5pt] (0.47,0.2) -- (0.8,0.42) (0.47,-0.2) -- (0.8,-0.42);'
    b += r'\fill[gray!45] (1.5,-0.7) rectangle (1.62,0.7); \draw (1.5,-0.7) rectangle (1.62,0.7);'
    b += ray(1.66, 0, 2.85, 0)
    b += r'\draw[line width=1.3pt] (3.0,-1.3) -- (3.0,-0.08) (3.0,0.08) -- (3.0,1.3);'
    b += r'\draw[line width=1.3pt] (4.9,-1.3) -- (4.9,-0.42) (4.9,-0.26) -- (4.9,0.26) (4.9,0.42) -- (4.9,1.3);'
    b += ray(3.0, 0, 4.85, 0.34, 'thin') + ray(3.0, 0, 4.85, -0.34, 'thin')
    b += r'\draw[line width=1.6pt] (8.6,-1.5) -- (8.6,1.5);'
    for y in (-1.0, -0.5, 0, 0.5, 1.0):
        b += r'\fill[gray!60] (8.7,%.2f) rectangle (8.85,%.2f);' % (y - 0.12, y + 0.12)
    for x, t in zip((0, 1.56, 3.0, 4.9, 8.6), L):
        b += r'\node[above,align=center,font=\footnotesize] at (%.2f,1.45) {%s};' % (x, t)
    return T(b)


def water_fig(lang):
    zh = lang == 'zh'
    b = r'\fill[gray!15] (-2.6,-2.2) rectangle (2.6,0); \draw[thick] (-2.6,0) -- (2.6,0);'
    b += r'\draw[dashed] (0,2.0) -- (0,-2.2);'
    b += ray(-1.6, 1.9, 0, 0) + ray(0, 0, 0.95, -2.0)
    b += r'\node[right] at (1.4,0.5) {%s}; \node[right] at (1.4,-0.5) {%s};' % (('空氣', '水') if zh else ('air', 'water'))
    b += r'\node[left,align=right,font=\footnotesize] at (-1.6,1.9) {%s};' % ('綠光\\\\（空氣中波長 520 nm）' if zh else 'green light\\\\(wavelength 520 nm in air)')
    return T(b)


Q = [
 # ================= MC =================
 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'以下哪一種現象最能證明光是一種波？',
  'en': r'Which of the following phenomena best shows that light is a wave?',
  'opts_zh': ['光的反射', '光的干涉', '光沿直線傳播而形成影子', '光能在真空中傳播'],
  'opts_en': ['reflection of light', 'interference of light', 'light travelling in straight lines and forming shadows', 'light travelling through a vacuum'],
  'answer': 'B',
  'why_zh': r'干涉（及衍射）是波獨有的現象：兩列波疊加後產生加強和相消，形成亮紋和暗紋。反射和直線傳播也可以用粒子解釋；能在真空中傳播並不能顯示光是波。',
  'why_en': r'Interference (and diffraction) are characteristic of waves: two waves superpose to give reinforcement and cancellation, forming bright and dark fringes. Reflection and rectilinear propagation can also be explained by particles; travelling through a vacuum does not show that light is a wave.'},

 {'kind': 'MC', 'diff': 1, 'topic': 'wave',
  'zh': r'兩個光源要成為相干光源，必須符合以下哪項條件？',
  'en': r'Which of the following conditions must two light sources satisfy to be coherent sources?',
  'opts_zh': ['振幅相同及頻率相同', '振幅相同及相位差恆定', '頻率相同及相位差恆定', '波長相同及速率相同'],
  'opts_en': ['same amplitude and same frequency', 'same amplitude and constant phase difference', 'same frequency and constant phase difference', 'same wavelength and same speed'],
  'answer': 'C',
  'why_zh': r'相干光源須有相同頻率，且相位差保持恆定。振幅不一定要相同（振幅不同只會令暗紋不完全黑）；D 只是同頻率的另一種說法，缺少「相位差恆定」。',
  'why_en': r'Coherent sources must have the same frequency and a constant phase difference. The amplitudes need not be equal (unequal amplitudes only make the dark fringes not completely dark); D only restates the same frequency and misses the constant phase difference.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'兩盞相同的鈉燈並排放置，照向同一塊屏幕。屏幕上\textbf{看不到}干涉條紋，主要原因是',
  'en': r'Two identical sodium lamps are placed side by side and shine on the same screen. \textbf{No} interference fringes are seen on the screen. The main reason is that',
  'opts_zh': ['兩盞燈發出的光不相干，相位差不斷隨機改變。', '光的速率太快，眼睛來不及看見條紋。', '兩盞燈發出的光頻率不同。', '光是橫波，橫波不能產生干涉。'],
  'opts_en': ['the light from the two lamps is not coherent; the phase difference keeps changing randomly.', 'light travels too fast for the eye to see the fringes.', 'the light from the two lamps has different frequencies.', 'light is a transverse wave, and transverse waves cannot interfere.'],
  'answer': 'A',
  'why_zh': r'兩盞獨立的燈各自隨機發光，相位差不恆定，干涉圖樣不斷快速改變，平均起來只見均勻照明。C：鈉燈主要發出相同頻率的黃光，問題不在頻率；B、D 都是錯誤概念（橫波也能干涉，例如水波）。',
  'why_en': r'Two independent lamps emit light randomly, so the phase difference is not constant; any interference pattern changes very rapidly and averages out to uniform illumination. C: sodium lamps emit yellow light of essentially the same frequency, so frequency is not the problem; B and D are misconceptions (transverse waves such as water waves can interfere).'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'一束單色光由空氣射進水中。光的頻率、速率和波長有何改變？',
  'en': r'A beam of monochromatic light passes from air into water. How do its frequency, speed and wavelength change?',
  'opts_zh': ['頻率不變，速率增加，波長增加', '頻率減小，速率減小，波長不變', '頻率減小，速率不變，波長減小', '頻率不變，速率減小，波長減小'],
  'opts_en': ['frequency unchanged, speed increases, wavelength increases', 'frequency decreases, speed decreases, wavelength unchanged', 'frequency decreases, speed unchanged, wavelength decreases', 'frequency unchanged, speed decreases, wavelength decreases'],
  'answer': 'D',
  'why_zh': r'頻率由光源決定，進入另一介質時不變。水的折射率較大，$v=\dfrac{c}{n}$ 減小；由 $v=f\lambda$，$f$ 不變，所以 $\lambda$ 也減小。A 把速率變化弄反；B、C 誤以為頻率會改變。',
  'why_en': r'The frequency is fixed by the source and does not change in a new medium. Water has a larger refractive index, so $v=\dfrac{c}{n}$ decreases; by $v=f\lambda$ with $f$ unchanged, $\lambda$ decreases too. A reverses the speed change; B and C wrongly assume the frequency changes.'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave', '_chk': g(l5) + ' nm',
  'zh': r'紅色激光在空氣中的波長是 650 nm。激光射進折射率為 1.33 的水中。光在水中的波長是多少？',
  'en': r'Red laser light has a wavelength of 650 nm in air. The light enters water of refractive index 1.33. What is the wavelength of the light in water?',
  'opts': ['367 nm', g(l5) + ' nm', '650 nm', '865 nm'], 'answer': 'B',
  'why_zh': r'$f$ 不變，$v$ 變為 $\dfrac{c}{n}$，所以 $\lambda_{\text{水}}=\dfrac{\lambda_{\text{空氣}}}{n}=\dfrac{650}{1.33}=%s$ nm。A 除了兩次 $n$；C 誤以為波長不變；D 誤乘 $n$。' % g(l5),
  'why_en': r'$f$ is unchanged and $v$ becomes $\dfrac{c}{n}$, so $\lambda_{\text{water}}=\dfrac{\lambda_{\text{air}}}{n}=\dfrac{650}{1.33}=%s$ nm. A divides by $n$ twice; C assumes the wavelength is unchanged; D wrongly multiplies by $n$.' % g(l5)},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'在空氣中波長為 600 nm 的單色光射進折射率為 1.50 的玻璃。光在玻璃中的速率和頻率是多少？',
  'en': r'Monochromatic light of wavelength 600 nm in air enters glass of refractive index 1.50. What are the speed and frequency of the light in the glass?',
  'opts_zh': ['速率 $4.5\\times10^{8}$ m s$^{-1}$，頻率 $5.0\\times10^{14}$ Hz', '速率 $3.0\\times10^{8}$ m s$^{-1}$，頻率 $5.0\\times10^{14}$ Hz', '速率 $' + sci(v6) + '$ m s$^{-1}$，頻率 $3.3\\times10^{14}$ Hz', '速率 $' + sci(v6) + '$ m s$^{-1}$，頻率 $' + sci(f6) + '$ Hz'],
  'opts_en': ['speed $4.5\\times10^{8}$ m s$^{-1}$, frequency $5.0\\times10^{14}$ Hz', 'speed $3.0\\times10^{8}$ m s$^{-1}$, frequency $5.0\\times10^{14}$ Hz', 'speed $' + sci(v6) + '$ m s$^{-1}$, frequency $3.3\\times10^{14}$ Hz', 'speed $' + sci(v6) + '$ m s$^{-1}$, frequency $' + sci(f6) + '$ Hz'],
  'answer': 'D',
  'why_zh': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.50}=%s$ m s$^{-1}$；頻率不變：$f=\dfrac{c}{\lambda_{\text{空氣}}}=\dfrac{3.0\times10^{8}}{600\times10^{-9}}=%s$ Hz。A 誤用 $v=nc$；B 誤以為速率不變；C 用玻璃中的速率除以空氣中的波長。' % (sci(v6), sci(f6)),
  'why_en': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.50}=%s$ m s$^{-1}$; the frequency is unchanged: $f=\dfrac{c}{\lambda_{\text{air}}}=\dfrac{3.0\times10^{8}}{600\times10^{-9}}=%s$ Hz. A wrongly uses $v=nc$; B assumes the speed is unchanged; C divides the speed in glass by the wavelength in air.' % (sci(v6), sci(f6))},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave',
  'zh': r'在楊氏雙縫實驗中，用一盞燈作光源時，要在雙縫前放一道單縫。以下哪些陳述是正確的？\par (1) 單縫作為單一的光源，使到達兩道狹縫的光是相干的。\par (2) 單縫的作用是把白光變成單色光。\par (3) 若改用激光作光源，可以不用單縫。',
  'en': r"In Young's double-slit experiment using a lamp as the light source, a single slit is placed in front of the double slit. Which of the following statements is/are correct?\par (1) The single slit acts as a single source, so that the light reaching the two slits is coherent.\par (2) The single slit turns white light into monochromatic light.\par (3) If a laser is used as the source instead, the single slit is not needed.",
  'opts_zh': ['只有 (1)', '只有 (2)', '只有 (1) 和 (3)', '只有 (2) 和 (3)'],
  'opts_en': ['(1) only', '(2) only', '(1) and (3) only', '(2) and (3) only'],
  'answer': 'C',
  'why_zh': r'(1) 正確：由單縫衍射出來的光同時到達兩道狹縫，兩者成為相干光源。(2) 錯誤：令光變成單色的是濾色片，不是單縫。(3) 正確：激光本身是相干的單色光，可直接照射雙縫。',
  'why_en': r'(1) Correct: light diffracted from the single slit reaches both slits, making them coherent sources. (2) Incorrect: it is a colour filter, not the single slit, that makes the light monochromatic. (3) Correct: laser light is already coherent and monochromatic, so it can illuminate the double slit directly.'},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave',
  'zh': r'以下哪些觀察結果支持「光是一種\textbf{電磁波}」？\par (1) 光在真空中以 $3.0\times10^{8}$ m s$^{-1}$ 傳播，與無線電波等其他電磁波相同。\par (2) 光可以被平面鏡反射。\par (3) 光通過窄縫後會發生衍射。',
  'en': r'Which of the following observations support(s) the idea that light is an \textbf{electromagnetic wave}?\par (1) Light travels at $3.0\times10^{8}$ m s$^{-1}$ in a vacuum, the same as radio waves and other electromagnetic waves.\par (2) Light can be reflected by a plane mirror.\par (3) Light diffracts after passing through a narrow slit.',
  'opts_zh': ['只有 (1)', '只有 (3)', '只有 (1) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) only', '(3) only', '(1) and (3) only', '(1), (2) and (3)'],
  'answer': 'A',
  'why_zh': r'(1) 光在真空中的速率與其他電磁波完全相同，支持光是電磁波。(3) 衍射只證明光是一種波，聲波等機械波也會衍射，不能顯示光是\textbf{電磁}波。(2) 反射連粒子也可以解釋。所以只有 (1)；選 C 是混淆了「波」與「電磁波」。',
  'why_en': r'(1) Light has exactly the same speed in a vacuum as other electromagnetic waves, supporting that it is an electromagnetic wave. (3) Diffraction only shows that light is a wave; mechanical waves such as sound also diffract, so it does not show light is an \textbf{electromagnetic} wave. (2) Reflection can be explained even by particles. So (1) only; choosing C confuses "wave" with "electromagnetic wave".'},

 {'kind': 'MC', 'diff': 2, 'topic': 'wave',
  'zh': r'站在門外的人能聽到房內的說話聲，卻看不到房內的人。這是因為',
  'en': r'A person standing outside a doorway can hear people talking inside the room but cannot see them. This is because',
  'opts_zh': ['光的速率比聲音的快得多。', '光的波長遠小於門口的闊度，衍射不明顯；聲波的波長與門口闊度相若，衍射明顯。', '光是橫波，不能發生衍射。', '光的波長遠大於門口的闊度，所以不能通過門口。'],
  'opts_en': ['light travels much faster than sound.', 'the wavelength of light is much smaller than the width of the doorway, so diffraction is not noticeable; sound waves have wavelengths comparable to the doorway width, so they diffract noticeably.', 'light is a transverse wave and cannot diffract.', 'the wavelength of light is much larger than the width of the doorway, so it cannot pass through.'],
  'answer': 'B',
  'why_zh': r'當波長與縫隙闊度相若時衍射最明顯。可見光波長約 $10^{-7}$ m，遠小於約 1 m 的門口，幾乎不會繞過門邊；聲波波長約 0.1–1 m，可明顯繞過門邊。A 與衍射無關；C：橫波也能衍射；D 把波長大小弄反。',
  'why_en': r'Diffraction is most noticeable when the wavelength is comparable to the gap width. Visible light has a wavelength of about $10^{-7}$ m, far smaller than a doorway of about 1 m, so it hardly bends round the edges; sound waves (about 0.1–1 m) bend round noticeably. A is irrelevant to diffraction; C: transverse waves can diffract; D reverses the size of the wavelength.'},

 {'kind': 'MC', 'diff': 3, 'topic': 'wave',
  'zh': r'某單色光在空氣中的波長是 600 nm，在某液體中的波長是 450 nm。液體的折射率及光在液體中的速率是多少？',
  'en': r'A monochromatic light has a wavelength of 600 nm in air and 450 nm in a certain liquid. What are the refractive index of the liquid and the speed of light in the liquid?',
  'opts_zh': ['折射率 0.75，速率 $2.25\\times10^{8}$ m s$^{-1}$', '折射率 1.33，速率 $4.00\\times10^{8}$ m s$^{-1}$', '折射率 %s，速率 $%s$ m s$^{-1}$' % (g(n10), sci(v10, 3)), '折射率 0.75，速率 $4.00\\times10^{8}$ m s$^{-1}$'],
  'opts_en': ['refractive index 0.75, speed $2.25\\times10^{8}$ m s$^{-1}$', 'refractive index 1.33, speed $4.00\\times10^{8}$ m s$^{-1}$', 'refractive index %s, speed $%s$ m s$^{-1}$' % (g(n10), sci(v10, 3)), 'refractive index 0.75, speed $4.00\\times10^{8}$ m s$^{-1}$'],
  'answer': 'C',
  'why_zh': r'頻率不變，$v\propto\lambda$：$n=\dfrac{c}{v}=\dfrac{\lambda_{\text{空氣}}}{\lambda_{\text{液體}}}=\dfrac{600}{450}=%s$；$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{%s}=%s$ m s$^{-1}$。0.75 是把比例倒轉；$4.00\times10^{8}$ 是誤用 $v=nc$。' % (g(n10), g(n10), sci(v10, 3)),
  'why_en': r'The frequency is unchanged, so $v\propto\lambda$: $n=\dfrac{c}{v}=\dfrac{\lambda_{\text{air}}}{\lambda_{\text{liquid}}}=\dfrac{600}{450}=%s$; $v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{%s}=%s$ m s$^{-1}$. 0.75 inverts the ratio; $4.00\times10^{8}$ wrongly uses $v=nc$.' % (g(n10), g(n10), sci(v10, 3))},

 # ================= SQ =================
 {'kind': 'SQ', 'diff': 1, 'topic': 'wave',
  'zh': r'圖 1 顯示用燈作光源的楊氏雙縫實驗裝置（不按比例）。屏幕上出現等距的亮紋和暗紋。',
  'en': r"Figure 1 shows the set-up of Young's double-slit experiment using a lamp as the light source (not to scale). Equally spaced bright and dark fringes appear on the screen.",
  'fig_zh': ds_fig('zh'), 'fig_en': ds_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 1, 'lines': 2, 'zh': r'寫出濾色片的作用。', 'en': r'State the purpose of the colour filter.',
    'ms_zh': r'令光成為單色光（只有一種頻率／波長）。 \quad 1', 'ms_en': r'To make the light monochromatic (a single frequency / wavelength). \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出單縫的作用。', 'en': r'State the purpose of the single slit.',
    'ms_zh': r'作為單一光源，使到達雙縫的光相干。 \quad 1', 'ms_en': r'To act as a single source so that the light reaching the double slit is coherent. \quad 1', 'mark': '1'},
   {'marks': 2, 'lines': 3, 'zh': r'解釋為何屏幕上的條紋顯示光具有波動性。', 'en': r'Explain why the fringes on the screen show that light behaves as a wave.',
    'ms_zh': r'條紋是由兩道狹縫射出的光波疊加（干涉）而成： \quad 1\\ 同相相遇時相長干涉形成亮紋，反相相遇時相消干涉形成暗紋；干涉是波獨有的特性。 \quad 1',
    'ms_en': r'The fringes are formed by the superposition (interference) of the light waves from the two slits: \quad 1\\ in phase gives constructive interference (bright), antiphase gives destructive interference (dark); interference is a property of waves. \quad 1', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'一名學生拿走燈、濾色片和單縫，改為在雙縫後面各放一盞相同的小燈（配上相同的濾色片）。屏幕上會否出現干涉條紋？解釋你的答案。', 'en': r'A student removes the lamp, colour filter and single slit, and instead places one identical small lamp (with an identical colour filter) behind each of the two slits. Will interference fringes appear on the screen? Explain your answer.',
    'ms_zh': r'不會。 \quad 1\\ 兩盞獨立的燈不是相干光源，它們的相位差不斷隨機改變，條紋不能穩定出現。 \quad 1',
    'ms_en': r'No. \quad 1\\ Two independent lamps are not coherent sources; their phase difference keeps changing randomly, so no stable fringes are formed. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'wave',
  'zh': r'圖 1 顯示一束綠光由空氣射進水中。綠光在空氣中的波長是 520 nm，水的折射率是 1.33。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
  'en': r'Figure 1 shows a beam of green light passing from air into water. The wavelength of the green light in air is 520 nm, and the refractive index of water is 1.33. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
  'fig_zh': water_fig('zh'), 'fig_en': water_fig('en'), 'cap_zh': '圖 1', 'cap_en': 'Figure 1',
  'parts': [
   {'marks': 2, 'lines': 3, 'zh': r'求綠光在水中的速率。', 'en': r'Find the speed of the green light in water.',
    'ms_zh': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.33}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v2, 3),
    'ms_en': r'$v=\dfrac{c}{n}=\dfrac{3.0\times10^{8}}{1.33}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v2, 3), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'求綠光在水中的波長。', 'en': r'Find the wavelength of the green light in water.',
    'ms_zh': r'頻率不變：$\lambda_{\text{水}}=\dfrac{\lambda_{\text{空氣}}}{n}=\dfrac{520}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(l2),
    'ms_en': r'Frequency unchanged: $\lambda_{\text{water}}=\dfrac{\lambda_{\text{air}}}{n}=\dfrac{520}{1.33}$ \quad 1M\\ $=%s$ nm \quad 1A' % g(l2), 'mark': '1M+1A'},
   {'marks': 2, 'lines': 3, 'zh': r'在水中的潛水員看這束光，仍然是綠色的。有人說：「光在水中的波長變了，所以顏色應該改變。」解釋為何顏色沒有改變。', 'en': r'A diver in the water sees that the light is still green. Someone says, "The wavelength of the light has changed in water, so its colour should change." Explain why the colour does not change.',
    'ms_zh': r'光的顏色由頻率決定。 \quad 1\\ 光進入水中時頻率不變（只有速率和波長改變），所以顏色不變。 \quad 1',
    'ms_en': r'The colour of light is determined by its frequency. \quad 1\\ The frequency does not change when light enters water (only the speed and wavelength change), so the colour is unchanged. \quad 1', 'mark': '1+1'},
  ]},

 {'kind': 'SQ', 'diff': 2, 'topic': 'wave',
  'zh': r'志明想用一支激光筆和一道縫寬可調的單縫，示範光具有波動性。',
  'en': r'Ming wants to use a laser pointer and a single slit of adjustable width to demonstrate that light behaves as a wave.',
  'parts': [
   {'marks': 3, 'lines': 5, 'zh': r'描述他應如何進行實驗，並寫出預期的觀察結果。', 'en': r'Describe how he should carry out the experiment and state the expected observation.',
    'ms_zh': r'把激光照射單縫，在單縫後方（約 1–2 m）放一塊屏幕。 \quad 1\\ 逐漸把單縫收窄（至約 0.1 mm）。 \quad 1\\ 屏幕上的光斑會向兩側擴闊，出現明暗相間的衍射圖樣（比縫闊得多），顯示光發生衍射。 \quad 1',
    'ms_en': r'Shine the laser through the single slit and place a screen behind it (about 1–2 m away). \quad 1\\ Gradually narrow the slit (to about 0.1 mm). \quad 1\\ The spot on the screen spreads out sideways into a pattern of bright and dark bands (much wider than the slit), showing that light diffracts. \quad 1', 'mark': '1+1+1'},
   {'marks': 1, 'lines': 2, 'zh': r'解釋為何要把單縫收得很窄才能清楚看到衍射。', 'en': r'Explain why the slit must be made very narrow for the diffraction to be seen clearly.',
    'ms_zh': r'光的波長很短（約 $10^{-7}$ m），縫寬須與波長相若（夠窄），衍射才明顯。 \quad 1',
    'ms_en': r'The wavelength of light is very short (about $10^{-7}$ m); diffraction is noticeable only when the slit width is comparable to the wavelength (narrow enough). \quad 1', 'mark': '1'},
   {'marks': 1, 'lines': 2, 'zh': r'寫出使用激光時的一項安全措施。', 'en': r'State one safety precaution when using the laser.',
    'ms_zh': r'不可直視激光或讓激光（及其反射光）射向眼睛。 \quad 1', 'ms_en': r'Never look directly into the laser beam or let the beam (or its reflection) enter anyone’s eyes. \quad 1', 'mark': '1'},
  ]},

 {'kind': 'SQ', 'diff': 1, 'topic': 'wave',
  'zh': r'下表列出四種把光射向同一組雙縫的安排。',
  'en': r'The table below lists four arrangements for shining light onto the same double slit.',
  'fig_zh': tab([[r'\textbf{安排}', r'\textbf{光源}'], ['W', '一支紅色激光筆直接照射雙縫'], ['X', '兩支相同型號的紅色激光筆，各照射一道狹縫'], ['Y', '鈉燈的光先通過單縫，再照射雙縫'], ['Z', '兩盞鈉燈，各照射一道狹縫']], '|c|l|'),
  'fig_en': tab([[r'\textbf{Arrangement}', r'\textbf{Light source}'], ['W', 'one red laser pointer shining directly on the double slit'], ['X', 'two red laser pointers of the same model, each shining on one slit'], ['Y', 'light from a sodium lamp passing through a single slit, then the double slit'], ['Z', 'two sodium lamps, each shining on one slit']], '|c|l|'),
  'parts': [
   {'marks': 2, 'lines': 2, 'zh': r'哪些安排可以在屏幕上形成穩定的干涉條紋？', 'en': r'Which arrangements can produce stable interference fringes on a screen?',
    'ms_zh': r'W \quad 1\\ Y \quad 1\\（多寫 X 或 Z 扣 1 分）', 'ms_en': r'W \quad 1\\ Y \quad 1\\ (deduct 1 mark for including X or Z)', 'mark': '1+1'},
   {'marks': 2, 'lines': 3, 'zh': r'X 中兩支激光筆的顏色相同，但仍然不能形成穩定的條紋。解釋原因。', 'en': r'In X, the two laser pointers have the same colour, but they still cannot produce stable fringes. Explain why.',
    'ms_zh': r'兩支獨立的激光筆所發出的光之間沒有恆定的相位差（頻率亦不會完全相同）， \quad 1\\ 所以兩者不是相干光源，干涉圖樣不斷改變。 \quad 1',
    'ms_en': r'The light from two independent laser pointers has no constant phase difference (and their frequencies are not exactly equal), \quad 1\\ so they are not coherent sources and the interference pattern keeps changing. \quad 1', 'mark': '1+1'},
  ]},
]
