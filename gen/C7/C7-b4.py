# C7 聲音 新題（批次 C7-b4）：音調、響度與音品／可聽範圍與超聲波／噪音與聽覺保護
# MC 50、SQ 30、S 20
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random

TOPICS = {'char': {'zh': '音調、響度與音品', 'en': 'Pitch, loudness and quality'},
          'range': {'zh': '可聽範圍與超聲波', 'en': 'Audible range and ultrasound'},
          'noise': {'zh': '噪音與聽覺保護', 'en': 'Noise and hearing protection'}}
T = 'char'


def sf(x, n=3):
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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def ig(x):
    """整數（四捨五入）。"""
    from decimal import Decimal, ROUND_HALF_UP
    return str(int(Decimal(repr(float(x))).quantize(Decimal(1), rounding=ROUND_HALF_UP)))


V = r'm s$^{-1}$'

# ---------------- 圖 helper ----------------
def tz(b):
    return r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]' + b + r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def sine(A, P, ph=0.0):
    return lambda x: A * math.sin(2 * math.pi * x / P + ph)


def comp(A, P, harm):
    """harm=[(n, 相對振幅, 相位)]；峰值正規化為 A。"""
    def raw(x):
        return sum(a * math.sin(2 * math.pi * n * x / P + p) for n, a, p in harm)
    pk = max(abs(raw(P * i / 2000)) for i in range(2001))
    return lambda x: A * raw(x) / pk


def decay(A, P, tau):
    return lambda x: A * math.exp(-x / tau) * math.sin(2 * math.pi * x / P)


def noisef(A, seed):
    rnd = random.Random(seed)
    cs = [(rnd.uniform(0.3, 1.0), rnd.uniform(0.35, 4.0), rnd.uniform(0, 6.3)) for _ in range(9)]
    raw = lambda x: sum(a * math.sin(2 * math.pi * x / p + ph) for a, p, ph in cs)
    pk = max(abs(raw(10 * i / 2000)) for i in range(2001))
    return lambda x: A * raw(x) / pk


def pulses(lst, w=0.09, P=0.22):
    """lst=[(位置 div, 高度 div)]：短脈衝。"""
    return lambda x: sum(h * math.exp(-((x - x0) / w) ** 2) * math.cos(2 * math.pi * (x - x0) / P) for x0, h in lst)


def screen(traces, u=0.42, W=10, H=8, sx=0.0, sy=0.0, lab=None, N=700):
    """示波器屏幕（正方形格）。traces=[(函數, 線型)]，函數輸入 0–W 格，輸出 y 格。"""
    b = r'\begin{scope}[shift={(%.3f,%.3f)}]' % (sx, sy)
    b += r'\draw[gray!45,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, W * u, H * u)
    b += r'\draw[gray!80] (0,%.3f) -- (%.3f,%.3f);' % (H * u / 2, W * u, H * u / 2)
    b += r'\draw[thick] (0,0) rectangle (%.3f,%.3f);' % (W * u, H * u)
    for f, opt in traces:
        pts = []
        for i in range(N + 1):
            x = W * i / N
            y = max(-H / 2 + 0.05, min(H / 2 - 0.05, f(x)))
            pts.append('(%.3f,%.3f)' % (x * u, (y + H / 2) * u))
        b += r'\draw[%s] %s;' % (opt, ' -- '.join(pts))
    if lab:
        b += r'\node[below,align=center,inner sep=4pt] at (%.3f,0) {%s};' % (W * u / 2, lab)
    return b + r'\end{scope}'


def screens(items, u=0.42, gap=0.9, W=10, H=8):
    """items=[((中標籤, 英標籤), traces)] 並排。回傳 (fig_zh, fig_en)。"""
    out = []
    for i in range(2):
        b = ''
        for k, (lab, tr) in enumerate(items):
            b += screen(tr, u=u, W=W, H=H, sx=k * (W * u + gap), lab=(lab[i] if lab else None))
        out.append(tz(b))
    return tuple(out)


def one(tr, lab=None, u=0.42):
    return screens([(lab, tr)], u=u)


def table(rows, hw=2.6, cw=1.6, rh=0.62):
    """rows: [((中標題, 英標題), [值或(中,英)...]), ...]；第一行為表頭。"""
    out = []
    for i in range(2):
        ncol = len(rows[0][1]) + 1
        Wd = hw + (ncol - 1) * cw
        H = rh * len(rows)
        b = r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
        for r in range(1, len(rows)):
            b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
        for c in range(ncol - 1):
            x = hw + c * cw
            b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
        for r, (h, vals) in enumerate(rows):
            y = -(r + 0.5) * rh
            b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h[i])
            for c, v in enumerate(vals):
                vv = v[i] if isinstance(v, tuple) else v
                b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, vv)
        out.append(tz(b))
    return tuple(out)


def speaker(x, y, s=1.0):
    """揚聲器圖（側面，開口向右）。"""
    return (r'\draw[thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.15 * s, y - 0.2 * s, x + 0.1 * s, y + 0.2 * s) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.1 * s, y + 0.2 * s, x + 0.5 * s, y + 0.5 * s, x + 0.5 * s, y - 0.5 * s, x + 0.1 * s, y - 0.2 * s))


def mic(x, y):
    """咪高峰（頭向左）。"""
    return (r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.17);' % (x, y) +
            r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.17, y, x + 0.75, y))


def arcs(x, y, n=3, r0=0.25, dr=0.2, a=35):
    return ''.join(r'\draw (%.3f,%.3f) arc (%d:%d:%.3f);' % (x + (r0 + k * dr) * math.cos(math.radians(-a)), y + (r0 + k * dr) * math.sin(math.radians(-a)), -a, a, r0 + k * dr) for k in range(n))


# ---------------- 題目 helper ----------------
Q = []
CHECK = []


