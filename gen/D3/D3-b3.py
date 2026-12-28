# D3 新題（批次 D3-b3）：斷路與短路、電錶
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批不用溫度計／燈泡圖像，電路圖的燈用電路符號）

TOPICS = {
    'fault': {'zh': '斷路與短路', 'en': 'Open and short circuits'},
    'meters': {'zh': '電錶', 'en': 'Meters'},
}
FA, ME = 'fault', 'meters'


# ---------------- 數字格式 ----------------
def sf(x, n=2):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
    from decimal import Decimal, ROUND_HALF_UP
    if abs(x) < 1e-12:
        return '0'
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if abs(v) >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (max(d, 0), v)


def U(x, unit, n=2):
    return '%s %s' % (sf(x, n), unit)


OM = r'$\Omega$'


def om(x, n=2):
    return r'%s $\Omega$' % sf(x, n)


# =====================================================================
# 電路：描述 → 圖（circuitikz）＋ 網絡求解（MNA）
# =====================================================================
# 元件 E(kind, id, val, lab)：kind = 'L' 燈、'R' 電阻器、'A' 安培計、'V' 伏特計、'S' 開關、'W' 導線
# blocks：底行由左至右；每項是元件，或 ('par', [支路1, 支路2, ...])，支路是元件列表（第一條支路在底行，其餘向下）
# above：[(kind, id, i, j, level, val)] 跨接第 i 至第 j 個 block（伏特計、開關、導線），畫在底行上方
class E:
    def __init__(self, kind, id, val=None, lab=None, show=None):
        if kind == 'W' and show is None and lab:
            show, lab = lab, ''
        self.kind, self.id, self.val = kind, id, val
        self.lab = lab if lab is not None else id
        self.show = show


def Lp(id, val=None, lab=None):
    return E('L', id, val, lab)


def Rs(id, val=None, lab=None):
    return E('R', id, val, lab)


def Am(id='A', val=0.0, lab=None):
    return E('A', id, val, lab)


def Vm(id='V', val=None, lab=None):
    return E('V', id, val, lab)


def Sw(id='S', lab=None):
    return E('S', id, None, lab)


def Wi(id, show=None):
    return E('W', id, None, '', show)


PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
EW = 1.7    # 元件寬
BG = 1.35   # 並聯支路間距
LEAD = 0.45


def _tok(e, below=False):
    k = {'R': 'R', 'L': 'lamp', 'A': 'rmeter,t=A', 'V': 'rmeter,t=V', 'S': 'nos', 'W': 'short'}[e.kind]
    lab = e.lab
    if e.kind in ('A', 'V') and lab in ('A', 'V'):
        lab = ''
    if lab:
        k += ',%s={%s}' % ('l_' if below else 'l', lab)
    return k


class Circ:
    def __init__(self, blocks, above=(), cell='', r=None, rlab='$r$', mainA=None, mainS=None, cellV=None,
                 nodes=None, extra='', H=None, wscale=1.0, pm=False, links=(), bg=None, mg=None):
        self.blocks, self.above = blocks, list(above)
        self.cell, self.r, self.rlab, self.mainA, self.mainS, self.cellV = cell, r, rlab, mainA, mainS, cellV
        self.nodes, self.extra, self.H, self.ws, self.pm = nodes or {}, extra, H, wscale, pm
        self.links = list(links)
        self.bg = bg or BG
        self.mg = (0.55 if above else 0.0) if mg is None else mg

    # ---------- 圖 ----------
    def _layout(self):
        ew = EW * self.ws
        mg = self.mg
        if self.r is not None:
            w0 = sum((max(len(br) for br in b[1]) * ew + 2 * LEAD) if isinstance(b, tuple) else ew for b in self.blocks)
            if w0 + 2 * mg < 5.0:
                mg = (5.0 - w0) / 2
                self.mg = mg
        xs = [mg]
        for b in self.blocks:
            if isinstance(b, tuple):
                n = max(len(br) for br in b[1])
                xs.append(xs[-1] + n * ew + 2 * LEAD)
            else:
                xs.append(xs[-1] + ew)
        return xs, ew

    def _pos0(self, p, xs):
        k, i, j = p
        return (xs[k] + LEAD, -self.bg * i)

    def fig(self):
        xs, ew = self._layout()
        Wd = xs[-1] + self.mg
        lv = max([a[4] for a in self.above] + [0])
        H = self.H or (1.15 * lv + 1.25 if lv else 1.9)
        out = PIC
        self._pos = {}
        dots = []
        if self.mg:
            out += r'\draw (0,0) -- (%.3f,0) (%.3f,0) -- (%.3f,0);' % (xs[0], xs[-1], Wd)
        low = 0.0
        for k, b in enumerate(self.blocks):
            x0, x1 = xs[k], xs[k + 1]
            if isinstance(b, tuple):
                a, c = x0 + LEAD, x1 - LEAD
                out += r'\draw (%.3f,0) -- (%.3f,0) (%.3f,0) -- (%.3f,0);' % (x0, a, c, x1)
                nb = len(b[1])
                yb = -self.bg * (nb - 1)
                low = min(low, yb)
                out += r'\draw (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (a, a, yb, c, c, yb)
                dots += [(a, 0), (c, 0)] if nb > 1 else []
                for i, br in enumerate(b[1]):
                    y = -self.bg * i
                    n = len(br)
                    seg = (c - a) / n
                    for j, e in enumerate(br):
                        out += r'\draw (%.3f,%.3f) to[%s] (%.3f,%.3f);' % (a + j * seg, y, _tok(e, below=(i > 0)), a + (j + 1) * seg, y)
                        self._pos[(k, i, j)] = (a + (j + 1) * seg, y)
                        if e.kind == 'W' and e.show:
                            out += r'\fill (%.3f,%.3f) circle (1.5pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (
                                a + (j + 0.5) * seg, y, 'below' if i > 0 else 'above', a + (j + 0.5) * seg, y, e.show)
            else:
                out += r'\draw (%.3f,0) to[%s] (%.3f,0);' % (x0, _tok(b), x1)
                if b.kind == 'W' and b.show:
                    out += r'\fill (%.3f,0) circle (1.5pt); \node[above,inner sep=2pt] at (%.3f,0) {%s};' % ((x0 + x1) / 2, (x0 + x1) / 2, b.show)
        for (kind, id, p1, p2, val, *dy) in self.links:
            (xa, ya), (xb, yb) = self._pos.get(p1) or self._pos0(p1, xs), self._pos.get(p2) or self._pos0(p2, xs)
            e = E(kind, id, None, None)
            if dy:
                out += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) to[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, ya, xa, ya + dy[0], _tok(e), xb, ya + dy[0], xb, yb)
            else:
                out += r'\draw (%.3f,%.3f) to[%s] (%.3f,%.3f);' % (xa, ya, _tok(e), xb, yb)
            dots += [(xa, ya), (xb, yb)]
        for (kind, id, i, j, level, *rest) in self.above:
            xa, xb = xs[i], xs[j + 1]
            y = 1.15 * level
            e = E(kind, id, None, rest[1] if len(rest) > 1 else None)
            if kind == 'V' and e.lab == id and id == 'V':
                e.lab = ''
            out += r'\draw (%.3f,0) -- (%.3f,%.3f) to[%s] (%.3f,%.3f) -- (%.3f,0);' % (xa, xa, y, _tok(e), xb, y, xb)
            dots += [(xa, 0), (xb, 0)]
        # 頂行：電池（及內阻、開關）
        top = r'\draw (0,%.3f) ' % H
        cx = Wd / 2
        parts = []
        if self.mainS:
            parts.append(('S', self.mainS))
        if self.r is not None:
            cw = 1.1
            bx0 = cx - 1.25
            out += r'\draw (0,%.3f) -- (%.3f,%.3f) to[battery1] (%.3f,%.3f) to[R,l={%s}] (%.3f,%.3f) -- (%.3f,%.3f);' % (
                H, bx0, H, bx0 + cw, H, self.rlab, bx0 + 2.5, H, Wd if not self.mainS else Wd - 1.9, H)
            out += r'\draw[dashed] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (bx0 - 0.15, H - 0.55, bx0 + 2.65, H + 0.95)
            if self.cell:
                out += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (bx0 + cw / 2, H + 0.3, self.cell)
            if self.mainS:
                out += r'\draw (%.3f,%.3f) to[nos,l={%s}] (%.3f,%.3f);' % (Wd - 1.9, H, self.mainS, Wd, H)
        else:
            if self.mainS:
                m = Wd * 0.45
                out += r'\draw (0,%.3f) to[battery1] (%.3f,%.3f) to[nos,l={%s}] (%.3f,%.3f) -- (%.3f,%.3f);' % (H, m, H, self.mainS, min(m + 1.8, Wd), H, Wd, H)
                bxc = m / 2
            else:
                out += r'\draw (0,%.3f) to[battery1] (%.3f,%.3f);' % (H, Wd, H)
                bxc = Wd / 2
            if self.cell:
                out += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (bxc, H + 0.32, self.cell)
            if self.pm:
                out += r'\node at (%.3f,%.3f) {$+$}; \node at (%.3f,%.3f) {$-$};' % (bxc - 0.45, H + 0.4, bxc + 0.45, H + 0.4) if not self.cell else ''
        if self.cellV:
            ytop = H + (1.6 if self.r is not None else 1.25)
            xa, xb = (cx - 1.65, cx + 1.65) if self.r is not None else (0.35, Wd - 0.35)
            out += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) to[rmeter,t=V] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, H, xa, ytop, xb, ytop, xb, H)
            dots += [(xa, H), (xb, H)]
        # 左、右直線
        if self.mainA:
            e = self.mainA if isinstance(self.mainA, E) else Am(self.mainA)
            out += r'\draw (0,%.3f) to[%s] (0,0);' % (H, _tok(e, below=True))
        else:
            out += r'\draw (0,%.3f) -- (0,0);' % H
        out += r'\draw (%.3f,%.3f) -- (%.3f,0);' % (Wd, H, Wd)
        for (x, y) in set((round(a, 3), round(b, 3)) for a, b in dots):
            out += r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y)
        for name, (k, pos) in self.nodes.items():
            x = xs[k]
            out += r'\fill (%.3f,0) circle (1.5pt); \node[%s,inner sep=2pt] at (%.3f,0) {%s};' % (x, pos, x, name)
        out += self.extra
        return out + END

    # ---------- 網絡 ----------
    def solve(self, state=None, eps=6.0, defaults=None):
        """state：{id: 'open'/'short'/'closed'/數值(改電阻)}。回傳 {id: (|I|, |V|)} 及節點電勢。"""
        state = dict(state or {})
        els = []   # (id, kind, n1, n2, R or None(=0 V 源))
        cnt = [0]

        def nn():
            cnt[0] += 1
            return 'n%d' % cnt[0]
        xs_nodes = ['b%d' % k for k in range(len(self.blocks) + 1)]
        inner = {}
        pairs = {}

        def add(e, a, b):
            pairs[e.id] = (a, b)
            st_ = state.get(e.id)
            val = e.val
            if isinstance(st_, (int, float)):
                val = st_
            if st_ == 'open':
                return
            if st_ == 'short' or (e.kind == 'S' and st_ == 'closed') or e.kind == 'W':
                els.append((e.id, e.kind, a, b, 0.0))
                return
            if e.kind == 'S':
                return  # 斷開
            if e.kind == 'A':
                els.append((e.id, e.kind, a, b, val or 0.0))
                return
            if e.kind == 'V':
                if val is not None:
                    els.append((e.id, e.kind, a, b, val))
                else:
                    els.append((e.id, 'Vi', a, b, None))
                return
            els.append((e.id, e.kind, a, b, val))
        for k, b in enumerate(self.blocks):
            a, c = xs_nodes[k], xs_nodes[k + 1]
            if isinstance(b, tuple):
                for i, br in enumerate(b[1]):
                    prev = a
                    for j, e in enumerate(br):
                        nxt = c if j == len(br) - 1 else nn()
                        inner[(k, i, j)] = nxt
                        inner[(k, i, -1)] = a
                        add(e, prev, nxt)
                        prev = nxt
            else:
                add(b, a, c)
        for (kind, id, p1, p2, val, *dy) in self.links:
            add(E(kind, id, val), inner[p1], inner[p2])
        for (kind, id, i, j, level, *rest) in self.above:
            add(E(kind, id, rest[0] if rest else None), xs_nodes[i], xs_nodes[j + 1])
        # 電池：正極 T（頂左），負極接右邊 b_end
        T = 'T'
        if self.mainA:
            e = self.mainA if isinstance(self.mainA, E) else Am(self.mainA)
            add(e, T, xs_nodes[0])
        else:
            els.append(('_wl', 'W', T, xs_nodes[0], 0.0))
        neg = xs_nodes[-1]
        top = 'Tm'
        if self.mainS:
            add(Sw(self.mainS), top, neg) if True else None
        else:
            els.append(('_wr', 'W', top, neg, 0.0))
        rint = state.get('_r', self.r)
        if rint:
            els.append(('_r', 'R', 'Tc', top, rint))
            els.append(('_cell', 'EMF', T, 'Tc', eps))
        else:
            els.append(('_cell', 'EMF', T, top, eps))
        if self.cellV:
            add(Vm(self.cellV, (defaults or {}).get(self.cellV)), T, top)
        res = _mna(els, ref=neg)
        V = res['_V']
        for id_, (a, b) in pairs.items():
            if id_ not in res:
                res[id_] = (0.0, abs(V.get(a, 0.0) - V.get(b, 0.0)))
        return res


def _mna(els, ref):
    nodes = sorted(set([e[2] for e in els] + [e[3] for e in els]) - {ref})
    idx = {n: i for i, n in enumerate(nodes)}
    vsrc = [e for e in els if e[1] == 'EMF' or (e[4] == 0.0 and e[1] != 'Vi')]
    N, M = len(nodes), len(vsrc)
    A = [[0.0] * (N + M) for _ in range(N + M)]
    z = [0.0] * (N + M)
    for nd in nodes:
        A[idx[nd]][idx[nd]] += 1e-12
    for e in els:
        id_, k, a, b, R = e
        if k == 'Vi' or e in vsrc:
            continue
        g = 1.0 / R
        for p, q in ((a, b), (b, a)):
            if p != ref:
                A[idx[p]][idx[p]] += g
                if q != ref:
                    A[idx[p]][idx[q]] -= g
    for m, e in enumerate(vsrc):
        id_, k, a, b, R = e
        if a != ref:
            A[idx[a]][N + m] += 1
            A[N + m][idx[a]] += 1
        if b != ref:
            A[idx[b]][N + m] -= 1
            A[N + m][idx[b]] -= 1
        z[N + m] = R if k == 'EMF' else 0.0
    # 高斯消去（部分主元）
    n = N + M
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(A[r][c]))
        A[c], A[p] = A[p], A[c]
        z[c], z[p] = z[p], z[c]
        for r in range(n):
            if r != c and A[r][c] != 0:
                f = A[r][c] / A[c][c]
                for k in range(c, n):
                    A[r][k] -= f * A[c][k]
                z[r] -= f * z[c]
    x = [z[i] / A[i][i] for i in range(n)]
    V = {nd: x[idx[nd]] for nd in nodes}
    V[ref] = 0.0
    res = {}
    for e in els:
        id_, k, a, b, R = e
        dv = V[a] - V[b]
        if e in vsrc:
            I = x[N + vsrc.index(e)]
        elif k == 'Vi':
            I = 0.0
        else:
            I = dv / R
        res[id_] = (abs(I), abs(dv))
    res['_V'] = V
    return res


def Ival(res, id_):
    return res[id_][0] if id_ in res else 0.0


def Vval(res, id_):
    return res[id_][1] if id_ in res else None


def Pw(res, id_):
    if id_ not in res:
        return 0.0
    I, V = res[id_]
    return I * V


def chg(a, b, tol=1e-9):
    if abs(b) < tol and abs(a) > tol:
        return 'zero'
    if abs(a - b) <= tol * max(1, abs(a)):
        return 'same'
    return 'up' if b > a else 'down'


def bright(a, b):
    c = chg(a, b)
    return {'zero': 'off', 'same': 'same', 'up': 'br', 'down': 'dim'}[c]


WD = {'up': ('增加', 'increases'), 'down': ('減少', 'decreases'), 'same': ('不變', 'remains unchanged'),
      'zero': ('變為零', 'becomes zero')}
BD = {'br': ('變亮', 'becomes brighter'), 'dim': ('變暗', 'becomes dimmer'), 'same': ('亮度不變', 'remains unchanged in brightness'),
      'off': ('熄滅', 'goes out')}


def opt2(pairs, d1=BD, d2=None):
    """pairs: [(名稱, 狀態), ...] → (中, 英) 選項文字。"""
    zh = '，'.join('%s %s' % (n, (d1 if i == 0 or d2 is None else d2)[s_][0]) for i, (n, s_) in enumerate(pairs))
    en = ', '.join('%s %s' % (n, (d1 if i == 0 or d2 is None else d2)[s_][1]) for i, (n, s_) in enumerate(pairs))
    return (zh, en)


def opt_meter(a, v, an='安培計讀數', vn='伏特計讀數', ae='ammeter reading', ve='voltmeter reading'):
    return ('%s%s，%s%s' % (an, WD[a][0], vn, WD[v][0]), 'the %s %s, the %s %s' % (ae, WD[a][1], ve, WD[v][1]))


def table(rows, cw=1.5, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Hh = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Hh)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Hh)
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


def F(c):
    return {'fig': c.fig()}


def CT(c, tz, te, gap=0.75):
    """電路圖下方加表（同一幅圖），回傳 fig_zh、fig_en。"""
    cf = c.fig()
    xs, _ = c._layout()
    Wd = xs[-1] + c.mg
    out = {}
    for k, tb in (('fig_zh', tz), ('fig_en', te)):
        body = tb[len(PIC):-len(END)]
        w = float(body.split('rectangle (')[1].split(',')[0])
        y0 = -c.bg * (max(len(b[1]) for b in c.blocks if isinstance(b, tuple)) - 1) - gap - 0.45
        out[k] = cf[:-len(END)] + r'\begin{scope}[shift={(%.2f,%.2f)}]' % ((Wd - w) / 2, y0) + body + r'\end{scope}' + END
    return out


NI = ('電池的內阻可略去不計', 'the internal resistance of the cell is negligible')
IDL = ('假設燈泡的電阻保持不變', 'Assume that the resistances of the bulbs remain unchanged')

# =====================================================================
# MC：斷路與短路（33 題）
# =====================================================================
# F1 易：串聯一燈燒斷
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], cell='6.0 V', mainA='A')
r0, r1 = c.solve(), c.solve({'X': 'open'})
assert Ival(r1, 'A') < 1e-9 and Pw(r1, 'Y') < 1e-9
mc(FA, 1,
   r'兩個相同的燈泡 X 和 Y 與一個理想的安培計串聯，接到一個 6.0 V 電池，如圖所示。電池的內阻可略去不計。若 X 的燈絲燒斷，下列哪一項正確？',
   r'Two identical bulbs X and Y are connected in series with an ideal ammeter to a 6.0 V cell as shown. The internal resistance of the cell is negligible. If the filament of X breaks, which of the following is correct?',
   ('Y 熄滅，安培計的讀數變為零', 'Y goes out and the ammeter reading becomes zero'),
   [('Y 變亮，安培計的讀數增加', 'Y becomes brighter and the ammeter reading increases'),
    ('Y 亮度不變，安培計的讀數減半', 'the brightness of Y is unchanged and the ammeter reading is halved'),
    ('Y 熄滅，安培計的讀數不變', 'Y goes out and the ammeter reading is unchanged')], 'A',
   r'串聯電路只有一條電流路徑。X 的燈絲燒斷後電路斷開（斷路），整個電路都沒有電流，所以 Y 熄滅，安培計讀數為零。B、C：誤以為 Y 會分得全部或一半電流；D：安培計與 X、Y 在同一條路徑上，讀數不可能不變。',
   r'A series circuit has only one current path. When the filament of X breaks, the circuit is broken (open circuit) and there is no current anywhere, so Y goes out and the ammeter reads zero. B, C: wrongly assume Y still gets all or half of the current; D: the ammeter is on the same path as X and Y, so its reading cannot stay the same.',
   **F(c))

# F2 易：並聯一燈燒斷，支路及主線安培計
c = Circ([('par', [[Lp('P', 6.0), Am('A1', lab=r'A$_1$')], [Lp('Q', 6.0)]])], cell='6.0 V', mainA=Am('A2', lab=r'A$_2$'))
r0, r1 = c.solve(), c.solve({'Q': 'open'})
a1, a2 = chg(Ival(r0, 'A1'), Ival(r1, 'A1')), chg(Ival(r0, 'A2'), Ival(r1, 'A2'))
assert (a1, a2) == ('same', 'down')
mc(FA, 1,
   r'兩個相同的燈泡 P 和 Q 並聯，接到一個內阻可略去不計的電池，如圖所示。安培計 A$_1$ 和 A$_2$ 都是理想的。若 Q 的燈絲燒斷，A$_1$ 和 A$_2$ 的讀數會怎樣改變？',
   r'Two identical bulbs P and Q are connected in parallel to a cell of negligible internal resistance as shown. Ammeters A$_1$ and A$_2$ are ideal. If the filament of Q breaks, how will the readings of A$_1$ and A$_2$ change?',
   ('A$_1$ 的讀數不變，A$_2$ 的讀數減少', 'the reading of A$_1$ remains unchanged, the reading of A$_2$ decreases'),
   [('A$_1$ 的讀數增加，A$_2$ 的讀數不變', 'the reading of A$_1$ increases, the reading of A$_2$ remains unchanged'),
    ('A$_1$ 的讀數不變，A$_2$ 的讀數不變', 'the reading of A$_1$ remains unchanged, the reading of A$_2$ remains unchanged'),
    ('A$_1$ 的讀數減少，A$_2$ 的讀數減少', 'the reading of A$_1$ decreases, the reading of A$_2$ decreases')], 'B',
   r'電池內阻可略，P 兩端的電壓仍等於電池的電動勢，所以通過 P 的電流（A$_1$ 的讀數）不變。Q 的支路斷開後，主線電流只剩通過 P 的電流，所以 A$_2$ 的讀數減少（減半）。A：誤以為 Q 的電流會轉到 P。',
   r'As the internal resistance is negligible, the voltage across P is still equal to the e.m.f., so the current through P (reading of A$_1$) is unchanged. With the branch of Q broken, the main current is only the current through P, so the reading of A$_2$ decreases (is halved). A: wrongly thinks the current of Q is transferred to P.',
   **F(c))

# F3 易：短路的概念（判斷題）
mc(FA, 1,
   r'一條電阻可略去不計的導線接在電路中某燈泡的兩端，令該燈泡被短路。下列哪些敘述正確？\\(1) 電流經電阻近乎零的導線繞過該燈泡。\\(2) 該燈泡兩端的電勢差近乎零。\\(3) 通過該燈泡的電流比短路前大。',
   r'A connecting wire of negligible resistance is connected across a bulb in a circuit, so that the bulb is short-circuited. Which of the following statements are correct?\\(1) The current bypasses the bulb through the wire of almost zero resistance.\\(2) The potential difference across the bulb is almost zero.\\(3) The current through the bulb is larger than before the short circuit.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'導線與燈泡並聯，導線電阻近乎零，所以兩端的電勢差 $V=IR\approx0$，(2) 正確；電流幾乎全部經導線流過，(1) 正確；燈泡兩端沒有電勢差，通過燈泡的電流近乎零，所以 (3) 錯誤。',
   r'The wire is in parallel with the bulb and has almost zero resistance, so the p.d. across them is $V=IR\approx0$; (2) is correct. Almost all the current flows through the wire; (1) is correct. With no p.d. across the bulb, the current through it is almost zero, so (3) is wrong.')

# F4 易：串聯中 X 短路，伏特計跨 X
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], above=[('V', 'V', 0, 0, 1)], cell='6.0 V')
r0, r1 = c.solve(), c.solve({'X': 'short'})
assert chg(Vval(r0, 'V'), Vval(r1, 'V')) == 'zero' and bright(Pw(r0, 'Y'), Pw(r1, 'Y')) == 'br'
mc(FA, 1,
   r'兩個相同的燈泡 X 和 Y 串聯，接到一個內阻可略去不計的電池。一個理想的伏特計接在 X 的兩端，如圖所示。若 X 損壞並變成短路，伏特計的讀數和 Y 的亮度會怎樣改變？',
   r'Two identical bulbs X and Y are connected in series to a cell of negligible internal resistance. An ideal voltmeter is connected across X as shown. If X becomes faulty and short-circuited, how will the voltmeter reading and the brightness of Y change?',
   ('伏特計的讀數變為零，Y 變亮', 'the voltmeter reading becomes zero, Y becomes brighter'),
   [('伏特計的讀數增加，Y 變亮', 'the voltmeter reading increases, Y becomes brighter'),
    ('伏特計的讀數變為零，Y 熄滅', 'the voltmeter reading becomes zero, Y goes out'),
    ('伏特計的讀數不變，Y 變亮', 'the voltmeter reading remains unchanged, Y becomes brighter')], 'D',
   r'X 短路後電阻為零，兩端電勢差 $=IR=0$，伏特計讀數為零。電路總電阻減半，電流加倍，Y 兩端的電壓由 3.0 V 升至 6.0 V，所以 Y 變亮。C：短路不是斷路，電路仍然接通。',
   r'After X is short-circuited its resistance is zero, so the p.d. across it is $IR=0$ and the voltmeter reads zero. The total resistance is halved and the current doubles; the voltage across Y rises from 3.0 V to 6.0 V, so Y becomes brighter. C: a short circuit is not an open circuit; the circuit is still complete.',
   **F(c))

