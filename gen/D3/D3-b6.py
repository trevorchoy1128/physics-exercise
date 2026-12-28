# D3 新題（批次 D3-b6）：電錶、電路中的功率
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'meters': {'zh': '電錶', 'en': 'Meters'},
    'power': {'zh': '電路中的功率', 'en': 'Power in circuits'},
}
MT, PW = 'meters', 'power'


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


def O(v):
    """電阻值文字：$v\\,\\Omega$。"""
    return r'$%s\,\Omega$' % v


def kO(v):
    return r'%s k$\Omega$' % v


# ---------------- 電路圖 ----------------
PIC = r'\begin{tikzpicture}[scale=0.85,line width=0.6pt,font=\small,line cap=round]'
END = r'\end{tikzpicture}'
KIND = {'R': 'R', 'L': 'lamp', 'S': 'nos', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'B': 'battery1', 'VR': 'vR'}


def E(x1, y1, x2, y2, k='R', lab='', below=False):
    if k.startswith('M:'):
        s = 'rmeter,t=%s' % k[2:]
    else:
        s = KIND[k]
    if lab:
        s += ',%s={%s}' % ('l_' if below else 'l', lab)
    return r'\draw (%g,%g) to[%s] (%g,%g);' % (x1, y1, s, x2, y2)


def W(*pts):
    return r'\draw ' + ' -- '.join('(%g,%g)' % p for p in pts) + ';'


def D(*pts):
    return ''.join(r'\fill (%g,%g) circle (1.5pt);' % p for p in pts)


def N(x, y, lab, pos='above'):
    return r'\node[%s,inner sep=2pt] at (%g,%g) {%s};' % (pos, x, y, lab)


def chain(x1, x2, y, items, below=False):
    """水平排列元件。items：(種類, 標籤) 或 None（導線）。"""
    n = len(items)
    w = (x2 - x1) / n
    s = ''
    for i, it in enumerate(items):
        a, b = x1 + i * w, x1 + (i + 1) * w
        if it is None:
            s += W((a, y), (b, y))
        else:
            s += E(a, y, b, y, it[0], it[1] if len(it) > 1 else '', below)
    return s


def vchain(x, y1, y2, items, right=False):
    """垂直排列元件（由 y1 至 y2）。"""
    n = len(items)
    h = (y2 - y1) / n
    s = ''
    for i, it in enumerate(items):
        a, b = y1 + i * h, y1 + (i + 1) * h
        if it is None:
            s += W((x, a), (x, b))
        else:
            s += E(x, a, x, b, it[0], it[1] if len(it) > 1 else '', right)
    return s


def bat(x1, x2, y, lab, below=False):
    """電池（水平，長板在左邊 = 正極在左）。"""
    return E(x1, y, x2, y, 'B') + N((x1 + x2) / 2, y + (-0.45 if below else 0.45), lab, 'below' if below else 'above')


def batr(x1, x2, y, lab, below=False):
    """有內阻的電池：電池 + 內阻 r（虛線框）。lab 為完整標籤。"""
    m = (x1 + x2) / 2
    s = E(x1, y, m, y, 'B') + E(m, y, x2, y, 'R')
    s += r'\draw[dashed,line width=0.4pt] (%g,%g) rectangle (%g,%g);' % (x1 + 0.15, y - 0.5, x2 - 0.15, y + 0.5)
    if lab:
        s += N(m, y - 0.55 if below else y + 0.55, lab, 'below' if below else 'above')
    return s


def over(x1, x2, y, k, lab='', h=1.1):
    """跨在 (x1,y)、(x2,y) 兩點之間的元件（h>0 在上方，h<0 在下方）。"""
    s = W((x1, y), (x1, y + h)) + E(x1, y + h, x2, y + h, k, lab, h < 0) + W((x2, y + h), (x2, y))
    return s + D((x1, y), (x2, y))


def PAR(x1, x2, y, top, bot, dy=0.7):
    s = W((x1, y + dy), (x1, y - dy)) + W((x2, y + dy), (x2, y - dy))
    s += chain(x1, x2, y + dy, top) + chain(x1, x2, y - dy, bot, below=True)
    return s + D((x1, y), (x2, y))


