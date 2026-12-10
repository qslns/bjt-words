// 분카 칸을 뺀 빌드(12/2 빌드로 되돌림)가, 분카 칸을 쓰던 기록이 남은 브라우저에서도 깨지지 않는지 (12/10)
// 쓰기: PHASE=A(분카 칸 있는 빌드에서 기록 만들기) → 빌드 바꾸기 → PHASE=B(같은 기록으로 열기)
//       BASE=http://127.0.0.1:8766/ KEY=열쇠파일 STATE=/tmp/rv_state.json node test_revert.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8766/';
const KEY = process.env.KEY ? fs.readFileSync(process.env.KEY, 'utf8').trim() : '';
const STATE = process.env.STATE || '/tmp/rv_state.json';
const PHASE = process.env.PHASE || 'B';
const browser = await chromium.launch({ ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}) });
let fail = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fail++; };
async function openPage(ctx) {
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto(BASE); await page.waitForSelector('#v-home .book', { state: 'attached' });
  return { page, errs };
}
const act = (page, a) => page.evaluate(a => { const b = document.createElement('button'); b.dataset.act = a; document.body.appendChild(b); b.click(); b.remove(); }, a);
async function study(page, sel, n) {
  await page.click(sel); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  let k = 0;
  for (; k < n; k++) {
    const ng = k % 4 === 1;
    await page.click('#v-study [data-act="' + (ng ? 'ng' : 'ok') + '"] >> visible=true'); await page.waitForTimeout(ng ? 500 : 380);
    if (ng) { const nx = await page.$('#v-study [data-act="next"] >> visible=true'); if (nx) { await nx.click(); await page.waitForTimeout(380); } }
    if (await page.evaluate(() => !window.__t.getRun() || window.__t.getRun().ph === 'loop')) break;
  }
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(250);
  return k;
}
const openFirstFold = page => page.evaluate(() => { const d = document.querySelector('#v-home details.gf'); if (d) d.open = true; return d ? d.dataset.g : ''; });

if (PHASE === 'A') {
  const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block' });
  if (KEY) await ctx.addInitScript(k => { try { if (!localStorage.getItem('bjt500.jxkey.v1')) localStorage.setItem('bjt500.jxkey.v1', k); } catch (e) {} }, KEY);
  const { page, errs } = await openPage(ctx);
  const chs = await page.evaluate(() => window.__t.CHAPTERS.filter(c => c.bk).map(c => c.i));
  ok(chs.length === 5, '12/10 빌드: 분카 장 ' + chs.length + '개');
  const g = await openFirstFold(page);
  const n = await study(page, '#v-home .book[data-i="' + chs[0] + '"] >> visible=true', 30);
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  await act(page, 'browse'); await page.waitForTimeout(250);
  await page.click('[data-act="bf"][data-grp="tier"][data-v="BK"]'); await page.waitForTimeout(300);
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  const st = await page.evaluate(() => ({ keys: Object.keys(localStorage).sort(), bkH: Object.values(window.__t.H.ch || {}).filter(c => c && /^BK:/.test(c.k)).length }));
  ok(g === 'BK' && n > 0 && st.bkH > 0, '분카 장에서 ' + n + '장 풀고 분카 목록 거르기까지 기록(첫 접기 ' + g + ', 진행 기록 ' + st.bkH + ')');
  ok(errs.length === 0, '12/10 빌드 오류 0' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
  console.log('저장 키: ' + st.keys.join(' '));
  await ctx.storageState({ path: STATE });
  await ctx.close();
} else {
  for (const vp of [{ width: 820, height: 1180 }, { width: 1180, height: 820 }]) {
    const ctx = await browser.newContext({ viewport: vp, serviceWorkers: 'block', storageState: STATE });
    const { page, errs } = await openPage(ctx);
    const info = await page.evaluate(() => ({ bkFold: !!document.querySelector('#v-home details.gf[data-g="BK"]'), bkCh: window.__t.CHAPTERS.filter(c => c.bk || /^BK:/.test(String(c.key))).length, n: window.__t.CHAPTERS.length, jx: window.__t.JX && window.__t.JX.state }));
    ok(!info.bkFold && info.bkCh === 0, '분카 칸 없음 — 장 ' + info.n + '개, JPT ' + info.jx);
    const g = await openFirstFold(page);
    const n = await study(page, '#v-home details.gf[data-g="' + g + '"] .book >> visible=true', 8);
    ok(n > 0, '첫 묶음(' + g + ') 첫 장 ' + n + '장 풂');
    await act(page, 'browse'); await page.waitForTimeout(300);
    const meta = await page.evaluate(() => { const m = document.querySelector('#bmeta'); return m ? m.textContent.replace(/\s+/g, ' ').trim() : ''; });
    ok(/[1-9]/.test(meta), '전체 목록: ' + meta.slice(0, 40));
    await page.keyboard.press('Escape'); await page.waitForTimeout(200);
    await page.reload(); await page.waitForSelector('#v-home .book', { state: 'attached' }); await page.waitForTimeout(300);
    ok(errs.length === 0, '되돌린 빌드 오류 0 (' + vp.width + 'x' + vp.height + ')' + (errs.length ? ': ' + errs.slice(0, 3).join(' | ') : ''));
    await ctx.close();
  }
}
await browser.close();
console.log(fail ? 'FAILED ' + fail : 'ALL OK'); process.exit(fail ? 1 : 0);