def _fig(d, fig):
    if fig:
        if isinstance(fig, tuple): d['fig_zh'], d['fig_en'] = fig
        else: d['fig'] = fig


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, fig=None):
    k = 'ABCD'.index(letter)
    o = list(wrong); o.insert(k, correct)
    assert len(o) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(x, tuple) for x in o):
        d['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in o]
        d['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in o]
        c = correct if isinstance(correct, tuple) else (correct, correct)
        CHECK.append((d['opts_zh'], c[0], letter)); CHECK.append((d['opts_en'], c[1], letter))
    else:
        d['opts'] = o
        CHECK.append((o, correct, letter))
    _fig(d, fig)
    Q.append(d)


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
def st(k): return STM[k]


def sq(diff, zh, en, parts, fig=None, after=None):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    _fig(d, fig)
    if after: d['zh_after'], d['en_after'] = after
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, fig=None):
    p = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    _fig(p, fig)
    return p


def s(diff, marks, lines, zh, en, az, ae, fig=None):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    _fig(d, fig)
    Q.append(d)


# =====================================================================
# 課題一：音調、響度與音品（MC 17、SQ 10、S 7）
# =====================================================================
T = 'char'

# C-M1 易：響度與振幅（三角鐵）
mc(1, r'一名樂手用金屬棒敲擊同一個三角鐵，越敲越大力，聲音越來越響。這聲波的哪一個量增加了？',
   r'A musician strikes the same triangle with a metal rod harder and harder, so the sound becomes louder and louder. Which quantity of the sound wave increases?',
   ('振幅', 'amplitude'),
   [('頻率', 'frequency'), ('波速', 'wave speed'), ('波長', 'wavelength')], 'B',
   r'響度由振幅決定，敲得越大力，三角鐵振動的振幅越大，聲波振幅越大。頻率決定音調；波速由介質決定；敲擊力度不會改變頻率，所以波長也不變。',
   r'Loudness depends on amplitude. Striking harder makes the triangle vibrate with a larger amplitude. Frequency decides pitch; wave speed depends on the medium; the frequency (and hence wavelength) does not change with the force of striking.')

# C-M2 易：哨子音調高
mc(1, r'裁判的哨子發出的聲音比大鼓的聲音音調高得多。與大鼓的聲音相比，哨子的聲音有較高的',
   r'The sound of a referee’s whistle has a much higher pitch than that of a bass drum. Compared with the sound of the drum, the sound of the whistle has a higher',
   ('頻率。', 'frequency.'),
   [('振幅。', 'amplitude.'), ('波速。', 'speed.'), ('波長。', 'wavelength.')], 'A',
   r'音調由頻率決定，音調越高頻率越高。在同一空氣中波速相同，頻率較高的聲音波長較短，所以 D 錯；振幅只影響響度。',
   r'Pitch is decided by frequency: a higher pitch means a higher frequency. In the same air the speed is the same, so the higher-frequency sound has a shorter wavelength (D is wrong). Amplitude only affects loudness.')

# C-M3 中：歌手唱高音 → v、f、λ 的變化
mc(2, r'一名歌手由一個低音轉唱一個高音，響度不變。在同一房間的空氣中，與低音的聲波相比，高音的聲波的速率、頻率和波長有甚麼改變？',
   r'A singer changes from a low note to a high note at the same loudness. In the air of the same room, how do the speed, frequency and wavelength of the high note compare with those of the low note?',
   ('速率不變，頻率增加，波長減少', 'speed unchanged, frequency higher, wavelength shorter'),
   [('速率增加，頻率增加，波長不變', 'speed higher, frequency higher, wavelength unchanged'),
    ('速率不變，頻率增加，波長增加', 'speed unchanged, frequency higher, wavelength longer'),
    ('速率不變，頻率不變，波長減少', 'speed unchanged, frequency unchanged, wavelength shorter')], 'C',
   r'聲速只由介質（空氣）決定，不變。高音頻率較高，由 $v=f\lambda$，$v$ 不變時 $f$ 增加則 $\lambda$ 減少。A：誤以為頻率高的聲音走得快；B：把 $f$ 與 $\lambda$ 當作正比；D：音調高即頻率高。',
   r'The speed of sound is set by the medium (air), so it is unchanged. The high note has a higher frequency; by $v=f\lambda$ with $v$ constant, $\lambda$ becomes shorter. A: wrongly thinks higher-frequency sound travels faster; B: treats $f$ and $\lambda$ as proportional; D: a higher pitch means a higher frequency.')

# C-M4 易：女聲波長
fw, vv = 240, 340
lw = vv / fw
mc(1, r'一名女士說話時聲音的主要頻率約為 240 Hz。空氣中的聲速為 340 %s。這聲音在空氣中的波長約是多少？' % V,
   r'The main frequency of a woman’s voice is about 240 Hz. The speed of sound in air is 340 %s. What is the wavelength of this sound in air?' % V,
   '%s m' % sf(lw), ['%s m' % sf(fw / vv), '%s m' % sf(lw * 2), '$%s$ m' % sci(vv * fw)], 'D',
   r'$\lambda=\dfrac{v}{f}=\dfrac{340}{240}=%s$ m。A：把 $f$ 除以 $v$；B：多乘了 2（與回聲的來回路程混淆）；C：把 $v$ 乘以 $f$。' % sf(lw),
   r'$\lambda=\dfrac{v}{f}=\dfrac{340}{240}=%s$ m. A: $f$ divided by $v$; B: wrongly doubled (confused with the to-and-fro path of echoes); C: $v$ multiplied by $f$.' % sf(lw))

# C-M5 易：牧童笛與小號（判斷題）
mc(1, r'一支牧童笛和一支小號以相同的響度吹奏同一個音符，兩個聲音用同一個咪高峰（與聲源距離相同）及相同設定顯示在示波器上。假設響度相同的聲音在示波器上的振幅相同。下列有關兩條跡線的敘述，哪些正確？\\(1) 兩條跡線一個完整波所佔的格數相同。\\(2) 兩條跡線的波形相同。\\(3) 兩條跡線的振幅大致相同。',
   r'A recorder and a trumpet play the same note at the same loudness. The two sounds are displayed on a CRO with the same microphone (at the same distance from the source) and the same settings. Assume that equally loud sounds give the same amplitude on the CRO. Which of the following statements about the two traces are correct?\\(1) One complete wave occupies the same number of divisions in both traces.\\(2) The two traces have the same waveform.\\(3) The two traces have about the same amplitude.',
   st('13'), [st('12'), st('23'), st('123')], 'B',
   r'同一個音符頻率相同，所以周期（每個完整波的格數）相同 (1)；響度相同即振幅大致相同 (3)。不同樂器的音品不同，波形不同，所以 (2) 錯。',
   r'The same note has the same frequency, so the period (divisions per wave) is the same (1). The same loudness means about the same amplitude (3). Different instruments have different quality, i.e. different waveforms, so (2) is wrong.')

# C-M6 中：撥結他弦，聲音漸弱（附圖）
f6 = screens([(('時基：2 ms/div', 'time base: 2 ms/div'), [(decay(3.4, 2.5, 4.2), 'thick')])])
mc(2, r'一名學生撥動一條結他弦一次，咪高峰把聲音輸入示波器，屏幕上的跡線如下圖所示。由跡線可知，在這段時間內弦線的聲音',
   r'A student plucks a guitar string once. A microphone feeds the sound to a CRO and the trace on the screen is shown below. From the trace, during this time the sound of the string',
   ('音調不變，響度減小。', 'keeps the same pitch and becomes softer.'),
   [('音調降低，響度減小。', 'becomes lower in pitch and softer.'),
    ('音調不變，響度不變。', 'keeps the same pitch and the same loudness.'),
    ('音調升高，響度不變。', 'becomes higher in pitch and keeps the same loudness.')], 'A',
   r'跡線中每個完整波都佔 2.5 格，周期不變，所以頻率及音調不變；振幅逐漸減小，所以響度減小。B：振幅減小不代表頻率改變。',
   r'Each complete wave occupies 2.5 divisions throughout, so the period, frequency and pitch are unchanged; the amplitude decreases, so the sound becomes softer. B: a smaller amplitude does not mean a change in frequency.', fig=f6)

# C-M7 中：改變弦線音調（判斷題）
mc(2, r'一名學生想令小提琴的一條弦發出音調較高的聲音。下列哪些做法可以達到目的？\\(1) 用手指按住弦線，縮短弦線振動部分的長度。\\(2) 扭緊弦軸，增加弦線的張力。\\(3) 用弓較大力地拉弦線。',
   r'A student wants a string of a violin to produce a sound of higher pitch. Which of the following methods can achieve this?\\(1) Pressing the string with a finger to shorten the vibrating length.\\(2) Tightening the peg to increase the tension of the string.\\(3) Bowing the string harder.',
   st('12'), [st('1'), st('13'), st('123')], 'C',
   r'弦線的基頻 $f=\dfrac{v}{2L}$：縮短 $L$ 令 $f$ 增加 (1)；增加張力令弦上的波速 $v$ 增加，$f$ 增加 (2)。較大力拉弦只會增加振幅，令聲音較響，音調不變 (3)。',
   r'The fundamental frequency of a string is $f=\dfrac{v}{2L}$: a shorter $L$ raises $f$ (1); a greater tension raises the wave speed $v$ on the string, so $f$ rises (2). Bowing harder only increases the amplitude, making the sound louder with the same pitch (3).')

# C-M8 中：由示波器求頻率並與 440 Hz 比較
tb8, dv8 = 0.5e-3, 4
f8 = 1 / (tb8 * dv8)
mc(2, r'一個樂音在示波器上一個完整波佔 4 格，時基設定為 0.5 ms/div。與頻率為 440 Hz 的標準音相比，這個樂音的頻率及音調是',
   r'One complete wave of a musical note occupies 4 divisions on a CRO, with the time base set at 0.5 ms/div. Compared with a standard note of 440 Hz, the frequency and pitch of this note are',
   ('%s Hz，音調較高。' % ig(f8), '%s Hz, higher in pitch.' % ig(f8)),
   [('%s Hz，音調較高。' % ig(1 / tb8), '%s Hz, higher in pitch.' % ig(1 / tb8)),
    ('%s Hz，音調較低。' % ig(f8), '%s Hz, lower in pitch.' % ig(f8)),
    ('%s Hz，音調較低。' % ig(1 / (dv8 * 2 * tb8)), '%s Hz, lower in pitch.' % ig(1 / (dv8 * 2 * tb8)))], 'D',
   r'周期 $T=4\times0.5=2.0$ ms，$f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz，比 440 Hz 高，所以音調較高。A：只用一格的時間計算；B：頻率較高即音調較高；C：把周期誤算成 4.0 ms。' % ig(f8),
   r'Period $T=4\times0.5=2.0$ ms, $f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz, which is higher than 440 Hz, so the pitch is higher. A: uses the time of one division only; B: a higher frequency means a higher pitch; C: the period is wrongly taken as 4.0 ms.' % ig(f8))

# C-M9 易：300 Hz 與 450 Hz 的波長比
mc(1, r'在同一空氣中，音叉 X 發出 300 Hz 的聲音，音叉 Y 發出 450 Hz 的聲音。X 的聲波的波長與 Y 的聲波的波長之比 $\lambda_X:\lambda_Y$ 是多少？',
   r'In the same air, tuning fork X produces a 300 Hz sound and tuning fork Y produces a 450 Hz sound. What is the ratio of the wavelengths $\lambda_X:\lambda_Y$?',
   '3 : 2', ['2 : 3', '1 : 1', '9 : 4'], 'A',
   r'波速相同，$\lambda\propto\dfrac{1}{f}$，$\lambda_X:\lambda_Y=450:300=3:2$。B：把 $\lambda$ 當作與 $f$ 成正比；C：以為波長只由介質決定；D：把比例平方。',
   r'The speed is the same, so $\lambda\propto\dfrac{1}{f}$ and $\lambda_X:\lambda_Y=450:300=3:2$. B: treats $\lambda$ as proportional to $f$; C: thinks the wavelength depends only on the medium; D: squares the ratio.')

# C-M10 中：調高擴音器音量（判斷題）
mc(2, r'一部擴音器播放一個固定的音符。把擴音器的音量調高後，在同一位置聽到的聲音有甚麼改變？\\(1) 聲波的振幅增加。\\(2) 聲波的波長增加。\\(3) 聲波的音品改變。',
   r'An amplifier plays a steady note. The volume of the amplifier is then turned up. What changes in the sound heard at the same position?\\(1) The amplitude of the sound wave increases.\\(2) The wavelength of the sound wave increases.\\(3) The quality of the sound changes.',
   st('1'), [st('2'), st('12'), st('13')], 'B',
   r'調高音量只令振幅增加 (1)，聲音較響。頻率不變，波速不變，所以波長不變 (2) 錯；波形的形狀不變，音品不變 (3) 錯。',
   r'Turning up the volume only increases the amplitude (1), so the sound is louder. The frequency and speed are unchanged, so the wavelength is unchanged ((2) wrong); the shape of the waveform is unchanged, so the quality is unchanged ((3) wrong).')

# C-M11 難：不同設定的三個樂音（附表）
notes = [('P', 1.0, 4, 2, 3), ('Q', 0.5, 5, 5, 1), ('R', 0.2, 8, 1, 4)]
fr = {n: 1 / (tb * 1e-3 * dv) for n, tb, dv, yg, h in notes}
am = {n: yg * h for n, tb, dv, yg, h in notes}
assert max(fr, key=fr.get) == 'R' and max(am, key=am.get) == 'P'
t11 = table([(('樂音', 'note'), ['P', 'Q', 'R']),
             (('時基 / ms div$^{-1}$', 'time base / ms div$^{-1}$'), ['1.0', '0.5', '0.2']),
             (('一個完整波的格數', 'divisions per wave'), ['4', '5', '8']),
             (('Y 增益 / mV div$^{-1}$', 'Y-gain / mV div$^{-1}$'), ['2', '5', '1']),
             (('波峰高度（格）', 'peak height (div)'), ['3', '1', '4'])], hw=4.4, cw=1.3)
mc(3, r'同一個咪高峰放在同一位置，先後接收三個樂音 P、Q 和 R，並以不同的示波器設定顯示。下表列出設定及跡線的讀數。哪一個樂音的音調最高？哪一個最響？',
   r'The same microphone at the same position picks up three notes P, Q and R in turn, which are displayed on a CRO with different settings. The settings and readings of the traces are listed below. Which note has the highest pitch, and which is the loudest?',
   ('音調最高：R；最響：P', 'highest pitch: R; loudest: P'),
   [('音調最高：P；最響：R', 'highest pitch: P; loudest: R'),
    ('音調最高：R；最響：R', 'highest pitch: R; loudest: R'),
    ('音調最高：Q；最響：P', 'highest pitch: Q; loudest: P')], 'D',
   r'頻率：P $=\dfrac{1}{4\times1.0\text{ ms}}=%s$ Hz，Q $=\dfrac{1}{5\times0.5\text{ ms}}=%s$ Hz，R $=\dfrac{1}{8\times0.2\text{ ms}}=%s$ Hz，R 音調最高。振幅：P $=3\times2=6$ mV，Q $=1\times5=5$ mV，R $=4\times1=4$ mV，P 最響。A：只比較格數（格數少當作頻率高、格數多當作振幅大），沒有乘上設定。' % (ig(fr['P']), ig(fr['Q']), ig(fr['R'])),
   r'Frequencies: P $=\dfrac{1}{4\times1.0\text{ ms}}=%s$ Hz, Q $=\dfrac{1}{5\times0.5\text{ ms}}=%s$ Hz, R $=\dfrac{1}{8\times0.2\text{ ms}}=%s$ Hz, so R has the highest pitch. Amplitudes: P $=3\times2=6$ mV, Q $=1\times5=5$ mV, R $=4\times1=4$ mV, so P is the loudest. A: compares numbers of divisions only without using the settings.' % (ig(fr['P']), ig(fr['Q']), ig(fr['R'])),
   fig=t11)

# C-M12 易：只有波形不同
mc(1, r'兩個聲音的頻率相同、振幅相同，但波形不同。假設振幅相同的聲音響度相同。人耳聽到兩個聲音有甚麼分別？',
   r'Two sounds have the same frequency and the same amplitude but different waveforms. Assume that sounds of the same amplitude are equally loud. How do the two sounds differ to the human ear?',
   ('只有音品不同', 'in quality only'),
   [('只有音調不同', 'in pitch only'), ('只有響度不同', 'in loudness only'), ('音調和音品都不同', 'in both pitch and quality')], 'C',
   r'音調由頻率決定、響度由振幅決定，兩者都相同；波形不同即音品不同。',
   r'Pitch is decided by frequency and loudness by amplitude, which are both the same. A different waveform means a different quality.')

# C-M13 難：複雜波形的頻率（附圖）
f13 = screens([(('時基：0.25 ms/div', 'time base: 0.25 ms/div'), [(comp(3.2, 4, [(1, 1, 0), (4, 0.45, 0.6)]), 'thick')])])
F13 = 1 / (4 * 0.25e-3)
mc(3, r'一支單簧管發出一個樂音，示波器上的跡線如下圖所示，時基設定為 0.25 ms/div。這個樂音的頻率是多少？',
   r'A clarinet plays a note and the trace on a CRO is shown below. The time base is set at 0.25 ms/div. What is the frequency of the note?',
   '%s Hz' % ig(F13), ['%s Hz' % ig(4 * F13), '%s Hz' % ig(F13 / 4), '%s Hz' % ig(2 * F13)], 'A',
   r'跡線每 4 格重複一次，周期 $T=4\times0.25=1.0$ ms，$f=%s$ Hz。B：把一個周期內的小波峰當作完整波；C：誤把 4 格當作 4 ms；D：只量了半個周期。' % ig(F13),
   r'The trace repeats every 4 divisions, so $T=4\times0.25=1.0$ ms and $f=%s$ Hz. B: the small peaks within one cycle are counted as complete waves; C: 4 divisions taken as 4 ms; D: only half a period is measured.' % ig(F13),
   fig=f13)

# C-M14 難：改設定後的判斷（判斷題）
mc(3, r'一個樂音在示波器上一個完整波佔 4 格，時基為 0.2 ms/div，Y 增益為 1 mV/div。一名學生把時基改為 0.5 ms/div，Y 增益改為 2 mV/div，樂音不變。下列哪些敘述正確？\\(1) 樂音的音調不變。\\(2) 現在一個完整波佔 1.6 格。\\(3) 跡線的高度減半。',
   r'One complete wave of a note occupies 4 divisions on a CRO, with time base 0.2 ms/div and Y-gain 1 mV/div. A student changes the time base to 0.5 ms/div and the Y-gain to 2 mV/div; the note is unchanged. Which statements are correct?\\(1) The pitch of the note is unchanged.\\(2) One complete wave now occupies 1.6 divisions.\\(3) The height of the trace is halved.',
   st('123'), [st('12'), st('13'), st('23')], 'C',
   r'改設定不會改變聲音本身，音調不變 (1)。周期 $=4\times0.2=0.8$ ms，新格數 $=\dfrac{0.8}{0.5}=1.6$ 格 (2)。Y 增益加倍，跡線高度減半 (3)。三項都正確。',
   r'Changing the settings does not change the sound, so the pitch is unchanged (1). Period $=4\times0.2=0.8$ ms, new number of divisions $=\dfrac{0.8}{0.5}=1.6$ (2). Doubling the Y-gain halves the height of the trace (3). All are correct.')

# C-M15 中：音調升高、響度減小
mc(2, r'一名學生對著接到示波器的咪高峰哼一個音，哼的時候音調慢慢升高，聲音慢慢變輕。示波器的設定不變。屏幕上的跡線會怎樣改變？',
   r'A student hums into a microphone connected to a CRO. While humming, the pitch rises gradually and the sound becomes gradually softer. The CRO settings are unchanged. How does the trace on the screen change?',
   ('完整波的數目增加，跡線的高度減小', 'more complete waves are shown and the trace becomes shorter'),
   [('完整波的數目減少，跡線的高度減小', 'fewer complete waves are shown and the trace becomes shorter'),
    ('完整波的數目增加，跡線的高度增加', 'more complete waves are shown and the trace becomes taller'),
    ('完整波的數目不變，跡線的高度減小', 'the number of complete waves is unchanged and the trace becomes shorter')], 'B',
   r'音調升高 → 頻率增加 → 周期縮短，屏幕上的完整波數目增加；聲音變輕 → 振幅減小 → 跡線高度減小。A：頻率增加時周期變短，波數增加而不是減少。',
   r'A rising pitch means a higher frequency and a shorter period, so more complete waves appear; a softer sound means a smaller amplitude, so the trace becomes shorter. A: a higher frequency gives more waves, not fewer.')

# C-M16 中：兩條跡線比較（附圖）
f16 = screens([(('X', 'X'), [(sine(1.6, 4.0), 'thick')]), (('Y', 'Y'), [(sine(3.0, 2.5), 'thick')])])
fY = 1 / (2.5e-3)
mc(2, r'兩個樂音 X 和 Y 先後用相同的示波器設定顯示，跡線如下圖所示，時基為 1 ms/div。下列哪一項正確？',
   r'Two notes X and Y are displayed in turn on a CRO with the same settings, as shown below. The time base is 1 ms/div. Which of the following is correct?',
   ('Y 的音調較高，Y 的頻率是 %s Hz' % ig(fY), 'Y has the higher pitch and its frequency is %s Hz' % ig(fY)),
   [('X 的音調較高，X 的頻率是 %s Hz' % ig(1 / 4e-3), 'X has the higher pitch and its frequency is %s Hz' % ig(1 / 4e-3)),
    ('Y 的音調較高，Y 的頻率是 %s Hz' % ig(4 / 1e-3), 'Y has the higher pitch and its frequency is %s Hz' % ig(4 / 1e-3)),
    ('兩者音調相同，因為兩者都是正弦波', 'they have the same pitch as both are sine waves')], 'D',
   r'屏幕 10 格（10 ms）內，X 有 2.5 個完整波，Y 有 4 個完整波。Y 的周期 $=2.5$ ms，$f_Y=%s$ Hz，頻率較高，音調較高。A：X 的周期較長，頻率較低；B：把 10 格內的波數 4 直接除以 1 ms；C：波形相同只代表音品相同。' % ig(fY),
   r'In 10 divisions (10 ms), X shows 2.5 complete waves and Y shows 4. Y’s period is 2.5 ms, so $f_Y=%s$ Hz, the higher frequency and pitch. A: X has the longer period and lower frequency; B: the 4 waves are wrongly divided by 1 ms; C: the same waveform only means the same quality.' % ig(fY),
   fig=f16)

# C-M17 易：輕敲與重敲音叉
mc(1, r'一名學生先輕輕敲擊一支音叉，然後用較大的力再敲同一支音叉。與第一次相比，第二次在示波器上的跡線（設定不變）',
   r'A student strikes a tuning fork gently, then strikes the same fork harder. Compared with the first time, the second trace on a CRO (same settings)',
   ('較高，但一個完整波所佔的格數相同。', 'is taller, but one complete wave occupies the same number of divisions.'),
   [('較高，而且一個完整波所佔的格數較少。', 'is taller, and one complete wave occupies fewer divisions.'),
    ('高度相同，但一個完整波所佔的格數較少。', 'has the same height, but one complete wave occupies fewer divisions.'),
    ('較矮，但一個完整波所佔的格數相同。', 'is shorter, but one complete wave occupies the same number of divisions.')], 'A',
   r'同一支音叉的頻率固定，周期不變；用較大的力敲，振幅較大，跡線較高。B、C：敲擊力度不會改變頻率。',
   r'The frequency of the same fork is fixed, so the period is unchanged; striking harder gives a larger amplitude and a taller trace. B, C: the force of striking does not change the frequency.')

# ---------------- char SQ（10） ----------------
# C-SQ1 易：音叉、長笛、蜂鳴器
fx = sine(2.5, 2.5); fy = comp(2.8, 5.0, [(1, 1, 0), (2, 0.5, 0.4), (3, 0.3, 1.1)])
fz = lambda x: 1.6 if (x % 2.0) < 1.0 else -1.6  # 平直方波
fsq1 = screens([(('X', 'X'), [(fx, 'thick')]), (('Y', 'Y'), [(fy, 'thick')]), (('Z', 'Z'), [(fz, 'thick')])], u=0.32, gap=0.7)
fX1, fY1, fZ1 = 1 / (2.5 * 0.4e-3), 1 / (5.0 * 0.4e-3), 1 / (2.0 * 0.4e-3)
sq(1, r'一個音叉、一支長笛和一個蜂鳴器分別發出聲音，咪高峰把聲音輸入示波器。三條跡線 X、Y 和 Z 以相同設定顯示，如下圖所示，時基為 0.4 ms/div。其中 X 由音叉發出。',
   r'A tuning fork, a flute and a buzzer each produce a sound, which is fed to a CRO by a microphone. The three traces X, Y and Z are displayed with the same settings, as shown below. The time base is 0.4 ms/div. X is produced by the tuning fork.',
   [P(1, 2, r'由跡線的形狀，說明為何 X 最可能是由音叉發出的。', r'From the shape of the traces, explain why X is most likely produced by the tuning fork.',
      r'音叉發出純音，跡線是正弦波（形狀最簡單） \quad 1', r'A tuning fork gives a pure tone, so its trace is a (simple) sine wave \quad 1', '1'),
    P(2, 3, r'求 Y 的頻率。', r'Find the frequency of Y.',
      r'$T=5\times0.4=2.0$ ms \quad 1M\\$f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % ig(fY1),
      r'$T=5\times0.4=2.0$ ms \quad 1M\\$f=\dfrac{1}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % ig(fY1), '1M+1A'),
    P(1, 2, r'哪一個聲音的音調最高？', r'Which sound has the highest pitch?',
      r'Z（周期最短，只佔 2 格，頻率 %s Hz） \quad 1' % ig(fZ1), r'Z (shortest period, 2 divisions only, frequency %s Hz) \quad 1' % ig(fZ1), '1'),
    P(1, 2, r'哪一個聲音最輕？說明原因。', r'Which sound is the softest? Give a reason.',
      r'Z，因為跡線的振幅最小 \quad 1', r'Z, because its trace has the smallest amplitude \quad 1', '1')],
   fig=fsq1)

# C-SQ2 中：撥動結他弦（附圖）
fsq2 = one([(decay(3.4, 2.0, 5.0), 'thick')], ('時基：2 ms/div；Y 增益：5 mV/div', 'time base: 2 ms/div; Y-gain: 5 mV/div'))
sq(2, r'一名學生撥動結他的一條弦一次，放在結他旁的咪高峰把聲音輸入示波器，跡線如下圖所示。',
   r'A student plucks a guitar string once. A microphone beside the guitar feeds the sound to a CRO and the trace is shown below.',
   [P(2, 3, r'求這個聲音的頻率。', r'Find the frequency of this sound.',
      r'一個完整波佔 2 格，$T=2\times2=4$ ms \quad 1M\\$f=\dfrac{1}{4\times10^{-3}}=250$ Hz \quad 1A',
      r'One complete wave occupies 2 divisions, $T=2\times2=4$ ms \quad 1M\\$f=\dfrac{1}{4\times10^{-3}}=250$ Hz \quad 1A', '1M+1A'),
    P(2, 3, r'描述聲音的音調和響度在這段時間內如何改變，並用跡線解釋。', r'Describe how the pitch and loudness of the sound change during this time, and explain using the trace.',
      r'音調不變，因為每個完整波所佔的格數（周期）不變 \quad 1\\響度減小，因為振幅逐漸減小 \quad 1',
      r'The pitch is unchanged as each complete wave occupies the same number of divisions (same period) \quad 1\\The loudness decreases as the amplitude decreases gradually \quad 1', '1+1'),
    P(2, 3, r'該學生以較大的力再撥同一條弦，示波器設定不變。描述新跡線與原來跡線的分別。', r'The student plucks the same string harder. The CRO settings are unchanged. Describe how the new trace differs from the original one.',
      r'跡線較高（振幅較大） \quad 1\\一個完整波仍佔 2 格（周期不變） \quad 1',
      r'The trace is taller (larger amplitude) \quad 1\\One complete wave still occupies 2 divisions (same period) \quad 1', '1+1')],
   fig=fsq2)

# C-SQ3 中：實驗設計（附圖）
fsq3 = []
for i in range(2):
    b = r'\draw[thick] (0,0) rectangle (1.9,1.0); \node[align=center,font=\footnotesize] at (0.95,0.5) {%s};' % ('信號\\\\產生器', 'signal\\\\generator')[i]
    b += r'\draw (1.9,0.35) -- (2.6,0.35) -- (2.6,0.2); \draw (1.9,0.65) -- (2.8,0.65) -- (2.8,0.2);'
    b += speaker(2.75, -0.2, 0.9) + r'\node[below] at (2.9,-0.75) {%s};' % ('揚聲器', 'loudspeaker')[i]
    b += arcs(3.3, -0.2, 3, 0.2, 0.2, 30)
    b += mic(4.6, -0.2) + r'\node[below] at (4.75,-0.5) {%s};' % ('咪高峰', 'microphone')[i]
    b += r'\draw (5.35,-0.2) -- (5.9,-0.2) -- (5.9,0.3) -- (6.3,0.3);'
    b += r'\draw[thick] (6.3,-0.4) rectangle (8.5,1.2); \draw (6.5,-0.2) rectangle (8.3,1.0);'
    b += r'\draw[thick] plot[domain=0:1.8,samples=60] ({6.5+\x},{0.4+0.3*sin(4*\x*180/1.8*2)});'
    b += r'\node[below] at (7.4,-0.4) {%s};' % ('示波器', 'CRO')[i]
    fsq3.append(tz(b))
sq(2, r'一名學生用下圖的儀器研究聲音的音調與頻率的關係。信號產生器的頻率及輸出電壓都可以調校。',
   r'A student uses the apparatus shown below to study the relationship between the pitch and the frequency of a sound. Both the frequency and the output voltage of the signal generator can be adjusted.',
   [P(3, 5, r'描述實驗的步驟。', r'Describe the procedure of the experiment.',
      r'把信號產生器的頻率設定為某個值（例如 300 Hz），聆聽聲音並記下示波器上一個完整波所佔的格數 \quad 1\\保持輸出電壓（振幅）不變，逐步增加頻率 \quad 1\\每次比較聽到的音調及跡線的周期（由時基計算頻率） \quad 1',
      r'Set the generator to a certain frequency (e.g. 300 Hz), listen and note the number of divisions per complete wave on the CRO \quad 1\\Keep the output voltage (amplitude) unchanged and increase the frequency step by step \quad 1\\Each time compare the pitch heard with the period of the trace (find the frequency from the time base) \quad 1', '1+1+1'),
    P(1, 2, r'預期會觀察到甚麼結果？', r'What result is expected?',
      r'頻率越高，音調越高（跡線的完整波越密） \quad 1', r'The higher the frequency, the higher the pitch (the waves on the trace become closer together) \quad 1', '1'),
    P(1, 2, r'為何實驗中要保持輸出電壓不變？', r'Why should the output voltage be kept constant?',
      r'保持響度（振幅）不變，使音調的改變只由頻率造成（公平測試） \quad 1', r'To keep the loudness (amplitude) constant so that any change in pitch is due to frequency only (fair test) \quad 1', '1')],
   fig=tuple(fsq3))

# C-SQ4 中：電子琴四個音（附表）
keys = [('C', 0.5, 7.6), ('E', 0.5, 6.1), ('G', 0.2, 12.8), ('C$^{\\prime}$', 0.2, 9.6)]
fk = [1 / (tb * 1e-3 * dv) for _, tb, dv in keys]
lk = [340 / f for f in fk]
tsq4 = table([(('音符', 'note'), [k[0] for k in keys]),
              (('時基 / ms div$^{-1}$', 'time base / ms div$^{-1}$'), ['%.1f' % k[1] for k in keys]),
              (('一個完整波的格數', 'divisions per wave'), ['%.1f' % k[2] for k in keys])], hw=4.2, cw=1.3)
sq(2, r'一部電子琴先後奏出四個音符，咪高峰把聲音輸入示波器。下表列出每次所用的時基及一個完整波所佔的格數。空氣中的聲速為 340 %s。' % V,
   r'An electronic keyboard plays four notes in turn and a microphone feeds the sounds to a CRO. The table lists the time base used each time and the number of divisions occupied by one complete wave. The speed of sound in air is 340 %s.' % V,
   [P(2, 3, r'求音符 C 的頻率。', r'Find the frequency of note C.',
      r'$T=7.6\times0.5=3.8$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % ig(fk[0]),
      r'$T=7.6\times0.5=3.8$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % ig(fk[0]), '1M+1A'),
    P(2, 3, r'一名學生說：「音符 G 一個完整波所佔的格數最多，所以 G 的音調最低。」解釋為何他的說法錯誤。', r'A student says, “Note G occupies the most divisions per wave, so G has the lowest pitch.” Explain why he is wrong.',
      r'G 所用的時基較小（0.2 ms/div），周期 $=12.8\times0.2=2.56$ ms，比 C 的 3.8 ms 短 \quad 1\\所以 G 的頻率（%s Hz）比 C 高，音調不是最低；要先把格數乘以時基才可比較 \quad 1' % ig(fk[2]),
      r'G uses a smaller time base (0.2 ms/div); its period $=12.8\times0.2=2.56$ ms, shorter than 3.8 ms of C \quad 1\\So G has a higher frequency (%s Hz) than C and not the lowest pitch; divisions must be multiplied by the time base before comparing \quad 1' % ig(fk[2]), '1+1'),
    P(2, 3, r'求音符 C$^{\prime}$ 在空氣中的波長。', r'Find the wavelength of note C$^{\prime}$ in air.',
      r'$f=\dfrac{1}{9.6\times0.2\times10^{-3}}=%s$ Hz \quad 1M\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (ig(fk[3]), ig(fk[3]), sf(lk[3])),
      r'$f=\dfrac{1}{9.6\times0.2\times10^{-3}}=%s$ Hz \quad 1M\\$\lambda=\dfrac{340}{%s}=%s$ m \quad 1A' % (ig(fk[3]), ig(fk[3]), sf(lk[3])), '1M+1A')],
   fig=tsq4)

# C-SQ5 易：歌手與小提琴（附圖）
fsq5 = one([(comp(2.6, 3.2, [(1, 1, 0), (2, 0.6, 1.0), (3, 0.35, 2.2), (5, 0.2, 0.5)]), 'thick')], ('時基：0.5 ms/div', 'time base: 0.5 ms/div'))
fv5 = 1 / (3.2 * 0.5e-3)
sq(1, r'一名歌手和一把小提琴以相同的響度發出同一個音符。假設響度相同的聲音在示波器上的振幅相同。下圖顯示小提琴的聲音在示波器上的跡線。',
   r'A singer and a violin produce the same note at the same loudness. Assume that equally loud sounds give the same amplitude on the CRO. The figure shows the trace of the violin’s sound on a CRO.',
   [P(2, 3, r'寫出兩個聲音相同的兩個物理量。', r'State two physical quantities that are the same for the two sounds.',
      r'頻率 \quad 1\\振幅 \quad 1', r'Frequency \quad 1\\Amplitude \quad 1', '1+1'),
    P(2, 3, r'聽眾不用看也可分辨出哪一個是小提琴的聲音。解釋原因。', r'A listener can tell which is the violin without looking. Explain why.',
      r'兩個聲音的音品不同 \quad 1\\因為兩者的波形不同 \quad 1', r'The two sounds have different quality \quad 1\\because their waveforms are different \quad 1', '1+1'),
    P(2, 3, r'求這個音符的頻率。', r'Find the frequency of this note.',
      r'一個完整波佔 3.2 格，$T=3.2\times0.5=1.6$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % ig(fv5),
      r'One complete wave occupies 3.2 divisions, $T=3.2\times0.5=1.6$ ms \quad 1M\\$f=%s$ Hz \quad 1A' % ig(fv5), '1M+1A')],
   fig=fsq5)

# C-SQ6 中：信號產生器頻率及電壓改變
sq(2, r'一個信號產生器接到一個揚聲器，揚聲器前的咪高峰接到示波器。起初信號頻率為 500 Hz，屏幕（共 10 格寬）上顯示 2.5 個完整波。空氣中的聲速為 340 %s。' % V,
   r'A signal generator is connected to a loudspeaker. A microphone in front of the loudspeaker is connected to a CRO. At first the signal frequency is 500 Hz and the screen (10 divisions wide) shows 2.5 complete waves. The speed of sound in air is 340 %s.' % V,
   [P(2, 3, r'求示波器的時基設定。', r'Find the time-base setting of the CRO.',
      r'10 格的時間 $=\dfrac{2.5}{500}=5.0$ ms \quad 1M\\時基 $=0.5$ ms/div \quad 1A',
      r'Time for 10 divisions $=\dfrac{2.5}{500}=5.0$ ms \quad 1M\\time base $=0.5$ ms/div \quad 1A', '1M+1A'),
    P(1, 2, r'只把信號產生器的輸出電壓調高，聽到的聲音和跡線有甚麼改變？', r'Only the output voltage of the generator is increased. How do the sound heard and the trace change?',
      r'聲音較響，跡線較高（波數不變） \quad 1', r'The sound is louder and the trace is taller (same number of waves) \quad 1', '1'),
    P(1, 2, r'然後把頻率調至 1500 Hz，示波器設定不變。屏幕上會顯示多少個完整波？', r'The frequency is then changed to 1500 Hz with the CRO settings unchanged. How many complete waves are shown?',
      r'$1500\times5.0\times10^{-3}=7.5$ 個 \quad 1', r'$1500\times5.0\times10^{-3}=7.5$ \quad 1', '1'),
    P(2, 3, r'解釋為何頻率調高後，聲音在空氣中的波長會減少，並求新的波長。', r'Explain why the wavelength in air decreases when the frequency is increased, and find the new wavelength.',
      r'聲速由空氣決定，不變；由 $v=f\lambda$，$f$ 增加則 $\lambda$ 減少 \quad 1\\$\lambda=\dfrac{340}{1500}=%s$ m \quad 1' % sf(340 / 1500),
      r'The speed is fixed by the air; by $v=f\lambda$, a larger $f$ gives a smaller $\lambda$ \quad 1\\$\lambda=\dfrac{340}{1500}=%s$ m \quad 1' % sf(340 / 1500), '1+1')])

# C-SQ7 難：複雜波形（附圖）
fsq7 = one([(comp(3.0, 5.0, [(1, 1, 0), (3, 0.7, 0.3)]), 'thick')], ('時基：0.5 ms/div', 'time base: 0.5 ms/div'))
sq(3, r'一支雙簧管奏出一個樂音，示波器上的跡線如下圖所示。',
   r'An oboe plays a note and the trace on a CRO is shown below.',
   [P(2, 3, r'求這個樂音的頻率。', r'Find the frequency of the note.',
      r'跡線每 5 格重複一次，$T=5\times0.5=2.5$ ms \quad 1M\\$f=400$ Hz \quad 1A',
      r'The trace repeats every 5 divisions, $T=5\times0.5=2.5$ ms \quad 1M\\$f=400$ Hz \quad 1A', '1M+1A'),
    P(2, 3, r'一名學生數跡線上的小波峰，得出頻率是 1200 Hz。解釋他的錯誤。', r'A student counts the small peaks on the trace and gets a frequency of 1200 Hz. Explain his mistake.',
      r'一個周期內有數個小波峰，它們不是完整的波 \quad 1\\周期應是整個波形重複一次所需的時間（5 格） \quad 1',
      r'There are several small peaks within one period; they are not complete waves \quad 1\\The period is the time for the whole waveform to repeat once (5 divisions) \quad 1', '1+1'),
    P(2, 3, r'一支音叉發出頻率相同、響度相同的聲音，以相同設定顯示。假設響度相同的聲音在示波器上的振幅相同。描述音叉聲音的跡線與上圖的跡線有何異同。', r'A tuning fork produces a sound of the same frequency and loudness, displayed with the same settings. Assume that equally loud sounds give the same amplitude on the CRO. Describe the similarities and differences between the trace of the fork and the trace above.',
      r'相同：一個完整波都佔 5 格，振幅相同 \quad 1\\不同：音叉的跡線是正弦波，波形不同（音品不同） \quad 1',
      r'Same: one wave occupies 5 divisions and the amplitude is the same \quad 1\\Different: the fork’s trace is a sine wave, so the waveform (quality) differs \quad 1', '1+1')],
   fig=fsq7)

# C-SQ8 易：鼓
sq(1, r'一名學生用鼓棒敲擊一個鼓。',
   r'A student hits a drum with a drumstick.',
   [P(1, 2, r'鼓聲是怎樣產生的？', r'How is the sound of the drum produced?',
      r'鼓皮振動，令附近的空氣粒子振動 \quad 1', r'The drum skin vibrates and makes the nearby air particles vibrate \quad 1', '1'),
    P(2, 3, r'她用較大的力敲鼓。聲音的哪一個特性會改變？解釋原因。', r'She hits the drum harder. Which characteristic of the sound changes? Explain.',
      r'響度增加 \quad 1\\鼓皮振動的振幅較大，聲波的振幅較大 \quad 1', r'The loudness increases \quad 1\\The drum skin vibrates with a larger amplitude, so the sound wave has a larger amplitude \quad 1', '1+1'),
    P(1, 2, r'她把鼓皮拉得更緊，鼓聲的音調變高。這表示鼓聲的哪一個量改變了？', r'She tightens the drum skin and the pitch becomes higher. Which quantity of the sound has changed?',
      r'頻率增加 \quad 1', r'The frequency increases \quad 1', '1')])

# C-SQ9 中：手機應用程式數據（附表）
fA, fB, fC = 180, 720, 2400
tsq9 = table([(('聲音', 'sound'), ['A', 'B', 'C']),
              (('頻率 / Hz', 'frequency / Hz'), ['%d' % fA, '%d' % fB, '%d' % fC]),
              (('振幅 / mV', 'amplitude / mV'), ['40', '15', '25'])], hw=3.2, cw=1.5)
sq(2, r'一名學生用手機的應用程式量度三個聲音 A、B 和 C，手機放在同一位置。下表列出聲音的頻率及咪高峰信號的振幅。空氣中的聲速為 340 %s。' % V,
   r'A student uses a phone app to measure three sounds A, B and C, with the phone at the same position. The table lists the frequency of each sound and the amplitude of the microphone signal. The speed of sound in air is 340 %s.' % V,
   [P(1, 2, r'哪一個聲音的音調最高？', r'Which sound has the highest pitch?', r'C（頻率最高） \quad 1', r'C (highest frequency) \quad 1', '1'),
    P(1, 2, r'哪一個聲音最響？', r'Which sound is the loudest?', r'A（振幅最大） \quad 1', r'A (largest amplitude) \quad 1', '1'),
    P(2, 3, r'求聲音 A 與聲音 C 在空氣中的波長之差。', r'Find the difference between the wavelengths of sound A and sound C in air.',
      r'$\lambda_A=\dfrac{340}{%d}=%s$ m，$\lambda_C=\dfrac{340}{%d}=%s$ m \quad 1M\\相差 $=%s$ m \quad 1A' % (fA, sf(340 / fA), fC, sf(340 / fC), sf(340 / fA - 340 / fC)),
      r'$\lambda_A=\dfrac{340}{%d}=%s$ m, $\lambda_C=\dfrac{340}{%d}=%s$ m \quad 1M\\difference $=%s$ m \quad 1A' % (fA, sf(340 / fA), fC, sf(340 / fC), sf(340 / fA - 340 / fC)), '1M+1A'),
    P(1, 2, r'若聲音 B 變響而音調不變，表中哪一個數值會改變？如何改變？', r'If sound B becomes louder with the same pitch, which value in the table changes and how?',
      r'振幅增加（頻率不變） \quad 1', r'The amplitude increases (frequency unchanged) \quad 1', '1')],
   fig=tsq9)

# C-SQ10 難：同時改變聲音及設定（附圖）
fsq10 = one([(sine(3.0, 4.0), 'thick')], ('時基：0.5 ms/div；Y 增益：2 mV/div', 'time base: 0.5 ms/div; Y-gain: 2 mV/div'))
f10a = 1 / (4 * 0.5e-3); A10 = 3 * 2
f10b = 1.5 * f10a; A10b = 2 * A10
dv10 = (1 / f10b) / 0.2e-3; h10 = A10b / 5
sq(3, r'一個樂音在示波器上的跡線如下圖所示。',
   r'The trace of a note on a CRO is shown below.',
   [P(2, 3, r'求樂音的頻率及咪高峰信號的振幅。', r'Find the frequency of the note and the amplitude of the microphone signal.',
      r'$f=\dfrac{1}{4\times0.5\times10^{-3}}=%s$ Hz \quad 1\\振幅 $=3\times2=%d$ mV \quad 1' % (ig(f10a), A10),
      r'$f=\dfrac{1}{4\times0.5\times10^{-3}}=%s$ Hz \quad 1\\amplitude $=3\times2=%d$ mV \quad 1' % (ig(f10a), A10), '1+1'),
    P(4, 5, r'其後樂音的音調升高，頻率變為原來的 1.5 倍，振幅變為原來的 2 倍。同時一名學生把時基改為 0.2 ms/div，Y 增益改為 5 mV/div。求新跡線中一個完整波所佔的格數，及波峰在中線上方的格數。', r'The pitch of the note then rises so that its frequency becomes 1.5 times and its amplitude 2 times the original. At the same time a student changes the time base to 0.2 ms/div and the Y-gain to 5 mV/div. Find the number of divisions per complete wave and the height of the peak above the centre line in the new trace.',
      r'新頻率 $=%s$ Hz，$T=%s$ ms \quad 1M\\格數 $=\dfrac{%s}{0.2}=%s$ 格 \quad 1A\\新振幅 $=%d$ mV \quad 1M\\波峰高度 $=\dfrac{%d}{5}=%s$ 格 \quad 1A' % (ig(f10b), sf(1e3 / f10b), sf(1e3 / f10b), sf(dv10), A10b, A10b, sf(h10, 2)),
      r'New frequency $=%s$ Hz, $T=%s$ ms \quad 1M\\divisions $=\dfrac{%s}{0.2}=%s$ \quad 1A\\new amplitude $=%d$ mV \quad 1M\\peak height $=\dfrac{%d}{5}=%s$ div \quad 1A' % (ig(f10b), sf(1e3 / f10b), sf(1e3 / f10b), sf(dv10), A10b, A10b, sf(h10, 2)), '1M+1A+1M+1A'),
    P(1, 2, r'新跡線的形狀（正弦波）與原來的相同。這表示新樂音的哪一個特性與原來相同？', r'The new trace has the same shape (a sine wave) as before. Which characteristic of the new note is the same as the original?',
      r'音品 \quad 1', r'Quality \quad 1', '1')],
   fig=fsq10)

# ---------------- char S（7） ----------------
s(1, 2, 3, r'一個樂音的周期是 2.5 ms。求這個樂音的頻率。', r'The period of a musical note is 2.5 ms. Find the frequency of the note.',
  r'$f=\dfrac{1}{T}=\dfrac{1}{2.5\times10^{-3}}$ \quad 1M\\$=400$ Hz \quad 1A',
  r'$f=\dfrac{1}{T}=\dfrac{1}{2.5\times10^{-3}}$ \quad 1M\\$=400$ Hz \quad 1A')

s(1, 2, 3, r'一支音叉發出 330 Hz 的聲音。空氣中的聲速為 340 %s。求這聲音在空氣中的波長。' % V,
  r'A tuning fork produces a sound of 330 Hz. The speed of sound in air is 340 %s. Find the wavelength of this sound in air.' % V,
  r'$\lambda=\dfrac{v}{f}=\dfrac{340}{330}$ \quad 1M\\$=%s$ m \quad 1A' % sf(340 / 330),
  r'$\lambda=\dfrac{v}{f}=\dfrac{340}{330}$ \quad 1M\\$=%s$ m \quad 1A' % sf(340 / 330))

s(2, 2, 3, r'示波器的時基設定為 0.2 ms/div，屏幕共 10 格寬，顯示一個樂音的 3 個完整波。求樂音的頻率。',
  r'The time base of a CRO is set at 0.2 ms/div. The screen, 10 divisions wide, shows 3 complete waves of a note. Find the frequency of the note.',
  r'3 個完整波的時間 $=10\times0.2=2.0$ ms，$T=\dfrac{2.0}{3}$ ms \quad 1M\\$f=\dfrac{3}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % ig(1500),
  r'Time for 3 waves $=10\times0.2=2.0$ ms, $T=\dfrac{2.0}{3}$ ms \quad 1M\\$f=\dfrac{3}{2.0\times10^{-3}}=%s$ Hz \quad 1A' % ig(1500))

l1, l2 = 0.85, 0.50
s(2, 3, 4, r'兩個樂音在空氣中的波長分別是 %s m 和 %s m。空氣中的聲速為 340 %s。哪一個樂音的音調較高？求兩者頻率之差。' % ('%.2f' % l1, '%.2f' % l2, V),
  r'Two notes have wavelengths %s m and %s m in air. The speed of sound in air is 340 %s. Which note has the higher pitch? Find the difference in their frequencies.' % ('%.2f' % l1, '%.2f' % l2, V),
  r'$f_1=\dfrac{340}{0.85}=%s$ Hz，$f_2=\dfrac{340}{0.50}=%s$ Hz \quad 1M\\波長 0.50 m 的樂音音調較高 \quad 1A\\相差 $=%s$ Hz \quad 1A' % (ig(340 / l1), ig(340 / l2), ig(340 / l2 - 340 / l1)),
  r'$f_1=\dfrac{340}{0.85}=%s$ Hz, $f_2=\dfrac{340}{0.50}=%s$ Hz \quad 1M\\The note of wavelength 0.50 m has the higher pitch \quad 1A\\difference $=%s$ Hz \quad 1A' % (ig(340 / l1), ig(340 / l2), ig(340 / l2 - 340 / l1)))

n5 = 494 * 10 * 0.5e-3
s(2, 2, 3, r'一個 494 Hz 的樂音顯示在示波器上，時基為 0.5 ms/div，屏幕共 10 格寬。屏幕上會顯示多少個完整波？',
  r'A 494 Hz note is displayed on a CRO with time base 0.5 ms/div. The screen is 10 divisions wide. How many complete waves are shown on the screen?',
  r'屏幕的時間 $=10\times0.5=5.0$ ms \quad 1M\\波數 $=494\times5.0\times10^{-3}=%s$，即 2 個完整波（另有不完整的部分） \quad 1A' % sf(n5),
  r'Time across the screen $=10\times0.5=5.0$ ms \quad 1M\\number of waves $=494\times5.0\times10^{-3}=%s$, i.e. 2 complete waves (plus an incomplete part) \quad 1A' % sf(n5))

s(1, 2, 3, r'一個樂音在示波器上的跡線由波峰至波谷共佔 6 格，Y 增益為 5 mV/div。求咪高峰信號的振幅。',
  r'The trace of a note on a CRO measures 6 divisions from crest to trough. The Y-gain is 5 mV/div. Find the amplitude of the microphone signal.',
  r'振幅 $=\dfrac{6}{2}=3$ 格 \quad 1M\\$=3\times5=15$ mV \quad 1A',
  r'Amplitude $=\dfrac{6}{2}=3$ divisions \quad 1M\\$=3\times5=15$ mV \quad 1A')

fa7 = 1 / (4 * 0.25e-3); fb7 = 1.25 * fa7; dv7 = (1 / fb7) / 0.1e-3
s(3, 3, 4, r'樂音 X 在示波器上一個完整波佔 4 格，時基為 0.25 ms/div。樂音 Y 的頻率是 X 的 1.25 倍。若把時基改為 0.1 ms/div 來顯示 Y，Y 的一個完整波佔多少格？',
  r'One complete wave of note X occupies 4 divisions on a CRO with time base 0.25 ms/div. Note Y has 1.25 times the frequency of X. If the time base is changed to 0.1 ms/div to display Y, how many divisions does one complete wave of Y occupy?',
  r'$f_X=\dfrac{1}{4\times0.25\times10^{-3}}=%s$ Hz \quad 1M\\$f_Y=%s$ Hz，$T_Y=%s$ ms \quad 1M\\格數 $=\dfrac{%s}{0.1}=%s$ 格 \quad 1A' % (ig(fa7), ig(fb7), sf(1e3 / fb7, 2), sf(1e3 / fb7, 2), sf(dv7, 2)),
  r'$f_X=\dfrac{1}{4\times0.25\times10^{-3}}=%s$ Hz \quad 1M\\$f_Y=%s$ Hz, $T_Y=%s$ ms \quad 1M\\divisions $=\dfrac{%s}{0.1}=%s$ \quad 1A' % (ig(fa7), ig(fb7), sf(1e3 / fb7, 2), sf(1e3 / fb7, 2), sf(dv7, 2)))

# =====================================================================
# 課題二：可聽範圍與超聲波（MC 17、SQ 10、S 7）
# =====================================================================
T = 'range'

mc(1, r'一名聽覺正常的年輕人可聽到的聲音頻率範圍約是',
   r'The range of sound frequencies that a young person with normal hearing can hear is about',
   '20 Hz – 20 kHz', ['2 Hz – 2 kHz', '20 Hz – 200 kHz', '200 Hz – 2 kHz'], 'D',
   r'人耳的可聽範圍約為 20 Hz 至 20 kHz。高於 20 kHz 的是超聲波，低於 20 Hz 的是次聲波。',
   r'The audible range of the human ear is about 20 Hz to 20 kHz. Sound above 20 kHz is ultrasound; below 20 Hz is infrasound.')

mc(1, r'下列哪一個頻率的聲波屬於超聲波？',
   r'A sound wave of which of the following frequencies is ultrasound?',
   '45 kHz', ['15 Hz', '2 kHz', '18 kHz'], 'C',
   r'超聲波是頻率高於人耳可聽上限（約 20 kHz）的聲波，只有 45 kHz 高於 20 kHz。15 Hz 低於 20 Hz，是次聲波；2 kHz 及 18 kHz 都在可聽範圍內。',
   r'Ultrasound has frequencies above the upper limit of hearing (about 20 kHz). Only 45 kHz is above 20 kHz. 15 Hz is infrasound; 2 kHz and 18 kHz are audible.')

lu = 340 / 40e3
mc(1, r'一個泊車感應器發出 40 kHz 的超聲波。空氣中的聲速為 340 %s。這超聲波在空氣中的波長是多少？' % V,
   r'A parking sensor emits ultrasound of 40 kHz. The speed of sound in air is 340 %s. What is the wavelength of the ultrasound in air?' % V,
   '$%s$ m' % sci(lu), ['%s m' % sf(340 / 40), '$%s$ m' % sci(340 * 40e3), '%s m' % sf(40e3 / 340)], 'B',
   r'$\lambda=\dfrac{v}{f}=\dfrac{340}{40\times10^3}=%s$ m。A：沒有把 kHz 換成 Hz；C：把 $v$ 乘以 $f$；D：把 $f$ 除以 $v$。' % sci(lu),
   r'$\lambda=\dfrac{v}{f}=\dfrac{340}{40\times10^3}=%s$ m. A: kHz not converted to Hz; C: $v$ multiplied by $f$; D: $f$ divided by $v$.' % sci(lu))

mc(1, r'珠寶店的超聲波清洗器開動時，店內的人聽不到清洗器發出的超聲波。這是因為超聲波的',
   r'When an ultrasonic cleaner in a jewellery shop is working, the people in the shop cannot hear the ultrasound it produces. This is because the ultrasound',
   ('頻率高於人耳可聽到的上限。', 'has a frequency above the upper limit of human hearing.'),
   [('振幅太小。', 'has too small an amplitude.'), ('不能在空氣中傳播。', 'cannot travel through air.'),
    ('波長太長。', 'has too long a wavelength.')], 'A',
   r'超聲波的頻率高於 20 kHz，人耳聽不到，與振幅大小無關。超聲波是聲波，可以在空氣中傳播；它的波長比可聽聲波短，不是較長。',
   r'Ultrasound has a frequency above 20 kHz, so it cannot be heard, whatever its amplitude. It is a sound wave and can travel through air; its wavelength is shorter, not longer, than audible sound.')

mc(2, r'在同一空氣中，一隻狗哨發出 30 kHz 的超聲波，主人同時呼喊，聲音頻率為 500 Hz。下列有關兩種聲波的敘述，哪些正確？\\(1) 兩者以相同的速率傳播。\\(2) 超聲波的波長較短。\\(3) 超聲波是橫波。',
   r'In the same air, a dog whistle produces ultrasound of 30 kHz while the owner shouts with a frequency of 500 Hz. Which statements about the two sound waves are correct?\\(1) They travel at the same speed.\\(2) The ultrasound has a shorter wavelength.\\(3) The ultrasound is a transverse wave.',
   st('12'), [st('1'), st('2'), st('123')], 'D',
   r'兩者都是聲波，在同一介質中速率相同 (1)；超聲波頻率較高，由 $\lambda=\dfrac{v}{f}$ 波長較短 (2)。超聲波和其他聲波一樣是縱波，(3) 錯。',
   r'Both are sound waves, so they travel at the same speed in the same medium (1). The ultrasound has a higher frequency, so by $\lambda=\dfrac{v}{f}$ its wavelength is shorter (2). Ultrasound, like all sound, is longitudinal, so (3) is wrong.')

lt5 = 1540 / 3.0e6
mc(2, r'醫學掃描儀發出頻率為 3.0 MHz 的超聲波。超聲波在軟組織中的速率為 1540 %s。超聲波在軟組織中的波長是多少？' % V,
   r'A medical scanner emits ultrasound of frequency 3.0 MHz. The speed of ultrasound in soft tissue is 1540 %s. What is its wavelength in soft tissue?' % V,
   '$%s$ m' % sci(lt5), ['$%s$ m' % sci(340 / 3.0e6), '%s m' % sf(1540 / 3.0e3), '$%s$ m' % sci(lt5 / 2)], 'A',
   r'$\lambda=\dfrac{1540}{3.0\times10^6}=%s$ m。B：誤用空氣中的聲速；C：把 MHz 當作 kHz；D：誤把波長除以 2。' % sci(lt5),
   r'$\lambda=\dfrac{1540}{3.0\times10^6}=%s$ m. B: the speed in air is used; C: MHz taken as kHz; D: wrongly halved.' % sci(lt5))

mc(2, r'下列哪些是超聲波的應用？\\(1) 檢查金屬路軌內部有沒有裂縫\\(2) 漁船用聲納尋找魚群\\(3) 夜視鏡在黑暗中看見人體',
   r'Which of the following are applications of ultrasound?\\(1) checking for cracks inside a metal rail\\(2) a fishing boat finding a shoal of fish by sonar\\(3) night-vision goggles seeing a human body in the dark',
   st('12'), [st('13'), st('23'), st('123')], 'A',
   r'(1) 超聲波在裂縫處反射，可用作無損探傷；(2) 聲納發出超聲波，再接收魚群反射的回聲。(3) 夜視鏡探測人體發出的紅外線，是電磁波的應用，不是超聲波。',
   r'(1) Ultrasound is reflected at a crack, so it is used for flaw detection; (2) sonar sends out ultrasound and receives echoes from the fish. (3) Night-vision goggles detect infrared radiation from the body, an electromagnetic wave, not ultrasound.')

mc(2, r'醫生用超聲波而不用可聽聲波為病人進行掃描，主要原因是超聲波',
   r'Doctors scan patients with ultrasound instead of audible sound mainly because ultrasound',
   ('波長較短，衍射較少，可以顯示較細小的結構。', 'has a shorter wavelength, diffracts less, and can show smaller structures.'),
   [('速率較高，可以較快完成掃描。', 'travels faster, so the scan is completed sooner.'),
    ('是電磁波，可以穿過人體。', 'is an electromagnetic wave and can pass through the body.'),
    ('波長較長，可以傳得較深。', 'has a longer wavelength and can travel deeper.')], 'B',
   r'超聲波頻率高、波長短，遇到細小物體時衍射較少，回聲較清晰，所以可以分辨細小的結構。A：在同一介質中超聲波與可聽聲波速率相同；C：超聲波是聲波（縱波），不是電磁波；D：超聲波的波長較短。',
   r'Ultrasound has a high frequency and a short wavelength, so it diffracts less around small objects and gives clear echoes, showing fine structures. A: in the same medium its speed equals that of audible sound; C: ultrasound is a (longitudinal) sound wave, not EM; D: its wavelength is shorter.')

trng = table([(('動物', 'animal'), [('人', 'human'), ('狗', 'dog'), ('蝙蝠', 'bat'), ('大象', 'elephant')]),
              (('最低頻率 / Hz', 'lowest / Hz'), ['20', '65', '2000', '14']),
              (('最高頻率 / Hz', 'highest / Hz'), ['20000', '45000', '110000', '12000'])], hw=3.2, cw=1.7)
mc(2, r'下表列出四種動物大約可聽到的聲音頻率範圍。一個發聲器發出頻率為 30 kHz 的聲音，哪些動物可以聽到？',
   r'The table shows the approximate hearing ranges of four animals. A sound source emits a sound of frequency 30 kHz. Which animals can hear it?',
   ('只有狗和蝙蝠', 'the dog and the bat only'),
   [('只有蝙蝠', 'the bat only'), ('只有人和狗', 'the human and the dog only'), ('只有大象', 'the elephant only')], 'C',
   r'30 kHz $=30000$ Hz，在狗（65–45000 Hz）及蝙蝠（2000–110000 Hz）的範圍內，但高於人（20000 Hz）及大象（12000 Hz）的上限。A：漏看狗的上限 45000 Hz；B：人的上限只有 20000 Hz。',
   r'30 kHz $=30000$ Hz, which is within the ranges of the dog (65–45000 Hz) and the bat (2000–110000 Hz) but above the upper limits of the human (20000 Hz) and the elephant (12000 Hz). A: the dog’s limit of 45000 Hz is missed; B: the human limit is only 20000 Hz.',
   fig=trng)

mc(2, r'一個揚聲器接到信號產生器，振幅保持不變，頻率由 8 kHz 慢慢增加至 22 kHz。一名 15 歲學生和一名 70 歲老人站在揚聲器前。下列哪一項最可能是他們聽到的情況？',
   r'A loudspeaker is connected to a signal generator. With the amplitude kept constant, the frequency is increased slowly from 8 kHz to 22 kHz. A 15-year-old student and a 70-year-old man stand in front of the loudspeaker. Which of the following is most likely what they hear?',
   ('老人比學生較早聽不到聲音。', 'The old man stops hearing the sound earlier than the student.'),
   [('學生比老人較早聽不到聲音。', 'The student stops hearing the sound earlier than the old man.'),
    ('兩人同時在 20 kHz 聽不到聲音。', 'Both stop hearing the sound at exactly 20 kHz.'),
    ('兩人一直都聽到聲音，只是越來越輕。', 'Both hear the sound all the time, only more softly.')], 'D',
   r'人的可聽上限隨年紀增加而降低，老人的上限可能只有十多 kHz，所以頻率升高時老人較早聽不到。20 kHz 只是一般年輕人的約數，不是每個人都一樣；高於上限的聲音完全聽不到，不只是較輕。',
   r'The upper limit of hearing falls with age; an old man’s limit may be only about a dozen kHz, so he stops hearing the sound first. 20 kHz is only a typical value for young people, not exact for everyone; sound above one’s limit is not heard at all, not just more softly.')

d10 = 1500 * 0.24 / 2
mc(1, r'一艘船用聲納量度海水深度。船底的儀器發出超聲波脈衝，0.24 s 後收到由海床反射的回聲。海水中的聲速為 1500 %s。海水有多深？' % V,
   r'A ship measures the depth of the sea by sonar. A pulse of ultrasound from the bottom of the ship returns from the seabed 0.24 s later. The speed of sound in sea water is 1500 %s. How deep is the sea?' % V,
   '%s m' % ig(d10), ['%s m' % ig(2 * d10), '%s m' % sf(340 * 0.24 / 2), '%s m' % ig(d10 / 2)], 'C',
   r'聲音來回走了 $2d$：$2d=1500\times0.24$，$d=%s$ m。A：忘記聲音走了來回；B：誤用空氣中的聲速；D：多除了一次 2。' % ig(d10),
   r'The sound travels to and fro, $2d=1500\times0.24$, so $d=%s$ m. A: forgets the return trip; B: uses the speed in air; D: halves twice.' % ig(d10))

tb11, h11 = 0.18, 60.0
dsb11 = 1500 * tb11 / 2; dsh11 = dsb11 - h11; t11 = 2 * dsh11 / 1500
assert sf(dsb11) == '135' and sf(dsh11, 2) == '75' and sf(t11, 2) == '0.10'
mc(3, r'一艘漁船的魚群探測器垂直向下發出超聲波脈衝，0.18 s 後收到海床反射的回聲。已知船下有一群魚，位於海床之上 60 m。海水中的聲速為 1500 %s。發出脈衝後多久會收到魚群反射的回聲？' % V,
   r'The fish finder of a fishing boat sends an ultrasound pulse vertically downwards and receives the echo from the seabed 0.18 s later. A shoal of fish below the boat is known to be 60 m above the seabed. The speed of sound in sea water is 1500 %s. How long after the pulse is sent is the echo from the shoal received?' % V,
   '%s s' % sf(t11, 2), ['%s s' % sf(2 * h11 / 1500, 2), '%s s' % sf(tb11 - h11 / 1500, 2), '%s s' % sf(dsh11 / 1500, 2)], 'B',
   r'海床深 $=\dfrac{1500\times0.18}{2}=%s$ m，魚群深 $=%s-60=%s$ m，回聲時間 $=\dfrac{2\times%s}{1500}=%s$ s。A：把 60 m 當作魚群的深度；C：由 0.18 s 減去時沒有計算來回路程；D：忘記聲音要走來回。' % (sf(dsb11), sf(dsb11), sf(dsh11, 2), sf(dsh11, 2), sf(t11, 2)),
   r'Seabed depth $=\dfrac{1500\times0.18}{2}=%s$ m, shoal depth $=%s-60=%s$ m, so the echo time $=\dfrac{2\times%s}{1500}=%s$ s. A: 60 m taken as the depth of the shoal; C: the return trip is ignored when subtracting from 0.18 s; D: the return trip is forgotten.' % (sf(dsb11), sf(dsb11), sf(dsh11, 2), sf(dsh11, 2), sf(t11, 2)))

th12 = 1540 * (56e-6 - 30e-6) / 2
mc(2, r'超聲波探頭放在病人皮膚上，發出一個脈衝。探頭在 30 $\mu$s 後收到某器官前表面的回聲，在 56 $\mu$s 後收到後表面的回聲。超聲波在人體組織中的速率為 1540 %s。這器官有多厚？' % V,
   r'An ultrasound probe on a patient’s skin sends out a pulse. The echo from the front surface of an organ is received after 30 $\mu$s and that from the back surface after 56 $\mu$s. The speed of ultrasound in body tissue is 1540 %s. How thick is the organ?' % V,
   '%s cm' % sf(th12 * 100), ['%s cm' % sf(th12 * 200), '%s cm' % sf(1540 * 56e-6 / 2 * 100), '%s cm' % sf(340 * 26e-6 / 2 * 100)], 'D',
   r'兩個回聲相隔 26 $\mu$s，這段時間超聲波在器官內走了來回。厚度 $=\dfrac{1540\times26\times10^{-6}}{2}=%s$ m $=%s$ cm。A：忘記除以 2；B：後表面的深度；C：誤用空氣中的聲速。' % (sf(th12), sf(th12 * 100)),
   r'The echoes are 26 $\mu$s apart, the time for the pulse to go through the organ and back. Thickness $=\dfrac{1540\times26\times10^{-6}}{2}=%s$ m $=%s$ cm. A: not halved; B: the depth of the back surface; C: the speed in air is used.' % (sf(th12), sf(th12 * 100)))

l13 = 340 / 12
mc(2, r'大象可以用頻率約 12 Hz 的聲音互相溝通。下列哪一項正確描述這種聲音？（空氣中的聲速為 340 %s）' % V,
   r'Elephants can communicate using sound of frequency about 12 Hz. Which of the following correctly describes this sound? (Speed of sound in air $=340$ %s)' % V,
   ('它是次聲波，在空氣中的波長約 %s m' % ig(l13), 'It is infrasound with a wavelength of about %s m in air.' % ig(l13)),
   [('它是超聲波，在空氣中的波長約 %s m' % ig(l13), 'It is ultrasound with a wavelength of about %s m in air.' % ig(l13)),
    ('它是次聲波，在空氣中的波長約 %s m' % sf(12 / 340, 2), 'It is infrasound with a wavelength of about %s m in air.' % sf(12 / 340, 2)),
    ('它是可聽聲波，在空氣中的波長約 %s m' % ig(l13), 'It is audible sound with a wavelength of about %s m in air.' % ig(l13))], 'A',
   r'12 Hz 低於 20 Hz，是次聲波，人耳聽不到。$\lambda=\dfrac{340}{12}=%s$ m。B：超聲波是高於 20 kHz 的聲波；C：把 $f$ 除以 $v$；D：12 Hz 不在可聽範圍內。' % sf(l13),
   r'12 Hz is below 20 Hz, so it is infrasound, which humans cannot hear. $\lambda=\dfrac{340}{12}=%s$ m. B: ultrasound is above 20 kHz; C: $f$ divided by $v$; D: 12 Hz is outside the audible range.' % sf(l13))

lb = 340 / 50e3
mc(3, r'一隻蝙蝠發出 50 kHz 的超聲波來捕捉昆蟲。空氣中的聲速為 340 %s。下列哪些敘述正確？\\(1) 超聲波在空氣中的波長約為 7 mm。\\(2) 若蝙蝠改用 25 kHz 的聲波，較難探測非常細小的昆蟲。\\(3) 蝙蝠的超聲波在空氣中傳播得比人說話的聲音快。' % V,
   r'A bat emits ultrasound of 50 kHz to catch insects. The speed of sound in air is 340 %s. Which statements are correct?\\(1) The wavelength of the ultrasound in air is about 7 mm.\\(2) If the bat used 25 kHz sound instead, it would be harder to detect very small insects.\\(3) The bat’s ultrasound travels faster in air than human speech.' % V,
   st('12'), [st('1'), st('13'), st('23')], 'C',
   r'(1) $\lambda=\dfrac{340}{50\times10^3}=%s$ m $\approx7$ mm，正確。(2) 頻率較低則波長較長，聲波遇到細小昆蟲時衍射較多、反射較弱，較難探測，正確。(3) 在同一空氣中所有聲波速率相同，錯。' % sci(lb),
   r'(1) $\lambda=\dfrac{340}{50\times10^3}=%s$ m $\approx7$ mm, correct. (2) A lower frequency gives a longer wavelength, which diffracts more around a tiny insect and gives a weaker echo, so detection is harder; correct. (3) All sound travels at the same speed in the same air; wrong.' % sci(lb))

T16 = 1 / 25e3
mc(2, r'一個 25 kHz 的超聲波信號輸入示波器，時基設定為 10 $\mu$s/div。屏幕上一個完整波佔多少格？',
   r'A 25 kHz ultrasound signal is fed into a CRO with the time base set at 10 $\mu$s/div. How many divisions does one complete wave occupy on the screen?',
   '%s' % sf(T16 / 10e-6, 2), ['%s' % sf(T16 / 10e-6 / 2, 2), '%s' % sf(25 / 10, 2), '%s' % sf(T16 / 10e-6 * 10, 2)], 'B',
   r'$T=\dfrac{1}{25\times10^3}=40\ \mu$s，格數 $=\dfrac{40}{10}=4.0$ 格。A：只量了半個周期；C：把 25 kHz 直接除以 10；D：把周期 40 $\mu$s 的數值直接當作格數。',
   r'$T=\dfrac{1}{25\times10^3}=40\ \mu$s, so the number of divisions $=\dfrac{40}{10}=4.0$. A: half a period only; C: 25 is simply divided by 10; D: the value of the period, 40 $\mu$s, is taken directly as the number of divisions.')

mc(3, r'醫學掃描時，頻率為 2.0 MHz 的超聲波由啫喱進入肌肉。超聲波在啫喱中的速率為 1500 %s，在肌肉中為 1580 %s。下列有關超聲波進入肌肉後的敘述，哪些正確？\\(1) 頻率不變。\\(2) 波長增加。\\(3) 它仍然是超聲波。' % (V, V),
   r'During a medical scan, ultrasound of frequency 2.0 MHz passes from gel into muscle. Its speed is 1500 %s in the gel and 1580 %s in muscle. Which statements about the ultrasound after it enters the muscle are correct?\\(1) The frequency is unchanged.\\(2) The wavelength increases.\\(3) It is still ultrasound.' % (V, V),
   st('123'), [st('12'), st('13'), st('2')], 'D',
   r'波由一種介質進入另一種介質時頻率不變 (1)，所以仍然高於 20 kHz，是超聲波 (3)。速率增加，由 $\lambda=\dfrac{v}{f}$，波長由 $%s$ m 增至 $%s$ m (2)。三項都正確。' % (sci(1500 / 2e6), sci(1580 / 2e6)),
   r'The frequency does not change when a wave enters another medium (1), so it is still above 20 kHz and is ultrasound (3). The speed increases, so by $\lambda=\dfrac{v}{f}$ the wavelength increases from $%s$ m to $%s$ m (2). All are correct.' % (sci(1500 / 2e6), sci(1580 / 2e6)))

# ---------------- range SQ（10） ----------------
sq(1, r'聲波的頻率範圍很闊，但人耳只可以聽到其中一部分。空氣中的聲速為 340 %s。' % V,
   r'Sound waves cover a wide range of frequencies, but the human ear can only hear part of it. The speed of sound in air is 340 %s.' % V,
   [P(1, 2, r'寫出一般年輕人的可聽頻率範圍。', r'State the audible frequency range of a typical young person.', r'20 Hz 至 20 kHz \quad 1', r'20 Hz to 20 kHz \quad 1', '1'),
    P(1, 2, r'甚麼是超聲波？', r'What is ultrasound?', r'頻率高於 20 kHz（人耳可聽上限）的聲波 \quad 1', r'Sound waves with frequencies above 20 kHz (the upper limit of hearing) \quad 1', '1'),
    P(2, 3, r'求人耳可聽到的聲音在空氣中的最長及最短波長。', r'Find the longest and shortest wavelengths in air of sound that the human ear can hear.',
      r'最長 $=\dfrac{340}{20}=17$ m \quad 1\\最短 $=\dfrac{340}{20000}=%s$ m \quad 1' % sci(340 / 20000),
      r'Longest $=\dfrac{340}{20}=17$ m \quad 1\\shortest $=\dfrac{340}{20000}=%s$ m \quad 1' % sci(340 / 20000), '1+1')])

# R-SQ2 中：魚群探測（附圖）
ts, tb_ = 2.0, 7.0  # 格
tbase = 20e-3
dsh = 1500 * ts * tbase / 2; dsb = 1500 * tb_ * tbase / 2
fsq_r2 = []
for i in range(2):
    b = r'\fill[gray!12] (0,0) rectangle (6.2,-3.6);'
    b += r'\draw[thick] (0,0) -- (6.2,0); \node[right,font=\footnotesize] at (6.2,0) {%s};' % ('海面', 'sea surface')[i]
    b += r'\draw[thick,fill=white] (0.9,0) -- (1.2,-0.35) -- (3.0,-0.35) -- (3.3,0) -- cycle; \draw[thick] (1.9,0) rectangle (2.6,0.4);'
    b += r'\fill (2.1,-0.42) rectangle (2.3,-0.35);'
    b += r'\draw[thick] (0,-3.6) .. controls (1.5,-3.45) and (3,-3.75) .. (6.2,-3.55); \node[right,font=\footnotesize] at (6.2,-3.55) {%s};' % ('海床', 'seabed')[i]
    for (ex, ey) in [(2.7, -1.25), (3.05, -1.05), (3.3, -1.35), (2.9, -1.5), (3.45, -1.15)]:
        b += r'\draw (%.2f,%.2f) ellipse (0.14 and 0.06); \draw (%.2f,%.2f) -- ++(0.07,0.05) -- ++(0,-0.1) -- cycle;' % (ex, ey, ex + 0.14, ey)
    b += r'\node[right,font=\footnotesize] at (3.65,-1.25) {%s};' % ('魚群', 'fish')[i]
    b += ray(2.05, -0.45, 2.05, -3.5, 'thick')
    b += ray(2.35, -3.5, 2.35, -0.45, 'thick,dashed')
    out_scr = screen([(pulses([(1.0, 3.3), (1.0 + ts, 1.9), (1.0 + tb_, 1.2)]), 'thick')], u=0.38, sx=7.4, sy=-3.3,
                     lab=('時基：20 ms/div', 'time base: 20 ms/div')[i])
    b += out_scr
    b += r'\node[font=\footnotesize] at (%.3f,0.35) {%s};' % (7.4 + 0.38 * 1.0, ('發出', 'sent')[i])
    b += r'\node[font=\footnotesize] at (%.3f,0.35) {X};' % (7.4 + 0.38 * (1.0 + ts))
    b += r'\node[font=\footnotesize] at (%.3f,0.35) {Y};' % (7.4 + 0.38 * (1.0 + tb_))
    fsq_r2.append(tz(b))
sq(2, r'一艘漁船用魚群探測器垂直向下發出超聲波脈衝。示波器顯示發出的脈衝及兩個回聲 X 和 Y，其中 X 來自一群魚，Y 來自海床，如下圖所示（不按比例）。海水中的聲速為 1500 %s。' % V,
   r'A fishing boat uses a fish finder to send ultrasound pulses vertically downwards. A CRO shows the pulse sent out and two echoes X and Y, where X comes from a shoal of fish and Y from the seabed, as shown (not to scale). The speed of sound in sea water is 1500 %s.' % V,
   [P(2, 3, r'求海床的深度。', r'Find the depth of the seabed.',
      r'發出至 Y 相隔 7 格，$t=7\times20=140$ ms \quad 1M\\深度 $=\dfrac{1500\times0.140}{2}=%s$ m \quad 1A' % ig(dsb),
      r'Sent pulse to Y is 7 divisions, $t=7\times20=140$ ms \quad 1M\\depth $=\dfrac{1500\times0.140}{2}=%s$ m \quad 1A' % ig(dsb), '1M+1A'),
    P(2, 3, r'求魚群離海床多高。', r'Find the height of the shoal above the seabed.',
      r'魚群深 $=\dfrac{1500\times0.040}{2}=%s$ m \quad 1M\\離海床 $=%s-%s=%s$ m \quad 1A' % (ig(dsh), ig(dsb), ig(dsh), ig(dsb - dsh)),
      r'Shoal depth $=\dfrac{1500\times0.040}{2}=%s$ m \quad 1M\\height above seabed $=%s-%s=%s$ m \quad 1A' % (ig(dsh), ig(dsb), ig(dsh), ig(dsb - dsh)), '1M+1A'),
    P(1, 2, r'為何回聲 Y 比回聲 X 弱？', r'Why is echo Y weaker than echo X?',
      r'超聲波走了較長的路程，能量散失較多（部分已被魚群反射） \quad 1', r'The ultrasound travels a longer distance and loses more energy (part is already reflected by the fish) \quad 1', '1'),
    P(1, 2, r'為何魚群探測器用超聲波，而不用可聽聲波？', r'Why does the fish finder use ultrasound rather than audible sound?',
      r'超聲波波長短，衍射少，可以集中成窄束，探測細小物體（不會被人聽到） \quad 1', r'Ultrasound has a short wavelength and diffracts little, so it forms a narrow beam that can detect small objects (and is not heard) \quad 1', '1')],
   fig=tuple(fsq_r2))

# R-SQ3 中：產前超聲波掃描
lf3 = 1540 / 3.5e6
w3 = 1540 * (177e-6 - 60e-6) / 2
sq(2, r'醫生用超聲波為孕婦檢查胎兒。探頭發出頻率為 3.5 MHz 的超聲波，超聲波在人體組織中的速率為 1540 %s。' % V,
   r'A doctor uses ultrasound to examine a fetus. The probe emits ultrasound of frequency 3.5 MHz. The speed of ultrasound in body tissue is 1540 %s.' % V,
   [P(2, 3, r'求超聲波在人體組織中的波長。', r'Find the wavelength of the ultrasound in body tissue.',
      r'$\lambda=\dfrac{1540}{3.5\times10^6}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lf3),
      r'$\lambda=\dfrac{1540}{3.5\times10^6}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lf3), '1M+1A'),
    P(1, 2, r'掃描前，醫生在探頭與皮膚之間塗上一層啫喱。為甚麼？', r'Before scanning, the doctor puts a layer of gel between the probe and the skin. Why?',
      r'排走探頭與皮膚之間的空氣，避免大部分超聲波在空氣與皮膚的界面被反射 \quad 1', r'To remove the air between probe and skin so that most of the ultrasound is not reflected at the air–skin boundary \quad 1', '1'),
    P(2, 3, r'探頭在 60 $\mu$s 後收到胎兒頭部前面的回聲，在 177 $\mu$s 後收到頭部後面的回聲。求胎兒頭部的闊度。', r'The probe receives the echo from the front of the fetal head after 60 $\mu$s and from the back of the head after 177 $\mu$s. Find the width of the fetal head.',
      r'時間差 $=117\ \mu$s \quad 1M\\闊度 $=\dfrac{1540\times117\times10^{-6}}{2}=%s$ m \quad 1A' % sf(w3),
      r'Time difference $=117\ \mu$s \quad 1M\\width $=\dfrac{1540\times117\times10^{-6}}{2}=%s$ m \quad 1A' % sf(w3), '1M+1A'),
    P(1, 2, r'為何檢查胎兒時用超聲波而不用 X 射線？', r'Why is ultrasound used rather than X-rays to examine a fetus?',
      r'X 射線可能傷害胎兒的細胞；用於診斷的超聲波對胎兒較安全 \quad 1', r'X-rays may harm the cells of the fetus; ultrasound used for diagnosis is safer \quad 1', '1')])

# R-SQ4 中：蝙蝠
db4 = 340 * 12e-3 / 2; lb4 = 340 / 45e3
sq(2, r'一隻蝙蝠在黑暗中發出 45 kHz 的超聲波脈衝，12 ms 後收到一隻飛蛾反射的回聲。空氣中的聲速為 340 %s。假設蝙蝠和飛蛾在這段時間內不動。' % V,
   r'In the dark, a bat emits a 45 kHz ultrasound pulse and receives the echo from a moth 12 ms later. The speed of sound in air is 340 %s. Assume the bat and the moth do not move during this time.' % V,
   [P(2, 3, r'求蝙蝠與飛蛾之間的距離。', r'Find the distance between the bat and the moth.',
      r'$2d=340\times12\times10^{-3}$ \quad 1M\\$d=%s$ m \quad 1A' % sf(db4),
      r'$2d=340\times12\times10^{-3}$ \quad 1M\\$d=%s$ m \quad 1A' % sf(db4), '1M+1A'),
    P(2, 3, r'求超聲波在空氣中的波長。', r'Find the wavelength of the ultrasound in air.',
      r'$\lambda=\dfrac{340}{45\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lb4),
      r'$\lambda=\dfrac{340}{45\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lb4), '1M+1A'),
    P(2, 3, r'解釋為何蝙蝠要用頻率很高的聲波來尋找細小的昆蟲。', r'Explain why the bat uses sound of very high frequency to locate small insects.',
      r'頻率高，波長短（與昆蟲大小相近或更小） \quad 1\\衍射較少，昆蟲能把聲波明顯反射，產生可探測的回聲 \quad 1',
      r'A high frequency gives a short wavelength (comparable to or smaller than the insect) \quad 1\\so there is little diffraction and the insect reflects the wave clearly, giving a detectable echo \quad 1', '1+1')])

# R-SQ5 中：量度可聽上限（附表）
tr5 = [17.6, 17.9, 17.5]
av5 = sum(tr5) / 3
tsq_r5 = table([(('次數', 'trial'), ['1', '2', '3']),
                (('最高可聽頻率 / kHz', 'highest frequency / kHz'), ['%.1f' % x for x in tr5])], hw=4.0, cw=1.4)
sq(2, r'一名學生用信號產生器及揚聲器量度自己可聽到的最高頻率。她重複實驗三次，結果如下表。',
   r'A student uses a signal generator and a loudspeaker to measure the highest frequency she can hear. She repeats the experiment three times and the results are shown below.',
   [P(3, 5, r'描述實驗的步驟。', r'Describe the procedure of the experiment.',
      r'把揚聲器接到信號產生器，由一個可聽到的頻率（例如 10 kHz）開始 \quad 1\\保持輸出電壓不變，慢慢增加頻率 \quad 1\\記下剛好聽不到聲音時的頻率 \quad 1',
      r'Connect the loudspeaker to the generator and start from an audible frequency (e.g. 10 kHz) \quad 1\\Keep the output voltage constant and increase the frequency slowly \quad 1\\Record the frequency at which the sound just becomes inaudible \quad 1', '1+1+1'),
    P(1, 2, r'求她可聽到的最高頻率的平均值。', r'Find the average value of the highest frequency she can hear.',
      r'平均 $=\dfrac{%s}{3}=%s$ kHz \quad 1' % (' + '.join('%.1f' % x for x in tr5), sf(av5)),
      r'Average $=\dfrac{%s}{3}=%s$ kHz \quad 1' % (' + '.join('%.1f' % x for x in tr5), sf(av5)), '1'),
    P(1, 2, r'她的結果低於 20 kHz。這是否表示實驗出錯？解釋。', r'Her result is below 20 kHz. Does this mean the experiment is wrong? Explain.',
      r'不一定；20 kHz 只是約數，每人的可聽上限不同（也可能受揚聲器表現影響） \quad 1', r'Not necessarily; 20 kHz is only approximate and the upper limit differs from person to person (the loudspeaker may also limit it) \quad 1', '1'),
    P(1, 2, r'為何要重複實驗並取平均值？', r'Why is the experiment repeated and an average taken?',
      r'減少隨機誤差，使結果較可靠 \quad 1', r'To reduce random errors and make the result more reliable \quad 1', '1')],
   fig=tsq_r5)

# R-SQ6 難：天花板超聲波測高器（附圖）
H6, tf6, tp6 = 2.50, 14.7e-3, 4.4e-3
v6 = 2 * H6 / tf6
hp6 = H6 - 340 * tp6 / 2
fr6 = []
for i in range(2):
    b = r'\fill[gray!35] (-0.4,3.0) rectangle (4.2,3.2); \draw[thick] (-0.4,3.0) -- (4.2,3.0);'
    b += r'\fill[gray!35] (-0.4,-0.2) rectangle (4.2,0); \draw[thick] (-0.4,0) -- (4.2,0);'
    b += r'\draw[thick,fill=gray!30] (1.75,3.0) rectangle (2.25,2.75); \node[right,font=\footnotesize] at (2.3,2.85) {%s};' % ('超聲波感應器', 'ultrasonic sensor')[i]
    hh = 3.0 * 1.75 / 2.5
    b += r'\draw[thick] (2.0,%.3f) circle (0.17);' % (hh - 0.17)
    b += r'\draw[thick] (2.0,%.3f) -- (2.0,%.3f) (2.0,%.3f) -- (1.75,0) (2.0,%.3f) -- (2.25,0) (1.65,%.3f) -- (2.0,%.3f) -- (2.35,%.3f);' % (hh - 0.34, hh * 0.45, hh * 0.45, hh * 0.45, hh * 0.58, hh * 0.7, hh * 0.58)
    b += ray(1.92, 2.72, 1.92, hh + 0.03, 'thick') + ray(2.08, hh + 0.03, 2.08, 2.72, 'thick,dashed')
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.2,0) -- (0.2,3.0) node[midway,left] {2.50 m};'
    fr6.append(tz(b))
sq(3, r'一個超聲波感應器裝在天花板上，用來量度站在它正下方的人的身高。天花板離地面 2.50 m，如下圖所示（不按比例）。沒有人時，感應器在發出脈衝後 14.7 ms 收到地面的回聲。',
   r'An ultrasonic sensor is fixed on the ceiling to measure the height of a person standing directly below it. The ceiling is 2.50 m above the floor, as shown (not to scale). With nobody below, the sensor receives the echo from the floor 14.7 ms after sending a pulse.',
   [P(2, 3, r'由此求空氣中的聲速。', r'Hence find the speed of sound in air.',
      r'$v=\dfrac{2\times2.50}{14.7\times10^{-3}}$ \quad 1M\\$=%s$ %s \quad 1A' % (ig(v6), V),
      r'$v=\dfrac{2\times2.50}{14.7\times10^{-3}}$ \quad 1M\\$=%s$ %s \quad 1A' % (ig(v6), V), '1M+1A'),
    P(2, 3, r'一個人站在感應器下，回聲在 4.4 ms 後收到。取聲速為 340 %s，求這人的身高。' % V, r'A person stands below the sensor and the echo returns after 4.4 ms. Taking the speed of sound as 340 %s, find the height of the person.' % V,
      r'感應器至頭頂 $=\dfrac{340\times4.4\times10^{-3}}{2}=%s$ m \quad 1M\\身高 $=2.50-%s=%s$ m \quad 1A' % (sf(340 * tp6 / 2), sf(340 * tp6 / 2), sf(hp6)),
      r'Sensor to head $=\dfrac{340\times4.4\times10^{-3}}{2}=%s$ m \quad 1M\\height $=2.50-%s=%s$ m \quad 1A' % (sf(340 * tp6 / 2), sf(340 * tp6 / 2), sf(hp6)), '1M+1A'),
    P(1, 2, r'若室內溫度升高，聲速增加，但感應器仍用 340 %s 計算。量得的身高會偏高還是偏低？解釋。' % V, r'If the room temperature rises, the speed of sound increases, but the sensor still uses 340 %s. Will the measured height be too large or too small? Explain.' % V,
      r'回聲時間較短，用 340 計得的感應器至頭頂距離較短，所以身高偏高 \quad 1', r'The echo time is shorter, so the sensor-to-head distance calculated with 340 is too small and the height is too large \quad 1', '1')],
   fig=tuple(fr6))

# R-SQ7 易：動物可聽範圍（附表）
l7 = 340 / 14
sq(1, r'下表列出四種動物大約可聽到的聲音頻率範圍。空氣中的聲速為 340 %s。' % V,
   r'The table shows the approximate hearing ranges of four animals. The speed of sound in air is 340 %s.' % V,
   [P(1, 2, r'哪一種動物可以聽到 50 kHz 的聲音？', r'Which animal can hear a 50 kHz sound?', r'蝙蝠 \quad 1', r'The bat \quad 1', '1'),
    P(1, 2, r'哪一種動物可以聽到 15 Hz 的次聲波？', r'Which animal can hear infrasound of 15 Hz?', r'大象 \quad 1', r'The elephant \quad 1', '1'),
    P(2, 3, r'求大象可聽到的最低頻率聲音在空氣中的波長。', r'Find the wavelength in air of the lowest-frequency sound the elephant can hear.',
      r'$\lambda=\dfrac{340}{14}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l7), r'$\lambda=\dfrac{340}{14}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l7), '1M+1A'),
    P(1, 2, r'一隻狗聽到主人吹的 30 kHz 狗哨，但主人自己聽不到。解釋原因。', r'A dog hears a 30 kHz dog whistle blown by its owner, but the owner cannot hear it. Explain.',
      r'30 kHz 在狗的可聽範圍內，但高於人的上限 20 kHz \quad 1', r'30 kHz is within the dog’s range but above the human upper limit of 20 kHz \quad 1', '1')],
   fig=trng)

# R-SQ8 難：超聲波進入不同組織（附表）
f8u = 4.0e6
tsq_r8 = table([(('介質', 'medium'), [('啫喱', 'gel'), ('軟組織', 'soft tissue'), ('骨', 'bone')]),
                (('聲速 / m s$^{-1}$', 'speed / m s$^{-1}$'), ['1500', '1540', '4080'])], hw=3.2, cw=1.8)
lt8 = 1540 / f8u; lb8 = 4080 / f8u
sq(3, r'一部掃描儀發出頻率為 4.0 MHz 的超聲波，依次經過啫喱、軟組織和骨。下表列出超聲波在這些介質中的速率。',
   r'A scanner emits ultrasound of frequency 4.0 MHz, which passes through gel, soft tissue and bone in turn. The table shows the speed of ultrasound in these media.',
   [P(2, 3, r'求超聲波在軟組織中的波長。', r'Find the wavelength of the ultrasound in soft tissue.',
      r'$\lambda=\dfrac{1540}{4.0\times10^6}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lt8), r'$\lambda=\dfrac{1540}{4.0\times10^6}$ \quad 1M\\$=%s$ m \quad 1A' % sci(lt8), '1M+1A'),
    P(2, 3, r'超聲波由軟組織進入骨時，它的頻率、速率和波長各有甚麼改變？', r'When the ultrasound passes from soft tissue into bone, how do its frequency, speed and wavelength change?',
      r'頻率不變 \quad 1\\速率增加，波長增加（至 $%s$ m） \quad 1' % sci(lb8), r'Frequency unchanged \quad 1\\speed and wavelength increase (to $%s$ m) \quad 1' % sci(lb8), '1+1'),
    P(2, 3, r'醫生想得到更細緻的影像。他應該把超聲波的頻率調高還是調低？解釋。', r'The doctor wants a more detailed image. Should the ultrasound frequency be raised or lowered? Explain.',
      r'調高頻率 \quad 1\\波長較短，衍射較少，可以分辨較細小的結構 \quad 1', r'Raise the frequency \quad 1\\The wavelength becomes shorter with less diffraction, so smaller structures can be resolved \quad 1', '1+1')],
   fig=tsq_r8)

# R-SQ9 易：超聲波清洗器（附圖）
fr9 = []
for i in range(2):
    b = r'\fill[gray!15] (0,0) rectangle (4.0,1.9); \draw[thick] (0,2.4) -- (0,0) -- (4.0,0) -- (4.0,2.4);'
    b += r'\node[font=\footnotesize] at (3.4,1.6) {%s};' % ('水', 'water')[i]
    b += r'\draw[thick] (1.0,1.0) circle (0.3) (1.75,1.0) circle (0.3); \draw[thick] (1.3,1.0) -- (1.45,1.0) (0.7,1.0) -- (0.35,1.2) (2.05,1.0) -- (2.4,1.2);'
    b += r'\node[font=\footnotesize] at (1.4,1.55) {%s};' % ('眼鏡', 'glasses')[i]
    for x in (0.8, 2.0, 3.2):
        b += r'\fill (%.2f,0) rectangle (%.2f,-0.25);' % (x - 0.3, x + 0.3)
        b += r'\draw (%.3f,0.12) arc (160:20:0.3) (%.3f,0.3) arc (160:20:0.3);' % (x - 0.282, x - 0.282)
    b += r'\node[below,font=\footnotesize] at (2.0,-0.3) {%s};' % ('超聲波發生器', 'ultrasound transducers')[i]
    fr9.append(tz(b))
l9 = 1500 / 40e3
sq(1, r'下圖顯示一個超聲波清洗器。槽底的發生器令水中產生 40 kHz 的超聲波，把眼鏡上的污垢震脫。水中的聲速為 1500 %s。' % V,
   r'The figure shows an ultrasonic cleaner. Transducers at the bottom of the tank produce 40 kHz ultrasound in the water, which shakes the dirt off a pair of glasses. The speed of sound in water is 1500 %s.' % V,
   [P(1, 2, r'為何 40 kHz 的聲波稱為超聲波？', r'Why is a 40 kHz sound wave called ultrasound?', r'頻率高於人耳可聽上限 20 kHz \quad 1', r'Its frequency is above the upper limit of hearing, 20 kHz \quad 1', '1'),
    P(2, 3, r'求超聲波在水中的波長。', r'Find the wavelength of the ultrasound in water.',
      r'$\lambda=\dfrac{1500}{40\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(l9), r'$\lambda=\dfrac{1500}{40\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(l9), '1M+1A'),
    P(1, 2, r'超聲波怎樣把污垢震脫？', r'How does the ultrasound shake off the dirt?',
      r'超聲波令水粒子及污垢高頻率地振動，污垢因而鬆脫 \quad 1', r'The ultrasound makes the water particles and the dirt vibrate at high frequency, loosening the dirt \quad 1', '1')],
   fig=tuple(fr9))

# R-SQ10 難：蝙蝠飛向牆
vb, t10 = 5.0, 0.10
d10b = (340 * t10 + vb * t10) / 2
sq(3, r'一隻蝙蝠以 5.0 %s 的速率飛向一幅牆，飛行期間發出一個 40 kHz 的超聲波脈衝，0.10 s 後收到牆的回聲。空氣中的聲速為 340 %s。' % (V, V),
   r'A bat flies towards a wall at 5.0 %s. During the flight it emits a 40 kHz ultrasound pulse and receives the echo from the wall 0.10 s later. The speed of sound in air is 340 %s.' % (V, V),
   [P(1, 2, r'為何發出脈衝時蝙蝠與牆的距離不等於 $\dfrac{340\times0.10}{2}$？', r'Why is the distance between the bat and the wall when the pulse is emitted not equal to $\dfrac{340\times0.10}{2}$?',
      r'蝙蝠在這段時間內飛近了牆，回程的路程較去程短 \quad 1', r'The bat moves closer to the wall during this time, so the return path is shorter than the outward path \quad 1', '1'),
    P(3, 4, r'求發出脈衝時蝙蝠與牆的距離。', r'Find the distance between the bat and the wall when the pulse is emitted.',
      r'蝙蝠飛了 $5.0\times0.10=0.50$ m \quad 1M\\$2d-0.50=340\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d10b),
      r'The bat flies $5.0\times0.10=0.50$ m \quad 1M\\$2d-0.50=340\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d10b), '1M+1M+1A'),
    P(1, 2, r'牆反射回來的超聲波頻率是否仍是 40 kHz？（不考慮蝙蝠的運動對頻率的影響）', r'Is the frequency of the ultrasound reflected by the wall still 40 kHz? (Ignore any effect of the bat’s motion on frequency.)',
      r'是，反射不會改變頻率 \quad 1', r'Yes, reflection does not change the frequency \quad 1', '1')])

# ---------------- range S（7） ----------------
s(1, 2, 3, r'一個超聲波發射器發出 28 kHz 的超聲波。空氣中的聲速為 340 %s。求超聲波在空氣中的波長。' % V,
  r'An ultrasound transmitter emits ultrasound of 28 kHz. The speed of sound in air is 340 %s. Find its wavelength in air.' % V,
  r'$\lambda=\dfrac{340}{28\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(340 / 28e3),
  r'$\lambda=\dfrac{340}{28\times10^3}$ \quad 1M\\$=%s$ m \quad 1A' % sci(340 / 28e3))

s(1, 2, 3, r'某聲波在空氣中的波長是 8.5 mm。空氣中的聲速為 340 %s。求它的頻率，並判斷人耳能否聽到。' % V,
  r'A sound wave has a wavelength of 8.5 mm in air. The speed of sound in air is 340 %s. Find its frequency and state whether the human ear can hear it.' % V,
  r'$f=\dfrac{340}{8.5\times10^{-3}}=%s$ Hz \quad 1A\\高於 20 kHz，是超聲波，人耳聽不到 \quad 1' % sci(340 / 8.5e-3, 2),
  r'$f=\dfrac{340}{8.5\times10^{-3}}=%s$ Hz \quad 1A\\above 20 kHz, so it is ultrasound and cannot be heard \quad 1' % sci(340 / 8.5e-3, 2))

s(2, 2, 3, r'一艘船的聲納發出超聲波脈衝，0.30 s 後收到海床的回聲。海水中的聲速為 1500 %s。求海床的深度。' % V,
  r'The sonar of a ship emits an ultrasound pulse and receives the echo from the seabed 0.30 s later. The speed of sound in sea water is 1500 %s. Find the depth of the seabed.' % V,
  r'$2d=1500\times0.30$ \quad 1M\\$d=%s$ m \quad 1A' % ig(1500 * 0.30 / 2),
  r'$2d=1500\times0.30$ \quad 1M\\$d=%s$ m \quad 1A' % ig(1500 * 0.30 / 2))

s(2, 2, 3, r'超聲波探頭貼著皮膚發出一個脈衝，80 $\mu$s 後收到一塊骨頭表面的回聲。超聲波在人體組織中的速率為 1540 %s。求骨頭表面在皮膚下多深。' % V,
  r'An ultrasound probe on the skin emits a pulse and receives the echo from the surface of a bone 80 $\mu$s later. The speed of ultrasound in body tissue is 1540 %s. Find the depth of the bone surface below the skin.' % V,
  r'$2d=1540\times80\times10^{-6}$ \quad 1M\\$d=%s$ m（%s cm） \quad 1A' % (sf(1540 * 80e-6 / 2), sf(1540 * 80e-6 / 2 * 100)),
  r'$2d=1540\times80\times10^{-6}$ \quad 1M\\$d=%s$ m (%s cm) \quad 1A' % (sf(1540 * 80e-6 / 2), sf(1540 * 80e-6 / 2 * 100)))

s(2, 3, 4, r'潛水員在水中可聽到頻率為 20 Hz 至 20 kHz 的聲音。水中的聲速為 1500 %s。求這些聲音在水中的波長範圍。' % V,
  r'A diver under water can hear sounds of 20 Hz to 20 kHz. The speed of sound in water is 1500 %s. Find the range of wavelengths of these sounds in water.' % V,
  r'用 $\lambda=\dfrac{v}{f}$ \quad 1M\\最長 $=\dfrac{1500}{20}=75$ m \quad 1A\\最短 $=\dfrac{1500}{20000}=0.075$ m \quad 1A',
  r'Using $\lambda=\dfrac{v}{f}$ \quad 1M\\longest $=\dfrac{1500}{20}=75$ m \quad 1A\\shortest $=\dfrac{1500}{20000}=0.075$ m \quad 1A')

l6 = 1540 / 2.5e6; n6 = 0.050 / l6
s(3, 3, 4, r'頻率為 2.5 MHz 的超聲波在人體組織中傳播，速率為 1540 %s。在 5.0 cm 厚的組織內可容納多少個完整波長？' % V,
  r'Ultrasound of frequency 2.5 MHz travels in body tissue at 1540 %s. How many complete wavelengths fit into a 5.0 cm thickness of tissue?' % V,
  r'$\lambda=\dfrac{1540}{2.5\times10^6}=%s$ m \quad 1M\\數目 $=\dfrac{0.050}{%s}=%s$ \quad 1M\\即約 %d 個完整波長 \quad 1A' % (sci(l6), sci(l6), sf(n6), int(n6)),
  r'$\lambda=\dfrac{1540}{2.5\times10^6}=%s$ m \quad 1M\\number $=\dfrac{0.050}{%s}=%s$ \quad 1M\\i.e. about %d complete wavelengths \quad 1A' % (sci(l6), sci(l6), sf(n6), int(n6)))

h7 = 1500 * (0.140 - 0.050) / 2
s(3, 3, 4, r'魚群探測器發出的超聲波脈衝在 0.050 s 後由魚群反射回來，在 0.140 s 後由海床反射回來。海水中的聲速為 1500 %s。求魚群離海床的高度。' % V,
  r'An ultrasound pulse from a fish finder returns from a shoal of fish after 0.050 s and from the seabed after 0.140 s. The speed of sound in sea water is 1500 %s. Find the height of the shoal above the seabed.' % V,
  r'兩個回聲相隔 $0.140-0.050=0.090$ s \quad 1M\\高度 $=\dfrac{1500\times0.090}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(h7),
  r'The echoes are $0.140-0.050=0.090$ s apart \quad 1M\\height $=\dfrac{1500\times0.090}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(h7))

# =====================================================================
# 課題三：噪音與聽覺保護（MC 16、SQ 10、S 6）
# =====================================================================
T = 'noise'

mc(1, r'聲強級的單位是甚麼？', r'What is the unit of sound intensity level?',
   ('分貝（dB）', 'decibel (dB)'), [('赫茲（Hz）', 'hertz (Hz)'), ('瓦特（W）', 'watt (W)'), ('帕斯卡（Pa）', 'pascal (Pa)')], 'B',
   r'聲強級以分貝（dB）表示。Hz 是頻率的單位；W 是功率的單位；Pa 是壓強的單位。',
   r'Sound intensity level is measured in decibels (dB). Hz is the unit of frequency, W of power and Pa of pressure.')

mc(1, r'環境保護署人員要量度一個地盤附近的噪音水平，應使用下列哪一種儀器？',
   r'An officer wants to measure the noise level near a construction site. Which instrument should be used?',
   ('聲級計', 'a sound level meter'), [('示波器', 'a CRO'), ('信號產生器', 'a signal generator'), ('秒錶', 'a stopwatch')], 'D',
   r'聲級計直接以 dB 顯示聲強級。示波器只顯示信號的波形；信號產生器用來產生信號；秒錶量度時間。',
   r'A sound level meter shows the sound intensity level directly in dB. A CRO shows the waveform; a signal generator produces signals; a stopwatch measures time.')

mc(1, r'某處的聲強級增加了 10 dB。該處的聲強變為原來的多少倍？',
   r'The sound intensity level at a place rises by 10 dB. By what factor does the sound intensity increase?',
   ('10 倍', '10 times'), [('2 倍', '2 times'), ('100 倍', '100 times'), ('1.1 倍', '1.1 times')], 'A',
   r'每增加 10 dB，聲強增加至原來的 10 倍。C：100 倍是增加 20 dB 的情況。',
   r'Every increase of 10 dB multiplies the intensity by 10. C: 100 times corresponds to an increase of 20 dB.')

mc(1, r'電單車在排氣管安裝消音器以減低噪音。這是在哪裡減低噪音？',
   r'A silencer is fitted to the exhaust pipe of a motorcycle to reduce noise. Where is the noise reduced?',
   ('在聲源', 'at the source'), [('在傳播途徑上', 'along the path'), ('在接收者', 'at the receiver'), ('在反射面', 'at a reflecting surface')], 'C',
   r'消音器裝在發出噪音的電單車上，在聲源減低噪音。隔音屏障是在傳播途徑上；耳塞是在接收者處。',
   r'The silencer is on the motorcycle that produces the noise, so the noise is reduced at the source. A noise barrier acts along the path; earplugs act at the receiver.')

mc(1, r'聲級計的讀數為 0 dB，代表甚麼？', r'What does a reading of 0 dB on a sound level meter represent?',
   ('一般人耳剛好可聽到的最微弱聲音', 'the faintest sound a normal ear can just hear'),
   [('完全沒有聲波', 'no sound wave at all'), ('聲音的頻率是零', 'a sound of zero frequency'), ('會損害聽覺的聲音', 'a sound that damages hearing')], 'B',
   r'0 dB 是人耳的聽覺閾，即剛好可聽到的最微弱聲音，並不代表沒有聲波。dB 與頻率無關；會損害聽覺的是很高的聲強級。',
   r'0 dB is the threshold of hearing, the faintest sound that can just be heard; it does not mean no sound wave. dB has nothing to do with frequency; damage is caused by very high levels.')

mc(1, r'下列哪一名人士最需要佩戴耳罩保護聽覺？', r'Which of the following people most needs to wear ear muffs to protect his or her hearing?',
   ('在路上操作風鑽的工人', 'a worker operating a pneumatic drill on a road'),
   [('在圖書館工作的職員', 'a member of staff working in a library'), ('在辦公室打字的文員', 'a clerk typing in an office'), ('在公園散步的長者', 'an elderly person walking in a park')], 'D',
   r'風鑽在近距離的聲強級可超過 100 dB，長時間接觸會損害聽覺，所以工人需要佩戴耳罩。圖書館、辦公室及公園的聲強級遠低於此。',
   r'A pneumatic drill can exceed 100 dB at close range; long exposure damages hearing, so the worker needs ear muffs. Libraries, offices and parks are much quieter.')

mc(2, r'晚上住宅區的聲強級為 40 dB，日間繁忙時為 70 dB。日間的聲強是晚上的多少倍？',
   r'The sound intensity level in a residential area is 40 dB at night and 70 dB during the busy daytime. How many times the night-time intensity is the daytime intensity?',
   '1000', ['30', '1.75', '3'], 'C',
   r'相差 $70-40=30$ dB，即 3 個 10 dB，聲強增加 $10\times10\times10=1000$ 倍。A：直接把 dB 相減；B：直接把 dB 相除；D：只數了 10 dB 的個數。',
   r'The difference is $70-40=30$ dB, i.e. three steps of 10 dB, so the intensity increases by $10\times10\times10=1000$ times. A: simply subtracts the dB values; B: divides the dB values; D: only counts the number of 10 dB steps.')

mc(2, r'一間工場內的機器發出很大的噪音。下列哪些措施可以減少工人受噪音影響？\\(1) 工人佩戴耳罩。\\(2) 在機器底部加裝橡膠墊，減少振動。\\(3) 在工場的牆上鋪上光滑的瓷磚。',
   r'The machines in a workshop make a lot of noise. Which of the following measures can reduce the effect of noise on the workers?\\(1) The workers wear ear muffs.\\(2) Rubber mounts are fitted under the machines to reduce vibration.\\(3) Smooth tiles are put on the walls of the workshop.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'(1) 耳罩在接收者處減低噪音；(2) 橡膠墊減少機器振動，在聲源減低噪音。(3) 光滑堅硬的瓷磚會反射聲音，令噪音更大，錯。',
   r'(1) Ear muffs reduce noise at the receiver; (2) rubber mounts reduce vibration, reducing noise at the source. (3) Smooth hard tiles reflect sound, making it noisier; wrong.')

mc(2, r'某種隔音窗由兩塊玻璃組成，玻璃之間是接近真空的空隙。這種窗的隔音效果特別好，主要原因是',
   r'A type of soundproof window has two panes of glass with a near-vacuum gap between them. The main reason it is very good at blocking sound is that',
   ('聲音不能在真空中傳播。', 'sound cannot travel through a vacuum.'),
   [('真空會吸收聲音的能量。', 'a vacuum absorbs the energy of sound.'), ('聲音在真空中傳播得太快。', 'sound travels too fast in a vacuum.'),
    ('玻璃會把聲音的頻率改變。', 'the glass changes the frequency of the sound.')], 'A',
   r'聲音需要介質傳播，真空中沒有粒子把振動傳下去，所以聲音很難穿過空隙。真空並不「吸收」聲音，聲音在真空中根本不能傳播；玻璃不會改變聲音的頻率。',
   r'Sound needs a medium; in a vacuum there are no particles to pass on the vibration, so sound can hardly cross the gap. A vacuum does not “absorb” sound, sound simply cannot travel in it; the glass does not change the frequency.')

mc(2, r'一名工人佩戴的耳罩可把聲強級減低 20 dB。佩戴耳罩後，到達耳朵的聲強變為原來的',
   r'A worker’s ear muffs reduce the sound intensity level by 20 dB. With the ear muffs on, the intensity reaching the ear becomes',
   (r'$\dfrac{1}{100}$', r'$\dfrac{1}{100}$ of the original'),
   [(r'$\dfrac{1}{20}$', r'$\dfrac{1}{20}$ of the original'), (r'$\dfrac{1}{2}$', r'$\dfrac{1}{2}$ of the original'), (r'$\dfrac{1}{10}$', r'$\dfrac{1}{10}$ of the original')], 'A',
   r'減低 20 dB 即兩個 10 dB，聲強減為 $\dfrac{1}{10}\times\dfrac{1}{10}=\dfrac{1}{100}$。B：把 dB 直接當作倍數；D：只減了 10 dB 的情況。',
   r'A reduction of 20 dB is two steps of 10 dB, so the intensity becomes $\dfrac{1}{10}\times\dfrac{1}{10}=\dfrac{1}{100}$. B: the dB value taken as a factor; D: the case of 10 dB only.')

mc(2, r'工場內一部機器開動時，在工人位置量得 70 dB。若十部相同的機器同時開動（每部在該位置產生相同的聲強），聲級計的讀數是多少？',
   r'When one machine in a workshop is running, the level at a worker’s position is 70 dB. If ten identical machines run together (each giving the same intensity at that position), what is the reading of the sound level meter?',
   '80 dB', ['700 dB', '71 dB', '140 dB'], 'C',
   r'十部機器的總聲強是一部的 10 倍，聲強級增加 10 dB，即 80 dB。A：把 dB 直接乘以 10；B：每部加 0.1 dB 並無根據；D：把兩部的 dB 相加的錯誤想法。',
   r'Ten machines give 10 times the intensity of one, so the level rises by 10 dB to 80 dB. A: the dB value multiplied by 10; B: no basis; D: the wrong idea of adding dB values.')

mc(2, r'錄音室的牆壁鋪上一層厚的發泡膠及軟墊，主要目的是',
   r'The walls of a recording studio are covered with thick foam and soft padding. The main purpose is to',
   ('吸收聲音，減少反射。', 'absorb sound and reduce reflections.'),
   [('反射聲音，令聲音較響。', 'reflect sound to make it louder.'), ('提高聲音的音調。', 'raise the pitch of the sound.'), ('增加聲音的傳播速率。', 'increase the speed of sound.')], 'D',
   r'柔軟多孔的物料吸收聲音，減少回聲和外來的反射噪音。光滑堅硬的表面才會反射聲音；物料不會改變音調或聲速。',
   r'Soft porous materials absorb sound, reducing echoes and reflected noise. Smooth hard surfaces reflect sound; the materials do not change the pitch or the speed of sound.')

f13n = screens([(('X', 'X'), [(sine(2.6, 2.5), 'thick')]), (('Y', 'Y'), [(noisef(3.0, 7), 'thick')])])
mc(2, r'兩個聲音 X 和 Y 經咪高峰以相同設定顯示在示波器上，跡線如下圖所示。下列哪些敘述正確？\\(1) Y 較可能是噪音。\\(2) X 的波形有規律地重複。\\(3) Y 沒有固定的周期。',
   r'Two sounds X and Y are displayed on a CRO via a microphone with the same settings, as shown below. Which statements are correct?\\(1) Y is more likely to be noise.\\(2) The waveform of X repeats regularly.\\(3) Y has no fixed period.',
   st('123'), [st('12'), st('13'), st('2')], 'B',
   r'X 是規律重複的正弦波，是樂音 (2)；Y 的波形雜亂、沒有固定的重複周期 (3)，較可能是噪音 (1)。三項都正確。',
   r'X is a regular repeating sine wave, a musical sound (2); Y is irregular with no fixed repeating period (3), so it is more likely to be noise (1). All are correct.',
   fig=f13n)

mc(2, r'一條公路旁的聲級計讀數為 85 dB。興建隔音屏障後，到達聲級計的聲強減至原來的 $\dfrac{1}{100}$。新的讀數是多少？',
   r'A sound level meter beside a road reads 85 dB. After a noise barrier is built, the intensity reaching the meter falls to $\dfrac{1}{100}$ of the original. What is the new reading?',
   '65 dB', ['83 dB', '0.85 dB', '75 dB'], 'A',
   r'聲強減至 $\dfrac{1}{100}$，即減少兩個 10 dB，$85-20=65$ dB。B：誤把 100 倍當作減 2 dB；C：把 dB 直接除以 100；D：只減 10 dB。',
   r'An intensity of $\dfrac{1}{100}$ means two steps of 10 dB less, $85-20=65$ dB. B: 100 times taken as 2 dB; C: the dB value divided by 100; D: only 10 dB subtracted.')

mc(3, r'聲音 A 的聲強級為 50 dB，聲音 B 為 80 dB。下列哪些敘述正確？\\(1) B 的聲強是 A 的 1000 倍。\\(2) 若 A 的聲強增加至 10 倍，A 的聲強級變為 60 dB。\\(3) B 的聲強是 A 的 30 倍。',
   r'Sound A has an intensity level of 50 dB and sound B 80 dB. Which statements are correct?\\(1) The intensity of B is 1000 times that of A.\\(2) If the intensity of A increases 10 times, its level becomes 60 dB.\\(3) The intensity of B is 30 times that of A.',
   st('12'), [st('1'), st('23'), st('13')], 'D',
   r'相差 30 dB，聲強相差 $10^3=1000$ 倍 (1)，所以 (3) 錯。聲強增至 10 倍即增加 10 dB，$50+10=60$ dB (2)。',
   r'A difference of 30 dB means an intensity ratio of $10^3=1000$ (1), so (3) is wrong. Ten times the intensity adds 10 dB, $50+10=60$ dB (2).')

mc(3, r'主動降噪耳機內的咪高峰收集外面的噪音，耳機再發出另一個聲波，令耳朵聽到的噪音大減。耳機發出的聲波與噪音相比，必須',
   r'In active noise-cancelling headphones, a microphone picks up the outside noise and the headphones then produce another sound wave so that much less noise is heard. Compared with the noise, the sound wave produced must',
   ('頻率相同、振幅相同、反相。', 'have the same frequency and amplitude, and be in antiphase.'),
   [('頻率相同、振幅相同、同相。', 'have the same frequency and amplitude, and be in phase.'),
    ('頻率較高、振幅較大、反相。', 'have a higher frequency and larger amplitude, and be in antiphase.'),
    ('頻率較低、振幅相同、同相。', 'have a lower frequency and the same amplitude, and be in phase.')], 'C',
   r'兩個聲波在耳朵處發生相消干涉，必須頻率相同、振幅相同，而且反相（相差半個周期），才可互相抵消。A：同相會發生相長干涉，噪音更大；B、D：頻率不同不能穩定地抵消。',
   r'For destructive interference at the ear, the two waves must have the same frequency and amplitude and be in antiphase (half a cycle apart). A: in phase gives constructive interference and louder noise; B, D: different frequencies cannot cancel steadily.')

# ---------------- noise SQ（10） ----------------
tn1 = table([(('地點', 'place'), [('圖書館', 'library'), ('課室', 'classroom'), ('辦公室', 'office'), ('繁忙馬路', 'busy road')]),
             (('聲強級 / dB', 'level / dB'), ['30', '50', '60', '80'])], hw=2.6, cw=1.75)
sq(1, r'一名學生用聲級計量度不同地點的聲強級，結果如下表。',
   r'A student uses a sound level meter to measure the sound intensity levels at different places. The results are shown below.',
   [P(1, 2, r'哪一個地點最寧靜？', r'Which place is the quietest?', r'圖書館 \quad 1', r'The library \quad 1', '1'),
    P(2, 3, r'繁忙馬路的聲強是辦公室的多少倍？', r'How many times the intensity in the office is the intensity at the busy road?',
      r'相差 $80-60=20$ dB \quad 1M\\聲強是 $10\times10=100$ 倍 \quad 1A', r'Difference $=80-60=20$ dB \quad 1M\\intensity is $10\times10=100$ times \quad 1A', '1M+1A'),
    P(1, 2, r'辦公室近馬路。建議一個方法減少辦公室內聽到的交通噪音。', r'The office is near the road. Suggest one way to reduce the traffic noise heard in the office.',
      r'例如：安裝雙層玻璃窗／關窗／掛厚窗簾 \quad 1', r'E.g. install double-glazed windows / keep windows closed / hang thick curtains \quad 1', '1')],
   fig=tn1)

sq(2, r'一所學校旁邊有一個地盤，地盤內的打樁機在工人位置產生 95 dB 的噪音。',
   r'There is a construction site next to a school. A pile driver on the site produces 95 dB of noise at the workers’ position.',
   [P(3, 4, r'分別建議一個在聲源、傳播途徑及接收者處減低噪音的方法。', r'Suggest one way each of reducing noise at the source, along the path and at the receiver.',
      r'聲源：使用較寧靜的打樁機／加隔音罩 \quad 1\\途徑：在地盤與學校之間建隔音屏障 \quad 1\\接收者：課室關窗及安裝隔音窗／工人戴耳罩 \quad 1',
      r'Source: use a quieter pile driver / enclose it \quad 1\\Path: build a noise barrier between site and school \quad 1\\Receiver: close classroom windows and fit soundproof windows / workers wear ear muffs \quad 1', '1+1+1'),
    P(2, 3, r'工人佩戴的耳罩令到達耳朵的聲強減至 $\dfrac{1}{100}$。求工人聽到的聲強級。', r'The workers’ ear muffs reduce the intensity reaching the ear to $\dfrac{1}{100}$. Find the sound intensity level heard by the workers.',
      r'$\dfrac{1}{100}$ 即減少 20 dB \quad 1M\\$95-20=75$ dB \quad 1A', r'$\dfrac{1}{100}$ means 20 dB less \quad 1M\\$95-20=75$ dB \quad 1A', '1M+1A'),
    P(1, 2, r'為何長時間在 95 dB 的環境工作而不作保護會有危險？', r'Why is it dangerous to work in a 95 dB environment for long periods without protection?',
      r'長時間接觸高聲強級的聲音會令聽覺永久受損 \quad 1', r'Long exposure to high sound levels can cause permanent hearing damage \quad 1', '1')])

fn3 = []
for i in range(2):
    b = r'\draw[line width=2.2pt] (2.0,0) -- (2.0,3.0); \draw[line width=2.2pt] (3.4,0) -- (3.4,3.0);'
    b += r'\fill[gray!50] (1.8,-0.2) rectangle (3.6,0); \fill[gray!50] (1.8,3.0) rectangle (3.6,3.2);'
    b += r'\node[font=\footnotesize] at (2.7,1.5) {%s};' % ('真空', 'vacuum')[i]
    b += r'\node[font=\footnotesize] at (0.6,2.7) {%s};' % ('室外', 'outside')[i]
    b += r'\node[font=\footnotesize] at (4.8,2.7) {%s};' % ('室內', 'inside')[i]
    b += speaker(0.2, 1.5, 0.8) + arcs(0.9, 1.5, 3, 0.25, 0.25, 35)
    b += r'\node[above,font=\footnotesize] at (2.7,3.2) {%s};' % ('玻璃', 'glass')[i]
    b += r'\draw[->] (2.5,3.3) -- (2.07,2.75); \draw[->] (2.9,3.3) -- (3.33,2.75);'
    b += mic(4.5, 1.5) + r'\node[below,font=\footnotesize] at (4.8,1.25) {%s};' % ('聲級計', 'sound level meter')[i]
    fn3.append(tz(b))
sq(2, r'下圖顯示一扇隔音窗的橫切面，兩塊玻璃之間是接近真空的空隙。室外的揚聲器發出聲音，室內的聲級計量度聲強級。',
   r'The figure shows a cross-section of a soundproof window with a near-vacuum gap between two panes of glass. A loudspeaker outside produces sound and a sound level meter inside measures the level.',
   [P(2, 3, r'解釋為何真空空隙可以大大減少傳入室內的聲音。', r'Explain why the vacuum gap greatly reduces the sound entering the room.',
      r'聲音需要介質傳播 \quad 1\\真空中沒有粒子把振動傳下去，聲音難以穿過空隙 \quad 1',
      r'Sound needs a medium to travel \quad 1\\In a vacuum there are no particles to pass on the vibrations, so sound can hardly cross the gap \quad 1', '1+1'),
    P(1, 2, r'實際上室內仍可聽到微弱的聲音。提出一個可能的原因。', r'In practice a faint sound can still be heard inside. Suggest one possible reason.',
      r'聲音可經窗框（固體）傳入／空隙不是完全真空 \quad 1', r'Sound can pass through the window frame (a solid) / the gap is not a perfect vacuum \quad 1', '1'),
    P(2, 3, r'沒有窗時聲級計讀數為 75 dB，裝上窗後為 45 dB。到達聲級計的聲強減至原來的幾分之幾？', r'Without the window the meter reads 75 dB; with the window it reads 45 dB. To what fraction of the original does the intensity at the meter fall?',
      r'減少 $75-45=30$ dB \quad 1M\\聲強減至 $\dfrac{1}{1000}$ \quad 1A', r'Reduction $=75-45=30$ dB \quad 1M\\intensity falls to $\dfrac{1}{1000}$ \quad 1A', '1M+1A')],
   fig=tuple(fn3))

sq(2, r'一間錄音室的牆壁鋪上厚發泡膠，門是厚重的實心門。錄音室內的背景聲強級為 30 dB。',
   r'The walls of a recording studio are covered with thick foam and the door is thick and solid. The background sound intensity level in the studio is 30 dB.',
   [P(2, 3, r'解釋為何牆壁要鋪上厚發泡膠。', r'Explain why the walls are covered with thick foam.',
      r'柔軟多孔的物料吸收聲音 \quad 1\\減少聲音在牆壁反射（回聲），錄音較清晰 \quad 1', r'Soft porous material absorbs sound \quad 1\\reducing reflections (echoes) from the walls so recordings are clearer \quad 1', '1+1'),
    P(1, 2, r'為何錄音室要用厚重的實心門？', r'Why does the studio use a thick, solid door?',
      r'阻隔外面的聲音傳入（減少聲音穿過門） \quad 1', r'To block sound from outside (less sound passes through the door) \quad 1', '1'),
    P(2, 3, r'一名歌手唱歌時，錄音室內的聲強級為 80 dB。歌聲的聲強是背景的多少倍？', r'When a singer sings, the level in the studio is 80 dB. How many times the background intensity is the intensity of the singing?',
      r'相差 50 dB \quad 1M\\$10^5=100000$ 倍 \quad 1A', r'Difference $=50$ dB \quad 1M\\$10^5=100000$ times \quad 1A', '1M+1A')])

# N-SQ5 難：主動降噪（附圖）
fn5 = screens([(('噪音', 'noise'), [(sine(2.4, 4.0), 'thick')]), (('耳機發出的聲波', 'wave from headphones'), [(sine(2.4, 4.0, math.pi), 'thick,dashed')])], u=0.36)
sq(3, r'主動降噪耳機的咪高峰收集外面的噪音，耳機再發出一個聲波。下圖顯示某一刻噪音及耳機發出的聲波在耳朵處的位移–時間圖（以相同標度顯示）。',
   r'The microphone of noise-cancelling headphones picks up outside noise, and the headphones then produce a sound wave. The figure shows displacement–time graphs of the noise and of the wave from the headphones at the ear (same scales).',
   [P(2, 3, r'寫出兩個聲波的頻率及振幅的關係，以及它們的相位關係。', r'State how the frequencies and amplitudes of the two waves are related, and their phase relationship.',
      r'頻率相同，振幅相同 \quad 1\\反相（相差半個周期） \quad 1', r'Same frequency and same amplitude \quad 1\\in antiphase (half a cycle apart) \quad 1', '1+1'),
    P(2, 3, r'解釋為何戴上耳機的人聽到的噪音大減。', r'Explain why the wearer hears much less noise.',
      r'兩個聲波在耳朵處疊加，發生相消干涉 \quad 1\\合成的振幅接近零 \quad 1', r'The two waves superpose at the ear and interfere destructively \quad 1\\the resultant amplitude is nearly zero \quad 1', '1+1'),
    P(2, 3, r'戴上耳機後，耳朵處的聲強級由 80 dB 減至 60 dB。到達耳朵的聲強減至原來的幾分之幾？', r'With the headphones on, the level at the ear falls from 80 dB to 60 dB. To what fraction of the original does the intensity fall?',
      r'減少 20 dB \quad 1M\\$\dfrac{1}{100}$ \quad 1A', r'A reduction of 20 dB \quad 1M\\$\dfrac{1}{100}$ \quad 1A', '1M+1A')],
   fig=fn5)

tn6 = table([(('時間', 'time'), ['07:00', '09:00', '13:00', '23:00']),
             (('聲強級 / dB', 'level / dB'), ['55', '75', '65', '45'])], hw=2.6, cw=1.5)
sq(2, r'一名學生在學校門口量度一天內不同時間的聲強級，結果如下表。',
   r'A student measures the sound intensity level at the school gate at different times of a day. The results are shown below.',
   [P(1, 2, r'在哪一個時間的聲強是 23:00 時的 100 倍？', r'At what time is the intensity 100 times that at 23:00?',
      r'13:00（$65-45=20$ dB） \quad 1', r'13:00 ($65-45=20$ dB) \quad 1', '1'),
    P(2, 3, r'09:00 的聲強是 07:00 的多少倍？', r'How many times the intensity at 07:00 is the intensity at 09:00?',
      r'相差 20 dB \quad 1M\\100 倍 \quad 1A', r'Difference $=20$ dB \quad 1M\\100 times \quad 1A', '1M+1A'),
    P(1, 2, r'提出一個 09:00 聲強級最高的可能原因。', r'Suggest a possible reason why the level is highest at 09:00.',
      r'上學／上班的繁忙時間，交通及人流最多 \quad 1', r'It is the rush hour with the most traffic and people \quad 1', '1'),
    P(1, 2, r'一名學生說：「75 dB 只比 65 dB 大一點點，所以兩者的聲強差不多。」他說得對嗎？解釋。', r'A student says, “75 dB is only a little more than 65 dB, so the intensities are about the same.” Is he right? Explain.',
      r'不對；增加 10 dB 即聲強增至 10 倍 \quad 1', r'No; an increase of 10 dB means 10 times the intensity \quad 1', '1')],
   fig=tn6)

sq(1, r'長時間接觸很大的聲音會損害聽覺。',
   r'Long exposure to very loud sound can damage hearing.',
   [P(2, 3, r'舉出兩種保護聽覺的用具。', r'Name two devices for protecting hearing.', r'耳塞 \quad 1\\耳罩 \quad 1', r'Earplugs \quad 1\\ear muffs \quad 1', '1+1'),
    P(1, 2, r'舉出一個在日常生活中可能損害聽覺的情況。', r'Give one everyday situation that may damage hearing.',
      r'例如：長時間用耳筒以很大音量聽音樂／在演唱會靠近揚聲器 \quad 1', r'E.g. listening to music through earphones at high volume for long / standing near loudspeakers at a concert \quad 1', '1'),
    P(2, 3, r'一部機器在工人位置產生 100 dB 的聲音。工人戴上可減低 30 dB 的耳罩後，到達耳朵的聲強級是多少？聲強減至原來的幾分之幾？', r'A machine produces 100 dB at a worker’s position. The worker wears ear muffs that reduce the level by 30 dB. What level reaches the ear, and to what fraction does the intensity fall?',
      r'$100-30=70$ dB \quad 1\\聲強減至 $\dfrac{1}{1000}$ \quad 1', r'$100-30=70$ dB \quad 1\\the intensity falls to $\dfrac{1}{1000}$ \quad 1', '1+1')])

sq(2, r'一間學校的飯堂牆壁及地面都是光滑的瓷磚，午膳時非常嘈吵，聲級計讀數為 70 dB。',
   r'The walls and floor of a school canteen are covered with smooth tiles. It is very noisy at lunchtime and a sound level meter reads 70 dB.',
   [P(2, 3, r'解釋為何光滑的瓷磚令飯堂更嘈吵。', r'Explain why the smooth tiles make the canteen noisier.',
      r'堅硬光滑的表面把大部分聲音反射 \quad 1\\反射的聲音與原來的聲音疊加，聲音持續較久，令室內更嘈吵 \quad 1',
      r'Hard smooth surfaces reflect most of the sound \quad 1\\the reflected sound adds to the original and lingers, making the room noisier \quad 1', '1+1'),
    P(2, 3, r'建議兩個方法減低飯堂的噪音。', r'Suggest two ways to reduce the noise in the canteen.',
      r'例如：在天花或牆上安裝吸音板 \quad 1\\在椅腳加膠墊／掛布簾 \quad 1', r'E.g. install sound-absorbing panels on the ceiling or walls \quad 1\\fit rubber pads to chair legs / hang fabric curtains \quad 1', '1+1'),
    P(1, 2, r'改善後，讀數降至 60 dB。聲強減至原來的幾分之幾？', r'After the improvements the reading falls to 60 dB. To what fraction of the original does the intensity fall?',
      r'$\dfrac{1}{10}$ \quad 1', r'$\dfrac{1}{10}$ \quad 1', '1')])

sq(3, r'一間工場內，一部機器開動時在工人位置量得 70 dB。每部相同的機器在該位置產生相同的聲強。為保障聽覺，工人耳朵處的聲強級不應超過 85 dB。',
   r'In a factory, one running machine gives 70 dB at a worker’s position. Each identical machine gives the same intensity at that position. To protect hearing, the level at the worker’s ear should not exceed 85 dB.',
   [P(2, 3, r'工場其後同時開動 10 部機器。求工人位置的聲強級，並解釋。', r'Later 10 machines run together. Find the level at the worker’s position and explain.',
      r'總聲強是一部的 10 倍 \quad 1\\聲強級增加 10 dB，即 80 dB \quad 1', r'The total intensity is 10 times that of one machine \quad 1\\so the level rises by 10 dB to 80 dB \quad 1', '1+1'),
    P(1, 2, r'要多少部機器同時開動，聲強級才會達到 90 dB？', r'How many machines must run together for the level to reach 90 dB?',
      r'90 dB 比 70 dB 高 20 dB，聲強是 100 倍，即 100 部 \quad 1', r'90 dB is 20 dB above 70 dB, i.e. 100 times the intensity, so 100 machines \quad 1', '1'),
    P(2, 3, r'在 90 dB 的情況下，工人戴上令聲強減至 $\dfrac{1}{100}$ 的耳塞。這樣足夠保障聽覺嗎？解釋。', r'At 90 dB, the worker wears earplugs that reduce the intensity to $\dfrac{1}{100}$. Is this enough to protect hearing? Explain.',
      r'$\dfrac{1}{100}$ 即減少 20 dB，耳朵處為 $90-20=70$ dB \quad 1\\低於 85 dB，足夠 \quad 1', r'$\dfrac{1}{100}$ means 20 dB less, so the ear receives $90-20=70$ dB \quad 1\\which is below 85 dB, so it is enough \quad 1', '1+1')])

fn10 = screens([(('P', 'P'), [(noisef(2.8, 23), 'thick')]), (('Q', 'Q'), [(comp(2.6, 3.0, [(1, 1, 0), (2, 0.4, 0.8)]), 'thick')])])
sq(2, r'下圖顯示兩個聲音 P 和 Q 經咪高峰以相同設定在示波器上的跡線。其中一個是電鑽的噪音，另一個是長笛的樂音。',
   r'The figure shows the traces of two sounds P and Q on a CRO via a microphone with the same settings. One is the noise of an electric drill and the other is a musical note of a flute.',
   [P(2, 3, r'哪一個是電鑽的噪音？解釋你的答案。', r'Which one is the noise of the drill? Explain your answer.',
      r'P \quad 1\\P 的波形雜亂、沒有規律地重複（沒有固定周期） \quad 1', r'P \quad 1\\P’s waveform is irregular and does not repeat (no fixed period) \quad 1', '1+1'),
    P(1, 2, r'Q 的波形每 3 格重複一次，時基為 0.5 ms/div。求長笛樂音的頻率。', r'Q’s waveform repeats every 3 divisions and the time base is 0.5 ms/div. Find the frequency of the flute note.',
      r'$T=1.5$ ms，$f=%s$ Hz \quad 1' % ig(1 / 1.5e-3), r'$T=1.5$ ms, $f=%s$ Hz \quad 1' % ig(1 / 1.5e-3), '1'),
    P(1, 2, r'電鑽的聲強級為 100 dB。若工人與電鑽的距離增加，令聲強減至原來的 $\dfrac{1}{10}$，聲強級是多少？', r'The level of the drill is 100 dB. If the worker moves farther away so that the intensity falls to $\dfrac{1}{10}$, what is the level?',
      r'$100-10=90$ dB \quad 1', r'$100-10=90$ dB \quad 1', '1')],
   fig=fn10)

# ---------------- noise S（6） ----------------
s(1, 2, 3, r'某處的聲強級由 50 dB 增至 70 dB。聲強變為原來的多少倍？',
  r'The sound intensity level at a place rises from 50 dB to 70 dB. By what factor does the intensity increase?',
  r'增加 20 dB \quad 1M\\聲強變為 $10\times10=100$ 倍 \quad 1A', r'An increase of 20 dB \quad 1M\\the intensity becomes $10\times10=100$ times \quad 1A')

s(1, 2, 3, r'一個聲音的聲強級為 40 dB。若聲強增加至原來的 1000 倍，新的聲強級是多少？',
  r'A sound has an intensity level of 40 dB. If its intensity increases to 1000 times, what is the new level?',
  r'$1000=10^3$，增加 30 dB \quad 1M\\$40+30=70$ dB \quad 1A', r'$1000=10^3$, an increase of 30 dB \quad 1M\\$40+30=70$ dB \quad 1A')

s(2, 2, 3, r'一名工人在 95 dB 的環境工作，戴上耳塞後到達耳朵的聲強減至原來的 $\dfrac{1}{10}$。求到達耳朵的聲強級。',
  r'A worker works in a 95 dB environment. With earplugs, the intensity reaching the ear falls to $\dfrac{1}{10}$. Find the level reaching the ear.',
  r'$\dfrac{1}{10}$ 即減少 10 dB \quad 1M\\$95-10=85$ dB \quad 1A', r'$\dfrac{1}{10}$ means 10 dB less \quad 1M\\$95-10=85$ dB \quad 1A')

s(2, 2, 3, r'一部吸塵機在某位置產生 65 dB 的聲音。若十部相同的吸塵機同時開動（每部在該位置產生相同的聲強），求該位置的聲強級。',
  r'A vacuum cleaner produces 65 dB at a certain position. If ten identical vacuum cleaners run together (each giving the same intensity there), find the level at that position.',
  r'總聲強是一部的 10 倍 \quad 1M\\$65+10=75$ dB \quad 1A', r'The total intensity is 10 times that of one \quad 1M\\$65+10=75$ dB \quad 1A')

s(2, 2, 3, r'演唱會現場的聲強級為 110 dB，正常交談為 60 dB。演唱會的聲強是交談的多少倍？',
  r'The level at a concert is 110 dB and normal conversation is 60 dB. How many times the intensity of conversation is the intensity at the concert?',
  r'相差 50 dB \quad 1M\\$10^5=100000$ 倍 \quad 1A', r'Difference $=50$ dB \quad 1M\\$10^5=100000$ times \quad 1A')

s(3, 3, 4, r'一部機器在工人位置產生 72 dB。工場同時開動 100 部相同的機器。若要令工人耳朵處的聲強級不超過 82 dB，耳罩最少要把聲強減至原來的幾分之幾？',
  r'One machine gives 72 dB at a worker’s position. The factory runs 100 identical machines together. If the level at the worker’s ear must not exceed 82 dB, to what fraction must the ear muffs at least reduce the intensity?',
  r'100 部 → 聲強 100 倍，$72+20=92$ dB \quad 1M\\需減少 $92-82=10$ dB \quad 1M\\聲強最少減至 $\dfrac{1}{10}$ \quad 1A',
  r'100 machines → 100 times the intensity, $72+20=92$ dB \quad 1M\\a reduction of $92-82=10$ dB is needed \quad 1M\\the intensity must fall to at most $\dfrac{1}{10}$ \quad 1A')


def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    alloc = {'char': (17, 10, 7), 'range': (17, 10, 7), 'noise': (16, 10, 6)}
    for t, (a, b_, c) in alloc.items():
        got = tuple(sum(1 for q in Q if q['topic'] == t and q['kind'] == k) for k in ('MC', 'SQ', 'S'))
        assert got == (a, b_, c), (t, got)
    for opts, cor, let in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    for q in Q:
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert q['marks'] in (2, 3)
        txt = str(q)
        assert '上題' not in txt and '<br' not in txt
    dif = Counter(q['diff'] for q in Q)
    assert 25 <= dif[1] <= 35 and 45 <= dif[2] <= 55 and 15 <= dif[3] <= 25, dif
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= v <= 15 for v in ans.values()) and len(ans) == 4, ans
    nfig = sum(1 for q in Q if 'fig' in q or 'fig_zh' in q)
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert sqfig >= 15, sqfig
    return kinds, dif, ans, nfig, sqfig


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