def table(rows, cw=1.7, hw=2.8, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = r'\begin{tikzpicture}[font=\small]' + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(topic, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    Q.append(d)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


IDZ = '電池的內阻可略去不計，'
IDE = 'the internal resistance of the battery is negligible, '
# =====================================================================
# MC：電錶（33 題）
# =====================================================================
# ---- 易 ----
mc(MT, 1, r'理想安培計的電阻和理想伏特計的電阻分別是多少？',
   r'What are the resistance of an ideal ammeter and the resistance of an ideal voltmeter respectively?',
   ('零；無限大', 'zero; infinite'),
   [('無限大；零', 'infinite; zero'), ('零；零', 'zero; zero'), ('無限大；無限大', 'infinite; infinite')], 'A',
   r'安培計與元件串聯，電阻為零才不會減少電路的電流；伏特計與元件並聯，電阻無限大才不會從電路吸取電流。B：兩者調轉了；C、D：只考慮了其中一種電錶。',
   r'An ammeter is in series, so it must have zero resistance not to reduce the current; a voltmeter is in parallel, so it must have infinite resistance not to draw current. B: the two are swapped; C, D: only one type of meter considered correctly.')

f = PIC + bat(0, 5.4, 2.6, '6.0 V') + vchain(0, 2.6, 0, [None]) + chain(0, 5.4, 0, [('L', 'L'), ('M:X',), ('R', '$R$')])
f += W((5.4, 0), (5.4, 2.6)) + over(0.2, 1.6, 0, 'M:Y', h=-1.2) + over(3.8, 5.2, 0, 'M:Z', h=-1.2) + END
mc(MT, 1, r'在下圖的電路中，X、Y 和 Z 是三個電錶。要量度通過燈泡 L 的電流、L 兩端的電壓及電阻器 $R$ 兩端的電壓，哪些電錶應該是伏特計？',
   r'In the circuit shown, X, Y and Z are three meters. To measure the current through lamp L, the voltage across L and the voltage across resistor $R$, which meters should be voltmeters?',
   st('23'), [st('1'), st('12'), st('13')], 'B',
   r'與元件並聯的電錶是伏特計：Y 接在 L 兩端，Z 接在 $R$ 兩端，所以 Y 和 Z 是伏特計；X 與 L 串聯，是安培計。（選項中 (1)、(2)、(3) 分別代表 X、Y、Z。）',
   r'Meters connected in parallel with a component are voltmeters: Y is across L and Z is across $R$, so Y and Z are voltmeters; X is in series with L, so it is an ammeter. ((1), (2), (3) in the options stand for X, Y, Z.)',
   fig=f, zh_after=r'(1) X \quad (2) Y \quad (3) Z', en_after=r'(1) X \quad (2) Y \quad (3) Z')

f = PIC + bat(0, 4.8, 2.4, '6.0 V') + W((0, 2.4), (0, 0)) + chain(0, 4.8, 0, [('L', r'L$_1$'), ('V',), ('L', r'L$_2$')], below=True) + W((4.8, 0), (4.8, 2.4)) + END
mc(MT, 1, r'一名學生想量度兩個串聯燈泡的電流，卻錯把一個理想伏特計（而不是安培計）串聯在電路中，如圖所示。電池的內阻可略去不計。以下哪一項最能描述結果？',
   r'A student wants to measure the current in two lamps in series, but by mistake connects an ideal voltmeter (instead of an ammeter) in series in the circuit, as shown. The internal resistance of the battery is negligible. Which of the following best describes the result?',
   ('兩個燈泡都不亮；伏特計讀數約為 6.0 V', 'Neither lamp lights up; the voltmeter reads about 6.0 V'),
   [('兩個燈泡都不亮；伏特計讀數為零', 'Neither lamp lights up; the voltmeter reads zero'),
    ('兩個燈泡正常發亮；伏特計讀數約為 6.0 V', 'Both lamps light up normally; the voltmeter reads about 6.0 V'),
    ('兩個燈泡正常發亮；伏特計讀數為零', 'Both lamps light up normally; the voltmeter reads zero')], 'C',
   r'伏特計電阻極大，電路中幾乎沒有電流，燈泡不亮；燈泡兩端幾乎沒有電壓，電池的 6.0 V 幾乎全部落在伏特計兩端。A：誤以為沒有電流便沒有讀數；B、D：誤以為伏特計不影響電流。',
   r'The voltmeter has a very large resistance, so there is almost no current and the lamps do not light. There is almost no voltage across the lamps, so nearly all of the 6.0 V appears across the voltmeter. A: wrongly thinks no current means no reading; B, D: wrongly assume the voltmeter does not affect the current.',
   fig=f)

f = PIC + bat(0, 5.4, 3.4, '') + W((0, 3.4), (0, 1.2), (1.0, 1.2)) + PAR(1.0, 4.4, 1.2, [None, ('L', r'L$_1$'), None], [None, ('L', r'L$_2$'), None]) + W((4.4, 1.2), (5.4, 1.2), (5.4, 3.4))
f += W((1.5, 0.5), (1.5, -1.0)) + E(1.5, -1.0, 3.9, -1.0, 'A') + W((3.9, -1.0), (3.9, 0.5)) + D((1.5, 0.5), (3.9, 0.5)) + END
mc(MT, 1, r'兩個燈泡 L$_1$ 和 L$_2$ 並聯，接到一個電池。一名學生想量度通過 L$_2$ 的電流，卻錯把一個理想安培計接在 L$_2$ 的兩端，如圖所示。以下哪一項最可能發生？',
   r'Two lamps L$_1$ and L$_2$ are connected in parallel to a battery. A student wants to measure the current through L$_2$, but wrongly connects an ideal ammeter across L$_2$, as shown. Which of the following is most likely to happen?',
   ('兩個燈泡都熄滅，安培計的讀數很大', 'Both lamps go out and the ammeter reading is very large'),
   [('只有 L$_2$ 熄滅，L$_1$ 的亮度不變', 'Only L$_2$ goes out and the brightness of L$_1$ is unchanged'),
    ('兩個燈泡的亮度都不變，安培計讀數為零', 'The brightness of both lamps is unchanged and the ammeter reads zero'),
    ('只有 L$_1$ 熄滅，L$_2$ 變亮', 'Only L$_1$ goes out and L$_2$ becomes brighter')], 'D',
   r'安培計電阻為零，接在 L$_2$ 兩端，亦即直接接在電池兩端，把兩個並聯燈泡都短路，兩燈熄滅；電流只受電池內阻限制，所以很大，可能損壞安培計。A：忽略了 L$_1$ 與 L$_2$ 並聯、兩端電壓相同；B：誤以為並聯的電錶沒有電流；C：短路後兩燈都沒有電壓。',
   r'The ammeter has zero resistance; across L$_2$ it is also directly across the battery, so it short-circuits both parallel lamps and both go out. The current is limited only by the internal resistance of the battery, so it is very large and may damage the ammeter. A: ignores that L$_1$ and L$_2$ are in parallel with the same voltage; B: wrongly thinks no current flows in a meter connected in parallel; C: after the short circuit neither lamp has any voltage.',
   fig=f)

f = PIC + bat(0, 6, 3.0, '') + E(0, 3.0, 0, 1.0, 'A', r'A$_1$', True) + W((0, 1.0), (1.2, 1.0)) + PAR(1.2, 4.8, 1.0, [('L', r'L$_1$'), ('A', r'A$_2$')], [('L', r'L$_2$'), ('A', r'A$_3$')]) + W((4.8, 1.0), (6, 1.0), (6, 3.0)) + END
mc(MT, 1, r'在圖示的電路中，所有安培計都是理想的。A$_1$ 的讀數為 0.80 A，A$_2$ 的讀數為 0.35 A。A$_3$ 的讀數是多少？',
   r'In the circuit shown, all the ammeters are ideal. A$_1$ reads 0.80 A and A$_2$ reads 0.35 A. What is the reading of A$_3$?',
   '0.45 A', ['0.35 A', '0.80 A', '1.15 A'], 'A',
   r'A$_1$ 量度主線電流，等於兩支路電流之和：$0.80-0.35=0.45$ A。B：誤以為兩支路電流必定相等；C：誤以為每條支路的電流都等於主線電流；D：把兩個讀數相加。',
   r'A$_1$ measures the main current, which equals the sum of the branch currents: $0.80-0.35=0.45$ A. B: wrongly assumes equal branch currents; C: wrongly thinks each branch carries the main current; D: added the two readings.',
   fig=f)

f = PIC + bat(0, 5.2, 4.2, '4.5 V') + W((0, 4.2), (0, 1.0), (1.0, 1.0)) + W((1.0, 1.8), (1.0, 0.2)) + W((4.2, 1.8), (4.2, 0.2))
f += chain(1.0, 4.2, 1.8, [('L', r'L$_1$')], below=True) + chain(1.0, 4.2, 0.2, [('R', '$R$')], below=True) + D((1.0, 1.0), (4.2, 1.0))
f += W((4.2, 1.0), (5.2, 1.0), (5.2, 4.2)) + over(1.0, 4.2, 1.8, 'V', h=1.0) + END
mc(MT, 1, r'在圖示的電路中，4.5 V 電池的內阻可略去不計，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the 4.5 V battery has negligible internal resistance and the voltmeter is ideal. What is the reading of the voltmeter?',
   '4.5 V', ['2.25 V', '0 V', '9.0 V'], 'B',
   r'伏特計接在 L$_1$ 兩端，而 L$_1$ 與 $R$ 並聯，直接接在電池兩端，所以讀數等於電池電壓 4.5 V。A：誤以為兩條支路平分電壓；C：誤以為伏特計沒有量度任何元件；D：把兩支路電壓相加。',
   r'The voltmeter is across L$_1$, which is in parallel with $R$ directly across the battery, so it reads the battery voltage, 4.5 V. A: wrongly thinks parallel branches share the voltage; C: wrongly thinks the voltmeter measures nothing; D: added the branch voltages.',
   fig=f)

mc(MT, 1, r'一名學生用數字萬用電錶的直流電壓檔量度一個 1.5 V 乾電池的電壓，卻把電錶的紅色（正）測試棒接到電池的負極，黑色測試棒接到電池的正極。電錶最可能顯示甚麼？',
   r'A student uses the d.c. voltage range of a digital multimeter to measure the voltage of a 1.5 V dry cell, but connects the red (positive) probe to the negative terminal and the black probe to the positive terminal. What will the meter most likely show?',
   ('約 $-1.5$ V', 'about $-1.5$ V'),
   [('約 1.5 V', 'about 1.5 V'), ('約 3.0 V', 'about 3.0 V'), ('0 V', '0 V')], 'C',
   r'電錶的極性接反了，數字電錶會顯示大小相同但帶負號的讀數。A：忽略了極性；B：誤以為接反會令讀數加倍；D：誤以為接反便沒有讀數（指針式電錶的指針才會反向偏轉）。',
   r'The polarity is reversed, so a digital meter shows a reading of the same size with a minus sign. A: polarity ignored; B: wrongly thinks reversing doubles the reading; D: wrongly thinks there is no reading (a moving-coil meter would deflect backwards).')

mc(MT, 1, r'為甚麼伏特計的電阻應該非常大？',
   r'Why should a voltmeter have a very large resistance?',
   ('使它只從電路吸取極小的電流，不會明顯改變被量度的電壓', 'So that it draws only a very small current and does not noticeably change the voltage being measured'),
   [('使它可以與元件串聯', 'So that it can be connected in series with a component'),
    ('使通過它的電流等於通過元件的電流', 'So that the current through it equals the current through the component'),
    ('使它兩端的電壓比元件兩端的電壓大', 'So that the voltage across it is larger than that across the component')], 'D',
   r'伏特計與元件並聯，若電阻不夠大，會分走部分電流，令該部分電路的電阻減少，被量度的電壓下降。A：伏特計應並聯；B：並聯時伏特計的電流應盡量小；C：並聯時兩者電壓相同。',
   r'A voltmeter is in parallel; if its resistance is not large enough it takes some current, lowering the resistance of that part of the circuit and the voltage being measured. A: voltmeters are connected in parallel; B: the voltmeter current should be as small as possible; C: in parallel the voltages are equal.')

mc(MT, 1, r'一個數字萬用電錶的電流檔有以下量程：2 mA、20 mA、200 mA 和 10 A。一名學生估計通過某燈泡的電流約為 0.15 A。要得到最精確而又不會超出量程的讀數，他應選用哪一個量程？',
   r'A digital multimeter has the following current ranges: 2 mA, 20 mA, 200 mA and 10 A. A student estimates that the current through a lamp is about 0.15 A. Which range should he choose to get the most precise reading without exceeding the range?',
   '200 mA', ['2 mA', '20 mA', '10 A'], 'C',
   r'0.15 A = 150 mA，比 20 mA 大但比 200 mA 小，所以用 200 mA 檔最精確。A、B：量程太小，會超出量程；D：可以量度，但精確度較低。',
   r'0.15 A = 150 mA, larger than 20 mA but smaller than 200 mA, so the 200 mA range is the most precise. A, B: ranges too small, the meter would be overloaded; D: possible, but less precise.')

mc(MT, 1, r'使用一個有正、負端鈕的安培計時，以下哪項接法正確？',
   r'When using an ammeter with positive and negative terminals, which of the following connections is correct?',
   ('與元件串聯，正端鈕接向電池正極的一邊', 'In series with the component, with the positive terminal on the side towards the positive terminal of the battery'),
   [('與元件並聯，正端鈕接向電池正極的一邊', 'In parallel with the component, with the positive terminal on the side towards the positive terminal of the battery'),
    ('與元件串聯，正端鈕接向電池負極的一邊', 'In series with the component, with the positive terminal on the side towards the negative terminal of the battery'),
    ('與元件並聯，正端鈕接向電池負極的一邊', 'In parallel with the component, with the positive terminal on the side towards the negative terminal of the battery')], 'A',
   r'安培計要與元件串聯；慣常電流應由安培計的正端鈕流入，所以正端鈕要接向電池正極的一邊。B、D：並聯是伏特計的接法；C：極性接反，指針會反向偏轉。',
   r'An ammeter is connected in series; conventional current should enter at its positive terminal, so this terminal goes on the side towards the positive terminal of the battery. B, D: parallel connection is for voltmeters; C: wrong polarity, the pointer deflects backwards.')

mc(MT, 1, r'以下哪些有關理想電錶的敘述是正確的？\\(1) 理想安培計兩端的電壓為零。\\(2) 通過理想伏特計的電流為零。\\(3) 把理想伏特計接在一個元件兩端，會令通過該元件的電流減少。',
   r'Which of the following statements about ideal meters are correct?\\(1) The voltage across an ideal ammeter is zero.\\(2) The current through an ideal voltmeter is zero.\\(3) Connecting an ideal voltmeter across a component reduces the current through that component.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'(1) 正確：理想安培計電阻為零，$V=IR=0$。(2) 正確：理想伏特計電阻無限大，不吸取電流。(3) 錯誤：理想伏特計不吸取電流，不會改變電路。',
   r'(1) Correct: an ideal ammeter has zero resistance, so $V=IR=0$. (2) Correct: an ideal voltmeter has infinite resistance and draws no current. (3) Wrong: an ideal voltmeter draws no current and does not change the circuit.')

# ---- 中 ----
e, R, RA = 4.5, 3.0, 0.50
I = e / (R + RA)
f = PIC + bat(0, 4.4, 2.4, '4.5 V') + W((0, 2.4), (0, 0)) + chain(0, 4.4, 0, [('R', O('3.0')), ('A',)], below=True) + W((4.4, 0), (4.4, 2.4)) + END
mc(MT, 2, r'一個 $3.0\,\Omega$ 電阻器接到一個內阻可略去不計的 4.5 V 電池，並用一個電阻為 $0.50\,\Omega$ 的安培計量度電流，如圖所示。安培計的讀數是多少？',
   r'A $3.0\,\Omega$ resistor is connected to a 4.5 V battery of negligible internal resistance, and the current is measured with an ammeter of resistance $0.50\,\Omega$, as shown. What is the reading of the ammeter?',
   sf(I) + ' A', [sf(e / R) + ' A', sf(e / (R - RA)) + ' A', sf(e / R - RA, 3) + ' A'], 'D',
   r'安培計與電阻器串聯：$I=\dfrac{4.5}{3.0+0.50}=%s$ A。A：當安培計是理想的；B：把電阻相減；C：由理想電流減去 0.50。' % sf(I),
   r'The ammeter is in series with the resistor: $I=\dfrac{4.5}{3.0+0.50}=%s$ A. A: treats the ammeter as ideal; B: subtracted the resistances; C: subtracted 0.50 from the ideal current.' % sf(I),
   fig=f)

e, R1, R2, RV = 12.0, 20.0, 40.0, 40.0
Rp = R2 * RV / (R2 + RV)
V = e * Rp / (R1 + Rp)
f = PIC + bat(0, 4.8, 2.4, '12 V') + W((0, 2.4), (0, 0)) + chain(0, 4.8, 0, [('R', kO('20')), ('R', kO('40'))]) + W((4.8, 0), (4.8, 2.4)) + over(2.6, 4.6, 0, 'V', h=-1.2) + END
mc(MT, 2, r'一個 20 k$\Omega$ 電阻器和一個 40 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 12 V 電池。一個電阻為 40 k$\Omega$ 的伏特計接在 40 k$\Omega$ 電阻器兩端，如圖所示。伏特計的讀數是多少？',
   r'A 20 k$\Omega$ resistor and a 40 k$\Omega$ resistor are connected in series to a 12 V battery of negligible internal resistance. A voltmeter of resistance 40 k$\Omega$ is connected across the 40 k$\Omega$ resistor, as shown. What is the reading of the voltmeter?',
   sf(V, 2) + ' V', [sf(e * R2 / (R1 + R2), 2) + ' V', '4.0 V', '12 V'], 'A',
   r'伏特計與 40 k$\Omega$ 並聯：$\dfrac{40\times40}{40+40}=20$ k$\Omega$，讀數 $=12\times\dfrac{20}{20+20}=%s$ V。B：當伏特計是理想的（8.0 V）；C：以為讀數是 20 k$\Omega$ 電阻器的電壓；D：以為伏特計量度電池電壓。' % sf(V, 2),
   r'The voltmeter in parallel with 40 k$\Omega$ gives $\dfrac{40\times40}{40+40}=20$ k$\Omega$, so the reading $=12\times\dfrac{20}{20+20}=%s$ V. B: treats the voltmeter as ideal (8.0 V); C: thinks it reads the voltage across the 20 k$\Omega$ resistor; D: thinks it reads the battery voltage.' % sf(V, 2),
   fig=f)

e, R, RV = 9.0, 120.0, 1200.0
Rp = R * RV / (R + RV)
V = e * Rp / (R + Rp)
err = (e / 2 - V) / (e / 2) * 100
d1 = (R - Rp) / R * 100
mc(MT, 2, r'兩個 120 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。用一個電阻為 1.2 M$\Omega$ 的伏特計量度其中一個電阻器兩端的電壓。與沒有接上伏特計時該電阻器兩端的電壓相比，讀數的百分誤差約是多少？',
   r'Two 120 k$\Omega$ resistors are connected in series to a 9.0 V battery of negligible internal resistance. A voltmeter of resistance 1.2 M$\Omega$ is used to measure the voltage across one of the resistors. Compared with the voltage across that resistor before the voltmeter is connected, what is the percentage error of the reading?',
   sf(err, 2) + r'\%', [sf(d1, 2) + r'\%', '10\\%', sf(err / 10, 2) + r'\%'], 'C',
   r'並聯電阻 $=\dfrac{120\times1200}{120+1200}=%s$ k$\Omega$，讀數 $=9.0\times\dfrac{%s}{120+%s}=%s$ V。原本電壓 4.5 V，百分誤差 $=\dfrac{4.5-%s}{4.5}\times100\%%=%s\%%$。A：以並聯電阻減少的百分比作答；B：以 $\dfrac{120}{1200}$ 作答；D：百分數換算錯。' % (sf(Rp), sf(Rp), sf(Rp), sf(V, 4), sf(V, 4), sf(err, 2)),
   r'Parallel resistance $=\dfrac{120\times1200}{120+1200}=%s$ k$\Omega$, reading $=9.0\times\dfrac{%s}{120+%s}=%s$ V. The original voltage is 4.5 V, so the percentage error $=\dfrac{4.5-%s}{4.5}\times100\%%=%s\%%$. A: used the percentage drop in the parallel resistance; B: used $\dfrac{120}{1200}$; D: percentage conversion error.' % (sf(Rp), sf(Rp), sf(Rp), sf(V, 4), sf(V, 4), sf(err, 2)))

RA, frac = 0.40, 0.02
R = RA / frac
mc(MT, 2, r'用安培計–伏特計法量度電阻器 $R$ 的電阻時，伏特計接在 $R$ 與安培計的串聯組合兩端，伏特計是理想的。安培計的電阻為 $0.40\,\Omega$。由 $\dfrac{\text{伏特計讀數}}{\text{安培計讀數}}$ 得出的數值比 $R$ 的真實值大 2\%。$R$ 的真實值是多少？',
   r'In measuring the resistance of a resistor $R$ by the ammeter–voltmeter method, the voltmeter is connected across $R$ and the ammeter together in series; the voltmeter is ideal. The ammeter has a resistance of $0.40\,\Omega$. The value given by $\dfrac{\text{voltmeter reading}}{\text{ammeter reading}}$ is 2\% larger than the true value of $R$. What is the true value of $R$?',
   O(sf(R, 2)), [O('0.80'), O('8.0'), O(sf(R + RA, 3))], 'B',
   r'所得數值 $=R+R_A$，多出的 $R_A$ 佔 $R$ 的 2%%：$\dfrac{0.40}{R}=0.02$，$R=%s\,\Omega$。A：把 0.40 乘以 2；C：把百分數當作 5%%；D：給出的是量度值而非真實值。' % sf(R, 2),
   r'The measured value $=R+R_A$; the extra $R_A$ is 2%% of $R$: $\dfrac{0.40}{R}=0.02$, $R=%s\,\Omega$. A: multiplied 0.40 by 2; C: used 5%% instead of 2%%; D: this is the measured value, not the true value.' % sf(R, 2))

r_, L1, L2 = 1.0, 6.0, 6.0
f = PIC + batr(0, 2.8, 3.8, r'$\varepsilon$, $r$', below=True) + W((2.8, 3.8), (5.2, 3.8), (5.2, 1.2)) + W((0, 3.8), (0, 1.2)) + W((0, 1.2), (0.8, 1.2))
f += PAR(0.8, 4.4, 1.2, [('L', r'L$_1$'), ('A',)], [('L', r'L$_2$'), ('S', 'S')]) + W((4.4, 1.2), (5.2, 1.2))
f += W((0, 3.8), (0, 5.0)) + E(0, 5.0, 2.8, 5.0, 'V') + W((2.8, 5.0), (2.8, 3.8)) + D((0, 3.8), (2.8, 3.8)) + END
mc(MT, 2, r'在圖示的電路中，電池的電動勢為 $\varepsilon$，內阻為 $r$。電錶都是理想的。開關 S 起初斷開。閉合 S 後，安培計的讀數和伏特計的讀數會怎樣改變？',
   r'In the circuit shown, the battery has e.m.f. $\varepsilon$ and internal resistance $r$. The meters are ideal. Switch S is initially open. After S is closed, how do the ammeter reading and the voltmeter reading change?',
   ('兩者都減少', 'both decrease'),
   [('兩者都增加', 'both increase'), ('安培計的讀數不變；伏特計的讀數減少', 'ammeter reading unchanged; voltmeter reading decreases'),
    ('安培計的讀數增加；伏特計的讀數減少', 'ammeter reading increases; voltmeter reading decreases')], 'A',
   r'閉合 S 後，L$_2$ 與 L$_1$ 並聯，外電阻減少，總電流增加，內阻上的電壓 $Ir$ 增加，端電壓（伏特計讀數）減少。L$_1$ 兩端電壓等於端電壓，所以通過 L$_1$ 的電流（安培計讀數）也減少。B：以為兩個讀數都隨總電流增加；C：以為 L$_1$ 的電流不受影響（若內阻可略，兩個讀數都不變）；D：把安培計當作量度總電流。',
   r'Closing S puts L$_2$ in parallel with L$_1$; the external resistance falls, the total current rises and the voltage $Ir$ across the internal resistance rises, so the terminal voltage (voltmeter reading) falls. The voltage across L$_1$ equals the terminal voltage, so the current through L$_1$ (ammeter reading) also falls. B: assumes both readings rise with the total current; C: assumes the current in L$_1$ is unaffected (if $r$ were negligible, neither reading would change); D: treats the ammeter as measuring the total current.',
   fig=f)
e, R, RV = 6.0, 1.0e3, 10.0e6
I = e / (R + RV)
Vv = I * RV
mc(MT, 2, r'一名學生錯把一個電阻為 10 M$\Omega$ 的伏特計與一個 1.0 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。伏特計的讀數和電路中的電流約是多少？',
   r'A student wrongly connects a voltmeter of resistance 10 M$\Omega$ in series with a 1.0 k$\Omega$ resistor to a 6.0 V battery of negligible internal resistance. What are the voltmeter reading and the current in the circuit approximately?',
   ('6.0 V；0.60 $\\mu$A', '6.0 V; 0.60 $\\mu$A'),
   [('0 V；6.0 mA', '0 V; 6.0 mA'), ('6.0 V；6.0 mA', '6.0 V; 6.0 mA'), ('0 V；0.60 $\\mu$A', '0 V; 0.60 $\\mu$A')], 'D',
   r'$I=\dfrac{6.0}{10\times10^6+1000}\approx0.60\ \mu$A。伏特計兩端電壓 $=IR_V\approx%s$ V，幾乎是全部電池電壓。A、B：以 1.0 k$\Omega$ 計算電流，忽略了伏特計的電阻；C：誤以為電流極小便沒有讀數。' % sf(Vv, 2),
   r'$I=\dfrac{6.0}{10\times10^6+1000}\approx0.60\ \mu$A. The voltage across the voltmeter $=IR_V\approx%s$ V, almost the whole battery voltage. A, B: current found using 1.0 k$\Omega$ only, ignoring the voltmeter; C: wrongly thinks a tiny current gives no reading.' % sf(Vv, 2))

e, r_, RA = 1.5, 0.30, 0.050
I = e / (r_ + RA)
mc(MT, 2, r'一個電動勢為 1.5 V、內阻為 $0.30\,\Omega$ 的電池。一名學生錯把一個電阻為 $0.050\,\Omega$ 的安培計直接接在電池的兩端。安培計的讀數是多少？',
   r'A cell has an e.m.f. of 1.5 V and an internal resistance of $0.30\,\Omega$. A student wrongly connects an ammeter of resistance $0.050\,\Omega$ directly across the cell. What is the reading of the ammeter?',
   sf(I, 2) + ' A', [sf(e / RA, 2) + ' A', sf(e / r_, 2) + ' A', sf(e / (r_ - RA), 2) + ' A'], 'C',
   r'電路的總電阻只有內阻和安培計電阻：$I=\dfrac{1.5}{0.30+0.050}=%s$ A，電流很大，可能損壞安培計。A：忽略內阻；B：忽略安培計電阻；D：把兩個電阻相減。' % sf(I, 2),
   r'The only resistances are the internal resistance and the ammeter: $I=\dfrac{1.5}{0.30+0.050}=%s$ A, a large current that may damage the ammeter. A: internal resistance ignored; B: ammeter resistance ignored; D: resistances subtracted.' % sf(I, 2))

e, R, RV = 10.0, 2.0, 10.0
Rp = R * RV / (R + RV)
V = e * Rp / (R + Rp)
mc(MT, 2, r'兩個 2.0 M$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 10.0 V 電源。用一個電阻為 10 M$\Omega$ 的數字伏特計量度其中一個電阻器兩端的電壓。讀數是多少？',
   r'Two 2.0 M$\Omega$ resistors are connected in series to a 10.0 V supply of negligible internal resistance. A digital voltmeter of resistance 10 M$\Omega$ is used to measure the voltage across one of the resistors. What is the reading?',
   sf(V, 2) + ' V', ['5.0 V', sf(e * RV / (RV + R), 2) + ' V', sf(Rp, 2) + ' V'], 'B',
   r'並聯電阻 $=\dfrac{2.0\times10}{2.0+10}=%s$ M$\Omega$，讀數 $=10.0\times\dfrac{%s}{2.0+%s}=%s$ V。A：當伏特計是理想的；C：只用伏特計與一個電阻器分壓；D：把並聯電阻的數值當作讀數。' % (sf(Rp), sf(Rp), sf(Rp), sf(V, 2)),
   r'Parallel resistance $=\dfrac{2.0\times10}{2.0+10}=%s$ M$\Omega$, reading $=10.0\times\dfrac{%s}{2.0+%s}=%s$ V. A: voltmeter treated as ideal; C: divided the voltage between the voltmeter and one resistor only; D: took the value of the parallel resistance as the reading.' % (sf(Rp), sf(Rp), sf(Rp), sf(V, 2)))

mc(MT, 2, r'一個電阻不可略去的安培計串聯在一個由電池（內阻可略去不計）和電阻器 $R$ 組成的電路中。以下哪些敘述是正確的？\\(1) 安培計的讀數小於沒有接上安培計時電路中的電流。\\(2) 接上安培計後，$R$ 兩端的電壓減少。\\(3) $R$ 的電阻比安培計的電阻大得愈多，讀數愈準確。',
   r'An ammeter of non-negligible resistance is connected in series in a circuit consisting of a battery (of negligible internal resistance) and a resistor $R$. Which of the following statements are correct?\\(1) The ammeter reading is smaller than the current in the circuit without the ammeter.\\(2) After the ammeter is connected, the voltage across $R$ decreases.\\(3) The larger the resistance of $R$ compared with that of the ammeter, the more accurate the reading.',
   st('123'), [st('12'), st('13'), st('3')], 'D',
   r'(1) 正確：總電阻增加，電流減少。(2) 正確：安培計分得部分電壓，$R$ 兩端電壓 $=IR$ 減少。(3) 正確：$R\gg R_A$ 時，$R_A$ 對總電阻的影響很小。',
   r'(1) Correct: the total resistance increases, so the current decreases. (2) Correct: the ammeter takes part of the voltage, so the voltage $IR$ across $R$ decreases. (3) Correct: when $R\gg R_A$, $R_A$ hardly affects the total resistance.')

VL, VB, I = 3.0, 4.5, 0.30
R = (VB - VL) / I
f = PIC + bat(0, 5.4, 2.6, '') + W((0, 2.6), (0, 0)) + chain(0, 5.4, 0, [('L', 'L'), ('R', '$R$'), ('A',)]) + W((5.4, 0), (5.4, 2.6))
f += over(0.2, 1.6, 0, 'V', r'V$_1$', h=-1.2) + W((0, 2.6), (0, 3.7)) + E(0, 3.7, 5.4, 3.7, 'V', r'V$_2$') + W((5.4, 3.7), (5.4, 2.6)) + D((0, 2.6), (5.4, 2.6)) + END
mc(MT, 2, r'在圖示的電路中，電錶都是理想的。伏特計 V$_1$ 的讀數為 3.0 V，伏特計 V$_2$ 的讀數為 4.5 V，安培計的讀數為 0.30 A。電阻器 $R$ 的電阻是多少？',
   r'In the circuit shown, the meters are ideal. Voltmeter V$_1$ reads 3.0 V, voltmeter V$_2$ reads 4.5 V and the ammeter reads 0.30 A. What is the resistance of resistor $R$?',
   O(sf(R, 2)), [O(sf(VL / I, 2)), O(sf(VB / I, 2)), O(sf((VB + VL) / I, 2))], 'A',
   r'V$_2$ 量度電池兩端的電壓，V$_1$ 量度 L 兩端的電壓。$R$ 兩端電壓 $=4.5-3.0=1.5$ V，$R=\dfrac{1.5}{0.30}=%s\,\Omega$。B：求了 L 的電阻；C：求了總電阻；D：把兩個讀數相加。' % sf(R, 2),
   r'V$_2$ measures the battery voltage and V$_1$ the voltage across L. Voltage across $R=4.5-3.0=1.5$ V, $R=\dfrac{1.5}{0.30}=%s\,\Omega$. B: resistance of L; C: total resistance; D: readings added.' % sf(R, 2),
   fig=f)

e, r_, R, RA = 6.0, 1.5, 8.0, 0.50
I = e / (r_ + R + RA)
mc(MT, 2, r'一個電動勢為 6.0 V、內阻為 $1.5\,\Omega$ 的電池組接到一個 $8.0\,\Omega$ 電阻器。用一個電阻為 $0.50\,\Omega$ 的安培計與電阻器串聯以量度電流。安培計的讀數是多少？',
   r'A battery of e.m.f. 6.0 V and internal resistance $1.5\,\Omega$ is connected to an $8.0\,\Omega$ resistor. An ammeter of resistance $0.50\,\Omega$ is connected in series with the resistor to measure the current. What is the reading of the ammeter?',
   sf(I, 2) + ' A', [sf(e / (r_ + R), 2) + ' A', sf(e / R, 2) + ' A', sf(e / (R + RA), 2) + ' A'], 'C',
   r'$I=\dfrac{\varepsilon}{r+R+R_A}=\dfrac{6.0}{1.5+8.0+0.50}=%s$ A。A：當安培計是理想的；B：忽略內阻和安培計電阻；D：忽略內阻。' % sf(I, 2),
   r'$I=\dfrac{\varepsilon}{r+R+R_A}=\dfrac{6.0}{1.5+8.0+0.50}=%s$ A. A: ammeter treated as ideal; B: internal resistance and ammeter resistance ignored; D: internal resistance ignored.' % sf(I, 2))

mc(MT, 2, r'一個電池（內阻可略去不計）與兩個相同的電阻器 $R$ 串聯。以下哪些敘述是正確的？\\(1) 把一個實際伏特計接在其中一個電阻器兩端，電池輸出的電流會增加。\\(2) 把一個實際安培計串聯在電路中，電阻器兩端的電壓會減少。\\(3) 若伏特計的電阻等於 $R$，它的讀數等於原本電阻器兩端電壓的一半。',
   r'A battery (of negligible internal resistance) is connected in series with two identical resistors $R$. Which of the following statements are correct?\\(1) Connecting a real voltmeter across one resistor increases the current from the battery.\\(2) Connecting a real ammeter in series in the circuit reduces the voltage across the resistors.\\(3) If the resistance of the voltmeter equals $R$, its reading is half of the original voltage across the resistor.',
   st('12'), [st('1'), st('23'), st('123')], 'B',
   r'(1) 正確：並聯部分電阻減少，總電阻減少，電流增加。(2) 正確：總電阻增加，電流減少，$IR$ 減少。(3) 錯誤：並聯部分為 $\dfrac{R}{2}$，讀數 $=\dfrac{1}{3}\varepsilon$，是原本 $\dfrac{1}{2}\varepsilon$ 的 $\dfrac{2}{3}$。',
   r'(1) Correct: the parallel part has a smaller resistance, so the total resistance falls and the current rises. (2) Correct: the total resistance increases, the current falls, so $IR$ falls. (3) Wrong: the parallel part is $\dfrac{R}{2}$, so the reading $=\dfrac{1}{3}\varepsilon$, which is $\dfrac{2}{3}$ of the original $\dfrac{1}{2}\varepsilon$.')

f = PIC + bat(0, 6.0, 2.6, '6.0 V') + W((0, 2.6), (0, 0)) + chain(0, 6.0, 0, [('L', r'L$_1$'), ('L', r'L$_2$'), ('L', r'L$_3$')], below=True) + W((6.0, 0), (6.0, 2.6))
f += D((2.0, 0), (4.0, 0)) + N(2.0, 0.1, 'P') + N(4.0, 0.1, 'Q') + END
mc(MT, 2, r'三個燈泡 L$_1$、L$_2$ 和 L$_3$ 串聯，接到一個內阻可略去不計的 6.0 V 電池，如圖所示。三個燈泡都不亮。用理想伏特計量度，L$_1$ 兩端的讀數為零，P、Q 之間的讀數為 6.0 V。故障最可能是甚麼？',
   r'Three lamps L$_1$, L$_2$ and L$_3$ are connected in series to a 6.0 V battery of negligible internal resistance, as shown. None of the lamps lights up. Using an ideal voltmeter, the reading across L$_1$ is zero and the reading between P and Q is 6.0 V. What is the most likely fault?',
   ('L$_2$ 的燈絲燒斷', 'The filament of L$_2$ is broken'),
   [('L$_1$ 的燈絲燒斷', 'The filament of L$_1$ is broken'), ('L$_2$ 短路', 'L$_2$ is short-circuited'),
    ('L$_3$ 的燈絲燒斷', 'The filament of L$_3$ is broken')], 'D',
   r'電路沒有電流，所以完好的燈泡兩端沒有電壓（L$_1$ 讀數為零）。斷路處兩端經其他燈泡接到電池兩極，所以全部 6.0 V 出現在斷路的 L$_2$ 兩端。A、C：若 L$_1$ 或 L$_3$ 斷路，P、Q 之間讀數為零；B：若 L$_2$ 短路，L$_1$、L$_3$ 仍會亮。',
   r'There is no current, so a good lamp has no voltage across it (L$_1$ reads zero). The ends of the break are connected through the other lamps to the battery terminals, so the full 6.0 V appears across the open L$_2$. A, C: if L$_1$ or L$_3$ were open, the reading between P and Q would be zero; B: if L$_2$ were shorted, L$_1$ and L$_3$ would still light.',
   fig=f)

e, V, RV = 1.50, 1.44, 240.0
I = V / RV
r_ = (e - V) / I
mc(MT, 2, r'一個舊電池的電動勢為 1.50 V。把一個電阻為 $240\,\Omega$ 的指針式伏特計直接接在電池兩端，讀數為 1.44 V。電池的內阻是多少？',
   r'An old cell has an e.m.f. of 1.50 V. When a moving-coil voltmeter of resistance $240\,\Omega$ is connected directly across the cell, it reads 1.44 V. What is the internal resistance of the cell?',
   O(sf(r_, 2)), [O(sf((e - V) / (e / RV), 3)), O(sf(V / I / 10, 2)), O('0')], 'A',
   r'通過伏特計的電流 $I=\dfrac{1.44}{240}=%s$ A；內阻上的電壓 $=1.50-1.44=0.06$ V，$r=\dfrac{0.06}{%s}=%s\,\Omega$。B：以 $\dfrac{1.50}{240}$ 作電流；C：把伏特計電阻除以 10；D：誤以為伏特計讀數等於電動勢。' % (sf(I, 2), sf(I, 2), sf(r_, 2)),
   r'Current through the voltmeter $I=\dfrac{1.44}{240}=%s$ A; voltage across the internal resistance $=1.50-1.44=0.06$ V, $r=\dfrac{0.06}{%s}=%s\,\Omega$. B: used $\dfrac{1.50}{240}$ as the current; C: divided the voltmeter resistance by 10; D: wrongly assumes the voltmeter reads the e.m.f.' % (sf(I, 2), sf(I, 2), sf(r_, 2)))

e, RL, R = 6.0, 12.0, 18.0
f = PIC + bat(0, 4.8, 2.4, '6.0 V') + W((0, 2.4), (0, 0)) + chain(0, 4.8, 0, [('L', 'L'), ('R', '$R$')], below=True) + W((4.8, 0), (4.8, 2.4)) + over(2.6, 4.6, 0, 'A', h=1.1) + END
mc(MT, 2, r'一個電阻為 $12\,\Omega$ 的燈泡 L 與一個 $18\,\Omega$ 電阻器 $R$ 串聯，接到一個內阻可略去不計的 6.0 V 電池。一名學生錯把一個理想安培計接在 $R$ 兩端，如圖所示。安培計的讀數是多少？',
   r'A lamp L of resistance $12\,\Omega$ is connected in series with an $18\,\Omega$ resistor $R$ to a 6.0 V battery of negligible internal resistance. A student wrongly connects an ideal ammeter across $R$, as shown. What is the reading of the ammeter?',
   sf(e / RL, 2) + ' A', [sf(e / (RL + R), 2) + ' A', sf(e / R, 2) + ' A', '0'], 'C',
   r'理想安培計把 $R$ 短路，電流全部經安培計流過：$I=\dfrac{6.0}{12}=%s$ A（L 也會變亮）。A：以為電路不變；B：以 $R$ 計算；D：以為安培計並聯便沒有電流。' % sf(e / RL, 2),
   r'The ideal ammeter short-circuits $R$ and all the current passes through it: $I=\dfrac{6.0}{12}=%s$ A (L also becomes brighter). A: assumes the circuit is unchanged; B: used $R$; D: thinks no current flows in a meter connected in parallel.' % sf(e / RL, 2),
   fig=f)

e, r_, RV = 9.0, 2.0, 1000.0
V = e * RV / (RV + r_)
mc(MT, 2, r'一個電池的電動勢為 9.0 V，內阻為 $2.0\,\Omega$，沒有接上其他元件。把一個電阻為 $1000\,\Omega$ 的伏特計接在電池兩端。伏特計的讀數是多少？',
   r'A battery has an e.m.f. of 9.0 V and an internal resistance of $2.0\,\Omega$; nothing else is connected to it. A voltmeter of resistance $1000\,\Omega$ is connected across the battery. What is the reading of the voltmeter?',
   sf(V) + ' V', ['9.00 V', sf(e - 2.0 * e / 100, 3) + ' V', sf(e * r_ / (RV + r_), 2) + ' V'], 'D',
   r'伏特計吸取的電流 $I=\dfrac{9.0}{1000+2.0}$，讀數 $=9.0\times\dfrac{1000}{1002}=%s$ V，略小於電動勢。A：當伏特計是理想的；B：計算內阻電壓時把電流當作 0.09 A；C：算了內阻兩端的電壓。' % sf(V),
   r'The voltmeter draws $I=\dfrac{9.0}{1000+2.0}$, so the reading $=9.0\times\dfrac{1000}{1002}=%s$ V, slightly below the e.m.f. A: voltmeter treated as ideal; B: took the current as 0.09 A when finding the voltage across $r$; C: found the voltage across the internal resistance.' % sf(V))

# ---- 難 ----
e, R, RV = 9.0, 20.0, 20.0
Rp = R * RV / (R + RV)
V1 = e * Rp / (R + Rp)
mc(MT, 3, r'兩個 20 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。用同一個電阻為 20 k$\Omega$ 的伏特計先量度第一個電阻器兩端的電壓，再量度第二個電阻器兩端的電壓。兩個讀數之和是多少？',
   r'Two 20 k$\Omega$ resistors are connected in series to a 9.0 V battery of negligible internal resistance. The same voltmeter of resistance 20 k$\Omega$ is used to measure first the voltage across the first resistor and then that across the second resistor. What is the sum of the two readings?',
   sf(2 * V1, 2) + ' V', ['9.0 V', '4.5 V', sf(V1, 2) + ' V'], 'B',
   r'每次量度時，伏特計與一個電阻器並聯得 10 k$\Omega$，讀數 $=9.0\times\dfrac{10}{10+20}=%s$ V。兩個讀數之和 $=%s$ V，小於 9.0 V，因為每次接上伏特計都令被量度部分的電阻減少。A：當伏特計是理想的；C：當每次讀數為 2.25 V；D：只計了一個讀數。' % (sf(V1, 2), sf(2 * V1, 2)),
   r'Each time, the voltmeter in parallel with one resistor gives 10 k$\Omega$, so the reading $=9.0\times\dfrac{10}{10+20}=%s$ V. The sum $=%s$ V, less than 9.0 V, because connecting the voltmeter lowers the resistance of the part measured. A: voltmeter treated as ideal; C: took each reading as 2.25 V; D: only one reading counted.' % (sf(V1, 2), sf(2 * V1, 2)))

e, R1, R2, RV = 6.0, 100.0, 200.0, 200.0
Rp = R2 * RV / (R2 + RV)
I = e / (R1 + Rp)
V = I * Rp
f = PIC + bat(0, 5.4, 2.6, '6.0 V') + E(0, 2.6, 0, 0, 'A', '', True) + chain(0, 5.4, 0, [('R', O('100')), ('R', O('200'))]) + W((5.4, 0), (5.4, 2.6)) + over(3.0, 5.2, 0, 'V', h=-1.2) + END
mc(MT, 3, r'一個 $100\,\Omega$ 電阻器和一個 $200\,\Omega$ 電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。主線上的安培計是理想的；一個電阻為 $200\,\Omega$ 的伏特計接在 $200\,\Omega$ 電阻器兩端，如圖所示。安培計的讀數和伏特計的讀數分別是多少？',
   r'A $100\,\Omega$ resistor and a $200\,\Omega$ resistor are connected in series to a 6.0 V battery of negligible internal resistance. The ammeter in the main circuit is ideal; a voltmeter of resistance $200\,\Omega$ is connected across the $200\,\Omega$ resistor, as shown. What are the readings of the ammeter and the voltmeter respectively?',
   ('%s A；%s V' % (sf(I, 2), sf(V, 2)), '%s A; %s V' % (sf(I, 2), sf(V, 2))),
   [('0.020 A；4.0 V', '0.020 A; 4.0 V'), ('0.020 A；%s V' % sf(V, 2), '0.020 A; %s V' % sf(V, 2)), ('%s A；4.0 V' % sf(I, 2), '%s A; 4.0 V' % sf(I, 2))], 'C',
   r'伏特計與 $200\,\Omega$ 並聯得 $100\,\Omega$，總電阻 $=200\,\Omega$，$I=\dfrac{6.0}{200}=%s$ A，伏特計讀數 $=%s\times100=%s$ V。A：當伏特計是理想的；B：只考慮伏特計對電壓的影響，忽略主線電流增加；D：只考慮電流改變。' % (sf(I, 2), sf(I, 2), sf(V, 2)),
   r'The voltmeter in parallel with $200\,\Omega$ gives $100\,\Omega$; total resistance $=200\,\Omega$, $I=\dfrac{6.0}{200}=%s$ A and the voltmeter reads $%s\times100=%s$ V. A: voltmeter treated as ideal; B: ignores the increase in the main current; D: considers only the change in current.' % (sf(I, 2), sf(I, 2), sf(V, 2)),
   fig=f)

mc(MT, 3, r'把一個電阻為 $R_V$ 的伏特計直接接在一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池兩端（沒有其他元件）。以下哪些敘述是正確的？\\(1) 伏特計的讀數小於 $\varepsilon$。\\(2) 若 $r$ 較大，讀數與 $\varepsilon$ 的差距較大。\\(3) 若 $R_V=r$，讀數為 $\dfrac{\varepsilon}{2}$。',
   r'A voltmeter of resistance $R_V$ is connected directly across a cell of e.m.f. $\varepsilon$ and internal resistance $r$ (nothing else is connected). Which of the following statements are correct?\\(1) The voltmeter reading is less than $\varepsilon$.\\(2) If $r$ is larger, the reading differs more from $\varepsilon$.\\(3) If $R_V=r$, the reading is $\dfrac{\varepsilon}{2}$.',
   st('123'), [st('1'), st('12'), st('23')], 'A',
   r'伏特計吸取電流 $I=\dfrac{\varepsilon}{R_V+r}$，讀數 $=\varepsilon\dfrac{R_V}{R_V+r}$。(1) 正確：讀數 $<\varepsilon$。(2) 正確：$r$ 愈大，$\dfrac{R_V}{R_V+r}$ 愈小。(3) 正確：$R_V=r$ 時讀數 $=\dfrac{\varepsilon}{2}$。',
   r'The voltmeter draws $I=\dfrac{\varepsilon}{R_V+r}$, so the reading $=\varepsilon\dfrac{R_V}{R_V+r}$. (1) Correct: reading $<\varepsilon$. (2) Correct: a larger $r$ makes $\dfrac{R_V}{R_V+r}$ smaller. (3) Correct: when $R_V=r$ the reading $=\dfrac{\varepsilon}{2}$.')

e, R, I1 = 6.0, 10.0, 0.50
RA = e / I1 - R
I2 = e / (R + 2 * RA)
mc(MT, 3, r'一個 $10\,\Omega$ 電阻器與一個安培計串聯，接到一個內阻可略去不計的 6.0 V 電池，安培計的讀數為 0.50 A。若再把一個相同的安培計串聯在電路中，每個安培計的讀數是多少？',
   r'A $10\,\Omega$ resistor is connected in series with an ammeter to a 6.0 V battery of negligible internal resistance, and the ammeter reads 0.50 A. If another identical ammeter is also connected in series in the circuit, what is the reading of each ammeter?',
   sf(I2, 2) + ' A', ['0.50 A', '0.25 A', sf(e / (R + RA / 2), 2) + ' A'], 'C',
   r'$R+R_A=\dfrac{6.0}{0.50}=12\,\Omega$，所以 $R_A=%s\,\Omega$。兩個安培計串聯：$I=\dfrac{6.0}{10+2(%s)}=%s$ A。A：當安培計是理想的；B：誤以為兩個安培計平分電流；D：把兩個安培計當作並聯。' % (sf(RA, 2), sf(RA, 2), sf(I2, 2)),
   r'$R+R_A=\dfrac{6.0}{0.50}=12\,\Omega$, so $R_A=%s\,\Omega$. With two ammeters in series: $I=\dfrac{6.0}{10+2(%s)}=%s$ A. A: ammeters treated as ideal; B: wrongly thinks the two ammeters share the current; D: treated the ammeters as in parallel.' % (sf(RA, 2), sf(RA, 2), sf(I2, 2)))

e, R, RA = 2.0, 4.0, 1.0
Imain = e / (R / 2 + RA)
Ibr = e / (R + RA)
mc(MT, 3, r'兩個 $4.0\,\Omega$ 電阻器並聯，接到一個內阻可略去不計的 2.0 V 電池。一名學生有一個電阻為 $1.0\,\Omega$ 的安培計。若把安培計接在主線上，讀數為 $I_1$；若改把安培計接在其中一條支路上，讀數為 $I_2$。$I_1$ 和 $I_2$ 分別是多少？',
   r'Two $4.0\,\Omega$ resistors are connected in parallel to a 2.0 V battery of negligible internal resistance. A student has an ammeter of resistance $1.0\,\Omega$. With the ammeter in the main circuit, the reading is $I_1$; with the ammeter in one of the branches instead, the reading is $I_2$. What are $I_1$ and $I_2$ respectively?',
   ('$I_1=%s$ A，$I_2=%s$ A' % (sf(Imain, 2), sf(Ibr, 2)), '$I_1=%s$ A, $I_2=%s$ A' % (sf(Imain, 2), sf(Ibr, 2))),
   [('$I_1=1.0$ A，$I_2=0.50$ A', '$I_1=1.0$ A, $I_2=0.50$ A'), ('$I_1=%s$ A，$I_2=%s$ A' % (sf(Imain, 2), sf(Imain / 2, 2)), '$I_1=%s$ A, $I_2=%s$ A' % (sf(Imain, 2), sf(Imain / 2, 2))),
    ('$I_1=1.0$ A，$I_2=%s$ A' % sf(Ibr, 2), '$I_1=1.0$ A, $I_2=%s$ A' % sf(Ibr, 2))], 'D',
   r'主線：$I_1=\dfrac{2.0}{2.0+1.0}=%s$ A。支路：安培計只與該支路的電阻器串聯，該支路兩端電壓仍是 2.0 V，$I_2=\dfrac{2.0}{4.0+1.0}=%s$ A。A：當安培計是理想的；B：以為支路電流是主線電流的一半；C：只在支路考慮安培計電阻。' % (sf(Imain, 2), sf(Ibr, 2)),
   r'Main circuit: $I_1=\dfrac{2.0}{2.0+1.0}=%s$ A. Branch: the ammeter is in series with that resistor only, and the branch still has 2.0 V across it, so $I_2=\dfrac{2.0}{4.0+1.0}=%s$ A. A: ammeter treated as ideal; B: assumed the branch current is half of the main current; C: ammeter resistance considered only in the branch.' % (sf(Imain, 2), sf(Ibr, 2)))

RL, RA, I = 6.0, 0.50, 0.50
Vread = I * (RL + RA)
Pm, Pt = Vread * I, I * I * RL
pe = (Pm - Pt) / Pt * 100
f = PIC + bat(0, 4.8, 2.6, '') + W((0, 2.6), (0, 0)) + chain(0, 4.8, 0, [('L', 'L'), ('A',)]) + W((4.8, 0), (4.8, 2.6)) + over(0.2, 4.6, 0, 'V', h=-1.2) + END
mc(MT, 3, r'一名學生用圖示的電路量度燈泡 L 的功率，伏特計接在 L 與安培計的串聯組合兩端。伏特計是理想的，安培計的電阻為 $0.50\,\Omega$。L 的電阻為 $6.0\,\Omega$，安培計的讀數為 0.50 A。由「伏特計讀數 × 安培計讀數」得出的功率比 L 的真實功率大多少個百分比？',
   r'A student uses the circuit shown to measure the power of lamp L, with the voltmeter connected across L and the ammeter together in series. The voltmeter is ideal and the ammeter has a resistance of $0.50\,\Omega$. L has a resistance of $6.0\,\Omega$ and the ammeter reads 0.50 A. By what percentage is the power found from ‘voltmeter reading × ammeter reading’ larger than the true power of L?',
   sf(pe, 2) + r'\%', [sf(RA / (RL + RA) * 100, 2) + r'\%', sf(pe * 2, 2) + r'\%', '0.50\\%'], 'B',
   r'伏特計讀數 $=0.50\times(6.0+0.50)=%s$ V，所得功率 $=%s\times0.50=%s$ W；真實功率 $=0.50^2\times6.0=%s$ W。百分比 $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$。A：以總電阻作分母；C：多乘了 2；D：把 $0.50\,\Omega$ 直接當作百分比。' % (sf(Vread), sf(Vread), sf(Pm, 4), sf(Pt), sf(Pm, 4), sf(Pt), sf(Pt), sf(pe, 2)),
   r'Voltmeter reading $=0.50\times(6.0+0.50)=%s$ V, measured power $=%s\times0.50=%s$ W; true power $=0.50^2\times6.0=%s$ W. Percentage $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$. A: used the total resistance as the denominator; C: wrongly doubled; D: took $0.50\,\Omega$ directly as a percentage.' % (sf(Vread), sf(Vread), sf(Pm, 4), sf(Pt), sf(Pm, 4), sf(Pt), sf(Pt), sf(pe, 2)),
   fig=f)
# =====================================================================
# SQ：電錶（20 題）
# =====================================================================
# ---- 易 ----
f = PIC + bat(0, 5.4, 2.6, '6.0 V') + W((0, 2.6), (0, 0)) + chain(0, 5.4, 0, [('M:X',), ('L', 'L'), ('R', '$R$')]) + W((5.4, 0), (5.4, 2.6)) + over(2.0, 3.4, 0, 'M:Y', h=-1.2) + END
sq(MT, 1, r'一名學生用圖示的電路研究燈泡 L。電池的內阻可略去不計。X 和 Y 是兩個電錶，用來量度通過 L 的電流及 L 兩端的電壓。',
   r'A student uses the circuit shown to study lamp L. The internal resistance of the battery is negligible. X and Y are two meters used to measure the current through L and the voltage across L.',
   [P(1, 2, r'指出 X 和 Y 分別是甚麼電錶。', r'State what type of meter X and Y are respectively.',
      r'X：安培計；Y：伏特計', r'X: ammeter; Y: voltmeter', '1'),
    P(1, 2, r'解釋為何 X 要與 L 串聯。', r'Explain why X has to be connected in series with L.',
      r'串聯時通過 X 的電流與通過 L 的電流相同。', r'In series, the current through X is the same as that through L.', '1'),
    P(2, 3, r'若該學生把兩個電錶對調了，L 會怎樣？解釋你的答案。', r'If the student swapped the two meters, what would happen to L? Explain your answer.',
      r'L 不亮／幾乎不亮。 \quad 1\\伏特計（電阻極大）串聯在電路中，電流幾乎為零。 \quad 1',
      r'L does not light up / hardly lights up. \quad 1\\The voltmeter (very large resistance) is then in series, so the current is almost zero. \quad 1', '1+1')],
   fig=f)

f = PIC + bat(0, 6, 3.2, '') + E(0, 3.2, 0, 1.0, 'A', r'A$_1$', True) + W((0, 1.0), (1.2, 1.0)) + PAR(1.2, 4.8, 1.0, [('L', r'L$_1$'), ('A', r'A$_2$')], [('L', r'L$_2$'), None]) + W((4.8, 1.0), (6, 1.0), (6, 3.2)) + END
I1, I2, V = 0.90, 0.35, 6.0
sq(MT, 1, r'在圖示的電路中，兩個燈泡 L$_1$ 和 L$_2$ 並聯，接到一個內阻可略去不計的電池。安培計都是理想的。A$_1$ 的讀數為 0.90 A，A$_2$ 的讀數為 0.35 A。一個理想伏特計接在 L$_2$ 兩端時，讀數為 6.0 V。',
   r'In the circuit shown, two lamps L$_1$ and L$_2$ are connected in parallel to a battery of negligible internal resistance. The ammeters are ideal. A$_1$ reads 0.90 A and A$_2$ reads 0.35 A. When an ideal voltmeter is connected across L$_2$, it reads 6.0 V.',
   [P(2, 2, r'求通過 L$_2$ 的電流。', r'Find the current through L$_2$.',
      r'$I_2=0.90-0.35$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1 - I2, 2), r'$I_2=0.90-0.35$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1 - I2, 2), '1M+1A'),
    P(1, 1, r'電池的電壓是多少？', r'What is the voltage of the battery?', r'6.0 V（並聯元件兩端電壓相同）', r'6.0 V (parallel components have the same voltage)', '1'),
    P(2, 2, r'求 L$_2$ 的電阻。', r'Find the resistance of L$_2$.',
      r'$R=\dfrac{6.0}{%s}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % (sf(I1 - I2, 2), sf(V / (I1 - I2), 3)),
      r'$R=\dfrac{6.0}{%s}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % (sf(I1 - I2, 2), sf(V / (I1 - I2), 3)), '1M+1A')],
   fig=f)

rows = [('量程', ['2 V', '20 V', '200 V'])]
rows_en = [('Range', ['2 V', '20 V', '200 V'])]
sq(MT, 1, r'一個數字萬用電錶有電壓檔和電流檔。電壓檔的量程如下表所示。一名學生要量度一個 9 V 電池組兩端的電壓，以及通過一個燈泡的電流。',
   r'A digital multimeter has voltage ranges and current ranges. The voltage ranges are shown in the table. A student wants to measure the voltage across a 9 V battery and the current through a lamp.',
   [P(1, 1, r'量度電池組兩端的電壓時，應選用哪一個電壓量程？', r'Which voltage range should be chosen to measure the voltage across the battery?',
      r'20 V', r'20 V', '1'),
    P(2, 3, r'描述如何把電錶接入電路以量度通過燈泡的電流。', r'Describe how the meter should be connected to measure the current through the lamp.',
      r'調至電流檔。 \quad 1\\把電錶與燈泡串聯（斷開電路，把電錶接在缺口處）。 \quad 1',
      r'Set it to a current range. \quad 1\\Connect the meter in series with the lamp (break the circuit and connect the meter across the gap). \quad 1', '1+1'),
    P(2, 3, r'若電錶仍在電流檔，卻被直接接在電池組兩端，會有甚麼後果？解釋你的答案。', r'If the meter, still on a current range, is connected directly across the battery, what will happen? Explain your answer.',
      r'電流檔的電阻極小，接在電池兩端相當於短路。 \quad 1\\電流非常大，可能損壞電錶或令電池很快耗電／變熱。 \quad 1',
      r'On a current range the meter has a very small resistance, so it short-circuits the battery. \quad 1\\The current is very large and may damage the meter or make the battery run down quickly / heat up. \quad 1', '1+1')],
   fig_zh=table(rows, cw=1.5, hw=1.8), fig_en=table(rows_en, cw=1.5, hw=1.8))

e, V1, I = 9.0, 3.0, 0.20
f = PIC + bat(0, 5.0, 2.6, '9.0 V') + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [('R', r'$R_1$'), ('R', r'$R_2$')]) + E(5.0, 0, 5.0, 2.6, 'A', '', True)
f += over(0.2, 2.3, 0, 'V', r'V$_1$', h=-1.2) + over(2.7, 4.8, 0, 'V', r'V$_2$', h=-1.2) + END
sq(MT, 1, r'在圖示的電路中，電阻器 $R_1$ 和 $R_2$ 串聯，接到一個內阻可略去不計的 9.0 V 電池。電錶都是理想的。V$_1$ 的讀數為 3.0 V，安培計的讀數為 0.20 A。',
   r'In the circuit shown, resistors $R_1$ and $R_2$ are connected in series to a 9.0 V battery of negligible internal resistance. The meters are ideal. V$_1$ reads 3.0 V and the ammeter reads 0.20 A.',
   [P(1, 1, r'V$_2$ 的讀數是多少？', r'What is the reading of V$_2$?', r'$9.0-3.0=%s$ V' % sf(e - V1, 2), r'$9.0-3.0=%s$ V' % sf(e - V1, 2), '1'),
    P(2, 3, r'求 $R_1$ 和 $R_2$ 的電阻。', r'Find the resistances of $R_1$ and $R_2$.',
      r'$R_1=\dfrac{3.0}{0.20}=%s\,\Omega$ \quad 1\\$R_2=\dfrac{%s}{0.20}=%s\,\Omega$ \quad 1' % (sf(V1 / I, 2), sf(e - V1, 2), sf((e - V1) / I, 2)),
      r'$R_1=\dfrac{3.0}{0.20}=%s\,\Omega$ \quad 1\\$R_2=\dfrac{%s}{0.20}=%s\,\Omega$ \quad 1' % (sf(V1 / I, 2), sf(e - V1, 2), sf((e - V1) / I, 2)), '1+1'),
    P(1, 2, r'若把 V$_1$ 改接在安培計兩端，它的讀數是多少？簡略解釋。', r'If V$_1$ is reconnected across the ammeter, what will its reading be? Explain briefly.',
      r'零，因為理想安培計的電阻為零（$V=IR=0$）。', r'Zero, because an ideal ammeter has zero resistance ($V=IR=0$).', '1')],
   fig=f)

e, I1, I2, VL = 4.5, 0.60, 0.25, 1.5
f = PIC + bat(0, 3.3, 3.4, '4.5 V') + E(3.3, 3.4, 6.6, 3.4, 'A', r'A$_1$') + W((0, 3.4), (0, 1.2)) + chain(0, 2.6, 1.2, [('L', r'L$_1$')], below=True) + PAR(2.6, 5.8, 1.2, [('L', r'L$_2$'), ('A', r'A$_2$')], [('L', r'L$_3$'), None]) + W((5.8, 1.2), (6.6, 1.2), (6.6, 3.4))
f += W((0.4, 1.2), (0.4, 2.45)) + E(0.4, 2.45, 2.2, 2.45, 'V') + W((2.2, 2.45), (2.2, 1.2)) + D((0.4, 1.2), (2.2, 1.2)) + END
sq(MT, 1, r'在圖示的電路中，4.5 V 電池的內阻可略去不計，電錶都是理想的。A$_1$ 的讀數為 0.60 A，A$_2$ 的讀數為 0.25 A，伏特計的讀數為 1.5 V。',
   r'In the circuit shown, the 4.5 V battery has negligible internal resistance and the meters are ideal. A$_1$ reads 0.60 A, A$_2$ reads 0.25 A and the voltmeter reads 1.5 V.',
   [P(1, 2, r'求通過 L$_3$ 的電流。', r'Find the current through L$_3$.', r'$0.60-0.25=%s$ A' % sf(I1 - I2, 2), r'$0.60-0.25=%s$ A' % sf(I1 - I2, 2), '1'),
    P(1, 2, r'求 L$_2$ 兩端的電壓。', r'Find the voltage across L$_2$.', r'$4.5-1.5=%s$ V' % sf(e - VL, 2), r'$4.5-1.5=%s$ V' % sf(e - VL, 2), '1'),
    P(2, 2, r'求 L$_1$ 的電阻。', r'Find the resistance of L$_1$.',
      r'$R=\dfrac{1.5}{0.60}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % sf(VL / I1, 2), r'$R=\dfrac{1.5}{0.60}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % sf(VL / I1, 2), '1M+1A'),
    P(1, 2, r'若把 A$_1$ 移到 L$_1$ 與並聯部分之間，它的讀數會怎樣？', r'If A$_1$ is moved to between L$_1$ and the parallel part, how will its reading change?',
      r'不變（串聯部分各點電流相同）', r'Unchanged (the current is the same at every point in the series part)', '1')],
   fig=f)

# ---- 中 ----
e, R, RV = 12.0, 60.0, 120.0
Rp = R * RV / (R + RV)
V = e * Rp / (R + Rp)
f = PIC + bat(0, 5.0, 2.6, '12 V') + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [('R', r'$R_1$'), ('R', r'$R_2$')]) + W((5.0, 0), (5.0, 2.6)) + over(2.7, 4.8, 0, 'V', h=-1.2) + END
sq(MT, 2, r'兩個 60 k$\Omega$ 電阻器 $R_1$ 和 $R_2$ 串聯，接到一個內阻可略去不計的 12 V 電池。一個電阻為 120 k$\Omega$ 的伏特計接在 $R_2$ 兩端，如圖所示。',
   r'Two 60 k$\Omega$ resistors $R_1$ and $R_2$ are connected in series to a 12 V battery of negligible internal resistance. A voltmeter of resistance 120 k$\Omega$ is connected across $R_2$, as shown.',
   [P(1, 1, r'沒有接上伏特計時，$R_2$ 兩端的電壓是多少？', r'What is the voltage across $R_2$ before the voltmeter is connected?', r'6.0 V', r'6.0 V', '1'),
    P(2, 3, r'求伏特計的讀數。', r'Find the reading of the voltmeter.',
      r'並聯電阻 $=\dfrac{60\times120}{60+120}=%s$ k$\Omega$ \quad 1M\\讀數 $=12\times\dfrac{%s}{60+%s}=%s$ V \quad 1A' % (sf(Rp, 2), sf(Rp, 2), sf(Rp, 2), sf(V, 2)),
      r'Parallel resistance $=\dfrac{60\times120}{60+120}=%s$ k$\Omega$ \quad 1M\\Reading $=12\times\dfrac{%s}{60+%s}=%s$ V \quad 1A' % (sf(Rp, 2), sf(Rp, 2), sf(Rp, 2), sf(V, 2)), '1M+1A'),
    P(2, 3, r'解釋為何讀數小於 (a) 的答案。', r'Explain why the reading is smaller than the answer to (a).',
      r'伏特計與 $R_2$ 並聯，令該部分的電阻減少。 \quad 1\\串聯電路按電阻分壓，所以 $R_2$ 兩端分得的電壓減少。 \quad 1',
      r'The voltmeter in parallel with $R_2$ reduces the resistance of that part. \quad 1\\The voltage in a series circuit is shared in proportion to resistance, so the voltage across $R_2$ falls. \quad 1', '1+1'),
    P(1, 2, r'建議一個方法，使讀數更接近 (a) 的答案。', r'Suggest a way to make the reading closer to the answer to (a).',
      r'改用電阻遠大於 60 k$\Omega$ 的伏特計（例如數字伏特計）。', r'Use a voltmeter with resistance much larger than 60 k$\Omega$ (e.g. a digital voltmeter).', '1')],
   fig=f)

e, R, RA = 1.5, 2.0, 0.25
I0, I1 = e / R, e / (R + RA)
pe = (I0 - I1) / I0 * 100
f = PIC + bat(0, 4.4, 2.4, '1.5 V') + W((0, 2.4), (0, 0)) + chain(0, 4.4, 0, [('R', O('2.0')), ('A',)], below=True) + W((4.4, 0), (4.4, 2.4)) + END
sq(MT, 2, r'一個 $2.0\,\Omega$ 電阻器接到一個內阻可略去不計的 1.5 V 電池。一個電阻為 $0.25\,\Omega$ 的安培計與電阻器串聯，如圖所示。',
   r'A $2.0\,\Omega$ resistor is connected to a 1.5 V cell of negligible internal resistance. An ammeter of resistance $0.25\,\Omega$ is connected in series with the resistor, as shown.',
   [P(1, 2, r'沒有接上安培計時，電路中的電流是多少？', r'What is the current in the circuit without the ammeter?', r'$\dfrac{1.5}{2.0}=%s$ A' % sf(I0, 2), r'$\dfrac{1.5}{2.0}=%s$ A' % sf(I0, 2), '1'),
    P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
      r'$I=\dfrac{1.5}{2.0+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1), r'$I=\dfrac{1.5}{2.0+0.25}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1), '1M+1A'),
    P(1, 2, r'求讀數的百分誤差。', r'Find the percentage error of the reading.',
      r'$\dfrac{%s-%s}{%s}\times100\%%=%s\%%$' % (sf(I0, 2), sf(I1), sf(I0, 2), sf(pe, 2)), r'$\dfrac{%s-%s}{%s}\times100\%%=%s\%%$' % (sf(I0, 2), sf(I1), sf(I0, 2), sf(pe, 2)), '1'),
    P(1, 2, r'若電阻器的電阻為 $200\,\Omega$，同一個安培計造成的百分誤差會較大還是較小？', r'If the resistor had a resistance of $200\,\Omega$, would the percentage error caused by the same ammeter be larger or smaller?',
      r'較小，因為 $0.25\,\Omega$ 只佔總電阻很小的比例。', r'Smaller, because $0.25\,\Omega$ is only a very small fraction of the total resistance.', '1')],
   fig=f)

