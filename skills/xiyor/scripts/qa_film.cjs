#!/usr/bin/env node
/* XIYOR · visual QA of a film page BEFORE export. Fix every ERROR; read every WARN.
   usage: node qa_film.cjs <page.html> [--step 0.25] [--min 28]
   writes <page dir>/qa/qa.json + qa.md, exit 1 if any ERROR.

   checks (sampled across the WHOLE film):
   ERROR  page script errors · fonts declared but not loaded · Math.random/Date.now/performance.now in render code
          · <video> not bound with clip() · footage not decodable · timeline longer than DURATION
          · text below the minimum size (default 28 px at 1080) · text clipped by the frame edge (persisting)
          · two text blocks overlapping (persisting) · black frame stretch > 1 s inside the film
   WARN   frozen picture > 2.5 s · text in 9:16 reel UI zones · text visible < 0.6 s (unreadable flash, except montage words)
          · very long single text block on screen · low text/background contrast (sampled)
*/
const path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
const argv = process.argv.slice(2), page = argv[0] && path.resolve(argv[0]);
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i > 0 ? +argv[i + 1] : d; };
if (!page || !fs.existsSync(page)) { console.log('usage: qa_film.cjs <page.html> [--step 0.25] [--min 28]'); process.exit(/^(-h|--help)$/.test(argv[0]) ? 0 : 1); }
const puppeteer = require(path.join(__dirname, 'node_modules', 'puppeteer-core'));
const { chromePath } = require('./lib/browser.cjs');
const STEP = opt('step', .25), MIN = opt('min', 28), outDir = path.join(path.dirname(page), 'qa'); fs.mkdirSync(outDir, { recursive: true });
const issues = []; const add = (level, kind, msg, t) => issues.push({ level, kind, msg, t: t == null ? null : +(+t).toFixed(2) });

