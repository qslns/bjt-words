// 12/18 JPT S 넘겨보기 시험: BASE=http://127.0.0.1:8767/ KEY=/tmp/jx.key node test_1218.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8767/';
const KEY = fs.readFileSync(process.env.KEY, 'utf8').trim();
const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome', ...(process.env.HTTPS_PROXY ? { proxy: { server: process.env.HTTPS_PROXY } } : {}) });
let fail = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail++; };
async function open(vp, key) {
  const ctx = await browser.newContext({ viewport: vp, serviceWorkers: 'block' });
  if (key) await ctx.addInitScript(k => { try { if (!localStorage.getItem('bjt500.jxkey.v1')) localStorage.setItem('bjt500.jxkey.v1', k); } catch (e) {} }, key);
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto(BASE); await page.waitForSelector('#v-home .book', { state: 'attached' });
  return { ctx, page, errs };
}
const act = (page, a) => page.evaluate(a => { const b = document.createElement('button'); b.dataset.act = a; document.body.appendChild(b); b.click(); b.remove(); }, a);
const hdr = page => page.evaluate(() => ({ t: (document.querySelector('#v-light .sb-t') || {}).textContent || '', p: (document.querySelector('#v-light .sb-p b') || {}).textContent || '' }));

// 1. 열쇠 없음: 칸 없음
{
  const { ctx, page, errs } = await open({ width: 820, height: 1180 }, '');
  ok(!(await page.$('#v-home section.xs')), '열쇠 없으면 JPT S 넘겨보기 칸 없음');
  ok(errs.length === 0, '열쇠 없음 오류 0 ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}
for (const vp of [{ width: 820, height: 1180 }, { width: 1180, height: 820 }]) {
  const { ctx, page, errs } = await open(vp, KEY);
  const info = await page.evaluate(() => { const t = window.__t; return { open: t.JX.state, s: t.XORDER.filter(id => (window.__t.JX.g || {})[id] === 'S').length }; });
  const card = await page.evaluate(() => { const s = document.querySelector('#v-home section.xs'); if (!s) return null; const prev = s.previousElementSibling; return { txt: s.textContent.replace(/\s+/g, ' '), afterJx: !!(prev && prev.classList.contains('grp-jx')) }; });
  ok(card && card.afterJx, '홈: JPT 단어 바로 아래에 칸 (' + vp.width + ')');
  const N = card ? +(card.txt.match(/JPT S급 (\d+)개/) || [])[1] : 0;
  ok(N > 300 && N < 340, 'S급 개수 ' + N + ' (JX 상태 ' + info.open + ')');
  await page.click('#v-home [data-act="xsGo"]'); await page.waitForSelector('#v-light .sbar', { state: 'visible' });
  let h = await hdr(page); ok(/JPT S 넘겨보기/.test(h.t) && h.p.replace(/,/g, '') === '1 / ' + N, '화면 제목·위치: ' + h.t + ' ' + h.p);
  // 끝까지 넘기며 확인
  let bad = [], notS = [], over = [], nums = new Set(), prevNo = 0, order = true;
  for (let k = 0; k < N; k++) {
    const c = await page.evaluate(() => { const v = document.querySelector('#v-light'); const tg = [...v.querySelectorAll('.cf-top .tag, .cf-top [class*="t-"]')].map(x => x.textContent.trim()).join('|'); return { html: v.innerHTML, no: (v.querySelector('.cf-top .no') || {}).textContent || '', top: (v.querySelector('.cf-top') || {}).textContent || '', sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, word: (v.querySelector('.lt-word') || {}).textContent || '', mean: (v.querySelector('.lt-mean') || {}).textContent || '' }; });
    if (/undefined|NaN|\[object/.test(c.html) || !c.word.trim() || !c.mean.trim()) bad.push(k + 1 + ':' + c.no);
    if (!/JPT S/.test(c.top)) notS.push(k + 1);
    if (c.sw > c.cw + 1) over.push(k + 1);
    const n = +(c.no.match(/JPT (\d+)/) || [])[1]; if (!n || n <= prevNo) order = false; prevNo = n; nums.add(n);
    if (k < N - 1) { await page.click('#v-light [data-act="ltNext"]'); await page.waitForTimeout(270); }
  }
  ok(!bad.length, '카드 ' + N + '장 내용(단어·뜻 있음, undefined 없음) ' + bad.slice(0, 5).join(' '));
  ok(!notS.length, '전부 JPT S 배지 ' + notS.slice(0, 5).join(' '));
  ok(order && nums.size === N, 'JPT 번호 순서대로 ' + nums.size + '장 (마지막 JPT ' + prevNo + ')');
  ok(!over.length, '가로 넘침 0 ' + over.slice(0, 5).join(' '));
  h = await hdr(page); ok(h.p.replace(/,/g, '') === N + ' / ' + N, '마지막 위치 ' + h.p);
  await page.click('#v-light [data-act="ltNext"]'); await page.waitForTimeout(400);
  const dlg = await page.evaluate(() => (document.querySelector('.dlg h2') || {}).textContent || '');
  ok(/JPT S 다 봤어요/.test(dlg), '끝 안내: ' + dlg);
  await page.click('.dlg [data-act="xsGo"]'); await page.waitForTimeout(300);
  h = await hdr(page); ok(h.p.replace(/,/g, '') === '1 / ' + N, '처음부터 다시: ' + h.p);
  // 앞뒤 · 별 · 나가기 · 이어서 · 새로고침 뒤 유지
  for (let k = 0; k < 9; k++) { await page.click('#v-light [data-act="ltNext"]'); await page.waitForTimeout(270); }
  await page.click('#v-light [data-act="ltPrev"]'); await page.waitForTimeout(270);
  h = await hdr(page); ok(h.p.replace(/,/g, '') === '9 / ' + N, '이전 버튼: ' + h.p);
  await page.click('#v-light [data-act="ltStar"]'); await page.waitForTimeout(200);
  const st = await page.evaluate(() => { const b = document.querySelector('#v-light [data-act="ltStar"]'); const id = window.__t.ui && 0; return b.getAttribute('aria-pressed'); });
  ok(st === 'true', '별(약점) 넣기');
  await page.click('#v-light [data-act="ltStar"]'); await page.waitForTimeout(200);
  await page.click('#v-light [data-act="ltExit"]'); await page.waitForTimeout(300);
  let home = await page.evaluate(() => (document.querySelector('#v-home section.xs') || {}).textContent || '');
  ok(/이어서 · 9번째/.test(home) && /완주/.test(home), '홈: 이어서 · 9번째 · 1번 완주');
  await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' });
  home = await page.evaluate(() => (document.querySelector('#v-home section.xs') || {}).textContent || '');
  ok(/이어서 · 9번째/.test(home), '새로고침 뒤에도 9번째');
  await page.click('#v-home [data-act="xsGo"]'); await page.waitForTimeout(300);
  h = await hdr(page); ok(h.p.replace(/,/g, '') === '9 / ' + N, '이어서 열기: ' + h.p);
  await page.keyboard.press('ArrowRight'); await page.waitForTimeout(300);
  h = await hdr(page); ok(h.p.replace(/,/g, '') === '10 / ' + N, '키보드 → : ' + h.p);
  await page.keyboard.press('Escape'); await page.waitForTimeout(300);
  // BJT 가볍게 1회독은 그대로
  await act(page, 'ltGo'); await page.waitForTimeout(300);
  h = await hdr(page); const bjt = await page.evaluate(() => (document.querySelector('#v-light .cf-top .no') || {}).textContent || '');
  ok(/가볍게 1회독/.test(h.t) && /^No\.\d+/.test(bjt), 'BJT 가볍게 1회독 그대로: ' + h.t + ' ' + h.p + ' ' + bjt);
  await act(page, 'ltExit'); await page.waitForTimeout(300);
  home = await page.evaluate(() => (document.querySelector('#v-home section.xs') || {}).textContent || '');
  ok(/이어서 · 10번째/.test(home), 'BJT 쪽을 열고 닫아도 JPT S 위치 10번째 그대로');
  ok(errs.length === 0, '오류 0 (' + vp.width + ') ' + errs.slice(0, 3).join(' | '));
  await ctx.close();
}
await browser.close();
console.log(fail ? 'FAILED ' + fail : 'ALL OK'); process.exit(fail ? 1 : 0);
