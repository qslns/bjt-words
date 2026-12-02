// 12/2 JPT 창 늘릴 때 앞 장 키 비교: OLD(배포본)·NEW(새 빌드)를 열쇠를 넣고 열어 JPT 장 키를 견줌 — 없어지는 키는 EXPECT_GONE(쉼표)만 허용
// 쓰기: OLD=http://127.0.0.1:8767/ NEW=http://127.0.0.1:8765/ KEY=열쇠파일 [EXPECT_GONE=1-1580:all] [SAFE_BELOW=1000] node jx_keys_cmp.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const KEY = fs.readFileSync(process.env.KEY, 'utf8').trim();
const browser = await chromium.launch();
async function keys(base) {
  const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block' });
  await ctx.addInitScript(k => { try { localStorage.setItem('bjt500.jxkey.v1', k); } catch (e) {} }, KEY);
  const page = await ctx.newPage();
  await page.goto(base + '?t=' + Date.now());
  await page.waitForSelector('#v-home details.gf', { state: 'attached', timeout: 60000 });
  const r = await page.evaluate(() => ({ s: window.__t.JX.state, n: window.__t.XORDER.length, ks: window.__t.CHAPTERS.filter(c => c.jx).map(c => c.key), other: window.__t.CHAPTERS.filter(c => !c.jx).map(c => c.key) }));
  await ctx.close(); return r;
}
const o = await keys(process.env.OLD), n = await keys(process.env.NEW);
const gone = o.ks.filter(k => !n.ks.includes(k)), added = n.ks.filter(k => !o.ks.includes(k));
const exp = (process.env.EXPECT_GONE || '').split(',').filter(Boolean);
const SAFE = +(process.env.SAFE_BELOW || 0);   /* SAFE_BELOW=1000: 1~1,000번 안에서 끝나는 장(공부 중인 구간)의 키는 하나도 없어지면 안 됨 */
const rng = k => { const m = k.match(/:(\d+)-(\d+):(\w+)$/); return m ? { a: +m[1], b: +m[2], kind: m[3] } : null; };
const bad = gone.filter(k => { if (exp.some(e => k.endsWith(':' + e))) return false; const r = rng(k); return !(SAFE && r && r.b > SAFE); });
const otherGone = o.other.filter(k => !n.other.includes(k));
console.log('OLD', o.s, o.n, 'JPT 장', o.ks.length, '| NEW', n.s, n.n, 'JPT 장', n.ks.length);
console.log('없어진 JPT 장 키', gone.length, gone.map(k => k.split(':').slice(2).join(':')).join(' · '));
console.log('새 JPT 장 키', added.length, added.map(k => k.split(':').slice(2).join(':')).join(' · '));
console.log('다른 칸에서 없어진 장 키', otherGone.length);
const ok = o.s === 'open' && n.s === 'open' && bad.length === 0 && otherGone.length === 0;
console.log(ok ? 'PASS' : 'FAIL');
await browser.close();
process.exit(ok ? 0 : 1);