V, I, RV = 4.80, 0.0250, 10.0e3
Rm = V / I
Iv = V / RV
Rt = V / (I - Iv)
f = PIC + bat(0, 4.8, 2.6, '') + W((0, 2.6), (0, 0)) + chain(0, 4.8, 0, [('R', '$R$'), ('A',)]) + W((4.8, 0), (4.8, 2.6)) + over(0.2, 2.2, 0, 'V', h=-1.2) + END
sq(MT, 2, r'一名學生用圖示的電路量度電阻器 $R$ 的電阻。伏特計只接在 $R$ 兩端，它的電阻為 10 k$\Omega$；安培計是理想的。伏特計的讀數為 4.80 V，安培計的讀數為 25.0 mA。',
   r'A student uses the circuit shown to measure the resistance of resistor $R$. The voltmeter is connected across $R$ only and has a resistance of 10 k$\Omega$; the ammeter is ideal. The voltmeter reads 4.80 V and the ammeter reads 25.0 mA.',
   [P(1, 2, r'求 $\dfrac{\text{伏特計讀數}}{\text{安培計讀數}}$。', r'Find $\dfrac{\text{voltmeter reading}}{\text{ammeter reading}}$.',
      r'$\dfrac{4.80}{0.0250}=%s\,\Omega$' % sf(Rm), r'$\dfrac{4.80}{0.0250}=%s\,\Omega$' % sf(Rm), '1'),
    P(1, 2, r'求通過伏特計的電流。', r'Find the current through the voltmeter.',
      r'$\dfrac{4.80}{10\times10^3}=%s$ mA' % sf(Iv * 1e3, 2), r'$\dfrac{4.80}{10\times10^3}=%s$ mA' % sf(Iv * 1e3, 2), '1'),
    P(2, 3, r'求 $R$ 的真實電阻。', r'Find the true resistance of $R$.',
      r'通過 $R$ 的電流 $=25.0-%s=%s$ mA \quad 1M\\$R=\dfrac{4.80}{%s\times10^{-3}}=%s\,\Omega$ \quad 1A' % (sf(Iv * 1e3, 2), sf((I - Iv) * 1e3), sf((I - Iv) * 1e3), sf(Rt)),
      r'Current through $R=25.0-%s=%s$ mA \quad 1M\\$R=\dfrac{4.80}{%s\times10^{-3}}=%s\,\Omega$ \quad 1A' % (sf(Iv * 1e3, 2), sf((I - Iv) * 1e3), sf((I - Iv) * 1e3), sf(Rt)), '1M+1A'),
    P(1, 2, r'解釋為何 (a) 的數值小於真實值。', r'Explain why the value in (a) is smaller than the true value.',
      r'安培計量度的是通過 $R$ 和伏特計的總電流，比通過 $R$ 的電流大。', r'The ammeter measures the total current through $R$ and the voltmeter, which is larger than the current through $R$.', '1')],
   fig=f)

