#!/usr/bin/env node
/* XIYOR · get a video/post from any social platform, the way a careful human would — read-only, never logging in for you.
   (Approach inspired by Agent Reach, MIT: an ordered list of routes per platform, reuse of a session the USER created.)

   usage:
     node fetch_media.cjs <url> <out dir> [--cookies cookies.txt] [--browser-cookies firefox|chrome|edge|brave] [--no-capture]
                          [--section 0:30-1:10] [--subs] [--items 1-3] [--max-height 1080]
       --section   download only that part (long YouTube videos: grab just the scene you study)
       --subs      also save captions (.vtt) — a fast transcript; words.py still gives exact word timing
       --items     playlist / channel / carousel entries to take (default: only the linked one)
     node fetch_media.cjs --login <instagram|tiktok|x|facebook|linkedin|youtube|threads|reddit|pinterest>
     node fetch_media.cjs --status                     which platforms have a saved session in the XIYOR browser profile
     node fetch_media.cjs --logout <platform>          forget that platform's session (clears its cookies)

   routes, in order (stops at the first that works):
     1. public       yt-dlp without any login (YouTube, Vimeo, most TikTok/X, Instagram when it isn't rate-limiting)
     2. session      cookies from XIYOR's own browser profile (~/.cache/xiyor/browser-profile) where the USER signed in
                     with `--login` → written to a private cookies.txt → yt-dlp
     3. cookies      --cookies <file> (exported by the user, e.g. with a "cookies.txt" browser extension)
     4. browser      --browser-cookies <browser> (yt-dlp reads the user's browser; ONLY with the user's explicit OK.
                     Chrome/Edge on Windows encrypt cookies per app — Firefox works best)
     5. capture      open the post in the signed-in XIYOR profile, take the media the page itself loads, or screen-record
                     the playing video element (always works if the user can see it)
   exit codes: 0 ok (prints the file) · 3 LOGIN_REQUIRED (ask the user to run --login, or to send the file) · 1 other error
   rules: read-only (no likes, follows, comments, DMs); never types credentials; one platform at a time; a secondary
   account is recommended because platforms may limit accounts that automate access. Download only what the user
   is allowed to use as reference, and never reuse the footage in a film. */
const path = require('path'), fs = require('fs'), os = require('os'), { spawnSync } = require('child_process');
if (!/^([^-]|--(status|login|logout)$)/.test(process.argv[2] || '')) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(/^(-h|--help)$/.test(process.argv[2]) ? 0 : 1); }
const puppeteer = require(path.join(__dirname, 'node_modules', 'puppeteer-core'));
const { chromePath, sleep } = require('./lib/browser.cjs');
const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf('--' + k); return i >= 0 ? argv[i + 1] : undefined; };
const HOME = path.join(os.homedir(), '.cache', 'xiyor'), PROFILE = path.join(HOME, 'browser-profile'), JAR = path.join(HOME, 'cookies');
fs.mkdirSync(JAR, { recursive: true });

