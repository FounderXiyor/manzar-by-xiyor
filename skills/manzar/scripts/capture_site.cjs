#!/usr/bin/env node
/* Manzar · record live footage of one web page.
   usage: node capture_site.cjs <url> <out dir> [--scroll 24] [--hero 8] [--w 1920 --h 1080]
   writes hero.mp4 (first screen from first paint: loaders, intro/3D animations), scroll.mp4 (eased full-page scroll,
   inner scroll containers + scroll-snap handled), shot-NN.png (one 2x still per screen), page.json (text, colors, fonts, logo).
   Look at hero.mp4 across its WHOLE length before choosing an in-point: 3D heroes often assemble 10+ s in. */
const path = require('path'), fs = require('fs'), { execFileSync } = require('child_process');
const argv = process.argv.slice(2), url = argv[0], out = path.resolve(argv[1] || 'capture');
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i > 0 ? +argv[i + 1] : d; };
if (!/^(https?|file):\/\//i.test(url || '')) { console.log('usage: capture_site.cjs <url> <out dir> [--scroll 24] [--hero 8] [--w 1920 --h 1080]'); process.exit(/^(-h|--help)$/.test(url) ? 0 : 1); }
const puppeteer = require(path.join(__dirname, 'node_modules', 'puppeteer-core'));
const { chromePath, GUARD, SCROLLER, sleep } = require('./lib/browser.cjs');
const W = opt('w', 1920), H = opt('h', 1080);
fs.mkdirSync(out, { recursive: true });

(async () => {
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: 'new', args: ['--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', '--hide-scrollbars', '--autoplay-policy=no-user-gesture-required'] });
  const page = await browser.newPage();
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  const rec1 = await page.screencast({ path: path.join(out, 'hero-raw.webm') });
  await page.goto(url, { waitUntil: 'load', timeout: 90000 }).catch(() => {});
  await page.evaluate(GUARD).catch(() => {});
  await sleep(opt('hero', 8) * 1000);
  await rec1.stop();
  await page.evaluate(GUARD);
  const info = await page.evaluate(() => {
    const fonts = {}; for (const e of [...document.querySelectorAll('h1,h2,h3,p,a,button,span')].slice(0, 1500)) {
      const f = getComputedStyle(e).fontFamily.split(',')[0].replace(/["']/g, '').trim(); fonts[f] = (fonts[f] || 0) + 1; }
    const logo = document.querySelector('header img, nav img, a[href="/"] img, [class*=logo] img, [class*=logo] svg, header svg');
    return { url: location.href, title: document.title, text: document.body.innerText.replace(/\n{2,}/g, '\n').slice(0, 30000),
      fonts: Object.entries(fonts).sort((a, b) => b[1] - a[1]).slice(0, 6).map(x => x[0]),
      logo: logo ? (logo.tagName === 'IMG' ? { img: logo.src, alt: logo.alt } : { svg: logo.outerHTML.slice(0, 20000) }) : null };
  });
  info.height = await page.evaluate(`${SCROLLER}; window.__sc.scrollHeight`);
  fs.writeFileSync(path.join(out, 'page.json'), JSON.stringify(info, null, 1));
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 2 }); await sleep(800);
  const steps = Math.min(30, Math.ceil(info.height / H));
  for (let i = 0; i < steps; i++) {
    await page.evaluate(`${SCROLLER}; window.__sc.scrollTop = ${i * H}`); await sleep(1300);
    await page.screenshot({ path: path.join(out, `shot-${String(i).padStart(2, '0')}.png`) });
  }
  await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  await page.evaluate(`${SCROLLER}; window.__sc.scrollTop = 0`); await sleep(1200);
  const rec2 = await page.screencast({ path: path.join(out, 'scroll-raw.webm') });
  await page.evaluate(`${SCROLLER}; new Promise(res => { const sc = window.__sc, Hh = sc.scrollHeight - sc.clientHeight, t0 = performance.now(), sec = ${opt('scroll', 24)};
    (function step(now) { const p = Math.min(1, (now - t0) / (sec * 1000)), e = p < .5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      sc.scrollTop = e * Hh; p < 1 ? requestAnimationFrame(step) : res(); })(t0); })`);
  await sleep(800); await rec2.stop(); await browser.close();
  for (const n of ['hero', 'scroll']) {   // seek-friendly H.264 (short GOP) for the film's clip() layers
    execFileSync('ffmpeg', ['-v', 'error', '-y', '-i', path.join(out, n + '-raw.webm'), '-an', '-vf', `fps=30,scale=${W}:-2`, '-c:v', 'libx264', '-crf', '17', '-g', '6',
      '-keyint_min', '6', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', path.join(out, n + '.mp4')]);
    fs.unlinkSync(path.join(out, n + '-raw.webm'));
  }
  console.log('captured ->', out, `(${steps} stills, hero.mp4, scroll.mp4, page.json)`);
})().catch(e => { console.error(e); process.exit(1); });
