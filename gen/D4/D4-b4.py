# D4 新題批次 D4-b4：地線與安全（earth）、保險絲與斷路器（fuse）
# focus：以地線作用、觸電分析及安全答題句為主。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次電路圖用電路符號）

TOPICS = {'earth': {'zh': '地線與安全', 'en': 'Earthing and safety'},
          'fuse': {'zh': '保險絲與斷路器', 'en': 'Fuses and circuit breakers'}}

V = 220  # 市電電壓


# ---------------- 數字格式（四捨五入） ----------------
def _q(x, d):
    return Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    ex = math.floor(math.log10(abs(float('%.12g' % x))))
    d = n - 1 - ex
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (ex + 1):
        d -= 1
        v = _q(x, d)
    if d < 0:
        return '%d' % int(v)
    return '%.*f' % (d, v)


def fuse_for(I, ratings):
    """額定值略大於 I 的最小保險絲。"""
    return min(r for r in ratings if r > I)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'

LAB = {
    'zh': {'fuse': '保險絲', 'sw': '開關', 'elem': '發熱元件', 'lamp': '燈泡', 'motor': '電動機', 'case': '金屬外殼', 'rccb': '漏電斷路器',
           'stool': '乾木凳', 'exp': '外露部分', 'di': '雙重絕緣標誌', 'tap': '已接地的金屬水龍頭', 'floor': '地面'},
    'en': {'fuse': 'fuse', 'sw': 'switch', 'elem': 'heating element', 'lamp': 'lamp', 'motor': 'motor', 'case': 'metal case', 'rccb': 'RCCB',
           'stool': 'dry wooden stool', 'exp': 'exposed part', 'di': 'double insulation symbol', 'tap': 'earthed metal tap',
           'floor': 'floor'},
}


def ground(x1, x2, y):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1 + 0.15
    while x < x2 + 0.01:
        s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.22
    return s


def person(x, yf, hands, lab=None, labpos='right'):
    """簡單人形：腳在 y=yf，hands 為手的位置。"""
    s = r'\draw[thick] (%.3f,%.3f) circle (0.17);' % (x, yf + 1.62)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, yf + 1.45, x, yf + 0.75)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.22, yf, x, yf + 0.75, x + 0.22, yf)
    for hx, hy in hands:
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, yf + 1.3, hx, hy)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (labpos, x + (0.25 if labpos == 'right' else -0.25), yf + 1.62, lab)
    return s


def app(L, fuse='L', sw='L', elem='elem', X=False, Ybreak=False, earth=True, pers=False, rccb=False, Z=False,
        pts=()):
    """電器電路：L、N、E 由左方接入；發熱元件（電阻符號）在金屬外殼（虛線）內。
    X：火線在 X 碰到外殼；Z：中線在 Z 碰到外殼；Ybreak：地線在 Y 斷開；pers：一人站在地上觸摸外殼。"""
    t = LAB[L]
    b = PIC
    yL, yN, yE = 2.0, 0.9, 0.0
    b += r'\node[anchor=east] at (-0.1,%.2f) {L}; \node[anchor=east] at (-0.1,%.2f) {N};' % (yL, yN)
    if earth:
        b += r'\node[anchor=east] at (-0.1,%.2f) {E};' % yE
    xs = 0.0
    if rccb:
        b += r'\draw[thick] (0.4,0.55) rectangle (1.5,2.35); \node[above,inner sep=4pt] at (0.95,2.35) {%s};' % t['rccb']
        b += r'\draw (0,%.2f) -- (0.4,%.2f) (0,%.2f) -- (0.4,%.2f);' % (yL, yL, yN, yN)
        xs = 1.5
    for y, w in ((yL, 'L'), (yN, 'N')):
        path = r'\draw (%.3f,%.3f) -- (1.9,%.3f)' % (xs, y, y)
        lp = 'l' if w == 'L' else 'l_'
        if fuse == w:
            path += r' to[fuse,%s=%s] (3.1,%.3f)' % (lp, t['fuse'], y)
        else:
            path += r' -- (3.1,%.3f)' % y
        if sw == w:
            path += r' -- (3.4,%.3f) to[nos,%s=%s] (4.5,%.3f)' % (y, lp, t['sw'], y)
        path += r' -- (6.2,%.3f);' % y
        b += path
    b += r'\draw (6.2,%.3f) to[%s] (6.2,%.3f);' % (yL, 'lamp' if elem == 'lamp' else 'R', yN)
    b += r'\node[anchor=west] at (%.2f,1.45) {%s};' % (6.85 if elem == 'lamp' else 6.55, t[elem])
    b += r'\draw[dashed,thick] (4.8,-0.45) rectangle (9.4,2.6);'
    b += r'\node[anchor=south] at (7.1,2.62) {%s};' % t['case']
    if earth:
        if Ybreak:
            b += r'\draw (0,0) -- (3.0,0) (3.4,0) -- (4.8,0); \node[above,inner sep=2pt] at (3.2,0) {Y};'
        else:
            b += r'\draw (0,0) -- (4.8,0);'
        b += r'\fill (4.8,0) circle (1.6pt);'
    if X:
        b += r'\fill (5.4,%.2f) circle (1.6pt); \draw[line width=1.6pt] (5.4,%.2f) -- (5.4,2.6);' % (yL, yL)
        b += r'\node[anchor=east,inner sep=2pt] at (5.4,2.3) {X};'
    if Z:
        b += r'\fill (5.4,%.2f) circle (1.6pt); \draw[line width=1.6pt] (5.4,%.2f) -- (5.4,-0.45);' % (yN, yN)
        b += r'\node[anchor=east,inner sep=2pt] at (5.4,0.45) {Z};'
    for lab, x, y, anc in pts:
        b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[anchor=%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, anc, x, y, lab)
    if pers:
        b += person(10.35, -1.0, [(9.4, 1.1)])
        b += ground(9.7, 11.0, -1.0)
    return b + END


def stool(L, second=False):
    """火線、中線；甲站在乾木凳上手碰火線的外露部分；second：乙站在地上拉着甲的手。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[line width=1.2pt] (0,3.1) -- (2.15,3.1); \draw[line width=1.2pt] (2.85,3.1) -- (6.5,3.1);'
    b += r'\draw[line width=0.6pt] (2.15,3.1) -- (2.85,3.1);'
    b += r'\draw[line width=1.2pt] (0,3.6) -- (6.5,3.6);'
    b += r'\node[anchor=east] at (-0.05,3.1) {L}; \node[anchor=east] at (-0.05,3.6) {N};'
    b += r'\node[anchor=north west,inner sep=2pt] at (2.9,3.05) {%s};' % t['exp']
    b += r'\draw[thick,fill=gray!25] (1.6,0.45) rectangle (2.8,0.6); \draw[thick] (1.75,0.45) -- (1.75,0) (2.65,0.45) -- (2.65,0);'
    b += r'\node[anchor=east,inner sep=2pt] at (1.6,0.35) {%s};' % t['stool']
    hands = [(2.5, 3.1)]
    if second:
        hands.append((3.15, 1.35))
    b += person(2.2, 0.6, hands, '甲' if L == 'zh' else 'A', 'left')
    if second:
        b += person(4.0, 0.0, [(3.15, 1.35)], '乙' if L == 'zh' else 'B', 'right')
    b += ground(0.3, 5.0, 0.0)
    return b + END


def dins(L):
    """雙重絕緣標誌（兩個同心正方形）。"""
    b = PIC + r'\draw[thick] (0,0) rectangle (1.2,1.2); \draw[thick] (0.3,0.3) rectangle (0.9,0.9);'
    b += r'\node[below,inner sep=3pt] at (0.6,0) {%s};' % LAB[L]['di']
    return b + END


def table(rows, hw=2.8, cw=1.6, rh=0.62):
    """rows: [(標題, [值...]), ...]"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabs(rz, re_, **k):
    return {'fig_zh': table(rz, **k), 'fig_en': table(re_, **k)}


# ---------------- MC / SQ / S helper ----------------
_seq = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
random.Random(44).shuffle(_seq)
_LET = iter(_seq)
CHECK = []


def mc(diff, topic, zh, en, correct, wrong, why_zh, why_en, **kw):
    """why 文字內 [0] 代表正確選項字母，[1][2][3] 代表 wrong[0..2] 的字母。"""
    letter = next(_LET)
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = {0: letter}
    for i in range(3):
        lets[i + 1] = 'ABCD'[opts.index(wrong[i])]
    for i, l in lets.items():
        why_zh = why_zh.replace('[%d]' % i, l)
        why_en = why_en.replace('[%d]' % i, l)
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
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
E, F = 'earth', 'fuse'
LNE_zh = r'L、N、E 分別是火線、中線和地線。'
LNE_en = r'L, N and E are the live, neutral and earth wires respectively.'

# =====================================================================
# MC：地線與安全（33）
# =====================================================================
# eM1 易：地線的作用
Q.append(mc(1, E,
    r'一部有金屬外殼的電焗爐已正確接地。若電焗爐內的火線鬆脫並碰到金屬外殼，地線的作用是甚麼？',
    r'An electric oven with a metal case is properly earthed. If the live wire inside the oven comes loose and touches the metal case, what is the function of the earth wire?',
    ('提供一條低電阻通路，令大電流經地線流到大地，使保險絲燒斷', 'It provides a low-resistance path so that a large current flows through the earth wire to the ground and the fuse blows'),
    [('令流經火線的電流減小，所以電焗爐不會過熱', 'It reduces the current in the live wire so that the oven does not overheat'),
     ('把外殼的電荷儲存起來，所以外殼不會帶電', 'It stores the charges on the case so that the case does not become live'),
     ('令電流由中線流回電源，所以電焗爐仍可運作', 'It lets the current return to the supply through the neutral wire so that the oven still works')],
    r'火線碰到已接地的外殼時，地線電阻很小，電路中出現很大的電流（經火線、外殼、地線流到大地），保險絲因而燒斷，電焗爐與火線斷開，外殼不再帶電。[1]、[2]、[3] 都沒有說出「大電流令保險絲燒斷」這個關鍵。',
    r'When the live wire touches the earthed case, the earth wire has a very small resistance, so a very large current flows (live wire → case → earth wire → ground) and the fuse blows. The oven is then disconnected from the live wire and the case is no longer live. [1], [2] and [3] miss the key point that the large current blows the fuse.'))

# eM2 易：雙重絕緣標誌
Q.append(mc(1, E,
    r'一部電動攪拌機的標籤印有下圖所示的標誌。這標誌表示甚麼？',
    r'The label of an electric blender carries the symbol shown below. What does this symbol mean?',
    ('攪拌機有雙重絕緣，即使沒有地線，用者也不會碰到帶電部分', 'The blender is double insulated, so the user cannot touch any live part even without an earth wire'),
    [('攪拌機必須接地線才可以使用', 'The blender must be connected to an earth wire before use'),
     ('攪拌機已裝有保險絲，所以插頭不用裝保險絲', 'The blender has a built-in fuse, so no fuse is needed in the plug'),
     ('攪拌機只可以在乾燥的地方使用', 'The blender can only be used in a dry place')],
    r'兩個同心正方形是雙重絕緣標誌：帶電部分與外殼之間有兩層絕緣，外殼通常由塑膠（絕緣體）製成，所以電器不需要地線，可用兩芯電線。',
    r'The two concentric squares form the double insulation symbol: there are two layers of insulation between the live parts and the outer case, which is usually made of plastic (an insulator). So no earth wire is needed and a two-core cable can be used.',
    **figs(dins)))

# eM3 易：觸電的電流通路
Q.append(mc(1, E,
    r'一名赤腳站在地上的工人不小心碰到一條外露的火線而觸電。電流在他身體內的通路是怎樣的？',
    r'A worker standing barefoot on the ground accidentally touches an exposed live wire and gets an electric shock. What is the path of the current through his body?',
    ('由火線經他的身體流到大地', 'From the live wire through his body to the ground'),
    [('由火線經他的身體流到中線', 'From the live wire through his body to the neutral wire'),
     ('由大地經他的身體流到地線', 'From the ground through his body to the earth wire'),
     ('由中線經他的身體流到火線', 'From the neutral wire through his body to the live wire')],
    r'火線與大地之間有很高的電壓，中線在發電站／變電站接地。工人的手接觸火線、腳接觸大地，身體成為火線與大地之間的一條通路，電流由火線經身體流到大地。他沒有碰中線，所以 [1]、[3] 錯；[2] 與工人無關。',
    r'There is a high voltage between the live wire and the ground (the neutral is earthed at the power station or substation). With his hand on the live wire and his feet on the ground, his body forms a path from the live wire to the ground. He does not touch the neutral wire, so [1] and [3] are wrong; [2] is irrelevant.'))

# eM4 易：濕手更危險
Q.append(mc(1, E,
    r'在浴室用濕手觸碰帶電的導體比用乾手觸碰更危險，主要原因是',
    r'Touching a live conductor with wet hands in a bathroom is more dangerous than touching it with dry hands. This is mainly because',
    ('皮膚濕了，人體的電阻大減，流經人體的電流大增。', 'wet skin greatly reduces the resistance of the body, so the current through the body greatly increases.'),
    [('濕手令市電的電壓增加。', 'wet hands increase the voltage of the mains supply.'),
     ('水令保險絲較易燒斷。', 'water makes the fuse blow more easily.'),
     ('濕手令人體的電阻增加，所以人體產生更多熱。', 'wet hands increase the resistance of the body, so more heat is produced in the body.')],
    r'電震的危險取決於流經人體的電流 $I=\dfrac{V}{R}$。市電電壓不變，皮膚濕了電阻大減，電流大增。[1]：電壓不變；[2]：保險絲與觸電電流無關；[3]：電阻是減小而不是增加。',
    r'The danger of an electric shock depends on the current through the body, $I=\dfrac{V}{R}$. The mains voltage is unchanged; wet skin greatly lowers the resistance, so the current greatly increases. [1]: the voltage is unchanged; [2]: the fuse is unrelated to the shock current; [3]: the resistance decreases, not increases.'))

# eM5 易：拯救觸電的人
Q.append(mc(1, E,
    r'一名學生發現同學正緊握一條外露的電線觸電。他應該首先怎樣做？',
    r'A student finds that a classmate is holding an exposed wire tightly and is getting an electric shock. What should the student do first?',
    ('關掉電源，或站在乾燥絕緣物上用乾木棍把電線撥開', 'Switch off the supply, or stand on something dry and insulating and push the wire away with a dry wooden stick'),
    [('立即用手把同學拉開', 'Pull the classmate away with his hands at once'),
     ('用濕毛巾包着手把同學拉開', 'Wrap his hands with a wet towel and pull the classmate away'),
     ('用金屬棒把電線撥開', 'Push the wire away with a metal rod')],
    r'觸電者身體與火線相連，直接用手、濕毛巾或金屬棒（都是導體）接觸，電流會經救人者流到大地，令救人者也觸電。應先切斷電源，或用乾燥的絕緣物把電線移開。',
    r'The victim’s body is connected to the live wire. Touching him with bare hands, a wet towel or a metal rod (all conductors) lets current flow through the rescuer to the ground, so the rescuer also gets a shock. Switch off the supply first, or move the wire away with a dry insulator.'))

# eM6 中：地線插腳較長
Q.append(mc(2, E,
    r'三腳插頭的地線插腳比火線及中線插腳長。這樣設計的主要原因是',
    r'The earth pin of a three-pin plug is longer than the live and neutral pins. The main reason for this design is that',
    ('插頭插入時地線最先接通，拔出時地線最後斷開，所以火線接通時外殼一定已經接地', 'the earth pin connects first when the plug is inserted and disconnects last when it is pulled out, so the case is always earthed whenever the live wire is connected'),
    [('地線的電流最大，需要較長的插腳', 'the earth wire carries the largest current, so it needs a longer pin'),
     ('較長的插腳電阻較大，可限制故障電流', 'a longer pin has a larger resistance, which limits the fault current'),
     ('這樣保險絲便可裝在地線插腳上', 'this allows the fuse to be fitted on the earth pin')],
    r'地線插腳較長，插入插座時最先接觸，拔出時最後離開，因此只要火線接通，金屬外殼便已接地（較長的地線插腳亦會先推開插座火線及中線插孔的安全閘門）。正常運作時地線沒有電流，所以 [1] 錯；地線電阻應盡量小，所以 [2] 錯；保險絲必須裝在火線上，所以 [3] 錯。',
    r'Being longer, the earth pin touches its contact first when the plug is inserted and leaves it last when the plug is pulled out, so the metal case is earthed whenever the live wire is connected (the longer earth pin also opens the safety shutters of the live and neutral holes of the socket). The earth wire carries no current in normal use, so [1] is wrong; the earth resistance should be as small as possible, so [2] is wrong; the fuse must be in the live wire, so [3] is wrong.'))

# eM7 易：兩腳插頭何時安全
Q.append(mc(1, E,
    r'一件電器以只有兩條電線（火線和中線、沒有地線）的電纜接駁市電。在下列哪一種情況下，這樣接駁仍然安全？',
    r'An appliance is connected to the mains by a cable with only two wires (live and neutral, no earth wire). In which of the following cases is this still safe?',
    ('電器有雙重絕緣，外殼由塑膠製成', 'The appliance is double insulated with a plastic case'),
    [('電器有金屬外殼，但功率很小', 'The appliance has a metal case but a very low power'),
     ('電器有金屬外殼，而插頭裝有 3 A 保險絲', 'The appliance has a metal case and a 3 A fuse in the plug'),
     ('電器有金屬外殼，並只在乾燥的房間使用', 'The appliance has a metal case and is used only in a dry room')],
    r'有雙重絕緣、外殼不導電的電器，即使內部火線鬆脫，用者也碰不到帶電部分，所以不需要地線。金屬外殼的電器若沒有地線，火線碰到外殼時外殼帶電，功率大小、保險絲或環境乾燥都不能防止觸電。',
    r'A double-insulated appliance with a non-conducting case needs no earth wire: even if the live wire inside comes loose, the user cannot touch a live part. For a metal-cased appliance without an earth wire, the case becomes live if the live wire touches it; low power, a fuse or a dry room cannot prevent a shock.'))

# eM8 易：保險絲不能保護觸電的人
Ib8 = V / 2500
Q.append(mc(1, E,
    r'一個人站在地上碰到一條外露的火線，流經他身體的電流約為 %s A。電路裝有 13 A 保險絲。下列哪一項正確？' % sf(Ib8, 2),
    r'A person standing on the ground touches an exposed live wire and a current of about %s A flows through his body. The circuit has a 13 A fuse. Which of the following is correct?' % sf(Ib8, 2),
    ('保險絲不會燒斷，因為流經人體的電流遠小於 13 A', 'The fuse does not blow because the current through the body is far smaller than 13 A'),
    [('保險絲立即燒斷，所以這人不會受傷', 'The fuse blows at once, so the person is not hurt'),
     ('保險絲不會燒斷，所以這人不會觸電', 'The fuse does not blow, so the person does not get a shock'),
     ('保險絲會燒斷，因為電流經大地流走', 'The fuse blows because the current flows away through the ground')],
    r'流經保險絲的電流只增加約 %s A，遠小於 13 A，保險絲不會燒斷；但 %s A（即 %s mA）流經人體已足以致命。所以保險絲保護的是電線和電器，不能保護觸電的人。' % (sf(Ib8, 2), sf(Ib8, 2), sf(Ib8 * 1000, 2)),
    r'The current through the fuse rises by only about %s A, far below 13 A, so the fuse does not blow. Yet %s A (%s mA) through the body can be fatal. A fuse protects wires and appliances, not a person who gets a shock.' % (sf(Ib8, 2), sf(Ib8, 2), sf(Ib8 * 1000, 2))))

# eM9 中：地線何時有大電流
Q.append(mc(2, E,
    r'一部有金屬外殼的抽濕機已正確接地。在下列哪一種情況下，地線會有很大的電流？',
    r'A dehumidifier with a metal case is properly earthed. In which of the following cases will there be a very large current in the earth wire?',
    ('抽濕機內的火線碰到金屬外殼', 'The live wire inside the dehumidifier touches the metal case'),
    [('抽濕機以最高功率正常運作', 'The dehumidifier works normally at its maximum power'),
     ('抽濕機的開關斷開', 'The switch of the dehumidifier is open'),
     ('抽濕機內的中線斷開', 'The neutral wire inside the dehumidifier breaks')],
    r'只有火線碰到已接地的外殼時，火線經外殼和地線直接接到大地，電阻很小，地線才有很大的電流。正常運作時電流經火線和中線流動，地線沒有電流；開關斷開或中線斷開時，電路不通，地線也沒有電流。',
    r'Only when the live wire touches the earthed case is the live wire connected directly to the ground through the case and the earth wire. The resistance is very small, so a very large current flows in the earth wire. In normal operation the current flows in the live and neutral wires only; with the switch open or the neutral broken, there is no complete circuit and no current in the earth wire.'))

# eM10 易：多大的電流可致命
Q.append(mc(1, E,
    r'流經人體的電流大約達到多少時，便可能令心臟停頓而致命？',
    r'About how large a current through the human body may stop the heart and be fatal?',
    ('約 50 mA 或以上', 'about 50 mA or more'),
    [('約 0.5 mA', 'about 0.5 mA'),
     ('約 1 mA', 'about 1 mA'),
     ('約 13 A 或以上', 'about 13 A or more')],
    r'約 1 mA 的電流已可感覺到，超過約 10 mA 令肌肉收縮而無法鬆手，超過約 50 mA 便可能令心臟停頓。13 A 是常見保險絲的額定值，遠大於致命電流，所以保險絲不能保護觸電的人。',
    r'A current of about 1 mA can be felt, more than about 10 mA makes the muscles contract so the person cannot let go, and more than about 50 mA may stop the heart. 13 A is a common fuse rating, far larger than a fatal current, so a fuse cannot protect a person from a shock.'))

