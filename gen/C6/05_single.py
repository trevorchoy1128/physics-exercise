# C6 新題：單縫衍射（只限定性）（g6b）
import math

TOPICS = {'single': {'zh': '單縫衍射', 'en': 'Single-slit diffraction'}}
TP = 'single'


def mc(diff, zh, en, right, wrongs, letter, why_zh, why_en, **kw):
    i = 'ABCD'.index(letter)
    allo = list(wrongs)
    allo.insert(i, right)
    q = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in allo):
        q['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in allo]
        q['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in allo]
    else:
        q['opts'] = allo
    q.update(kw)
    return q


# ---------- 強度圖 ----------
def single_humps(hw, h=1.0, side=(0.2, 0.1)):
    """單縫：中央亮紋半闊 hw，兩旁亮紋闊度一半、強度遞減。"""
    hs = [(0, hw, h)]
    for k, s in enumerate(side):
        c = (1.5 + k) * hw
        hs += [(c, hw / 2, h * s), (-c, hw / 2, h * s)]
    return hs


def curve(humps, X=2.6, sx=1.0, sy=1.0, n=400):
    pts = []
    for i in range(n + 1):
        x = -X + 2 * X * i / n
        y = 0
        for c, hw, h in humps:
            if abs(x - c) <= hw:
                y += h * math.cos(math.pi * (x - c) / (2 * hw)) ** 2
        pts.append('(%.3f,%.3f)' % (x * sx, y * sy))
    return r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join(pts)


def panel(humps, ox, oy, lab, lang, X=2.6, H=1.35):
    """一個強度–位置圖，原點 (ox,oy)（橫軸中點）。"""
    b = r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[below left,inner sep=1pt,font=\scriptsize] {%s};' % (-X - 0.1, X + 0.35, '位置' if lang == 'zh' else 'position')
    b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (0,%.2f) node[right,inner sep=2pt,font=\scriptsize] {%s};' % (H + 0.25, '強度' if lang == 'zh' else 'intensity')
    b += curve(humps, X=X, sy=1.0)
    if lab:
        b += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (-X, H + 0.15, lab)
    return b + r'\end{scope}'


def four_panels(hl, lang, ref=None):
    """hl: 四組 humps（A–D）。ref: 原本圖樣（放在上方）。"""
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    y0 = 0
    if ref is not None:
        b += panel(ref, 3.4, 4.6, '', lang)
        b += r'\node[above,font=\small] at (3.4,6.25) {%s};' % ('原本的圖樣' if lang == 'zh' else 'original pattern')
    pos = [(0, 2.3), (6.8, 2.3), (0, 0), (6.8, 0)]
    for (x, y), lab, hs in zip(pos, 'ABCD', hl):
        b += panel(hs, x, y, lab, lang)
    return b + r'\end{tikzpicture}'


def ss_setup(lang, slit_lab=None):
    zh = lang == 'zh'
    b = r'\begin{tikzpicture}[font=\small,line cap=round]'
    b += r'\draw[thick] (0,-0.32) rectangle (1.4,0.32); \node at (0.7,0) {%s};' % ('激光' if zh else 'laser')
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (1.4,0) -- (2.2,0); \draw[thick] (2.2,0) -- (3.0,0);'
    b += r'\draw[line width=1.3pt] (3.0,-1.5)--(3.0,-0.1) (3.0,0.1)--(3.0,1.5); \node[above] at (3.0,1.5) {%s};' % (slit_lab or ('單縫' if zh else 'single slit'))
    b += r'\draw[dashed,gray] (3.0,0) -- (7.6,1.0) (3.0,0) -- (7.6,-1.0);'
    b += r'\draw[line width=1.6pt] (7.6,-1.5)--(7.6,1.5); \node[above] at (7.6,1.5) {%s};' % ('屏幕' if zh else 'screen')
    b += r'\end{tikzpicture}'
    return b


def strip(cent_w, side_w, n_side, x0, y0, lab, shade=None):
    """屏幕正面圖：中央亮紋闊 cent_w，兩旁 n_side 條闊 side_w。shade: 每條的灰度。"""
    b = ''
    gap = 0.3
    total = cent_w + 2 * n_side * (side_w + gap) + 0.6
    b += r'\draw (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0 - total / 2, y0, x0 + total / 2, y0 + 1.0)
    b += r'\fill[gray!75] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0 - cent_w / 2, y0 + 0.08, x0 + cent_w / 2, y0 + 0.92)
    for k in range(1, n_side + 1):
        g = shade[k - 1] if shade else 75
        c = cent_w / 2 + gap * k + side_w * (k - 0.5) + (k - 1) * 0
        c = cent_w / 2 + k * gap + (k - 1) * side_w + side_w / 2
        for s in (1, -1):
            b += r'\fill[gray!%d] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (g, x0 + s * c - side_w / 2, y0 + 0.08, x0 + s * c + side_w / 2, y0 + 0.92)
    b += r'\node[left,font=\bfseries] at (%.2f,%.2f) {%s};' % (x0 - total / 2 - 0.1, y0 + 0.5, lab)
    return b


Q = []

# MC1 易：縫變窄
Q.append(mc(1,
    r'激光通過一條單縫，在屏幕上形成衍射圖樣。若把單縫的闊度減少，屏幕上中央亮紋的闊度會怎樣改變？',
    r'Laser light passes through a single slit and forms a diffraction pattern on a screen. If the width of the slit is reduced, how does the width of the central bright fringe on the screen change?',
    ('變闊', 'It increases.'), [('變窄', 'It decreases.'), ('不變', 'It remains unchanged.'), ('中央亮紋消失', 'The central bright fringe disappears.')], 'A',
    r'縫越窄（越接近光的波長），衍射越明顯，光散開得越廣，所以中央亮紋變闊。「變窄」是把縫寬與條紋闊度的關係弄反了。',
    r'The narrower the slit (the closer to the wavelength), the more obvious the diffraction and the more the light spreads, so the central fringe becomes wider. "It decreases" reverses the relationship.'))

# MC2 易：選出單縫強度圖樣
corr = single_humps(0.85)
wA = [(k * 0.9, 0.45, 1.0) for k in range(-2, 3)]                       # 等闊等亮（雙縫式）
wB = [(0, 0.5, 1.0), (1.0, 0.5, 0.5), (-1.0, 0.5, 0.5), (2.0, 0.5, 0.25), (-2.0, 0.5, 0.25)]  # 中央不比旁邊闊
wD = [(0, 0.85, 1.0)] + [(s * c, 0.425, 1.0) for c in (1.275, 2.125) for s in (1, -1)]    # 旁邊與中央一樣亮
Q.append({'kind': 'MC', 'diff': 1, 'topic': TP,
  'zh': r'單色光通過一條單縫。下列哪一幅圖最能顯示屏幕上光的強度隨位置的變化？',
  'en': r'Monochromatic light passes through a single slit. Which graph best shows how the intensity of light on the screen varies with position?',
  'fig_zh': four_panels([wA, wB, corr, wD], 'zh'), 'fig_en': four_panels([wA, wB, corr, wD], 'en'),
  'opts': ['A', 'B', 'C', 'D'], 'answer': 'C',
  'why_zh': r'單縫衍射：中央亮紋最闊（約為兩旁亮紋的兩倍）亦最亮，兩旁亮紋越外越暗。A 是等闊等亮的條紋（似雙縫干涉）；B 的中央亮紋不比兩旁闊；D 的兩旁亮紋與中央一樣亮。',
  'why_en': r'Single-slit diffraction: the central fringe is the widest (about twice the width of the others) and the brightest, and the side fringes get dimmer further out. A shows equally wide, equally bright fringes (like double-slit interference); in B the central fringe is no wider than the others; in D the side fringes are as bright as the central one.'})

# MC3 易：紅光改藍光
Q.append(mc(1,
    r'紅光通過一條單縫，在屏幕上形成衍射圖樣。若改用藍光（其他不變），中央亮紋的闊度會怎樣改變？',
    r'Red light passes through a single slit and forms a diffraction pattern on a screen. If blue light is used instead (all else unchanged), how does the width of the central bright fringe change?',
    ('變窄', 'It decreases.'), [('變闊', 'It increases.'), ('不變', 'It remains unchanged.'), ('先變闊後變窄', 'It first increases, then decreases.')], 'D',
    r'藍光的波長比紅光短，衍射較不明顯，光散開得較少，所以中央亮紋變窄。選「變闊」是誤以為藍光波長較長。',
    r'Blue light has a shorter wavelength than red light, so diffraction is less obvious and the light spreads less: the central fringe becomes narrower. "It increases" wrongly assumes blue light has a longer wavelength.'))

# MC4 中：白光單縫
Q.append(mc(2,
    r'一束狹窄的白光通過一條單縫。下列哪一項最能描述屏幕上的中央亮紋？',
    r'A narrow beam of white light passes through a single slit. Which of the following best describes the central bright fringe on the screen?',
    ('中央是白色，邊緣帶彩色，紅色在最外側', 'White in the middle with coloured edges, red on the outside'),
    [('中央是白色，邊緣帶彩色，紫色在最外側', 'White in the middle with coloured edges, violet on the outside'),
     ('整條亮紋是白色，沒有彩色邊緣', 'Completely white with no coloured edges'),
     ('整條亮紋是紅色，因為紅光衍射最明顯', 'Completely red, since red light diffracts the most')], 'C',
    r'各種色光的中央亮紋都在中間重疊，所以中間是白色。紅光波長最長，衍射最明顯，中央亮紋最闊，所以邊緣最外側是紅色；紫光的中央亮紋最窄，在較內側。選「紫色在外側」是把波長與衍射的關係弄反。',
    r'The central fringes of all colours overlap in the middle, giving white. Red light has the longest wavelength, diffracts the most and has the widest central fringe, so red appears on the outside of the edge; violet has the narrowest central fringe and lies further in. "Violet on the outside" reverses the relationship between wavelength and diffraction.'))

# MC5 中：判斷題
Q.append({'kind': 'MC', 'diff': 2, 'topic': TP,
  'zh': r'單色光通過一條單縫，在屏幕上形成衍射圖樣。下列哪些敘述正確？',
  'zh_after': r'(1) 中央亮紋是最亮的亮紋。\par (2) 中央亮紋的闊度約為兩旁亮紋的兩倍。\par (3) 兩旁所有亮紋的光度相同。',
  'en': r'Monochromatic light passes through a single slit and forms a diffraction pattern on a screen. Which of the following statements are correct?',
  'en_after': r'(1) The central bright fringe is the brightest fringe.\par (2) The central bright fringe is about twice as wide as the side fringes.\par (3) All the side bright fringes have the same brightness.',
  'opts_zh': ['只有 (1)', '只有 (1) 和 (2)', '只有 (2) 和 (3)', '(1)、(2) 和 (3)'],
  'opts_en': ['(1) only', '(1) and (2) only', '(2) and (3) only', '(1), (2) and (3)'],
  'answer': 'B',
  'why_zh': r'(1)、(2) 正確。(3) 錯誤：兩旁亮紋離中央越遠越暗。若選 (1)(2)(3)，是把單縫圖樣與雙縫干涉的等亮條紋混淆。',
  'why_en': r'(1) and (2) are correct. (3) is incorrect: the side fringes get dimmer further from the centre. Choosing (1), (2) and (3) confuses the single-slit pattern with the evenly bright fringes of double-slit interference.'})

# MC6 中：哪個改變一定令中央亮紋變闊
Q.append(mc(2,
    r'單色光通過一條單縫。下列哪一項改變\textbf{一定}會令屏幕上的中央亮紋變闊（屏幕位置不變）？',
    r'Monochromatic light passes through a single slit. Which of the following changes will \textbf{certainly} make the central bright fringe on the screen wider (screen position unchanged)?',
    ('減少縫寬，並改用波長較長的光', 'Reduce the slit width and use light of a longer wavelength'),
    [('增加縫寬，並改用波長較長的光', 'Increase the slit width and use light of a longer wavelength'),
     ('減少縫寬，並改用波長較短的光', 'Reduce the slit width and use light of a shorter wavelength'),
     ('增加縫寬，並改用波長較短的光', 'Increase the slit width and use light of a shorter wavelength')], 'A',
    r'縫寬減少和波長增加都會令衍射更明顯，兩者同時發生，中央亮紋一定變闊。另外兩個「一增一減」的組合，效果互相抵消，未能確定；「增加縫寬並改用較短波長」一定令中央亮紋變窄。',
    r'Both a smaller slit width and a longer wavelength make diffraction more obvious, so together they certainly widen the central fringe. The two mixed combinations have opposing effects, so the result is uncertain; "increase the width and use a shorter wavelength" certainly makes it narrower.'))

# MC7 中：屏幕移遠
Q.append(mc(2,
    r'激光通過一條單縫，在屏幕上形成衍射圖樣。若把屏幕移離單縫（其他不變），屏幕上的中央亮紋會怎樣？',
    r'Laser light passes through a single slit and forms a diffraction pattern on a screen. If the screen is moved further away from the slit (all else unchanged), what happens to the central bright fringe on the screen?',
    ('變闊，亦變暗', 'It becomes wider and dimmer.'),
    [('變闊，但光度不變', 'It becomes wider, with brightness unchanged.'), ('變窄，亦變亮', 'It becomes narrower and brighter.'), ('闊度和光度都不變', 'Both its width and brightness remain unchanged.')], 'D',
    r'光離開單縫後以相同的角度散開，屏幕越遠，中央亮紋在屏幕上的闊度越大。同樣的光能量分佈在較大的面積上，所以亮紋變暗。選「光度不變」是忽略了光散佈在較大的面積。',
    r'The light spreads out from the slit at the same angle, so the further the screen, the wider the central fringe on it. The same light energy is spread over a larger area, so the fringe becomes dimmer. "Brightness unchanged" ignores the larger area.'))

# MC8 難：縫變窄後的強度圖
ref = single_humps(0.9, 1.0)
n_A = single_humps(0.6, 1.25)      # 變窄變亮
n_B = single_humps(1.3, 0.7)       # 變闊變暗（正確）
n_C = [(0, 1.3, 0.7), (1.95, 0.65, 0.7), (-1.95, 0.65, 0.7)]   # 變闊但旁邊與中央一樣高
n_D = single_humps(0.9, 0.6)       # 闊度不變只變暗
Q.append({'kind': 'MC', 'diff': 3, 'topic': TP,
  'zh': r'單色光通過一條單縫，屏幕上光的強度分佈如圖中「原本的圖樣」所示。現把縫寬減少（光源和屏幕不變）。下列哪一幅圖（與原本的圖樣用相同的標度）最能顯示新的強度分佈？',
  'en': r'Monochromatic light passes through a single slit; the intensity distribution on the screen is shown as the "original pattern". The slit width is now reduced (light source and screen unchanged). Which graph (drawn to the same scales as the original pattern) best shows the new intensity distribution?',
  'fig_zh': four_panels([n_A, n_B, n_C, n_D], 'zh', ref=ref), 'fig_en': four_panels([n_A, n_B, n_C, n_D], 'en', ref=ref),
  'opts': ['A', 'B', 'C', 'D'], 'answer': 'B',
  'why_zh': r'縫寬減少，衍射更明顯，中央亮紋變闊；同時通過狹縫的光較少，而且散佈在較闊的範圍，所以強度降低。圖樣形狀不變（中央最闊最亮）。A 是中央亮紋變窄；C 的兩旁亮紋與中央一樣亮，形狀錯誤；D 的闊度沒有改變。',
  'why_en': r'With a narrower slit, diffraction is more obvious and the central fringe becomes wider; less light passes through and it is spread over a wider region, so the intensity decreases. The shape is unchanged (central fringe widest and brightest). In A the central fringe becomes narrower; in C the side fringes are as bright as the central one (wrong shape); in D the width does not change.'})

# =================== SQ ===================
Q.append({'kind': 'SQ', 'diff': 1, 'topic': TP,
  'zh': r'下圖顯示紅色激光射向一條闊度可以調校的單縫，在屏幕上形成衍射圖樣（不按比例）。',
  'en': r'The figure shows red laser light directed at a single slit of adjustable width. A diffraction pattern is formed on the screen (not to scale).',
  'fig_zh': ss_setup('zh', '可調單縫'), 'fig_en': ss_setup('en', 'adjustable single slit'),
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '描述屏幕上看到的圖樣。', 'en': 'Describe the pattern seen on the screen.',
     'ms_zh': r'中間有一條又闊又亮的中央亮紋 \quad 1\\ 兩旁有較窄、較暗的亮紋（越外越暗），亮紋之間是暗紋 \quad 1',
     'ms_en': r'A wide, bright central fringe in the middle \quad 1\\ Narrower, dimmer bright fringes on both sides (dimmer further out), separated by dark fringes \quad 1', 'mark': '1+1'},
    {'marks': 1, 'lines': 1, 'zh': '把縫寬調窄，中央亮紋的闊度會怎樣改變？', 'en': 'If the slit is made narrower, how does the width of the central fringe change?',
     'ms_zh': '變闊', 'ms_en': 'It increases.', 'mark': '1A'},
    {'marks': 1, 'lines': 1, 'zh': '寫出此實驗所顯示的波動現象的名稱。', 'en': 'Name the wave phenomenon demonstrated in this experiment.',
     'ms_zh': '衍射', 'ms_en': 'Diffraction', 'mark': '1A'},
  ]})

