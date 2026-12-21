"""歷屆試題針對性練習（PP_<章碼>-<n>_<技巧>_zh/en.tex）→ 統一題目資料。

每份：甲部 12 MC（\\mc \\mcl \\mcfig）、乙部結構題（\\lqq + \\qpart）、答案（\\mckey \\mcwhy、scheme/\\msr）。
中英兩個檔案結構相同，逐題配對。
"""
import os, re, json, sys
from texutil import body_of, read_args, read_group, find_env, macro_re, skip_ws, strip_comments
from conv_common import TextBatch, clean_text, split_blocks, is_blank_html
from figrender import FigRenderer

MC_MACROS = {'mcz': (4, None), 'mc': (5, None), 'mcl': (5, None), 'mcfig': (6, 1), 'mclfig': (6, 1), 'mcfigl': (6, 1), 'mcfigr': (6, 1),
             'mcfigw': (6, 1), 'mcgr': (5, None)}
# 選項本身是圖的 MC 巨集（c4 加）：四個選項排成一幅 2×2 圖放在題幹後，options 為 None
OPTFIG_MACROS = {'mcgr'}
OPT_GRID = (r'\begin{tabular}{@{}r@{\hspace{1.5mm}}c@{\hspace{8mm}}r@{\hspace{1.5mm}}c@{}}'
            r'\textbf{\sffamily A} & \raisebox{-.5\height}{%s} & \textbf{\sffamily B} & \raisebox{-.5\height}{%s}\\[3mm]'
            r'\textbf{\sffamily C} & \raisebox{-.5\height}{%s} & \textbf{\sffamily D} & \raisebox{-.5\height}{%s}\end{tabular}')


def parse_ppq(ch):
    """手砌的 MC：\\ppq\\parbox[t]{寬}{題幹}\\mcsq 之後接圖及選項（list／makebox／表格／\\fouropts／四幅小圖）。（c4 加）"""
    ch = re.sub(r'\\(needspace|keep|vspace)\{[^{}]*\}|\\clearpage|\\mcsq|\\end\{minipage\}\s*\\par\\vspace\{[^{}]*\}\s*$', '', ch)
    k = ch.find('\\parbox')
    j = k + len('\\parbox')
    if ch[j] == '[':
        j = ch.index(']', j) + 1
    _, j = read_group(ch, skip_ws(ch, j))
    stem, j = read_group(ch, skip_ws(ch, j))
    rest = ch[j:].strip()
    rest = re.sub(r'\\end\{minipage\}\s*$', '', rest).strip()
    rest = re.sub(r'^(\\par\b\s*)+', '', rest)
    res = {'stem': stem, 'fig': None, 'opts': None, 'pre': '', 'optfig': None}
    m = re.search(r'\\fouropts(?![A-Za-z])', rest)
    if m:
        _, a, e = read_args(rest, m.end(), 4, opt=False)
        res['pre'] = rest[:m.start()]
        res['optfig'] = rest[m.start():e]
        return res
    m = re.search(r'\\begin\{list\}', rest)
    if m and '\\item[\\textbf{\\sffamily A}]' in rest:
        e = rest.find('\\end{list}', m.end())
        its = re.split(r'\\item\[\\textbf\{\\sffamily [ABCD]\}\]', rest[m.end():e])[1:]
        res['pre'] = rest[:m.start()]
        res['opts'] = [x.strip() for x in its]
        return res
    mb = list(re.finditer(r'\\makebox\[[^\]]*\]\[l\]\{\\textbf\{\\sffamily ([ABCD])\}\\quad', rest))
    if len(mb) == 4:
        opts = []
        for x in mb:
            # 由 \makebox[..][l] 的 { 讀起
            b = rest.index('{', rest.index('][l]', x.start()))
            g, _ = read_group(rest, b)
            opts.append(re.sub(r'^\\textbf\{\\sffamily [ABCD]\}\\quad', '', g).strip())
        res['pre'] = rest[:mb[0].start()]
        res['opts'] = opts
        return res
    m = re.search(r'\\begin\{tabular\}', rest)
    if m and re.search(r'\\textbf\{\\sffamily A\}\s*&', rest):
        e = rest.find('\\end{tabular}', m.end())
        inner = rest[m.end():e]
        _, inner = read_group(inner, skip_ws(inner, 0))[0], inner[read_group(inner, skip_ws(inner, 0))[1]:]
        rows = [r for r in (re.sub(r'\\hline', '', x).strip() for x in re.split(r'\\\\', inner)) if r]
        head = [re.sub(r'\\thd\b', '', c).strip() for c in rows[0].split('&')][1:]
        body = [[c.strip() for c in r.split('&')[1:]] for r in rows[1:]]
        pre = rest[:m.start()]
        pre = re.sub(r'\\noindent\\hspace\*\{[^{}]*\}\{\\tabon\\renewcommand\{\\arraystretch\}\{[^{}]*\}\s*$', '', pre)
        res['pre'] = re.sub(r'\\noindent\\hspace\*\{[^{}]*\}\s*$', '', pre.strip())
        res['tab'] = {'head': head, 'rows': body}
        return res
    # 四幅小圖選項（minipage 內 A/B/C/D 標籤）：第一個帶 A 標籤的 minipage 起當作選項圖
    m = re.search(r'(\\par)?\\noindent\\hspace\*\{[^{}]*\}\\begin\{minipage\}[^\n]*?\\textbf\{\\sffamily A\}', rest)
    if m:
        res['pre'] = rest[:m.start()]
        res['optfig'] = re.sub(r'^\\par', '', rest[m.start():]).strip()
        return res
    res['pre'] = rest
    return res


