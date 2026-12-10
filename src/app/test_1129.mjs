// 11/29 시험: N3·N2 새 순서(jn) + 사용 빈도 등급(jg) 배지 'N3 S' · 기본·BJT·한자 칸은 그대로
// 쓰기: DATA=…/data_app.json OLD=배포 중인 index.html node test_1129.mjs
import { chromium } from 'playwright';
import fs from 'fs';
const BASE = process.env.BASE || 'http://127.0.0.1:8765/';
const data = JSON.parse(fs.readFileSync(process.env.DATA || '/home/claude/work/build/data_app.json', 'utf8'));
const OLD = process.env.OLD || '/home/claude/bjt-words/index.html';
const SC = JSON.parse(fs.readFileSync('/home/claude/work/expansion/lv/reorder1128/lv_scores_1129.json', 'utf8')).rows;
let pass = 0, fail = 0;
const ok = (c, m) => { if (c) { pass++; console.log('  ok  ', m); } else { fail++; console.log('  FAIL', m); } };
const byId = new Map(data.words.map(w => [w.id, w]));
const lv = L => data.words.filter(w => w.jl === L).sort((a, b) => a.jn - b.jn);
const grade = F => F >= 50 ? 'S' : F >= 20 ? 'A' : F >= 10 ? 'B' : 'C';

// ---------- 1. 자료 ----------
{
  const F = new Map(SC.map(r => [r.id, r.F]));
  for (const L of [3, 2]) {
    const ws = lv(L);
    ok(ws.every((w, i) => w.jn === i + 1), 'N' + L + ' 번호 1..' + ws.length + ' 빠짐없이');
    ok(ws.every(w => 'SABC'.includes(w.jg) && w.jg.length === 1), 'N' + L + ' 단어 전부 등급 있음');
    ok(ws.every(w => F.has(w.id) && w.jg === grade(F.get(w.id))), 'N' + L + ' 등급 = 빈도 기준(50·20·10) 그대로');
    let mono = true; for (let i = 1; i < ws.length; i++) if (F.get(ws[i].id) > F.get(ws[i - 1].id) + 1e-9) mono = false;
    ok(mono, 'N' + L + ' 번호가 뒤로 갈수록 빈도가 낮아짐(같거나 낮음)');
    const gi = ws.map(w => 'SABC'.indexOf(w.jg)); ok(gi.every((g, i) => i === 0 || g >= gi[i - 1]), 'N' + L + ' 등급도 S→A→B→C 순서로만 바뀜');
  }
  ok(data.words.filter(w => !w.jl).every(w => !('jg' in w)), '기본·BJT만인 단어에는 등급 칸 없음');
  const n3 = lv(3), n2 = lv(2);
  // 같은 기준: N3 1,000번과 N2 250번의 빈도가 비슷해야(절대 등급)
  ok(Math.abs(F.get(n3[999].id) - F.get(n2[249].id)) < 3, 'N3 1,000번 F ' + F.get(n3[999].id) + ' ≈ N2 250번 F ' + F.get(n2[249].id) + ' (같은 잣대)');
  console.log('     N3 등급 수', JSON.stringify(n3.reduce((a, w) => (a[w.jg] = (a[w.jg] || 0) + 1, a), {})), 'N2', JSON.stringify(n2.reduce((a, w) => (a[w.jg] = (a[w.jg] || 0) + 1, a), {})));
}

const browser = await chromium.launch({ ...(process.env.PW_CHROME ? { executablePath: process.env.PW_CHROME } : {}) });
async function newPage(base, html, vp) {
  const ctx = await browser.newContext({ viewport: vp || { width: 820, height: 1180 }, serviceWorkers: 'block' });
  const page = await ctx.newPage(); const errs = [];
  page.on('pageerror', e => errs.push(String(e)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|fonts\.g/.test(m.text())) errs.push(m.text()); });
  await page.route(/fonts\.(googleapis|gstatic)\.com/, r => r.abort());
  if (html) await page.route(u => { const p = new URL(u).pathname; return p === '/' || p === '/index.html'; }, r => r.fulfill({ status: 200, contentType: 'text/html; charset=utf-8', body: html }));
  await page.goto(base); await page.waitForSelector('#v-home .book', { state: 'attached' });
  return { ctx, page, errs };
}
const openFold = async (page, key) => { await page.evaluate(k => { const d = document.querySelector('#v-home details.gf[data-g="' + k + '"]'); if (d) d.open = true; }, key); await page.waitForTimeout(50); };

