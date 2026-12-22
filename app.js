'use strict';
{
const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const SRC = {
  qb: { zh: '題庫', en: 'Question bank', c: '#0b4f8a' },
  pp: { zh: '歷屆試題針對性練習', en: 'Past-paper targeted practice', c: '#c1121f' },
  drill: { zh: '考試技巧專項操練', en: 'Exam-skill drill', c: '#2e7d4f' },
  calc: { zh: '運算練習', en: 'Calculation practice', c: '#7a4fb0' },
  gen: { zh: '新增練習題', en: 'New practice questions', c: '#b5651d' },
};
const DIFF = { 1: { zh: '易', en: 'Easy' }, 2: { zh: '中', en: 'Medium' }, 3: { zh: '難', en: 'Hard' }, 0: { zh: '未分級', en: 'Unrated' } };
const KIND = { MC: { zh: '多項選擇', en: 'MC' }, SQ: { zh: '短題目／結構題', en: 'Structured' }, LQ: { zh: '長題目', en: 'Long question' }, S: { zh: '短題（計算／填寫）', en: 'Short item' }, T: { zh: '表格題', en: 'Table item' } };
const PAGE = 40;

const S = { lang: 'zh', index: null, data: {}, ch: '', src: new Set(Object.keys(SRC)), kinds: new Set(Object.keys(KIND)), sets: null, diffs: new Set(['0', '1', '2', '3']), q: '', shown: PAGE,
  basket: [], bch: {}, title: '', opt: { info: true, lines: true, olang: 'cur', opart: 'both' }, pmode: 'q' };
const byId = new Map();
const figs = {};
window.EX = { getSvg: (src) => figs[src] };

// ---------- 記憶 ----------
const KEY = 'ex.state.v1';
function save() {
  const st = { basket: S.basket, bch: S.bch, title: S.title, opt: S.opt, lang: S.lang, ch: S.ch };
  try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* 無法儲存 */ }
  window.claude?.hot?.snapshot?.(() => st);
}
function restore(st) {
  if (!st) { try { st = JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { st = null; } }
  if (!st) return;
  S.basket = Array.isArray(st.basket) ? st.basket : [];
  S.bch = st.bch && typeof st.bch === 'object' ? st.bch : {};
  S.title = st.title || ''; S.opt = { ...S.opt, ...(st.opt || {}) }; S.lang = st.lang === 'en' ? 'en' : 'zh'; S.ch = st.ch || '';
}

// ---------- 載入 ----------
async function fetchGz(url, onProg) {
  const r = await fetch(url);
  if (!r.ok) throw new Error(url + ' ' + r.status);
  const reader = r.body.getReader();
  const chunks = []; let got = 0;
  for (;;) { const { done, value } = await reader.read(); if (done) break; chunks.push(value); got += value.length; onProg?.(got); }
  const b64 = new TextDecoder().decode(await new Blob(chunks).arrayBuffer());
  const bin = atob(b64.trim());
  const u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  const ds = new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'));
  return JSON.parse(await new Response(ds).text());
}
async function loadCh(ch) {
  if (S.data[ch]) return S.data[ch];
  const info = S.index.chapters.find((c) => c.ch === ch);
  $('#load').hidden = false;
  const d = await fetchGz('data/' + ch + '.gz.txt', (b) => { $('#load').textContent = `正在下載 ${ch} 題目資料… ${(b / 1048576).toFixed(1)} / ${(info.bytes / 1048576).toFixed(1)} MB`; });
  Object.assign(figs, d.figs);
  d.questions.forEach((q) => byId.set(q.id, q));
  S.data[ch] = d;
  $('#load').hidden = true;
  return d;
}

// ---------- 題目顯示 ----------
const T = (o) => (o ? (o[S.lang] || o.zh || '') : '');
const L = (q, f) => (q[f] ? (q[f][S.lang] ?? q[f].zh) : null);
const hasLang = (q) => S.lang === 'zh' || (q.body && q.body.en);
function figImg(b, scale = 1) {
  const svg = figs[b.src];
  if (!svg) return '<p>[圖]</p>';
  const url = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
  return `<img alt="" src="${url}" style="width:${(b.w * scale).toFixed(1)}mm;aspect-ratio:${b.w}/${b.h}">`;
}
function blocksHtml(bl, scale) {
  return (bl || []).map((b) => (b.t === 'fig' ? figImg(b, scale) + (b.cap ? `<div class="cap" style="text-align:center;font-size:13px">${esc(b.cap)}</div>` : '') : b.html)).join('');
}
function cardBody(q) {
  let h = `<div class="qb">${blocksHtml(L(q, 'body'), 0.9)}`;
  const op = L(q, 'options');
  if (op) h += `<div class="opts">${op.map((o, k) => `<div><b>${'ABCD'[k]}</b>${o}</div>`).join('')}</div>`;
  for (const p of q.parts || []) h += `<div class="pt"><span class="l">${esc(p.label)}</span><div style="flex:1">${blocksHtml(p.body[S.lang] || p.body.zh, 0.9)}</div><span class="m">${p.marks ? p.marks + (S.lang === 'zh' ? ' 分' : ' m') : ''}</span></div>`;
  return h + '</div>';
}
function ansHtml(q) {
  let h = '';
  if (q.kind === 'MC' && q.answer) h += `<p><b>${S.lang === 'zh' ? '答案' : 'Answer'}：${esc(q.answer)}</b></p>`;
  const ms = L(q, 'ms');
  if (ms) {
    h += '<table>' + ms.rows.map((r) => `<tr><td>${esc(r.label)}</td><td>${r.fig ? figImg(r.fig, 0.8) : r.sol}</td><td>${esc(r.mark)}</td></tr>`).join('') + '</table>' + blocksHtml(ms.figs, 0.8);
  }
  h += blocksHtml(L(q, 'ans'), 0.85);
  return h || '<p>（沒有答案）</p>';
}
function qText(q) {
  const bl = L(q, 'body') || [];
  const h = bl.filter((b) => b.t === 'h').map((b) => b.html).join(' ');
  return new DOMParser().parseFromString(h, 'text/html').body.textContent.replace(/\s+/g, ' ').trim();
}

// ---------- 篩選 ----------
function chQs() { return S.data[S.ch]?.questions || []; }
function filtered() {
  const kw = S.q.trim().toLowerCase();
  return chQs().filter((q) => S.src.has(q.src) && S.kinds.has(q.kind) && S.diffs.has(String(q.diff || 0)) && (!S.sets || S.sets.has(q.set)) &&
    (!kw || q.id.toLowerCase().includes(kw) || (q.cf || '').toLowerCase().includes(kw) || qText(q).toLowerCase().includes(kw) || T(q.setTitle).toLowerCase().includes(kw)));
}
function renderFilters() {
  const qs = chQs();
  const cnt = (f) => qs.filter(f).length;
  $('#srcs').innerHTML = Object.entries(SRC).map(([k, v]) => `<label class="ck"><input type="checkbox" data-src="${k}" ${S.src.has(k) ? 'checked' : ''}><span class="dot" style="background:${v.c}"></span>${esc(v[S.lang])}<span class="n">${cnt((q) => q.src === k)}</span></label>`).join('');
  $('#kinds').innerHTML = Object.entries(KIND).filter(([k]) => cnt((q) => q.kind === k)).map(([k, v]) => `<label class="ck"><input type="checkbox" data-kind="${k}" ${S.kinds.has(k) ? 'checked' : ''}>${esc(v[S.lang])}<span class="n">${cnt((q) => q.kind === k)}</span></label>`).join('');
  $('#diffs').innerHTML = Object.entries(DIFF).filter(([k]) => cnt((q) => String(q.diff || 0) === k)).map(([k, v]) => `<label class="ck"><input type="checkbox" data-diff="${k}" ${S.diffs.has(k) ? 'checked' : ''}>${esc(v[S.lang])}<span class="n">${cnt((q) => String(q.diff || 0) === k)}</span></label>`).join('');
  const sets = (S.data[S.ch]?.sets || []).filter((s) => S.src.has(s.src));
  $('#sets').innerHTML = sets.map((s) => `<label class="ck"><input type="checkbox" data-set="${esc(s.id)}" ${!S.sets || S.sets.has(s.id) ? 'checked' : ''}><span class="dot" style="background:${SRC[s.src].c}"></span>${esc(T(s.title) || s.id)}<span class="n">${s.n}</span></label>`).join('');
}
function renderList() {
  const qs = filtered();
  $('#lh').textContent = `${S.ch}　${T(S.index.chapters.find((c) => c.ch === S.ch)?.name)}`;
  $('#lc').textContent = S.lang === 'zh' ? `符合 ${qs.length} 題` : `${qs.length} questions`;
  const inB = new Set(S.basket);
  const open = $('#showans').checked;
  $('#cards').innerHTML = qs.length ? qs.slice(0, S.shown).map((q) => `<article class="card${inB.has(q.id) ? ' in' : ''}" data-id="${esc(q.id)}">
    <div class="ct"><span class="tag" style="background:${SRC[q.src].c}">${esc(SRC[q.src][S.lang])}</span><span>${esc(T(q.setTitle) || '')}${q.stage && T(q.stage) ? ' · ' + esc(T(q.stage)) : ''}</span>
    <span>${esc(KIND[q.kind]?.[S.lang] || q.kind)}${q.marks > 1 ? ` · ${q.marks} 分` : ''}${q.cf ? ' · 仿 ' + esc(q.cf) : ''}${q.diff ? ' · ' + esc(DIFF[q.diff][S.lang]) : ''}${hasLang(q) ? '' : ' · 只有中文'}</span><span class="sp"></span><span>${esc(q.id)}</span>
    <button class="add" aria-label="${inB.has(q.id) ? '移出練習' : '加入練習'}">${inB.has(q.id) ? '✓' : '+'}</button></div>
    ${cardBody(q)}<details class="an"${open ? ' open' : ''}><summary>${S.lang === 'zh' ? '答案' : 'Answer'}</summary><div class="ans">${ansHtml(q)}</div></details></article>`).join('')
    : `<div class="empty">${S.lang === 'zh' ? '沒有符合的題目，試放寬篩選。' : 'No questions match.'}</div>`;
  $('#more').hidden = qs.length <= S.shown;
}
function renderBasket() {
  $('#bt').value = S.title;
  const qs = S.basket.map((id) => byId.get(id)).filter(Boolean);
  $('#bl').innerHTML = qs.length ? qs.map((q, i) => `<div class="bi" data-id="${esc(q.id)}"><span class="no">${i + 1}.</span><span class="tag" style="background:${SRC[q.src].c};font-size:11px">${esc(q.kind)}</span><span class="tx" title="${esc(qText(q))}">${esc(qText(q) || q.id)}</span><button data-a="up" aria-label="上移">↑</button><button data-a="dn" aria-label="下移">↓</button><button data-a="rm" aria-label="移除">×</button></div>`).join('')
    : `<div class="empty" style="padding:20px 6px">${S.lang === 'zh' ? '在左邊按「+」加入題目。' : 'Press + to add questions.'}</div>`;
  const mc = qs.filter((q) => q.kind === 'MC').length;
  const marks = qs.reduce((a, q) => a + (q.kind === 'MC' ? 0 : q.marks || 0), 0);
  $('#bsum').textContent = qs.length ? `共 ${qs.length} 題：MC ${mc} 題${marks ? `，其餘 ${marks} 分` : ''}` : '';
  ['#dw', '#dp', '#pv', '#clr', '#mcfirst'].forEach((s) => { $(s).disabled = !qs.length; });
  $('#oinfo').checked = S.opt.info; $('#olines').checked = S.opt.lines; $('#olang').value = S.opt.olang; $('#opart').value = S.opt.opart;
}
function renderAll() {
  $('#lzh').setAttribute('aria-pressed', S.lang === 'zh'); $('#len').setAttribute('aria-pressed', S.lang === 'en');
  const tot = S.index.chapters.reduce((a, c) => a + c.n, 0);
  $('#stat').textContent = `${S.index.chapters.length} 章　共 ${tot} 題　·　選題後輸出 Word 及 PDF`;
  renderFilters(); renderList(); renderBasket();
}

// ---------- 輸出用：按題號整理 ----------
function prep(q, n, lang) {
  const pick = (f) => (q[f] ? (q[f][lang] ?? q[f].zh) : null);
  let o = { n, kind: q.kind, marks: q.marks, answer: q.answer, lines: q.lines || 0, body: pick('body') || [], options: pick('options'),
    parts: q.parts ? q.parts.map((p) => ({ label: p.label, marks: p.marks, lines: Math.max(1, p.lines || p.marks || 1), body: p.body[lang] ?? p.body.zh })) : null,
    ans: pick('ans') || [], ms: pick('ms') };
  if (q.kind === 'S' || q.kind === 'T') o.lines = q.lines || 0;
  // 針對性練習的圖號「圖 13.1」改為卷內題號「圖 n.1」
  const m = q.src === 'pp' && /-Q(\d+)$/.exec(q.id);
  if (m) {
    const k = String(+m[1]);
    const rx = new RegExp(`(圖|Figure|Fig\\.)(\\s*)${k}\\.(\\d)`, 'g');
    const fix = (x) => (typeof x === 'string' ? x.replace(rx, `$1$2${n}.$3`) : Array.isArray(x) ? x.map(fix) : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([a, b]) => [a, a === 'src' ? b : fix(b)])) : x);
    o = fix(o);
  }
  return o;
}
window.__prep = (l) => prepAll(l);
function prepAll(lang) { return S.basket.map((id) => byId.get(id)).filter(Boolean).map((q, i) => prep(q, i + 1, lang)); }

