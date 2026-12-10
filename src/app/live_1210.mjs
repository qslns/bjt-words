// 12/10 분카 칸 배포 실서버 확인: 맨 위 분카 칸 · 250개 · 장 5개 · 첫 카드 배지 · 새 카드 음성 · JPT 창(열쇠) 그대로 · 오류
// 쓰기: KEY=JPT 열쇠 파일 SW=기대 sw 버전 [N=250] node live_1210.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const KEY = fs.readFileSync(process.env.KEY, 'utf8').trim();
const BASE = 'https://qslns.github.io/bjt-words/';
const N = +(process.env.N || 250);
const browser = await chromium.launch({ ...(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {}) });
const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block' });
const page = await ctx.newPage(); const errs = [];
page.on('pageerror', e => errs.push(String(e)));
page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
let fail = 0; const ok = (c, m) => { console.log((c ? '  ok   ' : '  FAIL ') + m); if (!c) fail++; };
const sw = await (await page.request.get(BASE + 'sw.js?t=' + Date.now())).text();
const ver = (sw.match(/VERSION = '([0-9a-f]+)'/) || [])[1];
ok(!process.env.SW || ver === process.env.SW, 'sw 버전 ' + ver + (process.env.SW ? ' (기대 ' + process.env.SW + ')' : ''));
// 1) 열쇠 없이: 분카 칸 맨 위, JPT는 잠김
await page.goto(BASE + '?t=' + Date.now());
await page.waitForSelector('#v-home .book', { state: 'attached', timeout: 90000 });
const s1 = await page.evaluate(() => ({ jx: window.__t.JX.state, n: window.__t.KORDER.length, add: window.__t.BK.add, ch: window.__t.CHAPTERS.filter(c => c.bk).map(c => c.a + '-' + c.b), first: document.querySelector('#v-home .wrap.home > section.grp > details.gf').dataset.g }));
ok(s1.jx === 'locked', '열쇠 없이 열면 JPT 잠김');
ok(s1.n === N && s1.add > 0, '분카 ' + s1.n + '개(새 카드 ' + s1.add + ')');
ok(s1.first === 'BK', '홈 맨 위 = 분카');
console.log('  분카 장:', s1.ch.join(' · '));
// 2) 열쇠 주소: JPT 풀림 + 분카 그대로
await page.goto(BASE + '?t=' + Date.now() + '#jk=' + KEY);
await page.waitForSelector('#v-home .book', { state: 'attached', timeout: 90000 });
const s2 = await page.evaluate(() => ({ jx: window.__t.JX.state, xn: window.__t.XORDER.length, n: window.__t.KORDER.length }));
ok(s2.jx === 'open' && s2.xn === 2412 && s2.n === N, '열쇠 주소로 JPT 풀림(2,412) · 분카 ' + s2.n);
// 3) 분카 마지막 장 열기 → 첫 카드 배지
const ib = await page.evaluate(() => { const cs = window.__t.CHAPTERS.filter(c => c.bk); return cs[cs.length - 1].i; });
await page.evaluate(() => document.querySelectorAll('#v-home details.gf').forEach(d => { d.open = true; })); await page.waitForTimeout(150);
await page.click('#v-home .book[data-i="' + ib + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' }); await page.waitForTimeout(400);
const tags = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => x.textContent));
ok(tags[0] === '분카 S', '첫 카드 배지: ' + tags.join(' | ') + ' / ' + (await page.textContent('#v-study .sbar .sb-t')).replace(/\s+/g, ' '));
// 4) 새 카드 음성(단어·예문 둘) 몇 개
const nids = await page.evaluate(() => window.__t.KORDER.filter(id => id >= 40000).slice(0, 4));
for (const id of nids) {
  for (const p of ['audio/w/' + id + '.mp3', 'audio/s/' + id + '-0.mp3', 'audio/s/' + id + '-1.mp3']) {
    const r = await page.request.get(BASE + p); ok(r.status() === 200 && (await r.body()).length > 2000, p + ' ' + r.status());
  }
}
ok(errs.length === 0, '오류 ' + errs.length + ' ' + errs.slice(0, 2).join(' | '));
await browser.close();
console.log(fail ? 'FAILED ' + fail : 'ALL OK');
process.exit(fail ? 1 : 0);