# eM11 中：木凳上的甲與地上的乙
Q.append(mc(2, E,
    r'如下圖所示，甲站在乾木凳上，一隻手碰到火線 L 的外露部分。乙赤腳站在地上，拉着甲的另一隻手。下列哪些敘述正確？\\(1) 乙拉着甲之前，甲不會觸電。\\(2) 乙拉着甲後，甲和乙都會觸電。\\(3) 乙拉着甲後，電路的 13 A 保險絲會燒斷。',
    r'As shown below, A stands on a dry wooden stool and touches the exposed part of the live wire L with one hand. B stands barefoot on the floor and holds A’s other hand. Which of the following statements are correct?\\(1) Before B holds A, A does not get an electric shock.\\(2) After B holds A, both A and B get an electric shock.\\(3) After B holds A, the 13 A fuse of the circuit blows.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 對：乾木凳是絕緣體，甲與大地之間沒有通路，沒有電流流經甲。(2) 對：乙拉着甲後，形成「火線 → 甲 → 乙 → 大地」的通路，電流流經兩人。(3) 錯：流經人體的電流只有數十毫安，遠小於 13 A。',
    r'(1) Correct: the dry stool is an insulator, so there is no path from A to the ground and no current flows through A. (2) Correct: once B holds A, the path ‘live wire → A → B → ground’ is formed and current flows through both. (3) Wrong: the current through the bodies is only tens of milliamperes, far below 13 A.',
    **figs(stool, second=True)))

# eM12 中：雀鳥何時會觸電
Q.append(mc(2, E,
    r'一隻雀鳥停在沒有絕緣層的架空電線附近。在下列哪一種情況下，雀鳥最可能觸電？',
    r'A bird is near some uninsulated overhead wires. In which of the following situations is the bird most likely to get an electric shock?',
    ('雙腳站在火線上，同時翼尖碰到旁邊已接地的金屬電線桿', 'It stands with both feet on the live wire while its wing tip touches a nearby earthed metal pole'),
    [('雙腳站在同一條火線上，沒有碰到其他物件', 'It stands with both feet on the same live wire and touches nothing else'),
     ('雙腳站在同一條中線上，沒有碰到其他物件', 'It stands with both feet on the same neutral wire and touches nothing else'),
     ('站在一條有完整絕緣層的火線上', 'It stands on a live wire with intact insulation')],
    r'雀鳥同時碰到火線和已接地的電線桿時，牠的身體接在火線與大地之間，兩者之間有很高的電壓，電流經身體流到大地，所以會觸電。只站在同一條電線上時，兩腳之間的電線電阻極小，兩腳之間幾乎沒有電壓，所以 [1]、[2] 不會觸電；[3] 絕緣層把雀鳥與火線隔開。',
    r'When the bird touches the live wire and the earthed pole at the same time, its body is connected between the live wire and the ground, which have a large voltage between them, so current flows through its body to the ground and it gets a shock. Standing on one wire only, the wire between its feet has a tiny resistance and there is almost no voltage between its feet, so [1] and [2] give no shock; in [3] the insulation separates the bird from the live wire.'))

# eM13 中：開關裝在中線
Q.append(mc(2, E,
    r'下圖顯示一部電暖爐的電路，開關錯誤地裝在中線上。開關斷開後，一名學生用手指觸碰發熱元件以清潔灰塵。下列哪一項正確？' + LNE_zh,
    r'The figure shows the circuit of an electric heater in which the switch is wrongly connected in the neutral wire. With the switch open, a student touches the heating element with a finger to clean off the dust. Which of the following is correct? ' + LNE_en,
    ('學生會觸電，因為發熱元件仍經保險絲與火線相連', 'The student gets a shock because the element is still connected to the live wire through the fuse'),
    [('學生不會觸電，因為開關已斷開，電路沒有電流', 'The student does not get a shock because the switch is open and there is no current in the circuit'),
     ('學生會觸電，因為電流經地線流入發熱元件', 'The student gets a shock because current flows into the element from the earth wire'),
     ('學生不會觸電，因為保險絲會立即燒斷', 'The student does not get a shock because the fuse blows at once')],
    r'開關在中線上，斷開後發熱元件仍與火線相連（帶電）。學生站在地上觸碰元件，電流由火線經元件、手指、身體流到大地，所以會觸電；這電流很小，保險絲不會燒斷。開關必須裝在火線上。',
    r'With the switch in the neutral wire, opening it leaves the element connected to the live wire, so the element is still live. When the student (standing on the ground) touches it, current flows from the live wire through the element and his body to the ground, so he gets a shock. This current is small and the fuse does not blow. The switch must be in the live wire.',
    **figs(app, sw='N')))

# eM14 中：故障電流
RL14, RE14 = 0.30, 0.50
If14 = V / (RL14 + RE14)
Q.append(mc(2, E,
    r'一部已接地的電熱水爐內的火線碰到金屬外殼。由電源經火線到外殼的電阻是 0.30 $\Omega$，由外殼經地線到大地的電阻是 0.50 $\Omega$。市電電壓是 220 V。保險絲燒斷之前，流經地線的電流約是多少？',
    r'In an earthed electric water heater, the live wire touches the metal case. The resistance from the supply along the live wire to the case is 0.30 $\Omega$ and that from the case along the earth wire to the ground is 0.50 $\Omega$. The mains voltage is 220 V. What is the current in the earth wire before the fuse blows?',
    '%s A' % sf(If14), ['%s A' % sf(V / RE14), '%s A' % sf(V / RL14), '%s A' % sf(V / (RE14 - RL14))],
    r'火線和地線串聯：$I=\dfrac{220}{0.30+0.50}=%s$ A，遠大於保險絲額定值，保險絲很快燒斷。[1]：只用地線電阻；[2]：只用火線電阻；[3]：把兩個電阻相減。' % sf(If14),
    r'The live and earth paths are in series: $I=\dfrac{220}{0.30+0.50}=%s$ A, far above the fuse rating, so the fuse blows quickly. [1]: uses only the earth resistance; [2]: uses only the live resistance; [3]: subtracts the resistances.' % sf(If14)))

# eM15 中：濕身觸電電流
Rb15 = 1.6e3
Ib15 = V / Rb15
Q.append(mc(2, E,
    r'一個人全身濕透時，由手到腳的電阻約為 1.6 k$\Omega$。若他站在地上碰到 220 V 市電的火線，流經他身體的電流約是多少？',
    r'When a person is soaking wet, the resistance from his hand to his feet is about 1.6 k$\Omega$. If he stands on the ground and touches the live wire of the 220 V mains, what is the current through his body?',
    '%s mA' % sf(Ib15 * 1e3), ['%s A' % sf(V / 1.6), '%s mA' % sf(Ib15), '%s mA' % sf(1.6e3 / V)],
    r'$I=\dfrac{V}{R}=\dfrac{220}{1.6\times10^{3}}=%s$ A $=%s$ mA，足以致命。[1]：k$\Omega$ 未換算；[2]：A 轉 mA 時多除了 1000；[3]：把 $R$ 除以 $V$。' % (sf(Ib15), sf(Ib15 * 1e3)),
    r'$I=\dfrac{V}{R}=\dfrac{220}{1.6\times10^{3}}=%s$ A $=%s$ mA, which can be fatal. [1]: k$\Omega$ not converted; [2]: divided by 1000 instead of multiplying when changing A to mA; [3]: $R$ divided by $V$.' % (sf(Ib15), sf(Ib15 * 1e3))))

# eM16 中：漏電斷路器保護觸電者
Q.append(mc(2, E,
    r'一個住宅的電路裝有漏電斷路器（當火線和中線的電流相差超過 30 mA 時切斷電路）。一個站在地上的人碰到火線，有 60 mA 電流流經他的身體。漏電斷路器為何會切斷電路？',
    r'The circuits of a flat are protected by a residual current circuit breaker (RCCB), which cuts off the supply when the currents in the live and neutral wires differ by more than 30 mA. A person standing on the ground touches the live wire and a current of 60 mA flows through his body. Why does the RCCB cut off the supply?',
    ('流經人體的電流由火線流到大地而不經中線流回，火線的電流比中線的大 60 mA', 'The current through the body flows from the live wire to the ground and does not return along the neutral, so the live current exceeds the neutral current by 60 mA'),
    [('流經火線的總電流超過了斷路器的額定值', 'The total current in the live wire exceeds the rating of the breaker'),
     ('人體的電阻令中線的電流增加 60 mA', 'The resistance of the body increases the neutral current by 60 mA'),
     ('60 mA 的電流令保險絲燒斷，斷路器隨即跳掣', 'The 60 mA current blows the fuse and then the breaker trips')],
    r'漏電斷路器比較火線和中線的電流。人體電流由火線經身體流到大地，沒有經中線流回，所以 $I_L-I_N=60$ mA $>30$ mA，斷路器切斷電路。總電流只增加 60 mA，不會令一般斷路器或保險絲動作，所以 [1]、[3] 錯。',
    r'An RCCB compares the live and neutral currents. The body current goes from the live wire through the body to the ground and does not return in the neutral, so $I_L-I_N=60$ mA $>30$ mA and the RCCB cuts off the supply. The total current rises by only 60 mA, which would not operate an ordinary breaker or fuse, so [1] and [3] are wrong.'))

# eM17 難：兩部電器的漏電電流相加
Rk17a, Rk17b = 15e3, 12e3
Ik17a, Ik17b = V / Rk17a, V / Rk17b
Ik17 = Ik17a + Ik17b
Ik17s = V / (Rk17a + Rk17b)
Q.append(mc(3, E,
    r'一個住宅的所有電路經同一個漏電斷路器供電（火線與中線電流相差超過 30 mA 時切斷電路）。已接地的電熱水爐因絕緣受潮，火線與外殼之間的電阻降至 15 k$\Omega$；已接地的洗衣機亦因絕緣受潮，火線與外殼之間的電阻降至 12 k$\Omega$。兩部電器的漏電電流都經外殼和地線流到大地。市電電壓是 220 V。兩部電器同時開動時，下列哪一項正確？',
    r'All the circuits of a flat are supplied through one RCCB, which cuts off the supply when the live and neutral currents differ by more than 30 mA. In an earthed water heater, damp insulation reduces the resistance between the live wire and the case to 15 k$\Omega$; in an earthed washing machine, damp insulation reduces the resistance between the live wire and the case to 12 k$\Omega$. The leakage currents of both appliances flow through the cases and earth wires to the ground. The mains voltage is 220 V. When both appliances are on, which of the following is correct?',
    ('總漏電電流約 %s mA，漏電斷路器切斷電路' % sf(Ik17 * 1e3, 2), 'The total leakage current is about %s mA, so the RCCB cuts off the supply' % sf(Ik17 * 1e3, 2)),
    [('每部電器的漏電電流都小於 30 mA，漏電斷路器不會切斷電路', 'The leakage current of each appliance is below 30 mA, so the RCCB does not cut off the supply'),
     ('總漏電電流約 %s mA，漏電斷路器不會切斷電路' % sf(Ik17s * 1e3, 2), 'The total leakage current is about %s mA, so the RCCB does not cut off the supply' % sf(Ik17s * 1e3, 2)),
     ('漏電電流經地線流走而不經火線，漏電斷路器不會切斷電路', 'The leakage currents flow away through the earth wires, not the live wire, so the RCCB does not cut off the supply')],
    r'兩條漏電通路各自接在火線與大地之間（並聯）：$I=\dfrac{220}{15\times10^{3}}+\dfrac{220}{12\times10^{3}}=%s+%s=%s$ mA $>30$ mA。這些電流由火線流出，經地線流到大地而不經中線流回，火線與中線電流相差 %s mA，漏電斷路器切斷電路。[1]：漏電斷路器比較的是總電流之差，不是每部電器各自的漏電；[2]：把兩個電阻當作串聯；[3]：漏電電流正是由火線流出的。' % (sf(Ik17a * 1e3, 3), sf(Ik17b * 1e3, 3), sf(Ik17 * 1e3, 2), sf(Ik17 * 1e3, 2)),
    r'Each leakage path is connected between the live wire and the ground (in parallel): $I=\dfrac{220}{15\times10^{3}}+\dfrac{220}{12\times10^{3}}=%s+%s=%s$ mA $>30$ mA. These currents leave along the live wire and go to the ground through the earth wires without returning in the neutral, so the live and neutral currents differ by %s mA and the RCCB cuts off the supply. [1]: the RCCB responds to the difference in the total currents, not to each appliance separately; [2]: the two resistances are wrongly taken as in series; [3]: the leakage currents do come from the live wire.' % (sf(Ik17a * 1e3, 3), sf(Ik17b * 1e3, 3), sf(Ik17 * 1e3, 2), sf(Ik17 * 1e3, 2))))

# eM18 中：事件次序
Q.append(mc(2, E,
    r'一部已接地的多士爐內的火線碰到金屬外殼。下列事件的正確次序是甚麼？\\P：保險絲燒斷\\Q：很大的電流經外殼和地線流到大地\\R：多士爐與火線斷開，外殼不再帶電\\S：火線與外殼接觸',
    r'In an earthed toaster, the live wire touches the metal case. What is the correct order of the following events?\\P: The fuse blows.\\Q: A very large current flows through the case and the earth wire to the ground.\\R: The toaster is disconnected from the live wire and the case is no longer live.\\S: The live wire comes into contact with the case.',
    'S → Q → P → R', ['S → P → Q → R', 'Q → S → P → R', 'S → Q → R → P'],
    r'先有故障（S），地線提供低電阻通路令大電流流過（Q），大電流令保險絲燒斷（P），電器因而與火線斷開，外殼不再帶電（R）。這也是答題時的完整句子次序。',
    r'The fault occurs first (S); the earth wire provides a low-resistance path so a large current flows (Q); the large current blows the fuse (P); the appliance is then disconnected from the live wire and the case is no longer live (R). This is also the order of a complete answer.'))

# eM19 中：哪一句不正確
Q.append(mc(2, E,
    r'下列有關家居電器地線的敘述，哪一項\textbf{不}正確？',
    r'Which of the following statements about the earth wire of a household appliance is \textbf{NOT} correct?',
    ('地線令流經火線的電流減小，所以電器較省電。', 'The earth wire reduces the current in the live wire, so the appliance uses less energy.'),
    [('地線把電器的金屬外殼連接到大地。', 'The earth wire connects the metal case of the appliance to the ground.'),
     ('電器正常運作時，地線沒有電流。', 'There is no current in the earth wire when the appliance works normally.'),
     ('沒有地線，電器仍可運作，但用者失去保護。', 'Without the earth wire the appliance still works, but the user loses protection.')],
    r'地線只連接金屬外殼與大地，正常運作時沒有電流，與電器耗電無關，所以 [0] 不正確。其餘三句都正確：電器靠火線和中線運作，沒有地線仍可運作，但外殼帶電時用者會觸電。',
    r'The earth wire only connects the metal case to the ground. It carries no current in normal operation and has nothing to do with the energy used, so [0] is not correct. The other three are correct: the appliance works through the live and neutral wires, so it still works without the earth wire, but the user would get a shock if the case became live.'))

# eM20 難：地線接觸不良
RL20, RE20 = 0.40, 35.0
If20 = V / (RL20 + RE20)
Q.append(mc(3, E,
    r'一部電暖爐插頭內的地線螺絲鬆脫，令地線通路的電阻增至 35 $\Omega$。火線通路的電阻是 0.40 $\Omega$。後來火線碰到電暖爐的金屬外殼。插頭裝有 13 A 保險絲，市電電壓是 220 V。流經地線的電流是多少？保險絲會否燒斷？',
    r'The earth screw in the plug of an electric heater has come loose, so the resistance of the earth path rises to 35 $\Omega$. The resistance of the live path is 0.40 $\Omega$. Later, the live wire touches the metal case of the heater. The plug has a 13 A fuse and the mains voltage is 220 V. What is the current in the earth wire, and does the fuse blow?',
    ('%s A；不會燒斷' % sf(If20), '%s A; it does not blow' % sf(If20)),
    [('%s A；會燒斷' % sf(If20), '%s A; it blows' % sf(If20)),
     ('%s A；會燒斷' % sf(V / RL20), '%s A; it blows' % sf(V / RL20)),
     ('%s A；不會燒斷' % sf((RL20 + RE20) / V), '%s A; it does not blow' % sf((RL20 + RE20) / V))],
    r'$I=\dfrac{220}{0.40+35}=%s$ A $<13$ A，保險絲不會燒斷，外殼一直帶電，非常危險。所以地線必須有很低的電阻。[1]：數值對但判斷錯；[2]：漏了地線電阻；[3]：把 $R$ 除以 $V$。' % sf(If20),
    r'$I=\dfrac{220}{0.40+35}=%s$ A $<13$ A, so the fuse does not blow and the case stays live, which is very dangerous. The earth path must have a very low resistance. [1]: correct value, wrong conclusion; [2]: earth resistance omitted; [3]: $R$ divided by $V$.' % sf(If20)))

# eM21 難：由故障電流求外殼與大地之間的電壓
If21, RE21 = 500, 0.30
Vc21 = If21 * RE21
Q.append(mc(3, E,
    r'一部已接地的洗碗碟機內的火線碰到金屬外殼。在保險絲燒斷之前的極短時間內，流經地線的故障電流是 500 A。由外殼經地線到大地的電阻是 0.30 $\Omega$。市電電壓是 220 V。在這段時間內，外殼與大地之間的電壓約是多少？',
    r'In an earthed dishwasher, the live wire touches the metal case. During the very short time before the fuse blows, the fault current through the earth wire is 500 A. The resistance from the case through the earth wire to the ground is 0.30 $\Omega$. The mains voltage is 220 V. What is the voltage between the case and the ground during this time?',
    '%s V' % sf(Vc21), ['%s V' % sf(V - Vc21), '220 V', '0 V'],
    r'外殼與大地之間的電壓就是地線通路兩端的電壓：$V=IR=500\times0.30=%s$ V。[1]：用了 $220-%s$，即火線通路兩端的電壓；[2]：以為外殼與火線電壓相同；[3]：以為接地後外殼完全沒有電壓。地線的作用是令大電流迅速燒斷保險絲，令這段危險時間極短。' % (sf(Vc21), sf(Vc21)),
    r'The voltage between the case and the ground is the voltage across the earth path: $V=IR=500\times0.30=%s$ V. [1]: uses $220-%s$, the voltage across the live path; [2]: assumes the case is at the full mains voltage; [3]: assumes earthing makes the voltage zero. The earth wire works by making a large current blow the fuse quickly, so this dangerous period is very short.' % (sf(Vc21), sf(Vc21))))

# eM22 難：沒有地線的枱燈＋漏電斷路器
Rb22 = 5.0e3
Ib22 = V / Rb22
Q.append(mc(3, E,
    r'一盞金屬枱燈只用兩芯電線（沒有地線），電路裝有 3 A 保險絲及漏電斷路器（當火線與中線的電流相差超過 30 mA 時切斷電路）。枱燈內的火線碰到金屬燈罩，一個站在地上的人觸摸燈罩。由手到腳的電阻是 5.0 k$\Omega$。下列哪一項正確？',
    r'A metal desk lamp uses a two-core cable (no earth wire). The circuit has a 3 A fuse and an RCCB, which cuts off the supply when the live and neutral currents differ by more than 30 mA. The live wire inside the lamp touches the metal lampshade, and a person standing on the ground touches the shade. The resistance from hand to feet is 5.0 k$\Omega$. Which of the following is correct?',
    ('流經人體的電流是 %s mA，漏電斷路器切斷電路' % sf(Ib22 * 1e3, 2), 'The current through the body is %s mA and the RCCB cuts off the supply' % sf(Ib22 * 1e3, 2)),
    [('流經人體的電流是 %s mA，保險絲燒斷' % sf(Ib22 * 1e3, 2), 'The current through the body is %s mA and the fuse blows' % sf(Ib22 * 1e3, 2)),
     ('流經人體的電流是 %s mA，漏電斷路器不會切斷電路' % sf(Ib22 * 1e3, 2), 'The current through the body is %s mA and the RCCB does not cut off the supply' % sf(Ib22 * 1e3, 2)),
     ('流經人體的電流是 %s A，保險絲燒斷' % sf(V / 5.0, 2), 'The current through the body is %s A and the fuse blows' % sf(V / 5.0, 2))],
    r'$I=\dfrac{220}{5.0\times10^{3}}=%s$ A $=%s$ mA。這電流經人體流到大地，不經中線流回，火線與中線的電流相差 %s mA $>30$ mA，漏電斷路器切斷電路。電流遠小於 3 A，保險絲不會燒斷，所以 [1] 錯；[2]：電流已超過 30 mA；[3]：k$\Omega$ 未換算。' % (sf(Ib22, 2), sf(Ib22 * 1e3, 2), sf(Ib22 * 1e3, 2)),
    r'$I=\dfrac{220}{5.0\times10^{3}}=%s$ A $=%s$ mA. This current goes through the body to the ground and does not return in the neutral, so the live and neutral currents differ by %s mA $>30$ mA and the RCCB cuts off the supply. The current is far below 3 A, so the fuse does not blow and [1] is wrong; [2]: the current exceeds 30 mA; [3]: k$\Omega$ not converted.' % (sf(Ib22, 2), sf(Ib22 * 1e3, 2), sf(Ib22 * 1e3, 2))))