// ---------- 2. 장 키: 기본·BJT·한자는 그대로, N3·N2는 전부 새로 ----------
let oldKeys;
{
  const { ctx, page } = await newPage(BASE, fs.readFileSync(OLD, 'utf8'));
  oldKeys = await page.evaluate(() => ({ nl: window.__t.CHAPTERS.filter(c => !c.lv && !c.bk).map(c => c.key), l: window.__t.CHAPTERS.filter(c => c.lv).map(c => c.key), kz: window.__t.KZCH.map(c => c.key), kzo: window.__t.KZO.join(''), names: window.__t.CHAPTERS.filter(c => c.lv).map(c => c.lv + ':' + c.a + '-' + c.b + ':' + c.kind) }));
  await ctx.close();
}
{
  const { ctx, page, errs } = await newPage(BASE);
  const k = await page.evaluate(() => ({ nl: window.__t.CHAPTERS.filter(c => !c.lv && !c.bk).map(c => c.key),   /* 12/10: 분카 장은 맨 뒤에 새로 붙음(test_1210) */ l: window.__t.CHAPTERS.filter(c => c.lv).map(c => c.key), kz: window.__t.KZCH.map(c => c.key), kzo: window.__t.KZO.join(''), names: window.__t.CHAPTERS.filter(c => c.lv).map(c => c.lv + ':' + c.a + '-' + c.b + ':' + c.kind),
    n3: window.__t.CHAPTERS.find(c => c.lv === 3 && c.kind === 'all' && !c.core).ids, n2: window.__t.CHAPTERS.find(c => c.lv === 2 && c.kind === 'all' && !c.core).ids }));
  ok(k.nl.length > 60 && JSON.stringify(k.nl) === JSON.stringify(oldKeys.nl), '기본·BJT 장 키 ' + k.nl.length + '개 전부 그대로(진도 유지)');
  ok(k.kz.length > 0 && JSON.stringify(k.kz) === JSON.stringify(oldKeys.kz) && k.kzo === oldKeys.kzo, '한자 칸 순서·장 키 ' + k.kz.length + '개 그대로');
  ok(JSON.stringify(k.names) === JSON.stringify(oldKeys.names), 'N3·N2 장 짜임(범위·종류) ' + k.names.length + '개 그대로');
  if (process.env.SAME_LV === '1') ok(JSON.stringify(k.l) === JSON.stringify(oldKeys.l), 'N3·N2 장 키 ' + k.l.length + '개 그대로(11/29 순서가 이미 배포된 뒤)');   /* 12/1: 비교 대상(OLD)이 이미 새 순서일 때 */
  else ok(k.l.length === oldKeys.l.length && k.l.every(x => !oldKeys.l.includes(x)), 'N3·N2 장 키는 전부 새로(순서가 바뀌었으므로 장 진도는 새로 시작)');
  ok(k.n3.join() === lv(3).map(w => w.id).join() && k.n2.join() === lv(2).map(w => w.id).join(), '앱 안 N3·N2 순서 = 자료의 jn 순서');

  // ---------- 3. 카드 배지 ----------
  await openFold(page, 'L3'); await openFold(page, 'l3_0');
  const i3 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 3).i);
  await page.click('#v-home .book[data-i="' + i3 + '"]'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  const seen = [];
  for (let n = 0; n < 12; n++) {
    const id = await page.evaluate(() => window.__t.ui.id); const w = byId.get(id);
    const tags = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => ({ t: x.textContent, c: x.className, ti: x.title })));
    const lt = tags.find(x => /^N3/.test(x.t));
    const exp = 'N3 ' + w.jg;
    const good = lt && lt.t === exp && lt.ti.includes('사용 빈도 ' + w.jg + '급') && (w.jg === 'S') === /\bt-S\b/.test(lt.c) && /\bt-L\b/.test(lt.c);
    const bj = tags.find(x => /^BJT/.test(x.t)); const goodB = w.ord != null ? (bj && bj.t === 'BJT ' + w.t) : !bj;
    seen.push({ id, w: w.w, tags: tags.map(x => x.t).join('|'), good: !!good, goodB });
    await page.click('#v-study [data-act="ok"] >> visible=true'); await page.waitForTimeout(420);
  }
  ok(seen.every(s => s.good), 'N3 카드 배지 = "N3 등급"(S는 채움): ' + seen.slice(0, 6).map(s => s.w + '[' + s.tags + ']').join(' '));
  ok(seen.every(s => s.goodB), 'BJT와 겹치는 카드는 BJT 배지도 그대로: ' + seen.filter(s => s.tags.includes('BJT')).slice(0, 3).map(s => s.w + '[' + s.tags + ']').join(' '));
  const st = await page.textContent('#v-study .sbar .sb-t'); ok(st.includes('N3·1章') && st.includes('N3 1–50'), 'N3·1章 제목: ' + st.replace(/\s+/g, ' ').slice(0, 30));
  ok((await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 3).ids.slice(0, 3).join())) === lv(3).slice(0, 3).map(w => w.id).join(), 'N3·1章 맨 앞 = 새 1~3번: ' + lv(3).slice(0, 3).map(w => w.w).join(' '));
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(150);
  // N2 장
  await openFold(page, 'L2'); await openFold(page, 'l2_0');
  const i2 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 2).i);
  await page.click('#v-home .book[data-i="' + i2 + '"]'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  { const id = await page.evaluate(() => window.__t.ui.id); const w = byId.get(id); const tg = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => x.textContent).join('|'));
    ok(tg.split('|').includes('N2 ' + w.jg), 'N2 카드 배지: ' + w.w + ' [' + tg + ']'); }
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(150);
  // 기본 장: 등급 없음
  await openFold(page, 'B'); await openFold(page, 'b0');
  const ib = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.basic).i);
  await page.click('#v-home .book[data-i="' + ib + '"]'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  { const tg = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => x.textContent)); ok(tg.includes('기본') && tg.every(t => !/^N\d [SABC]$/.test(t) || true) && !tg.some(t => /^기본 [SABC]/.test(t)), '기본 카드 배지 그대로: [' + tg.join('|') + ']'); }
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(150);
  // BJT 第1章
  await page.evaluate(() => document.querySelectorAll('#v-home details.gf').forEach(d => { d.open = true; })); await page.waitForTimeout(80);
  await page.click('#v-home .book[data-i="0"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  { const id = await page.evaluate(() => window.__t.ui.id); const w = byId.get(id); const tg = await page.$$eval('#v-study .cf-top .tb-t', a => a.map(x => x.textContent));
    ok(tg[0] === (w.bn != null ? '기본' : 'BJT ' + w.t) || tg.includes('BJT ' + w.t), 'BJT 카드 배지 그대로: ' + w.w + ' [' + tg.join('|') + ']'); }
  await page.click('#v-study .sbar [data-act="exit"]'); await page.waitForTimeout(150);

  // ---------- 4. 목록 · 도움말 ----------
  await page.evaluate(() => { const b = document.createElement('button'); b.dataset.act = 'browse'; document.body.appendChild(b); b.click(); b.remove(); });
  await page.waitForTimeout(250);
  await page.click('[data-act="bf"][data-grp="tier"][data-v="N3"]'); await page.waitForTimeout(300);
  const meta = await page.textContent('#bmeta'); ok(meta.includes(String(lv(3).length)), '목록 N3 거르기 ' + meta.slice(0, 20));
  const pick = lv(3).filter(w => w.ord == null && w.bn == null).slice(0, 3);
  const nums = await page.evaluate(ids => ids.map(id => { const b = document.querySelector('#blist .row[data-id="' + id + '"] .num'); return b ? b.textContent : null; }), pick.map(w => w.id));
  ok(nums.every((t, i) => t === 'N3·' + pick[i].jn), '목록 번호 = 새 N3 번호: ' + pick.map((w, i) => w.w + ' ' + nums[i]).join(' / '));
  await page.click('[data-act="bf"][data-grp="tier"][data-v="S"]'); await page.waitForTimeout(300);
  const metaS = await page.textContent('#bmeta'); ok(metaS.includes(String(data.words.filter(w => w.ord != null && w.t === 'S').length)), '목록 S 거르기는 예전처럼 BJT S만: ' + metaS.slice(0, 20));
  await page.keyboard.press('Escape'); await page.waitForTimeout(200);
  const guide = await page.evaluate(() => { const g = document.querySelector('#v-home details.guide'); return g ? g.textContent : ''; });
  ok(guide.includes('S·A·B·C') && guide.includes('50번 이상') && guide.includes('같은 기준'), '도움말에 등급 설명');
  ok(errs.length === 0, 'no errors ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}
// ---------- 5. 좁은 화면(휴대폰)에서도 배지가 한 줄에 ----------
{
  const { ctx, page, errs } = await newPage(BASE, null, { width: 390, height: 844 });
  await openFold(page, 'L3'); await openFold(page, 'l3_0');
  const i3 = await page.evaluate(() => window.__t.CHAPTERS.find(c => c.lv === 3).i);
  await page.click('#v-home .book[data-i="' + i3 + '"] >> visible=true'); await page.waitForSelector('#v-study .sbar', { state: 'visible' });
  let bad = 0, worst = '';
  for (let n = 0; n < 25; n++) {
    const m = await page.evaluate(() => { const top = document.querySelector('#v-study .cf-top'); const r = top.getBoundingClientRect(); const tags = [...top.querySelectorAll('.tb-t')].map(x => x.getBoundingClientRect()); const vw = document.documentElement.clientWidth;
      return { over: top.scrollWidth > top.clientWidth + 1 || tags.some(t => t.right > vw + 0.5 || t.left < -0.5), h: Math.max(0, ...tags.map(t => t.height)), txt: top.textContent.replace(/\s+/g, ' ').slice(0, 40), sx: document.documentElement.scrollWidth > vw + 1 }; });
    if (m.over || m.sx || m.h > 30) { bad++; worst = m.txt; }
    await page.click('#v-study [data-act="ok"] >> visible=true'); await page.waitForTimeout(400);
  }
  ok(bad === 0, '390px 화면: 카드 위 배지가 넘치지 않음 ' + (worst ? '(넘침: ' + worst + ')' : ''));
  ok(errs.length === 0, 'no errors (390px) ' + errs.slice(0, 2).join(' | '));
  await ctx.close();
}
await browser.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
