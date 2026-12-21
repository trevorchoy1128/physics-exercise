"""轉換前先統一原檔（只改工作區副本，老師電腦的原檔不變）。

1. 透鏡：一律用標準符號——直線兩端加箭咀；凸透鏡箭咀向外，凹透鏡箭咀向內。
   - lenslib 產生的 \\fill[lensfill]…cycle; \\draw[lensdraw…]…cycle; （歷屆試題針對性練習 C3）
   - localdefs 內的 \\cvlens／\\cclens 巨集（考試技巧專項操練 C07–C10）
2. 方格：所有坐標紙方格都改為正方形（調整 y 單位），格線改為 DSE 式淺灰色細線。
   - 偵測：同一幅 tikzpicture 內有 ≥3 條等距豎線及 ≥3 條等距橫線（淺色或 very thin）。
用法：python3 normalize.py <資料夾…>（遞迴處理 .tex；可重複執行）
"""
import os, re, sys, statistics

NUM = r'-?\d+(?:\.\d+)?'
LINE = re.compile(r'\\draw\[([^\]]*)\]\s*\((' + NUM + r'),(' + NUM + r')\)\s*--\s*\((' + NUM + r'),(' + NUM + r')\);')
LIGHT = re.compile(r'!(\d+)|very thin|gridc|gridline|ultra thin')

ARR = 'Stealth[length=2.0mm,width=2.4mm]'
SYM_CV = r'\draw[ink,line width=0.9pt,{%s}-{%s}] (0,%s) -- (0,%s);' % (ARR, ARR, '{-H}', '{H}')
ARR_R = ARR[:-1] + ',reversed]'
SYM_CC = r'\draw[ink,line width=0.9pt,{%s}-{%s}] (0,%s) -- (0,%s);' % (ARR_R, ARR_R, '{-H}', '{H}')


def lens_symbols(t):
    n = 0
    # lenslib：先 \fill[lensfill] 再 \draw[lensdraw]，同一條路徑
    rx = re.compile(r'\\fill\[lensfill\]\s*\((' + NUM + r'),(' + NUM + r')\)[^;]*?cycle;\s*\\draw\[lensdraw[^\]]*\]\s*\((' + NUM + r'),(' + NUM + r')\)[^;]*?cycle;')
    def rep(m):
        nonlocal n
        n += 1
        x0, h = float(m.group(1)), float(m.group(2))
        sym = SYM_CV if abs(x0) < 1e-9 else SYM_CC
        return sym.replace('{-H}', '%g' % -h).replace('{H}', '%g' % h)
    t = rx.sub(rep, t)
    return t, n


LENS_MACROS = r'''
% —— 透鏡改用標準符號（normalize.py 加入）——
\renewcommand\cvlens[1]{\draw[ink,line width=0.9pt,{ARR}-{ARR}] (0,-#1) -- (0,#1);}
\renewcommand\cclens[1]{\draw[ink,line width=0.9pt,{ARRR}-{ARRR}] (0,-#1) -- (0,#1);}
'''.replace('ARRR', ARR_R).replace('ARR', ARR)


FE = re.compile(r'\\foreach\s*\\(\w+)\s+in\s*\{([^{}]*)\}\s*\{\s*\\draw\[([^\]]*)\]\s*\(([^(),]+),([^(),]+)\)\s*--\s*\(([^(),]+),([^(),]+)\);\s*\}')


def expand_list(s):
    """{0,0.5,...,8} → [0,0.5,…,8]；{1,2,3} → [1,2,3]。"""
    try:
        it = [x.strip() for x in s.split(',')]
        if '...' in it:
            k = it.index('...')
            a = float(it[k - 2]) if k >= 2 else None
            b = float(it[k - 1]); c = float(it[k + 1])
            step = (b - a) if a is not None else (1 if c >= b else -1)
            out = [float(x) for x in it[:k]]
            v = b + step
            while (step > 0 and v <= c + 1e-9) or (step < 0 and v >= c - 1e-9):
                out.append(round(v, 6)); v += step
            return out
        return [float(x) for x in it]
    except Exception:
        return None