# eM23 中：剪草機與膠靴
Rb23, Rs23 = 1.6e3, 400e3
Ib23 = V / (Rb23 + Rs23)
Q.append(mc(2, E,
    r'一名園丁用電剪草機時，刀片割破電線，令他碰到外露的火線。他穿着電阻為 400 k$\Omega$ 的膠靴，由手到腳的電阻是 1.6 k$\Omega$。市電電壓是 220 V。流經他身體的電流約是多少？',
    r'A gardener is using an electric lawnmower when the blade cuts the cable and he touches the exposed live wire. He wears rubber boots of resistance 400 k$\Omega$, and the resistance from his hand to his feet is 1.6 k$\Omega$. The mains voltage is 220 V. What is the current through his body?',
    '%s mA' % sf(Ib23 * 1e3), ['%s mA' % sf(V / Rb23 * 1e3), '%s A' % sf(Ib23 * 1e3), '%s mA' % sf(V / (Rb23 + 400) * 1e3)],
    r'身體與膠靴串聯：$I=\dfrac{220}{1.6\times10^{3}+400\times10^{3}}=%s$ A $=%s$ mA，小於約 1 mA 的感覺水平。[1]：漏了膠靴的電阻（%s mA，可致命）；[2]：單位錯；[3]：把 400 k$\Omega$ 當作 400 $\Omega$。' % (r'%s\times10^{-4}' % sf(Ib23 * 1e4), sf(Ib23 * 1e3), sf(V / Rb23 * 1e3)),
    r'The body and boots are in series: $I=\dfrac{220}{1.6\times10^{3}+400\times10^{3}}=%s$ A $=%s$ mA, below the level of about 1 mA that can be felt. [1]: boots omitted (%s mA, possibly fatal); [2]: wrong unit; [3]: 400 k$\Omega$ taken as 400 $\Omega$.' % (r'%s\times10^{-4}' % sf(Ib23 * 1e4), sf(Ib23 * 1e3), sf(V / Rb23 * 1e3))))

# eM24 難：地線斷開＋水龍頭
Q.append(mc(3, E,
    r'一部金屬外殼洗衣機的地線已斷開，而洗衣機內的火線碰到外殼。附近有一個已接地的金屬水龍頭。下列哪些敘述正確？\\(1) 洗衣機仍可正常運作。\\(2) 一個站在乾燥厚膠墊上的人只用一隻手觸摸外殼，不會觸電。\\(3) 同一個人一隻手觸摸外殼，另一隻手觸摸水龍頭，會觸電。',
    r'The earth wire of a metal-cased washing machine is broken, and the live wire inside the machine touches the case. There is an earthed metal tap nearby. Which of the following statements are correct?\\(1) The washing machine still works normally.\\(2) A person standing on a thick, dry rubber mat touching the case with one hand only does not get a shock.\\(3) The same person touching the case with one hand and the tap with the other hand gets a shock.',
    st('123'), [st('13'), st('23'), st('3')],
    r'(1) 對：洗衣機靠火線和中線運作，與地線無關。(2) 對：外殼帶電，但膠墊令人與大地絕緣，沒有通路。(3) 對：形成「外殼 → 手臂 → 身體 → 手臂 → 水龍頭 → 大地」的通路，電流流經胸部，非常危險。膠墊不能保護雙手同時接觸帶電物體和接地物體的人。',
    r'(1) Correct: the machine works through the live and neutral wires; the earth wire is not needed for operation. (2) Correct: the case is live, but the mat insulates the person from the ground, so there is no path. (3) Correct: the path ‘case → arm → body → arm → tap → ground’ is formed, and the current passes through the chest, which is very dangerous. A mat cannot protect someone touching a live object and an earthed object at the same time.'))

# eM25 中：甚麼改變令觸摸外殼的人電流增加
Q.append(mc(2, E,
    r'一部已接地的電器內的火線碰到金屬外殼，在保險絲燒斷前的極短時間內，一個站在地上的人正觸摸外殼。下列哪一項改變會令流經這人的電流\textbf{增加}？',
    r'In an earthed appliance, the live wire touches the metal case. During the very short time before the fuse blows, a person standing on the ground is touching the case. Which of the following changes would \textbf{increase} the current through the person?',
    ('地線通路的電阻增加', 'The resistance of the earth path increases'),
    [('火線通路的電阻增加', 'The resistance of the live path increases'),
     ('這人改穿電阻很大的膠底鞋', 'The person wears shoes with thick rubber soles of high resistance'),
     ('把保險絲改為額定值較小的保險絲', 'The fuse is replaced by one of a lower rating')],
    r'火線通路與地線通路串聯分壓，外殼與大地之間的電壓等於地線通路兩端的電壓。地線通路電阻增加，它分得的電壓增加，而人體與地線通路並聯，所以流經人體的電流增加。[1]：火線通路電阻增加，外殼與大地之間的電壓減小；[2]：人與大地之間的總電阻增加，電流減小；[3]：保險絲額定值只影響燒斷所需的電流，不改變燒斷前流經人體的電流。',
    r'The live and earth paths share the voltage in series, and the voltage between the case and the ground equals the voltage across the earth path. If the earth resistance increases, the earth path takes a larger share of the voltage; the body is in parallel with the earth path, so the current through the body increases. [1]: a larger live resistance reduces the voltage between the case and the ground; [2]: the total resistance between the person and the ground increases, so the current decreases; [3]: the fuse rating only affects the current needed to blow it, not the current through the body before it blows.'))

# eM26 難：插頭地線與中線接反
Q.append(mc(3, E,
    r'一名學生為一部金屬外殼電暖爐的插頭接線時，把電暖爐的地線（接到外殼）接到中線插腳，把電暖爐的中線（接到發熱元件）接到地線插腳，火線接法正確。電路沒有裝漏電斷路器。插上接線正確的插座並開啟電暖爐後，下列哪一項最能描述所發生的事？',
    r'A student wires the plug of a metal-cased electric heater. He connects the heater’s earth wire (joined to the case) to the neutral pin and the heater’s neutral wire (joined to the heating element) to the earth pin. The live wire is connected correctly. The circuit has no RCCB. After the plug is put into a correctly wired socket and the heater is switched on, which of the following best describes what happens?',
    ('電暖爐正常發熱，工作電流經插座的地線而不是中線流走，外殼正常時約為 0 V', 'The heater works normally; its working current flows away through the earth wire of the socket instead of the neutral, and the case is normally at about 0 V'),
    [('電暖爐不能發熱，而金屬外殼與火線相連，觸摸外殼會觸電', 'The heater does not heat up, and the case is connected to the live wire, so touching the case gives a shock'),
     ('電暖爐正常發熱，但金屬外殼帶有火線的高電壓', 'The heater works normally but the case is at the high voltage of the live wire'),
     ('保險絲立即燒斷，電暖爐不能運作', 'The fuse blows at once and the heater does not work')],
    r'發熱元件接在火線與地線插腳之間，地線接大地，約 0 V，所以元件兩端仍有 220 V，電暖爐正常發熱，但工作電流經地線流到大地，不經中線流回（若有漏電斷路器便會跳掣）。外殼接到中線插腳，中線約為 0 V，所以外殼正常時不帶電。[1]：這是把地線與火線接反的結果；[2]：外殼並沒有連接火線；[3]：電流仍是正常工作電流，保險絲不會燒斷。',
    r'The element is connected between the live pin and the earth pin; the earth is at about 0 V, so there is still 220 V across the element and the heater works, but the working current goes to the ground through the earth wire instead of returning in the neutral (an RCCB, if fitted, would trip). The case is connected to the neutral pin, which is at about 0 V, so the case is normally not live. [1]: this happens when the earth and live wires are swapped; [2]: the case is not connected to the live wire; [3]: the current is still the normal working current, so the fuse does not blow.'))

# eM27 易：哪種情況最可能觸電
Q.append(mc(1, E,
    r'下列哪一種情況最可能令人觸電？',
    r'In which of the following situations is a person most likely to get an electric shock?',
    ('赤腳站在濕地上，只用一隻手碰到火線', 'Standing barefoot on a wet floor and touching the live wire with one hand only'),
    [('站在乾燥的厚膠墊上，只用一隻手碰到火線', 'Standing on a thick, dry rubber mat and touching the live wire with one hand only'),
     ('觸摸一個有雙重絕緣標誌的風筒的塑膠外殼', 'Touching the plastic case of a hair dryer with the double insulation symbol'),
     ('觸摸一部已正確接地、正常運作的雪櫃的金屬外殼', 'Touching the metal case of a properly earthed refrigerator that works normally')],
    r'濕地令人與大地之間的電阻很小，碰到火線便有大電流經身體流到大地。乾膠墊把人與大地絕緣；雙重絕緣的塑膠外殼不導電；正常運作的接地雪櫃外殼不帶電。',
    r'A wet floor gives a very small resistance between the person and the ground, so touching the live wire drives a large current through the body to the ground. A dry rubber mat insulates the person from the ground; a double-insulated plastic case does not conduct; the case of a normally working earthed refrigerator is not live.'))

# eM28 中：絕緣受潮漏電
Rk28 = 40e3
Ik28 = V / Rk28
Q.append(mc(2, E,
    r'一部已接地的熱水爐內絕緣層受潮，火線與金屬外殼之間的電阻降至 40 k$\Omega$，有小電流經外殼和地線漏到大地。電路裝有 20 A 斷路器及漏電斷路器（電流相差超過 30 mA 時切斷電路）。市電電壓是 220 V。下列哪一項正確？',
    r'The insulation inside an earthed water heater becomes damp, so the resistance between the live wire and the metal case drops to 40 k$\Omega$. A small current leaks through the case and the earth wire to the ground. The circuit has a 20 A circuit breaker and an RCCB, which trips when the currents differ by more than 30 mA. The mains voltage is 220 V. Which of the following is correct?',
    ('漏電電流是 %s mA，兩個斷路器都不會切斷電路' % sf(Ik28 * 1e3, 2), 'The leakage current is %s mA; neither breaker cuts off the supply' % sf(Ik28 * 1e3, 2)),
    [('漏電電流是 %s mA，漏電斷路器切斷電路' % sf(Ik28 * 1e3, 2), 'The leakage current is %s mA; the RCCB cuts off the supply' % sf(Ik28 * 1e3, 2)),
     ('漏電電流是 %s A，20 A 斷路器切斷電路' % sf(V / 40, 2), 'The leakage current is %s A; the 20 A breaker cuts off the supply' % sf(V / 40, 2)),
     ('漏電電流是 %s A，漏電斷路器切斷電路' % sf(V / 40, 2), 'The leakage current is %s A; the RCCB cuts off the supply' % sf(V / 40, 2))],
    r'$I=\dfrac{220}{40\times10^{3}}=%s$ A $=%s$ mA $<30$ mA，漏電斷路器不會跳掣；總電流只增加很少，20 A 斷路器也不會跳掣。[2]、[3]：k$\Omega$ 未換算。外殼已接地，用者仍然安全。' % (sf(Ik28, 2), sf(Ik28 * 1e3, 2)),
    r'$I=\dfrac{220}{40\times10^{3}}=%s$ A $=%s$ mA $<30$ mA, so the RCCB does not trip; the total current hardly changes, so the 20 A breaker does not trip either. [2], [3]: k$\Omega$ not converted. The case is earthed, so the user is still safe.' % (sf(Ik28, 2), sf(Ik28 * 1e3, 2))))

# eM29 難：中線碰外殼時的分流
I29, RN29, RE29 = 6.0, 0.15, 0.45
IE29 = I29 * RN29 / (RN29 + RE29)
Q.append(mc(3, E,
    r'一部已接地的電熱水壺內，中線在 Z 點碰到金屬外殼。由 Z 經中線回到電源的電阻是 0.15 $\Omega$，由 Z 經外殼和地線回到電源的電阻是 0.45 $\Omega$。電熱水壺的工作電流是 6.0 A。流經地線的電流是多少？',
    r'In an earthed electric kettle, the neutral wire touches the metal case at Z. The resistance from Z back to the supply along the neutral wire is 0.15 $\Omega$, and that from Z back to the supply through the case and the earth wire is 0.45 $\Omega$. The working current of the kettle is 6.0 A. What is the current in the earth wire?',
    '%s A' % sf(IE29, 2), ['%s A' % sf(I29 - IE29, 2), '%s A' % sf(I29, 2), '0'],
    r'兩條回流通路並聯，電流與電阻成反比：$I_E=6.0\times\dfrac{0.15}{0.15+0.45}=%s$ A，$I_N=%s$ A。[1]：把比例倒轉；[2]：以為全部電流經地線；[3]：以為地線沒有電流。火線與中線電流相差 %s A，漏電斷路器會跳掣。' % (sf(IE29, 2), sf(I29 - IE29, 2), sf(IE29, 2)),
    r'The two return paths are in parallel, and the current divides in inverse proportion to resistance: $I_E=6.0\times\dfrac{0.15}{0.15+0.45}=%s$ A and $I_N=%s$ A. [1]: ratio inverted; [2]: assumes all the current goes through the earth wire; [3]: assumes no earth current. The live and neutral currents differ by %s A, so an RCCB would trip.' % (sf(IE29, 2), sf(I29 - IE29, 2), sf(IE29, 2))))

# eM30 中：地線電阻 ρL/A
rho, L30, A30 = 1.7e-8, 12.0, 1.5e-6
R30 = rho * L30 / A30
Q.append(mc(2, E,
    r'一條延長電纜長 12.0 m，其中的地線是截面積 1.5 mm$^2$ 的銅線。銅的電阻率是 $1.7\times10^{-8}$ $\Omega$ m。這條地線的電阻是多少？',
    r'An extension cable is 12.0 m long. Its earth wire is a copper wire of cross-sectional area 1.5 mm$^2$. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. What is the resistance of the earth wire?',
    '%s $\\Omega$' % sf(R30), ['%s $\\Omega$' % sf(rho * L30 / 1.5e-3), '%s $\\Omega$' % sf(rho * L30 / 1.5e-9), '%s $\\Omega$' % sf(rho * A30 / L30 * 1e12)],
    r'$R=\dfrac{\rho L}{A}=\dfrac{(1.7\times10^{-8})(12.0)}{1.5\times10^{-6}}=%s$ $\Omega$。1 mm$^2=10^{-6}$ m$^2$。[1]：把 mm$^2$ 當作 $10^{-3}$ m$^2$；[2]：把 mm$^2$ 當作 $10^{-9}$ m$^2$；[3]：$A$ 與 $L$ 倒轉。地線電阻很小，故障電流才夠大。' % sf(R30),
    r'$R=\dfrac{\rho L}{A}=\dfrac{(1.7\times10^{-8})(12.0)}{1.5\times10^{-6}}=%s$ $\Omega$, since 1 mm$^2=10^{-6}$ m$^2$. [1]: mm$^2$ taken as $10^{-3}$ m$^2$; [2]: mm$^2$ taken as $10^{-9}$ m$^2$; [3]: $A$ and $L$ swapped. The small earth resistance makes the fault current large.' % sf(R30)))

# eM31 中：外殼接地時為何觸摸的人電流很小
Q.append(mc(2, E,
    r'一部已接地的雪櫃內的火線碰到金屬外殼，一個站在地上的人同時觸摸外殼。在保險絲燒斷前的極短時間內，流經這人的電流很小。主要原因是',
    r'In an earthed refrigerator, the live wire touches the metal case while a person standing on the ground is touching the case. During the very short time before the fuse blows, the current through the person is very small. This is mainly because',
    ('人體與地線並聯，而地線的電阻遠小於人體的電阻，絕大部分電流經地線流走。', 'the body is in parallel with the earth wire, whose resistance is far smaller than that of the body, so almost all the current flows through the earth wire.'),
    [('人體與地線串聯，所以流經人體的電流與流經地線的電流相同。', 'the body is in series with the earth wire, so it carries the same current as the earth wire.'),
     ('地線把外殼上的電荷儲存起來。', 'the earth wire stores the charges on the case.'),
     ('保險絲限制了流經人體的電流不超過 13 A。', 'the fuse limits the current through the body to at most 13 A.')],
    r'外殼經地線和經人體都通往大地，兩條通路並聯。並聯時電流按電阻反比分配；地線電阻（零點幾 $\Omega$）遠小於人體電阻（數千 $\Omega$），所以人體只分得極少電流，而大電流令保險絲迅速燒斷。',
    r'From the case there are two paths to the ground, through the earth wire and through the body, in parallel. Current divides in inverse proportion to resistance; the earth wire (a fraction of an ohm) has far less resistance than the body (thousands of ohms), so the body carries very little current, and the large current blows the fuse quickly.'))

# eM32 易：浴室拉繩開關
Q.append(mc(1, E,
    r'香港的浴室通常不設普通插座，燈的開關多用拉繩開關或裝在浴室門外。主要原因是',
    r'In Hong Kong, bathrooms usually have no ordinary sockets, and the light switch is usually a pull-cord switch or is fitted outside the bathroom door. This is mainly because',
    ('浴室潮濕，人體電阻較低，用濕手接觸電器或開關較易觸電。', 'bathrooms are damp and the body resistance is low, so touching sockets or switches with wet hands could easily cause a shock.'),
    [('浴室的電燈功率較大。', 'the bathroom lights have a higher power.'),
     ('浴室的電路沒有保險絲。', 'there is no fuse in the bathroom circuit.'),
     ('水會令市電電壓下降。', 'water lowers the mains voltage.')],
    r'潮濕環境及濕手令人體與大地之間的電阻大減，即使小量漏電也可產生危險的電流。拉繩是絕緣的，用者不必用濕手觸碰開關。',
    r'Damp surroundings and wet hands greatly reduce the resistance between the body and the ground, so even a small leakage could give a dangerous current. The pull cord is an insulator, so the user does not need to touch the switch with wet hands.'))

# eM33 中：電筆測試外殼
Q.append(mc(2, E,
    r'一名電工用電筆接觸一部金屬外殼電焗爐的外殼，電筆的氖燈亮起。下列哪一項最可能是原因？',
    r'An electrician touches the metal case of an electric oven with a test screwdriver, and the neon lamp of the screwdriver lights up. Which of the following is the most likely reason?',
    ('電焗爐的地線斷了，而火線碰到外殼', 'The earth wire of the oven is broken and the live wire touches the case'),
    [('電焗爐已正確接地，正常運作', 'The oven is properly earthed and works normally'),
     ('電焗爐內的中線碰到已接地的外殼', 'The neutral wire inside the oven touches the earthed case'),
     ('電焗爐插頭內的保險絲燒斷了', 'The fuse in the plug of the oven has blown')],
    r'電筆只在接觸相對於大地有高電壓的導體時才亮，所以外殼帶有火線的電壓。地線斷了，火線碰到外殼時沒有大電流，保險絲不會燒斷，外殼一直帶電。[1]：正常時外殼約 0 V；[2]：中線與地線都約 0 V，外殼仍約 0 V；[3]：保險絲燒斷後電焗爐與火線斷開，外殼不會帶電。',
    r'A test screwdriver lights only on a conductor at a high voltage relative to the ground, so the case is at the voltage of the live wire. With the earth wire broken, there is no large current when the live wire touches the case, so the fuse does not blow and the case stays live. [1]: the case is normally at about 0 V; [2]: neutral and earth are both at about 0 V, so the case is still at about 0 V; [3]: with the fuse blown the oven is cut off from the live wire and the case cannot be live.'))

# =====================================================================
# MC：保險絲與斷路器（17）
# =====================================================================
# fM1 易：保險絲的作用
Q.append(mc(1, F,
    r'下列哪一項最能描述保險絲的作用？',
    r'Which of the following best describes the function of a fuse?',
    ('電流超過額定值時，保險絲熔斷並切斷電路，防止電線過熱', 'When the current exceeds its rating, the fuse melts and breaks the circuit, preventing the wires from overheating'),
    [('令電器的電流保持不變', 'It keeps the current in the appliance constant'),
     ('減低電器兩端的電壓，令電器省電', 'It reduces the voltage across the appliance to save energy'),
     ('在有人觸電時把電流引到大地', 'It leads the current to the ground when someone gets a shock')],
    r'保險絲是一段熔點低的幼金屬線，串聯在火線上。電流過大時它發熱熔斷，切斷電路，保護電線和電器免因過熱而起火。它不會改變正常的電流或電壓，也不能把電流引到大地。',
    r'A fuse is a short, thin wire of low melting point connected in series in the live wire. If the current is too large, it heats up and melts, breaking the circuit and protecting the wires and appliance from overheating and fire. It does not change the normal current or voltage, and it does not lead current to the ground.'))

# fM2 易：選保險絲
P2 = 690
I2 = P2 / V
Q.append(mc(1, F,
    r'一部電動攪拌機的額定值為「220 V, 690 W」。若有 3 A、5 A、10 A 和 13 A 的保險絲，哪一個最適合這部攪拌機？',
    r'An electric blender is rated ‘220 V, 690 W’. Which of the fuses 3 A, 5 A, 10 A and 13 A is the most suitable for the blender?',
    '%d A' % fuse_for(I2, (3, 5, 10, 13)), ['3 A', '10 A', '13 A'],
    r'$I=\dfrac{690}{220}=%s$ A。應選額定值略大於正常工作電流的保險絲，即 5 A。[1]：3 A 小於工作電流，一開機便燒斷；[2]、[3]：額定值太大，電流稍大時不能及時燒斷。' % sf(I2),
    r'$I=\dfrac{690}{220}=%s$ A. Choose the fuse whose rating is slightly above the normal working current, i.e. 5 A. [1]: 3 A is below the working current and would blow at once; [2], [3]: ratings too high to blow when the current is only moderately too large.' % sf(I2)))
assert fuse_for(I2, (3, 5, 10, 13)) == 5

# fM3 易：插頭內保險絲連接哪支插腳
Q.append(mc(1, F,
    r'在三腳插頭內，保險絲直接連接到哪一支插腳？',
    r'In a three-pin plug, the fuse is connected directly to which pin?',
    ('火線插腳', 'The live pin'), [('中線插腳', 'The neutral pin'), ('地線插腳', 'The earth pin'), ('中線和地線插腳', 'Both the neutral and earth pins')],
    r'保險絲必須裝在火線上，所以接到火線插腳。這樣保險絲燒斷後，電器便與火線斷開。',
    r'The fuse must be in the live wire, so it is connected to the live pin. Then when it blows, the appliance is disconnected from the live wire.'))