# F5 易：串聯中 X 斷路，伏特計跨 X 的讀數
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], above=[('V', 'V', 0, 0, 1)], cell='6.0 V')
r1 = c.solve({'X': 'open'})
assert abs(Vval(r1, 'V') - 6.0) < 1e-6
mc(FA, 1,
   r'兩個相同的燈泡 X 和 Y 串聯，接到一個 6.0 V 電池，電池的內阻可略去不計。一個理想的伏特計接在 X 的兩端，如圖所示。若 X 的燈絲燒斷，伏特計的讀數是多少？',
   r'Two identical bulbs X and Y are connected in series to a 6.0 V cell of negligible internal resistance. An ideal voltmeter is connected across X as shown. If the filament of X breaks, what is the voltmeter reading?',
   '6.0 V', ['0 V', '3.0 V', '12 V'], 'A',
   r'X 斷路後電路沒有電流，Y 兩端的電壓 $=IR=0$（Y 相當於一段導線），所以伏特計經 Y 接在電池的兩極之間，讀數等於電池的電動勢 6.0 V。B：誤以為沒有電流就沒有讀數；C：斷路前的讀數。',
   r'With X open there is no current, so the voltage across Y is $IR=0$ (Y acts like a connecting wire). The voltmeter is therefore connected (through Y) across the terminals of the cell, so it reads the e.m.f. 6.0 V. B: wrongly thinks no current means no reading; C: the reading before the fault.',
   **F(c))

# F6 易：裝飾燈串聯與並聯（判斷題）
mc(FA, 1,
   r'一串裝飾燈由多個相同的小燈泡串聯而成。其中一個燈泡燒斷後，所有燈泡都熄滅。若改為把這些燈泡並聯接到電壓適當的電源，下列哪些敘述正確？\\(1) 一個燈泡燒斷不會令其他燈泡熄滅。\\(2) 每個燈泡兩端的電壓都等於電源的電壓。\\(3) 電源供應的總電流比串聯時小。',
   r'A string of decorative lights consists of many identical small bulbs connected in series. When one bulb burns out, all the bulbs go out. If the bulbs are instead connected in parallel to a supply of suitable voltage, which of the following statements are correct?\\(1) A burnt-out bulb will not make the other bulbs go out.\\(2) The voltage across each bulb equals the voltage of the supply.\\(3) The total current supplied is smaller than in the series arrangement.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'並聯時每個燈泡各有一條電流路徑，一個燒斷只斷開自己的支路，(1) 正確；並聯元件兩端的電壓相同，都等於電源電壓，(2) 正確；並聯的總電阻比串聯的小得多，所以總電流較大，(3) 錯誤。',
   r'In parallel each bulb has its own current path, so a burnt-out bulb only breaks its own branch; (1) is correct. Components in parallel have the same voltage, equal to the supply voltage; (2) is correct. The total resistance in parallel is much smaller than in series, so the total current is larger; (3) is wrong.')

# F7 易：開關跨 Y，閉合後
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], above=[('S', 'S', 1, 1, 1, None, 'S')], cell='6.0 V')
r0, r1 = c.solve(), c.solve({'S': 'closed'})
assert bright(Pw(r0, 'X'), Pw(r1, 'X')) == 'br' and Pw(r1, 'Y') < 1e-9
mc(FA, 1,
   r'在圖示的電路中，X 和 Y 是相同的燈泡，電池的內阻可略去不計。開關 S 接在 Y 的兩端，起初是斷開的。閉合 S 後，X 和 Y 的亮度會怎樣？',
   r'In the circuit shown, X and Y are identical bulbs and the internal resistance of the cell is negligible. Switch S is connected across Y and is initially open. After S is closed, what happens to the brightness of X and Y?',
   opt2([('X', 'br'), ('Y', 'off')]),
   [opt2([('X', 'off'), ('Y', 'br')]), opt2([('X', 'same'), ('Y', 'off')]), opt2([('X', 'dim'), ('Y', 'off')])], 'C',
   r'閉合 S 後，Y 被電阻近乎零的開關短路，Y 熄滅。電路只剩 X，總電阻減半，X 兩端的電壓由 3.0 V 升至 6.0 V，所以 X 變亮。B：誤以為 X 的電流不變；A：混淆了開關接在哪個燈泡兩端。',
   r'When S is closed, Y is short-circuited by the switch of almost zero resistance, so Y goes out. Only X is left; the total resistance is halved and the voltage across X rises from 3.0 V to 6.0 V, so X becomes brighter. B: wrongly assumes the current through X is unchanged; A: confuses which bulb the switch is across.',
   **F(c))

# F8 中：某點導線鬆脫（X 與 Y、Z 並聯部分串聯）
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0), Wi('wq', 'Q')], [Lp('Z', 6.0), Wi('wr', 'R')]])], cell='6.0 V',
         nodes={})
r0, r1 = c.solve(), c.solve({'wr': 'open'})
bx, by = bright(Pw(r0, 'X'), Pw(r1, 'X')), bright(Pw(r0, 'Y'), Pw(r1, 'Y'))
assert (bx, by) == ('dim', 'br')
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，電池的內阻可略去不計。Q 和 R 是電路中導線上的兩點。若 R 點的導線鬆脫（斷開），X 和 Y 的亮度會怎樣改變？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs and the internal resistance of the cell is negligible. Q and R are two points on the connecting wires. If the wire at R becomes loose (disconnected), how will the brightness of X and Y change? Assume that the resistances of the bulbs remain unchanged.',
   opt2([('X', 'dim'), ('Y', 'br')]),
   [opt2([('X', 'br'), ('Y', 'br')]), opt2([('X', 'same'), ('Y', 'br')]), opt2([('X', 'dim'), ('Y', 'off')])], 'D',
   r'R 在 Z 的支路上，斷開後 Z 熄滅，電路變成 X 與 Y 串聯。設每個燈泡電阻為 $R$：之前總電阻 $=1.5R$，X 分得 $\dfrac{2}{3}$ 的電壓、Y 分得 $\dfrac{1}{3}$；之後總電阻 $=2R$，X 和 Y 各分得 $\dfrac{1}{2}$。所以 X 變暗、Y 變亮。A：誤以為總電流增加；C：誤以為 X 的電流不受影響。',
   r'R is in the branch of Z, so Z goes out and the circuit becomes X in series with Y. Let each bulb have resistance $R$. Before: total resistance $=1.5R$, X takes $\dfrac{2}{3}$ of the voltage and Y takes $\dfrac{1}{3}$. After: total resistance $=2R$, X and Y each take $\dfrac{1}{2}$. So X becomes dimmer and Y becomes brighter. A: wrongly thinks the total current increases; C: wrongly thinks the current in X is unaffected.',
   **F(c))

# F9 中：(X∥Y) 與 Z 串聯，X 燒斷，電錶讀數
c = Circ([('par', [[Lp('X', 6.0)], [Lp('Y', 6.0)]]), Lp('Z', 6.0)], above=[('V', 'V', 1, 1, 1)], cell='6.0 V', mainA='A')
r0, r1 = c.solve(), c.solve({'X': 'open'})
ka, kv = chg(Ival(r0, 'A'), Ival(r1, 'A')), chg(Vval(r0, 'V'), Vval(r1, 'V'))
assert (ka, kv) == ('down', 'down')
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，電池的內阻可略去不計，電錶都是理想的。若 X 的燈絲燒斷，安培計和伏特計的讀數會怎樣改變？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, the internal resistance of the cell is negligible and the meters are ideal. If the filament of X breaks, how will the readings of the ammeter and the voltmeter change? Assume that the resistances of the bulbs remain unchanged.',
   opt_meter('down', 'down'), [opt_meter('down', 'up'), opt_meter('up', 'down'), opt_meter('same', 'down')], 'A',
   r'X 斷開後，並聯部分只剩 Y，電阻由 $\dfrac{R}{2}$ 增至 $R$，總電阻由 $1.5R$ 增至 $2R$，所以總電流（安培計讀數）減少。Z 的電阻不變而電流減少，Z 兩端的電壓（伏特計讀數）由 $\dfrac{2}{3}\varepsilon$ 減至 $\dfrac{1}{2}\varepsilon$。B：誤以為並聯部分電阻增加會令 Z 的電壓增加。',
   r'With X broken, the parallel part has only Y, so its resistance rises from $\dfrac{R}{2}$ to $R$ and the total resistance rises from $1.5R$ to $2R$. The total current (ammeter reading) decreases. The resistance of Z is unchanged and its current decreases, so the voltage across Z (voltmeter reading) falls from $\dfrac{2}{3}\varepsilon$ to $\dfrac{1}{2}\varepsilon$. B: wrongly thinks a larger resistance in the parallel part increases the voltage across Z.',
   **F(c))

# F10 中：X 串 (Y∥Z)，Y 短路，安培計讀數
Rb, eps = 4.0, 6.0
c = Circ([Lp('X', Rb), ('par', [[Lp('Y', Rb)], [Lp('Z', Rb)]])], cell='6.0 V', mainA='A')
r0, r1 = c.solve(eps=eps), c.solve({'Y': 'short'}, eps=eps)
I0, I1 = Ival(r0, 'A'), Ival(r1, 'A')
assert sf(I1) == '1.5' and sf(I0) == '1.0'
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 4.0 $\Omega$。6.0 V 電池的內阻可略去不計，安培計是理想的。若 Y 損壞並變成短路，安培計的讀數變為多少？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 4.0 $\Omega$. The 6.0 V cell has negligible internal resistance and the ammeter is ideal. If Y becomes faulty and short-circuited, what will the ammeter reading become? Assume that the resistances of the bulbs remain unchanged.',
   U(I1, 'A'), [U(I0, 'A'), U(eps / (2 * Rb), 'A'), U(eps / (Rb / 2), 'A')], 'A',
   r'Y 短路後，並聯部分的電阻變為零（Z 也被短路），電路只剩 X：$I=\dfrac{6.0}{4.0}=%s$ A。B：短路前的讀數 $\dfrac{6.0}{4.0+2.0}$；C：把短路當作斷路，$\dfrac{6.0}{4.0+4.0}$；D：誤用 $\dfrac{6.0}{2.0}$。' % sf(I1),
   r'When Y is short-circuited, the resistance of the parallel part becomes zero (Z is also shorted), leaving only X: $I=\dfrac{6.0}{4.0}=%s$ A. B: the reading before the fault, $\dfrac{6.0}{4.0+2.0}$; C: treats the short circuit as an open circuit, $\dfrac{6.0}{4.0+4.0}$; D: wrongly uses $\dfrac{6.0}{2.0}$.' % sf(I1),
   **F(c))

# F11 中：(X∥Y) 串 Z，Z 短路，伏特計跨 X 讀數前後
c = Circ([('par', [[Lp('X', 6.0)], [Lp('Y', 6.0)]]), Lp('Z', 6.0)], above=[('V', 'V', 0, 0, 1)], cell='9.0 V')
r0, r1 = c.solve(eps=9.0), c.solve({'Z': 'short'}, eps=9.0)
v0, v1 = Vval(r0, 'V'), Vval(r1, 'V')
assert sf(v0) == '3.0' and sf(v1) == '9.0'
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，9.0 V 電池的內阻可略去不計，伏特計是理想的。其後 Z 損壞並變成短路。Z 短路前和短路後，伏特計的讀數分別是多少？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, the 9.0 V cell has negligible internal resistance and the voltmeter is ideal. Z then becomes faulty and short-circuited. What are the voltmeter readings before and after Z is short-circuited? Assume that the resistances of the bulbs remain unchanged.',
   ('短路前 3.0 V，短路後 9.0 V', '3.0 V before, 9.0 V after'),
   [('短路前 4.5 V，短路後 9.0 V', '4.5 V before, 9.0 V after'), ('短路前 3.0 V，短路後 4.5 V', '3.0 V before, 4.5 V after'),
    ('短路前 6.0 V，短路後 9.0 V', '6.0 V before, 9.0 V after')], 'B',
   r'短路前：並聯部分電阻 $=\dfrac{R}{2}$，與 Z 的電阻 $R$ 串聯，伏特計讀數 $=9.0\times\dfrac{0.5R}{1.5R}=3.0$ V。短路後 Z 兩端電壓為零，X、Y 兩端的電壓等於 9.0 V。A：忽略了並聯令電阻減半；D：把 X 和 Z 的分壓比例對調。',
   r'Before: the parallel part has resistance $\dfrac{R}{2}$, in series with Z of resistance $R$, so the reading $=9.0\times\dfrac{0.5R}{1.5R}=3.0$ V. After: the voltage across Z is zero, so the voltage across X and Y equals 9.0 V. A: ignores that the parallel combination halves the resistance; D: swaps the shares of X and Z.',
   **F(c))

# F12 中：12 Ω 燈，Z 燒斷後通過 X 的電流
Rb, eps = 12.0, 9.0
c = Circ([Lp('X', Rb), ('par', [[Lp('Y', Rb)], [Lp('Z', Rb)]])], cell='9.0 V')
r0, r1 = c.solve(eps=eps), c.solve({'Z': 'open'}, eps=eps)
I0, I1 = Ival(r0, 'X'), Ival(r1, 'X')
assert sf(I1) == '0.38' and sf(I0) == '0.50'
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 12 $\Omega$，9.0 V 電池的內阻可略去不計。若 Z 的燈絲燒斷，通過 X 的電流變為多少？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 12 $\Omega$, and the 9.0 V cell has negligible internal resistance. If the filament of Z breaks, what will the current through X become? Assume that the resistances of the bulbs remain unchanged.',
   U(I1, 'A'), [U(I0, 'A'), U(I0 / 2, 'A'), U(eps / Rb, 'A')], 'C',
   r'Z 燒斷後 X 與 Y 串聯：$I=\dfrac{9.0}{12+12}=%s$ A。A：Z 燒斷前的電流 $\dfrac{9.0}{12+6}$；B：誤以為電流減半；D：只計 X 的電阻。' % sf(I1),
   r'With Z broken, X and Y are in series: $I=\dfrac{9.0}{12+12}=%s$ A. A: the current before Z breaks, $\dfrac{9.0}{12+6}$; B: wrongly halves the current; D: uses the resistance of X only.' % sf(I1),
   **F(c))

# F13 中：故障診斷（伏特計跨 Y 讀數 = 電動勢）
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], above=[('V', 'V', 1, 1, 1)], cell='6.0 V', mainA='A')
for f, ok in (({'Y': 'open'}, True), ({'X': 'open'}, False), ({'X': 'short'}, False), ({'Y': 'short'}, False)):
    rr = c.solve(f)
    good = Ival(rr, 'A') < 1e-9 and abs(Vval(rr, 'V') - 6.0) < 1e-6
    assert good == ok, f
mc(FA, 2,
   r'在圖示的電路中，X 和 Y 是兩個燈泡，6.0 V 電池的內阻可略去不計，電錶都是理想的。其後其中一個燈泡出現故障。故障後，兩個燈泡都不亮，安培計的讀數為零，伏特計的讀數為 6.0 V。故障是甚麼？',
   r'In the circuit shown, X and Y are two bulbs, the 6.0 V cell has negligible internal resistance and the meters are ideal. One of the bulbs then becomes faulty. After the fault, neither bulb lights up, the ammeter reads zero and the voltmeter reads 6.0 V. What is the fault?',
   ('Y 斷路', 'Y is open-circuited'),
   [('X 斷路', 'X is open-circuited'), ('X 短路', 'X is short-circuited'), ('Y 短路', 'Y is short-circuited')], 'D',
   r'安培計讀數為零，表示電路斷開。若 X 斷路，Y 兩端沒有電流也沒有電勢差，伏特計讀數為零；只有 Y 斷路時，伏特計經 X 接到電池兩極，讀數等於 6.0 V。短路不會令電流變為零：X 短路則 Y 更亮；Y 短路則伏特計讀數為零。',
   r'A zero ammeter reading means the circuit is broken. If X were open, there would be no current and no p.d. across Y, so the voltmeter would read zero. Only when Y is open is the voltmeter connected (through X) across the terminals of the cell, reading 6.0 V. A short circuit would not make the current zero: if X were shorted, Y would be brighter; if Y were shorted, the voltmeter would read zero.',
   **F(c))

# F14 中：並聯 P、Q，主線讀數減半，P 熄滅
mc(FA, 2,
   r'兩個相同的燈泡 P 和 Q 並聯，接到一個內阻可略去不計的電池，一個理想的安培計接在主線上。其後其中一個燈泡出現故障。故障後，P 熄滅，Q 的亮度不變，安培計的讀數減半。故障是甚麼？',
   r'Two identical bulbs P and Q are connected in parallel to a cell of negligible internal resistance, with an ideal ammeter in the main circuit. One of the bulbs then becomes faulty. After the fault, P goes out, the brightness of Q is unchanged and the ammeter reading is halved. What is the fault?',
   ('P 斷路', 'P is open-circuited'),
   [('P 短路', 'P is short-circuited'), ('Q 斷路', 'Q is open-circuited'), ('Q 短路', 'Q is short-circuited')], 'A',
   r'P 斷路只斷開 P 的支路，Q 兩端的電壓仍等於電動勢，亮度不變；主線電流只剩通過 Q 的電流，即減半。若 P 或 Q 短路，整個並聯部分（連同電池）被短路，兩燈都熄滅，電流變得很大。C：Q 斷路會令 Q 熄滅而非 P。',
   r'An open circuit in P breaks only the branch of P; the voltage across Q is still the e.m.f., so its brightness is unchanged and the main current, now only the current through Q, is halved. If P or Q were short-circuited, the whole parallel part (and the cell) would be shorted: both bulbs would go out and the current would become very large. C: an open circuit in Q would make Q, not P, go out.')

# F15 中：並聯燈泡被導線短路（判斷題）
c = Circ([('par', [[Lp('P', 6.0)], [Lp('Q', 6.0)]])], above=[('W', 'w', 0, 0, 1, None, '')], cell=r'$\varepsilon$', r=0.5)
mc(FA, 2,
   r'兩個燈泡 P 和 Q 並聯，接到一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池。一條電阻可略去不計的導線意外地接在 P 的兩端，如圖所示。下列哪些敘述正確？\\(1) P 和 Q 都熄滅。\\(2) 通過電池的電流變得很大。\\(3) Q 不受影響，因為它在另一條支路上。',
   r'Two bulbs P and Q are connected in parallel to a cell of e.m.f. $\varepsilon$ and internal resistance $r$. A connecting wire of negligible resistance is accidentally connected across P as shown. Which of the following statements are correct?\\(1) Both P and Q go out.\\(2) The current through the cell becomes very large.\\(3) Q is not affected because it is in another branch.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'導線接在 P 兩端，也就是接在整個並聯部分（P 和 Q）的兩端。並聯部分的電阻變為零，P 和 Q 兩端的電勢差都是零，兩燈都熄滅，(1) 正確、(3) 錯誤。電路電阻只剩內阻 $r$，電流 $\dfrac{\varepsilon}{r}$ 很大，(2) 正確（電池會發熱，甚至損壞）。',
   r'The wire across P is also across the whole parallel part (P and Q). The resistance of the parallel part becomes zero and the p.d. across both P and Q is zero, so both go out: (1) is correct and (3) is wrong. Only the internal resistance $r$ is left in the circuit, so the current $\dfrac{\varepsilon}{r}$ is very large: (2) is correct (the cell becomes hot and may be damaged).',
   **F(c))

# F16 難：電橋，P 燒斷後伏特計讀數
BR = lambda: Circ([('par', [[Lp('P', 6.0), Lp('Q', 6.0)], [Lp('R', 6.0), Lp('S', 6.0)]])], cell='6.0 V',
                  links=[('V', 'V', (0, 0, 0), (0, 1, 0), None)], bg=2.0, mg=0.5)
c = BR()
r0, r1 = c.solve(), c.solve({'P': 'open'})
assert Vval(r0, 'V') < 1e-6 and sf(Vval(r1, 'V')) == '3.0'
mc(FA, 3,
   r'在圖示的電路中，P、Q、R 和 S 是相同的燈泡，6.0 V 電池的內阻可略去不計。一個理想的伏特計接在 P、Q 之間的接點與 R、S 之間的接點之間，起初讀數為零。若 P 的燈絲燒斷，伏特計的讀數變為多少？',
   r'In the circuit shown, P, Q, R and S are identical bulbs and the 6.0 V cell has negligible internal resistance. An ideal voltmeter is connected between the junction of P and Q and the junction of R and S; its reading is initially zero. If the filament of P breaks, what will the voltmeter reading become?',
   '3.0 V', ['0 V', '1.5 V', '6.0 V'], 'C',
   r'P 斷開後 P、Q 支路沒有電流，Q 兩端的電壓為零（Q 相當於一段導線），所以伏特計經 Q 接在 S 的兩端，讀數等於 S 兩端的電壓。R、S 支路不受影響，S 兩端的電壓 $=\dfrac{6.0}{2}=3.0$ V，所以讀數 $=3.0$ V。A：誤以為讀數不變；D：誤把讀數當作燒斷的 P 兩端的電壓（6.0 V）。',
   r'With P broken there is no current in the P–Q branch, so the voltage across Q is zero (Q acts like a connecting wire) and the voltmeter is in effect connected (through Q) across S. The R–S branch is unaffected, so the voltage across S is $\dfrac{6.0}{2}=3.0$ V. Hence the reading is 3.0 V. A: wrongly thinks the reading is unchanged; D: wrongly takes the reading as the voltage across the broken bulb P (6.0 V).',
   **F(c))

# F18 中：L 與 R 並聯，R 斷路
c = Circ([('par', [[Lp('L', 6.0, 'L')], [Rs('R', 6.0, '$R$')]])], cell='6.0 V', mainA='A')
r0, r1 = c.solve(), c.solve({'R': 'open'})
assert (bright(Pw(r0, 'L'), Pw(r1, 'L')), chg(Ival(r0, 'A'), Ival(r1, 'A'))) == ('same', 'down')
mc(FA, 2,
   r'在圖示的電路中，燈泡 L 與電阻器 $R$ 並聯，接到一個內阻可略去不計的電池，安培計是理想的。若 $R$ 損壞並變成斷路，L 的亮度和安培計的讀數會怎樣改變？',
   r'In the circuit shown, bulb L is connected in parallel with resistor $R$ to a cell of negligible internal resistance, and the ammeter is ideal. If $R$ becomes faulty and open-circuited, how will the brightness of L and the ammeter reading change?',
   ('L 亮度不變，安培計的讀數減少', 'the brightness of L remains unchanged, the ammeter reading decreases'),
   [('L 變亮，安培計的讀數不變', 'L becomes brighter, the ammeter reading remains unchanged'),
    ('L 變亮，安培計的讀數減少', 'L becomes brighter, the ammeter reading decreases'),
    ('L 亮度不變，安培計的讀數不變', 'the brightness of L remains unchanged, the ammeter reading remains unchanged')], 'D',
   r'L 直接接在電池兩端，電池內阻可略，所以 L 兩端的電壓仍等於電動勢，亮度不變。$R$ 的支路斷開，主線電流只剩通過 L 的電流，安培計讀數減少。A、B：誤以為 $R$ 的電流會轉到 L。',
   r'L is connected directly across the cell, whose internal resistance is negligible, so the voltage across L is still the e.m.f. and its brightness is unchanged. The branch of $R$ is broken, so the main current is only the current through L and the ammeter reading decreases. A, B: wrongly think the current of $R$ is transferred to L.',
   **F(c))

# F19 難：梯形電路，W 短路
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0), Wi('w0')], [Lp('Z', 6.0), Lp('W', 6.0)]])], cell='6.0 V')
r0, r1 = c.solve(), c.solve({'W': 'short'})
res = tuple(bright(Pw(r0, k), Pw(r1, k)) for k in 'XYZ')
assert res == ('br', 'dim', 'br'), res
mc(FA, 3,
   r'在圖示的電路中，W、X、Y 和 Z 是相同的燈泡，電池的內阻可略去不計。若 W 損壞並變成短路，X、Y 和 Z 的亮度會怎樣改變？假設燈泡的電阻保持不變。',
   r'In the circuit shown, W, X, Y and Z are identical bulbs and the internal resistance of the cell is negligible. If W becomes faulty and short-circuited, how will the brightness of X, Y and Z change? Assume that the resistances of the bulbs remain unchanged.',
   ('X 變亮，Y 變暗，Z 變亮', 'X becomes brighter, Y becomes dimmer, Z becomes brighter'),
   [('X 變亮，Y 變亮，Z 變亮', 'X becomes brighter, Y becomes brighter, Z becomes brighter'),
    ('X 變暗，Y 變暗，Z 變亮', 'X becomes dimmer, Y becomes dimmer, Z becomes brighter'),
    ('X 變亮，Y 亮度不變，Z 變亮', 'X becomes brighter, the brightness of Y is unchanged, Z becomes brighter')], 'A',
   r'設每個燈泡電阻為 $R$、電動勢為 $\varepsilon$。短路前：並聯部分 $=\dfrac{R(2R)}{3R}=\dfrac{2R}{3}$，總電阻 $\dfrac{5R}{3}$；X 分得 $0.6\varepsilon$，Y 分得 $0.4\varepsilon$，Z 分得 $0.2\varepsilon$。短路後：並聯部分 $=\dfrac{R}{2}$，總電阻 $1.5R$；X 分得 $\dfrac{2}{3}\varepsilon$（增加），Y 和 Z 各分得 $\dfrac{1}{3}\varepsilon$（Y 減少、Z 增加）。',
   r'Let each bulb have resistance $R$ and the e.m.f. be $\varepsilon$. Before: parallel part $=\dfrac{R(2R)}{3R}=\dfrac{2R}{3}$, total $\dfrac{5R}{3}$; X gets $0.6\varepsilon$, Y gets $0.4\varepsilon$ and Z gets $0.2\varepsilon$. After: parallel part $=\dfrac{R}{2}$, total $1.5R$; X gets $\dfrac{2}{3}\varepsilon$ (larger), Y and Z each get $\dfrac{1}{3}\varepsilon$ (Y smaller, Z larger).',
   **F(c))