ref2 = single_humps(0.85)
def one_panel(lang):
    return r'\begin{tikzpicture}[font=\small,line cap=round]' + panel(ref2, 0, 0, '', lang) + r'\end{tikzpicture}'
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'紅光通過一條單縫，屏幕上光的強度隨位置的變化如下圖所示。',
  'en': r'Red light passes through a single slit. The variation of light intensity with position on the screen is shown below.',
  'fig_zh': one_panel('zh'), 'fig_en': one_panel('en'),
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '若改用藍光（其他不變），中央亮紋的闊度會怎樣改變？解釋你的答案。', 'en': 'If blue light is used instead (all else unchanged), how will the width of the central fringe change? Explain your answer.',
     'ms_zh': r'變窄 \quad 1\\ 藍光波長較短，衍射較不明顯 \quad 1', 'ms_en': r'It decreases. \quad 1\\ Blue light has a shorter wavelength, so diffraction is less obvious. \quad 1', 'mark': '1+1'},
    {'marks': 3, 'lines': 4, 'zh': '若改用白光，描述中央亮紋的外觀，並解釋它的邊緣為何會出現彩色。', 'en': 'If white light is used instead, describe the appearance of the central fringe and explain why its edges are coloured.',
     'ms_zh': r'中央亮紋中間是白色，邊緣帶彩色（紅色在最外側）\quad 1\\ 不同顏色的光波長不同，衍射程度不同，中央亮紋闊度不同 \quad 1\\ 中間各色重疊成白色；邊緣只有部分顏色，紅光波長最長，散開最廣 \quad 1',
     'ms_en': r'White in the middle with coloured edges (red on the outside) \quad 1\\ Different colours have different wavelengths, so they diffract by different amounts and give central fringes of different widths \quad 1\\ All colours overlap in the middle to give white; only some colours reach the edges, and red, with the longest wavelength, spreads the most \quad 1', 'mark': '1+1+1'},
  ]})

