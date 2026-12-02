// 12/2 JPT 창 배포 실서버 확인: 열쇠 주소로 열어 풀림·1,580개·장·첫 카드·새 카드 음성·오류 확인 (열쇠는 파일에서 읽음 — 이 파일엔 없음)
// 쓰기: KEY=열쇠파일 SW=기대 sw 버전 node live_1202.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const KEY = fs.readFileSync(process.env.KEY, 'utf8').trim();
const BASE = 'https://qslns.github.io/bjt-words/';
const browser = await chromium.launch({ ...(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {}) });
const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block' });
const page = await ctx.newPage(); const errs = [];
page.on('pageerror', e => errs.push(String(e)));
page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
let fail = 0; const ok = (c, m) => { console.log((c ? '  ok   ' : '  FAIL ') + m); if (!c) fail++; };
const sw = await (await page.request.get(BASE + 'sw.js?t=' + Date.now())).text();
const ver = (sw.match(/VERSION = '([0-9a-f]+)'/) || [])[1];
ok(!process.env.SW || ver === process.env.SW, 'sw 버전 ' + ver + (process.env.SW ? ' (기대 ' + process.env.SW + ')' : ''));
// 1) 열쇠 없이: 잠긴 한 줄
await page.goto(BASE + '?t=' + Date.now());
await page.waitForSelector('#v-home .book', { state: 'attached', timeout: 90000 });
ok((await page.evaluate(() => window.__t.JX.state)) === 'locked', '열쇠 없이 열면 잠김');
// 2) 열쇠 주소
await page.goto(BASE + '?t=' + Date.now() + '#jk=' + KEY);
await page.waitForSelector('#v-home .book', { state: 'attached', timeout: 90000 });
const st = await page.evaluate(() => ({ s: window.__t.JX.state, n: window.__t.XORDER.length, hash: location.hash, ch: window.__t.CHAPTERS.filter(c => c.jx).map(c => c.a + '-' + c.b) }));
ok(st.s === 'open', '열쇠 주소로 풀림');
ok(st.n === +(process.env.N || 1580), 'JPT 순서 ' + st.n + '개');
ok(!st.hash.includes('jk='), '주소창에서 열쇠가 지워짐');
console.log('  장:', st.ch.join(' · '));
// 3) 첫 장 열기 → 첫 카드
const i0 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.jx).i);
await page.evaluate(() => document.querySelectorAll('#v-home details.gf').forEach(d => { d.open = true; })); await page.waitForTimeout(150);
await page.click('#v-home .book[data-i="' + i0 + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' }); await page.waitForTimeout(400);
console.log('  첫 카드 배지:', await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => x.textContent).join(' | ')), '/', await page.textContent('#v-study .sbar .sb-t'));
// 4) 새 카드 음성 몇 개(단어·예문 둘)
const nids = await page.evaluate(() => window.__t.XORDER.filter(id => id >= 30000).slice(0, 3));
for (const id of nids) {
  for (const p of ['audio/w/' + id + '.mp3', 'audio/s/' + id + '-0.mp3', 'audio/s/' + id + '-1.mp3']) {
    const r = await page.request.get(BASE + p); ok(r.status() === 200 && (await r.body()).length > 2000, p + ' ' + r.status());
  }
}
ok(errs.length === 0, '오류 ' + errs.length + ' ' + errs.slice(0, 2).join(' | '));
await browser.close();
console.log(fail ? 'FAILED ' + fail : 'ALL OK');
process.exit(fail ? 1 : 0);
