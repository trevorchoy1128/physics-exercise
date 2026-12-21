"""把各題源的 JSON 合併成每章一個 data/<章>.json.gz（題目＋圖 SVG 文字），另寫 data/index.json（章節、練習清單、題數）。"""
import json, gzip, os, re, sys, glob

def slim_svg(s):
    s = re.sub(r'(\d+\.\d{2})\d+', r'\1', s)
    s = re.sub(r'>\s+<', '><', s)
    return s

def collect_srcs(x, acc):
    if isinstance(x, dict):
        if x.get('t') == 'fig' and 'src' in x:
            acc.add(x['src'])
        for k, v in x.items():
            if k == 'fig' and isinstance(v, dict) and 'src' in v:
                acc.add(v['src'])
            collect_srcs(v, acc)
    elif isinstance(x, list):
        for v in x:
            collect_srcs(v, acc)

if __name__ == '__main__':
    build, out = sys.argv[1:3]
    only = set(sys.argv[3:])
    chnames = json.load(open(os.path.join(os.path.dirname(__file__), 'chapters.json')))
    os.makedirs(os.path.join(out, 'data'), exist_ok=True)
    bych = {}
    for f in sorted(glob.glob(os.path.join(build, '*_*.json'))):
        if only and os.path.basename(f).split('_', 1)[1][:-5] not in only:
            continue
        d = json.load(open(f))
        for s in d['sets']:
            bych.setdefault(s['ch'], {'sets': [], 'questions': []})['sets'].append(s)
        for q in d['questions']:
            bych.setdefault(q['ch'], {'sets': [], 'questions': []})['questions'].append(q)
    index = {'chapters': []}
    order = list(json.load(open(os.path.join(os.path.dirname(__file__), 'chapters.json'))).keys())
    for ch, d in sorted(bych.items(), key=lambda kv: order.index(kv[0]) if kv[0] in order else 99):
        srcs = set()
        collect_srcs(d['questions'], srcs)
        figs = {}
        for s in srcs:
            p = os.path.join(build, s)
            if os.path.exists(p):
                figs[s] = slim_svg(open(p).read())
            else:
                print('缺圖', s)
        d['figs'] = figs
        raw = json.dumps(d, ensure_ascii=False, separators=(',', ':')).encode()
        gz = gzip.compress(raw, 9)
        import base64
        open(os.path.join(out, 'data', ch + '.gz.txt'), 'w').write(base64.b64encode(gz).decode())
        gz = base64.b64encode(gz)
        cnt = {}
        for q in d['questions']:
            cnt[q['src']] = cnt.get(q['src'], 0) + 1
        index['chapters'].append({'ch': ch, 'name': chnames.get(ch, {'zh': ch, 'en': ch}), 'n': len(d['questions']),
                                  'bySrc': cnt, 'bytes': len(gz)})
        print(ch, len(d['questions']), '題', len(figs), '圖', '%.1f MB → %.2f MB' % (len(raw) / 1e6, len(gz) / 1e6))
    json.dump(index, open(os.path.join(out, 'data', 'index.json'), 'w'), ensure_ascii=False)