# 不含 tikz、但會排版成方框／表格的巨集（例如糾正視覺缺陷的「一句話」填寫框 \\sframe）
EXTRA_FIG = {'sframe'}


def clean_mark(m):
    """分數欄：去掉排版用的 \\rule[..]{..}{..}、\\phantom{..}、\\newline。"""
    m = re.sub(r'\\rule(\[[^\]]*\])?\{[^}]*\}\{[^}]*\}', '', m)
    m = re.sub(r'\\phantom\{[^}]*\}', '', m)
    m = m.replace('\\newline', ' ')
    # \makecell[t]{1M\\ 1A}、\par、\\（c4 加）
    m = re.sub(r'\\makecell(\[[^\]]*\])?\{((?:[^{}]|\{[^{}]*\})*)\}', lambda x: x.group(2), m)
    m = re.sub(r'\\par\b|\\\\', ' ', m)
    return re.sub(r'\s+', ' ', m).strip()


def fig_macros_of(srcdir, pre):
    """localdefs.tex／figs.tex／導言內定義、內容會畫圖（tikz）的巨集，當作圖。"""
    names = set()
    srcs = [pre]
    defs = {}
    for fn in ['localdefs.tex', 'figs.tex', 'swdefs.tex', os.path.join('figs', 'defs.tex')]:
        p = os.path.join(srcdir, fn)
        if os.path.exists(p):
            srcs.append(strip_comments(open(p, encoding='utf-8').read()))
    for t in srcs:
        for m in re.finditer(r'\\(?:newcommand|renewcommand|def)\s*\{?\\([A-Za-z]+)\}?', t):
            nm = m.group(1)
            # 取定義主體（大約）
            body = t[m.end(): m.end() + 3000]
            nxt = re.search(r'\n\s*\\(?:newcommand|renewcommand|def)\s*\{?\\[A-Za-z]+', body)
            body = body[:nxt.start()] if nxt else body
            if nm.startswith('fig') or 'tikzpicture' in body or '\\tikz' in body or '\\begin{tabular}' in body or nm in EXTRA_FIG:
                names.add(nm)
            defs[nm] = body
    # 用其他圖巨集定義的巨集（例如 \uvastUblank → \uvastU）亦當作圖
    for _ in range(2):
        for nm, body in defs.items():
            if nm not in names and any(re.search(r'\\' + f + r'(?![A-Za-z])', body) for f in names):
                names.add(nm)
    drop = {'bigar', 'fnum', 'footR', 'footL', 'yy', 'i', 'stepbadge', 'final', 'fin', 'cross', 'why', 'mk', 'mks', 'fillin', 'blank',
            'qf', 'stagehead', 'cmark', 'xmark', 'up', 'dn', 'thd', 'hl', 'tick', 'arraystretch', 'tabcolsep'}
    return sorted(n for n in names if n not in drop and len(n) > 1)