# fM4 易：保險絲線的物料
Q.append(mc(1, F,
    r'保險絲內的保險絲線通常是',
    r'The fuse wire inside a fuse is usually',
    ('熔點低、較幼的金屬線。', 'a thin metal wire with a low melting point.'),
    [('熔點高、較粗的銅線。', 'a thick copper wire with a high melting point.'),
     ('不導電的塑膠線。', 'a plastic thread that does not conduct electricity.'),
     ('與燈泡燈絲相同、熔點很高的鎢絲。', 'a tungsten wire with a very high melting point, like a lamp filament.')],
    r'電流過大時，保險絲線發熱而熔斷，把電路切斷，所以要用熔點低、較幼的金屬線。[1]：粗銅線熔點高、電阻小，電流過大也不易熔斷；[2]：不導電的線根本不能讓電流通過；[3]：鎢絲的熔點很高，正是為了不易熔斷，不適合作保險絲。',
    r'When the current is too large, the fuse wire heats up and melts, breaking the circuit, so a thin metal wire with a low melting point is used. [1]: a thick copper wire has a high melting point and low resistance, so it does not melt easily; [2]: a non-conducting thread would not let any current flow; [3]: tungsten is chosen for filaments precisely because it does not melt easily, so it is unsuitable for a fuse.'))

# fM5 易：為何保險絲裝在火線
Q.append(mc(1, F,
    r'保險絲必須裝在火線而不是中線上，主要原因是',
    r'A fuse must be connected in the live wire rather than the neutral wire. This is mainly because',
    ('保險絲燒斷後，電器便與火線斷開，不再帶電。', 'after the fuse blows, the appliance is disconnected from the live wire and is no longer live.'),
    [('火線的電流比中線的大。', 'the current in the live wire is larger than that in the neutral wire.'),
     ('保險絲在中線上不會發熱。', 'a fuse in the neutral wire would not heat up.'),
     ('這樣可令電器耗用較少電能。', 'this makes the appliance use less electrical energy.')],
    r'正常時火線和中線電流相同，所以 [1]、[2] 錯。若保險絲在中線上，燒斷後電器停止運作，但仍與火線相連，觸碰內部仍會觸電；裝在火線上，燒斷後電器便不再帶電。',
    r'In normal use the live and neutral currents are equal, so [1] and [2] are wrong. With the fuse in the neutral wire, the appliance stops when it blows but stays connected to the live wire, so touching its inside could still give a shock. In the live wire, a blown fuse leaves the appliance not live.'))

# fM6 中：斷路器的優點
Q.append(mc(2, F,
    r'家居配電箱多用斷路器代替保險絲。下列哪些是普通斷路器比保險絲優勝之處？\\(1) 跳掣後，排除故障便可把它復位再用。\\(2) 不需要預備備用保險絲。\\(3) 有人站在地上觸碰火線時，它能立即切斷電路。',
    r'Circuit breakers are usually used instead of fuses in household distribution boards. Which of the following are advantages of an ordinary circuit breaker over a fuse?\\(1) After it trips, it can be reset and used again once the fault is removed.\\(2) No spare fuses need to be kept.\\(3) It cuts off the supply at once when a person standing on the ground touches the live wire.',
    st('12'), [st('1'), st('123'), st('13')],
    r'(1)、(2) 對：斷路器跳掣後可復位，不用更換。(3) 錯：觸電電流只有數十毫安，遠小於普通斷路器的額定值（例如 20 A），它不會跳掣；要比較火線和中線電流的漏電斷路器才可做到。',
    r'(1) and (2) are correct: a breaker can be reset after it trips and need not be replaced. (3) is wrong: a shock current is only tens of milliamperes, far below the rating of an ordinary breaker (e.g. 20 A), so it does not trip; only an RCCB, which compares the live and neutral currents, does this.'))

# fM7 難：哪個裝置動作
Q.append(mc(3, F,
    r'一條家居電路裝有 13 A 保險絲及漏電斷路器（火線與中線電流相差超過 30 mA 時切斷電路）。下列哪些敘述正確？\\(1) 一個站在地上的人碰到火線，有 50 mA 電流流經他：漏電斷路器跳掣，保險絲不會燒斷。\\(2) 電線內火線與中線直接接觸（短路）：保險絲燒斷，漏電斷路器不會跳掣。\\(3) 火線碰到已接地的金屬外殼：保險絲燒斷，漏電斷路器不會跳掣。',
    r'A household circuit has a 13 A fuse and an RCCB, which cuts off the supply when the live and neutral currents differ by more than 30 mA. Which of the following statements are correct?\\(1) A person standing on the ground touches the live wire and 50 mA flows through him: the RCCB trips but the fuse does not blow.\\(2) The live and neutral wires in a cable touch each other (short circuit): the fuse blows but the RCCB does not trip.\\(3) The live wire touches an earthed metal case: the fuse blows but the RCCB does not trip.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 對：50 mA 經人體流到大地，相差 $>30$ mA，漏電斷路器跳掣；50 mA 遠小於 13 A。(2) 對：短路電流極大，保險絲燒斷；但電流由火線去、中線回，兩者相同，漏電斷路器不跳掣。(3) 錯：故障電流經地線流到大地而不經中線，火線與中線電流相差很大，漏電斷路器也會跳掣。',
    r'(1) Correct: 50 mA goes through the body to the ground, a difference $>30$ mA, so the RCCB trips; 50 mA is far below 13 A. (2) Correct: the short-circuit current is huge, so the fuse blows; but the current goes out along the live and returns along the neutral, so they are equal and the RCCB does not trip. (3) Wrong: the fault current goes through the earth wire, not the neutral, so the live and neutral currents differ greatly and the RCCB trips too.'))

# fM8 中：保險絲太小
P8 = 700
I8 = P8 / V
Q.append(mc(2, F,
    r'一個「220 V, 700 W」的電飯煲的插頭錯誤地裝上了 3 A 保險絲。開動電飯煲後會怎樣？',
    r'The plug of a rice cooker rated ‘220 V, 700 W’ is wrongly fitted with a 3 A fuse. What happens when the rice cooker is switched on?',
    ('工作電流約 %s A，大於 3 A，保險絲燒斷' % sf(I8), 'The working current is about %s A, more than 3 A, so the fuse blows' % sf(I8)),
    [('工作電流約 %s A，小於 3 A，電飯煲正常運作' % sf(I8 / 10, 3), 'The working current is about %s A, less than 3 A, so the cooker works normally' % sf(I8 / 10, 3)),
     ('保險絲令電流限制在 3 A，電飯煲以較低功率運作', 'The fuse limits the current to 3 A and the cooker works at a lower power'),
     ('工作電流約 %s A，保險絲燒斷' % sf(V / P8 * 10), 'The working current is about %s A and the fuse blows' % sf(V / P8 * 10))],
    r'$I=\dfrac{700}{220}=%s$ A $>3$ A，一開動保險絲便燒斷。保險絲不能「限制」電流，所以 [2] 錯；[1]、[3] 計算錯誤。應改用 5 A 保險絲。' % sf(I8),
    r'$I=\dfrac{700}{220}=%s$ A $>3$ A, so the fuse blows as soon as it is switched on. A fuse cannot ‘limit’ the current, so [2] is wrong; [1] and [3] are miscalculated. A 5 A fuse should be used.' % sf(I8)))

# fM9 中：保險絲額定值太大的後果
Q.append(mc(2, F,
    r'一部「220 V, 66 W」電風扇的插頭裝上了 13 A 而不是 3 A 的保險絲。下列哪一項是這樣做的主要危險？',
    r'The plug of an electric fan rated ‘220 V, 66 W’ is fitted with a 13 A fuse instead of a 3 A fuse. What is the main danger of doing this?',
    ('若風扇故障令電流增至數安培，保險絲不會燒斷，電線和電動機可能過熱起火', 'If a fault raises the current to a few amperes, the fuse does not blow and the cable and motor may overheat and catch fire'),
    [('風扇一開動，保險絲便燒斷', 'The fuse blows as soon as the fan is switched on'),
     ('風扇的轉速會增加至危險水平', 'The fan speed increases to a dangerous level'),
     ('風扇的金屬部分會帶電', 'The metal parts of the fan become live')],
    r'正常電流只有 $\dfrac{66}{220}=0.30$ A。用 13 A 保險絲時，故障電流要超過 13 A 才會燒斷，數安培的故障電流可令幼電線及電動機長時間過熱，有火警危險。保險絲額定值不影響正常運作，也不會令外殼帶電。',
    r'The normal current is only $\dfrac{66}{220}=0.30$ A. With a 13 A fuse, a fault current must exceed 13 A to blow it; a fault current of a few amperes could overheat the thin cable and the motor for a long time, causing a fire. The fuse rating does not affect normal operation or make the case live.'))

# fM10 中：照明電路的保險絲
n10, p10 = 14, 40
I10 = n10 * p10 / V
Q.append(mc(2, F,
    r'一條 220 V 照明電路上有 14 盞 40 W 的燈並聯。若有 1 A、3 A、5 A 和 13 A 的保險絲，哪一個最適合這條電路？',
    r'A 220 V lighting circuit has 14 lamps of 40 W each connected in parallel. Which of the fuses 1 A, 3 A, 5 A and 13 A is the most suitable for the circuit?',
    '%d A' % fuse_for(I10, (1, 3, 5, 13)), ['1 A', '5 A', '13 A'],
    r'總功率 $=14\times40=560$ W，$I=\dfrac{560}{220}=%s$ A，選略大於此的 3 A。[1]：只計一盞燈的電流（0.18 A）；[2]、[3]：額定值太大。' % sf(I10),
    r'Total power $=14\times40=560$ W, $I=\dfrac{560}{220}=%s$ A, so choose 3 A, just above this. [1]: current of one lamp only (0.18 A); [2], [3]: ratings too high.' % sf(I10)))
assert fuse_for(I10, (1, 3, 5, 13)) == 3

# fM11 中：哪部電器最適合用 5 A 保險絲
apps11 = [('微波爐', 'microwave oven', 1000), ('吸塵機', 'vacuum cleaner', 600),
          ('電飯煲', 'rice cooker', 1200), ('蒸氣熨斗', 'steam iron', 1500)]
I11 = {k: P_ / V for k, _, P_ in apps11}
F11 = {k: fuse_for(I11[k], (3, 5, 10, 13)) for k in I11}
assert [F11[k] for k, _, _ in apps11] == [5, 3, 10, 10]
_o11 = [('%s (%d W)' % (z, P_), 'a %d W %s' % (P_, e)) for z, e, P_ in apps11]
Q.append(mc(2, F,
    r'以下各電器都接 220 V 市電。可供選擇的保險絲有 3 A、5 A、10 A 和 13 A。哪一部電器最適合裝 5 A 保險絲？',
    r'Each of the following appliances is connected to the 220 V mains. The fuses available are 3 A, 5 A, 10 A and 13 A. For which appliance is a 5 A fuse the most suitable?',
    _o11[0], _o11[1:],
    r'正常工作電流 $I=\dfrac{P}{V}$：微波爐 $%s$ A、吸塵機 $%s$ A、電飯煲 $%s$ A、蒸氣熨斗 $%s$ A。只有微波爐的電流略低於 5 A，最適合用 5 A 保險絲。[1]：吸塵機的電流低於 3 A，應選 3 A；[2]：電飯煲的電流已超過 5 A，5 A 保險絲在正常使用時會燒斷，應選 10 A；[3]：蒸氣熨斗應選 10 A。' % tuple(sf(I11[k]) for k, _, _ in apps11),
    r'Normal current $I=\dfrac{P}{V}$: microwave oven $%s$ A, vacuum cleaner $%s$ A, rice cooker $%s$ A, steam iron $%s$ A. Only the microwave oven draws a current slightly below 5 A, so a 5 A fuse suits it best. [1]: the vacuum cleaner draws less than 3 A, so a 3 A fuse should be used; [2]: the rice cooker draws more than 5 A, so a 5 A fuse would blow in normal use and 10 A should be used; [3]: the steam iron needs 10 A.' % tuple(sf(I11[k]) for k, _, _ in apps11)))

# fM12 中：最多可接多少部暖爐
n12 = math.floor(V * 20 / 1200)
Q.append(mc(2, F,
    r'一條 220 V 分支電路裝有 20 A 斷路器。最多可同時開動多少部「220 V, 1.2 kW」的暖爐而斷路器不會跳掣？',
    r'A 220 V branch circuit is protected by a 20 A circuit breaker. At most how many heaters rated ‘220 V, 1.2 kW’ can be switched on at the same time without tripping the breaker?',
    '%d' % n12, ['%d' % (n12 + 1), '%d' % (n12 - 1), '%d' % round(20 * 1200 / V)],
    r'每部 $I=\dfrac{1200}{220}=%s$ A；$\dfrac{20}{%s}=%s$，所以最多 %d 部。[1]：把 %s 進位成 %d，但 %d 部的總電流 %s A 已超過 20 A；[2]：少算了一部；[3]：把 $\dfrac{1200}{220}$ 誤乘 20。' % (sf(1200 / V), sf(1200 / V), sf(20 / (1200 / V)), n12, sf(20 / (1200 / V)), n12 + 1, n12 + 1, sf((n12 + 1) * 1200 / V)),
    r'Each heater draws $I=\dfrac{1200}{220}=%s$ A; $\dfrac{20}{%s}=%s$, so at most %d. [1]: %s rounded up to %d, but %d heaters draw %s A, which exceeds 20 A; [2]: one heater too few; [3]: $\dfrac{1200}{220}$ wrongly multiplied by 20.' % (sf(1200 / V), sf(1200 / V), sf(20 / (1200 / V)), n12, sf(20 / (1200 / V)), n12 + 1, n12 + 1, sf((n12 + 1) * 1200 / V))))

# fM13 中：保險絲的材料
Q.append(mc(2, F,
    r'製造保險絲的金屬線最需要具備下列哪一項性質？',
    r'Which property is most needed for the metal wire used to make a fuse?',
    ('熔點低', 'A low melting point'), [('熔點高', 'A high melting point'), ('電阻為零', 'Zero resistance'), ('是磁性物料', 'Being a magnetic material')],
    r'電流過大時，保險絲須因發熱而迅速熔斷，所以要用熔點低的金屬（並有適當的電阻和粗幼）。電阻為零便不會發熱；磁性與保險絲無關。',
    r'When the current is too large the fuse must heat up and melt quickly, so a metal of low melting point is used (with suitable resistance and thickness). A wire of zero resistance would not heat up; magnetism is irrelevant.'))

# fM14 難：電熱氈用 13 A 保險絲
P14, Imax14, If14b = 66, 5.0, 8.0
Q.append(mc(3, F,
    r'一張「220 V, 66 W」的電熱氈的電線只可安全通過最大 5.0 A 的電流。它的插頭錯誤地裝上 13 A 保險絲。後來電熱氈內部故障，電流增至 8.0 A。下列哪一項最可能發生？',
    r'The cable of an electric blanket rated ‘220 V, 66 W’ can safely carry a maximum current of 5.0 A. Its plug is wrongly fitted with a 13 A fuse. Later, a fault inside the blanket raises the current to 8.0 A. Which of the following is most likely to happen?',
    ('保險絲不會燒斷，電線長時間通過 8.0 A 電流而過熱，可能起火', 'The fuse does not blow; the cable carries 8.0 A for a long time and overheats, possibly catching fire'),
    [('保險絲立即燒斷，電熱氈停止運作', 'The fuse blows at once and the blanket stops'),
     ('電流被保險絲限制在 5.0 A，所以沒有危險', 'The fuse limits the current to 5.0 A, so there is no danger'),
     ('電熱氈正常運作，因為 8.0 A 只略大於正常電流', 'The blanket works normally because 8.0 A is only slightly above the normal current')],
    r'正常電流 $=\dfrac{66}{220}=0.30$ A。8.0 A $<13$ A，保險絲不燒斷；但 8.0 A $>5.0$ A，電線過熱，有火警危險。應用 3 A 保險絲：8.0 A 時會燒斷。8.0 A 是正常電流的 27 倍，[3] 錯。',
    r'Normal current $=\dfrac{66}{220}=0.30$ A. Since 8.0 A $<13$ A, the fuse does not blow; but 8.0 A $>5.0$ A, so the cable overheats and may cause a fire. A 3 A fuse should be used, which would blow at 8.0 A. 8.0 A is 27 times the normal current, so [3] is wrong.'))

# fM15 難：短路電流與漏電斷路器
Rs15 = 0.50
Is15 = V / Rs15
Q.append(mc(3, F,
    r'一條拖板電線被重物壓破，火線與中線在電線內直接接觸。由電源經火線到接觸點、再經中線回到電源的總電阻是 0.50 $\Omega$。電路裝有 13 A 保險絲及漏電斷路器（火線與中線電流相差超過 30 mA 時切斷電路）。市電電壓是 220 V。下列哪一項正確？',
    r'The cable of an extension board is crushed by a heavy object, and the live and neutral wires inside touch each other. The total resistance from the supply along the live wire to the point of contact and back along the neutral wire is 0.50 $\Omega$. The circuit has a 13 A fuse and an RCCB, which trips when the live and neutral currents differ by more than 30 mA. The mains voltage is 220 V. Which of the following is correct?',
    ('電流約 %s A，保險絲燒斷，漏電斷路器不會跳掣' % sf(Is15), 'The current is about %s A; the fuse blows but the RCCB does not trip' % sf(Is15)),
    [('電流約 %s A，漏電斷路器跳掣，保險絲不會燒斷' % sf(Is15), 'The current is about %s A; the RCCB trips but the fuse does not blow' % sf(Is15)),
     ('電流約 %s A，保險絲不會燒斷' % sf(Rs15 / V * 1000), 'The current is about %s A; the fuse does not blow' % sf(Rs15 / V * 1000)),
     ('電流約 %s A，保險絲燒斷，漏電斷路器也跳掣' % sf(V * Rs15), 'The current is about %s A; the fuse blows and the RCCB also trips' % sf(V * Rs15))],
    r'$I=\dfrac{220}{0.50}=%s$ A $\gg13$ A，保險絲燒斷。電流由火線流去、經中線流回，兩者相同，相差為零，漏電斷路器不會跳掣。[1]：判斷錯；[2]、[3]：計算錯。' % sf(Is15),
    r'$I=\dfrac{220}{0.50}=%s$ A $\gg13$ A, so the fuse blows. The current goes out along the live wire and returns along the neutral, so they are equal and the RCCB does not trip. [1]: wrong conclusion; [2], [3]: miscalculated.' % sf(Is15)))

# fM16 中：換上新保險絲又燒斷
Q.append(mc(2, F,
    r'一部多士爐的保險絲燒斷了。換上同一額定值的新保險絲後，一開動多士爐保險絲又立即燒斷。最合理的做法是',
    r'The fuse of a toaster has blown. After it is replaced by a new fuse of the same rating, the new fuse blows as soon as the toaster is switched on. The most sensible action is to',
    ('停止使用，找出並修理多士爐的故障（例如短路）。', 'stop using it and find and repair the fault in the toaster (e.g. a short circuit).'),
    [('換上額定值較大的保險絲。', 'fit a fuse of a higher rating.'),
     ('用一條銅線代替保險絲。', 'replace the fuse with a piece of copper wire.'),
     ('把多士爐改插到另一個插座。', 'plug the toaster into another socket.')],
    r'新保險絲立即燒斷，表示多士爐內仍有故障令電流過大。換大保險絲或用銅線會令過大電流持續，電線過熱起火；換插座不能排除故障。',
    r'The new fuse blowing at once shows that a fault in the toaster still makes the current too large. A higher-rated fuse or a copper wire would let the large current continue, overheating the wires and causing a fire; another socket does not remove the fault.'))

# fM17 中：插頭保險絲與分支斷路器
Q.append(mc(2, F,
    r'一盞枱燈插頭內裝有 3 A 保險絲，它所在的插座電路裝有 16 A 斷路器。枱燈電線故障，令電流增至 6 A。下列哪一項正確？',
    r'A desk lamp has a 3 A fuse in its plug, and the socket circuit it is plugged into has a 16 A circuit breaker. A fault in the lamp cable raises the current to 6 A. Which of the following is correct?',
    ('插頭的保險絲燒斷，斷路器不會跳掣', 'The plug fuse blows but the breaker does not trip'),
    [('斷路器跳掣，插頭的保險絲不會燒斷', 'The breaker trips but the plug fuse does not blow'),
     ('兩者都不會動作，因為 6 A 小於 16 A', 'Neither operates, because 6 A is less than 16 A'),
     ('保險絲燒斷，斷路器也跳掣', 'The fuse blows and the breaker also trips')],
    r'6 A $>3$ A，插頭保險絲燒斷；6 A $<16$ A，斷路器不跳掣。插頭保險絲按個別電器的電流選擇，可保護較幼的電器電線；分支斷路器保護整條電路的固定電線。',
    r'6 A $>3$ A, so the plug fuse blows; 6 A $<16$ A, so the breaker does not trip. The plug fuse is chosen for the individual appliance and protects its thinner cable; the branch breaker protects the fixed wiring of the whole circuit.'))

# =====================================================================
# SQ：地線與安全（20）
# =====================================================================
# SE1 易：兩芯電線的金屬枱燈
Q.append(sq(1, E,
    r'下圖顯示一盞金屬枱燈的電路。枱燈只用兩芯電線（L 為火線，N 為中線），沒有地線。燈內的火線絕緣層磨損，在 X 點碰到金屬外殼。一個站在地上的人觸摸外殼。',
    r'The figure shows the circuit of a metal desk lamp. The lamp uses a two-core cable only (L is the live wire and N is the neutral wire) and has no earth wire. The insulation of the live wire inside the lamp is worn and the live wire touches the metal case at X. A person standing on the ground touches the case.',
    [P(2, 3, r'解釋為何這人會觸電。', r'Explain why the person gets an electric shock.',
       r'外殼經 X 與火線相連，外殼帶電（與大地之間有高電壓）。 \quad 1\\電流由外殼經人體流到大地。 \quad 1',
       r'The case is connected to the live wire through X, so it is live (at a high voltage relative to the ground). \quad 1\\Current flows from the case through the body to the ground. \quad 1', '1+1'),
     P(2, 3, r'提出兩項可令這盞枱燈較安全的改善方法。', r'Suggest two improvements that would make this lamp safer.',
       r'任何兩項：把金屬外殼接上地線（改用三芯電線）；改用有雙重絕緣的塑膠外殼；電路加裝漏電斷路器。 \quad 1+1',
       r'Any two: connect the metal case to an earth wire (use a three-core cable); use a double-insulated plastic case; fit an RCCB in the circuit. \quad 1+1', '1+1')],
    **figs(app, elem='lamp', earth=False, X=True, pers=True)))

