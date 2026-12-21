"""各題源共用：LaTeX 文字 → HTML（pandoc，MathML）；把片段分成文字段與圖。"""
import re, subprocess, uuid, html as H
from texutil import read_group, read_args, replace_macro, find_env, macro_re, skip_ws

SEP = 'QQSEPQQ'

PANDOC_DEFS = r'''
\newcommand{\unit}[1]{\,\mathrm{#1}}
\newcommand{\upmu}{\mu}
\newcommand{\mic}{\mu}
\newcommand{\cross}[1]{\cancel{#1}}
\newcommand{\up}{\uparrow}
\newcommand{\dn}{\downarrow}
\newcommand{\degree}{^\circ}
\newcommand{\ohm}{\Omega}
\newcommand{\dg}{^\circ}
\newcommand{\Peff}{P_{\mathrm{eff}}}
\newcommand{\nuc}[3]{{}^{#1}_{#2}\mathrm{#3}}
\newcommand{\prescript}[3]{{}^{#1}_{#2}{#3}}
\newcommand{\half}{t_{\frac{1}{2}}}
\newcommand{\cancel}[1]{\boxed{#1}}
'''


class TextBatch:
    """收集多段 LaTeX 文字，一次過交 pandoc 轉 HTML。"""
    def __init__(self):
        self.items = []

    def add(self, tex):
        self.items.append(tex)
        return len(self.items) - 1

    def run(self):
        if not self.items:
            return []
        src = PANDOC_DEFS + ('\n\n' + SEP + '\n\n').join(self.items)
        p = subprocess.run(['pandoc', '-f', 'latex+raw_tex', '-t', 'html', '--mathml', '--wrap=none'],
                           input=src, capture_output=True, text=True)
        if p.returncode != 0:
            raise RuntimeError(p.stderr[:2000])
        out = p.stdout
        parts = re.split(r'<p>\s*' + SEP + r'\s*</p>\s*', out)
        if len(parts) != len(self.items):
            # 退而求其次：逐段轉
            res = []
            for t in self.items:
                q = subprocess.run(['pandoc', '-f', 'latex+raw_tex', '-t', 'html', '--mathml', '--wrap=none'],
                                   input=PANDOC_DEFS + t, capture_output=True, text=True)
                res.append(post_html(q.stdout))
            return res
        return [post_html(x) for x in parts]


def _ol(m):
    typ = m.group(1) or '1'
    start = int(m.group(2) or 1)
    items = re.findall(r'<li>(.*?)</li>', m.group(3), re.S)
    out = ''
    for k, it in enumerate(items):
        n = start + k
        lab = chr(96 + n) if typ == 'a' else ('ivxlc'[0] if False else str(n)) if typ != 'i' else ['i', 'ii', 'iii', 'iv', 'v', 'vi', 'vii', 'viii'][n - 1]
        body = re.sub(r'^\s*<p>|</p>\s*$', '', it.strip())
        out += '<p>(%s) %s</p>' % (lab, body)
    return out


def post_html(h):
    # \cancel（劃走）：pandoc 不識，PANDOC_DEFS 先借 \boxed 轉成 <menclose notation="box">，這裏改為斜線劃走（c4 加；原檔沒有用 \boxed）
    h = h.replace('<menclose notation="box">', '<menclose notation="updiagonalstrike">')
    h = h.strip()
    for _ in range(3):
        h = re.sub(r'<ol(?:\s+type="(\w)")?(?:\s+start="(\d+)")?[^>]*>((?:(?!<ol).)*?)</ol>', _ol, h, flags=re.S)
    # pandoc 留下的原始 TeX（未識別的巨集）
    h = re.sub(r'<span class="tex[^"]*">.*?</span>', '', h)
    # 數學內 annotation 保留（Word 匯出會略去）
    return h


# ---------- 清理 ----------
DROP0 = ['noindent', 'centering', 'small', 'footnotesize', 'scriptsize', 'normalsize', 'large', 'Large',
         'sffamily', 'bfseries', 'mdseries', 'raggedright', 'clearpage', 'newpage', 'mcsq', 'hfill', 'tabon', 'taboff',
         'thd', 'medskip', 'smallskip', 'bigskip', 'nopagebreak', 'tablegap', 'notesfill', 'selectfont', 'relax', 'quad', 'qquad']
DROP1 = ['needspace', 'vspace', 'hspace', 'alines', 'answerlines', 'label', 'phantom', 'setcounter', 'addtocounter',
         'color', 'arrayrulecolor', 'rowcolor']


def balance_braces(s):
    out = []
    stack = []
    i = 0
    while i < len(s):
        c = s[i]
        if c == '\\' and i + 1 < len(s):
            out.append(s[i:i + 2]); i += 2; continue
        if c == '{':
            stack.append(len(out)); out.append(c)
        elif c == '}':
            if stack:
                stack.pop(); out.append(c)
        else:
            out.append(c)
        i += 1
    for k in stack:
        out[k] = ''
    return ''.join(out)


def pick_lang(s, lang):
    return replace_macro(s, 'LL', 2, lambda a: a[0] if lang == 'zh' else a[1])


