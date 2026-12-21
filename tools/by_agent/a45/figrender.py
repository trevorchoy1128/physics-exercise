"""把 LaTeX 片段（TikZ 圖、表格、答案方塊）用原檔的導言編譯成 SVG。

做法：原檔導言 + preview 套件，每個片段一頁；xelatex 編譯一次，pdftocairo 逐頁轉 SVG。
片段以內容雜湊命名，同一片段只編譯一次。
"""
import hashlib, os, re, subprocess, tempfile, shutil, json

PT_PER_MM = 72 / 25.4


def fix_preamble(pre, srcdir):
    # \input@path 改為絕對路徑
    def absp(m):
        parts = re.findall(r'\{([^{}]*)\}', m.group(1))
        return '\\def\\input@path{' + ''.join('{%s/}' % os.path.normpath(os.path.join(srcdir, p)) for p in parts) + '}'
    pre = re.sub(r'\\def\\input@path\{((?:\{[^{}]*\})*)\}', absp, pre)
    pre += ('\n\\usepackage{varwidth}\n\\usepackage[active,tightpage]{preview}\n'
            '\\setlength\\PreviewBorder{1.5pt}\n\\pagestyle{empty}\n'
            '\\makeatletter\\renewcommand\\dsefooter{}\\makeatother\n')
    return pre


class FigRenderer:
    def __init__(self, outdir, prefix):
        self.outdir = outdir
        self.prefix = prefix
        os.makedirs(outdir, exist_ok=True)
        self.jobs = {}  # key -> (preamble, srcdir, snippet, mode, width)

    def add(self, preamble, srcdir, snippet, mode='fig', width=None):
        """mode: fig（原樣）、block（varwidth 包住，最闊 width mm）。回傳 key。"""
        h = hashlib.sha1((preamble + '\x00' + snippet + mode + str(width)).encode()).hexdigest()[:12]
        key = f'{self.prefix}-{h}'
        self.jobs.setdefault(key, (preamble, srcdir, snippet, mode, width))
        return key

    def render(self, log=print):
        res = {}
        groups = {}
        for k, (pre, sd, sn, mode, w) in self.jobs.items():
            if os.path.exists(os.path.join(self.outdir, k + '.svg')) and os.path.exists(os.path.join(self.outdir, k + '.json')):
                res[k] = json.load(open(os.path.join(self.outdir, k + '.json')))
                continue
            groups.setdefault((pre, sd), []).append((k, sn, mode, w))
        for (pre, sd), items in groups.items():
            res.update(self._compile(pre, sd, items, log))
        return res

    def _compile(self, pre, srcdir, items, log):
        tmp = tempfile.mkdtemp(prefix='fig')
        body = []
        for k, sn, mode, w in items:
            if mode == 'block':
                body.append('\\begin{preview}\\begin{varwidth}{%dmm}%s\\end{varwidth}\\end{preview}\n' % (w or 160, sn))
            else:
                body.append('\\begin{preview}%s\\end{preview}\n' % sn)
        doc = fix_preamble(pre, srcdir) + '\n\\begin{document}\n' + '\n'.join(body) + '\\end{document}\n'
        open(os.path.join(tmp, 'f.tex'), 'w').write(doc)
        # localdefs 等用相對路徑 \input 的檔案：在原資料夾執行
        env = dict(os.environ, TEXINPUTS=srcdir + '//:' + os.environ.get('TEXINPUTS', ''))
        p = subprocess.run(['xelatex', '-interaction=nonstopmode', '-halt-on-error', '-output-directory', tmp, os.path.join(tmp, 'f.tex')],
                           cwd=srcdir, capture_output=True, text=True, env=env, timeout=900)
        pdf = os.path.join(tmp, 'f.pdf')
        out = {}
        if p.returncode != 0 or not os.path.exists(pdf):
            loglines = open(os.path.join(tmp, 'f.log'), errors='replace').read() if os.path.exists(os.path.join(tmp, 'f.log')) else p.stdout
            err = '\n'.join([l for l in loglines.split('\n') if l.startswith('!')][:5])
            log('  !! 圖編譯失敗：' + err)
            # 逐個重試，找出壞的片段
            if len(items) > 1:
                for it in items:
                    out.update(self._compile(pre, srcdir, [it], log))
            else:
                log('     失敗片段：' + items[0][1][:200].replace('\n', ' '))
            shutil.rmtree(tmp, ignore_errors=True)
            return out
        # 頁尺寸
        info = subprocess.run(['pdfinfo', '-f', '1', '-l', str(len(items)), pdf], capture_output=True, text=True).stdout
        sizes = re.findall(r'Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+) pts', info)
        sizes = {int(a): (float(b), float(c)) for a, b, c in sizes}
        for idx, (k, sn, mode, w) in enumerate(items, 1):
            svg = os.path.join(self.outdir, k + '.svg')
            subprocess.run(['pdftocairo', '-svg', '-f', str(idx), '-l', str(idx), pdf, svg], check=True)
            wpt, hpt = sizes.get(idx, (100, 100))
            meta = {'w': round(wpt / PT_PER_MM, 1), 'h': round(hpt / PT_PER_MM, 1)}
            json.dump(meta, open(os.path.join(self.outdir, k + '.json'), 'w'))
            out[k] = meta
        shutil.rmtree(tmp, ignore_errors=True)
        return out