V, I, RA = 3.00, 0.120, 0.50
Rm = V / I
f = PIC + bat(0, 4.8, 2.6, '') + W((0, 2.6), (0, 0)) + chain(0, 4.8, 0, [('R', '$R$'), ('A',)]) + W((4.8, 0), (4.8, 2.6)) + over(0.2, 4.6, 0, 'V', h=-1.2) + END
sq(MT, 2, r'另一名學生用圖示的電路量度一個小電阻 $R$，伏特計接在 $R$ 與安培計的串聯組合兩端。伏特計是理想的，安培計的電阻為 $0.50\,\Omega$。伏特計的讀數為 3.00 V，安培計的讀數為 0.120 A。',
   r'Another student uses the circuit shown to measure a small resistance $R$, with the voltmeter connected across $R$ and the ammeter together. The voltmeter is ideal and the ammeter has a resistance of $0.50\,\Omega$. The voltmeter reads 3.00 V and the ammeter reads 0.120 A.',
   [P(1, 2, r'求 $\dfrac{\text{伏特計讀數}}{\text{安培計讀數}}$。', r'Find $\dfrac{\text{voltmeter reading}}{\text{ammeter reading}}$.',
      r'$\dfrac{3.00}{0.120}=%s\,\Omega$' % sf(Rm), r'$\dfrac{3.00}{0.120}=%s\,\Omega$' % sf(Rm), '1'),
    P(1, 2, r'求 $R$ 的真實電阻。', r'Find the true resistance of $R$.',
      r'$R=%s-0.50=%s\,\Omega$' % (sf(Rm), sf(Rm - RA)), r'$R=%s-0.50=%s\,\Omega$' % (sf(Rm), sf(Rm - RA)), '1'),
    P(2, 3, r'若改為把伏特計只接在 $R$ 兩端，並換用一個電阻為 10 k$\Omega$ 的伏特計，哪一種接法量度這個電阻器較準確？解釋你的答案。',
      r'If instead the voltmeter is connected across $R$ only, using a voltmeter of resistance 10 k$\Omega$, which connection measures this resistor more accurately? Explain your answer.',
      r'只接在 $R$ 兩端的接法較準確。 \quad 1\\$R$（約 $25\,\Omega$）遠小於 10 k$\Omega$，通過伏特計的電流可略；而 $0.50\,\Omega$ 約佔 $R$ 的 2\%，誤差較大。 \quad 1',
      r'Connecting across $R$ only is more accurate. \quad 1\\$R$ (about $25\,\Omega$) is much smaller than 10 k$\Omega$, so the voltmeter current is negligible; while $0.50\,\Omega$ is about 2\% of $R$, a larger error. \quad 1', '1+1')],
   fig=f)

e, R = 10.0, 100.0
rvs = [100.0, 1000.0, 10000.0]
reads = [e * (R * x / (R + x)) / (R + R * x / (R + x)) for x in rvs]
rv4 = 200.0
r4 = e * (R * rv4 / (R + rv4)) / (R + R * rv4 / (R + rv4))
rows = [(r'伏特計電阻 / k$\Omega$', ['100', '1000', '10\\,000']), ('讀數 / V', [sf(x) for x in reads])]
rows_en = [(r'Voltmeter resistance / k$\Omega$', ['100', '1000', '10\\,000']), ('Reading / V', [sf(x) for x in reads])]
sq(MT, 2, r'兩個 100 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 10.0 V 電源。一名學生用三個電阻不同的伏特計，逐一量度其中一個電阻器兩端的電壓，結果如下表所示。',
   r'Two 100 k$\Omega$ resistors are connected in series to a 10.0 V supply of negligible internal resistance. A student uses three voltmeters of different resistances, one at a time, to measure the voltage across one of the resistors. The results are shown in the table.',
   [P(1, 1, r'沒有接上伏特計時，該電阻器兩端的電壓是多少？', r'What is the voltage across the resistor without any voltmeter?', r'5.00 V', r'5.00 V', '1'),
    P(2, 3, r'描述並解釋讀數隨伏特計電阻的變化。', r'Describe and explain how the reading varies with the resistance of the voltmeter.',
      r'伏特計電阻愈大，讀數愈大，愈接近 5.00 V。 \quad 1\\電阻愈大，伏特計吸取的電流愈小，對並聯部分電阻的影響愈小。 \quad 1',
      r'The larger the voltmeter resistance, the larger the reading and the closer it is to 5.00 V. \quad 1\\A larger resistance draws less current and changes the resistance of the parallel part less. \quad 1', '1+1'),
    P(2, 3, r'計算用電阻為 200 k$\Omega$ 的伏特計量度時的讀數。', r'Calculate the reading with a voltmeter of resistance 200 k$\Omega$.',
      r'並聯電阻 $=\dfrac{100\times200}{300}=%s$ k$\Omega$ \quad 1M\\讀數 $=10.0\times\dfrac{%s}{100+%s}=%s$ V \quad 1A' % (sf(R * rv4 / (R + rv4)), sf(R * rv4 / (R + rv4)), sf(R * rv4 / (R + rv4)), sf(r4)),
      r'Parallel resistance $=\dfrac{100\times200}{300}=%s$ k$\Omega$ \quad 1M\\Reading $=10.0\times\dfrac{%s}{100+%s}=%s$ V \quad 1A' % (sf(R * rv4 / (R + rv4)), sf(R * rv4 / (R + rv4)), sf(R * rv4 / (R + rv4)), sf(r4)), '1M+1A')],
   fig_zh=table(rows, cw=1.6, hw=3.4), fig_en=table(rows_en, cw=1.6, hw=4.6))

e, RL, R = 6.0, 12.0, 6.0
I = e / (RL + R)
f = PIC + bat(0, 6.0, 2.6, '6.0 V') + W((0, 2.6), (0, 0)) + chain(0, 6.0, 0, [None, ('L', 'L'), ('V',), ('R', O('6.0'))], below=True) + W((6.0, 0), (6.0, 2.6)) + over(1.6, 2.9, 0, 'A', h=1.1) + END
sq(MT, 2, r'一個電阻為 $12\,\Omega$ 的燈泡 L 與一個 $6.0\,\Omega$ 電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。一名學生本想用安培計量度電流、用伏特計量度 L 兩端的電壓，卻把兩個電錶的位置對調了，如圖所示。兩個電錶都可視為理想的。',
   r'A lamp L of resistance $12\,\Omega$ is connected in series with a $6.0\,\Omega$ resistor to a 6.0 V battery of negligible internal resistance. A student intended to measure the current with an ammeter and the voltage across L with a voltmeter, but swapped the positions of the two meters, as shown. Both meters may be taken as ideal.',
   [P(2, 3, r'伏特計的讀數是多少？解釋你的答案。', r'What is the reading of the voltmeter? Explain your answer.',
      r'約 6.0 V \quad 1\\伏特計電阻極大，電路中幾乎沒有電流，其他元件兩端幾乎沒有電壓，電池電壓幾乎全部落在伏特計兩端。 \quad 1',
      r'About 6.0 V \quad 1\\The voltmeter has a very large resistance, so there is almost no current and almost no voltage across the other components; nearly all the battery voltage is across the voltmeter. \quad 1', '1+1'),
    P(1, 2, r'安培計的讀數是多少？', r'What is the reading of the ammeter?', r'零（約為零）', r'Zero (approximately)', '1'),
    P(2, 3, r'若兩個電錶接對了，求它們的讀數。', r'If the meters were connected correctly, find their readings.',
      r'$I=\dfrac{6.0}{12+6.0}=%s$ A \quad 1\\$V=%s\times12=%s$ V \quad 1' % (sf(I, 2), sf(I, 2), sf(I * RL, 2)),
      r'$I=\dfrac{6.0}{12+6.0}=%s$ A \quad 1\\$V=%s\times12=%s$ V \quad 1' % (sf(I, 2), sf(I, 2), sf(I * RL, 2)), '1+1')],
   fig=f)

rows = [('伏特計接在', ['L$_1$', 'L$_2$', 'L$_3$']), ('讀數 / V', ['0', '4.5', '0'])]
rows_en = [('Voltmeter across', ['L$_1$', 'L$_2$', 'L$_3$']), ('Reading / V', ['0', '4.5', '0'])]
sq(MT, 2, r'三個相同的燈泡 L$_1$、L$_2$ 和 L$_3$ 串聯，接到一個內阻可略去不計的 4.5 V 電池組。開關閉合後，三個燈泡都不亮。一名學生把一個理想伏特計逐一接在每個燈泡兩端，讀數如下表所示。',
   r'Three identical lamps L$_1$, L$_2$ and L$_3$ are connected in series to a 4.5 V battery of negligible internal resistance. After the switch is closed, none of the lamps lights up. A student connects an ideal voltmeter across each lamp in turn; the readings are shown in the table.',
   [P(3, 4, r'指出故障，並解釋各讀數。', r'Identify the fault and explain the readings.',
      r'L$_2$ 斷路（燈絲燒斷）。 \quad 1\\電路沒有電流，L$_1$、L$_3$ 兩端沒有電壓，讀數為零。 \quad 1\\L$_2$ 的兩端經 L$_1$、L$_3$ 接到電池兩極，所以讀數等於 4.5 V。 \quad 1',
      r'L$_2$ is open (broken filament). \quad 1\\There is no current, so there is no voltage across L$_1$ and L$_3$, giving zero readings. \quad 1\\The ends of L$_2$ are connected to the battery terminals through L$_1$ and L$_3$, so it reads 4.5 V. \quad 1', '1+1+1'),
    P(2, 3, r'若故障改為 L$_2$ 短路，再把伏特計逐一接在每個燈泡兩端，預測三個讀數。', r'If instead L$_2$ were short-circuited, predict the three readings with the voltmeter across each lamp in turn.',
      r'L$_2$：0 \quad 1\\L$_1$、L$_3$：各 2.25 V \quad 1', r'L$_2$: 0 \quad 1\\L$_1$, L$_3$: 2.25 V each \quad 1', '1+1')],
   fig_zh=table(rows, cw=1.4, hw=2.8), fig_en=table(rows_en, cw=1.4, hw=3.4))

e, R, V = 9.0, 50.0, 6.0
I = (e - V) / (R * 1e3)
RV = V / I
f = PIC + bat(0, 4.8, 2.4, '9.0 V') + W((0, 2.4), (0, 0)) + chain(0, 4.8, 0, [('R', kO('50')), ('V',)], below=True) + W((4.8, 0), (4.8, 2.4)) + END
sq(MT, 2, r'為了求一個伏特計的電阻，一名學生把它與一個 50 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池，如圖所示。伏特計的讀數為 6.0 V。',
   r'To find the resistance of a voltmeter, a student connects it in series with a 50 k$\Omega$ resistor to a 9.0 V battery of negligible internal resistance, as shown. The voltmeter reads 6.0 V.',
   [P(2, 2, r'求電路中的電流。', r'Find the current in the circuit.',
      r'50 k$\Omega$ 兩端電壓 $=9.0-6.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{50\times10^3}=%s\ \mu$A \quad 1A' % sf(I * 1e6, 2),
      r'Voltage across 50 k$\Omega$ $=9.0-6.0=3.0$ V \quad 1M\\$I=\dfrac{3.0}{50\times10^3}=%s\ \mu$A \quad 1A' % sf(I * 1e6, 2), '1M+1A'),
    P(1, 2, r'求伏特計的電阻。', r'Find the resistance of the voltmeter.',
      r'$R_V=\dfrac{6.0}{%s\times10^{-6}}=%s$ k$\Omega$' % (sf(I * 1e6, 2), sf(RV / 1e3, 3)), r'$R_V=\dfrac{6.0}{%s\times10^{-6}}=%s$ k$\Omega$' % (sf(I * 1e6, 2), sf(RV / 1e3, 3)), '1'),
    P(1, 2, r'若把伏特計直接接在電池兩端，讀數是多少？', r'If the voltmeter is connected directly across the battery, what will it read?', r'9.0 V', r'9.0 V', '1')],
   fig=f)

e, R1, R2, RA = 3.0, 3.0, 6.0, 1.0
I1, I1a = e / R1, e / (R1 + RA)
f = PIC + bat(0, 5.6, 3.2, '3.0 V') + W((0, 3.2), (0, 1.0), (1.0, 1.0)) + PAR(1.0, 4.6, 1.0, [('R', O('3.0')), ('A',)], [('R', O('6.0')), None]) + W((4.6, 1.0), (5.6, 1.0), (5.6, 3.2)) + END
sq(MT, 2, r'一個 $3.0\,\Omega$ 電阻器和一個 $6.0\,\Omega$ 電阻器並聯，接到一個內阻可略去不計的 3.0 V 電池。一個電阻為 $1.0\,\Omega$ 的安培計與 $3.0\,\Omega$ 電阻器串聯，如圖所示。',
   r'A $3.0\,\Omega$ resistor and a $6.0\,\Omega$ resistor are connected in parallel to a 3.0 V battery of negligible internal resistance. An ammeter of resistance $1.0\,\Omega$ is connected in series with the $3.0\,\Omega$ resistor, as shown.',
   [P(1, 2, r'沒有接上安培計時，通過 $3.0\,\Omega$ 電阻器的電流是多少？', r'What is the current through the $3.0\,\Omega$ resistor without the ammeter?',
      r'$\dfrac{3.0}{3.0}=%s$ A' % sf(I1, 2), r'$\dfrac{3.0}{3.0}=%s$ A' % sf(I1, 2), '1'),
    P(2, 2, r'求安培計的讀數。', r'Find the reading of the ammeter.',
      r'$I=\dfrac{3.0}{3.0+1.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1a, 2), r'$I=\dfrac{3.0}{3.0+1.0}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I1a, 2), '1M+1A'),
    P(2, 3, r'接上安培計後，通過 $6.0\,\Omega$ 電阻器的電流有沒有改變？解釋你的答案。', r'After the ammeter is connected, does the current through the $6.0\,\Omega$ resistor change? Explain your answer.',
      r'沒有改變。 \quad 1\\電池內阻可略，$6.0\,\Omega$ 支路兩端的電壓仍是 3.0 V，所以電流仍是 0.50 A。 \quad 1',
      r'No change. \quad 1\\The internal resistance is negligible, so the $6.0\,\Omega$ branch still has 3.0 V across it and its current is still 0.50 A. \quad 1', '1+1')],
   fig=f)

e, R, RVa, RVd = 9.0, 220.0, 1000.0, 10000.0
def rd(rv):
    rp = R * rv / (R + rv)
    return rp, e * rp / (R + rp)
rpa, Va = rd(RVa)
rpd, Vd = rd(RVd)
sq(MT, 2, r'兩個 220 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。一名學生分別用指針式伏特計（電阻 1.0 M$\Omega$）和數字伏特計（電阻 10 M$\Omega$）量度其中一個電阻器兩端的電壓。',
   r'Two 220 k$\Omega$ resistors are connected in series to a 9.0 V battery of negligible internal resistance. A student measures the voltage across one of the resistors with a moving-coil voltmeter (resistance 1.0 M$\Omega$) and then with a digital voltmeter (resistance 10 M$\Omega$).',
   [P(2, 3, r'求指針式伏特計的讀數。', r'Find the reading of the moving-coil voltmeter.',
      r'並聯電阻 $=\dfrac{220\times1000}{220+1000}=%s$ k$\Omega$ \quad 1M\\讀數 $=9.0\times\dfrac{%s}{220+%s}=%s$ V \quad 1A' % (sf(rpa), sf(rpa), sf(rpa), sf(Va)),
      r'Parallel resistance $=\dfrac{220\times1000}{220+1000}=%s$ k$\Omega$ \quad 1M\\Reading $=9.0\times\dfrac{%s}{220+%s}=%s$ V \quad 1A' % (sf(rpa), sf(rpa), sf(rpa), sf(Va)), '1M+1A'),
    P(1, 2, r'求數字伏特計的讀數。', r'Find the reading of the digital voltmeter.',
      r'並聯電阻 $=%s$ k$\Omega$，讀數 $=%s$ V' % (sf(rpd), sf(Vd)), r'Parallel resistance $=%s$ k$\Omega$, reading $=%s$ V' % (sf(rpd), sf(Vd)), '1'),
    P(1, 2, r'哪一個伏特計較適合？解釋你的答案。', r'Which voltmeter is more suitable? Explain your answer.',
      r'數字伏特計：電阻遠大於 220 k$\Omega$，讀數較接近真實值 4.50 V。', r'The digital voltmeter: its resistance is much larger than 220 k$\Omega$, so its reading is closer to the true value 4.50 V.', '1')])