def parse_one(tex):
    pre, body = body_of(tex)
    # 切部分
    ia = body.find('\\secA'); ib = body.find('\\secB'); ians = body.find('\\secAns')
    head = body[:ia]
    A = body[ia + 5: ib if ib > 0 else ians]
    B = body[ib + 5: ians] if ib > 0 else ''
    ANS = body[ians + 7:]
    # 技巧卡標題
    title = ''
    m = re.search(r'\\sectiontitle(?![A-Za-z])', head)
    if m:
        title = read_args(head, m.end(), 2, opt=False)[1][1]
        # \LL{中}{英}：標題取英文（parse 英文版時用）
        title = re.sub(r'\\LL\{([^{}]*)\}\{([^{}]*)\}', r'\2', title)
    skill = ''
    r = find_env(head, 'skillcard')
    if r:
        sk = head[r[2]:r[3]]
        _, a, j = read_args(sk, 0, 1)
        skill = sk[j:]
        skilltitle = a[0]
    else:
        skilltitle = ''
    # MC
    mcs = []
    pat = re.compile(r'(?<![A-Za-z@])\\(' + '|'.join(list(MC_MACROS) + ['ppq']) + r')(?![A-Za-z@])')
    hits = list(pat.finditer(A))
    for hi, mm in enumerate(hits):
        if mm.group(1) == 'ppq':
            nxt = hits[hi + 1].start() if hi + 1 < len(hits) else len(A)
            r = parse_ppq(A[mm.end():nxt])
            cf = re.findall(r'\\modelled\{([^}]*)\}', r['stem'])
            r['cf'] = cf[0] if cf else ''
            mcs.append(r)
            continue
        if mm.group(1) == 'mcz':
            # 表列選項：\mcz{題幹}{欄一}{欄二}{\textbf{A} & .. & ..\\ ...}
            _, args, _ = read_args(A, mm.end(), 4, opt=False)
            rows = [r for r in re.split(r'\\\\', args[3]) if r.strip()]
            rows = [[c.strip() for c in r.split('&')[1:]] for r in rows]
            cf = re.findall(r'\\modelled\{([^}]*)\}', args[0])
            mcs.append({'stem': args[0], 'fig': None, 'opts': None, 'tab': {'head': [args[1], args[2]], 'rows': rows},
                        'cf': cf[0] if cf else ''})
            continue
        n, figi = MC_MACROS[mm.group(1)]
        _, args, _ = read_args(A, mm.end(), n, opt=False)
        if figi:
            stem, fig, opts = args[0], args[1], args[2:6]
        else:
            stem, fig, opts = args[0], None, args[1:5]
        cf = re.findall(r'\\modelled\{([^}]*)\}', stem)
        d = {'stem': stem, 'fig': fig, 'opts': opts, 'cf': cf[0] if cf else ''}
        if mm.group(1) in OPTFIG_MACROS:
            d['opts'] = None
            d['optfig'] = OPT_GRID % tuple(opts)
        mcs.append(d)
    # 結構題
    lqs = []
    chunks = re.split(r'\\lqq(?![A-Za-z@])', B)[1:]
    for ch in chunks:
        ch = re.sub(r'\\(begin|end)\{lqblock\}', '', ch)   # C4-8 整題不斷頁的環境（c4 加）
        # 外層包題的 minipage：刪去第一個「不配對」的 \end{minipage} 之後的內容；題內並排圖的 minipage 保留（c4 改）
        dep = 0
        for mm in re.finditer(r'\\(begin|end)\{minipage\}', ch):
            if mm.group(1) == 'begin':
                dep += 1
            elif dep == 0:
                ch = ch[:mm.start()]
                break
            else:
                dep -= 1
        ch = re.sub(r'\\begin\{minipage\}\{[^}]*\}', '', ch)
        ch = ch.replace('{}', '', 1) if ch.startswith('{}') else ch
        parts = []
        hits = list(macro_re('qpart').finditer(ch))
        stem = ch[:hits[0].start()] if hits else ch
        for k, h in enumerate(hits):
            _, args, end = read_args(ch, h.end(), 3, opt=False)
            nxt = hits[k + 1].start() if k + 1 < len(hits) else len(ch)
            tail = ch[end:nxt]
            lines = sum(int(x) for x in re.findall(r'\\alines\{(\d+)\}', tail))
            parts.append({'label': args[0].strip(), 'text': args[1], 'marks': int(re.sub(r'\D', '', args[2]) or 0),
                          'tail': re.sub(r'\\alines\{\d+\}', '', tail), 'lines': lines})
        cf = re.findall(r'\\modelled\{([^}]*)\}', ch)
        lqs.append({'stem': stem, 'parts': parts, 'cf': cf[0] if cf else ''})
    # 答案
    key = {}
    mk = re.search(r'\\mckey', ANS)
    if mk:
        _, a, _ = read_args(ANS, mk.end(), 2, opt=False)
        nums = [x.strip() for x in a[0].split('&')]
        ans = [x.strip() for x in a[1].split('&')]
        key = dict(zip(nums, ans))
    why = {}
    for mm in macro_re('mcwhy').finditer(ANS):
        _, a, _ = read_args(ANS, mm.end(), 3, opt=False)
        why[a[0].strip()] = (a[1].strip(), a[2])
    schemes = {}
    i = 0
    while True:
        r = find_env(ANS, 'scheme', i)
        if not r:
            break
        inner = ANS[r[2]:r[3]]
        _, a, j = read_args(inner, 0, 1, opt=False)
        num = a[0].strip()
        rows = []
        for mm in macro_re('msr').finditer(inner):
            _, aa, _ = read_args(inner, mm.end(), 3, opt=False)
            rows.append({'label': aa[0].strip(), 'sol': aa[1], 'mark': aa[2]})
        # scheme 之後、下一個 scheme 之前的圖（答案圖）
        nxt = ANS.find('\\begin{scheme}', r[1])
        after = ANS[r[1]: nxt if nxt > 0 else len(ANS)]
        afig = [v for k, v, c in split_blocks(after) if k == 'f']
        schemes[num] = {'rows': rows, 'figs': afig}
        i = r[1]
    return {'pre': pre, 'title': title, 'skilltitle': skilltitle, 'skill': skill, 'mcs': mcs, 'lqs': lqs,
            'key': key, 'why': why, 'schemes': schemes}


