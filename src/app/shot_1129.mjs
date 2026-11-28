import { chromium } from 'playwright';
const browser = await chromium.launch();
for (const [w, h, tag, theme] of [[820, 1180, 'ipad', 'light'], [390, 844, 'phone', 'light'], [820, 1180, 'ipad_dark', 'dark']]) {
  const ctx = await browser.newContext({ viewport: { width: w, height: h }, serviceWorkers: 'block', deviceScaleFactor: 2, colorScheme: theme });
  const page = await ctx.newPage();
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('http://127.0.0.1:8765/'); await page.waitForSelector('#v-home .book', { state: 'attached' });
  await page.evaluate(() => document.querySelectorAll('#v-home details.gf').forEach(d => { d.open = true; })); await page.waitForTimeout(100);
  const i3 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 3).i);
  await page.click('#v-home .book[data-i="' + i3 + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' }); await page.waitForTimeout(500);
  await page.screenshot({ path: '/tmp/shot1129_' + tag + '_1.png', clip: { x: 0, y: 0, width: w, height: Math.min(h, 520) } });
  for (let n = 0; n < 4; n++) { await page.click('#v-study [data-act="ok"] >> visible=true'); await page.waitForTimeout(450); }
  await page.screenshot({ path: '/tmp/shot1129_' + tag + '_2.png', clip: { x: 0, y: 0, width: w, height: Math.min(h, 520) } });
  await ctx.close();
}
// A·B급 카드: N3 700번대 장
{
  const ctx = await browser.newContext({ viewport: { width: 820, height: 1180 }, serviceWorkers: 'block', deviceScaleFactor: 2 });
  const page = await ctx.newPage(); await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  await page.goto('http://127.0.0.1:8765/'); await page.waitForSelector('#v-home .book', { state: 'attached' });
  await page.evaluate(() => document.querySelectorAll('#v-home details.gf').forEach(d => { d.open = true; })); await page.waitForTimeout(100);
  const i = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 3 && c.a === 751 && c.b === 800).i);
  await page.click('#v-home .book[data-i="' + i + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' }); await page.waitForTimeout(500);
  await page.screenshot({ path: '/tmp/shot1129_A.png', clip: { x: 0, y: 0, width: 820, height: 520 } });
  await ctx.close();
}
await browser.close(); console.log('done');