// ---------- 紙本版面（預覽及 PDF） ----------
const PX_MM = 96 / 25.4;
function pfig(b) { return `<div class="fg">${figImg(b)}${b.cap ? `<div class="cap">${esc(b.cap)}</div>` : ''}</div>`; }
function pblocks(bl) { return (bl || []).map((b) => (b.t === 'fig' ? pfig(b) : b.html)).join(''); }
const LN = (n) => '<div class="ln"></div>'.repeat(n);
function atoms(qs, mode, lang, title) {
  const zh = lang === 'zh';
  const out = [`<div class="tt">${esc(title || (zh ? '練習' : 'Exercise'))}${mode === 'a' ? (zh ? ' — 答案' : ' — Answers') : ''}</div>`];
  if (mode === 'q' && S.opt.info) out.push(`<div class="inf">${zh ? '姓名：＿＿＿＿＿＿＿＿　班別：＿＿＿＿　學號：＿＿＿　日期：＿＿＿＿＿＿' : 'Name: ________________&nbsp;&nbsp; Class: ______&nbsp;&nbsp; No.: _____&nbsp;&nbsp; Date: __________'}</div>`);
  for (const q of qs) {
    if (mode === 'q') {
      let h = `<div class="q"><div class="nb">${q.n}.</div><div class="qx">${pblocks(q.body)}`;
      if (q.options) h += q.options.map((o, k) => `<div class="op"><b>${'ABCD'[k]}.</b><div>${o}</div></div>`).join('');
      if (!q.parts && S.opt.lines && q.lines) h += `<div class="qb">${LN(q.lines)}</div>`;
      h += '</div></div>';
      out.push(h);
      (q.parts || []).forEach((p, i) => {
        let ph = `<div class="pa"><div class="lb">${esc(p.label)}</div><div class="px">${pblocks(p.body)}</div><div class="mk">${p.marks ? (zh ? `（${p.marks} 分）` : `(${p.marks} mark${p.marks > 1 ? 's' : ''})`) : ''}</div></div>`;
        if (S.opt.lines) ph += LN(p.lines);
        if (i === q.parts.length - 1 && q.marks) ph += `<div class="tot">${zh ? `（共 ${q.marks} 分）` : `(${q.marks} marks)`}</div>`;
        out.push(ph);
      });
    } else {
      let h = `<div class="q"><div class="nb">${q.n}.</div><div class="qx">`;
      if (q.kind === 'MC') h += `<p><b>${esc(q.answer || '—')}</b></p>` + pblocks(q.ans);
      else if (q.ms) h += `<table class="ms"><tr><th></th><th>${zh ? '答案／步驟' : 'Answer / working'}</th><th>${zh ? '分' : 'Mark'}</th></tr>` + q.ms.rows.map((r) => `<tr><td>${esc(r.label)}</td><td>${r.fig ? figImg(r.fig) : r.sol}</td><td>${esc(r.mark)}</td></tr>`).join('') + '</table>' + pblocks(q.ms.figs);
      else h += pblocks(q.ans) || '<p>—</p>';
      out.push(h.replace('<div class="q">', '<div class="q qa">') + '</div></div>');
    }
  }
  return out;
}
function paginate(list) {
  const meas = $('#meas');
  const H = 1123 - 68 - 40 - 34;
  meas.innerHTML = list.map((h) => `<div class="atom">${h}</div>`).join('');
  const hs = [...meas.children].map((el) => { const cs = getComputedStyle(el.firstElementChild || el); return el.getBoundingClientRect().height + (parseFloat(cs.marginTop) || 0); });
  const pages = [[]]; let used = 0;
  list.forEach((h, i) => {
    if (used + hs[i] > H && pages[pages.length - 1].length) { pages.push([]); used = 0; }
    pages[pages.length - 1].push(h); used += hs[i];
  });
  meas.innerHTML = '';
  return pages.map((p, i) => `<div class="pg paper">${p.join('')}<div class="ft">${i + 1} / ${pages.length}</div></div>`);
}
async function waitImgs(root) { await Promise.all([...root.querySelectorAll('img')].map((im) => (im.complete ? 0 : new Promise((r) => { im.onload = im.onerror = r; })))); }
async function showPreview() {
  const lang = S.opt.olang === 'en' || (S.opt.olang === 'cur' && S.lang === 'en') ? 'en' : 'zh';
  $('#pvw').hidden = false;
  $('#pq').setAttribute('aria-pressed', S.pmode === 'q'); $('#pa').setAttribute('aria-pressed', S.pmode === 'a');
  $('#pages').innerHTML = '<p style="color:#fff;text-align:center">排版中…</p>';
  const meas = $('#meas');
  meas.innerHTML = atoms(prepAll(lang), S.pmode, lang, S.title).join(''); await waitImgs(meas);
  $('#pages').innerHTML = paginate(atoms(prepAll(lang), S.pmode, lang, S.title)).join('');
  fitPages();
}
function fitPages() {
  const w = $('#pages').clientWidth - 20;
  const s = Math.min(1, w / 794);
  document.querySelectorAll('#pages .pg').forEach((p) => { p.style.transform = s < 1 ? `scale(${s})` : ''; p.style.marginBottom = s < 1 ? `${18 - 1123 * (1 - s)}px` : ''; });
}

