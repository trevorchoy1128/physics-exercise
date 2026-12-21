"""檢查轉換結果：python3 check.py ../build/pp_C4.json [...]"""
import json, re, sys

QWZ = re.compile(r'求|畫|寫出|找出|計算|判斷|？|\?|多少|哪|是否|填|指出|說明|解釋|比較|估計|讀出|標出|對不對|描述|完成|繪|選出|同意|是\s*$|為\s*$|下列')
QWE = re.compile(r'\b(Find|Calculate|What|Draw|State|Which|How|Write|Determine|Explain|Mark|Fill|Estimate|Read|Is|Does|Do|Point|Correct|Describe|Complete|Sketch|Show|Label|Agree|Suggest)\b|\?|\b(is|are)\s*$', re.I)


def tx(bl):
    h = ' '.join(b.get('html', '') if b['t'] == 'h' else ' [圖] ' for b in (bl or []))
    h = re.sub(r'<annotation.*?</annotation>', '', h)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', h)).strip()


def main(paths):
    bad = 0
    for p in paths:
        d = json.load(open(p))
        qs = d['questions']
        print('==', p, '：', len(d['sets']), '份', len(qs), '題')
        probs = []
        for q in qs:
            s = json.dumps(q, ensure_ascii=False)
            if '圖未能轉換' in s:
                probs.append((q['id'], '有圖未能轉換'))
            if re.search(r'class=\\"math (inline|display)\\">\$', s) or re.search(r'class=\\"math (inline|display)\\">\\\\\[', s):
                probs.append((q['id'], '有數學式未轉換（pandoc 不識的巨集）'))
            if re.search(r'\\\\[A-Za-z]{2,}', re.sub(r'<annotation.*?</annotation>', '', s).replace('\\\\n', '')):
                probs.append((q['id'], '文字內有殘留 LaTeX 巨集'))
            for lang in ('zh', 'en'):
                b = (q.get('body') or {}).get(lang)
                if b is None:
                    if lang == 'zh':
                        probs.append((q['id'], '沒有中文題目'))
                    continue
                t = tx(b) + ' ' + ' '.join(tx((p.get('body') or {}).get(lang)) for p in q.get('parts') or [])
                if not t.replace('[圖]', '').strip():
                    probs.append((q['id'], lang + ' 題目空白'))
                elif q['src'] in ('drill', 'calc') and q['kind'] in ('S',) and not (QWZ if lang == 'zh' else QWE).search(t):
                    probs.append((q['id'], lang + ' 沒有問句（要改寫，見 rewrite/<章>.py）'))
            if q['kind'] == 'MC':
                if not q.get('answer'):
                    probs.append((q['id'], 'MC 沒有答案字母'))
                op = (q.get('options') or {}).get('zh')
                tab = any(b.get('opttab') for b in (q.get('body') or {}).get('zh') or [])
                if q['src'] != 'qb' and not tab and not q.get('picopts') and (not op or len(op) != 4):
                    probs.append((q['id'], 'MC 選項不是 4 個'))
            if q['kind'] == 'SQ' and q['src'] == 'pp':
                ms = (q.get('ms') or {}).get('zh') or {}
                if not ms.get('rows'):
                    probs.append((q['id'], '結構題沒有評分'))
                if not q.get('parts'):
                    probs.append((q['id'], '結構題沒有分題'))
            if q['src'] in ('drill', 'calc') and not (q.get('ans') or {}).get('zh'):
                probs.append((q['id'], '沒有答案'))
        sets = {}
        for q in qs:
            sets[q['set']] = sets.get(q['set'], 0) + 1
        for s in d['sets']:
            if s['src'] == 'pp' and sets.get(s['id']) != 20:
                probs.append((s['id'], '題數 %s（應為 20）' % sets.get(s['id'])))
        for i, m in probs:
            print('  !!', i, m)
        print('  問題', len(probs))
        bad += len(probs)
    return bad


if __name__ == '__main__':
    sys.exit(1 if main(sys.argv[1:]) else 0)