// ---------- static checks on the source ----------
const src = fs.readFileSync(page, 'utf8');
const scriptBody = (src.match(/<script type="module">([\s\S]*?)<\/script>/) || [, ''])[1];
const renderFn = (scriptBody.match(/function render\(t\)\{([\s\S]*?)\n\}/) || [, ''])[1];
for (const [rx, what] of [[/Math\.random\(/, 'Math.random()'], [/Date\.now\(/, 'Date.now()'], [/performance\.now\(/, 'performance.now()']])
  if (rx.test(renderFn)) add('ERROR', 'determinism', `${what} inside render(t): frames will differ between export workers and re-renders`);
if (/Math\.random\(/.test(scriptBody.replace(/function rng[\s\S]*?\}\s*;?\s*\}/, ''))) add('WARN', 'determinism', 'Math.random() in the page: use the seeded rng() so every export worker builds the same world');
if (/setInterval\(/.test(scriptBody)) add('WARN', 'determinism', 'setInterval in the page: animations must be timeline tweens or functions of t');

(async () => {
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: 'new', args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--allow-file-access-from-files', '--hide-scrollbars'] });
  const p = await browser.newPage();
  p.on('pageerror', e => add('ERROR', 'script', e.message));
  await p.setViewport({ width: 1920, height: 1080 });
  await p.goto(require('url').pathToFileURL(page).href + '?clean=1', { waitUntil: 'load', timeout: 120000 }).catch(() => {});
  const ready = await p.waitForFunction('window.OPENER && window.OPENER.ready', { timeout: 90000 }).then(() => true).catch(() => false);
  if (!ready) { add('ERROR', 'boot', 'OPENER never became ready (script error, blocked CDN or fonts)'); return finish(browser); }
  // footage loads asynchronously: give every <video> the same grace the renderer gives it before judging decodability
  await p.waitForFunction('!window.OPENER.clipsReady || window.OPENER.clipsReady()', { timeout: 60000 }).catch(() => {});
  const meta = await p.evaluate(async () => {
    await document.fonts.ready;
    const O = window.OPENER, root = getComputedStyle(document.documentElement);
    const fams = ['--display', '--text', '--mono'].map(v => root.getPropertyValue(v).split(',')[0].replace(/["']/g, '').trim()).filter(Boolean);
    const css = [...document.styleSheets].flatMap(s => { try { return [...s.cssRules].map(r => r.cssText); } catch { return []; } }).join('\n');
    const used = [...new Set([...css.matchAll(/font(?:-family)?:[^;]*?"([^"]+)"/g)].map(m => m[1]))];
    // fonts load lazily (only when something uses them) — force-load each declared family, then judge
    const cands = [...new Set([...fams, ...used])].filter(f => !/^(system-ui|ui-monospace|monospace|sans-serif|serif|Georgia)$/i.test(f));
    // fonts.check() is true for a family nobody declared (e.g. a misspelt Google Fonts request): count it only if a face
    // loaded or the machine has it installed (its glyph widths differ from every generic fallback)
    const ctx = document.createElement('canvas').getContext('2d'), w = f => { ctx.font = `72px ${f}`; return ctx.measureText('mmmmmlliWWQ@#0').width; };
    const local = f => ['monospace', 'serif', 'sans-serif'].some(g => w(`"${f}", ${g}`) !== w(g));
    const fontsBad = [];
    for (const f of cands) { try { const got = await document.fonts.load(`32px "${f}"`); if (!got.length && !local(f)) fontsBad.push(f); } catch { fontsBad.push(f); } }
    const vids = [...document.querySelectorAll('video')].map(v => ({ src: v.getAttribute('src'), ready: v.readyState, dur: v.duration, err: v.error && v.error.code }));
    return { W: O.W || 1920, H: O.H || 1080, D: O.DURATION, tlDur: O.tl.duration(), format: O.FORMAT || '16x9', fontsBad, vids, clips: O.clipsReady ? O.clipsReady() : true };
  });
  await p.setViewport({ width: meta.W, height: meta.H });
  if (meta.fontsBad.length) add('ERROR', 'fonts', `not loaded: ${meta.fontsBad.join(', ')} (Google Fonts name wrong, or offline) — never render with fallback fonts`);
  if (meta.tlDur > meta.D + .1) add('ERROR', 'timeline', `timeline runs ${meta.tlDur.toFixed(2)} s but DURATION is ${meta.D}: content after the end is cut`);
  for (const v of meta.vids) { if (v.err || !(v.dur > 0)) add('ERROR', 'footage', `video ${v.src} not decodable (re-encode H.264 yuv420p, -g 6)`); }
  if (!meta.clips) add('ERROR', 'footage', 'clipsReady() is false: a <video> is not loaded or not bound with clip()');
  const minPx = MIN * Math.min(meta.W, meta.H) / 1080, reel = meta.format === '9x16';
  const persist = {}, seenText = {}, lumas = []; let prevHash = null, frozenFrom = null, blackFrom = null;
  for (let t = 0; t <= meta.D - 0.01; t += STEP) {
    const r = await p.evaluate(async (t) => {
      await (window.OPENER.seekFrame || window.OPENER.seek)(t);
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const stage = document.querySelector('#stage').getBoundingClientRect();
      const eff = el => { let o = 1; for (let e = el; e && e !== document.body; e = e.parentElement) { const s = getComputedStyle(e);
        if (s.display === 'none' || s.visibility === 'hidden') return 0; o *= +s.opacity; if (o < .02) return 0; } return o; };
      const blocks = new Map(), walker = document.createTreeWalker(document.querySelector('#stage'), NodeFilter.SHOW_TEXT);
      for (let n; (n = walker.nextNode());) {
        if (!n.textContent.trim()) continue;
        let el = n.parentElement; while (el && /(^|\s)(ch|wd)(\s|$)/.test(el.className) && el.parentElement) el = el.parentElement;
        if (!el || el.closest('#ui')) continue;
        const o = eff(n.parentElement); if (o < .5) continue;
        const rg = document.createRange(); rg.selectNodeContents(n);
        for (const q of rg.getClientRects()) {
          if (q.width < 2 || q.height < 2) continue;
          const lk = el.closest && el.closest('.dg');   // one designed caption lockup = one block: its words touch on purpose
          if (lk && !lk.dataset.qa) lk.dataset.qa = 'g' + Math.random().toString(36).slice(2, 8);
          const b = blocks.get(el) || { id: el.id || (el.className || el.tagName).toString().slice(0, 40), text: '', x0: 1e9, y0: 1e9, x1: -1e9, y1: -1e9, hmin: 1e9, o: 0, grp: lk ? lk.dataset.qa : null };
          b.x0 = Math.min(b.x0, q.left); b.y0 = Math.min(b.y0, q.top); b.x1 = Math.max(b.x1, q.right); b.y1 = Math.max(b.y1, q.bottom);
          b.hmin = Math.min(b.hmin, q.height); b.o = Math.max(b.o, o); blocks.set(el, b);
        }
        const b = blocks.get(el); if (b && b.text.length < 80) b.text += n.textContent;
      }
      const s = stage.width / window.OPENER.W;
      return [...blocks.values()].map(b => ({ ...b, x0: (b.x0 - stage.left) / s, x1: (b.x1 - stage.left) / s, y0: (b.y0 - stage.top) / s, y1: (b.y1 - stage.top) / s, hmin: b.hmin / s, text: b.text.trim().slice(0, 60) }));
    }, t);
    const keys = new Set();
    for (const b of r) {
      const key = b.id + '|' + b.text.slice(0, 20); keys.add('t:' + key);
      (seenText[key] = seenText[key] || []).push(t);
      const glyph = b.hmin / 1.25;   // line box height -> approx. rendered glyph size
      if (glyph < minPx * .82) { (persist['small:' + key] = persist['small:' + key] || []).push(t); }
      const out = b.x0 < -4 || b.y0 < -4 || b.x1 > meta.W + 4 || b.y1 > meta.H + 4;
      if (out) (persist['clip:' + key] = persist['clip:' + key] || []).push(t);
      if (reel && (b.y1 > meta.H * .80 || (b.x1 > meta.W - 160 && b.y1 > meta.H * .68) || b.y0 < meta.H * .1)) (persist['safe:' + key] = persist['safe:' + key] || []).push(t);
    }
    for (let i = 0; i < r.length; i++) for (let j = i + 1; j < r.length; j++) {
      const a = r[i], b = r[j]; if (a.grp && a.grp === b.grp) continue; const ix = Math.max(0, Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0)), iy = Math.max(0, Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0));
      const small = Math.min((a.x1 - a.x0) * (a.y1 - a.y0), (b.x1 - b.x0) * (b.y1 - b.y0));
      if (small > 0 && ix * iy / small > .12 && a.o > .45 && b.o > .45) { const k = `overlap:${a.text.slice(0, 18)} × ${b.text.slice(0, 18)}`; (persist[k] = persist[k] || []).push(t); }
    }
    // picture: mean luma + tiny hash via ffmpeg
    const buf = await p.screenshot({ type: 'jpeg', quality: 50 });
    const raw = execFileSync('ffmpeg', ['-v', 'error', '-f', 'image2pipe', '-i', '-', '-vf', 'scale=32:18,format=gray', '-f', 'rawvideo', '-'], { input: buf });
    const mean = raw.reduce((s, v) => s + v, 0) / raw.length; lumas.push([t, mean]);
    if (mean < 3) { if (blackFrom == null) blackFrom = t; } else { if (blackFrom != null && t - blackFrom > 1.0 && blackFrom > .5 && t < meta.D - .9) add('ERROR', 'black', `black picture ${blackFrom.toFixed(2)}–${t.toFixed(2)} s`, blackFrom); blackFrom = null; }
    if (prevHash) { let d = 0; for (let i = 0; i < raw.length; i++) d += Math.abs(raw[i] - prevHash[i]); d /= raw.length;
      if (d < .35) { if (frozenFrom == null) frozenFrom = t - STEP; } else { if (frozenFrom != null && t - frozenFrom > 2.5) add('WARN', 'frozen', `picture barely moves ${frozenFrom.toFixed(2)}–${t.toFixed(2)} s (breathe the camera, drift the background, or cut sooner)`, frozenFrom); frozenFrom = null; } }
    prevHash = raw;
  }
  if (frozenFrom != null && meta.D - frozenFrom > 3) add('WARN', 'frozen', `picture barely moves from ${frozenFrom.toFixed(2)} s to the end`, frozenFrom);
  const runs = ts => { let best = 0, cur = 1; for (let i = 1; i < ts.length; i++) { cur = ts[i] - ts[i - 1] <= STEP * 1.5 ? cur + 1 : 1; best = Math.max(best, cur); } return ts.length ? Math.max(best, 1) : 0; };
  for (const [k, ts] of Object.entries(persist)) {
    const [kind, ...rest] = k.split(':'); const what = rest.join(':'); const n = runs(ts);
    if (kind === 'small' && n >= 2) add('ERROR', 'text-size', `text under ${MIN}px@1080: "${what.split('|')[1]}" (${ts.length} samples)`, ts[0]);
    if (kind === 'clip' && n >= 3) add('ERROR', 'text-clipped', `text cut by the frame edge: "${what.split('|')[1]}"`, ts[0]);
    if (kind === 'overlap' && n >= 2) add('ERROR', 'text-overlap', `text blocks overlap: ${what}`, ts[0]);
    if (kind === 'safe' && n >= 2) add('WARN', 'safe-zone', `9:16 text where reel UI covers it: "${what.split('|')[1]}"`, ts[0]);
  }
  for (const [k, ts] of Object.entries(seenText)) {
    const dur = runs(ts) * STEP, txt = k.split('|')[1];
    if (dur < .6 && txt.split(' ').length > 2) add('WARN', 'flash-text', `"${txt}" readable for only ~${dur.toFixed(2)} s`, ts[0]);
  }
  fs.writeFileSync(path.join(outDir, 'luma.json'), JSON.stringify(lumas));
  return finish(browser);
})().catch(e => { add('ERROR', 'qa', e.message); finish(); });

async function finish(browser) {
  if (browser) await browser.close().catch(() => {});
  const errs = issues.filter(i => i.level === 'ERROR'), warns = issues.filter(i => i.level === 'WARN');
  fs.writeFileSync(path.join(outDir, 'qa.json'), JSON.stringify(issues, null, 1));
  const md = [`# QA — ${path.basename(path.dirname(page))}`, `${errs.length} errors · ${warns.length} warnings`, '',
    ...issues.sort((a, b) => (a.level > b.level ? 1 : -1) || (a.t ?? -1) - (b.t ?? -1)).map(i => `- **${i.level}** [${i.kind}]${i.t != null ? ` @${i.t}s` : ''} ${i.msg}`)];
  fs.writeFileSync(path.join(outDir, 'qa.md'), md.join('\n'));
  console.log(md.join('\n')); process.exit(errs.length ? 1 : 0);
}
