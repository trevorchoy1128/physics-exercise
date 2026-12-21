"""考試技巧專項操練（C24_光柵亮點數目_zh.tex 等）及運算練習（雙縫干涉_運算練習_zh.tex 等）→ 統一題目資料。

兩者都用 steps 環境逐題 \\item，答案用 \\ansline{題號}{內容}。
細項標題：\\stagehead{n}{標題}{範圍} 或 \\begin{exbox}{色}{淺色}{標題}{範圍}{key}。
"""
import os, re, json, sys, glob
from texutil import body_of, read_args, read_group, find_env, env_spans, macro_re, strip_comments, skip_ws
from conv_common import TextBatch, clean_text, split_blocks, is_blank_html
from figrender import FigRenderer
from conv_pp import Builder, fig_macros_of

COMPLEX = re.compile(r'\\begin\{(calc|tikzpicture|tabular)\}|\\(final|fin|stepbadge|cross|tikz|wcalc|mk|mks)(?![A-Za-z])')


def inline_inputs(body, srcdir):
    def rep(m):
        name = m.group(1)
        for cand in (name, name + '.tex'):
            p = os.path.join(srcdir, cand)
            if os.path.isfile(p):
                return strip_comments(open(p, encoding='utf-8').read())
        return m.group(0)
    for _ in range(3):
        body = re.sub(r'\\input\{([^}]*)\}', rep, body)
    return body


def local_defs(srcdir):
    p = os.path.join(srcdir, 'localdefs.tex')
    return strip_comments(open(p, encoding='utf-8').read()) if os.path.exists(p) else ''


def stage_marks(body):
    """回傳 [(位置, 標題, 標題結束位置, 原標題 TeX)]。"""
    out = []
    for m in macro_re('stagehead').finditer(body):
        _, a, e = read_args(body, m.end(), 3, opt=False)
        out.append((m.start(), plain(a[1]), e, a[1]))
    for r in env_spans(body, 'exbox'):
        st = r[0] + len('\\begin{exbox}')
        try:
            _, a, e = read_args(body, st, 5, opt=False)
            out.append((r[0], plain(a[2]), e, a[2]))
        except Exception:
            pass
    return sorted(out)


QW = re.compile(r'求|畫|寫出|找出|計算|判斷|？|\?|多少|哪|是否|填|指出|說明|解釋|比較|估計|讀出|標出|對不對|是\s*$|為\s*$|\b(?:Find|Calculate|What|Draw|State|Which|How|Write|Determine|Explain|Mark|Fill|Estimate|Read|Is|Does|Do|Point out|Correct|Use|Locate|Construct|Complete|Show|Sketch|Identify|Measure|Give|Name|Mark)\b|\bis\s*$|\bare\s*$')
PART_PREFIX = re.compile(r'^\s*[甲乙丙丁戊己庚辛]部\s*(（續）|\(cont\.?\))?\s*|^\s*Part\s+[A-H]\s*(\(cont(inued)?\.?\))?\s*[:：]?\s*', re.I)


def lead_of(seg):
    seg = re.sub(r'\\setcounter\{[^}]*\}\{[^}]*\}', '', seg)
    return seg.strip()