const P = {   // platform: hosts, login page, cookie that proves a session, cookie domains
  instagram: { rx: /(^|\.)instagram\.com$/, login: 'https://www.instagram.com/accounts/login/', auth: 'sessionid', dom: ['instagram.com'] },
  tiktok:    { rx: /(^|\.)tiktok\.com$/, login: 'https://www.tiktok.com/login', auth: 'sessionid', dom: ['tiktok.com'] },
  x:         { rx: /(^|\.)(x|twitter)\.com$/, login: 'https://x.com/i/flow/login', auth: 'auth_token', dom: ['x.com', 'twitter.com'] },
  facebook:  { rx: /(^|\.)(facebook|fb)\.(com|watch)$/, login: 'https://www.facebook.com/login', auth: 'c_user', dom: ['facebook.com'] },
  linkedin:  { rx: /(^|\.)linkedin\.com$/, login: 'https://www.linkedin.com/login', auth: 'li_at', dom: ['linkedin.com'] },
  youtube:   { rx: /(^|\.)(youtube\.com|youtu\.be)$/, login: 'https://accounts.google.com/ServiceLogin?service=youtube', auth: 'SAPISID', dom: ['youtube.com', 'google.com'] },
  threads:   { rx: /(^|\.)threads\.(net|com)$/, login: 'https://www.threads.net/login', auth: 'sessionid', dom: ['threads.net', 'threads.com', 'instagram.com'] },
  reddit:    { rx: /(^|\.)reddit\.com$/, login: 'https://www.reddit.com/login', auth: 'reddit_session', dom: ['reddit.com'] },
  pinterest: { rx: /(^|\.)pinterest\.[a-z.]+$/, login: 'https://www.pinterest.com/login/', auth: '_pinterest_sess', dom: ['pinterest.com'] },
  vimeo:     { rx: /(^|\.)vimeo\.com$/, login: 'https://vimeo.com/log_in', auth: 'vimeo', dom: ['vimeo.com'] },
};
const platformOf = u => { try { const h = new URL(u).hostname; return Object.keys(P).find(k => P[k].rx.test(h)) || 'web'; } catch { return 'web'; } };
const ytdlp = () => { const c = [path.join(HOME, 'venv', 'Scripts', 'yt-dlp.exe'), path.join(HOME, 'venv', 'bin', 'yt-dlp')].find(fs.existsSync); return c || 'yt-dlp'; };
const launch = (headless = true) => puppeteer.launch({ executablePath: chromePath(), headless: headless ? 'new' : false, userDataDir: PROFILE,
  defaultViewport: headless ? { width: 1280, height: 900 } : null, args: ['--hide-scrollbars', '--autoplay-policy=no-user-gesture-required', '--no-first-run', '--no-default-browser-check'] });