# F21 中：X(4 Ω)、Y(8 Ω) 串聯，Y 短路後 X 的功率倍數
c = Circ([Rs('X', 4.0, r'X (4.0 $\Omega$)'), Rs('Y', 8.0, r'Y (8.0 $\Omega$)')], cell='12 V', wscale=1.35)
r0, r1 = c.solve(eps=12), c.solve({'Y': 'short'}, eps=12)
k = Pw(r1, 'X') / Pw(r0, 'X')
assert abs(k - 9) < 1e-6
mc(FA, 2,
   r'電阻器 X（4.0 $\Omega$）和 Y（8.0 $\Omega$）串聯，接到一個內阻可略去不計的 12 V 電池，如圖所示。若 Y 損壞並變成短路，X 所消耗的功率變為原來的多少倍？',
   r'Resistors X (4.0 $\Omega$) and Y (8.0 $\Omega$) are connected in series to a 12 V cell of negligible internal resistance as shown. If Y becomes faulty and short-circuited, by what factor does the power dissipated in X change?',
   ('9 倍', '9 times'), [('3 倍', '3 times'), ('1.5 倍', '1.5 times'), ('2 倍', '2 times')], 'B',
   r'短路前 $I=\dfrac{12}{12}=1.0$ A，$P=I^2R=4.0$ W；短路後 $I=\dfrac{12}{4.0}=3.0$ A，$P=3.0^2\times4.0=36$ W，是原來的 9 倍。A：只考慮電流變為 3 倍；C：誤用總電阻比 $\dfrac{12}{8.0}$；D：誤用 $\dfrac{8.0}{4.0}$。',
   r'Before: $I=\dfrac{12}{12}=1.0$ A and $P=I^2R=4.0$ W. After: $I=\dfrac{12}{4.0}=3.0$ A and $P=3.0^2\times4.0=36$ W, i.e. 9 times. A: only considers the current becoming 3 times; C: wrongly uses the resistance ratio $\dfrac{12}{8.0}$; D: wrongly uses $\dfrac{8.0}{4.0}$.',
   **F(c))

# F22 中：支路安培計，Z 燒斷後讀數
Rb, eps = 6.0, 6.0
c = Circ([Lp('X', Rb), ('par', [[Lp('Y', Rb), Am('A')], [Lp('Z', Rb), Wi('w1')]])], cell='6.0 V')
r0, r1 = c.solve(eps=eps), c.solve({'Z': 'open'}, eps=eps)
I0, I1 = Ival(r0, 'A'), Ival(r1, 'A')
assert sf(I1) == '0.50' and sf(I0) == '0.33'
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 6.0 $\Omega$。6.0 V 電池的內阻可略去不計，安培計是理想的。若 Z 的燈絲燒斷，安培計的讀數變為多少？假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 6.0 $\Omega$. The 6.0 V cell has negligible internal resistance and the ammeter is ideal. If the filament of Z breaks, what will the ammeter reading become? Assume that the resistances of the bulbs remain unchanged.',
   U(I1, 'A'), [U(I0, 'A'), U(eps / 9.0, 'A'), U(eps / Rb, 'A')], 'C',
   r'Z 燒斷後 X 與 Y 串聯，$I=\dfrac{6.0}{6.0+6.0}=%s$ A。A：燒斷前通過 Y 的電流 $\dfrac{1}{2}\times\dfrac{6.0}{9.0}$；B：燒斷前的總電流 $\dfrac{6.0}{9.0}$；D：只計 Y 的電阻。' % sf(I1),
   r'With Z broken, X and Y are in series: $I=\dfrac{6.0}{6.0+6.0}=%s$ A. A: the current in Y before the fault, $\dfrac{1}{2}\times\dfrac{6.0}{9.0}$; B: the total current before, $\dfrac{6.0}{9.0}$; D: uses the resistance of Y only.' % sf(I1),
   **F(c))

# F23 難：診斷（伏特計跨 X 讀數 = ε、Y Z 熄滅、X 變亮）
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0)], [Lp('Z', 6.0)]])], above=[('V', 'V', 0, 0, 1)], cell='6.0 V')
r0 = c.solve()
for f, ok in (({'Y': 'short'}, True), ({'X': 'open'}, False), ({'X': 'short'}, False), ({'Y': 'open'}, False)):
    rr = c.solve(f)
    good = abs(Vval(rr, 'V') - 6.0) < 1e-6 and Pw(rr, 'Y') < 1e-9 and Pw(rr, 'Z') < 1e-9 and Pw(rr, 'X') > Pw(r0, 'X')
    assert good == ok, f
mc(FA, 3,
   r'在圖示的電路中，X、Y 和 Z 是三個燈泡，6.0 V 電池的內阻可略去不計，伏特計是理想的。其後其中一個燈泡出現故障。故障後，Y 和 Z 都熄滅，X 比之前亮，伏特計的讀數為 6.0 V。故障是甚麼？',
   r'In the circuit shown, X, Y and Z are three bulbs, the 6.0 V cell has negligible internal resistance and the voltmeter is ideal. One of the bulbs then becomes faulty. After the fault, Y and Z both go out, X is brighter than before and the voltmeter reads 6.0 V. What is the fault?',
   ('Y 短路', 'Y is short-circuited'),
   [('X 斷路', 'X is open-circuited'), ('X 短路', 'X is short-circuited'), ('Y 斷路', 'Y is open-circuited')], 'D',
   r'Y 短路時，整個並聯部分被短路，Y 和 Z 兩端的電勢差為零而熄滅；全部 6.0 V 都落在 X 上，X 變亮，伏特計讀數 6.0 V。A：X 斷路時伏特計讀數雖然也是 6.0 V，但 X 會熄滅；B：X 短路時伏特計讀數為零；C：Y 斷路時 Z 仍然會亮。',
   r'When Y is short-circuited, the whole parallel part is shorted, so there is no p.d. across Y and Z and they go out. All 6.0 V is across X, so X becomes brighter and the voltmeter reads 6.0 V. A: if X were open the voltmeter would also read 6.0 V, but X would go out; B: if X were shorted the voltmeter would read zero; C: if Y were open, Z would still light up.',
   **F(c))

# F24 難：有內阻，串聯 X 短路（判斷題）
c = Circ([Lp('X', 4.0), Lp('Y', 4.0)], cell=r'$\varepsilon$', r=1.0, cellV='V', mainA='A')
r0, r1 = c.solve(), c.solve({'X': 'short'})
assert bright(Pw(r0, 'Y'), Pw(r1, 'Y')) == 'br' and chg(Vval(r0, 'V'), Vval(r1, 'V')) == 'down' and chg(Ival(r0, 'A'), Ival(r1, 'A')) == 'up'
mc(FA, 3,
   r'在圖示的電路中，電池的電動勢為 $\varepsilon$，內阻為 $r$。X 和 Y 是相同的燈泡，電錶都是理想的。若 X 損壞並變成短路，下列哪些敘述正確？\\(1) Y 變亮。\\(2) 伏特計的讀數增加。\\(3) 安培計的讀數增加。',
   r'In the circuit shown, the cell has e.m.f. $\varepsilon$ and internal resistance $r$. X and Y are identical bulbs and the meters are ideal. If X becomes faulty and short-circuited, which of the following statements are correct?\\(1) Y becomes brighter.\\(2) The voltmeter reading increases.\\(3) The ammeter reading increases.',
   st('13'), [st('1'), st('3'), st('123')], 'A',
   r'X 短路後外電阻減少，電流 $I=\dfrac{\varepsilon}{R+r}$ 增加，(3) 正確；通過 Y 的電流增加，Y 變亮，(1) 正確。伏特計量度端電壓 $V=\varepsilon-Ir$，$I$ 增加令 $V$ 減少，(2) 錯誤。',
   r'With X shorted, the external resistance decreases, so the current $I=\dfrac{\varepsilon}{R+r}$ increases: (3) is correct. The current through Y increases, so Y becomes brighter: (1) is correct. The voltmeter measures the terminal voltage $V=\varepsilon-Ir$, which decreases as $I$ increases: (2) is wrong.',
   **F(c))

# F26 中：開關跨 Y 和 Z
c = Circ([Lp('X', 6.0), Lp('Y', 6.0), Lp('Z', 6.0)], above=[('S', 'S', 1, 2, 1, None, 'S')], cell='9.0 V')
r0, r1 = c.solve(eps=9), c.solve({'S': 'closed'}, eps=9)
assert tuple(bright(Pw(r0, k), Pw(r1, k)) for k in 'XYZ') == ('br', 'off', 'off')
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，電池的內阻可略去不計。開關 S 起初是斷開的。閉合 S 後，X、Y 和 Z 的亮度會怎樣？',
   r'In the circuit shown, X, Y and Z are identical bulbs and the internal resistance of the cell is negligible. Switch S is initially open. After S is closed, what happens to the brightness of X, Y and Z?',
   ('X 變亮，Y 熄滅，Z 熄滅', 'X becomes brighter, Y goes out, Z goes out'),
   [('X 變亮，Y 熄滅，Z 變亮', 'X becomes brighter, Y goes out, Z becomes brighter'),
    ('X 亮度不變，Y 熄滅，Z 熄滅', 'the brightness of X is unchanged, Y goes out, Z goes out'),
    ('X 熄滅，Y 變亮，Z 變亮', 'X goes out, Y becomes brighter, Z becomes brighter')], 'B',
   r'S 接在 Y 和 Z 兩者的兩端。閉合 S 後，Y 和 Z 一同被短路而熄滅，全部電壓都落在 X 上（由 $\dfrac{1}{3}\varepsilon$ 增至 $\varepsilon$），X 變亮。A：誤以為 S 只短路 Y；C：誤以為 X 的電流不變。',
   r'S is connected across both Y and Z. When S is closed, Y and Z are short-circuited together and go out. The whole voltage is now across X (rising from $\dfrac{1}{3}\varepsilon$ to $\varepsilon$), so X becomes brighter. A: wrongly thinks S shorts only Y; C: wrongly thinks the current in X is unchanged.',
   **F(c))

# F28 中：伏特計跨 X 和 Y，Z 燒斷
c = Circ([Lp('X', 6.0), Lp('Y', 6.0), Lp('Z', 6.0)], above=[('V', 'V', 0, 1, 1)], cell='9.0 V')
r0, r1 = c.solve(eps=9), c.solve({'Z': 'open'}, eps=9)
assert sf(Vval(r0, 'V')) == '6.0' and Vval(r1, 'V') < 1e-6
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，9.0 V 電池的內阻可略去不計。一個理想的伏特計接在 X 和 Y 兩者的兩端。若 Z 的燈絲燒斷，伏特計的讀數變為多少？',
   r'In the circuit shown, X, Y and Z are identical bulbs and the 9.0 V cell has negligible internal resistance. An ideal voltmeter is connected across X and Y together. If the filament of Z breaks, what will the voltmeter reading become?',
   '0 V', ['3.0 V', '6.0 V', '9.0 V'], 'C',
   r'Z 斷開後電路沒有電流，X 和 Y 兩端的電勢差 $=IR=0$，所以伏特計讀數為零。若伏特計接在 Z（斷開的燈泡）兩端，讀數才會是 9.0 V（D）。B：燒斷前的讀數。',
   r'With Z broken there is no current, so the p.d. across X and Y is $IR=0$ and the voltmeter reads zero. Only a voltmeter across Z (the broken bulb) would read 9.0 V (D). B: the reading before the fault.',
   **F(c))

# F29 中：V1 跨 X、V2 跨 Y，X 燒斷
c = Circ([Lp('X', 6.0), Lp('Y', 6.0), Lp('Z', 6.0)], above=[('V', 'V1', 0, 0, 1, None, r'V$_1$'), ('V', 'V2', 1, 1, 1, None, r'V$_2$')], cell='9.0 V')
r1 = c.solve({'X': 'open'}, eps=9)
assert sf(Vval(r1, 'V1')) == '9.0' and Vval(r1, 'V2') < 1e-6
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，9.0 V 電池的內阻可略去不計。理想的伏特計 V$_1$ 接在 X 兩端，V$_2$ 接在 Y 兩端。若 X 的燈絲燒斷，V$_1$ 和 V$_2$ 的讀數分別是多少？',
   r'In the circuit shown, X, Y and Z are identical bulbs and the 9.0 V cell has negligible internal resistance. Ideal voltmeters V$_1$ and V$_2$ are connected across X and Y respectively. If the filament of X breaks, what are the readings of V$_1$ and V$_2$?',
   ('V$_1$：9.0 V，V$_2$：0 V', 'V$_1$: 9.0 V, V$_2$: 0 V'),
   [('V$_1$：0 V，V$_2$：0 V', 'V$_1$: 0 V, V$_2$: 0 V'), ('V$_1$：3.0 V，V$_2$：3.0 V', 'V$_1$: 3.0 V, V$_2$: 3.0 V'),
    ('V$_1$：0 V，V$_2$：4.5 V', 'V$_1$: 0 V, V$_2$: 4.5 V')], 'D',
   r'X 斷開後沒有電流，Y 和 Z 兩端的電勢差都是零，所以 V$_2$ 讀數為零；X 的兩端分別經 Y、Z 和直接接到電池兩極，所以 V$_1$ 讀數等於 9.0 V。C：故障前的讀數；B：誤以為沒有電流所有伏特計都讀零。',
   r'With X broken there is no current, so the p.d.s across Y and Z are zero and V$_2$ reads zero. The two ends of X are connected to the two terminals of the cell (one directly and one through Y and Z), so V$_1$ reads 9.0 V. C: the readings before the fault; B: wrongly thinks no current means every voltmeter reads zero.',
   **F(c))

# F30 難：S 串 [(P+Q) ∥ R]，R 燒斷
c = Circ([Lp('S', 6.0), ('par', [[Lp('P', 6.0), Lp('Q', 6.0)], [Lp('R', 6.0), Wi('w2')]])], cell='6.0 V')
r0, r1 = c.solve(), c.solve({'R': 'open'})
p1 = [Pw(r1, k) for k in 'PQS']
assert max(p1) - min(p1) < 1e-9 and bright(Pw(r0, 'S'), Pw(r1, 'S')) == 'dim'
mc(FA, 3,
   r'在圖示的電路中，P、Q、R 和 S 是相同的燈泡，電池的內阻可略去不計。若 R 的燈絲燒斷，下列哪一項正確？假設燈泡的電阻保持不變。',
   r'In the circuit shown, P, Q, R and S are identical bulbs and the internal resistance of the cell is negligible. If the filament of R breaks, which of the following is correct? Assume that the resistances of the bulbs remain unchanged.',
   ('P、Q 和 S 的亮度相同', 'P, Q and S have the same brightness'),
   [('S 比 P 和 Q 亮', 'S is brighter than P and Q'), ('P 和 Q 熄滅', 'P and Q go out'), ('S 變亮', 'S becomes brighter')], 'A',
   r'R 燒斷後，S、P、Q 三個相同的燈泡串聯，電流相同，亮度相同。設燈泡電阻為 $R_0$：之前並聯部分 $=\dfrac{2R_0\times R_0}{3R_0}=\dfrac{2}{3}R_0$，S 分得 $\dfrac{3}{5}\varepsilon$；之後 S 只分得 $\dfrac{1}{3}\varepsilon$，所以 S 變暗，D 錯。B：燒斷前 S 最亮；C：P、Q 的支路沒有斷開。',
   r'With R broken, S, P and Q are three identical bulbs in series, carrying the same current, so they have the same brightness. Let each bulb have resistance $R_0$. Before, the parallel part $=\dfrac{2R_0\times R_0}{3R_0}=\dfrac{2}{3}R_0$ and S takes $\dfrac{3}{5}\varepsilon$; afterwards S takes only $\dfrac{1}{3}\varepsilon$, so S becomes dimmer and D is wrong. B: S is the brightest before the fault; C: the branch of P and Q is not broken.',
   **F(c))

# F32 易：三燈串聯，Z 短路，安培計讀數
Rb, eps = 4.0, 6.0
c = Circ([Lp('X', Rb), Lp('Y', Rb), Lp('Z', Rb)], cell='6.0 V', mainA='A')
I0, I1 = Ival(c.solve(eps=eps), 'A'), Ival(c.solve({'Z': 'short'}, eps=eps), 'A')
assert sf(I0) == '0.50' and sf(I1) == '0.75'
mc(FA, 1,
   r'三個相同的燈泡 X、Y 和 Z 與一個理想的安培計串聯，接到一個內阻可略去不計的 6.0 V 電池，如圖所示。每個燈泡的電阻為 4.0 $\Omega$。若 Z 損壞並變成短路，安培計的讀數變為多少？假設燈泡的電阻保持不變。',
   r'Three identical bulbs X, Y and Z are connected in series with an ideal ammeter to a 6.0 V cell of negligible internal resistance as shown. Each bulb has a resistance of 4.0 $\Omega$. If Z becomes faulty and short-circuited, what will the ammeter reading become? Assume that the resistances of the bulbs remain unchanged.',
   U(I1, 'A'), [U(I0, 'A'), U(eps / Rb, 'A'), '0 A'], 'C',
   r'Z 短路後電路只剩 X 和 Y：$I=\dfrac{6.0}{4.0+4.0}=%s$ A。A：短路前的讀數 $\dfrac{6.0}{12}$；B：只計一個燈泡的電阻；D：把短路當作斷路。' % sf(I1),
   r'With Z shorted, only X and Y remain: $I=\dfrac{6.0}{4.0+4.0}=%s$ A. A: the reading before, $\dfrac{6.0}{12}$; B: uses the resistance of one bulb only; D: treats the short circuit as an open circuit.' % sf(I1),
   **F(c))

# F33 中：並聯 P、Q 各有安培計，P 短路（有內阻）
c = Circ([('par', [[Lp('P', 6.0), Am('A1', lab=r'A$_1$')], [Lp('Q', 6.0), Am('A2', lab=r'A$_2$')]])],
         above=[('W', 'w', 0, 0, 1, None, '')], cell=r'$\varepsilon$', r=0.5)
mc(FA, 2,
   r'兩個燈泡 P 和 Q 並聯，接到一個電動勢為 $\varepsilon$、內阻為 $r$ 的電池。理想的安培計 A$_1$ 和 A$_2$ 分別與 P 和 Q 串聯。一條電阻可略去不計的導線意外地接在並聯部分的兩端，如圖所示。下列哪些敘述正確？\\(1) Q 熄滅。\\(2) A$_2$ 的讀數變為零。\\(3) 通過電池的電流約為 $\dfrac{\varepsilon}{r}$。',
   r'Two bulbs P and Q are connected in parallel to a cell of e.m.f. $\varepsilon$ and internal resistance $r$. Ideal ammeters A$_1$ and A$_2$ are connected in series with P and Q respectively. A connecting wire of negligible resistance is accidentally connected across the parallel part as shown. Which of the following statements are correct?\\(1) Q goes out.\\(2) The reading of A$_2$ becomes zero.\\(3) The current through the cell is about $\dfrac{\varepsilon}{r}$.',
   st('123'), [st('12'), st('13'), st('3')], 'D',
   r'導線令並聯部分兩端的電勢差變為零，所以 P、Q 都沒有電流，Q 熄滅、A$_2$ 讀數為零，(1)、(2) 正確。外電阻近乎零，電流 $I=\dfrac{\varepsilon}{R+r}\approx\dfrac{\varepsilon}{r}$，(3) 正確。',
   r'The wire makes the p.d. across the parallel part zero, so there is no current in P or Q: Q goes out and A$_2$ reads zero; (1) and (2) are correct. The external resistance is almost zero, so $I=\dfrac{\varepsilon}{R+r}\approx\dfrac{\varepsilon}{r}$; (3) is correct.',
   **F(c))

# F34 中：(X+Y) ∥ Z，伏特計跨 Y，X 短路（判斷題）
c = Circ([('par', [[Lp('X', 6.0), Lp('Y', 6.0)], [Lp('Z', 6.0), Wi('w3')]])], cell='6.0 V',
         links=[('V', 'V', (0, 0, 0), (0, 0, 1), None, 1.15)], H=2.6, mg=0.5)
r0, r1 = c.solve(), c.solve({'X': 'short'})
assert chg(Vval(r0, 'V'), Vval(r1, 'V')) == 'up' and bright(Pw(r0, 'Z'), Pw(r1, 'Z')) == 'same' and bright(Pw(r0, 'Y'), Pw(r1, 'Y')) == 'br'
mc(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，電池的內阻可略去不計，伏特計是理想的。若 X 損壞並變成短路，下列哪些敘述正確？\\(1) 伏特計的讀數增加。\\(2) Z 的亮度不變。\\(3) Y 熄滅。',
   r'In the circuit shown, X, Y and Z are identical bulbs, the internal resistance of the cell is negligible and the voltmeter is ideal. If X becomes faulty and short-circuited, which of the following statements are correct?\\(1) The voltmeter reading increases.\\(2) The brightness of Z is unchanged.\\(3) Y goes out.',
   st('12'), [st('1'), st('2'), st('123')], 'A',
   r'X 短路後，Y 獨自接在電池兩端，電壓由 $\dfrac{\varepsilon}{2}$ 增至 $\varepsilon$，伏特計讀數增加，Y 變亮而非熄滅，所以 (1) 正確、(3) 錯誤。Z 在另一條支路，兩端電壓仍等於 $\varepsilon$，亮度不變，(2) 正確。',
   r'With X shorted, Y alone is across the cell and its voltage rises from $\dfrac{\varepsilon}{2}$ to $\varepsilon$: the voltmeter reading increases and Y becomes brighter rather than going out, so (1) is correct and (3) is wrong. Z is in another branch and its voltage is still $\varepsilon$, so its brightness is unchanged: (2) is correct.',
   **F(c))

# F35 難：有內阻，三燈並聯，一燈燒斷
eps, rr_, Rb = 12.0, 2.0, 6.0
c = Circ([('par', [[Lp('X', Rb)], [Lp('Y', Rb)], [Lp('Z', Rb)]])], cell='12 V', r=rr_, rlab=r'2.0 $\Omega$', bg=1.55)
r0, r1 = c.solve(eps=eps), c.solve({'Z': 'open'}, eps=eps)
I0, I1 = Ival(r0, 'X'), Ival(r1, 'X')
assert sf(I0) == '1.0' and sf(I1) == '1.2'
mc(FA, 3,
   r'三個相同的燈泡 X、Y 和 Z 並聯，接到一個電動勢為 12 V、內阻為 2.0 $\Omega$ 的電池，如圖所示。每個燈泡的電阻為 6.0 $\Omega$。若 Z 的燈絲燒斷，通過 X 的電流變為多少？假設燈泡的電阻保持不變。',
   r'Three identical bulbs X, Y and Z are connected in parallel to a cell of e.m.f. 12 V and internal resistance 2.0 $\Omega$ as shown. Each bulb has a resistance of 6.0 $\Omega$. If the filament of Z breaks, what will the current through X become? Assume that the resistances of the bulbs remain unchanged.',
   U(I1, 'A'), [U(I0, 'A'), U(eps / Rb, 'A'), U(1.5, 'A')], 'B',
   r'Z 燒斷後外電阻 $=\dfrac{6.0}{2}=3.0\ \Omega$，$I=\dfrac{12}{3.0+2.0}=2.4$ A，每個燈泡分得 %s A。A：燒斷前的電流（$\dfrac{12}{2.0+2.0}\div3$）；C：忽略內阻；D：誤以為總電流 3.0 A 不變，由兩個燈泡平分。' % sf(I1),
   r'With Z broken the external resistance is $\dfrac{6.0}{2}=3.0\ \Omega$, so $I=\dfrac{12}{3.0+2.0}=2.4$ A and each bulb carries %s A. A: the current before ($\dfrac{12}{2.0+2.0}\div3$); C: ignores the internal resistance; D: wrongly assumes the total current stays at 3.0 A and is shared by two bulbs.' % sf(I1),
   **F(c))

# F36 易：短路的描述
mc(FA, 1,
   r'下列哪一項描述電路中某燈泡被「短路」？',
   r'Which of the following describes a bulb in a circuit being "short-circuited"?',
   ('燈泡兩端被一條電阻近乎零的導線連接，電流繞過燈泡', 'The two ends of the bulb are joined by a wire of almost zero resistance, so the current bypasses the bulb'),
   [('燈泡的燈絲斷開，電流不能流過燈泡', 'The filament of the bulb breaks so that no current can flow through it'),
    ('燈泡的電阻變得非常大', 'The resistance of the bulb becomes very large'),
    ('整個電路的電流變為零', 'The current in the whole circuit becomes zero')], 'C',
   r'短路是指元件兩端被電阻近乎零的路徑連接，電流繞過該元件，元件兩端的電勢差近乎零。A：這是斷路；B：電阻很大相當於斷路；D：短路通常令電路電流增加，而不是變為零。',
   r'A short circuit means the two ends of a component are joined by a path of almost zero resistance, so the current bypasses the component and the p.d. across it is almost zero. A: this is an open circuit; B: a very large resistance behaves like an open circuit; D: a short circuit usually increases the current instead of making it zero.')

