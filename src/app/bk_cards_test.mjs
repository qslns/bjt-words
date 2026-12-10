// 12/10 분카 칸 카드 전부 열기: 분카 순서의 카드(기존+새) 시트를 실제로 열어 오류·넘침·빈 예문 확인
// 쓰기: BASE=http://127.0.0.1:8765/ KEY=열쇠파일 VPS=820x1180,1180x820 node jx_cards_test.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8765/';
const KEY = process.env.KEY ? fs.readFileSync(process.env.KEY, 'utf8').trim() : '';
const VPS = (process.env.VPS || '820x1180').split(',').map(s => { const [w, h] = s.split('x').map(Number); return { width: w, height: h }; });
const browser = await chromium.launch({ ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}) });
let fail = 0; const out = {};
for (const vp of VPS) {
  const ctx = await browser.newContext({ viewport: vp, deviceScaleFactor: 1, serviceWorkers: 'block', hasTouch: true });
  if (KEY) await ctx.addInitScript(k => { try { localStorage.setItem('bjt500.jxkey.v1', k); } catch (e) {} }, KEY);
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
  await page.goto(BASE + '?t=' + Date.now());
  await page.waitForSelector('#v-home details.gf', { state: 'attached', timeout: 60000 });
  const st = await page.evaluate(() => ({ state: 'open', ids: window.__t.KORDER }));
  if (st.state !== 'open') { console.log('JX state', st.state); fail++; continue; }
  const bad = []; let worst = 0, at = '';
  for (const id of st.ids) {
    await page.evaluate(id => { const b = document.createElement('button'); b.dataset.act = 'open'; b.dataset.id = id; document.body.appendChild(b); b.click(); b.remove(); }, id);
    const r = await page.evaluate(() => {
      const sb = document.getElementById('sheet-body'), sh = document.getElementById('sheet');
      if (!sh || sh.hidden) return { e: 'sheet hidden' };
      const html = sb.innerHTML;
      const over = Math.max(document.documentElement.scrollWidth - innerWidth, sb.scrollWidth - sb.clientWidth);
      return { undef: /undefined|NaN|\[object/.test(html), over, ex: !!sb.querySelector('.ex'), jpt: /분카 S/.test(html) };
    });
    if (r.e) bad.push(id + ':' + r.e);
    else {
      if (r.undef) bad.push(id + ':undef');
      if (!r.ex) bad.push(id + ':no ex');
      if (!r.jpt) bad.push(id + ':no 분카 badge');
      if (r.over > worst) { worst = r.over; at = id; }
      if (r.over > 2) bad.push(id + ':overflow ' + r.over);
    }
    await page.evaluate(() => { const b = document.querySelector('#sheet .sheet-head [data-act="closeSheet"]'); if (b) b.click(); });
  }
  const tag = vp.width + 'x' + vp.height;
  out[tag] = { n: st.ids.length, nbad: bad.length, bad: bad.slice(0, 40), worst, at, errs: errs.slice(0, 10) };
  if (bad.length || errs.length) fail++;
  await ctx.close();
}
console.log(JSON.stringify(out, null, 1));
console.log(fail ? 'FAIL' : 'PASS');
await browser.close();
process.exit(fail ? 1 : 0);