def recolor_fe(fm):
    st = fm.group(3)
    mm = re.search(r'!(\d+)', st)
    heavy = mm and int(mm.group(1)) >= 35
    new = 'black!%d,line width=%s' % ((38, '0.35pt') if heavy else (20, '0.25pt'))
    return fm.group(0).replace('[' + st + ']', '[' + new + ']', 1)


def unit_of(opts, axis):
    m = re.search(r'(?<![a-z])%s\s*=\s*(' % axis + NUM + r')\s*(cm|mm|pt)?', opts)
    if not m:
        return None
    v = float(m.group(1))
    u = m.group(2) or 'cm'
    return v / 10 if u == 'mm' else v / 28.4527 if u == 'pt' else v


def square_grid(pic):
    m = re.match(r'\\begin\{tikzpicture\}(\[(?:[^\[\]]|\[[^\]]*\])*\])?', pic)
    opts = (m.group(1) or '[]')[1:-1] if m else ''
    xs, ys, idx = set(), set(), []
    for lm in LINE.finditer(pic):
        st = lm.group(1)
        if not LIGHT.search(st):
            continue
        mm = re.search(r'!(\d+)', st)
        if mm and int(mm.group(1)) > 55:
            continue
        x1, y1, x2, y2 = map(float, lm.group(2, 3, 4, 5))
        if abs(x1 - x2) < 1e-9 and abs(y1 - y2) > 1e-9:
            xs.add(round(x1, 4)); idx.append(lm)
        elif abs(y1 - y2) < 1e-9 and abs(x1 - x2) > 1e-9:
            ys.add(round(y1, 4)); idx.append(lm)
    # \foreach 畫的格線：\foreach \i in {0,0.5,...,8}{\draw[淺色] (\i,y1) -- (\i,y2);}（c4 加）
    fe = []
    for fm in FE.finditer(pic):
        var, lst, st, a1, b1, a2, b2 = fm.groups()
        if not LIGHT.search(st):
            continue
        mm = re.search(r'!(\d+)', st)
        if mm and int(mm.group(1)) > 55:
            continue
        vals = expand_list(lst)
        if not vals:
            continue
        v = '\\' + var
        if a1.strip() == v and a2.strip() == v:
            xs.update(round(x, 4) for x in vals); fe.append(fm)
        elif b1.strip() == v and b2.strip() == v:
            ys.update(round(y, 4) for y in vals); fe.append(fm)
    if len(xs) < 3 or len(ys) < 3:
        return pic, False
    dx = [b - a for a, b in zip(sorted(xs), sorted(xs)[1:])]
    dy = [b - a for a, b in zip(sorted(ys), sorted(ys)[1:])]
    gx, gy = min(dx), min(dy)          # 最細的格
    if gx <= 0 or gy <= 0:
        return pic, False
    xu = unit_of(opts, 'x') or 1.0
    yu = unit_of(opts, 'y') or 1.0
    ratio = (gx * xu) / (gy * yu)
    out = pic
    # 格線顏色：DSE 式淺灰（粗格稍深）
    def recolor(lm):
        st = lm.group(1)
        mm = re.search(r'!(\d+)', st)
        heavy = (mm and int(mm.group(1)) >= 35) or 'thin' == st.strip()
        new = 'black!%d,line width=%s' % ((38, '0.35pt') if heavy else (20, '0.25pt'))
        return lm.group(0).replace('[' + st + ']', '[' + new + ']', 1)
    allm = [(lm, recolor(lm)) for lm in idx] + [(fm, recolor_fe(fm)) for fm in fe]
    for lm, new in sorted(allm, key=lambda x: -x[0].start()):
        out = out[:lm.start()] + new + out[lm.end():]
    if abs(ratio - 1) > 0.02:
        newy = '%.4fcm' % (yu * ratio)
        if m and m.group(1):
            o = m.group(1)[1:-1]
            if unit_of(o, 'y') is not None:
                o2 = re.sub(r'(?<![a-z])y\s*=\s*' + NUM + r'\s*(cm|mm|pt)?', 'y=' + newy, o, count=1)
            else:
                o2 = (o + ',' if o.strip() else '') + 'y=' + newy
            out = out.replace('\\begin{tikzpicture}[' + o + ']', '\\begin{tikzpicture}[' + o2 + ']', 1)
        else:
            out = out.replace('\\begin{tikzpicture}', '\\begin{tikzpicture}[y=' + newy + ']', 1)
    return dse_style(out), True