# F38 中：R1 串 (R2∥R3)，R3 斷路後 R1 的電壓
c = Circ([Rs('R1', 10.0, r'$R_1=10\ \Omega$'), ('par', [[Rs('R2', 20.0, r'$R_2=20\ \Omega$')], [Rs('R3', 20.0, r'$R_3=20\ \Omega$')]])], cell='12 V', wscale=1.3)
v0, v1 = Vval(c.solve(eps=12), 'R1'), Vval(c.solve({'R3': 'open'}, eps=12), 'R1')
assert sf(v0) == '6.0' and sf(v1) == '4.0'
mc(FA, 2,
   r'在圖示的電路中，12 V 電池的內阻可略去不計。若電阻器 $R_3$ 損壞並變成斷路，$R_1$ 兩端的電勢差變為多少？',
   r'In the circuit shown, the 12 V cell has negligible internal resistance. If resistor $R_3$ becomes faulty and open-circuited, what will the p.d. across $R_1$ become?',
   '4.0 V', ['6.0 V', '8.0 V', '12 V'], 'A',
   r'$R_3$ 斷開後 $R_1$ 與 $R_2$ 串聯：$I=\dfrac{12}{10+20}=0.40$ A，$V_1=0.40\times10=4.0$ V。B：斷開前的電勢差；C：$R_2$ 兩端的電勢差；D：誤以為全部電壓落在 $R_1$ 上。',
   r'With $R_3$ open, $R_1$ and $R_2$ are in series: $I=\dfrac{12}{10+20}=0.40$ A and $V_1=0.40\times10=4.0$ V. B: the p.d. before the fault; C: the p.d. across $R_2$; D: wrongly puts the whole voltage across $R_1$.',
   **F(c))

# F39 易：並聯 P、Q，伏特計跨 P，Q 燒斷
c = Circ([('par', [[Lp('P', 6.0)], [Lp('Q', 6.0)]])], above=[('V', 'V', 0, 0, 1)], cell='6.0 V')
r0, r1 = c.solve(), c.solve({'Q': 'open'})
assert chg(Vval(r0, 'V'), Vval(r1, 'V')) == 'same'
mc(FA, 1,
   r'兩個相同的燈泡 P 和 Q 並聯，接到一個內阻可略去不計的電池。一個理想的伏特計接在 P 的兩端，如圖所示。若 Q 的燈絲燒斷，伏特計的讀數和 P 的亮度會怎樣？',
   r'Two identical bulbs P and Q are connected in parallel to a cell of negligible internal resistance. An ideal voltmeter is connected across P as shown. If the filament of Q breaks, what happens to the voltmeter reading and the brightness of P?',
   ('伏特計的讀數不變，P 亮度不變', 'the voltmeter reading remains unchanged, the brightness of P remains unchanged'),
   [('伏特計的讀數增加，P 變亮', 'the voltmeter reading increases, P becomes brighter'),
    ('伏特計的讀數變為零，P 熄滅', 'the voltmeter reading becomes zero, P goes out'),
    ('伏特計的讀數不變，P 變亮', 'the voltmeter reading remains unchanged, P becomes brighter')], 'B',
   r'P 直接接在電池兩端，電池內阻可略，所以 P 兩端的電壓（伏特計讀數）仍等於電動勢，P 的電流和亮度都不變。D：電壓不變時電流也不變，亮度不會增加。',
   r'P is connected directly across the cell of negligible internal resistance, so the voltage across P (the voltmeter reading) is still the e.m.f. The current through P and its brightness are unchanged. D: with the same voltage the current is the same, so P cannot be brighter.',
   **F(c))

# =====================================================================
# MC：電錶（17 題）
# =====================================================================
# M1 易：安培計電阻要很小
mc(ME, 1,
   r'為甚麼安培計的電阻必須非常小？',
   r'Why must the resistance of an ammeter be very small?',
   ('安培計與元件串聯，電阻很小才不會明顯減少電路中的電流', 'An ammeter is connected in series with the component, so a very small resistance does not noticeably reduce the current in the circuit'),
   [('安培計與元件並聯，電阻很小才可讓大部分電流流過安培計', 'An ammeter is connected in parallel with the component, so a very small resistance lets most of the current flow through it'),
    ('電阻很小可令安培計兩端的電勢差等於電池的電動勢', 'A very small resistance makes the p.d. across the ammeter equal to the e.m.f. of the cell'),
    ('電阻很小只是為了防止安培計發熱，與讀數是否準確無關', 'A very small resistance only prevents the ammeter from heating up and has nothing to do with the accuracy of the reading')], 'B',
   r'安培計要與待測元件串聯，它本身的電阻加入電路，會令電流減少。電阻愈小，接入後電流的改變愈小，讀數愈接近原本的電流。A：安培計不是並聯的；C：理想安培計兩端的電勢差近乎零；D：電阻小主要是為了讀數準確。',
   r'An ammeter is connected in series with the component, so its own resistance is added to the circuit and reduces the current. The smaller its resistance, the smaller the change in current and the closer the reading is to the original current. A: an ammeter is not connected in parallel; C: the p.d. across an ideal ammeter is almost zero; D: the small resistance is mainly for an accurate reading.')

# M2 易：支路安培計讀數
c = Circ([Lp('L1', 6.0, r'L$_1$'), ('par', [[Lp('L2', 6.0, r'L$_2$'), Am('A2', lab=r'A$_2$')], [Lp('L3', 6.0, r'L$_3$'), Wi('w4')]])],
         cell='', mainA=Am('A1', lab=r'A$_1$'))
r0 = c.solve()
k = Ival(r0, 'A2') / Ival(r0, 'A1')
assert abs(k - 0.5) < 1e-9
mc(ME, 1,
   r'在圖示的電路中，L$_1$、L$_2$ 和 L$_3$ 是相同的燈泡，安培計 A$_1$ 和 A$_2$ 都是理想的。A$_1$ 的讀數是 0.60 A。A$_2$ 的讀數是多少？',
   r'In the circuit shown, L$_1$, L$_2$ and L$_3$ are identical bulbs and ammeters A$_1$ and A$_2$ are ideal. The reading of A$_1$ is 0.60 A. What is the reading of A$_2$?',
   '0.30 A', ['0.60 A', '0.20 A', '1.2 A'], 'C',
   r'A$_1$ 在主線上，量度通過 L$_1$ 的總電流 0.60 A。電流在並聯部分分成兩份，L$_2$ 和 L$_3$ 電阻相同，各分得 $\dfrac{0.60}{2}=0.30$ A。A：誤以為串聯在支路的安培計讀數等於主線電流；B：誤把電流平分給三個燈泡。',
   r'A$_1$ is in the main circuit and measures the total current 0.60 A through L$_1$. The current splits in the parallel part; L$_2$ and L$_3$ have equal resistance, so each carries $\dfrac{0.60}{2}=0.30$ A. A: wrongly thinks an ammeter in a branch reads the main current; B: wrongly shares the current among three bulbs.',
   **F(c))

# M3 中：安培計誤接在 L2 兩端
c = Circ([Lp('L1', 6.0, r'L$_1$'), Lp('L2', 6.0, r'L$_2$')], above=[('A', 'A', 1, 1, 1, 0.0, 'A')], cell='6.0 V')
c0 = Circ([Lp('L1', 6.0), Lp('L2', 6.0)], cell='6.0 V')
r0, r1 = c0.solve(), c.solve()
assert Pw(r1, 'L2') < 1e-9 and bright(Pw(r0, 'L1'), Pw(r1, 'L1')) == 'br'
mc(ME, 2,
   r'兩個相同的燈泡 L$_1$ 和 L$_2$ 串聯，接到一個內阻可略去不計的電池。一名學生想量度電路中的電流，卻把一個理想的安培計接在 L$_2$ 的兩端，如圖所示。下列哪一項正確？',
   r'Two identical bulbs L$_1$ and L$_2$ are connected in series to a cell of negligible internal resistance. A student wants to measure the current in the circuit but connects an ideal ammeter across L$_2$ as shown. Which of the following is correct?',
   ('L$_2$ 熄滅，L$_1$ 比接上安培計前亮', 'L$_2$ goes out and L$_1$ is brighter than before the ammeter is connected'),
   [('兩個燈泡的亮度不變，安培計讀數等於電路中的電流', 'the brightness of both bulbs is unchanged and the ammeter reads the current in the circuit'),
    ('兩個燈泡都熄滅，安培計讀數為零', 'both bulbs go out and the ammeter reads zero'),
    ('L$_1$ 熄滅，L$_2$ 比接上安培計前亮', 'L$_1$ goes out and L$_2$ is brighter than before the ammeter is connected')], 'D',
   r'理想安培計的電阻為零，接在 L$_2$ 兩端等於把 L$_2$ 短路，L$_2$ 熄滅。電路只剩 L$_1$，L$_1$ 兩端的電壓由 3.0 V 增至 6.0 V，所以 L$_1$ 變亮，安培計的讀數是增加了的電流，並非原本電路中的電流。',
   r'An ideal ammeter has zero resistance, so connecting it across L$_2$ short-circuits L$_2$ and L$_2$ goes out. Only L$_1$ is left, and the voltage across it rises from 3.0 V to 6.0 V, so L$_1$ becomes brighter. The ammeter reads the increased current, not the original current in the circuit.',
   **F(c))

# M4 中：非理想安培計令電流減少的百分比
eps, R, ra = 6.0, 4.0, 0.20
It, Im = eps / R, eps / (R + ra)
pct = (It - Im) / It * 100
assert sf(pct) == '4.8'
mc(ME, 2,
   r'一個 4.0 $\Omega$ 的電阻器接到一個內阻可略去不計的 6.0 V 電池。用一個電阻為 0.20 $\Omega$ 的安培計與電阻器串聯以量度電流。與沒有接上安培計時的電流相比，安培計的讀數小了百分之幾？',
   r'A 4.0 $\Omega$ resistor is connected to a 6.0 V cell of negligible internal resistance. An ammeter of resistance 0.20 $\Omega$ is connected in series with the resistor to measure the current. Compared with the current without the ammeter, by what percentage is the ammeter reading smaller?',
   r'4.8 \%', [r'5.0 \%', r'0.20 \%', r'95 \%'], 'A',
   r'沒有安培計：$I=\dfrac{6.0}{4.0}=1.5$ A；接上後：$I=\dfrac{6.0}{4.2}=%s$ A。百分比 $=\dfrac{1.5-%s}{1.5}\times100\%%=%s\%%$。B：誤用 $\dfrac{0.20}{4.0}$；C：把電阻值當作百分比；D：讀數佔原來電流的百分比。' % (sf(Im, 3), sf(Im, 3), sf(pct)),
   r'Without the ammeter: $I=\dfrac{6.0}{4.0}=1.5$ A; with it: $I=\dfrac{6.0}{4.2}=%s$ A. Percentage $=\dfrac{1.5-%s}{1.5}\times100\%%=%s\%%$. B: wrongly uses $\dfrac{0.20}{4.0}$; C: takes the resistance as a percentage; D: the reading as a percentage of the original current.' % (sf(Im, 3), sf(Im, 3), sf(pct)))

# M5 難：接上非理想伏特計 V2 後 V1 的讀數
c = Circ([Rs('R1', 30e3, r'30 k$\Omega$'), Rs('R2', 60e3, r'60 k$\Omega$')],
         above=[('V', 'V1', 0, 0, 1, None, r'V$_1$'), ('V', 'V2', 1, 1, 1, 60e3, r'V$_2$')], cell='9.0 V', wscale=1.2)
c0 = Circ([Rs('R1', 30e3), Rs('R2', 60e3)], above=[('V', 'V1', 0, 0, 1)])
v0, v1 = Vval(c0.solve(eps=9), 'V1'), Vval(c.solve(eps=9), 'V1')
assert sf(v0) == '3.0' and sf(v1) == '4.5'
mc(ME, 3,
   r'一個 30 k$\Omega$ 和一個 60 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。理想的伏特計 V$_1$ 接在 30 k$\Omega$ 電阻器兩端，讀數為 3.0 V。其後把一個電阻為 60 k$\Omega$ 的伏特計 V$_2$ 接在 60 k$\Omega$ 電阻器兩端，如圖所示。V$_1$ 的讀數變為多少？',
   r'A 30 k$\Omega$ resistor and a 60 k$\Omega$ resistor are connected in series to a 9.0 V cell of negligible internal resistance. An ideal voltmeter V$_1$ connected across the 30 k$\Omega$ resistor reads 3.0 V. A voltmeter V$_2$ of resistance 60 k$\Omega$ is then connected across the 60 k$\Omega$ resistor as shown. What does the reading of V$_1$ become?',
   '4.5 V', ['3.0 V', '6.0 V', '1.5 V'], 'B',
   r'V$_2$ 與 60 k$\Omega$ 並聯，等效電阻 $=30$ k$\Omega$，與 30 k$\Omega$ 的電阻器平分電壓，所以 V$_1$ 讀數 $=\dfrac{9.0}{2}=4.5$ V。A：忽略 V$_2$ 的電阻；C：60 k$\Omega$ 電阻器原本的電壓；D：誤以為 V$_1$ 的讀數減少。',
   r'V$_2$ in parallel with the 60 k$\Omega$ resistor gives 30 k$\Omega$, which shares the voltage equally with the 30 k$\Omega$ resistor, so V$_1$ reads $\dfrac{9.0}{2}=4.5$ V. A: ignores the resistance of V$_2$; C: the original voltage across the 60 k$\Omega$ resistor; D: wrongly thinks the reading of V$_1$ decreases.',
   **F(c))

# M6 易：選擇安培計量程
mc(ME, 1,
   r'一名學生要量度一個約 0.24 A 的電流。他有兩個指針式安培計，量程分別是 0–0.6 A 和 0–3 A。應選用哪一個？為甚麼？',
   r'A student wants to measure a current of about 0.24 A. He has two analogue ammeters with ranges 0–0.6 A and 0–3 A. Which one should he use and why?',
   ('0–0.6 A，因為指針偏轉較大，讀數較準確', '0–0.6 A, because the pointer deflects more and the reading is more accurate'),
   [('0–3 A，因為量程較大，讀數較準確', '0–3 A, because its range is larger and the reading is more accurate'),
    ('0–0.6 A，因為它的電阻較大', '0–0.6 A, because its resistance is larger'),
    ('兩個都一樣，因為讀數相同', 'either one, because the readings are the same')], 'C',
   r'電流 0.24 A 在兩個量程之內。用 0–0.6 A 時指針偏轉到刻度的大約 40\%，用 0–3 A 只偏轉 8\%，偏轉愈大，讀數的百分誤差愈小。B：量程較大的安培計電阻通常較小，而且這不是選擇的理由；A、D：量程大反而令讀數不準確。',
   r'0.24 A is within both ranges. On the 0–0.6 A range the pointer deflects to about 40\% of the scale, but only 8\% on the 0–3 A range. A larger deflection gives a smaller percentage error in the reading. B: an ammeter of a larger range usually has a smaller resistance, but this is not the reason for the choice; A, D: a larger range makes the reading less accurate.')

# M8 中：非理想安培計，伏特計跨燈泡讀數
eps, ra, RL = 9.0, 1.5, 7.5
c = Circ([Lp('L', RL, 'L')], above=[('V', 'V', 0, 0, 1)], cell='9.0 V', mainA=Am('A', ra))
vv = Vval(c.solve(eps=eps), 'V')
assert sf(vv) == '7.5'
mc(ME, 2,
   r'在圖示的電路中，9.0 V 電池的內阻可略去不計。安培計的電阻為 1.5 $\Omega$，燈泡 L 的電阻為 7.5 $\Omega$，伏特計是理想的。伏特計的讀數是多少？',
   r'In the circuit shown, the 9.0 V cell has negligible internal resistance. The ammeter has a resistance of 1.5 $\Omega$, bulb L has a resistance of 7.5 $\Omega$ and the voltmeter is ideal. What is the voltmeter reading?',
   '7.5 V', ['9.0 V', '1.5 V', '4.5 V'], 'D',
   r'$I=\dfrac{9.0}{1.5+7.5}=1.0$ A，L 兩端的電壓 $=1.0\times7.5=7.5$ V。A：忽略安培計的電阻；B：安培計兩端的電壓；C：誤以為電壓由兩者平分。',
   r'$I=\dfrac{9.0}{1.5+7.5}=1.0$ A and the voltage across L $=1.0\times7.5=7.5$ V. A: ignores the resistance of the ammeter; B: the voltage across the ammeter; C: wrongly shares the voltage equally.',
   **F(c))

# M9 中：伏特計量度電動勢（判斷題）
mc(ME, 2,
   r'一個電池的電動勢為 $\varepsilon$，內阻為 $r$。下列有關用伏特計量度它的敘述，哪些正確？\\(1) 開關斷開、電池沒有輸出電流時，接在電池兩端的理想伏特計讀數等於 $\varepsilon$。\\(2) 電池推動外電路的電流時，接在電池兩端的伏特計讀數小於 $\varepsilon$。\\(3) 把一個電阻很小的伏特計單獨接在電池兩端，讀數仍等於 $\varepsilon$。',
   r'A cell has e.m.f. $\varepsilon$ and internal resistance $r$. Which of the following statements about measuring it with a voltmeter are correct?\\(1) When the switch is open and the cell delivers no current, an ideal voltmeter across the cell reads $\varepsilon$.\\(2) When the cell drives a current in an external circuit, a voltmeter across the cell reads less than $\varepsilon$.\\(3) If a voltmeter of very small resistance alone is connected across the cell, it still reads $\varepsilon$.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'伏特計讀數是端電壓 $V=\varepsilon-Ir$。(1)：理想伏特計不取電流，$I=0$，$V=\varepsilon$，正確。(2)：有電流時 $Ir>0$，$V<\varepsilon$，正確。(3)：電阻很小的伏特計會從電池取得較大電流，$Ir$ 不可略，讀數小於 $\varepsilon$，錯誤。',
   r'The voltmeter reads the terminal voltage $V=\varepsilon-Ir$. (1): an ideal voltmeter draws no current, so $I=0$ and $V=\varepsilon$: correct. (2): with a current, $Ir>0$ so $V<\varepsilon$: correct. (3): a voltmeter of very small resistance draws a large current from the cell, so $Ir$ is not negligible and the reading is less than $\varepsilon$: wrong.')

# M10 中：兩個伏特計串聯
c = Circ([Vm('V1', 10e3, r'V$_1$'), Vm('V2', 20e3, r'V$_2$')], cell='9.0 V')
r0 = c.solve(eps=9)
v1, v2 = Vval(r0, 'V1'), Vval(r0, 'V2')
assert sf(v1) == '3.0' and sf(v2) == '6.0'
mc(ME, 2,
   r'兩個伏特計 V$_1$ 和 V$_2$ 串聯，接到一個內阻可略去不計的 9.0 V 電池，如圖所示。V$_1$ 的電阻為 10 k$\Omega$，V$_2$ 的電阻為 20 k$\Omega$。V$_1$ 和 V$_2$ 的讀數分別是多少？',
   r'Two voltmeters V$_1$ and V$_2$ are connected in series to a 9.0 V cell of negligible internal resistance as shown. V$_1$ has a resistance of 10 k$\Omega$ and V$_2$ has a resistance of 20 k$\Omega$. What are the readings of V$_1$ and V$_2$?',
   ('V$_1$：3.0 V，V$_2$：6.0 V', 'V$_1$: 3.0 V, V$_2$: 6.0 V'),
   [('V$_1$：6.0 V，V$_2$：3.0 V', 'V$_1$: 6.0 V, V$_2$: 3.0 V'), ('V$_1$：4.5 V，V$_2$：4.5 V', 'V$_1$: 4.5 V, V$_2$: 4.5 V'),
    ('V$_1$：0 V，V$_2$：0 V', 'V$_1$: 0 V, V$_2$: 0 V')], 'C',
   r'每個伏特計都可看成一個電阻器，讀數就是它自己兩端的電勢差。兩者串聯，電流相同，電壓按電阻分配：$V_1=9.0\times\dfrac{10}{30}=3.0$ V，$V_2=6.0$ V。A：把分配比例對調；B：誤以為平分；D：誤以為伏特計不能有電流通過。',
   r'Each voltmeter behaves as a resistor and reads the p.d. across itself. In series they carry the same current, so the voltage is shared in proportion to resistance: $V_1=9.0\times\dfrac{10}{30}=3.0$ V and $V_2=6.0$ V. A: swaps the shares; B: wrongly shares equally; D: wrongly thinks no current can pass through a voltmeter.',
   **F(c))

# M11 難：有內阻的電池＋非理想安培計
eps, r_, R, ra = 1.5, 0.50, 2.0, 0.50
Im = eps / (R + r_ + ra)
assert sf(Im) == '0.50'
c = Circ([Rs('R', R, r'2.0 $\Omega$')], cell='1.5 V', r=r_, rlab=r'0.50 $\Omega$', mainA=Am('A', ra))
assert sf(Ival(c.solve(eps=eps), 'A')) == '0.50'
mc(ME, 3,
   r'一個電動勢為 1.5 V、內阻為 0.50 $\Omega$ 的電池接到一個 2.0 $\Omega$ 的電阻器。一個電阻為 0.50 $\Omega$ 的安培計串聯在電路中，如圖所示。安培計的讀數是多少？',
   r'A cell of e.m.f. 1.5 V and internal resistance 0.50 $\Omega$ is connected to a 2.0 $\Omega$ resistor. An ammeter of resistance 0.50 $\Omega$ is connected in series in the circuit as shown. What is the ammeter reading?',
   '0.50 A', ['0.60 A', '0.75 A', '1.5 A'], 'D',
   r'總電阻 $=2.0+0.50+0.50=3.0\ \Omega$，$I=\dfrac{1.5}{3.0}=0.50$ A。A：忽略安培計的電阻（$\dfrac{1.5}{2.5}$）；B：同時忽略內阻和安培計電阻；C：漏了 2.0 $\Omega$ 電阻器，只計內阻和安培計電阻（$\dfrac{1.5}{0.50+0.50}$）。',
   r'Total resistance $=2.0+0.50+0.50=3.0\ \Omega$, so $I=\dfrac{1.5}{3.0}=0.50$ A. A: ignores the ammeter resistance ($\dfrac{1.5}{2.5}$); B: ignores both the internal resistance and the ammeter resistance; C: omits the 2.0 $\Omega$ resistor and uses only the internal resistance and the ammeter resistance ($\dfrac{1.5}{0.50+0.50}$).',
   **F(c))

# M12 中：由讀數求安培計電阻
eps, R, Im = 4.5, 8.0, 0.50
ra = eps / Im - R
assert sf(ra) == '1.0'
mc(ME, 2,
   r'一個 8.0 $\Omega$ 的電阻器與一個安培計串聯，接到一個內阻可略去不計的 4.5 V 電池。安培計的讀數是 0.50 A。安培計的電阻是多少？',
   r'An 8.0 $\Omega$ resistor is connected in series with an ammeter to a 4.5 V cell of negligible internal resistance. The ammeter reads 0.50 A. What is the resistance of the ammeter?',
   r'1.0 $\Omega$', [r'9.0 $\Omega$', r'0.50 $\Omega$', r'0 $\Omega$'], 'A',
   r'總電阻 $=\dfrac{4.5}{0.50}=9.0\ \Omega$，安培計電阻 $=9.0-8.0=1.0\ \Omega$。B：電路的總電阻；C：把電流數值當作電阻；D：把安培計當作理想。',
   r'Total resistance $=\dfrac{4.5}{0.50}=9.0\ \Omega$, so the ammeter resistance $=9.0-8.0=1.0\ \Omega$. B: the total resistance of the circuit; C: takes the current value as the resistance; D: treats the ammeter as ideal.')

# M13 易：伏特計接在哪兩點讀數為零
c = Circ([Lp('L', 6.0, 'L'), Wi('wq'), Rs('R', 6.0, '$R$')], cell='6.0 V', mg=0.5,
         nodes={'P': (0, 'below'), 'Q': (1, 'below'), 'X': (2, 'below'), 'Y': (3, 'below')})
mc(ME, 1,
   r'在圖示的電路中，電池的內阻可略去不計，燈泡 L 亮著。把一個理想的伏特計接在下列哪兩點之間，讀數會是零？',
   r'In the circuit shown, the internal resistance of the cell is negligible and bulb L is lit. Between which two points will an ideal voltmeter read zero?',
   ('Q 和 X', 'Q and X'), [('P 和 Q', 'P and Q'), ('X 和 Y', 'X and Y'), ('P 和 Y', 'P and Y')], 'B',
   r'Q 和 X 之間只有一段電阻可略去不計的導線，兩端的電勢差 $=IR\approx0$。P、Q 之間是燈泡 L，X、Y 之間是電阻器 $R$，兩者都有電流和電阻，電勢差不為零；P 和 Y 之間是 L 和 $R$ 的總電勢差，等於電池的電壓。',
   r'Between Q and X there is only a connecting wire of negligible resistance, so the p.d. is $IR\approx0$. Between P and Q is bulb L and between X and Y is resistor $R$; both carry current and have resistance, so the p.d.s are not zero. Between P and Y is the total p.d. across L and $R$, equal to the voltage of the cell.',
   **F(c))

# M15 難：安培計放在不同位置（判斷題）
c = Circ([Wi('wp', 'P'), Lp('L1', 6.0, r'L$_1$'), Wi('wq', 'Q'), ('par', [[Lp('L2', 6.0, r'L$_2$'), Wi('wr', 'R')], [Lp('L3', 6.0, r'L$_3$'), Wi('ws', 'S')]])],
         cell='6.0 V', wscale=0.95)