class Builder:
    """收集文字及圖，最後一次過轉換。"""
    def __init__(self, figr, srcdir, pre, figmacros):
        self.tb = TextBatch()
        self.figr = figr
        self.srcdir = srcdir
        self.pre = pre
        self.figmacros = figmacros
        self.pending = []  # (holder, key, kind, ref)

    def blocks(self, tex, lang):
        """回傳佔位 block 清單（之後 resolve）。"""
        out = []
        for k, v, cap in split_blocks(tex, self.figmacros):
            if k == 'f':
                key = self.figr.add(self.pre, self.srcdir, v, 'fig' if self._is_pure_fig(v) else 'block', 160)
                out.append({'t': 'fig', 'key': key, 'cap': cap})
            else:
                c = clean_text(v, lang)
                if c.strip():
                    out.append({'t': 'h', 'ref': self.tb.add(c)})
        return out

    def inline(self, tex, lang):
        return {'ref': self.tb.add(clean_text(tex, lang))}

    @staticmethod
    def _is_pure_fig(v):
        v = v.strip()
        return v.startswith('\\begin{tikzpicture}') and v.endswith('\\end{tikzpicture}')

    def resolve(self, obj, figs, html):
        if isinstance(obj, list):
            res = [self.resolve(x, figs, html) for x in obj]
            return [x for x in res if x is not None]
        if isinstance(obj, dict):
            if obj.get('t') == 'fig' and 'key' in obj:
                f = figs.get(obj['key'])
                if not f:
                    return {'t': 'h', 'html': '<p>[圖未能轉換]</p>'}
                r = {'t': 'fig', 'src': 'fig/%s.svg' % obj['key'], 'w': f['w'], 'h': f['h']}
                if obj.get('cap'):
                    r['cap'] = obj['cap']
                if obj.get('optfig'):
                    r['optfig'] = True   # 這幅圖就是 A–D 四個選項（c4 加）
                return r
            if obj.get('t') == 'opttab':
                un = lambda r: re.sub(r'^<p>(.*)</p>$', r'\1', html[r['ref']].strip(), flags=re.S)
                h = '<table class="opttab"><tr><th></th>' + ''.join('<th>%s</th>' % un(c) for c in obj['head']) + '</tr>'
                for k, r in enumerate(obj['rows']):
                    h += '<tr><td><b>%s</b></td>' % 'ABCD'[k] + ''.join('<td>%s</td>' % un(c) for c in r) + '</tr>'
                return {'t': 'h', 'html': h + '</table>', 'opttab': True}
            if obj.get('t') == 'h' and 'ref' in obj:
                h = html[obj['ref']]
                return None if is_blank_html(h) else {'t': 'h', 'html': h}
            if set(obj.keys()) == {'ref'}:
                return html[obj['ref']]
            return {k: self.resolve(v, figs, html) for k, v in obj.items()}
        return obj