# ---- 難 ----
e, R, RV1, RV2 = 12.0, 40.0, 20.0, 60.0
Rp1 = R * RV1 / (R + RV1)
Rp2 = R * RV2 / (R + RV2)
V1 = e * Rp1 / (Rp1 + Rp2)
V2 = e - V1
f = PIC + bat(0, 5.0, 2.6, '12 V') + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [('R', r'$R_1$'), ('R', r'$R_2$')]) + W((5.0, 0), (5.0, 2.6))
f += over(0.2, 2.3, 0, 'V', r'V$_1$', h=-1.2) + over(2.7, 4.8, 0, 'V', r'V$_2$', h=-1.2) + END
sq(MT, 3, r'兩個 40 k$\Omega$ 電阻器 $R_1$ 和 $R_2$ 串聯，接到一個內阻可略去不計的 12 V 電池。伏特計 V$_1$（電阻 20 k$\Omega$）接在 $R_1$ 兩端，伏特計 V$_2$（電阻 60 k$\Omega$）同時接在 $R_2$ 兩端，如圖所示。',
   r'Two 40 k$\Omega$ resistors $R_1$ and $R_2$ are connected in series to a 12 V battery of negligible internal resistance. Voltmeter V$_1$ (resistance 20 k$\Omega$) is connected across $R_1$, and at the same time voltmeter V$_2$ (resistance 60 k$\Omega$) is connected across $R_2$, as shown.',
   [P(2, 3, r'求 $R_1$ 與 V$_1$ 的並聯電阻，以及 $R_2$ 與 V$_2$ 的並聯電阻。', r'Find the combined resistance of $R_1$ and V$_1$ in parallel, and that of $R_2$ and V$_2$ in parallel.',
      r'$\dfrac{40\times20}{40+20}=%s$ k$\Omega$ \quad 1\\$\dfrac{40\times60}{40+60}=%s$ k$\Omega$ \quad 1' % (sf(Rp1), sf(Rp2, 2)),
      r'$\dfrac{40\times20}{40+20}=%s$ k$\Omega$ \quad 1\\$\dfrac{40\times60}{40+60}=%s$ k$\Omega$ \quad 1' % (sf(Rp1), sf(Rp2, 2)), '1+1'),
    P(2, 3, r'求兩個伏特計的讀數。', r'Find the readings of the two voltmeters.',
      r'V$_1=12\times\dfrac{%s}{%s+%s}$ \quad 1M\\$=%s$ V；V$_2=12-%s=%s$ V \quad 1A' % (sf(Rp1), sf(Rp1), sf(Rp2, 2), sf(V1), sf(V1), sf(V2)),
      r'V$_1=12\times\dfrac{%s}{%s+%s}$ \quad 1M\\$=%s$ V; V$_2=12-%s=%s$ V \quad 1A' % (sf(Rp1), sf(Rp1), sf(Rp2, 2), sf(V1), sf(V1), sf(V2)), '1M+1A'),
    P(2, 3, r'兩個讀數之和等於 12 V，但兩個讀數都不是 6.0 V。解釋原因。', r'The sum of the two readings is 12 V, but neither reading is 6.0 V. Explain why.',
      r'兩部分串聯，電壓之和必定等於電池電壓 12 V。 \quad 1\\V$_1$ 的電阻較小，令 $R_1$ 部分的電阻減少得較多，所以該部分分得較少電壓（V$_1<6.0$ V，V$_2>6.0$ V）。 \quad 1',
      r'The two parts are in series, so their voltages must add up to the battery voltage 12 V. \quad 1\\V$_1$ has the smaller resistance and lowers the resistance of the $R_1$ part more, so that part takes less voltage (V$_1<6.0$ V, V$_2>6.0$ V). \quad 1', '1+1')],
   fig=f)

R, RA, RV = 100.0, 1.0, 5000.0
mX = R * RV / (R + RV)
mY = R + RA
eX, eY = (R - mX) / R * 100, (mY - R) / R * 100
R2 = 10.0
mX2 = R2 * RV / (R2 + RV)
mY2 = R2 + RA
eX2, eY2 = (R2 - mX2) / R2 * 100, (mY2 - R2) / R2 * 100
def twoc(L):
    t = {'zh': ('電路 X', '電路 Y'), 'en': ('circuit X', 'circuit Y')}[L]
    b = PIC + bat(0, 4.4, 2.4, '') + W((0, 2.4), (0, 0)) + chain(0, 4.4, 0, [('R', '$R$'), ('A',)]) + W((4.4, 0), (4.4, 2.4)) + over(0.2, 2.0, 0, 'V', h=-1.2)
    b += N(2.2, -1.9, t[0], 'below')
    x = 6.0
    b += bat(x, x + 4.4, 2.4, '') + W((x, 2.4), (x, 0)) + chain(x, x + 4.4, 0, [('R', '$R$'), ('A',)]) + W((x + 4.4, 0), (x + 4.4, 2.4)) + over(x + 0.2, x + 4.2, 0, 'V', h=-1.2)
    b += N(x + 2.2, -1.9, t[1], 'below')
    return b + END
sq(MT, 3, r'要用安培計–伏特計法量度一個約 $100\,\Omega$ 的電阻器 $R$，可以用圖示的電路 X 或電路 Y。安培計的電阻為 $1.0\,\Omega$，伏特計的電阻為 5.0 k$\Omega$。所得數值為 $\dfrac{\text{伏特計讀數}}{\text{安培計讀數}}$。假設 $R$ 的真實值為 $100\,\Omega$。',
   r'To measure a resistor $R$ of about $100\,\Omega$ by the ammeter–voltmeter method, either circuit X or circuit Y shown can be used. The ammeter has a resistance of $1.0\,\Omega$ and the voltmeter has a resistance of 5.0 k$\Omega$. The measured value is $\dfrac{\text{voltmeter reading}}{\text{ammeter reading}}$. Assume the true value of $R$ is $100\,\Omega$.',
   [P(2, 3, r'求用電路 X 所得的數值及其百分誤差。', r'Find the value obtained with circuit X and its percentage error.',
      r'所得數值 $=\dfrac{100\times5000}{100+5000}=%s\,\Omega$ \quad 1\\百分誤差 $=%s\%%$（偏小） \quad 1' % (sf(mX), sf(eX, 2)),
      r'Value $=\dfrac{100\times5000}{100+5000}=%s\,\Omega$ \quad 1\\Percentage error $=%s\%%$ (too small) \quad 1' % (sf(mX), sf(eX, 2)), '1+1'),
    P(2, 3, r'求用電路 Y 所得的數值及其百分誤差。', r'Find the value obtained with circuit Y and its percentage error.',
      r'所得數值 $=100+1.0=%s\,\Omega$ \quad 1\\百分誤差 $=%s\%%$（偏大） \quad 1' % (sf(mY), sf(eY, 2)),
      r'Value $=100+1.0=%s\,\Omega$ \quad 1\\Percentage error $=%s\%%$ (too large) \quad 1' % (sf(mY), sf(eY, 2)), '1+1'),
    P(2, 3, r'若改為量度一個 $10\,\Omega$ 的電阻器，應選用哪一個電路？以計算支持你的答案。', r'If a $10\,\Omega$ resistor is measured instead, which circuit should be used? Support your answer with calculations.',
      r'電路 X：$\dfrac{10\times5000}{5010}=%s\,\Omega$，誤差約 %s\%%；電路 Y：$11\,\Omega$，誤差 %s\%% \quad 1\\應選電路 X \quad 1' % (sf(mX2), sf(eX2, 1), sf(eY2, 2)),
      r'Circuit X: $\dfrac{10\times5000}{5010}=%s\,\Omega$, error about %s\%%; circuit Y: $11\,\Omega$, error %s\%% \quad 1\\Circuit X should be used \quad 1' % (sf(mX2), sf(eX2, 1), sf(eY2, 2)), '1+1')],
   **{'fig_zh': twoc('zh'), 'fig_en': twoc('en')})

