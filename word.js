// 在瀏覽器把試卷產生為 Word（.docx）：方程式轉成 Word 原生方程式，圖嵌入 SVG（可在 Word「轉換成圖形」編輯）並附 PNG 後備。
// 依賴 vendor/wordlibs.js（fflate、mathml2omml）。
'use strict';
(function () {
  const { zipSync, strToU8 } = window.WordLibs;

  // 版面（單位 twip，1 cm = 567）
  const PAGE_W = 11906, PAGE_H = 16838, MARGIN = 1134;
  const TEXT_W = PAGE_W - 2 * MARGIN;
  const NUM = 567;          // 題號縮排
  const PART = 1531;        // 分題文字開始位置
  const MARK_COL = 1000;    // 右邊留給分數的位置
  const OPT = 1134;         // 選項文字開始位置
  const EMU_PER_MM = 36000;

  const T = {
    zh: { fig: (n) => `圖 ${n}`, marks: (n) => `（${n} 分）`, total: (n) => `（共 ${n} 分）`, secA: '甲部', secB: '乙部',
      g: [['本部分取 '], ['g', 1], [' = 9.81 m s⁻²。']], ms: '評分準則', key: '答案', ans: '答案', end: '全卷完' },
    en: { fig: (n) => `Figure ${n}`, marks: (n) => `(${n} mark${n > 1 ? 's' : ''})`, total: (n) => `(${n} marks)`, secA: 'Section A', secB: 'Section B',
      g: [['Take '], ['g', 1], [' = 9.81 m s⁻² in this section.']], ms: 'Marking Scheme', key: 'Answers', ans: 'Answer', end: 'END OF PAPER' },
  };

  const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // ---------- 文字 run ----------
  function run(text, f = {}) {
    if (!text) return '';
    const rPr = [];
    if (f.b) rPr.push('<w:b/>');
    if (f.i) rPr.push('<w:i/>');
    if (f.color) rPr.push(`<w:color w:val="${f.color}"/>`);
    if (f.sz) rPr.push(`<w:sz w:val="${f.sz}"/><w:szCs w:val="${f.sz}"/>`);
    if (f.va) rPr.push(`<w:vertAlign w:val="${f.va}"/>`);
    return `<w:r>${rPr.length ? `<w:rPr>${rPr.join('')}</w:rPr>` : ''}<w:t xml:space="preserve">${esc(text)}</w:t></w:r>`;
  }
  const TAB = '<w:r><w:tab/></w:r>';
  // 分題標籤各層之間加空格：(a)(i) → (a) (i)
  const partLabel = (s) => s.split(')(').join(') (');

  function para(runs, o = {}) {
    const p = [];
    if (o.style) p.push(`<w:pStyle w:val="${o.style}"/>`);
    if (o.keepNext) p.push('<w:keepNext/>');
    if (o.keepLines) p.push('<w:keepLines/>');
    if (o.pageBreak) p.push('<w:pageBreakBefore/>');
    if (o.tabs) p.push(`<w:tabs>${o.tabs.map(([v, pos]) => `<w:tab w:val="${v}" w:pos="${pos}"/>`).join('')}</w:tabs>`);
    // 不讓行末全形標點伸出邊界；否則 Word 會壓縮題號後的 tab，令題號與文字太近
    p.push('<w:overflowPunct w:val="0"/>');
    if (o.before != null || o.after != null) p.push(`<w:spacing${o.before != null ? ` w:before="${o.before}"` : ''}${o.after != null ? ` w:after="${o.after}"` : ''}/>`);
    if (o.ind) p.push(`<w:ind w:left="${o.ind[0]}"${o.ind[2] ? ` w:right="${o.ind[2]}"` : ''}${o.ind[1] ? ` w:hanging="${o.ind[1]}"` : ''}/>`);
    if (o.jc) p.push(`<w:jc w:val="${o.jc}"/>`);
    // 段落只有一條方程式時，Word 會當作獨立方程式置中；改為靠左
    if (runs.startsWith('<m:oMath>') && runs.endsWith('</m:oMath>') && runs.indexOf('<m:oMath>', 1) < 0) runs = `<m:oMathPara><m:oMathParaPr><m:jc m:val="left"/></m:oMathParaPr>${runs}</m:oMathPara>`;
    return `<w:p>${p.length ? `<w:pPr>${p.join('')}</w:pPr>` : ''}${runs}</w:p>`;
  }

  // ---------- 方程式：MathML → Word 方程式（OMML） ----------
  // 題庫的方程式由 pandoc 產生，只用到少數元素；變數斜體，數字、運算符和單位正體
  function mr(text, upright) {
    if (!text) return '';
    return `<m:r>${upright ? '<m:rPr><m:sty m:val="p"/></m:rPr>' : ''}<m:t xml:space="preserve">${esc(text)}</m:t></m:r>`;
  }
  function mkids(el) { return [...el.children].map(mnode).join(''); }
  function marg(el) { return el ? mnode(el) : ''; }
  function mnode(el) {
    const k = [...el.children];
    switch (el.localName) {
      case 'math': case 'semantics': case 'mrow': case 'mstyle': case 'mpadded': case 'mphantom':
        return mkids(el);
      case 'annotation': case 'annotation-xml':
        return '';
      case 'mi': {
        const t = el.textContent;
        const v = el.getAttribute('mathvariant');
        return mr(t, v === 'normal' || (!v && [...t].length > 1));
      }
      case 'mn': case 'mo': case 'mtext': case 'ms':
        return mr(el.textContent, true);
      case 'mspace':
        return mr(' ', true);
      case 'mfrac':
        return `<m:f><m:num>${marg(k[0])}</m:num><m:den>${marg(k[1])}</m:den></m:f>`;
      case 'msup':
        return `<m:sSup><m:e>${marg(k[0])}</m:e><m:sup>${marg(k[1])}</m:sup></m:sSup>`;
      case 'msub':
        return `<m:sSub><m:e>${marg(k[0])}</m:e><m:sub>${marg(k[1])}</m:sub></m:sSub>`;
      case 'msubsup':
        return `<m:sSubSup><m:e>${marg(k[0])}</m:e><m:sub>${marg(k[1])}</m:sub><m:sup>${marg(k[2])}</m:sup></m:sSubSup>`;
      case 'mmultiscripts': {
        // 前置上下標（核素 ²³⁵₉₂U）：底、<mprescripts/>、下標、上標
        const i = k.findIndex((x) => x.localName === 'mprescripts');
        if (i === 1 && k.length === 4) return `<m:sPre><m:sub>${marg(k[2])}</m:sub><m:sup>${marg(k[3])}</m:sup><m:e>${marg(k[0])}</m:e></m:sPre>`;
        return mkids(el);
      }
      case 'mprescripts':
        return '';
      case 'mtd':
        return mkids(el) + mr(' ', true);
      case 'msqrt':
        return `<m:rad><m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/><m:e>${mkids(el)}</m:e></m:rad>`;
      case 'mroot':
        return `<m:rad><m:deg>${marg(k[1])}</m:deg><m:e>${marg(k[0])}</m:e></m:rad>`;
      case 'mover':
        return `<m:limUpp><m:e>${marg(k[0])}</m:e><m:lim>${marg(k[1])}</m:lim></m:limUpp>`;
      case 'munder':
        return `<m:limLow><m:e>${marg(k[0])}</m:e><m:lim>${marg(k[1])}</m:lim></m:limLow>`;
      default:
        return k.length ? mkids(el) : mr(el.textContent, true);
    }
  }
  function omml(mathEl) {
    return `<m:oMath>${mnode(mathEl)}</m:oMath>`;
  }

  // ---------- HTML 片段 → 段落／表格 ----------
  // 回傳 [{k:'p', runs}, {k:'tbl', xml}]
  function conv(html) {
    const root = new DOMParser().parseFromString(`<body>${html || ''}</body>`, 'text/html').body;
    const items = [];
    let cur = null;
    const flush = () => { if (cur !== null) { items.push({ k: 'p', runs: cur }); cur = null; } };
    const add = (x) => { cur = (cur ?? '') + x; };
    function walk(node, f) {
      for (const n of node.childNodes) {
        if (n.nodeType === 3) {
          const t = n.nodeValue.replace(/[ \t\r\n]+/g, ' ');
          if (t.trim() || cur) add(run(t, f));
          continue;
        }
        if (n.nodeType !== 1) continue;
        const tag = n.localName;
        if (tag === 'math') add(omml(n));
        else if (tag === 'em' || tag === 'i') walk(n, { ...f, i: true });
        else if (tag === 'strong' || tag === 'b') walk(n, { ...f, b: true });
        else if (tag === 'sub') walk(n, { ...f, va: 'subscript' });
        else if (tag === 'sup') walk(n, { ...f, va: 'superscript' });
        else if (tag === 'br') add('<w:r><w:br/></w:r>');
        else if (tag === 'p' || tag === 'div') { flush(); walk(n, f); flush(); }
        else if (tag === 'table') { flush(); items.push({ k: 'tbl', xml: htmlTable(n) }); }
        else if (tag === 'li') {
          // 項目符號列表（例如 C5 長題目）：每項一段，前加「•」或編號
          const ol = n.parentElement?.localName === 'ol';
          flush(); add(run(ol ? `${[...n.parentElement.children].indexOf(n) + 1}. ` : '•  ', f)); walk(n, f); flush();
        }
        else walk(n, f);
      }
    }
    walk(root, {});
    flush();
    return items;
  }

  function inlineRuns(html) {
    return conv(html).filter((x) => x.k === 'p').map((x) => x.runs).join(run(' '));
  }

  // keep：整個表格不分頁（每列都與下一列保持在同一頁）
  function table(rows, { widths, ind = NUM, header = false, borders = true, jc, keep = false } = {}) {
    const total = widths.reduce((a, b) => a + b, 0);
    const b = borders ? '<w:tblBorders><w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/><w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/></w:tblBorders>' : '';
    const tblPr = `<w:tblPr><w:tblW w:w="${total}" w:type="dxa"/>${jc ? `<w:jc w:val="${jc}"/>` : ''}${jc ? '' : `<w:tblInd w:w="${ind}" w:type="dxa"/>`}${b}<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar></w:tblPr>`;
    const grid = `<w:tblGrid>${widths.map((w) => `<w:gridCol w:w="${w}"/>`).join('')}</w:tblGrid>`;
    const trs = rows.map((cells, ri) => `<w:tr>${ri === 0 && header ? '<w:trPr><w:tblHeader/></w:trPr>' : ''}${cells.map((c, ci) => {
      const cell = typeof c === 'string' ? { runs: c } : c;
      const ps = cell.paras?.length ? cell.paras : [cell.runs || ''];
      return `<w:tc><w:tcPr><w:tcW w:w="${widths[ci]}" w:type="dxa"/></w:tcPr>${ps.map((r, pi) => para(r, { after: pi < ps.length - 1 ? 80 : 0, jc: cell.jc, keepNext: keep && ri < rows.length - 1 })).join('')}</w:tc>`;
    }).join('')}</w:tr>`).join('');
    return `<w:tbl>${tblPr}${grid}${trs}</w:tbl>`;
  }

  function htmlTable(el) {
    const trs = [...el.querySelectorAll('tr')];
    const n = Math.max(...trs.map((tr) => tr.children.length));
    // 只有一欄的是閱讀材料方框：佔滿版面、文字靠左；多欄的是數據表：置中
    const passage = n === 1;
    const rows = trs.map((tr) => [...tr.children].map((td) => ({
      paras: conv(td.localName === 'th' ? `<strong>${td.innerHTML}</strong>` : td.innerHTML)
        .filter((x) => x.k === 'p').map((x) => x.runs),
      jc: passage ? (td.localName === 'th' ? 'center' : 'both') : ({ left: 'left', right: 'right' }[td.style.textAlign] || 'center'),
    })));
    rows.forEach((r) => { while (r.length < n) r.push(''); });
    const avail = TEXT_W - NUM;
    if (passage) return table(rows, { widths: [avail], ind: NUM, header: !!el.querySelector('th') });
    // 數據表：按每欄最長內容分配欄寬（中文字算兩個字位），太闊時按比例收窄
    const textLen = (s) => [...s].reduce((a, c) => a + (c.charCodeAt(0) > 0x2E80 ? 2 : 1), 0);
    const lens = Array.from({ length: n }, (_, i) => Math.max(...trs.map((tr) => textLen(tr.children[i]?.textContent.trim() || ''))));
    let widths = lens.map((l) => Math.min(3200, Math.max(700, l * 115 + 260)));
    const tot = widths.reduce((a, b) => a + b, 0);
    if (tot > avail) widths = widths.map((w) => Math.floor(w * avail / tot));
    return table(rows, { widths, jc: 'center', header: !!el.querySelector('th') });
  }

  // 把 HTML 片段寫成段落；第一段加 prefix，最後一段加 suffix
  function blocks(html, { prefix = '', suffix = '', ind, tabs, keepNext } = {}) {
    const items = conv(html);
    if (!items.some((x) => x.k === 'p')) items.push({ k: 'p', runs: '' });
    const firstP = items.findIndex((x) => x.k === 'p');
    let lastP = -1; items.forEach((x, i) => { if (x.k === 'p') lastP = i; });
    return items.map((x, i) => {
      if (x.k === 'tbl') return x.xml + para('', { after: 0 });
      let runs = x.runs;
      if (i === firstP) runs = prefix + runs;
      else if (prefix) runs = TAB + runs; // 其後各段對齊文字
      if (i === lastP) runs += suffix;
      return para(runs, { ind, tabs, keepNext });
    }).join('');
  }

  // ---------- 圖 ----------
  async function svgToPng(svgText, wmm, hmm) {
    const px = 300 / 25.4;
    const W = Math.max(1, Math.round(wmm * px)), H = Math.max(1, Math.round(hmm * px));
    const bytes = new TextEncoder().encode(svgText);
    let bin = '';
    for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
    const img = new Image();
    img.src = 'data:image/svg+xml;base64,' + btoa(bin);
    await img.decode();
    const c = document.createElement('canvas');
    c.width = W; c.height = H;
    const ctx = c.getContext('2d');
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, W, H);
    ctx.drawImage(img, 0, 0, W, H);
    // 用同步的 toDataURL：toBlob 在背景分頁會被瀏覽器延遲
    const b64 = atob(c.toDataURL('image/png').split(',')[1]);
    const out = new Uint8Array(b64.length);
    for (let i = 0; i < b64.length; i++) out[i] = b64.charCodeAt(i);
    return out;
  }

  class Media {
    constructor() { this.map = new Map(); this.n = 0; this.files = {}; this.rels = []; }
    async add(f) {
      if (!f || !f.src || this.map.has(f.src)) return;
      const svg = window.EX.getSvg(f.src);
      if (!svg) return;
      const k = ++this.n;
      const png = await svgToPng(svg, f.w, f.h);
      this.files[`word/media/fig${k}.svg`] = strToU8(svg);
      this.files[`word/media/fig${k}.png`] = png;
      this.rels.push(`<Relationship Id="rImgP${k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/fig${k}.png"/>`);
      this.rels.push(`<Relationship Id="rImgS${k}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/fig${k}.svg"/>`);
      this.map.set(f.src, { k, w: f.w, h: f.h });
    }
    xml(f, id) {
      const m = this.map.get(f.src);
      if (!m) return run('[圖]');
      // f 可帶較小的 w、h（例如評卷表格內的圖），否則用原尺寸
      let cx = Math.round((f.w || m.w) * EMU_PER_MM), cy = Math.round((f.h || m.h) * EMU_PER_MM);
      const maxW = (TEXT_W - NUM) / 567 * 10 * EMU_PER_MM; // 不超出版面
      if (cx > maxW) { cy = Math.round(cy * maxW / cx); cx = Math.round(maxW); }
      return `<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="${cx}" cy="${cy}"/><wp:docPr id="${id}" name="圖 ${id}"/><wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr><a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="${id}" name="fig${m.k}.png"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rImgP${m.k}"><a:extLst><a:ext uri="{96DAC541-7B7A-43D3-8B79-37D633B846F1}"><asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="rImgS${m.k}"/></a:ext></a:extLst></a:blip><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="${cx}" cy="${cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>`;
    }
  }


  // ---------- 練習卷 ----------
  // 答題橫線：用 tab 的底線 leader（相連段落的下框線會被 Word 合併成一個方框，所以不用框線）
  const LINE_P = (n) => Array.from({ length: n }, () => `<w:p><w:pPr><w:tabs><w:tab w:val="right" w:leader="underscore" w:pos="${TEXT_W}"/></w:tabs><w:spacing w:before="220" w:after="0"/><w:ind w:left="${PART}"/></w:pPr><w:r><w:rPr><w:color w:val="8A8A8A"/></w:rPr><w:tab/></w:r></w:p>`).join('');
  const TX = {
    zh: { ans: '答案', marks: (n) => `（${n} 分）`, total: (n) => `（共 ${n} 分）`, info: '姓名：＿＿＿＿＿＿＿＿　班別：＿＿＿＿　學號：＿＿＿　日期：＿＿＿＿＿＿', sol: '答案／步驟', mk: '分' },
    en: { ans: 'Answers', marks: (n) => `(${n} mark${n > 1 ? 's' : ''})`, total: (n) => `(${n} marks)`, info: 'Name: ________________   Class: ______   No.: _____   Date: __________', sol: 'Answer / working', mk: 'Mark' },
  };

  function buildEx({ title, qs, lang, mode, opt, media }) {
    const t = TX[lang];
    const body = [];
    let picId = 0;
    const numTabs = [['left', NUM]];
    const figPara = (f, keep) => para(media.xml(f, ++picId), { jc: 'center', keepNext: !!f.cap || keep, before: 60, after: f.cap ? 0 : 60 })
      + (f.cap ? para(run(f.cap, { sz: 20 }), { jc: 'center', after: 120 }) : '');
    // 一組 block 寫成段落；第一段文字加 prefix
    const blockList = (bl, { prefix = '', suffix = '', ind = [NUM, NUM], tabs = numTabs, keepNext = false } = {}) => {
      let out = '';
      let first = true;
      const lastH = bl.map((b, i) => (b.t === 'h' ? i : -1)).filter((i) => i >= 0).pop();
      bl.forEach((b, i) => {
        if (b.t === 'fig') { out += figPara(b, keepNext); return; }
        out += blocks(b.html, { prefix: first ? prefix : '', suffix: i === lastH ? suffix : '', ind, tabs, keepNext });
        first = false;
      });
      if (first && prefix) out = para(prefix + suffix, { ind, tabs, keepNext: true }) + out;
      return out;
    };
    body.push(para(run(title + (mode === 'a' ? (title ? ' — ' : '') + t.ans : '')), { style: 'Title' }));
    if (mode === 'q' && opt.info) body.push(para(run(t.info), { after: 240 }));
    for (const q of qs) {
      const pre = run(`${q.n}.`, { b: true }) + TAB;
      if (mode === 'q') {
        body.push(blockList(q.body, { prefix: pre, keepNext: true }));
        if (q.options) q.options.forEach((o, k) => body.push(para(run(`${'ABCD'[k]}.`) + TAB + inlineRuns(o), { ind: [OPT + NUM, NUM], tabs: [['left', OPT + NUM]], keepNext: k < 3, after: 40 })));
        if (q.parts) {
          const partTabs = [['left', PART], ['right', TEXT_W]];
          q.parts.forEach((p) => {
            body.push(blockList(p.body, { prefix: (p.label ? run(partLabel(p.label)) : '') + TAB, suffix: p.marks ? TAB + run(t.marks(p.marks)) : '', ind: [PART, PART - NUM, MARK_COL], tabs: partTabs }));
            if (opt.lines && p.lines) body.push(LINE_P(p.lines));
          });
          if (q.marks) body.push(para(run(t.total(q.marks), { b: true }), { jc: 'right', after: 120 }));
        } else if (opt.lines && q.lines) body.push(LINE_P(q.lines));
        body.push(para('', { after: 160 }));
      } else {
        if (q.kind === 'MC') {
          body.push(para(pre + run(q.answer || '—', { b: true }), { tabs: numTabs, keepNext: true, after: 40 }));
          if (q.ans?.length) body.push(blockList(q.ans, {}));
        } else if (q.ms) {
          body.push(para(pre + run(q.marks ? t.total(q.marks) : '', { color: '666666', sz: 18 }), { tabs: numTabs, keepNext: true, before: 120 }));
          const W = [900, TEXT_W - NUM - 900 - 800, 800];
          const rows = [[{ runs: run('', { b: true }) }, { runs: run(t.sol, { b: true }), jc: 'center' }, { runs: run(t.mk, { b: true }), jc: 'center' }]];
          for (const r of q.ms.rows) {
            if (r.fig) { rows.push([{ runs: run(r.label || '') }, { runs: media.xml({ ...r.fig, ...(r.fig.w > 110 ? { w: 110, h: r.fig.h * 110 / r.fig.w } : {}) }, ++picId), jc: 'center' }, { runs: run(r.mark, { b: true }), jc: 'center' }]); continue; }
            const ps = conv(r.sol).filter((x) => x.k === 'p').map((x) => x.runs);
            rows.push([{ runs: run(r.label || '') }, { paras: ps.length ? ps : [''] }, { runs: run(r.mark || '', { b: true }), jc: 'center' }]);
          }
          body.push(table(rows, { widths: W, header: true }));
          for (const f of q.ms.figs || []) body.push(figPara(f));
        } else {
          body.push(blockList(q.ans?.length ? q.ans : [{ t: 'h', html: '<p>—</p>' }], { prefix: pre }));
        }
        body.push(para('', { after: 100 }));
      }
    }
    return body.join('');
  }

  // ---------- 打包 ----------
  const NS = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/picture"';

  function styles(lang) {
    const rf = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="PMingLiU" w:cs="Times New Roman"/>';
    return `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:styles xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:docDefaults><w:rPrDefault><w:rPr>${rf}<w:sz w:val="22"/><w:szCs w:val="22"/><w:lang w:val="en-GB" w:eastAsia="zh-HK"/></w:rPr></w:rPrDefault>
<w:pPrDefault><w:pPr><w:spacing w:after="80" w:line="276" w:lineRule="auto"/></w:pPr></w:pPrDefault></w:docDefaults>
<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:qFormat/></w:style>
<w:style w:type="paragraph" w:styleId="Title"><w:name w:val="Title"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:spacing w:after="240"/><w:jc w:val="center"/></w:pPr><w:rPr><w:b/><w:sz w:val="32"/><w:szCs w:val="32"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="Heading1"><w:name w:val="heading 1"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:qFormat/><w:pPr><w:keepNext/><w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="000000"/></w:pBdr><w:spacing w:before="240" w:after="160"/><w:outlineLvl w:val="0"/></w:pPr><w:rPr><w:b/><w:sz w:val="26"/><w:szCs w:val="26"/></w:rPr></w:style>
<w:style w:type="table" w:default="1" w:styleId="TableNormal"><w:name w:val="Normal Table"/><w:tblPr><w:tblInd w:w="0" w:type="dxa"/><w:tblCellMar><w:top w:w="0" w:type="dxa"/><w:left w:w="108" w:type="dxa"/><w:bottom w:w="0" w:type="dxa"/><w:right w:w="108" w:type="dxa"/></w:tblCellMar></w:tblPr></w:style>
</w:styles>`;
  }

  function pack(bodyXml, media, lang, title) {
    const doc = `<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<w:document ${NS}><w:body>${bodyXml}<w:sectPr><w:pgSz w:w="${PAGE_W}" w:h="${PAGE_H}"/><w:pgMar w:top="${MARGIN}" w:right="${MARGIN}" w:bottom="${MARGIN}" w:left="${MARGIN}" w:header="567" w:footer="567" w:gutter="0"/></w:sectPr></w:body></w:document>`;
    const files = {
      '[Content_Types].xml': strToU8(`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="svg" ContentType="image/svg+xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/><Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/><Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/></Types>`),
      '_rels/.rels': strToU8(`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/><Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/></Relationships>`),
      'docProps/core.xml': strToU8(`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>${esc(title)}</dc:title><dc:creator>物理題庫</dc:creator><dcterms:created xsi:type="dcterms:W3CDTF">${new Date().toISOString().replace(/\.\d+Z$/, 'Z')}</dcterms:created></cp:coreProperties>`),
      'word/document.xml': strToU8(doc),
      'word/styles.xml': strToU8(styles(lang)),
      'word/_rels/document.xml.rels': strToU8(`<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rStyles" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>${media.rels.join('')}</Relationships>`),
      ...media.files,
    };
    return zipSync(files, { level: 6 });
  }


  async function makeEx({ title, qs, lang, mode, opt }) {
    const media = new Media();
    const all = [];
    const grab = (bl) => (bl || []).forEach((b) => b.t === 'fig' && all.push(b));
    for (const q of qs) {
      if (mode === 'q') { grab(q.body); (q.parts || []).forEach((p) => grab(p.body)); }
      else { grab(q.ans); if (q.ms) { q.ms.rows.forEach((r) => r.fig && all.push(r.fig)); grab(q.ms.figs); } }
    }
    for (const f of all) await media.add(f);
    return pack(buildEx({ title, qs, lang, mode, opt, media }), media, lang, title);
  }
  window.ExWord = { makeEx };
})();
