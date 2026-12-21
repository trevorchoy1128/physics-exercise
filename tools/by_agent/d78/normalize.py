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


def unit_of(opts, axis):
    ms = list(re.finditer(r'(?<![a-z])%s\s*=\s*(' % axis + NUM + r')\s*(cm|mm|pt)?', opts))
    if not ms:
        return None
    m = ms[-1]   # 選項重複時（如 x=1cm,y=1cm,x=1.1cm,y=0.85cm）以最後一個為準（d78 修正）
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
    for lm in reversed(idx):
        out = out[:lm.start()] + recolor(lm) + out[lm.end():]
    if abs(ratio - 1) > 0.02:
        newy = '%.4fcm' % (yu * ratio)
        if m and m.group(1):
            o = m.group(1)[1:-1]
            if unit_of(o, 'y') is not None:
                o2 = re.sub(r',?\s*(?<![a-z])y\s*=\s*' + NUM + r'\s*(cm|mm|pt)?', '', o).strip(',') + ',y=' + newy
            else:
                o2 = (o + ',' if o.strip() else '') + 'y=' + newy
            out = out.replace('\\begin{tikzpicture}[' + o + ']', '\\begin{tikzpicture}[' + o2 + ']', 1)
        else:
            out = out.replace('\\begin{tikzpicture}', '\\begin{tikzpicture}[y=' + newy + ']', 1)
    return dse_style(out), True


GRIDCMD = re.compile(r'\\draw\[([^\]]*?step\s*=\s*(' + NUM + r')[^\]]*)\]\s*(\(' + NUM + r',' + NUM + r'\))\s*grid\s*(\(' + NUM + r',' + NUM + r'\));')


def tikz_grid(pic):
    """處理 \\draw[step=…] (a,b) grid (c,d);（d78 加入）：格線改 DSE 淺灰；x、y 單位不同時把 y 單位改成與 x 相同。"""
    ms = list(GRIDCMD.finditer(pic))
    if not ms:
        return pic, False
    m = re.match(r'\\begin\{tikzpicture\}(\[(?:[^\[\]]|\[[^\]]*\])*\])?', pic)
    opts = (m.group(1) or '[]')[1:-1] if m else ''
    out = pic
    for g in reversed(ms):
        st = g.group(1)
        if re.search(r'[xy]step', st):
            continue
        new = 'step=%s,black!20,line width=0.25pt' % g.group(2)
        sh = re.search(r'shift=\{[^}]*\}', st)
        if sh:
            new += ',' + sh.group(0)
        out = out[:g.start()] + '\\draw[' + new + '] ' + g.group(3) + ' grid ' + g.group(4) + ';' + out[g.end():]
    xu = unit_of(opts, 'x') or 1.0
    yu = unit_of(opts, 'y') or 1.0
    xs = re.search(r'xscale\s*=\s*(' + NUM + ')', opts); ys = re.search(r'yscale\s*=\s*(' + NUM + ')', opts)
    if xs: xu *= float(xs.group(1))
    if ys: yu *= float(ys.group(1))
    if abs(xu / yu - 1) > 0.02:
        print('    警告：grid 圖 x、y 單位不同（%g vs %g），請人手檢查' % (xu, yu))
    return dse_style(out), True


def dse_style(pic):
    pic = pic.replace('\\sffamily', '').replace('text=muted', 'text=black').replace('text=ink', 'text=black')
    # 坐標軸
    pic = re.sub(r'\\draw\[ink!80,', r'\\draw[black,', pic)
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
        if not ok:
            pic, ok = tikz_grid(pic)
        parts.append(t[last:b]); parts.append(pic); last = e
        ng += ok
    parts.append(t[last:])
    t = ''.join(parts)
    # lenslib 的格線顏色 gridc（偏藍）→ DSE 灰
    t = t.replace(r'\definecolor{gridc}{HTML}{CFD8E0}', r'\definecolor{gridc}{HTML}{C8C8C8}')
    # 技巧操練透鏡方格 \lgrid：藍色 → DSE 灰
    t = re.sub(r'(\\newcommand\\lgrid\[4\]\{%?\s*\\foreach[^\n]*\n?[^\n]*)', lambda m: m.group(1).replace('brand!20', 'black!22'), t)
    t = t.replace('\\draw[brand!20,line width=0.3pt] (\\i,#3)', '\\draw[black!22,line width=0.3pt] (\\i,#3)').replace('\\draw[brand!20,line width=0.3pt] (#1,\\j)', '\\draw[black!22,line width=0.3pt] (#1,\\j)')
    # 答題用垂直參考線（\\foreach 畫的 brand 色豎線，D8-3）→ DSE 灰（d78 加入）
    t = re.sub(r'(\\foreach \\k in \{[^}]*\}\{\\draw\[)brand!2\d,line width=0\.3pt\]', r'\1black!20,line width=0.25pt]', t)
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
