"""LaTeX 解析小工具：括號配對、讀巨集參數、找頂層巨集、移除註解。"""
import re

def strip_comments(s):
    out = []
    for line in s.split('\n'):
        i = 0
        cut = None
        while i < len(line):
            c = line[i]
            if c == '\\':
                i += 2
                continue
            if c == '%':
                cut = i
                break
            i += 1
        out.append(line if cut is None else line[:cut])
    return '\n'.join(out)


def read_group(s, i, op='{', cl='}'):
    """s[i] 必須是 op；回傳 (內容, 結束後位置)。"""
    assert s[i] == op, (s[i:i + 40])
    depth = 0
    j = i
    while j < len(s):
        c = s[j]
        if c == '\\':
            j += 2
            continue
        if c == op:
            depth += 1
        elif c == cl:
            depth -= 1
            if depth == 0:
                return s[i + 1:j], j + 1
        j += 1
    raise ValueError('unbalanced group at %d: %r' % (i, s[i:i + 60]))


def skip_ws(s, i):
    while i < len(s) and s[i] in ' \t\n':
        i += 1
    return i


def read_args(s, i, n, opt=True):
    """由位置 i（巨集名稱之後）讀 n 個 {} 參數；之前可有 [] 可選參數。回傳 (opts, args, end)。"""
    opts = []
    args = []
    j = i
    while True:
        k = skip_ws(s, j)
        if opt and k < len(s) and s[k] == '[' and not args:
            o, j = read_group(s, k, '[', ']')
            opts.append(o)
            continue
        break
    for _ in range(n):
        k = skip_ws(s, j)
        if k >= len(s):
            raise ValueError('missing arg')
        if s[k] == '{':
            a, j = read_group(s, k)
        elif s[k] == '\\':
            m = re.match(r'\\([A-Za-z@]+|.)', s[k:])
            a, j = s[k:k + m.end()], k + m.end()
        else:
            a, j = s[k], k + 1
        args.append(a)
    return opts, args, j


def macro_re(name):
    return re.compile(r'\\' + re.escape(name) + r'(?![A-Za-z@])')


def find_macros(s, names):
    """回傳 [(pos, name)]，按位置排序（不理會括號層次）。"""
    hits = []
    for nm in names:
        for m in macro_re(nm).finditer(s):
            hits.append((m.start(), nm, m.end()))
    hits.sort()
    return hits


def replace_macro(s, name, nargs, fn, opt=False):
    """把 \\name{a1}..{an} 換成 fn(args)（由後往前，支援巢狀）。"""
    rx = macro_re(name)
    while True:
        ms = list(rx.finditer(s))
        if not ms:
            return s
        m = ms[-1]
        try:
            opts, args, end = read_args(s, m.end(), nargs, opt=opt)
        except Exception:
            # 無法解析：直接刪去巨集名稱
            s = s[:m.start()] + s[m.end():]
            continue
        rep = fn(args, opts) if opt else fn(args)
        s = s[:m.start()] + rep + s[end:]


def find_env(s, env, start=0):
    """找 \\begin{env} ... \\end{env}（支援巢狀），回傳 (begin, end, inner_start, inner_end) 或 None。"""
    b = s.find('\\begin{%s}' % env, start)
    if b < 0:
        return None
    depth = 0
    rx = re.compile(r'\\(begin|end)\{%s\}' % re.escape(env))
    for m in rx.finditer(s, b):
        if m.group(1) == 'begin':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                return b, m.end(), b + len('\\begin{%s}' % env), m.start()
    raise ValueError('unclosed env ' + env)


def env_spans(s, env):
    out = []
    i = 0
    while True:
        r = find_env(s, env, i)
        if not r:
            return out
        out.append(r)
        i = r[1]


def body_of(tex):
    tex = strip_comments(tex)
    b = tex.index('\\begin{document}')
    e = tex.rindex('\\end{document}')
    return tex[:b], tex[b + len('\\begin{document}'):e]
