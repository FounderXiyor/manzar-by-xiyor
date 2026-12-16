#!/usr/bin/env node
/* XIYOR · render a timeline-driven film page (window.OPENER contract) to PNG frames. No screen recording:
   each frame is seeked, given two rAFs to paint (plus footage seeks), then captured — so nothing drops.

   snap   : node render.cjs snap   <page.html> 1.2,3.5,7        -> <page dir>/snaps/t001.20.png …
            node render.cjs snap   <page.html> every:0.5         -> a frame every 0.5 s across the whole film
   export : node render.cjs export <page.html> [--workers 3] [--fps 60] [--from F --to F]   -> <page dir>/frames/f00000.png …
   The stage size comes from the page (OPENER.W/H, set by FORMAT); --size WxH overrides. */
const path = require('path'), fs = require('fs'), { spawn } = require('child_process');
const argv = process.argv.slice(2), mode = argv[0], page = argv[1] && path.resolve(argv[1]);
const opt = k => { const i = argv.indexOf('--' + k); return i > 0 ? argv[i + 1] : undefined; };
if (!mode || !page || !fs.existsSync(page)) { console.log('usage: render.cjs snap <page.html> t1,t2|every:0.5 | export <page.html> [--workers N] [--fps 60] [--from F --to F] [--size WxH]'); process.exit(/^(-h|--help)$/.test(mode) ? 0 : 1); }
let puppeteer;
try { puppeteer = require(path.join(__dirname, 'node_modules', 'puppeteer-core')); }
catch { console.error('puppeteer-core missing: run the setup script (scripts/setup.ps1 or setup.sh)'); process.exit(1); }
const { chromePath } = require('./lib/browser.cjs');
const dir = path.dirname(page), FPS = +(opt('fps') || 60), SCALE = +(opt('scale') || 1);

async function open() {
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: 'new',
    args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required', '--allow-file-access-from-files', '--hide-scrollbars'] });
  const p = await browser.newPage();
  const errors = [];
  p.on('pageerror', e => { errors.push(e.message); console.log('pageerror:', e.message); });
  p.on('console', m => { if (m.type() === 'error') console.log('console:', m.text()); });
  let [w, h] = (opt('size') || '1920x1080').split('x').map(Number);
  await p.setViewport({ width: w, height: h, deviceScaleFactor: SCALE });
  // 'load' + the page's own ready flag: networkidle never settles on pages that stream video or keep sockets open
  await p.goto(require('url').pathToFileURL(page).href + '?clean=1', { waitUntil: 'load', timeout: 120000 })
    .catch(e => console.log('goto:', e.message, '(continuing; waiting for OPENER.ready)'));
  await p.waitForFunction('window.OPENER && window.OPENER.ready && (!window.OPENER.clipsReady || window.OPENER.clipsReady())', { timeout: 120000 })
    .catch(() => { throw new Error('OPENER never became ready (fonts/CDN blocked? a script error above?)'); });
  await p.evaluate(() => document.fonts.ready);
  if (!opt('size')) {
    const sz = await p.evaluate(() => [window.OPENER.W || 1920, window.OPENER.H || 1080]);
    if (sz[0] !== w || sz[1] !== h) { [w, h] = sz; await p.setViewport({ width: w, height: h, deviceScaleFactor: SCALE }); }
  }
  const shot = async (t, file) => {
    await p.evaluate(t => (window.OPENER.seekFrame || window.OPENER.seek)(t), t);
    await p.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r))));
    await p.screenshot({ path: file, type: 'png' });
  };
  return { browser, p, shot, D: await p.evaluate(() => window.OPENER.DURATION), size: `${w}x${h}`, errors };
}

(async () => {
  if (mode === 'snap') {
    const out = path.join(dir, 'snaps'); fs.mkdirSync(out, { recursive: true });
    for (const f of fs.readdirSync(out)) if (f.endsWith('.png')) fs.unlinkSync(path.join(out, f));
    const { browser, shot, D } = await open();
    let times = String(argv[2] || 'every:1');
    times = times.startsWith('every:') ? Array.from({ length: Math.floor(D / +times.slice(6)) + 1 }, (_, i) => +(i * +times.slice(6)).toFixed(3)).filter(t => t < D)
                                       : times.split(',').map(Number);
    for (const t of times) await shot(t, path.join(out, `t${t.toFixed(2).padStart(6, '0')}.png`));
    await browser.close(); console.log(`snaps -> ${out} (${times.length})`);
  } else if (mode === 'export') {
    const out = path.join(dir, opt('out') || 'frames'); fs.mkdirSync(out, { recursive: true });
    const cores = require('os').cpus().length;
    const workers = opt('workers') && opt('workers') !== 'auto' ? +opt('workers') : Math.max(1, Math.min(6, Math.floor(cores / 2)));   // auto: half the cores, max 6
    if (!opt('from')) console.log(`rendering with ${workers} worker(s) (${cores} cores; --workers N to change)`);
    if (workers > 1 && !opt('from')) {
      const { browser, D, size } = await open(); await browser.close();
      const N = Math.round(D * FPS), step = Math.ceil(N / workers);
      await Promise.all(Array.from({ length: workers }, (_, w) => new Promise((res, rej) => {
        const c = spawn(process.execPath, [__filename, 'export', page, '--fps', String(FPS), '--size', size, '--from', String(w * step), '--to', String(Math.min(N, (w + 1) * step))], { stdio: 'inherit' });
        c.on('exit', code => code ? rej(new Error('worker ' + w + ' failed')) : res());
      })));
      const have = fs.readdirSync(out).filter(f => /^f\d{5}\.png$/.test(f)).length;
      console.log(`frames -> ${out} (${have}/${N})`); if (have < N) { console.error('MISSING FRAMES — re-run the missing range with --from/--to'); process.exit(2); }
      return;
    }
    const { browser, shot, D } = await open();
    const N = Math.round(D * FPS), from = +(opt('from') || 0), to = +(opt('to') || N);
    // warm-up: the first capture of a fresh page can show footage that is not decoded yet (a black first frame);
    // seek there once, wait for the videos, and only then capture for real
    await shot(from / FPS, path.join(out, `warmup-${from}.png`)); await new Promise(r => setTimeout(r, 400)); fs.unlinkSync(path.join(out, `warmup-${from}.png`));
    for (let f = from; f < to; f++) {
      await shot(f / FPS, path.join(out, `f${String(f).padStart(5, '0')}.png`));
      if ((f - from) % 300 === 0) console.log(`frame ${f} [${from}-${to})`);
    }
    await browser.close();
  }
})().catch(e => { console.error(e.message || e); process.exit(1); });