async function sessionCookies(plat) {
  if (!fs.existsSync(PROFILE)) return [];
  const b = await launch(true); const p = await b.newPage();
  const { cookies } = await (await p.target().createCDPSession()).send('Network.getAllCookies'); await b.close();
  return cookies.filter(c => P[plat].dom.some(d => c.domain.replace(/^\./, '').endsWith(d)));
}
const hasSession = cs => plat => cs.some(c => c.name === P[plat].auth && c.value);
function writeJar(plat, cookies) {
  const f = path.join(JAR, `${plat}.txt`);
  const lines = ['# Netscape HTTP Cookie File (XIYOR — private, do not share)', ...cookies.map(c => [c.domain.startsWith('.') ? c.domain : '.' + c.domain, 'TRUE', c.path || '/',
    c.secure ? 'TRUE' : 'FALSE', Math.max(0, Math.floor(c.expires > 0 ? c.expires : 0)), c.name, c.value].join('\t'))];
  fs.writeFileSync(f, lines.join('\n') + '\n', { mode: 0o600 }); return f;
}
function dl(url, out, extra = []) {
  const items = opt('items'), mh = opt('max-height') || '1080';
  const tpl = path.join(out, items ? 'source-%(playlist_index)02d.%(ext)s' : 'source.%(ext)s');
  const smart = [items ? '--playlist-items' : '--no-playlist', ...(items ? [items] : []),
    '-f', `bv*[height<=${mh}]+ba/b[height<=${mh}]/bv*+ba/b`, '--merge-output-format', 'mp4',
    '--js-runtimes', 'node',                                   // YouTube needs a JS runtime for its formats; we ship Node anyway
    ...(opt('section') ? ['--download-sections', '*' + opt('section'), '--force-keyframes-at-cuts'] : []),
  ];
  const r = spawnSync(ytdlp(), ['--no-progress', ...smart, '-o', tpl, '--print', 'after_move:filepath', '--write-info-json', ...extra, url], { encoding: 'utf8' });
  const file = (r.stdout || '').trim().split(/\r?\n/).filter(Boolean).pop();
  if (r.status === 0 && argv.includes('--subs'))   // captions in a separate, non-fatal pass: a 429 on a caption must never cost the video
    spawnSync(ytdlp(), ['--skip-download', '--no-playlist', '--js-runtimes', 'node', '--write-subs', '--write-auto-subs', '--sub-langs', 'en,en-orig,en-US,en-GB',
      '--sub-format', 'vtt', '-o', path.join(out, 'source.%(ext)s'), ...extra, url], { encoding: 'utf8' });
  return { ok: r.status === 0 && file && fs.existsSync(file), file, err: (r.stderr || '').split('\n').filter(l => /ERROR|login|rate|private|cookies/i.test(l)).slice(-2).join(' ') };
}
async function capture(url, out) {   // route 5: use what the page itself loads, or record the playing video
  const b = await launch(true); const p = await b.newPage(); const media = new Map();
  p.on('response', async r => { const ct = r.headers()['content-type'] || ''; if (/^video\//.test(ct) && !/m3u8|mpd/.test(r.url())) media.set(r.url(), +(r.headers()['content-length'] || 0)); });
  await p.goto(url, { waitUntil: 'networkidle2', timeout: 60000 }).catch(() => {});
  if (await p.evaluate(() => /log ?in|sign ?in/i.test(document.title + ' ' + document.body.innerText.slice(0, 300)) && !document.querySelector('video'))) { await b.close(); return { login: true }; }
  await p.evaluate(() => { const v = document.querySelector('video'); if (v) { v.muted = true; v.play().catch(() => {}); } }); await sleep(3000);
  const best = [...media.entries()].sort((a, b) => b[1] - a[1])[0];
  if (best && !best[0].startsWith('blob:')) {
    const buf = await p.evaluate(async u => { const r = await fetch(u, { credentials: 'include' }); const a = new Uint8Array(await r.arrayBuffer()); let s = ''; for (let i = 0; i < a.length; i += 0x8000) s += String.fromCharCode(...a.subarray(i, i + 0x8000)); return btoa(s); }, best[0]).catch(() => null);
    if (buf) { const f = path.join(out, 'source-capture.mp4'); fs.writeFileSync(f, Buffer.from(buf, 'base64')); if (fs.statSync(f).size > 50000) { await b.close(); return { file: f, how: 'page media' }; } }
  }
  const box = await p.evaluate(() => { const v = document.querySelector('video'); if (!v) return null; v.currentTime = 0; v.muted = true; v.loop = false; v.play();
    const r = v.getBoundingClientRect(); return { x: r.x, y: r.y, w: r.width, h: r.height, d: v.duration || 30 }; });
  if (!box || box.w < 50) { await b.close(); return {}; }
  await p.evaluate(() => { const v = document.querySelector('video'); Object.assign(v.style, { position: 'fixed', inset: '0', width: '100vw', height: '100vh', zIndex: 2147483647, objectFit: 'contain', background: '#000' }); });
  const webm = path.join(out, 'source-capture.webm'); const rec = await p.screencast({ path: webm });
  await sleep(Math.min(180, Math.max(3, box.d)) * 1000 + 600); await rec.stop(); await b.close();
  const mp4 = path.join(out, 'source-capture.mp4'); spawnSync('ffmpeg', ['-v', 'error', '-y', '-i', webm, '-c:v', 'libx264', '-crf', '18', '-pix_fmt', 'yuv420p', mp4]);
  return fs.existsSync(mp4) ? { file: mp4, how: 'screen capture (no audio — the video was muted to autoplay)' } : {};
}

(async () => {
  if (argv[0] === '--status') {
    const cs = fs.existsSync(PROFILE) ? await (async () => { const b = await launch(true); const p = await b.newPage(); const { cookies } = await (await p.target().createCDPSession()).send('Network.getAllCookies'); await b.close(); return cookies; })() : [];
    for (const k of Object.keys(P)) console.log(`${hasSession(cs.filter(c => P[k].dom.some(d => c.domain.replace(/^\./, '').endsWith(d))))(k) ? 'signed in ' : 'no session'}  ${k}`);
    return;
  }
  if (argv[0] === '--login') {
    const plat = argv[1]; if (!P[plat]) { console.log('platforms:', Object.keys(P).join(', ')); process.exit(1); }
    console.log(`Opening a XIYOR browser window at ${P[plat].login}\nSign in YOURSELF (a secondary account is recommended). XIYOR never sees or types your password.\nThe window closes by itself once you are signed in (or close it to cancel; 10 min limit).`);
    const b = await launch(false); const p = (await b.pages())[0] || await b.newPage(); await p.goto(P[plat].login).catch(() => {});
    const cdp = await p.target().createCDPSession(); const t0 = Date.now(); let ok = false;
    while (Date.now() - t0 < 600000 && b.isConnected()) {
      const { cookies } = await cdp.send('Network.getAllCookies').catch(() => ({ cookies: [] }));
      if (cookies.some(c => c.name === P[plat].auth && c.value && P[plat].dom.some(d => c.domain.replace(/^\./, '').endsWith(d)))) { ok = true; break; }
      await sleep(1500);
    }
    if (b.isConnected()) { await sleep(2500); await b.close(); }
    console.log(ok ? `signed in: ${plat} session saved in the XIYOR browser profile` : 'no session detected (window closed or timed out)'); process.exit(ok ? 0 : 1);
  }
  if (argv[0] === '--logout') {
    const plat = argv[1]; const b = await launch(true); const p = await b.newPage(); const cdp = await p.target().createCDPSession();
    const { cookies } = await cdp.send('Network.getAllCookies');
    for (const c of cookies.filter(c => P[plat].dom.some(d => c.domain.replace(/^\./, '').endsWith(d)))) await cdp.send('Network.deleteCookies', { name: c.name, domain: c.domain, path: c.path });
    await b.close(); try { fs.unlinkSync(path.join(JAR, `${plat}.txt`)); } catch {} console.log(`forgot ${plat} session`); return;
  }
  const url = argv[0], out = path.resolve(argv[1] || 'media'); if (!url) { console.log(fs.readFileSync(__filename, 'utf8').split('*/')[0]); process.exit(1); }
  fs.mkdirSync(out, { recursive: true }); const plat = platformOf(url); const tried = [];
  const done = (file, how) => { console.log(`OK ${how}: ${file}`); fs.writeFileSync(path.join(out, 'fetch.json'), JSON.stringify({ url, platform: plat, route: how, file }, null, 1)); process.exit(0); };
  let r = dl(url, out); tried.push(`public: ${r.ok ? 'ok' : r.err || 'failed'}`); if (r.ok) done(r.file, 'public');
  if (P[plat]) {
    const cs = await sessionCookies(plat).catch(() => []);
    if (hasSession(cs)(plat)) { r = dl(url, out, ['--cookies', writeJar(plat, cs)]); tried.push(`session: ${r.ok ? 'ok' : r.err || 'failed'}`); if (r.ok) done(r.file, 'session'); }
    else tried.push('session: none saved (run --login ' + plat + ')');
  }
  if (opt('cookies')) { r = dl(url, out, ['--cookies', opt('cookies')]); tried.push(`cookies file: ${r.ok ? 'ok' : r.err || 'failed'}`); if (r.ok) done(r.file, 'cookies file'); }
  if (opt('browser-cookies')) { r = dl(url, out, ['--cookies-from-browser', opt('browser-cookies')]); tried.push(`browser cookies: ${r.ok ? 'ok' : r.err || 'failed'}`); if (r.ok) done(r.file, 'browser cookies'); }
  if (!argv.includes('--no-capture')) {
    const c = await capture(url, out).catch(e => ({ err: e.message })); tried.push(`capture: ${c.file ? 'ok' : c.login ? 'login wall' : c.err || 'no video found'}`);
    if (c.file) done(c.file, c.how);
  }
  console.log('tried:\n  ' + tried.join('\n  '));
  const needsLogin = P[plat] && tried.some(t => !/none saved/.test(t) && /log ?in|sign ?in|rate.?limit|cookies|private|login wall|age.?restrict|members.?only/i.test(t));
  if (needsLogin) {
    console.log(`LOGIN_REQUIRED ${plat}\nAsk the user ONE question: either\n  (a) sign in once in a XIYOR window:  run.py fetch_media --login ${plat}   (they type their own login; secondary account recommended), or\n  (b) download the video themselves (app "save", or screen-record) and give you the file path.\nThen run this again.`);
    process.exit(3);
  }
  process.exit(1);
})().catch(e => { console.error(e.message || e); process.exit(1); });