// ---------- 下載 ----------
let DL = null;
const fname = (lang, mode, ext) => `${(S.title || '練習').replace(/[\\/:*?"<>|#&']+/g, ' ').trim()}${mode === 'a' ? (lang === 'zh' ? ' 答案' : ' Answers') : ''}${S.opt.olang === 'both' ? (lang === 'zh' ? ' 中文' : ' English') : ''}.${ext}`;
function jobs() {
  const langs = S.opt.olang === 'both' ? ['zh', 'en'] : [S.opt.olang === 'cur' ? S.lang : S.opt.olang];
  const modes = S.opt.opart === 'both' ? ['q', 'a'] : [S.opt.opart];
  return langs.flatMap((l) => modes.map((m) => [l, m]));
}
function msg(t, err) { $('#msg').textContent = t; $('#msg').className = err ? 'err' : ''; }
async function saveFile(name, data) {
  if (!DL) {
    // 不在 claude.ai 內（例如 Vercel）：用瀏覽器一般下載
    if (window.claude) { msg('這個檢視不能下載檔案（請在 claude.ai 開啟此頁）。', true); return false; }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(data instanceof Blob ? data : new Blob([data]));
    a.download = name; document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 60000);
    return true;
  }
  try { await DL.save({ filename: name, data }); return true; }
  catch (e) { if (e?.code === 'declined') msg('已取消下載。'); else msg('下載失敗：' + (e?.message || e?.code || e), true); return false; }
}
async function doWord() {
  let ok = 0;
  for (const [lang, mode] of jobs()) {
    msg(`正在產生 Word（${lang === 'zh' ? '中文' : '英文'}${mode === 'a' ? '答案' : '題目'}）…`);
    const bytes = await window.ExWord.makeEx({ title: S.title || (lang === 'zh' ? '練習' : 'Exercise'), qs: prepAll(lang), lang, mode, opt: S.opt });
    if (await saveFile(fname(lang, mode, 'docx'), new Blob([bytes]))) ok++;
  }
  if (ok) msg(`已下載 ${ok} 個 Word 檔。`);
}
async function makePdf(lang, mode, host, onPage) {
  const meas = $('#meas');
  meas.innerHTML = atoms(prepAll(lang), mode, lang, S.title).join(''); await waitImgs(meas);
  host.innerHTML = paginate(atoms(prepAll(lang), mode, lang, S.title)).join('');
  await waitImgs(host);
  const pdf = new window.jspdf.jsPDF({ unit: 'mm', format: 'a4' });
  const pgs = [...host.children];
  for (let i = 0; i < pgs.length; i++) {
    onPage?.(i + 1, pgs.length);
    const url = await window.htmlToImage.toJpeg(pgs[i], { pixelRatio: 2.5, quality: 0.92, backgroundColor: '#ffffff', width: 794, height: 1123, skipFonts: true, style: { margin: '0', transform: 'none', boxShadow: 'none' } });
    if (i) pdf.addPage();
    pdf.addImage(url, 'JPEG', 0, 0, 210, 297);
  }
  return pdf.output('blob');
}
window.__makePdf = async (lang, mode) => { const h = document.createElement('div'); h.style.cssText = 'position:fixed;left:-12000px;top:0'; document.body.appendChild(h); try { return await makePdf(lang, mode, h); } finally { h.remove(); } };
async function doPdf() {
  if (!window.htmlToImage || !window.jspdf) { msg('PDF 工具未能載入，請重新整理頁面。', true); return; }
  let ok = 0;
  const host = document.createElement('div');
  host.style.cssText = 'position:fixed;left:-12000px;top:0';
  document.body.appendChild(host);
  try {
    for (const [lang, mode] of jobs()) {
      const blob = await makePdf(lang, mode, host, (i, n) => msg(`正在產生 PDF（${lang === 'zh' ? '中文' : '英文'}${mode === 'a' ? '答案' : '題目'}）第 ${i} / ${n} 頁…`));
      if (await saveFile(fname(lang, mode, 'pdf'), blob)) ok++;
    }
  } catch (e) { msg('PDF 產生失敗：' + (e?.message || e), true); }
  host.remove();
  if (ok) msg(`已下載 ${ok} 個 PDF 檔。`);
}