r0 = c.solve()
assert abs(Ival(r0, 'wp') - Ival(r0, 'wq')) < 1e-9 and abs(Ival(r0, 'wr') + Ival(r0, 'ws') - Ival(r0, 'wq')) < 1e-9 and abs(2 * Ival(r0, 'wr') - Ival(r0, 'wp')) < 1e-9
mc(ME, 3,
   r'在圖示的電路中，L$_2$ 和 L$_3$ 是相同的燈泡，L$_1$ 是另一個燈泡。一名學生把同一個理想的安培計依次接入 P、Q、R 和 S 四點量度電流。下列哪些敘述正確？\\(1) 在 P 和 Q 的讀數相同。\\(2) 在 R 的讀數是在 P 的讀數的一半。\\(3) 在 R 和 S 的讀數之和等於在 Q 的讀數。',
   r'In the circuit shown, L$_2$ and L$_3$ are identical bulbs and L$_1$ is another bulb. A student connects the same ideal ammeter at points P, Q, R and S in turn to measure the current. Which of the following statements are correct?\\(1) The readings at P and Q are the same.\\(2) The reading at R is half of that at P.\\(3) The sum of the readings at R and S equals the reading at Q.',
   st('123'), [st('1'), st('13'), st('3')], 'C',
   r'P、Q 都在主線上，與 L$_1$ 串聯，電流相同，(1) 正確。主線電流在接點分流，L$_2$、L$_3$ 相同，各分得一半，所以 R 的讀數是 P 的一半，(2) 正確；R 和 S 的電流之和等於流入接點的電流，即 Q 的讀數，(3) 正確。理想安培計電阻為零，接入任何位置都不會改變電流。',
   r'P and Q are both in the main circuit in series with L$_1$, so they carry the same current: (1) is correct. The main current splits at the junction; L$_2$ and L$_3$ are identical, so each takes half, and the reading at R is half of that at P: (2) is correct. The currents at R and S add up to the current entering the junction, i.e. the reading at Q: (3) is correct. An ideal ammeter has zero resistance, so inserting it anywhere does not change the current.',
   **F(c))

# M17 難：非理想伏特計的百分誤差
R1 = R2 = 50e3
RV = 200e3
c = Circ([Rs('R1', R1, r'50 k$\Omega$'), Rs('R2', R2, r'50 k$\Omega$')], above=[('V', 'V', 1, 1, 1, RV)], cell='6.0 V', wscale=1.15)
vv = Vval(c.solve(eps=6.0), 'V')
pct = (3.0 - vv) / 3.0 * 100
assert sf(vv, 3) == '2.67' and sf(pct) == '11'
mc(ME, 3,
   r'兩個 50 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。一個電阻為 200 k$\Omega$ 的伏特計接在其中一個電阻器兩端，如圖所示。伏特計的讀數比未接上伏特計時該電阻器兩端的電勢差小了百分之幾？',
   r'Two 50 k$\Omega$ resistors are connected in series to a 6.0 V cell of negligible internal resistance. A voltmeter of resistance 200 k$\Omega$ is connected across one of the resistors as shown. By what percentage is the voltmeter reading smaller than the p.d. across that resistor before the voltmeter is connected?',
   r'11 \%', [r'25 \%', r'20 \%', r'5.6 \%'], 'D',
   r'並聯電阻 $=\dfrac{50\times200}{50+200}=40$ k$\Omega$，讀數 $=6.0\times\dfrac{40}{50+40}=%s$ V。未接上時為 3.0 V，小了 $\dfrac{3.0-%s}{3.0}\times100\%%=%s\%%$。A：誤用 $\dfrac{50}{200}$；B：並聯後電阻減少的百分比；C：只計算了一半。' % (sf(vv, 3), sf(vv, 3), sf(pct)),
   r'Parallel resistance $=\dfrac{50\times200}{50+200}=40$ k$\Omega$, so the reading $=6.0\times\dfrac{40}{50+40}=%s$ V. Before connection it is 3.0 V, so it is smaller by $\dfrac{3.0-%s}{3.0}\times100\%%=%s\%%$. A: wrongly uses $\dfrac{50}{200}$; B: the percentage decrease in resistance; C: only half of the answer.' % (sf(vv, 3), sf(vv, 3), sf(pct)),
   **F(c))

# M18 易：伏特計跨斷開的開關
c = Circ([Lp('L', 6.0, 'L'), Sw('S', 'S')], above=[('V', 'V', 1, 1, 1)], cell='6.0 V')
va, vb = Vval(c.solve(), 'V'), Vval(c.solve({'S': 'closed'}), 'V')
assert sf(va) == '6.0' and vb < 1e-6
mc(ME, 1,
   r'在圖示的電路中，6.0 V 電池的內阻可略去不計，一個理想的伏特計接在開關 S 的兩端。S 斷開時和閉合時，伏特計的讀數分別是多少？',
   r'In the circuit shown, the 6.0 V cell has negligible internal resistance and an ideal voltmeter is connected across switch S. What are the voltmeter readings when S is open and when S is closed?',
   ('斷開時 6.0 V，閉合時 0 V', '6.0 V when open, 0 V when closed'),
   [('斷開時 0 V，閉合時 6.0 V', '0 V when open, 6.0 V when closed'), ('斷開時 0 V，閉合時 0 V', '0 V when open, 0 V when closed'),
    ('斷開時 3.0 V，閉合時 3.0 V', '3.0 V when open, 3.0 V when closed')], 'B',
   r'S 斷開時沒有電流，L 兩端沒有電勢差，伏特計經 L 接到電池兩極，讀數為 6.0 V。S 閉合時開關電阻近乎零，兩端電勢差 $=IR\approx0$，全部電壓落在 L 上。A：把兩種情況對調。',
   r'With S open there is no current and no p.d. across L, so the voltmeter is connected (through L) across the cell and reads 6.0 V. With S closed the switch has almost zero resistance, so the p.d. across it is $IR\approx0$ and the whole voltage is across L. A: swaps the two cases.',
   **F(c))

# M19 中：實際安培計（判斷題）
mc(ME, 2,
   r'一個電阻很小但不為零的安培計串聯在一個燈泡電路中，以量度電流。下列哪些敘述正確？\\(1) 接上安培計後，電路中的電流稍為減少。\\(2) 安培計的讀數是接上安培計之後電路中的電流。\\(3) 安培計的讀數大於接上安培計之前電路中的電流。',
   r'An ammeter of very small but non-zero resistance is connected in series in a bulb circuit to measure the current. Which of the following statements are correct?\\(1) After the ammeter is connected, the current in the circuit decreases slightly.\\(2) The ammeter reading is the current in the circuit after the ammeter is connected.\\(3) The ammeter reading is larger than the current in the circuit before the ammeter is connected.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'安培計的電阻加入電路，總電阻增加，電流稍為減少，(1) 正確；安培計量度的是流過它本身的電流，即接上後的電流，(2) 正確；這個電流比原本的小，所以 (3) 錯誤。',
   r'The ammeter adds resistance to the circuit, so the total resistance increases and the current decreases slightly: (1) is correct. The ammeter measures the current through itself, i.e. the current after it is connected: (2) is correct. This current is smaller than the original one, so (3) is wrong.')

# M20 中：伏特計電阻有限時量度電動勢
eps, r_, RV = 1.50, 1.0, 49.0
vv = eps * RV / (RV + r_)
assert sf(vv, 3) == '1.47'
mc(ME, 2,
   r'一個電動勢為 1.50 V、內阻為 1.0 $\Omega$ 的電池，兩端只接上一個電阻為 49 $\Omega$ 的伏特計。伏特計的讀數是多少？',
   r'A cell of e.m.f. 1.50 V and internal resistance 1.0 $\Omega$ has only a voltmeter of resistance 49 $\Omega$ connected across it. What is the voltmeter reading?',
   '1.47 V', ['1.50 V', '1.44 V', '1.53 V'], 'D',
   r'伏特計有電流 $I=\dfrac{1.50}{49+1.0}=0.030$ A，讀數 $=\varepsilon-Ir=1.50-0.030\times1.0=%s$ V。A：當伏特計是理想的；B：誤以 $\dfrac{48}{50}$ 計算；C：誤把 $Ir$ 加到電動勢上。' % sf(vv, 3),
   r'The voltmeter draws $I=\dfrac{1.50}{49+1.0}=0.030$ A, so the reading $=\varepsilon-Ir=1.50-0.030\times1.0=%s$ V. A: treats the voltmeter as ideal; B: wrongly uses $\dfrac{48}{50}$; C: wrongly adds $Ir$ to the e.m.f.' % sf(vv, 3))

# =====================================================================
# SQ：斷路與短路（20 題）
# =====================================================================
# FS1 易
c = Circ([Lp('X', 10.0), Lp('Y', 10.0)], cell='6.0 V', mainA='A')
I0 = Ival(c.solve(), 'A')
assert sf(I0) == '0.30'
sq(FA, 1,
   r'兩個相同的燈泡 X 和 Y 與一個理想的安培計串聯，接到一個內阻可略去不計的 6.0 V 電池，如圖所示。每個燈泡的電阻為 10 $\Omega$。',
   r'Two identical bulbs X and Y are connected in series with an ideal ammeter to a 6.0 V cell of negligible internal resistance as shown. Each bulb has a resistance of 10 $\Omega$.',
   [P(2, 2, r'求安培計的讀數。', r'Find the ammeter reading.',
      r'$I=\dfrac{6.0}{10+10}$ \quad 1M\\$=0.30$ A \quad 1A', r'$I=\dfrac{6.0}{10+10}$ \quad 1M\\$=0.30$ A \quad 1A', '1M+1A'),
    P(2, 2, r'X 的燈絲燒斷。描述 Y 和安培計讀數的變化。', r'The filament of X breaks. Describe what happens to Y and to the ammeter reading.',
      r'Y 熄滅 \quad 1\\安培計的讀數變為零（電路斷開，沒有電流） \quad 1', r'Y goes out \quad 1\\The ammeter reading becomes zero (the circuit is broken and there is no current) \quad 1', '1+1'),
    P(1, 2, r'參考 (b) 的結果，解釋為何家居的燈通常以並聯方式連接。', r'With reference to the result in (b), explain why lamps in a home are usually connected in parallel.',
      r'並聯時每盞燈各有自己的電流路徑，一盞燈燒斷不會令其他燈熄滅 \quad 1', r'In parallel each lamp has its own current path, so one lamp burning out does not make the others go out \quad 1', '1')],
   **F(c))

# FS2 易
c = Circ([('par', [[Lp('P', 12.0)], [Lp('Q', 12.0)]])], cell='6.0 V', mainA='A')
I0, I1 = Ival(c.solve(), 'A'), Ival(c.solve({'P': 'open'}), 'A')
assert sf(I0) == '1.0' and sf(I1) == '0.50'
sq(FA, 1,
   r'兩個相同的燈泡 P 和 Q 並聯，接到一個內阻可略去不計的 6.0 V 電池，一個理想的安培計接在主線上，如圖所示。每個燈泡的電阻為 12 $\Omega$。假設燈泡的電阻保持不變。',
   r'Two identical bulbs P and Q are connected in parallel to a 6.0 V cell of negligible internal resistance, with an ideal ammeter in the main circuit as shown. Each bulb has a resistance of 12 $\Omega$. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 2, r'求安培計的讀數。', r'Find the ammeter reading.',
      r'每條支路的電流 $=\dfrac{6.0}{12}=0.50$ A \quad 1M\\讀數 $=2\times0.50=1.0$ A \quad 1A', r'Current in each branch $=\dfrac{6.0}{12}=0.50$ A \quad 1M\\Reading $=2\times0.50=1.0$ A \quad 1A', '1M+1A'),
    P(1, 2, r'P 的燈絲燒斷。安培計的讀數變為多少？', r'The filament of P breaks. What does the ammeter reading become?',
      r'0.50 A \quad 1A', r'0.50 A \quad 1A', '1A'),
    P(2, 3, r'P 燒斷後，Q 的亮度有沒有改變？試解釋。', r'After P breaks, does the brightness of Q change? Explain.',
      r'不變 \quad 1\\Q 仍直接接在電池兩端，兩端的電壓仍是 6.0 V，電流不變 \quad 1', r'No change \quad 1\\Q is still connected directly across the cell, so the voltage across it is still 6.0 V and its current is unchanged \quad 1', '1+1')],
   **F(c))

# FS3 易
c = Circ([Lp('X', 6.0), Lp('Y', 6.0)], above=[('S', 'S', 1, 1, 1, None, 'S')], cell='6.0 V', mainA='A')
I0, I1 = Ival(c.solve(), 'A'), Ival(c.solve({'S': 'closed'}), 'A')
assert sf(I0) == '0.50' and sf(I1) == '1.0'
sq(FA, 1,
   r'在圖示的電路中，X 和 Y 是相同的燈泡，每個電阻為 6.0 $\Omega$。6.0 V 電池的內阻可略去不計，安培計是理想的。開關 S 接在 Y 的兩端。假設燈泡的電阻保持不變。',
   r'In the circuit shown, X and Y are identical bulbs, each of resistance 6.0 $\Omega$. The 6.0 V cell has negligible internal resistance and the ammeter is ideal. Switch S is connected across Y. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 2, r'S 斷開時，求安培計的讀數。', r'Find the ammeter reading when S is open.',
      r'$I=\dfrac{6.0}{6.0+6.0}$ \quad 1M\\$=0.50$ A \quad 1A', r'$I=\dfrac{6.0}{6.0+6.0}$ \quad 1M\\$=0.50$ A \quad 1A', '1M+1A'),
    P(2, 2, r'閉合 S。求安培計的新讀數，並指出 Y 的情況。', r'S is closed. Find the new ammeter reading and state what happens to Y.',
      r'$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\Y 被短路而熄滅 \quad 1', r'$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\Y is short-circuited and goes out \quad 1', '1A+1'),
    P(1, 1, r'閉合 S 後，X 變亮、變暗還是亮度不變？', r'After S is closed, does X become brighter, dimmer or remain unchanged?',
      r'變亮 \quad 1', r'Brighter \quad 1', '1')],
   **F(c))

# FS4 中
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0)], [Lp('Z', 6.0)]])], cell='9.0 V')
r0, r1 = c.solve(eps=9), c.solve({'Z': 'open'}, eps=9)
assert sf(Ival(r0, 'X')) == '1.0' and sf(Ival(r0, 'Y')) == '0.50' and sf(Ival(r1, 'X')) == '0.75'
sq(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 6.0 $\Omega$。9.0 V 電池的內阻可略去不計。假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 6.0 $\Omega$. The 9.0 V cell has negligible internal resistance. Assume that the resistances of the bulbs remain unchanged.',
   [P(3, 3, r'求通過 X 的電流和通過 Y 的電流。', r'Find the current through X and the current through Y.',
      r'總電阻 $=6.0+\dfrac{6.0}{2}=9.0\ \Omega$ \quad 1M\\$I_X=\dfrac{9.0}{9.0}=1.0$ A \quad 1A\\$I_Y=\dfrac{1.0}{2}=0.50$ A \quad 1A',
      r'Total resistance $=6.0+\dfrac{6.0}{2}=9.0\ \Omega$ \quad 1M\\$I_X=\dfrac{9.0}{9.0}=1.0$ A \quad 1A\\$I_Y=\dfrac{1.0}{2}=0.50$ A \quad 1A', '1M+2A'),
    P(2, 2, r'Z 的燈絲燒斷。求通過 X 的新電流。', r'The filament of Z breaks. Find the new current through X.',
      r'X 與 Y 串聯：$I=\dfrac{9.0}{6.0+6.0}$ \quad 1M\\$=0.75$ A \quad 1A', r'X and Y are in series: $I=\dfrac{9.0}{6.0+6.0}$ \quad 1M\\$=0.75$ A \quad 1A', '1M+1A'),
    P(2, 2, r'Z 燒斷後，X 和 Y 的亮度各有甚麼改變？', r'After Z breaks, how does the brightness of X and of Y change?',
      r'X 變暗（電流由 1.0 A 減至 0.75 A） \quad 1\\Y 變亮（電流由 0.50 A 增至 0.75 A） \quad 1', r'X becomes dimmer (current falls from 1.0 A to 0.75 A) \quad 1\\Y becomes brighter (current rises from 0.50 A to 0.75 A) \quad 1', '1+1')],
   **F(c))

# FS5 中
R5, E5 = 10.0, 4.5
c = Circ([('par', [[Lp('X', R5)], [Lp('Y', R5)]]), Lp('Z', R5)], above=[('V', 'V', 1, 1, 1)], cell='%s V' % sf(E5))
r0, r1 = c.solve(eps=E5), c.solve({'X': 'short'}, eps=E5)
v0, v1 = Vval(r0, 'V'), Vval(r1, 'V')
assert sf(v0) == sf(E5 * R5 / (R5 / 2 + R5)) == '3.0' and sf(v1) == '4.5'
sq(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 %s。%s V 電池的內阻可略去不計，伏特計是理想的。假設燈泡的電阻保持不變。' % (om(R5), sf(E5)),
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance %s. The %s V cell has negligible internal resistance and the voltmeter is ideal. Assume that the resistances of the bulbs remain unchanged.' % (om(R5), sf(E5)),
   [P(2, 2, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'並聯部分電阻 $=%s\ \Omega$，$V_Z=%s\times\dfrac{%s}{%s+%s}$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R5 / 2), sf(E5), sf(R5), sf(R5 / 2), sf(R5), sf(v0)),
      r'Parallel part $=%s\ \Omega$, $V_Z=%s\times\dfrac{%s}{%s+%s}$ \quad 1M\\$=%s$ V \quad 1A' % (sf(R5 / 2), sf(E5), sf(R5), sf(R5 / 2), sf(R5), sf(v0)), '1M+1A'),
    P(3, 3, r'X 損壞並變成短路。解釋 Y 和 Z 的亮度會有甚麼改變。', r'X becomes faulty and short-circuited. Explain how the brightness of Y and of Z changes.',
      r'X 短路令並聯部分的電阻變為零，Y 兩端的電勢差為零 \quad 1\\所以 Y 熄滅 \quad 1\\全部 %s V 落在 Z 上（電流增加），所以 Z 變亮 \quad 1' % sf(E5),
      r'Shorting X makes the resistance of the parallel part zero, so the p.d. across Y is zero \quad 1\\so Y goes out \quad 1\\The whole %s V is now across Z (its current increases), so Z becomes brighter \quad 1' % sf(E5), '1+1+1'),
    P(1, 1, r'X 短路後，伏特計的讀數是多少？', r'What is the voltmeter reading after X is short-circuited?',
      r'%s V \quad 1A' % sf(v1), r'%s V \quad 1A' % sf(v1), '1A')],
   **F(c))

# FS6 中：數據表診斷
tb = table([('伏特計接在', ['X', 'Y', 'Z', '電池']), ('讀數 / V', ['0', '6.0', '0', '6.0'])], cw=1.3, hw=2.3)
tbe = table([('Voltmeter across', ['X', 'Y', 'Z', 'cell']), ('Reading / V', ['0', '6.0', '0', '6.0'])], cw=1.3, hw=3.0)
c = Circ([Lp('X', 6.0), Lp('Y', 6.0), Lp('Z', 6.0)], cell='6.0 V')
rr = c.solve({'Y': 'open'})
assert sf(Vval(rr, 'Y')) == '6.0' and Vval(rr, 'X') < 1e-6
rr = c.solve({'Y': 'short'})
assert sf(Vval(rr, 'X')) == '3.0'
sq(FA, 2,
   r'三個相同的燈泡 X、Y 和 Z 串聯，接到一個內阻可略去不計的 6.0 V 電池。閉合電路後，三個燈泡都不亮。一名學生用一個理想的伏特計依次量度每個燈泡及電池兩端的電勢差，結果如下表所示。已知只有一個燈泡出現故障。',
   r'Three identical bulbs X, Y and Z are connected in series to a 6.0 V cell of negligible internal resistance. When the circuit is closed, none of the bulbs lights up. A student uses an ideal voltmeter to measure the p.d. across each bulb and across the cell in turn. The results are shown in the table. Only one bulb is faulty.',
   [P(1, 1, r'哪一個燈泡出現故障？是斷路還是短路？', r'Which bulb is faulty? Is it an open circuit or a short circuit?',
      r'Y 斷路 \quad 1', r'Y is open-circuited \quad 1', '1'),
    P(2, 3, r'解釋為何伏特計接在 X 兩端時讀數為零，接在 Y 兩端時讀數為 6.0 V。', r'Explain why the voltmeter reads zero across X but 6.0 V across Y.',
      r'電路斷開，沒有電流，X 兩端的電勢差 $=IR=0$ \quad 1\\Y 的兩端分別經 X 和 Z 接到電池兩極，所以讀數等於電池的電壓 \quad 1',
      r'The circuit is broken and there is no current, so the p.d. across X is $IR=0$ \quad 1\\The two ends of Y are connected to the two terminals of the cell through X and Z, so the reading equals the cell voltage \quad 1', '1+1'),
    P(2, 2, r'若故障改為 Y 短路，伏特計接在 X 兩端和 Y 兩端的讀數分別是多少？', r'If instead Y were short-circuited, what would the voltmeter read across X and across Y?',
      r'X：3.0 V \quad 1\\Y：0 V \quad 1', r'X: 3.0 V \quad 1\\Y: 0 V \quad 1', '1+1')],
   fig_zh=tb, fig_en=tbe)

# FS7 中
c = Circ([Lp('X', 3.0), Lp('Y', 3.0), Lp('Z', 3.0)], cell='9.0 V', mainA='A')
I0, I1 = Ival(c.solve(eps=9), 'A'), Ival(c.solve({'Y': 'short'}, eps=9), 'A')
assert sf(I0) == '1.0' and sf(I1) == '1.5'
sq(FA, 2,
   r'三個相同的燈泡 X、Y 和 Z 與一個理想的安培計串聯，接到一個內阻可略去不計的 9.0 V 電池，如圖所示。每個燈泡的電阻為 3.0 $\Omega$。其後其中一個燈泡出現故障：Y 熄滅，X 和 Z 比之前亮。假設燈泡的電阻保持不變。',
   r'Three identical bulbs X, Y and Z are connected in series with an ideal ammeter to a 9.0 V cell of negligible internal resistance as shown. Each bulb has a resistance of 3.0 $\Omega$. One bulb then becomes faulty: Y goes out while X and Z become brighter than before. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 2, r'指出故障，並解釋你的答案。', r'Identify the fault and explain your answer.',
      r'Y 短路 \quad 1\\X 和 Z 仍然亮著，電路沒有斷開；它們變亮表示電流增加，即總電阻減少 \quad 1',
      r'Y is short-circuited \quad 1\\X and Z are still lit, so the circuit is not broken; they become brighter, so the current has increased, i.e. the total resistance has decreased \quad 1', '1+1'),
    P(2, 3, r'求故障前和故障後安培計的讀數。', r'Find the ammeter readings before and after the fault.',
      r'故障前 $I=\dfrac{9.0}{9.0}=1.0$ A \quad 1A\\故障後 $I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A', r'Before: $I=\dfrac{9.0}{9.0}=1.0$ A \quad 1A\\After: $I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A', '1A+1A'),
    P(1, 1, r'故障後，若把一個理想的伏特計接在 Y 兩端，讀數是多少？', r'After the fault, what would an ideal voltmeter connected across Y read?',
      r'0 V \quad 1A', r'0 V \quad 1A', '1A')],
   **F(c))

# FS8 難：電橋
c = Circ([('par', [[Lp('P', 6.0), Lp('Q', 6.0)], [Lp('R', 6.0), Lp('S', 6.0)]])], cell='12 V',
         links=[('V', 'V', (0, 0, 0), (0, 1, 0), None)], bg=2.0, mg=0.5)
r0, rb, rc = c.solve(eps=12), c.solve({'Q': 'short'}, eps=12), c.solve({'R': 'open'}, eps=12)
assert Vval(r0, 'V') < 1e-6 and sf(Vval(rb, 'V')) == '6.0' and sf(Vval(rc, 'V')) == '6.0'
assert bright(Pw(r0, 'P'), Pw(rb, 'P')) == 'br' and bright(Pw(r0, 'R'), Pw(rb, 'R')) == 'same'
assert bright(Pw(r0, 'S'), Pw(rc, 'S')) == 'off' and bright(Pw(r0, 'P'), Pw(rc, 'P')) == 'same'
sq(FA, 3,
   r'在圖示的電路中，P、Q、R 和 S 是相同的燈泡，12 V 電池的內阻可略去不計。一個理想的伏特計接在 P、Q 之間的接點與 R、S 之間的接點之間。假設燈泡的電阻保持不變。',
   r'In the circuit shown, P, Q, R and S are identical bulbs and the 12 V cell has negligible internal resistance. An ideal voltmeter is connected between the junction of P and Q and the junction of R and S. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 2, r'解釋為何伏特計的讀數為零。', r'Explain why the voltmeter reading is zero.',
      r'兩條支路的電阻相同，每個燈泡兩端的電壓都是 6.0 V \quad 1\\P 和 R 兩端的電壓相等，所以兩個接點之間的電壓（伏特計讀數）$=6.0-6.0=0$ \quad 1',
      r'The two branches are identical, so the voltage across each bulb is 6.0 V \quad 1\\The voltages across P and R are equal, so the voltage between the two junctions (the voltmeter reading) is $6.0-6.0=0$ \quad 1', '1+1'),
    P(2, 2, r'Q 損壞並變成短路。求伏特計的讀數，並指出 P 的亮度有甚麼改變。', r'Q becomes faulty and short-circuited. Find the voltmeter reading and state how the brightness of P changes.',
      r'Q 兩端的電壓為零，伏特計經 Q 接在 S 的兩端，讀數 $=$ S 兩端的電壓 $=6.0$ V \quad 1A\\P 兩端的電壓變為 12 V，P 變亮 \quad 1',
      r'The voltage across Q is zero, so the voltmeter is in effect connected (through Q) across S; the reading $=$ voltage across S $=6.0$ V \quad 1A\\The voltage across P becomes 12 V, so P becomes brighter \quad 1', '1A+1'),
    P(2, 3, r'若故障改為 R 的燈絲燒斷（Q 正常），伏特計的讀數是多少？哪個燈泡會熄滅？', r'If instead the filament of R breaks (with Q normal), what is the voltmeter reading? Which bulb(s) go out?',
      r'R、S 支路沒有電流，S 兩端的電壓為零，伏特計經 S 接在 Q 的兩端，讀數 $=$ Q 兩端的電壓 $=6.0$ V \quad 1A\\S（及 R）熄滅，P 和 Q 的亮度不變 \quad 1',
      r'There is no current in the R–S branch, so the voltage across S is zero and the voltmeter is in effect connected (through S) across Q; the reading $=$ voltage across Q $=6.0$ V \quad 1A\\S (as well as R) goes out; P and Q are unchanged \quad 1', '1A+1')],
   **F(c))