def xy_strips(lang):
    b = r'\begin{tikzpicture}[font=\small]'
    # X：等闊等亮（雙縫）
    w = 0.42; gap = 0.42
    tot = 7 * w + 6 * gap + 0.8
    b += r'\draw (%.2f,1.6) rectangle (%.2f,2.6);' % (-tot / 2, tot / 2)
    for k in range(-3, 4):
        x = k * (w + gap)
        b += r'\fill[gray!75] (%.2f,1.68) rectangle (%.2f,2.52);' % (x - w / 2, x + w / 2)
    b += r'\node[left,font=\bfseries] at (%.2f,2.1) {X};' % (-tot / 2 - 0.1)
    b += strip(1.6, 0.7, 2, 0, 0, 'Y', shade=[45, 25])
    b += r'\node[below,font=\footnotesize] at (0,0) {%s};' % ('灰色部分為亮紋（顏色越深越亮）' if lang == 'zh' else 'bright fringes shaded grey (darker shading = brighter)')
    return b + r'\end{tikzpicture}'
Q.append({'kind': 'SQ', 'diff': 2, 'topic': TP,
  'zh': r'同一束激光先後通過一對雙縫和一條單縫，在屏幕上形成圖樣 X 和 Y（正面看），如下圖所示。',
  'en': r'The same laser beam passes through a double slit and then through a single slit, forming patterns X and Y on the screen (front view), as shown.',
  'fig_zh': xy_strips('zh'), 'fig_en': xy_strips('en'),
  'parts': [
    {'marks': 3, 'lines': 4, 'zh': '哪一個圖樣是由單縫形成的？寫出兩個理由。', 'en': 'Which pattern is formed by the single slit? Give two reasons.',
     'ms_zh': r'Y \quad 1\\ 中央亮紋特別闊（約為其他亮紋的兩倍）\quad 1\\ 中央亮紋最亮，兩旁亮紋越外越暗（X 的條紋等闊等距）\quad 1',
     'ms_en': r'Y \quad 1\\ The central fringe is much wider (about twice the others) \quad 1\\ The central fringe is the brightest and the side fringes get dimmer further out (fringes in X are equally wide and equally spaced) \quad 1', 'mark': '1+1+1'},
    {'marks': 2, 'lines': 3, 'zh': '若把單縫換成闊 5 mm 的開口，屏幕上會看到甚麼？解釋你的答案。', 'en': 'If the single slit is replaced by an opening 5 mm wide, what will be seen on the screen? Explain your answer.',
     'ms_zh': r'只見一個與開口差不多大小的光點，看不到明顯的衍射條紋 \quad 1\\ 開口闊度遠大於光的波長，衍射不明顯 \quad 1',
     'ms_en': r'Only a bright patch about the size of the opening; no obvious diffraction fringes \quad 1\\ The opening is much wider than the wavelength of light, so diffraction is not obvious \quad 1', 'mark': '1+1'},
  ]})