# SE2 易：雙重絕緣直髮夾
Q.append(sq(1, E,
    r'一個直髮夾的標籤上印有下圖的標誌，它的電線只有火線和中線兩條，插頭沒有地線。',
    r'The label of a hair straightener carries the symbol shown below. Its cable has only two wires, live and neutral, and there is no earth wire to the plug.',
    [P(1, 1, r'這標誌表示甚麼？', r'What does this symbol mean?',
       r'電器有雙重絕緣。 \quad 1', r'The appliance is double insulated. \quad 1', '1'),
     P(2, 3, r'解釋為何這直髮夾不需要地線。', r'Explain why the hair straightener does not need an earth wire.',
       r'帶電部分與外殼之間有兩層絕緣，外殼由絕緣物料（塑膠）製成。 \quad 1\\即使內部火線鬆脫，用者也不會碰到帶電部分，所以不會觸電。 \quad 1',
       r'There are two layers of insulation between the live parts and the case, and the case is made of an insulating material (plastic). \quad 1\\Even if the live wire inside comes loose, the user cannot touch a live part, so there is no shock. \quad 1', '1+1'),
     P(2, 3, r'直髮夾跌在地上，外殼破裂，露出內部電線。是否應繼續使用？解釋你的答案。', r'The straightener is dropped and its case cracks, exposing the wires inside. Should it still be used? Explain your answer.',
       r'不應。 \quad 1\\外殼破裂後失去一層絕緣，用者可能碰到外露的帶電部分，而它沒有地線保護，會觸電。 \quad 1',
       r'No. \quad 1\\With the case cracked, one layer of insulation is lost and the user may touch an exposed live part; there is no earth wire to protect him, so he could get a shock. \quad 1', '1+1')],
    **figs(dins)))

# SE3 易：多士爐的地線
Q.append(sq(1, E,
    r'下圖顯示一部金屬外殼的多士爐的電路，外殼已接地。' + LNE_zh + r'多士爐開動時，火線在 X 點碰到金屬外殼。',
    r'The figure shows the circuit of a toaster with a metal case, which is earthed. ' + LNE_en + r' While the toaster is on, the live wire touches the metal case at X.',
    [P(1, 1, r'L、N、E 之中，哪一條電線會有很大的電流流到大地？', r'Which of L, N and E carries a very large current to the ground?',
       r'E（地線）。 \quad 1', r'E (the earth wire). \quad 1', '1'),
     P(3, 4, r'解釋地線如何保護觸摸多士爐外殼的人。', r'Explain how the earth wire protects a person who touches the case of the toaster.',
       r'地線提供一條低電阻的通路。 \quad 1\\很大的電流經火線、外殼和地線流到大地，令保險絲燒斷。 \quad 1\\多士爐與火線斷開，外殼不再帶電，觸摸外殼不會觸電。 \quad 1',
       r'The earth wire provides a low-resistance path. \quad 1\\A very large current flows through the live wire, the case and the earth wire to the ground, and the fuse blows. \quad 1\\The toaster is disconnected from the live wire, so the case is no longer live and touching it gives no shock. \quad 1', '1+1+1')],
    **figs(app, X=True)))

# SE4 易：人體電阻與電流
conds = [(150e3, '皮膚乾燥', 'dry skin'), (5.5e3, '雙手濕了', 'wet hands'), (1.1e3, '全身濕透（浴室）', 'soaking wet (bathroom)')]
Is4 = [V / r for r, _, _ in conds]
Q.append(sq(1, E,
    r'下表列出一個人在不同情況下由手到腳的電阻。已知約 1 mA 的電流已可感覺到，超過約 10 mA 的電流令肌肉收縮而無法鬆手，超過約 50 mA 的電流可能令心臟停頓。這人站在地上碰到 220 V 市電的火線。',
    r'The table shows the resistance from hand to feet of a person under different conditions. A current of about 1 mA can be felt; more than about 10 mA makes the muscles contract so the person cannot let go; more than about 50 mA may stop the heart. The person stands on the ground and touches the live wire of the 220 V mains.',
    [P(3, 4, r'計算在各情況下流經這人的電流（以 mA 表示）。', r'Calculate the current through the person in each condition, in mA.',
       r'乾燥：$\dfrac{220}{150\times10^{3}}=%s$ mA \quad 1\\雙手濕了：$\dfrac{220}{5.5\times10^{3}}=%s$ mA \quad 1\\全身濕透：$\dfrac{220}{1.1\times10^{3}}=%s$ mA \quad 1' % tuple(sf(i * 1e3, 2) for i in Is4),
       r'Dry: $\dfrac{220}{150\times10^{3}}=%s$ mA \quad 1\\Wet hands: $\dfrac{220}{5.5\times10^{3}}=%s$ mA \quad 1\\Soaking wet: $\dfrac{220}{1.1\times10^{3}}=%s$ mA \quad 1' % tuple(sf(i * 1e3, 2) for i in Is4), '1+1+1'),
     P(2, 3, r'參考 (a) 的結果，解釋為何在浴室觸電特別危險。', r'With reference to the results in (a), explain why an electric shock in a bathroom is especially dangerous.',
       r'全身濕透時電阻最小，電流最大（%s mA）。 \quad 1\\電流超過 50 mA，可能令心臟停頓而致命。 \quad 1' % sf(Is4[2] * 1e3, 2),
       r'When soaking wet the resistance is smallest, so the current is largest (%s mA). \quad 1\\This exceeds 50 mA and may stop the heart, which can be fatal. \quad 1' % sf(Is4[2] * 1e3, 2), '1+1')],
    **tabs([('情況', ['電阻']), ] + [(z, [r'%s k$\Omega$' % sf(r / 1e3, 2)]) for r, z, e in conds],
           [('Condition', ['Resistance']), ] + [(e, [r'%s k$\Omega$' % sf(r / 1e3, 2)]) for r, z, e in conds], hw=4.0, cw=2.2)))

# SE5 易：水族箱加熱器
Q.append(sq(1, E,
    r'一個浸在魚缸水中的電熱棒（水族箱加熱器）接 220 V 市電，插頭裝有 3 A 保險絲。電熱棒的玻璃外管有裂縫，令水接觸到內部的火線。魚缸的主人用手伸入水中。',
    r'An aquarium heater immersed in the water of a fish tank is connected to the 220 V mains, and its plug has a 3 A fuse. The glass tube of the heater has a crack, so the water touches the live wire inside. The owner puts a hand into the water.',
    [P(2, 3, r'解釋為何主人可能觸電。', r'Explain why the owner may get an electric shock.',
       r'水能導電，水與火線相連而帶電。 \quad 1\\主人站在地上，電流由水經他的身體流到大地。 \quad 1',
       r'Water conducts electricity, and it is connected to the live wire, so it is live. \quad 1\\The owner stands on the ground, so current flows from the water through his body to the ground. \quad 1', '1+1'),
     P(1, 2, r'解釋為何 3 A 保險絲不能保護主人。', r'Explain why the 3 A fuse cannot protect the owner.',
       r'流經人體的電流（數十毫安）遠小於 3 A，保險絲不會燒斷。 \quad 1',
       r'The current through the body (tens of milliamperes) is far below 3 A, so the fuse does not blow. \quad 1', '1'),
     P(1, 1, r'提出一種可在這情況下保護主人的裝置。', r'Suggest a device that could protect the owner in this situation.',
       r'漏電斷路器。 \quad 1', r'A residual current circuit breaker (RCCB). \quad 1', '1')]))

# SE6 中：雀鳥與工人
Q.append(sq(2, E,
    r'一隻雀鳥站在一條沒有絕緣層的架空火線上。一名工人站在地上的鋁梯上修理附近的招牌時，頭部碰到同一條火線而觸電。',
    r'A bird stands on an uninsulated overhead live wire. A worker on an aluminium ladder standing on the ground is repairing a nearby signboard when his head touches the same live wire and he gets an electric shock.',
    [P(2, 3, r'解釋為何雀鳥不會觸電。', r'Explain why the bird does not get an electric shock.',
       r'雀鳥只碰到同一條電線，兩腳之間的導線電阻極小，兩腳之間幾乎沒有電壓。 \quad 1\\所以幾乎沒有電流流經雀鳥。 \quad 1',
       r'The bird touches only one wire, and the wire between its feet has a tiny resistance, so there is almost no voltage between its feet. \quad 1\\So almost no current flows through the bird. \quad 1', '1+1'),
     P(2, 3, r'解釋為何工人會觸電。', r'Explain why the worker gets an electric shock.',
       r'鋁梯是導體，並接觸大地。 \quad 1\\工人的身體連接在火線與大地之間，兩者之間有很高的電壓，電流由火線經身體和鋁梯流到大地。 \quad 1',
       r'The aluminium ladder is a conductor in contact with the ground. \quad 1\\The worker’s body is connected between the live wire and the ground, which have a large voltage between them, so current flows from the live wire through his body and the ladder to the ground. \quad 1', '1+1'),
     P(1, 2, r'提出一項可減低這類意外的措施。', r'Suggest one measure that would reduce the risk of this kind of accident.',
       r'改用木梯或玻璃纖維梯（絕緣體）／工作前先切斷電源。 \quad 1',
       r'Use a wooden or fibreglass (insulating) ladder / switch off the supply before work. \quad 1', '1')]))