# FS9 中：有內阻，並聯燈泡燒斷
eps, r_, Rb = 6.0, 1.0, 5.0
c = Circ([('par', [[Lp('X', Rb)], [Lp('Y', Rb)]])], cell='6.0 V', r=r_, rlab=r'1.0 $\Omega$', cellV='V')
v0, v1 = Vval(c.solve(eps=eps), 'V'), Vval(c.solve({'Y': 'open'}, eps=eps), 'V')
assert sf(v0) == '4.3' and sf(v1) == '5.0'
sq(FA, 2,
   r'兩個相同的燈泡 X 和 Y 並聯，接到一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池。一個理想的伏特計接在電池兩端，如圖所示。每個燈泡的電阻為 5.0 $\Omega$。假設燈泡的電阻保持不變。',
   r'Two identical bulbs X and Y are connected in parallel to a cell of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$. An ideal voltmeter is connected across the cell as shown. Each bulb has a resistance of 5.0 $\Omega$. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 3, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'$I=\dfrac{6.0}{2.5+1.0}=%s$ A \quad 1M\\$V=IR=%s\times2.5=%s$ V \quad 1A' % (sf(6 / 3.5, 3), sf(6 / 3.5, 3), sf(v0)),
      r'$I=\dfrac{6.0}{2.5+1.0}=%s$ A \quad 1M\\$V=IR=%s\times2.5=%s$ V \quad 1A' % (sf(6 / 3.5, 3), sf(6 / 3.5, 3), sf(v0)), '1M+1A'),
    P(2, 3, r'Y 的燈絲燒斷。求伏特計的新讀數。', r'The filament of Y breaks. Find the new voltmeter reading.',
      r'$I=\dfrac{6.0}{5.0+1.0}=1.0$ A \quad 1M\\$V=1.0\times5.0=5.0$ V \quad 1A', r'$I=\dfrac{6.0}{5.0+1.0}=1.0$ A \quad 1M\\$V=1.0\times5.0=5.0$ V \quad 1A', '1M+1A'),
    P(2, 3, r'解釋為何 Y 燒斷後 X 變亮。', r'Explain why X becomes brighter after Y breaks.',
      r'外電阻增加，電池輸出的電流減少，內阻上的電壓 $Ir$ 減少 \quad 1\\端電壓（即 X 兩端的電壓）增加，所以通過 X 的電流增加，X 變亮 \quad 1',
      r'The external resistance increases, so the current from the cell and the voltage $Ir$ across the internal resistance decrease \quad 1\\The terminal voltage (the voltage across X) increases, so the current through X increases and X becomes brighter \quad 1', '1+1')],
   **F(c))

# FS10 易：裝飾燈（無圖）
sq(FA, 1,
   r'一串裝飾燈由 6 個相同的小燈泡串聯而成，接到一個內阻可略去不計的 12 V 電源。假設燈泡的電阻保持不變。',
   r'A string of decorative lights consists of 6 identical small bulbs connected in series to a 12 V supply of negligible internal resistance. Assume that the resistances of the bulbs remain unchanged.',
   [P(1, 1, r'求每個燈泡兩端的電勢差。', r'Find the p.d. across each bulb.',
      r'$\dfrac{12}{6}=2.0$ V \quad 1A', r'$\dfrac{12}{6}=2.0$ V \quad 1A', '1A'),
    P(2, 2, r'其中一個燈泡的燈絲燒斷。燒斷的燈泡兩端和其他燈泡兩端的電勢差各是多少？', r'The filament of one bulb breaks. What are the p.d. across the broken bulb and the p.d. across each of the other bulbs?',
      r'燒斷的燈泡：12 V \quad 1\\其他燈泡：0 V \quad 1', r'Broken bulb: 12 V \quad 1\\Each other bulb: 0 V \quad 1', '1+1'),
    P(2, 3, r'若改為其中一個燈泡短路，其餘每個燈泡兩端的電勢差是多少？這對其餘燈泡有甚麼影響？', r'If instead one bulb becomes short-circuited, what is the p.d. across each of the remaining bulbs? What is the effect on them?',
      r'$\dfrac{12}{5}=2.4$ V \quad 1A\\其餘燈泡變亮（電壓超過正常值，較易燒壞） \quad 1', r'$\dfrac{12}{5}=2.4$ V \quad 1A\\The remaining bulbs become brighter (the voltage exceeds the normal value, so they are more likely to burn out) \quad 1', '1A+1')])

# FS11 中：開關跨 Z，X 的功率
c = Circ([Lp('X', 4.0), Lp('Y', 4.0), Lp('Z', 4.0)], above=[('S', 'S', 2, 2, 1, None, 'S')], cell='12 V')
p0, p1 = Pw(c.solve(eps=12), 'X'), Pw(c.solve({'S': 'closed'}, eps=12), 'X')
assert sf(p0) == '4.0' and sf(p1) == '9.0'
sq(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 4.0 $\Omega$。12 V 電池的內阻可略去不計。開關 S 接在 Z 的兩端，起初是斷開的。假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 4.0 $\Omega$. The 12 V cell has negligible internal resistance. Switch S is connected across Z and is initially open. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 2, r'求 X 消耗的功率。', r'Find the power dissipated in X.',
      r'$I=\dfrac{12}{12}=1.0$ A \quad 1M\\$P=I^2R=1.0^2\times4.0=4.0$ W \quad 1A', r'$I=\dfrac{12}{12}=1.0$ A \quad 1M\\$P=I^2R=1.0^2\times4.0=4.0$ W \quad 1A', '1M+1A'),
    P(2, 2, r'閉合 S。求 X 消耗的新功率。', r'S is closed. Find the new power dissipated in X.',
      r'Z 被短路，$I=\dfrac{12}{8.0}=1.5$ A \quad 1M\\$P=1.5^2\times4.0=9.0$ W \quad 1A', r'Z is short-circuited, $I=\dfrac{12}{8.0}=1.5$ A \quad 1M\\$P=1.5^2\times4.0=9.0$ W \quad 1A', '1M+1A'),
    P(1, 2, r'一名學生說：「閉合 S 後，Z 的電流全部經 S 流過，所以 Z 仍然亮著。」指出他的錯誤。', r'A student says, "After S is closed, the current of Z all flows through S, so Z still lights up." Point out his mistake.',
      r'S 的電阻近乎零，Z 兩端的電勢差近乎零，沒有電流流過 Z，所以 Z 熄滅 \quad 1', r'S has almost zero resistance, so the p.d. across Z is almost zero and no current flows through Z; Z goes out \quad 1', '1')],
   **F(c))

# FS12 易：電池短路（無圖）
I = 9.0 / 0.20
assert sf(I) == '45'
sq(FA, 1,
   r'一名學生不小心用一條電阻可略去不計的粗導線直接連接一個電池的兩極。電池的電動勢為 9.0 V，內阻為 0.20 $\Omega$。',
   r'A student accidentally connects the two terminals of a cell directly with a thick wire of negligible resistance. The cell has an e.m.f. of 9.0 V and an internal resistance of 0.20 $\Omega$.',
   [P(2, 2, r'求通過導線的電流。', r'Find the current in the wire.',
      r'$I=\dfrac{\varepsilon}{r}=\dfrac{9.0}{0.20}$ \quad 1M\\$=45$ A \quad 1A', r'$I=\dfrac{\varepsilon}{r}=\dfrac{9.0}{0.20}$ \quad 1M\\$=45$ A \quad 1A', '1M+1A'),
    P(2, 3, r'解釋為何這樣做是危險的。', r'Explain why doing this is dangerous.',
      r'電流非常大，在內阻上產生大量熱 \quad 1\\電池和導線會變得很熱，可能令人燙傷或令電池損壞、漏液甚至起火 \quad 1',
      r'The current is very large and produces a lot of heat in the internal resistance \quad 1\\The cell and the wire become very hot, which may cause burns or damage the cell, causing leakage or even fire \quad 1', '1+1')])

# FS13 中：電錶讀數表診斷
c = Circ([Lp('L1', 10.0, r'L$_1$'), ('par', [[Lp('L2', 10.0, r'L$_2$'), Am('A2', lab=r'A$_2$')], [Lp('L3', 10.0, r'L$_3$'), Am('A3', lab=r'A$_3$')]])],
         cell='9.0 V', mainA=Am('A1', lab=r'A$_1$'))
r0, r1 = c.solve(eps=9), c.solve({'L3': 'open'}, eps=9)
b4 = [sf(Ival(r0, k)) for k in ('A1', 'A2', 'A3')]
af = [sf(Ival(r1, k)) for k in ('A1', 'A2', 'A3')]
af[2] = '0'
assert b4 == ['0.60', '0.30', '0.30'] and af == ['0.45', '0.45', '0']
tz = table([('', [r'A$_1$ / A', r'A$_2$ / A', r'A$_3$ / A']), ('故障前', b4), ('故障後', af)], cw=1.5, hw=1.6)
te = table([('', [r'A$_1$ / A', r'A$_2$ / A', r'A$_3$ / A']), ('before', b4), ('after', af)], cw=1.5, hw=1.6)
sq(FA, 2,
   r'在圖示的電路中，L$_1$、L$_2$ 和 L$_3$ 是相同的燈泡，9.0 V 電池的內阻可略去不計，安培計都是理想的。其後其中一個燈泡出現故障。故障前後各安培計的讀數如圖中的表所示。假設燈泡的電阻保持不變。',
   r'In the circuit shown, L$_1$, L$_2$ and L$_3$ are identical bulbs, the 9.0 V cell has negligible internal resistance and the ammeters are ideal. One of the bulbs then becomes faulty. The ammeter readings before and after the fault are given in the table in the figure. Assume that the resistances of the bulbs remain unchanged.',
   [P(1, 1, r'指出故障。', r'Identify the fault.', r'L$_3$ 斷路 \quad 1', r'L$_3$ is open-circuited \quad 1', '1'),
    P(2, 3, r'解釋為何故障後 A$_2$ 的讀數增加，而 A$_1$ 的讀數減少。', r'Explain why the reading of A$_2$ increases while that of A$_1$ decreases after the fault.',
      r'L$_3$ 斷開後並聯部分只剩 L$_2$，電阻增加，總電阻增加，所以總電流（A$_1$）減少 \quad 1\\L$_2$ 現在與 L$_1$ 串聯，分得較大的電壓，所以 A$_2$ 的讀數增加（全部主線電流都流過 L$_2$） \quad 1',
      r'With L$_3$ broken, only L$_2$ is left in the parallel part, so its resistance and the total resistance increase; the total current (A$_1$) decreases \quad 1\\L$_2$ is now in series with L$_1$ and takes a larger share of the voltage, so the reading of A$_2$ increases (the whole main current flows through L$_2$) \quad 1', '1+1'),
    P(2, 3, r'利用故障前的讀數，求每個燈泡的電阻。', r'Using the readings before the fault, find the resistance of each bulb.',
      r'總電阻 $=\dfrac{9.0}{0.60}=15\ \Omega=R+\dfrac{R}{2}$ \quad 1M\\$R=10\ \Omega$ \quad 1A', r'Total resistance $=\dfrac{9.0}{0.60}=15\ \Omega=R+\dfrac{R}{2}$ \quad 1M\\$R=10\ \Omega$ \quad 1A', '1M+1A')],
   **CT(c, tz, te))

# FS14 難：梯形電路
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0), Wi('w5')], [Lp('Z', 6.0), Lp('W', 6.0)]])], cell='12 V')
r0, r1 = c.solve(eps=12), c.solve({'W': 'short'}, eps=12)
assert sf(Ival(r0, 'X')) == '1.2'
ix, iy, iz = Ival(r1, 'X'), Ival(r1, 'Y'), Ival(r1, 'Z')
assert sf(ix) == '1.3' and sf(iy) == '0.67' and sf(iz) == '0.67'
sq(FA, 3,
   r'在圖示的電路中，W、X、Y 和 Z 是相同的燈泡，每個電阻為 6.0 $\Omega$。12 V 電池的內阻可略去不計。假設燈泡的電阻保持不變。',
   r'In the circuit shown, W, X, Y and Z are identical bulbs, each of resistance 6.0 $\Omega$. The 12 V cell has negligible internal resistance. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 3, r'求電路的總電阻及通過 X 的電流。', r'Find the total resistance of the circuit and the current through X.',
      r'並聯部分 $=\dfrac{6.0\times12}{6.0+12}=4.0\ \Omega$，總電阻 $=10\ \Omega$ \quad 1A\\$I_X=\dfrac{12}{10}=1.2$ A \quad 1A',
      r'Parallel part $=\dfrac{6.0\times12}{6.0+12}=4.0\ \Omega$, total resistance $=10\ \Omega$ \quad 1A\\$I_X=\dfrac{12}{10}=1.2$ A \quad 1A', '1A+1A'),
    P(3, 4, r'W 損壞並變成短路。求通過 X、Y 和 Z 的電流。', r'W becomes faulty and short-circuited. Find the currents through X, Y and Z.',
      r'並聯部分 $=3.0\ \Omega$，總電阻 $=9.0\ \Omega$ \quad 1M\\$I_X=\dfrac{12}{9.0}=%s$ A \quad 1A\\並聯部分電壓 $=%s\times3.0=4.0$ V，$I_Y=I_Z=\dfrac{4.0}{6.0}=%s$ A \quad 1A' % (sf(ix), sf(ix, 3), sf(iy)),
      r'Parallel part $=3.0\ \Omega$, total resistance $=9.0\ \Omega$ \quad 1M\\$I_X=\dfrac{12}{9.0}=%s$ A \quad 1A\\Voltage across parallel part $=%s\times3.0=4.0$ V, $I_Y=I_Z=\dfrac{4.0}{6.0}=%s$ A \quad 1A' % (sf(ix), sf(ix, 3), sf(iy)), '1M+2A'),
    P(2, 2, r'W 短路後，X、Y 和 Z 之中哪些變亮、哪些變暗？', r'After W is short-circuited, which of X, Y and Z become brighter and which become dimmer?',
      r'X 和 Z 變亮 \quad 1\\Y 變暗（電壓由 4.8 V 減至 4.0 V） \quad 1', r'X and Z become brighter \quad 1\\Y becomes dimmer (its voltage falls from 4.8 V to 4.0 V) \quad 1', '1+1')],
   **F(c))
assert sf(Vval(r0, 'Y')) == '4.8'

# FS15 中：燈泡與電阻器串聯，電阻器短路
RL = 6.0 / 0.5
c = Circ([Lp('L', RL, 'L'), Rs('R', 12.0, r'12 $\Omega$')], cell='12 V', mainA='A')
I0, I1 = Ival(c.solve(eps=12), 'A'), Ival(c.solve({'R': 'short'}, eps=12), 'A')
assert sf(I0) == '0.50' and sf(I1) == '1.0'
sq(FA, 2,
   r'一個標有「6.0 V，0.50 A」的燈泡 L 與一個 12 $\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 12 V 電池，如圖所示。安培計是理想的。假設燈泡的電阻保持不變。',
   r'A bulb L marked "6.0 V, 0.50 A" is connected in series with a 12 $\Omega$ resistor to a 12 V cell of negligible internal resistance as shown. The ammeter is ideal. Assume that the resistance of the bulb remains unchanged.',
   [P(2, 3, r'求燈泡的電阻，並證明燈泡正常運作。', r'Find the resistance of the bulb and show that the bulb works normally.',
      r'$R_L=\dfrac{6.0}{0.50}=12\ \Omega$ \quad 1A\\$I=\dfrac{12}{12+12}=0.50$ A，等於額定電流，所以燈泡正常運作 \quad 1',
      r'$R_L=\dfrac{6.0}{0.50}=12\ \Omega$ \quad 1A\\$I=\dfrac{12}{12+12}=0.50$ A, equal to the rated current, so the bulb works normally \quad 1', '1A+1'),
    P(2, 3, r'一條導線意外地接在電阻器兩端。求安培計的新讀數，並指出燈泡可能會發生甚麼事。', r'A wire is accidentally connected across the resistor. Find the new ammeter reading and state what may happen to the bulb.',
      r'$I=\dfrac{12}{12}=1.0$ A \quad 1A\\電流是額定值的兩倍，燈泡很亮，燈絲可能燒斷 \quad 1', r'$I=\dfrac{12}{12}=1.0$ A \quad 1A\\The current is twice the rated value; the bulb is very bright and its filament may burn out \quad 1', '1A+1')],
   **F(c))

# FS16 難：有內阻，串聯 X 短路
eps, r_, Rb = 6.0, 2.0, 4.0
c = Circ([Lp('X', Rb), Lp('Y', Rb)], cell='6.0 V', r=r_, rlab=r'2.0 $\Omega$', cellV='V')
r0, r1 = c.solve(eps=eps), c.solve({'X': 'short'}, eps=eps)
assert sf(Vval(r0, 'V')) == '4.8' and sf(Vval(r1, 'V')) == '4.0'
py0, py1 = Pw(r0, 'Y'), Pw(r1, 'Y')
assert sf(py0, 3) == '1.44' and sf(py1) == '4.0'
sq(FA, 3,
   r'兩個相同的燈泡 X 和 Y 串聯，接到一個電動勢為 6.0 V、內阻為 2.0 $\Omega$ 的電池。一個理想的伏特計接在電池兩端，如圖所示。每個燈泡的電阻為 4.0 $\Omega$。假設燈泡的電阻保持不變。',
   r'Two identical bulbs X and Y are connected in series to a cell of e.m.f. 6.0 V and internal resistance 2.0 $\Omega$. An ideal voltmeter is connected across the cell as shown. Each bulb has a resistance of 4.0 $\Omega$. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 3, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'$I=\dfrac{6.0}{8.0+2.0}=0.60$ A \quad 1M\\$V=\varepsilon-Ir=6.0-0.60\times2.0=4.8$ V \quad 1A', r'$I=\dfrac{6.0}{8.0+2.0}=0.60$ A \quad 1M\\$V=\varepsilon-Ir=6.0-0.60\times2.0=4.8$ V \quad 1A', '1M+1A'),
    P(2, 3, r'X 損壞並變成短路。求伏特計的新讀數。', r'X becomes faulty and short-circuited. Find the new voltmeter reading.',
      r'$I=\dfrac{6.0}{4.0+2.0}=1.0$ A \quad 1M\\$V=6.0-1.0\times2.0=4.0$ V \quad 1A', r'$I=\dfrac{6.0}{4.0+2.0}=1.0$ A \quad 1M\\$V=6.0-1.0\times2.0=4.0$ V \quad 1A', '1M+1A'),
    P(2, 3, r'X 短路前後，Y 消耗的功率分別是多少？', r'What is the power dissipated in Y before and after X is short-circuited?',
      r'之前 $P=0.60^2\times4.0=%s$ W \quad 1A\\之後 $P=1.0^2\times4.0=4.0$ W \quad 1A' % sf(py0, 3), r'Before: $P=0.60^2\times4.0=%s$ W \quad 1A\\After: $P=1.0^2\times4.0=4.0$ W \quad 1A' % sf(py0, 3), '1A+1A')],
   **F(c))

# FS17 易：導線接在並聯燈泡兩端
c = Circ([('par', [[Lp('P', 6.0)], [Lp('Q', 6.0)], [Lp('R', 6.0)]])], above=[('W', 'w', 0, 0, 1, None, '')], cell=r'4.5 V', bg=1.6)
sq(FA, 1,
   r'三個燈泡 P、Q 和 R 並聯，接到一個 4.5 V 電池。一名學生拆電路時，不小心把一條電阻可略去不計的導線接在並聯部分的兩端，如圖所示。',
   r'Three bulbs P, Q and R are connected in parallel to a 4.5 V cell. While taking the circuit apart, a student accidentally connects a wire of negligible resistance across the parallel part as shown.',
   [P(2, 2, r'P、Q 和 R 會怎樣？解釋你的答案。', r'What happens to P, Q and R? Explain your answer.',
      r'三個燈泡都熄滅 \quad 1\\導線令並聯部分兩端的電勢差變為零，電流全部經導線流過 \quad 1', r'All three bulbs go out \quad 1\\The wire makes the p.d. across the parallel part zero, so all the current flows through the wire \quad 1', '1+1'),
    P(2, 2, r'該學生發現電池變得很熱。解釋原因。', r'The student finds that the cell becomes very hot. Explain why.',
      r'電路的電阻只剩電池的內阻（很小），電流非常大 \quad 1\\大電流在內阻上產生大量熱 \quad 1', r'The only resistance left in the circuit is the (small) internal resistance of the cell, so the current is very large \quad 1\\The large current produces a lot of heat in the internal resistance \quad 1', '1+1')],
   **F(c))

# FS18 中：(X+Y) ∥ Z，支路安培計及伏特計跨 Y，Y 短路
c = Circ([('par', [[Lp('X', 6.0), Lp('Y', 6.0), Am('A')], [Lp('Z', 6.0), Wi('w6'), Wi('w7')]])], cell='6.0 V',
         links=[('V', 'V', (0, 0, 0), (0, 0, 1), None, 1.15)], H=2.6, mg=0.5)
r0, r1 = c.solve(), c.solve({'Y': 'short'})
assert (sf(Ival(r0, 'A')), sf(Vval(r0, 'V')), sf(Ival(r1, 'A')), Vval(r1, 'V') < 1e-6) == ('0.50', '3.0', '1.0', True)
assert bright(Pw(r0, 'Z'), Pw(r1, 'Z')) == 'same'
sq(FA, 2,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 6.0 $\Omega$。6.0 V 電池的內阻可略去不計，電錶都是理想的。假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance 6.0 $\Omega$. The 6.0 V cell has negligible internal resistance and the meters are ideal. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 3, r'求安培計和伏特計的讀數。', r'Find the readings of the ammeter and the voltmeter.',
      r'$I=\dfrac{6.0}{6.0+6.0}=0.50$ A \quad 1A\\$V=0.50\times6.0=3.0$ V \quad 1A', r'$I=\dfrac{6.0}{6.0+6.0}=0.50$ A \quad 1A\\$V=0.50\times6.0=3.0$ V \quad 1A', '1A+1A'),
    P(2, 3, r'Y 損壞並變成短路。求安培計和伏特計的新讀數。', r'Y becomes faulty and short-circuited. Find the new readings of the ammeter and the voltmeter.',
      r'$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\$V=0$ \quad 1A', r'$I=\dfrac{6.0}{6.0}=1.0$ A \quad 1A\\$V=0$ \quad 1A', '1A+1A'),
    P(2, 2, r'Y 短路後，Z 的亮度有沒有改變？試解釋。', r'After Y is short-circuited, does the brightness of Z change? Explain.',
      r'不變 \quad 1\\Z 在另一條支路上，兩端的電壓仍等於電池的電壓 6.0 V（電池內阻可略） \quad 1', r'No change \quad 1\\Z is in another branch and the voltage across it is still the cell voltage 6.0 V (negligible internal resistance) \quad 1', '1+1')],
   **F(c))

# FS19 中：用導線找出故障（無圖）
sq(FA, 2,
   r'兩個燈泡 X 和 Y 串聯，接到一個電池。閉合電路後兩個燈泡都不亮。一名學生用一條短導線接在 X 的兩端，Y 隨即亮起來。已知只有一個燈泡出現故障。',
   r'Two bulbs X and Y are connected in series to a cell. When the circuit is closed, neither bulb lights up. A student connects a short wire across X, and Y then lights up. Only one bulb is faulty.',
   [P(2, 2, r'哪一個燈泡出現故障？是斷路還是短路？解釋你的答案。', r'Which bulb is faulty? Is it an open circuit or a short circuit? Explain your answer.',
      r'X 斷路 \quad 1\\導線繞過 X 後電路重新接通，Y 亮起來，表示 Y 正常而斷開的地方在 X \quad 1',
      r'X is open-circuited \quad 1\\When the wire bypasses X, the circuit is complete again and Y lights up, so Y is fine and the break is in X \quad 1', '1+1'),
    P(1, 2, r'為甚麼該學生不應把導線同時接在 X 和 Y 兩者的兩端？', r'Why should the student not connect the wire across both X and Y together?',
      r'這樣會把電池短路，電流很大，電池和導線會變得很熱 \quad 1', r'This would short-circuit the cell; the current would be very large and the cell and wire would become very hot \quad 1', '1'),
    P(2, 3, r'若改用一個理想的伏特計找出故障，預計伏特計接在 X 兩端及接在 Y 兩端時的讀數各是怎樣？', r'If an ideal voltmeter were used instead to find the fault, what readings would be expected across X and across Y?',
      r'接在 X 兩端：讀數等於電池的電壓 \quad 1\\接在 Y 兩端：讀數為零 \quad 1', r'Across X: equal to the cell voltage \quad 1\\Across Y: zero \quad 1', '1+1')])