Q.append({'kind': 'SQ', 'diff': 3, 'topic': TP,
  'zh': r'衍射在日常生活中十分常見，但光的衍射卻不易察覺。',
  'en': r'Diffraction is common in daily life, but the diffraction of light is not easily noticed.',
  'parts': [
    {'marks': 2, 'lines': 3, 'zh': '解釋為何站在門外的人可以聽到房間內的聲音，卻看不到房內的人。', 'en': 'Explain why a person standing outside a doorway can hear sounds from inside a room but cannot see the people inside.',
     'ms_zh': r'聲波的波長（約 1 m）與門口闊度相若，衍射明顯，聲音繞過門口散開 \quad 1\\ 光的波長（約 $10^{-7}$ m）遠小於門口闊度，衍射不明顯 \quad 1',
     'ms_en': r'The wavelength of sound (about 1 m) is comparable to the width of the doorway, so diffraction is obvious and sound spreads round the doorway \quad 1\\ The wavelength of light (about $10^{-7}$ m) is much smaller than the doorway, so diffraction is not obvious \quad 1', 'mark': '1+1'},
    {'marks': 1, 'lines': 1, 'zh': r'波長 633 nm 的激光分別通過闊 0.08 mm 和 0.04 mm 的單縫。哪一條單縫產生較闊的中央亮紋？', 'en': r'Laser light of wavelength 633 nm passes through single slits of widths 0.08 mm and 0.04 mm in turn. Which slit produces a wider central fringe?',
     'ms_zh': '0.04 mm 的單縫', 'ms_en': 'The 0.04 mm slit', 'mark': '1A'},
    {'marks': 2, 'lines': 3, 'zh': r'一位同學說：「單縫越窄，屏幕上的中央亮紋越闊，亦越亮。」評論這句說話。', 'en': r'A student says, "The narrower the single slit, the wider and the brighter the central fringe on the screen." Comment on this statement.',
     'ms_zh': r'「越闊」正確：縫越窄，衍射越明顯 \quad 1\\ 「越亮」錯誤：通過的光較少，又散佈在較闊的範圍，中央亮紋會變暗 \quad 1',
     'ms_en': r'"Wider" is correct: a narrower slit gives more obvious diffraction \quad 1\\ "Brighter" is wrong: less light passes through and it spreads over a wider region, so the central fringe becomes dimmer \quad 1', 'mark': '1+1'},
  ]})