# SE7 中：電焗爐故障電流
RL7, RE7 = 0.25, 0.45
If7 = V / (RL7 + RE7)
Q.append(sq(2, E,
    r'下圖顯示一部金屬外殼的電焗爐的電路，外殼已接地，插頭裝有 13 A 保險絲。' + LNE_zh + r'電焗爐內的火線在 X 點碰到外殼。由電源經火線到 X 的電阻是 0.25 $\Omega$，由外殼經地線到大地的電阻是 0.45 $\Omega$。市電電壓是 220 V。',
    r'The figure shows the circuit of an electric oven with an earthed metal case. Its plug has a 13 A fuse. ' + LNE_en + r' The live wire inside the oven touches the case at X. The resistance from the supply along the live wire to X is 0.25 $\Omega$, and that from the case along the earth wire to the ground is 0.45 $\Omega$. The mains voltage is 220 V.',
    [P(2, 2, r'計算故障時流經地線的電流。', r'Calculate the current in the earth wire during the fault.',
       r'$I=\dfrac{220}{0.25+0.45}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If7),
       r'$I=\dfrac{220}{0.25+0.45}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If7), '1M+1A'),
     P(2, 3, r'描述接着發生的事，並解釋為何觸摸外殼的人不會觸電。', r'Describe what happens next and explain why a person touching the case does not get a shock.',
       r'電流遠大於 13 A，保險絲迅速燒斷。 \quad 1\\電焗爐與火線斷開，外殼不再帶電，所以不會觸電。 \quad 1',
       r'The current is far greater than 13 A, so the fuse blows quickly. \quad 1\\The oven is disconnected from the live wire and the case is no longer live, so there is no shock. \quad 1', '1+1'),
     P(2, 3, r'若保險絲錯誤地裝在中線上，地線還能否令保險絲燒斷？解釋你的答案。', r'If the fuse were wrongly fitted in the neutral wire, could the earth wire still make the fuse blow? Explain your answer.',
       r'不能。 \quad 1\\故障電流由火線經外殼和地線流到大地，不經過中線上的保險絲，所以保險絲不會燒斷。 \quad 1',
       r'No. \quad 1\\The fault current flows from the live wire through the case and the earth wire to the ground and does not pass through the fuse in the neutral wire, so the fuse does not blow. \quad 1', '1+1')],
    **figs(app, X=True)))

# SE8 中：飲水機地線斷了
Rb8 = 3.5e3
Ib8b = V / Rb8
Q.append(sq(2, E,
    r'下圖顯示一部金屬外殼的飲水機的電路。' + LNE_zh + r'地線在 Y 處斷開，而火線在 X 點碰到外殼。一個站在地上的人觸摸外殼，由手到腳的電阻是 3.5 k$\Omega$。插頭裝有 5 A 保險絲，市電電壓是 220 V。',
    r'The figure shows the circuit of a water dispenser with a metal case. ' + LNE_en + r' The earth wire is broken at Y, and the live wire touches the case at X. A person standing on the ground touches the case; the resistance from hand to feet is 3.5 k$\Omega$. The plug has a 5 A fuse and the mains voltage is 220 V.',
    [P(2, 2, r'計算流經這人的電流。', r'Calculate the current through the person.',
       r'$I=\dfrac{220}{3.5\times10^{3}}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Ib8b, 2), sf(Ib8b * 1e3, 2)),
       r'$I=\dfrac{220}{3.5\times10^{3}}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Ib8b, 2), sf(Ib8b * 1e3, 2)), '1M+1A'),
     P(2, 3, r'保險絲會否燒斷？解釋你的答案。', r'Does the fuse blow? Explain your answer.',
       r'不會。 \quad 1\\流經保險絲的電流只增加 %s A，遠小於 5 A。 \quad 1' % sf(Ib8b, 2),
       r'No. \quad 1\\The current through the fuse rises by only %s A, far below 5 A. \quad 1' % sf(Ib8b, 2), '1+1'),
     P(2, 3, r'若電路裝有漏電斷路器（火線與中線電流相差超過 30 mA 時切斷電路），它會否切斷電路？解釋你的答案。', r'If the circuit had an RCCB that cuts off the supply when the live and neutral currents differ by more than 30 mA, would it cut off the supply? Explain your answer.',
       r'會。 \quad 1\\流經人體的電流流到大地，不經中線流回，火線比中線的電流大 %s mA，超過 30 mA。 \quad 1' % sf(Ib8b * 1e3, 2),
       r'Yes. \quad 1\\The current through the body goes to the ground and does not return in the neutral, so the live current exceeds the neutral current by %s mA, more than 30 mA. \quad 1' % sf(Ib8b * 1e3, 2), '1+1')],
    **figs(app, X=True, Ybreak=True, pers=True)))

# SE9 中：木凳上同時碰火線和中線
Rh9 = 1.5e3
Ih9 = V / Rh9
Q.append(sq(2, E,
    r'如下圖所示，甲站在乾木凳上，一隻手碰到火線 L 的外露部分。上方的 N 是中線。由一隻手到另一隻手的電阻是 1.5 k$\Omega$，市電電壓是 220 V。電路裝有漏電斷路器（火線與中線電流相差超過 30 mA 時切斷電路）。',
    r'As shown below, A stands on a dry wooden stool and touches the exposed part of the live wire L with one hand. N is the neutral wire. The resistance from one hand to the other is 1.5 k$\Omega$ and the mains voltage is 220 V. The circuit has an RCCB, which cuts off the supply when the live and neutral currents differ by more than 30 mA.',
    [P(2, 3, r'解釋為何甲只碰火線時不會觸電。', r'Explain why A does not get a shock when touching the live wire only.',
       r'乾木凳是絕緣體，甲與大地之間沒有通路。 \quad 1\\所以沒有電流流經甲的身體。 \quad 1',
       r'The dry stool is an insulator, so there is no path from A to the ground. \quad 1\\So no current flows through A’s body. \quad 1', '1+1'),
     P(2, 2, r'甲的另一隻手再碰到中線的外露部分。計算流經甲的電流。', r'A’s other hand then touches an exposed part of the neutral wire. Calculate the current through A.',
       r'$I=\dfrac{220}{1.5\times10^{3}}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Ih9), sf(Ih9 * 1e3)),
       r'$I=\dfrac{220}{1.5\times10^{3}}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Ih9), sf(Ih9 * 1e3)), '1M+1A'),
     P(2, 3, r'在 (b) 的情況下，漏電斷路器會否切斷電路？解釋你的答案。', r'In the situation in (b), does the RCCB cut off the supply? Explain your answer.',
       r'不會。 \quad 1\\電流由火線經甲的身體流到中線再流回電源，火線與中線的電流仍然相同，相差為零。 \quad 1',
       r'No. \quad 1\\The current flows from the live wire through A’s body into the neutral wire and back to the supply, so the live and neutral currents are still equal and their difference is zero. \quad 1', '1+1')],
    **figs(stool)))

# SE10 中：戶外高壓水槍
Rb10, Rs10 = 1.5e3, 300e3
Ia10, Ib10 = V / Rb10, V / (Rb10 + Rs10)
Q.append(sq(2, E,
    r'一名學生在戶外濕草地上使用電動高壓水槍。水槍的電線破損，他的手碰到外露的火線。他由手到腳的電阻是 1.5 k$\Omega$，市電電壓是 220 V。',
    r'A student is using an electric pressure washer on wet grass outdoors. The cable of the washer is damaged and his hand touches the exposed live wire. The resistance from his hand to his feet is 1.5 k$\Omega$ and the mains voltage is 220 V.',
    [P(1, 2, r'若他赤腳，計算流經他的電流。', r'If he is barefoot, calculate the current through him.',
       r'$I=\dfrac{220}{1.5\times10^{3}}=%s$ A（%s mA） \quad 1A' % (sf(Ia10), sf(Ia10 * 1e3)),
       r'$I=\dfrac{220}{1.5\times10^{3}}=%s$ A (%s mA) \quad 1A' % (sf(Ia10), sf(Ia10 * 1e3)), '1A'),
     P(2, 2, r'若他穿着電阻為 300 k$\Omega$ 的乾膠靴，計算流經他的電流。', r'If he wears dry rubber boots of resistance 300 k$\Omega$, calculate the current through him.',
       r'$I=\dfrac{220}{1.5\times10^{3}+300\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Ib10 * 1e3),
       r'$I=\dfrac{220}{1.5\times10^{3}+300\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Ib10 * 1e3), '1M+1A'),
     P(2, 3, r'解釋為何戶外使用的電器應經漏電斷路器供電，而不能只靠保險絲。', r'Explain why appliances used outdoors should be supplied through an RCCB rather than relying on a fuse only.',
       r'觸電電流（例如 %s mA）遠小於保險絲的額定值，保險絲不會燒斷。 \quad 1\\漏電斷路器偵測到火線與中線電流相差（電流經人體流到大地），便會迅速切斷電路。 \quad 1' % sf(Ia10 * 1e3),
       r'The shock current (e.g. %s mA) is far below the fuse rating, so the fuse does not blow. \quad 1\\An RCCB detects the difference between the live and neutral currents (current flowing through the body to the ground) and cuts off the supply quickly. \quad 1' % sf(Ia10 * 1e3), '1+1')]))

# SE11 中：保險絲裝在中線＋外殼接地（計算）
RL11, RE11 = 0.30, 0.40
If11 = V / (RL11 + RE11)
PE11 = If11 ** 2 * RE11
Q.append(sq(2, E,
    r'下圖顯示一個金屬外殼的電熱水壺的電路，外殼已接地，但保險絲錯誤地裝在中線上。' + LNE_zh + r'後來火線在 X 點碰到外殼。由電源經火線到 X 的電阻是 0.30 $\Omega$，由外殼經地線到大地的電阻是 0.40 $\Omega$。市電電壓是 220 V。',
    r'The figure shows the circuit of an electric kettle with an earthed metal case, but the fuse is wrongly fitted in the neutral wire. ' + LNE_en + r' Later, the live wire touches the case at X. The resistance from the supply along the live wire to X is 0.30 $\Omega$, and that from the case along the earth wire to the ground is 0.40 $\Omega$. The mains voltage is 220 V.',
    [P(1, 2, r'在故障出現之前，電熱水壺能否正常運作？', r'Before the fault occurs, can the kettle work normally?',
       r'能，保險絲在中線上仍與發熱元件串聯，電路完整。 \quad 1',
       r'Yes. The fuse in the neutral wire is still in series with the element and the circuit is complete. \quad 1', '1'),
     P(2, 2, r'計算故障電流。', r'Calculate the fault current.',
       r'$I=\dfrac{220}{0.30+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If11),
       r'$I=\dfrac{220}{0.30+0.40}$ \quad 1M\\$=%s$ A \quad 1A' % sf(If11), '1M+1A'),
     P(2, 3, r'解釋為何保險絲不會燒斷。', r'Explain why the fuse does not blow.',
       r'故障電流由火線經 X、外殼和地線流到大地。 \quad 1\\這電流不經過中線，所以不經過保險絲。 \quad 1',
       r'The fault current flows from the live wire through X, the case and the earth wire to the ground. \quad 1\\It does not flow in the neutral wire, so it does not pass through the fuse. \quad 1', '1+1'),
     P(2, 3, r'計算地線消耗的功率，並據此說明這故障的一項危險。', r'Calculate the power dissipated in the earth path, and hence state one danger of this fault.',
       r'$P=I^2R=\left(\dfrac{220}{0.70}\right)^2\times0.40=%s$ W \quad 1A\\功率極大而故障電流不會停止，地線會嚴重過熱，可能熔化絕緣層而起火。 \quad 1' % (r'%s\times10^{4}' % sf(PE11 / 1e4)),
       r'$P=I^2R=\left(\dfrac{220}{0.70}\right)^2\times0.40=%s$ W \quad 1A\\This power is huge and the fault current does not stop, so the earth wire overheats severely and may melt its insulation and start a fire. \quad 1' % (r'%s\times10^{4}' % sf(PE11 / 1e4)), '1A+1')],
    **figs(app, fuse='N', X=True)))

# SE12 中：改正答題句
Q.append(sq(2, E,
    r'一名學生回答「解釋電器的地線如何保護用者」時寫道：\\「地線可以把電流導走，所以人不會觸電。」\\老師認為這答案不完整。',
    r'When answering ‘Explain how the earth wire of an appliance protects the user’, a student wrote:\\‘The earth wire leads the current away, so the person does not get a shock.’\\The teacher considers the answer incomplete.',
    [P(2, 3, r'指出這答案欠缺的兩個重點。', r'Point out two key points missing from this answer.',
       r'任何兩項：沒有說明故障情況（火線碰到金屬外殼）；沒有說明地線電阻很低、電流很大；沒有說明保險絲燒斷；沒有說明電器與火線斷開、外殼不再帶電。 \quad 1+1',
       r'Any two: the fault (live wire touching the metal case) is not stated; the low resistance of the earth wire and the large current are not mentioned; the fuse blowing is not mentioned; the appliance being disconnected from the live wire so the case is no longer live is not mentioned. \quad 1+1', '1+1'),
     P(3, 4, r'寫出一個完整的答案。', r'Write a complete answer.',
       r'若火線碰到金屬外殼，地線提供一條低電阻通路。 \quad 1\\很大的電流經地線流到大地，令保險絲燒斷。 \quad 1\\電器與火線斷開，外殼不再帶電，用者觸摸外殼也不會觸電。 \quad 1',
       r'If the live wire touches the metal case, the earth wire provides a low-resistance path. \quad 1\\A very large current flows through the earth wire to the ground and the fuse blows. \quad 1\\The appliance is disconnected from the live wire, so the case is no longer live and the user does not get a shock. \quad 1', '1+1+1')]))

# SE13 難：延長電纜的地線電阻
rho13, L13, A13, Rw13, Rx13 = 1.7e-8, 8.0, 1.0e-6, 0.30, 30.0
R13 = rho13 * L13 / A13
Rt13 = 2 * R13 + Rw13
If13 = V / Rt13
If13b = V / (Rt13 + Rx13)
Q.append(sq(3, E,
    r'一部金屬外殼的電暖爐經一條長 8.0 m 的延長電纜接到 220 V 市電。電纜內的火線和地線都是截面積 1.0 mm$^2$ 的銅線，銅的電阻率是 $1.7\times10^{-8}$ $\Omega$ m。屋內固定電線（由電源到插座的火線和地線）的總電阻是 0.30 $\Omega$。插頭裝有 13 A 保險絲。電暖爐內的火線碰到外殼。',
    r'An electric heater with a metal case is connected to the 220 V mains through an 8.0 m extension cable. The live and earth wires in the cable are copper wires of cross-sectional area 1.0 mm$^2$; the resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. The total resistance of the fixed wiring in the building (live and earth wires from the supply to the socket) is 0.30 $\Omega$. The plug has a 13 A fuse. The live wire inside the heater touches the case.',
    [P(2, 2, r'計算電纜內地線的電阻。', r'Calculate the resistance of the earth wire in the cable.',
       r'$R=\dfrac{\rho L}{A}=\dfrac{(1.7\times10^{-8})(8.0)}{1.0\times10^{-6}}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(R13),
       r'$R=\dfrac{\rho L}{A}=\dfrac{(1.7\times10^{-8})(8.0)}{1.0\times10^{-6}}$ \quad 1M\\$=%s$ $\Omega$ \quad 1A' % sf(R13), '1M+1A'),
     P(2, 2, r'計算故障電流。', r'Calculate the fault current.',
       r'總電阻 $=2\times%s+0.30=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(R13), sf(Rt13), sf(Rt13), sf(If13)),
       r'Total resistance $=2\times%s+0.30=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(R13), sf(Rt13), sf(Rt13), sf(If13)), '1M+1A'),
     P(2, 3, r'若插頭內的地線螺絲鬆脫，令地線通路的電阻額外增加 30 $\Omega$，保險絲會否燒斷？解釋這情況為何危險。', r'If the earth screw in the plug came loose, adding an extra 30 $\Omega$ to the earth path, would the fuse blow? Explain why this situation is dangerous.',
       r'$I=\dfrac{220}{%s+30}=%s$ A $<13$ A，保險絲不會燒斷。 \quad 1\\外殼一直與火線相連而帶電，觸摸外殼的人會觸電。 \quad 1' % (sf(Rt13), sf(If13b)),
       r'$I=\dfrac{220}{%s+30}=%s$ A $<13$ A, so the fuse does not blow. \quad 1\\The case stays connected to the live wire and remains live, so a person touching it would get a shock. \quad 1' % (sf(Rt13), sf(If13b)), '1+1')]))

# SE14 中：輕微漏電與麻痺感
Rk14, Rb14 = 150e3, 2.0e3
Ik14 = V / (Rk14 + Rb14)
Q.append(sq(2, E,
    r'一部金屬外殼的洗衣機的地線鬆脫了。洗衣機內絕緣層受潮，火線與外殼之間的電阻降至 150 k$\Omega$。一個站在地上的人觸摸外殼時感到輕微麻痺。他由手到腳的電阻是 2.0 k$\Omega$，市電電壓是 220 V。',
    r'The earth wire of a metal-cased washing machine has come loose. The insulation inside the machine has become damp, so the resistance between the live wire and the case drops to 150 k$\Omega$. A person standing on the ground feels a slight tingling when touching the case. The resistance from his hand to his feet is 2.0 k$\Omega$ and the mains voltage is 220 V.',
    [P(2, 2, r'計算流經這人的電流。', r'Calculate the current through the person.',
       r'受潮絕緣層與人體串聯：$I=\dfrac{220}{150\times10^{3}+2.0\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Ik14 * 1e3),
       r'The damp insulation and the body are in series: $I=\dfrac{220}{150\times10^{3}+2.0\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(Ik14 * 1e3), '1M+1A'),
     P(2, 3, r'若地線接駁良好，這人觸摸外殼會否感到麻痺？解釋你的答案。', r'If the earth wire were properly connected, would the person feel any tingling when touching the case? Explain your answer.',
       r'不會。 \quad 1\\地線電阻極小，與人體並聯，漏電電流幾乎全部經地線流到大地，外殼與大地之間的電壓極小，流經人體的電流可忽略。 \quad 1',
       r'No. \quad 1\\The earth wire has a tiny resistance and is in parallel with the body, so almost all the leakage current flows through the earth wire to the ground; the voltage between the case and the ground is tiny, and the current through the body is negligible. \quad 1', '1+1')]))

# SE15 難：中線碰外殼＋漏電斷路器
I15, RN15, RE15 = 8.0, 0.20, 0.30
IE15 = I15 * RN15 / (RN15 + RE15)
IN15 = I15 - IE15
Q.append(sq(3, E,
    r'下圖顯示一部金屬外殼的電暖爐經漏電斷路器接到市電，外殼已接地。' + LNE_zh + r'漏電斷路器在火線與中線電流相差超過 30 mA 時切斷電路。電暖爐的工作電流是 8.0 A。電暖爐內的中線在 Z 點碰到外殼。由 Z 經中線回到電源的電阻是 0.20 $\Omega$，由 Z 經外殼和地線回到電源的電阻是 0.30 $\Omega$。',
    r'The figure shows an electric heater with an earthed metal case connected to the mains through an RCCB. ' + LNE_en + r' The RCCB cuts off the supply when the live and neutral currents differ by more than 30 mA. The working current of the heater is 8.0 A. The neutral wire inside the heater touches the case at Z. The resistance from Z back to the supply along the neutral wire is 0.20 $\Omega$, and that from Z back to the supply through the case and the earth wire is 0.30 $\Omega$.',
    [P(1, 2, r'若沒有漏電斷路器，電暖爐能否繼續運作？解釋你的答案。', r'If there were no RCCB, could the heater keep working? Explain your answer.',
       r'能，發熱元件仍接在火線與中線（經 Z）之間，兩端電壓不變。 \quad 1',
       r'Yes. The element is still connected between the live and neutral wires (via Z), so the voltage across it is unchanged. \quad 1', '1'),
     P(2, 3, r'計算由 Z 起流經中線和流經地線的電流。', r'Calculate the currents in the neutral wire and in the earth wire beyond Z.',
       r'兩條通路並聯，電流與電阻成反比：$I_E=8.0\times\dfrac{0.20}{0.20+0.30}=%s$ A \quad 1M\\$I_N=8.0-%s=%s$ A \quad 1A' % (sf(IE15, 2), sf(IE15, 2), sf(IN15, 2)),
       r'The two paths are in parallel and the current divides in inverse proportion to resistance: $I_E=8.0\times\dfrac{0.20}{0.20+0.30}=%s$ A \quad 1M\\$I_N=8.0-%s=%s$ A \quad 1A' % (sf(IE15, 2), sf(IE15, 2), sf(IN15, 2)), '1M+1A'),
     P(2, 3, r'漏電斷路器會否切斷電路？解釋你的答案。', r'Does the RCCB cut off the supply? Explain your answer.',
       r'會。 \quad 1\\火線電流 8.0 A，中線電流 %s A，相差 %s A，遠超過 30 mA。 \quad 1' % (sf(IN15, 2), sf(IE15, 2)),
       r'Yes. \quad 1\\The live current is 8.0 A and the neutral current is %s A; the difference of %s A is far more than 30 mA. \quad 1' % (sf(IN15, 2), sf(IE15, 2)), '1+1')],
    **figs(app, Z=True, rccb=True)))

# SE16 難：保險絲燒斷前外殼的電壓
RL16, RE16, Rb16 = 0.40, 0.40, 2.2e3
Vc16 = V * RE16 / (RL16 + RE16)
Ib16 = Vc16 / Rb16
If16 = V / (RL16 + RE16)
Q.append(sq(3, E,
    r'下圖顯示一部金屬外殼的乾衣機的電路，外殼已接地，插頭裝有 13 A 保險絲。' + LNE_zh + r'火線在 X 點碰到外殼，此時一個站在地上的人正觸摸外殼。火線通路的電阻是 0.40 $\Omega$，地線通路的電阻是 0.40 $\Omega$，這人由手到腳的電阻是 2.2 k$\Omega$。市電電壓是 220 V。',
    r'The figure shows the circuit of a tumble dryer with an earthed metal case. Its plug has a 13 A fuse. ' + LNE_en + r' The live wire touches the case at X while a person standing on the ground is touching the case. The resistance of the live path is 0.40 $\Omega$, that of the earth path is 0.40 $\Omega$, and the resistance of the person from hand to feet is 2.2 k$\Omega$. The mains voltage is 220 V.',
    [P(2, 3, r'在保險絲燒斷前，外殼與大地之間的電壓是多少？（人體電阻遠大於地線電阻，流經人體的電流可忽略。）', r'Before the fuse blows, what is the voltage between the case and the ground? (The body resistance is far larger than the earth resistance, so the current through the body can be neglected.)',
       r'火線通路與地線通路串聯分壓：$V=220\times\dfrac{0.40}{0.40+0.40}$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vc16),
       r'The live and earth paths share the voltage in series: $V=220\times\dfrac{0.40}{0.40+0.40}$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vc16), '1M+1A'),
     P(1, 2, r'計算這時流經這人的電流。', r'Calculate the current through the person at this time.',
       r'$I=\dfrac{%s}{2.2\times10^{3}}=%s$ A（%s mA） \quad 1A' % (sf(Vc16), sf(Ib16, 2), sf(Ib16 * 1e3, 2)),
       r'$I=\dfrac{%s}{2.2\times10^{3}}=%s$ A (%s mA) \quad 1A' % (sf(Vc16), sf(Ib16, 2), sf(Ib16 * 1e3, 2)), '1A'),
     P(2, 3, r'這電流可以致命，但實際上這人通常不會受傷。解釋原因。', r'This current could be fatal, but in practice the person is usually not hurt. Explain why.',
       r'故障電流 $\dfrac{220}{0.80}=%s$ A 遠大於 13 A，保險絲在極短時間內燒斷。 \quad 1\\之後外殼不再與火線相連，電流只維持極短時間。 \quad 1' % sf(If16),
       r'The fault current $\dfrac{220}{0.80}=%s$ A is far above 13 A, so the fuse blows within a very short time. \quad 1\\The case is then no longer connected to the live wire, so the current lasts only a very short time. \quad 1' % sf(If16), '1+1')],
    **figs(app, X=True, pers=True)))

# SE17 難：地線斷開＋雙手接觸水龍頭
Rh17 = 1.2e3
Ih17 = V / Rh17
Q.append(sq(3, E,
    r'一部金屬外殼的洗碗碟機的地線斷了，而機內的火線碰到外殼。一個站在乾燥厚膠墊上的人一隻手觸摸洗碗碟機的外殼，另一隻手扭開已接地的金屬水龍頭。他由一隻手到另一隻手的電阻是 1.2 k$\Omega$，市電電壓是 220 V。插頭裝有 13 A 保險絲。',
    r'The earth wire of a metal-cased dishwasher is broken, and the live wire inside touches the case. A person standing on a thick, dry rubber mat touches the case of the dishwasher with one hand and turns on an earthed metal tap with the other hand. The resistance from one hand to the other is 1.2 k$\Omega$, and the mains voltage is 220 V. The plug has a 13 A fuse.',
    [P(2, 2, r'計算流經這人的電流。', r'Calculate the current through the person.',
       r'$I=\dfrac{220}{1.2\times10^{3}}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Ih17), sf(Ih17 * 1e3)),
       r'$I=\dfrac{220}{1.2\times10^{3}}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Ih17), sf(Ih17 * 1e3)), '1M+1A'),
     P(2, 3, r'解釋為何膠墊在這情況下不能保護他。', r'Explain why the rubber mat cannot protect him in this situation.',
       r'電流不經他的腳流到大地，而是由外殼經雙手（及胸部）流到接地的水龍頭。 \quad 1\\膠墊不在這條通路上，所以不能阻止電流。 \quad 1',
       r'The current does not flow through his feet; it flows from the case through his arms (and chest) to the earthed tap. \quad 1\\The mat is not in this path, so it cannot stop the current. \quad 1', '1+1'),
     P(2, 3, r'保險絲和漏電斷路器之中，哪一個能在這情況下保護他？解釋你的答案。', r'Which of a fuse and an RCCB can protect him in this situation? Explain your answer.',
       r'漏電斷路器。 \quad 1\\電流經水龍頭流到大地，不經中線流回，火線與中線電流相差 %s mA，遠超過 30 mA，漏電斷路器跳掣；而 %s A 遠小於 13 A，保險絲不會燒斷。 \quad 1' % (sf(Ih17 * 1e3), sf(Ih17)),
       r'The RCCB. \quad 1\\The current goes to the ground through the tap and does not return in the neutral, so the live and neutral currents differ by %s mA, far more than 30 mA, and the RCCB trips; %s A is far below 13 A, so the fuse does not blow. \quad 1' % (sf(Ih17 * 1e3), sf(Ih17)), '1+1')]))

# SE18 中：旅行轉換插頭沒有地線
Q.append(sq(2, E,
    r'一名學生到外地旅行，用一個只有兩支插腳（沒有地線）的轉換插頭，把一個金屬外殼的電熱水壺（三腳插頭）接到當地插座。',
    r'On a trip abroad, a student uses a travel adaptor with only two pins (no earth connection) to connect a metal-cased electric kettle (with a three-pin plug) to a local socket.',
    [P(1, 2, r'電熱水壺能否正常煲水？解釋你的答案。', r'Can the kettle boil water normally? Explain your answer.',
       r'能，電熱水壺靠火線和中線運作，不需要地線。 \quad 1',
       r'Yes. The kettle works through the live and neutral wires and does not need the earth wire to operate. \quad 1', '1'),
     P(2, 3, r'解釋這樣使用的潛在危險。', r'Explain the potential danger of using it in this way.',
       r'外殼沒有接地。若火線碰到外殼，沒有大電流，保險絲不會燒斷。 \quad 1\\外殼一直帶電，觸摸外殼的人會觸電。 \quad 1',
       r'The case is not earthed. If the live wire touches the case, there is no large current and the fuse does not blow. \quad 1\\The case stays live, so anyone touching it gets a shock. \quad 1', '1+1'),
     P(1, 2, r'提出一個較安全的做法。', r'Suggest a safer alternative.',
       r'改用有地線接駁的轉換插頭／改用有雙重絕緣的旅行電熱水壺。 \quad 1',
       r'Use an adaptor with an earth connection / use a double-insulated travel kettle. \quad 1', '1')]))

# SE19 中：漏電斷路器比較火線與中線電流
Pk19, Rb19 = 2000, 4.0e3
Ik19 = Pk19 / V
Ib19 = V / Rb19
Q.append(sq(2, E,
    r'一個住宅的電路裝有 20 A 斷路器及漏電斷路器（火線與中線電流相差超過 30 mA 時切斷電路）。下表描述兩個情況。市電電壓是 220 V。',
    r'The circuit of a flat has a 20 A circuit breaker and an RCCB, which cuts off the supply when the live and neutral currents differ by more than 30 mA. The table describes two situations. The mains voltage is 220 V.',
    [P(2, 3, r'計算各情況下火線和中線的電流。', r'Calculate the currents in the live and neutral wires in each situation.',
       r'情況 I：$I_L=I_N=\dfrac{2000}{220}=%s$ A \quad 1\\情況 II：$I_L=\dfrac{220}{4.0\times10^{3}}=%s$ A，$I_N=0$ \quad 1' % (sf(Ik19), sf(Ib19)),
       r'Situation I: $I_L=I_N=\dfrac{2000}{220}=%s$ A \quad 1\\Situation II: $I_L=\dfrac{220}{4.0\times10^{3}}=%s$ A, $I_N=0$ \quad 1' % (sf(Ik19), sf(Ib19)), '1+1'),
     P(2, 3, r'哪一個情況下漏電斷路器會切斷電路？解釋你的答案。', r'In which situation does the RCCB cut off the supply? Explain your answer.',
       r'情況 II。 \quad 1\\情況 I 火線與中線電流相同；情況 II 電流經人體流到大地，相差 %s mA $>30$ mA。 \quad 1' % sf(Ib19 * 1e3),
       r'Situation II. \quad 1\\In situation I the live and neutral currents are equal; in situation II the current goes through the body to the ground, giving a difference of %s mA $>30$ mA. \quad 1' % sf(Ib19 * 1e3), '1+1'),
     P(1, 2, r'解釋為何 20 A 斷路器在情況 II 不會跳掣。', r'Explain why the 20 A circuit breaker does not trip in situation II.',
       r'電流只有 %s A，遠小於 20 A。 \quad 1' % sf(Ib19), r'The current is only %s A, far below 20 A. \quad 1' % sf(Ib19), '1')],
    **tabs([('情況', ['電熱水壺 (2000 W)', '站在地上的人']), ('I', ['開動，正常運作', '沒有碰到電線']), ('II', ['關掉', r'碰到火線（電阻 4.0 k$\Omega$）'])],
           [('Situation', ['kettle (2000 W)', 'person on the ground']), ('I', ['on, working normally', 'touches no wire']), ('II', ['off', r'touches live wire (4.0 k$\Omega$)'])],
           hw=2.0, cw=5.0)))

# SE20 易：三件電器的安全
Q.append(sq(1, E,
    r'下表列出三件電器的外殼及電線。',
    r'The table shows the case and cable of three appliances.',
    [P(1, 1, r'哪一件電器的設計不安全？', r'Which appliance is unsafely designed?',
       r'C \quad 1', r'C \quad 1', '1'),
     P(2, 3, r'解釋為何這件電器不安全。', r'Explain why this appliance is unsafe.',
       r'金屬外殼沒有接地。 \quad 1\\若火線碰到外殼，保險絲不會燒斷，外殼帶電，觸摸的人會觸電。 \quad 1',
       r'Its metal case is not earthed. \quad 1\\If the live wire touches the case, the fuse does not blow and the case becomes live, so anyone touching it gets a shock. \quad 1', '1+1'),
     P(1, 2, r'解釋為何電器 B 只用兩芯電線仍然安全。', r'Explain why appliance B is still safe with a two-core cable.',
       r'B 有雙重絕緣，外殼不導電，用者不會碰到帶電部分。 \quad 1',
       r'B is double insulated and its case does not conduct, so the user cannot touch a live part. \quad 1', '1')],
    **tabs([('電器', ['外殼', '電線']), ('A', ['金屬', '三芯（有地線）']), ('B', ['塑膠（雙重絕緣）', '兩芯']), ('C', ['金屬', '兩芯'])],
           [('Appliance', ['Case', 'Cable']), ('A', ['metal', 'three-core (with earth)']), ('B', ['plastic (double insulated)', 'two-core']), ('C', ['metal', 'two-core'])],
           hw=2.2, cw=4.4)))

# =====================================================================
# SQ：保險絲與斷路器（10）
# =====================================================================
# SF1 易：三件電器選保險絲
apps1 = [(480, '抽濕機', 'dehumidifier'), (1000, '電熨斗', 'electric iron'), (1350, '咖啡機', 'coffee machine')]
I1s = [p / V for p, _, _ in apps1]
f1s = [fuse_for(i, (3, 5, 13)) for i in I1s]
assert f1s == [3, 5, 13]
Q.append(sq(1, F,
    r'下表列出三件電器的功率，它們都接 220 V 市電。可供選用的保險絲有 3 A、5 A 和 13 A。',
    r'The table shows the power of three appliances, all connected to the 220 V mains. Fuses of 3 A, 5 A and 13 A are available.',
    [P(3, 4, r'計算每件電器的正常工作電流。', r'Calculate the normal working current of each appliance.',
       r'抽濕機：$\dfrac{480}{220}=%s$ A \quad 1\\電熨斗：$\dfrac{1000}{220}=%s$ A \quad 1\\咖啡機：$\dfrac{1350}{220}=%s$ A \quad 1' % tuple(sf(i) for i in I1s),
       r'Dehumidifier: $\dfrac{480}{220}=%s$ A \quad 1\\Electric iron: $\dfrac{1000}{220}=%s$ A \quad 1\\Coffee machine: $\dfrac{1350}{220}=%s$ A \quad 1' % tuple(sf(i) for i in I1s), '1+1+1'),
     P(2, 3, r'為每件電器選擇最適合的保險絲，並說明選擇的原則。', r'Choose the most suitable fuse for each appliance and state the rule used.',
       r'抽濕機 3 A，電熨斗 5 A，咖啡機 13 A。 \quad 1\\選額定值略大於正常工作電流的保險絲。 \quad 1',
       r'Dehumidifier 3 A, iron 5 A, coffee machine 13 A. \quad 1\\Choose the fuse with a rating slightly above the normal working current. \quad 1', '1+1')],
    **tabs([('電器', ['功率 / W'])] + [(z, ['%d' % p]) for p, z, e in apps1],
           [('Appliance', ['Power / W'])] + [(e, ['%d' % p]) for p, z, e in apps1], hw=3.2, cw=2.2)))

# SF2 易：保險絲的原理
Q.append(sq(1, F,
    r'家居電器的插頭內裝有保險絲。',
    r'The plug of a household appliance contains a fuse.',
    [P(1, 2, r'電流超過保險絲的額定值時，保險絲會怎樣？', r'What happens to the fuse when the current exceeds its rating?',
       r'保險絲線發熱並熔斷，切斷電路。 \quad 1', r'The fuse wire heats up and melts, breaking the circuit. \quad 1', '1'),
     P(2, 3, r'解釋為何保險絲必須接在火線上。', r'Explain why the fuse must be connected in the live wire.',
       r'保險絲燒斷後，電器便與火線斷開。 \quad 1\\電器內部不再帶電，維修或觸碰時不會觸電。 \quad 1',
       r'When the fuse blows, the appliance is disconnected from the live wire. \quad 1\\The inside of the appliance is then no longer live, so touching it during repair gives no shock. \quad 1', '1+1'),
     P(2, 3, r'有人把燒斷了的保險絲換成一段粗銅線。解釋為何這樣做很危險。', r'Someone replaces a blown fuse with a piece of thick copper wire. Explain why this is very dangerous.',
       r'粗銅線熔點高、電阻小，電流過大時也不會熔斷。 \quad 1\\過大電流持續流過電線，電線過熱可能起火。 \quad 1',
       r'Thick copper wire has a high melting point and low resistance, so it does not melt even when the current is too large. \quad 1\\The excessive current keeps flowing, and the wires may overheat and catch fire. \quad 1', '1+1')]))

# SF3 易：電飯煲煮飯／保溫
Pc3, Pw3 = 750, 50
Ic3, Iw3 = Pc3 / V, Pw3 / V
Q.append(sq(1, F,
    r'一個電飯煲接 220 V 市電，煮飯時功率是 750 W，保溫時功率是 50 W。可供選用的保險絲有 3 A、5 A、10 A 和 13 A。',
    r'A rice cooker is connected to the 220 V mains. Its power is 750 W when cooking and 50 W when keeping the rice warm. Fuses of 3 A, 5 A, 10 A and 13 A are available.',
    [P(2, 2, r'計算煮飯時和保溫時的電流。', r'Calculate the current when cooking and when keeping warm.',
       r'煮飯：$\dfrac{750}{220}=%s$ A \quad 1\\保溫：$\dfrac{50}{220}=%s$ A \quad 1' % (sf(Ic3), sf(Iw3)),
       r'Cooking: $\dfrac{750}{220}=%s$ A \quad 1\\Keeping warm: $\dfrac{50}{220}=%s$ A \quad 1' % (sf(Ic3), sf(Iw3)), '1+1'),
     P(1, 1, r'哪一個保險絲最適合？', r'Which fuse is the most suitable?',
       r'5 A（按最大電流 %s A 選擇） \quad 1' % sf(Ic3), r'5 A (chosen for the maximum current of %s A) \quad 1' % sf(Ic3), '1'),
     P(1, 2, r'若錯誤地裝上 3 A 保險絲，會發生甚麼事？', r'What would happen if a 3 A fuse were wrongly fitted?',
       r'煮飯時電流 %s A 大於 3 A，保險絲燒斷（保溫時則不會）。 \quad 1' % sf(Ic3),
       r'When cooking, the current of %s A exceeds 3 A and the fuse blows (it would not blow when keeping warm). \quad 1' % sf(Ic3), '1')]))
assert fuse_for(Ic3, (3, 5, 10, 13)) == 5

# SF4 中：斷路器
ap4 = [(1100, '微波爐', 'microwave oven'), (2200, '電熱水壺', 'electric kettle'), (990, '多士爐', 'toaster')]
It4 = sum(p for p, _, _ in ap4) / V
Q.append(sq(2, F,
    r'一個單位的廚房插座電路接 220 V 市電，由配電箱內的斷路器保護。電路上的微波爐（1100 W）、電熱水壺（2200 W）和多士爐（990 W）可能同時使用。可供選用的斷路器額定值是 10 A、16 A、20 A 和 32 A。',
    r'The kitchen socket circuit of a flat is connected to the 220 V mains and protected by a circuit breaker in the distribution board. A microwave oven (1100 W), an electric kettle (2200 W) and a toaster (990 W) on the circuit may be used at the same time. Circuit breakers of 10 A, 16 A, 20 A and 32 A are available.',
    [P(2, 3, r'說出斷路器比保險絲優勝的兩點。', r'State two advantages of a circuit breaker over a fuse.',
       r'任何兩項：跳掣後可復位再用；不用更換或預備備用保險絲；容易看出哪一條電路跳掣。 \quad 1+1',
       r'Any two: it can be reset after tripping; no fuse needs replacing and no spares are needed; it is easy to see which circuit has tripped. \quad 1+1', '1+1'),
     P(2, 3, r'計算三件電器同時使用時的總電流，並選擇最適合的斷路器。', r'Calculate the total current when the three appliances are used together, and choose the most suitable breaker.',
       r'$I=\dfrac{1100+2200+990}{220}=%s$ A \quad 1M\\選 20 A 斷路器。 \quad 1A' % sf(It4),
       r'$I=\dfrac{1100+2200+990}{220}=%s$ A \quad 1M\\Choose the 20 A breaker. \quad 1A' % sf(It4), '1M+1A'),
     P(1, 2, r'為何不應選用 32 A 斷路器？', r'Why should the 32 A breaker not be chosen?',
       r'額定值太大，電流過大（例如 25 A）時也不會跳掣，電線可能過熱。 \quad 1',
       r'Its rating is too high; it would not trip even when the current is too large (e.g. 25 A), so the wires could overheat. \quad 1', '1')]))
assert fuse_for(It4, (10, 16, 20, 32)) == 20

# SF5 中：漏電斷路器
P5 = 1500
I5 = P5 / V
Q.append(sq(2, F,
    r'下圖顯示一部 1500 W 的電暖爐經漏電斷路器接到 220 V 市電。' + LNE_zh + r'漏電斷路器在火線與中線電流相差超過 30 mA 時切斷電路。',
    r'The figure shows a 1500 W electric heater connected to the 220 V mains through an RCCB. ' + LNE_en + r' The RCCB cuts off the supply when the live and neutral currents differ by more than 30 mA.',
    [P(1, 2, r'電暖爐正常運作時，火線和中線的電流各是多少？', r'When the heater works normally, what are the currents in the live and neutral wires?',
       r'都是 $\dfrac{1500}{220}=%s$ A \quad 1' % sf(I5), r'Both are $\dfrac{1500}{220}=%s$ A \quad 1' % sf(I5), '1'),
     P(2, 3, r'一個站在地上的人碰到電暖爐電線的外露火線。解釋漏電斷路器為何會切斷電路。', r'A person standing on the ground touches the exposed live wire of the heater cable. Explain why the RCCB cuts off the supply.',
       r'部分電流由火線經人體流到大地，不經中線流回。 \quad 1\\火線電流大於中線電流，相差超過 30 mA，漏電斷路器切斷電路。 \quad 1',
       r'Some current flows from the live wire through the body to the ground and does not return in the neutral. \quad 1\\The live current exceeds the neutral current by more than 30 mA, so the RCCB cuts off the supply. \quad 1', '1+1'),
     P(2, 3, r'若電線內的火線與中線短路，解釋為何漏電斷路器不會跳掣，並說出哪一個裝置能保護電路。', r'If the live and neutral wires in the cable short-circuit, explain why the RCCB does not trip, and name the device that protects the circuit.',
       r'短路電流由火線流去、經中線流回，兩者電流相同，沒有相差。 \quad 1\\保險絲（或斷路器）因電流過大而切斷電路。 \quad 1',
       r'The short-circuit current goes out along the live wire and returns along the neutral, so the two currents are equal with no difference. \quad 1\\The fuse (or circuit breaker) cuts off the supply because the current is too large. \quad 1', '1+1')],
    **figs(app, rccb=True)))

# SF6 中：照明電路
n6 = math.floor(V * 5 / 60)
n6b = math.floor(V * 5 / 9)
Q.append(sq(2, F,
    r'一條 220 V 照明電路由 5 A 斷路器保護，電路上的燈互相並聯。',
    r'A 220 V lighting circuit is protected by a 5 A circuit breaker. The lamps on the circuit are connected in parallel.',
    [P(1, 2, r'解釋為何開啟的燈越多，流經斷路器的電流越大。', r'Explain why the more lamps are switched on, the larger the current through the breaker.',
       r'燈並聯，總電流等於各燈電流之和。 \quad 1', r'The lamps are in parallel, so the total current is the sum of the lamp currents. \quad 1', '1'),
     P(2, 2, r'計算這電路最多可同時開啟多少盞 60 W 的燈而斷路器不會跳掣。', r'Calculate the maximum number of 60 W lamps that can be on at the same time without tripping the breaker.',
       r'每盞 $\dfrac{60}{220}=%s$ A；$\dfrac{5}{%s}=%s$ \quad 1M\\最多 %d 盞 \quad 1A' % (sf(60 / V), sf(60 / V), sf(5 / (60 / V)), n6),
       r'Each lamp draws $\dfrac{60}{220}=%s$ A; $\dfrac{5}{%s}=%s$ \quad 1M\\At most %d lamps \quad 1A' % (sf(60 / V), sf(60 / V), sf(5 / (60 / V)), n6), '1M+1A'),
     P(1, 2, r'若改用同樣光度的 9 W LED 燈，最多可同時開啟多少盞？', r'If 9 W LED lamps of the same brightness are used instead, how many can be on at the same time at most?',
       r'$\dfrac{220\times5}{9}=%s$，最多 %d 盞 \quad 1' % (sf(V * 5 / 9), n6b), r'$\dfrac{220\times5}{9}=%s$, at most %d lamps \quad 1' % (sf(V * 5 / 9), n6b), '1')]))

# SF7 中：電風扇卡住
P7, Ij7 = 55, 2.6
I7 = P7 / V
Q.append(sq(2, F,
    r'一部「220 V, 55 W」的電風扇，扇葉被異物卡住時電動機的電流增至 2.6 A，電動機會漸漸過熱。可供選用的保險絲有 1 A、3 A 和 13 A。',
    r'An electric fan is rated ‘220 V, 55 W’. When the blades are jammed by an object, the motor current rises to 2.6 A and the motor gradually overheats. Fuses of 1 A, 3 A and 13 A are available.',
    [P(1, 2, r'計算電風扇的正常工作電流。', r'Calculate the normal working current of the fan.',
       r'$I=\dfrac{55}{220}=%s$ A \quad 1' % sf(I7, 2), r'$I=\dfrac{55}{220}=%s$ A \quad 1' % sf(I7, 2), '1'),
     P(2, 3, r'扇葉卡住時，哪些保險絲會燒斷？解釋你的答案。', r'When the blades are jammed, which of the fuses would blow? Explain your answer.',
       r'只有 1 A 保險絲。 \quad 1\\2.6 A 大於 1 A，但小於 3 A 和 13 A。 \quad 1',
       r'Only the 1 A fuse. \quad 1\\2.6 A is larger than 1 A but smaller than 3 A and 13 A. \quad 1', '1+1'),
     P(2, 3, r'哪一個保險絲最適合這部電風扇？解釋你的答案。', r'Which fuse is the most suitable for the fan? Explain your answer.',
       r'1 A。 \quad 1\\它略大於正常電流 %s A，正常使用時不會燒斷，而在扇葉卡住、電流增至 2.6 A 時會燒斷，防止電動機過熱。 \quad 1' % sf(I7, 2),
       r'1 A. \quad 1\\It is slightly above the normal current of %s A, so it does not blow in normal use, but it blows when the blades jam and the current rises to 2.6 A, preventing the motor from overheating. \quad 1' % sf(I7, 2), '1+1')]))

# SF8 中：保險絲線實驗
d8 = ['0.10', '0.15', '0.20', '0.25', '0.30']
i8 = ['%.1f' % (10244 * (float(d) / 25.4) ** 1.5) for d in d8]  # Preece 公式（銅）
assert i8 == ['2.5', '4.6', '7.2', '10.0', '13.1'], i8
Q.append(sq(2, F,
    r'一名學生把不同直徑、長度相同的鍍錫銅線（保險絲線）逐一接到可調校的低壓電源，慢慢增加電流，記錄令每條線熔斷的電流（熔斷電流），結果如下表。',
    r'A student connects tinned-copper fuse wires of different diameters but the same length, one at a time, to an adjustable low-voltage supply. He slowly increases the current and records the current at which each wire melts (the fusing current). The results are shown in the table.',
    [P(1, 2, r'一件電器的正常工作電流是 6.0 A。應選用哪一種直徑的線作保險絲？', r'An appliance has a normal working current of 6.0 A. Which diameter of wire should be used as its fuse?',
       r'0.20 mm（熔斷電流 7.2 A，略大於 6.0 A） \quad 1', r'0.20 mm (fusing current 7.2 A, slightly above 6.0 A) \quad 1', '1'),
     P(2, 3, r'解釋為何較幼的線在較小的電流下便會熔斷。', r'Explain why a thinner wire melts at a smaller current.',
       r'較幼的線電阻較大，在相同電流下產生較多熱（$P=I^2R$）。 \quad 1\\而且它的質量較小，溫度升得較快，較快達到熔點。 \quad 1',
       r'A thinner wire has a larger resistance, so it produces more heat at the same current ($P=I^2R$). \quad 1\\It also has a smaller mass, so its temperature rises faster and it reaches its melting point sooner. \quad 1', '1+1'),
     P(2, 3, r'說出這實驗中須保持不變的兩個變量。', r'State two variables that must be kept constant in this experiment.',
       r'任何兩項：線的長度；線的物料；增加電流的速率；周圍環境（例如沒有風）。 \quad 1+1',
       r'Any two: the length of the wire; the material of the wire; the rate of increasing the current; the surroundings (e.g. no draught). \quad 1+1', '1+1')],
    **tabs([('直徑 / mm', d8), ('熔斷電流 / A', i8)], [('Diameter / mm', d8), ('Fusing current / A', i8)], hw=3.4, cw=1.3)))

# SF9 難：拖板電線額定值
Pa9, Pb9, Ic9 = 1000, 1200, 6.0
It9 = (Pa9 + Pb9) / V
Q.append(sq(3, F,
    r'一個拖板的電線很幼，只可安全通過最大 6.0 A 的電流，但它的插頭裝有 13 A 保險絲。一名學生把一部 1000 W 的暖風機和一個 1200 W 的電熱水壺插在這拖板上，接 220 V 市電同時使用。',
    r'An extension board has a thin cable that can safely carry a maximum current of 6.0 A, but its plug is fitted with a 13 A fuse. A student plugs a 1000 W fan heater and a 1200 W electric kettle into the board and uses them together on the 220 V mains.',
    [P(2, 2, r'計算流經拖板電線的總電流。', r'Calculate the total current in the cable of the extension board.',
       r'$I=\dfrac{1000+1200}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(It9),
       r'$I=\dfrac{1000+1200}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(It9), '1M+1A'),
     P(1, 1, r'保險絲會否燒斷？', r'Does the fuse blow?',
       r'不會，%s A $<13$ A。 \quad 1' % sf(It9), r'No, since %s A $<13$ A. \quad 1' % sf(It9), '1'),
     P(2, 3, r'解釋這情況為何危險。', r'Explain why this situation is dangerous.',
       r'電流 %s A 超過電線可安全通過的 6.0 A，電線過熱。 \quad 1\\保險絲額定值太大，不會燒斷來切斷電流，電線可能熔化絕緣層而起火。 \quad 1' % sf(It9),
       r'The current of %s A exceeds the 6.0 A that the cable can safely carry, so the cable overheats. \quad 1\\The fuse rating is too high to blow and cut the current, so the insulation may melt and a fire may start. \quad 1' % sf(It9), '1+1'),
     P(1, 2, r'提出一項改善方法。', r'Suggest one improvement.',
       r'改用 5 A 保險絲（低於電線的 6.0 A）／改用可承受 13 A 的電線／不要同時使用兩件電器。 \quad 1',
       r'Use a 5 A fuse (below the cable’s 6.0 A) / use a cable rated for 13 A / do not use both appliances together. \quad 1', '1')]))

# SF10 難：廚房分支電路與插頭保險絲
ap10 = [(2200, '電熱水壺', 'kettle'), (1100, '多士爐', 'toaster'), (800, '電飯煲', 'rice cooker')]
It10 = sum(p for p, _, _ in ap10) / V
It10b = (sum(p for p, _, _ in ap10) + 1500) / V
Q.append(sq(3, F,
    r'一條廚房分支電路接 220 V 市電，由 20 A 斷路器保護。下表列出接在這分支上的電器，每件電器的插頭都裝有保險絲。',
    r'A kitchen branch circuit is connected to the 220 V mains and protected by a 20 A circuit breaker. The table lists the appliances on the branch; each appliance has a fuse in its plug.',
    [P(2, 2, r'計算三件電器同時使用時，流經斷路器的電流。', r'Calculate the current through the breaker when all three appliances are used together.',
       r'$I=\dfrac{2200+1100+800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(It10),
       r'$I=\dfrac{2200+1100+800}{220}$ \quad 1M\\$=%s$ A \quad 1A' % sf(It10), '1M+1A'),
     P(2, 2, r'再開動一部 1500 W 的電暖爐，斷路器會否跳掣？試加以計算。', r'If a 1500 W heater is also switched on, does the breaker trip? Show your calculation.',
       r'$I=\dfrac{4100+1500}{220}=%s$ A \quad 1M\\大於 20 A，斷路器跳掣。 \quad 1A' % sf(It10b),
       r'$I=\dfrac{4100+1500}{220}=%s$ A \quad 1M\\This exceeds 20 A, so the breaker trips. \quad 1A' % sf(It10b), '1M+1A'),
     P(2, 3, r'分支電路已有 20 A 斷路器，解釋為何每件電器的插頭仍須裝上自己的保險絲。', r'The branch already has a 20 A breaker. Explain why each appliance still needs its own fuse in its plug.',
       r'電器的電線較幼，可安全通過的電流遠小於 20 A。 \quad 1\\插頭保險絲按該電器的電流選擇（略大於正常電流），該電器故障時能及時燒斷，保護電器及其電線；20 A 斷路器在這電流下不會跳掣。 \quad 1',
       r'Appliance cables are thinner and can safely carry currents far below 20 A. \quad 1\\The plug fuse is chosen for that appliance (slightly above its normal current), so it blows in time when that appliance develops a fault, protecting the appliance and its cable; the 20 A breaker would not trip at such a current. \quad 1', '1+1')],
    **tabs([('電器', ['功率 / W'])] + [(z, ['%d' % p]) for p, z, e in ap10],
           [('Appliance', ['Power / W'])] + [(e, ['%d' % p]) for p, z, e in ap10], hw=3.2, cw=2.2)))

# =====================================================================
# S：短計算（地線 13，保險絲 7）
# =====================================================================
# ES1 易
R = 1.2e3; I = V / R
Q.append(S(1, E, 2, 3,
    r'一個人從泳池上岸，全身濕透，由手到腳的電阻約為 1.2 k$\Omega$。若他站在地上碰到 220 V 市電的火線，求流經他身體的電流（以 mA 表示）。',
    r'A person comes out of a swimming pool soaking wet, and the resistance from his hand to his feet is about 1.2 k$\Omega$. If he stands on the ground and touches the live wire of the 220 V mains, find the current through his body in mA.',
    r'$I=\dfrac{V}{R}=\dfrac{220}{1.2\times10^{3}}$ \quad 1M\\$=%s$ A $=%s$ mA \quad 1A' % (sf(I), sf(I * 1e3)),
    r'$I=\dfrac{V}{R}=\dfrac{220}{1.2\times10^{3}}$ \quad 1M\\$=%s$ A $=%s$ mA \quad 1A' % (sf(I), sf(I * 1e3))))

# ES2 易
R = 80e3; I = V / R
Q.append(S(1, E, 2, 3,
    r'一個雙手乾燥的人站在地上碰到 220 V 市電的火線，他由手到腳的電阻是 80 k$\Omega$。求流經他的電流。已知約 1 mA 的電流已可感覺到，他會否有感覺？',
    r'A person with dry hands standing on the ground touches the live wire of the 220 V mains. The resistance from his hand to his feet is 80 k$\Omega$. Find the current through him. Given that a current of about 1 mA can be felt, will he feel it?',
    r'$I=\dfrac{220}{80\times10^{3}}=%s$ mA \quad 1A\\大於 1 mA，他會感覺到（觸電）。 \quad 1' % sf(I * 1e3),
    r'$I=\dfrac{220}{80\times10^{3}}=%s$ mA \quad 1A\\This is more than 1 mA, so he will feel it (a shock). \quad 1' % sf(I * 1e3)))

# ES3 易
k3 = 40
I = k3 * 13; R = V / I
Q.append(S(1, E, 2, 3,
    r'一部已接地的電熱水爐內的火線碰到金屬外殼，故障電流是插頭內 13 A 保險絲額定值的 40 倍。市電電壓是 220 V。求故障電流，以及由電源經火線、外殼和地線到大地的總電阻。',
    r'In an earthed water heater, the live wire touches the metal case. The fault current is 40 times the rating of the 13 A fuse in the plug. The mains voltage is 220 V. Find the fault current and the total resistance from the supply through the live wire, the case and the earth wire to the ground.',
    r'$I=40\times13=%d$ A \quad 1A\\$R=\dfrac{V}{I}=\dfrac{220}{%d}=%s$ $\Omega$ \quad 1A' % (I, I, sf(R, 2)),
    r'$I=40\times13=%d$ A \quad 1A\\$R=\dfrac{V}{I}=\dfrac{220}{%d}=%s$ $\Omega$ \quad 1A' % (I, I, sf(R, 2))))

# ES4 易
Rmin = V / 0.030
Q.append(S(1, E, 2, 3,
    r'流經人體的電流超過 30 mA 便有生命危險。一個人站在地上碰到 220 V 市電的火線，他由手到腳的電阻最少要多大，電流才不會超過 30 mA？',
    r'A current of more than 30 mA through the body is life-threatening. A person standing on the ground touches the live wire of the 220 V mains. What is the minimum resistance from his hand to his feet so that the current does not exceed 30 mA?',
    r'$R=\dfrac{V}{I}=\dfrac{220}{30\times10^{-3}}$ \quad 1M\\$=%s\times10^{3}$ $\Omega$（%s k$\Omega$） \quad 1A' % (sf(Rmin / 1e3), sf(Rmin / 1e3)),
    r'$R=\dfrac{V}{I}=\dfrac{220}{30\times10^{-3}}$ \quad 1M\\$=%s\times10^{3}$ $\Omega$ (%s k$\Omega$) \quad 1A' % (sf(Rmin / 1e3), sf(Rmin / 1e3))))

# ES5 中
Rb, Rs = 2.5e3, 500e3; I = V / (Rb + Rs)
Q.append(S(2, E, 2, 3,
    r'一名電工穿着電阻為 500 k$\Omega$ 的絕緣鞋，不小心碰到 220 V 市電的火線。他由手到腳的電阻是 2.5 k$\Omega$。求流經他的電流。',
    r'An electrician wearing insulating shoes of resistance 500 k$\Omega$ accidentally touches the live wire of the 220 V mains. The resistance from his hand to his feet is 2.5 k$\Omega$. Find the current through him.',
    r'$I=\dfrac{220}{2.5\times10^{3}+500\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I * 1e3),
    r'$I=\dfrac{220}{2.5\times10^{3}+500\times10^{3}}$ \quad 1M\\$=%s$ mA \quad 1A' % sf(I * 1e3)))

# ES6 中
Rw = 1.7e-8 * 20.0 / 1.5e-6; I = V / (2 * Rw)
Q.append(S(2, E, 3, 4,
    r'一部金屬外殼的電器經一條長 20.0 m 的電纜接到 220 V 市電。電纜內的火線和地線都是截面積 1.5 mm$^2$ 的銅線（電阻率 $1.7\times10^{-8}$ $\Omega$ m）。若火線在電器內碰到外殼，求故障電流。（只考慮電纜內火線和地線的電阻。）',
    r'A metal-cased appliance is connected to the 220 V mains by a 20.0 m cable. The live and earth wires in the cable are copper wires of cross-sectional area 1.5 mm$^2$ (resistivity $1.7\times10^{-8}$ $\Omega$ m). If the live wire touches the case inside the appliance, find the fault current. (Consider only the resistance of the live and earth wires in the cable.)',
    r'每條線 $R=\dfrac{(1.7\times10^{-8})(20.0)}{1.5\times10^{-6}}=%s$ $\Omega$ \quad 1M\\總電阻 $=2\times%s=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(Rw), sf(Rw), sf(2 * Rw), sf(2 * Rw), sf(I)),
    r'Each wire: $R=\dfrac{(1.7\times10^{-8})(20.0)}{1.5\times10^{-6}}=%s$ $\Omega$ \quad 1M\\Total resistance $=2\times%s=%s$ $\Omega$ \quad 1M\\$I=\dfrac{220}{%s}=%s$ A \quad 1A' % (sf(Rw), sf(Rw), sf(2 * Rw), sf(2 * Rw), sf(I))))

# ES7 中
RL, RE_ = 0.40, 0.60; Vc = V * RE_ / (RL + RE_)
Q.append(S(2, E, 2, 3,
    r'一部已接地的電焗爐內的火線碰到外殼。火線通路的電阻是 0.40 $\Omega$，地線通路的電阻是 0.60 $\Omega$，市電電壓是 220 V。求保險絲燒斷前外殼與大地之間的電壓。',
    r'In an earthed electric oven, the live wire touches the case. The resistance of the live path is 0.40 $\Omega$ and that of the earth path is 0.60 $\Omega$. The mains voltage is 220 V. Find the voltage between the case and the ground before the fuse blows.',
    r'$V=220\times\dfrac{0.60}{0.40+0.60}$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vc),
    r'$V=220\times\dfrac{0.60}{0.40+0.60}$ \quad 1M\\$=%s$ V \quad 1A' % sf(Vc)))

# ES8 中
Rk = 15e3; I = V / Rk
Q.append(S(2, E, 2, 3,
    r'一部已接地的抽濕機內絕緣層受潮，火線與外殼之間的電阻降至 15 k$\Omega$，電流經外殼和地線漏到大地。電路的漏電斷路器在電流相差超過 30 mA 時切斷電路。市電電壓是 220 V。求漏電電流，並判斷漏電斷路器會否切斷電路。',
    r'The insulation inside an earthed dehumidifier becomes damp, so the resistance between the live wire and the case drops to 15 k$\Omega$ and current leaks through the case and the earth wire to the ground. The RCCB of the circuit cuts off the supply when the currents differ by more than 30 mA. The mains voltage is 220 V. Find the leakage current and decide whether the RCCB cuts off the supply.',
    r'$I=\dfrac{220}{15\times10^{3}}=%s$ mA \quad 1A\\小於 30 mA，漏電斷路器不會切斷電路。 \quad 1' % sf(I * 1e3),
    r'$I=\dfrac{220}{15\times10^{3}}=%s$ mA \quad 1A\\This is less than 30 mA, so the RCCB does not cut off the supply. \quad 1' % sf(I * 1e3)))

# ES9 中
Rb9, t9 = 2.2e3, 0.030
I9 = V / Rb9; Q9 = I9 * t9
Q.append(S(2, E, 2, 3,
    r'一個站在地上的人碰到 220 V 市電的火線，他由手到腳的電阻是 2.2 k$\Omega$。電路的漏電斷路器在 0.030 s 內切斷電路。求流經他的電流，以及在這段時間內流經他身體的電荷。',
    r'A person standing on the ground touches the live wire of the 220 V mains. The resistance from his hand to his feet is 2.2 k$\Omega$. The RCCB of the circuit cuts off the supply within 0.030 s. Find the current through him and the charge that flows through his body during this time.',
    r'$I=\dfrac{220}{2.2\times10^{3}}=%s$ A \quad 1A\\$Q=It=%s\times0.030=%s$ C \quad 1A' % (sf(I9), sf(I9), r'%s\times10^{-3}' % sf(Q9 * 1e3, 2)),
    r'$I=\dfrac{220}{2.2\times10^{3}}=%s$ A \quad 1A\\$Q=It=%s\times0.030=%s$ C \quad 1A' % (sf(I9), sf(I9), r'%s\times10^{-3}' % sf(Q9 * 1e3, 2))))

# ES10 中
RL10, RE10, t10 = 0.25, 0.30, 0.020
I10s = V / (RL10 + RE10); H10 = I10s ** 2 * RE10 * t10
Q.append(S(2, E, 3, 4,
    r'一部已接地的電暖爐內的火線碰到外殼。火線通路的電阻是 0.25 $\Omega$，地線通路的電阻是 0.30 $\Omega$，市電電壓是 220 V。保險絲在 0.020 s 後燒斷。求故障電流，以及在這段時間內地線通路產生的熱。',
    r'In an earthed electric heater, the live wire touches the case. The resistance of the live path is 0.25 $\Omega$ and that of the earth path is 0.30 $\Omega$. The mains voltage is 220 V. The fuse blows after 0.020 s. Find the fault current and the heat produced in the earth path during this time.',
    r'$I=\dfrac{220}{0.25+0.30}=%s$ A \quad 1A\\$E=I^2Rt=%s^2\times0.30\times0.020$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I10s), sf(I10s), sf(H10)),
    r'$I=\dfrac{220}{0.25+0.30}=%s$ A \quad 1A\\$E=I^2Rt=%s^2\times0.30\times0.020$ \quad 1M\\$=%s$ J \quad 1A' % (sf(I10s), sf(I10s), sf(H10))))

# ES11 中
Ic11, r11, d11, Rbird = 120.0, 3.0e-4, 0.050, 2.0e3
Rseg = r11 * d11; Vf = Ic11 * Rseg; Ibird = Vf / Rbird
Q.append(S(2, E, 3, 4,
    r'一條沒有絕緣層的架空火線載有 120 A 的電流，每米的電阻是 $3.0\times10^{-4}$ $\Omega$。一隻雀鳥雙腳站在這條電線上，兩腳相距 5.0 cm，雀鳥身體的電阻約為 2.0 k$\Omega$。求雀鳥兩腳之間的電壓及流經雀鳥的電流，並據此解釋雀鳥為何不會觸電。',
    r'An uninsulated overhead live wire carries a current of 120 A and has a resistance of $3.0\times10^{-4}$ $\Omega$ per metre. A bird stands with both feet on the wire, with its feet 5.0 cm apart. The resistance of the bird’s body is about 2.0 k$\Omega$. Find the voltage between the bird’s feet and the current through the bird, and hence explain why the bird does not get an electric shock.',
    r'$V=IR=120\times(3.0\times10^{-4}\times0.050)=%s$ V \quad 1A\\$I=\dfrac{%s}{2.0\times10^{3}}=%s$ A \quad 1A\\兩腳之間的電壓極小，流經雀鳥的電流極小，所以不會觸電。 \quad 1' % (r'%s\times10^{-3}' % sf(Vf * 1e3, 2), r'%s\times10^{-3}' % sf(Vf * 1e3, 2), r'%s\times10^{-7}' % sf(Ibird * 1e7, 2)),
    r'$V=IR=120\times(3.0\times10^{-4}\times0.050)=%s$ V \quad 1A\\$I=\dfrac{%s}{2.0\times10^{3}}=%s$ A \quad 1A\\The voltage between its feet is tiny, so the current through the bird is tiny and it gets no shock. \quad 1' % (r'%s\times10^{-3}' % sf(Vf * 1e3, 2), r'%s\times10^{-3}' % sf(Vf * 1e3, 2), r'%s\times10^{-7}' % sf(Ibird * 1e7, 2))))

# ES12 難
Rb, Imax = 1.6e3, 0.50e-3
Rt = V / Imax; Rs = Rt - Rb
Q.append(S(3, E, 3, 4,
    r'一名電工由手到腳的電阻是 1.6 k$\Omega$。他要確保即使不小心碰到 220 V 市電的火線，流經身體的電流也不超過 0.50 mA。他所穿的鞋最少要有多大的電阻？',
    r'The resistance of an electrician from hand to feet is 1.6 k$\Omega$. He wants to make sure that, even if he accidentally touches the live wire of the 220 V mains, the current through his body does not exceed 0.50 mA. What is the minimum resistance of the shoes he wears?',
    r'總電阻 $=\dfrac{220}{0.50\times10^{-3}}=%s\times10^{5}$ $\Omega$ \quad 1M\\鞋與身體串聯：$R_\text{鞋}=%s\times10^{5}-1.6\times10^{3}$ \quad 1M\\$=%s\times10^{5}$ $\Omega$（%s k$\Omega$） \quad 1A' % (sf(Rt / 1e5), sf(Rt / 1e5), sf(Rs / 1e5), sf(Rs / 1e3)),
    r'Total resistance $=\dfrac{220}{0.50\times10^{-3}}=%s\times10^{5}$ $\Omega$ \quad 1M\\Shoes and body in series: $R_\text{shoes}=%s\times10^{5}-1.6\times10^{3}$ \quad 1M\\$=%s\times10^{5}$ $\Omega$ (%s k$\Omega$) \quad 1A' % (sf(Rt / 1e5), sf(Rt / 1e5), sf(Rs / 1e5), sf(Rs / 1e3))))

# ES13 難
RL, RE_, Rb = 0.20, 0.60, 1.5e3
Vc = V * RE_ / (RL + RE_); Ib = Vc / Rb
Q.append(S(3, E, 3, 4,
    r'一部已接地的電熱水壺內的火線碰到外殼，一個站在地上的人此時正觸摸外殼。火線通路的電阻是 0.20 $\Omega$，地線通路的電阻是 0.60 $\Omega$，這人由手到腳的電阻是 1.5 k$\Omega$，市電電壓是 220 V。求保險絲燒斷前流經這人的電流。（流經人體的電流遠小於流經地線的電流，可忽略它對外殼電壓的影響。）',
    r'In an earthed electric kettle, the live wire touches the case while a person standing on the ground is touching the case. The resistance of the live path is 0.20 $\Omega$, that of the earth path is 0.60 $\Omega$, and the resistance of the person from hand to feet is 1.5 k$\Omega$. The mains voltage is 220 V. Find the current through the person before the fuse blows. (The current through the body is far smaller than that in the earth wire, so its effect on the voltage of the case can be neglected.)',
    r'外殼與大地之間的電壓 $=220\times\dfrac{0.60}{0.20+0.60}=%s$ V \quad 1M\\人體與地線通路並聯：$I=\dfrac{%s}{1.5\times10^{3}}$ \quad 1M\\$=%s$ A（%s mA） \quad 1A' % (sf(Vc), sf(Vc), sf(Ib), sf(Ib * 1e3)),
    r'Voltage between case and ground $=220\times\dfrac{0.60}{0.20+0.60}=%s$ V \quad 1M\\The body is in parallel with the earth path: $I=\dfrac{%s}{1.5\times10^{3}}$ \quad 1M\\$=%s$ A (%s mA) \quad 1A' % (sf(Vc), sf(Vc), sf(Ib), sf(Ib * 1e3))))

# FS1 易
Pp = 280; I = Pp / V
Q.append(S(1, F, 2, 3,
    r'一部抽油煙機的額定值為「220 V, 280 W」。求它的正常工作電流，並從 3 A、5 A 和 13 A 中選出最適合的保險絲。',
    r'A cooker hood is rated ‘220 V, 280 W’. Find its normal working current and choose the most suitable fuse from 3 A, 5 A and 13 A.',
    r'$I=\dfrac{280}{220}=%s$ A \quad 1A\\選 3 A（略大於工作電流）。 \quad 1' % sf(I),
    r'$I=\dfrac{280}{220}=%s$ A \quad 1A\\Choose 3 A (slightly above the working current). \quad 1' % sf(I)))
assert fuse_for(I, (3, 5, 13)) == 3

# FS2 易
Q.append(S(1, F, 2, 3,
    r'一個 220 V 插座電路的插頭裝有 3 A 保險絲。接在這插頭上的電器的總功率最多可以是多少，保險絲才不會燒斷？',
    r'A plug on a 220 V circuit is fitted with a 3 A fuse. What is the maximum total power of the appliances connected through this plug without blowing the fuse?',
    r'$P=VI=220\times3$ \quad 1M\\$=%d$ W \quad 1A' % (V * 3),
    r'$P=VI=220\times3$ \quad 1M\\$=%d$ W \quad 1A' % (V * 3)))

# FS3 中
n = math.floor(V * 3 / 18)
Q.append(S(2, F, 2, 3,
    r'一條 220 V 電路裝有 3 A 保險絲。電路上並聯了多盞 18 W 的 LED 燈。最多可同時開啟多少盞燈而保險絲不會燒斷？',
    r'A 220 V circuit has a 3 A fuse. A number of 18 W LED lamps are connected in parallel on the circuit. At most how many lamps can be on at the same time without blowing the fuse?',
    r'$N=\dfrac{220\times3}{18}=%s$ \quad 1M\\最多 %d 盞 \quad 1A' % (sf(V * 3 / 18), n),
    r'$N=\dfrac{220\times3}{18}=%s$ \quad 1M\\At most %d lamps \quad 1A' % (sf(V * 3 / 18), n)))

# FS4 中
It = (3500 + 2800) / V
Q.append(S(2, F, 2, 3,
    r'一條廚房專用電路接 220 V 市電，由 32 A 斷路器保護。一部 3.5 kW 的焗爐和一個 2.8 kW 的電磁爐同時在這電路上使用。斷路器會否跳掣？試加以計算。',
    r'A dedicated kitchen circuit is connected to the 220 V mains and protected by a 32 A circuit breaker. A 3.5 kW oven and a 2.8 kW induction cooker are used on this circuit at the same time. Does the breaker trip? Show your calculation.',
    r'$I=\dfrac{3500+2800}{220}=%s$ A \quad 1M\\小於 32 A，斷路器不會跳掣。 \quad 1A' % sf(It),
    r'$I=\dfrac{3500+2800}{220}=%s$ A \quad 1M\\This is less than 32 A, so the breaker does not trip. \quad 1A' % sf(It)))

# FS5 中
Rfz, In5, Is5 = 0.010, 13.0, 300.0
P5a, P5b = In5 ** 2 * Rfz, Is5 ** 2 * Rfz
Q.append(S(2, F, 2, 3,
    r'一條 13 A 保險絲的電阻是 0.010 $\Omega$。分別求電流為 13 A 時及短路電流為 300 A 時，保險絲產生熱的功率。',
    r'A 13 A fuse has a resistance of 0.010 $\Omega$. Find the power of the heat produced in the fuse when the current is 13 A and when a short-circuit current of 300 A flows.',
    r'13 A：$P=I^2R=13^2\times0.010=%s$ W \quad 1A\\300 A：$P=300^2\times0.010=%s$ W（功率大很多，保險絲迅速熔斷） \quad 1A' % (sf(P5a), sf(P5b)),
    r'13 A: $P=I^2R=13^2\times0.010=%s$ W \quad 1A\\300 A: $P=300^2\times0.010=%s$ W (far larger, so the fuse melts quickly) \quad 1A' % (sf(P5a), sf(P5b))))

# FS6 難
R1, R2 = 32.0, 12.0
I1, I2 = V / R1, V / R2
f = fuse_for(I1, (3, 5, 10, 13))
assert f == 10
Q.append(S(3, F, 3, 4,
    r'一部電暖爐的發熱元件電阻是 32 $\Omega$，接 220 V 市電。(i) 從 3 A、5 A、10 A 和 13 A 中選出最適合的保險絲。(ii) 後來發熱元件部分短路，電阻降至 12 $\Omega$，所選的保險絲會否燒斷？',
    r'The heating element of an electric heater has a resistance of 32 $\Omega$ and is connected to the 220 V mains. (i) Choose the most suitable fuse from 3 A, 5 A, 10 A and 13 A. (ii) Later the element is partly short-circuited and its resistance drops to 12 $\Omega$. Does the chosen fuse blow?',
    r'(i) $I=\dfrac{220}{32}=%s$ A，選 10 A。 \quad 1M+1A\\(ii) $I=\dfrac{220}{12}=%s$ A $>10$ A，保險絲燒斷。 \quad 1A' % (sf(I1), sf(I2)),
    r'(i) $I=\dfrac{220}{32}=%s$ A, so choose 10 A. \quad 1M+1A\\(ii) $I=\dfrac{220}{12}=%s$ A $>10$ A, so the fuse blows. \quad 1A' % (sf(I1), sf(I2))))

# FS7 難
Re = 96.8
I1, I2 = V / Re, 2 * V / Re
assert fuse_for(I2, (3, 5, 13)) == 5
Q.append(S(3, F, 3, 4,
    r'一部暖風機有兩條相同的發熱線，每條電阻是 96.8 $\Omega$。低溫時只接通一條，高溫時兩條並聯接通，接 220 V 市電。(i) 求高溫時的總電流。(ii) 從 3 A、5 A 和 13 A 中選出最適合的保險絲。(iii) 若錯誤地裝上 3 A 保險絲，哪一個設定仍可使用？',
    r'A fan heater has two identical heating wires, each of resistance 96.8 $\Omega$. On the low setting only one wire is connected; on the high setting both are connected in parallel to the 220 V mains. (i) Find the total current on the high setting. (ii) Choose the most suitable fuse from 3 A, 5 A and 13 A. (iii) If a 3 A fuse were wrongly fitted, which setting could still be used?',
    r'(i) 每條 $\dfrac{220}{96.8}=%s$ A，總電流 $=%s$ A \quad 1A\\(ii) 5 A \quad 1\\(iii) 低溫（%s A $<3$ A） \quad 1' % (sf(I1), sf(I2), sf(I1)),
    r'(i) Each wire: $\dfrac{220}{96.8}=%s$ A, total current $=%s$ A \quad 1A\\(ii) 5 A \quad 1\\(iii) The low setting (%s A $<3$ A) \quad 1' % (sf(I1), sf(I2), sf(I1))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({('earth', 'MC'): 33, ('earth', 'SQ'): 20, ('earth', 'S'): 13,
                             ('fuse', 'MC'): 17, ('fuse', 'SQ'): 10, ('fuse', 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh']
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
    dc = Counter(q['diff'] for q in Q)
    assert abs(dc[1] - 30) <= 3 and abs(dc[2] - 50) <= 4 and abs(dc[3] - 20) <= 3, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 3, ac
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    assert sqf >= 15, sqf
    return dc, ac


_DC, _AC = _selfcheck()
if __name__ == '__main__':
    print(len(Q), dict(_DC), dict(_AC))