# FS20 難：額定值，Y 短路後 X 可能燒壞
c = Circ([Lp('X', 6.0), ('par', [[Lp('Y', 6.0)], [Lp('Z', 6.0)]])], cell='9.0 V', mainA='A')
r0, r1 = c.solve(eps=9), c.solve({'Y': 'short'}, eps=9)
assert sf(Ival(r0, 'X')) == '1.0' and sf(Vval(r0, 'X')) == '6.0' and sf(Ival(r1, 'X')) == '1.5'
sq(FA, 3,
   r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個標有「6.0 V，1.0 A」。9.0 V 電池的內阻可略去不計，安培計是理想的。假設燈泡的電阻保持不變。',
   r'In the circuit shown, X, Y and Z are identical bulbs, each marked "6.0 V, 1.0 A". The 9.0 V cell has negligible internal resistance and the ammeter is ideal. Assume that the resistances of the bulbs remain unchanged.',
   [P(2, 3, r'求每個燈泡的電阻及安培計的讀數。', r'Find the resistance of each bulb and the ammeter reading.',
      r'$R=\dfrac{6.0}{1.0}=6.0\ \Omega$ \quad 1A\\$I=\dfrac{9.0}{6.0+3.0}=1.0$ A \quad 1A', r'$R=\dfrac{6.0}{1.0}=6.0\ \Omega$ \quad 1A\\$I=\dfrac{9.0}{6.0+3.0}=1.0$ A \quad 1A', '1A+1A'),
    P(1, 2, r'指出哪一個燈泡正常發光，並說明原因。', r'State which bulb works at its normal brightness and give a reason.',
      r'X：它兩端的電壓為 6.0 V、電流為 1.0 A，等於額定值（Y、Z 只有 3.0 V） \quad 1', r'X: the voltage across it is 6.0 V and the current is 1.0 A, equal to its rating (Y and Z only have 3.0 V) \quad 1', '1'),
    P(2, 3, r'Y 損壞並變成短路。求通過 X 的電流，並解釋 X 可能會發生甚麼事。', r'Y becomes faulty and short-circuited. Find the current through X and explain what may happen to X.',
      r'$I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A\\電流超過額定電流 1.0 A，X 過熱，燈絲可能燒斷 \quad 1', r'$I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A\\The current exceeds the rated current of 1.0 A, so X overheats and its filament may burn out \quad 1', '1A+1'),
    P(1, 2, r'若 X 隨後燒斷，安培計的讀數是多少？Z 會怎樣？', r'If X then burns out, what is the ammeter reading? What happens to Z?',
      r'讀數為零，Z 仍然熄滅（電路斷開） \quad 1', r'The reading is zero and Z stays off (the circuit is broken) \quad 1', '1')],
   **F(c))

# =====================================================================
# SQ：電錶（10 題）
# =====================================================================
# MS1 易：電錶接法（無圖）
sq(ME, 1,
   r'一名學生要量度一個燈泡兩端的電壓及通過它的電流。他有一個電池、一個燈泡、一個安培計、一個伏特計、開關及導線。',
   r'A student wants to measure the voltage across a bulb and the current through it. He has a cell, a bulb, an ammeter, a voltmeter, a switch and connecting wires.',
   [P(2, 2, r'說明安培計和伏特計應怎樣接入電路。', r'State how the ammeter and the voltmeter should be connected in the circuit.',
      r'安培計與燈泡串聯 \quad 1\\伏特計與燈泡並聯（接在燈泡兩端） \quad 1', r'The ammeter in series with the bulb \quad 1\\The voltmeter in parallel with (across) the bulb \quad 1', '1+1'),
    P(1, 2, r'為甚麼伏特計的電阻應該非常大？', r'Why should the resistance of the voltmeter be very large?',
      r'伏特計與燈泡並聯，電阻很大才只取極小的電流，不會明顯改變電路中的電流和電壓 \quad 1', r'The voltmeter is in parallel with the bulb; a very large resistance draws very little current, so it does not noticeably change the current and voltage in the circuit \quad 1', '1'),
    P(2, 3, r'若該學生把兩個電錶的位置對調（安培計接在燈泡兩端，伏特計與燈泡串聯），預計會觀察到甚麼？', r'If the student swaps the positions of the two meters (ammeter across the bulb, voltmeter in series with the bulb), what would be observed?',
      r'燈泡不亮；安培計讀數近乎零（伏特計電阻很大，電流極小） \quad 1\\伏特計讀數近乎等於電池的電壓 \quad 1', r'The bulb does not light and the ammeter reads almost zero (the voltmeter has a very large resistance, so the current is tiny) \quad 1\\The voltmeter reads almost the cell voltage \quad 1', '1+1')])

# MS2 易：理想電錶讀數；V1 誤換成安培計
c = Circ([Rs('R1', 3.0, r'3.0 $\Omega$'), Rs('R2', 6.0, r'6.0 $\Omega$')], above=[('V', 'V1', 0, 0, 1, None, r'V$_1$'), ('V', 'V2', 1, 1, 1, None, r'V$_2$')], cell='9.0 V', mainA='A')
r0 = c.solve(eps=9)
assert (sf(Ival(r0, 'A')), sf(Vval(r0, 'V1')), sf(Vval(r0, 'V2'))) == ('1.0', '3.0', '6.0')
c2 = Circ([Rs('R1', 3.0), Rs('R2', 6.0)], above=[('A', 'A1x', 0, 0, 1, 0.0), ('V', 'V2', 1, 1, 1)], mainA='A')
r1 = c2.solve(eps=9)
assert sf(Ival(r1, 'A')) == '1.5' and sf(Vval(r1, 'V2')) == '9.0'
sq(ME, 1,
   r'在圖示的電路中，3.0 $\Omega$ 和 6.0 $\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。所有電錶都是理想的。',
   r'In the circuit shown, a 3.0 $\Omega$ and a 6.0 $\Omega$ resistor are connected in series to a 9.0 V cell of negligible internal resistance. All the meters are ideal.',
   [P(3, 3, r'求安培計、V$_1$ 和 V$_2$ 的讀數。', r'Find the readings of the ammeter, V$_1$ and V$_2$.',
      r'$I=\dfrac{9.0}{3.0+6.0}=1.0$ A \quad 1A\\V$_1$：$1.0\times3.0=3.0$ V \quad 1A\\V$_2$：$1.0\times6.0=6.0$ V \quad 1A', r'$I=\dfrac{9.0}{3.0+6.0}=1.0$ A \quad 1A\\V$_1$: $1.0\times3.0=3.0$ V \quad 1A\\V$_2$: $1.0\times6.0=6.0$ V \quad 1A', '3A'),
    P(2, 3, r'一名學生把 V$_1$ 錯誤地換成另一個理想的安培計。求主線上安培計的新讀數和 V$_2$ 的新讀數。', r'A student mistakenly replaces V$_1$ with another ideal ammeter. Find the new readings of the ammeter in the main circuit and of V$_2$.',
      r'安培計把 3.0 $\Omega$ 電阻器短路：$I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A\\V$_2$ 讀數 $=9.0$ V \quad 1A', r'The ammeter short-circuits the 3.0 $\Omega$ resistor: $I=\dfrac{9.0}{6.0}=1.5$ A \quad 1A\\V$_2$ reads 9.0 V \quad 1A', '1A+1A')],
   **F(c))

