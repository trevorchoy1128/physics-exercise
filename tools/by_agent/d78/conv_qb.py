"""題庫（physics_questionbank 網站的按章 JSON）→ 統一題目資料。圖檔複製到 build/fig/qb/。"""
import json, os, re, shutil, sys

def fig(f, lang):
    if not f:
        return None
    x = f.get(lang) or f.get('en') or f.get('zh')
    if not x:
        return None
    return {'t': 'fig', 'src': 'fig/qb/' + os.path.basename(x['src']), 'w': x['w'], 'h': x['h'], '_orig': x['src']}


def opt_table_html(tb):
    h = '<table class="opttab"><tr><th></th>' + ''.join('<th>%s</th>' % c for c in tb['head']) + '</tr>'
    for k, r in enumerate(tb['rows']):
        h += '<tr><td><b>%s</b></td>' % 'ABCD'[k] + ''.join('<td>%s</td>' % c for c in r) + '</tr>'
    return h + '</table>'


def convert_q(q):
    out = {'id': q['id'], 'src': 'qb', 'ch': q['chapter'], 'set': 'QB-' + q['chapter'] + '-' + q['kind'],
           'kind': q['kind'] if q['kind'] in ('MC', 'SQ', 'LQ') else 'SQ', 'marks': q['marks'],
           'difficulty': q.get('difficulty', ''), 'kp': q.get('kp', []), 'qtype': q.get('qtype') or '/'.join((q.get('types') or {}).keys())}
    body = {}
    for lang in ('zh', 'en'):
        bl = [{'t': 'h', 'html': q['stem'][lang]}] if q['stem'].get(lang) else []
        f1 = fig(q.get('fig'), lang)
        extra = []
        for k in ('fig2', 'fig3'):
            f = fig(q.get(k), lang)
            if f:
                before = q.get(k + '_before') or (q.get('fig2_before') if k == 'fig3' else '')
                extra.append((f, before or ''))
        if f1:
            bl.append(f1)
        for f, b in extra:
            if not b:
                bl.append(f)
        if q['kind'] == 'MC':
            st = (q.get('statements') or {}).get(lang) or []
            if st:
                bl.append({'t': 'h', 'html': ''.join('<p>(%d) %s</p>' % (i + 1, s) for i, s in enumerate(st))})
            if q.get('option_table'):
                bl.append({'t': 'h', 'html': opt_table_html(q['option_table'][lang]), 'opttab': True})
        body[lang] = bl
    out['body'] = body
    if q['kind'] == 'MC':
        if q.get('options') and not q.get('option_table'):
            out['options'] = {l: q['options'][l] for l in ('zh', 'en')}
        else:
            out['options'] = None  # 選項在圖內或表內
        out['answer'] = q.get('answer', '')
        out['ans'] = {l: ([{'t': 'h', 'html': q['solution']}] if isinstance(q.get('solution'), str) else
                          [{'t': 'h', 'html': (q.get('solution') or {}).get(l, '')}]) for l in ('zh', 'en')}
        # 題解只有一種語言時兩邊共用
        return out
    parts = []
    for p in q.get('parts') or []:
        pb = {}
        for lang in ('zh', 'en'):
            bl = []
            for f, b in [(fig(q.get(k), lang), q.get(k + '_before') or (q.get('fig2_before') if k == 'fig3' else '')) for k in ('fig2', 'fig3')]:
                if f and b and (p['label'] == b or p['label'].startswith(b + '(')):
                    bl.append(f)
            if (p.get('pre') or {}).get(lang):
                bl.append({'t': 'h', 'html': p['pre'][lang]})
            bl.append({'t': 'h', 'html': p['text'][lang]})
            pb[lang] = bl
        parts.append({'label': p.get('label', ''), 'marks': p.get('marks', 0), 'lines': max(1, p.get('marks', 1)), 'body': pb})
    out['parts'] = parts
    ms = {}
    for lang in ('zh', 'en'):
        rows = []
        figs = []
        for r in (q.get('ms_table') or {}).get(lang, []):
            if r.get('total') is not None:
                continue
            if r.get('fig'):
                f = r['fig']
                rows.append({'label': (r.get('l1') or '') + (r.get('l2') or ''), 'fig': {'t': 'fig', 'src': 'fig/qb/' + os.path.basename(f['src']), 'w': f['w'], 'h': f['h'], '_orig': f['src']}, 'mark': ' '.join(r.get('mk') or [])})
                continue
            sol = r.get('sol') or ''
            if r.get('rem'):
                sol += '<p class="rem">' + r['rem'] + '</p>'
            rows.append({'label': (r.get('l1') or '') + (r.get('l2') or ''), 'sol': sol, 'mark': ' '.join(r.get('mk') or [])})
        for p in q.get('parts') or []:
            if p.get('fig_ans'):
                f = p['fig_ans']
                figs.append({'t': 'fig', 'src': 'fig/qb/' + os.path.basename(f['src']), 'w': f['w'], 'h': f['h'], '_orig': f['src']})
        ms[lang] = {'rows': rows, 'figs': figs}
    out['ms'] = ms
    return out


def walk_figs(x, acc):
    if isinstance(x, dict):
        if x.get('t') == 'fig' and '_orig' in x:
            acc.add(x.pop('_orig'))
        for v in list(x.values()):
            walk_figs(v, acc)
    elif isinstance(x, list):
        for v in x:
            walk_figs(v, acc)


if __name__ == '__main__':
    repo, figdir, outjson = sys.argv[1:4]
    chs = sys.argv[4:]
    os.makedirs(os.path.join(figdir, 'qb'), exist_ok=True)
    allq, sets, figs = [], [], set()
    names = {'MC': ('多項選擇題', 'Multiple-choice'), 'SQ': ('短題目', 'Short questions'), 'LQ': ('長題目', 'Long questions'), 'ST': ('結構題', 'Structured')}
    for ch in chs:
        d = json.load(open(os.path.join(repo, 'public/data/ch', ch + '.json')))['questions']
        cnt = {}
        for q in d:
            r = convert_q(q)
            walk_figs(r, figs)
            allq.append(r)
            cnt[r['set']] = cnt.get(r['set'], 0) + 1
        for sid, n in cnt.items():
            k = sid.split('-')[-1]
            sets.append({'id': sid, 'src': 'qb', 'ch': ch, 'title': {'zh': names.get(k, (k,))[0], 'en': names.get(k, (k, k))[1]}, 'n': n})
    for f in figs:
        shutil.copy(os.path.join(repo, 'public', f), os.path.join(figdir, 'qb', os.path.basename(f)))
    json.dump({'sets': sets, 'questions': allq}, open(outjson, 'w'), ensure_ascii=False)
    print(len(allq), 'questions', len(figs), 'figs')