def load_tex(path):
    """讀 .tex，並把 \\begin{document} 之後 \\input 的同資料夾檔（body.tex、gen_body_zh.tex 等）直接展開（c4 加）。"""
    t = open(path, encoding='utf-8').read()
    d = os.path.dirname(path)
    k = t.find('\\begin{document}')
    if k < 0:
        return t
    def rep(m):
        for c in (m.group(1), m.group(1) + '.tex'):
            p = os.path.join(d, c)
            if os.path.isfile(p):
                return strip_comments(open(p, encoding='utf-8').read())
        return m.group(0)
    b = t[k:]
    for _ in range(3):
        b = re.sub(r'\\input\{([^}]*)\}', rep, b)
    return t[:k] + b


def convert(srcdir, zh_path, en_path, figdir, meta):
    """meta: ch, setId, setTitle(zh/en)。回傳題目清單。"""
    tz = load_tex(zh_path)
    te = load_tex(en_path) if en_path and os.path.exists(en_path) else None
    Z = parse_one(tz)
    E = parse_one(te) if te else None
    figr = FigRenderer(figdir, meta['setId'])
    figmac = fig_macros_of(srcdir, Z['pre'])
    bz = Builder(figr, srcdir, Z['pre'], figmac)
    be = Builder(figr, srcdir, E['pre'], figmac) if E else None
    assert not E or (len(Z['mcs']) == len(E['mcs']) and len(Z['lqs']) == len(E['lqs'])), 'zh/en 題數不同'
    qs = []
    n = 0
    def both(fn):
        return {'zh': fn(bz, Z, 'zh'), 'en': fn(be, E, 'en') if E else None}
    for i in range(len(Z['mcs'])):
        n += 1
        num = str(n)
        def stem(b, D, lang, i=i):
            mc = D['mcs'][i]
            bl = b.blocks(mc['stem'], lang)
            if mc.get('pre', '').strip():
                pre = mc['pre'].strip()
                if '\\begin{minipage}' in pre:   # 幾幅並排的圖（連圖號）：整段當一幅圖
                    bl += [{'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, pre, 'block', 160)}]
                else:
                    bl += b.blocks(pre, lang)
            if mc['fig']:
                bl += [{'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, mc['fig'])}]
            if mc.get('optfig'):
                bl += [{'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, mc['optfig'], 'block', 170), 'optfig': True}]
            if mc.get('tab'):
                bl += [{'t': 'opttab', 'head': [b.inline(c, lang) for c in mc['tab']['head']],
                        'rows': [[b.inline(c, lang) for c in r] for r in mc['tab']['rows']]}]
            return bl
        q = {'id': '%s-Q%02d' % (meta['setId'], n), 'kind': 'MC', 'marks': 1, 'cf': Z['mcs'][i]['cf'],
             'body': both(stem),
             'options': both(lambda b, D, lang, i=i: [b.inline(o, lang) for o in D['mcs'][i]['opts']] if D['mcs'][i]['opts'] else None),
             'answer': Z['key'].get(num, Z['why'].get(num, ('',))[0]),
             'ans': both(lambda b, D, lang, num=num: b.blocks(D['why'].get(num, ('', ''))[1], lang))}
        qs.append(q)
    for i in range(len(Z['lqs'])):
        n += 1
        num = str(n)
        Lz = Z['lqs'][i]
        def stem(b, D, lang, i=i):
            return b.blocks(D['lqs'][i]['stem'], lang)
        parts = []
        for k, p in enumerate(Lz['parts']):
            parts.append({'label': p['label'], 'marks': p['marks'], 'lines': p['lines'],
                          'body': both(lambda b, D, lang, i=i, k=k: b.blocks(D['lqs'][i]['parts'][k]['text'] + '\n\n' + D['lqs'][i]['parts'][k]['tail'], lang))})
        def ms(b, D, lang, num=num):
            sc = D['schemes'].get(num, {'rows': [], 'figs': []})
            rows = [{'label': r['label'], 'sol': b.inline(r['sol'].replace('\\newline', '\\\\'), lang),
                     'mark': clean_mark(r['mark'].replace('\\mbox{}', ''))} for r in sc['rows']]
            figs = [{'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, f)} for f in sc['figs']]
            return {'rows': rows, 'figs': figs}
        q = {'id': '%s-Q%02d' % (meta['setId'], n), 'kind': 'SQ', 'marks': sum(p['marks'] for p in Lz['parts']),
             'cf': Lz['cf'], 'body': both(stem), 'parts': parts, 'ms': both(ms)}
        qs.append(q)
    # 技巧卡（整張渲染成圖，放在練習卷開頭可選用）
    card = None
    sk = find_env(strip_comments(body_of(tz)[1]), 'skillcard')
    # 轉換
    figs = figr.render()
    hz = bz.tb.run()
    he = be.tb.run() if be else []
    out = []
    for q in qs:
        r = dict(q)
        for f in ['body', 'options', 'ans', 'ms']:
            if f in q:
                r[f] = {'zh': bz.resolve(q[f]['zh'], figs, hz), 'en': be.resolve(q[f]['en'], figs, he) if be else None}
        if 'parts' in q:
            r['parts'] = []
            for p in q['parts']:
                pp = dict(p)
                pp['body'] = {'zh': bz.resolve(p['body']['zh'], figs, hz), 'en': be.resolve(p['body']['en'], figs, he) if be else None}
                r['parts'].append(pp)
        r.update({'src': 'pp', 'ch': meta['ch'], 'set': meta['setId'], 'setTitle': meta['setTitle']})
        out.append(r)
    return out


if __name__ == '__main__':
    import glob
    root, figdir, outjson, ch = sys.argv[1:5]
    allq = []
    sets = []
    for d in sorted(map(os.path.realpath, glob.glob(os.path.join(root, ch + "-*")))):
        base = os.path.basename(d)
        code, name = base.split('_', 1)
        zh = glob.glob(os.path.join(d, 'PP_*_zh.tex'))[0]
        en = (glob.glob(os.path.join(d, 'PP_*_en.tex')) or [None])[0]
        ent = parse_one(load_tex(en))['title'] if en else ''
        # 標題內簡單數學（如 $\theta$–$t$）轉純文字
        _GK = {'theta': 'θ', 'Delta': 'Δ', 'lambda': 'λ', 'alpha': 'α', 'beta': 'β', 'omega': 'ω', 'mu': 'μ', 'rho': 'ρ'}
        ent = re.sub(r'\$([^$]*)\$', lambda m: re.sub(r'\\([A-Za-z]+)', lambda g: _GK.get(g.group(1), g.group(0)), m.group(1)), ent)
        meta = {'ch': ch, 'setId': 'PP-' + code, 'setTitle': {'zh': name, 'en': ent}}
        print('==', base, flush=True)
        qs = convert(d, zh, en, figdir, meta)
        print('   %d 題' % len(qs))
        allq += qs
        sets.append({'id': meta['setId'], 'src': 'pp', 'ch': ch, 'title': meta['setTitle'], 'n': len(qs)})
    json.dump({'sets': sets, 'questions': allq}, open(outjson, 'w'), ensure_ascii=False)