def clean_text(s, lang, keep_lines=True):
    s = pick_lang(s, lang)
    s = replace_macro(s, 'modelled', 1, lambda a: '')
    # (1)(2)(3) 陳述
    def stm(a):
        items = re.split(r'\\st\{([^}]*)\}', a[0])
        out = ''
        for i in range(1, len(items), 2):
            out += '\n\n(%s)~%s' % (items[i], items[i + 1].strip())
        return out + '\n\n'
    s = replace_macro(s, 'stmts', 1, stm)
    for m in ['blank', 'fillin']:
        s = replace_macro(s, m, 0, lambda a, o: '\\_\\_\\_\\_\\_\\_\\_\\_', opt=True)
    s = replace_macro(s, 'final', 1, lambda a: '\\textbf{%s}' % a[0])
    s = replace_macro(s, 'fin', 1, lambda a: '\\boxed{%s}' % a[0])
    s = replace_macro(s, 'textcolor', 2, lambda a: a[1])
    s = replace_macro(s, 'mbox', 1, lambda a: a[0])
    s = replace_macro(s, 'makebox', 1, lambda a, o: a[0], opt=True)
    s = replace_macro(s, 'raisebox', 2, lambda a: a[1])
    s = replace_macro(s, 'stepbadge', 1, lambda a: '(%s)' % a[0])
    s = replace_macro(s, 'bigar', 1, lambda a: '$%s$' % a[0])
    s = replace_macro(s, 'why', 1, lambda a: '\\quad\\text{(%s)}' % a[0])
    s = s.replace('\\cmark', '✓').replace('\\xmark', '✗')
    s = s.replace('\\newline', '\n\n').replace('\\\\', '\n\n') if False else s.replace('\\newline', '\n\n')
    for m in ['setlength', 'renewcommand', 'addtolength']:
        s = replace_macro(s, m, 2, lambda a: ' ')
    for m in DROP1:
        s = replace_macro(s, m, 1, lambda a: ' ')
    s = macro_re('par').sub('\n\n', s)
    for m in DROP0:
        s = macro_re(m).sub(' ', s)
    s = re.sub(r'\\(begin|end)\{(minipage|center|flushleft)\}(\[[^\]]*\])?(\{[^}]*\})?', ' ', s)
    return balance_braces(s)


# ---------- 分段：文字／圖 ----------
FIG_ENVS = ['tikzpicture', 'tabular', 'tabularx', 'calc', 'tcolorbox']
FIG_WRAPS = ['cfigq', 'cfig', 'qfigonly']


def split_blocks(s, fig_macros=()):
    """回傳 [('t', 文字) 或 ('f', 圖片段)]。"""
    out = []
    i = 0
    pat = re.compile(r'\\begin\{(' + '|'.join(FIG_ENVS) + r')\}|\\(' + '|'.join(['qf'] + FIG_WRAPS + list(fig_macros)) + r')(?![A-Za-z@])')
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(('t', s[i:]))
            break
        out.append(('t', s[i:m.start()]))
        if m.group(1):
            r = find_env(s, m.group(1), m.start())
            out.append(('f', s[m.start():r[1]]))
            i = r[1]
        else:
            name = m.group(2)
            if name == 'qf':
                k = skip_ws(s, m.end())
                a1, j = read_group(s, k)
                k = skip_ws(s, j)
                a2, j = read_group(s, k)
                out.append(('t', a1))
                out.append(('f', a2))
                i = j
                continue
            if name in FIG_WRAPS:
                k = skip_ws(s, m.end())
                arg, j = read_group(s, k)
                out.append(('f', arg))
                i = j
            else:
                # 圖巨集（可帶參數）：盡量吃掉其後緊接的 {..}
                j = m.end()
                while j < len(s) and s[j] == '{':
                    _, j = read_group(s, j)
                out.append(('f', s[m.start():j]))
                i = j
    # 圖號：圖片段內最後的 {\sffamily\footnotesize 圖 13.1}，或圖後緊接的 \fnum{圖 13.1}——抽出來作文字圖題（匯出時可改題號）
    CAP = r'(?:\\fnum\{([^{}]*)\}|\{\\sffamily\\footnotesize\s*((?:圖|Figure|Fig\.)[^{}]*)\})'
    res = []
    for k, v in out:
        if k == 'f':
            mm = re.search(r'(\\par)?\s*(\\vspace\{[^}]*\})?\s*' + CAP + r'\s*$', v)
            cap = ''
            if mm:
                cap = (mm.group(3) or mm.group(4) or '').strip()
                v = v[:mm.start()]
            res.append(['f', v, cap])
            continue
        if res and res[-1][0] == 'f' and not res[-1][2]:
            mm = re.match(r'\s*(\\par\s*)?(\\vspace\{[^}]*\})?\s*' + CAP, v)
            if mm:
                res[-1][2] = (mm.group(3) or mm.group(4) or '').strip()
                v = v[mm.end():]
        if not re.sub(r'\\(par|vspace\{[^}]*\}|noindent)|\s', '', v):
            continue
        res.append(['t', v, ''])
    return res


def is_blank_html(h):
    return not re.sub(r'<[^>]+>|\s|&nbsp;', '', h or '')
