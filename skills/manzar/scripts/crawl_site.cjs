#!/usr/bin/env node
/* Manzar · crawl a whole website (same origin), not just the home page.

   usage: node crawl_site.cjs <url> <out dir> [--max 30] [--stills 6]
   writes:
     <out>/site.json            every page: url, title, description, headings, full text, links, images, fonts, colors
     <out>/pages/<slug>/s-00.png one still per screen (up to --stills per page; 2x on the home page)
     <out>/coverage.txt         every URL found, crawled or skipped (and why) — proof nothing was missed
   For live footage of a page (hero intro, eased full-page scroll) run capture_site.cjs on the pages you pick.
   Consent/newsletter popups are hidden locally; nothing is ever accepted, submitted or subscribed. */
const path = require('path'), fs = require('fs');
const argv = process.argv.slice(2), start = argv[0], out = path.resolve(argv[1] || 'site');
const opt = (k, d) => { const i = argv.indexOf('--' + k); return i > 0 ? +argv[i + 1] : d; };
if (!/^(https?|file):\/\//i.test(start || '')) { console.log('usage: crawl_site.cjs <url> <out dir> [--max 30] [--stills 6]'); process.exit(/^(-h|--help)$/.test(start) ? 0 : 1); }
const puppeteer = require(path.join(__dirname, 'node_modules', 'puppeteer-core'));
const { chromePath, GUARD, SCROLLER, sleep } = require('./lib/browser.cjs');
const MAX = opt('max', 30), STILLS = opt('stills', 6);
const SKIP = /\.(pdf|zip|png|jpe?g|gif|webp|svg|mp4|mov|mp3|wav|docx?|xlsx?|pptx?)(\?|$)|\/(cdn-cgi|wp-admin|wp-json|login|signin|signup|cart|checkout|account|logout)\b|^mailto:|^tel:|^javascript:/i;
const slug = u => (new URL(u).pathname.replace(/\/+$/, '') || '/home').replace(/[^a-z0-9]+/gi, '-').replace(/^-|-$/g, '').slice(0, 60) || 'home';

(async () => {
  fs.mkdirSync(path.join(out, 'pages'), { recursive: true });
  const host = h => h.replace(/^www\./, '').toLowerCase();
  let site = host(new URL(start).hostname); const origin = new URL(start).origin, queue = [start], seen = new Set(), pages = [], coverage = [];
  const browser = await puppeteer.launch({ executablePath: chromePath(), headless: 'new', args: ['--hide-scrollbars', '--use-angle=d3d11', '--ignore-gpu-blocklist'] });
  const page = await browser.newPage();
  while (queue.length && pages.length < MAX) {
    const url = queue.shift().split('#')[0]; if (seen.has(url)) continue; seen.add(url);
    const first = pages.length === 0;
    try {
      await page.setViewport({ width: 1920, height: 1080, deviceScaleFactor: first ? 2 : 1 });
      await page.goto(url, { waitUntil: 'load', timeout: 60000 }).catch(() => {});
      await sleep(first ? 6000 : 3000);              // loaders, intro animations, late popups
      if (first) site = host(new URL(page.url()).hostname);   // follow redirects (example.com -> www.example.com)
      seen.add(page.url().split('#')[0]);
      await page.evaluate(GUARD); await sleep(400);
      const info = await page.evaluate(() => {
        const meta = n => document.querySelector(`meta[name="${n}"],meta[property="${n}"]`)?.content || '';
        const fonts = {}; for (const e of [...document.querySelectorAll('h1,h2,h3,p,a,button,span,li')].slice(0, 1500)) {
          const f = getComputedStyle(e).fontFamily.split(',')[0].replace(/["']/g, '').trim(); fonts[f] = (fonts[f] || 0) + 1; }
        return { title: document.title, description: meta('description') || meta('og:description'), ogImage: meta('og:image'),
          lang: document.documentElement.lang, h1: [...document.querySelectorAll('h1')].map(h => h.innerText.trim()).filter(Boolean),
          headings: [...document.querySelectorAll('h1,h2,h3,h4')].map(h => h.tagName + ': ' + h.innerText.trim()).filter(x => x.length > 4).slice(0, 120),
          ctas: [...document.querySelectorAll('a,button')].map(a => a.innerText.trim()).filter(t => t && t.length < 40).slice(0, 80),
          text: document.body.innerText.replace(/\n{2,}/g, '\n').slice(0, 30000),
          links: [...document.querySelectorAll('a[href]')].map(a => a.href),
          images: [...document.querySelectorAll('img')].map(i => ({ src: i.currentSrc || i.src, alt: i.alt, w: i.naturalWidth, h: i.naturalHeight })).filter(i => i.src).slice(0, 80),
          logo: (() => { const l = document.querySelector('header img, nav img, a[href="/"] img, [class*=logo] img, [class*=logo] svg, header svg, link[rel*=icon]');
            return l ? (l.tagName === 'IMG' ? l.src : l.tagName === 'LINK' ? l.href : l.outerHTML.slice(0, 20000)) : null; })(),
          fonts: Object.entries(fonts).sort((a, b) => b[1] - a[1]).slice(0, 6).map(x => x[0]) };
      });
      info.height = await page.evaluate(`${SCROLLER}; window.__sc.scrollHeight`);
      const dir = path.join(out, 'pages', slug(url)); fs.mkdirSync(dir, { recursive: true });
      const steps = Math.min(STILLS, Math.ceil(info.height / 1080));
      for (let i = 0; i < steps; i++) {
        await page.evaluate(`${SCROLLER}; window.__sc.scrollTop = ${i * 1080}`); await sleep(900);
        await page.screenshot({ path: path.join(dir, `s-${String(i).padStart(2, '0')}.png`) });
      }
      for (const l of info.links) {
        try { const u = new URL(l, url); u.hash = '';
          const s = u.href; if (host(u.hostname) !== site || !/^https?:$/.test(u.protocol)) { coverage.push(`external  ${s}`); continue; }
          if (SKIP.test(s)) { coverage.push(`skipped   ${s}  (file/auth/cart)`); continue; }
          const norm = s.replace(/\/+$/, ''); if (![...seen].some(x => x.replace(/\/+$/, '') === norm) && !queue.some(x => x.replace(/\/+$/, '') === norm)) queue.push(s); } catch {}
      }
      delete info.links; pages.push({ url, slug: slug(url), stills: steps, ...info });
      coverage.push(`crawled   ${url}  (${steps} stills, ${info.text.length} chars)`);
      console.log(`[${pages.length}/${MAX}] ${url}`);
    } catch (e) { coverage.push(`failed    ${url}  ${e.message}`); }
  }
  for (const q of queue) coverage.push(`not crawled (limit ${MAX})  ${q}`);
  await browser.close();
  fs.writeFileSync(path.join(out, 'site.json'), JSON.stringify({ origin, crawled: pages.length, pages }, null, 1));
  fs.writeFileSync(path.join(out, 'coverage.txt'), [...new Set(coverage)].join('\n'));
  console.log(`crawled ${pages.length} pages -> ${out}/site.json · coverage list -> coverage.txt` + (queue.length ? ` · ${queue.length} more URLs past --max` : ''));
})().catch(e => { console.error(e); process.exit(1); });