e, Vb, VR, I = 6.0, 5.5, 5.0, 0.25
r_ = (e - Vb) / I
R = VR / I
RA = (Vb - VR) / I
I0 = e / (r_ + R)
f = PIC + batr(0, 3.0, 2.6, r'$\varepsilon=6.0$ V，$r$') + W((3.0, 2.6), (5.0, 2.6), (5.0, 0)) + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [('R', '$R$'), ('A',)], below=True) + END
f_en = f.replace('，', ', ')
sq(MT, 3, r'一個電動勢為 6.0 V、內阻為 $r$ 的電池與電阻器 $R$ 和一個電阻不可略去的安培計串聯，如圖所示。安培計的讀數為 0.25 A。把一個理想伏特計接在電池兩端時，讀數為 5.5 V；改接在 $R$ 兩端時，讀數為 5.0 V。',
   r'A battery of e.m.f. 6.0 V and internal resistance $r$ is connected in series with a resistor $R$ and an ammeter of non-negligible resistance, as shown. The ammeter reads 0.25 A. An ideal voltmeter reads 5.5 V when connected across the battery, and 5.0 V when connected across $R$.',
   [P(2, 2, r'求 $r$ 和 $R$。', r'Find $r$ and $R$.',
      r'$r=\dfrac{6.0-5.5}{0.25}=%s\,\Omega$ \quad 1\\$R=\dfrac{5.0}{0.25}=%s\,\Omega$ \quad 1' % (sf(r_, 2), sf(R, 2)),
      r'$r=\dfrac{6.0-5.5}{0.25}=%s\,\Omega$ \quad 1\\$R=\dfrac{5.0}{0.25}=%s\,\Omega$ \quad 1' % (sf(r_, 2), sf(R, 2)), '1+1'),
    P(2, 2, r'求安培計的電阻。', r'Find the resistance of the ammeter.',
      r'安培計兩端電壓 $=5.5-5.0=0.5$ V \quad 1M\\$R_A=\dfrac{0.5}{0.25}=%s\,\Omega$ \quad 1A' % sf(RA, 2),
      r'Voltage across the ammeter $=5.5-5.0=0.5$ V \quad 1M\\$R_A=\dfrac{0.5}{0.25}=%s\,\Omega$ \quad 1A' % sf(RA, 2), '1M+1A'),
    P(2, 2, r'若把安培計換成一個理想安培計，它的讀數是多少？', r'If the ammeter is replaced by an ideal ammeter, what will its reading be?',
      r'$I=\dfrac{6.0}{%s+%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r_, 2), sf(R, 2), sf(I0)), r'$I=\dfrac{6.0}{%s+%s}$ \quad 1M\\$=%s$ A \quad 1A' % (sf(r_, 2), sf(R, 2), sf(I0)), '1M+1A')],
   fig_zh=f, fig_en=f_en)

e, R, V = 9.0, 30.0e3, 3.6
I1 = (e - V) / R
I2 = V / R
Iv = I1 - I2
RV = V / Iv
f = PIC + bat(0, 5.0, 2.6, '9.0 V') + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [('R', r'$R_1$'), ('R', r'$R_2$')]) + W((5.0, 0), (5.0, 2.6)) + over(2.7, 4.8, 0, 'V', h=-1.2) + END
sq(MT, 3, r'兩個 30 k$\Omega$ 電阻器 $R_1$ 和 $R_2$ 串聯，接到一個內阻可略去不計的 9.0 V 電池。一個伏特計接在 $R_2$ 兩端，讀數為 3.6 V，如圖所示。',
   r'Two 30 k$\Omega$ resistors $R_1$ and $R_2$ are connected in series to a 9.0 V battery of negligible internal resistance. A voltmeter connected across $R_2$ reads 3.6 V, as shown.',
   [P(2, 3, r'求通過 $R_1$ 的電流和通過 $R_2$ 的電流。', r'Find the current through $R_1$ and the current through $R_2$.',
      r'$I_1=\dfrac{9.0-3.6}{30\times10^3}=%s$ mA \quad 1\\$I_2=\dfrac{3.6}{30\times10^3}=%s$ mA \quad 1' % (sf(I1 * 1e3, 2), sf(I2 * 1e3, 2)),
      r'$I_1=\dfrac{9.0-3.6}{30\times10^3}=%s$ mA \quad 1\\$I_2=\dfrac{3.6}{30\times10^3}=%s$ mA \quad 1' % (sf(I1 * 1e3, 2), sf(I2 * 1e3, 2)), '1+1'),
    P(2, 2, r'由此求伏特計的電阻。', r'Hence find the resistance of the voltmeter.',
      r'$I_V=%s-%s=%s$ mA \quad 1M\\$R_V=\dfrac{3.6}{%s\times10^{-3}}=%s$ k$\Omega$ \quad 1A' % (sf(I1 * 1e3, 2), sf(I2 * 1e3, 2), sf(Iv * 1e3, 2), sf(Iv * 1e3, 2), sf(RV / 1e3, 2)),
      r'$I_V=%s-%s=%s$ mA \quad 1M\\$R_V=\dfrac{3.6}{%s\times10^{-3}}=%s$ k$\Omega$ \quad 1A' % (sf(I1 * 1e3, 2), sf(I2 * 1e3, 2), sf(Iv * 1e3, 2), sf(Iv * 1e3, 2), sf(RV / 1e3, 2)), '1M+1A'),
    P(2, 3, r'把同一個伏特計改接在 $R_1$ 兩端，它的讀數是多少？解釋為何兩次讀數之和不等於 9.0 V。', r'The same voltmeter is reconnected across $R_1$. What is its reading? Explain why the sum of the two readings is not 9.0 V.',
      r'3.6 V（電路對稱） \quad 1\\每次接上伏特計都令被量度部分的電阻減少，分得的電壓少於 4.5 V；兩次量度是不同的電路，所以讀數之和不必等於 9.0 V。 \quad 1',
      r'3.6 V (the circuit is symmetrical) \quad 1\\Each time the voltmeter lowers the resistance of the part measured, which then takes less than 4.5 V; the two measurements are in different circuits, so the readings need not add up to 9.0 V. \quad 1', '1+1')],
   fig=f)

e = 9.0
RV = 100.0
Rb = [0.0, 50.0, 100.0]
Vs = [e * RV / (RV + x) for x in Rb]
V200 = e * RV / (RV + 200)
rows = [(r'$R$ / k$\Omega$', ['0', '50', '100']), ('讀數 / V', [sf(v, 2) for v in Vs])]
rows_en = [(r'$R$ / k$\Omega$', ['0', '50', '100']), ('Reading / V', [sf(v, 2) for v in Vs])]
sq(MT, 3, r'一個伏特計與一個電阻箱串聯，接到一個內阻可略去不計的電池組。把電阻箱的電阻 $R$ 調至不同數值，伏特計的讀數如下表所示。',
   r'A voltmeter is connected in series with a resistance box to a battery of negligible internal resistance. The resistance $R$ of the box is set to different values and the voltmeter readings are shown in the table.',
   [P(1, 2, r'解釋為何 $R=0$ 時的讀數等於電池組的電動勢。', r'Explain why the reading when $R=0$ equals the e.m.f. of the battery.',
      r'$R=0$ 時伏特計直接接在電池組兩端，內阻可略，所以讀數等於電動勢。', r'With $R=0$ the voltmeter is directly across the battery; with negligible internal resistance it reads the e.m.f.', '1'),
    P(3, 4, r'利用 $R=100$ k$\Omega$ 的數據，求伏特計的電阻 $R_V$，並以 $R=50$ k$\Omega$ 的數據驗證。', r'Using the data for $R=100$ k$\Omega$, find the resistance $R_V$ of the voltmeter, and check it with the data for $R=50$ k$\Omega$.',
      r'電阻箱兩端電壓 $=9.0-4.5=4.5$ V，與伏特計相同 \quad 1M\\所以 $R_V=100$ k$\Omega$ \quad 1A\\驗證：$9.0\times\dfrac{100}{100+50}=6.0$ V，與表中數據相符 \quad 1',
      r'Voltage across the box $=9.0-4.5=4.5$ V, the same as across the voltmeter \quad 1M\\So $R_V=100$ k$\Omega$ \quad 1A\\Check: $9.0\times\dfrac{100}{100+50}=6.0$ V, which agrees with the table \quad 1', '1M+1A+1'),
    P(1, 2, r'預測 $R=200$ k$\Omega$ 時伏特計的讀數。', r'Predict the voltmeter reading when $R=200$ k$\Omega$.',
      r'$9.0\times\dfrac{100}{300}=%s$ V' % sf(V200, 2), r'$9.0\times\dfrac{100}{300}=%s$ V' % sf(V200, 2), '1')],
   fig_zh=table(rows, cw=1.4, hw=2.4), fig_en=table(rows_en, cw=1.4, hw=2.8))

# =====================================================================
# S：電錶（13 題）
# =====================================================================
I0, I1, V = 1.20, 0.45, 3.0
s(MT, 1, 2, 3, r'兩個電阻器並聯，接到一個內阻可略去不計的電池。主線上的理想安培計讀數為 1.20 A，與其中一個電阻器串聯的理想安培計讀數為 0.45 A。接在另一個電阻器兩端的理想伏特計讀數為 3.0 V。求另一個電阻器的電阻。',
  r'Two resistors are connected in parallel to a battery of negligible internal resistance. An ideal ammeter in the main circuit reads 1.20 A, and an ideal ammeter in series with one of the resistors reads 0.45 A. An ideal voltmeter across the other resistor reads 3.0 V. Find the resistance of the other resistor.',
  r'電流 $=1.20-0.45=%s$ A \quad 1M\\$R=\dfrac{3.0}{%s}=%s\,\Omega$ \quad 1A' % (sf(I0 - I1, 2), sf(I0 - I1, 2), sf(V / (I0 - I1), 2)),
  r'Current $=1.20-0.45=%s$ A \quad 1M\\$R=\dfrac{3.0}{%s}=%s\,\Omega$ \quad 1A' % (sf(I0 - I1, 2), sf(I0 - I1, 2), sf(V / (I0 - I1), 2)))

e, n, k = 12.0, 4, 3
s(MT, 1, 2, 3, r'四個相同的電阻器串聯，接到一個內阻可略去不計的 %s V 電池。一個理想伏特計接在其中三個相鄰電阻器的串聯組合兩端。伏特計的讀數是多少？' % sf(e, 2),
  r'Four identical resistors are connected in series to a %s V battery of negligible internal resistance. An ideal voltmeter is connected across three adjacent resistors together. What is the reading of the voltmeter?' % sf(e, 2),
  r'每個電阻器兩端電壓 $=\dfrac{%s}{%d}=%s$ V \quad 1M\\讀數 $=%d\times%s=%s$ V \quad 1A' % (sf(e, 2), n, sf(e / n, 2), k, sf(e / n, 2), sf(k * e / n, 2)),
  r'Voltage across each resistor $=\dfrac{%s}{%d}=%s$ V \quad 1M\\Reading $=%d\times%s=%s$ V \quad 1A' % (sf(e, 2), n, sf(e / n, 2), k, sf(e / n, 2), sf(k * e / n, 2)))

e, I, R = 9.0, 0.15, 40.0
s(MT, 1, 2, 3, r'一個燈泡與一個 $40\,\Omega$ 電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。理想安培計的讀數為 0.15 A。求接在電阻器兩端和接在燈泡兩端的理想伏特計的讀數。',
  r'A lamp is connected in series with a $40\,\Omega$ resistor to a 9.0 V battery of negligible internal resistance. An ideal ammeter reads 0.15 A. Find the readings of ideal voltmeters connected across the resistor and across the lamp.',
  r'電阻器：$0.15\times40=%s$ V \quad 1\\燈泡：$9.0-%s=%s$ V \quad 1' % (sf(I * R, 2), sf(I * R, 2), sf(e - I * R, 2)),
  r'Resistor: $0.15\times40=%s$ V \quad 1\\Lamp: $9.0-%s=%s$ V \quad 1' % (sf(I * R, 2), sf(I * R, 2), sf(e - I * R, 2)))

VL, VR, I = 2.5, 3.5, 0.20
s(MT, 1, 2, 3, r'一個燈泡與一個電阻器串聯，接到一個內阻可略去不計的電池。理想伏特計接在燈泡兩端時讀數為 2.5 V，接在電阻器兩端時讀數為 3.5 V；理想安培計的讀數為 0.20 A。求電池的電壓及電路的總電阻。',
  r'A lamp is connected in series with a resistor to a battery of negligible internal resistance. An ideal voltmeter reads 2.5 V across the lamp and 3.5 V across the resistor; an ideal ammeter reads 0.20 A. Find the battery voltage and the total resistance of the circuit.',
  r'電池電壓 $=2.5+3.5=%s$ V \quad 1\\總電阻 $=\dfrac{%s}{0.20}=%s\,\Omega$ \quad 1' % (sf(VL + VR, 2), sf(VL + VR, 2), sf((VL + VR) / I, 2)),
  r'Battery voltage $=2.5+3.5=%s$ V \quad 1\\Total resistance $=\dfrac{%s}{0.20}=%s\,\Omega$ \quad 1' % (sf(VL + VR, 2), sf(VL + VR, 2), sf((VL + VR) / I, 2)))

I, RA, R = 0.25, 0.40, 5.6
V = I * (R + RA)
I0 = V / R
s(MT, 2, 3, 4, r'一個 $5.6\,\Omega$ 電阻器與一個電阻為 $0.40\,\Omega$ 的安培計串聯，接到一個內阻可略去不計的電池，安培計的讀數為 0.25 A。求電池的電壓，以及沒有接上安培計時電路中的電流。',
  r'A $5.6\,\Omega$ resistor is connected in series with an ammeter of resistance $0.40\,\Omega$ to a battery of negligible internal resistance, and the ammeter reads 0.25 A. Find the battery voltage, and the current in the circuit without the ammeter.',
  r'$V=0.25\times(5.6+0.40)$ \quad 1M\\$=%s$ V \quad 1A\\沒有安培計：$I=\dfrac{%s}{5.6}=%s$ A \quad 1A' % (sf(V, 2), sf(V, 2), sf(I0, 2)),
  r'$V=0.25\times(5.6+0.40)$ \quad 1M\\$=%s$ V \quad 1A\\Without the ammeter: $I=\dfrac{%s}{5.6}=%s$ A \quad 1A' % (sf(V, 2), sf(V, 2), sf(I0, 2)))

e, R1, R2, RV = 6.0, 15.0, 30.0, 30.0
Rp = R2 * RV / (R2 + RV)
V = e * Rp / (R1 + Rp)
s(MT, 2, 3, 4, r'一個 15 k$\Omega$ 電阻器和一個 30 k$\Omega$ 電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。一個電阻為 30 k$\Omega$ 的伏特計接在 30 k$\Omega$ 電阻器兩端。求伏特計的讀數，並與沒有接上伏特計時的電壓比較。',
  r'A 15 k$\Omega$ resistor and a 30 k$\Omega$ resistor are connected in series to a 6.0 V battery of negligible internal resistance. A voltmeter of resistance 30 k$\Omega$ is connected across the 30 k$\Omega$ resistor. Find the voltmeter reading and compare it with the voltage without the voltmeter.',
  r'並聯電阻 $=15$ k$\Omega$ \quad 1M\\讀數 $=6.0\times\dfrac{15}{15+15}=%s$ V \quad 1A\\沒有伏特計時為 $6.0\times\dfrac{30}{45}=4.0$ V，讀數較小 \quad 1' % sf(V, 2),
  r'Parallel resistance $=15$ k$\Omega$ \quad 1M\\Reading $=6.0\times\dfrac{15}{15+15}=%s$ V \quad 1A\\Without the voltmeter it is $6.0\times\dfrac{30}{45}=4.0$ V, so the reading is smaller \quad 1' % sf(V, 2))

V, I, RV = 2.40, 12.5e-3, 20.0e3
Iv = V / RV
Rt = V / (I - Iv)
s(MT, 2, 3, 4, r'量度電阻器 $R$ 時，伏特計只接在 $R$ 兩端，安培計量度主線電流。伏特計的電阻為 20 k$\Omega$，讀數為 2.40 V；安培計是理想的，讀數為 12.5 mA。求 $R$ 的真實電阻。',
  r'In measuring a resistor $R$, the voltmeter is connected across $R$ only and the ammeter measures the main current. The voltmeter has a resistance of 20 k$\Omega$ and reads 2.40 V; the ammeter is ideal and reads 12.5 mA. Find the true resistance of $R$.',
  r'$I_V=\dfrac{2.40}{20\times10^3}=%s$ mA \quad 1M\\$I_R=12.5-%s=%s$ mA \quad 1M\\$R=\dfrac{2.40}{%s\times10^{-3}}=%s\,\Omega$ \quad 1A' % (sf(Iv * 1e3, 2), sf(Iv * 1e3, 2), sf((I - Iv) * 1e3), sf((I - Iv) * 1e3), sf(Rt)),
  r'$I_V=\dfrac{2.40}{20\times10^3}=%s$ mA \quad 1M\\$I_R=12.5-%s=%s$ mA \quad 1M\\$R=\dfrac{2.40}{%s\times10^{-3}}=%s\,\Omega$ \quad 1A' % (sf(Iv * 1e3, 2), sf(Iv * 1e3, 2), sf((I - Iv) * 1e3), sf((I - Iv) * 1e3), sf(Rt)))

e, r_, Vmin = 1.50, 0.50, 1.49
RVmin = r_ * Vmin / (e - Vmin)
s(MT, 2, 3, 4, r'一個電動勢為 1.50 V、內阻為 $0.50\,\Omega$ 的電池沒有接上其他元件。若要把一個伏特計直接接在電池兩端時讀數不少於 1.49 V，伏特計的電阻最少要多大？',
  r'A cell of e.m.f. 1.50 V and internal resistance $0.50\,\Omega$ is not connected to anything else. If a voltmeter connected directly across the cell is to read at least 1.49 V, what is the minimum resistance of the voltmeter?',
  r'內阻上的電壓最多 $0.01$ V，$I=\dfrac{0.01}{0.50}=0.02$ A \quad 1M\\$R_V=\dfrac{1.49}{0.02}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % sf(RVmin, 3),
  r'The voltage across the internal resistance is at most $0.01$ V, $I=\dfrac{0.01}{0.50}=0.02$ A \quad 1M\\$R_V=\dfrac{1.49}{0.02}$ \quad 1M\\$=%s\,\Omega$ \quad 1A' % sf(RVmin, 3))

e, R, I = 12.0, 22.0, 0.50
RA = e / I - R
s(MT, 2, 2, 3, r'一個 $22\,\Omega$ 電阻器與一個安培計串聯，接到一個內阻可略去不計的 12 V 電池組。安培計的讀數為 0.50 A。求安培計的電阻。',
  r'A $22\,\Omega$ resistor is connected in series with an ammeter to a 12 V battery of negligible internal resistance. The ammeter reads 0.50 A. Find the resistance of the ammeter.',
  r'總電阻 $=\dfrac{12}{0.50}=24\,\Omega$ \quad 1M\\$R_A=24-22=%s\,\Omega$ \quad 1A' % sf(RA, 2),
  r'Total resistance $=\dfrac{12}{0.50}=24\,\Omega$ \quad 1M\\$R_A=24-22=%s\,\Omega$ \quad 1A' % sf(RA, 2))

e, RL, RV = 9.0, 20.0, 100.0e3
I = e / (RL + RV)
s(MT, 2, 3, 4, r'一名學生錯把一個電阻為 100 k$\Omega$ 的伏特計與一個電阻為 $20\,\Omega$ 的燈泡串聯，接到一個內阻可略去不計的 9.0 V 電池。求電路中的電流及燈泡兩端的電壓，並解釋燈泡為何不亮。',
  r'A student wrongly connects a voltmeter of resistance 100 k$\Omega$ in series with a lamp of resistance $20\,\Omega$ to a 9.0 V battery of negligible internal resistance. Find the current in the circuit and the voltage across the lamp, and explain why the lamp does not light up.',
  r'$I=\dfrac{9.0}{100\times10^3+20}=%s\ \mu$A \quad 1A\\燈泡兩端電壓 $=IR=%s$ mV \quad 1A\\電流太小，燈泡的功率極小，不能發光 \quad 1' % (sf(I * 1e6, 2), sf(I * RL * 1e3, 2)),
  r'$I=\dfrac{9.0}{100\times10^3+20}=%s\ \mu$A \quad 1A\\Voltage across the lamp $=IR=%s$ mV \quad 1A\\The current is too small; the power of the lamp is tiny, so it cannot light up \quad 1' % (sf(I * 1e6, 2), sf(I * RL * 1e3, 2)))

e, R1, R2 = 6.0, 8.0, 12.0
s(MT, 2, 2, 3, r'電阻分別為 $8.0\,\Omega$ 和 $12\,\Omega$ 的燈泡 L$_1$ 和 L$_2$ 串聯，接到一個內阻可略去不計的 6.0 V 電池。一個理想安培計被錯誤地接在 L$_2$ 的兩端。求安培計的讀數，並與應有的電路電流比較。',
  r'Lamps L$_1$ and L$_2$, of resistances $8.0\,\Omega$ and $12\,\Omega$, are connected in series to a 6.0 V battery of negligible internal resistance. An ideal ammeter is wrongly connected across L$_2$. Find the ammeter reading and compare it with the intended circuit current.',
  r'L$_2$ 被短路，$I=\dfrac{6.0}{8.0}=%s$ A \quad 1A\\應有電流 $=\dfrac{6.0}{8.0+12}=%s$ A，讀數比它大 \quad 1' % (sf(e / R1, 2), sf(e / (R1 + R2), 2)),
  r'L$_2$ is short-circuited, $I=\dfrac{6.0}{8.0}=%s$ A \quad 1A\\The intended current $=\dfrac{6.0}{8.0+12}=%s$ A; the reading is larger \quad 1' % (sf(e / R1, 2), sf(e / (R1 + R2), 2)))

# ---- 難 ----
e, V, RV = 10.0, 4.0, 30.0
# Rp/(Rp+R) = 0.4 -> Rp = 2R/3 ; R*RV/(R+RV) = 2R/3 -> R = 1.5RV - RV = 0.5RV
R = RV / 2
Rp = R * RV / (R + RV)
assert abs(e * Rp / (Rp + R) - V) < 1e-9
s(MT, 3, 3, 5, r'兩個電阻同為 $R$ 的電阻器串聯，接到一個內阻可略去不計的 10.0 V 電池。把一個電阻為 30 k$\Omega$ 的伏特計接在其中一個電阻器兩端，讀數為 4.0 V。求 $R$。',
  r'Two resistors, each of resistance $R$, are connected in series to a 10.0 V battery of negligible internal resistance. A voltmeter of resistance 30 k$\Omega$ connected across one of the resistors reads 4.0 V. Find $R$.',
  r'另一個電阻器兩端電壓 $=6.0$ V，所以並聯部分電阻 $R_p=\dfrac{4.0}{6.0}R=\dfrac{2}{3}R$ \quad 1M\\$\dfrac{30R}{R+30}=\dfrac{2}{3}R$ \quad 1M\\$R=%s$ k$\Omega$ \quad 1A' % sf(R, 2),
  r'The other resistor has 6.0 V across it, so the parallel part has $R_p=\dfrac{4.0}{6.0}R=\dfrac{2}{3}R$ \quad 1M\\$\dfrac{30R}{R+30}=\dfrac{2}{3}R$ \quad 1M\\$R=%s$ k$\Omega$ \quad 1A' % sf(R, 2))

V, I, R = 6.00, 0.200, 28.5
Rm = V / I
RA = Rm - R
pe = RA / R * 100
s(MT, 3, 3, 4, r'量度一個真實電阻為 $28.5\,\Omega$ 的電阻器時，伏特計（理想）接在電阻器與安培計的串聯組合兩端，讀數為 6.00 V；安培計的讀數為 0.200 A。求安培計的電阻，以及 $\dfrac{\text{伏特計讀數}}{\text{安培計讀數}}$ 的百分誤差。',
  r'In measuring a resistor of true resistance $28.5\,\Omega$, an (ideal) voltmeter connected across the resistor and ammeter together reads 6.00 V, and the ammeter reads 0.200 A. Find the resistance of the ammeter and the percentage error of $\dfrac{\text{voltmeter reading}}{\text{ammeter reading}}$.',
  r'$\dfrac{6.00}{0.200}=%s\,\Omega$ \quad 1M\\$R_A=%s-28.5=%s\,\Omega$ \quad 1A\\百分誤差 $=\dfrac{%s}{28.5}\times100\%%=%s\%%$ \quad 1A' % (sf(Rm), sf(Rm), sf(RA, 2), sf(RA, 2), sf(pe, 2)),
  r'$\dfrac{6.00}{0.200}=%s\,\Omega$ \quad 1M\\$R_A=%s-28.5=%s\,\Omega$ \quad 1A\\Percentage error $=\dfrac{%s}{28.5}\times100\%%=%s\%%$ \quad 1A' % (sf(Rm), sf(Rm), sf(RA, 2), sf(RA, 2), sf(pe, 2)))
# =====================================================================
# MC：電路中的功率（17 題）
# =====================================================================
# ---- 易 ----
e, r_, I = 12.0, 1.0, 2.0
Pout = e * I - I * I * r_
mc(PW, 1, r'一個電動勢為 12 V、內阻為 $1.0\,\Omega$ 的電池組輸出 2.0 A 的電流。電池組輸出到外電路的功率是多少？',
   r'A battery of e.m.f. 12 V and internal resistance $1.0\,\Omega$ delivers a current of 2.0 A. What is the power delivered by the battery to the external circuit?',
   sf(Pout, 2) + ' W', ['24 W', '4.0 W', '28 W'], 'D',
   r'總功率 $\varepsilon I=24$ W，內阻消耗 $I^2r=2.0^2\times1.0=4.0$ W，輸出功率 $=24-4.0=%s$ W。A：沒有減去內阻消耗的功率；B：只計了內阻的功率；C：把兩者相加。' % sf(Pout, 2),
   r'Total power $\varepsilon I=24$ W, power in the internal resistance $I^2r=2.0^2\times1.0=4.0$ W, so output power $=24-4.0=%s$ W. A: internal loss not subtracted; B: internal power only; C: the two added.' % sf(Pout, 2))

e, I = 9.0, 0.50
mc(PW, 1, r'一個電動勢為 9.0 V 的電池組輸出 0.50 A 的電流。電池組提供的總功率（包括內阻消耗的功率）是多少？',
   r'A battery of e.m.f. 9.0 V delivers a current of 0.50 A. What is the total power supplied by the battery (including the power dissipated in its internal resistance)?',
   sf(e * I, 2) + ' W', [sf(e / I, 2) + ' W', sf(I * I * e, 2) + ' W', sf(e * e * I, 2) + ' W'], 'A',
   r'總功率 $=\varepsilon I=9.0\times0.50=%s$ W。B：$\dfrac{\varepsilon}{I}$（這是總電阻）；C：$I^2\varepsilon$；D：$\varepsilon^2I$。' % sf(e * I, 2),
   r'Total power $=\varepsilon I=9.0\times0.50=%s$ W. B: $\dfrac{\varepsilon}{I}$ (this is the total resistance); C: $I^2\varepsilon$; D: $\varepsilon^2I$.' % sf(e * I, 2))

V, Pr = 9.0, 4.5
mc(PW, 1, r'一個燈泡標有「9.0 V，4.5 W」。燈泡正常發亮時，通過它的電流及它的電阻分別是多少？',
   r'A lamp is marked ‘9.0 V, 4.5 W’. When the lamp works normally, what are the current through it and its resistance respectively?',
   ('0.50 A；$18\\,\\Omega$', '0.50 A; $18\\,\\Omega$'),
   [('2.0 A；$4.5\\,\\Omega$', '2.0 A; $4.5\\,\\Omega$'), ('0.50 A；$4.5\\,\\Omega$', '0.50 A; $4.5\\,\\Omega$'), ('2.0 A；$18\\,\\Omega$', '2.0 A; $18\\,\\Omega$')], 'B',
   r'$I=\dfrac{P}{V}=\dfrac{4.5}{9.0}=0.50$ A，$R=\dfrac{V^2}{P}=\dfrac{81}{4.5}=18\,\Omega$。A：$I=\dfrac{V}{P}$，$R=\dfrac{V}{I}$ 隨之計錯；C：電阻計錯；D：電流計錯。',
   r'$I=\dfrac{P}{V}=\dfrac{4.5}{9.0}=0.50$ A, $R=\dfrac{V^2}{P}=\dfrac{81}{4.5}=18\,\Omega$. A: used $I=\dfrac{V}{P}$, so $R=\dfrac{V}{I}$ is also wrong; C: resistance wrong; D: current wrong.')

mc(PW, 1, r'一個電池的電動勢為 $\varepsilon$，內阻為 $r$，輸出電流 $I$ 時的端電壓為 $V$。以下哪一項等於內阻消耗的功率？',
   r'A cell has e.m.f. $\varepsilon$ and internal resistance $r$. When it delivers a current $I$, its terminal voltage is $V$. Which of the following equals the power dissipated in the internal resistance?',
   r'$(\varepsilon-V)I$', [r'$\varepsilon I$', r'$VI$', r'$(\varepsilon+V)I$'], 'C',
   r'內阻兩端的電壓 $=\varepsilon-V=Ir$，所以內阻的功率 $=(\varepsilon-V)I=I^2r$。A：電池的總功率；B：輸出到外電路的功率；D：把兩者相加。',
   r'The voltage across the internal resistance $=\varepsilon-V=Ir$, so its power $=(\varepsilon-V)I=I^2r$. A: total power of the cell; B: power delivered to the external circuit; D: the two added.')

Pm, R = 0.25, 400.0
Im = math.sqrt(Pm / R)
mc(PW, 1, r'一個電阻器標有「$400\,\Omega$，0.25 W」，0.25 W 是它的最大額定功率。通過這個電阻器的最大電流是多少？',
   r'A resistor is marked ‘$400\,\Omega$, 0.25 W’, where 0.25 W is its maximum power rating. What is the maximum current through this resistor?',
   sf(Im * 1e3, 2) + ' mA', [sf(Pm / R * 1e3, 2) + ' mA', sf(math.sqrt(Pm * R), 2) + ' A', sf(Pm * R, 3) + ' A'], 'D',
   r'$I=\sqrt{\dfrac{P}{R}}=\sqrt{\dfrac{0.25}{400}}=0.025$ A $=%s$ mA。A：$\dfrac{P}{R}$ 沒有開方；B：$\sqrt{PR}$；C：$PR$。' % sf(Im * 1e3, 2),
   r'$I=\sqrt{\dfrac{P}{R}}=\sqrt{\dfrac{0.25}{400}}=0.025$ A $=%s$ mA. A: $\dfrac{P}{R}$ without square root; B: $\sqrt{PR}$; C: $PR$.' % sf(Im * 1e3, 2))

# ---- 中 ----
e, r_, R = 9.0, 1.5, 3.0
I = e / (r_ + R)
mc(PW, 2, r'一個電動勢為 9.0 V、內阻為 $1.5\,\Omega$ 的電池組接到一個 $3.0\,\Omega$ 電阻器。電阻器消耗的功率是多少？',
   r'A battery of e.m.f. 9.0 V and internal resistance $1.5\,\Omega$ is connected to a $3.0\,\Omega$ resistor. What is the power dissipated in the resistor?',
   sf(I * I * R, 2) + ' W', [sf(e * I, 2) + ' W', sf(e * e / R, 2) + ' W', sf(I * I * r_, 2) + ' W'], 'A',
   r'$I=\dfrac{9.0}{1.5+3.0}=%s$ A，$P=I^2R=%s^2\times3.0=%s$ W。B：電池的總功率 $\varepsilon I$；C：以電動勢作電阻器兩端的電壓；D：內阻的功率。' % (sf(I, 2), sf(I, 2), sf(I * I * R, 2)),
   r'$I=\dfrac{9.0}{1.5+3.0}=%s$ A, $P=I^2R=%s^2\times3.0=%s$ W. B: total power $\varepsilon I$ of the battery; C: used the e.m.f. as the voltage across the resistor; D: power in the internal resistance.' % (sf(I, 2), sf(I, 2), sf(I * I * R, 2)))

e = 18.0
R1, R2, R3 = 6.0, 4.0, 12.0
Rp = R2 * R3 / (R2 + R3)
I = e / (R1 + Rp)
P1, P2, P3 = I * I * R1, (I * Rp) ** 2 / R2, (I * Rp) ** 2 / R3
from fractions import Fraction as _F
_r = [_F(P1).limit_denominator(100) / _F(P3).limit_denominator(100), _F(P2).limit_denominator(100) / _F(P3).limit_denominator(100)]
assert _r == [8, 3], _r
f = PIC + bat(0, 6.0, 3.0, '18 V') + W((0, 3.0), (0, 1.0)) + chain(0, 2.4, 1.0, [('R', O('6.0'))]) + PAR(2.4, 6.0, 1.0, [('R', O('4.0'))], [('R', O('12'))]) + W((6.0, 1.0), (6.0, 3.0)) + END
mc(PW, 2, r'在圖示的電路中，18 V 電池組的內阻可略去不計。三個電阻器的功率 $P_6:P_4:P_{12}$ 之比是多少？',
   r'In the circuit shown, the 18 V battery has negligible internal resistance. What is the ratio $P_6:P_4:P_{12}$ of the powers in the three resistors?',
   '8 : 3 : 1', ['3 : 2 : 6', '2 : 3 : 1', '4 : 3 : 1'], 'B',
   r'並聯部分 $=3.0\,\Omega$，$I=\dfrac{18}{9.0}=%s$ A，$P_6=%s$ W；並聯部分電壓 6.0 V，$P_4=\dfrac{36}{4.0}=%s$ W，$P_{12}=\dfrac{36}{12}=%s$ W，比 $=8:3:1$。A：誤以為 $P\propto R$；C：誤以為三者電壓相同；D：$6.0\,\Omega$ 的功率計錯。' % (sf(I, 2), sf(P1, 2), sf(P2, 2), sf(P3, 2)),
   r'Parallel part $=3.0\,\Omega$, $I=\dfrac{18}{9.0}=%s$ A, $P_6=%s$ W; the parallel part has 6.0 V, so $P_4=\dfrac{36}{4.0}=%s$ W and $P_{12}=\dfrac{36}{12}=%s$ W; ratio $=8:3:1$. A: assumed $P\propto R$; C: assumed the same voltage across all three; D: power of the $6.0\,\Omega$ resistor wrong.' % (sf(I, 2), sf(P1, 2), sf(P2, 2), sf(P3, 2)),
   fig=f)

Ra, Rb, e = 12.0 ** 2 / 24, 12.0 ** 2 / 6, 12.0
I = e / (Ra + Rb)
Pb = I * I * Rb
mc(PW, 2, r'燈泡 X 標有「12 V，24 W」，燈泡 Y 標有「12 V，6.0 W」。把兩者串聯，接到一個內阻可略去不計的 12 V 電池組。假設燈泡的電阻不變。Y 的功率是多少？',
   r'Lamp X is marked ‘12 V, 24 W’ and lamp Y is marked ‘12 V, 6.0 W’. They are connected in series to a 12 V battery of negligible internal resistance. Assume the resistances of the lamps are constant. What is the power of Y?',
   sf(Pb, 2) + ' W', ['6.0 W', sf(I * I * Ra, 2) + ' W', '24 W'], 'C',
   r'$R_X=\dfrac{12^2}{24}=%s\,\Omega$，$R_Y=\dfrac{12^2}{6.0}=%s\,\Omega$，$I=\dfrac{12}{%s}=%s$ A，$P_Y=%s^2\times%s=%s$ W（Y 較 X 亮）。A：以為 Y 正常發亮；B：X 的功率；D：X 的額定功率。' % (sf(Ra, 2), sf(Rb, 2), sf(Ra + Rb, 2), sf(I, 2), sf(I, 2), sf(Rb, 2), sf(Pb, 2)),
   r'$R_X=\dfrac{12^2}{24}=%s\,\Omega$, $R_Y=\dfrac{12^2}{6.0}=%s\,\Omega$, $I=\dfrac{12}{%s}=%s$ A, $P_Y=%s^2\times%s=%s$ W (Y is brighter than X). A: assumes Y works normally; B: power of X; D: rated power of X.' % (sf(Ra, 2), sf(Rb, 2), sf(Ra + Rb, 2), sf(I, 2), sf(I, 2), sf(Rb, 2), sf(Pb, 2)))

R1, P1, R2, P2 = 10.0, 0.90, 30.0, 1.2
I1, I2 = math.sqrt(P1 / R1), math.sqrt(P2 / R2)
Vmax = min(I1, I2) * (R1 + R2)
mc(PW, 2, r'電阻器 X 標有「$10\,\Omega$，0.90 W」，電阻器 Y 標有「$30\,\Omega$，1.2 W」（最大額定功率）。把 X 和 Y 串聯，接到一個可調電壓的電源。在兩個電阻器都不超出額定功率的情況下，電源的最大電壓是多少？',
   r'Resistor X is marked ‘$10\,\Omega$, 0.90 W’ and resistor Y is marked ‘$30\,\Omega$, 1.2 W’ (maximum power ratings). X and Y are connected in series to a variable-voltage supply. What is the maximum supply voltage without exceeding the rating of either resistor?',
   sf(Vmax, 2) + ' V', [sf(I1 * (R1 + R2), 2) + ' V', sf(I1 * R1 + I2 * R2, 2) + ' V', sf(I2 * R2, 2) + ' V'], 'D',
   r'$I_X=\sqrt{\dfrac{0.90}{10}}=%s$ A，$I_Y=\sqrt{\dfrac{1.2}{30}}=%s$ A。串聯時電流相同，最大電流取較小的 %s A，$V=%s\times40=%s$ V。A：取了較大的電流；B：把兩者的最大電壓相加；C：只計了 Y 兩端的電壓。' % (sf(I1, 2), sf(I2, 2), sf(I2, 2), sf(I2, 2), sf(Vmax, 2)),
   r'$I_X=\sqrt{\dfrac{0.90}{10}}=%s$ A, $I_Y=\sqrt{\dfrac{1.2}{30}}=%s$ A. In series the current is common, so the maximum is the smaller, %s A, giving $V=%s\times40=%s$ V. A: used the larger current; B: added the maximum voltages of the two; C: voltage across Y only.' % (sf(I1, 2), sf(I2, 2), sf(I2, 2), sf(I2, 2), sf(Vmax, 2)))

Imax = math.sqrt(1.0 / 10)
mc(PW, 2, r'每個電阻器都標有「$10\,\Omega$，1.0 W」（最大額定功率）。以下哪些敘述是正確的？\\(1) 通過一個這樣的電阻器的最大電流約為 0.32 A。\\(2) 兩個這樣的電阻器串聯時，可通過的最大電流是一個電阻器的兩倍。\\(3) 兩個這樣的電阻器並聯時，組合最多可消耗 2.0 W。',
   r'Each resistor is marked ‘$10\,\Omega$, 1.0 W’ (maximum power rating). Which of the following statements are correct?\\(1) The maximum current through one such resistor is about 0.32 A.\\(2) When two such resistors are in series, the maximum current they can carry is twice that of one resistor.\\(3) When two such resistors are in parallel, the combination can dissipate at most 2.0 W.',
   st('13'), [st('12'), st('123'), st('3')], 'A',
   r'(1) 正確：$I=\sqrt{\dfrac{1.0}{10}}=%s$ A。(2) 錯誤：串聯時電流相同，最大電流仍是 %s A（可承受的電壓才是兩倍）。(3) 正確：並聯時每個都可達 1.0 W，總共 2.0 W。' % (sf(Imax, 2), sf(Imax, 2)),
   r'(1) Correct: $I=\sqrt{\dfrac{1.0}{10}}=%s$ A. (2) Wrong: in series the current is common, so the maximum current is still %s A (it is the maximum voltage that doubles). (3) Correct: in parallel each can reach 1.0 W, 2.0 W in total.' % (sf(Imax, 2), sf(Imax, 2)))

e, r_, V = 12.0, 3.0, 9.0
I = (e - V) / r_
mc(PW, 2, r'一個電動勢為 12 V、內阻為 $3.0\,\Omega$ 的電池組接到一個電阻器，電池組的端電壓為 9.0 V。電阻器消耗的功率是多少？',
   r'A battery of e.m.f. 12 V and internal resistance $3.0\,\Omega$ is connected to a resistor, and the terminal voltage of the battery is 9.0 V. What is the power dissipated in the resistor?',
   sf(V * I, 2) + ' W', [sf(e * I, 2) + ' W', sf((e - V) * I, 2) + ' W', sf(V * V / r_, 2) + ' W'], 'B',
   r'內阻上的電壓 $=12-9.0=3.0$ V，$I=\dfrac{3.0}{3.0}=%s$ A，電阻器的功率 $=VI=9.0\times%s=%s$ W。A：電池的總功率；C：內阻的功率；D：誤用 $\dfrac{V^2}{r}$。' % (sf(I, 2), sf(I, 2), sf(V * I, 2)),
   r'Voltage across the internal resistance $=12-9.0=3.0$ V, $I=\dfrac{3.0}{3.0}=%s$ A, so the power in the resistor $=VI=9.0\times%s=%s$ W. A: total power of the battery; C: power in the internal resistance; D: wrongly used $\dfrac{V^2}{r}$.' % (sf(I, 2), sf(I, 2), sf(V * I, 2)))

mc(PW, 2, r'把相同的燈泡逐一並聯到一個電池組。以下哪些敘述是正確的？\\(1) 若電池組的內阻可略去不計，每加一個燈泡，原有燈泡的亮度不變。\\(2) 若電池組的內阻可略去不計，電池組輸出的總功率隨燈泡數目成正比增加。\\(3) 若電池組的內阻不可略去，每加一個燈泡，原有燈泡會變暗。',
   r'Identical lamps are connected one by one in parallel to a battery. Which of the following statements are correct?\\(1) If the internal resistance of the battery is negligible, the brightness of the existing lamps is unchanged as each lamp is added.\\(2) If the internal resistance of the battery is negligible, the total power delivered by the battery increases in proportion to the number of lamps.\\(3) If the internal resistance of the battery is not negligible, the existing lamps become dimmer as each lamp is added.',
   st('123'), [st('1'), st('13'), st('23')], 'D',
   r'(1) 正確：每個燈泡兩端電壓仍是電池電壓，功率不變。(2) 正確：每個燈泡功率相同，總功率 $=nP$。(3) 正確：總電流增加，內阻上的電壓增加，端電壓下降，每個燈泡的功率 $\dfrac{V^2}{R}$ 減少。',
   r'(1) Correct: each lamp still has the battery voltage across it, so its power is unchanged. (2) Correct: each lamp has the same power, so the total power $=nP$. (3) Correct: the total current increases, so the voltage across the internal resistance increases and the terminal voltage falls; the power $\dfrac{V^2}{R}$ of each lamp decreases.')

mc(PW, 2, r'一個電熱器有兩條相同的發熱線，每條電阻為 $R$。電熱器接到電壓不變的電源，發熱線可以 (I) 兩條串聯、(II) 只用一條、或 (III) 兩條並聯。三種接法的功率之比 $P_\text{I}:P_\text{II}:P_\text{III}$ 是多少？',
   r'A heater has two identical heating wires, each of resistance $R$. The heater is connected to a supply of constant voltage, and the wires can be used (I) both in series, (II) only one, or (III) both in parallel. What is the ratio $P_\text{I}:P_\text{II}:P_\text{III}$ of the powers?',
   '1 : 2 : 4', ['4 : 2 : 1', '1 : 2 : 3', '2 : 1 : 4'], 'A',
   r'$P=\dfrac{V^2}{R_\text{總}}$：電阻分別為 $2R$、$R$、$\dfrac{R}{2}$，功率之比 $=\dfrac{1}{2}:1:2=1:2:4$。B：誤用 $P\propto R$；C：並聯功率算錯；D：把 I 和 II 對調了。',
   r'$P=\dfrac{V^2}{R_\text{total}}$: the resistances are $2R$, $R$ and $\dfrac{R}{2}$, so the powers are in the ratio $\dfrac{1}{2}:1:2=1:2:4$. B: wrongly used $P\propto R$; C: parallel power wrong; D: I and II swapped.')

e, r_, R = 8.0, 2.0, 12.0
Rp = R / 2
I = e / (r_ + Rp)
Vp = I * Rp
Pe = Vp * Vp / R
f = PIC + batr(0, 3.0, 3.2, r'$\varepsilon=8.0$ V, $r=2.0\,\Omega$') + W((3.0, 3.2), (5.4, 3.2), (5.4, 1.0)) + W((0, 3.2), (0, 1.0), (1.2, 1.0)) + PAR(1.2, 4.4, 1.0, [('R', O('12'))], [('R', O('12'))]) + W((4.4, 1.0), (5.4, 1.0)) + END
mc(PW, 2, r'一個電動勢為 8.0 V、內阻為 $2.0\,\Omega$ 的電池組接到兩個並聯的 $12\,\Omega$ 電阻器，如圖所示。每個電阻器消耗的功率是多少？',
   r'A battery of e.m.f. 8.0 V and internal resistance $2.0\,\Omega$ is connected to two $12\,\Omega$ resistors in parallel, as shown. What is the power dissipated in each resistor?',
   sf(Pe, 2) + ' W', [sf(e * e / R, 2) + ' W', sf(Vp * I, 2) + ' W', sf(Pe / 2, 2) + ' W'], 'C',
   r'外電阻 $=6.0\,\Omega$，$I=\dfrac{8.0}{6.0+2.0}=%s$ A，端電壓 $=%s\times6.0=%s$ V，每個電阻器 $P=\dfrac{%s^2}{12}=%s$ W。A：忽略內阻；B：兩個電阻器的總功率；D：誤把總功率除以 4。' % (sf(I, 2), sf(I, 2), sf(Vp, 2), sf(Vp, 2), sf(Pe, 2)),
   r'External resistance $=6.0\,\Omega$, $I=\dfrac{8.0}{6.0+2.0}=%s$ A, terminal voltage $=%s\times6.0=%s$ V, so for each resistor $P=\dfrac{%s^2}{12}=%s$ W. A: internal resistance ignored; B: total power of the two resistors; D: total power wrongly divided by 4.' % (sf(I, 2), sf(I, 2), sf(Vp, 2), sf(Vp, 2), sf(Pe, 2)),
   fig=f)

# ---- 難 ----
e, r_, Pt = 12.0, 2.0, 16.0
# 144R = 16(R+2)^2
a, b, c = Pt, 2 * Pt * r_ - e * e, Pt * r_ * r_
d = math.sqrt(b * b - 4 * a * c)
Ra, Rb = (-b - d) / (2 * a), (-b + d) / (2 * a)
for x in (Ra, Rb):
    assert abs((e / (x + r_)) ** 2 * x - Pt) < 1e-9
mc(PW, 3, r'一個電動勢為 12 V、內阻為 $2.0\,\Omega$ 的電池組接到一個外電阻 $R$。若 $R$ 消耗的功率為 16 W，$R$ 可能是多少？',
   r'A battery of e.m.f. 12 V and internal resistance $2.0\,\Omega$ is connected to an external resistance $R$. If the power dissipated in $R$ is 16 W, what could $R$ be?',
   ('$%s\\,\\Omega$ 或 $%s\\,\\Omega$' % (sf(Ra, 2), sf(Rb, 2)), '$%s\\,\\Omega$ or $%s\\,\\Omega$' % (sf(Ra, 2), sf(Rb, 2))),
   [('只可以是 $%s\\,\\Omega$' % sf(Rb, 2), '$%s\\,\\Omega$ only' % sf(Rb, 2)), ('只可以是 $2.0\\,\\Omega$', '$2.0\\,\\Omega$ only'), ('只可以是 $9.0\\,\\Omega$', '$9.0\\,\\Omega$ only')], 'B',
   r'$\left(\dfrac{12}{R+2.0}\right)^2R=16$，即 $R^2-5R+4=0$，$R=%s\,\Omega$ 或 $%s\,\Omega$（兩者都合理）。A：漏了一個解；C：以為 $R=r$；D：以 $\dfrac{12^2}{16}$ 計，忽略內阻。' % (sf(Ra, 2), sf(Rb, 2)),
   r'$\left(\dfrac{12}{R+2.0}\right)^2R=16$, i.e. $R^2-5R+4=0$, so $R=%s\,\Omega$ or $%s\,\Omega$ (both valid). A: one solution missed; C: assumed $R=r$; D: used $\dfrac{12^2}{16}$, ignoring the internal resistance.' % (sf(Ra, 2), sf(Rb, 2)))

mc(PW, 3, r'一個電阻器 $R$ 單獨接到一個內阻可略去不計的電池組時，它的功率為 $P$。現把三個相同的電阻器 $R$ 接到同一電池組：其中兩個並聯，再與第三個串聯。並聯部分中每個電阻器的功率是多少？',
   r'When a resistor $R$ alone is connected to a battery of negligible internal resistance, its power is $P$. Now three identical resistors $R$ are connected to the same battery: two in parallel, and this combination in series with the third. What is the power of each resistor in the parallel part?',
   r'$\dfrac{P}{9}$', [r'$\dfrac{P}{4}$', r'$\dfrac{4P}{9}$', r'$\dfrac{2P}{3}$'], 'D',
   r'總電阻 $=1.5R$，電流 $=\dfrac{V}{1.5R}$；並聯部分電壓 $=\dfrac{V}{1.5R}\times0.5R=\dfrac{V}{3}$，每個電阻器的功率 $=\dfrac{(V/3)^2}{R}=\dfrac{P}{9}$。A：以為並聯部分電壓為 $\dfrac{V}{2}$；B：串聯電阻器的功率；C：電路的總功率。',
   r'Total resistance $=1.5R$, current $=\dfrac{V}{1.5R}$; the parallel part has voltage $\dfrac{V}{1.5R}\times0.5R=\dfrac{V}{3}$, so each resistor has power $\dfrac{(V/3)^2}{R}=\dfrac{P}{9}$. A: assumed $\dfrac{V}{2}$ across the parallel part; B: power of the series resistor; C: total power of the circuit.')

R1, R2, Pt = 2.0, 8.0, 8.0
r_ = math.sqrt(R1 * R2)
I1 = math.sqrt(Pt / R1)
e = I1 * (R1 + r_)
assert abs((e / (R2 + r_)) ** 2 * R2 - Pt) < 1e-9
mc(PW, 3, r'一個電池組先後接到一個 $2.0\,\Omega$ 電阻器和一個 $8.0\,\Omega$ 電阻器。兩次電阻器消耗的功率都是 8.0 W。電池組的內阻是多少？',
   r'A battery is connected first to a $2.0\,\Omega$ resistor and then to an $8.0\,\Omega$ resistor. The power dissipated in the resistor is 8.0 W in both cases. What is the internal resistance of the battery?',
   O(sf(r_, 2)), [O('5.0'), O('6.0'), O('10')], 'A',
   r'$I_1=\sqrt{\dfrac{8.0}{2.0}}=%s$ A，$I_2=\sqrt{\dfrac{8.0}{8.0}}=1.0$ A。$\varepsilon=%s(2.0+r)=1.0(8.0+r)$，得 $r=%s\,\Omega$（$\varepsilon=%s$ V）。B：取了兩個電阻的平均值；C：取了兩個電阻之差；D：取了兩個電阻之和。' % (sf(I1, 2), sf(I1, 2), sf(r_, 2), sf(e, 2)),
   r'$I_1=\sqrt{\dfrac{8.0}{2.0}}=%s$ A, $I_2=\sqrt{\dfrac{8.0}{8.0}}=1.0$ A. $\varepsilon=%s(2.0+r)=1.0(8.0+r)$, giving $r=%s\,\Omega$ ($\varepsilon=%s$ V). B: average of the two resistances; C: their difference; D: their sum.' % (sf(I1, 2), sf(I1, 2), sf(r_, 2), sf(e, 2)))
# =====================================================================
# SQ：電路中的功率（10 題）
# =====================================================================
# ---- 易 ----
V0, P0, V1 = 24.0, 60.0, 12.0
I0 = P0 / V0
R = V0 * V0 / P0
P1 = V1 * V1 / R
sq(PW, 1, r'一個貨車燈泡標有「24 V，60 W」。',
   r'A lorry lamp is marked ‘24 V, 60 W’.',
   [P(1, 2, r'求燈泡正常發亮時的電流。', r'Find the current when the lamp works normally.',
      r'$I=\dfrac{60}{24}=%s$ A' % sf(I0, 2), r'$I=\dfrac{60}{24}=%s$ A' % sf(I0, 2), '1'),
    P(1, 2, r'求燈泡正常發亮時的電阻。', r'Find the resistance of the lamp when it works normally.',
      r'$R=\dfrac{24}{%s}=%s\,\Omega$' % (sf(I0, 2), sf(R, 2)), r'$R=\dfrac{24}{%s}=%s\,\Omega$' % (sf(I0, 2), sf(R, 2)), '1'),
    P(2, 2, r'假設燈泡的電阻不變，若把它接到 12 V 的電源，它的功率是多少？', r'Assuming the resistance of the lamp is constant, what is its power when connected to a 12 V supply?',
      r'$P=\dfrac{12^2}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(R, 2), sf(P1, 2)), r'$P=\dfrac{12^2}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(R, 2), sf(P1, 2)), '1M+1A'),
    P(1, 2, r'實際上燈泡在 12 V 時的功率比 (c) 的答案大。提出一個原因。', r'In fact the power of the lamp at 12 V is larger than the answer to (c). Suggest a reason.',
      r'電壓較低時燈絲溫度較低，電阻較小。', r'At a lower voltage the filament is cooler, so its resistance is smaller.', '1')])

