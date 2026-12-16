/* Manzar · shared browser helpers for capture, crawl, render and QA. */
const fs = require('fs');

function chromePath() {
  if (process.env.CHROME && fs.existsSync(process.env.CHROME)) return process.env.CHROME;
  const c = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
    (process.env.LOCALAPPDATA || '') + '/Google/Chrome/Application/chrome.exe', 'C:/Program Files/Microsoft/Edge/Application/msedge.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge', '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable',
    '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium'];
  const hit = c.find(p => p && fs.existsSync(p));
  if (!hit) { console.error('No Chrome/Edge/Chromium found. Install Chrome or set CHROME=<path to browser>.'); process.exit(1); }
  return hit;
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

// Popups that arrive late (newsletter modals, re-shown consent bars, chat bubbles) are hidden in this LOCAL render
// for the whole session. Nothing is clicked "accept", nothing is submitted, nothing is subscribed.
const GUARD = `(() => { if (window.__guard) return; window.__guard = 1;
  const RX = /cookie|consent|privacy|protocol|telemetry|gdpr|newsletter|subscribe|updates|sign up|join our|chat with us/i;
  const sweep = () => { for (const e of document.querySelectorAll('body *')) {
    const st = getComputedStyle(e); if (st.position !== 'fixed' || st.display === 'none') continue;
    const r = e.getBoundingClientRect(), z = parseInt(st.zIndex) || 0, area = (r.width * r.height) / (innerWidth * innerHeight);
    const formy = e.querySelector('input[type=email],input[type=text],iframe');
    const backdrop = area > .8 && z >= 30 && !(e.innerText || '').trim() && /rgba|blur/.test(st.backgroundColor + st.backdropFilter);
    if ((RX.test(e.innerText || '') && (formy || area < .5 || z >= 30)) || backdrop) e.style.setProperty('display', 'none', 'important'); } };
  sweep(); setInterval(sweep, 250); new MutationObserver(sweep).observe(document.body, { childList: true, subtree: true });
  document.documentElement.style.overflow = ''; document.body.style.overflow = ''; })()`;

// Many sites scroll an inner container (snap sections, app shells), not the window. Find the real scroller and
// turn scroll-snap off so captures can scroll smoothly.
const SCROLLER = `window.__sc = window.__sc || (() => {
  const d = document.scrollingElement || document.documentElement;
  if (d.scrollHeight > innerHeight + 50) return d;
  const c = [...document.querySelectorAll('*')].filter(e => e.scrollHeight > e.clientHeight + 50 && /(auto|scroll)/.test(getComputedStyle(e).overflowY))
    .sort((a, b) => (b.scrollHeight * b.clientWidth) - (a.scrollHeight * a.clientWidth))[0];
  return c || d; })();
  window.__sc.style.scrollSnapType = 'none'; window.__sc.style.scrollBehavior = 'auto';
  for (const e of window.__sc.querySelectorAll('*')) e.style.scrollSnapAlign = 'none';`;

module.exports = { chromePath, sleep, GUARD, SCROLLER };