def dse_style(pic):
    pic = pic.replace('\\sffamily', '').replace('text=muted', 'text=black').replace('text=ink', 'text=black')
    # 坐標軸
    pic = re.sub(r'\\draw\[ink!(?:75|80),', r'\\draw[black,', pic)
    # 數據線（粗的 brand 線）改黑色
    pic = re.sub(r'\\draw\[brand,line width=(1(?:\.\d+)?pt)\]', r'\\draw[black,line width=\1]', pic)
    return pic


def tikz_spans(t):
    i = 0
    while True:
        b = t.find('\\begin{tikzpicture}', i)
        if b < 0:
            return
        e = t.find('\\end{tikzpicture}', b)
        if e < 0:
            return
        yield b, e + len('\\end{tikzpicture}')
        i = e + 1


def process(path):
    if os.path.exists(path + '.orig'):
        open(path, 'w', encoding='utf-8').write(open(path + '.orig', encoding='utf-8').read())
    t = open(path, encoding='utf-8').read()
    orig = t
    t, nl = lens_symbols(t)
    ng = 0
    parts = []
    last = 0
    for b, e in list(tikz_spans(t)):
        pic, ok = square_grid(t[b:e])
        parts.append(t[last:b]); parts.append(pic); last = e
        ng += ok
    parts.append(t[last:])
    t = ''.join(parts)
    # lenslib 的格線顏色 gridc（偏藍）→ DSE 灰
    t = t.replace(r'\definecolor{gridc}{HTML}{CFD8E0}', r'\definecolor{gridc}{HTML}{C8C8C8}')
    # 技巧操練透鏡方格 \lgrid：藍色 → DSE 灰
    t = re.sub(r'(\\newcommand\\lgrid\[4\]\{%?\s*\\foreach[^\n]*\n?[^\n]*)', lambda m: m.group(1).replace('brand!20', 'black!22'), t)
    t = t.replace('\\draw[brand!20,line width=0.3pt] (\\i,#3)', '\\draw[black!22,line width=0.3pt] (\\i,#3)').replace('\\draw[brand!20,line width=0.3pt] (#1,\\j)', '\\draw[black!22,line width=0.3pt] (#1,\\j)')
    if os.path.basename(path) == 'localdefs.tex' and ('\\newcommand\\cvlens' in t or '\\newcommand\\cclens' in t) and '透鏡改用標準符號' not in t:
        t += LENS_MACROS
        nl += 1
    if t != orig:
        if not os.path.exists(path + '.orig'):
            open(path + '.orig', 'w', encoding='utf-8').write(orig)
        open(path, 'w', encoding='utf-8').write(t)
    return nl, ng


if __name__ == '__main__':
    tl = tg = 0
    for root in sys.argv[1:]:
        for dp, dn, fn in os.walk(root):
            for f in fn:
                if f.endswith('.tex'):
                    nl, ng = process(os.path.join(dp, f))
                    if nl or ng:
                        print('  %s：透鏡 %d、方格 %d' % (os.path.relpath(os.path.join(dp, f), root), nl, ng))
                    tl += nl; tg += ng
    print('合共：透鏡 %d 處、方格圖 %d 幅' % (tl, tg))