e, R1, R2 = 6.0, 2.0, 4.0
I = e / (R1 + R2)
f = PIC + bat(0, 4.8, 2.4, '6.0 V') + W((0, 2.4), (0, 0)) + chain(0, 4.8, 0, [('R', O('2.0')), ('R', O('4.0'))], below=True) + W((4.8, 0), (4.8, 2.4)) + END
sq(PW, 1, r'在圖示的電路中，6.0 V 電池組的內阻可略去不計。',
   r'In the circuit shown, the 6.0 V battery has negligible internal resistance.',
   [P(1, 2, r'求電路中的電流。', r'Find the current in the circuit.', r'$I=\dfrac{6.0}{2.0+4.0}=%s$ A' % sf(I, 2), r'$I=\dfrac{6.0}{2.0+4.0}=%s$ A' % sf(I, 2), '1'),
    P(2, 3, r'求每個電阻器消耗的功率。', r'Find the power dissipated in each resistor.',
      r'$P_{2.0}=%s^2\times2.0=%s$ W \quad 1\\$P_{4.0}=%s^2\times4.0=%s$ W \quad 1' % (sf(I, 2), sf(I * I * R1, 2), sf(I, 2), sf(I * I * R2, 2)),
      r'$P_{2.0}=%s^2\times2.0=%s$ W \quad 1\\$P_{4.0}=%s^2\times4.0=%s$ W \quad 1' % (sf(I, 2), sf(I * I * R1, 2), sf(I, 2), sf(I * I * R2, 2)), '1+1'),
    P(1, 2, r'證明兩個電阻器的總功率等於電池組輸出的功率。', r'Show that the total power of the two resistors equals the power delivered by the battery.',
      r'$%s+%s=%s$ W；$VI=6.0\times%s=%s$ W，兩者相等' % (sf(I * I * R1, 2), sf(I * I * R2, 2), sf(I * I * (R1 + R2), 2), sf(I, 2), sf(e * I, 2)),
      r'$%s+%s=%s$ W; $VI=6.0\times%s=%s$ W, which are equal' % (sf(I * I * R1, 2), sf(I * I * R2, 2), sf(I * I * (R1 + R2), 2), sf(I, 2), sf(e * I, 2)), '1')],
   fig=f)

e, r_, I = 4.5, 0.50, 0.60
sq(PW, 1, r'一個電動勢為 4.5 V、內阻為 $0.50\,\Omega$ 的電池組向一個電動玩具輸出 0.60 A 的電流。',
   r'A battery of e.m.f. 4.5 V and internal resistance $0.50\,\Omega$ delivers a current of 0.60 A to an electric toy.',
   [P(1, 2, r'求電池組提供的總功率。', r'Find the total power supplied by the battery.', r'$\varepsilon I=4.5\times0.60=%s$ W' % sf(e * I, 2), r'$\varepsilon I=4.5\times0.60=%s$ W' % sf(e * I, 2), '1'),
    P(1, 2, r'求內阻消耗的功率。', r'Find the power dissipated in the internal resistance.', r'$I^2r=0.60^2\times0.50=%s$ W' % sf(I * I * r_, 2), r'$I^2r=0.60^2\times0.50=%s$ W' % sf(I * I * r_, 2), '1'),
    P(1, 2, r'求輸出到玩具的功率。', r'Find the power delivered to the toy.', r'$%s-%s=%s$ W' % (sf(e * I, 2), sf(I * I * r_, 2), sf(e * I - I * I * r_, 3)), r'$%s-%s=%s$ W' % (sf(e * I, 2), sf(I * I * r_, 2), sf(e * I - I * I * r_, 3)), '1'),
    P(1, 2, r'求電池組的端電壓。', r'Find the terminal voltage of the battery.', r'$4.5-0.60\times0.50=%s$ V' % sf(e - I * r_, 2), r'$4.5-0.60\times0.50=%s$ V' % sf(e - I * r_, 2), '1')])

e, r_, RL = 4.5, 1.0, 8.0
I1 = e / (r_ + RL)
P1 = I1 * I1 * RL
I2 = e / (r_ + RL / 2)
V2 = I2 * RL / 2
P2 = V2 * V2 / RL
f = PIC + batr(0, 3.0, 3.6, r'$\varepsilon=4.5$ V, $r=1.0\,\Omega$') + W((3.0, 3.6), (5.6, 3.6), (5.6, 1.2)) + W((0, 3.6), (0, 1.2), (1.0, 1.2)) + PAR(1.0, 4.6, 1.2, [('L', r'L$_1$')], [('L', r'L$_2$'), ('S', 'S')]) + W((4.6, 1.2), (5.6, 1.2)) + END
sq(PW, 2, r'兩個相同的燈泡 L$_1$ 和 L$_2$ 接到一個電動勢為 4.5 V、內阻為 $1.0\,\Omega$ 的電池組，如圖所示。每個燈泡的電阻為 $8.0\,\Omega$，假設不變。',
   r'Two identical lamps L$_1$ and L$_2$ are connected to a battery of e.m.f. 4.5 V and internal resistance $1.0\,\Omega$, as shown. Each lamp has a resistance of $8.0\,\Omega$, assumed constant.',
   [P(2, 3, r'開關 S 斷開時，求 L$_1$ 的功率。', r'With switch S open, find the power of L$_1$.',
      r'$I=\dfrac{4.5}{8.0+1.0}=%s$ A \quad 1M\\$P=%s^2\times8.0=%s$ W \quad 1A' % (sf(I1), sf(I1), sf(P1)),
      r'$I=\dfrac{4.5}{8.0+1.0}=%s$ A \quad 1M\\$P=%s^2\times8.0=%s$ W \quad 1A' % (sf(I1), sf(I1), sf(P1)), '1M+1A'),
    P(2, 3, r'S 閉合後，求 L$_1$ 的功率。', r'After S is closed, find the power of L$_1$.',
      r'$I=\dfrac{4.5}{4.0+1.0}=%s$ A，端電壓 $=%s$ V \quad 1M\\$P=\dfrac{%s^2}{8.0}=%s$ W \quad 1A' % (sf(I2, 2), sf(V2, 2), sf(V2, 2), sf(P2, 2)),
      r'$I=\dfrac{4.5}{4.0+1.0}=%s$ A, terminal voltage $=%s$ V \quad 1M\\$P=\dfrac{%s^2}{8.0}=%s$ W \quad 1A' % (sf(I2, 2), sf(V2, 2), sf(V2, 2), sf(P2, 2)), '1M+1A'),
    P(2, 3, r'解釋為何 S 閉合後 L$_1$ 變暗。', r'Explain why L$_1$ becomes dimmer after S is closed.',
      r'外電阻減少，總電流增加，內阻上的電壓 $Ir$ 增加。 \quad 1\\端電壓（L$_1$ 兩端的電壓）下降，所以 L$_1$ 的功率減少。 \quad 1',
      r'The external resistance falls and the total current rises, so the voltage $Ir$ across the internal resistance rises. \quad 1\\The terminal voltage (the voltage across L$_1$) falls, so the power of L$_1$ decreases. \quad 1', '1+1')],
   fig=f)

e, r_ = 6.0, 2.0
Rs = [0.5, 1.0, 2.0, 4.0, 8.0]
Ps = [e * e * x / (x + r_) ** 2 for x in Rs]
show = [sf(Ps[0]), '?', sf(Ps[2]), '?', sf(Ps[4])]
rows = [(r'$R$ / $\Omega$', ['0.5', '1.0', '2.0', '4.0', '8.0']), ('$P$ / W', show)]
sq(PW, 2, r'一個電動勢為 6.0 V、內阻為 $2.0\,\Omega$ 的電池組接到一個可變電阻器 $R$。下表列出 $R$ 取不同數值時 $R$ 消耗的功率 $P$。',
   r'A battery of e.m.f. 6.0 V and internal resistance $2.0\,\Omega$ is connected to a variable resistor $R$. The table shows the power $P$ dissipated in $R$ for different values of $R$.',
   [P(3, 4, r'計算表中兩個缺少的數值。', r'Calculate the two missing values in the table.',
      r'$R=1.0\,\Omega$：$I=\dfrac{6.0}{3.0}=2.0$ A，$P=2.0^2\times1.0=%s$ W \quad 1M+1A\\$R=4.0\,\Omega$：$I=1.0$ A，$P=%s$ W \quad 1A' % (sf(Ps[1]), sf(Ps[3])),
      r'$R=1.0\,\Omega$: $I=\dfrac{6.0}{3.0}=2.0$ A, $P=2.0^2\times1.0=%s$ W \quad 1M+1A\\$R=4.0\,\Omega$: $I=1.0$ A, $P=%s$ W \quad 1A' % (sf(Ps[1]), sf(Ps[3])), '1M+1A+1A'),
    P(1, 1, r'根據表中數據，$R$ 等於多少時 $P$ 最大？', r'According to the table, for what value of $R$ is $P$ the largest?', r'$2.0\,\Omega$（由表中讀出）', r'$2.0\,\Omega$ (read from the table)', '1'),
    P(2, 3, r'解釋為何 $R$ 很小時 $P$ 也很小。', r'Explain why $P$ is small when $R$ is very small.',
      r'$R$ 很小時電流雖大，但 $R$ 兩端的電壓很小（大部分電動勢落在內阻上）。 \quad 1\\$P=I^2R$ 中 $R$ 很小，所以功率小；大部分功率在內阻中消耗。 \quad 1',
      r'When $R$ is very small the current is large, but the voltage across $R$ is very small (most of the e.m.f. is across the internal resistance). \quad 1\\In $P=I^2R$, $R$ is very small, so the power is small; most of the power is dissipated in the internal resistance. \quad 1', '1+1')],
   fig=table(rows, cw=1.2, hw=1.6))

