#!/usr/bin/env python3
"""新出題目（gen/<章>/*.py）→ 統一 JSON。
每個 .py 定義 TOPICS = {key: {'zh','en'}} 及 Q = [題目 dict]。欄位見 gen/README.md。
用法：conv_gen.py <章> <figdir> <out.json> [--srcdir 圖用的 LaTeX 資料夾(zh)] [--srcdir-en ...]
"""
import sys, os, re, json, glob, importlib.util, argparse
sys.path.insert(0, os.path.dirname(__file__))
from conv_common import TextBatch, clean_text, is_blank_html
from figrender import FigRenderer

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def preamble_of(texfile):
    t = open(texfile, encoding='utf-8').read()
    return t[:t.index('\\begin{document}')]

def load(path):
    sp = importlib.util.spec_from_file_location('g' + str(abs(hash(path))), path)
    m = importlib.util.module_from_spec(sp); sp.loader.exec_module(m)
    return m

class B:
    def __init__(self, figr, pre, sd):
        self.tb, self.figr, self.pre, self.sd = TextBatch(), figr, pre, sd
    @staticmethod
    def pct(s):
        s = re.sub(r"\\'", '’', s or '')
        return re.sub(r'(?<!\\)%', r'\\%', s)
    def text(self, s, lang):
        s = self.pct(s)
        return {'t': 'h', 'ref': self.tb.add(clean_text(s, lang))} if s and s.strip() else None
    def inl(self, s, lang):
        return {'ref': self.tb.add(clean_text(self.pct(s), lang))}
    def fig(self, code, cap=None):
        code = code.strip()
        mode = 'fig' if code.startswith('\\begin{tikzpicture}') and code.endswith('\\end{tikzpicture}') else 'block'
        r = {'t': 'fig', 'key': self.figr.add(self.pre, self.sd, code, mode, 160)}
        if cap: r['cap'] = cap
        return r
    def blocks(self, d, lang, k='', figk='fig'):
        out = []
        x = self.text(d.get(k + lang) if k or lang in d else '', lang) if (k + lang) in d else None
        if x: out.append(x)
        f = d.get(figk + '_' + lang) or d.get(figk)
        if f:
            out.append(self.fig(f, d.get('cap_' + lang)))
        after = d.get(k + lang + '_after') if (k + lang + '_after') in d else None
        if after: out.append(self.text(after, lang))
        return out
    def resolve(self, o, figs, html):
        if isinstance(o, list):
            return [y for y in (self.resolve(x, figs, html) for x in o) if y is not None]
        if isinstance(o, dict):
            if o.get('t') == 'fig' and 'key' in o:
                f = figs.get(o['key'])
                if not f: return {'t': 'h', 'html': '<p>[圖未能轉換]</p>'}
                r = {'t': 'fig', 'src': 'fig/%s.svg' % o['key'], 'w': f['w'], 'h': f['h']}
                if o.get('cap'): r['cap'] = o['cap']
                return r
            if o.get('t') == 'h' and 'ref' in o:
                h = html[o['ref']]
                return None if is_blank_html(h) else {'t': 'h', 'html': h}
            if set(o) == {'ref'}:
                return html[o['ref']]
            return {k: self.resolve(v, figs, html) for k, v in o.items()}
        return o

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('ch'); ap.add_argument('figdir'); ap.add_argument('out')
    ap.add_argument('--srcdir'); ap.add_argument('--gendir', default=None)
    a = ap.parse_args()
    gd = a.gendir or os.path.join(ROOT, 'gen', a.ch)
    sd = a.srcdir
    texs = sorted(glob.glob(os.path.join(sd, '*_zh.tex')))
    pz = preamble_of(texs[0]); pe = preamble_of(texs[0].replace('_zh.tex', '_en.tex'))
    figr = FigRenderer(a.figdir, 'GEN-' + a.ch)
    bz, be = B(figr, pz, sd), B(figr, pe, sd)
    BL = {'zh': bz, 'en': be}
    qs, topics, n = [], {}, 0
    for f in sorted(glob.glob(os.path.join(gd, '*.py'))):
        m = load(f)
        topics.update(getattr(m, 'TOPICS', {}))
        for d in m.Q:
            n += 1
            k = d['kind']
            q = {'id': 'GEN-%s-%03d' % (a.ch, n), 'src': 'gen', 'ch': a.ch, 'kind': k, 'diff': d['diff'],
                 'set': 'GEN-%s-%s' % (a.ch, d['topic']), 'topic': d['topic'], 'marks': d.get('marks', 1 if k == 'MC' else 0),
                 'lines': d.get('lines', 0), '_file': os.path.basename(f)}
            q['body'] = {L: BL[L].blocks(d, L) for L in 'zh en'.split()}
            if k == 'MC':
                q['options'] = {L: [BL[L].inl(o, L) for o in d.get('opts_' + L) or d['opts']] for L in ('zh', 'en')}
                if d.get('optfig'): q['optfig'] = True
                q['answer'] = d['answer']
                q['ans'] = {L: [x for x in [BL[L].text(d.get('why_' + L, ''), L)] if x] for L in ('zh', 'en')}
            elif k == 'SQ':
                parts, rows = [], {'zh': [], 'en': []}
                for i, p in enumerate(d['parts']):
                    lab = p.get('label') or '(%s)' % 'abcdefgh'[i]
                    parts.append({'label': lab, 'marks': p['marks'], 'lines': p.get('lines', 2),
                                  'body': {L: BL[L].blocks(p, L) for L in ('zh', 'en')}})
                    for L in ('zh', 'en'):
                        rows[L].append({'label': lab, 'sol': BL[L].inl(p['ms_' + L], L), 'mark': p.get('mark', '%dA' % p['marks'])})
                q['parts'] = parts
                q['marks'] = sum(p['marks'] for p in d['parts'])
                q['ms'] = {L: {'rows': rows[L], 'figs': []} for L in ('zh', 'en')}
            else:  # S 短計算
                q['kind'] = 'S'
                q['lines'] = d.get('lines', 4)
                q['marks'] = d.get('marks', 2)
                q['ans'] = {L: [BL[L].text(d['ans_' + L], L)] for L in ('zh', 'en')}
            qs.append(q)
    figs = figr.render()
    for L, b in BL.items():
        html = b.tb.run()
        for q in qs:
            for key in ('body', 'options', 'ans', 'parts', 'ms'):
                if key not in q: continue
                if key == 'parts':
                    for p in q['parts']:
                        p['body'][L] = b.resolve(p['body'][L], figs, html)
                elif key == 'options':
                    q['options'][L] = b.resolve(q['options'][L], figs, html)
                elif key == 'ms':
                    for r in q['ms'][L]['rows']:
                        r['sol'] = b.resolve(r['sol'], figs, html)
                else:
                    q[key][L] = b.resolve(q[key][L], figs, html)
    sets = {}
    for q in qs:
        t = topics.get(q['topic'], {'zh': q['topic'], 'en': q['topic']})
        q['setTitle'] = t
        sets.setdefault(q['set'], {'id': q['set'], 'src': 'gen', 'ch': q['ch'], 'title': t, 'n': 0})['n'] += 1
        q.pop('topic')
    json.dump({'sets': list(sets.values()), 'questions': qs}, open(a.out, 'w'), ensure_ascii=False)
    bad = [x for x in figs if not figs[x]] 
    print('題數', len(qs), '圖', len(figs), '失敗圖', len([k for k in figr.jobs if k not in figs]))

if __name__ == '__main__':
    main()