// ---------- 事件 ----------
function toggle(id) {
  const i = S.basket.indexOf(id);
  if (i >= 0) S.basket.splice(i, 1); else { S.basket.push(id); S.bch[id] = byId.get(id)?.ch || S.ch; }
  save(); renderBasket();
  const c = document.querySelector(`.card[data-id="${CSS.escape(id)}"]`);
  if (c) { const on = S.basket.includes(id); c.classList.toggle('in', on); const b = c.querySelector('.add'); b.textContent = on ? '✓' : '+'; b.setAttribute('aria-label', on ? '移出練習' : '加入練習'); }
}
function bind() {
  $('#lzh').onclick = () => { S.lang = 'zh'; save(); renderAll(); };
  $('#len').onclick = () => { S.lang = 'en'; save(); renderAll(); };
  $('#ch').onchange = async (e) => { S.ch = e.target.value; S.sets = null; S.shown = PAGE; await loadCh(S.ch); save(); renderAll(); };
  let tq; $('#q').oninput = (e) => { clearTimeout(tq); tq = setTimeout(() => { S.q = e.target.value; S.shown = PAGE; renderList(); }, 200); };
  $('#flt').addEventListener('change', (e) => {
    const t = e.target;
    if (t.dataset.src) { t.checked ? S.src.add(t.dataset.src) : S.src.delete(t.dataset.src); renderFilters(); }
    if (t.dataset.kind) t.checked ? S.kinds.add(t.dataset.kind) : S.kinds.delete(t.dataset.kind);
    if (t.dataset.diff) t.checked ? S.diffs.add(t.dataset.diff) : S.diffs.delete(t.dataset.diff);
    if (t.dataset.set) {
      if (!S.sets) S.sets = new Set((S.data[S.ch]?.sets || []).map((s) => s.id));
      t.checked ? S.sets.add(t.dataset.set) : S.sets.delete(t.dataset.set);
    }
    S.shown = PAGE; renderList();
  });
  $('#setall').onclick = () => { const all = !S.sets || S.sets.size === (S.data[S.ch]?.sets || []).length; S.sets = all ? new Set() : null; renderFilters(); renderList(); $('#setall').textContent = all ? '全選' : '全不選'; };
  $('#cards').addEventListener('click', (e) => { const b = e.target.closest('.add'); if (b) toggle(b.closest('.card').dataset.id); });
  $('#more').onclick = () => { S.shown += PAGE; renderList(); };
  $('#showans').onchange = () => document.querySelectorAll('details.an').forEach((d) => { d.open = $('#showans').checked; });
  $('#rand').onclick = () => {
    const n = Math.max(1, Math.min(50, +$('#rn').value || 5));
    const pool = filtered().filter((q) => !S.basket.includes(q.id) && hasLang(q));
    for (let i = 0; i < n && pool.length; i++) { const q = pool.splice(Math.floor(Math.random() * pool.length), 1)[0]; S.basket.push(q.id); S.bch[q.id] = q.ch; }
    save(); renderBasket(); renderList();
  };
  $('#bl').addEventListener('click', (e) => {
    const b = e.target.closest('button'); if (!b) return;
    const id = b.closest('.bi').dataset.id; const i = S.basket.indexOf(id);
    if (b.dataset.a === 'rm') { toggle(id); return; }
    const j = b.dataset.a === 'up' ? i - 1 : i + 1;
    if (j < 0 || j >= S.basket.length) return;
    [S.basket[i], S.basket[j]] = [S.basket[j], S.basket[i]];
    save(); renderBasket();
  });
  $('#bt').oninput = (e) => { S.title = e.target.value; save(); };
  $('#mcfirst').onclick = () => { const mc = (id) => (byId.get(id)?.kind === 'MC' ? 0 : 1); S.basket = S.basket.map((id, i) => [id, i]).sort((a, b) => mc(a[0]) - mc(b[0]) || a[1] - b[1]).map((x) => x[0]); save(); renderBasket(); };
  let armed = false;
  $('#clr').onclick = () => { if (!armed) { armed = true; $('#clr').textContent = '再按一次清空'; setTimeout(() => { armed = false; $('#clr').textContent = '清空'; }, 2500); return; } S.basket = []; armed = false; $('#clr').textContent = '清空'; save(); renderBasket(); renderList(); };
  $('#oinfo').onchange = (e) => { S.opt.info = e.target.checked; save(); };
  $('#olines').onchange = (e) => { S.opt.lines = e.target.checked; save(); };
  $('#olang').onchange = (e) => { S.opt.olang = e.target.value; save(); };
  $('#opart').onchange = (e) => { S.opt.opart = e.target.value; save(); };
  $('#pv').onclick = () => { S.pmode = S.opt.opart === 'a' ? 'a' : 'q'; showPreview(); };
  $('#pq').onclick = () => { S.pmode = 'q'; showPreview(); };
  $('#pa').onclick = () => { S.pmode = 'a'; showPreview(); };
  $('#pclose').onclick = () => { $('#pvw').hidden = true; };
  addEventListener('keydown', (e) => { if (e.key === 'Escape') $('#pvw').hidden = true; });
  const ro = new ResizeObserver(fitPages); ro.observe($('#pages'));
  const busy = async (fn) => { $('#dw').disabled = $('#dp').disabled = true; try { await fn(); } catch (e) { msg('出錯：' + (e?.message || e), true); } renderBasket(); };
  $('#dw').onclick = () => busy(doWord);
  $('#dp').onclick = () => busy(doPdf);
  addEventListener('claude:export', (e) => e.detail?.setRows?.('#bl', S.basket.map((id, i) => ({ 題號: i + 1, 編號: id, 題目: qText(byId.get(id) || {}) }))));
}