R1, R2, Pm = 12.0, 48.0, 3.0
I1, I2 = math.sqrt(Pm / R1), math.sqrt(Pm / R2)
V1, V2 = I1 * R1, I2 * R2
Vs = I2 * (R1 + R2)
Ppar = V1 * V1 / R1 + V1 * V1 / R2
sq(PW, 2, r'電阻器 X 標有「$12\,\Omega$，3.0 W」，電阻器 Y 標有「$48\,\Omega$，3.0 W」，3.0 W 是它們的最大額定功率。',
   r'Resistor X is marked ‘$12\,\Omega$, 3.0 W’ and resistor Y is marked ‘$48\,\Omega$, 3.0 W’, where 3.0 W is their maximum power rating.',
   [P(2, 3, r'求通過 X 和 Y 的最大電流。', r'Find the maximum currents through X and Y.',
      r'$I_X=\sqrt{\dfrac{3.0}{12}}=%s$ A \quad 1\\$I_Y=\sqrt{\dfrac{3.0}{48}}=%s$ A \quad 1' % (sf(I1, 2), sf(I2, 2)),
      r'$I_X=\sqrt{\dfrac{3.0}{12}}=%s$ A \quad 1\\$I_Y=\sqrt{\dfrac{3.0}{48}}=%s$ A \quad 1' % (sf(I1, 2), sf(I2, 2)), '1+1'),
    P(2, 3, r'把 X 和 Y 串聯，求電源電壓的最大值，使兩者都不超出額定功率。', r'X and Y are connected in series. Find the maximum supply voltage so that neither exceeds its rating.',
      r'電流最大為 %s A \quad 1M\\$V=%s\times(12+48)=%s$ V \quad 1A' % (sf(I2, 2), sf(I2, 2), sf(Vs, 2)),
      r'The current can be at most %s A \quad 1M\\$V=%s\times(12+48)=%s$ V \quad 1A' % (sf(I2, 2), sf(I2, 2), sf(Vs, 2)), '1M+1A'),
    P(2, 3, r'改為把 X 和 Y 並聯，求電源電壓的最大值，以及此時兩者的總功率。', r'X and Y are now connected in parallel. Find the maximum supply voltage and the total power of the two resistors at this voltage.',
      r'X 最大電壓 $=%s$ V，Y 最大電壓 $=%s$ V，所以最大為 %s V \quad 1\\總功率 $=3.0+\dfrac{%s^2}{48}=%s$ W \quad 1' % (sf(V1, 2), sf(V2, 2), sf(V1, 2), sf(V1, 2), sf(Ppar, 3)),
      r'Maximum voltage for X $=%s$ V and for Y $=%s$ V, so the maximum is %s V \quad 1\\Total power $=3.0+\dfrac{%s^2}{48}=%s$ W \quad 1' % (sf(V1, 2), sf(V2, 2), sf(V1, 2), sf(V1, 2), sf(Ppar, 3)), '1+1')])

e, r_, I1, I2 = 12.0, 0.050, 10.0, 110.0
V1 = e - I1 * r_
RL = V1 / I1
V2 = e - I2 * r_
Pl1, Pl2 = V1 * I1, V2 * V2 / RL
sq(PW, 2, r'一個汽車電池的電動勢為 12.0 V，內阻為 $0.050\,\Omega$。只開車頭燈時，電池輸出 10 A 的電流。啟動摩打開動時，總電流增至 110 A。假設車頭燈的電阻不變。',
   r'A car battery has an e.m.f. of 12.0 V and an internal resistance of $0.050\,\Omega$. With only the headlamps on, the battery delivers a current of 10 A. When the starter motor is switched on, the total current rises to 110 A. Assume the resistance of the headlamps is constant.',
   [P(2, 3, r'求只開車頭燈時電池的端電壓及車頭燈的總電阻。', r'Find the terminal voltage of the battery and the total resistance of the headlamps with only the headlamps on.',
      r'$V=12.0-10\times0.050=%s$ V \quad 1\\$R=\dfrac{%s}{10}=%s\,\Omega$ \quad 1' % (sf(V1), sf(V1), sf(RL)),
      r'$V=12.0-10\times0.050=%s$ V \quad 1\\$R=\dfrac{%s}{10}=%s\,\Omega$ \quad 1' % (sf(V1), sf(V1), sf(RL)), '1+1'),
    P(1, 2, r'求啟動摩打開動時電池的端電壓。', r'Find the terminal voltage of the battery when the starter motor is on.',
      r'$V=12.0-110\times0.050=%s$ V' % sf(V2, 2), r'$V=12.0-110\times0.050=%s$ V' % sf(V2, 2), '1'),
    P(2, 3, r'求啟動摩打開動前後車頭燈的總功率，並解釋司機會觀察到甚麼。', r'Find the total power of the headlamps before and after the starter motor is switched on, and explain what the driver will observe.',
      r'之前 $=%s\times10=%s$ W；之後 $=\dfrac{%s^2}{%s}=%s$ W \quad 1\\端電壓大幅下降，車頭燈功率減少，所以車頭燈明顯變暗 \quad 1' % (sf(V1), sf(Pl1), sf(V2, 2), sf(RL), sf(Pl2)),
      r'Before $=%s\times10=%s$ W; after $=\dfrac{%s^2}{%s}=%s$ W \quad 1\\The terminal voltage drops sharply and the power of the headlamps decreases, so the headlamps become noticeably dimmer \quad 1' % (sf(V1), sf(Pl1), sf(V2, 2), sf(RL), sf(Pl2)), '1+1')])

e, R = 12.0, 24.0
P1 = e * e / R
f = PIC + bat(0, 5.2, 3.6, '12 V') + W((0, 3.6), (0, 0)) + W((5.2, 3.6), (5.2, 0)) + W((0, 1.8), (1.0, 1.8)) + W((4.2, 1.8), (5.2, 1.8))
f += chain(1.0, 4.2, 1.8, [('S', r'S$_1$'), ('R', 'X')]) + chain(0, 5.2, 0, [None, ('S', r'S$_2$'), ('R', 'Y'), None], below=True) + W((1.0, 1.8), (1.0, 1.8))
f += D((0, 1.8), (5.2, 1.8)) + END
sq(PW, 2, r'一個電暖爐有兩條相同的發熱線 X 和 Y，每條電阻為 $24\,\Omega$，接到一個內阻可略去不計的 12 V 電源，如圖所示。',
   r'A heater has two identical heating wires X and Y, each of resistance $24\,\Omega$, connected to a 12 V supply of negligible internal resistance, as shown.',
   [P(1, 2, r'只閉合 S$_1$ 時，電暖爐的功率是多少？', r'What is the power of the heater with only S$_1$ closed?',
      r'$P=\dfrac{12^2}{24}=%s$ W' % sf(P1, 2), r'$P=\dfrac{12^2}{24}=%s$ W' % sf(P1, 2), '1'),
    P(2, 2, r'S$_1$ 和 S$_2$ 都閉合時，電暖爐的功率和電源輸出的電流是多少？', r'With both S$_1$ and S$_2$ closed, what are the power of the heater and the current from the supply?',
      r'$P=2\times%s=%s$ W \quad 1\\$I=\dfrac{%s}{12}=%s$ A \quad 1' % (sf(P1, 2), sf(2 * P1, 2), sf(2 * P1, 2), sf(2 * P1 / e, 2)),
      r'$P=2\times%s=%s$ W \quad 1\\$I=\dfrac{%s}{12}=%s$ A \quad 1' % (sf(P1, 2), sf(2 * P1, 2), sf(2 * P1, 2), sf(2 * P1 / e, 2)), '1+1'),
    P(2, 3, r'若把 X 和 Y 改為串聯接到同一電源，功率會是多少？這個接法適合作「高溫」還是「低溫」設定？', r'If X and Y were instead connected in series to the same supply, what would the power be? Is this connection suitable for the ‘high’ or the ‘low’ setting?',
      r'$P=\dfrac{12^2}{48}=%s$ W \quad 1\\「低溫」設定（功率最小） \quad 1' % sf(e * e / (2 * R), 2),
      r'$P=\dfrac{12^2}{48}=%s$ W \quad 1\\The ‘low’ setting (smallest power) \quad 1' % sf(e * e / (2 * R), 2), '1+1')],
   fig=f)

V0, P0, e, r_ = 12.0, 24.0, 12.0, 0.40
RL = V0 * V0 / P0
I1 = e / (RL + r_)
PL1 = I1 * I1 * RL
eff = PL1 / (e * I1) * 100
I2 = e / (RL / 2 + r_)
V2 = I2 * RL / 2
PL2 = V2 * V2 / RL
f = PIC + batr(0, 3.0, 2.6, r'$\varepsilon=12$ V, $r=0.40\,\Omega$') + W((3.0, 2.6), (5.0, 2.6), (5.0, 0)) + W((0, 2.6), (0, 0)) + chain(0, 5.0, 0, [None, ('L', 'L'), None], below=True) + END
sq(PW, 3, r'一個標有「12 V，24 W」的燈泡 L 接到一個電動勢為 12 V、內阻為 $0.40\,\Omega$ 的電池組，如圖所示。假設燈泡的電阻不變。',
   r'A lamp L marked ‘12 V, 24 W’ is connected to a battery of e.m.f. 12 V and internal resistance $0.40\,\Omega$, as shown. Assume the resistance of the lamp is constant.',
   [P(2, 3, r'求燈泡的電阻及電路中的電流。', r'Find the resistance of the lamp and the current in the circuit.',
      r'$R=\dfrac{12^2}{24}=%s\,\Omega$ \quad 1\\$I=\dfrac{12}{%s+0.40}=%s$ A \quad 1' % (sf(RL, 2), sf(RL, 2), sf(I1)),
      r'$R=\dfrac{12^2}{24}=%s\,\Omega$ \quad 1\\$I=\dfrac{12}{%s+0.40}=%s$ A \quad 1' % (sf(RL, 2), sf(RL, 2), sf(I1)), '1+1'),
    P(2, 3, r'求燈泡的功率，以及電池組總功率中輸出到燈泡的百分比。', r'Find the power of the lamp, and the percentage of the total power of the battery that is delivered to the lamp.',
      r'$P_L=%s^2\times%s=%s$ W \quad 1\\百分比 $=\dfrac{%s}{%s+0.40}\times100\%%=%s\%%$ \quad 1' % (sf(I1), sf(RL, 2), sf(PL1), sf(RL, 2), sf(RL, 2), sf(eff, 2)),
      r'$P_L=%s^2\times%s=%s$ W \quad 1\\Percentage $=\dfrac{%s}{%s+0.40}\times100\%%=%s\%%$ \quad 1' % (sf(I1), sf(RL, 2), sf(PL1), sf(RL, 2), sf(RL, 2), sf(eff, 2)), '1+1'),
    P(3, 4, r'把另一個相同的燈泡與 L 並聯。求每個燈泡的功率。', r'Another identical lamp is connected in parallel with L. Find the power of each lamp.',
      r'外電阻 $=%s\,\Omega$，$I=\dfrac{12}{%s+0.40}=%s$ A \quad 1M\\端電壓 $=%s\times%s=%s$ V \quad 1M\\每個燈泡 $P=\dfrac{%s^2}{%s}=%s$ W \quad 1A' % (sf(RL / 2, 2), sf(RL / 2, 2), sf(I2), sf(I2), sf(RL / 2, 2), sf(V2), sf(V2), sf(RL, 2), sf(PL2)),
      r'External resistance $=%s\,\Omega$, $I=\dfrac{12}{%s+0.40}=%s$ A \quad 1M\\Terminal voltage $=%s\times%s=%s$ V \quad 1M\\Each lamp $P=\dfrac{%s^2}{%s}=%s$ W \quad 1A' % (sf(RL / 2, 2), sf(RL / 2, 2), sf(I2), sf(I2), sf(RL / 2, 2), sf(V2), sf(V2), sf(RL, 2), sf(PL2)), '1M+1M+1A')],
   fig=f)

Ra, Pa, Rb, Pb = 2.0, 18.0, 5.0, 20.0
Ia, Ib = math.sqrt(Pa / Ra), math.sqrt(Pb / Rb)
Va, Vb = Ia * Ra, Ib * Rb
r_ = (Vb - Va) / (Ia - Ib)
e = Va + Ia * r_
rows = [(r'$R$ / $\Omega$', ['2.0', '5.0']), (r'$R$ 的功率 / W', ['18', '20'])]
rows_en = [(r'$R$ / $\Omega$', ['2.0', '5.0']), (r'Power in $R$ / W', ['18', '20'])]
sq(PW, 3, r'一個電動勢和內阻都未知的電池組先後接到兩個不同的電阻器 $R$，電阻器消耗的功率如下表所示。',
   r'A battery of unknown e.m.f. and internal resistance is connected in turn to two different resistors $R$. The powers dissipated in the resistors are shown in the table.',
   [P(2, 3, r'求每次電路中的電流。', r'Find the current in the circuit in each case.',
      r'$I_1=\sqrt{\dfrac{18}{2.0}}=%s$ A \quad 1\\$I_2=\sqrt{\dfrac{20}{5.0}}=%s$ A \quad 1' % (sf(Ia, 2), sf(Ib, 2)),
      r'$I_1=\sqrt{\dfrac{18}{2.0}}=%s$ A \quad 1\\$I_2=\sqrt{\dfrac{20}{5.0}}=%s$ A \quad 1' % (sf(Ia, 2), sf(Ib, 2)), '1+1'),
    P(3, 4, r'求電池組的電動勢 $\varepsilon$ 和內阻 $r$。', r'Find the e.m.f. $\varepsilon$ and internal resistance $r$ of the battery.',
      r'$\varepsilon=%s(2.0+r)=%s(5.0+r)$ \quad 1M\\$r=%s\,\Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(Ia, 2), sf(Ib, 2), sf(r_, 2), sf(e, 2)),
      r'$\varepsilon=%s(2.0+r)=%s(5.0+r)$ \quad 1M\\$r=%s\,\Omega$ \quad 1A\\$\varepsilon=%s$ V \quad 1A' % (sf(Ia, 2), sf(Ib, 2), sf(r_, 2), sf(e, 2)), '1M+1A+1A'),
    P(1, 2, r'接上 $5.0\,\Omega$ 電阻器時，內阻消耗的功率是多少？', r'What is the power dissipated in the internal resistance with the $5.0\,\Omega$ resistor connected?',
      r'$I^2r=%s^2\times%s=%s$ W' % (sf(Ib, 2), sf(r_, 2), sf(Ib * Ib * r_, 2)), r'$I^2r=%s^2\times%s=%s$ W' % (sf(Ib, 2), sf(r_, 2), sf(Ib * Ib * r_, 2)), '1')],
   fig_zh=table(rows, cw=1.3, hw=3.0), fig_en=table(rows_en, cw=1.3, hw=3.4))

# =====================================================================
# S：電路中的功率（7 題）
# =====================================================================
I, R = 0.40, 15.0
s(PW, 1, 2, 2, r'通過一個 $15\,\Omega$ 電阻器的電流為 0.40 A。求電阻器消耗的功率。',
  r'The current through a $15\,\Omega$ resistor is 0.40 A. Find the power dissipated in the resistor.',
  r'$P=I^2R=0.40^2\times15$ \quad 1M\\$=%s$ W \quad 1A' % sf(I * I * R, 2), r'$P=I^2R=0.40^2\times15$ \quad 1M\\$=%s$ W \quad 1A' % sf(I * I * R, 2))

V, Pr = 3.0, 0.60
s(PW, 1, 2, 3, r'一個小燈泡標有「3.0 V，0.60 W」。求燈泡正常發亮時的電流及電阻。',
  r'A small lamp is marked ‘3.0 V, 0.60 W’. Find the current and the resistance of the lamp when it works normally.',
  r'$I=\dfrac{0.60}{3.0}=%s$ A \quad 1\\$R=\dfrac{3.0}{%s}=%s\,\Omega$ \quad 1' % (sf(Pr / V, 2), sf(Pr / V, 2), sf(V * V / Pr, 2)),
  r'$I=\dfrac{0.60}{3.0}=%s$ A \quad 1\\$R=\dfrac{3.0}{%s}=%s\,\Omega$ \quad 1' % (sf(Pr / V, 2), sf(Pr / V, 2), sf(V * V / Pr, 2)))

e, r_ = 1.5, 0.20
I = e / r_
s(PW, 2, 2, 3, r'一個電動勢為 1.5 V、內阻為 $0.20\,\Omega$ 的電池被一條電阻可略去不計的導線短路。求電流及電池內阻消耗的功率。',
  r'A cell of e.m.f. 1.5 V and internal resistance $0.20\,\Omega$ is short-circuited by a wire of negligible resistance. Find the current and the power dissipated in the internal resistance.',
  r'$I=\dfrac{1.5}{0.20}=%s$ A \quad 1\\$P=I^2r=%s^2\times0.20=%s$ W \quad 1' % (sf(I, 2), sf(I, 2), sf(I * I * r_, 2)),
  r'$I=\dfrac{1.5}{0.20}=%s$ A \quad 1\\$P=I^2r=%s^2\times0.20=%s$ W \quad 1' % (sf(I, 2), sf(I, 2), sf(I * I * r_, 2)))

s(PW, 2, 2, 3, r'燈泡 X 標有「6.0 V，12 W」，燈泡 Y 標有「6.0 V，6.0 W」。把兩者並聯，接到一個內阻可略去不計的 6.0 V 電池組。求電池組輸出的總電流及總功率。',
  r'Lamp X is marked ‘6.0 V, 12 W’ and lamp Y is marked ‘6.0 V, 6.0 W’. They are connected in parallel to a 6.0 V battery of negligible internal resistance. Find the total current and the total power delivered by the battery.',
  r'兩燈都正常發亮：$I=\dfrac{12}{6.0}+\dfrac{6.0}{6.0}=3.0$ A \quad 1\\$P=12+6.0=18$ W \quad 1',
  r'Both lamps work normally: $I=\dfrac{12}{6.0}+\dfrac{6.0}{6.0}=3.0$ A \quad 1\\$P=12+6.0=18$ W \quad 1')

r_, fr = 0.50, 0.90
R = fr * r_ / (1 - fr)
s(PW, 2, 2, 3, r'一個內阻為 $0.50\,\Omega$ 的電池組接到一個電阻器 $R$。電池組提供的總功率中有 90\% 輸出到 $R$。求 $R$。',
  r'A battery of internal resistance $0.50\,\Omega$ is connected to a resistor $R$. 90\% of the total power supplied by the battery is delivered to $R$. Find $R$.',
  r'電流相同，$\dfrac{R}{R+0.50}=0.90$ \quad 1M\\$R=%s\,\Omega$ \quad 1A' % sf(R, 2),
  r'The current is common, $\dfrac{R}{R+0.50}=0.90$ \quad 1M\\$R=%s\,\Omega$ \quad 1A' % sf(R, 2))

e, r_, Pt = 12.0, 0.40, 50.0
a, b, c = Pt, 2 * Pt * r_ - e * e, Pt * r_ * r_
d = math.sqrt(b * b - 4 * a * c)
Ra, Rb = (-b - d) / (2 * a), (-b + d) / (2 * a)
for x in (Ra, Rb):
    assert abs((e / (x + r_)) ** 2 * x - Pt) < 1e-9
s(PW, 3, 3, 5, r'一個發熱元件接到一個電動勢為 12.0 V、內阻為 $0.40\,\Omega$ 的電池組，要產生 50 W 的功率。求發熱元件可能的兩個電阻值，並指出哪一個較好及原因。',
  r'A heating element is connected to a battery of e.m.f. 12.0 V and internal resistance $0.40\,\Omega$ and is to produce a power of 50 W. Find the two possible resistances of the element, and state which one is better with a reason.',
  r'$\left(\dfrac{12.0}{R+0.40}\right)^2R=50$，即 $50R^2-104R+8=0$ \quad 1M\\$R=%s\,\Omega$ 或 $%s\,\Omega$ \quad 1A\\$%s\,\Omega$ 較好：電流較小，內阻浪費的功率較少 \quad 1' % (sf(Rb, 2), sf(Ra, 1), sf(Rb, 2)),
  r'$\left(\dfrac{12.0}{R+0.40}\right)^2R=50$, i.e. $50R^2-104R+8=0$ \quad 1M\\$R=%s\,\Omega$ or $%s\,\Omega$ \quad 1A\\$%s\,\Omega$ is better: the current is smaller, so less power is wasted in the internal resistance \quad 1' % (sf(Rb, 2), sf(Ra, 1), sf(Rb, 2)))

e, r_, RL, Vmin = 6.0, 0.50, 12.0, 5.0
Imax = (e - Vmin) / r_
Rmin = Vmin / Imax
nmax = int(RL / Rmin)
s(PW, 3, 3, 5, r'一個電動勢為 6.0 V、內阻為 $0.50\,\Omega$ 的電池組接到多個並聯的相同燈泡，每個燈泡的電阻為 $12\,\Omega$（假設不變）。若電池組的端電壓不可低於 5.0 V，最多可以並聯多少個燈泡？',
  r'A battery of e.m.f. 6.0 V and internal resistance $0.50\,\Omega$ is connected to a number of identical lamps in parallel, each of resistance $12\,\Omega$ (assumed constant). If the terminal voltage of the battery must not fall below 5.0 V, what is the maximum number of lamps that can be connected in parallel?',
  r'內阻上的電壓最多 1.0 V，$I_\text{max}=\dfrac{1.0}{0.50}=%s$ A \quad 1M\\外電阻最少 $=\dfrac{5.0}{%s}=%s\,\Omega$ \quad 1M\\$\dfrac{12}{n}\geq%s$，$n\leq%s$，最多 %d 個 \quad 1A' % (sf(Imax, 2), sf(Imax, 2), sf(Rmin, 2), sf(Rmin, 2), sf(RL / Rmin, 2), nmax),
  r'The voltage across the internal resistance is at most 1.0 V, $I_\text{max}=\dfrac{1.0}{0.50}=%s$ A \quad 1M\\Minimum external resistance $=\dfrac{5.0}{%s}=%s\,\Omega$ \quad 1M\\$\dfrac{12}{n}\geq%s$, $n\leq%s$, at most %d lamps \quad 1A' % (sf(Imax, 2), sf(Imax, 2), sf(Rmin, 2), sf(Rmin, 2), sf(RL / Rmin, 2), nmax))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('meters', 'MC'): 33, ('meters', 'SQ'): 20, ('meters', 'S'): 13,
                             ('power', 'MC'): 17, ('power', 'SQ'): 10, ('power', 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    dc = Counter(q['diff'] for q in Q)
    assert abs(dc[1] - 30) <= 3 and abs(dc[2] - 50) <= 4 and abs(dc[3] - 20) <= 3, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 3, ac
    return dc, ac


_DC, _AC = _selfcheck()
if __name__ == '__main__':
    print(len(Q), dict(_DC), dict(_AC))
