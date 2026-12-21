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
    pic = re.sub(r'\\draw\[ink!80,', r'\\draw[black,', pic)
    # 數據線（粗的 brand 線）改黑色
    pic = re.sub(r'\\draw\[brand,line width=(1(?:\.\d+)?pt)\]', r'\\draw[black,line width=\1]', pic)
    return pic


# —— c12（Book 3 C1/C2）加入：其他寫法的方格 ——
# (a) \draw[brand!NN,...] (x0,y0) grid (x1,y1);（預設 step=1，所在 tikzpicture 的 x、y 單位相同 → 只改顏色）
GRIDCMD = re.compile(r'\\draw\[brand!\d+,line width=[\d.]+pt\](\s*\(' + NUM + ',' + NUM + r'\)\s*grid\s*\(' + NUM + ',' + NUM + r'\)\s*;)')
# (b) 技巧操練 \sqg／\fgrid 巨集（逐格 \foreach）：只改顏色（各圖 x、y 單位已相同）
# (c) \foreach \k in {..}{\draw[brand!NN,...] (\k*S,a) -- (\k*S,b);} 方格紙（sin i–sin r 圖）：
#     兩軸每小格同為 S 個單位 → x、y 單位設為相同（取兩者較大值，上限 10cm＝每 0.02 為 2mm，DSE 方格紙）
FE = re.compile(r'\\foreach \\k in \{0,\.\.\.,\d+\}\{\\draw\[brand!(\d+),line width=[\d.]+pt\] \((\\k\*' + NUM + r'|' + NUM + r'),(\\k\*' + NUM + r'|' + NUM + r')\) -- [^;]*;\}')


def other_grids(t):
    n = 0
    t, k = GRIDCMD.subn(r'\\draw[black!20,line width=0.25pt]\1', t)
    n += k
    for name in ('sqg', 'fgrid'):
        if '\\newcommand\\%s[4]' % name in t:
            t = re.sub(r'(\\newcommand\\%s\[4\]\{[^\n]*(?:\n  [^\n]*)?)' % name,
                       lambda m: re.sub(r'(brand|black)!\d+,line width=0\.3pt', 'black!20,line width=0.25pt', m.group(1)), t)
            n += 1
    parts, last = [], 0
    for b, e in list(tikz_spans(t)):
        pic = t[b:e]
        fes = list(FE.finditer(pic))
        if len(fes) >= 2:
            m = re.match(r'\\begin\{tikzpicture\}\[x=(' + NUM + r')cm,y=(' + NUM + r')cm\]', pic)
            if m:
                u = min(max(float(m.group(1)), float(m.group(2))), 10.0)
                pic = pic.replace(m.group(0), '\\begin{tikzpicture}[x=%gcm,y=%gcm,alab/.append style={font=\\scriptsize},font=\\rmfamily]' % (u, u), 1)
            pic = pic.replace('\\draw[brand!15,line width=0.25pt]', '\\draw[black!20,line width=0.25pt]')
            pic = pic.replace('\\draw[brand!45,line width=0.45pt]', '\\draw[black!38,line width=0.35pt]')
            pic = pic.replace('\\draw[ink,line width=0.7pt] (0,0)', '\\draw[black,line width=0.7pt] (0,0)')
            pic = dse_style(pic)
            n += 1
        parts.append(t[last:b]); parts.append(pic); last = e
    parts.append(t[last:])
    return ''.join(parts), n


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
    t, n2 = other_grids(t)
    ng += n2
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