async function start(hot) {
  restore(hot && hot.basket ? hot : null);
  bind();
  try {
    S.index = await (await fetch('data/index.json')).json();
    $('#ch').innerHTML = S.index.chapters.map((c) => `<option value="${esc(c.ch)}">${esc(c.ch)}　${esc(c.name.zh)}（${c.n}）</option>`).join('');
    if (!S.index.chapters.some((c) => c.ch === S.ch)) S.ch = S.index.chapters[0].ch;
    $('#ch').value = S.ch;
    await loadCh(S.ch);
    // 練習內的題目可能來自其他章：一併載入
    const has = (c) => S.index.chapters.some((x) => x.ch === c);
    const need = [...new Set(S.basket.map((id) => S.bch[id] || S.index.chapters.find((c) => new RegExp(`(^|-)${c.ch}(-|$)`).test(id))?.ch).filter((c) => c && has(c)))];
    for (const ch of need) await loadCh(ch);
    renderAll();
  } catch (e) {
    $('#load').hidden = false; $('#load').textContent = '題目資料載入失敗：' + (e?.message || e);
  }
  try { DL = await window.claude?.use?.('downloads'); } catch (e) { DL = null; }
  if (!DL && window.claude) msg('提示：在 claude.ai 開啟此頁才可下載 Word／PDF。');
}
window.claude?.hot?.ready ? window.claude.hot.ready(start) : start(window.claude?.hot?.data ?? {});
}