# MS3 中：非理想安培計
eps, R, ra = 4.5, 9.0, 0.50
Im, It = eps / (R + ra), eps / R
pct = (It - Im) / It * 100
assert sf(Im) == '0.47' and sf(pct) == '5.3'
c = Circ([Rs('R', R, r'9.0 $\Omega$')], cell='4.5 V', mainA=Am('A', ra))
sq(ME, 2,
   r'一個 9.0 $\Omega$ 的電阻器接到一個內阻可略去不計的 4.5 V 電池。一個電阻為 0.50 $\Omega$ 的安培計與電阻器串聯，如圖所示。',
   r'A 9.0 $\Omega$ resistor is connected to a 4.5 V cell of negligible internal resistance. An ammeter of resistance 0.50 $\Omega$ is connected in series with the resistor as shown.',
   [P(2, 2, r'求安培計的讀數。', r'Find the ammeter reading.',
      r'$I=\dfrac{4.5}{9.0+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Im), r'$I=\dfrac{4.5}{9.0+0.50}$ \quad 1M\\$=%s$ A \quad 1A' % sf(Im), '1M+1A'),
    P(2, 3, r'沒有安培計時電路中的電流是多少？安培計的讀數比它小了百分之幾？', r'What is the current in the circuit without the ammeter? By what percentage is the ammeter reading smaller than it?',
      r'$I=\dfrac{4.5}{9.0}=0.50$ A \quad 1A\\$\dfrac{0.50-%s}{0.50}\times100\%%=%s\%%$ \quad 1A' % (sf(Im, 3), sf(pct)),
      r'$I=\dfrac{4.5}{9.0}=0.50$ A \quad 1A\\$\dfrac{0.50-%s}{0.50}\times100\%%=%s\%%$ \quad 1A' % (sf(Im, 3), sf(pct)), '1A+1A'),
    P(1, 2, r'要令讀數更準確，安培計的電阻應怎樣？', r'How should the resistance of the ammeter be for a more accurate reading?',
      r'安培計的電阻應遠小於 9.0 $\Omega$（愈接近零愈好） \quad 1', r'The resistance of the ammeter should be much smaller than 9.0 $\Omega$ (as close to zero as possible) \quad 1', '1')],
   **F(c))

# MS4 中：非理想伏特計
c = Circ([Rs('R1', 20e3, r'20 k$\Omega$'), Rs('R2', 30e3, r'30 k$\Omega$')], above=[('V', 'V', 1, 1, 1, 60e3)], cell='10 V', wscale=1.15)
vv = Vval(c.solve(eps=10), 'V')
assert sf(vv) == '5.0'
sq(ME, 2,
   r'一個 20 k$\Omega$ 和一個 30 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 10 V 電池。一個電阻為 60 k$\Omega$ 的伏特計接在 30 k$\Omega$ 電阻器兩端，如圖所示。',
   r'A 20 k$\Omega$ and a 30 k$\Omega$ resistor are connected in series to a 10 V cell of negligible internal resistance. A voltmeter of resistance 60 k$\Omega$ is connected across the 30 k$\Omega$ resistor as shown.',
   [P(1, 2, r'接上伏特計之前，30 k$\Omega$ 電阻器兩端的電勢差是多少？', r'What is the p.d. across the 30 k$\Omega$ resistor before the voltmeter is connected?',
      r'$10\times\dfrac{30}{20+30}=6.0$ V \quad 1A', r'$10\times\dfrac{30}{20+30}=6.0$ V \quad 1A', '1A'),
    P(2, 3, r'求伏特計的讀數。', r'Find the voltmeter reading.',
      r'並聯電阻 $=\dfrac{30\times60}{30+60}=20$ k$\Omega$ \quad 1M\\讀數 $=10\times\dfrac{20}{20+20}=5.0$ V \quad 1A', r'Parallel resistance $=\dfrac{30\times60}{30+60}=20$ k$\Omega$ \quad 1M\\Reading $=10\times\dfrac{20}{20+20}=5.0$ V \quad 1A', '1M+1A'),
    P(2, 2, r'解釋為何讀數比 (a) 的答案小，並建議怎樣改善量度。', r'Explain why the reading is smaller than the answer to (a), and suggest how to improve the measurement.',
      r'伏特計與電阻器並聯令該部分的電阻減少，分得的電壓減少 \quad 1\\改用電阻遠大於 30 k$\Omega$ 的伏特計（例如數字式伏特計） \quad 1',
      r'The voltmeter in parallel reduces the resistance of that part, so it takes a smaller share of the voltage \quad 1\\Use a voltmeter of resistance much larger than 30 k$\Omega$ (e.g. a digital voltmeter) \quad 1', '1+1')],
   **F(c))

# MS5 中：電錶對調（有數值）
c = Circ([Vm('V', 10e3), ('par', [[Lp('L', 12.0, 'L')], [Am('A', 0.10)]])], cell='6.0 V')
r0 = c.solve()
assert sf(Ival(r0, 'A') * 1e3) == '0.60' and sf(Vval(r0, 'V')) == '6.0' and Ival(r0, 'L') < 1e-5
sq(ME, 2,
   r'一名學生想量度燈泡 L 的電壓和電流，卻把電錶接錯了：伏特計與燈泡串聯，安培計接在燈泡兩端，如圖所示。6.0 V 電池的內阻可略去不計。伏特計的電阻為 10 k$\Omega$，安培計的電阻為 0.10 $\Omega$，燈泡的電阻為 12 $\Omega$。',
   r'A student wants to measure the voltage and current of bulb L but connects the meters wrongly: the voltmeter is in series with the bulb and the ammeter is across the bulb, as shown. The 6.0 V cell has negligible internal resistance. The voltmeter has a resistance of 10 k$\Omega$, the ammeter 0.10 $\Omega$ and the bulb 12 $\Omega$.',
   [P(2, 3, r'估算安培計的讀數。', r'Estimate the ammeter reading.',
      r'總電阻 $\approx10$ k$\Omega$（安培計把燈泡短路） \quad 1M\\$I\approx\dfrac{6.0}{10\,000}=6.0\times10^{-4}$ A（0.60 mA） \quad 1A', r'Total resistance $\approx10$ k$\Omega$ (the ammeter shorts the bulb) \quad 1M\\$I\approx\dfrac{6.0}{10\,000}=6.0\times10^{-4}$ A (0.60 mA) \quad 1A', '1M+1A'),
    P(1, 1, r'伏特計的讀數約是多少？', r'What is the approximate voltmeter reading?', r'約 6.0 V \quad 1A', r'About 6.0 V \quad 1A', '1A'),
    P(2, 3, r'解釋為何燈泡不亮。', r'Explain why the bulb does not light up.',
      r'伏特計的電阻很大，電路中的電流極小 \quad 1\\而且安培計的電阻遠小於燈泡，這極小的電流幾乎全部經安培計流過 \quad 1',
      r'The voltmeter has a very large resistance, so the current in the circuit is tiny \quad 1\\Also the ammeter has a much smaller resistance than the bulb, so almost all of this tiny current flows through the ammeter \quad 1', '1+1')],
   **F(c))

# MS6 難：兩個伏特計求電動勢及內阻（無圖）
R1, V1, R2, V2 = 78.0, 1.56, 18.0, 1.44
# V = eps R/(R+r) → V(R+r)=eps R
# 解：eps = V1(R1+r)/R1 = V2(R2+r)/R2 → r(V1/R1 - V2/R2) = V2 - V1
r_ = (V2 - V1) / (V1 / R1 - V2 / R2)
eps = V1 * (R1 + r_) / R1
assert sf(r_) == '2.0' and sf(eps, 3) == '1.60'
sq(ME, 3,
   r'一名學生先後把兩個伏特計單獨接在同一個乾電池的兩端。電阻為 78 $\Omega$ 的伏特計讀數為 1.56 V，電阻為 18 $\Omega$ 的伏特計讀數為 1.44 V。電池的電動勢為 $\varepsilon$，內阻為 $r$。',
   r'A student connects two voltmeters, one at a time, alone across the same dry cell. A voltmeter of resistance 78 $\Omega$ reads 1.56 V and one of resistance 18 $\Omega$ reads 1.44 V. The cell has e.m.f. $\varepsilon$ and internal resistance $r$.',
   [P(2, 3, r'以 $\varepsilon$ 和 $r$ 寫出兩條方程。', r'Write down two equations in terms of $\varepsilon$ and $r$.',
      r'$\varepsilon=1.56+\dfrac{1.56}{78}r$ \quad 1\\$\varepsilon=1.44+\dfrac{1.44}{18}r$ \quad 1', r'$\varepsilon=1.56+\dfrac{1.56}{78}r$ \quad 1\\$\varepsilon=1.44+\dfrac{1.44}{18}r$ \quad 1', '1+1'),
    P(3, 4, r'求 $\varepsilon$ 和 $r$。', r'Find $\varepsilon$ and $r$.',
      r'$1.56+0.020r=1.44+0.080r$ \quad 1M\\$r=2.0\ \Omega$ \quad 1A\\$\varepsilon=1.56+0.020\times2.0=1.60$ V \quad 1A', r'$1.56+0.020r=1.44+0.080r$ \quad 1M\\$r=2.0\ \Omega$ \quad 1A\\$\varepsilon=1.56+0.020\times2.0=1.60$ V \quad 1A', '1M+2A'),
    P(1, 2, r'解釋為何電阻較大的伏特計讀數較接近電動勢。', r'Explain why the voltmeter of larger resistance gives a reading closer to the e.m.f.',
      r'電阻較大，從電池取得的電流較小，內阻上的電壓 $Ir$ 較小，端電壓較接近 $\varepsilon$ \quad 1', r'With a larger resistance it draws a smaller current, so the voltage $Ir$ across the internal resistance is smaller and the terminal voltage is closer to $\varepsilon$ \quad 1', '1')])

# MS7 中：支路中的非理想安培計
c = Circ([('par', [[Rs('R1', 3.0, r'3.0 $\Omega$'), Am('A', 1.0)], [Rs('R2', 6.0, r'6.0 $\Omega$'), Wi('w8')]])], cell='6.0 V', mainA=Am('A0', 0.0, r'A$_0$'))
r0 = c.solve()
assert sf(Ival(r0, 'A')) == '1.5' and sf(Ival(r0, 'A0')) == '2.5'
sq(ME, 2,
   r'在圖示的電路中，3.0 $\Omega$ 和 6.0 $\Omega$ 的電阻器並聯，接到一個內阻可略去不計的 6.0 V 電池。一個電阻為 1.0 $\Omega$ 的安培計 A 與 3.0 $\Omega$ 電阻器串聯，主線上的安培計 A$_0$ 是理想的。',
   r'In the circuit shown, a 3.0 $\Omega$ and a 6.0 $\Omega$ resistor are connected in parallel to a 6.0 V cell of negligible internal resistance. An ammeter A of resistance 1.0 $\Omega$ is connected in series with the 3.0 $\Omega$ resistor, and ammeter A$_0$ in the main circuit is ideal.',
   [P(1, 1, r'若 A 是理想的，它的讀數應是多少？', r'If A were ideal, what would its reading be?',
      r'$\dfrac{6.0}{3.0}=2.0$ A \quad 1A', r'$\dfrac{6.0}{3.0}=2.0$ A \quad 1A', '1A'),
    P(2, 2, r'求 A 的實際讀數。', r'Find the actual reading of A.',
      r'$I=\dfrac{6.0}{3.0+1.0}$ \quad 1M\\$=1.5$ A \quad 1A', r'$I=\dfrac{6.0}{3.0+1.0}$ \quad 1M\\$=1.5$ A \quad 1A', '1M+1A'),
    P(2, 3, r'求 A$_0$ 的讀數，並解釋為何它比 A 是理想時小。', r'Find the reading of A$_0$ and explain why it is smaller than when A is ideal.',
      r'$I_0=1.5+\dfrac{6.0}{6.0}=2.5$ A（理想時為 3.0 A） \quad 1A\\A 的電阻令該支路的電阻增加，支路電流減少；6.0 $\Omega$ 支路的電流不變，所以總電流減少 \quad 1',
      r'$I_0=1.5+\dfrac{6.0}{6.0}=2.5$ A (3.0 A if A were ideal) \quad 1A\\The resistance of A increases the resistance of that branch, so its current decreases; the current in the 6.0 $\Omega$ branch is unchanged, so the total current decreases \quad 1', '1A+1')],
   **F(c))

# MS8 易：開關斷開／閉合時伏特計讀數
c = Circ([Lp('L', 6.0, 'L'), Rs('R', 6.0, '$R$')], cell='6.0 V', mainS='S')
rc, ro = c.solve({'S': 'closed'}), c.solve()
assert sf(Vval(rc, 'L')) == '3.0' and Vval(rc, 'S') < 1e-6 and sf(Vval(ro, 'S')) == '6.0' and Vval(ro, 'L') < 1e-6
sq(ME, 1,
   r'在圖示的電路中，燈泡 L 和電阻器 $R$ 的電阻都是 6.0 $\Omega$，6.0 V 電池的內阻可略去不計。一名學生用一個理想的伏特計依次量度 L、$R$ 和開關 S 兩端的電勢差。假設燈泡的電阻保持不變。',
   r'In the circuit shown, bulb L and resistor $R$ each have a resistance of 6.0 $\Omega$, and the 6.0 V cell has negligible internal resistance. A student uses an ideal voltmeter to measure the p.d. across L, across $R$ and across switch S in turn. Assume that the resistance of the bulb remains unchanged.',
   [P(2, 3, r'S 閉合時，三個讀數各是多少？', r'When S is closed, what are the three readings?',
      r'L：3.0 V，$R$：3.0 V \quad 1A\\S：0 V \quad 1A', r'L: 3.0 V, $R$: 3.0 V \quad 1A\\S: 0 V \quad 1A', '1A+1A'),
    P(2, 3, r'S 斷開時，三個讀數各是多少？解釋接在 S 兩端時的讀數。', r'When S is open, what are the three readings? Explain the reading across S.',
      r'L：0 V，$R$：0 V，S：6.0 V \quad 1A\\沒有電流，L 和 $R$ 兩端的電壓都是零，伏特計經 L 和 $R$ 接在電池的兩極之間，所以讀數等於電池的電壓 \quad 1',
      r'L: 0 V, $R$: 0 V, S: 6.0 V \quad 1A\\There is no current, so the voltages across L and $R$ are zero; the voltmeter is connected (through L and $R$) across the terminals of the cell, so it reads the cell voltage \quad 1', '1A+1')],
   **F(c))

# MS9 難：由讀數求伏特計電阻
R1 = R2 = 30e3
Vr, eps = 4.0, 12.0
Rp = Vr * R1 / (eps - Vr)
RV = 1 / (1 / Rp - 1 / R2)
assert sf(Rp) == '15000' and sf(RV) == '30000'
c = Circ([Rs('R1', R1, r'30 k$\Omega$'), Rs('R2', R2, r'30 k$\Omega$')], above=[('V', 'V', 1, 1, 1, RV)], cell='12 V', wscale=1.15)
assert sf(Vval(c.solve(eps=12), 'V')) == '4.0'
sq(ME, 3,
   r'兩個 30 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 12 V 電池。一個伏特計接在其中一個電阻器兩端，讀數為 4.0 V，如圖所示。',
   r'Two 30 k$\Omega$ resistors are connected in series to a 12 V cell of negligible internal resistance. A voltmeter connected across one of the resistors reads 4.0 V, as shown.',
   [P(3, 4, r'求伏特計的電阻。', r'Find the resistance of the voltmeter.',
      r'另一個電阻器兩端的電壓 $=8.0$ V，兩者電流相同：$\dfrac{4.0}{R_p}=\dfrac{8.0}{30}$ \quad 1M\\$R_p=15$ k$\Omega$ \quad 1A\\$\dfrac{1}{15}=\dfrac{1}{30}+\dfrac{1}{R_V}$，$R_V=30$ k$\Omega$ \quad 1A',
      r'The other resistor has 8.0 V across it and carries the same current: $\dfrac{4.0}{R_p}=\dfrac{8.0}{30}$ \quad 1M\\$R_p=15$ k$\Omega$ \quad 1A\\$\dfrac{1}{15}=\dfrac{1}{30}+\dfrac{1}{R_V}$, $R_V=30$ k$\Omega$ \quad 1A', '1M+2A'),
    P(2, 3, r'把同一個伏特計改接在另一個電阻器兩端，讀數也是 4.0 V。兩次讀數之和不等於 12 V，試解釋。', r'When the same voltmeter is connected across the other resistor instead, it also reads 4.0 V. The sum of the two readings is not 12 V. Explain.',
      r'每次接上伏特計都令被量度部分的電阻減少，電路被改變了 \quad 1\\兩次讀數是在兩個不同的電路中量得的，所以總和不必等於 12 V（未接伏特計時每個電阻器兩端應是 6.0 V） \quad 1',
      r'Each time the voltmeter is connected it lowers the resistance of the part measured, changing the circuit \quad 1\\The two readings are taken in two different circuits, so they need not add up to 12 V (without the voltmeter each resistor has 6.0 V) \quad 1', '1+1')],
   **F(c))

# MS10 中：安培計誤接在電阻器兩端
c = Circ([Rs('R1', 4.0, r'4.0 $\Omega$'), Rs('R2', 8.0, r'8.0 $\Omega$')], above=[('A', 'A', 1, 1, 1, 0.0, 'A')], cell='12 V')
r0 = Circ([Rs('R1', 4.0), Rs('R2', 8.0)]).solve(eps=12)
r1 = c.solve(eps=12)
assert sf(Ival(r0, 'R1')) == '1.0' and sf(Ival(r1, 'A')) == '3.0'
sq(ME, 2,
   r'4.0 $\Omega$ 和 8.0 $\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 12 V 電池。一名學生想量度電路中的電流，卻把一個理想的安培計接在 8.0 $\Omega$ 電阻器的兩端，如圖所示。',
   r'A 4.0 $\Omega$ and an 8.0 $\Omega$ resistor are connected in series to a 12 V cell of negligible internal resistance. A student wants to measure the current in the circuit but connects an ideal ammeter across the 8.0 $\Omega$ resistor, as shown.',
   [P(1, 2, r'沒有接上安培計時，電路中的電流是多少？', r'What is the current in the circuit without the ammeter?',
      r'$\dfrac{12}{4.0+8.0}=1.0$ A \quad 1A', r'$\dfrac{12}{4.0+8.0}=1.0$ A \quad 1A', '1A'),
    P(2, 2, r'求安培計的讀數。', r'Find the ammeter reading.',
      r'安培計把 8.0 $\Omega$ 電阻器短路 \quad 1M\\$I=\dfrac{12}{4.0}=3.0$ A \quad 1A', r'The ammeter short-circuits the 8.0 $\Omega$ resistor \quad 1M\\$I=\dfrac{12}{4.0}=3.0$ A \quad 1A', '1M+1A'),
    P(1, 2, r'若安培計被直接接在電池兩端，會有甚麼後果？', r'What would happen if the ammeter were connected directly across the cell?',
      r'電池被短路，電流極大，安培計（及電池）可能損壞 \quad 1', r'The cell would be short-circuited; the current would be very large and the ammeter (and the cell) could be damaged \quad 1', '1')],
   **F(c))

# =====================================================================
# S：斷路與短路（13 題）
# =====================================================================
# FSS1 易
c = Circ([Lp('X', 4.0), Lp('Y', 4.0), Lp('Z', 4.0)], cell='12 V')
I1 = Ival(c.solve({'Z': 'short'}, eps=12), 'X')
assert sf(I1) == '1.5'
s(FA, 1, 2, 2,
  r'三個電阻同為 4.0 $\Omega$ 的燈泡串聯，接到一個內阻可略去不計的 12 V 電池。其中一個燈泡損壞並變成短路。求電路中的新電流。假設燈泡的電阻保持不變。',
  r'Three bulbs, each of resistance 4.0 $\Omega$, are connected in series to a 12 V cell of negligible internal resistance. One bulb becomes faulty and short-circuited. Find the new current in the circuit. Assume that the resistances of the bulbs remain unchanged.',
  r'電路只剩兩個燈泡：$I=\dfrac{12}{4.0+4.0}$ \quad 1M\\$=1.5$ A \quad 1A', r'Only two bulbs remain: $I=\dfrac{12}{4.0+4.0}$ \quad 1M\\$=1.5$ A \quad 1A')

# FSS2 易
I1 = 2 * 6.0 / 6.0
s(FA, 1, 2, 2,
  r'三個電阻同為 6.0 $\Omega$ 的燈泡並聯，接到一個內阻可略去不計的 6.0 V 電池。其中一個燈泡的燈絲燒斷。求電池輸出的電流。假設燈泡的電阻保持不變。',
  r'Three bulbs, each of resistance 6.0 $\Omega$, are connected in parallel to a 6.0 V cell of negligible internal resistance. The filament of one bulb breaks. Find the current delivered by the cell. Assume that the resistances of the bulbs remain unchanged.',
  r'每個餘下的燈泡電流 $=\dfrac{6.0}{6.0}=1.0$ A \quad 1M\\總電流 $=2\times1.0=%s$ A \quad 1A' % sf(I1), r'Current in each remaining bulb $=\dfrac{6.0}{6.0}=1.0$ A \quad 1M\\Total current $=2\times1.0=%s$ A \quad 1A' % sf(I1))

# FSS3 易
c = Circ([Rs('X', 5.0, r'X (5.0 $\Omega$)'), Rs('Y', 10.0, r'Y (10 $\Omega$)')], cell='9.0 V', wscale=1.3)
rr = c.solve({'Y': 'open'}, eps=9)
assert sf(Vval(rr, 'Y')) == '9.0' and Vval(rr, 'X') < 1e-6
s(FA, 1, 2, 2,
  r'電阻器 X（5.0 $\Omega$）和 Y（10 $\Omega$）串聯，接到一個內阻可略去不計的 9.0 V 電池，如圖所示。若 Y 損壞並變成斷路，X 兩端和 Y 兩端的電勢差各是多少？',
  r'Resistors X (5.0 $\Omega$) and Y (10 $\Omega$) are connected in series to a 9.0 V cell of negligible internal resistance as shown. If Y becomes faulty and open-circuited, what are the p.d.s across X and across Y?',
  r'X：0 V（沒有電流） \quad 1\\Y：9.0 V \quad 1', r'X: 0 V (no current) \quad 1\\Y: 9.0 V \quad 1', **F(c))

# FSS4 易
I1 = 9.0 / 6.0
s(FA, 1, 2, 2,
  r'一個電阻為 6.0 $\Omega$ 的燈泡與一個 3.0 $\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。電阻器損壞並變成短路。求通過燈泡的電流變化了多少。假設燈泡的電阻保持不變。',
  r'A bulb of resistance 6.0 $\Omega$ is connected in series with a 3.0 $\Omega$ resistor to a 9.0 V cell of negligible internal resistance. The resistor becomes faulty and short-circuited. By how much does the current through the bulb change? Assume that the resistance of the bulb remains unchanged.',
  r'之前 $I=\dfrac{9.0}{9.0}=1.0$ A，之後 $I=\dfrac{9.0}{6.0}=1.5$ A \quad 1M\\增加了 0.50 A \quad 1A', r'Before: $I=\dfrac{9.0}{9.0}=1.0$ A; after: $I=\dfrac{9.0}{6.0}=1.5$ A \quad 1M\\It increases by 0.50 A \quad 1A')
assert sf(I1 - 1.0) == '0.50'

# FSS5 中
R5, E5 = 5.0, 12.0
c = Circ([Lp('X', R5), ('par', [[Lp('Y', R5)], [Lp('Z', R5)]])], cell='%s V' % sf(E5))
i0, i1 = Ival(c.solve(eps=E5), 'X'), Ival(c.solve({'Z': 'open'}, eps=E5), 'X')
assert sf(i0) == '1.6' and sf(i1) == '1.2' and sf(i0 - i1) == '0.40'
s(FA, 2, 2, 3,
  r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 %s，%s V 電池的內阻可略去不計。若 Z 的燈絲燒斷，通過 X 的電流減少了多少？假設燈泡的電阻保持不變。' % (om(R5), sf(E5)),
  r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance %s, and the %s V cell has negligible internal resistance. If the filament of Z breaks, by how much does the current through X decrease? Assume that the resistances of the bulbs remain unchanged.' % (om(R5), sf(E5)),
  r'之前 $I=\dfrac{%s}{%s+%s}=%s$ A；之後 $I=\dfrac{%s}{%s}=%s$ A \quad 1M\\減少了 %s A \quad 1A' % (sf(E5), sf(R5), sf(R5 / 2), sf(i0), sf(E5), sf(2 * R5), sf(i1), sf(i0 - i1)),
  r'Before: $I=\dfrac{%s}{%s+%s}=%s$ A; after: $I=\dfrac{%s}{%s}=%s$ A \quad 1M\\It decreases by %s A \quad 1A' % (sf(E5), sf(R5), sf(R5 / 2), sf(i0), sf(E5), sf(2 * R5), sf(i1), sf(i0 - i1)), **F(c))

# FSS6 中
R6, E6 = 8.0, 6.0
c = Circ([('par', [[Lp('X', R6)], [Lp('Y', R6)]]), Lp('Z', R6)], cell='%s V' % sf(E6))
i0, i1 = Ival(c.solve(eps=E6), 'X'), Ival(c.solve({'Z': 'short'}, eps=E6), 'X')
assert sf(i0) == '0.25' and sf(i1) == '0.75'
s(FA, 2, 2, 3,
  r'在圖示的電路中，X、Y 和 Z 是相同的燈泡，每個電阻為 %s，%s V 電池的內阻可略去不計。若 Z 損壞並變成短路，求通過 X 的電流。假設燈泡的電阻保持不變。' % (om(R6), sf(E6)),
  r'In the circuit shown, X, Y and Z are identical bulbs, each of resistance %s, and the %s V cell has negligible internal resistance. If Z becomes faulty and short-circuited, find the current through X. Assume that the resistances of the bulbs remain unchanged.' % (om(R6), sf(E6)),
  r'X 兩端的電壓變為 %s V \quad 1M\\$I_X=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(E6), sf(E6), sf(R6), sf(i1)),
  r'The voltage across X becomes %s V \quad 1M\\$I_X=\dfrac{%s}{%s}=%s$ A \quad 1A' % (sf(E6), sf(E6), sf(R6), sf(i1)), **F(c))

# FSS7 中
c = Circ([Lp('X', 8.0), ('par', [[Lp('Y', 8.0)], [Lp('Z', 8.0)]])], cell='12 V')
px = Pw(c.solve({'Y': 'short'}, eps=12), 'X')
assert sf(px) == '18'
s(FA, 2, 2, 3,
  r'燈泡 X 與並聯的燈泡 Y、Z 串聯，接到一個內阻可略去不計的 12 V 電池。三個燈泡的電阻都是 8.0 $\Omega$。若 Y 損壞並變成短路，求 X 消耗的功率。假設燈泡的電阻保持不變。',
  r'Bulb X is connected in series with bulbs Y and Z, which are in parallel, to a 12 V cell of negligible internal resistance. Each bulb has a resistance of 8.0 $\Omega$. If Y becomes faulty and short-circuited, find the power dissipated in X. Assume that the resistances of the bulbs remain unchanged.',
  r'Y、Z 被短路，X 兩端的電壓 $=12$ V \quad 1M\\$P=\dfrac{V^2}{R}=\dfrac{12^2}{8.0}=18$ W \quad 1A', r'Y and Z are shorted, so the voltage across X is 12 V \quad 1M\\$P=\dfrac{V^2}{R}=\dfrac{12^2}{8.0}=18$ W \quad 1A')

# FSS8 中：有內阻
eps, r_ = 4.5, 0.50
c = Circ([('par', [[Lp('X', 4.0)], [Lp('Y', 4.0)]])], r=r_)
v1 = Vval(c.solve({'Y': 'open'}, eps=eps), 'X')
assert sf(v1) == '4.0'
s(FA, 2, 3, 3,
  r'兩個電阻同為 4.0 $\Omega$ 的燈泡並聯，接到一個電動勢為 4.5 V、內阻為 0.50 $\Omega$ 的電池。其中一個燈泡的燈絲燒斷。求電池的端電壓。假設燈泡的電阻保持不變。',
  r'Two bulbs, each of resistance 4.0 $\Omega$, are connected in parallel to a cell of e.m.f. 4.5 V and internal resistance 0.50 $\Omega$. The filament of one bulb breaks. Find the terminal voltage of the cell. Assume that the resistances of the bulbs remain unchanged.',
  r'外電阻 $=4.0\ \Omega$ \quad 1M\\$I=\dfrac{4.5}{4.0+0.50}=1.0$ A \quad 1M\\$V=1.0\times4.0=4.0$ V \quad 1A', r'External resistance $=4.0\ \Omega$ \quad 1M\\$I=\dfrac{4.5}{4.0+0.50}=1.0$ A \quad 1M\\$V=1.0\times4.0=4.0$ V \quad 1A')

# FSS9 中：四燈串聯，兩燈被導線短路
c = Circ([Lp('P', 3.0), Lp('Q', 3.0), Lp('R', 3.0), Lp('S', 3.0)], above=[('W', 'w', 1, 2, 1, None, '')], cell='12 V')
i0 = Ival(Circ([Lp('P', 3.0), Lp('Q', 3.0), Lp('R', 3.0), Lp('S', 3.0)]).solve(eps=12), 'P')
i1 = Ival(c.solve(eps=12), 'P')
assert sf(i0) == '1.0' and sf(i1) == '2.0'
s(FA, 2, 2, 3,
  r'四個相同的燈泡 P、Q、R 和 S 串聯，接到一個內阻可略去不計的 12 V 電池，每個燈泡的電阻為 3.0 $\Omega$。一條電阻可略去不計的導線意外地接在 Q 和 R 兩者的兩端，如圖所示。求通過 P 的電流。假設燈泡的電阻保持不變。',
  r'Four identical bulbs P, Q, R and S are connected in series to a 12 V cell of negligible internal resistance; each bulb has a resistance of 3.0 $\Omega$. A wire of negligible resistance is accidentally connected across Q and R together, as shown. Find the current through P. Assume that the resistances of the bulbs remain unchanged.',
  r'Q、R 被短路，電路只剩 P 和 S \quad 1M\\$I=\dfrac{12}{3.0+3.0}=2.0$ A \quad 1A', r'Q and R are shorted, leaving only P and S \quad 1M\\$I=\dfrac{12}{3.0+3.0}=2.0$ A \quad 1A', **F(c))

# FSS10 中：電橋，S 燒斷
c = Circ([('par', [[Lp('P', 10.0), Lp('Q', 10.0)], [Lp('R', 10.0), Lp('S', 10.0)]])], cell='8.0 V',
         links=[('V', 'V', (0, 0, 0), (0, 1, 0), None)], bg=2.0, mg=0.5)
vv = Vval(c.solve({'S': 'open'}, eps=8), 'V')
assert sf(vv) == '4.0'
s(FA, 2, 2, 3,
  r'在圖示的電路中，P、Q、R 和 S 是相同的燈泡，8.0 V 電池的內阻可略去不計，伏特計是理想的。若 S 的燈絲燒斷，伏特計的讀數是多少？',
  r'In the circuit shown, P, Q, R and S are identical bulbs, the 8.0 V cell has negligible internal resistance and the voltmeter is ideal. If the filament of S breaks, what is the voltmeter reading?',
  r'R、S 支路沒有電流，R 兩端的電壓為零，伏特計經 R 接在 P 的兩端；P 兩端的電壓 $=\dfrac{8.0}{2}=4.0$ V \quad 1M\\讀數 $=4.0$ V \quad 1A',
  r'There is no current in the R–S branch, so the voltage across R is zero and the voltmeter is in effect connected (through R) across P; the voltage across P $=\dfrac{8.0}{2}=4.0$ V \quad 1M\\Reading $=4.0$ V \quad 1A', **F(c))

# FSS11 中：電池短路電流
I = 1.5 / 0.30
assert sf(I) == '5.0'
s(FA, 2, 2, 2,
  r'一個電動勢為 1.5 V、內阻為 0.30 $\Omega$ 的電池，兩極被一條電阻可略去不計的導線直接連接。求通過導線的電流，並指出電池的端電壓。',
  r'The terminals of a cell of e.m.f. 1.5 V and internal resistance 0.30 $\Omega$ are joined directly by a wire of negligible resistance. Find the current in the wire and state the terminal voltage of the cell.',
  r'$I=\dfrac{1.5}{0.30}=5.0$ A \quad 1A\\端電壓 $=0$ \quad 1', r'$I=\dfrac{1.5}{0.30}=5.0$ A \quad 1A\\Terminal voltage $=0$ \quad 1')

# FSS12 難：梯形電路，W 短路
c = Circ([Rs('X', 4.0, r'X (4.0 $\Omega$)'), ('par', [[Rs('Y', 6.0, r'Y (6.0 $\Omega$)'), Wi('w9')], [Rs('Z', 3.0, r'Z (3.0 $\Omega$)'), Rs('W', 3.0, r'W (3.0 $\Omega$)')]])], cell='10 V', wscale=1.3)
i1 = Ival(c.solve({'W': 'short'}, eps=10), 'X')
assert sf(i1) == '1.7' and abs(i1 - 10 / 6) < 1e-9
s(FA, 3, 3, 4,
  r'在圖示的電路中，10 V 電池的內阻可略去不計。若電阻器 W 損壞並變成短路，求通過 X 的電流。',
  r'In the circuit shown, the 10 V cell has negligible internal resistance. If resistor W becomes faulty and short-circuited, find the current through X.',
  r'Y 與 Z 並聯：$\dfrac{6.0\times3.0}{6.0+3.0}=2.0\ \Omega$ \quad 1M\\總電阻 $=4.0+2.0=6.0\ \Omega$ \quad 1M\\$I=\dfrac{10}{6.0}=1.7$ A \quad 1A',
  r'Y in parallel with Z: $\dfrac{6.0\times3.0}{6.0+3.0}=2.0\ \Omega$ \quad 1M\\Total resistance $=4.0+2.0=6.0\ \Omega$ \quad 1M\\$I=\dfrac{10}{6.0}=1.7$ A \quad 1A', **F(c))

# FSS13 難：有內阻，Z 燒斷後 Y 的電壓
c = Circ([Lp('X', 4.0), ('par', [[Lp('Y', 4.0)], [Lp('Z', 4.0)]])], r=1.0)
vy = Vval(c.solve({'Z': 'open'}, eps=6.0), 'Y')
assert abs(vy - 24 / 9) < 1e-9 and sf(vy) == '2.7'
s(FA, 3, 3, 4,
  r'燈泡 X 與並聯的燈泡 Y、Z 串聯，接到一個電動勢為 6.0 V、內阻為 1.0 $\Omega$ 的電池。三個燈泡的電阻都是 4.0 $\Omega$。若 Z 的燈絲燒斷，求 Y 兩端的電勢差。假設燈泡的電阻保持不變。',
  r'Bulb X is connected in series with bulbs Y and Z, which are in parallel, to a cell of e.m.f. 6.0 V and internal resistance 1.0 $\Omega$. Each bulb has a resistance of 4.0 $\Omega$. If the filament of Z breaks, find the p.d. across Y. Assume that the resistances of the bulbs remain unchanged.',
  r'總電阻 $=4.0+4.0+1.0=9.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{9.0}=0.667$ A \quad 1M\\$V_Y=0.667\times4.0=2.7$ V \quad 1A',
  r'Total resistance $=4.0+4.0+1.0=9.0\ \Omega$ \quad 1M\\$I=\dfrac{6.0}{9.0}=0.667$ A \quad 1M\\$V_Y=0.667\times4.0=2.7$ V \quad 1A')

# =====================================================================
# S：電錶（7 題）
# =====================================================================
# MSS1 易
s(ME, 1, 2, 2,
  r'一個電阻為 5.8 $\Omega$ 的電阻器與一個電阻為 0.20 $\Omega$ 的安培計串聯，接到一個內阻可略去不計的 3.0 V 電池。求安培計的讀數。',
  r'A resistor of resistance 5.8 $\Omega$ is connected in series with an ammeter of resistance 0.20 $\Omega$ to a 3.0 V cell of negligible internal resistance. Find the ammeter reading.',
  r'$I=\dfrac{3.0}{5.8+0.20}$ \quad 1M\\$=0.50$ A \quad 1A', r'$I=\dfrac{3.0}{5.8+0.20}$ \quad 1M\\$=0.50$ A \quad 1A')
assert sf(3.0 / 6.0) == '0.50'

# MSS2 易
c = Circ([Vm('V1', 5e3, r'V$_1$'), Vm('V2', 15e3, r'V$_2$')], cell='12 V')
r0 = c.solve(eps=12)
assert sf(Vval(r0, 'V1')) == '3.0' and sf(Vval(r0, 'V2')) == '9.0'
s(ME, 1, 2, 3,
  r'兩個伏特計 V$_1$（電阻 5.0 k$\Omega$）和 V$_2$（電阻 15 k$\Omega$）串聯，接到一個內阻可略去不計的 12 V 電池，如圖所示。求兩個伏特計的讀數。',
  r'Two voltmeters V$_1$ (resistance 5.0 k$\Omega$) and V$_2$ (resistance 15 k$\Omega$) are connected in series to a 12 V cell of negligible internal resistance as shown. Find the readings of the two voltmeters.',
  r'V$_1$：$12\times\dfrac{5.0}{20}=3.0$ V \quad 1A\\V$_2$：$12\times\dfrac{15}{20}=9.0$ V \quad 1A', r'V$_1$: $12\times\dfrac{5.0}{20}=3.0$ V \quad 1A\\V$_2$: $12\times\dfrac{15}{20}=9.0$ V \quad 1A', **F(c))

# MSS3 中
c = Circ([Rs('R1', 10e3), Rs('R2', 20e3)], above=[('V', 'V', 1, 1, 1, 20e3)])
vv = Vval(c.solve(eps=6.0), 'V')
assert sf(vv) == '3.0'
s(ME, 2, 2, 3,
  r'一個 10 k$\Omega$ 和一個 20 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 6.0 V 電池。一個電阻為 20 k$\Omega$ 的伏特計接在 20 k$\Omega$ 電阻器兩端。求伏特計的讀數。',
  r'A 10 k$\Omega$ and a 20 k$\Omega$ resistor are connected in series to a 6.0 V cell of negligible internal resistance. A voltmeter of resistance 20 k$\Omega$ is connected across the 20 k$\Omega$ resistor. Find the voltmeter reading.',
  r'並聯電阻 $=10$ k$\Omega$ \quad 1M\\讀數 $=6.0\times\dfrac{10}{10+10}=3.0$ V \quad 1A', r'Parallel resistance $=10$ k$\Omega$ \quad 1M\\Reading $=6.0\times\dfrac{10}{10+10}=3.0$ V \quad 1A')

# MSS4 中
c = Circ([('par', [[Rs('R1', 4.0), Am('A', 1.0)], [Rs('R2', 4.0)]])])
ia = Ival(c.solve(eps=4.0), 'A')
assert sf(ia) == '0.80'
s(ME, 2, 2, 2,
  r'兩個 4.0 $\Omega$ 的電阻器並聯，接到一個內阻可略去不計的 4.0 V 電池。一個電阻為 1.0 $\Omega$ 的安培計與其中一個電阻器串聯。求安培計的讀數。',
  r'Two 4.0 $\Omega$ resistors are connected in parallel to a 4.0 V cell of negligible internal resistance. An ammeter of resistance 1.0 $\Omega$ is connected in series with one of the resistors. Find the ammeter reading.',
  r'該支路兩端的電壓仍是 4.0 V：$I=\dfrac{4.0}{4.0+1.0}$ \quad 1M\\$=0.80$ A \quad 1A', r'The voltage across that branch is still 4.0 V: $I=\dfrac{4.0}{4.0+1.0}$ \quad 1M\\$=0.80$ A \quad 1A')

# MSS5 中
eps, r_, RV = 9.0, 1.5, 600.0
vv = eps * RV / (RV + r_)
assert sf(vv, 3) == '8.98'
s(ME, 2, 2, 3,
  r'一個電阻為 600 $\Omega$ 的伏特計單獨接在一個電動勢為 9.0 V、內阻為 1.5 $\Omega$ 的電池兩端。求伏特計的讀數（答案取三位有效數字）。',
  r'A voltmeter of resistance 600 $\Omega$ alone is connected across a cell of e.m.f. 9.0 V and internal resistance 1.5 $\Omega$. Find the voltmeter reading (to 3 significant figures).',
  r'$I=\dfrac{9.0}{600+1.5}$ \quad 1M\\$V=IR_V=%s$ V \quad 1A' % sf(vv, 3), r'$I=\dfrac{9.0}{600+1.5}$ \quad 1M\\$V=IR_V=%s$ V \quad 1A' % sf(vv, 3))

# MSS6 難：由讀數求伏特計電阻
Rp = 3.0 * 40 / (9.0 - 3.0)
RV = 1 / (1 / Rp - 1 / 40)
assert sf(Rp) == '20' and sf(RV) == '40'
s(ME, 3, 3, 4,
  r'兩個 40 k$\Omega$ 的電阻器串聯，接到一個內阻可略去不計的 9.0 V 電池。一個伏特計接在其中一個電阻器兩端，讀數為 3.0 V。求伏特計的電阻。',
  r'Two 40 k$\Omega$ resistors are connected in series to a 9.0 V cell of negligible internal resistance. A voltmeter connected across one of the resistors reads 3.0 V. Find the resistance of the voltmeter.',
  r'另一個電阻器兩端 6.0 V，電流相同：$\dfrac{3.0}{R_p}=\dfrac{6.0}{40}$ \quad 1M\\$R_p=20$ k$\Omega$ \quad 1A\\$\dfrac{1}{20}=\dfrac{1}{40}+\dfrac{1}{R_V}$，$R_V=40$ k$\Omega$ \quad 1A',
  r'The other resistor has 6.0 V and carries the same current: $\dfrac{3.0}{R_p}=\dfrac{6.0}{40}$ \quad 1M\\$R_p=20$ k$\Omega$ \quad 1A\\$\dfrac{1}{20}=\dfrac{1}{40}+\dfrac{1}{R_V}$, $R_V=40$ k$\Omega$ \quad 1A')

# MSS7 難：伏特計只接在 R 兩端時的量度誤差
R, RV = 470.0, 10e3
Rm = R * RV / (R + RV)
pct = (R - Rm) / R * 100
assert sf(Rm, 3) == '449' and sf(pct) == '4.5'
s(ME, 3, 3, 4,
  r'一名學生用伏特計和安培計量度一個 470 $\Omega$ 電阻器的電阻：伏特計只接在電阻器兩端，安培計（理想）量度通過電阻器和伏特計的總電流。伏特計的電阻為 10 k$\Omega$。求由「伏特計讀數 ÷ 安培計讀數」得出的電阻，以及它比真實值小了百分之幾。',
  r'A student measures the resistance of a 470 $\Omega$ resistor with a voltmeter and an ammeter: the voltmeter is connected across the resistor only, and the (ideal) ammeter measures the total current through the resistor and the voltmeter. The voltmeter has a resistance of 10 k$\Omega$. Find the resistance obtained from "voltmeter reading ÷ ammeter reading" and the percentage by which it is smaller than the true value.',
  r'所得電阻是 $R$ 與 $R_V$ 的並聯電阻：$\dfrac{470\times10\,000}{470+10\,000}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\dfrac{470-%s}{470}\times100\%%=%s\%%$ \quad 1A' % (sf(Rm, 3), sf(Rm, 3), sf(pct)),
  r'The value obtained is the parallel resistance of $R$ and $R_V$: $\dfrac{470\times10\,000}{470+10\,000}$ \quad 1M\\$=%s\ \Omega$ \quad 1A\\$\dfrac{470-%s}{470}\times100\%%=%s\%%$ \quad 1A' % (sf(Rm, 3), sf(Rm, 3), sf(pct)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    assert kinds == Counter({(FA, 'MC'): 33, (FA, 'SQ'): 20, (FA, 'S'): 13,
                             (ME, 'MC'): 17, (ME, 'SQ'): 10, (ME, 'S'): 7}), kinds
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        assert q['diff'] in (1, 2, 3)
    dc = Counter(q['diff'] for q in Q)
    assert abs(dc[1] - 30) <= 3 and abs(dc[2] - 50) <= 4 and abs(dc[3] - 20) <= 3, dc
    ac = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ac.values()) - min(ac.values()) <= 3, ac
    return dc, ac


_DC, _AC = _selfcheck()
if __name__ == '__main__':
    print(len(Q), dict(_DC), dict(_AC))