GREEK = {'Delta': 'Δ', 'lambda': 'λ', 'theta': 'θ', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'mu': 'μ', 'omega': 'ω', 'Omega': 'Ω', 'pi': 'π', 'propto': '∝', 'times': '×', 'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'rho': 'ρ', 'phi': 'φ', 'circ': '°'}


def plain(t):
    t = re.sub(r'\\mins\{[^{}]*\}', '', t)
    t = re.sub(r'\\(?:dfrac|frac)\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', t)
    t = re.sub(r'\\([A-Za-z]+)', lambda m: GREEK.get(m.group(1), ''), t)
    return re.sub(r'\s*\$\s*', ' ', re.sub(r'[{}^_]', '', t)).replace('~', ' ').replace('Δ y', 'Δy').strip()


def parse(tex, srcdir):
    pre, body = body_of(tex)
    body = inline_inputs(body, srcdir)
    # 行內小符號圖（C19 \symo、\symx）改用文字符號，免得變成獨立的圖
    body = re.sub(r'\\symo\{\}', '○', body)
    body = re.sub(r'\\symx\{\}', '✕', body)
    title = ''
    m = re.search(r'\\sectiontitle\{[^}]*\}\{([^}]*)\}', body)
    if m:
        title = m.group(1)
    # 答案開始位置
    a0 = [x for x in [body.find('\\ansline'), body.find('\\begin{ansbox}'), body.find('\\anssection')] if x >= 0]
    ans_start = min(a0) if a0 else len(body)
    qpart, apart = body[:ans_start], body[ans_start:]
    stages = stage_marks(qpart)
    items = []
    cnt = 0
    # 每個細項的「題目要求」：標題（去掉 甲部 等）＋說明；（續）沿用上一個
    leads = {}
    last = ('', '')
    for k, (pos, t, e, raw) in enumerate(stages):
        nxt_steps = qpart.find('\\begin{steps}', e)
        nxt_stage = stages[k + 1][0] if k + 1 < len(stages) else len(qpart)
        seg = qpart[e:nxt_steps] if 0 <= nxt_steps < nxt_stage else ''
        task = PART_PREFIX.sub('', raw).strip()
        lead = lead_of(seg)
        if re.search(r'（續）|\(cont', raw) and not lead:
            task, lead = last
        last = (task, lead)
        leads[pos] = (task, lead)
    for r in env_spans(qpart, 'steps'):
        inner = qpart[r[2]:r[3]]
        sc = re.match(r'\s*\\setcounter\{stepsi\}\{(\d+)\}', inner)
        if sc:
            cnt = int(sc.group(1))
        st = ''
        ld = ('', '')
        for pos, t, e, raw in stages:
            if pos < r[0]:
                st = t
                ld = leads[pos]
        # 頂層 \item 分割（不理巢狀 list 內的 \item）
        pieces = []
        depth = 0
        last = None
        for mm in re.finditer(r'\\begin\{(itemize|enumerate|list|steps|qlist)\}|\\end\{(itemize|enumerate|list|steps|qlist)\}|\\item(?![A-Za-z])', inner):
            g = mm.group(0)
            if g.startswith('\\begin'):
                depth += 1
            elif g.startswith('\\end'):
                depth -= 1
            elif depth == 0:
                if last is not None:
                    pieces.append(inner[last:mm.start()])
                last = mm.end()
        if last is not None:
            pieces.append(inner[last:])
        for pc in pieces:
            # 分題清單 qlist → enumerate (a)(b)(c)
            pc = pc.replace('\\begin{qlist}', '\\begin{enumerate}[(a)]').replace('\\end{qlist}', '\\end{enumerate}')
            lines = sum(int(x) for x in re.findall(r'\\answerlines\{(\d+)\}', pc))
            opts = None
            mo = macro_re('mcopt').search(pc)
            if mo:
                _, a, end = read_args(pc, mo.end(), 4, opt=False)
                opts = a
                pc = pc[:mo.start()] + pc[end:]
            cnt += 1
            items.append({'num': str(cnt), 'text': pc, 'lines': lines, 'stage': st, 'opts': opts, 'pos': r[0], 'lead': ld})
    # 沒有 steps 的 exbox（例如整個表格作答）：整個方框當作一題
    for r in env_spans(qpart, 'exbox'):
        inner = qpart[r[2]:r[3]]
        if '\\begin{steps}' in inner:
            continue
        _, a, j = read_args(inner, 0, 5, opt=False)
        items.append({'num': 'box:' + a[4], 'text': inner[j:], 'lines': 0, 'stage': plain(a[2]), 'opts': None, 'pos': r[0], 'range': a[3], 'lead': ('', '')})
    # 格子式題目（C3 透鏡作圖）：\qcell{題號}{文字}{圖}，或手寫 minipage「{\sffamily\bfseries 19.}\hspace{1.5mm}\parbox[t]{..}{文字}」
    def stage_at(pos):
        st, ld = '', ('', '')
        for p0, t, e, raw in stages:
            if p0 < pos:
                st, ld = t, leads[p0]
        return st, ld
    # \qcell 的定義：若把 #3 包在 \osc{#3} 內（示波器格），或在 #2 後加固定要求文字，照樣還原
    qdef = ''
    for src in [pre, local_defs(srcdir)]:
        mq = re.search(r'\\newcommand\\qcell\[3\]\{(.*)', src)
        if mq:
            qdef = mq.group(1).split('\n')[0]
    q_osc = re.search(r'(\\setlength\\oscu\{[^}]*\})?\\osc\{#3\}', qdef)
    q_tail = re.search(r'\{#2\\par\s*([^{}#]*)\}', qdef)
    for mm in macro_re('qcell').finditer(qpart):
        _, a, _ = read_args(qpart, mm.end(), 3, opt=False)
        st, ld = stage_at(mm.start())
        a = list(a)
        if q_osc:
            a[2] = '\\osc{' + a[2] + '}'
        if q_tail and q_tail.group(1).strip():
            a[1] = a[1] + '\\par ' + q_tail.group(1).strip()
        txt = a[1] + '\n\n' + a[2]
        items.append(cell_item(a[0].strip(), txt, st, mm.start(), ld))
    for mm in re.finditer(r'\{\\sffamily\\bfseries\s*(\d+)\.\}\\hspace\{1\.5mm\}\\parbox\[t\]\{[^{}]*\{?[^{}]*\}?[^{}]*\}', qpart):
        txt, _ = read_group(qpart, skip_ws(qpart, mm.end()))
        st, ld = stage_at(mm.start())
        items.append(cell_item(mm.group(1), txt, st, mm.start(), ld))
    # 只有題號及圖的格（C27 由位移圖畫氣壓圖）：「{\sffamily\bfseries 11.}\par\centering <圖>\end{minipage}」，要求寫在細項說明
    for mm in re.finditer(r'\{\\sffamily\\bfseries\s*(\d+)\.\}\\par\\centering\s*', qpart):
        e = qpart.find('\\end{minipage}', mm.end())
        if e < 0:
            continue
        st, ld = stage_at(mm.start())
        items.append(cell_item(mm.group(1), qpart[mm.end():e], st, mm.start(), ld))
    if any(it.get('cell') for it in items):
        items.sort(key=lambda x: (int(x['num']) if x['num'].isdigit() else 10 ** 6, x['pos']))
    else:
        items.sort(key=lambda x: x['pos'])
    for it in items:
        if not it['opts']:
            t2, op = inline_opts(it['text'])
            if op:
                it['text'], it['opts'] = t2, op
    answers = {}
    for r in env_spans(apart, 'ansbox'):
        inner = apart[r[2]:r[3]]
        try:
            _, a, j = read_args(inner, 0, 4, opt=False)
        except Exception:
            continue
        if '\\ansline' not in inner:
            answers['box:' + a[3]] = inner[j:]
    for mm in macro_re('ansline').finditer(apart):
        _, a, _ = read_args(apart, mm.end(), 2, opt=False)
        answers.setdefault(a[0].strip(), a[1])
    # \acell 的定義若把 #2 包在 \osc{#2} 內（C26 示波器格），答案圖照樣包好
    adef = ''
    for src in [pre, local_defs(srcdir)]:
        ma = re.search(r'\\newcommand\\acell\[3\]\{(.*)', src)
        if ma:
            adef = ma.group(1).split('\n')[0]
    a_osc = re.search(r'(\\setlength\\oscu\{[^}]*\})?\\osc\{#2\}', adef)
    awrap = (lambda f: '\\osc{' + f + '}') if a_osc else None
    cell_answers(apart, answers, awrap)
    return {'pre': pre, 'title': title, 'items': items, 'answers': answers}


def cell_item(num, txt, st, pos, ld):
    lines = sum(int(x) for x in re.findall(r'\\answerlines\{(\d+)\}', txt))
    return {'num': num, 'text': txt, 'lines': lines, 'stage': st, 'opts': None, 'pos': pos, 'lead': ld, 'cell': True}


OPT_MARK = re.compile(r'\\textbf\{\\sffamily\s*([ABCD])\}\\?\s*')


def inline_opts(txt):
    """題幹內直接寫的 A–D 選項（\\mcsq 之後 \\textbf{\\sffamily A}\\ ...）→ (餘下文字, [4 個選項])。"""
    if '\\mcsq' not in txt:
        return txt, None
    ms = list(OPT_MARK.finditer(txt))
    if [m.group(1) for m in ms] != list('ABCD'):
        return txt, None
    start = ms[0].start()
    # 選項外圍的 {\\small ...}
    pre = re.search(r'\{\\small\s*$', txt[:start])
    wrapped = bool(pre)
    if wrapped:
        start = pre.start()
    opts = []
    for k in range(3):
        o = txt[ms[k].end():ms[k + 1].start()]
        opts.append(re.sub(r'(\\qquad|\\quad|\\par|\s)+$', '', o).strip())
    # D：到未配對的 } 或頂層 \\par 為止
    j = ms[3].end(); depth = 0; end = len(txt)
    while j < len(txt):
        c = txt[j]
        if c == '\\':
            if txt.startswith('\\par', j) and depth == 0 and not wrapped:
                end = j; break
            j += 2; continue
        if c == '{':
            depth += 1
        elif c == '}':
            if depth == 0:
                end = j; break
            depth -= 1
        j += 1
    opts.append(txt[ms[3].end():end].strip())
    stop = end + 1 if (wrapped and end < len(txt)) else end
    rest = txt[:start].replace('\\mcsq', '') + txt[stop:]
    rest = re.sub(r'(\\par\s*\\vspace\{[^}]*\}\s*)+$', '', rest.rstrip())
    return rest, opts


def cell_answers(apart, answers, awrap=None):
    """\\acell{題號}{圖}{說明}；ansbox 內的表格（首欄是題號）；acell 之後的共用說明或「19. …」。"""
    for r in env_spans(apart, 'ansbox'):
        inner = apart[r[2]:r[3]]
        cells = []
        last = 0
        for mm in macro_re('acell').finditer(inner):
            _, a, e = read_args(inner, mm.end(), 3, opt=False)
            cells.append(a[0].strip())
            fig = a[1].strip()
            cap = a[2].strip()
            prev = answers.get(a[0].strip())
            if awrap:
                fig = awrap(fig)
            parts = [('f', fig)] + ([('t', cap)] if cap else [])
            if prev:
                parts.append(('t', prev) if isinstance(prev, str) else prev)
            answers[a[0].strip()] = parts
            last = e
        # 手寫答案格：\begin{minipage}..{\sffamily\bfseries\small 11}\par <圖>\end{minipage}（C27）
        for mm in re.finditer(r'\{\\sffamily\\bfseries\\small\s*(\d+)\}\\par\s*', inner):
            e = inner.find('\\end{minipage}', mm.end())
            if e < 0 or mm.group(1) in answers:
                continue
            cells.append(mm.group(1))
            answers[mm.group(1)] = [('f', inner[mm.end():e].strip())]
            last = max(last, e)
        if not cells:
            continue
        tail = inner[last:]
        # 去掉 ansline（已另外處理）
        tail = re.sub(r'\\ansline\{[^{}]*\}\{(?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*\}', '', tail)
        # 表格：首欄題號
        tb = find_env(tail, 'tabular')
        if tb:
            tab = tail[tb[2]:tb[3]]
            _, _, j = read_args(tab, 0, 1, opt=False)
            rows = [x.strip() for x in re.split(r'\\\\(?:\\hline)?', tab[j:]) if x.strip()]
            head = [re.sub(r'\\(thd|sffamily|bfseries|hline)\b', '', c).strip() for c in rows[0].split('&')]
            for row in rows[1:]:
                cs = [c.strip() for c in row.split('&')]
                if cs and cs[0].isdigit() and cs[0] in answers:
                    txt = '；'.join('%s：%s' % (h, v) for h, v in zip(head[1:], cs[1:]))
                    answers[cs[0]] = list(answers[cs[0]]) + [('t', txt)]
            # 表格前後的包裝 {\\centering ... \\par}：整段去掉表格
            tail = tail[:tb[0]] + tail[tb[1]:]
        tail = re.sub(r'\\(par|noindent|hspace\{[^}]*\}|vspace\{[^}]*\}|centering|tabon|taboff|small|footnotesize|color\{[^}]*\}|renewcommand\{\\arraystretch\}\{[^}]*\}|setlength\\tabcolsep\{[^}]*\})', ' ', tail)
        plain_tail = re.sub(r'[{}\s]', '', tail)
        if not plain_tail:
            continue
        nums = list(re.finditer(r'(?:^|\s|\{)(\d+)\.\s', tail))
        if nums and all(m.group(1) not in cells or True for m in nums) and nums[0].group(1).isdigit():
            for k, m in enumerate(nums):
                seg = tail[m.end(): nums[k + 1].start() if k + 1 < len(nums) else len(tail)].strip().strip('{}').strip()
                answers.setdefault(m.group(1), seg)
        else:
            note = re.sub(r'^[\s{}]+|[\s{}]+$', '', tail)
            for c in cells:
                answers[c] = list(answers[c]) + [('t', note)]


def with_lead(it):
    txt = it['text']
    probe = plain(re.sub(r'\\(answerlines|vspace|par|fillin|fracbox)\b(\{[^}]*\}|\[[^\]]*\])*', ' ', txt))
    if it.get('opts') or it.get('rewritten') or QW.search(probe):
        return txt
    task, lead = it.get('lead') or ('', '')
    head = ''
    if task and not re.fullmatch(r'\s*(多項選擇|Multiple[- ]choice.*)\s*', task, re.I):
        head += '\\textbf{' + task.rstrip('。.') + ('：' if re.search(r'[\u4e00-\u9fff]', task) else ': ') + '}'
    if lead:
        lead = re.sub(r'（第\s*\d+\s*題[^）]*）|\((?:Q|Question)\s*\d+[^)]*\)', '', lead)
        head += '{' + lead + '}'
    return (head + '\n\n' + txt) if head else txt


def load_rewrites(ch):
    import importlib.util
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rewrite', ch + '.py')
    if not os.path.exists(p):
        return {}
    spec = importlib.util.spec_from_file_location('rw_' + ch, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.R


def apply_rewrites(D, lang, sid, R):
    """把只列符號的題目換成老師核准的完整題目（rewrite/<章>.py）。"""
    if not D:
        return
    for i, it in enumerate(D['items']):
        r = R.get('%s-Q%02d' % (sid, i + 1))
        if not r:
            continue
        lines = ''.join('\\answerlines{%s}' % x for x in re.findall(r'\\answerlines\{(\d+)\}', it['text']))
        if r.get('keepbody'):
            body = it['text']
            if r.get('strip'):
                body = re.sub(r['strip'], '', body, count=1)
            it['text'] = r[lang + '_pre'] + '\n\n' + body
        elif r.get(lang):
            it['text'] = r[lang] + lines
        it['rewritten'] = True


def load_extra(ch):
    import importlib.util
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'extra', ch + '.py')
    if not os.path.exists(p):
        return {}
    spec = importlib.util.spec_from_file_location('ex_' + ch, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.EXTRA


def add_extra(D, lang, items):
    """新增題（extra/<章>.py）：加在練習最後，答案用 'x1'、'x2'… 作題號。"""
    if not D:
        return
    for k, x in enumerate(items, 1):
        num = 'x%d' % k
        D['items'].append({'num': num, 'text': x.get(lang) or x['zh'], 'lines': x.get('lines', 4),
                           'stage': x['stage'][lang] if lang in x['stage'] else x['stage']['zh'], 'opts': None,
                           'pos': 10 ** 9 + k, 'lead': ('', ''), 'rewritten': True, 'extra': True})
        D['answers'][num] = x.get('ans_' + lang) or x['ans_zh']


def convert(srcdir, zh, en, figdir, meta):
    Z = parse(open(zh, encoding='utf-8').read(), srcdir)
    E = parse(open(en, encoding='utf-8').read(), srcdir) if en else None
    if E and len(E['items']) != len(Z['items']):
        print('   !! 中英題數不同', len(Z['items']), len(E['items']), '→ 不用英文版')
        E = None
    R = load_rewrites(meta['ch'])
    apply_rewrites(Z, 'zh', meta['setId'], R)
    apply_rewrites(E, 'en', meta['setId'], R)
    X = load_extra(meta['ch']).get(meta['setId'], [])
    add_extra(Z, 'zh', X)
    add_extra(E, 'en', X)
    figr = FigRenderer(figdir, meta['setId'])
    fm = fig_macros_of(srcdir, Z['pre'])
    bz = Builder(figr, srcdir, Z['pre'], fm)
    be = Builder(figr, srcdir, E['pre'], fm) if E else None
    qs = []
    for i, it in enumerate(Z['items']):
        n = it['num']
        def both(fn):
            return {'zh': fn(bz, Z, 'zh'), 'en': fn(be, E, 'en') if E else None}
        def ans(b, D, lang):
            a = D['answers'].get(n, '')
            if isinstance(a, list):
                out = []
                for k, v in a:
                    if k == 'f':
                        out.append({'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, v), 'ans': True})
                    elif COMPLEX.search(v):
                        out.append({'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, v, 'block', 150), 'ans': True})
                    else:
                        out += b.blocks(v, lang)
                return out
            if not a.strip():
                return []
            if COMPLEX.search(a):
                return [{'t': 'fig', 'key': b.figr.add(b.pre, b.srcdir, a, 'block', 150), 'ans': True}]
            return b.blocks(a, lang)
        q = {'id': '%s-Q%02d' % (meta['setId'], i + 1), 'num': n, 'kind': 'MC' if it['opts'] else ('T' if n.startswith('box:') else 'S'), 'marks': 0,
             'lines': it['lines'], 'stage': {'zh': it['stage'], 'en': E['items'][i]['stage'] if E else ''},
             'body': both(lambda b, D, lang: b.blocks(with_lead(D['items'][i]), lang)),
             'ans': both(ans)}
        if it['opts']:
            q['options'] = both(lambda b, D, lang: [b.inline(o, lang) for o in D['items'][i]['opts']])
            az = Z['answers'].get(n, '')
            if isinstance(az, list):
                az = ' '.join(v for k, v in az if k == 't')
            m = re.search(r'\\final\{\s*\(?([ABCD])\)?', az) or re.search(r'答案[：:]\s*([ABCD])|^\s*([ABCD])\b', az)
            q['answer'] = (m.group(1) or (m.group(2) if m.lastindex and m.lastindex > 1 else '')) if m else ''
        qs.append(q)
    figs = figr.render()
    hz = bz.tb.run()
    he = be.tb.run() if be else []
    out = []
    for q in qs:
        r = dict(q)
        for f in ['body', 'options', 'ans']:
            if f in q:
                r[f] = {'zh': bz.resolve(q[f]['zh'], figs, hz), 'en': be.resolve(q[f]['en'], figs, he) if be else None}
        r.update({'src': meta['src'], 'ch': meta['ch'], 'set': meta['setId'], 'setTitle': meta['setTitle']})
        out.append(r)
    missing = [it['num'] for it in Z['items'] if it['num'] not in Z['answers']]
    if missing:
        print('   !! 沒有答案的題號：', ','.join(missing))
    return out


if __name__ == '__main__':
    # 用法：conv_steps.py <src> <資料夾…> --fig <figdir> --out <json> --ch C6
    args = sys.argv[1:]
    src = args[0]
    figdir = args[args.index('--fig') + 1]
    outjson = args[args.index('--out') + 1]
    ch = args[args.index('--ch') + 1]
    dirs = args[1:args.index('--fig')]
    allq, sets = [], []
    for d in dirs:
        d = os.path.realpath(d)
        base = os.path.basename(d)
        zh = [f for f in glob.glob(os.path.join(d, '*_zh.tex')) if not os.path.basename(f).startswith('gen')][0]
        en = ([f for f in glob.glob(os.path.join(d, '*_en.tex')) if not os.path.basename(f).startswith('gen')] or [None])[0]
        if src == 'drill':
            code, name = base.split('_', 1)
            sid = 'DR-' + code
        else:
            code, name = base, base
            sid = 'CA-' + base
        ent = plain(parse(open(en, encoding='utf-8').read(), d)['title']) if en else ''
        meta = {'src': src, 'ch': ch, 'setId': sid, 'setTitle': {'zh': name, 'en': ent}}
        print('==', base, flush=True)
        qs = convert(d, zh, en, figdir, meta)
        print('   %d 題' % len(qs), '（有英文）' if en else '（只有中文）')
        allq += qs
        sets.append({'id': sid, 'src': src, 'ch': ch, 'title': meta['setTitle'], 'n': len(qs)})
    json.dump({'sets': sets, 'questions': allq}, open(outjson, 'w'), ensure_ascii=False)
