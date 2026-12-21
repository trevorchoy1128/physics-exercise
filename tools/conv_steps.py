"""考試技巧專項操練（C24_光柵亮點數目_zh.tex 等）及運算練習（雙縫干涉_運算練習_zh.tex 等）→ 統一題目資料。

兩者都用 steps 環境逐題 \\item，答案用 \\ansline{題號}{內容}。
細項標題：\\stagehead{n}{標題}{範圍} 或 \\begin{exbox}{色}{淺色}{標題}{範圍}{key}。
"""
import os, re, json, sys, glob
from texutil import body_of, read_args, read_group, find_env, env_spans, macro_re, strip_comments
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


QW = re.compile(r'求|畫|寫出|找出|計算|判斷|？|\?|多少|哪|是否|填|指出|說明|解釋|比較|估計|讀出|標出|對不對|是\s*$|為\s*$|\b(?:Find|Calculate|What|Draw|State|Which|How|Write|Determine|Explain|Mark|Fill|Estimate|Read|Is|Does|Do|Point out|Correct)\b|\bis\s*$|\bare\s*$')
PART_PREFIX = re.compile(r'^\s*[甲乙丙丁戊己庚辛]部\s*(（續）|\(cont\.?\))?\s*|^\s*Part\s+[A-H]\s*(\(cont(inued)?\.?\))?\s*[:：]?\s*', re.I)


def lead_of(seg):
    seg = re.sub(r'\\setcounter\{[^}]*\}\{[^}]*\}', '', seg)
    return seg.strip()


GREEK = {'Delta': 'Δ', 'lambda': 'λ', 'theta': 'θ', 'alpha': 'α', 'beta': 'β', 'gamma': 'γ', 'mu': 'μ', 'omega': 'ω', 'Omega': 'Ω', 'pi': 'π', 'propto': '∝', 'times': '×', 'sin': 'sin', 'cos': 'cos', 'tan': 'tan', 'rho': 'ρ', 'phi': 'φ', 'circ': '°'}


def plain(t):
    t = re.sub(r'\\(?:dfrac|frac)\{([^{}]*)\}\{([^{}]*)\}', r'\1/\2', t)
    t = re.sub(r'\\([A-Za-z]+)', lambda m: GREEK.get(m.group(1), ''), t)
    return re.sub(r'\s*\$\s*', ' ', re.sub(r'[{}^_]', '', t)).replace('~', ' ').replace('Δ y', 'Δy').strip()


def parse(tex, srcdir):
    pre, body = body_of(tex)
    body = inline_inputs(body, srcdir)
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
        for mm in re.finditer(r'\\begin\{(itemize|enumerate|list|steps)\}|\\end\{(itemize|enumerate|list|steps)\}|\\item(?![A-Za-z])', inner):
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
    items.sort(key=lambda x: x['pos'])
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
    return {'pre': pre, 'title': title, 'items': items, 'answers': answers}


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


def convert(srcdir, zh, en, figdir, meta):
    Z = parse(open(zh, encoding='utf-8').read(), srcdir)
    E = parse(open(en, encoding='utf-8').read(), srcdir) if en else None
    if E and len(E['items']) != len(Z['items']):
        print('   !! 中英題數不同', len(Z['items']), len(E['items']), '→ 不用英文版')
        E = None
    R = load_rewrites(meta['ch'])
    apply_rewrites(Z, 'zh', meta['setId'], R)
    apply_rewrites(E, 'en', meta['setId'], R)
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
            m = re.search(r'\\final\{\s*\(?([ABCD])\)?', Z['answers'].get(n, '')) or re.search(r'答案[：:]\s*([ABCD])|^\s*([ABCD])\b', Z['answers'].get(n, ''))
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
